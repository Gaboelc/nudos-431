"""La «En la práctica» de la vuelta de escota (nudos/escenas33/escota.py): la cuerda del toldo que no alcanza el árbol C. Sin el
motor: con el atado guardado y el toldo del as de guía. Sin ellos, las que los piden se saltan."""
from pathlib import Path

import numpy as np
import pytest

from nudos import lugares as L
from nudos.escenas33 import comedor as Co, escota as S, puesto as P

CUADROS = Path("D:/nudos/cuadros/vuelta-de-escota")
CADA = 40


@pytest.fixture(scope="module")
def piloto():
    try:
        return Co.piloto()
    except (FileNotFoundError, RuntimeError) as e:
        pytest.skip(f"falta el toldo del as de guía: {e}")


@pytest.fixture(scope="module")
def atado():
    if not CUADROS.is_dir():
        pytest.skip("falta el atado guardado")
    from nudos.escenas33.al_dia import guardados
    return P.seguidos(guardados(CUADROS), 4, 0.2)


@pytest.fixture(scope="module")
def escota(atado, piloto):
    return S.armar(*atado, piloto, L.lugar("comedor").objeto("arbol-c").datos, 0.2)


def _gruesa(e):
    return e.cuerdas["gruesa"]["pos"]


def test_tiene_las_fases_que_piden_sus_planos(escota):
    assert list(escota.fases) == ["paso 1", "paso 2", "paso 3", "paso 4", "apretar", "al árbol", "viento"]
    f = list(escota.fases.values())
    assert all(a[1] == b[0] for a, b in zip(f, f[1:])) and f[-1][1] == len(escota.X) - 1
    assert len(escota.deformables["toldo"]["pos"]) == len(escota.X)


def test_no_tiene_fallas(escota):
    assert not escota.fallas, escota.fallas


def test_la_gruesa_sale_de_su_ojal_y_no_cambia_de_largo(escota, piloto):
    G = _gruesa(escota)
    k0 = Co.antes_del_viento(piloto)
    ojal = Co.cuerda(piloto, "lado-arbol", [k0])[0][0]
    ks = range(0, escota.fases["viento"][0] + 1, CADA)
    assert all(np.allclose(G[k][0], ojal, atol=0.02) for k in ks)
    largos = [P.largo(G[k]) for k in range(0, len(G), CADA)]
    assert max(largos) - min(largos) < 1.0


def test_en_el_viento_la_gruesa_sigue_a_su_ojal_y_el_arbol_no_se_mueve(escota, piloto):
    a, b = escota.fases["viento"]
    k0 = Co.antes_del_viento(piloto)
    ks = list(range(a, b + 1, CADA))
    ojal = Co.cuerda(piloto, "lado-arbol", [k0 + k - a for k in ks])[:, 0]
    assert np.abs(_gruesa(escota)[ks][:, 0] - ojal).max() < 0.05
    assert np.ptp(ojal, axis=0).max() > 5.0                             # y sí se mueve
    en_arbol = np.stack([escota.X[k][:1000] for k in ks])               # las vueltas y sus cotes
    assert np.abs(en_arbol - en_arbol[0]).max() < 0.02


def test_el_cordel_termina_en_un_nudo_en_el_arbol_c(escota):
    """La media llave y dos cotes: da la vuelta al tronco, sin meterse en él, y su chicote cuelga."""
    from nudos import utileria as U
    T = U.Tronco(L.lugar("comedor").objeto("arbol-c").datos)
    Q = np.asarray(escota.X[escota.fases["viento"][0]], float)
    ejes = np.array([[float(v) for v in T.eje(float(z))] for z in Q[:1000, 2]])
    v = Q[:1000, :2] - ejes
    ang, r = np.arctan2(v[:, 1], v[:, 0]), np.hypot(v[:, 0], v[:, 1])
    corteza = np.array([float(T.radio(a, float(z))) for a, z in zip(ang, Q[:1000, 2])])
    assert np.ptp(np.unwrap(ang)) > 1.5 * np.pi and (r - corteza).min() > 0.4
    assert Q[0, 2] < Q[1000, 2] - 5.0


def test_la_cara_de_la_ficha_mira_a_sus_tomas(atado, piloto):
    from nudos import planos as PL
    Xf = np.asarray(atado[0][-1], float)
    N = S.EnLaCuerda(Xf, S.partir(Xf), [4.3, 246.3, 138.3], [80.0, 420.0, 90.0], [80.7, 446.2, 87.0])
    assert np.allclose(N.R @ N.R.T, np.eye(3)) and np.linalg.det(N.R) == pytest.approx(1.0)
    toma = PL.tomas(L.lugar("comedor"), None, 16 / 9)["escota"]
    v = np.asarray(toma["pos"], float) - toma["target"]
    assert v @ N.R[:, 2] / np.linalg.norm(v) > 0.8


def test_al_apretar_las_dos_cuerdas_quedan_en_una_linea(escota):
    """La lona tira de una y el árbol, de la otra: la gruesa y el cordel van derechos, uno a continuación del otro."""
    k = escota.fases["viento"][0]
    X, G = np.asarray(escota.X[k], float), np.asarray(_gruesa(escota)[k], float)
    g = G[200] - G[0]
    c = X[-600] - X[-450]
    assert g @ c / np.linalg.norm(g) / np.linalg.norm(c) < -0.98 or g @ c / np.linalg.norm(g) / np.linalg.norm(c) > 0.98
    assert P.largo(G[:300]) - np.linalg.norm(G[299] - G[0]) < 0.3


def test_las_dos_cuerdas_no_se_atraviesan(escota, atado):
    """Las cruzan los del atado: con 12 y 8 mm, los ejes a 1,25 d."""
    from scipy.spatial import cKDTree
    for k in range(0, escota.fases["viento"][0], CADA):
        assert cKDTree(_gruesa(escota)[k]).query(np.asarray(escota.X[k]))[0].min() > 1.15, k
