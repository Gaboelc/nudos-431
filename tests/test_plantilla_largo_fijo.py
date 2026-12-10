"""T21d: una plantilla atada con largo fijo, con la cuerda que sale de la mano.

En un amarre la cuerda pasa por debajo de un palo que descansa sobre ella en la mesa, y ahí solo cabe
la punta: la mano lleva lo que falta sin que se vea y la cuerda nueva sale de ella, quieta donde la
dibuja el paso (`poses_plantilla`, `_tramo_plantilla`, `animar_plantilla`). La cuerda tiene siempre
los mismos nodos: lo que está en la mano espera donde va a quedar, sin dibujarse (`cuerda_visible`).
"""
import types

import numpy as np
import pytest

from nudos.animar import (COLA_MANO, LLEGA_MIN, VEL_SERIE, PoseVideo, TrazadoError, _serie, _tramo_plantilla,
                          animar_plantilla,
                          comprobar_poses_plantilla, cuerda_visible, de_plantilla, poses_plantilla,
                          visibles)
from nudos.fisica.atar import FPS, CuadroGuia, comprobar, seguir
from nudos.fisica.calidad import BRINCO, SECO, largo, medir


@pytest.fixture(scope="module")
def poses_amarre(modelo_amarre_cuadrado):
    return poses_plantilla(modelo_amarre_cuadrado)


def test_las_poses_del_amarre_miden_lo_mismo(modelo_amarre_cuadrado, poses_amarre):
    PP = poses_amarre
    N = len(modelo_amarre_cuadrado.pasos[-1].puntos)
    assert {len(p.X) for p in PP} == {N}
    total = (N - 1) * PP[0].h
    # Cada pausa muestra la ficha hasta el hito y la cola en la mano; la última, la cuerda entera.
    for p in PP[:-1]:
        assert p.visible == pytest.approx(p.largo + COLA_MANO)
        assert p.resaltado[1] == pytest.approx(p.largo)
    assert PP[-1].visible == pytest.approx(total) and PP[-1].cola == 0.0
    assert [p.visible for p in PP] == sorted(p.visible for p in PP)
    # Cada paso tiende cuerda nueva desde la mano: ninguno rehace lo que ya se veía.
    assert not any(p.rehace for p in PP)
    solido, _ = de_plantilla(modelo_amarre_cuadrado.spec, 2)
    # Lo que está en la mano en una pose es lo mismo en la siguiente: al salir no salta.
    assert comprobar_poses_plantilla(PP, solido) == []


def test_lo_que_esta_en_la_mano_no_se_ve():
    X = np.column_stack([np.arange(11) * 0.2, np.zeros(11), np.zeros(11)])
    V, s = cuerda_visible(X, 0.2, 1.1)
    # En una recta, la curva suave de la punta es la recta.
    assert len(V) == 7 and s[-1] == pytest.approx(1.1) and np.allclose(V[-1], [1.1, 0, 0])
    assert np.allclose(s[:-1], np.arange(6) * 0.2)
    # Junto a un nodo, la punta lo reemplaza: un tramo tan corto doblaría la malla.
    V, s = cuerda_visible(X, 0.2, 1.21)
    assert len(V) == 7 and s[-2] == pytest.approx(1.0) and s[-1] == pytest.approx(1.21)
    V, s = cuerda_visible(X, 0.2, None)
    assert len(V) == 11 and visibles(None, 0.2, 11) == 11


def test_la_mano_tiende_la_cuerda_quieta(modelo_amarre_cuadrado, poses_amarre):
    # Las vueltas que completan la serie (paso 3): la cuerda sale de la mano y queda quieta donde la
    # dibuja el paso, y la mano va más despacio en las curvas, sin cambios de rapidez en seco.
    spec = modelo_amarre_cuadrado.spec
    A, B = poses_amarre[1], poses_amarre[2]
    assert _serie(spec, 3) and not _serie(spec, 2)
    tr = _tramo_plantilla(A, B, serie=True)
    h = B.h
    n = [len(g.G) for g in tr.guia]
    assert n == sorted(n) and n[0] == visibles(A.visible, h, len(B.X)) and n[-1] == visibles(B.visible, h, len(B.X))
    a0 = n[0]
    for g in tr.guia:
        assert np.allclose(g.G[a0:], B.X[a0:len(g.G)])           # lo que sale queda donde lo dibuja B
    assert np.allclose(tr.guia[0].G, A.X[:a0]) and np.allclose(tr.guia[-1].G, B.X[:n[-1]])
    f1 = tr.fases["tender"][1]
    U = np.array(tr.visible[:f1 + 1])
    v = np.diff(U) * FPS
    assert U[0] == pytest.approx(A.visible) and U[-1] == pytest.approx(B.visible)
    assert np.all(v >= -1e-9) and v[0] < 1.0 and v[-1] < 1.0
    # La punta, con lo que se ve de cada cuadro de la guía: su rapidez cambia sin frenadas en seco
    # y no acelera como un brinco.
    punta = np.array([cuerda_visible(np.vstack([g.G, B.X[len(g.G):]]), h, u)[0][-1]
                      for g, u in zip(tr.guia, U)])
    rapidez = np.linalg.norm(np.diff(punta, axis=0), axis=1) * FPS
    assert rapidez.max() <= 1.05 * VEL_SERIE
    assert np.max(np.abs(np.diff(rapidez)) * FPS) < SECO
    acel = np.linalg.norm(np.diff(punta, n=2, axis=0), axis=1) * FPS ** 2
    assert acel.max() < BRINCO


def _recta(N, h, z=0.55):
    return np.column_stack([np.arange(N) * h, np.zeros(N), np.full(N, z)])


def test_la_cuerda_sale_de_la_mano_con_el_motor():
    # Una cuerda recta sobre la mesa: se ve hasta 4 d y la mano tiende el resto. Lo que sale entra
    # quieto donde esperaba, la cuerda tiene siempre los mismos nodos y nada se mueve.
    h, N = 0.2, 61
    X = _recta(N, h)
    A = PoseVideo(1, X.copy(), h, 0.0, 2.0, 2.0, X[:11], h, (0.0, 2.0), None, "mano", visible=4.0)
    B = PoseVideo(2, X.copy(), h, 0.0, 12.0, 0.0, X, h, (2.0, 12.0), None, "mano", visible=12.0)
    a = animar_plantilla(A, B)
    assert a.fallas == []
    assert {len(x) for x in a.X} == {N}
    assert len(a.visible) == len(a.X) and a.visible == sorted(a.visible)
    assert np.allclose(a.X[0], X) and np.allclose(a.X[-1], X)
    assert max(float(np.max(np.linalg.norm(x - X, axis=1))) for x in a.X) < 0.05
    bajo, alto = a.medidas["largo"]
    assert 0.995 <= bajo and alto <= 1.005


def _vuelta_atras(h=0.2):
    """Una cuerda sobre la mesa que va 4 d a lo largo de x, da media vuelta y vuelve a 1,1 d de lo que
    ya estaba: la pose B. En la A, lo que ya se ve (hasta σ = 4) está 0,2 d más cerca de por donde
    vuelve la cuerda, como la esquina de la primera vuelta del amarre cuadrado tallado en el paso 3,
    que el primer ahorcado aprieta en el paso 4."""
    from nudos.animar import _uniforme
    a = np.linspace(-np.pi / 2, np.pi / 2, 60)
    xy = np.vstack([np.column_stack([np.linspace(0, 4, 60), np.zeros(60)]),
                    np.column_stack([4 + 0.55 * np.cos(a), 0.55 + 0.55 * np.sin(a)])[1:],
                    np.column_stack([np.linspace(4, 0, 60), np.full(60, 1.1)])[1:]])
    P = np.column_stack([xy, np.full(len(xy), 0.55)])
    largo_total = float(np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1)))
    N = int(round(largo_total / h)) + 1
    B = _uniforme(P, N)
    h = largo_total / (N - 1)
    nA = visibles(4.0, h, N)
    return B, h, nA


def test_lo_que_ya_se_ve_deja_lugar_a_la_cuerda_que_sale():
    """Si en la pose A lo que ya se ve estorba por donde sale la cuerda nueva, llega a la pose B antes
    de que salga (`_llega_plantilla`): en el paso 4 del amarre cuadrado tallado, la esquina de la
    primera vuelta seguía a 0,93 d del primer ahorcado cuando salía de la mano, y el motor no podía
    seguir. Si no estorba, va de A a B en todo el paso, como antes."""
    from nudos.animar import VEL_REPETIR, _llega_plantilla, _recorrido_plantilla
    B, h, nA = _vuelta_atras()
    N = len(B)
    hacia = B.copy()
    hacia[:nA, 1] += 0.2                  # lo que ya se ve, 0,2 d más cerca de por donde vuelve
    lejos = B.copy()
    lejos[:nA, 1] -= 0.2                  # o 0,2 d más lejos
    PB = PoseVideo(2, B, h, 0.0, (N - 1) * h, 0.0, B, h, (4.0, (N - 1) * h), None, "mano", visible=(N - 1) * h)
    for X, estorba in ((hacia, True), (lejos, False)):
        PA = PoseVideo(1, X, h, 0.0, 4.0, 0.0, X[:nA], h, (0.0, 4.0), None, "mano", visible=4.0)
        U = _recorrido_plantilla(B, h, PA.visible, PB.visible, VEL_REPETIR)
        F = len(U) - 1
        llega = _llega_plantilla(PA, PB, U, h)
        tr = _tramo_plantilla(PA, PB)
        if not estorba:
            assert llega == F
            continue
        # Cuando la cuerda que vuelve ya salió de la mano, lo que ya se veía está donde lo deja B, a
        # 1,1 d de ella (sin contar lo que está a menos de 1,5 d a lo largo de la cuerda, que no choca).
        sale = next(f for f, u in enumerate(U) if u > 4.0 + 0.55 * np.pi + 0.5)
        assert 0 < llega < sale < F
        G = tr.guia[sale].G
        assert np.allclose(G[:nA], B[:nA])
        i, j = np.meshgrid(np.arange(nA), np.arange(nA, len(G)), indexing="ij")
        lejos_a_lo_largo = (j - i) * h > 1.6
        assert np.linalg.norm(G[i] - G[j], axis=2)[lejos_a_lo_largo].min() > 1.05
        # Antes, a ese cuadro todavía iba camino de B, más cerca de la cuerda que sale.
        w = float(np.clip(sale / F, 0, 1))
        w = w ** 3 * (w * (6 * w - 15) + 10)
        antes = X[:nA] + w * (B[:nA] - X[:nA])
        assert np.linalg.norm(antes[:, None] - G[None, nA:], axis=2)[lejos_a_lo_largo].min() < 1.0


def test_comprobar_sabe_de_los_nodos_que_salen():
    # El motor agrega los nodos donde los pone la guía, y `comprobar` revisa el paso desde ahí.
    h = 0.2
    X = _recta(31, h)

    def cuadro(n):
        return CuadroGuia(G=X[:n].copy(), k=np.full(n, 5.0), manos=np.array([0]), largos=np.full(n - 1, h),
                          curvatura=np.zeros((n - 2, 3)), largo_fijo=True)

    c = seguir(X[:10], [cuadro(n) for n in (10, 12, 15, 15, 20)])
    assert [len(x) for x in c.X] == [10, 12, 15, 15, 20] and sorted(c.anadido) == [1, 2, 4]
    assert np.allclose(c.anadido[2], X[12:15])
    assert comprobar(c.X, medio=c.medio, anadido=c.anadido) == []
    assert any("sin decir cómo" in f for f in comprobar(c.X))


def test_la_calidad_mide_la_punta_que_se_ve():
    # La punta que sale de la mano entra a la medida como un nodo más; el largo es el que se da.
    X = _recta(20, 0.2)
    cuadros = [X.copy() for _ in range(30)]
    puntas = [np.array([1.0 + 0.1 * k, 0.0, 0.55]) for k in range(30)]
    puntas[15] = puntas[15] + [0.0, 0.3, 0.0]
    m = medir(cuadros, FPS, puntas=puntas, largos=[largo(x) for x in cuadros])
    assert m["nodos"]["min"] == m["nodos"]["max"] == 20
    assert m["brincos"] >= 1 and m["punta"]["velocidad"]["p50"] == pytest.approx(6.0)
    assert m["largo"]["variacion"] == 0.0


# --- El apretado de un amarre tallado (T15e) ---
def _motor_tallado(r, N):
    """Una cuerda del motor como la de un tallado, en N nodos parejos: el firme recto sobre la mesa,
    una vuelta de radio r (el nudo, que se aprieta: sus tramos se acortan) y la cola, que la mano
    sostiene por la punta."""
    from nudos.animar import _uniforme
    a = np.linspace(-np.pi / 2, np.pi / 2, 400)
    vuelta = np.column_stack([r * np.cos(a), -3 + r + r * np.sin(a)])
    cola = vuelta[-1] + np.outer(np.linspace(0, 3, 60)[1:], [-1.0, 0.0])
    xy = np.vstack([np.column_stack([np.linspace(-6, 0, 120)[:-1], np.full(119, -3.0)]), vuelta, cola])
    return _uniforme(np.column_stack([xy, np.full(len(xy), 0.55)]), N)


def _modelo_tallado(A, Z, h):
    paso = types.SimpleNamespace(n=7, puntos=A, h=h)
    spec = types.SimpleNamespace(plantilla=object(), pasos=[types.SimpleNamespace(n=7)])
    return types.SimpleNamespace(spec=spec, pasos=[paso], apretado=types.SimpleNamespace(puntos=Z))


def _apretado_tallado(monkeypatch, N=101):
    """Un amarre tallado de prueba, con el motor reemplazado: una vuelta de radio 3 que el tallado
    lleva a radio 2 en 10 rondas. Da el modelo, las cuerdas del motor y lo que se le pidió."""
    from nudos import animar
    from nudos.fisica.asentar import cuerda_tallada
    from nudos.plantillas import pasos
    A = _motor_tallado(3.0, N)
    h = largo(A) / (N - 1)
    crudos = [_motor_tallado(r, N) for r in np.linspace(3.0, 2.0, 11)]
    Z = cuerda_tallada(crudos[-1], h, N)[0]
    pedidos = []

    def con_motor(spec, trayectoria=None):
        pedidos.append(spec)
        trayectoria.extend(crudos)
        return types.SimpleNamespace(puntos=Z)

    monkeypatch.setattr(pasos, "apretado_con_motor", con_motor)
    monkeypatch.setattr(animar, "de_plantilla", lambda spec, n: (None, None))
    return _modelo_tallado(A, Z, h), crudos, pedidos


def test_el_amarre_tallado_se_aprieta_con_los_estados_del_tallado(monkeypatch):
    """El video aprieta el amarre tallado con los estados del tallado, las cuerdas del motor: en línea
    recta de una a otra, nodo del trazado a nodo del trazado, y cada cuadro remuestreado sobre la
    forma (`cuerda_tallada`), así que la cuerda corre por el nudo y lo que sobra sale por el
    chicote, sin cortar camino. En APRETAR s, con los nodos del último paso y el largo fijo."""
    from nudos import animar
    N = 101
    modelo, crudos, pedidos = _apretado_tallado(monkeypatch, N)
    A, Z = modelo.pasos[-1].puntos, modelo.apretado.puntos
    a = animar.animar_apretado(modelo.spec, modelo)
    assert pedidos == [modelo.spec] and a.modo == "apretar" and a.fallas == []
    assert len(a.X) == round(animar.APRETAR * FPS) + 1 and {len(x) for x in a.X} == {N}
    assert np.array_equal(a.X[0], A) and np.array_equal(a.X[-1], Z)
    assert a.medidas["estados"] == 1 + len(crudos)
    assert a.medidas["reparto"]["cabe"] and a.medidas["reparto"]["segundos"] == animar.APRETAR
    # La vuelta pasa de radio 3 a 2: lo que deja de usar (π d) sale por el chicote, sin que la
    # cuerda se acorte en el camino (en línea recta entre dos cuerdas remuestreadas, sí).
    assert 0.995 <= a.medidas["largo"][0] <= a.medidas["largo"][1] <= 1.005
    assert Z[-1, 0] - A[-1, 0] == pytest.approx(-np.pi, abs=0.25)
    punta = np.array([x[-1] for x in a.X])
    rapidez = np.linalg.norm(np.diff(punta, axis=0), axis=1) * FPS
    assert np.max(np.abs(np.diff(rapidez)) * FPS) < SECO          # la mano tira sin frenar en seco
    # Si el tallado del video no termina en el de la ficha, falla.
    crudos[-1] = crudos[-1] + [0.0, 0.0, 0.01]
    assert any("termina" in f for f in animar.animar_apretado(modelo.spec, modelo).fallas)


def test_si_el_apretado_tallado_no_cabe_lo_dice(monkeypatch):
    """Si ni en 2·APRETAR el apretado de un amarre tallado cabe sin saltos, brincos ni frenadas, las
    medidas lo dicen (`reparto`), y si un nodo salta, la falla dice que no cabe (T21e, 29 nov): así
    se entiende sin volver a medirlo. Aquí, los π d que salen por el chicote en 0,2 s como mucho."""
    from nudos import animar
    modelo, _, _ = _apretado_tallado(monkeypatch)
    monkeypatch.setattr(animar, "APRETAR", 0.1)
    a = animar.animar_apretado(modelo.spec, modelo)
    r = a.medidas["reparto"]
    assert not r["cabe"] and r["segundos"] == pytest.approx(0.2) and len(a.X) == 13
    assert r["salto"] > 0.35 and any(f.startswith("Apretado: no cabe ni en 0.20 s: un nodo salta") for f in a.fallas)


def _estado_con_arrebato(T: float) -> np.ndarray:
    """Tres nodos: la punta avanza 1 d por unidad de T y otro nodo, de lado, 0,6 d; entre T = 5 y
    5,3, 1,7 d, y después 0,16 d (como el tercer ahorcado del amarre cuadrado el 29 nov)."""
    y = 0.6 * min(T, 5.0) + 1.7 * min(max(T - 5.0, 0.0), 0.3) + 0.16 * max(T - 5.3, 0.0)
    return np.array([[0.0, y, 0.0], [0.0, -1.0, 0.0], [T, 0.0, 0.0]])


def test_el_apretado_tallado_va_despacio_donde_otro_nodo_saltaria_o_brincaria():
    """Donde un nodo saltaría más de SALTO de un cuadro al siguiente, o daría un brinco, el reparto
    del apretado de un amarre tallado va más despacio ahí, con un peso que sube y baja suave
    (`_sin_saltos`, medido en los cuadros), y nada más cambia. El 28 nov, el tercer ahorcado del
    amarre cuadrado apilado saltaba 0,355 d; el 29, en las rondas del tallado en que casi nada se
    mueve, que el apretado pasaba en dos cuadros, daba un brinco de 821 d/s²."""
    from nudos.animar import _mov_y_acel, _sin_saltos, _suave_t
    Ts = np.linspace(0.0, 10.0, 401)
    pasos = []
    for a, b in zip(Ts[:-1], Ts[1:]):
        mov = np.linalg.norm(_estado_con_arrebato(b) - _estado_con_arrebato(a), axis=1)
        pasos.append(max(mov[-1], 0.5 * mov.max()))     # como `_cuadros_tallado`
    u = _suave_t(91)
    salto, brinco = 0.25, 0.1
    libre = _sin_saltos(_estado_con_arrebato, Ts, pasos, u, 10.0, 10.0, 9.0)
    mov, acel = _mov_y_acel(libre)
    assert mov.max() > 1.1 * salto and acel.max() > 1.25 * brinco      # sin el peso, salta y brinca
    X = _sin_saltos(_estado_con_arrebato, Ts, pasos, u, salto, brinco, 9.0, primero=libre[0])
    mov, acel = _mov_y_acel(X)
    assert len(X) == 91 and mov.max() <= salto * 1.001 and acel.max() <= brinco * 1.001
    assert np.array_equal(X[0], libre[0]) and np.allclose(X[-1], _estado_con_arrebato(10.0))
    # Entra y sale suave: la rapidez de la punta cambia poco de un cuadro al siguiente.
    rapidez = np.linalg.norm(np.diff(np.array([x[-1] for x in X]), axis=0), axis=1)
    assert np.abs(np.diff(rapidez)).max() < 0.02


def test_el_largo_del_apretado_de_una_plantilla_no_cambia():
    from nudos.animar import _largo_fijo
    X = [_recta(11, 0.2) * [1.0 + 0.002 * k, 1.0, 1.0] for k in range(5)]
    rango, fallas = _largo_fijo(X, 0.2)
    assert rango == (1.0, 1.008) and len(fallas) == 1 and "largo" in fallas[0]
    assert _largo_fijo(X[:3], 0.2)[1] == []


def _plantilla_de_juguete(L_final=90.0, h=0.2):
    """Cuatro pasos de una cuerda derecha: el 1 y el 2 la tienden; el 3 rehace lo que ya se veía (corre
    3 d de lado lo que va de 38 a 60 d, y tiende solo 1 d más); el 4 la tiende hasta `L_final`."""
    def ficha(L, corre):
        x = np.arange(int(round(L / h)) + 1) * h
        y = 3.0 * np.clip((x - 38.0) / 4.0, 0.0, 1.0) if corre else np.zeros_like(x)
        X = np.column_stack([x, y, np.full_like(x, 0.5)])
        # Cada nodo a h del anterior, a lo largo de la cuerda.
        l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])
        u = np.arange(int(l[-1] / h) + 1) * h
        return np.column_stack([np.interp(u, l, X[:, i]) for i in range(3)])
    pasos = [types.SimpleNamespace(n=1, puntos=ficha(30.0, False), h=h, resaltado=(0.0, 26.0), esperada=None),
             types.SimpleNamespace(n=2, puntos=ficha(60.0, False), h=h, resaltado=(26.0, 56.0), esperada=None),
             types.SimpleNamespace(n=3, puntos=ficha(60.0, True), h=h, resaltado=(38.0, 57.0), esperada=None),
             types.SimpleNamespace(n=4, puntos=ficha(L_final, True), h=h, resaltado=(57.0, L_final), esperada=None)]
    return types.SimpleNamespace(spec=types.SimpleNamespace(plantilla=object()), pasos=pasos)


def test_un_paso_que_rehace_lo_que_ya_se_ve_tiene_sus_poses():
    # El paso 3 tiende 1 d, menos que la cola en la mano y la unión: antes, TrazadoError; ahora rehace lo
    # que ya se veía, y solo él (el atado de los 33, 8 dic: el adujado, el puño de mono, el refuerzo).
    PP = poses_plantilla(_plantilla_de_juguete())
    assert [p.rehace for p in PP] == [False, False, True, False]
    N, h = len(PP[0].X), PP[0].h
    assert {len(p.X) for p in PP} == {N}
    # Lo que se ve llega a lo más lejos que llegó un hito y la cola en la mano, salvo antes del paso que
    # rehace: ahí la mano no muestra cola.
    assert [p.visible for p in PP] == pytest.approx([30.0, 56.0, 61.0, (N - 1) * h])
    # El paso 2 no se une al 3: es su ficha, derecha, sin el corrimiento.
    n2 = visibles(PP[1].visible, h, N)
    assert np.allclose(PP[1].X[:n2, 1], 0.0)
    # Sin huecos ni amontonamientos, ni aun donde lo de la mano no espera lo mismo en el paso 3.
    assert comprobar_poses_plantilla(PP, None) == []
    assert np.max(np.abs(PP[1].X[n2:] - PP[2].X[n2:])) > 1.0


def test_si_la_cuerda_queda_mas_corta_lo_dice():
    # Cortar las puntas (el refuerzo de cabo), o apretar quitando cuerda en una plantilla que no dice
    # por dónde sale lo que sobra: con la cuerda de largo fijo, el video no lo sabe hacer. El puño de
    # mono lo saca por el firme (test_puno_de_mono.py).
    with pytest.raises(TrazadoError, match="más corta"):
        poses_plantilla(_plantilla_de_juguete(L_final=50.0))


def test_si_el_ultimo_paso_corta_las_puntas_el_video_termina_antes():
    # El refuerzo de cabo: el video termina en el paso 6 y el corte va solo en la ficha (Gabriel, 9 dic).
    m = _plantilla_de_juguete(L_final=50.0)
    m.spec = types.SimpleNamespace(plantilla=types.SimpleNamespace(tipo="refuerzo-de-cabo"),
                                   pasos=[types.SimpleNamespace(hasta=x) for x in ("a", "b", "c", "cortar")])
    PP = poses_plantilla(m)
    assert [p.n for p in PP] == [1, 2, 3]
    assert PP[-1].visible == pytest.approx((len(PP[-1].X) - 1) * PP[-1].h)
    # Si el último paso no corta, sigue diciéndolo.
    m.spec.pasos[-1].hasta = "otro"
    with pytest.raises(TrazadoError, match="más corta"):
        poses_plantilla(m)


def test_al_rehacer_toda_la_cuerda_va_de_una_pose_a_la_otra():
    PP = poses_plantilla(_plantilla_de_juguete())
    A, B = PP[1], PP[2]
    tr = _tramo_plantilla(A, B)
    N, h = len(B.X), B.h
    # Primero lo que ya se ve va de A a B, sin que la mano suelte cuerda; después la mano tiende lo que
    # B ve de más por su camino.
    F = tr.fases["rehacer"][1]
    assert F >= round(LLEGA_MIN * FPS) and tr.fases["tender"] == (F, len(tr.guia) - 1)
    assert tr.mezcla[0] == 0.0 and tr.mezcla[F] == 1.0 and set(tr.mezcla[F:]) == {1.0}
    nA = visibles(A.visible, h, N)
    assert all(len(g.G) == nA for g in tr.guia[:F + 1]) and set(tr.visible[:F + 1]) == {A.visible}
    assert np.allclose(tr.guia[0].G, A.X[:nA]) and np.allclose(tr.guia[F].G, B.X[:nA])
    nB = visibles(B.visible, h, N)
    assert len(tr.guia[-1].G) == nB and np.allclose(tr.guia[-1].G, B.X[:nB])
    assert tr.visible[-1] == pytest.approx(B.visible)


def test_si_el_paso_recoge_la_mano_junta_la_cuerda_y_la_vuelve_a_tender(monkeypatch):
    # El paso 6 del adujado: el seno pasa por encima de la punta, y mezclado nodo a nodo se metía por la
    # aduja. La mano lo recoge por donde está, lo que queda se acomoda y la mano lo tiende por B.
    from nudos import animar
    from nudos.animar import RECOGE_MUEVE, _recoge
    assert animar.RECOGE == {}   # apagado hasta atar el adujado 6 con el motor
    monkeypatch.setitem(animar.RECOGE, "adujado", ("por-encima",))
    m = _plantilla_de_juguete()
    m.spec = types.SimpleNamespace(plantilla=types.SimpleNamespace(tipo="adujado"),
                                   pasos=[types.SimpleNamespace(hasta=x) for x in ("a", "b", "por-encima", "c")])
    assert _recoge(m) == {3}
    PP = poses_plantilla(m)
    assert [p.recoge for p in PP] == [False, False, True, False]
    A, B = PP[1], PP[2]
    tr = _tramo_plantilla(A, B)
    N, h = len(B.X), B.h
    nA, nB = visibles(A.visible, h, N), visibles(B.visible, h, N)
    nr = int(np.flatnonzero(np.linalg.norm(B.X[:nA] - A.X[:nA], axis=1) > RECOGE_MUEVE)[0])
    r0, r1 = tr.fases["recoger"]
    assert r0 == 0 and tr.fases["rehacer"][0] == r1 and tr.fases["tender"] == (tr.fases["rehacer"][1], len(tr.guia) - 1)
    # Al recoger, lo que se ve es A hasta la mano, que quita a lo sumo un nodo por cuadro.
    assert np.allclose(tr.guia[0].G, A.X[:nA]) and tr.guia[0].cambio == 0
    for g0, g1 in zip(tr.guia[r0:r1], tr.guia[r0 + 1:r1 + 1]):
        assert g1.cambio == len(g1.G) - len(g0.G) and -1 <= g1.cambio <= 0
        assert np.allclose(g1.G, A.X[:len(g1.G)])
    assert len(tr.guia[r1].G) == nr and set(tr.mezcla[:r1 + 1]) == {0.0}
    # Al final, B entera hasta donde se ve.
    assert len(tr.guia[-1].G) == nB and np.allclose(tr.guia[-1].G, B.X[:nB]) and tr.mezcla[-1] == 1.0
    assert tr.visible[-1] == pytest.approx(B.visible)
    # Sin `recoge`, el paso rehace como siempre.
    B.recoge = False
    assert "recoger" not in _tramo_plantilla(A, B).fases


def test_un_par_de_la_pose_a_menos_de_dmin_se_separa_sin_cambiar_el_largo():
    # En la pose 3 del amarre diagonal quedaban dos tramos a 0,941 d: el paso 3 terminaba a 0,939 y
    # el 4 no podía empezar (10 dic). Una pose sin pares tan cerca no cambia.
    from scipy.spatial import cKDTree
    from nudos.animar import DESPEGAR_A, _despegar
    from nudos.fisica.contacto import DMIN, VECINOS
    h = 0.2

    def cuerda(encima):
        # Por la mesa hasta (20, 0), una vuelta amplia y por encima de lo primero en (10, 0).
        P = np.array([[0, 0], [20, 0], [20, -10], [10, -10], [10, 10]], float)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        s = np.arange(0, L[-1], h)
        X = np.column_stack([np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1]), np.full_like(s, 0.5)])
        ultimo = s > L[-2]
        X[ultimo, 2] += encima * np.exp(-(X[ultimo, 1] / 1.5) ** 2)
        return X

    largo = lambda P: np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    X = cuerda(0.94)
    Y = _despegar(X, h)
    pares = cKDTree(Y).query_pairs(DMIN, output_type="ndarray")
    assert not len(pares[np.abs(pares[:, 0] - pares[:, 1]) * h > VECINOS])
    assert np.abs(Y - X).max() == pytest.approx((DESPEGAR_A - 0.94) / 2, abs=0.003)
    assert abs(largo(Y) / largo(X) - 1) < 5e-4   # el motor admite ±0,5 %
    lejos = cuerda(1.0)
    assert np.array_equal(_despegar(lejos, h), lejos)
