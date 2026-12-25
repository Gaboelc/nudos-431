"""La cabeza de turco en el video y en el reel: el paso que la levanta en un anillo, el corte de sus extremos y lo que se ve desde
ahí (nudos/anillo_en_video.py). Sin el motor: en los pasos 2 a 5 la cuerda va por su guía (nudos/guia_turco.py), para que la cámara
haga lo mismo que en el video."""
import json
import math
from concurrent.futures import Future
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import animar as an
from nudos import anillo_en_video as AV
from nudos import guia_turco
from nudos import guion as G
from nudos import montaje as M
from nudos import video as V
from nudos.musica import cancion_de

N = 6


@pytest.fixture(scope="module")
def montado(turco_del_video):
    """El modelo, sus poses y sus dos montajes, con voces estimadas."""
    m = turco_del_video
    P = {p.n: p for p in V.poses_de(m)}
    tramos = []
    for n in range(2, N):
        g = guia_turco.guia(P[n - 1], P[n])
        tramos.append(V.Tramo(n, g.modo, [c.G for c in g.guia], dict(g.fases), [], {}))
    tramos.append(AV.tramo(m))
    partes, reel = G.partes(m.spec), G.reel(m.spec, por_que=True)
    return SimpleNamespace(
        modelo=m, P=P, h=m.pasos[-1].h, video=M.montar(m, tramos, "horizontal", M.voces_estimadas(partes), partes),
        reel=M.montar_reel(m, tramos, "vertical", M.voces_estimadas(reel)))


@pytest.fixture(params=["video", "reel"])
def mo(request, montado):
    return getattr(montado, request.param)


def _plano(mo, tipo):
    return next(p for p in mo.planos if p.tipo == tipo)


def _dicho(mo, n=N):
    return next(d for d in mo.dichos if d.clave == f"paso-{n}")


def _lejos(c) -> float:
    return float(np.linalg.norm(np.subtract(c.camara["pos"], c.camara["target"])))


def _polar(c) -> float:
    return math.degrees(math.acos((c.camara["pos"][2] - c.camara["target"][2]) / _lejos(c)))


def _en_pantalla(c, X, css) -> np.ndarray:
    from nudos.lado import proyectar
    return proyectar(c.camara, np.asarray(X, float), css)


def test_los_seis_pasos_tienen_su_tarjeta_y_su_voz(mo):
    assert [(t["n"], t["total"]) for t in mo.tarjetas if t["tipo"] == "paso"] == [(n, N) for n in range(1, N + 1)]
    assert [d.clave for d in mo.dichos if d.clave.startswith("paso-")] == [f"paso-{n}" for n in range(1, N + 1)]


def test_el_corte_deja_el_anillo_de_la_ficha_sin_puntas(montado, mo):
    """Hasta el corte de toma, la cuerda entera, con sus dos extremos y su cinta; desde ahí hasta el final, el anillo de la ficha,
    con las puntas recién cortadas."""
    pasos, corte = _plano(mo, "pasos"), _plano(mo, "corte")
    ficha = AV.cortada(montado.modelo).X
    assert pasos.hasta == corte.desde
    antes = mo.cuadros[corte.desde - 1]
    assert np.array_equal(antes.X, AV.tramo(montado.modelo).X[-1]) and antes.cinta
    for c in mo.cuadros[corte.desde:corte.hasta]:
        assert c.paso == N and np.array_equal(c.X, ficha) and not c.cinta
    assert (corte.hasta - corte.desde) / mo.fps >= M.CORTADO - cancion_de(mo.slug).pulso / 2 - 0.02     # se alcanza a ver
    for c in mo.cuadros:
        if c.capitulo in ("apertura", "verificacion", "seguridad", "cierre"):
            assert np.array_equal(c.X, ficha) and not c.cinta, c.capitulo
    # El corte no cambia el anillo de lugar ni de lado: solo quita lo que sobra, y nada se corre medio grueso.
    cerca = np.linalg.norm(antes.X[:, None, :2] - ficha[None, ::40, :2], axis=2).min(axis=0)
    assert cerca.max() < 0.5


def test_en_el_video_se_levanta_se_ajusta_y_se_corta_con_las_palabras(montado):
    mo, d = montado.video, _dicho(montado.video)
    dichas = {p.texto.strip(" .,").lower(): d.t + p.inicio for p in reversed(d.locucion.palabras)}
    X = np.array([c.X for c in mo.cuadros[int(d.t * mo.fps):_plano(mo, "corte").desde]])
    se_mueve = np.abs(np.diff(X, axis=0)).max(axis=(1, 2)) > 1e-6
    t = d.t + np.flatnonzero(se_mueve) / mo.fps
    assert 0.3 < t[0] - dichas["mete"] < 0.9
    ajusta = t[int(np.argmax(np.diff(t))) + 1]                               # después de esperar, lo primero que se mueve
    assert abs(ajusta - dichas["ajústalo"]) < 0.3
    corte = _plano(mo, "corte").desde / mo.fps
    assert corte >= dichas["corta"] and corte >= t[-1] + 0.2
    assert corte < d.fin


def test_en_el_reel_se_levanta_de_seguido_y_despues_se_corta(montado):
    mo, d = montado.reel, _dicho(montado.reel)
    corte = _plano(mo, "corte").desde
    X = np.array([c.X for c in mo.cuadros[int(d.t * mo.fps):corte]])
    se_mueve = np.flatnonzero(np.abs(np.diff(X, axis=0)).max(axis=(1, 2)) > 1e-6)
    assert np.diff(se_mueve).max() <= 3
    assert (corte - int(d.t * mo.fps) - se_mueve[-1]) / mo.fps == pytest.approx(AV.QUIETO, abs=0.1)


def test_la_cola_del_paso_4_se_resalta_solo_mientras_se_mueve(montado, mo):
    """Sus dos cruces no son del paso 4, y en la pausa no puede parecer que sí."""
    p = montado.P[4]
    hasta = {f: {round(c.resaltado[1], 3) for c in mo.cuadros if c.capitulo == "pasos" and c.paso == 4 and (c.fase == "pausa") == f}
             for f in (True, False)}
    assert hasta == {True: {round(p.o + p.largo, 3)}, False: {round((len(p.X) - 1) * p.h, 3)}}


def test_la_punta_se_ve_en_la_pausa_del_4_del_video_y_las_demas_van_de_cerca(montado):
    """La gestora, 24 dic: la punta, solo donde la cámara no se aleja más de un 30 %; donde no cabe, el nudo de cerca."""
    assert {k for k in V.ENCUADRE_PUNTA if k[0] == "cabeza-de-turco"} == {("cabeza-de-turco", 4, "horizontal")}
    mo, css = montado.video, np.array(V.FORMATOS["horizontal"]["css"])
    pausa = {n: [c for c in mo.cuadros if c.capitulo == "pasos" and c.fase == "pausa" and c.paso == n] for n in (3, 4)}
    for c in pausa[4][::6]:
        q = _en_pantalla(c, V.puntas_vistas(c.X, montado.h, montado.P[4]), tuple(css))
        nudo = _en_pantalla(c, V.lo_atado(montado.P, 4, c.X, False), tuple(css))
        assert (q > 40).all() and (css - q > 40).all() and (nudo > 0).all() and (css - nudo > 0).all()
    assert _lejos(pausa[4][0]) < 1.35 * _lejos(pausa[3][0])


def test_el_borde_no_corta_el_nudo_del_video_al_tirar_en_el_4_ni_al_empezar_el_5(montado):
    """25 dic: con la punta lejos, la cámara se corría hacia la mano, y el borde izquierdo cortaba una décima del nudo."""
    mo, css, desde = montado.video, V.FORMATOS["horizontal"]["css"], int(V._sigma_primer_cruce(montado.P[5]) / montado.h)
    for c in [c for c in mo.cuadros if c.capitulo == "pasos" and c.paso in (4, 5)][::3]:
        q = _en_pantalla(c, c.X[desde:int(montado.P[c.paso].resaltado[0] / montado.h)], css)
        radio = 0.5 * css[1] / 2 / (_lejos(c) * math.tan(math.radians(c.camara["fov"]) / 2))
        assert (q > radio).all() and (np.array(css) - q > radio).all(), (c.paso, c.fase, q.min(axis=0), q.max(axis=0))


def test_solo_la_cabeza_de_turco_deja_de_seguir_la_mano_cerca_de_la_pausa():
    """En los demás, la cámara no cambia: sus videos ya están vistos."""
    assert set(M.PUNTA_SIN_MANO) == {"cabeza-de-turco"}


def test_la_camara_baja_con_el_nudo_sin_saltos_y_el_anillo_no_se_sale(montado, mo):
    css, pasos, corte = V.FORMATOS[mo.formato]["css"], _plano(mo, "pasos"), _plano(mo, "corte")
    cs = [c for c in mo.cuadros[pasos.desde:pasos.hasta] if c.paso == N]
    assert _polar(cs[0]) == pytest.approx(math.degrees(V.POLAR), abs=4)
    assert _polar(cs[-1]) == pytest.approx(math.degrees(AV.POLAR), abs=2)
    assert all(_polar(c) == pytest.approx(math.degrees(AV.POLAR), abs=2) for c in mo.cuadros[corte.desde:corte.hasta])
    todos = mo.cuadros[pasos.desde:pasos.hasta]
    salto = [np.linalg.norm(np.subtract(b.camara["pos"], a.camara["pos"])) / _lejos(a) for a, b in zip(todos, todos[1:])]
    assert max(salto) < 0.05
    entra = int(AV._parado(montado.modelo).entra[-1] / montado.h)
    for c in cs[::10]:
        q = _en_pantalla(c, c.X[-(len(c.X) - entra) // 2:], css)              # el nudo, sin el firme
        assert (q > 0).all() and (np.array(css) - q > 0).all()
    q = _en_pantalla(mo.cuadros[corte.desde], mo.cuadros[corte.desde].X, css)
    assert (q > 0).all() and (np.array(css) - q > 0).all()
    assert np.ptp(q, axis=0).max() > 0.3 * min(css)                          # y se ve grande


def test_la_marca_de_la_revision_va_en_la_cuerda_del_frente(montado):
    """En una vuelta del anillo que nada tapa, y no en las de atrás."""
    mo, css = montado.video, V.FORMATOS["horizontal"]["css"]
    revisa = [t for t in mo.tarjetas if t["tipo"] == "revisa"]
    assert len(revisa) == 3
    for t in revisa:
        for s, x, y, *_ in t["ruta"][::15]:
            c = mo.cuadros[int(round(s * mo.fps))]
            if c.capitulo != "verificacion":
                continue
            d = np.linalg.norm(c.X - np.asarray(c.camara["pos"]), axis=1)
            q = np.linalg.norm(_en_pantalla(c, c.X, css) - (x, y), axis=1)
            assert q.min() < 40 and d[q < 40].min() < d.min() + 0.35 * np.ptp(d)


def test_los_errores_van_quietos_con_la_cuerda_de_su_paso(montado):
    """El principal, con su error y su paso bien hecho, y los otros tres."""
    mo, P = montado.video, montado.P
    claves = [p.clave for p in mo.planos if p.capitulo == "errores"]
    assert claves == ["error", "error-bien", *(f"otro-{i}{b}" for i in (1, 2, 3) for b in ("", "-bien"))]
    # «Cruzar la primera pasada» se compara con el paso 4 del video, con su cola encima del nudo: las dos salen hacia la derecha.
    mal, bien = mo.quietos["otro-2"].X, mo.quietos["otro-2-bien"].X
    assert np.array_equal(bien, P[4].X)
    assert abs(mal[-1][0] - bien[-1][0]) < 1 and mal[-1][0] > 30 and mal[:, 2].min() > 0.49
    # Los que tienen las puntas cortadas van sin cinta; los que se están atando, con ella.
    assert not mo.quietos["otro-3-bien"].cinta and mo.quietos["otro-2"].cinta


def test_su_modo_es_solo_suyo():
    """El montaje reconoce este paso por su modo. Con «anillo», que es el del prusik, el video del prusik no se montaba (24 dic)."""
    otros = [f for f in Path(AV.__file__).parent.rglob("*.py") if f != Path(AV.__file__)]
    assert otros and not [f.name for f in otros if f'"{AV.MODO}"' in f.read_text(encoding="utf-8")]


def test_atar_no_guarda_el_ultimo_paso(turco_del_video, monkeypatch, tmp_path):
    """El 6 se calcula cada vez: lo atado y su huella llevan solo los pasos 2 a 5."""
    from nudos import procesos
    pedidos = []

    def mapa(fn, argumentos):
        pedidos.append((fn, [(A.n, B.n) for _, A, B in argumentos]))
        out = []
        for _, A, B in argumentos:
            f = Future()
            f.set_result(an.Animado(B.n, B.modo, [A.X, B.X], {}, {}, {}, [], {}))
            out.append(f)
        return out
    monkeypatch.setenv("NUDOS_CUADROS", str(tmp_path))
    monkeypatch.setattr(procesos, "mapa", mapa)
    tramos, huella = V.atar(turco_del_video)
    assert pedidos == [(guia_turco.animar, [(1, 2), (2, 3), (3, 4), (4, 5)])]
    assert [(t.n, t.modo) for t in tramos] == [(2, "punta"), (3, "punta"), (4, "punta"), (5, "punta"), (6, AV.MODO)]
    guardado = json.loads((tmp_path / "cabeza-de-turco" / "atado.json").read_text(encoding="utf-8"))
    assert [t["n"] for t in guardado["tramos"]] == [2, 3, 4, 5] and guardado["huella"] == huella
    assert V.atar(turco_del_video)[1] == huella and len(pedidos) == 1        # la segunda vez, lo guardado


def test_el_paso_6_sigue_donde_queda_el_5(montado):
    assert np.abs(AV.tramo(montado.modelo).X[0] - montado.P[5].X).max() < 0.02
    assert np.array_equal(AV.tramo(montado.modelo).X[-1], montado.P[6].X)
