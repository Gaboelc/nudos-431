"""T21: atar con largo fijo.

La cuerda del video mide lo mismo en todos los cuadros: cada pausa es la ficha con un depósito de
firme detrás y la cuerda de más acostada delante de la punta o, si ahí no cabe, en una bolsa
(`poses_video`); la mano toma la cuerda cerca de la punta y la enhebra, y lo que todavía no pasó
queda suelto, o se achica guiado si es una bolsa (`_Cinta`). Con el gancho de test_atar.py, que es
corto, y con las poses del as de guía.
"""
import dataclasses
import math
import types

import numpy as np
import pytest

from nudos.animar import (ALCANCE_FRENO, ALTO_MANO, BARRER, BOLSA_RAMPA, GAZA_ARRIBA, RADIO_GUIA,
                          TOL_FICHA, _al_alcance, _bajo_solido, _cola, _entrada, _inflar, _mapa_pose,
                          _par_imposible, _por_largo, _recorrido_largo, _solido_libre,
                          _tramo_largo_enhebrar, _tramo_largo_firme, _tramo_largo_gaza,
                          _tramo_largo_punta, _tramo_largo_seno, animar_largo, comprobar_poses,
                          poses_video, radio_minimo, SENO_GOTA_R, SENO_PASO, _patas,
                          _punta_derecha, _tramo_largo_vuelta, _vuelta_y_seno, VUELTA_NUDOS,
                          SENO_CRUCE, _seno_en_poste, _tramo_largo_seno_poste, GAZA_QUIETO,
                          _entra_por_el_chicote, _tramo_atado, _tramo_largo_meter)
from nudos.cruces import encontrar_cruces, secuencia_obtenida
from nudos.fisica.asentar import separar
from nudos.fisica.atar import FPS
from nudos.libre import catmull_rom, elevar, remuestrear

# El gancho de test_atar.py: un tramo recto, una vuelta y la cola que vuelve por arriba; en el
# paso 2 la cola sigue y baja cruzando el primer tramo.
BASE = [[-8.0, 0.0], [-4.0, 0.0], [0.0, 0.0], [4.0, 0.0], [6.5, 1.5], [6.5, 4.5], [4.0, 6.0],
        [1.0, 6.0]]
COLA = [[-1.0, 5.0], [-1.5, 2.5], [-1.5, -0.5], [-1.5, -3.0]]


def _pose(puntos, encima=None):
    D, ctrl = catmull_rom(np.asarray(puntos, float))
    X2, h, s_ctrl = remuestrear(D, ctrl)
    cruces = encontrar_cruces(X2, h)
    if cruces:
        X = elevar(X2, h, cruces, [encima] * len(cruces))
    else:
        X = np.column_stack([X2, np.full(len(X2), 0.5)])
    return separar(X, h), h, s_ctrl


def _modelo(pasos):
    """Un modelo mínimo de un nudo libre con los pasos [(X, h, resaltado, esperada)]."""
    spec = types.SimpleNamespace(plantilla=None, anfitrion=None, en_anillo=False, slug="gancho")
    P = [types.SimpleNamespace(n=i + 1, puntos=X, h=h, resaltado=r, esperada=e)
         for i, (X, h, r, e) in enumerate(pasos)]
    return types.SimpleNamespace(spec=spec, pasos=P, apretado=None)


@pytest.fixture(scope="module")
def gancho():
    A, hA, _ = _pose(BASE)
    out = {}
    for encima in (True, False):
        B, h, s_ctrl = _pose(BASE + COLA, encima=not encima)
        esperada = secuencia_obtenida(B, h, encontrar_cruces(B, h))
        res = (float(s_ctrl[len(BASE) - 1]), float(s_ctrl[-1]))
        out[encima] = poses_video(_modelo([(A, hA, None, None), (B, h, res, tuple(esperada))]))
    return out


def test_la_mano_arranca_y_frena_sin_cambios_en_seco():
    # La mano va a 5 d/s y frena a 2,5 cerca de un cruce, en u = 10: sin escalones de velocidad.
    U = _recorrido_largo(0.0, 20.0, lambda u: 2.5 if 9.0 < u < 11.0 else 5.0)
    assert U[0] == 0.0 and U[-1] == pytest.approx(20.0)
    v = np.diff(U) * FPS
    assert np.all(v >= -1e-9)
    assert v[0] < 0.2 and v[-1] < 0.2           # arranca y frena desde quieta
    a = np.diff(v) * FPS
    assert np.max(np.abs(a)) < 30.0              # T21a: la mano de T17 llegaba a unos 17 y la punta a 50
    j = np.diff(a) * FPS
    assert np.max(np.abs(j)) < 400.0             # la aceleración también es continua


def test_la_cola_va_acostada_si_cabe():
    X = np.column_stack([np.linspace(0, 10, 51), np.zeros(51), np.full(51, 0.5)])
    C, l = _cola(X, 0.2, 6.0, [])
    assert np.allclose(C[:, 2], 0.5) and np.allclose(C[:, 1], 0.0)   # sigue derecho, sobre la mesa
    assert l[-1] >= 6.0
    assert np.allclose(np.linalg.norm(np.diff(C, axis=0), axis=1), np.diff(l))
    # Con un anillo de cuerda alrededor de la punta, no cabe en la mesa sin cruzarla: la cuerda de
    # más va en una bolsa (antes subía en arco fuera del cuadro).
    t = np.linspace(0, 2 * np.pi, 120)
    anillo = np.column_stack([10 + 3 * np.cos(t), 3 * np.sin(t), np.full(len(t), 0.5)])
    assert _cola(X, 0.2, 6.0, [anillo]) is None


def test_la_cola_no_pasa_bajo_el_poste():
    # El paso 1 del ballestrinque (el atado de los 33): la cuerda frente al poste, con la punta
    # mirándolo a 0,9 d. Derecho, la cola pasaba bajo el poste y la primera vuelta quedaba enredada
    # en él; ahora vuelve hacia quien ata, y bajo el poste solo entra la vuelta del comienzo.
    from nudos.anfitrion import Poste
    poste = Poste(types.SimpleNamespace(radio=1.5, desde=-14.0, hasta=14.0))
    X = np.column_stack([np.zeros(51), np.linspace(-12.9, -2.9, 51), np.full(51, 0.5)])
    C, l = _cola(X, 0.2, 30.0, [])
    assert _bajo_solido(poste, C) > 1.0                      # sin el poste, sigue derecho por debajo
    C, l = _cola(X, 0.2, 30.0, [], poste)
    assert l[-1] == pytest.approx(30.0, abs=1e-3)
    assert C[-1, 1] < -2.9                                   # termina frente al poste
    assert _bajo_solido(poste, C[l > 2.0 * np.pi]) == 0.0    # después de la vuelta, fuera


def test_la_punta_entra_antes_de_un_cruce_cercano():
    # El paso 3 del simple: el cruce nuevo está 1,8 d después de donde el paso se separa del
    # anterior; la punta entraba 0,26 d antes de él. Ahora entra 0,5 d después de separarse.
    assert _entrada([(21.7, 40.5, True)], 38.74, 47.9, 47.9, 0.2) == pytest.approx(39.24)
    assert _entrada([(21.7, 50.0, True)], 38.74, 60.0, 60.0, 0.2) == pytest.approx(47.5)   # lejos: 2,5 antes
    assert _entrada([], 38.74, 47.9, 47.9, 0.2) == pytest.approx(40.24)                    # sin cruces


def test_la_punta_entra_antes_de_pasar_bajo_el_poste():
    # El paso 5 de la presilla de alondra: el camino nuevo pasa bajo el poste antes del primer
    # cruce. La punta entraba después, por el aire sobre el poste, y la cuerda le daba la vuelta
    # por arriba; ahora entra antes de llegar bajo él.
    from nudos.anfitrion import Poste
    poste = Poste(types.SimpleNamespace(radio=1.5, desde=-14.0, hasta=14.0))
    u = np.arange(0.0, 14.01, 0.2)
    V = np.column_stack([np.zeros(len(u)), 6.0 - u, np.full(len(u), 0.5)])   # bajo el poste en u 4..8
    refs = [(1.0, 12.0, True)]
    assert _entrada(refs, 0.0, 14.0, 14.0, 0.2) == pytest.approx(9.5)        # sin el poste, pasado
    s = _entrada(refs, 0.0, 14.0, 14.0, 0.2, poste, V)
    assert 0.5 <= s < 4.0
    # Si la cuerda de A ya pasa por debajo (la cola del paso 1 de la media llave), no hace falta.
    assert _entrada(refs, 0.0, 14.0, 14.0, 0.2, poste, V, V) == pytest.approx(9.5)
    V[:, 2] = 4.5                                                            # por encima: no cambia
    assert _entrada(refs, 0.0, 14.0, 14.0, 0.2, poste, V) == pytest.approx(9.5)


def test_la_bolsa_se_estira_sin_doblar_mas():
    # Una vuelta de 180° de radio 2 entre dos tramos rectos: inflada 6 d, sale como una lengua más
    # larga con las mismas puntas y la misma dirección en ellas, y no dobla más cerrado.
    a = np.linspace(np.pi / 2, -np.pi / 2, 200)
    vuelta = np.column_stack([2 * np.cos(a), 2 * np.sin(a)])
    P2 = np.vstack([np.column_stack([np.linspace(-2, 0, 40, endpoint=False), np.full(40, 2.0)]), vuelta,
                    np.column_stack([np.linspace(0, -2, 41)[1:], np.full(40, -2.0)])])
    P = np.column_stack([P2, np.full(len(P2), 0.5)])
    Y = _inflar(P, 6.0)
    assert Y is not None
    largo = lambda Z: float(np.sum(np.linalg.norm(np.diff(Z, axis=0), axis=1)))
    assert largo(Y) == pytest.approx(largo(P) + 6.0, abs=1e-3)
    assert np.allclose(Y[0], P[0]) and np.allclose(Y[-1], P[-1])

    def angulo(d):
        return math.degrees(math.atan2(d[1], d[0]))

    for i, j in ((0, 3), (-4, -1)):
        assert abs(angulo(Y[j] - Y[i]) - angulo(P[j] - P[i])) < 2.0
    assert radio_minimo(_por_largo(Y, 0.2)[0]) >= min(RADIO_GUIA, radio_minimo(_por_largo(P, 0.2)[0]))
    assert np.max(Y[:, 0]) > np.max(P[:, 0]) + 2.0         # se alarga hacia afuera de la vuelta


def test_por_el_aire_la_mano_no_pide_mas_cuerda_de_la_que_hay():
    # El atado de los 33 (6 dic): con la cola recta, tirante, la mano la llevaba hacia fuera y la
    # estiraba. Con la cola tirante, frena en el freno; con holgura, no frena.
    largo = 50.0
    w = ALCANCE_FRENO * largo
    r0 = 0.9999 * largo                                       # tirante
    assert _al_alcance(r0, r0, largo) == r0
    assert _al_alcance(r0 - 5.0, r0, largo) == r0 - 5.0       # más cerca, igual
    r = np.linspace(0.0, 2 * largo, 2001)
    r2 = np.array([_al_alcance(x, r0, largo) for x in r])
    assert r2.max() <= r0 + w + 1e-9
    assert np.all(np.diff(r2) >= -1e-12)                      # no vuelve atrás
    e = 1e-5                                                  # frena sin cambios en seco:
    for x in (r0 - e, r0 + e):                                # al llegar, la velocidad es la misma
        assert (_al_alcance(x + e, r0, largo) - _al_alcance(x - e, r0, largo)) / (2 * e) == pytest.approx(1.0, abs=1e-3)
    holgura = 0.98 * largo                                    # el paso 3 del tensor sale con 1,2 %
    assert _al_alcance(1.1 * largo, holgura, largo) == 1.1 * largo
    # Con `tirante` (el paso se estiró: el 2 del ballestrinque doble), frena aunque salga con holgura.
    assert _al_alcance(1.1 * largo, holgura, largo, tirante=True) <= holgura + w + 1e-9
    assert _al_alcance(holgura - 1.0, holgura, largo, tirante=True) == holgura - 1.0


def test_un_barrido_no_hace_nacer_dos_cruces_con_el_encima_distinto():
    # El paso 3 del ocho: la cola giraba sobre la vuelta y nacían juntos un cruce encima y otro
    # debajo. Dos que nacen juntos con el mismo encima sí pueden; uno que nace solo, también.
    assert _par_imposible([(73, 26.3, 50.9, True), (73, 27.3, 50.0, False)])
    assert not _par_imposible([(73, 26.3, 50.9, True), (73, 27.3, 50.0, True)])
    assert not _par_imposible([(59, 2.3, 108.2, True)])
    assert not _par_imposible([(40, 26.3, 50.9, True), (73, 27.3, 50.0, False)])   # en otro momento
    assert not _par_imposible([(73, 10.0, 50.9, True), (73, 27.3, 50.0, False)])   # en otro lugar


def test_las_poses_del_gancho_miden_lo_mismo(gancho):
    P1, P2 = gancho[True]
    assert len(P1.X) == len(P2.X)
    assert P2.cola == pytest.approx(0.0) and P1.o == pytest.approx(0.0)
    assert P1.cola == pytest.approx(P2.largo - P1.largo, abs=P1.h)
    assert P2.modo == "punta"
    assert comprobar_poses([P1, P2]) == []


def test_las_poses_del_as_de_guia(modelo_as_de_guia):
    PV = poses_video(modelo_as_de_guia)
    assert len({len(p.X) for p in PV}) == 1
    total = (len(PV[0].X) - 1) * PV[0].h
    # La cuerda mide lo que pide el paso más largo con lo que todavía le falta al firme, y el
    # último paso no lleva cuerda de más (el apretado del video parte de él).
    assert PV[-1].cola == pytest.approx(0.0) and PV[-1].o == pytest.approx(0.0) and PV[-1].bolsa is None
    assert [p.modo for p in PV][1:3] == ["firme", "punta"]
    # La cuerda de más (T21c): en el paso 3 no cabe después de la punta, que apunta a la gaza
    # pequeña, así que espera en la gaza grande, y también en los pasos 1 y 2, a los que se llega
    # sin que la punta pase por ningún cruce. En los 4 y 5 va acostada, y en el 6, en la vuelta del
    # collar.
    assert [p.bolsa is not None for p in PV] == [True, True, True, False, False, True, False]
    for p in PV:
        sobra = p.bolsa[2] if p.bolsa else 0.0
        assert p.o + p.largo + p.cola + sobra == pytest.approx(total, abs=1e-6)
        assert p.resaltado is None or p.resaltado[0] >= p.o
        if p.bolsa:
            # Sin cola: la punta de la cuerda es la del chicote de la ficha, a la vista.
            assert p.cola == 0.0 and p.fin == pytest.approx(total)
    # Desde el paso 3, la ficha resalta hasta la punta, y el video también: hasta la de la cuerda,
    # con la cola acostada, que va adelante al enhebrar.
    assert all(p.resaltado[1] == pytest.approx(total) for p in PV[2:])
    assert PV[1].resaltado[1] < PV[1].fin - 10
    # La de la gaza es el mismo tramo de cuerda en los tres pasos; la del collar va en la cuerda que
    # el paso 6 tiende.
    assert PV[0].bolsa[0] == pytest.approx(PV[2].bolsa[0])
    assert PV[5].bolsa_ficha[0] >= (PV[5].r1 - 1) * PV[5].h_ficha - BOLSA_RAMPA
    assert comprobar_poses(PV) == []


def test_acercar_el_chicote_lo_lleva_la_mano(modelo_as_de_guia):
    # En el paso 3 la punta no pasa por ningún cruce nuevo: la mano la lleva levantada y todo va
    # guiado, sin aire ni cuerda suelta (por el aire, con lo de detrás suelto, el chicote se
    # doblaba en un gancho). En los pasos 4 a 7 la punta enhebra.
    PV = poses_video(modelo_as_de_guia)
    assert PV[2].modo == "punta" and not PV[2].enhebra
    assert all(p.enhebra for p in PV[3:])
    A, B = PV[1], PV[2]
    tr = _tramo_largo_firme(A, B, mano=True)
    assert tr.modo == "mano" and "aire" not in tr.fases
    assert all(np.all(g.k > 0) for g in tr.guia)
    f0, f1 = tr.fases["acomodar"]
    medio = tr.guia[(f0 + f1) // 2].G
    recta = (A.X[-1] + B.X[-1]) / 2
    assert medio[-1, 2] > recta[2] + 0.8 * ALTO_MANO          # la punta va levantada
    assert np.allclose(tr.guia[f1].G, B.X)
    # La guía que lleva es esa, y no la que gira la cola del rizo (`BARRER`): ya está dibujado en 4K.
    assert B.barre is None and not any(slug == "as-de-guia" for slug, _ in BARRER)
    va, _ = _tramo_atado(A, B)
    assert len(va.guia) == len(tr.guia) and all(np.array_equal(p.G, q.G) for p, q in zip(va.guia, tr.guia))


def _sin_saltos(tr, A, B, fin: str):
    """La guía parte de A, llega a B al terminar la fase `fin` y no salta más de 0,5 d."""
    G = [g.G for g in tr.guia]
    assert np.max(np.linalg.norm(G[0] - A.X, axis=1)) < 0.05
    assert np.max(np.linalg.norm(G[tr.fases[fin][1]] - B.X, axis=1)) < 0.05
    assert max(float(np.max(np.linalg.norm(b - a, axis=1))) for a, b in zip(G[:-1], G[1:])) < 0.5
    largo = np.array([np.sum(np.linalg.norm(np.diff(g, axis=0), axis=1)) for g in G]) / ((len(B.X) - 1) * B.h)
    assert largo.min() > 0.98 and largo.max() < 1.05
    return G


def test_la_gaza_pequena_se_forma_volteando_una_bolsa(modelo_as_de_guia):
    # Paso 2: la cuerda que entra por el firme forma la gaza pequeña. Un lazo no sale de una
    # cuerda acostada sin levantarla (nodo a nodo, el firme se ondulaba y la gaza nacía de un
    # gancho): sale una bolsa junto al cruce, se voltea con el tramo del chicote por arriba del
    # firme y crece hasta su tamaño, y el firme corre derecho.
    PV = poses_video(modelo_as_de_guia)
    A, B = PV[0], PV[1]
    tr = _tramo_largo_gaza(A, B)
    assert tr is not None and tr.modo == "gaza"
    assert {"bolsa", "voltear", "crecer", "asentar"} <= set(tr.fases)
    G = _sin_saltos(tr, A, B, "crecer")
    h = B.h
    s = np.arange(len(B.X)) * h
    for g in G[:tr.fases["bolsa"][1] + 1]:
        assert not encontrar_cruces(g, h)                     # la bolsa no se cruza
    for g in G[tr.fases["voltear"][1]:tr.fases["crecer"][1] + 1]:
        (c,) = encontrar_cruces(g, h)
        a, b = sorted((c.sa, c.sb))
        assert np.interp(b, s, g[:, 2]) > np.interp(a, s, g[:, 2])   # el del chicote, encima
    # El firme, por encima de la gaza, a menos de 0,3 d de su recta en todo el paso.
    (c,) = encontrar_cruces(B.X, h)
    j = int(min(c.sa, c.sb) / h)
    alto = B.X[j, 1] + GAZA_ARRIBA
    yf, xf = B.X[j::-1, 1], B.X[j::-1, 0]
    for g in G:
        arriba = (g[:, 1] > alto) & (g[:, 1] < yf[-1])
        assert np.all(np.abs(g[arriba, 0] - np.interp(g[arriba, 1], yf, xf)) < 0.3)


def test_cada_paso_del_as_de_guia_se_ata_a_su_manera(modelo_as_de_guia):
    # La punta enhebra en los pasos 4 a 7: con la cinta si ya está en el camino (4 y 7); si no,
    # con el lazo o el barrido, según quepa la bolsa (6 y 5). Nunca por el aire con la cola
    # suelta, que se amontonaba en un rollo.
    PV = poses_video(modelo_as_de_guia)
    assert [_tramo_largo_enhebrar(A, B).modo for A, B in zip(PV[2:-1], PV[3:])] == \
        ["cinta", "barrido", "lazo", "cinta"]


def test_pasar_bajo_el_firme_barre_la_cola(modelo_as_de_guia):
    # Paso 5: la punta está lejos, al final de la cola acostada (23 d), y la bolsa del lazo se
    # cruzaría a sí misma (las dos puntas de la bolsa van casi paralelas junto al nudo): la cola
    # gira entera por debajo del firme, sin estirarse, y el firme sube mientras pasa.
    PV = poses_video(modelo_as_de_guia)
    A, B = PV[3], PV[4]
    tr = _tramo_largo_enhebrar(A, B)
    assert tr.modo == "barrido"
    G = _sin_saltos(tr, A, B, "barrer")
    h = B.h
    s = np.arange(len(B.X)) * h
    firme = min(min(c.sa, c.sb) for c in encontrar_cruces(A.X, h))     # donde empieza la gaza pequeña
    cola = B.en_video((B.r1 - 1) * B.h_ficha)
    for g in G[:tr.fases["barrer"][1] + 1]:
        for c in encontrar_cruces(g, h):
            lo, hi = sorted((c.sa, c.sb))
            if lo < firme and hi >= cola:
                assert np.interp(lo, s, g[:, 2]) > np.interp(hi, s, g[:, 2])   # el firme, encima


def test_volver_por_encima_dobla_la_cola_en_un_lazo(modelo_as_de_guia):
    # Paso 6: la cola acostada (15 d) se dobla, sin estirarse ni cruzarse, en una bolsa junto al
    # firme; después la punta lo cruza por encima y la bolsa se achica hasta la vuelta del collar.
    PV = poses_video(modelo_as_de_guia)
    A, B = PV[4], PV[5]
    tr = _tramo_largo_enhebrar(A, B)
    assert tr.modo == "lazo" and {"aire", "enhebrar", "asentar"} <= set(tr.fases)
    G = _sin_saltos(tr, A, B, "tirar")
    cola = B.en_video((B.r1 - 1) * B.h_ficha)
    for g in G:
        assert not [c for c in encontrar_cruces(g, B.h) if min(c.sa, c.sb) >= cola]


@pytest.mark.parametrize("n", [4, 7])
def test_la_bolsa_se_achica_mientras_la_mano_tira(modelo_as_de_guia, n):
    # Al subir el chicote por la gaza pequeña (paso 4) y al bajarlo (paso 7), la punta ya está en
    # el camino nuevo: la mano tira sin levantarla por el aire, y la gaza grande, o la vuelta del
    # collar, se achica guiada hasta la pose del paso. La guía parte de A, llega a B y no salta.
    PV = poses_video(modelo_as_de_guia)
    A, B = PV[n - 2], PV[n - 1]
    tr = _tramo_largo_punta(A, B)
    assert tr.modo == "cinta" and "aire" not in tr.fases
    G = [g.G for g in tr.guia]
    assert np.max(np.linalg.norm(G[0] - A.X, axis=1)) < 0.05
    assert np.max(np.linalg.norm(G[tr.fases["asentar"][0] - 1] - B.X, axis=1)) < 0.05
    assert max(float(np.max(np.linalg.norm(b - a, axis=1))) for a, b in zip(G[:-1], G[1:])) < 0.3
    largo = np.array([np.sum(np.linalg.norm(np.diff(g, axis=0), axis=1)) for g in G]) / ((len(B.X) - 1) * B.h)
    assert largo.min() > 0.99 and largo.max() < 1.03


@pytest.mark.parametrize("encima", [True, False])
def test_atar_el_gancho_con_largo_fijo(gancho, encima):
    P1, P2 = gancho[encima]
    a = animar_largo(P1, P2)
    assert a.fallas == []
    assert {len(x) for x in a.X} == {len(P1.X)}
    assert np.array_equal(a.X[0], P1.X) and np.array_equal(a.X[-1], P2.X)
    bajo, alto = a.medidas["largo"]
    assert 0.995 <= bajo and alto <= 1.005
    assert a.medidas["distancia_final"] < 0.3
    # La cola cruzó por el lado declarado: la secuencia del último cuadro del motor.
    x = a.X[a.fases["acercar"][0] - 1]
    i, j = P2.tramo_ficha()
    xs = x[i:j + 1]
    assert secuencia_obtenida(xs, P2.h, encontrar_cruces(xs, P2.h)) == list(P2.esperada)


def test_atar_con_largo_fijo_dos_veces_da_lo_mismo(gancho):
    P1, P2 = gancho[True]
    a, b = animar_largo(P1, P2), animar_largo(P1, P2)
    assert len(a.X) == len(b.X) and all(np.array_equal(x, y) for x, y in zip(a.X, b.X))


def test_la_eslinga_sobre_el_tablon(modelo_eslinga_de_andamio):
    # La eslinga de andamio (T21e). Sus pasos tienen otro h que el último, y con la cantidad de
    # nodos redondeada hacia abajo la cuerda le cortaba 0,04 d a la punta de la ficha en los pasos
    # 1 a 3: ahora alcanza para todos.
    modelo = modelo_eslinga_de_andamio
    spec = modelo.spec
    PV = poses_video(modelo)
    total = (len(PV[0].X) - 1) * PV[0].h
    assert all(p.o + p.largo <= total + TOL_FICHA for p in PV)
    # La cola de más del último paso se queda como está: el motor no aprieta la eslinga sin que
    # cambie lo que se ve, así que no hay apretado que tenga que llevarla.
    assert PV[-1].cola > 16 and PV[-1].o == 0.0 and PV[-1].bolsa is None
    # Sobre el tablón, los cruces se cuentan en su mapa, como en la ficha: desde arriba, la cuerda
    # que baja por un costado se cruza consigo misma, y el paso 1, que no tiene ningún cruce, tiene
    # más de diez.
    assert len(encontrar_cruces(PV[0].ficha, PV[0].h_ficha)) > 10
    assert comprobar_poses(PV, _solido_libre(spec, PV[-1].n), spec=spec) == []
    for p in PV:
        a, b = p.tramo_ficha()
        xs = p.X[a:b + 1]
        cruces, alturas = _mapa_pose(spec, p)[0](xs)
        assert list(secuencia_obtenida(xs, p.h, cruces, alturas)) == list(p.esperada)


def test_el_as_de_guia_no_cambia_con_el_tablon(modelo_as_de_guia):
    # Sin anfitrión, los cruces se siguen buscando desde arriba, y la cuerda del as de guía mide lo
    # mismo que antes de T21e (550 nodos).
    PV = poses_video(modelo_as_de_guia)
    assert len(PV[0].X) == 550
    assert all(_mapa_pose(modelo_as_de_guia.spec, p) is None for p in PV)


def test_el_seno_gira_por_donde_pasa_sobre_menos_cuerda(modelo_ocho_doble):
    # Paso 3 del ocho doble: «sube con el seno por la derecha y cruza el firme por encima». Por el
    # lado más corto giraba a la izquierda, barría la vuelta del paso 2 y quedaba del otro lado
    # del firme. El paso 2 gira a la derecha, como en la previa que aprobó Gabriel (7 dic).
    PV = {p.n: p for p in poses_video(modelo_ocho_doble)}
    giros = {n: _tramo_largo_seno(PV[n - 1], PV[n]).seno["giro"] for n in (2, 3)}
    assert giros[2] < 0 < giros[3]


def test_la_gota_del_seno_va_derecha_y_de_su_largo():
    # Sobre una vuelta, la cuerda de lo que se endereza mide menos que la gota: la punta sube lo
    # que falta, y la gota no se aprieta (el caracol de la segunda previa del ocho doble).
    t = np.linspace(0.0, math.pi / 2, 200)
    vuelta = np.column_stack([3 * np.sin(t), 3 - 3 * np.cos(t), np.zeros_like(t)])
    recta = np.column_stack([np.linspace(-6.0, 0.0, 120)[:-1], np.zeros(119), np.zeros(119)])
    C, u = _por_largo(np.vstack([recta, vuelta]), SENO_PASO)
    largo = 4.0
    D = _punta_derecha(C, u, largo)
    k = int(np.searchsorted(u, u[-1] - largo))
    tramos = np.linalg.norm(np.diff(D[k:], axis=0), axis=1)
    assert np.sum(tramos) == pytest.approx(u[-1] - u[k], rel=0.02)
    assert D[-1, 2] > 1.0
    assert np.allclose(D[:k + 1], C[:k + 1])


@pytest.mark.parametrize("abre", [0.0, 1.0])
def test_la_gota_del_seno_se_cierra_para_pasar_por_debajo(abre):
    # Abierta (3,7 d en el ocho doble), pasaba por debajo de la cuerda apretada en la esquina del
    # lazo y se doblaba raro (tercera previa, 7 dic): cerrada mide lo de su media vuelta.
    C = np.column_stack([np.linspace(0.0, 12.0, 241), np.zeros(241), np.zeros(241)])
    O = np.tile([0.0, -0.53, 0.0], (241, 1))
    gd = np.linspace(0.0, 8.0, 50)
    gota = (gd, 1.85 * np.sqrt(np.sin(np.pi * gd / 8.0).clip(0.0)))
    P = _patas(C, O, np.zeros(241), 1.06, -1.0, gota=gota, abre=abre)
    ancho = float(np.ptp(P[:, 1]))
    if abre == 0.0:
        assert ancho <= 2 * SENO_GOTA_R + 1e-6
    else:
        assert ancho > 3.0


# La vuelta sobre la punta del seno (margarita, pasos 4 y 6; Gabriel aprobó la previa el 7 dic).
def _cruces_vuelta_patas(G, h, v):
    """Los cruces de la guía G entre la vuelta y las patas del seno: (sa, sb, z de sa - z de sb)."""
    patas = range(min(v["pata1"]) - 15, max(v["pata2"]) + 16)
    vuelta = range(v["a"] - 10, v["b"] + 11)
    s = np.arange(len(G)) * h
    out = []
    for c in encontrar_cruces(G, h):
        x, y = round(c.sa / h), round(c.sb / h)
        if (x in vuelta and y in patas) or (y in vuelta and x in patas):
            out.append((c.sa, c.sb, float(np.interp(c.sa, s, G[:, 2]) - np.interp(c.sb, s, G[:, 2]))))
    return out


@pytest.fixture(scope="module")
def margarita_atada():
    """La margarita con las poses del motor, las mismas con que se ata (sin él, las poses cambian y
    el roce del paso 6 no aparece)."""
    from nudos.prueba_blender import construir_pilotos
    return construir_pilotos(["margarita"])["margarita"]


@pytest.fixture(scope="module")
def vueltas_margarita(margarita_atada):
    PV = {p.n: p for p in poses_video(margarita_atada)}
    return {n: (PV[n], _tramo_largo_vuelta(PV[n - 1], PV[n])) for n in (4, 6)}


def test_la_vuelta_sobre_el_seno_es_solo_de_la_margarita(margarita_atada, vueltas_margarita):
    # Los demás nudos con una vuelta parecida esperan su previa (silla de bombero 6, tensor 4).
    assert VUELTA_NUDOS == {"margarita"}
    PV = {p.n: p for p in poses_video(margarita_atada)}
    assert [B.n for A, B in zip(PV.values(), list(PV.values())[1:])
            if _vuelta_y_seno(A, B) is not None] == [4, 6]
    assert all(tr.modo == "vuelta" for _, tr in vueltas_margarita.values())


@pytest.mark.parametrize("n", [4, 6])
def test_la_vuelta_se_lleva_por_su_lado_sin_cruzar_las_patas(vueltas_margarita, n):
    # Llevada derecho, pasaba sobre las patas, lo que la une al resto quedaba encima de ellas y un
    # lado de la vuelta terminaba al revés (19 fallas en los dos pasos).
    B, tr = vueltas_margarita[n]
    for f in range(tr.vuelta["F1"] + 1):
        assert not _cruces_vuelta_patas(tr.guia[f].G, B.h, tr.vuelta), f


@pytest.mark.parametrize("n", [4, 6])
def test_la_punta_del_seno_sube_antes_de_entrar_en_la_vuelta(vueltas_margarita, n):
    # Cada cruce de la vuelta con las patas nace con el tramo de encima ya arriba, desde el cuadro
    # de antes: si subía en el mismo cuadro (paso 4) o un roce de un cuadro lo dejaba a la par
    # (paso 6), el motor pasaba la punta por debajo.
    B, tr = vueltas_margarita[n]
    h = B.h
    s = np.arange(len(B.X)) * h
    antes = []
    for f in range(1, len(tr.guia)):
        G0, G = tr.guia[f - 1].G, tr.guia[f].G
        ahora = _cruces_vuelta_patas(G, h, tr.vuelta)
        for sa, sb, dz in ahora:
            assert abs(dz) >= 0.5, (f, sa / h, sb / h, dz)
            if not any(abs(sa - a) + abs(sb - b) < 1.0 for a, b, _ in antes):
                dz0 = float(np.interp(sa, s, G0[:, 2]) - np.interp(sb, s, G0[:, 2]))
                assert dz0 * dz > 0 and abs(dz0) >= 0.5, (f, sa / h, sb / h, dz0, dz)
        antes = ahora



@pytest.fixture(scope="module")
def fugitivo_atado():
    """El fugitivo con las poses del motor, las mismas con que se ata."""
    from nudos.prueba_blender import construir_pilotos
    return construir_pilotos(["fugitivo"])["fugitivo"]


def _antes_de_la_u(p):
    """La pose antes de acostar la cola en U (`COLA_U_AL_FINAL`): hasta ahí llega el seno sobre el poste."""
    import dataclasses
    return p if p.sin_u is None else dataclasses.replace(p, X=p.sin_u, sin_u=None)


@pytest.fixture(scope="module")
def seno_fugitivo(fugitivo_atado):
    PV = {p.n: _antes_de_la_u(p) for p in poses_video(fugitivo_atado)}
    sol = _solido_libre(fugitivo_atado.spec, 3)
    return PV[3], sol, _tramo_largo_seno_poste(PV[2], PV[3], sol)


def test_el_seno_sobre_el_poste_es_el_paso_3_del_fugitivo(fugitivo_atado, seno_fugitivo):
    # De los nudos sobre un poste que se construyen, solo el paso 3 del fugitivo es un paso
    # «firme» (8 dic); sin el poste, el seno no va por aquí.
    PV = {p.n: _antes_de_la_u(p) for p in poses_video(fugitivo_atado)}
    con = [n for n in sorted(PV)[1:]
           if _seno_en_poste(PV[n - 1], PV[n], _solido_libre(fugitivo_atado.spec, n)) is not None]
    assert con == [3]
    assert _seno_en_poste(PV[2], PV[3], None) is None
    assert seno_fugitivo[2].modo == "seno-poste"


def test_el_seno_sube_pegado_al_poste_por_debajo_del_primero(seno_fugitivo):
    # Mezclando en línea recta, el seno llegaba por fuera, levantaba el primero y se trababa en su
    # punta (8 dic): al subir, donde los dos senos se juntan, el nuevo va pegado al poste.
    B, sol, tr = seno_fugitivo
    q = tr.seno_poste["q"]
    k = int(round(SENO_CRUCE / B.h))
    f0, f1 = tr.fases["subir"]
    juntos = 0
    for c in tr.guia[f0:f1 + 1]:
        r = sol.cilindricas(c.G)[2]
        nuevo, viejo = np.arange(0, q - k), np.arange(q + k, len(c.G))
        i, j = np.nonzero(np.linalg.norm(c.G[nuevo][:, None] - c.G[viejo][None], axis=2) < 1.5)
        juntos += len(i)
        assert np.all(r[nuevo[i]] < r[viejo[j]])
        assert np.all(r[nuevo[i]] <= sol.rb + 0.2)
    assert juntos > 0


def test_el_seno_no_entra_en_el_poste(seno_fugitivo):
    B, sol, tr = seno_fugitivo
    for c in tr.guia:
        x, _, r = sol.cilindricas(c.G)
        sobre = (x > sol.desde) & (x < sol.hasta)
        assert r[sobre].min() >= sol.rb - 0.05


def test_el_firme_corre_parejo_mientras_sube_el_seno(seno_fugitivo):
    # Con la rama cortada de golpe en su base, el firme corría a tirones (de 2 a 15 d/s de un cuadro
    # al siguiente), y brincaba donde termina el aire (8 dic).
    B, sol, tr = seno_fugitivo
    X = np.array([c.G[0] for c in tr.guia])
    v = np.linalg.norm(np.diff(X, axis=0), axis=1) * FPS
    assert np.abs(np.diff(v)).max() * FPS < 100.0


def test_el_fugitivo_3_termina_acostando_la_cola_en_u(fugitivo_atado, seno_fugitivo):
    # Gabriel, 21 dic: «Con el fugitivo, sí». El seno sube igual que siempre y después la mano dobla la cola junto
    # al nudo: en el paso 4 la punta ya no vuelve desde 40 d detrás del palo.
    from scipy.spatial import cKDTree

    from nudos import animar
    assert animar.COLA_U_AL_FINAL == {("fugitivo", 3)}
    PV = {p.n: p for p in poses_video(fugitivo_atado)}
    A, B, (_, sol, seno) = PV[2], PV[3], seno_fugitivo
    assert [n for n in PV if PV[n].sin_u is not None] == [3]
    tr, _ = animar._tramo_atado(A, B, sol)
    G = np.array([c.G for c in tr.guia])
    a, b = tr.fases["acostar"]
    assert a == seno.fases["subir"][1] and tr.fases["asentar"] == (b + 1, len(G) - 1)
    assert np.array_equal(G[:a + 1], np.array([c.G for c in seno.guia[:a + 1]]))
    assert np.allclose(G[b:], B.X)
    acuesta = G[a:b + 1]
    assert 3.5 < (b - a) / FPS < 5.5
    assert np.linalg.norm(np.diff(acuesta, axis=0), axis=2).max() < 0.35            # nada brinca
    largo = np.linalg.norm(np.diff(acuesta, axis=1), axis=2)
    assert 0.95 * B.h < largo.min() and largo.max() < 1.05 * B.h                    # ni se estira
    co = int(np.ceil(B.fin / B.h))
    assert np.abs(acuesta[:, :co] - acuesta[0, :co]).max() < 1e-9                   # el nudo queda quieto
    lejos = int(round(3.0 / B.h))
    assert min(cKDTree(g[:co - lejos]).query(g[co:])[0].min() for g in acuesta) > 1.5
    assert np.linalg.norm(B.X[-1, :2] - PV[4].X[-1, :2]) < np.linalg.norm(B.sin_u[-1, :2] - PV[4].X[-1, :2]) / 2


def test_el_fugitivo_4_sale_de_la_u_por_debajo_del_palo(fugitivo_atado):
    # Con la U, la punta queda junto a la entrada, que está bajo el palo. El arco de siempre la pasaba por
    # encima, y con el motor quedaba montada en el palo y el nudo salía mal (21 dic).
    import dataclasses
    from nudos import animar
    PV = {p.n: p for p in poses_video(fugitivo_atado)}
    sol, B = animar._solido_libre(fugitivo_atado.spec, 4), dataclasses.replace(PV[4], seguido=True)
    entra, aire = {}, {}
    for nombre, A in (("u", PV[3]), ("derecha", _antes_de_la_u(PV[3]))):
        tr, _ = animar._tramo_atado(A, B, sol)
        a, b = tr.fases["aire"]
        P = np.array([c.G[-1] for c in tr.guia])[a:b + 1]
        entra[nombre], aire[nombre] = max(sol.penetracion(p[None]) for p in P), P
    P = aire["u"]
    assert P[:, 2].max() < 2.0 < sol.zc                   # va bajo, nunca por encima del palo
    assert entra["u"] < entra["derecha"] + 0.05           # y entra como el paso aprobado: el motor la baja
    assert np.linalg.norm(np.diff(P, axis=0), axis=1).sum() < 10.0
    assert np.allclose(P[-1], aire["derecha"][-1], atol=0.7)


def test_el_fugitivo_4_acomoda_la_cuerda_antes_de_asentarla(fugitivo_atado):
    # El lazo que queda bajo el palo termina a 4,1 d de la pose, y al asentar saltaba 1,4 d en un cuadro (21 dic).
    import dataclasses
    from nudos import animar
    assert animar.ACOMODA == {("fugitivo", 4): 1.5}
    PV = {p.n: p for p in poses_video(fugitivo_atado)}
    A, sol = PV[3], animar._solido_libre(fugitivo_atado.spec, 4)
    B = dataclasses.replace(PV[4], acomoda=1.5)
    s = np.arange(len(B.X)) * B.h
    x = B.X.copy()
    x[:, 0] += 4.0 * np.exp(-((s - 94.0) / 10.0) ** 2)      # el lazo, a 4 d de su lugar
    guia = animar._acomodar(x, A, B, sol)
    G = np.array([x] + [c.G for c in guia])
    assert len(guia) == round(1.5 * FPS) and np.allclose(G[-1], B.X, atol=0.05)
    assert np.linalg.norm(np.diff(G, axis=0), axis=2).max() < 0.2          # nada brinca
    assert max(sol.penetracion(g) for g in G[1:]) <= sol.penetracion(B.X) + 1e-6
    k = np.array([c.k.max() for c in guia])
    assert k[0] < k[-1] / 10 and np.all(np.diff(k) >= 0)                   # el resorte entra de a poco


def test_con_acomoda_el_motor_sigue_desde_donde_dejo_la_cuerda(monkeypatch):
    # `atar` va primero hasta el asentado; con la cuerda que quedó arma la guía que la acomoda, y sigue desde ahí.
    import dataclasses
    import nudos.animar as an
    desdes = []
    de = an.PoseVideo
    monkeypatch.setattr(an, "PoseVideo", lambda **k: dataclasses.replace(de(**k), acomoda=0.5))
    largos, a = _asentar_con_motor_falso(monkeypatch, lambda n: 0.1, desdes)
    assert largos == [10, 30 + FPS // 2] and desdes[0][0] is None and desdes[1][0] is desdes[0][1]
    assert a.fases["asentar"] == (10, 30 + FPS // 2 - 1) and a.fallas == []


def test_con_acerca_va_despacio_a_la_pose_sin_seguir_asentandose(monkeypatch):
    # En la eslinga de barril 4, el roce sujeta la cuerda debajo del balde a 0,5 d de la pose, y el motor la acercaba
    # casi quieta durante 5 s (23 dic).
    import dataclasses
    import nudos.animar as an
    assert an.ACERCA == {("eslinga-de-barril", 4): 0.6}
    de = an.PoseVideo
    monkeypatch.setattr(an, "PoseVideo", lambda **k: dataclasses.replace(de(**k), acerca=0.6))
    largos, a = _asentar_con_motor_falso(monkeypatch, lambda n: 0.5)
    assert largos == [30] and a.fallas == []                               # ni ASENTAR_MAS ni el asentado firme
    i0, i1 = a.fases["acercar"]
    assert i1 - i0 + 1 == round(0.6 * FPS) and np.allclose(a.X[-1], a.X[0])
    v = np.linalg.norm(np.diff(a.X[i0 - 1:], axis=0), axis=2).max(1)
    assert v[0] < 0.01 and v[-1] < 0.01 and v.max() < 0.03                 # sale y llega sin un tirón
    # Y si queda más lejos que ACERCA_HASTA, es una falla, como siempre.
    _, a = _asentar_con_motor_falso(monkeypatch, lambda n: 0.7)
    assert any("queda a 0.70 d de la pose; el máximo es 0.6" in f for f in a.fallas)


def test_acerca_no_toca_el_apretado(monkeypatch):
    # El apretado lleva el número del último paso: el de la eslinga quedaba casi quieto 0,45 s de más al terminar, y
    # con el límite de ACERCA_HASTA (23 dic).
    import nudos.animar as an
    vistos = []
    monkeypatch.setattr(an, "animar_largo", lambda A, B, *a, **k: vistos.append(B.acerca))
    monkeypatch.setattr(an, "_mapa_pose", lambda *a: None)
    monkeypatch.setattr(an, "_solido_libre", lambda *a: None)
    X = np.column_stack([np.arange(20) * 0.2, np.zeros(20), np.full(20, 0.5)])
    for apretar in (None, [X, X]):
        B = an.PoseVideo(n=4, X=X, h=0.2, o=0.0, largo=3.8, cola=0.0, ficha=X, h_ficha=0.2, resaltado=None,
                         esperada=None, modo="firme", apretar=apretar)
        an._animar_largo_paso(types.SimpleNamespace(slug="eslinga-de-barril"), B, B)
    assert vistos == [0.6, 0.0]


def test_el_lazo_del_tensor_ajustable_2_baja_sin_encogerse(monkeypatch):
    # Bajando nodo a nodo en línea recta, el comienzo del lazo medía 0,82 de la cuerda a mitad de camino, y lo
    # que sobraba se arrugaba en una onda junto a la estaca (21 dic). Ahora baja girando y mide siempre lo mismo.
    import dataclasses
    from nudos import animar
    from nudos.construir import construir
    from nudos.spec import cargar
    assert animar.LAZO_GIRA == {("tensor-ajustable", 2)}
    spec = cargar("tensor-ajustable")
    PV = {p.n: p for p in poses_video(construir(spec))}
    A, B = PV[1], PV[2]
    G = {}
    for gira in (False, True):
        tr, _ = animar._tramo_atado(A, dataclasses.replace(B, lazo_gira=gira), animar._solido_libre(spec, 2))
        G[gira] = np.array([c.G for c in tr.guia])
    a, b = int(38.0 / B.h), int(57.0 / B.h)                    # el comienzo del lazo, ya puesto
    largo = {g: np.linalg.norm(np.diff(X[:, a:b], axis=1), axis=2) / B.h for g, X in G.items()}
    assert largo[False].min() < 0.85 and 0.98 < largo[True].min() and largo[True].max() < 1.02
    assert np.abs(G[True][[0, -1]] - G[False][[0, -1]]).max() < 1e-9      # sale y llega donde siempre
    assert np.linalg.norm(np.diff(G[True][:, a:b], axis=0), axis=2).max() < 0.15


def test_la_cola_del_ocho_2_no_hace_esquina(monkeypatch):
    # La cola que agrega el video doblaba 45° en 1,6 d donde termina la ficha, y en la roldana se veía una esquina
    # (21 dic). Ahora dobla abierta; la cuerda de la ficha y los otros pasos no cambian.
    from nudos import animar
    from nudos.construir import construir
    from nudos.spec import cargar
    assert set(animar.COLA_ABIERTA) == {("ocho", 2)}
    modelo = construir(cargar("ocho"))
    hoy = {p.n: p for p in poses_video(modelo)}
    monkeypatch.setattr(animar, "COLA_ABIERTA", {})
    antes = {p.n: p for p in poses_video(modelo)}

    def dobla(p):
        """Lo más que dobla la cola en 1 d, en grados."""
        k = int(round(1.0 / p.h))
        t = np.diff(p.X[int(p.fin / p.h) - k:], axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        return float(np.degrees(np.arccos(np.clip((t[k:] * t[:-k]).sum(1), -1, 1))).max())

    assert dobla(antes[2]) > 25 and dobla(hoy[2]) < 12
    n = int(hoy[2].fin / hoy[2].h)
    assert np.array_equal(hoy[2].X[:n], antes[2].X[:n]) and not np.allclose(hoy[2].X, antes[2].X)
    assert all(np.array_equal(hoy[q].X, antes[q].X) for q in (1, 3))


def _asentar_con_motor_falso(monkeypatch, lejos, desdes=None, rompe=None):
    """animar_largo con un motor de mentira: la cuerda queda a lejos(cuadros de la guía) d de B. En
    `desdes` van, por cada llamada, el resultado desde el que sigue (o None) y el que da. Si
    rompe(llamada) es verdad, esa llamada se cae como el motor con una energía que no es finita."""
    import nudos.animar as an
    import nudos.fisica.atar as atar
    from nudos.animar import PoseVideo, Tramo
    X = np.column_stack([np.arange(20) * 0.2, np.zeros(20), np.full(20, 0.5)])
    B = PoseVideo(n=2, X=X, h=0.2, o=0.0, largo=3.8, cola=0.0, ficha=X, h_ficha=0.2,
                  resaltado=None, esperada=None, modo="firme")
    guia = [types.SimpleNamespace() for _ in range(30)]
    tr = Tramo(2, "firme", X.copy(), X.copy(), guia, {"acomodar": (0, 9), "asentar": (10, 29)})
    for nombre in ("_tramo_largo_seno", "_tramo_largo_gaza", "_tramo_largo_seno_poste"):
        monkeypatch.setattr(an, nombre, lambda *a, **k: None)
    monkeypatch.setattr(an, "_tramo_largo_firme", lambda *a, **k: tr)
    largos = []

    def seguir(x0, g, solido=None, desde=None):
        largos.append(len(g))
        if rompe is not None and rompe(len(largos)):
            raise ValueError("zero-dimensional arrays cannot be concatenated")
        Y = X + np.array([lejos(len(g)), 0.0, 0.0])
        c = types.SimpleNamespace(X=[X, Y], esperas=0, newton=0, medio=None)
        if desdes is not None:
            desdes.append((desde, c))
        return c
    monkeypatch.setattr(atar, "seguir", seguir)
    monkeypatch.setattr(atar, "comprobar", lambda *a, **k: [])
    a = animar_largo(B, B)
    return largos, a


def test_si_queda_lejos_sigue_asentandose_en_tandas(monkeypatch):
    # El paso 2 del fugitivo quedaba a 0,39 d con 0,6 s de más; con 2 s, a 0,03 d (8 dic). El 4, con
    # la cuerda que se da sobre el palo, a 0,31 d tras las dos primeras (9 dic): hay una tercera.
    from nudos.animar import ASENTAR_MAS
    n1, n2, n3 = (round(s * FPS) for s in ASENTAR_MAS)
    largos, a = _asentar_con_motor_falso(monkeypatch, lambda n: 0.4 if n < 30 + n1 + n2 else 0.05)
    assert largos == [30, 30 + n1, 30 + n1 + n2]
    assert a.fallas == [] and a.fases["asentar"] == (10, 30 + n1 + n2 - 1)
    largos, a = _asentar_con_motor_falso(monkeypatch, lambda n: 0.4 if n < 30 + n1 + n2 + n3 else 0.05)
    assert largos == [30, 30 + n1, 30 + n1 + n2, 30 + n1 + n2 + n3] and a.fallas == []


def test_cada_tanda_de_asentar_sigue_desde_la_anterior(monkeypatch):
    # La media llave 2 se ataba 4 veces entera, una por tanda (14 dic): cada tanda sigue desde donde
    # quedó el motor (`seguir` con `desde`), que da lo mismo que atar la guía alargada.
    # Como el motor de mentira nunca llega (y queda cerca, a menos de ASENTAR_FIRME_HASTA), después va el
    # reintento con el asentado firme (16 dic), que empieza de cero y también sigue tanda a tanda.
    desdes = []
    _asentar_con_motor_falso(monkeypatch, lambda n: 0.4, desdes)
    assert len(desdes) == 8 and desdes[0][0] is None and desdes[4][0] is None
    assert all(desdes[k][0] is desdes[k - 1][1] for k in (1, 2, 3, 5, 6, 7))


def test_si_un_reintento_se_cae_queda_el_intento_anterior(monkeypatch):
    # En el fugitivo 2 y la liberación rápida 4 con la cola en U (18 dic), el primer intento ataba y un
    # reintento llegaba a una energía que no es finita: el motor se caía y botaba el paso entero. Aquí,
    # el reintento con el asentado firme (la quinta llamada) se cae: queda el primero, con sus tandas.
    largos, a = _asentar_con_motor_falso(monkeypatch, lambda n: 0.4, rompe=lambda k: k == 5)
    assert len(largos) == 5 and a.fases["asentar"][1] == largos[3] - 1
    # El primer intento no es un reintento: si se cae, se cae el paso.
    with pytest.raises(ValueError):
        _asentar_con_motor_falso(monkeypatch, lambda n: 0.4, rompe=lambda k: k == 1)


def test_si_ya_quedo_cerca_no_se_asienta_de_mas(monkeypatch):
    largos, a = _asentar_con_motor_falso(monkeypatch, lambda n: 0.1)
    assert largos == [30] and a.fases["asentar"] == (10, 29)
    n1 = round(0.6 * FPS)
    largos, a = _asentar_con_motor_falso(monkeypatch, lambda n: 0.4 if n < 30 + n1 else 0.1)
    assert largos == [30, 30 + n1]


def test_con_lento_la_mano_tira_mas_despacio_al_final(fugitivo_atado):
    # La cornamusa 3 se estiraba un 2,7 % al tirar, con la cuerda atrasada alrededor del cuerno;
    # con los últimos 12 d a 2,5 d/s, un 0,16 % (8 dic). Sin `lento`, la guía no cambia.
    from nudos.animar import (ARRANQUE_LARGO, TIRAR_LENTO, VEL_TIRAR, VEL_TIRAR_LENTO,
                              _solido_libre)
    PV = {p.n: p for p in poses_video(fugitivo_atado)}
    A, B, poste = PV[1], PV[2], _solido_libre(fugitivo_atado.spec, 2)
    tr0, tr = (_tramo_largo_enhebrar(A, B, poste, lento=v) for v in (0.0, TIRAR_LENTO))
    assert all(np.array_equal(a.G, b.G) for a, b in zip(tr0.guia, _tramo_largo_enhebrar(A, B, poste).guia))
    assert len(tr.guia) > len(tr0.guia)

    def vel(t):
        a, b = t.fases["tirar"]
        punta = np.array([g.G[-1] for g in t.guia[a:b + 1]])
        paso = np.linalg.norm(np.diff(punta, axis=0), axis=1)
        return paso * FPS, np.cumsum(paso)
    v, lleva = vel(tr)
    # En el último medio segundo la mano baja la punta a la pose: eso no cuenta.
    final = lleva > lleva[-1] - TIRAR_LENTO / 2
    final[len(final) - int(ARRANQUE_LARGO * FPS) - 1:] = False
    assert np.max(v[final]) < VEL_TIRAR_LENTO * 1.2
    v0, _ = vel(tr0)
    assert np.max(v0) > VEL_TIRAR * 0.8 and np.max(v) > VEL_TIRAR * 0.8


def _tirar_con_motor_falso(monkeypatch, estira, estira_tirante=None):
    """animar_largo con un motor de mentira en un paso «punta»: la cuerda se estira
    estira(lento) del largo nominal, y con la mano tirante, estira_tirante (si no, igual)."""
    import nudos.animar as an
    import nudos.fisica.atar as atar
    from nudos.animar import PoseVideo, Tramo
    X = np.column_stack([np.arange(20) * 0.2, np.zeros(20), np.full(20, 0.5)])
    B = PoseVideo(n=2, X=X, h=0.2, o=0.0, largo=3.8, cola=0.0, ficha=X, h_ficha=0.2,
                  resaltado=None, esperada=None, modo="punta", enhebra=True)
    pedidos = []

    def enhebrar(A, B, solido=None, lento=0.0, tirante=False, suave=False, recoger=None):
        pedidos.append("tirante" if tirante else lento)
        guia = [types.SimpleNamespace(lento=lento, tirante=tirante) for _ in range(30)]
        return Tramo(2, "punta", X.copy(), X.copy(), guia, {"tirar": (0, 9), "asentar": (10, 29)})
    monkeypatch.setattr(an, "_tramo_largo_enhebrar", enhebrar)

    def seguir(x0, g, solido=None, desde=None):
        e = estira_tirante if g[0].tirante and estira_tirante else estira
        Y = X * np.array([1.0 + e(g[0].lento), 1.0, 1.0])
        return types.SimpleNamespace(X=[X, Y, X], esperas=0, newton=0, medio=None)
    monkeypatch.setattr(atar, "seguir", seguir)
    monkeypatch.setattr(atar, "comprobar", lambda *a, **k: [])
    return pedidos, animar_largo(B, B)


def test_si_al_tirar_se_estira_se_repite_mas_lento(monkeypatch):
    from nudos.animar import TIRAR_LENTO
    pedidos, a = _tirar_con_motor_falso(monkeypatch, lambda lento: 0.0016 if lento else 0.027)
    assert pedidos == [0.0, TIRAR_LENTO] and a.fallas == []


def test_si_no_se_estira_no_se_repite(monkeypatch):
    from nudos.animar import TIRAR_LENTO
    pedidos, a = _tirar_con_motor_falso(monkeypatch, lambda lento: 0.004)
    assert pedidos == [0.0] and a.fallas == []
    # Si ni lento ni tirante ayudan, queda el primero.
    pedidos, a = _tirar_con_motor_falso(monkeypatch, lambda lento: 0.03 if lento else 0.02)
    assert pedidos == [0.0, TIRAR_LENTO, "tirante"] and "1.0200" in a.fallas[0]


def test_un_reintento_con_la_misma_guia_no_se_vuelve_a_atar(monkeypatch):
    # Con la mano por lo bajo, `tirante` no cambia la guía de `lento`: la media llave 2 y el tensor 5 ataban
    # dos veces lo mismo (14 dic). Se usa lo ya atado, y el paso termina igual.
    import nudos.animar as an
    import nudos.fisica.atar as atar
    from nudos.animar import TIRAR_LENTO, PoseVideo, Tramo
    X = np.column_stack([np.arange(20) * 0.2, np.zeros(20), np.full(20, 0.5)])
    B = PoseVideo(n=2, X=X, h=0.2, o=0.0, largo=3.8, cola=0.0, ficha=X, h_ficha=0.2,
                  resaltado=None, esperada=None, modo="punta", enhebra=True)
    pedidos, atados = [], []

    def enhebrar(A, B, solido=None, lento=0.0, tirante=False, suave=False, recoger=None):
        pedidos.append("tirante" if tirante else lento)
        guia = [types.SimpleNamespace(lento=lento) for _ in range(30)]       # tirante no cambia nada
        return Tramo(2, "punta", X.copy(), X.copy(), guia, {"tirar": (0, 9), "asentar": (10, 29)})
    monkeypatch.setattr(an, "_tramo_largo_enhebrar", enhebrar)

    def seguir(x0, g, solido=None, desde=None):
        atados.append(g[0].lento)
        Y = X * np.array([1.0 + (0.03 if g[0].lento else 0.02), 1.0, 1.0])
        return types.SimpleNamespace(X=[X, Y, X], esperas=0, newton=0, medio=None)
    monkeypatch.setattr(atar, "seguir", seguir)
    monkeypatch.setattr(atar, "comprobar", lambda *a, **k: [])
    a = animar_largo(B, B)
    assert pedidos == [0.0, TIRAR_LENTO, "tirante"] and atados == [0.0, TIRAR_LENTO]
    assert "1.0200" in a.fallas[0]


def test_si_todavia_se_estira_se_repite_con_la_mano_tirante(monkeypatch):
    # El paso 2 del ballestrinque doble (9 dic): lento no ayuda; con la mano que no aleja la cola
    # del nudo, ata.
    from nudos.animar import TIRAR_LENTO
    pedidos, a = _tirar_con_motor_falso(monkeypatch, lambda lento: 0.014, lambda lento: 0.0016)
    assert pedidos == [0.0, TIRAR_LENTO, "tirante"] and a.fallas == []


def test_el_lazo_recogido_mide_lo_que_la_cuerda_y_llega_a_la_pierna():
    """`_recogido`: el lazo suelto a medio recoger va de lo último guiado a la entrada, mide lo que la
    cuerda que todavía no pasó, y con el largo de la pierna de B es la pierna."""
    from nudos.animar import _largos_acum, _recogido
    h = 0.2
    # Un lazo de unos 31 d que sale de (0, 0) y vuelve junto a él, a (0, 2), por la vuelta larga.
    r, a = math.hypot(5.0, 1.0), math.atan2(1.0, 5.0)
    t = np.linspace(-a, -2 * math.pi + a, 401)
    L0 = np.column_stack([-5 + r * np.cos(t), 1 + r * np.sin(t), np.full_like(t, 0.5)])
    L0 = np.column_stack([np.interp(np.arange(0, _largos_acum(L0)[-1], h), _largos_acum(L0), L0[:, i])
                          for i in range(3)])
    LB = np.column_stack([np.zeros(11), np.linspace(0.0, 2.0, 11), np.full(11, 0.5)])     # 2 d derecho
    P0, P1 = L0[0], L0[-1] + np.array([0.0, 0.3, 0.0])
    for largo in (25.0, 12.0, 4.0):
        x = np.arange(0.0, largo + 1e-9, h)
        P = _recogido(L0, LB, P0, P1, x, largo, h)
        assert np.allclose(P[0], P0) and np.allclose(P[-1], P1, atol=1e-6)
        assert float(_largos_acum(P)[-1]) == pytest.approx(largo, rel=0.01)
    x = np.arange(0.0, 2.0 + 1e-9, h)
    assert np.allclose(_recogido(L0, LB, LB[0], LB[-1], x, 2.0, h), LB, atol=1e-6)


@pytest.mark.parametrize("lejos", [False, True])
def test_si_al_tirar_el_motor_lanza_el_lazo_se_repite_recogiendolo(monkeypatch, lejos):
    # El paso 2 del ballestrinque doble (Gabriel, 9 dic): al tirar, el lazo suelto saltaba encima del
    # palo y volvía a caer. Se repite con el lazo guiado desde el cuadro más bajo antes del salto. Solo
    # sobre el palo acostado: sin él, no se repite. Y si lo repetido no llega a la pose (el paso 3 del
    # tensor terminaba a 1,1 d), queda el primero.
    import nudos.animar as an
    import nudos.fisica.atar as atar
    from nudos.animar import PoseVideo, Tramo
    X = np.column_stack([np.arange(20) * 0.2, np.zeros(20), np.full(20, 0.5)])
    B = PoseVideo(n=2, X=X, h=0.2, o=0.0, largo=3.8, cola=0.0, ficha=X, h_ficha=0.2,
                  resaltado=None, esperada=None, modo="punta", enhebra=True)
    pedidos = []
    k = np.full(20, 1.0)
    k[5:12] = 0.0                                  # lo suelto, al tirar

    # La cuerda baja 0,5 d en los cuadros 1 a 3 (cae del aire), y sin recoger sube 3 d en el 6 (toda,
    # para que no cambie su largo). La punta sigue a la guía: no rebota.
    alto = [0.0, -0.3, -0.5, -0.5, 0.0, 1.5, 3.0, 1.5]

    def cuadro(f, recoger):
        dz = alto[f] if f < len(alto) else 0.0
        y = X.copy()
        y[:, 2] += dz if recoger is None or f < 3 else min(dz, 0.0)
        return y

    def enhebrar(A, B, solido=None, lento=0.0, tirante=False, suave=False, recoger=None):
        pedidos.append(recoger)
        guia = [types.SimpleNamespace(G=cuadro(f, recoger), k=k.copy(), recoger=recoger) for f in range(12)]
        return Tramo(2, "punta", X.copy(), X.copy(), guia, {"tirar": (0, 9), "asentar": (10, 11)})
    monkeypatch.setattr(an, "_tramo_largo_enhebrar", enhebrar)

    def seguir(x0, g, solido=None, desde=None):
        Xs = [cuadro(f, g[0].recoger) for f in range(len(g))]
        if lejos and g[0].recoger is not None:
            Xs[-1] = Xs[-1] + [0.0, 1.0, 0.0]
        return types.SimpleNamespace(X=Xs, esperas=0, newton=0, medio=None)
    monkeypatch.setattr(atar, "seguir", seguir)
    monkeypatch.setattr(atar, "comprobar", lambda *a, **k: [])
    from nudos.anfitrion import Poste
    poste = Poste(types.SimpleNamespace(radio=1.5, desde=-14.0, hasta=14.0))
    a = an.animar_largo(B, B, solido=poste)
    assert pedidos[0] is None and len(pedidos) == 2
    f, Xr = pedidos[1]
    assert f == 2 and np.allclose(Xr[5:12, 2], 0.0)
    assert (max(float(np.max(x[5:12, 2])) for x in a.X) < 1.0) is not lejos
    pedidos.clear()
    an.animar_largo(B, B, solido=None)
    assert pedidos == [None]
    # Sin un palo, solo si el paso está en RECOGER_SIN_PALO.
    pedidos.clear()
    an.animar_largo(B, dataclasses.replace(B, recoge_sin_palo=True), solido=None)
    assert pedidos[0] is None and [p[0] for p in pedidos[1:]] == [2]


@pytest.fixture(scope="module")
def tensor_atado():
    """El tensor con las poses del motor, las mismas con que se ata."""
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["tensor"])["tensor"]
    return m, {p.n: p for p in poses_video(m)}


def test_el_lazo_en_el_firme_del_tensor_se_tuerce_en_su_lugar(tensor_atado):
    # Paso 2 del tensor: por «punta», la mano enhebraba el chicote por todo el camino nuevo (unos
    # 145 d) y la cuerda suelta le caía encima al lazo (8 dic). La cuerda del lazo entra por el
    # chicote: la bolsa sale junto al cruce, se voltea y crece mientras la cola se corre por su
    # camino, y el firme queda quieto.
    m, PV = tensor_atado
    A, B = PV[1], PV[2]
    poste = _solido_libre(m.spec, 2)
    assert abs(_entra_por_el_chicote(A, B) - 17.4) < 0.5
    tr = _tramo_largo_gaza(A, B, por_chicote=True, solido=poste)
    assert tr is not None and tr.modo == "gaza-chicote"
    assert {"bolsa", "voltear", "crecer", "asentar"} <= set(tr.fases)
    G = _sin_saltos(tr, A, B, "crecer")
    h = B.h
    for g in G[:tr.fases["bolsa"][1] + 1]:
        assert not encontrar_cruces(g, h)                     # la bolsa no se cruza
    (c,) = encontrar_cruces(B.X, h)
    firme = int(min(c.sa, c.sb) / h) - int(round(GAZA_ARRIBA / h)) - 1
    for g in G:
        assert np.max(np.linalg.norm(g[:firme] - A.X[:firme], axis=1)) < GAZA_QUIETO
        assert poste.penetracion(g) == 0.0
    a, b = B.tramo_ficha()
    xs = G[-1][a:b + 1]
    assert list(secuencia_obtenida(xs, h, encontrar_cruces(xs, h))) == list(B.esperada)


def test_la_gaza_por_el_chicote_es_solo_del_lazo_en_el_firme(tensor_atado, modelo_as_de_guia):
    # En el as de guía, la cuerda de la gaza pequeña entra por el firme, y los demás pasos del
    # tensor no forman una sola gaza: ninguno va por el chicote. En los 36 nudos, solo el paso 2
    # del tensor (8 dic).
    m, PV = tensor_atado
    pasos = [(PV[n - 1], PV[n]) for n in (3, 4, 5, 6)]
    PA = poses_video(modelo_as_de_guia)
    pasos += list(zip(PA[:-1], PA[1:]))
    assert all(_tramo_largo_gaza(A, B, por_chicote=True) is None for A, B in pasos)


def test_con_anfitrion_la_vuelta_se_lleva_por_el_lado_del_chicote(tensor_atado):
    # Paso 4 del tensor: el lado libre más cercano a la vuelta era el firme, que sube a lo que se
    # sujeta, y la mano llevaba con la vuelta también el seno (8 dic). Con el poste, el libre es
    # el chicote, y el seno (el primer lazo) se queda donde está.
    m, PV = tensor_atado
    A, B = PV[3], PV[4]
    N = len(B.X)
    assert _vuelta_y_seno(A, B)[5] == 0
    a, b, pata1, pata2, punta, libre, D = _vuelta_y_seno(A, B, firme_quieto=True)
    assert libre == N - 1
    tr = _tramo_largo_vuelta(A, B, _solido_libre(m.spec, 4))
    assert tr is not None and tr.vuelta["j0"] > max(pata2)
    seno = slice(min(pata1) - 20, max(pata2) + 20)
    a0, a1 = tr.fases["aire"]
    for g in tr.guia[a0:a1 + 1]:
        assert np.max(np.linalg.norm(g.G[seno] - A.X[seno], axis=1)) < 1.0


def test_la_punta_del_lazo_se_mete_por_encima_de_un_borde_y_por_debajo_del_otro(tensor_atado):
    # Paso 4 del tensor: deslizando la vuelta sobre la punta del seno, dos cruces nacían casi en
    # el mismo punto con el encima opuesto y la guía los daba vuelta (8 dic). La mano lleva el
    # lazo hasta que su punta pasa sobre el borde de abajo y queda antes del de arriba, y después
    # lo mete: los cruces con el borde de arriba nacen solo al meterlo.
    m, PV = tensor_atado
    A, B = PV[3], PV[4]
    poste = _solido_libre(m.spec, 4)
    tr = _tramo_largo_meter(A, B, poste)
    assert tr is not None and tr.modo == "meter"
    assert {"aire", "meter", "asentar"} <= set(tr.fases)
    G = _sin_saltos(tr, A, B, "meter")
    h = B.h
    a, b, pata1, pata2, *_ = _vuelta_y_seno(A, B, firme_quieto=True)
    lazo = range(a, b + 1)
    arriba = range(min(pata2) - 3, max(pata2) + 4)

    def con_arriba(g):
        return [c for c in encontrar_cruces(g, h)
                if (round(c.sa / h) in lazo and round(c.sb / h) in arriba)
                or (round(c.sb / h) in lazo and round(c.sa / h) in arriba)]
    assert not con_arriba(G[tr.fases["aire"][1]])
    assert len(con_arriba(G[tr.fases["meter"][1]])) == 2
    for g in G:
        assert poste.penetracion(g) == 0.0
    f0, f1 = B.tramo_ficha()
    xs = G[-1][f0:f1 + 1]
    assert list(secuencia_obtenida(xs, h, encontrar_cruces(xs, h))) == list(B.esperada)


def test_meter_la_punta_es_solo_con_anfitrion(tensor_atado):
    # En los 36 nudos, solo el paso 4 del tensor (8 dic): la margarita, sin anfitrión, sigue con
    # la vuelta, y los demás pasos del tensor no meten un lazo en otro.
    m, PV = tensor_atado
    for n in (2, 3, 5, 6):
        assert _tramo_largo_meter(PV[n - 1], PV[n], _solido_libre(m.spec, n)) is None
    A, B = PV[3], PV[4]
    assert _tramo_largo_meter(A, B, None) is None


def test_la_cola_que_no_cabe_acostada_va_por_el_aire():
    # La punta termina dentro de un anillo de cuerda (como en el paso 3 del nudo aguja, dentro de un
    # seno cerrado): acostada no sale en ninguna dirección, y por el aire pasa sobre el anillo y se
    # acuesta afuera (el atado de los 33, 8 dic).
    from scipy.spatial import cKDTree

    from nudos.animar import COLA_AIRE_LIBRE, COLA_AIRE_SOBRE, COLA_LIBRE, _cola, _cola_aire
    h = 0.2
    x = np.linspace(-3.0, 0.0, 16)
    Xf = np.column_stack([x, np.zeros_like(x), np.linspace(2.0, 0.55, 16)])
    a = np.arange(0.0, 2 * np.pi, h / 6.0)
    anillo = np.column_stack([6.0 * np.cos(a), 6.0 * np.sin(a), np.full_like(a, 0.55)])
    assert _cola(Xf, h, 24.0, [anillo]) is None
    P, largo = _cola_aire(Xf, h, 24.0, [anillo])
    assert np.allclose(P[0], Xf[-1]) and largo[-1] >= 24.0
    # Pasa sobre el anillo por lo menos COLA_AIRE_SOBRE más alto que él, y lejos de él en el espacio.
    assert P[:, 2].max() >= 0.55 + COLA_AIRE_SOBRE - 1e-6
    assert cKDTree(anillo).query(P)[0].min() >= COLA_AIRE_LIBRE - 1e-9
    # Termina acostada afuera, a COLA_LIBRE del anillo vista desde arriba.
    fin = P[-20:]
    assert np.allclose(fin[:, 2], fin[-1, 2]) and fin[-1, 2] <= 0.6
    assert np.linalg.norm(fin[:, :2], axis=1).min() >= 6.0 + COLA_LIBRE


def test_la_cola_que_no_cabe_acostada_cae_encima_de_lo_que_cruza():
    # La punta termina dentro de un anillo de cuerda (como en el paso 3 del nudo aguja, dentro de un
    # seno cerrado): acostada no sale en ninguna dirección. La mano la deja caer (Gabriel, 9 dic):
    # pasa encima del anillo, apoyada en él, y se acuesta afuera.
    from scipy.spatial import cKDTree

    from nudos.animar import COLA_ENCIMA, COLA_LIBRE, _cola, _cola_encima
    from nudos.fisica.contacto import DMIN
    h = 0.2
    x = np.linspace(-3.0, 0.0, 16)
    Xf = np.column_stack([x, np.zeros_like(x), np.linspace(2.0, 0.55, 16)])
    a = np.arange(0.0, 2 * np.pi, h / 6.0)
    anillo = np.column_stack([6.0 * np.cos(a), 6.0 * np.sin(a), np.full_like(a, 0.55)])
    assert _cola(Xf, h, 24.0, [anillo]) is None
    P, largo = _cola_encima(Xf, h, 24.0, [anillo])
    assert np.allclose(P[0], Xf[-1]) and largo[-1] >= 24.0
    # Cruza el anillo encima de él, apoyada: ni a menos de dmin ni en el aire.
    assert cKDTree(anillo).query(P)[0].min() >= DMIN - 1e-9
    assert P[:, 2].max() <= 0.55 + COLA_ENCIMA + 1e-6
    sobre = np.abs(np.linalg.norm(P[:, :2], axis=1) - 6.0) < 0.05
    assert sobre.any() and P[sobre, 2].min() >= 0.55 + DMIN
    # Termina acostada afuera, a COLA_LIBRE del anillo vista desde arriba.
    fin = P[-20:]
    assert np.allclose(fin[:, 2], fin[-1, 2]) and fin[-1, 2] <= 0.6
    assert np.linalg.norm(fin[:, :2], axis=1).min() >= 6.0 + COLA_LIBRE


def test_la_cola_no_baja_a_la_mesa_por_dentro_del_anfitrion():
    # La punta descansa sobre el poste, a lo largo de él (como en el paso 1 del ballestrinque doble):
    # la cola que sigue derecho bajaba por dentro del poste (0,82 d). Baja por otro lado.
    from nudos.anfitrion import Poste
    from nudos.animar import _cola
    from nudos.spec import Anfitrion
    poste = Poste(Anfitrion("poste", radio=1.5, desde=-14, hasta=14))
    h = 0.2
    x = np.linspace(0.5, -2.5, 16)
    Xf = poste.punto(x, np.full_like(x, -36.0))
    assert poste.penetracion(Xf) < 1e-6
    P, largo = _cola(Xf, h, 30.0, [], poste)
    assert np.allclose(P[0], Xf[-1]) and largo[-1] >= 30.0
    assert poste.penetracion(P) <= 0.05


def test_la_cola_que_cae_encima_no_vuelve_sobre_la_punta():
    # La punta baja empinada dentro de un anillo (como en el paso 2 de la vuelta de braza, que baja
    # del palo): una cola que subía en 1 d volvía sobre ella, y el contacto veía chocar dos puntos a
    # más de VECINOS a lo largo de la cuerda.
    from scipy.spatial import cKDTree

    from nudos.animar import _cola_encima, _largos_acum, _uniforme
    from nudos.fisica.contacto import DMIN, VECINOS
    t = np.linspace(0.0, 1.0, 201)
    Xf = np.column_stack([-3.0 + 3.0 * t, np.zeros_like(t), 10.0 - 2.0 * t ** 2])
    M = int(round(_largos_acum(Xf)[-1] / 0.2)) + 1
    Xf = _uniforme(Xf, M)
    h = float(np.mean(np.linalg.norm(np.diff(Xf, axis=0), axis=1)))
    a = np.arange(0.0, 2 * np.pi, h / 6.0)
    anillo = np.column_stack([6.0 * np.cos(a), 6.0 * np.sin(a), np.full_like(a, 0.55)])
    P, largo = _cola_encima(Xf, h, 30.0, [anillo])
    Q = np.vstack([Xf[:-1], P])
    s = np.concatenate([np.arange(len(Xf) - 1) * h, (len(Xf) - 1) * h + _largos_acum(P)])
    pares = cKDTree(Q).query_pairs(DMIN, output_type="ndarray")
    assert not np.any(np.abs(s[pares[:, 0]] - s[pares[:, 1]]) > VECINOS)


def test_la_punta_cruza_el_palo_sin_tocar_la_cuerda_que_esta_encima():
    # El paso 2 del ballestrinque doble (Gabriel, 9 dic: «Sí, así»): la punta pasaba sobre el palo
    # pegada al firme y arrastraba el comienzo de la cola. Ahora cruza más lejos y más alta.
    from nudos.anfitrion import Poste
    from nudos.animar import AIRE_ARRIBA, AIRE_CERCA, _alejar_aire
    poste = Poste(types.SimpleNamespace(radio=1.5, desde=-14.0, hasta=14.0))
    arriba = poste.zc + poste.rb
    quieta = np.column_stack([np.linspace(1.0, 13.0, 61), np.zeros(61), np.full(61, arriba)])
    y = np.linspace(5.0, -5.0, 101)
    Q = np.column_stack([np.full(101, 0.3), y, arriba + 0.8 * np.exp(-(y / 3.0) ** 2)])
    Q2 = _alejar_aire(Q, quieta, poste)
    d = np.linalg.norm(Q2[:, None] - quieta[None], axis=2).min()
    assert d >= AIRE_CERCA
    assert np.allclose(Q2[[0, -1]], Q[[0, -1]])            # sale de la punta y llega a la entrada
    k = int(np.argmin(np.abs(y)))
    assert Q2[k, 0] < Q[k, 0] - 2.0 and Q2[k, 2] >= Q[k, 2] + AIRE_ARRIBA - 1e-6
    # Lejos de la cuerda, o sin palo, el camino no cambia.
    lejos = Q + np.array([-8.0, 0.0, 0.0])
    assert _alejar_aire(lejos, quieta, poste) is lejos
    assert _alejar_aire(Q, quieta, None) is Q
    # Llegando a la entrada, la punta pasa junto a lo que cruza: ahí no cambia.
    corto = Q[:52]
    assert _alejar_aire(corto, quieta, poste) is corto


def test_la_punta_que_viene_de_lejos_va_baja_y_sube_recien_al_llegar():
    # Gabriel, 10 dic («Después del corte»): en el fugitivo 4 la punta subía a mitad de camino, lejos
    # del nudo, y quedaba 5,4 s fuera de cuadro. Ahora va baja y se junta con el arco al llegar.
    from nudos.anfitrion import Poste
    from nudos.animar import (AIRE_BAJO, AIRE_BAJO_DESDE, AIRE_HOLGURA, AIRE_JOROBA, AIRE_RADIO, AIRE_SALE,
                              AIRE_SUBE, AIRE_SUBE_MIN, AIRE_TREPA, _aire, _aire_bajo, _radio_min)
    p0, p1 = np.array([-40.0, 3.0, 0.5]), np.array([0.0, 0.0, 1.5])
    t0, t1 = np.array([-1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0])    # la punta mira lejos de la entrada
    alto = 5.0
    Q = _aire_bajo(p0, t0, p1, t1, alto, np.zeros((0, 3)))
    arco = _aire(p0, t0, p1, t1, alto)
    assert np.allclose(Q[0], p0) and np.allclose(Q[-1], p1)
    # Lejos de la entrada va baja, a lo sumo AIRE_BAJO sobre la punta; el arco subía mucho más.
    hz = lambda P: np.linalg.norm(P[:, :2] - p1[:2], axis=1)
    lejos = hz(Q) > AIRE_SUBE + AIRE_TREPA + 0.5
    assert Q[lejos, 2].max() <= p0[2] + AIRE_BAJO + 0.05
    assert arco[hz(arco) > AIRE_SUBE + AIRE_TREPA + 0.5, 2].max() > p0[2] + AIRE_BAJO + 1.0
    # Al llegar es el arco: llega a la entrada como siempre.
    assert np.allclose(Q[hz(Q) < AIRE_SUBE_MIN - 0.5][-5:], arco[hz(arco) < AIRE_SUBE_MIN - 0.5][-5:])
    # Y no sube para volver a bajar: se junta donde el arco ya bajó (el fugitivo 4 subía 3,8 d).
    assert Q[~lejos, 2].max() <= max(p0[2] + AIRE_BAJO, p1[2]) + AIRE_JOROBA + 0.05
    assert arco[hz(arco) < AIRE_SUBE, 2].max() > max(p0[2] + AIRE_BAJO, p1[2]) + 0.5
    # Sale dando la vuelta hacia arriba, sin gancho y casi sin ir hacia atrás.
    assert _radio_min(Q) >= min(AIRE_RADIO, _radio_min(arco))
    assert _radio_min(Q[hz(Q) > AIRE_SUBE + AIRE_TREPA]) >= AIRE_RADIO
    assert Q[:, 0].min() > p0[0] - 0.5
    # De cerca, el arco de siempre.
    assert _aire_bajo(p1 - [AIRE_BAJO_DESDE - 1.0, 0, 0], t0, p1, t1, alto, np.zeros((0, 3))) is None
    # Si lo bajo pasa sobre cuerda que no se mueve a menos de AIRE_HOLGURA, tampoco.
    alla = (Q[:, 2] > p0[2] + AIRE_BAJO - 0.1) & (hz(Q) > AIRE_SUBE + AIRE_TREPA + 1.0) \
        & (np.linalg.norm(Q[:, :2] - p0[:2], axis=1) > AIRE_SALE + 2.0)
    assert alla.sum() > 5
    assert _aire_bajo(p0, t0, p1, t1, alto, Q[alla] - [0.0, 0.0, AIRE_HOLGURA - 0.2]) is None
    assert _aire_bajo(p0, t0, p1, t1, alto, Q[alla] - [0.0, 0.0, AIRE_HOLGURA + 0.2]) is not None
    # Ni si lo bajo atraviesa el anfitrión.
    poste = Poste(types.SimpleNamespace(radio=1.5, desde=-14.0, hasta=14.0))
    p0p, p1p = np.array([3.0, -40.0, 0.5]), np.array([0.0, 20.0, 0.5])   # el palo, a lo ancho de lo bajo
    t0p = np.array([0.0, -1.0, 0.0])
    assert _aire_bajo(p0p, t0p, p1p, t1, alto, np.zeros((0, 3)), poste) is None
    assert _aire_bajo(p0p, t0p, p1p, t1, alto, np.zeros((0, 3))) is not None


@pytest.mark.parametrize("slug, n", [("nudo-de-liberacion-rapida", 4), ("media-llave-y-dos-cotes", 2)])
def test_en_los_pasos_de_aire_arco_la_punta_va_por_el_arco_de_siempre(monkeypatch, slug, n):
    # Liberación 4 (11 dic): con lo bajo, el cruce 3 salía al revés en el enhebrado. Media llave 2 (Gabriel,
    # 14 dic: «Sí, al arco»): por lo bajo, la cuerda se estiraba un 3,2 % y no llegaba a la pose. En los dos,
    # la guía es la de antes (AIRE_ARCO).
    from nudos import animar
    from nudos.fisica import atar
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos([slug])[slug]
    PV = {p.n: p for p in animar.poses_video(m)}

    class Corte(BaseException):
        pass

    def guia(desde):
        cap = {}

        def corta(x0, g, *a, **k):
            cap["g"] = g
            raise Corte()
        monkeypatch.setattr(atar, "seguir", corta)
        monkeypatch.setattr(animar, "AIRE_BAJO_DESDE", desde)
        with pytest.raises(Corte):
            animar._animar_largo_paso(m.spec, PV[n - 1], PV[n])
        return np.array([x.G[-1] for x in cap["g"]])

    desde = animar.AIRE_BAJO_DESDE
    hoy = guia(1e9)
    assert np.array_equal(guia(desde), hoy)
    monkeypatch.setattr(animar, "AIRE_ARCO", set())
    assert len(guia(desde)) != len(hoy)                  # sin la excepción, iría por lo bajo


def test_por_lo_bajo_la_mano_va_rapida_solo_donde_va_derecho():
    # En las curvas, la cuerda que la mano lleva por delante barre más que la mano: a 18 d/s, en la
    # salida de la cornamusa 5 pasaba 0,45 d por cuadro (SALTO es 0,35).
    from nudos.animar import _tramo_recto
    recta = np.c_[np.linspace(0, 40, 401), np.zeros(401), np.zeros(401)]
    vuelta = np.c_[40 + 3 * np.sin(np.linspace(0, np.pi, 60)), 3 - 3 * np.cos(np.linspace(0, np.pi, 60)), np.zeros(60)]
    Q = np.vstack([recta, vuelta[1:], recta[::-1][1:] + [0, 6, 0]])
    a, b = _tramo_recto(Q, 5.0)
    assert 0 <= a <= 1.0 and 34.0 <= b <= 36.0          # la primera recta, salvo los 5 d antes de la vuelta
    assert _tramo_recto(vuelta, 5.0) == (0.0, 0.0)


def test_sobre_el_palo_la_cuerda_que_pide_lo_levantado_sale_de_los_lados():
    # El paso 5 del constrictor (9 dic): la guía levantaba las vueltas apretadas contra el palo para
    # que pasara la punta, pero pedía 6,7 d de cuerda de más y el motor las dejaba pegadas al palo.
    from nudos.anfitrion import Poste
    from nudos.animar import HOLGURA_MIN, _dar_holgura, _recolocar
    h = 0.2
    n = 201
    x = (np.arange(n) - 100) * h
    recta = np.column_stack([x, np.zeros(n), np.full(n, 0.5)])
    # Dos jorobas que estiran la cuerda 2x: una antes del nodo 100 y otra después.
    G = recta.copy()
    for c in (60, 140):
        G[c - 10:c + 11, 2] += 1.5 * np.sin(np.linspace(0, np.pi, 21))
    Q = _recolocar(G, 100, n - 1, h)
    seg = np.linalg.norm(np.diff(Q, axis=0), axis=1)
    assert seg.max() <= h + 1e-6                           # nada se estira
    assert np.allclose(Q[100], G[100])                      # el nodo del medio no se mueve
    assert Q[0, 0] > G[0, 0] + 0.5 and Q[-1, 0] < G[-1, 0] - 0.5   # los lados entran
    # En la guía: solo sobre el palo y solo si falta más de HOLGURA_MIN.
    poste = Poste(types.SimpleNamespace(radio=1.5, desde=-14.0, hasta=14.0))
    k = np.full(n, 5.0)
    def guia(alto):
        H = recta.copy()
        for c in (60, 140):
            H[c - 10:c + 11, 2] += alto * np.sin(np.linspace(0, np.pi, 21))
        return [types.SimpleNamespace(G=H.copy(), k=k.copy()) for _ in range(5)]
    falta = lambda g: float(np.maximum(np.linalg.norm(np.diff(g[0].G, axis=0), axis=1) - h, 0).sum())
    mucha, poca = guia(4.0), guia(0.6)
    assert falta(mucha) > HOLGURA_MIN > falta(poca)
    antes = [g.G.copy() for g in poca]
    _dar_holgura(poca, h, poste)
    assert all(np.array_equal(g.G, a) for g, a in zip(poca, antes))
    _dar_holgura(mucha, h, poste)
    assert falta(mucha) < 0.5
    sin_palo = guia(4.0)
    antes = [g.G.copy() for g in sin_palo]
    _dar_holgura(sin_palo, h, None)
    assert all(np.array_equal(g.G, a) for g, a in zip(sin_palo, antes))


def test_la_cuerda_que_cuelga_casi_vertical_no_se_cruza_consigo_misma():
    # Desde arriba, sus segmentos miden 0,02 d y un temblor de 0,02 d cruzaba dos a 0,2 d de cuerda
    # (el fugitivo 4, 10 dic). Uno de 1 d de grueso no se cruza consigo mismo tan cerca; los de
    # verdad se quedan.
    from nudos.animar import _sin_cruces_pegados
    from nudos.cruces import encontrar_cruces
    z = np.arange(8) * -0.2
    x = np.array([0, 0, 0.02, -0.01, 0.01, 0.0, 0, 0])
    y = np.array([0, 0, 0.0, 0.01, 0.0, -0.01, 0, 0]) + np.arange(8) * 0.001
    cuelga = encontrar_cruces(np.column_stack([x, y, z]), 0.2)
    assert cuelga and _sin_cruces_pegados(cuelga, None) == ([], None)
    t = np.linspace(0, 2 * np.pi, 80)
    lazo = np.column_stack([np.sin(2 * t) * 3, np.sin(t) * 3, np.zeros_like(t)])   # un ocho
    cruces = encontrar_cruces(lazo, float(np.linalg.norm(lazo[1] - lazo[0])))
    assert len(cruces) == 1 and _sin_cruces_pegados(cruces, [(1.0, 2.0)]) == (cruces, [(1.0, 2.0)])


def test_el_apretado_largo_dura_lo_que_haga_falta_para_que_nada_salte():
    # 14 dic: en 1,5 s, el nudo aguja, la media llave y la vuelta de braza saltaban 0,38, 0,36 y
    # 0,54 d de un cuadro al siguiente al apretarse en el video (SALTO es 0,35).
    from nudos.animar import APRETAR, APRETAR_MARGEN, _repartir_apretado
    from nudos.fisica.atar import FPS, SALTO, saltos
    base = np.c_[np.linspace(0, 20, 101), np.zeros(101), np.zeros(101)]
    corto = [base, base + [0, 0.5, 0], base + [0, 0.5, 4.0]]          # 4,5 d: como siempre
    X = _repartir_apretado(corto)
    assert len(X) == round(APRETAR * FPS) + 1 and max(saltos(X)) <= SALTO
    largo = [base, base + [0, 12.0, 0], base + [0, 12.0, 20.0], base + [0, 0, 20.0]]   # 44 d
    X = _repartir_apretado(largo)
    assert len(X) > round(APRETAR * FPS) + 1
    assert max(saltos(X)) <= APRETAR_MARGEN * SALTO + 1e-9
    assert np.allclose(X[0], largo[0]) and np.allclose(X[-1], largo[-1])


def test_el_tensor_ajustable_se_aprieta_como_el_terminado_de_la_ficha_impresa(monkeypatch):
    # Gabriel, 16 dic: «Que quede más ajustado». El apretado del motor dejaba 74,6 d de cuerda entre las
    # vueltas, abiertas; el de la ficha impresa (sin el motor), 67,1. El video va por las rondas de ese
    # apretado (`_rondas_como_ficha`), cada una con los nodos de la ficha: la cuerda que sale del nudo
    # corre por el firme, y la última es el apretado de la ficha.
    from nudos import animar
    from nudos.apretar import apretado_delante
    from nudos.fisica import atar
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["tensor-ajustable"])["tensor-ajustable"]
    spec, final = m.spec, m.pasos[-1]
    F = np.asarray(final.puntos, float)
    L = (len(F) - 1) * final.h
    mapa = []
    rondas = animar._rondas_como_ficha(spec, final, mapa)
    assert len(mapa) == 1 and len(mapa[0][0]) == len(mapa[0][1])
    for Y in rondas:
        assert len(Y) == len(F)
        # El remuestreo corta las curvas cerradas: con el remate pegado a las vueltas, 1,02 milésimas (22 dic).
        assert abs(np.linalg.norm(np.diff(Y, axis=0), axis=1).sum() / L - 1) < 1.5e-3
    ficha = apretado_delante(spec, final)      # con su fila de AJUSTES, como en la ficha impresa
    Z = np.asarray(ficha.puntos, float)
    # El apretado de la ficha es el final de la última ronda, desde el chicote.
    largo_Z = np.linalg.norm(np.diff(Z, axis=0), axis=1).sum()
    Y = rondas[-1]
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Y, axis=0), axis=1))]
    uz = L - largo_Z + np.r_[0, np.cumsum(np.linalg.norm(np.diff(Z, axis=0), axis=1))]
    Yz = np.column_stack([np.interp(uz, u, Y[:, i]) for i in range(3)])
    assert np.max(np.linalg.norm(Yz - Z, axis=1)) < 0.1      # 0,04 d en la mediana: el remuestreo
    assert largo_Z < L - 10.0

    # La guía que sigue el motor: del último paso al apretado, sin que nada pase de la mano que tira.
    class Corte(BaseException):
        pass
    cap = {}

    def corta(x0, g, *a, **k):
        cap["x0"], cap["g"] = x0, g
        raise Corte()
    monkeypatch.setattr(atar, "seguir", corta)
    with pytest.raises(Corte):
        animar.animar_apretado(spec, m)
    g = [c.G for c in cap["g"]]
    v = max(np.linalg.norm(g[i] - g[i - 1], axis=1).max() for i in range(1, len(g))) * FPS
    assert v <= animar.VEL_TIRAR + 1e-6
    pose = animar.poses_atado(m)[-1]
    assert np.array_equal(cap["x0"], pose.X) and np.allclose(g[0], pose.X)


def test_sobre_el_poste_las_rondas_buscan_los_cruces_como_la_ficha(monkeypatch):
    # 17 dic: con lo de la mesa, el poste del constrictor, la braza, el fugitivo, la eslinga de barril y
    # el ballestrinque doble se miraba desde arriba, y ninguna ronda cumplía la secuencia. Van con lo
    # mismo que el apretado de la ficha (`anfitrion.apretar_paso`).
    from nudos import anfitrion, animar
    from nudos.spec import cargar

    class Corte(Exception):
        pass
    pedidos = []

    def para_apretar(paso, a, final):
        pedidos.append((paso.n, a.tipo))
        raise Corte()
    monkeypatch.setattr(anfitrion, "para_apretar", para_apretar)
    for slug in ("ballestrinque", "eslinga-de-barril"):
        spec = cargar(slug)
        with pytest.raises(Corte):
            animar._rondas_como_ficha(spec, None)
    assert pedidos == [(len(cargar("ballestrinque").pasos), "poste"), (len(cargar("eslinga-de-barril").pasos), "barril")]


def _vueltas(radio, vueltas=3, cola=10.0, h=0.2):
    """Una cuerda con una cola derecha, `vueltas` vueltas de radio `radio` juntas (paso de 1 d, se
    tocan) y otra cola derecha."""
    t = np.arange(0.0, 2 * np.pi * vueltas, h / radio)
    helice = np.column_stack([radio * np.cos(t), radio * np.sin(t), t / (2 * np.pi)])
    antes = helice[0] + np.outer(np.arange(cola, 0, -h), [0.0, -1.0, 0.0])
    despues = helice[-1] + np.outer(np.arange(h, cola + h, h), [0.0, 1.0, 0.0])
    return np.vstack([antes, helice, despues])


def test_el_mas_apretado_es_el_de_cuerpo_mas_corto():
    # Gabriel, 18 dic: «me gusta que quede bien apretado, como en la vida real», y «Sí, en todos»: el
    # video termina con el más apretado entre el de la ficha y el del motor. Más apretado: del primer
    # al último contacto de la cuerda consigo misma hay menos cuerda; las colas no cuentan.
    from nudos.animar import aprieta_mas_el_motor, cuerpo
    cerrado, abierto = _vueltas(2.0), _vueltas(2.6)
    assert cuerpo(cerrado) < cuerpo(abierto)
    assert 3 * 2 * np.pi * 2.0 < cuerpo(cerrado) < 3 * 2 * np.pi * 2.0 + 6.0   # las tres vueltas: cada una toca la siguiente
    assert cuerpo(_vueltas(2.0, cola=30.0)) == pytest.approx(cuerpo(cerrado), abs=0.01)
    assert aprieta_mas_el_motor(cerrado, abierto) and not aprieta_mas_el_motor(abierto, cerrado)
    assert not aprieta_mas_el_motor(cerrado, cerrado)
    derecha = np.c_[np.linspace(0, 20, 101), np.zeros(101), np.zeros(101)]
    assert cuerpo(derecha) == math.inf and not aprieta_mas_el_motor(derecha, cerrado)


def test_el_video_se_aprieta_con_el_motor_solo_donde_el_motor_aprieta_mas(monkeypatch):
    # Sin el motor: el «simple» construido sin él, y el camino del motor y el de la ficha cortados
    # donde empiezan a atar.
    from nudos import animar, apretar, fisica
    from nudos.fisica import atar
    from nudos.procesos import construir_varios
    from nudos.spec import cargar
    monkeypatch.delenv("NUDOS_MOTOR", raising=False)
    import copy
    m = copy.copy(construir_varios([cargar("simple")])[0])
    # Sin el motor, el apretado de la ficha acorta la cuerda (otros nodos) y el video no lo aprieta
    # (`apretado_quieto`); con el motor, tiene los nodos del último paso.
    F = np.asarray(m.pasos[-1].puntos, float)
    m.apretado = types.SimpleNamespace(puntos=F + [0.0, 0.0, 0.01])

    class PorElMotor(BaseException):
        pass

    class PorLaFicha(BaseException):
        pass

    def motor(*a, **k):
        raise PorElMotor()

    def seguir(*a, **k):
        raise PorLaFicha()
    monkeypatch.setattr(apretar, "_con_motor", motor)
    monkeypatch.setattr(atar, "seguir", seguir)
    pedidos = []
    for con_motor, gana in ((True, True), (True, False), (False, True)):
        monkeypatch.setattr(fisica, "usar_motor", lambda c=con_motor: c)
        monkeypatch.setattr(animar, "aprieta_mas_el_motor", lambda Z, R, g=gana: pedidos.append(len(R)) or g)
        with pytest.raises(PorElMotor if con_motor and gana else PorLaFicha):
            animar.animar_apretado(m.spec, m)
    # Se compara con la última ronda, en los nodos de la ficha; sin el motor, ni se compara.
    assert pedidos == [len(m.pasos[-1].puntos)] * 2


def test_el_chicote_del_constrictor_cae_a_la_mesa_sin_mover_el_nudo():
    # Gabriel, 18 dic, del constrictor: lo quiere bien apretado, y el motor deja el chicote derecho en
    # el aire sobre el palo. Al final cae como en la última pausa; el nudo no se mueve.
    from nudos.animar import CHICOTE_A_LA_MESA, CHICOTE_ESTADOS, _chicote_a_la_mesa, cuerpo
    assert CHICOTE_A_LA_MESA == {"constrictor"}
    Y = _vueltas(2.0, cola=8.0)                   # la cola sale derecha a z = 3 (arriba de las vueltas)
    P = Y.copy()
    fin = int(np.argmax(np.arange(len(Y)) * 0.2 > len(Y) * 0.2 - 8.0))
    u = np.linalg.norm(P[fin:] - P[fin], axis=1)
    P[fin:, 2] = np.maximum(P[fin, 2] - u, 0.5)   # en la pausa, la cola cae a la mesa (z = 0,5)
    estados = _chicote_a_la_mesa(Y, P)
    assert len(estados) == CHICOTE_ESTADOS
    largo = np.linalg.norm(np.diff(Y, axis=0), axis=1).sum()
    quietos = np.all(np.isclose(estados[-1], Y), axis=1)
    a = int(np.argmin(quietos))
    assert quietos[:a].all() and a > len(Y) - 8.0 / 0.2 - 5
    for Z in estados:
        assert np.all(np.isclose(Z[:a], Y[:a]))
        assert abs(np.linalg.norm(np.diff(Z, axis=0), axis=1).sum() / largo - 1) < 2e-3
        # Dobla de a poco: en la escena del saco se veía una esquina de 63° en un solo nodo (21 dic).
        t = np.diff(Z[a - 5:], axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        assert np.degrees(np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1))).max() < 25
    assert estados[-1][-1, 2] == pytest.approx(0.5, abs=0.05) and Y[-1, 2] > 2.9
    assert cuerpo(estados[-1]) == pytest.approx(cuerpo(Y))
    assert _chicote_a_la_mesa(np.c_[np.linspace(0, 20, 101), np.zeros(101), np.zeros(101)], P) == []


def test_los_nudos_con_la_cola_en_u():
    from nudos.animar import COLA_EN_U, COLA_U_PAUSAS
    assert COLA_EN_U == {"presilla-de-alondra", "ballestrinque", "constrictor", "vuelta-de-cornamusa",
                         "ballestrinque-doble", "nudo-de-liberacion-rapida", "media-llave-y-dos-cotes",
                         "tensor-ajustable"}
    # En el ballestrinque doble, solo desde la pausa 3 (Gabriel pidió el cambio en los pasos 3 a 5; el 2,
    # aprobado el 9 dic, no cambia). En la media llave, desde la 2, y en la liberación, la 1 y la 2: con la U
    # en la 1 de la media llave y en la 3 de la liberación, el motor no ataba el paso siguiente. En el tensor
    # ajustable, solo la 1 (Gabriel, 21 dic).
    assert COLA_U_PAUSAS == {"ballestrinque-doble": {3, 4, 5}, "media-llave-y-dos-cotes": {2, 3, 4},
                             "nudo-de-liberacion-rapida": {1, 2}, "tensor-ajustable": {1}}


def test_la_cola_del_tensor_ajustable_va_en_u_solo_en_la_pausa_1(monkeypatch):
    # Gabriel, 21 dic: «A» (la cola en U junto a la estaca desde el final del paso 1). Las demás pausas y la
    # cuerda de la ficha de la 1 no se mueven, y la punta espera más cerca de la entrada del paso 2.
    from nudos import animar
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["tensor-ajustable"])["tensor-ajustable"]
    P = animar.poses_atado(m)
    monkeypatch.setattr(animar, "COLA_EN_U", animar.COLA_EN_U - {"tensor-ajustable"})
    H = animar.poses_atado(m)
    assert animar.comprobar_poses(P, animar._solido_libre(m.spec, P[-1].n), m.spec) == []
    for a, b in zip(H, P):
        assert (a.X.shape == b.X.shape and np.allclose(a.X, b.X)) == (a.n != 1), a.n
    a, b = H[0], P[0]
    k = int((a.o + a.largo) / a.h)
    assert np.allclose(a.X[:k], b.X[:k])
    entrada = m.pasos[1].puntos[-1][:2]
    assert np.linalg.norm(b.X[-1, :2] - entrada) < 0.6 * np.linalg.norm(a.X[-1, :2] - entrada)


def test_la_cola_del_ballestrinque_doble_va_en_u_solo_desde_la_pausa_3(monkeypatch):
    # Las pausas 1 y 2 quedan como sin la U, así que el paso 2 aprobado no cambia; la 3 y la 4 van en U
    # junto al nudo (medido sin el motor el 18 dic: la punta recorre 39 d en el paso 4, antes 59, y 30 en
    # el 5, antes 37).
    from nudos import animar
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["ballestrinque-doble"])["ballestrinque-doble"]
    P = animar.poses_atado(m)
    monkeypatch.setattr(animar, "COLA_EN_U", animar.COLA_EN_U - {"ballestrinque-doble"})
    H = animar.poses_atado(m)
    assert animar.comprobar_poses(P, animar._solido_libre(m.spec, P[-1].n), m.spec) == []
    for a, b in zip(H, P):
        igual = a.X.shape == b.X.shape and np.allclose(a.X, b.X)
        assert igual == (a.n not in (3, 4)), a.n
    F = np.asarray(m.pasos[-1].puntos, float)[:, :2]
    lo, hi = F.min(axis=0) - animar.COLA_U_MARGEN, F.max(axis=0) + animar.COLA_U_MARGEN
    for p in P[2:4]:
        c = p.X[int(round((p.o + p.largo) / p.h)):, :2]
        assert np.all(c >= lo - 1e-6) and np.all(c <= hi + 1e-6)


def test_todos_los_nudos_libres_de_una_cuerda_se_aprietan_como_la_ficha_impresa():
    # Gabriel, 16 dic, del tensor («Que quede más ajustado») y de la presilla; 17 dic, de todos: «Sí, en
    # todos». Los amarres ya siguen el cálculo de la ficha; los de dos cuerdas van aparte.
    from pathlib import Path
    from nudos.apretar import AJUSTES
    from nudos.animar import aprieta_como_ficha
    from nudos.spec import cargar
    specs = [cargar(p.stem) for p in sorted(Path("specs").glob("*.yaml"))]
    libres = [s.slug for s in specs if aprieta_como_ficha(s)]
    assert {"tensor-ajustable", "presilla-de-alondra", "ocho", "simple"} <= set(libres)
    assert all(s.plantilla is None and (not s.cuerdas or s.slug in AJUSTES) for s in specs
               if s.slug in libres)
    # Salvo el constrictor, que queda bien apretado con el motor (Gabriel, 18 dic: «me gusta que quede
    # bien apretado, como en la vida real»), y el as de guía, que con la ficha quedaba torcido (Gabriel, 22 dic: «A, el
    # de hoy»).
    otros = {s.slug for s in specs if s.plantilla is None and not s.cuerdas} - set(libres)
    assert otros == {"constrictor", "as-de-guia"}
    assert not any(aprieta_como_ficha(s) for s in specs if s.plantilla is not None)
    assert any(s.plantilla is not None for s in specs) and any(s.cuerdas for s in specs)
    # De los de dos cuerdas, los tres que tienen su fila en `apretar.AJUSTES` (Gabriel, 22 dic: «le falta apretarlos
    # más»): en los demás, el del motor aprieta más que la ficha. El prusik va aparte (tests/test_vueltas_juntas.py).
    assert {s.slug for s in specs if s.cuerdas and aprieta_como_ficha(s)} == {"pescador", "pescador-doble", "vuelta-de-escota"}


def test_con_dos_cuerdas_el_cuerpo_se_mide_por_cuerda():
    # En un nudo de dos cuerdas, `cuerpo` contaba también, entre las dos, el chicote de una y el firme de la otra:
    # en el pescador doble, 154 d en la ficha y 187 con el motor. Por cuerda (`cuerpo_cuerdas`), lo que cada una
    # deja dentro del nudo: 59,1 y 77,3 d.
    from nudos.animar import aprieta_mas_el_motor, cuerpo_cuerdas
    cerrado, abierto = _vueltas(2.0), _vueltas(2.6)
    lejos = np.c_[np.linspace(0, 20, 101), np.full(101, 100.0), np.zeros(101)]
    dos = np.vstack([cerrado, lejos])
    tramos = [(0, len(cerrado) - 1), (len(cerrado), len(dos) - 1)]
    c = cuerpo_cuerdas(dos, tramos)
    assert 3 * 2 * np.pi * 2.0 < c[0] < 3 * 2 * np.pi * 2.0 + 6.0 and c[1] == math.inf
    # La otra cuerda, tocando a la primera en un solo tramo: cuenta para las dos.
    junto = np.c_[np.linspace(-10, 10, 101), np.full(101, -2.0 - 1.0), np.full(101, 0.5)]
    dos = np.vstack([cerrado, junto])
    c = cuerpo_cuerdas(dos, [(0, len(cerrado) - 1), (len(cerrado), len(dos) - 1)])
    assert c[1] < 20.0
    # El más apretado, por la suma de las cuerdas, y una cola más larga no cuenta.
    a, b = np.vstack([cerrado, junto]), np.vstack([abierto, junto])
    tr = [(0, len(cerrado) - 1), (len(cerrado), len(a) - 1)]
    trb = [(0, len(abierto) - 1), (len(abierto), len(b) - 1)]
    assert sum(cuerpo_cuerdas(a, tr)) < sum(cuerpo_cuerdas(b, trb))
    largo = np.vstack([_vueltas(2.0, cola=30.0), junto])
    trl = [(0, len(largo) - len(junto) - 1), (len(largo) - len(junto), len(largo) - 1)]
    assert sum(cuerpo_cuerdas(largo, trl)) == pytest.approx(sum(cuerpo_cuerdas(a, tr)), abs=0.5)
    assert not aprieta_mas_el_motor(a, a, tr)


def test_el_chicote_cae_sin_que_el_nudo_pare_en_seco():
    # El constrictor (21 dic): el nudo que se cierra y el chicote que cae compartían un arranque y un frenado, y el
    # nudo entero paraba en seco a la mitad, a la velocidad más alta. Aquí, un tramo recto que se corre 2 d y
    # cuyo final cae después.
    from nudos.animar import APRETAR, CHICOTE_ANTES, CHICOTE_CAE, _con_chicote, _repartir_apretado
    A = np.c_[np.linspace(0, 20, 101), np.zeros(101), np.full(101, 5.0)]
    Y = A + [2.0, 0.0, 0.0]
    caida = []
    for w in np.linspace(0, 1, 9)[1:]:
        Z = Y.copy()
        Z[80:, 2] -= w * 0.15 * np.arange(21)
        caida.append(Z)
    nudo = _repartir_apretado([A, Y])
    X = _con_chicote(nudo, caida)
    assert np.allclose(X[0], A) and np.allclose(X[-1], caida[-1])
    assert abs((len(X) - 1) / 60 - (APRETAR + CHICOTE_CAE - CHICOTE_ANTES)) < 0.02
    v = np.array([np.linalg.norm(b - a, axis=1) for a, b in zip(X[:-1], X[1:])])
    assert np.abs(np.diff(v[:, 40])).max() < 0.003          # el nudo frena de a poco
    assert np.allclose([x[:80] for x in X[:91]], [x[:80] for x in nudo])      # como sin chicote
    assert v.max(axis=1)[:-1].min() > 0 and v.max(axis=1)[60:-10].min() > 0.005   # sin pausa entre los dos
    assert _con_chicote(nudo, []) is nudo


def test_la_cuerda_que_sale_al_apretar_no_se_mete_en_la_mesa(monkeypatch):
    # El tensor ajustable (21 dic): el firme de la ficha baja 2° hacia su punta, y la cuerda que sale del nudo, que
    # lo sigue derecho, quedaba en 20 d a 0,3 d bajo la mesa. La mesa paraba la mano y el apretado se trababa.
    from nudos import animar, apretar
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["tensor-ajustable"])["tensor-ajustable"]
    ronda = apretar._ronda

    def baja(X, *a, **k):
        r = ronda(X, *a, **k)
        X[:5, 2] = 0.5 + 0.01 * np.arange(5)      # 0,01 d en cada tramo de 0,2 d: 3°
        return r
    monkeypatch.setattr(apretar, "_ronda", baja)
    rondas = animar._rondas_como_ficha(m.spec, m.pasos[-1])
    assert min(float(Y[:, 2].min()) for Y in rondas) > 0.49


@pytest.mark.parametrize("slug", ["pescador-doble", "pescador"])
def test_el_pescador_se_aprieta_como_la_ficha_cuerda_por_cuerda(slug):
    # Gabriel, 19 dic, del pescador doble («Sí, los tres»: «que termine bien apretado»; regla del 18 dic: nunca más
    # flojo que la ficha) y, por la misma regla, del pescador. Las rondas del apretado de la ficha, con la cuerda que
    # sale del nudo por el firme de cada cuerda: cada una mide lo que en la ficha y queda con sus nodos, y al final
    # deja dentro del nudo lo que la ficha impresa (por cuerda, 59,1 d y 26,3; con el motor quedaban 77,3 y 55,3).
    from nudos import animar
    from nudos.construir import construir
    from nudos.spec import cargar
    m = construir(cargar(slug))
    final = m.pasos[-1]
    tramos = list(final.reparto.tramos)
    rondas = animar._rondas_como_ficha(m.spec, final)
    for Y in rondas:
        assert len(Y) == len(final.puntos)
        for a, b in tramos:
            assert abs(np.linalg.norm(np.diff(Y[a:b + 1], axis=0), axis=1).sum() / ((b - a) * final.h) - 1) < 2e-3
    dentro = animar.cuerpo_cuerdas(rondas[-1], tramos)
    ficha = animar.cuerpo_cuerdas(m.apretado.puntos, list(m.apretado.reparto.tramos))
    assert all(abs(x - y) < 1.0 for x, y in zip(dentro, ficha))
    assert all(x < y - 10.0 for x, y in zip(dentro, animar.cuerpo_cuerdas(final.puntos, tramos)))


def test_apartar_quita_lo_que_dos_cuerdas_bajan_de_dmin():
    # En línea recta entre dos rondas del apretado, dos tramos apretados uno contra otro bajaban 0,005 d de dmin
    # (pescador doble, cuadros 9 y 10). `_apartar` los separa lo justo y no mueve los firmes.
    from nudos.animar import _apartar
    from nudos.fisica.atar import comprobar
    h = 0.2
    a = np.c_[np.linspace(0, 20, 101), np.zeros(101), np.full(101, 0.5)]
    x = np.linspace(0, 20, 101)
    b = np.c_[x, 1.2 - 0.26 * np.exp(-((x - 10.0) / 2.0) ** 2), np.full(101, 0.5)]   # a 0,94 en el medio
    X = [np.vstack([a, b])]
    cortes, grosores = [0, 101, 202], [1.0, 1.0]
    assert comprobar(X, None, cortes=cortes, grosores=grosores)
    Y = _apartar(X, h, cortes, grosores)
    assert not comprobar(Y, None, cortes=cortes, grosores=grosores)
    assert np.max(np.linalg.norm(Y[0] - X[0], axis=1)) < 0.05
    assert np.allclose(Y[0][[0, 101]], X[0][[0, 101]])


def test_solo_el_ballestrinque_4_y_el_constrictor_3_y_4_van_por_el_aire_pegado():
    # Gabriel, 16 dic, del ballestrinque: «Pido el mismo cambio» que en la presilla (el movimiento
    # alrededor del poste). En el paso 4, la punta, detrás del palo, subía a 6 d para bajar por detrás
    # de él a la entrada, sin pasar por encima de nada. Del constrictor, el mismo cambio: los pasos 3 y 4
    # (el 2 ya va a lo mínimo; el 5, aprobado el 10 dic, no cambia).
    from nudos.animar import AIRE_PEGADO
    assert AIRE_PEGADO == {("ballestrinque", 4), ("constrictor", 3), ("constrictor", 4),
                           ("vuelta-de-cornamusa", 4), ("vuelta-de-cornamusa", 5), ("vuelta-de-cornamusa", 6),
                           ("nudo-de-liberacion-rapida", 3), ("nudo-de-liberacion-rapida", 4),
                           ("media-llave-y-dos-cotes", 3), ("media-llave-y-dos-cotes", 5)}


def test_el_aire_pegado_no_sube_mas_de_lo_que_pide_lo_que_hay_debajo():
    # Sin nada encima del camino, el arco va a lo mínimo (la punta más 1 d, la entrada más 0,5); con la
    # cuerda quieta en el camino, sube hasta pasar a AIRE_HOLGURA de ella.
    from nudos import animar
    p0, p1 = np.array([0.0, 0.0, 0.6]), np.array([10.0, 0.0, 1.6])
    t = np.array([1.0, 0.0, 0.0])
    assert animar._alto_pegado(p0, t, p1, t, 6.0, np.zeros((0, 3)), None) == pytest.approx(2.1)
    quieta = np.array([[x, 0.0, 2.5] for x in np.arange(3.0, 5.0, 0.2)])
    a = animar._alto_pegado(p0, t, p1, t, 6.0, quieta, None)
    assert 2.1 < a < 6.0
    Q, l = animar._por_largo(animar._aire(p0, t, p1, t, a), 0.1)
    lejos = l < l[-1] - animar.AIRE_ENTRADA
    assert np.min(np.linalg.norm(Q[lejos][:, None] - quieta[None], axis=2)) >= animar.AIRE_HOLGURA


def test_el_aire_pegado_no_cuenta_el_anfitrion_donde_sale_la_punta():
    # En el constrictor 3 la punta sale de junto al palo y el arco lo roza al subir, a cualquier altura:
    # eso no lo sube. Lo que entra en el anfitrión más adelante, sí.
    from nudos import animar

    class Bola:
        def __init__(self, c, r):
            self.c, self.r = np.asarray(c, float), r

        def penetracion(self, X):
            X = np.atleast_2d(X)
            return float(max(0.0, self.r - np.min(np.linalg.norm(X - self.c, axis=1))))

    p0, p1 = np.array([0.0, 0.0, 0.6]), np.array([10.0, 0.0, 1.6])
    t = np.array([1.0, 0.0, 0.0])
    sin = np.zeros((0, 3))
    assert animar._alto_pegado(p0, t, p1, t, 6.0, sin, Bola([0.5, 0.0, 0.0], 1.0)) == pytest.approx(2.1)
    assert animar._alto_pegado(p0, t, p1, t, 6.0, sin, Bola([5.0, 0.0, 1.5], 1.5)) > 2.1


def test_la_cola_de_la_presilla_va_en_u_junto_al_nudo():
    # Gabriel, 16 dic: «el movimiento cuando pasa por el poste se ve poco natural y cuando pasa por debajo
    # del firme también». La cola acostada derecha salía hasta 43 d del poste (detrás de él en la pausa
    # 1, por la regla del 9 dic) y la mano la traía de vuelta: la punta recorría 95 d en el paso 2. En
    # U, la cola de las pausas 1 a 3 queda del lado de quien ata (salvo la vuelta junto a la punta),
    # dentro de lo que ocupa el nudo terminado más COLA_U_MARGEN, y su punta, cerca de donde empieza el
    # paso siguiente. La 4, corta, sigue derecha detrás del poste, donde empieza el paso 5.
    from nudos import animar
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["presilla-de-alondra"])["presilla-de-alondra"]
    P = animar.poses_atado(m)
    assert animar.comprobar_poses(P, animar._solido_libre(m.spec, 5), m.spec) == []
    F = np.asarray(m.pasos[-1].puntos, float)[:, :2]
    lo, hi = F.min(axis=0) - animar.COLA_U_MARGEN, F.max(axis=0) + animar.COLA_U_MARGEN
    for k in range(3):
        p, B = P[k], P[k + 1]
        cola = p.X[int(round((p.o + p.largo) / p.h)) + 1:]
        assert len(cola) * p.h > animar.COLA_U_MIN
        assert np.all((cola[:, :2] >= lo) & (cola[:, :2] <= hi))
        assert np.mean(cola[:, 1] < -1.5) > 0.8          # del lado de quien ata, delante del poste
        assert np.linalg.norm(p.X[-1, :2] - B.ficha[B.r1 - 1, :2]) < 7.0
    assert P[3].X[-1, 1] > 1.5                            # la 4, detrás del poste


def test_el_asentado_firme_no_afloja_donde_la_pose_dobla_cerrado():
    # El reintento de `animar_largo` cuando la cuerda no llega a la pose (el tensor 4 con el remate por
    # debajo, 16 dic): el resorte entero y la curva de la pose, también donde dobla cerrado desde arriba.
    from nudos import animar
    t = np.linspace(0, 2 * np.pi, 80)
    X = np.column_stack([0.6 * np.cos(t), 0.6 * np.sin(t), np.linspace(0, 4, 80)])
    B = animar.PoseVideo.__new__(animar.PoseVideo)
    B.X, B.h = X, float(np.linalg.norm(X[1] - X[0]))
    normal = animar._asentado(B, B)
    firme = animar._asentado(B, B, firme=True)
    assert len(normal) == len(firme)
    assert np.min(normal[-1].k) < 0.5 * animar.RESORTE_FIN
    assert np.allclose(firme[-1].k, animar.RESORTE_FIN)
    assert np.allclose(firme[-1].curvatura, animar._curvatura_segura(X))


def test_lejos_de_la_pose_no_se_repite_con_el_asentado_firme(monkeypatch):
    # La media llave 2 con la cola en U quedaba a 5,9 d: el asentado firme no lo arregla (16 dic).
    desdes = []
    _asentar_con_motor_falso(monkeypatch, lambda n: 2.0, desdes)
    assert len(desdes) == 4


def _guia_del_paso(monkeypatch, slug, n):
    """La guía con que `_animar_largo_paso` ataría el paso n, sin el motor, y las poses de A y B."""
    from nudos import animar
    from nudos.fisica import atar
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos([slug])[slug]
    PV = {p.n: p for p in animar.poses_video(m)}

    class Corte(BaseException):
        pass
    cap = {}

    def corta(x0, g, *a, **k):
        cap["x0"], cap["g"] = x0, g
        raise Corte()
    monkeypatch.setattr(atar, "seguir", corta)
    with pytest.raises(Corte):
        animar._animar_largo_paso(m.spec, PV[n - 1], PV[n])
    return cap["x0"], cap["g"], PV[n - 1], PV[n]


def test_la_margarita_se_dobla_en_tres_sin_que_le_sobre_cuerda(monkeypatch):
    # Gabriel, 15 dic: el paso 2 se arrugaba en ondas y en un acordeón de rollitos; «tiene que doblarse
    # como con la mano». Llevando cada nodo en línea recta, la guía medía a mitad de camino 0,846 de la
    # cuerda. Doblándola (`_tramo_largo_doblar`), mide lo que la cuerda en cada cuadro, va por la mesa y
    # sin saltos, y empieza y termina en las poses.
    from nudos.animar import DOBLAR_VEL
    x0, guia, A, B = _guia_del_paso(monkeypatch, "margarita", 2)
    N, h = len(B.X), B.h
    largos = np.array([np.linalg.norm(np.diff(g.G, axis=0), axis=1).sum() for g in guia]) / ((N - 1) * h)
    assert largos.min() > 0.995 and largos.max() < 1.005
    v = max(np.linalg.norm(guia[i].G - guia[i - 1].G, axis=1).max() for i in range(1, len(guia))) * FPS
    assert v < 2 * DOBLAR_VEL
    alto = max(A.X[:, 2].max(), B.X[:, 2].max())
    assert max(g.G[:, 2].max() for g in guia) < alto + 0.01        # por la mesa
    assert np.array_equal(x0, A.X) and np.array_equal(guia[0].G, A.X) and np.array_equal(guia[-1].G, B.X)


def test_el_paso_3_de_la_margarita_hace_la_vuelta_en_su_lugar(monkeypatch):
    # Gabriel, 15 dic: «al pasar el seno entra muy violento». El final de la margarita es otro firme, y
    # no un chicote: la mano no lleva ese extremo por el aire sobre el seno (subía a 9 d) para
    # enhebrarlo. La vuelta se hace en su lugar, como la del paso 5, con la cuerda que corre desde el
    # final (`FIRME_AL_FINAL`). El aro del firme se forma en espiral (`ARO_ESPIRAL`) y sube unas 4 veces el grosor
    # de la cuerda (4,3 d en la guía): Gabriel lo aprobó sabiéndolo (22 dic, «Apruebo»). En línea recta subía a
    # 2,7 d, pero se arrugaba.
    x0, guia, A, B = _guia_del_paso(monkeypatch, "margarita", 3)
    assert max(g.G[:, 2].max() for g in guia) < 4.5
    fin = np.array([g.G[-1] for g in guia])
    assert np.abs(fin[:, 2] - fin[0, 2]).max() < 1e-6          # el extremo no se levanta
    avance = np.linalg.norm(np.diff(fin[:, :2], axis=0), axis=1).sum()
    assert avance < np.linalg.norm(fin[-1, :2] - fin[0, :2]) + 0.5   # y corre derecho, sin ir y volver
    assert np.array_equal(x0, A.X) and np.array_equal(guia[-1].G, B.X)


def test_la_guia_de_la_cuerda_al_reves_es_la_misma_guia():
    # `_guia_al_reves`: cada cuadro, con los nodos dados vuelta, es el que daría `_cuadro_largo` con la
    # cuerda recorrida al revés (la curvatura de la memoria cambia de signo).
    from nudos.animar import Tramo, _cuadro_largo, _guia_al_reves
    t = np.linspace(0, 3 * np.pi, 120)
    G = np.c_[t * 2.0, np.sin(t) * 1.2, 0.5 + 0.3 * np.cos(2 * t)]
    h = float(np.linalg.norm(np.diff(G, axis=0), axis=1).mean())
    k = np.linspace(10.0, 30.0, len(G))
    largos = np.linspace(0.9, 1.1, len(G) - 1) * h
    g = _cuadro_largo(G, h, k, [0, 5, 119], suelto=True, largos=largos)
    r = _guia_al_reves(Tramo(2, "firme", G, G, [g], {})).guia[0]
    q = _cuadro_largo(G[::-1].copy(), h, k[::-1].copy(), [0, 114, 119], suelto=True, largos=largos[::-1].copy())
    for campo in ("G", "k", "manos", "largos", "curvatura", "viscosidad", "suelto"):
        assert np.allclose(getattr(r, campo), getattr(q, campo)), campo


def test_doblar_y_el_final_como_firme_son_de_la_margarita_y_la_mariposa_6():
    # Gabriel vio y pidió estos dos cambios en la margarita (15 dic). La mariposa alpina y el arnés de
    # hombre también llevan el extremo de un firme como chicote: el paso 6 de la mariposa va con el final
    # como firme desde el 21 dic (no-atan), porque así ata, y Gabriel lo mira con su previa. El arnés ata
    # sin esto.
    from nudos.animar import DOBLAR, FIRME_AL_FINAL
    assert DOBLAR == {("margarita", 2)}
    assert FIRME_AL_FINAL == {("margarita", 3), ("mariposa-alpina", 6)}


def test_en_el_fugitivo_2_la_cuerda_suelta_se_guia_desde_el_enhebrar():
    # Gabriel, 19 dic, del fugitivo: «el movimiento se ve poco natural», y «Sí, el B». Al subir la punta
    # sobre el palo para enhebrar, el motor lanzaba la cuerda suelta a 16,7 d. Con `recoge_antes`, el
    # lazo se guía desde el enhebrar (`recoger`), bajo lo alto del palo y por fuera de él.
    import dataclasses
    from nudos import animar
    from nudos.prueba_blender import construir_pilotos
    assert animar.RECOGER_ENHEBRAR == {("fugitivo", 2), ("nudo-de-liberacion-rapida", 4)}
    m = construir_pilotos(["fugitivo"])["fugitivo"]
    PV = {p.n: p for p in animar.poses_video(m)}
    A, B, poste = PV[1], dataclasses.replace(PV[2], recoge_antes=True), animar._solido_libre(m.spec, 2)
    sin = animar._tramo_largo_enhebrar(A, B, poste)
    i0, i1 = sin.fases["enhebrar"][0], sin.fases["tirar"][1]
    con = animar._tramo_largo_enhebrar(A, B, poste, recoger=(i0, A.X.copy()))
    entra = i0 + int(animar.RECOGER_ENTRA * FPS)
    for f in range(entra, i1):
        suelto = np.asarray(sin.guia[f].k) <= 0.0
        if not suelto.any():
            continue
        assert (np.asarray(con.guia[f].k)[suelto] > 0.0).all()
        G = np.asarray(con.guia[f].G)
        assert G[suelto, 2].max() <= poste.zc + poste.radio
        assert poste.penetracion(G[suelto]) <= 0.1


def test_en_la_cornamusa_4_el_lazo_se_cierra_guiado_sin_cruzarse(monkeypatch):
    # Gabriel, 24 dic, de la cornamusa 4: «Sí, cámbialo», por el que no se enrosca. Al tirar, el motor levantaba el lazo
    # suelto a 7,2 d y en el aire se cruzaba consigo mismo. Guiado, se achica cerca de la mesa, por fuera de la
    # cornamusa, sin cruzarse, y termina en la pose del paso, la de antes.
    import json
    from nudos import animar, video
    from nudos.animar import _animar_largo_paso
    from nudos.construir import construir
    from nudos.cruces import encontrar_cruces
    from nudos.spec import cargar
    slug = "vuelta-de-cornamusa"
    d = video.carpeta_cuadros(slug)
    if not (d / "atado.npz").exists():
        pytest.skip(f"no hay atado guardado de {slug} en {d}")
    assert animar.RECOGER_SIN_PALO == {(slug, 4)}
    monkeypatch.setenv("NUDOS_MOTOR", "1")       # las poses con que se ató lo guardado
    m = construir(cargar(slug))
    PV = {p.n: p for p in animar.poses_atado(m)}
    pide = {}
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(animar, "animar_largo", lambda A, B, solido=None, *a, **k: pide.setdefault(B.n, (A, B, solido)))
        for n in range(2, 7):
            _animar_largo_paso(m.spec, PV[n - 1], PV[n])
    assert {n for n, (_, B, _) in pide.items() if B.recoge_sin_palo} == {4}
    A, B, cornamusa = pide[4]
    sin = animar._tramo_largo_enhebrar(A, B, cornamusa, suave=True)
    i0, i1 = sin.fases["tirar"]
    # El lazo, donde lo deja el motor al empezar a tirar: hasta ahí, la pieza de antes y la de ahora son la misma.
    tramos = json.loads((d / "atado.json").read_text(encoding="utf-8"))["tramos"]
    with np.load(d / "atado.npz") as z:
        X = z[f"t{next(k for k, t in enumerate(tramos) if t['n'] == 4)}c{i0}"].astype(float)
    con = animar._tramo_largo_enhebrar(A, B, cornamusa, suave=True, recoger=(i0, X))
    assert con.fases == sin.fases and np.allclose(con.guia[-1].G, sin.guia[-1].G)
    alto = 0.0
    for f in range(i0, i1, 6):
        suelto = np.flatnonzero(np.asarray(sin.guia[f].k) <= 0.0)      # lo que sin guiar llevaba solo el motor
        if len(suelto) < 3:
            continue
        G = np.asarray(con.guia[f].G)[suelto[0]:suelto[-1] + 1]
        assert not encontrar_cruces(G, B.h), f
        assert cornamusa.penetracion(G) <= 0.3, f
        alto = max(alto, float(G[:, 2].max()))
    assert 0.5 < alto < 3.0


def test_en_la_liberacion_4_el_lazo_se_toma_cuando_ya_subio_desde_el_valle():
    # Gabriel, 19 dic, de la liberación rápida 4: «Sí, con el B». El lazo empieza a subir antes de enhebrar;
    # tomado desde lo más bajo, pasaba por debajo de la cuerda del cruce 3. Se toma cuando ya subió
    # RECOGER_SUBIDO desde el valle de justo antes del pico, no desde lo más bajo del aire.
    from nudos import animar
    assert animar.RECOGER_AIRE == {("nudo-de-liberacion-rapida", 4)} <= animar.RECOGER_ENHEBRAR
    z = [0.6, 1.1, 3.7, 3.4, 2.9, 2.6, 2.5, 2.44, 2.47, 2.9, 4.0, 5.4, 6.8, 7.6]
    assert animar._desde_el_valle(z, 1.5) == 10
    assert animar._desde_el_valle([1.0, 2.0, 3.0], 5.0) == 2


def _camino_u(h=0.2):
    """Un camino como el de un paso con la cola en U: 10 d de ficha en línea recta, 20 d de cola derecha, una
    vuelta de 180° con radio 3 y 18 d de vuelta, nodo a nodo cada h, sobre la mesa."""
    from nudos import animar
    Q, _ = animar._camino_tramos(np.zeros(2), np.array([1.0, 0.0]),
                                 [("recto", 30.0), ("giro", math.pi, 3.0), ("recto", 18.0)], paso=0.05)
    P = np.column_stack([Q, np.full(len(Q), 0.5)])
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u = np.arange(0.0, s[-1] + 1e-9, h)
    return np.column_stack([np.interp(u, s, P[:, i]) for i in range(3)]), h


def test_en_la_liberacion_2_la_vuelta_de_la_u_se_forma_detras_de_la_punta():
    # Gabriel, 21 dic: «Liberación y fugitivo». Al tirar en la liberación 2, la punta recorría la U de la cola y se
    # doblaba en un gancho al pasar por la vuelta. Ahora la cola sale derecha, su final se dobla en una U chica y la
    # U se alarga con la punta casi quieta: la punta no pasa por la vuelta, y al final queda el camino de siempre.
    from nudos import animar
    assert animar.COLA_U_DOBLA == {("nudo-de-liberacion-rapida", 2)}
    V, h = _camino_u()
    vu = animar._vuelta_u(V, h, 10.0)
    assert vu is not None
    u0, R, giro = vu[:3]
    assert u0 == pytest.approx(30.0, abs=2 * h) and R == pytest.approx(3.0, abs=0.3)
    assert abs(giro) == pytest.approx(math.pi, abs=math.radians(6))
    vu = vu + (10.0,)
    u_fin = (len(V) - 1) * h
    assert np.allclose(animar._doblado(V, h, vu, u_fin), V)
    la, lb = animar._doblado_limites(vu)
    # Antes de doblar, la cola es el camino de siempre (derecha).
    assert np.allclose(animar._doblado(V, h, vu, 10.0 + la - 0.5), V)

    def giro_punta(G, ut, largo=4.0):
        k = int(round(ut / h))
        P = G[k - int(round(largo / h)):k + 1, :2]
        t = np.diff(P, axis=0)
        a = np.unwrap(np.arctan2(t[:, 1], t[:, 0]))
        return abs(math.degrees(a[-1] - a[0]))
    # Hoy, al pasar por la vuelta, los últimos 4 d de la cola se doblan casi 80°; con el doblado, la punta va derecha.
    assert giro_punta(V, u0 + 4.0) > 60
    for ut in np.arange(10.0 + la, u_fin, 1.0):
        assert giro_punta(animar._doblado(V, h, vu, float(ut)), float(ut)) < 5, ut
    # Mientras la U se alarga, la punta casi no se mueve.
    puntas = [animar._doblado(V, h, vu, float(ut))[int(round(ut / h)), :2] for ut in np.arange(10.0 + lb, u_fin, 1.0)]
    assert max(float(np.linalg.norm(p - puntas[-1])) for p in puntas) < 3.0
    # Sin vuelta en U (una cola derecha), nada.
    assert animar._vuelta_u(V[:int(round(25.0 / h))], h, 10.0) is None


def test_el_fugitivo_4_enhebra_sin_frenar_en_cada_cruce_y_la_liberacion_4_no():
    # Gabriel, 21 dic: «Liberación y fugitivo». En el fugitivo 4 enhebrar duraba 12,5 s, la mitad del camino a
    # VEL_CRUCE. En la liberación 4 así la cuerda suelta se amontonaba en un rollo: «Sí, vuelve», al del 19 dic.
    from nudos import animar
    assert animar.ENHEBRA_SEGUIDO == {("fugitivo", 4)}


def test_el_aro_de_la_margarita_se_forma_sin_encogerse():
    """El aro del firme (`ARO_ESPIRAL`): en línea recta, ese pedazo medía 0,65 de la cuerda a mitad de camino y
    el resto se arrugaba en ondas (la margarita 3 y 5, 21 dic). En la espiral mide siempre lo mismo, no dobla más
    que en las poses, no baja de la mesa y sale de una pose y llega a la otra."""
    from nudos import animar as an
    h, n = 0.2, 300
    g = np.zeros(n)                                   # el giro acumulado del aro: una vuelta entera de 11 d
    g[100:155] = np.linspace(0, 2 * np.pi, 55)
    g[155:] = 2 * np.pi
    S = np.column_stack([np.arange(n + 1) * h, np.zeros(n + 1), np.full(n + 1, 0.5)])
    d = np.column_stack([np.cos(g), np.sin(g), np.zeros(n)]) * h
    B = np.vstack([np.zeros(3), np.cumsum(d, axis=0)]) + [0, 0, 0.5]
    B += [S[-1, 0] - B[-1, 0], S[-1, 1] - B[-1, 1], 0]
    s = np.arange(n + 1)
    B[:, 2] += np.interp(s, [125, 150, 180], [0, 1.1, 0])      # al cerrarse, pasa por encima de sí misma
    curva = an._guia_aro(S, B, h)

    def dobla(X):
        t = np.diff(X, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        return np.degrees(np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1))).max()
    assert np.abs(curva(0.0) - S).max() < 1e-6 and np.abs(curva(1.0) - B).max() < 1e-6
    recta = S + 0.5 * (B - S)
    assert np.linalg.norm(np.diff(recta[100:156], axis=0), axis=1).sum() < 0.7 * 55 * h     # así era antes
    LA, LB = (np.linalg.norm(np.diff(X, axis=0), axis=1) for X in (S, B))
    for u in np.linspace(0, 1, 41):
        X = curva(u)
        assert np.allclose(np.linalg.norm(np.diff(X, axis=0), axis=1), LA + u * (LB - LA), atol=1e-6)
        assert dobla(X) < max(dobla(S), dobla(B)) + 1.5
        assert X[:, 2].min() > 0.45
        firme = [np.linalg.norm(Y[0] - Y[-1]) for Y in (S, X, B)]
        assert abs(firme[1] - (firme[0] + u * (firme[2] - firme[0]))) < 0.35   # entra parejo, sin tirón
    assert an._guia_aro(S, S + [0, 0, 0], h) is None            # sin aro, la guía de siempre


def test_el_aro_en_espiral_va_solo_en_la_margarita():
    from nudos import animar as an
    assert an.ARO_ESPIRAL == {("margarita", 3), ("margarita", 5)}


def test_en_el_fugitivo_2_la_punta_vuelve_en_una_curva_abierta_y_sin_aro(fugitivo_atado):
    # La gestora, 24 dic: «que la punta vaya en una curva abierta hasta el palo, sin aro ni gancho». La punta viene de 88 d
    # y la cuerda que arrastraba empujaba a la que descansa en la mesa, que se arrugaba detrás de ella. Ahora la que descansa se
    # queda donde estaba hasta que le llega la vuelta. La entrada al nudo y la pose del final son las de antes.
    from nudos import animar
    from nudos.animar import _animar_largo_paso
    from nudos.fisica.atar import SALTO
    m = fugitivo_atado
    PV = {p.n: p for p in animar.poses_video(m)}
    assert animar.AIRE_ABIERTO == {("fugitivo", 2): -5.0}
    pide = {}
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(animar, "animar_largo", lambda A, B, solido=None, *a, **k: pide.setdefault(B.n, (A, B, solido)))
        for n in range(2, len(PV) + 1):
            _animar_largo_paso(m.spec, PV[n - 1], PV[n])
    assert {n: B.abierto for n, (_, B, _) in pide.items() if B.abierto} == {2: -5.0}
    A, B, palo = pide[2]
    con = animar._tramo_largo_enhebrar(A, B, palo)
    sin = animar._tramo_largo_enhebrar(A, dataclasses.replace(B, abierto=0.0), palo)
    ent = con.fases["enhebrar"][0]
    assert con.fases["aire"] == (0, ent)
    llega = con.guia[ent].G[-1] - sin.guia[sin.fases["enhebrar"][0]].G[-1]
    assert np.linalg.norm(llega) < SALTO                        # el mismo punto, salvo lo que anda la mano en un cuadro
    assert np.allclose(con.guia[-1].G, sin.guia[-1].G)
    # Sale, desde arriba, en un arco de 5 d hacia su derecha, hasta mirar al palo.
    p0, t0, K = np.array([-15.7, 87.9, 0.55]), np.array([-0.26, 0.97, 0.0]), np.array([9.0, 16.0, 3.55])
    S = animar._sale_abierta(p0, t0, K, -5.0)
    paso = np.diff(S[:, :2], axis=0)
    giro = np.diff(np.unwrap(np.arctan2(paso[:, 1], paso[:, 0])))
    assert np.allclose(S[0], p0) and S[-1, 2] == pytest.approx(K[2])
    assert np.allclose(np.linalg.norm(paso[1:], axis=1) / -giro, 5.0, atol=0.01)
    assert np.dot(paso[-1], K[:2] - S[-1, :2]) / np.linalg.norm(paso[-1]) / np.linalg.norm(K[:2] - S[-1, :2]) > 0.999
    # La cuerda sujeta es la que descansa, en su lugar; de ahí a la mano alcanza la que hay, y se va soltando.
    nudo, antes = int(round(B.en_video((B.r1 - 1) * B.h_ficha) / B.h)) + 1, len(A.X)
    for f in range(0, ent, 6):
        g = con.guia[f]
        k = np.asarray(g.k)
        fin = int(np.flatnonzero(k[:-int(4 / B.h)] > 0)[-1])
        assert np.allclose(g.G[nudo:fin], A.X[nudo:fin]), f
        assert (len(A.X) - 1 - fin) * B.h > np.linalg.norm(g.G[-1] - A.X[fin]) - 0.3, f
        assert fin <= antes + 1, f
        antes = fin
    assert antes * B.h < 0.75 * (len(A.X) - 1) * B.h
