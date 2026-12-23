"""El sitio: cada nudo con QR tiene su página y no se cuela nada de las fuentes."""
import dataclasses
import html
import json
import os
import re
import stat

import pytest

from nudos import exportar
from nudos import URL_BASE
from nudos.exportar import (EXTENSIONES, MARCA, SitioError, _limpiar, archivos_no_permitidos,
                            construir_sitio, datos_visor, leer_publicados, nudos_del_sitio)


@pytest.fixture(scope="module")
def sitio(tmp_path_factory, modelos):
    """El sitio con todos los nudos de publicados.txt, con los modelos de conftest.py: cada
    nudo se construye una sola vez en toda la corrida."""
    destino = tmp_path_factory.mktemp("sitio") / "sitio"
    return destino, construir_sitio(destino, modelos=[modelos[s] for s in leer_publicados()])


def test_cada_nudo_publicado_tiene_su_pagina(sitio):
    destino, slugs = sitio
    for slug in leer_publicados():
        assert slug in slugs
        assert (destino / slug / "index.html").is_file()


def test_falta_un_nudo_publicado(tmp_path, modelo_as_de_guia):
    with pytest.raises(SitioError, match="ballestrinque"):
        construir_sitio(tmp_path / "s", modelos=[modelo_as_de_guia],
                        publicados=["as-de-guia", "ballestrinque"])


def test_el_sitio_lleva_solo_los_nudos_publicados():
    # specs/ tiene más especificaciones: las que no están en la lista no salen en línea.
    assert nudos_del_sitio(["as-de-guia"]) == ["as-de-guia"]
    assert nudos_del_sitio() == sorted(leer_publicados())


def test_con_agrega_un_nudo_al_sitio_local():
    assert nudos_del_sitio(["as-de-guia"], con=["ballestrinque", "as-de-guia"]) == [
        "as-de-guia", "ballestrinque"]


def test_falta_la_especificacion_de_un_nudo_publicado():
    with pytest.raises(SitioError, match="no-existe"):
        nudos_del_sitio(["as-de-guia", "no-existe"])


def test_un_nudo_con_fallas_no_se_publica(tmp_path, modelo_as_de_guia):
    roto = dataclasses.replace(modelo_as_de_guia, fallas=["Paso 2: secuencia distinta"])
    with pytest.raises(SitioError, match="secuencia distinta"):
        construir_sitio(tmp_path / "s", modelos=[roto], publicados=[])
    assert not (tmp_path / "s").exists()


def test_el_sitio_no_tiene_imagenes_ni_archivos_extranos(sitio):
    destino, _ = sitio
    assert archivos_no_permitidos(destino) == []
    assert not any(p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
                   for p in destino.rglob("*"))
    assert ".png" not in EXTENSIONES


def test_no_borra_una_carpeta_que_no_es_un_sitio(tmp_path, modelo_as_de_guia):
    (tmp_path / "importante.txt").write_text("no me borres")
    with pytest.raises(SitioError, match="no la borro"):
        construir_sitio(tmp_path, modelos=[modelo_as_de_guia], publicados=[])
    assert (tmp_path / "importante.txt").exists()


def test_borra_un_sitio_anterior_con_carpetas_de_solo_lectura(tmp_path):
    destino = tmp_path / "sitio"
    vendor = destino / "recursos" / "vendor" / "fuentes"
    vendor.mkdir(parents=True)
    (destino / MARCA).write_text("")
    (vendor / "letra.woff2").write_bytes(b"x")
    for p in (vendor / "letra.woff2", vendor, vendor.parent):
        os.chmod(p, stat.S_IREAD)
    _limpiar(destino)
    assert destino.is_dir() and not any(destino.iterdir())


def test_la_pagina_trae_los_pasos_de_la_especificacion(sitio, modelo_as_de_guia):
    destino, _ = sitio
    pagina = (destino / "as-de-guia" / "index.html").read_text(encoding="utf-8")
    titulos = re.findall(r'<span class="t">([^<]+)</span>', pagina)
    assert titulos == [p.titulo for p in modelo_as_de_guia.spec.pasos]
    datos = json.loads(re.search(r'<script type="application/json" id="modelo">(.*?)</script>',
                                 pagina, re.S).group(1))
    assert [p["n"] for p in datos["pasos"]] == list(range(1, 8))
    assert f'href="{URL_BASE}as-de-guia/"' in pagina


def test_la_pagina_dice_lo_mismo_que_la_ficha_sobre_el_nudo(sitio, modelo_vuelta_de_escota):
    """Debajo de los pasos: para qué sirve, materiales, precauciones y alternativas, con el
    mismo texto de la especificación, y los otros nombres bajo el título."""
    destino, _ = sitio
    s = modelo_vuelta_de_escota.spec
    pagina = (destino / "vuelta-de-escota" / "index.html").read_text(encoding="utf-8")
    sobre = re.search(r'<section class="sobre".*?</section>', pagina, re.S).group(0)
    texto = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", sobre)).split())
    for parte in ["Sobre el nudo", "Para qué sirve", "Materiales", "Precauciones", "Alternativas",
                  s.usos, s.materiales, *s.precauciones, *(f"{a.nudo}. {a.cuando}" for a in s.alternativas)]:
        assert parte in texto, parte
    assert "Seguridad" not in texto   # la vuelta de escota no lleva
    assert "También se llama vuelta de escota simple." in pagina


def test_la_seguridad_va_en_la_pagina_cuando_la_hay(sitio, modelo_as_de_guia):
    destino, _ = sitio
    pagina = (destino / "as-de-guia" / "index.html").read_text(encoding="utf-8")
    assert '<div class="seguridad"><h3>Seguridad</h3>' in pagina
    assert html.escape(modelo_as_de_guia.spec.seguridad) in pagina


def test_las_rutas_de_la_pagina_existen(sitio):
    destino, _ = sitio
    pagina_dir = destino / "as-de-guia"
    pagina = (pagina_dir / "index.html").read_text(encoding="utf-8")
    for ruta in re.findall(r'(?:href|src)="(\.\./[^"]+)"', pagina):
        assert (pagina_dir / ruta).resolve().exists(), ruta
    escena = (destino / "recursos" / "escena.js").read_text(encoding="utf-8")
    for ruta in re.findall(r'from "(\./[^"]+)"', escena):
        assert (destino / "recursos" / ruta).exists(), ruta


def test_el_resaltado_cae_dentro_de_la_cuerda(modelo_as_de_guia):
    for paso in datos_visor(modelo_as_de_guia)["pasos"]:
        if paso["hl"] is not None:
            a, b = paso["hl"]
            assert 0 <= a < b <= 1


# --------------------------------------------------------------------------
# Las páginas en corrección (config/avisos.yaml)
# --------------------------------------------------------------------------
def test_una_pagina_en_correccion_lleva_el_aviso_y_no_los_pasos(tmp_path, modelo_as_de_guia, monkeypatch):
    """La dirección sigue funcionando, pero sin el visor, los pasos ni el video de una ficha que tiene un error."""
    avisos = tmp_path / "avisos.yaml"
    avisos.write_text("as-de-guia: No uses <esta> ficha.\n", encoding="utf-8")
    monkeypatch.setattr(exportar, "leer_avisos", lambda f=exportar.leer_avisos: f(avisos))
    exportar.construir_sitio(tmp_path / "sitio", [modelo_as_de_guia], publicados=["as-de-guia"])
    carpeta = tmp_path / "sitio" / "as-de-guia"
    pagina = (carpeta / "index.html").read_text(encoding="utf-8")
    assert "No uses &lt;esta&gt; ficha." in pagina and f"{exportar.URL_BASE}as-de-guia/" in pagina
    assert "visor.js" not in pagina and modelo_as_de_guia.spec.pasos[0].titulo not in pagina
    assert [p.name for p in carpeta.iterdir()] == ["index.html"]


def test_los_avisos_son_de_nudos_publicados():
    assert set(exportar.leer_avisos()) <= set(exportar.leer_publicados())
