"""El material inicial del libro (T11), armado con Edge: cabe en sus páginas, el PDF es
accesible y solo lleva las fuentes del libro, y el texto corrido parte palabras en español.
Las imágenes del nudo de ejemplo son de relleno: lo que se prueba es el armado."""
import pytest
from PIL import Image

from nudos.construir import construir
from nudos.imprimir import CELDA_MM, imagenes, px
from nudos.libro import (EJEMPLO, PAGINAS_INICIO, LibroError, edge_con_particion, libro,
                         revisar_pdf)
from nudos.spec import cargar


@pytest.fixture(scope="module")
def edge():
    try:
        with edge_con_particion():
            pass
    except (LibroError, Exception) as e:   # sin Edge o sin el diccionario
        pytest.skip(str(e))


@pytest.fixture(scope="module")
def armado(edge, tmp_path_factory):
    carpeta = tmp_path_factory.mktemp("libro")
    impresion = carpeta / "impresion"
    impresion.mkdir()
    for img in imagenes(construir(cargar(EJEMPLO))):
        Image.new("RGB", (px(CELDA_MM[0]), px(CELDA_MM[1])), "white").save(impresion / f"{img.nombre}.png")
    return libro(carpeta / "libro", impresion)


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
