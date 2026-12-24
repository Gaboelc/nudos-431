"""Los nudos que no ataban (no-atan, 21 dic): la guía «firme» con la cuerda que corre por su camino.

En la mariposa 5, la silla 4, el arnés 4 y el as de guía español 7, la cuerda que gana el paso entra por
el firme y corre por el nudo hasta lo nuevo, y lo de después queda quieto. Cada nodo en línea recta
arrastraba un cruce hasta el lugar de otro y `_seguir_cruces` daba un cruce al revés en los dos pasos,
aunque las etiquetas de la especificación están en el mismo lugar y con el mismo encima en A y en B.
"""
import dataclasses

import numpy as np
import pytest

from nudos import animar as an
from nudos.animar import (DESLIZA_TOL, PoseVideo, _corrimiento, _en_v, _tramo_atado,
                          _tramo_largo_firme, poses_video)
from nudos.cruces import encontrar_cruces
from nudos.libre import TrazadoError

H = 0.2


def _camino(puntos, n):
    """n nodos a H por la poligonal `puntos`, en la mesa (z = 0,5)."""
    P = np.asarray(puntos, float)
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    s = np.arange(n) * H
    X = np.column_stack([np.interp(s, l, P[:, i]) for i in range(2)])
    return np.column_stack([X, np.full(n, 0.5)])


def _pose(n, X, o):
    return PoseVideo(n=n, X=X, h=H, o=o, largo=(len(X) - 1) * H - o, cola=0.0, ficha=X, h_ficha=H,
                     resaltado=None, esperada=None, modo="firme")


@pytest.fixture(scope="module")
def seno_que_sale():
    """Una cuerda recta de 60 d (301 nodos) y, en B, la misma con un seno de 10,05 d que sube 5 d en
    x = 0 a 0,5 (su cuerda es 1 d): la cuerda antes del seno corre D = 9,05 d por su camino y la de
    después queda quieta. En B, el seno va de σ 30,95 a 41."""
    N = 301
    A = _camino([[-40, 0], [40, 0]], N)
    B = _camino([[-30.95, 0], [0, 0], [0.5, 5], [1, 0], [40, 0]], N)
    return _pose(2, A, 20.0), _pose(3, B, 20.0 - 9.05)


def test_el_corrimiento_es_lo_que_entra_por_el_firme_antes_del_seno_y_nada_despues(seno_que_sale):
    A, B = seno_que_sale
    d = _corrimiento(A, B)
    assert d is not None
    s = np.arange(len(B.X)) * H
    D = A.o - B.o
    # Antes del seno, B es A corrida D por su camino; después, A quieta.
    antes, despues = s < 30.0, s > 42.0
    assert np.allclose(d[antes], D)
    assert np.allclose(d[despues], 0.0)
    ok = antes & (s + D <= s[-1])
    assert np.max(np.linalg.norm(B.X[ok] - _en_v(A.X, H, s[ok] + D), axis=1)) <= DESLIZA_TOL
    assert np.max(np.linalg.norm(B.X[despues] - A.X[despues], axis=1)) <= DESLIZA_TOL


def test_sin_cuerda_que_entre_no_hay_corrimiento(seno_que_sale):
    A, B = seno_que_sale
    assert _corrimiento(A, dataclasses.replace(B, o=A.o)) is None
    assert _corrimiento(B, A) is None        # la cuerda que sale por el firme no es esto


def test_con_la_cuerda_que_corre_lo_de_antes_no_se_sale_de_su_camino(seno_que_sale):
    A, B = seno_que_sale
    d = _corrimiento(A, B)
    tr = _tramo_largo_firme(A, B, deslizar=d)
    s = np.arange(len(B.X)) * H
    antes = s < 30.0
    for c in tr.guia[1:-1]:
        # En la recta antes del seno, la cuerda va por la recta (y = 0), aunque cada nodo avance.
        assert np.max(np.abs(c.G[antes, 1])) < 1e-6


NUDOS = [("mariposa-alpina", 5), ("silla-de-bombero", 4), ("arnes-de-hombre", 4), ("as-de-guia-espanol", 7)]


@pytest.fixture(scope="module")
def modelos():
    from nudos.prueba_blender import construir_pilotos
    return construir_pilotos([s for s, _ in NUDOS])


@pytest.mark.parametrize("slug,n", NUDOS)
def test_los_cuatro_del_cruce_al_reves_se_guian_corriendo_la_cuerda(modelos, slug, n):
    m = modelos[slug]
    PV = {p.n: p for p in poses_video(m)}
    A, B = PV[n - 1], PV[n]
    # En línea recta, el cruce al revés en los dos pasos; con la cuerda que corre, no.
    with pytest.raises(TrazadoError):
        _tramo_largo_firme(A, B)
    assert _corrimiento(A, B) is not None
    tr, _ = _tramo_atado(A, B, an._solido_libre(m.spec, n), False)
    assert tr.modo == "firme"
    # Las alturas de la guía no se apilan (en la mariposa 5, un roce las subía a 31 d).
    if slug != "silla-de-bombero":
        assert max(float(c.G[:, 2].max()) for c in tr.guia) < 8.0
    # La guía termina en B, con sus cruces.
    assert len(encontrar_cruces(tr.guia[-1].G, B.h)) == len(encontrar_cruces(B.X, B.h))


def test_la_cuerda_que_corre_tambien_va_en_los_pasos_de_firme_corre():
    assert an.FIRME_CORRE == {("arnes-de-hombre", 5), ("mariposa-alpina", 7)}


def test_la_mariposa_6_sube_el_seno_desde_el_firme_del_final():
    # «Súbelo por debajo»: el seno sale del firme del final. Al revés y en línea recta, el cruce al revés
    # en los dos pasos; al revés y con la cuerda que corre, la guía llega a B con sus cruces.
    assert ("mariposa-alpina", 6) in an.FIRME_AL_FINAL
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["mariposa-alpina"])["mariposa-alpina"]
    PV = {p.n: p for p in poses_video(m)}
    A, B = PV[5], dataclasses.replace(PV[6], al_final=True)
    with pytest.raises(TrazadoError):
        _tramo_largo_firme(an._volteada(A), an._volteada(B))
    tr, _ = _tramo_atado(A, B, an._solido_libre(m.spec, 6), False)
    assert tr.modo == "firme"
    assert max(float(c.G[:, 2].max()) for c in tr.guia) < 8.0
    assert len(encontrar_cruces(tr.guia[-1].G, B.h)) == len(encontrar_cruces(B.X, B.h))


@pytest.fixture(scope="module")
def arnes_5():
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["arnes-de-hombre"])["arnes-de-hombre"]
    PV = {p.n: p for p in poses_video(m)}
    return PV[4], dataclasses.replace(PV[5], corre=True)


def test_los_cruces_que_estan_en_a_y_en_b_quedan_en_su_lugar(arnes_5):
    # Arnés 5: lo nuevo es el lado de la vuelta que se cierra y la gaza que sale hacia el otro lado. Con
    # una sola rampa, la gaza se aplastaba hasta un punto; con los cruces de A y B como anclas, cada
    # cruce que está en los dos se queda donde está mientras la cuerda corre por él.
    A, B = arnes_5
    anclas = an._anclas_de_cruces(A, B)
    assert len(anclas) == 10          # los cinco cruces de A siguen en B
    tr, _ = _tramo_atado(A, B, None, False)
    assert tr.modo == "firme"
    fijos = [c.xy for c in encontrar_cruces(A.X, A.h)]
    for c in tr.guia:
        xy = [q.xy for q in encontrar_cruces(c.G, B.h)]
        for x, y in fijos:
            assert min(np.hypot(x - a, y - b) for a, b in xy) < 1.5


def _lo_mas_cerca(guia, vecinos=8) -> float:
    """Lo más cerca que pasan dos nodos de la guía que no son vecinos a lo largo de la cuerda."""
    from scipy.spatial import cKDTree
    peor = 9.9
    for c in guia:
        pares = cKDTree(c.G).query_pairs(0.9, output_type="ndarray")
        if len(pares):
            pares = pares[np.abs(pares[:, 0] - pares[:, 1]) > vecinos]
        if len(pares):
            peor = min(peor, float(np.linalg.norm(c.G[pares[:, 0]] - c.G[pares[:, 1]], axis=1).min()))
    return peor


def test_el_adujado_3_aprieta_la_aduja_con_la_cuerda_que_corre():
    # Al apretar la aduja, cada seno pide más cuerda, que corre desde la mano por debajo del extremo. Nodo
    # a nodo, dos senos se atravesaban; con la cuerda que corre, nada pasa a menos de 0,9 d.
    assert an.REHACE_CORRE == {"adujado": ("vuelta-1",)}
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["adujado"])["adujado"]
    PV = {p.n: p for p in an.poses_plantilla(m)}
    assert [n for n, p in PV.items() if p.corre] == [3]
    tr = an._tramo_plantilla(PV[2], PV[3])
    assert _lo_mas_cerca(tr.guia) >= 0.9
    assert np.allclose(tr.guia[-1].G, PV[3].X[:len(tr.guia[-1].G)])
    # Con los ángulos mezclados, cada tramo mide h: mezclando los lugares, a mitad de camino había tramos
    # de 0,74 h y el motor ondulaba los senos (la previa del 21 dic).
    F = tr.fases["rehacer"][1]
    for c in tr.guia[:F + 1:10]:
        seg = np.linalg.norm(np.diff(c.G, axis=0), axis=1) / PV[3].h
        assert seg.min() > 0.98 and seg.max() < 1.02
    recta = an._tramo_plantilla(PV[2], dataclasses.replace(PV[3], corre=False))
    assert _lo_mas_cerca(recta.guia[:tr.fases["rehacer"][1] + 1]) < 0.1


def test_el_refuerzo_3_dobla_el_extremo_corto_hacia_atras_por_encima():
    # «Dobla el extremo corto hacia atrás, sobre las vueltas»: nodo a nodo, el extremo pasaba por dentro
    # del cabo y de las vueltas; doblado como una página, nada pasa a menos de 0,9 d ni entra en el cabo
    # más que en A y en B.
    assert an.REHACE_DOBLA == {"refuerzo-de-cabo": ("seno",)}
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["refuerzo-de-cabo"])["refuerzo-de-cabo"]
    PV = {p.n: p for p in an.poses_plantilla(m)}
    assert [n for n, p in PV.items() if p.dobla_atras] == [3]
    cabo, _ = an.de_plantilla(m.spec, 3)
    tr = an._tramo_plantilla(PV[2], PV[3])
    F = tr.fases["rehacer"][1]
    rehacer = tr.guia[:F + 1:5]
    assert _lo_mas_cerca(rehacer) >= 0.9
    nA = len(tr.guia[0].G)
    tope = max(cabo.penetracion(PV[2].X[:nA]), cabo.penetracion(PV[3].X[:nA])) + 1e-3
    assert max(cabo.penetracion(c.G) for c in rehacer) <= tope
    # Sube por encima: a mitad del doblez, el extremo va por arriba del cabo.
    assert tr.guia[F // 2].G[0, 2] > cabo.zc + cabo.rb
    assert np.allclose(tr.guia[F].G, PV[3].X[:nA])
    # Cada tramo mide casi h (sumando a A girada lo que le falta para B, de 0,64 a 1,52 h).
    for c in rehacer:
        seg = np.linalg.norm(np.diff(c.G, axis=0), axis=1) / PV[3].h
        assert seg.min() > 0.85 and seg.max() < 1.2
    # Por el aire va liso, sin los altibajos con que se apoya en las vueltas (Gabriel, 21 dic): lo que gira la
    # cuerda de más, comparado con lo que gira de punta a punta (sin alisar, de 46 a 114° en la segunda mitad).
    for k in range(F // 5, int(0.7 * F), F // 10):
        P = tr.guia[k].G[:int(round(20.0 / PV[3].h)):5]
        T = np.diff(P, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        gira = np.arccos(np.clip((T[1:] * T[:-1]).sum(1), -1, 1)).sum() - np.arccos(np.clip(T[0] @ T[-1], -1, 1))
        assert np.degrees(gira) < 45.0
    recta = an._tramo_plantilla(PV[2], dataclasses.replace(PV[3], dobla_atras=False))
    assert _lo_mas_cerca(recta.guia[:F + 1:5]) < 0.1


def test_la_mariposa_2_barre_la_cola_entera_sin_encogerla():
    # «Lleva el otro firme hacia el fondo, dale la vuelta… y bájalo en diagonal»: la cola de 69 d da casi
    # una vuelta. Nodo a nodo, la guía medía a mitad de camino un 36 % menos que la cuerda y el motor la
    # enrollaba; girando entera (el barrido, aunque pase de BARRIDO_MAX), mide lo que la cuerda.
    assert an.BARRER.keys() == {("mariposa-alpina", 2), ("rizo", 2), ("rizo", 4)}
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["mariposa-alpina"])["mariposa-alpina"]
    PV = {p.n: p for p in poses_video(m)}
    A, B = PV[1], PV[2]
    assert an._tramo_largo_barrido(A, B) is None          # gira más que BARRIDO_MAX
    L0 = (len(B.X) - 1) * B.h

    def largos(tr):
        return [float(np.sum(np.linalg.norm(np.diff(c.G, axis=0), axis=1))) / L0 for c in tr.guia]
    tr, _ = _tramo_atado(A, dataclasses.replace(B, barre=an.BARRER["mariposa-alpina", 2]), an._solido_libre(m.spec, 2), False)
    assert tr.modo == "barrido"
    assert min(largos(tr)) > 0.995 and max(largos(tr)) < 1.005
    antes, _ = _tramo_atado(A, B, an._solido_libre(m.spec, 2), False)
    assert min(largos(antes)) < 0.7


def test_lo_que_corre_al_final_se_encuentra_por_su_camino_y_no_en_la_otra_cuerda():
    # Una cuerda doble: ida y vuelta a 1 d, en sentidos contrarios. X es C corrida por su camino hasta 2,5 d,
    # un poco movida. `_corre_al_final` encuentra lo que corre (sin saltar a la otra cuerda, que está más
    # cerca que lo que corre) y lo que queda, que es poco; corrida eso y con lo que queda, C es X.
    h = 0.2
    s = np.arange(0.0, 60.0 + h / 2, h)
    def camino(u):
        u = np.asarray(u, float)
        ida = np.column_stack([u, np.zeros_like(u), np.zeros_like(u)])
        ang = np.clip(u - 30.0, 0.0, np.pi * 0.5) / 0.5      # media vuelta de radio 0,5
        curva = np.column_stack([30.0 + 0.5 * np.sin(ang), 0.5 - 0.5 * np.cos(ang), np.zeros_like(u)])
        vuelta = np.column_stack([30.0 - (u - 30.0 - np.pi * 0.5), np.ones_like(u), np.zeros_like(u)])
        return np.where((u < 30.0)[:, None], ida, np.where((u < 30.0 + np.pi * 0.5)[:, None], curva, vuelta))
    C = camino(s)
    corre = 2.5 * np.sin(np.pi * s / s[-1]) ** 2
    X = an._en_v_largo(C, h, s + corre) + np.array([0.0, 0.0, 0.05])
    d, resto = an._corre_al_final(C, X, h)
    lejos = (s > 3.0) & (s < s[-1] - 3.0)
    assert np.abs(d - corre)[lejos].max() < 0.3
    assert np.linalg.norm(resto, axis=1)[lejos].max() < 0.4
    assert np.allclose(an._en_v_largo(C, h, s + d) + resto, X)


def test_el_puno_4_sube_con_la_cuerda_que_corre_por_las_vueltas():
    # El puño sube 2,5 d y toda la cuerda corre 4,25 d por las vueltas: nodo a nodo, la guía medía un 7 %
    # menos y el motor arrugaba la cuerda entera. Solo ese paso: el 2 también rehace, y sale liso.
    assert an.REHACE_DESLIZA == {"puno-de-mono": ("vuelta-3-1",)}
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["puno-de-mono"])["puno-de-mono"]
    PV = {p.n: p for p in an.poses_plantilla(m)}
    assert [n for n, p in PV.items() if p.desliza] == [4]
    tr = an._tramo_plantilla(PV[3], PV[4])
    F = tr.fases["rehacer"][1]
    n = len(tr.guia[0].G)
    assert np.allclose(tr.guia[0].G, PV[3].X[:n]) and np.allclose(tr.guia[F].G, PV[4].X[:n])

    def largo(t):
        return min(np.linalg.norm(np.diff(c.G, axis=0), axis=1).sum() for c in t.guia[:F + 1]) / ((n - 1) * PV[4].h)
    assert largo(tr) > 0.994
    assert largo(an._tramo_plantilla(PV[3], dataclasses.replace(PV[4], desliza=False))) < 0.94
    assert _lo_mas_cerca(tr.guia[:F + 1]) >= 0.95
    d = an._corrimiento_por_giro(PV[3].X[:n], PV[4].X[:n], PV[4].h)
    assert np.allclose(d[150:], -4.25, atol=0.1)
