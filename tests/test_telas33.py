"""Las telas que mueve el viento en las escenas de los 33 (`nudos/telas33`) y lo que el motor no traía para ellas
(`nudos/fisica/telas.py`): los apoyos lisos, las capas, la tela cosida de varios paños y el aire sobre un cuerpo cerrado."""
import json
import re
import sys
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import armado, cache, video
from nudos import escenas33 as E33
from nudos import lugares as L
from nudos import planos as PL
from nudos.escenas33 import redondo as RE
from nudos.fisica import conjunto as C
from nudos.fisica import telas as T
from nudos.fisica import viento as W
from nudos.fisica.tela import D_M
from nudos.mece33 import guion
from nudos.telas33 import dibujo as D
from nudos.telas33 import pieza as P
from nudos.telas33 import telas as S

RAIZ = L.RAIZ
CALLA = lambda *a, **k: None      # noqa: E731
Z = np.array([0.0, 0.0, 1.0])


def _pano(n=6, m=5, lado=4.0, z=0.0):
    x, y = np.meshgrid(lado * np.arange(n), lado * np.arange(m), indexing="ij")
    return np.stack([x, y, np.full(x.shape, float(z))], -1)


def _lona(*panos, **kw):
    return T.LonaCosida([T.Pano(P, afuera=Z) for P in panos],
                        **{"gramaje": 0.3, "k_estirar": 100.0, "k_cortar": 15.0, "flexion": 0.02, "blando": 0.3, **kw})


def _derivada(que, X, i):
    """El gradiente de una energía en el nodo i, por diferencias."""
    g = np.zeros(3)
    for k in range(3):
        d = np.zeros_like(X)
        d[i, k] = 1e-5
        g[k] = (que.evaluar(X + d, 0)[0] - que.evaluar(X - d, 0)[0]) / 2e-5
    return g


def _suma(que, X):
    F = np.zeros_like(X)
    for i, g in que.evaluar(X, 1)[1]:
        np.add.at(F, i, g)
    return F


def test_un_apoyo_empuja_por_su_normal():
    X = np.random.default_rng(1).normal(0, 1.0, (12, 3))
    a = T.Apoyo(np.arange(12), S.cilindro([0, 0, 0], [1, 0, 0], 1.2))
    F = _suma(a, X)
    dentro = np.linalg.norm(X[:, 1:], axis=1) < 1.2
    assert dentro.any() and not dentro.all()
    for i in range(12):
        assert F[i] == pytest.approx(_derivada(a, X, i), abs=1e-3)
        assert dentro[i] or not F[i].any()


def test_la_caja_da_su_distancia_y_su_normal():
    f = S.caja([0, 0, 0], [10, 5, 3], 1.0)
    d, n = f(np.array([[0, 0, 5.0], [0, 0, 2.0], [12, 0, 0], [0, -9, 0], [13, 8, 0.0]]))
    assert d == pytest.approx([2, -1, 2, 4, np.hypot(4, 4) - 1])
    assert n[0] == pytest.approx([0, 0, 1]) and n[1] == pytest.approx([0, 0, 1]) and n[3] == pytest.approx([0, -1, 0])


def test_una_tela_apoyada_se_queda_con_el_roce_y_sin_el_se_corre():
    """Empujada de lado a 20 d/s, el roce la para en menos de 1 d (v²/2μg); sin él, sigue."""
    corre = []
    assert 20.0 ** 2 / (2 * 0.6 * C.G) < 1.0
    for mu in (0.6, 0.0):
        lona = _lona(_pano())
        mesa = T.Apoyo(np.arange(lona.n), S.caja([10, 8, -5], [60, 60, 5], 1.0), mu=mu)
        c = T.ConApoyos([(C.PiezaLona(lona), lona.X0)], apoyos=[mesa])
        c.v[:] = [20.0, 0.0, 0.0]
        for _ in range(60):
            c.paso(1 / 120)
        corre.append(float(c.x[:, 0].mean() - lona.X0[:, 0].mean()))
        assert c.x[:, 2].min() > -0.5 and c.x[:, 2].max() < 0.5
    assert corre[0] < 1.0 and corre[1] == pytest.approx(10.0, abs=0.5)


def test_dos_capas_no_se_cruzan():
    lona = _lona(_pano(z=0.0), _pano(z=1.0))
    n = lona.n // 2
    abajo, arriba = lona.donde
    X = lona.X0.copy()
    capas = T.Capas(arriba, abajo, np.full(n, 0.3), lambda X: np.tile(Z, (n, 1)), k=10.0, pega=0.05)
    capas.empezar(X, None)
    X[arriba, 2] = -0.5
    F = _suma(capas, X)
    assert np.all(F[arriba, 2] < 0) and np.all(F[abajo, 2] > 0)      # el gradiente: la fuerza va al revés
    assert F[arriba[7]] == pytest.approx(_derivada(capas, X, arriba[7]), abs=1e-3)


def test_dos_panos_cosidos_comparten_su_orilla():
    A = _pano()
    B = _pano()
    B[..., 0] = A[-1, 0, 0]
    B[..., 2] = -4.0 * np.arange(6)[:, None]           # cae desde la orilla de A
    lona = _lona(A, B)
    assert lona.n == 2 * 30 - 5
    assert np.array_equal(lona.donde[0].reshape(6, 5)[-1], lona.donde[1].reshape(6, 5)[0])
    assert lona.X0[lona.donde[1]].reshape(6, 5, 3) == pytest.approx(B)
    area = 2 * 20 * 16 * D_M ** 2
    assert lona.area_m2.sum() == pytest.approx(area)
    g = lona.evaluar(lona.X0, 1)[1].reshape(-1, 3) - lona.peso[:, None] * Z
    assert np.abs(g).max() < 1e-9                      # puesta, está en reposo: solo siente su peso


def test_una_casa_cerrada_en_el_viento():
    """El viento aprieta la pared que le da la cara y chupa las demás y el techo."""
    N = np.array([[-1.0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]])
    A, f, M = T.aire_en_cuerpo(N, np.ones(4), np.zeros((4, 3)), np.tile([10.0, 0, 0], (4, 1)))
    q = 0.5 * W.RHO * 100
    afuera = np.einsum("ni,ni->n", f, N) / q
    assert afuera == pytest.approx([-0.3 - 0.8, -0.3 + 0.45, -0.3 + 0.8, -0.3 + 0.8], abs=1e-6)


def test_los_cruces_de_una_tela():
    V = np.array([[0, 0, 0], [4, 0, 0], [0, 4, 0], [1, 1, -1], [1, 1, 2], [5, 5, 2.0]])
    c = S.Cruces([[0, 1, 2], [3, 4, 5]], 6)
    n, hondo = c.en(V)
    assert n >= 1 and hondo == pytest.approx(1.0)
    V[3:, 2] += 1.5
    assert c.en(V) == (0, 0.0)


def test_la_bandera_va_de_sus_ojales():
    d = L.lugar("asta").objeto("bandera").datos
    campo = S.ya_sopla(W.Campo(np.array([-1.0, 0, 0])))
    mueve = np.array([1.0, 0.5, 3.0])
    anclas = lambda t: [np.asarray(d[k], float) + mueve * t for k in ("arriba", "abajo")]
    t = S.bandera(d, campo, 0.3, previo=0.2, anclas=anclas, n=(17, 13), aviso=CALLA)
    m = L.malla_bandera(d, (17, 13))
    assert t.X.shape == (19, *m["V"].shape) and np.array_equal(t.caras, m["F"])
    G = t.X.reshape(19, 17, 13, 3)
    for f in (0, 9, 18):
        a, b = anclas(f / 60)
        assert np.linalg.norm(G[f, 1, 1] - a) < 0.3 and np.linalg.norm(G[f, 1, 11] - b) < 0.3
    assert t.medidas["sin_converger"] == 0


@pytest.mark.parametrize("cuando", ["asentando", -0.4, 0.8])
def test_una_corrida_que_se_para_sigue_donde_iba(tmp_path, cuando):
    """La misma tela, de una vez y parada (recién asentada o a la mitad): los mismos cuadros."""
    campo = S.ya_sopla(W.Campo(np.array([1.0, 0, 0])))

    def arma():
        lona = _lona(_pano(4, 4))
        return C.Conjunto([(C.PiezaLona(lona), lona.X0)], fijos=[0, 1])
    X, _ = S.mover(arma(), campo, 1.5, 0.5, None, CALLA, 0.3)
    ruta = tmp_path / "va.npz"

    def para(t):
        if t > cuando:
            raise KeyboardInterrupt
    c = arma()
    if cuando == "asentando":
        paso, van = c.paso, []

        def a_medias(dt):
            van.append(dt)
            if len(van) > 20:
                raise KeyboardInterrupt
            return paso(dt)
        c.paso = a_medias
    with pytest.raises(KeyboardInterrupt):
        S.mover(c, campo, 1.5, 0.5, para, CALLA, 0.3, guarda=ruta)
    Y, med = S.mover(arma(), campo, 1.5, 0.5, None, CALLA, 0.3, guarda=ruta)
    assert len(Y) == len(X) == 91 and med["cuadros"] == 91
    assert np.asarray(Y) == pytest.approx(np.asarray(X), abs=1e-4)


def test_la_tienda_del_motor_es_la_de_su_lugar():
    k = S._nudos_tienda()
    V = L.malla_tienda()["V"]
    for (que, P, _), (s, Bi, Bj) in zip(S.panos_tienda(k), S._a_la_malla(k)):
        R = np.einsum("ai,ijk,bj->abk", Bi, P, Bj).reshape(-1, 3)
        bajo = V[s][:, 2] < 160 if que == "frente" else slice(None)
        assert np.linalg.norm(R - V[s], axis=1)[bajo].max() < 0.4


def test_la_pared_sigue_cosida_al_techo_cuando_se_mueven():
    k, panos, lona = S.lona_tienda()
    X = np.stack([lona.X0, lona.X0 + 3.0 * np.sin(lona.X0 / 40.0)])
    V, m = S.tienda_en_su_malla(X, panos, lona.donde, k)
    assert V[0] == pytest.approx(m["V"], abs=1e-4)
    techo, pared = V[:, :1170].reshape(2, 45, 26, 3), V[:, 1170:1485].reshape(2, 45, 7, 3)
    assert np.linalg.norm(techo - pared[:, :, :1], axis=3).min(2).max() < 1e-3


def test_la_lona_de_la_lena_sale_de_la_aprobada_y_en_calma_se_queda():
    o = L.lugar("lena").objeto("lona-pila").datos
    V = np.asarray(L.lona_sobre_la_pila(o["pila"], o["esquina"])["V"], float)
    calma = S.lona_de_la_lena(o, W.Campo(np.array([1.0, 0, 0]), media=0.0), 0.1, aviso=CALLA)
    assert calma.X[0] == pytest.approx(V, abs=1e-4) and calma.X[-1] == pytest.approx(V, abs=2e-3)
    viento = S.lona_de_la_lena(o, S.ya_sopla(S.campo_lena()), 0.1, aviso=CALLA)
    assert viento.X[0] == pytest.approx(V, abs=1e-4) and np.abs(viento.X[-1] - V).max() > 0.02
    assert calma.medidas["sin_converger"] == viento.medidas["sin_converger"] == 0


def test_la_costura_del_techo_con_la_pared_de_atras_resiste_cerrarse():
    """Con la ráfaga de la liberación rápida se cerraban como un libro y al dibujarlos se cruzaban (23 dic). Cada escuadra une
    un nodo del techo con uno de la pared, los dos junto a la misma costura."""
    k = S._nudos_tienda()
    panos = S.panos_tienda(k)
    lona = S.lona_tienda()[2]
    e = S._escuadras([d.reshape(P_.shape[:2]) for d, (_, P_, _) in zip(lona.donde, panos)], k)
    A, B = lona.X0[e[:, 0]], lona.X0[e[:, 1]]
    assert e.min() >= 0 and set(np.sign(A[:, 0])) == {-1.0, 1.0}
    assert (np.abs(A[:, 0]) < L.TIENDA_L / 2 - 1).all() and np.allclose(np.abs(B[:, 0]), L.TIENDA_L / 2)
    assert np.linalg.norm(A - B, axis=1).max() < 20.0
    # Cada pared, contra el techo: la energía sube bastante más que sin las escuadras.
    X = lona.X0.copy()
    X[e[:, 1]] = 0.2 * B + 0.8 * A
    con = lona.evaluar(X.ravel(), 0)
    lona.rigidez[-len(e):] = 0.0
    assert con - lona.evaluar(X.ravel(), 0) > 0.1 * S.ESCUADRA * len(e)


def test_la_tienda_y_la_toalla_salen_de_la_aprobada(monkeypatch):
    """El primer cuadro es la malla de su lugar, aunque el motor las deje colgar un poco distinto; y la toalla llega a la forma
    del motor de a poco."""
    monkeypatch.setattr(S, "mover", lambda c, campo, segundos, *a, **k: (
        [c.x + [2.0, 0, 0] if f == 0 else c.x + [5.0, 0, 0] for f in range(int(segundos * 60) + 1)], {}))
    campo = W.Campo(np.array([1.0, 0, 0]))
    tienda = S.tienda(campo, 0.1)
    V = L.malla_tienda()["V"]
    assert tienda.X[0] == pytest.approx(V, abs=1e-4) and np.ptp(tienda.X[-1] - V, axis=0) == pytest.approx([3.0, 0, 0], abs=1.0)
    d = L.lugar("arboles").objeto("toalla-1").datos
    toalla, V = S.toalla(d, campo, 3.0), L.malla_ropa(d)["V"]
    assert toalla.X[0] == pytest.approx(V, abs=1e-4) and toalla.X[-1] == pytest.approx(V + [5.0, 0, 0], abs=1e-4)
    paso = np.linalg.norm(np.diff(toalla.X[1:], axis=0), axis=2).max()
    assert paso < 0.05


def test_una_tela_choca_consigo_misma():
    """Dos hojas de una misma malla: la de arriba cae sobre la de abajo y se para antes de cruzarla; sin el choque, la pasa."""
    alto = {}
    for choca in (True, False):
        lona = _lona(_pano(z=0.0), _pano(z=1.5) + [1.0, 1.0, 0.0])
        n = lona.n // 2
        abajo = np.sort(lona.donde[0])
        idx = lona.idx if lona.idx.shape[1] == 3 else S.triangulos(lona.idx)
        malla = S.MallaPropia(lona.X0, idx, dmin=0.3, dhat=0.3, mu=0.4)
        c = C.Conjunto([(C.PiezaLona(lona), lona.X0)], fijos=abajo, contactos=[C.Contacto(malla, np.arange(2 * n), kappa=0.2)] * choca)
        for _ in range(30):
            c.paso(1 / 120)
        alto[choca] = float(c.x[lona.donde[1]].reshape(6, 5, 3)[:5, :4, 2].min())
        assert c.sin_converger == 0
    assert alto[True] > 0.28 and alto[False] < -1.0


# --------------------------------------------------------------------------
# La pieza de cada escena
# --------------------------------------------------------------------------
def test_las_cuatro_telas_y_sus_nueve_escenas():
    """Lo que eligió Gabriel (23 dic): se mueven cuatro; la camisa, la pañoleta y las medias, no."""
    assert {o for o, _ in P.TELAS.values()} == {"bandera", "tienda", "toalla-1", "lona-pila"} and len(P.TELAS) == 9
    for escena in P.TELAS:
        o, V, F = P.del_lugar(escena)
        assert o.nombre == P.TELAS[escena][0] and F.max() < len(V), escena


def test_las_escenas_armadas_dan_su_viento(monkeypatch):
    """Si falla una nueva: ponle en `pieza.TELAS` el módulo donde está su `campo`."""
    linea = {"desde": 0, "pos": np.linspace([[0, 0, 0]], [[9.0, 0, 0]], 5).transpose(1, 0, 2)}
    e = SimpleNamespace(fases={"viento": (0, 60)}, cuerdas={"linea": linea})
    armadas = set(P.TELAS) & set(E33.ESCENAS)
    assert {"asta-de-dos-palos", "viento-a-la-estaca", "viento-a-la-anilla"} <= armadas
    for escena in armadas:
        assert P.viento(escena, e).velocidad(np.zeros((2, 3)), 1.0).shape == (2, 3), escena
    # Las nueve ya están armadas: una que no lo esté lleva None, y se avisa.
    assert armadas == set(P.TELAS)
    monkeypatch.setitem(P.TELAS, "tendedero-de-argollas", ("toalla-1", None))
    with pytest.raises(ValueError, match="todavía no está armada"):
        P.viento("tendedero-de-argollas", e)


def _izada(baja: float, cuadros: int = 40):
    """Una escena con la bandera que sube `baja` d."""
    M = np.repeat(np.eye(4)[None], 10 + cuadros, axis=0)
    M[:10, 2, 3] = RE.LEJOS
    M[10:, 2, 3] = -baja * (1.0 - np.linspace(0.0, 1.0, cuadros) ** 2)
    return SimpleNamespace(X=[0] * len(M), fases={"izar": (10, 9 + cuadros), "viento": (9 + cuadros, 9 + cuadros)},
                           movimientos={"destorcedor": M})


def _lo_mas_abajo() -> float:
    """Lo más que la escena baja la bandera antes de izarla, si la driza alcanzara (`redondo.Driza.baja`)."""
    driza = SimpleNamespace(suelta=1e6, K2=np.zeros(3))
    return RE.Driza.baja(driza, L.lugar("asta").objeto("bandera").datos)


def test_ninguna_bandera_puede_tocar_el_suelo_al_izarla():
    """Gabriel (21 dic): «una bandera nunca puede tocar suelo». Con cualquier viento: ningún punto de la tela se aleja de un
    ojal más de lo que mide hasta él."""
    d = L.lugar("asta").objeto("bandera").datos
    m = S.lona_bandera(d)[1]
    nu, nv = L.BANDERA_REJILLA
    baja = _lo_mas_abajo()
    alcanza = [float(d[q][2]) - baja - np.linalg.norm(m.P - m.P[m.vertice(f, 1)], axis=1) for q, f in (("arriba", 1), ("abajo", nv - 2))]
    assert np.maximum(*alcanza).min() > P.LIBRE_SUELO


@pytest.mark.parametrize("media", [0.0, 4.0])
def test_la_bandera_movida_por_el_motor_no_toca_el_suelo_al_izarla(monkeypatch, media):
    """Desde lo más abajo que puede empezar, sin viento (cae derecha) y con él."""
    campo = W.Campo(np.array([-1.0, 0, 0]), media=media)
    monkeypatch.setattr(P, "viento", lambda escena, e: campo)
    e = _izada(_lo_mas_abajo())
    p = P.mover("asta-de-dos-palos", e, CALLA, n=(17, 13), previo=1.0)
    assert p["desde"] == 10 and len(p["X"]) == 40 and p["X"][:, :, 2].min() > P.LIBRE_SUELO
    # Los ojales van con ella: cada uno, en su esquina de la tela.
    d, G = L.lugar("asta").objeto("bandera").datos, p["X"].reshape(40, 17, 13, 3)
    for (nombre, q), j in zip(P.OJALES, (1, 11)):
        M = p["movimientos"][nombre]
        assert np.linalg.norm(G[:, 1, j] - (M[:, :3, :3] @ np.asarray(d[q], float) + M[:, :3, 3]), axis=1).max() < 0.5
    assert np.array_equal(p["movimientos"]["bandera"][0], np.eye(4))


@pytest.mark.parametrize("escena", [s for s, (objeto, _) in P.TELAS.items() if objeto == "bandera"])
def test_la_bandera_vuela_con_el_viento_de_cada_una_de_sus_escenas(escena):
    """El del nudo aguja cambia de lado y no es un `Campo`: su bandera no se podía mover (24 dic)."""
    campo, Q = P.viento(escena, None), np.array([[-20.0, 0.0, 500.0]])
    aire = S.ya_sopla(campo)
    assert np.linalg.norm(aire.velocidad(Q, -3.0)) > 1.0
    assert np.allclose(aire.velocidad(Q, 5.0), campo.velocidad(Q, 5.0))
    p = P.mover(escena, _izada(_lo_mas_abajo()), CALLA, n=(17, 13), previo=0.2)
    assert len(p["X"]) == 40 and np.isfinite(p["X"]).all()


def test_una_bandera_en_el_suelo_no_se_guarda(monkeypatch, tmp_path):
    d = L.lugar("asta").objeto("bandera").datos
    V = np.asarray(L.malla_bandera(d)["V"], float)
    e = _izada(0.0)
    p = {"X": np.stack([V, V - [0, 0, V[:, 2].min() - 5.0]]), "desde": 10, "movimientos": {}, "medidas": {"sin_converger": 0}}
    assert P.revisar("asta-de-dos-palos", {**p, "X": p["X"][:1]})[0] == []
    monkeypatch.setattr(P, "viento", lambda escena, e: W.Campo(np.array([-1.0, 0, 0])))
    monkeypatch.setattr(P, "mover", lambda *a, **k: p)
    with pytest.raises(P.TelaMala, match="nunca puede tocarlo"):
        P.pieza("asta-de-dos-palos", e, tmp_path, aviso=CALLA)
    assert not (tmp_path / "tela.npz").exists()


def test_una_tela_que_no_sale_de_la_aprobada_o_se_cruza_no_sirve(monkeypatch):
    _, V, _ = P.del_lugar("viento-a-la-estaca")
    p = {"X": np.stack([V, V]), "desde": 0, "medidas": {"sin_converger": 0}}
    assert P.revisar("viento-a-la-estaca", p)[0] == []
    fallas, _ = P.revisar("viento-a-la-estaca", {**p, "X": p["X"] + [0.1, 0, 0], "medidas": {"sin_converger": 2}})
    assert len(fallas) == 2 and "forma aprobada" in fallas[1]
    # El techo metido 0,4 d en la pared, que se vio como una mancha, tampoco.
    monkeypatch.setattr(S, "se_atraviesa", lambda *a, **k: {"peor_d": 0.4, "peor_cuadro": 3})
    assert "se atraviesa 0.4 d en el cuadro 3" in P.revisar("viento-a-la-estaca", p)[0][0]


def test_la_bandera_de_la_cornamusa_tiene_su_propio_limite(monkeypatch):
    """Su esquina se dobla 0,68 d junto al ojal en cuadros que el video no muestra de cerca (24 dic). Las otras dos, no."""
    V = np.asarray(P.del_lugar("asta-de-dos-palos")[1], float)
    p = {"X": np.stack([V, V]), "desde": 0, "medidas": {"sin_converger": 0}}
    monkeypatch.setattr(S, "se_atraviesa", lambda *a, **k: {"peor_d": 0.68, "peor_cuadro": 1})
    assert P.revisar("driza-en-la-cornamusa", p)[0] == []
    for escena in ("asta-de-dos-palos", "destorcedor-de-la-bandera"):
        assert "se atraviesa 0.68 d" in P.revisar(escena, p)[0][0]
    monkeypatch.setattr(S, "se_atraviesa", lambda *a, **k: {"peor_d": 0.9, "peor_cuadro": 1})
    assert "se atraviesa 0.9 d" in P.revisar("driza-en-la-cornamusa", p)[0][0]


def test_la_toalla_del_tendedero_tiene_su_propio_limite(monkeypatch):
    """Su doblez se cruza 0,508 d en cuadros que ningún video muestra (24 dic)."""
    escena = "tendedero-de-argollas"
    V = np.asarray(P.del_lugar(escena)[1], float)
    p = {"X": np.stack([V, V]), "desde": 0, "medidas": {"sin_converger": 0}}
    monkeypatch.setattr(S, "se_atraviesa", lambda *a, **k: {"peor_d": 0.51, "peor_cuadro": 1})
    assert P.revisar(escena, p)[0] == []
    monkeypatch.setattr(S, "se_atraviesa", lambda *a, **k: {"peor_d": 0.56, "peor_cuadro": 1})
    assert "se atraviesa 0.56 d" in P.revisar(escena, p)[0][0]


def test_el_palo_de_la_tienda_no_asoma_por_la_pared():
    """En la ráfaga la pared de atrás se apoyaba en su palo y él asomaba como una raya clara (23 dic)."""
    _, V, _ = P.del_lugar("viento-a-la-estaca")
    assert np.allclose(S.libra_los_palos(V[None]), S.PALO_AIRE)
    metida = V.copy()
    metida[np.abs(V[:, 0] + L.TIENDA_L / 2) < 1e-6, 0] += 0.7
    p = {"X": np.stack([V, metida]), "desde": 10, "medidas": {"sin_converger": 0}}
    fallas, med = P.revisar("viento-a-la-estaca", p)
    assert med["palos_d"] == pytest.approx(-0.1, abs=0.011) and any("en el cuadro 11: asoma" in f for f in fallas)
    # Aunque la lona del motor se pase, corrida de lado y metida 0,5 d, la dibujada se para antes del palo.
    k, panos, lona = S.lona_tienda()
    X = np.stack([lona.X0, lona.X0])
    atras = np.abs(X[0, :, 0] + L.TIENDA_L / 2) < 1e-6
    X[1, atras] += np.c_[0.5 + 0.3 * np.abs(X[0, atras, 1]).clip(0, 20), np.full(atras.sum(), -0.4), np.zeros(atras.sum())]
    V, m = S.tienda_en_su_malla(X, panos, lona.donde, k)
    assert np.abs(V[0] - m["V"]).max() < 1e-4 and S.libra_los_palos(V)[1] > P.LIBRE_PALO
    lejos = np.abs(m["V"][:, 1]) > S.PALO_ANCHO
    assert np.abs(V[1] - V[0])[lejos].max() > 5.0


def test_la_pieza_se_guarda_se_lee_y_se_junta_con_el_dibujo(monkeypatch, tmp_path):
    """Con la misma escena no se vuelve a mover; si cambia el viento, sí. En el lote solo cambian los cuadros en que la tela se
    mueve."""
    e = SimpleNamespace(X=[0] * 8, fases={"viento": (5, 7)}, movimientos={}, cuerdas={})
    _, V, _ = P.del_lugar("viento-a-la-estaca")
    van = []

    def mover(*a, **k):
        van.append(1)
        return {"X": np.stack([V, V + [0, 0, 0.5], V + [0, 0, 1.0]]).astype(np.float32), "desde": 5,
                "movimientos": {"algo": np.repeat(np.eye(4)[None], 3, axis=0)}, "medidas": {"sin_converger": 0}}
    monkeypatch.setattr(P, "mover", mover)
    p = P.pieza("viento-a-la-estaca", e, tmp_path / "p", aviso=CALLA)
    P.pieza("viento-a-la-estaca", e, tmp_path / "p", aviso=CALLA)
    assert len(van) == 1 and p["medidas"]["primer_cuadro_d"] < 1e-3
    trabajos = [{"k": k, "movimientos": {"otro": np.eye(4).tolist()}} for k in (2, 5, 7, 7)]
    ruta = tmp_path / "lote.json"
    ruta.write_text(json.dumps({"lugares": [{"cuadros": {"trabajos": trabajos}}]}), encoding="utf-8")
    assert guion(ruta) is None                       # sin tela ni pasto que se muevan, el guion de siempre
    D.en_el_lote(ruta, p)
    assert guion(ruta).name == "viento33.py"
    t = json.loads(ruta.read_text(encoding="utf-8"))["lugares"][0]["cuadros"]["trabajos"]
    assert t[0] == trabajos[0] and set(t[2]["movimientos"]) == {"otro", "algo"}
    assert np.load(t[2]["telas_motor"]["tienda"]) == pytest.approx(V + [0, 0, 1.0], abs=1e-4)
    assert t[2]["telas_motor"] == t[3]["telas_motor"] != t[1]["telas_motor"]
    monkeypatch.setattr(P, "viento", lambda escena, e: W.Campo(np.array([0.0, 1.0, 0])))
    assert P.pieza("viento-a-la-estaca", e, tmp_path / "p", solo_guardada=True) is None


def test_el_pasto_y_las_telas_se_ponen_en_cada_cuadro_con_un_solo_guion(monkeypatch):
    """render/blender/viento33.py, con un bpy de mentira: en cada cuadro, primero las telas, luego lo de siempre y el viento del
    pasto; y sin ninguna de las dos cosas, solo lo de siempre."""
    from test_armado import modulo
    nuestros = {p.stem for p in (RAIZ / "render" / "blender").glob("*.py")}
    antes = {n: m for n, m in sys.modules.items() if n in nuestros}
    for n in antes:
        del sys.modules[n]
    try:
        v = modulo("viento33", monkeypatch)
    finally:
        for n in nuestros & set(sys.modules):
            del sys.modules[n]
        sys.modules.update(antes)
    mece, telas, hecho = v.mece, v.telas33, []
    U = mece.U
    assert U is telas.U and U.seg.dibujar is telas.dibujar and telas._dibujar is mece.dibujar
    monkeypatch.setattr(mece, "_dibujar", lambda escena, ts, poner, *_: [poner(t) for t in ts])
    monkeypatch.setattr(mece, "poner_viento", lambda i: hecho.append(("pasto", i)))
    monkeypatch.setattr(mece, "memoria", lambda *_: None)
    monkeypatch.setattr(telas, "poner", lambda n, ruta: hecho.append((n, ruta)))
    U.S = SimpleNamespace(lugar={})
    U.seg.dibujar("escena", [{"k": 0}], lambda t: hecho.append(t["k"]))
    assert hecho == [0]
    hecho.clear()
    mece.VA["imagen"] = "la del viento"
    U.seg.dibujar("escena", [{"k": 1, "mece": 3, "telas_motor": {"tienda": "t.npy"}}], lambda t: hecho.append(t["k"]))
    assert hecho == [("tienda", "t.npy"), 1, ("pasto", 3)]


# --------------------------------------------------------------------------
# Lo ya hecho no se vence
# --------------------------------------------------------------------------
NUEVOS = ("nudos/fisica/telas.py", "nudos/telas33/", "render/blender/telas33.py", "render/blender/viento33.py")


def test_las_telas_no_entran_en_ninguna_huella_de_lo_ya_hecho():
    """Ni en la del atado, ni en la del modelo, ni en la de «En la práctica» de los pilotos o de los 33, ni en la del dibujo: un
    cambio en las telas no vuelve a atar nada, y solo vuelve a dibujar los cuadros en que una se mueve (`practica33.clave_tela`).
    De los cierres, los que firman algo (`cache.huella_codigo`): el de nudos.practica llega al video, y no es huella de nada."""
    listas = {n: getattr(m, n) for m in (video, armado) for n in dir(m) if n.startswith("CODIGO_")}
    assert {"CODIGO_PRACTICA", "CODIGO_TOLDO", "CODIGO_RENDER", "CODIGO_FALLAS"} <= set(listas)
    listas["armado.CODIGO_PRACTICA"], listas["codigo_33"] = armado.CODIGO_PRACTICA, video.codigo_33()
    firman = {m for f in (RAIZ / "nudos").rglob("*.py") for m in re.findall(r'huella_codigo\("([\w.]+)"\)', f.read_text(encoding="utf-8"))}
    assert firman == {"nudos.animar", "nudos.construir", "nudos.fisica.cuerpos"}
    for m in firman:
        listas[m] = [str(p.relative_to(RAIZ)).replace("\\", "/") for p in cache.cierre(m).values()]
    for nombre, lista in listas.items():
        malos = [a for a in lista if str(a).startswith(NUEVOS)]
        assert not malos, f"{nombre}: {malos}"


def test_nadie_de_lo_ya_hecho_usa_las_telas():
    """Las usa quien junte su pieza con el dibujo (nudos/practica33.py); las escenas, el motor y los pilotos, no."""
    usa = re.compile(r"telas33|fisica\.telas|from \.telas|\.telas import")
    for carpeta in ("nudos/escenas33", "nudos/fisica", "nudos", "render/blender"):
        for a in (RAIZ / carpeta).glob("*.py"):
            if not a.relative_to(RAIZ).as_posix().startswith((*NUEVOS, "nudos/practica33.py")):
                assert not usa.search(a.read_text(encoding="utf-8")), a


def test_el_dibujo_de_las_telas_va_en_la_uv():
    """La tienda, la lona y la bandera se mueven por sus vértices: un material que mire la posición se resbalaría sobre ellas."""
    s = (RAIZ / "render" / "blender" / "lugares.py").read_text(encoding="utf-8")
    for nombre in ("material_tienda", "material_bandera", "material_ropa"):
        cuerpo = s[s.index(f"def {nombre}("):]
        cuerpo = cuerpo[:cuerpo.index("\ndef ", 5)]
        assert '"UV"' in cuerpo and not re.search(r'"(Object|Generated|Position)"', cuerpo), nombre
