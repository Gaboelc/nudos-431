"""El material inicial del libro (T11), armado con Edge: cabe en sus páginas, el PDF es
accesible y solo lleva las fuentes del libro, y el texto corrido parte palabras en español.
Las imágenes del nudo de ejemplo son de relleno: lo que se prueba es el armado."""
import pytest
from PIL import Image

from nudos.construir import construir
from nudos.imprimir import CELDA_MM, imagenes, px
from nudos.libro import EJEMPLO, PAGINAS_INICIO, LibroError, edge_con_particion, libro, revisar_pdf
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
                                                   "salida": str(carpeta / "portada-cuerda.png")}), encoding="utf-8")
    return carpeta


@pytest.fixture(scope="module")
def armado(edge, tmp_path_factory):
    carpeta = tmp_path_factory.mktemp("libro")
    impresion = carpeta / "impresion"
    impresion.mkdir()
    for img in imagenes(construir(cargar(EJEMPLO))):
        Image.new("RGB", (px(CELDA_MM[0]), px(CELDA_MM[1])), "white").save(impresion / f"{img.nombre}.png")
    return libro(carpeta / "libro", impresion, cuerda_de_relleno(carpeta / "portada"))


def test_el_material_inicial_y_los_anexos_pasan_sus_comprobaciones(armado):
    (inicio, anexos), version = armado
    assert version
    assert revisar_pdf(inicio, len(PAGINAS_INICIO)) == []
    assert revisar_pdf(anexos, 2) == []   # la Wak y la Tropa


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
    lote["salida"] = str(carpeta / "prueba-cuerda.png")
    (carpeta / "lote.json").write_text(json.dumps(lote), encoding="utf-8")
    with pytest.raises(LibroError, match="prueba chica"):
        libro(tmp_path / "libro", tmp_path, carpeta)
