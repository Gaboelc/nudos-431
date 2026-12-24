"""Los troncos de la leña en «En la práctica» (nudos/escenas33): la pieza común (`tronco`) y la escena del tronco disparejo.
Sin el motor: los cuadros del atado son todos el nudo apretado de su ficha, guardado en `tests/datos` (lo hizo
`utileria.apretado`)."""
from pathlib import Path

import numpy as np
import pytest

from nudos import lugares as L
from nudos import planos as PL
from nudos.escenas33 import ESCENAS, disparejo as D, puesto as P, tronco as T

DATOS = Path(__file__).parent / "datos"
TRONCO = {"a": [0.0, -60.0, 8.0], "b": [0.0, 60.0, 4.5], "r": [7.5, 4.0]}


@pytest.fixture(scope="module")
def lena():
    return L.lugar("lena")


# --------------------------------------------------------------------------
# La pieza común
# --------------------------------------------------------------------------
def test_el_lomo_dobla_la_mesa_sin_acercar_la_cuerda_ni_meterla_en_nada():
    lomo = T.Lomo(TRONCO, (0.0, 0.0), (1.0, 0.0, 0.0))
    v = np.arange(-80.0, 80.0, 0.25)
    for q in (-70.0, -55.0, 0.0, 40.0, 58.0, 75.0):
        X = lomo.poner(np.full(len(v), q), v, np.full(len(v), T.SUELO))
        paso = np.linalg.norm(np.diff(X, axis=0), axis=1)
        assert abs(paso - 0.25).max() < 0.03 if abs(q) < 60 else paso.max() < 0.35
        assert X[:, 2].min() > T.SUELO - 1e-6
        assert T.al_tronco(X, TRONCO) > 0.45
        assert P.quiebre(X)[0] < 8.0


def test_lo_que_va_encima_en_la_ficha_va_por_afuera_en_el_tronco():
    lomo = T.Lomo(TRONCO, (0.0, 0.0), (1.0, 0.0, 0.0))
    v = np.linspace(-20.0, 20.0, 81)
    abajo, encima = (lomo.poner(np.zeros(81), v, np.full(81, z)) for z in (0.5, 1.5))
    assert np.linalg.norm(encima - abajo, axis=1) == pytest.approx(np.ones(81), abs=1e-6)


def test_estira_corre_cada_parte_entera_y_nunca_junta():
    e = T.Estira([(6.0, 6.0, 0.0), (12.0, np.inf, 30.0)], [(6.0, 6.0, 0.0), (9.0, 14.0, 5.0), (20.0, np.inf, 40.0)])
    q = np.linspace(-40.0, 40.0, 4001)
    c = e(q)
    assert (np.diff(c) >= np.diff(q) - 1e-9).all()
    adentro = np.abs(q) <= 6.0
    assert np.array_equal(c[adentro], q[adentro])
    assert c[(q >= 9.0) & (q <= 14.0)] == pytest.approx(q[(q >= 9.0) & (q <= 14.0)] + 5.0)
    assert c[q <= -12.0] == pytest.approx(q[q <= -12.0] - 30.0)


def test_el_ritmo_no_lleva_la_cuerda_mas_aprisa_que_una_mano():
    mide = lambda k: 4.0 if 100 <= k < 140 else 0.2                       # noqa: E731
    ks = T.ritmo(mide, 300, lleva=60.0, aprisa=3.0)
    assert ks[0] == 0 and ks[-1] == 299 and (np.diff(ks) > 0).all()
    aprisa = (ks[:-1] >= 110) & (ks[:-1] < 130)                           # lejos de los cambios, que van repartidos
    assert 4.0 * P.FPS * np.diff(ks)[aprisa].max() < 66.0
    assert np.diff(ks).max() < 3.0 * 1.05


def test_la_gaza_abraza_el_tronco_y_sus_patas_salen_sin_esquinas():
    lomo = T.Lomo(TRONCO, (0.0, 0.0), (1.0, 0.0, 0.0))
    nudo = np.array([26.0, 0.0, 6.0])
    A = T.aro(lomo, 15.0, nudo)
    s = (A - lomo.a) @ lomo.w
    C, r = lomo.eje(np.array([15.0]))
    assert s == pytest.approx(np.full(len(A), 15.0))
    assert np.linalg.norm(A - C, axis=1) == pytest.approx(np.full(len(A), r[0] + 0.5))
    p, tp = nudo + [0.0, -3.0, 0.0], np.array([0.0, -1.0, 0.0])
    tensa = T.pata(p, tp, A[0], A[0] - A[1])
    floja = T.pata(p, tp, A[0], A[0] - A[1], largo=P.largo(tensa) + 2.0, comba=(1.0, 0.0, 0.0))
    assert P.largo(floja) == pytest.approx(P.largo(tensa) + 2.0, abs=0.01)
    for C_ in (tensa, floja):
        assert P.quiebre(T.desde(C_, 0.0, 0.25, 0, int(P.largo(C_) / 0.25) - 1))[0] < 12.0
    with pytest.raises(ValueError):
        T.pata(p, tp, A[0], A[0] - A[1], largo=P.largo(tensa) - 3.0)


def test_juntas_ve_la_cuerda_pegada_a_otra_metida_en_el_tronco_y_en_la_tierra():
    x = np.arange(-30.0, 30.0, 0.25)
    sana = np.column_stack([x, np.zeros_like(x), np.full_like(x, 20.0)])
    vuelta = np.vstack([sana, sana[::-1] + [0.0, 0.0, 1.2]])
    assert T.juntas([vuelta], 0.25, TRONCO)[0] == []
    pegada = np.vstack([sana, sana[::-1] + [0.0, 0.0, 0.6]])
    assert len(T.juntas([pegada], 0.25, TRONCO)[0]) == 1
    fallas, peor = T.juntas([sana, sana - [0.0, 0.0, 19.8]], 0.25, TRONCO)
    assert len(fallas) == 2 and peor["tronco"][1] == peor["tierra"][1] == 1
    # Con el tronco corrido, la misma cuerda ya no lo toca.
    M = np.eye(4)
    M[1, 3] = 90.0
    assert T.al_tronco(sana - [0.0, 0.0, 15.0], TRONCO, M) > 0.5 > T.al_tronco(sana - [0.0, 0.0, 15.0], TRONCO)


# --------------------------------------------------------------------------
# La silla de bombero en el tronco disparejo
# --------------------------------------------------------------------------
@pytest.fixture(scope="module")
def silla(lena):
    """La silla ya apretada en todos los cuadros: lo que se prueba es lo que la escena le hace."""
    X = np.load(DATOS / "silla-apretada.npz")["X"].astype(float)
    fases = {f"paso {k}": (2 * k - 2, 2 * k) for k in range(1, 8)}
    toma = PL.tomas(lena, None, 16 / 9)["silla-cerca"]
    return D.armar([X] * 15, fases, [], lena.objeto(D.ESCENA).datos, (0.0, 1.0, 0.0), (toma["pos"], toma["target"]))


def test_el_disparejo_esta_en_ESCENAS_con_las_fases_que_piden_sus_planos(silla):
    assert D.ESCENA in ESCENAS
    planos = list(PL.PLANOS[D.ESCENA]) + [p for r in PL.REEL[D.ESCENA] for p in r]
    for m in (m for p in planos for m in p.motor):
        assert PL.fase({"fases": silla.fases}, m.de) is not None, m.de
    a = [silla.fases[f] for f in ("paso 5", "ajustar", "paso 6", "paso 7", "arrastrar")]
    assert [x[1] for x in a[:3]] == [x[0] for x in a[1:4]]
    assert a[4] == (a[3][1] + 1, len(silla.X) - 1)


def test_el_disparejo_no_tiene_fallas(silla):
    assert silla.fallas == []


def test_cada_gaza_crece_hasta_la_punta_de_su_tronco_y_mide_lo_mismo_al_arrastrar(silla, lena):
    d = lena.objeto(D.ESCENA).datos
    a, b = np.asarray(d["a"]), np.asarray(d["b"])
    L_ = float(np.linalg.norm(b - a))
    w = (b - a) / L_
    antes, despues = silla.X[silla.fases["paso 7"][1]], silla.X[silla.fases["arrastrar"][0]]
    s = (antes - a) @ w
    encima = np.abs(antes[:, 1] - a[1]) < 6.0
    assert -8.0 < s[encima].min() < D.DE_LA_PUNTA and L_ - D.DE_LA_PUNTA < s[encima].max() < L_ + 8.0
    s = (despues - a) @ w
    for q in (D.DE_LA_PUNTA, L_ - D.DE_LA_PUNTA):                  # abrazan el tronco, por detrás y por debajo
        X = despues[np.abs(s - q) < 0.3]
        assert X[:, 1].min() < a[1] - 5.0 and X[:, 1].max() > a[1]
    grande, chica = max(silla.medidas["gazas"]), min(silla.medidas["gazas"])
    assert grande > chica + 5.0


def test_el_tronco_avanza_con_la_cuerda_ya_tensa_y_su_camara_sigue_al_nudo(silla):
    i0, i1 = silla.fases["arrastrar"]
    y = silla.movimientos[D.ESCENA][:, 1, 3]
    assert (y[:i0 + 1] == 0).all() and y[i1] == pytest.approx(D.AVANZA) and (np.diff(y) >= 0).all()
    k = i0 + int(np.argmax(y[i0:] > 5.0))
    corre = silla.X[i1] - silla.X[k] - [0.0, y[i1] - y[k], 0.0]
    assert np.abs(corre).max() < 1e-3                                     # ya tensa, la silla no cambia de forma
    cam = silla.datos["sigue"]["silla-cerca"]
    assert len(cam) == len(silla.X) and np.abs(cam[i1, [1, 4]] - cam[k, [1, 4]] - (y[i1] - y[k])).max() < 1e-6
