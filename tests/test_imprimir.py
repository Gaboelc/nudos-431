"""Imágenes de impresión. Las pruebas que dibujan necesitan Chrome; sin él se saltan."""
import hashlib

import numpy as np
import pytest
from PIL import Image

from nudos import SPECS
from nudos.construir import construir
from nudos.exportar import datos_visor, girar, girar_encuadre
from nudos.imprimir import (CELDA_MM, PPP, _servidor, chrome, dibujar, espejo, imagenes, nombres,
                            px, trabajo)
from nudos.spec import Encuadre, cargar, desde_datos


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


def _lo_dibujado(imgs, puntos=None) -> list[dict]:
    """De cada imagen, lo que se ve en la página de impresión: las cajas de los nombres y de los números, los
    trazos de la flecha, con los puntos de su borde, y el eje de cada cuerda en pantalla con su radio en px. Con
    `puntos`, una lista de [x, y, z] del mundo por imagen, dónde caen en ella."""
    with _servidor() as base, chrome() as navegador:
        out = []
        for k, img in enumerate(imgs):
            contexto = navegador.new_context(viewport={"width": px(CELDA_MM[0]), "height": px(CELDA_MM[1])})
            pagina = contexto.new_page()
            pagina.goto(base + "index.html", wait_until="load")
            pagina.wait_for_function("window.impresionLista === true", timeout=30000)
            pagina.evaluate("t => window.dibujar(t)", trabajo(img))
            out.append(pagina.evaluate("""(puntos) => {
                const e = window.escenaActual, pts = [];
                const borde = document.querySelector(".flecha.borde"), trazo = [];
                if (borde && borde.getAttribute("visibility") === "visible") {
                  for (const m of borde.getAttribute("d").matchAll(/([-\\d.]+) ([-\\d.]+)/g)) trazo.push([+m[1], +m[2]]);
                }
                const pr = (x, y, z) => e.proyectar({ x, y, z });
                for (const c of e.exportar().cuerdas) {
                  const [x, y, z] = c.espina, a = pr(x, y, z), b = pr(x + c.radio, y, z), d = pr(x, y + c.radio, z);
                  const r = Math.max(Math.hypot(b.x - a.x, b.y - a.y), Math.hypot(d.x - a.x, d.y - a.y));
                  for (let i = 0; i < c.espina.length; i += 3) {
                    const p = pr(c.espina[i], c.espina[i + 1], c.espina[i + 2]);
                    pts.push([p.x, p.y, r]);
                  }
                }
                const cajas = (s) => [...document.querySelectorAll(s)].filter((t) => !t.hidden).map((t) => {
                  const q = t.getBoundingClientRect();
                  return { texto: t.textContent, nuevo: t.classList.contains("nuevo"),
                    x0: q.left, x1: q.right, y0: q.top, y1: q.bottom };
                });
                return { nombres: cajas(".tag"), numeros: cajas(".numero"), pts, trazo,
                  puntos: puntos.map((p) => { const q = pr(...p); return [q.x, q.y]; }),
                  flecha: [...document.querySelectorAll(".flecha")].filter((p) => p.getAttribute("visibility") === "visible").length };
            }""", [] if puntos is None else puntos[k]))
            contexto.close()
        return out


def test_en_el_prusik_nada_tapa_una_cuerda(con_chrome, modelos):
    """Gabriel, en el filtro 1 de los pasos 3 y 4 del prusik (21 dic): «la etiqueta estorba». El firme del cordino
    entra al encuadre junto al nudo, y ningún lugar alrededor de ese punto quedaba libre: «Cordino» tapaba el nudo.
    Ahora el nombre se busca también más lejos y a lo largo del firme (`escena.js`, `firmeEn`), y los números de las
    vueltas buscan su lugar igual. En los pasos y en el terminado, ninguna etiqueta tapa una cuerda ni otra etiqueta."""
    imgs = {i.nombre: i for i in imagenes(modelos["prusik"]) if not i.nombre.startswith("error")}
    ancho, alto = px(CELDA_MM[0]), px(CELDA_MM[1])
    # De cada lado de los tramos, las vueltas de afuera hacia adentro; la nueva, en ámbar.
    esperados = {"paso-2": "1 1", "paso-3": "1 2 2 1", "paso-4": "1 2 3 3 2 1"}
    for nombre, v in zip(imgs, _lo_dibujado(imgs.values())):
        assert {c["texto"] for c in v["nombres"]} == {"Gruesa", "Cordino"}, nombre
        cajas = v["nombres"] + v["numeros"]
        for c in cajas:
            assert c["x0"] >= 0 and c["y0"] >= 0 and c["x1"] <= ancho and c["y1"] <= alto, (nombre, c)
            tapa = [p for p in v["pts"] if c["x0"] < p[0] < c["x1"] and c["y0"] < p[1] < c["y1"]]
            assert tapa == [], (nombre, c["texto"])
        for i, a in enumerate(cajas):
            for b in cajas[:i]:
                assert (a["x1"] <= b["x0"] or b["x1"] <= a["x0"] or a["y1"] <= b["y0"] or b["y1"] <= a["y0"]), \
                    (nombre, a["texto"], b["texto"])
        numeros = sorted(v["numeros"], key=lambda c: c["x0"])
        assert " ".join(c["texto"] for c in numeros) == esperados.get(nombre, ""), nombre
        mayor = max((c["texto"] for c in numeros), default=None)
        assert all(c["nuevo"] == (c["texto"] == mayor) for c in numeros), nombre
        # Los cuatro trazos de la flecha: su borde, lo de detrás, lo de delante y la punta.
        assert v["flecha"] == (4 if nombre in esperados else 0), nombre


def test_la_flecha_del_prusik_no_tapa_por_donde_pasa_la_gaza(con_chrome, modelos):
    """La gestora, con el borrador de la ficha (21 dic): la flecha tapaba el centro del nudo, donde la gaza pasa por
    encima de los tramos (22 dic). Rodea la gruesa, sube por encima de ella y se queda lejos de los cruces del cordino
    consigo mismo y del medio de la gaza."""
    m = modelos["prusik"]
    imgs = {i.nombre: i for i in imagenes(m)}
    lista, lejos_de = [], []
    for r in m.pasos[1:]:
        lista.append(imgs[f"paso-{r.n}"])
        gruesa, cordino = (np.array(c["p"]).reshape(-1, 3) for c in lista[-1].escena["pasos"][r.n - 1]["cuerdas"])
        # Los cruces del cordino consigo mismo: sus dos pasadas están en la secuencia del cordino.
        paso = m.spec.pasos[r.n - 1]
        suyas = [t[:-1] for t in paso.secuencia[-paso.pasadas[1]:]]
        cruces = girar([r.cruces[e] for e in set(suyas) if suyas.count(e) == 2], m.spec.giro)
        en_medio = gruesa[np.argmin(np.abs(gruesa[:, 0]))]
        lejos_de.append([en_medio.tolist(), cordino[len(cordino) // 2].tolist()] + [[x, y, 0.8] for x, y in cruces])
    for img, v in zip(lista, _lo_dibujado(lista, lejos_de)):
        trazo, (gruesa, *otros) = np.array(v["trazo"]), v["puntos"]
        radio = min(r for _, _, r in v["pts"])
        # Rodea la gruesa: queda de los dos lados y casi toda por encima. En pantalla, y crece hacia abajo.
        sobre, bajo = gruesa[1] - trazo[:, 1].min(), trazo[:, 1].max() - gruesa[1]
        # Por debajo llega al borde de la gruesa, que mide 1,5 cordinos.
        assert sobre > 4 * bajo and bajo > 1.45 * radio, img.nombre
        for p in otros:
            assert np.hypot(*(trazo - p).T).min() > 2 * radio, (img.nombre, p)


def test_girar_es_exacto():
    X = np.array([[1.25, -3.5, 0.7], [0.1, 0.2, 0.3]])
    assert girar(X, 90).tolist() == [[3.5, 1.25, 0.7], [-0.2, 0.1, 0.3]]
    assert np.array_equal(girar(girar(X, 90), -90), X) and np.array_equal(girar(girar(X, 180), 180), X)
    assert girar_encuadre(Encuadre((-10.0, 5.0), (-28.0, 20.0)), 90) == Encuadre((-20.0, 28.0), (-10.0, 5.0))
    assert girar_encuadre(None, 90) is None


def test_el_prusik_va_girado_y_por_detras_tambien(modelos):
    """La gruesa atravesada delante de quien ata y los tramos hacia él (Gabriel, 21 dic: «Apruebo»), en todas las
    imágenes menos la del paso 1: ahí el anillo va por debajo de la gruesa, con la gaza hacia él y los tramos del otro
    lado (22 dic). Por detrás se voltea como una página: los tramos siguen hacia quien ata."""
    m = modelos["prusik"]
    assert m.spec.giro == 90
    for img in imagenes(m):
        gruesa, cordino = (np.array(c["p"]).reshape(-1, 3) for c in img.escena["pasos"][img.indice - 1]["cuerdas"])
        assert np.ptp(gruesa[:, 0]) > 60 and np.ptp(gruesa[:, 1]) < 6, img.nombre
        lado = 1 if img.nombre == "paso-1" else -1
        assert lado * cordino[0, 1] > 20 and lado * cordino[-1, 1] > 20, img.nombre
        assert cordino[:, 1].min() < -4, img.nombre           # la gaza, siempre hacia quien ata
    con = {i.nombre: "flecha" in i.escena["pasos"][i.indice - 1] for i in imagenes(m)}
    assert [n for n, v in con.items() if v] == ["paso-2", "paso-3", "paso-4"]


def test_los_demas_nudos_no_llevan_giro_ni_marcas(modelo_as_de_guia):
    """Sin los campos de la v2.2, lo que recibe la escena es lo de siempre."""
    for ruta in SPECS.glob("*.yaml"):
        s = cargar(ruta)
        con = bool(s.giro) or any(p.numeros or p.flecha for p in s.pasos)
        assert con == (s.slug == "prusik"), s.slug
    assert all(set(p) == {"n", "hl", "p"} for p in datos_visor(modelo_as_de_guia)["pasos"])


def test_en_medio_de_la_cuerda_las_imagenes_dicen_firme_dos_veces(con_chrome, en_medio):
    assert _nombres_visibles(imagenes(en_medio)[0]) == ["Firme", "Firme"]
    assert _nombres_visibles(imagenes(recta(False))[0]) == ["Firme", "Chicote"]
