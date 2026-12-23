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


# --------------------------------------------------------------------------
# Los dobleces que se guardan (prueba: `guarda`, apagada)
# --------------------------------------------------------------------------
def _cilindro(m, k, z=0.0):
    """La tela enrollada a lo largo de x con la curvatura k."""
    a = m.P[:, 0] * k
    return np.column_stack([np.sin(a) / k, m.P[:, 1], z + (1 - np.cos(a)) / k])


def test_sin_guardar_es_la_de_siempre():
    L = T.Lona(T.malla_rect(40.0, 30.0, 4, 3))
    assert L.dobleces is None
    x = np.random.default_rng(2).normal(size=3 * L.n)
    a, b = L.evaluar(x), L.evaluar(x, roce=False)
    assert a[0] == b[0] and np.array_equal(a[1], b[1]) and (a[2] != b[2]).nnz == 0


def test_la_energia_de_los_dobleces():
    """El gradiente y el Hessiano del roce son los de su energía, con unos dobleces trabados y otros corridos."""
    m = T.malla_rect(40.0, 30.0, 5, 4)
    L = T.Lona(m, guarda=0.004)
    rng = np.random.default_rng(3)
    x0 = (_cilindro(m, 1 / 30) + rng.normal(scale=0.02, size=(L.n, 3))).ravel()
    L.dobleces.empezar(x0)
    x = x0 + rng.normal(scale=0.02, size=x0.size)
    pega = np.abs(L.dobleces.medida(x) - L.dobleces.r) <= L.dobleces.tope
    assert 5 < pega.sum() < len(pega) - 5
    E, g, H = L.dobleces.evaluar(x, 2)
    assert L.dobleces.evaluar(x, 0) == E and np.array_equal(L.dobleces.evaluar(x, 1)[1], g)
    paso = 1e-6 * np.eye(len(x))
    assert np.allclose([(L.dobleces.evaluar(x + d, 0) - L.dobleces.evaluar(x - d, 0)) / 2e-6 for d in paso], g, atol=1e-7)
    assert np.allclose([(L.dobleces.evaluar(x + d, 1)[1] - L.dobleces.evaluar(x - d, 1)[1]) / 2e-6 for d in paso],
                       H.toarray(), atol=1e-7)
    assert np.linalg.eigvalsh(H.toarray()).min() > -1e-9
    assert np.allclose(g.reshape(-1, 3).sum(axis=0), 0.0, atol=1e-12)          # el roce no empuja la tela entera


@pytest.mark.parametrize("nx", [10, 20])
def test_el_roce_no_cambia_al_mover_la_tela_entera(nx):
    """Doblada, guarda su doblez aunque gire: la medida de cada doblez es la misma."""
    m = T.malla_rect(40.0, 20.0, nx, 5)
    X, q = _cilindro(m, 1 / 12), T.Lona(m, guarda=0.05).dobleces
    q.empezar(X)
    antes = q.medida(X)
    c, s = math.cos(2.0), math.sin(2.0)
    Y = X @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) + [100.0, 20.0, -30.0]
    q.empezar(Y)
    assert np.allclose(q.medida(Y), antes, atol=1e-9) and np.abs(antes).max() > 0.1


def test_el_doblez_sigue_mas_alla_de_180():
    """Al cerrar un doblez hasta 180° y un poco más, su medida no salta de lado."""
    m = T.malla_rect(20.0, 10.0, 2, 1)
    q = T.Lona(m, guarda=0.05).dobleces
    e = int(np.flatnonzero(np.all(m.P[q.vs[:, :2]][:, :, 0] == 10.0, axis=1))[0])
    vistos, lados = [], set()
    for g in range(5, 200, 5):
        a = math.radians(g)
        X = np.column_stack([m.P, np.zeros(len(m.P))])
        X[m.P[:, 0] > 10.0, 0], X[m.P[:, 0] > 10.0, 2] = 10.0 + 10.0 * math.cos(a), 10.0 * math.sin(a)
        q.empezar(X)
        q.terminar(X)
        vistos.append(abs(q.c[e]))
        lados.add(np.sign(q.c[e]))
        assert vistos[-1] == pytest.approx(10.0 * 2 * math.sin(a / 2), abs=1e-6)
    assert len(lados) == 1


def _suelta(m, X, guarda, segundos=4.0):
    """La tela suelta en X, sin peso y con el aire espeso, hasta que se queda quieta. Da su curvatura media."""
    from nudos.fisica.conjunto import Conjunto, PiezaLona
    L = T.Lona(m, k_cortar=2.0, flexion=0.06, guarda=guarda, dobladillo=0.0)
    L.peso = np.zeros(L.n)
    if guarda:
        L.dobleces.empezar(X)
        L.dobleces.terminar(X)
    c = Conjunto([(PiezaLona(L, cn=0.0, ct=0.0, capa=0.0, interno=0.01), X)], rho=0.0, visc=2e-5)
    for _ in range(int(segundos * 60)):
        c.paso(1 / 60)
    assert c.sin_converger == 0
    q = L.dobleces or T.Lona(m, guarda=1.0).dobleces
    q.empezar(c.x)
    vertical = np.ptp(m.P[q.vs[:, :2]][:, :, 0], axis=1) == 0
    return float(np.mean(np.abs(q.medida(c.x)[vertical]) / (3.0 / T.Lona(m)._aristas[2][vertical])))


def test_lo_que_guarda_un_doblez():
    """Suelta desde un rollo de radio 8: sin roce, queda lisa; con él, con la curvatura `guarda`, en cualquier malla;
    un doblez que no pasa del tope no deja nada."""
    for nx in (12, 24):
        m = T.malla_rect(36.0, 6.0, nx, nx // 6)
        X = _cilindro(m, 1 / 8)
        assert _suelta(m, X, 0.0) < 0.002
        assert _suelta(m, X, 0.03) == pytest.approx(0.03, rel=0.12)
    m = T.malla_rect(36.0, 6.0, 12, 2)
    assert _suelta(m, _cilindro(m, 0.006), 0.03) < 0.001


def test_lo_que_se_deshace_no_se_recuerda(monkeypatch):
    """Un subpaso que se parte en dos no deja su doblez: da lo mismo que dos pasos."""
    from nudos.fisica import conjunto as C
    m = T.malla_rect(24.0, 12.0, 6, 3)

    def uno():
        L = T.Lona(m, guarda=0.02)
        return C.Conjunto([(C.PiezaLona(L), _cilindro(m, 1 / 10, 50.0))]), L.dobleces
    a, _ = uno()
    a.paso(1 / 120)
    dos, qd = uno()
    dos.paso(1 / 240)
    dos.paso(1 / 240)
    monkeypatch.setattr(C, "MAX_NEWTON", a.newton - 1)
    b, qb = uno()
    b.paso(1 / 120)
    assert b.partidos >= 1
    if b.partidos == 1 and b.sin_converger == 0:
        assert np.allclose(b.x, dos.x, atol=1e-6) and np.allclose(qb.r, qd.r, atol=1e-6)
