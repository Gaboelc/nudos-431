"""La «En la práctica» del pescador (nudos/escenas33/roto.py): el viento roto de la tienda. Sin el motor: con el atado guardado
del pescador y un viento de mentira. Sin ese atado, las que lo piden se saltan."""
import math
from pathlib import Path

import numpy as np
import pytest

from nudos import lugares as L
from nudos.escenas33 import puesto as P, roto as R
from nudos.escenas33.puntas import en_la_anilla

CUADROS = Path("D:/nudos/cuadros/pescador")


@pytest.fixture(scope="module")
def extremos():
    """El nudo de la anilla y el tensor de la estaca del viento roto, como en el lugar."""
    l = L.lugar("tienda")
    seno = en_la_anilla(l.objeto("anilla-alero-2"))
    return seno, L.tensor_hacia(L.tensor_de_la_ficha(), l.objeto("estaca-2").datos, seno[-1])


@pytest.fixture(scope="module")
def roto(extremos):
    if not CUADROS.is_dir():
        pytest.skip("falta el atado guardado")
    from nudos.escenas33.al_dia import guardados
    Xs, fases, fallas = P.seguidos(guardados(CUADROS), 6, 0.2)

    def sopla(C, fijos):
        s = np.linspace(0.0, 1.0, len(C))
        s[fijos] = np.round(s[fijos])
        return [C + np.outer(2.0 * math.sin(k / 5) * np.sin(math.pi * s), [1.0, 0, 0]) for k in range(1, 31)], [], {}
    return R.armar([np.asarray(x, float) for x in Xs], fases, fallas, *extremos, 0.2, sopla)


def _medio(e, k):
    """El centro del nudo: donde se cruzan las dos partes."""
    return L.nucleo(np.vstack([e.X[k], e.cuerdas["otra"]["pos"][k][:300]]))


def test_el_chicote_que_espera_cuelga_y_el_nudo_no_cambia():
    X = np.column_stack([np.linspace(-20, 20, 201), np.zeros(201), np.full(201, 45.0)])
    Q = R.cuelga_la_punta(X, [0.0, 0.0, 45.0], 1.0)
    cerca = X[:, 0] < R.CAE_DESDE
    assert np.allclose(Q[cerca], X[cerca]) and Q[-1, 2] < 36.0
    assert P.largo(Q) == pytest.approx(P.largo(X), rel=0.01) and P.quiebre(Q)[0] < 10.0
    assert np.allclose(R.cuelga_la_punta(X, [0.0, 0.0, 45.0], 0.0), X)


def test_la_cara_de_la_ficha_mira_a_sus_tomas(extremos):
    T = R.EnLaTienda(*extremos)
    assert np.allclose(T.R @ T.R.T, np.eye(3)) and np.linalg.det(T.R) == pytest.approx(1.0)
    c = L.lugar("tienda")
    from nudos import planos as PL
    toma = PL.tomas(c, None, 16 / 9)["pescador"]
    assert _u(np.asarray(toma["pos"], float) - toma["target"]) @ T.R[:, 2] > 0.8


def _u(v):
    return v / np.linalg.norm(v)


def test_el_roto_tiene_las_fases_que_piden_sus_planos(roto):
    assert list(roto.fases) == ["paso 1", "paso 2", "paso 3", "paso 4", "paso 5", "paso 6", "a la estaca", "viento"]
    f = list(roto.fases.values())
    assert all(a[1] == b[0] for a, b in zip(f, f[1:])) and f[-1][1] == len(roto.X) - 1


def test_el_roto_no_tiene_fallas(roto):
    assert not roto.fallas, roto.fallas


def test_la_parte_de_arriba_sigue_en_su_anilla_y_no_cambia_de_largo(roto, extremos):
    linea = roto.cuerdas["linea"]["pos"]
    largos = [P.largo(linea[k]) + P.largo(roto.X[k]) for k in range(0, len(roto.X), 25)]
    assert max(largos) - min(largos) < 1.0
    for k in range(0, len(roto.X), 25):
        assert np.allclose(linea[k][0], extremos[0][0], atol=0.02) and np.linalg.norm(linea[k][-1] - roto.X[k][0]) < 0.02


def test_la_parte_de_abajo_termina_en_el_tensor_de_su_estaca(roto, extremos):
    otra = roto.cuerdas["otra"]["pos"]
    k = roto.fases["viento"][0]
    assert np.allclose(otra[k][-1], extremos[1][-1], atol=0.02)
    largos = [P.largo(otra[i]) for i in range(0, len(otra), 25)]
    assert max(largos) - min(largos) < 0.03 * max(largos) and otra[:, :, 2].min() > 0.0


def test_mientras_se_ata_la_mano_queda_fuera_del_cuadro(roto):
    """Lo que la mano tiene no entra en la toma del atado: la parte de abajo va derecha hasta pasar el borde."""
    from nudos import planos as PL
    t = PL.tomas(L.lugar("tienda"), None, 16 / 9)["pescador"]
    ancho = 2 * np.linalg.norm(np.asarray(t["pos"], float) - t["target"]) * math.tan(math.radians(PL.FOV) / 2) * 16 / 9
    borde = t["target"][1] - ancho / 2
    P1 = roto.cuerdas["otra"]["pos"][900]
    dentro = P1[P1[:, 1] > borde]
    assert dentro[:, 2].min() > 5.0


@pytest.mark.parametrize("asp, area", [(16 / 9, None), (9 / 16, (0.05, 0.22, 0.95, 0.62))])
def test_el_pescador_ya_topado_cabe_entero_en_su_toma_de_cerca(roto, asp, area):
    """Las tomas que aprobó Gabriel (23 dic) miran el nudo de la escena, que cuelga más abajo que el del lugar."""
    from nudos import planos as PL
    from nudos.lado import proyectar
    toma = PL.tomas(L.lugar("tienda"), None, asp, area)["pescador-cerca"]
    for k in (roto.fases["paso 6"][1], *roto.fases["viento"]):
        Q = np.vstack([roto.X[k], roto.cuerdas["otra"]["pos"][k]])
        nudo = Q[np.linalg.norm(Q - _medio(roto, k), axis=1) < 5.0]
        en = proyectar(toma, nudo, (1.0, 1.0))
        assert len(nudo) > 100 and en.min() > 0.1 and en.max() < 0.9, (k, en.min(axis=0), en.max(axis=0))


def test_los_dos_nudos_se_topan_y_el_viento_los_mueve_juntos(roto):
    a, b = roto.fases["paso 6"]
    assert roto.medidas["corre"] > 15.0 and _medio(roto, b)[1] < _medio(roto, a)[1] - 5.0       # baja hacia la estaca
    v = roto.fases["viento"][0]
    k = v + 8
    dX = roto.X[k] - roto.X[v]
    dO = roto.cuerdas["otra"]["pos"][k][:200] - roto.cuerdas["otra"]["pos"][v][:200]
    assert np.linalg.norm(dX, axis=1).max() > 1.0 and np.linalg.norm(dX[-40:].mean(0) - dO.mean(0)) < 0.5


def test_nada_se_atraviesa(roto):
    from scipy.spatial import cKDTree
    for k in range(0, roto.fases["paso 6"][0], 40):
        d = cKDTree(roto.cuerdas["otra"]["pos"][k]).query(roto.X[k])[0]
        assert d.min() > 0.8, (k, d.min())
