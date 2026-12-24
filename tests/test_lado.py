"""El lado de la tarjeta del paso en los videos de los 33 (nudos/lado.py): las cuentas, la huella de los pilotos y, con Edge, la
tarjeta puesta en cada lado."""
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import lado as L
from nudos import montaje
from nudos import tarjetas as T
from nudos.armado import PILOTOS_HECHOS

CAJA = [96, 760, 1038, 1004]
CSS = (1920, 1080)
IZQ, DER = L.LADOS


def test_proyecta_como_el_montaje():
    c = {"pos": [3.0, -40.0, 30.0], "target": [1.0, 2.0, 0.0], "fov": 30.0, "aspecto": 16 / 9}
    P = np.array([[0.0, 0, 0], [5, 3, 1], [-8, 2, 0.5]])
    assert np.allclose(L.proyectar(c, P, CSS), [montaje._proyectar(c, p, CSS) for p in P])


def test_dentro_de_la_caja():
    assert L.dentro(np.array([[5.0, 5], [15, 5]]), [0, 0, 10, 10]).tolist() == [True, False]


def test_al_otro_lado_guarda_el_margen():
    assert L.al_otro(CAJA, IZQ, CSS) == CAJA and L.al_otro(CAJA, DER, CSS) == [882, 760, 1824, 1004]


def por(izquierda=None, derecha=None):
    libre = dict.fromkeys(L.CUENTAS, 0.0)
    return {IZQ: {**libre, **(izquierda or {})}, DER: {**libre, **(derecha or {})}}


def test_la_tarjeta_se_queda_donde_estaba_si_no_tapa():
    tapa_izq, tapa_der, nada = por({"resaltada": 5.0}), por(None, {"otra": 5.0}), por()
    assert L.elegir([nada, tapa_izq, nada, tapa_der, nada], [{"resaltada": 9.0}] * 5) == [IZQ, DER, DER, IZQ, IZQ]


def test_no_se_muda_si_no_gana_la_mitad_ni_encima_de_un_numero():
    assert L.elegir([por({"resaltada": 3.0}, {"resaltada": 2.0})], [{"resaltada": 3.0}]) == [IZQ]
    assert L.elegir([por({"otra": 4.0}, {"numeros": 1.0})], [{"resaltada": 0.0}]) == [IZQ]
    assert L.choca(CAJA, (1050, 900), 30) and not L.choca(CAJA, (1080, 900), 30) and L.choca(CAJA, (500, 900), 30)


def test_nunca_tapa_lo_resaltado_mas_que_la_de_siempre():
    pasos = [por({"resaltada": 5.0}), por({"resaltada": 2.2}, {"resaltada": 4.0})]
    assert L.elegir(pasos, [{"resaltada": 5.0}, {"resaltada": 2.2}]) == [DER, IZQ]


def test_las_muestras_del_palo_van_en_su_superficie_segun_el_area():
    grande = [0, 0, 0, 10, 0, 0, 0, 10, 0]
    chico = [20, 0, 0, 21, 0, 0, 20, 1, 0]
    P = L.muestras([{"pos": grande, "idx": [0, 1, 2]}, {"pos": chico, "idx": [0, 1, 2]}])
    assert np.allclose(P[:, 2], 0) and (P[:, 0] + P[:, 1] <= 21.001).all() and (P[:, 0] >= 20).mean() < 0.03
    assert len(L.muestras([])) == 0


def _pasos(**mas):
    return [{"tipo": "paso", "desde": 4.0 * i + 0.5, "hasta": 4.0 * i + 4.0, "n": i + 1, "total": 2, "titulo": t, **mas}
            for i, t in enumerate(("Pasa la punta por detrás de la cuerda larga", "Aprieta"))]


def _montaje(cajas_, monkeypatch, formato="previa"):
    """Dos pasos con la cuerda, resaltada, donde cae la tarjeta de siempre: abajo a la izquierda."""
    cam = {"pos": np.array([0.0, -0.01, 40.0]), "target": np.zeros(3), "fov": 30.0, "aspecto": 16 / 9}
    X = np.column_stack([np.linspace(-14, -8, 31), np.full(31, -7.0), np.zeros(31)])
    c = SimpleNamespace(camara=cam, X=X, resaltado=(0.0, 6.0), visible=None)
    monkeypatch.setattr("nudos.video.visto", lambda c, h: (c.X, np.arange(len(c.X)) * h))
    monkeypatch.setattr(L, "cajas", lambda *a: cajas_)
    ev = [SimpleNamespace(tipo="tarjeta", t=t["desde"] + montaje.CLIC, x=-0.35) for t in _pasos()]
    return SimpleNamespace(formato=formato, fps=30, h=0.2, cuadros=[c] * 240, tarjetas=_pasos(), eventos=ev)


def test_pone_el_lado_en_los_33_y_no_en_los_pilotos(monkeypatch, tmp_path):
    cajas_ = {"antes": [CAJA] * 2, "justa": [[96, 760, 700, 1004]] * 2}
    mo = _montaje(cajas_, monkeypatch)
    L.poner(SimpleNamespace(spec=SimpleNamespace(slug="ocho")), mo, [], tmp_path / "c.json")
    assert [t["lado"] for t in mo.tarjetas] == [DER, DER] and [e.x for e in mo.eventos] == [0.35, 0.35]
    for slug in PILOTOS_HECHOS:
        mo = _montaje(cajas_, monkeypatch)
        L.poner(SimpleNamespace(spec=SimpleNamespace(slug=slug)), mo, [], tmp_path / "c.json")
        assert mo.tarjetas == _pasos() and [e.x for e in mo.eventos] == [-0.35, -0.35]


def test_el_aire_cuenta_el_grueso_de_la_cuerda():
    xy, r = np.array([[13.0, 14.0], [50.0, 5.0]]), np.array([2.0, 2.0])
    assert L.al_aire(xy, r, [0, 0, 10, 10]) == 3.0 and L.al_aire(xy, r, [0, 0, 20, 20]) == -2.0


def test_el_rato_libre_mas_largo():
    assert L.rato([True, False, True, True, False, True, True]) == (2, 4) and L.rato([False] * 3) == (0, 0)


def _libres(**mas):
    """100 muestras (10 s) en cada lugar: todo tapado, salvo lo que se diga. «i», «d»: el lado; «24», «arriba»."""
    libres = {(e, arriba, baja): [False] * 100 for e in L.LADOS for arriba, baja in ((False, 0), (False, L.BAJA), (True, 0))}
    for k, (a, b) in mas.items():
        e = (IZQ if k[0] == "i" else DER, "arriba" in k, L.BAJA if "24" in k else 0)
        libres[e] = [a <= i < b for i in range(100)]
    return libres


@pytest.mark.parametrize("libres, sale", [
    (dict(i=(0, 60), i24=(0, 70)), (IZQ, False, L.BAJA, 0, 70)),          # baja y sale antes
    (dict(i=(0, 60), i24=(0, 60)), (IZQ, False, 0, 0, 60)),               # bajarla no le da más: no baja
    (dict(i=(0, 60), d=(0, 100)), (IZQ, False, 0, 0, 60)),                # salir antes cambia menos que mudarse
    (dict(i=(0, 40), d=(0, 100)), (DER, False, 0, 0, 100)),               # con menos de 4 s entera, se muda
    (dict(i=(20, 100), iarriba=(0, 100)), (IZQ, False, 0, 20, 100)),      # o espera un poco
    (dict(i=(30, 100), iarriba=(0, 100)), (IZQ, True, 0, 0, 100)),        # si espera mucho y arriba cabe todo el paso, arriba
    (dict(i=(40, 100), d=(35, 100)), (IZQ, False, 0, 40, 100)),           # no se muda por medio segundo
    (dict(i=(55, 100), d=(50, 100)), (DER, False, 0, 50, 100)),           # salvo que aquí no llegue a los 4 s
    (dict(i=(50, 100), d=(30, 100)), (DER, False, 0, 30, 100)),           # por dos y medio, sí
    (dict(i=(80, 100), iarriba=(0, 100)), (IZQ, True, 0, 0, 100)),        # o va arriba
])
def test_el_arreglo_que_menos_cambia(libres, sale):
    assert tuple(L.arreglo(_libres(**libres), IZQ).values()) == sale


def test_sin_cuatro_segundos_enteros_no_hay_arreglo():
    assert L.arreglo(_libres(i24=(0, 49)), IZQ) is None and L.arreglo(_libres(i24=(0, 50)), IZQ) is not None
    # Un paso corto que cabe entero en otro lugar sí se arregla.
    corto = {k: [k[0] == DER] * 30 for k in _libres()}
    assert L.arreglo(corto, IZQ)["lado"] == DER


def _cuerda_que_llega(monkeypatch, formato="previa", desde_s=7.0):
    """Un paso de 10 s en que la cuerda, lejos, llega a los `desde_s` a los dos lados y arriba."""
    justa = [64, 230, 700, 340] if formato.endswith("vertical") else [96, 760, 700, 1004]
    mo = _montaje({"antes": [CAJA], "justa": [justa]}, monkeypatch, formato)
    lejos, cam = mo.cuadros[0], mo.cuadros[0].camara
    lejos.X = np.array([[0.0, 0, 0], [0.5, 0, 0]])
    x = np.linspace(-17, 17, 60)
    X = np.vstack([np.column_stack([x, np.full(60, y), np.zeros(60)]) for y in (-7.0, 7.0)])
    cerca = SimpleNamespace(camara=cam, X=X, resaltado=None, visible=None)
    mo.tarjetas = [{**_pasos()[0], "desde": 0.0, "hasta": 10.0}]
    mo.eventos = [SimpleNamespace(tipo="tarjeta", t=montaje.CLIC, x=-0.35)]
    mo.cuadros = [lejos if i < desde_s * 30 else cerca for i in range(300)]
    return mo


def test_la_tarjeta_sale_antes_de_que_la_cuerda_la_toque(monkeypatch, tmp_path):
    libre = SimpleNamespace(spec=SimpleNamespace(slug="ocho"))
    mo = _cuerda_que_llega(monkeypatch)
    L.poner(libre, mo, [], tmp_path / "c.json")
    t = mo.tarjetas[0]
    assert t["lado"] == IZQ and t["desde"] == 0.0 and t["hasta"] == pytest.approx(7.0) and "baja" not in t
    assert mo.eventos[0].t == pytest.approx(montaje.CLIC)
    # Si llega muy pronto, no se fuerza: queda como estaba y se avisa.
    mo, avisos = _cuerda_que_llega(monkeypatch, desde_s=3.0), []
    L.poner(libre, mo, [], tmp_path / "c.json", aviso=avisos.append)
    assert (mo.tarjetas[0]["desde"], mo.tarjetas[0]["hasta"]) == (0.0, 10.0) and "paso 1" in avisos[0]


def test_en_el_nudo_aguja_la_tarjeta_se_aparta_del_firme_que_solo_se_dibuja(monkeypatch, tmp_path):
    """El firme de más llega a la tarjeta a los 7 s; la cuerda atada, nunca. En los demás nudos solo cuenta la atada."""
    def cuerda(c, h):
        X = np.asarray(c.X if c.firme is None else np.vstack([c.firme, c.X]), float)
        return X, np.arange(len(X)) * h

    def pon(slug):
        mo = _cuerda_que_llega(monkeypatch)
        lejos, cerca = mo.cuadros[0], mo.cuadros[-1]
        lejos.firme, cerca.firme, cerca.X = None, cerca.X, lejos.X
        monkeypatch.setattr("nudos.video.dibujada", cuerda)
        L.poner(SimpleNamespace(spec=SimpleNamespace(slug=slug)), mo, [], tmp_path / "c.json")
        return mo.tarjetas[0]["hasta"]

    assert pon("nudo-aguja") == pytest.approx(7.0)
    assert pon("ocho") == 10.0


def test_el_sonido_entra_con_la_tarjeta(monkeypatch, tmp_path):
    mo = _cuerda_que_llega(monkeypatch, desde_s=3.0)
    mo.cuadros.reverse()                                  # ahora la cuerda está cerca hasta los 7 s... y se va
    mo.cuadros = mo.cuadros[90:] + mo.cuadros[-1:] * 90   # hasta los 4 s
    L.poner(SimpleNamespace(spec=SimpleNamespace(slug="ocho")), mo, [], tmp_path / "c.json")
    t = mo.tarjetas[0]
    assert t["desde"] == pytest.approx(4.0) and t["hasta"] == 10.0 and mo.eventos[0].t == pytest.approx(4.0 + montaje.CLIC)


def _en_el_reel(monkeypatch, tmp_path, desde_s, slug="ocho"):
    mo, avisos = _cuerda_que_llega(monkeypatch, "previa-vertical", desde_s), []
    L.poner(SimpleNamespace(spec=SimpleNamespace(slug=slug)), mo, [], tmp_path / "c.json", aviso=avisos.append)
    return mo.tarjetas[0], avisos


def test_en_el_reel_la_tarjeta_va_chica_y_no_baja_ni_sube(monkeypatch, tmp_path):
    t, _ = _en_el_reel(monkeypatch, tmp_path, 7.0)
    assert t["chica"] and t["hasta"] == pytest.approx(7.0) and not {"baja", "arriba"} & set(t)
    # Con menos de 4 s entera, se queda todo el paso, como pidió la gestora.
    t, avisos = _en_el_reel(monkeypatch, tmp_path, 3.0)
    assert t["chica"] and (t["desde"], t["hasta"]) == (0.0, 10.0) and avisos
    assert "chica" not in _en_el_reel(monkeypatch, tmp_path, 7.0, PILOTOS_HECHOS[0])[0]


def test_con_un_solo_valor_el_reel_vuelve_a_como_estaba(monkeypatch, tmp_path):
    assert L.abajo_en_el_reel("ocho") == L.NUDO_ABAJO and not any(map(L.abajo_en_el_reel, PILOTOS_HECHOS))
    monkeypatch.setattr(L, "REEL_CHICA", False)
    t, _ = _en_el_reel(monkeypatch, tmp_path, 7.0)
    assert t == {**_pasos()[0], "desde": 0.0, "hasta": 10.0, "lado": t["lado"]} and L.abajo_en_el_reel("ocho") == 0


def test_bajar_la_camara_corre_lo_que_mira_sin_girarla():
    c, css = {"pos": np.array([3.0, -40.0, 30.0]), "target": np.array([1.0, 2.0, 0.0]), "fov": 30.0, "aspecto": 9 / 16, "d": 1}, (1080, 1920)
    d = L.bajar(c, 50, css)
    P = np.array([[1.0, 2.0, 0.0]])
    assert np.allclose(L.proyectar(d, P, css) - L.proyectar(c, P, css), [[0, 50]])
    assert np.allclose(d["pos"] - d["target"], c["pos"] - c["target"]) and d["d"] == 1


def test_las_cajas_se_miden_una_vez_y_otra_si_cambia_un_titulo(monkeypatch, tmp_path):
    veces = []
    monkeypatch.setattr(L, "_medir_cajas", lambda ts, f, css: veces.append(f) or {"antes": [CAJA], "justa": [CAJA]})
    r, ts = tmp_path / "sub" / "c.json", _pasos()
    for _ in range(2):
        L.cajas(ts, "horizontal", CSS, r)
        L.cajas(ts, "vertical", (1080, 1920), r)
    assert veces == ["horizontal", "vertical"]
    # Los tiempos no la cambian; el título, sí.
    L.cajas([{**t, "desde": t["desde"] + 1} for t in ts], "horizontal", CSS, r)
    assert len(veces) == 2
    L.cajas([{**ts[0], "titulo": "Otro"}, ts[1]], "horizontal", CSS, r)
    assert len(veces) == 3


def test_sin_lado_la_pagina_y_la_huella_son_las_de_antes(tmp_path, monkeypatch):
    """Los pilotos no llevan «lado»: su página y su huella no leen lado.css ni lado.js (la huella de antes, parte por parte, la
    comprueba test_tarjetas). Con «lado», entran las dos cosas."""
    args = ("horizontal", (3840, 2160), 60, 480)
    sin, con = _pasos(), _pasos(lado=DER)
    archivos = [p.read_text(encoding="utf-8") for p in (T.LADO_CSS, T.LADO_JS)]
    antes = T.pagina_video(sin, "horizontal"), T.huella_video(sin, *args)
    assert not any(x in antes[0] for x in archivos) and all(x in T.pagina_video(con, "horizontal") for x in archivos)
    huella = T.huella_video(con, *args)
    for nombre in ("LADO_CSS", "LADO_JS"):
        (tmp_path / nombre).write_text("/* otro */", encoding="utf-8")
        monkeypatch.setattr(T, nombre, tmp_path / nombre)
    assert (T.pagina_video(sin, "horizontal"), T.huella_video(sin, *args)) == antes
    assert T.huella_video(con, *args) != huella


def test_edge_pone_la_del_reel_en_un_renglon(con_chrome):
    from nudos.imprimir import chrome
    medir = """(t) => { window.cuadro(t); const q = document.querySelector(".t-paso"), b = q.getBoundingClientRect();
      return [b.left, b.top, b.right, b.bottom, q.querySelector(".de").offsetHeight]; }"""
    with chrome() as nav:
        pg = nav.new_page(viewport={"width": 1080, "height": 1920})
        pg.set_content(T.pagina_video(_pasos(lado=DER, chica=True), "vertical"), wait_until="load")
        pg.evaluate("() => window.listo")
        x0, y0, x1, y1, de = pg.evaluate(medir, 6.3)       # «Aprieta»; el otro título ocupa dos renglones
    assert abs(1080 - x1 - 64) < 1 and x0 > 64 and abs(y0 - 230) < 1 and y1 - y0 < 120 and de == 0


@pytest.mark.parametrize("formato, css, margen, y", [("horizontal", CSS, 96, "bottom"), ("vertical", (1080, 1920), 64, "top")])
def test_edge_ajusta_la_tarjeta_y_la_pone_en_su_lado(con_chrome, formato, css, margen, y):
    """El título guarda sus renglones y su tamaño; la tarjeta mide lo que su texto, con el mismo margen a cada lado y a la misma
    altura que la de siempre. En el reel sigue arriba, lejos de los botones."""
    medir = """(t) => { window.cuadro(t); const q = document.querySelector(".t-paso"), r = document.createRange();
      r.selectNodeContents(q.querySelector(".titulo")); const b = q.getBoundingClientRect(), xs = [...r.getClientRects()];
      return { left: b.left, right: b.right, top: b.top, bottom: b.bottom, renglones: new Set(xs.map((c) => Math.round(c.top))).size,
               sobra: b.right - Math.max(...xs.map((c) => c.right)), avance: q.querySelector(".avance").scrollWidth }; }"""
    from nudos.imprimir import chrome
    out = {}
    with chrome() as nav:
        for lado in (None, *L.LADOS):
            pg = nav.new_page(viewport={"width": css[0], "height": css[1]})
            pg.set_content(T.pagina_video(_pasos(**({"lado": lado} if lado else {})), formato), wait_until="load")
            pg.evaluate("() => window.listo")
            out[lado] = [pg.evaluate(medir, t) for t in (2.3, 6.3)]
    for i in range(2):
        antes, izq, der = (out[k][i] for k in (None, *L.LADOS))
        for q in (izq, der):
            assert q["renglones"] == antes["renglones"] and abs(q[y] - antes[y]) < 1
            assert q["right"] - q["left"] <= antes["right"] - antes["left"] + 2       # el redondeo
        assert abs(izq["left"] - margen) < 1 and abs(css[0] - der["right"] - margen) < 1
        assert abs((izq["right"] - izq["left"]) - (der["right"] - der["left"])) < 1
    assert out[None][0]["renglones"] == 2 and out[IZQ][0]["sobra"] < 45     # el de dos renglones ya no lleva vidrio vacío
    if formato == "vertical":
        assert all(q["bottom"] < 0.25 * css[1] for q in out[DER])


def test_edge_baja_la_tarjeta_y_la_pone_arriba(con_chrome):
    """`baja` y `arriba` la corren sin cambiarle el tamaño, como la calcula nudos/lado.sin_roce."""
    from nudos.imprimir import chrome
    medir = "(t) => { window.cuadro(t); const b = document.querySelector('.t-paso').getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; }"
    cs = []
    with chrome() as nav:
        for mas in ({}, {"baja": L.BAJA}, {"arriba": True}):
            pg = nav.new_page(viewport={"width": CSS[0], "height": CSS[1]})
            pg.set_content(T.pagina_video(_pasos(lado=IZQ, **mas), "horizontal"), wait_until="load")
            pg.evaluate("() => window.listo")
            cs.append(pg.evaluate(medir, 2.3))
    (x0, y0, x1, y1), baja, arriba = cs
    assert np.allclose(baja, [x0, y0 + L.BAJA, x1, y1 + L.BAJA], atol=1) and np.allclose(arriba, [x0, CSS[1] - y1, x1, CSS[1] - y0], atol=1)
