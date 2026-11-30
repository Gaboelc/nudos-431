"""La tela del motor, el toldo de «En la práctica» del as de guía (nudos/fisica/tela.py)."""
import math

import numpy as np
import pytest

from nudos.fisica import tela as T


def test_los_ojales_caen_en_vertices():
    m = T.malla()
    assert m.n == 45 and len(m.P) == 2025
    assert m.uv.min() == 0.0 and m.uv.max() == 1.0
    oj = m.ojales()
    a, b, c = T.OJAL_ADENTRO, T.LADO - T.OJAL_ADENTRO, T.LADO / 2
    # El orden acordado con T22c: las esquinas 0 a 3 y el medio de los bordes 0-1, 1-2, 2-3 y 3-0.
    assert np.allclose(m.P[[o[0] for o in oj]], [(a, a), (b, a), (b, b), (a, b), (c, a), (b, c), (c, b), (a, c)])
    assert all(len(o) == 5 for o in oj)
    with pytest.raises(ValueError):
        T.malla(celdas=27)


@pytest.mark.parametrize("m", [T.malla(60.0, celdas=6), T.malla_rect(90.0, 60.0, 9, 5)])
def test_la_malla(m):
    # Los triángulos cubren la tela una vez, todos para el mismo lado, y cada resorte mide lo suyo.
    a, b, c = (m.P[m.idx[:, k]] for k in range(3))
    area = 0.5 * ((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0])
    assert area.min() > 0 and area.sum() == pytest.approx(m.x[-1] * m.y[-1])
    d = m.P[m.pares[:, 1]] - m.P[m.pares[:, 0]]
    assert np.allclose(np.linalg.norm(d, axis=1), m.largos)
    assert np.all(d[m.clase == 0, 1] == 0) and np.all(d[m.clase == 1, 0] == 0) and np.all(d[m.clase == 2] != 0)
    n, k = m.n, len(m.y)
    assert [int(np.sum(m.clase == c)) for c in range(3)] == [k * (n - 1), (k - 1) * n, 2 * (n - 1) * (k - 1)]
    assert m.vertice(2, 3) == 2 * n + 3 and tuple(m.P[m.vertice(2, 3)]) == (m.x[3], m.y[2])


def test_el_toldo_pesa_lo_suyo():
    L = T.Lona(T.malla())
    assert L.masa.sum() / T.D_M == pytest.approx(1.35, rel=1e-9)     # 3 × 3 m de lona
    assert L.peso.sum() == pytest.approx(1.35 * 9.81, rel=1e-3)
    assert L.area_m2.sum() == pytest.approx(9.0, rel=1e-9)


def test_la_energia_de_la_lona():
    """El gradiente y el Hessiano son los de la energía (el Hessiano, con todo estirado: comprimido pierde
    una parte, para que Newton baje siempre)."""
    m = T.malla_rect(40.0, 30.0, 4, 3)
    L = T.Lona(m)
    rng = np.random.default_rng(1)
    for estira in (1.05, 0.97):
        x = (np.column_stack([m.P * estira, np.zeros(L.n)]) + rng.normal(scale=0.05, size=(L.n, 3))).ravel()
        E, g, H = L.evaluar(x)
        assert L.evaluar(x, 0) == pytest.approx(E) and np.allclose(L.evaluar(x, 1)[1], g)
        paso = 1e-6 * np.eye(len(x))
        num = np.array([(L.evaluar(x + d, 0) - L.evaluar(x - d, 0)) / 2e-6 for d in paso])
        assert np.allclose(num, g, atol=1e-4)
        H = H.toarray()
        assert np.allclose(H, H.T) and np.linalg.eigvalsh(H).min() > -1e-9
        if estira > 1:
            dg = np.array([(L.evaluar(x + d, 1)[1] - L.evaluar(x - d, 1)[1]) / 2e-6 for d in paso])
            assert np.allclose(dg, H, atol=1e-4)


def test_estirada_tira_y_comprimida_cede():
    """Una tela de E N/d tira con E·ancho·estirado y, comprimida, empuja BLANDO veces menos."""
    m = T.malla_rect(100.0, 60.0, 8, 6)
    L = T.Lona(m, k_cortar=0.0, flexion=0.0, dobladillo=0.0)
    for e, parte in ((0.02, 1.0), (-0.02, T.BLANDO)):
        X = np.column_stack([m.P[:, 0] * (1 + e), m.P[:, 1], np.zeros(L.n)])
        g = L.evaluar(X.ravel(), 1)[1].reshape(-1, 3)
        assert g[m.P[:, 0] == 100.0, 0].sum() == pytest.approx(parte * T.K_ESTIRAR * 60.0 * e, rel=1e-6)
    # Con el dobladillo, los dos bordes cuentan por un ancho mayor.
    L = T.Lona(m, k_cortar=0.0, flexion=0.0)
    X = np.column_stack([m.P[:, 0] * 1.02, m.P[:, 1], np.zeros(L.n)])
    g = L.evaluar(X.ravel(), 1)[1].reshape(-1, 3)
    assert g[m.P[:, 0] == 100.0, 0].sum() == pytest.approx(T.K_ESTIRAR * (60.0 + 2 * T.DOBLADILLO) * 0.02, rel=1e-6)


def test_la_flexion():
    """Plana no cuesta nada, y doblada en un cilindro de radio R a lo largo de sus filas, 3 veces
    ½·B·área/R² (el borde no cuenta): la flexión de cada arista depende de la malla."""
    B, R = 0.06, 40.0
    m = T.malla_rect(60.0, 60.0, 24, 24)
    L = T.Lona(m, flexion=B)
    X = np.column_stack([m.P, np.zeros(L.n)]).ravel()
    assert abs(X @ (L.Q @ X)) < 1e-9
    a = m.P[:, 0] / R
    X = np.column_stack([R * np.sin(a), m.P[:, 1], R * (1 - np.cos(a))]).ravel()
    assert 0.5 * X @ (L.Q @ X) == pytest.approx(3 * 0.5 * B * (60.0 - 2.5) * 60.0 / R ** 2, rel=0.02)
    assert np.allclose(L.Q @ np.tile([1.0, 2.0, 3.0], L.n), 0.0, atol=1e-9)      # correrla no cuesta


def test_doblada_por_el_pliegue_no_empuja():
    """El toldo se dobla sobre su diagonal. Sin los resortes que la cruzan, las dos mitades quedan una
    sobre la otra y ningún resorte empuja."""
    m = T.malla(60.0, celdas=6)
    pliegue = ((0.0, 0.0), (60.0, 60.0))
    con, sin = T.Lona(m), T.Lona(m, pliegue=pliegue)
    assert len(con.pares) - len(sin.pares) == m.n - 1          # uno por celda de la diagonal
    X = np.column_stack([np.sort(m.P, axis=1), np.zeros(len(m.P))])   # las dos mitades, una sobre la otra
    e = [np.linalg.norm(X[L.pares[:, 1]] - X[L.pares[:, 0]], axis=1) / L.largos for L in (con, sin)]
    assert e[0].min() < 1e-9 and np.allclose(e[1], 1.0)
    # Sin ellos sigue siendo rígida en su plano: solo se mueve sin costo entera (correrse y girar).
    H = T.Lona(m, pliegue=pliegue, blando=1.0).evaluar(np.column_stack([m.P, np.zeros(len(m.P))]).ravel())[2]
    plano = np.ravel([[3 * i, 3 * i + 1] for i in range(len(m.P))])
    assert int(np.sum(np.linalg.eigvalsh(H.toarray()[np.ix_(plano, plano)]) < 1e-6)) == 3


def test_las_normales():
    m = T.malla_rect(40.0, 40.0, 4, 4)
    a = math.radians(30)
    X = np.column_stack([m.P[:, 0], m.P[:, 1] * math.cos(a), m.P[:, 1] * math.sin(a)])
    assert np.allclose(T.Lona(m).normales(X), [0.0, -math.sin(a), math.cos(a)])


def test_deformable_tiene_el_formato_acordado():
    m = T.malla(60.0, celdas=6)
    X = np.column_stack([m.P, np.ones(len(m.P))])
    d = T.deformable(m, [X, X + 0.5])
    assert d["idx"].dtype == np.int32 and d["idx"].shape == (len(m.idx), 3)
    assert d["uv"].dtype == np.float32 and d["uv"].shape == (len(m.P), 2)
    assert d["pos"].dtype == np.float32 and d["pos"].shape == (2, len(m.P), 3)
    assert len(d["ojales"]) == 8
