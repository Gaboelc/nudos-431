"""La 25: los cruces se buscan por cajas, y salen los mismos que comparando todos los pares, bit a bit."""
import numpy as np
import pytest

from nudos import cruces
from nudos.cruces import cruces_2d


def cruces_de_antes(P, validos, h):
    """cruces_2d como era antes de la 25, sin periodo: todos los pares."""
    idx = np.nonzero(validos)[0]
    if len(idx) < 2:
        return []
    A, B = P[idx], P[idx + 1]
    i, j = np.triu_indices(len(idx), k=1)
    lejos = idx[j] - idx[i] >= 2
    i, j = i[lejos], j[lejos]
    Ai, Bi, Aj, Bj = A[i], B[i], A[j].copy(), B[j].copy()
    rr, ss = Bi - Ai, Bj - Aj
    qp = Aj - Ai
    rxs = rr[:, 0] * ss[:, 1] - rr[:, 1] * ss[:, 0]
    nz = np.abs(rxs) > 1e-12
    t = np.full(len(i), -1.0)
    v = np.full(len(i), -1.0)
    t[nz] = (qp[nz, 0] * ss[nz, 1] - qp[nz, 1] * ss[nz, 0]) / rxs[nz]
    v[nz] = (qp[nz, 0] * rr[nz, 1] - qp[nz, 1] * rr[nz, 0]) / rxs[nz]
    hit = nz & (t >= 0) & (t < 1) & (v >= 0) & (v < 1)
    out = []
    for k in np.nonzero(hit)[0]:
        sa, sb = (idx[i[k]] + t[k]) * h, (idx[j[k]] + v[k]) * h
        if any(abs(a - sa) < 0.3 and abs(b - sb) < 0.3 for a, b, _, _ in out):
            continue
        seno = abs(rxs[k]) / (np.linalg.norm(rr[k]) * np.linalg.norm(ss[k]))
        p = Ai[k] + t[k] * rr[k]
        out.append((float(sa), float(sb), float(seno), (float(p[0]), float(p[1]))))
    return out


def formas():
    rng = np.random.default_rng(25)
    t = np.linspace(0, 2 * np.pi, 701)
    yield "lissajous", np.column_stack([9 * np.sin(3 * t + 0.1), 7 * np.sin(4 * t)]), None
    yield "espiral de ida y vuelta", np.column_stack([t * np.cos(5 * t), t * np.sin(5 * t)])[np.r_[:701, 699:-1:-1]] \
        + np.linspace(0, 0.4, 1401)[:, None], None
    for k in range(4):
        yield f"al azar {k}", np.cumsum(rng.normal(0, 0.2, (500, 2)), axis=0), None
    yield "parada en x", np.column_stack([1e-9 * rng.normal(size=300), np.linspace(0, 60, 300)])[rng.permutation(300)] / 7, None
    # De una cuadrícula: los extremos tocan justo otros segmentos, hay puntos repetidos y tramos encimados.
    yield "en cuadrícula", rng.integers(0, 6, (120, 2)).astype(float) / 2, None
    yield "varias cuerdas", np.cumsum(rng.normal(0, 0.2, (500, 2)), axis=0), rng.random(499) > 0.1
    yield "lejos del origen", np.cumsum(rng.normal(0, 0.2, (300, 2)), axis=0) + [3e5, -2e5], None
    yield "con un tramo largo", np.r_[np.cumsum(rng.normal(0, 0.2, (300, 2)), axis=0), [[40.0, 1.0], [-40.0, 0.5]]], None
    P = np.cumsum(rng.normal(0, 0.2, (300, 2)), axis=0)
    P[150] = np.nan
    yield "con un punto que no es un número", P, None
    yield "sin cruces", np.column_stack([t, 0 * t]), None
    yield "tres tramos", rng.normal(size=(4, 2)), None


@pytest.mark.parametrize("nombre, P, validos", list(formas()), ids=lambda a: a if isinstance(a, str) else "")
def test_por_cajas_salen_los_mismos_bit_a_bit(nombre, P, validos):
    validos = np.ones(len(P) - 1, bool) if validos is None else validos
    antes = P.copy()
    with np.errstate(invalid="ignore"):
        hoy, esperado = cruces_2d(P, validos, 0.25), cruces_de_antes(P, validos, 0.25)
    assert hoy == esperado and repr(hoy) == repr(esperado)
    assert len(hoy) > 2 or nombre in ("sin cruces", "tres tramos", "parada en x")
    assert np.array_equal(P, antes, equal_nan=True)


def test_por_cajas_mira_muchos_menos_pares(monkeypatch):
    vistos = []
    hoy = cruces._cajas_que_se_tocan
    monkeypatch.setattr(cruces, "_cajas_que_se_tocan", lambda A, B: vistos.append(hoy(A, B)) or vistos[-1])
    t = np.linspace(0, 2 * np.pi, 2129)
    P = np.column_stack([30 * np.sin(3 * t + 0.1), 25 * np.sin(4 * t)])
    cruces_2d(P, np.ones(2128, bool), 0.25)
    (i, j), = vistos
    lo, hi = np.minimum(P[:-1], P[1:]), np.maximum(P[:-1], P[1:])
    separa = np.maximum(lo[i] - hi[j], lo[j] - hi[i])                     # de caja a caja, en x y en y
    assert 0 < separa.max() <= np.linalg.norm(np.diff(P, axis=0), axis=1).max() + 1e-12
    assert np.all(i < j) and len(i) < 0.05 * 2128 * 2127 / 2
    assert np.array_equal(np.lexsort((j, i)), np.arange(len(i)))          # en el orden de np.triu_indices


@pytest.mark.parametrize("L", [0.25, 1.0, 8.0])
def test_dos_casi_paralelos_que_el_redondeo_cruza(L):
    """Dos segmentos casi en la misma recta, uno después del otro, con un espacio en medio: con |rxs| apenas
    sobre 1e-12 la cuenta a veces los da por cruzados. Por cajas tienen que salir igual: por eso el aire."""
    rng = np.random.default_rng(1)
    separados = 0
    for _ in range(4000):
        a = rng.uniform(0.3, 1.2)
        r = L * np.array([np.cos(a), np.sin(a)])
        s = r + np.array([-r[1], r[0]]) * rng.uniform(1.01, 2.0) * 1e-12 / L ** 2
        p = rng.uniform(-L, L, 2)
        q = p + r * (1 + rng.uniform(0, 1e-4) * L ** 2) + rng.normal(0, 1e-16, 2) * L
        P = np.array([p, p + r, q, q + s])
        validos = np.array([True, False, True])
        esperado = cruces_de_antes(P, validos, 0.25)
        assert cruces_2d(P, validos, 0.25) == esperado
        separados += bool(esperado) and bool(np.any(np.minimum(q, q + s) > np.maximum(p, p + r)))
    assert separados > 10                  # de verdad pasa: sin el aire, estos se perderían


def test_un_segmento_largo_o_que_no_es_un_numero_compara_todos():
    for largo, todos in ((9.0, False), (11.0, True), (np.nan, True), (np.inf, True)):
        A = np.array([[0.0, 0.0], [100.0, 0.0], [200.0, 0.0]])
        B = A + [0.1, 0.0]
        B[1, 0] += largo
        i, j = cruces._cajas_que_se_tocan(A, B)
        assert (len(i) == 3) == todos


def test_con_periodo_se_comparan_todos(monkeypatch):
    """El mapa de un poste da la vuelta: ahí las cajas no dicen quién toca a quién."""
    monkeypatch.setattr(cruces, "_cajas_que_se_tocan", lambda A, B: pytest.fail("por cajas"))
    P = np.vstack([np.column_stack([np.linspace(-2, 2, 21), np.full(21, 9.9)]),
                   np.column_stack([np.zeros(21), np.linspace(-1, 1, 21) + 20.0])])
    validos = np.ones(len(P) - 1, bool)
    validos[20] = False
    assert len(cruces_2d(P, validos, 1.0, periodo=10.0)) == 1
