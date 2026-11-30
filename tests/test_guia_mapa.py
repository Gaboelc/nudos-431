"""T21e: la guía de la eslinga de andamio en el mapa del tablón (nudos/guia_mapa.py).

El 28 nov, el motor no la sabía atar: las guías de animar.py llevan cada nodo en línea recta de un
paso al siguiente, y sobre el tablón esa recta atraviesa la madera. Aquí se comprueba la guía sin el
motor: que vaya de la pose de un paso a la del siguiente, que no entre en el tablón ni baje de la
mesa, que no junte dos tramos de la cuerda y que no la estire ni la doble sobre sí misma.
"""
import numpy as np
import pytest

from nudos.animar import _solido_libre, poses_video
from nudos.guia_mapa import (BLANDO, PENETRA, _cara, _tope, clave, levantada, partes, planear, revisar,
                             tramo)


@pytest.fixture(scope="module")
def eslinga(modelo_eslinga_de_andamio):
    modelo = modelo_eslinga_de_andamio
    PV = poses_video(modelo)
    return modelo, PV, _solido_libre(modelo.spec, PV[-1].n)


def test_lo_que_hace_cada_paso_de_la_eslinga(eslinga):
    _, PV, tab = eslinga
    pasos = list(zip(PV[:-1], PV[1:]))
    assert [planear(A, B, tab).receta for A, B in pasos] == ["levantar", "salir", "entrar"]
    p2, p3, p4 = (partes(A, B) for A, B in pasos)
    h = PV[-1].h
    # Paso 2: la 1 pasa por encima de la 2; la punta se queda y el firme corre lo que gana la ficha.
    assert p2.queda == "punta" and p2.a[1] == p2.b[1]
    assert p2.a[0] - p2.b[0] == round((PV[0].o - PV[1].o) / h)
    # Paso 3: el seno sale más allá de la punta, y entra por el firme todo el depósito.
    assert p3.queda == "punta" and p3.a[0] - p3.b[0] == round(PV[1].o / h) and PV[2].o == 0.0
    # Paso 4: el anillo entra por la punta; el firme se queda y la cola sale por la punta.
    assert p4.queda == "firme" and p4.a[0] == p4.b[0]
    assert p4.a[1] - p4.b[1] == round((PV[2].fin - PV[3].fin) / h)
    # Lo que no cambia es la mayor parte: en el paso 4, la vuelta 1 y la 3 con su chicote.
    assert p4.a[0] * h > 30.0 and (len(PV[3].X) - 1 - p4.b[1]) * h > 30.0


def test_la_guia_no_atraviesa_el_tablon_ni_la_cuerda(eslinga):
    _, PV, tab = eslinga
    for A, B in zip(PV[:-1], PV[1:]):
        tr = tramo(A, B, tab)
        assert np.array_equal(tr.guia[0].G, A.X) and np.array_equal(tr.guia[-1].G, B.X)
        assert all(len(g.G) == len(B.X) for g in tr.guia)
        r = revisar(tr.guia, tab, B.h)
        # Lo que entran las poses de la ficha (hasta 0,04 d) y el tope blando, nada más.
        assert r["entra"] <= PENETRA + BLANDO, (B.n, r)
        assert r["baja"] <= 0.01, (B.n, r)
        assert r["cerca"] >= 0.85, (B.n, r)
        assert r["tramo"][0] >= 0.6 and r["tramo"][1] <= 1.05, (B.n, r)
        assert set(tr.fases) >= {"asentar"} and tr.fases["asentar"][1] == len(tr.guia) - 1


def test_la_guia_va_suave(eslinga):
    # En cada forma clave, cada punto cambia de rumbo sin pararse ni dar un tirón, y la cuerda que
    # corre no frena en seco: la guía no acelera como un brinco del motor (360 d/s²) en ningún nodo.
    # El 29 nov llegaba a 670 d/s² al pasar de levantar a tirar en el paso 3.
    from nudos.fisica.atar import FPS
    _, PV, tab = eslinga
    for A, B in zip(PV[:-1], PV[1:]):
        G = np.array([g.G for g in tramo(A, B, tab).guia])
        a = np.linalg.norm(G[2:] - 2 * G[1:-1] + G[:-2], axis=2) * FPS * FPS
        assert a.max() < 300, (B.n, float(a.max()))


def test_el_tope_blando():
    x = np.linspace(-1.0, 1.0, 2001)
    y = _tope(x, 0.0)
    assert np.array_equal(y[x >= 0], x[x >= 0])
    assert y.min() >= -BLANDO - 1e-12 and np.all(np.diff(y) >= 0)
    d = np.diff(y) / np.diff(x)
    assert abs(d[999] - d[1000]) < 0.05      # sin escalón de pendiente en el tope (seco sería 1)


def test_bajo_el_tablon_nada_se_levanta(eslinga):
    _, PV, tab = eslinga
    # 1 sobre las caras de arriba, de delante y de atrás; 0 debajo, donde solo cabe una cuerda.
    assert np.allclose(_cara(tab, np.radians([0.0, 90.0, -90.0, 180.0])), [1.0, 1.0, 1.0, 0.0])
    # La cuerda que va bajo el tablón en el paso 4 (entre él y la mesa) queda donde está.
    X = PV[-1].X
    K = clave(tab, X)
    abajo = (K.x < -1.0) & (np.abs(X[:, 1]) < tab.ay - 1.0) & (X[:, 2] < 1.0)
    assert abajo.sum() > 20
    L = levantada(tab, K, 1.3, np.ones(len(X)))
    assert np.allclose(L.P[abajo], X[abajo])


def test_lo_que_pasa_por_debajo_no_sube_contra_lo_de_encima(eslinga):
    _, PV, tab = eslinga
    # En el paso 4, la 2 que baja por detrás pasa bajo la 1 (el cruce 1): aflojada, subía contra
    # ella y la guía las juntaba a 0,79 d. Con el resto de la cuerda, ahí no sube.
    A, B = PV[2], PV[3]
    p = partes(A, B)
    resto = np.vstack([B.X[:p.b[0]], B.X[p.b[1] + 1:]])
    seg = B.X[p.b[0]:p.b[1] + 1]
    K = clave(tab, seg)
    from scipy.spatial import cKDTree
    arbol = cKDTree(resto)
    d0, _ = arbol.query(seg)
    con = levantada(tab, K, 0.6, np.ones(len(seg)), resto)
    d_con, _ = arbol.query(con.P)
    assert np.all(d_con >= np.minimum(d0, 0.95) - 0.05)


@pytest.fixture(scope="module")
def con_error(eslinga):
    """Las poses del error de la eslinga (el seno por debajo de la 1 y la 3) y de su terminado."""
    from nudos.animar import pasos_con_error, pose_error, poses_con_error
    modelo, _, tab = eslinga
    A, E = pose_error(modelo)
    pasos = pasos_con_error(modelo.spec)
    return modelo, A, poses_con_error(modelo, pasos), tab


def test_el_terminado_con_el_error_tiene_su_trazado(con_error):
    """El paso 4 con el error va con el trazado de la especificación: conserva los cruces del error, con
    el mismo encima o debajo, y la cuerda del video."""
    from nudos.cruces import encima, etiqueta
    modelo, A, (E, T), _ = con_error
    assert T.n == 4 and len(T.X) == len(E.X) and T.paso is modelo.spec.error.terminado[0]
    de = lambda sec: {(etiqueta(t), i) for t in sec for i in [encima(t)]}   # noqa: E731
    assert de(T.esperada) == de(E.esperada) and len(T.esperada) == 10
    assert np.allclose(np.linalg.norm(np.diff(T.X, axis=0), axis=1), T.h, rtol=0.02)


def test_el_seno_sale_por_debajo(con_error):
    """La guía del error alza la 1 y la 3, desliza el seno por debajo, pegado a la tabla, y baja todo; y
    la del terminado es la del paso 4. Ninguna junta dos tramos ni atraviesa el tablón."""
    _, A, (E, T), tab = con_error
    for P, Q, receta, nombres in ((A, E, "debajo", ["alzar", "tirar", "bajar"]),
                                  (E, T, "entrar", ["pasar", "deslizar", "apretar"])):
        plan = planear(P, Q, tab)
        assert plan.receta == receta and plan.nombres == nombres
        tr = tramo(P, Q, tab)
        assert np.array_equal(tr.guia[0].G, P.X) and np.array_equal(tr.guia[-1].G, Q.X)
        r = revisar(tr.guia, tab, Q.h)
        assert r["entra"] <= PENETRA + BLANDO and r["baja"] <= 0.03, r
        assert r["cerca"] >= 0.85, r
        assert r["tramo"][0] >= 0.6 and r["tramo"][1] <= 1.05, r
    from nudos.fisica.atar import FPS
    G = np.array([g.G for g in tramo(A, E, tab).guia])
    a = np.linalg.norm(G[2:] - 2 * G[1:-1] + G[:-2], axis=2) * FPS * FPS
    assert a.max() < 300, float(a.max())


def test_el_paso_bien_hecho_sigue_saliendo_por_encima(eslinga):
    """Los pasos de la ficha no usan la receta nueva."""
    _, PV, tab = eslinga
    assert planear(PV[1], PV[2], tab).receta == "salir"
