"""T21e: «En la práctica» del as de guía, en el árbol del comedor (nudos/practica.py).

Lo que se comprueba sin el motor: la gaza alrededor del tronco, las poses con largo fijo, el apoyo
que suelta lo que cuelga, el paso de rodear el tronco y el toldo en rombo. El atado con el motor
(una hora) lo corre `prueba-falla`.
"""
import math

import numpy as np
import pytest

from nudos import practica as P
from nudos.animar import _distancia_a, comprobar_poses
from nudos.cruces import encontrar_cruces, secuencia_obtenida


@pytest.fixture(scope="module")
def arbol(modelo_as_de_guia):
    m = modelo_as_de_guia
    fichas, poses = P.fichas_arbol(m.spec, m)
    return m, fichas, poses


def test_la_gaza_rodea_el_tronco(arbol):
    m, fichas, _ = arbol
    C = P.centro_tronco()
    for f, r in zip(fichas, m.pasos):
        X = f.puntos
        # El cuerpo del nudo es el de la ficha (remuestreado cada h del video) y la secuencia no
        # cambia; la ficha nueva va justo cada h.
        assert np.allclose(np.linalg.norm(np.diff(X, axis=0), axis=1), f.h, atol=0.005)
        a = int(math.floor(f.entra_nueva / f.h - 1e-9))
        assert _distancia_a(X[:a + 1], np.asarray(r.puntos, float)) < 0.01
        assert list(secuencia_obtenida(X, f.h, encontrar_cruces(X, f.h), None)) == list(r.esperada or [])
        # Rodea el tronco sin tocar la corteza: apretada desde la gaza de la ficha, floja antes.
        d = np.linalg.norm(X[:, :2] - C, axis=1)
        assert d.min() >= P.radio_camino() - 1e-6
        nombre = P._gaza_de(m.spec, m.spec.pasos[f.n - 1])[0]
        if nombre == "gaza":
            assert d.min() < P.radio_camino() + 0.1
        else:
            assert d.min() > P.radio_camino() + 1.0
        # Da toda la vuelta: pasa por detrás del tronco.
        detras = X[np.abs(X[:, 0]) < 1.0]
        assert detras[:, 1].min() < C[1] - P.radio_camino() + 0.5


def test_las_poses_del_arbol(arbol):
    _, fichas, poses = arbol
    assert comprobar_poses(poses) == []
    assert len({len(p.X) for p in poses}) == 1
    flojas = [p for p, f in zip(poses, fichas) if f.camino.radio > P.radio_camino() + 0.5]
    assert flojas and all(p.n < 4 for p in flojas)
    for p in flojas:
        # La gaza floja guarda la cuerda de más, sin inflarse: la cinta del paso 4 la achica.
        assert p.bolsa_ficha is None and p.bolsa is not None and p.cola == 0.0
    # El primer tramo de la cumbrera sigue al firme de la ficha en el último paso.
    assert poses[-1].o == pytest.approx(P.PRIMER_TRAMO, abs=poses[-1].h)


def test_el_apoyo_suelta_lo_que_cuelga():
    from nudos.fisica.atar import CuadroGuia
    esc = P.Escena()
    x0, x1, y0, y1 = P.APOYO
    adentro = np.array([[0.0, 0.0, 0.5], [x0 + 5, y1 - 5, 0.5]])
    afuera = np.array([[0.0, y1 + 3, 0.5], [x1 + 2, 0.0, 0.5]])
    assert np.all(esc.apoyado(adentro) == 1.0) and np.all(esc.apoyado(afuera) == 0.0)
    # El tronco va en ARBOL_A y el firme apunta al árbol B.
    assert np.allclose(esc.mundo([[0.0, -P.TRONCO_Y, 0.0]])[0, :2], P.ARBOL_A)
    assert np.allclose(esc.firme, [1.0, 0.0, 0.0])
    G = np.vstack([[0.0, y1 + 40, 0.55], [0.0, y1 + 20, 0.55], [0.0, 10.0, 0.55], [0.0, 0.0, 0.55]])
    g = CuadroGuia(G=G, k=np.full(4, 5.0), manos=np.array([0]), largos=np.full(3, 10.0), curvatura=None)
    esc.ancla = np.array([-100.0, 0.0, P.CUMBRERA_Z])
    w = esc.al_mundo(g)
    assert np.allclose(w.k, [0.0, 0.0, 5.0, 5.0])
    assert np.allclose(w.suelto, [0.0, 1.0, 0.0, 0.0])        # la mano del firme no va suelta
    assert np.allclose(w.G[2:], esc.mundo(G[2:]))
    assert np.allclose(w.G[0], esc.ancla)                     # la mano del firme, quieta en el ancla


def test_lo_que_sale_del_apoyo_cuelga(arbol):
    _, fichas, poses = arbol
    esc = P.Escena()
    esc.ancla = esc.ancla_de(poses[-1])
    # La mano del firme queda a la altura de la cumbrera, hacia el árbol B, FLOJO_FIRME más cerca.
    assert esc.ancla[2] == pytest.approx(P.CUMBRERA_Z, abs=0.1)
    assert esc.ancla[0] > P.ARBOL_A[0] + P.TRONCO_Y + P.APOYO[3]
    P0, _ = P.rodear(poses[0], fichas)
    for p in (P0, poses[-1]):
        X = P.colgada(esc, p)
        apoyado = esc.apoyado(p.X) >= 1.0
        assert np.allclose(X[apoyado], esc.mundo(p.X)[apoyado])
        assert np.allclose(X[0], esc.ancla)
        l = np.linalg.norm(np.diff(X, axis=0), axis=1)
        assert np.allclose(l[: int(np.argmax(apoyado))], p.h, atol=0.02)    # la catenaria no estira
        assert X[:, 2].min() < P.CUMBRERA_Z - 5.0                          # y cuelga
    # Al empezar cuelga mucho más que al final: el nudo sube la cuerda que pide.
    assert P.colgada(esc, P0)[:, 2].min() < P.colgada(esc, poses[-1])[:, 2].min() - 30.0


def test_el_arbol_da_sus_mallas():
    con, sin = P.Arbol(True).mallas_motor(0.56), P.Arbol(False).mallas_motor(0.56)
    assert len(con) == 2 and len(sin) == 1
    tronco = sin[0].V
    r = np.linalg.norm(tronco[:, :2] - np.array(P.ARBOL_A), axis=1)
    assert np.allclose(r, P.RADIO_A - 0.56)
    losa = con[1].V
    # La cara de arriba del apoyo deja la cuerda apoyada a la altura de la cumbrera, como la mesa.
    assert losa[:, 2].max() == pytest.approx(P.ALTURA_APOYO - 0.5)


def test_rodear_empieza_junto_al_tronco(arbol):
    _, fichas, poses = arbol
    P0, tr = P.rodear(poses[0], fichas)
    P1 = poses[0]
    cam = fichas[0].camino
    # La punta empieza donde la gaza llega al tronco, y la cuerda mide lo mismo.
    assert np.linalg.norm(P0.X[-1, :2] - cam.centro) <= cam.radio + 0.5
    L = lambda X: float(np.sum(np.linalg.norm(np.diff(X, axis=0), axis=1)))   # noqa: E731
    assert L(P0.X) == pytest.approx(L(P1.X), rel=2e-3)
    # La guía corre por el camino de la pose 1: empieza en P0 y termina en P1.
    n = tr.fases["rodear"][1]
    assert np.allclose(tr.guia[0].G, P0.X, atol=1e-6)
    assert np.allclose(tr.guia[n].G, P1.X, atol=1e-6)
    paso = [float(np.max(np.linalg.norm(tr.guia[f + 1].G - tr.guia[f].G, axis=1))) for f in range(n)]
    assert max(paso) * 60 < P.VEL_RODEAR * 1.05


def test_el_prusik_va_en_la_cumbrera():
    xs = np.arange(-190.0, -300.0, -0.2)
    x = np.column_stack([xs, np.zeros_like(xs), np.full_like(xs, P.CUMBRERA_Z)])
    k = P.nodo_prusik(x)
    assert abs(x[k, 0] - P.PRUSIK_X) < 0.11


def test_el_toldo_va_en_rombo():
    from nudos.fisica.tela import malla
    m = malla()
    oj = [o[0] for o in m.ojales()]
    X = P._en_el_toldo(m, doblado=False)
    r = 260.2
    esperado = [(-r, 0.0), (0.0, -r), (r, 0.0), (0.0, r)]     # cumbrera −x, lado −y, cumbrera +x, lado +y
    for k, (x, y) in enumerate(esperado):
        assert X[oj[k], 0] == pytest.approx(x, abs=0.1) and X[oj[k], 1] == pytest.approx(y, abs=0.1)
    D = P._en_el_toldo(m, doblado=True)
    assert D[:, 1].min() >= P.DOBLADO_Y - 1e-6 and D[:, 2].max() < 1.0
    # Doblado por la diagonal de la cumbrera: los ojales de los lados quedan uno sobre el otro.
    assert np.allclose(D[oj[1], :2], D[oj[3], :2]) and D[oj[1], 2] > D[oj[3], 2]


def test_la_mesa_se_arma_sin_espejos_ni_choques():
    """La mesa del amarre cuadrado, con un amarre de prueba (unos cuadros quietos): cada junta termina
    donde la pone T22c, la pata explicada se ata acostada como la cruz de la ficha, el segundo costado
    se ata fuera de la mesa, y ningún palo pasa por debajo de la tierra."""
    from nudos.anfitrion import Cruz
    from nudos.spec import cargar
    from nudos.utileria import lugar
    spec = cargar("amarre-cuadrado")
    X = [np.zeros((4, 3))] * 120
    m = P.armar_mesa(spec, X, None, {}, [])
    cocina = lugar("cocina")
    finales = [np.asarray(M) for _, _, _, Ms in cocina.copias for M in Ms]
    assert [np.allclose(j["matriz"][-1], M) for j, M in zip(m.juntas, finales)] == [True] * 8
    for j in m.juntas:
        R = j["matriz"][:, :3, :3]
        assert np.allclose(np.linalg.det(R), 1.0)                     # solo giros, nunca un espejo
    J0 = m.juntas[0]["matriz"][0]
    assert np.allclose(J0[:3, :3], np.eye(3)) and J0[2, 3] == pytest.approx(0.0)   # la cruz de la ficha, en la tierra
    assert all(int(j["atado"][0]) == (0 if k == 0 else -1) for k, j in enumerate(m.juntas))
    # El segundo costado se ata fuera de la mesa (sus palos no pisan los del primero, acostado o parado).
    f_ata = int(np.argmax(m.juntas[4]["atado"] >= 0))
    assert m.juntas[4]["matriz"][f_ata][0, 3] > 98.0 + 20.0
    # Nada baja de la tierra: los extremos de cada palo, con su radio, siempre por encima.
    r = Cruz(spec.anfitrion).radio
    for nombre, M in m.movimientos.items():
        o = cocina.objeto(nombre)
        if o.tipo != "palo":
            continue
        for p in (o.datos["a"], o.datos["b"]):
            z = M[:, 2, :3] @ np.asarray(p, float) + M[:, 2, 3]
            assert z.min() >= float(o.datos["r"]) - 1e-6 - (r if nombre.startswith("pata") else 0.0)
    assert all(np.allclose(M[-1], np.eye(4)) for M in m.movimientos.values())
    # Ningún objeto atraviesa a otro en ningún cuadro (las ollas esperaban dentro de la pila de tablas).
    assert m.fallas == []
    # Las ollas bajan derecho, una tras otra, de fuera del cuadro, y la mesa cargada queda quieta 3 s.
    nombres = P.cosas_de_la_mesa(cocina)
    assert nombres[:3] == ["olla-1", "olla-2", "taza-1"] and not {"olla-3", "taza-2", "taza-3"} & set(nombres)
    F = m.cuadros
    a0, b0 = m.fases["ollas"]
    assert [m.fases[n][0] - a0 for n in nombres] == [round(60 * 1.9) * k for k in range(len(nombres))]
    assert m.fases[nombres[-1]][1] == b0 and F - 1 - b0 == 180
    for n in nombres:
        a, b = m.fases[n]
        M = m.movimientos[n]
        assert b - a == 90 and np.allclose(M[:, 0, 3], 0) and np.allclose(M[:, 1, 3], 0)
        assert M[a, 2, 3] == pytest.approx(150.0) and M[b, 2, 3] == pytest.approx(0.0)
        assert a == 0 or M[a - 1, 2, 3] > 10000.0                      # antes de su turno no se ve
        assert (np.diff(M[a:b + 1, 2, 3]) <= 1e-9).all()               # siempre baja


def test_la_olla_grande_va_de_ultima():
    """La olla de 40 cm, que pone la utilería, se apoya de última, esté donde esté en la lista."""
    from nudos import utileria as U
    from types import SimpleNamespace
    cocina = U.lugar("cocina")
    grande = U.olla("olla-grande", (0.0, -10.0, 93.75), 25.0, 24.0)
    objetos = [o for o in cocina.objetos if o.nombre != "olla-4"]     # la de la cocina, si ya la trae
    k = next(i for i, o in enumerate(objetos) if o.nombre == "olla-1")
    otra = SimpleNamespace(objetos=[*objetos[:k], grande, *objetos[k:]])
    assert P.cosas_de_la_mesa(otra) == ["olla-1", "olla-2", "taza-1", "olla-grande"]
