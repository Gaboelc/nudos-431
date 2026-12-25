"""Las poses de los pasos 1 a 5 de la cabeza de turco en el video, y la de su error (nudos/poses_turco.py)."""
import numpy as np
import pytest
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree

from nudos import animar as an, cache, parar_anillo as PA, poses_turco as T
from nudos.cruces import emparejar, encontrar_cruces, ocurrencias
from nudos.fisica.contacto import DMIN


@pytest.fixture(scope="module")
def modelo(turco_del_video):
    return turco_del_video


@pytest.fixture(scope="module")
def poses(modelo):
    return T.poses(modelo)


def _dobleces(X) -> np.ndarray:
    v = np.diff(X, axis=0)
    v /= np.linalg.norm(v, axis=1)[:, None]
    return np.degrees(np.arccos(np.clip((v[1:] * v[:-1]).sum(axis=1), -1.0, 1.0)))


def test_son_los_cinco_pasos_con_una_sola_cuerda(modelo, poses):
    assert [p.n for p in poses] == [1, 2, 3, 4, 5]
    assert len({len(p.X) for p in poses}) == 1 and len({p.h for p in poses}) == 1
    assert all(p.o == pytest.approx(PA.LLEVA) for p in poses)               # todo el firme de más, en todos
    assert poses[-1].cola == 0.0 and all(p.modo == "punta" and p.enhebra for p in poses[1:])
    # El 5 sigue desde la punta del 4, y no desde la del 3.
    assert poses[4].r1 == pytest.approx(len(modelo.pasos[3].puntos), abs=2)


def test_las_de_1_2_3_y_5_son_las_de_siempre(poses):
    assert an.comprobar_poses([p for p in poses if p.n != 4]) == []


def test_la_del_4_es_la_ficha_salvo_su_punta(modelo, poses):
    p, r = poses[3], modelo.pasos[3]
    a, b = p.tramo_ficha()
    s = np.arange(len(r.puntos)) * r.h
    aparta = cKDTree(CubicSpline(s, r.puntos)(np.linspace(0, s[-1], 6000))).query(p.X[a:b + 1])[0]
    punta = int(round(T.SUELTA / p.h)) + 1
    assert aparta[:-punta].max() < an.TOL_FICHA
    assert 0.1 < aparta[-punta:].max() < 0.5                                 # sube, y menos de medio diámetro


def _cruces(p) -> tuple[list, list, list]:
    """Los cruces de la cuerda entera de una pose, la altura de sus dos pasadas y cuáles son de lo que se ve en la ficha: los demás
    son de la cola, que en la ficha no está."""
    s = np.arange(len(p.X)) * p.h
    cruces = encontrar_cruces(p.X, p.h)
    alto = [(np.interp(c.sa, s, p.X[:, 2]), np.interp(c.sb, s, p.X[:, 2])) for c in cruces]
    return cruces, alto, [i for i, c in enumerate(cruces) if max(c.sa, c.sb) <= p.o + p.largo]


@pytest.mark.parametrize("n", range(1, 6))
def test_los_cruces_de_cada_pose_son_los_de_la_ficha(modelo, poses, n):
    """La misma secuencia, con su encima y su debajo y con las mismas etiquetas, en la cuerda del video."""
    cruces, alto, en = _cruces(poses[n - 1])
    sec = modelo.spec.pasos[n - 1].secuencia
    suyos = [cruces[i] for i in en]
    ets = emparejar(suyos, sec)
    assert ets is not None
    assert [ets[i] + ("O" if alto[en[i]][cual] > alto[en[i]][1 - cual] else "U")
            for _, i, cual in ocurrencias(suyos)] == list(sec)
    assert len(cruces) - len(en) == (2 if n == 4 else 0)                     # la cola cruza el nudo solo en el 4


def test_la_cola_del_4_pasa_por_encima_de_dos_pasadas(poses):
    p = poses[3]
    fin = p.o + p.largo
    cruces, alto, en = _cruces(p)
    for i in set(range(len(cruces))) - set(en):
        c = cruces[i]
        assert min(c.sa, c.sb) < fin < max(c.sa, c.sb)
        assert alto[i][int(c.sb > c.sa)] > alto[i][int(c.sb < c.sa)]


def test_quieto_el_4_no_resalta_la_cola(modelo, poses):
    """Sus dos cruces no son del paso 4: la cola se resalta solo mientras la mano la mete."""
    p, r = poses[3], modelo.pasos[3]
    assert p.resaltado == pytest.approx((p.o + r.resaltado[0], p.o + p.largo))
    assert p.resaltado_al_moverse == pytest.approx((p.resaltado[0], (len(p.X) - 1) * p.h))


def test_la_cola_del_4_ni_choca_ni_hace_un_codo_y_descansa_en_la_mesa(poses):
    p = poses[3]
    pares = cKDTree(p.X).query_pairs(DMIN, output_type="ndarray")
    assert not (np.abs(pares[:, 0] - pares[:, 1]) * p.h > 1.5).any()
    assert _dobleces(p.X).max() < _dobleces(p.ficha).max() + 0.5
    tramos = np.linalg.norm(np.diff(p.X, axis=0), axis=1)
    assert tramos.min() > 0.995 * p.h and tramos.max() < 1.005 * p.h
    assert p.X[:, 2].min() > 0.49
    lejos = p.X[int((p.o + p.largo + 12.0) / p.h):]
    assert lejos[:, 2].max() < 0.6                                           # a 12 d de la punta, ya acostada
    v = lejos[-1, :2] - lejos[0, :2]
    # De lado para la cámara: ni se aleja de ella ni viene hacia ella.
    al_fondo = np.array([-np.sin(an.CAMARA_AZ), np.cos(an.CAMARA_AZ)])
    assert abs(v @ al_fondo) < 0.3 * np.linalg.norm(v) and v[0] > 0


def test_el_5_es_la_forma_con_que_empieza_el_anillo(modelo, poses):
    X = PA.parar(modelo).X[0]
    assert X.shape == poses[-1].X.shape
    assert np.abs(X - poses[-1].X).max() < 0.02


def test_el_error_parte_del_paso_1(modelo, poses):
    A, E = T.pose_error(modelo)
    assert (A.n, E.n) == (1, 2) and np.array_equal(A.X, poses[0].X)
    assert an.comprobar_poses([A, E]) == [] and E.modo == "punta" and E.enhebra


def test_no_entra_en_la_huella_de_lo_atado_ni_de_los_modelos():
    for raiz in ("nudos.animar", "nudos.construir"):
        assert "nudos.poses_turco" not in cache.cierre(raiz)
