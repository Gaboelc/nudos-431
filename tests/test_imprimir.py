"""Imágenes de impresión. Las pruebas que dibujan necesitan Chrome; sin él se saltan."""
import hashlib

import pytest
from PIL import Image

from nudos.construir import construir
from nudos.exportar import datos_visor
from nudos.imprimir import (CELDA_MM, PPP, _servidor, chrome, dibujar, espejo, imagenes, nombres,
                            px, trabajo)
from nudos.spec import Encuadre, desde_datos


def test_tamano_impreso_a_300_ppp():
    assert PPP == 300
    assert (px(58), px(64)) == (685, 756)


def test_espejo_del_encuadre():
    assert espejo(Encuadre((-6.5, 5.5), (-5.0, 11.5))) == Encuadre((-5.5, 6.5), (-5.0, 11.5))
    assert espejo(None) is None


def test_la_ficha_tiene_todas_sus_imagenes(modelo_as_de_guia):
    nombres = [i.nombre for i in imagenes(modelo_as_de_guia)]
    assert nombres == [f"paso-{n}" for n in range(1, 8)] + [
        "error-correcto", "error", "terminado-frente", "terminado-reverso"]


def test_el_error_y_el_paso_correcto_comparten_encuadre(modelo_as_de_guia):
    imgs = {i.nombre: i for i in imagenes(modelo_as_de_guia)}
    correcto, error = imgs["error-correcto"], imgs["error"]
    assert correcto.escena is error.escena
    assert (correcto.indice, error.indice) == (1, 2)
    assert correcto.vista == error.vista


def test_los_nudos_sin_plantilla_no_llevan_lo_de_las_plantillas(modelo_as_de_guia,
                                                                modelo_ballestrinque):
    for m in (modelo_as_de_guia, modelo_ballestrinque):
        d = datos_visor(m)
        assert "dos_remates" not in d and all("nombres" not in p for p in d["pasos"])
    assert datos_visor(modelo_ballestrinque)["anfitrion"]["tipo"] == "poste"


def test_dibujar_dos_veces_da_las_mismas_imagenes(con_chrome, modelo_as_de_guia, tmp_path):
    imgs = {i.nombre: i for i in imagenes(modelo_as_de_guia)}
    lista = [imgs["paso-2"], imgs["error"]]
    primera = dibujar(lista, tmp_path / "a")
    segunda = dibujar(lista, tmp_path / "b")
    resumen = lambda rutas: [hashlib.sha256(r.read_bytes()).hexdigest() for r in rutas]
    assert resumen(primera) == resumen(segunda)
    with Image.open(primera[0]) as im:
        assert im.size == (px(CELDA_MM[0]), px(CELDA_MM[1]))
        assert im.mode == "RGB"
        assert all(abs(v - PPP) < 0.01 for v in im.info["dpi"])

# --------------------------------------------------------------------------
# Un nudo en medio de la cuerda (dos_firmes): «Firme» en los dos extremos
# --------------------------------------------------------------------------
def recta(dos_firmes: bool):
    """Una cuerda recta y sin cruces, con su final en otro firme o en un chicote."""
    return construir(desde_datos({
        "slug": "prueba", "nombre": "Prueba", "familia": "Gazas", "dos_firmes": dos_firmes,
        "segmentos": {"recta": [[-10, -2], [-5, -1], [0, 0], [5, 1], [10, 2]]},
        "pasos": [{"titulo": "T", "texto": "X.", "trazado": ["recta"], "secuencia": ""}],
    }))


@pytest.fixture(scope="module")
def en_medio():
    return recta(True)


def test_en_medio_de_la_cuerda_ningun_extremo_es_chicote(en_medio, modelo_as_de_guia):
    assert en_medio.fallas == []
    assert nombres(en_medio) == nombres(en_medio, chicote=False) == ("firme", "otro-firme")
    assert {i.nombres for i in imagenes(en_medio)} == {("firme", "otro-firme")}
    assert datos_visor(en_medio)["dos_firmes"] is True
    # Los demás nudos no cambian.
    assert nombres(modelo_as_de_guia) == ("firme", "chicote")
    assert "dos_firmes" not in datos_visor(modelo_as_de_guia)


def test_el_cordino_del_prusik_no_lleva_chicote(modelos):
    """El cordino del prusik termina en otro firme (sus dos tramos van al pescador doble):
    lleva su nombre junto a su firme y ningún paso lleva «Chicote»."""
    prusik = modelos["prusik"]
    assert nombres(prusik) == ("cuerda-gruesa", "cuerda-cordino")
    assert {i.nombres for i in imagenes(prusik)} == {("cuerda-gruesa", "cuerda-cordino")}
    assert all(p["chicote"] is None for p in datos_visor(prusik)["pasos"])
    # Las demás cuerdas que se mueven siguen llevando «Chicote», como en la vuelta de escota.
    escota = modelos["vuelta-de-escota"]
    assert nombres(escota)[-1] == "chicote"
    assert all(p["chicote"] is not None for p in datos_visor(escota)["pasos"])


def _nombres_visibles(img) -> list[str]:
    """Los nombres que quedan a la vista en la página de impresión, en el orden de la página."""
    with _servidor() as base, chrome() as navegador:
        contexto = navegador.new_context(viewport={"width": px(CELDA_MM[0]), "height": px(CELDA_MM[1])})
        try:
            pagina = contexto.new_page()
            pagina.goto(base + "index.html", wait_until="load")
            pagina.wait_for_function("window.impresionLista === true", timeout=30000)
            pagina.evaluate("t => window.dibujar(t)", trabajo(img))
            return pagina.evaluate(
                "() => [...document.querySelectorAll('.tag')].filter((e) => !e.hidden)"
                ".map((e) => e.textContent)")
        finally:
            contexto.close()


def _etiquetas_y_cuerdas(img) -> tuple[list[dict], list[tuple[float, float, float]]]:
    """Las etiquetas a la vista (su texto y su caja en px) y el eje de cada cuerda en pantalla, con el radio en px de
    la cuerda más gruesa, en la página de impresión."""
    with _servidor() as base, chrome() as navegador:
        contexto = navegador.new_context(viewport={"width": px(CELDA_MM[0]), "height": px(CELDA_MM[1])})
        try:
            pagina = contexto.new_page()
            pagina.goto(base + "index.html", wait_until="load")
            pagina.wait_for_function("window.impresionLista === true", timeout=30000)
            pagina.evaluate("t => window.dibujar(t)", trabajo(img))
            return pagina.evaluate("""() => {
                const e = window.escenaActual, ex = e.exportar(), pts = [];
                for (const c of ex.cuerdas) {
                  const a = e.proyectar({ x: c.espina[0], y: c.espina[1], z: c.espina[2] });
                  const b = e.proyectar({ x: c.espina[0] + c.radio, y: c.espina[1], z: c.espina[2] });
                  const r = Math.hypot(b.x - a.x, b.y - a.y);
                  for (let i = 0; i < c.espina.length; i += 3) {
                    const p = e.proyectar({ x: c.espina[i], y: c.espina[i + 1], z: c.espina[i + 2] });
                    pts.push([p.x, p.y, r]);
                  }
                }
                const tags = [...document.querySelectorAll('.tag')].filter((t) => !t.hidden).map((t) => {
                  const q = t.getBoundingClientRect();
                  return { texto: t.textContent, x0: q.left, x1: q.right, y0: q.top, y1: q.bottom };
                });
                return [tags, pts];
            }""")
        finally:
            contexto.close()


@pytest.mark.parametrize("n", [3, 4])
def test_en_el_prusik_ninguna_etiqueta_tapa_una_cuerda(con_chrome, modelos, n):
    """Gabriel, en el filtro 1 de los pasos 3 y 4 del prusik (21 dic): «la etiqueta estorba». El firme del cordino
    entra al encuadre junto al nudo, y ningún lugar alrededor de ese punto quedaba libre: «Cordino» tapaba el nudo.
    Ahora el nombre se busca también más afuera a lo largo del firme (`escena.js`, `firmeEn`)."""
    img = next(i for i in imagenes(modelos["prusik"]) if i.nombre == f"paso-{n}")
    tags, pts = _etiquetas_y_cuerdas(img)
    assert {t["texto"] for t in tags} == {"Gruesa", "Cordino"}
    for t in tags:
        tapa = [(x, y) for x, y, r in pts if t["x0"] - r < x < t["x1"] + r and t["y0"] - r < y < t["y1"] + r]
        assert tapa == [], t["texto"]


def test_en_medio_de_la_cuerda_las_imagenes_dicen_firme_dos_veces(con_chrome, en_medio):
    assert _nombres_visibles(imagenes(en_medio)[0]) == ["Firme", "Firme"]
    assert _nombres_visibles(imagenes(recta(False))[0]) == ["Firme", "Chicote"]
