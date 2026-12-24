"""El libro entero (T11, T12 y T13), armado con Edge en un solo PDF: cada parte cabe en sus páginas,
el PDF es accesible y solo lleva las fuentes del libro, y el texto corrido parte palabras en español.
Las imágenes de las fichas son de relleno: lo que se prueba es el armado."""
import re

import pytest
from PIL import Image

from nudos.construir import construir
from nudos.imprimir import CELDA_MM, imagenes, px
from nudos.ficha import html_ficha, qr_svg, texto_visible, url_visor
from nudos.libro import (CARTA_MM, EJEMPLO, LIBRO, PARTES, LibroError, con_sangrado, edge_con_particion,
                         leer_ediciones, leer_imprenta, libro, nudos_del_libro, paginas, revisar_pdf)
from nudos.spec import cargar


@pytest.fixture(scope="module")
def edge():
    try:
        with edge_con_particion():
            pass
    except (LibroError, Exception) as e:   # sin Edge o sin el diccionario
        pytest.skip(str(e))


def cuerda_de_relleno(carpeta, region=(0.0, 132.0, 205.0, 82.0)):
    """La cuerda de la portada, de relleno: un PNG transparente del tamaño de su región y su lote."""
    import json
    carpeta.mkdir(parents=True, exist_ok=True)
    ancho, alto = round(region[2] / 25.4 * 300), round(region[3] / 25.4 * 300)
    Image.new("RGBA", (ancho, alto), (0, 0, 0, 0)).save(carpeta / "portada-cuerda.png")
    (carpeta / "lote.json").write_text(json.dumps({"region": list(region), "ancho": ancho, "alto": alto,
                                                   "final": str(carpeta / "portada-cuerda.png")}), encoding="utf-8")
    return carpeta


def imagenes_de_relleno(carpeta):
    blanca = Image.new("RGB", (px(CELDA_MM[0]), px(CELDA_MM[1])), "white")
    for s in nudos_del_libro():
        impresion = carpeta / s.slug / "impresion"
        impresion.mkdir(parents=True)
        for n in ("error", "error-correcto", "terminado-frente", "terminado-reverso",
                  *(f"paso-{p.n}" for p in s.pasos)):
            blanca.save(impresion / f"{n}.png")
    return carpeta


@pytest.fixture(scope="module")
def armado(edge, tmp_path_factory):
    carpeta = tmp_path_factory.mktemp("libro")
    return libro(carpeta / "libro", imagenes_de_relleno(carpeta / "build"), cuerda_de_relleno(carpeta / "portada"))


@pytest.fixture(scope="module")
def hojas(armado):
    """El HTML de cada página, en orden."""
    return armado[0].with_suffix(".html").read_text(encoding="utf-8").split('<section class="pagina')[1:]


def test_el_libro_entero_sale_en_un_pdf_y_pasa_sus_comprobaciones(armado, hojas):
    import pikepdf
    ruta, version = armado
    assert version
    # La portada y el material inicial, 36 fichas de dos páginas, dos anexos y el colofón: par, para
    # imprimirlo por los dos lados sin que sobre una cara.
    assert len(hojas) == 5 + 2 * 36 + 2 + 1 == 80
    assert revisar_pdf(ruta, 80) == []
    with pikepdf.open(ruta) as pdf:
        s = leer_imprenta().sangrado
        for p in pdf.pages:
            corte, todo = [float(v) for v in p.TrimBox], [float(v) for v in p.mediabox]
            for k, mm in enumerate(CARTA_MM):
                assert corte[k + 2] - corte[k] == pytest.approx(mm / 25.4 * 72, abs=1)
                assert corte[k] - todo[k] == pytest.approx(s / 25.4 * 72, abs=0.01)
            assert list(p.CropBox) == list(p.TrimBox)


def test_cada_ficha_lleva_el_numero_que_da_el_indice_y_su_qr(hojas):
    from nudos.libro import PUBLICADOS
    publicados = PUBLICADOS.read_text(encoding="utf-8").split()
    folio = lambda h: re.findall(r'class="folio">(\d+)<', h)
    assert folio(hojas[0]) == []
    assert [folio(h) for h in hojas[1:]] == [[str(k)] for k in range(2, 81)]
    pags = paginas(nudos_del_libro())
    for s in nudos_del_libro():
        izq, der = hojas[pags[s.slug] - 1], hojas[pags[s.slug]]
        assert izq.startswith(" izq") and der.startswith(" der")
        assert f"<h1>{s.nombre}</h1>" in izq and "1 de 2" not in izq and "2 de 2" not in der
        assert s.slug in publicados and qr_svg(url_visor(s.slug)) in izq
        assert re.search(rf">{re.escape(s.nombre)}</span><span class=\"puntos\"></span>"
                         rf"<span class=\"p\">{pags[s.slug]}<", hojas[2]), s.slug


def test_el_colofon_lleva_la_edicion_su_fecha_el_sitio_y_los_cambios(hojas):
    ultima = " ".join(texto_visible("<section " + hojas[-1]).split())
    ed = leer_ediciones()[0]
    for parte in (ed.nombre, ed.fecha, "gaboelc.github.io/nudos-431", *ed.cambios):
        assert parte in ultima, parte
    assert ed.nombre in hojas[0]


def test_la_ficha_suelta_sigue_con_1_de_2():
    modelo = construir(cargar(EJEMPLO))
    suelta, del_libro = html_ficha(modelo), html_ficha(modelo, folio=20)
    assert "1 de 2" in suelta and "2 de 2" in suelta and 'class="folio"' not in suelta
    assert re.findall(r'class="folio">(\d+)<', del_libro) == ["20", "21"]


def test_las_llamadas_de_como_leer_una_ficha_tienen_su_estilo():
    # La clase la arma el código, y una limpieza la borró por parecer sin uso: tapaban el texto.
    css = (LIBRO / "inicio.css").read_text(encoding="utf-8")
    for donde in {p[2] for p in PARTES if p[2].endswith("-medio")}:
        assert f".llamada.en-{donde} {{" in css


def test_la_cuerda_de_la_portada_llega_al_borde_del_sangrado():
    assert con_sangrado([0.0, 132.0, 205.0, 82.0], 0) == [0.0, 132.0, 205.0, 82.0]
    x, y, ancho, alto = con_sangrado([0.0, 132.0, 205.0, 82.0], 3)
    assert x == pytest.approx(0) and x + ancho == pytest.approx(208)
    assert ancho / alto == pytest.approx(205 / 82) and y + alto / 2 == pytest.approx(176)
    assert con_sangrado([10.0, 20.0, 50.0, 40.0], 3) == [13.0, 23.0, 50.0, 40.0]


def test_lo_que_pide_la_imprenta_se_lee_de_un_solo_archivo(tmp_path):
    ruta = tmp_path / "libro.yaml"
    escribe = lambda s=3, r=19, c="sRGB", f="PDF": ruta.write_text(
        f"imprenta: {{sangrado_mm: {s}, resorte_mm: {r}, color: {c}, formato: {f}}}", encoding="utf-8")
    escribe(5, 21)
    assert (leer_imprenta(ruta).sangrado, leer_imprenta(ruta).resorte) == (5, 21)
    for mal in ({"c": "CMYK"}, {"f": "PDF/X-4"}, {"s": 40}, {"r": 5}):
        escribe(**mal)
        with pytest.raises(LibroError):
            leer_imprenta(ruta)


def test_una_edicion_sin_fecha_o_sin_cambios_no_pasa(tmp_path):
    ruta = tmp_path / "CHANGELOG.md"
    ruta.write_text("# R\n\n## Edición 2 · enero de 2027\n\n- Uno, que sigue\n  abajo.\n- Dos.\n\n"
                    "## Edición 1 · 2026\n\n- Tres.\n", encoding="utf-8")
    assert [(e.nombre, e.fecha, e.cambios) for e in leer_ediciones(ruta)] == [
        ("Edición 2", "enero de 2027", ("Uno, que sigue abajo.", "Dos.")), ("Edición 1", "2026", ("Tres.",))]
    for mal in ("# R\n", "## Edición 1\n- Uno.\n", "## Edición 1 · 2026\n"):
        ruta.write_text(mal, encoding="utf-8")
        with pytest.raises(LibroError):
            leer_ediciones(ruta)


def test_sin_las_imagenes_de_un_nudo_el_libro_dice_que_orden_correr(tmp_path):
    build = imagenes_de_relleno(tmp_path / "build")
    (build / "rizo" / "impresion" / "paso-2.png").unlink()
    with pytest.raises(LibroError, match="python -m nudos imprimir rizo$"):
        libro(tmp_path / "libro", build, cuerda_de_relleno(tmp_path / "portada"))


def test_la_revision_del_pdf_encuentra_una_letra_inventada_y_las_paginas_que_faltan(edge, tmp_path):
    # IBM Plex Mono no está cargada en 600: Edge la dibuja él mismo, como Type3.
    origen = tmp_path / "mal.html"
    origen.write_text('<!doctype html><html lang="es"><body><h1 style="font: 600 20pt monospace">'
                      'Hola</h1></body></html>', encoding="utf-8")
    destino = tmp_path / "mal.pdf"
    with edge_con_particion() as (ctx, _):
        pagina = ctx.new_page()
        pagina.goto(origen.as_uri())
        pagina.pdf(path=str(destino), tagged=True, outline=True)
    problemas = revisar_pdf(destino, 5)
    assert any("tiene 1 páginas" in p for p in problemas)
    assert any("no es del libro" in p for p in problemas)


def test_el_texto_corrido_parte_palabras_en_espanol(edge, tmp_path):
    # Una palabra larga en una columna angosta: sin partir, se sale en un solo renglón; partida,
    # ocupa varios.
    palabra = "extraordinariamente"
    origen = tmp_path / "partir.html"
    origen.write_text(f'<!doctype html><html lang="es"><body style="font: 12pt serif">'
                      f'<p id="a" style="width: 18mm; hyphens: auto">{palabra}</p>'
                      f'<p id="n" style="width: 18mm; hyphens: manual">{palabra}</p></body></html>',
                      encoding="utf-8")
    with edge_con_particion() as (ctx, _):
        pagina = ctx.new_page()
        pagina.goto(origen.as_uri())
        alto = pagina.evaluate("['a', 'n'].map(id => document.getElementById(id).offsetHeight)")
    assert alto[0] >= 2 * alto[1]


# --------------------------------------------------------------------------
# Dibujar con Blender a otro tamaño que la celda (sin Blender: se mira lo que se le pide).
# --------------------------------------------------------------------------
def test_dibujar_blender_dibuja_al_tamano_pedido(monkeypatch, tmp_path):
    from contextlib import contextmanager
    from nudos import blender, imprimir
    pedidos = []

    @contextmanager
    def nada(*a, **k):
        yield None

    monkeypatch.setattr(imprimir, "_servidor", nada)
    monkeypatch.setattr(imprimir, "chrome", nada)
    monkeypatch.setattr(imprimir, "_exportar", lambda nav, base, img, ancho, alto:
                        (pedidos.append(("exportar", ancho, alto)) or {}, None))
    monkeypatch.setattr(blender, "preparar", lambda escena, tmp, clave, aplastar: {})
    monkeypatch.setattr(blender, "renderizar", lambda trabajos, ancho, alto: pedidos.append(("blender", ancho, alto)))
    monkeypatch.setattr(blender, "componer", lambda render, nombres, ancho, alto: Image.new("RGB", (ancho, alto), "white"))
    img = next(i for i in imagenes(construir(cargar(EJEMPLO))) if i.nombre == "terminado-frente")
    ruta = imprimir.dibujar_blender([img], tmp_path, mm=(116.0, 128.0))[0]
    assert pedidos == [("exportar", 1370, 1512), ("blender", 1370, 1512)]
    with Image.open(ruta) as im:
        assert im.size == (1370, 1512) and round(im.info["dpi"][0]) == 300
    pedidos.clear()
    imprimir.dibujar_blender([img], tmp_path)
    assert pedidos[-1] == ("blender", px(CELDA_MM[0]), px(CELDA_MM[1]))


def test_sin_la_cuerda_de_la_portada_el_libro_dice_como_dibujarla(tmp_path):
    with pytest.raises(LibroError, match="python -m nudos portada"):
        libro(tmp_path / "libro", tmp_path, tmp_path / "portada")
    # Si lo último que se dibujó fue la prueba chica, tampoco.
    import json
    carpeta = cuerda_de_relleno(tmp_path / "portada")
    lote = json.loads((carpeta / "lote.json").read_text(encoding="utf-8"))
    lote["final"] = str(carpeta / "prueba-cuerda.png")
    (carpeta / "lote.json").write_text(json.dumps(lote), encoding="utf-8")
    with pytest.raises(LibroError, match="prueba chica"):
        libro(tmp_path / "libro", tmp_path, carpeta)
