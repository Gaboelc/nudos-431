"""La maqueta de las tarjetas del video (T22a): las secuencias de muestra, que la página lleve todo
adentro y que Edge la dibuje sin errores, con cada título de paso de los pilotos en dos líneas o menos."""
import io
import json
import re

import numpy as np
import pytest
from PIL import Image

from nudos import tarjetas as T
from nudos.imprimir import chrome
from nudos.spec import cargar

PILOTOS = ("as-de-guia", "amarre-cuadrado", "eslinga-de-andamio")


def test_la_muestra_horizontal_tiene_cada_tipo_de_tarjeta():
    tarjetas, saltos = T.horizontal(cargar("as-de-guia"), cargar("amarre-cuadrado"))
    tipos = {d["tipo"] for d in tarjetas}
    assert tipos == {"nombre", "materiales", "paso", "capitulo", "revisa", "error", "seguridad", "cierre"}
    assert {d.get("si", False) for d in tarjetas if d["tipo"] == "error"} == {True, False}
    assert any(d.get("mono") == "Otro error" for d in tarjetas)
    assert all(d["desde"] < d["hasta"] for d in tarjetas)
    # Los saltos van en orden y empiezan en 0.
    assert saltos[0] == ("Nombre", 0.0) and [t for _, t in saltos] == sorted(t for _, t in saltos)
    # Los capítulos con su color y su ícono.
    caps = [d for d in tarjetas if d["tipo"] == "capitulo"]
    assert {d["icono"] for d in caps} >= {"si", "no", "tienda"}
    cierre = next(d for d in tarjetas if d["tipo"] == "cierre")
    assert cierre["desde"] < cierre["golpe"] < cierre["final"] < cierre["hasta"]
    assert "As de guía español" in cierre["finales"][0]["texto"]


def test_la_muestra_vertical_tiene_los_subtitulos_en_orden():
    tarjetas, _ = T.vertical(cargar("as-de-guia"))
    sub = next(d for d in tarjetas if d["tipo"] == "subtitulos")
    ps = sub["palabras"]
    assert ps[0]["texto"] == "El" and all(p["desde"] < p["hasta"] for p in ps)
    assert all(a["hasta"] <= b["desde"] for a, b in zip(ps, ps[1:]))
    assert "Ya" in [p["texto"] for p in ps]
    # De a cuatro palabras como mucho, y cada frase empieza un trozo.
    from collections import Counter
    assert max(Counter(p["trozo"] for p in ps).values()) <= 4
    assert all(b["trozo"] == a["trozo"] + 1 for a, b in zip(ps, ps[1:]) if a["texto"].endswith("."))


def test_las_frases_de_la_seguridad():
    fs = T.frases("Uno dos tres. Cuatro cinco; seis: siete.", 1.0)
    assert [f["texto"] for f in fs] == ["Uno dos tres.", "Cuatro cinco;", "seis: siete."]
    assert fs[0]["desde"] == 1.0 and all(a["hasta"] == b["desde"] for a, b in zip(fs, fs[1:]))


def test_el_que_sigue_es_el_nudo_que_dice_la_voz_en_el_cierre():
    """27 dic: en cuatro nudos, la descripción de YouTube nombraba otro: el pescador doble decía «Pescador», que está dentro de su
    propio nombre, y no la vuelta de escota."""
    from dataclasses import replace

    from nudos import SPECS
    specs = {p.stem: cargar(p.stem) for p in SPECS.glob("*.yaml")}
    nombres = {s.nombre for s in specs.values()}
    sigue = {slug: T._siguiente(s) for slug, s in specs.items()}
    assert len(sigue) == 36
    for slug, n in sigue.items():
        assert n in nombres and n != specs[slug].nombre, (slug, n)
        assert re.search(rf" es (el |la )?{re.escape(n)}[.,]", specs[slug].video.cierre, re.I), (slug, n)
    assert (sigue["pescador-doble"], sigue["as-de-guia-espanol"], sigue["ballestrinque-doble"], sigue["adujado"]) == (
        "Vuelta de escota", "Silla de bombero", "Prusik", "Refuerzo de cabo")
    assert sigue["amarre-cuadrado"] == "Amarre diagonal"     # «el que necesitas es»
    # Un cierre que no lo dice, o que falta, se avisa con el nudo.
    s = specs["pescador-doble"]
    for cierre in ("Ya sabes hacer el pescador doble.", None):
        with pytest.raises(ValueError, match="pescador-doble: .*el que sigue es"):
            T._siguiente(replace(s, video=replace(s.video, cierre=cierre)))


def test_cada_paleta_tiene_todos_sus_colores_y_se_lee_bien():
    paletas = T.paletas()
    assert "sitio" in paletas and len(paletas) >= 5
    variables = set(paletas["sitio"]["css"])
    for clave, p in paletas.items():
        assert set(p["css"]) == variables, clave
        assert set(p["capitulos"]) == set(T.CAPITULOS_CON_COLOR), clave
        assert set(p["oscuros"]) <= set(T.CAPITULOS_CON_COLOR) and p["nombre"] and p["descripcion"]
        assert T.problemas_de_paleta(p) == [], clave


def test_una_paleta_que_no_se_lee_tiene_problemas():
    import copy
    p = copy.deepcopy(T.paletas()["sitio"])
    p["css"]["--tinta"] = "#c8c8c8"
    p["capitulos"]["errores"] = ["#ffd0d0", "#ffe0e0"]
    problemas = " ".join(T.problemas_de_paleta(p))
    assert "--tinta sobre el vidrio" in problemas and "capítulo errores" in problemas


def test_el_nombre_y_el_logo_del_grupo_van_en_el_nombre_y_en_el_cierre():
    assert T.GRUPO == "Grupo Guías y Scouts Huetares 431"
    for tarjetas in (T.horizontal(cargar("as-de-guia"), cargar("amarre-cuadrado"))[0], T.vertical(cargar("as-de-guia"))[0]):
        assert next(d for d in tarjetas if d["tipo"] == "nombre")["sub"] == T.GRUPO
        assert next(d for d in tarjetas if d["tipo"] == "cierre")["grupo"] == T.GRUPO
    assert T.LOGO.read_text(encoding="utf-8").lstrip().startswith("<?xml") and "<image" not in T.LOGO.read_text(encoding="utf-8")


def _maqueta(tmp_path, monkeypatch, slug="as-de-guia"):
    monkeypatch.setattr(T, "SALIDA", tmp_path)
    return T.maqueta(slug)


def test_la_maqueta_lleva_todo_adentro(tmp_path, monkeypatch):
    pagina = _maqueta(tmp_path, monkeypatch).read_text(encoding="utf-8")
    for marca in ("/*FUENTES*/", "/*TARJETAS_CSS*/", "/*LYGIA*/", "/*PALETAS*/", "/*TARJETAS_JS*/", "/*DATOS*/",
                  "__NOMBRE__"):
        assert marca not in pagina
    # Nada de afuera: ni guiones, ni hojas de estilo, ni fuentes por la red.
    assert not re.search(r"""(src|href)=["']https?:""", pagina) and "url(http" not in pagina
    assert "data:font/woff2;base64," in pagina and "window.lygia = { glsl }" in pagina
    assert "generative/snoise.glsl" in pagina
    # Las paletas y el logo del grupo, también adentro.
    assert "window.PALETAS = {" in pagina and "data:image/svg+xml;base64," in pagina


@pytest.fixture(scope="module")
def maqueta_en_edge(con_chrome, tmp_path_factory):
    import pytest as _pt
    mp = _pt.MonkeyPatch()
    carpeta = tmp_path_factory.mktemp("maqueta")
    mp.setattr(T, "SALIDA", carpeta)
    ruta = T.maqueta("as-de-guia")
    mp.undo()
    with chrome() as navegador:
        pagina = navegador.new_page(viewport={"width": 1400, "height": 1000})
        errores = []
        pagina.on("pageerror", lambda e: errores.append(str(e)))
        pagina.on("console", lambda m: errores.append(m.text) if m.type == "error" else None)
        pagina.goto(ruta.as_uri(), wait_until="load")
        pagina.wait_for_function("window.maqueta !== undefined", timeout=30000)
        yield pagina, errores


def test_la_maqueta_se_dibuja_sin_errores(maqueta_en_edge):
    pagina, errores = maqueta_en_edge
    datos = pagina.evaluate("DATOS")
    for formato in ("horizontal", "vertical"):
        for _, t in datos[formato]["saltos"]:
            pagina.evaluate(f"window.maqueta.ir({t + 1.2}, '{formato}')")
    # La tarjeta de capítulo dibuja su fondo de lygia en WebGL.
    pagina.evaluate("window.maqueta.ir(%f, 'horizontal')" % (datos["horizontal"]["saltos"][3][1] + 1.0))
    con_webgl = pagina.evaluate("!!document.querySelector('#horizontal .t-capitulo canvas').getContext('webgl')")
    assert errores == []
    assert con_webgl


def test_cada_paleta_se_dibuja_y_pone_sus_colores(maqueta_en_edge):
    pagina, errores = maqueta_en_edge
    paletas = T.paletas()
    datos = pagina.evaluate("DATOS")
    capitulo = datos["horizontal"]["saltos"][3][1] + 1.0
    cierre = datos["horizontal"]["saltos"][-1][1] + 2.0
    for clave, p in paletas.items():
        pagina.evaluate(f"window.maqueta.paleta('{clave}')")
        for t in (capitulo, cierre):
            pagina.evaluate(f"window.maqueta.ir({t}, 'horizontal')")
        tinta = pagina.evaluate("getComputedStyle(document.getElementById('horizontal')).getPropertyValue('--tinta').trim()")
        assert tinta == p["css"]["--tinta"], clave
    # En el cierre se ven el logo grande y el nombre del grupo.
    visto = pagina.evaluate("""() => { const c = document.querySelector('#horizontal .t-cierre');
        return [c.querySelector('.escudo-grupo').getBoundingClientRect().height > 50, c.querySelector('.grupo').textContent]; }""")
    assert visto == [True, T.GRUPO]
    pagina.evaluate(f"window.maqueta.paleta('{T.PALETA}')")
    assert errores == []


def test_la_paleta_de_los_videos_es_huetares(maqueta_en_edge):
    pagina, errores = maqueta_en_edge
    assert T.PALETA == "huetares" and pagina.evaluate("Tarjetas.PALETA") == T.PALETA
    tinta = pagina.evaluate("getComputedStyle(document.getElementById('horizontal')).getPropertyValue('--tinta').trim()")
    assert tinta == T.paletas()[T.PALETA]["css"]["--tinta"]
    # Sin el logo en la esquina (Gabriel, 28 nov): el logo solo va en el nombre y en el cierre.
    assert pagina.evaluate("document.querySelectorAll('#horizontal .capa > img').length") == 0
    assert errores == []


def test_cada_titulo_de_paso_cabe_en_dos_lineas(maqueta_en_edge):
    pagina, errores = maqueta_en_edge
    titulos = [p.titulo for slug in PILOTOS for p in cargar(slug).pasos]
    for formato in ("horizontal", "vertical"):
        pagina.evaluate(f"window.maqueta.ir({json.dumps(pagina.evaluate('DATOS')[formato]['saltos'][1][1] + 1.5)}, '{formato}')")
        lineas = pagina.evaluate("""([formato, titulos]) => {
            const e = document.querySelector(`#${formato} .t-paso .titulo`);
            const viejo = e.textContent;
            const out = titulos.map((t) => { e.textContent = t;
                return Math.round(e.offsetHeight / parseFloat(getComputedStyle(e).lineHeight)); });
            e.textContent = viejo;
            return out; }""", [formato, titulos])
        largos = [t for t, n in zip(titulos, lineas) if n > 2]
        assert largos == [], (formato, largos)
    assert errores == []


def test_el_llamado_del_reel_entra_con_la_escena_del_cierre_y_no_tapa_el_nudo(maqueta_en_edge, tmp_path, monkeypatch):
    """Gabriel, 4 dic: «¿QUEDÓ BIEN? / Video completo ↓» aparece cuando empieza la escena del cierre, antes que la tarjeta
    (que entra con el golpe), y queda hasta el final. Va a la derecha del logo: el nudo va entre la dirección y los subtítulos
    (montaje.AREA_CIERRE_*, desde el 47 % del alto), y arriba no lo tapa lo que ponen Instagram y YouTube."""
    from nudos import montaje as MO
    monkeypatch.setattr(T, "SALIDA", tmp_path)
    ruta = T.maqueta("ocho")
    # En el Edge de la maqueta, que tiene su Playwright abierto en todo el módulo: otro no se puede abrir en este proceso.
    pagina = maqueta_en_edge[0].context.browser.new_page(viewport={"width": 1400, "height": 1000})
    try:
        errores = []
        pagina.on("pageerror", lambda e: errores.append(str(e)))
        pagina.goto(ruta.as_uri(), wait_until="load")
        pagina.wait_for_function("window.maqueta !== undefined", timeout=30000)
        cierre = next(d for d in pagina.evaluate("DATOS")["vertical"]["tarjetas"] if d["tipo"] == "cierre")
        assert cierre["llamado"] == ["¿QUEDÓ BIEN?", "Video completo ↓"]

        def ver(t):
            pagina.evaluate(f"window.maqueta.ir({t}, 'vertical')")
            return pagina.evaluate("""() => {
                const e = document.querySelector('#vertical'), k = 1080 / e.getBoundingClientRect().width;
                const caja = (x) => { const r = x.getBoundingClientRect(), o = e.getBoundingClientRect();
                    return [(r.left - o.left) * k, (r.top - o.top) * k, (r.right - o.left) * k, (r.bottom - o.top) * k]; };
                const ll = e.querySelector('.llamado'), c = e.querySelector('.t-cierre');
                return {llamado: +getComputedStyle(ll).opacity, tarjeta: +getComputedStyle(c).opacity, caja: caja(ll),
                        textos: [...ll.children].map((x) => x.textContent.trim()),
                        otras: ['.escudo-grupo', '.grande', '.grupo', '.url'].map((s) => caja(c.querySelector(s)))}; }""")
        antes, entra, final = ver(cierre["desde"] - 0.05), ver(cierre["desde"] + 0.25), ver(cierre["hasta"] - 0.4)
        # En la página del video (llamado.js va aparte de tarjetas.js), igual: Edge lo dibuja con lo demás que se ve.
        ruta_v = tmp_path / "video.html"
        ruta_v.write_text(T.pagina_video(pagina.evaluate("DATOS")["vertical"]["tarjetas"], "vertical"), encoding="utf-8")
        video = maqueta_en_edge[0].context.browser.new_page(viewport={"width": 1080, "height": 1920})
        try:
            video.on("pageerror", lambda e: errores.append(str(e)))
            video.goto(ruta_v.as_uri(), wait_until="load")
            video.evaluate("() => window.listo")
            en_video = [video.evaluate("""(t) => { const c = window.cuadro(t), r = document.querySelector('.llamado')
                .getBoundingClientRect(); return [+getComputedStyle(document.querySelector('.llamado')).opacity,
                c !== null && c[1] <= r.top && c[3] >= r.bottom]; }""", t) for t in (cierre["desde"] - 0.05, cierre["hasta"] - 0.4)]
        finally:
            video.close()
    finally:
        pagina.close()
    assert errores == []
    assert en_video[0][0] == 0 and en_video[1] == [1, True], en_video
    assert antes["llamado"] == 0 and entra["tarjeta"] == 0 and entra["llamado"] > 0.5 and final["llamado"] == 1
    assert final["textos"] == cierre["llamado"]
    x0, y0, x1, y1 = final["caja"]
    nudo = min(a[1] for a in (MO.AREA_CIERRE_VERTICAL, MO.AREA_CIERRE_TABLA, MO.AREA_CIERRE_AMARRE, MO.AREA_CIERRE_CRUZ))
    assert y1 < nudo * 1920 and y0 > 0.12 * 1920 and x1 < 1080 - 64, final["caja"]
    for a0, b0, a1, b1 in final["otras"]:
        assert x0 >= a1 or x1 <= a0 or y0 >= b1 or y1 <= b0, (final["caja"], final["otras"])


# --- Las tarjetas del video, cuadro por cuadro (T22b) -------------------------------------------

def _tarjetas_de_prueba():
    return [
        {"tipo": "capitulo", "desde": 0.0, "hasta": 1.9, "titulo": "Lo que necesitas", "sub": "", "icono": "cuerda",
         "cap": "materiales"},
        {"tipo": "paso", "desde": 2.0, "hasta": 5.0, "n": 2, "total": 7, "titulo": "Haz una gaza pequeña"},
        {"tipo": "revisa", "desde": 6.0, "hasta": 9.0, "etiqueta": "La gaza no se cierra", "x": 600, "y": 400,
         "ruta": [[6.0, 600, 400], [9.0, 900, 500]]},
    ]


def test_la_pagina_del_video_lleva_todo_adentro():
    pagina = T.pagina_video(_tarjetas_de_prueba(), "horizontal")
    for marca in ("/*FUENTES*/", "/*TARJETAS_CSS*/", "/*LYGIA*/", "/*PALETAS*/", "/*TARJETAS_JS*/", "/*DATOS*/",
                  "/*MARGEN*/"):
        assert marca not in pagina
    assert "window.cuadro" in pagina and "solo-vidrio" in pagina


def _cierre(**mas):
    return {"tipo": "cierre", "desde": 10.0, "golpe": 11.1, "final": 12.7, "hasta": 16.0, "nombre": "Ocho",
            "url": "gaboelc.github.io/nudos-431/ocho/", "grupo": T.GRUPO, **mas}


def test_sin_llamado_la_pagina_y_la_huella_de_las_tarjetas_son_las_de_antes(tmp_path, monkeypatch):
    """El llamado del reel va aparte, en llamado.css y llamado.js: un video sin llamado (los pilotos, los largos) se dibuja
    con la página de antes y su huella no los lleva, así que el llamado no hace volver a dibujar sus tarjetas (la gestora,
    4 dic). Uno con llamado los lleva, y su huella cambia si cambian. (VERSION_VIDEO sí cambia la de todos.)"""
    import hashlib
    sin = _tarjetas_de_prueba() + [_cierre()]
    con = _tarjetas_de_prueba() + [_cierre(llamado=["¿QUEDÓ BIEN?", "Video completo ↓"])]
    args = ("vertical", (1080, 1920), 60, 960)
    # La huella de antes del llamado, parte por parte.
    h = hashlib.sha256()
    for parte in (T.VERSION_VIDEO, json.dumps(sin, sort_keys=True, ensure_ascii=False), "vertical", [1080, 1920], 60, 960,
                  (T.CARPETA / "tarjetas.css").read_bytes(), (T.CARPETA / "tarjetas.js").read_bytes(),
                  T.PALETAS.read_bytes(), T.LOGO.read_bytes(), T.PAGINA_VIDEO):
        h.update(parte if isinstance(parte, bytes) else json.dumps(parte, default=str).encode())
    assert T.huella_video(sin, *args) == h.hexdigest()[:16]
    antes = T.pagina_video(sin, "vertical"), T.huella_video(sin, *args)
    llamado = [p.read_text(encoding="utf-8") for p in (T.LLAMADO_CSS, T.LLAMADO_JS)]
    assert not any(x in antes[0] for x in llamado) and all(x in T.pagina_video(con, "vertical") for x in llamado)
    # Sin llamado, ni se leen: sin los archivos, lo mismo.
    monkeypatch.setattr(T, "LLAMADO_CSS", tmp_path / "no.css")
    monkeypatch.setattr(T, "LLAMADO_JS", tmp_path / "no.js")
    assert (T.pagina_video(sin, "vertical"), T.huella_video(sin, *args)) == antes
    with pytest.raises(OSError):
        T.huella_video(con, *args)
    # Con llamado, cada uno entra a la huella.
    for p in (tmp_path / "no.css", tmp_path / "no.js"):
        p.write_text("/* uno */", encoding="utf-8")
    huellas = {T.huella_video(con, *args)}
    for p in (tmp_path / "no.css", tmp_path / "no.js"):
        p.write_text("/* otro */", encoding="utf-8")
        huellas.add(T.huella_video(con, *args))
    assert len(huellas) == 3 and antes[1] not in huellas
    assert T.pagina_video(con, "vertical").count("/* otro */") == 2


def test_la_etiqueta_a_la_izquierda_solo_entra_donde_se_pide(monkeypatch, tmp_path):
    """26 dic, el rizo: la página y la huella de los demás son las de antes, y ni se leen sus archivos."""
    args = ("horizontal", (1920, 1080), 60, 960)
    sin = _tarjetas_de_prueba()
    con = [{**d, "izquierda": True} if d["tipo"] == "revisa" else d for d in sin]
    antes = T.pagina_video(sin, "horizontal"), T.huella_video(sin, *args)
    suyos = [p.read_text(encoding="utf-8") for p in (T.IZQUIERDA_CSS, T.IZQUIERDA_JS)]
    assert not any(x in antes[0] for x in suyos) and all(x in T.pagina_video(con, "horizontal") for x in suyos)
    huella = T.huella_video(con, *args)
    for nombre in ("IZQUIERDA_CSS", "IZQUIERDA_JS"):
        monkeypatch.setattr(T, nombre, tmp_path / nombre)
    assert (T.pagina_video(sin, "horizontal"), T.huella_video(sin, *args)) == antes
    for nombre in ("IZQUIERDA_CSS", "IZQUIERDA_JS"):
        (tmp_path / nombre).write_text("/* otro */", encoding="utf-8")
    assert T.huella_video(con, *args) not in (huella, antes[1])


def test_la_letra_del_cierre_solo_cambia_donde_el_nombre_no_cabe():
    """25 dic: la letra más chica va aparte de tarjetas.css; sin ella, la página y la huella son las de antes (la huella, parte por
    parte, en la prueba del llamado)."""
    from types import SimpleNamespace

    from nudos.montaje import _tarjeta_cierre_reel
    from nudos import SPECS
    args = ("horizontal", (1920, 1080), 60, 960)
    sin, con = [_cierre()], [_cierre(letra=156)]
    css = T.LETRA_CSS % 156
    assert css not in T.pagina_video(sin, "horizontal") and css in T.pagina_video(con, "horizontal")
    assert T.pagina_video(con, "horizontal").replace("\n" + css, "").replace(', "letra": 156', "") == T.pagina_video(sin, "horizontal")
    assert T.huella_video(sin, *args) != T.huella_video(con, *args)
    nombres = {cargar(p.stem).nombre for p in SPECS.glob("*.yaml")}
    assert {n for n, _ in T.LETRA_CIERRE} <= nombres and T.letra_cierre("Ocho", "horizontal") == {}
    # El reel la lleva.
    def reel(slug):
        return _tarjeta_cierre_reel(cargar(slug), SimpleNamespace(tarjeta={}), 1.0, 1.4, 6.0)
    assert reel("nudo-de-liberacion-rapida")["letra"] == 133 and "letra" not in reel("media-llave-y-dos-cotes")


def test_el_nombre_de_cada_nudo_cabe_en_el_cierre(maqueta_en_edge, tmp_path):
    """25 dic: «MEDIA LLAVE Y DOS COTES» llegaba al borde derecho del video. Los 36 van en un renglón y a 96 px del borde, y en el
    reel, en dos como mucho; la letra más chica la llevan solo los que con la de siempre no caben."""
    from nudos import SPECS

    def cabe(pagina, nombre, formato, mas):
        ruta = tmp_path / "cierre.html"
        ruta.write_text(T.pagina_video([_cierre(nombre=nombre, **mas)], formato), encoding="utf-8")
        pagina.goto(ruta.as_uri(), wait_until="load")
        pagina.evaluate("() => window.listo")
        derecha, renglones = pagina.evaluate("""() => {
            window.cuadro(14);
            const g = document.querySelector('.t-cierre .grande'), r = document.createRange(), cs = getComputedStyle(g);
            r.selectNodeContents(g);
            return [r.getBoundingClientRect().right, Math.round(g.offsetHeight / parseFloat(cs.lineHeight))]; }""")
        return derecha <= (1824 if formato == "horizontal" else 1016) and renglones <= (1 if formato == "horizontal" else 2)

    chicos = set()
    for formato, tam in (("horizontal", (1920, 1080)), ("vertical", (1080, 1920))):
        pagina = maqueta_en_edge[0].context.browser.new_page(viewport={"width": tam[0], "height": tam[1]})
        try:
            for ruta in sorted(SPECS.glob("*.yaml")):
                nombre = cargar(ruta.stem).nombre
                assert cabe(pagina, nombre, formato, T.letra_cierre(nombre, formato)), (nombre, formato)
                if not cabe(pagina, nombre, formato, {}):
                    chicos.add((nombre, formato))
        finally:
            pagina.close()
    assert chicos == set(T.LETRA_CIERRE)


def test_edge_dibuja_las_tarjetas_del_video_con_su_vidrio(con_chrome, tmp_path):
    from PIL import Image
    ruta = tmp_path / "tarjetas.html"
    ruta.write_text(T.pagina_video(_tarjetas_de_prueba(), "horizontal"), encoding="utf-8")
    cuadros = [(0, 1.2), (1, 3.5), (2, 5.6), (3, 7.0), (4, 8.5)]
    # En otro proceso, como en el video: la maqueta de las otras pruebas tiene su Playwright abierto.
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(1) as pool:
        idx, _ = pool.submit(T._trozo_video, (str(ruta), cuadros, [1920, 1080], 0.5, str(tmp_path))).result()
    # La de capítulo no es de vidrio; la del paso sí, y su forma va dentro de lo que se ve.
    assert idx[0] is not None and idx[0][2] is None
    assert idx[1] is not None and idx[1][2] is not None
    t = Image.open(tmp_path / "t000001.png")
    v = Image.open(tmp_path / "v000001.png")
    assert t.mode == "RGBA" and t.getchannel("A").getextrema()[0] == 0   # el fondo, transparente
    assert v.mode == "L" and v.getextrema()[1] == 255
    # Entre una tarjeta y otra no se ve nada.
    assert idx[2] is None
    # La ✓ sigue su punto: de (600, 400) a (900, 500) en px de CSS, a la mitad del cuadro.
    assert idx[4][0] > idx[3][0] + 50


# --- La 31: las tarjetas que no cambian se copian del cuadro anterior ---

def _dibujar(ruta, cuadros, carpeta, reusar):
    """`_trozo_video` en otro proceso, con su propio Edge, como en el video: la maqueta de las otras pruebas tiene su
    Playwright abierto."""
    from concurrent.futures import ProcessPoolExecutor
    carpeta.mkdir()
    with ProcessPoolExecutor(1) as pool:
        return pool.submit(T._trozo_video, (str(ruta), cuadros, [1920, 1080], 0.5, str(carpeta), reusar)).result()


def test_la_copia_espera_a_que_edge_dibuje_igual_dos_veces_la_pagina_repetida(tmp_path, monkeypatch):
    """Sin Edge, con una página de mentira que dice, por cuadro, si se ve algo, si la página es la del cuadro anterior
    y lo que Edge dibujaría. Se copia solo cuando Edge ya dibujó la página repetida dos veces seguidas con los mismos
    bytes (Gabriel, «Sí, así», 4 dic): el cuadro suelto de Edge no se copia, ni lo que sigue hasta que Edge vuelve a
    dibujar dos iguales; y lo que no se ve empieza de nuevo."""
    from contextlib import contextmanager

    from nudos import imprimir
    # i: (se ve, la página es la del cuadro anterior, lo que dibujaría Edge)
    guion = {0: (True, False, b"a"), 1: (True, False, b"b"),          # se mueve
             2: (True, True, b"b"),                                     # se repite y Edge la dibuja igual: segura
             3: (True, True, b"b"), 4: (True, True, b"b"),              # se copian
             5: (True, False, b"c"),                                    # se mueve
             6: (True, True, b"x"),                                     # se repite, pero Edge dibuja uno suelto
             7: (True, True, b"c"), 8: (True, True, b"c"),              # Edge otra vez como era: segura en el 8
             9: (True, True, b"c"),                                     # se copia
             10: (False, True, None),                                   # no se ve nada
             11: (True, True, b"c"), 12: (True, True, b"c"),            # aunque la página no cambie, empieza de nuevo
             13: (True, True, b"c"),                                    # se copia
             14: (True, False, b"c"),                                   # otra página, aunque Edge la dibuje igual
             15: (True, True, b"c"), 16: (True, True, b"c")}            # repetida una vez: segura; se copia
    visto = {}

    class Pagina:
        def goto(self, *a, **k):
            pass

        def evaluate(self, js, t=None):
            if "window.cuadro" in js:
                visto["t"] = t
                return [0, 0, 100, 50] if guion[t][0] else None
            if js == T.IGUAL_AL_ANTERIOR:
                return guion[t][1]
            return None if "vidrio(true)" in js else True

        def screenshot(self, **k):
            return guion[visto["t"]][2]

    class Contexto:
        def new_page(self):
            return Pagina()

        def close(self):
            pass

    class Navegador:
        def new_context(self, **k):
            return Contexto()

    @contextmanager
    def chrome(argumentos=()):
        assert argumentos == T.RASTER_VIDEO     # las tarjetas del video, sin rasterizar en la GPU
        yield Navegador()
    monkeypatch.setattr(imprimir, "chrome", chrome)
    cuadros = [(i, i) for i in sorted(guion)]
    for carpeta, reusar, copias in (("a", True, [3, 4, 9, 13, 16]), ("b", False, [])):
        (tmp_path / carpeta).mkdir()
        idx, copiados = T._trozo_video((str(tmp_path / "x.html"), cuadros, [1920, 1080], 0.5, str(tmp_path / carpeta),
                                        reusar))
        assert copiados == copias, carpeta
        assert idx == {i: (None if i == 10 else [0, 0, None]) for i in guion}
        dibujado = [(tmp_path / carpeta / f"t{i:06d}.png") for i in sorted(guion)]
        assert [p.read_bytes() if p.exists() else None for p in dibujado] == [guion[i][2] for i in sorted(guion)], carpeta


def test_las_tarjetas_del_video_se_dibujan_sin_la_gpu_y_con_su_version(monkeypatch):
    """Gabriel, «Sí, así» (4 dic): Edge dibuja las tarjetas del video sin rasterizar en la GPU, y VERSION_VIDEO pasa a «2»,
    porque cambian sus píxeles: las tarjetas de los videos hechos se vuelven a dibujar (con Edge; los cuadros de Blender
    no). Solo ahí: lo demás que dibuja Edge (el libro, las fichas, la maqueta) sigue como antes. Y `imprimir.chrome` le
    pasa a Edge lo suyo además de ARGUMENTOS_CHROME."""
    import inspect
    from contextlib import contextmanager

    import playwright.sync_api as pw

    from nudos import imprimir
    assert (T.RASTER_VIDEO, T.VERSION_VIDEO) == (("--disable-gpu-rasterization",), "2")
    assert not set(T.RASTER_VIDEO) & set(imprimir.ARGUMENTOS_CHROME)
    usos = [n for n, f in inspect.getmembers(T, inspect.isfunction) if "RASTER_VIDEO" in inspect.getsource(f)]
    assert usos == ["_trozo_video"]
    lanzados = []

    class Navegador:
        def close(self):
            pass

    class P:
        class chromium:  # noqa: N801
            @staticmethod
            def launch(args, **opciones):
                lanzados.append(args)
                return Navegador()

    @contextmanager
    def sync_playwright():
        yield P()
    monkeypatch.setattr(pw, "sync_playwright", sync_playwright)
    monkeypatch.setenv("NUDOS_CHROME", "edge.exe")
    for argumentos in ((), T.RASTER_VIDEO):
        with imprimir.chrome(*[argumentos] if argumentos else []):
            pass
    assert lanzados == [list(imprimir.ARGUMENTOS_CHROME), [*imprimir.ARGUMENTOS_CHROME, *T.RASTER_VIDEO]]
    # La versión entra en la huella de las tarjetas de todo video: al subirla, se vuelven a dibujar.
    args = (_tarjetas_de_prueba(), "vertical", (1080, 1920), 60, 960)
    antes = T.huella_video(*args)
    monkeypatch.setattr(T, "VERSION_VIDEO", "3")
    assert T.huella_video(*args) != antes


def test_las_tarjetas_que_no_cambian_se_copian_y_salen_como_las_dibuja_edge(con_chrome, maqueta_en_edge, tmp_path):
    """Una tarjeta de vidrio que entra, se queda quieta y sale, y un capítulo, cuyo fondo se mueve aunque la
    tarjeta ya esté quieta: la tarjeta que se copia es, byte a byte, la que Edge dibuja en ese cuadro; y del capítulo
    no se copia ninguna. La forma del vidrio Edge no la repite ni con la página quieta (de un cuadro al siguiente, 1
    nivel en unos pocos píxeles): la copiada es una de las suyas. (Lo que se mueve tampoco lo repite: dos corridas
    sin copiar difieren en unos 100 de 250 PNG. Medido el 1 dic.)

    Edge a veces dibuja un cuadro suelto de una tarjeta quieta unos niveles distinto (el 57, el 4 dic): se copia solo
    cuando Edge ya dibujó la página repetida dos veces seguidas con los mismos bytes, y si en la otra corrida Edge dibujó
    uno suelto, la copia es igual al de antes y al de después (Gabriel, «Sí, así», 4 dic). Se miran solo los cuadros que
    se copian: uno que todavía se mueve un poco puede salir igual al anterior en una corrida y distinto en otra (el 23)."""
    tarjetas = [{"tipo": "materiales", "desde": 0.0, "hasta": 3.0, "texto": "Una cuerda de 8 mm y un palo"},
                {"tipo": "capitulo", "desde": 3.5, "hasta": 6.0, "titulo": "El paso a paso", "sub": "", "icono": "pasos",
                 "cap": "pasos"}]
    ruta = tmp_path / "tarjetas.html"
    ruta.write_text(T.pagina_video(tarjetas, "horizontal"), encoding="utf-8")
    cuadros = [(i, round(i / 30, 6)) for i in range(181)]
    edge = maqueta_en_edge[0].context.browser
    (idx, copiados), (cada_una, ninguno) = (_dibujar(ruta, cuadros, tmp_path / c, r)
                                            for c, r in (("a", True), ("b", False)))
    assert idx == cada_una and ninguno == []
    assert 25 < len(copiados) < 80                                  # la tarjeta quieta, de 1,1 a 2,8 s
    nombres = sorted(p.name for p in (tmp_path / "b").glob("*.png"))
    assert nombres == sorted(p.name for p in (tmp_path / "a").glob("*.png"))
    assert any(n.startswith("v") for n in nombres)                  # con su vidrio

    def png(c, letra, i):
        r = tmp_path / c / f"{letra}{i:06d}.png"
        return r.read_bytes() if r.exists() else None
    # Cuáles se copian: los que repiten la página (lo dice la página, en el Edge de la maqueta) desde que Edge la dibujó
    # repetida dos veces seguidas con los mismos bytes en la corrida que copia; ni uno antes ni uno después.
    pagina = edge.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=0.5)
    try:
        pagina.goto(ruta.as_uri(), wait_until="load")
        pagina.evaluate("() => window.listo")
        repite = []
        for _, t in cuadros:
            se_ve = pagina.evaluate("(t) => window.cuadro(t)", t) is not None
            igual = pagina.evaluate(T.IGUAL_AL_ANTERIOR, t)
            repite.append(igual if se_ve else None)
    finally:
        pagina.close()
    esperados, segura = [], False
    for i, r in enumerate(repite):
        if r and segura:
            esperados.append(i)
        else:
            segura = bool(r) and png("a", "t", i) == png("a", "t", i - 1)
    assert copiados == esperados
    # Cada copia: igual a la anterior, y la que Edge dibuja en ese cuadro o, si ahí dibujó uno suelto, la de antes y la
    # de después. El vidrio, a un nivel del que dibujó Edge.
    for i in copiados:
        assert png("a", "t", i) == png("a", "t", i - 1) and png("a", "v", i) == png("a", "v", i - 1), i
        assert png("a", "t", i) == png("b", "t", i) or png("a", "t", i) == png("b", "t", i - 1) == png("b", "t", i + 1), i
        if png("b", "v", i) is not None:
            a_, b_ = (np.asarray(Image.open(io.BytesIO(png(c, "v", i))), dtype=int) for c in "ab")
            assert a_.shape == b_.shape and np.abs(a_ - b_).max() <= 1 and (a_ != b_).sum() < 100, i
    # El capítulo, ya quieto: su fondo sigue moviéndose, así que se dibuja cada cuadro.
    _, copiados = _dibujar(ruta, [(i, 5.0 + i / 30) for i in range(20)], tmp_path / "c", True)
    assert copiados == []
