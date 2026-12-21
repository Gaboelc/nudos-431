"""El refuerzo de cabo que sigue apretando en el video después de la pose de la ficha (Gabriel, 21 dic: «que quede
más apretado»): la curva del seno entra bajo las vueltas de encima, arrastra al chicote y las vueltas se juntan."""
import numpy as np
import pytest

from nudos import animar as an
from nudos.atraviesa import en_la_guia
from nudos.plantillas.refuerzo_apretar import JUNTAS, SIGUE, _CuerdaApretando, apretando


@pytest.fixture(scope="module")
def refuerzo():
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["refuerzo-de-cabo"])["refuerzo-de-cabo"]
    return m, an.de_plantilla(m.spec, 6)[0], {p.n: p for p in an.poses_plantilla(m)}


def test_sigue_apretando_solo_el_refuerzo_y_en_el_paso_de_tirar():
    assert SIGUE == {"refuerzo-de-cabo": "tirar"}


def test_sin_apretar_es_la_cuerda_de_la_ficha(refuerzo):
    m, cabo, _ = refuerzo
    from nudos.plantillas.refuerzo import Cuerda
    ficha = Cuerda(m.spec.plantilla, cabo)._paso("tirar")
    quieta = _CuerdaApretando(m.spec.plantilla, cabo, 0.0)._paso("tirar")
    a, b = np.vstack([ficha["X"], ficha["despues"]]), np.vstack([quieta["X"], quieta["despues"]])
    from scipy.spatial import cKDTree
    assert cKDTree(a).query(b)[0].max() < 0.1 and cKDTree(b).query(a)[0].max() < 0.1


def test_apretada_la_curva_queda_bajo_las_vueltas_y_las_vueltas_juntas(refuerzo):
    m, cabo, _ = refuerzo
    n = m.spec.plantilla.vueltas
    c = _CuerdaApretando(m.spec.plantilla, cabo, 1.0)
    x = [float(c._x_vuelta(c.uc + k * c.C)) for k in range(1, 2 * n + 2)]
    assert np.allclose(np.diff(x), JUNTAS)
    # La curva, entre las dos últimas vueltas enteras; en la ficha, afuera de la última.
    assert x[2 * n - 2] < c.x_ap < x[2 * n - 1]
    assert _CuerdaApretando(m.spec.plantilla, cabo, 0.0).x_ap > x[2 * n]
    P, _ = apretando(m.spec.plantilla, cabo, 1.0)
    assert cabo.penetracion(P) < 0.05
    # Nada hace un escalón: las vueltas de encima quedan a lo más a 2,3 d del cabo (con los puentes de la ficha, a 3).
    X, _, r = cabo.cilindricas(P)
    assert (r[(X > -16.0) & (X < -1.0)] - cabo.rb).max() < 2.3


def test_solo_cambia_el_final_del_video(refuerzo):
    m, cabo, PP = refuerzo
    assert [n for n, p in PP.items() if p.sigue is not None] == [6]
    M, B = PP[6].intermedia, PP[6]
    # La pose 3 ya quedaba a 0,198 d de su ficha antes del apretado (21 dic): no es de esto.
    assert [f for f in an.comprobar_poses_plantilla(list(PP.values()), cabo) if not f.startswith("Paso 3:")] == []
    # El chicote de más va acostado y derecho después de la punta de la ficha.
    k = int(np.ceil((M.o + M.largo) / M.h)) + 1
    cola = M.X[k:]
    assert (len(cola) - 1) * M.h > an.COLA_SIGUE - 1.0
    assert np.ptp(cola[:, 2]) < 1e-6
    d = np.diff(cola, axis=0)
    assert np.allclose(d, d[0])
    # Al apretar, el chicote entra y todavía asoma por la punta del cabo.
    assert 0.0 < B.X[-1, 0] < M.X[-1, 0] - 10.0


def test_la_guia_pasa_por_la_ficha_y_sigue_apretando(refuerzo):
    m, cabo, PP = refuerzo
    A, B = PP[5], PP[6]
    tr = an._tramo_plantilla(A, B)
    F0, F = tr.fases["apretar"]
    assert F == len(tr.guia) - 1 == len(tr.visible) - 1 == len(tr.mezcla) - 1
    assert np.allclose(tr.guia[F0].G, B.intermedia.X) and np.allclose(tr.guia[-1].G, B.X)
    sigue = tr.guia[F0:]
    assert en_la_guia(sigue[::2]) == []
    for c in sigue[::4]:
        seg = np.linalg.norm(np.diff(c.G, axis=0), axis=1) / B.h
        assert seg.min() > 0.8 and seg.max() < 1.3
    # La primera vuelta no se corre: se aprieta tirando del extremo corto.
    P, s0 = apretando(m.spec.plantilla, cabo, 0.0)
    k = int(np.argmin(np.linalg.norm(B.intermedia.X - an._en_curva(P, [s0])[0], axis=1)))
    assert np.linalg.norm(B.X[k] - B.intermedia.X[k]) < 1.0
