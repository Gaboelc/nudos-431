"""T21e: la tela del motor, el toldo de «En la práctica» del as de guía (nudos/fisica/tela.py).

Con una tela chica (60 d de lado), para que las pruebas sean rápidas; el toldo de verdad es la misma
malla con 375 d.
"""
import numpy as np
import pytest

from nudos.fisica import tela as T


def _chica():
    return T.malla(lado=60.0, celdas=6)


def _cumbrera(z=40.0):
    xs = np.linspace(-80, 80, 801)
    return T.Cilindros(np.column_stack([xs, np.zeros_like(xs), np.full_like(xs, z)]))


def test_los_ojales_caen_en_vertices():
    m = T.malla()
    assert m.n == 31 and len(m.P) == 961
    assert m.uv.min() == 0.0 and m.uv.max() == 1.0
    assert float(m.area.sum() * T.GRAMAJE) == pytest.approx(1.35, rel=1e-9)   # 3 × 3 m de lona
    oj = m.ojales()
    centros = [tuple(m.P[o[0]]) for o in oj]
    a, b, c = T.OJAL_ADENTRO, T.LADO - T.OJAL_ADENTRO, T.LADO / 2
    # El orden acordado con T22c: las esquinas 0 a 3 y el medio de los bordes 0-1, 1-2, 2-3 y 3-0.
    assert centros == [(a, a), (b, a), (b, b), (a, b), (c, a), (b, c), (c, b), (a, c)]
    assert all(len(o) == 5 for o in oj)


def test_la_tela_se_apoya_en_la_cumbrera_sin_atravesarla():
    m = _chica()
    t = T.Tela.colocar(m, origen=[-30.0, -30.0, 45.0], eje_u=[1, 0, 0], eje_v=[0, 1, 0])
    cum = _cumbrera()
    for _ in range(40):
        X = t.cuadro([cum])
    assert not np.isnan(X).any()
    # Cae sobre la cumbrera y se dobla a los dos lados, sin pasar por ella.
    assert cum.arbol.query(X)[0].min() >= cum.radio + T.GROSOR - 0.05
    assert X[:, 2].min() < 35.0
    assert X[:, 2].max() < 45.0


def test_la_tela_da_lo_mismo_dos_veces():
    m = _chica()
    cum = _cumbrera()
    finales = []
    for _ in range(2):
        t = T.Tela.colocar(m, origen=[-30.0, -30.0, 45.0], eje_u=[1, 0, 0], eje_v=[0, 1, 0])
        for _ in range(10):
            X = t.cuadro([cum])
        finales.append(X)
    assert np.array_equal(finales[0], finales[1])


def test_la_mano_no_tira_mas_que_su_fuerza():
    m = _chica()
    t = T.Tela.colocar(m, origen=[-30.0, -30.0, 0.5], eje_u=[1, 0, 0], eje_v=[0, 1, 0])
    v = m.ojales()[0][0]
    fijo = m.ojales()[2][0]
    p0, q0 = t.x[v].copy(), t.x[fijo].copy()
    # Una esquina queda quieta y la mano lleva la opuesta lejos, más de lo que la tela da.
    t.pegadas += [T.Pegada(fijo, lambda s: q0),
                  T.Pegada(v, lambda s: p0 + np.array([-1.0, -1.0, 0.0]) * min(s, 0.5) * 100.0, fuerza=3.0)]
    fuerzas = []
    for _ in range(45):
        X = t.cuadro([])
        fuerzas.append(T.fuerza_de(t.pegadas[1], X, t.t))
    assert max(fuerzas) <= 3.0 + 1e-9
    assert fuerzas[-1] == pytest.approx(3.0)        # se detuvo: la tela tira con toda su fuerza
    assert float((X[v] - p0) @ np.array([-1.0, -1.0, 0.0])) > 0.3   # y la tela se estiró hacia la mano


def test_el_viento_empuja_la_tela():
    m = _chica()
    finales = []
    for viento in (None, T.Viento(np.array([0.0, 1.0, 0.0]), lambda s: 8.0)):
        t = T.Tela.colocar(m, origen=[-30.0, 0.0, 70.0], eje_u=[1, 0, 0], eje_v=[0, 0, -1],
                           viento=viento)
        # Colgada de las dos esquinas de arriba, como una bandera.
        for k in (0, 1):
            w = m.ojales()[k][0]
            p = t.x[w].copy()
            t.pegadas.append(T.Pegada(w, (lambda q: (lambda s: q))(p)))
        for _ in range(30):
            X = t.cuadro([])
        finales.append(X)
    assert finales[1][:, 1].mean() > finales[0][:, 1].mean() + 1.0


def test_rafagas_suben_de_a_poco():
    p = T.rafagas(desde=1.0, subir=4.0, maxima=10.0, semilla=3)
    assert p(0.5) == 0.0 and p(1.0) == 0.0
    vals = [p(1.0 + k * 0.01) for k in range(1, 1000)]
    assert max(vals) <= 10.0 and min(vals) >= 0.0
    # Sin saltos: cambia menos de 25 Pa/s (la rampa sube a lo sumo 4,7 Pa/s y las ondas, 15).
    assert max(abs(b - a) for a, b in zip(vals, vals[1:])) < 0.25
    assert p(2.0) == T.rafagas(desde=1.0, subir=4.0, maxima=10.0, semilla=3)(2.0)


def test_deformable_tiene_el_formato_acordado():
    m = _chica()
    t = T.Tela.colocar(m, origen=[0.0, 0.0, 1.0], eje_u=[1, 0, 0], eje_v=[0, 1, 0])
    cuadros = [t.x.copy(), t.cuadro([])]
    d = T.deformable(m, cuadros)
    assert d["idx"].dtype == np.int32 and d["idx"].shape == (len(m.idx), 3)
    assert d["uv"].dtype == np.float32 and d["uv"].shape == (len(m.P), 2)
    assert d["pos"].dtype == np.float32 and d["pos"].shape == (2, len(m.P), 3)
    assert len(d["ojales"]) == 8


def test_la_fila_de_la_cumbrera_queda_sobre_su_riel():
    # La fila del medio de la tela sobre una cuerda a lo largo de x; una esquina tira hacia abajo de
    # un solo lado. Con los cilindros solos, la fila resbalaba por el costado de la cuerda.
    m = _chica()
    t = T.Tela.colocar(m, origen=[-30.0, -30.0, 41.0], eje_u=[1, 0, 0], eje_v=[0, 1, 0])
    fila = np.array([m.vertice(m.n // 2, j) for j in range(m.n)])
    assert np.allclose(t.x[fila, 1], 0.0)
    xs = np.linspace(-80, 80, 641)
    linea = np.column_stack([xs, np.zeros_like(xs), np.full_like(xs, 40.0)])
    q = t.x[m.ojales()[0][0]].copy()
    t.pegadas.append(T.Pegada(m.ojales()[0][0], lambda s: q + np.array([0.0, 0.0, -30.0]) * min(1.0, s), fuerza=5.0))
    for _ in range(60):
        X = t.cuadro([T.Cilindros(linea), T.Riel(fila, linea)])
    dentro = np.abs(X[fila, 0]) < 28.0
    assert np.all(X[fila[dentro], 2] >= 40.0 + 0.5 + T.GROSOR - 0.05)
    assert np.all(np.abs(X[fila, 1]) < 1.0)
