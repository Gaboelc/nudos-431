"""El viento del motor (nudos/fisica/viento.py): el campo, y el aire sobre una tela y una cuerda, cada
cosa contra su fórmula (`tasks/t/viento.md`)."""
import math

import numpy as np
import pytest

from nudos.fisica import tela as T
from nudos.fisica import viento as W

RUMBO = np.array([math.cos(math.radians(60)), -math.sin(math.radians(60)), 0.0])


def _parejo(U, direccion=(0.0, 1.0, 0.0)):
    """Un viento sin turbulencia y con su velocidad entera."""
    return W.Campo(np.array(direccion), media=U, desde=-10.0, subir=1.0, modos=0)


def test_la_racha():
    u = np.linspace(-0.2, 1.2, 1401)
    f = W.sombrero(u)
    assert f.max() == pytest.approx(1.0) and u[np.argmax(f)] == pytest.approx(0.5, abs=1e-3)
    assert f.min() == pytest.approx(-0.36, abs=0.02)          # antes y después, el viento afloja
    assert np.all(f[(u <= 0) | (u >= 1)] == 0.0)
    assert np.abs(np.diff(f)).max() < 0.01                    # sin saltos


def test_el_fondo_sube_tiene_sus_rachas_y_amaina():
    c = W.Campo(RUMBO, media=4.0, desde=0.5, subir=1.5, hasta=10.0, amaina=2.0, modos=0,
                rachas=(W.Racha(5.0, 2.0, 3.0, centro=0.5, ancho=1.0),))
    assert c.fondo(0.4) == 0.0 and c.fondo(2.0) == pytest.approx(4.0) and c.fondo(12.0) == 0.0
    # La racha, en su hora y en su lugar; a 2 m de través (dos anchos), el 14 %; y 2 m corriente abajo
    # llega lo que tarda en viajar.
    assert c.fondo(5.0, c=0.5) == pytest.approx(7.0)
    assert c.fondo(5.0, c=2.5) == pytest.approx(4.0 + 3.0 * math.exp(-2.0))
    assert c.fondo(5.0 + 2.0 / (W.VIAJA * 4.0), s=2.0, c=0.5) == pytest.approx(7.0)
    v = np.array([c.fondo(x, c=0.5) for x in np.linspace(0, 13, 2000)])
    assert v.min() >= 0.0 and np.abs(np.diff(v)).max() < 0.1  # sin saltos


def test_el_perfil_crece_con_la_altura():
    c = W.Campo(RUMBO, media=4.0)
    p = c.perfil(np.array([0.0, 0.5, 1.9, 4.0]))
    assert p[0] == 0.0 and p[2] == pytest.approx(1.0) and np.all(np.diff(p) > 0)
    v = _parejo(5.0).velocidad([[0.0, 0.0, 1.9 / W.D_M]], 3.0)[0]
    assert np.allclose(v, [0.0, 5.0, 0.0])


def test_la_turbulencia():
    c = W.Campo(RUMBO, media=5.0, desde=-100.0, subir=1.0, semilla=3, intensidad=(0.18, 0.14, 0.10))
    rng = np.random.default_rng(0)
    P = rng.uniform(-400, 400, (300, 3))
    P[:, 2] = 1.9 / W.D_M
    U = np.array([c.velocidad(P, t) for t in np.linspace(0, 60, 120)])
    a = np.stack([U @ c.w, U @ c.c, U[..., 2]], axis=-1)
    assert a[..., 0].mean() == pytest.approx(5.0, rel=0.02)
    # La intensidad pedida, distinta en cada dirección.
    assert np.allclose(a.std(axis=(0, 1)) / 5.0, (0.18, 0.14, 0.10), rtol=0.1)
    # Su espectro cae con la pendiente de Kolmogorov (−5/3).
    t = np.arange(0, 90, 1 / 30)
    u = np.array([c.velocidad(P[:1], x)[0] @ c.w for x in t]) - 5.0
    S = np.abs(np.fft.rfft(u * np.hanning(len(u)))) ** 2
    f = np.fft.rfftfreq(len(u), 1 / 30)
    b = np.geomspace(0.6, 6, 9)
    pts = [(math.sqrt(p * q), S[(f >= p) & (f < q)].mean()) for p, q in zip(b[:-1], b[1:])]
    assert np.polyfit(*np.log(pts).T, 1)[0] == pytest.approx(-5 / 3, abs=0.35)
    # Viaja con el viento: 2 m corriente abajo se siente lo mismo un rato después.
    otro = P[:1] + c.w * 2.0 / W.D_M
    w = np.array([c.velocidad(otro, x)[0] @ c.w for x in t]) - 5.0
    corr = [float(np.mean(u[:len(u) - k] * w[k:])) for k in range(45)]
    assert np.argmax(corr) / 30 == pytest.approx(2.0 / (W.VIAJA * 5.0), abs=0.07)
    # Casi sin divergencia: el aire no sale de la nada.
    h, div, grad = 0.5, 0.0, 0.0
    for j in range(3):
        e = np.eye(3)[j] * h
        d = (c.velocidad(P + e, 10.0) - c.velocidad(P - e, 10.0)) / (2 * h)
        div, grad = div + d[:, j], grad + np.sum(d ** 2, axis=1)
    assert math.sqrt(np.mean(div ** 2) / np.mean(grad)) < 0.25


def test_el_campo_es_una_funcion_del_lugar_y_del_tiempo():
    kw = dict(media=4.2, rachas=(W.Racha(2.5, 2.6, 2.4),), semilla=3)
    P = np.random.default_rng(1).uniform(-300, 300, (20, 3))
    P[:, 2] = np.abs(P[:, 2])
    a, b = W.Campo(RUMBO, **kw), W.Campo(RUMBO, **kw)
    a.velocidad(P, 9.0)                                        # pedir otro instante no cambia nada
    assert np.array_equal(a.velocidad(P, 2.3), b.velocidad(P, 2.3))
    assert np.allclose(a.velocidad(P[3:4], 2.3)[0], a.velocidad(P, 2.3)[3], atol=1e-12)
    assert not np.allclose(a.velocidad(P, 2.3), W.Campo(RUMBO, **{**kw, "semilla": 4}).velocidad(P, 2.3))


def _placa(angulo=0.0):
    """Una tela de 1 m² inclinada `angulo`, y una función con la fuerza del aire sobre cada vértice: con
    el viento a U m/s y la tela a V, las dos hacia +y."""
    m = T.malla_rect(125.0, 125.0, 8, 8)
    lona = T.Lona(m)
    c, s = math.cos(angulo), math.sin(angulo)
    X = np.column_stack([m.P[:, 0], m.P[:, 1] * c, m.P[:, 1] * s])

    def fuerza(U, V=0.0, **kw):
        Wv = np.broadcast_to(np.array([0.0, U, 0.0]), X.shape)
        Vv = np.broadcast_to(np.array([0.0, V / W.D_M, 0.0]), X.shape)
        A, f0, Ma = W.aire_en_tela(lona.normales(X), lona.area_m2, Vv, Wv, **kw)
        return f0 - np.einsum("nij,nj->ni", A, Vv), A, Ma
    return fuerza


def test_la_presion_sobre_una_tela():
    # De frente: ½ρ·Cn·A·U². Inclinada, lo mismo por el seno del ángulo, y por su normal.
    de_frente = 0.5 * W.RHO * W.CN * 1.0 * 8.0 ** 2
    F, A, _ = _placa(math.pi / 2)(8.0)
    assert np.allclose(F.sum(axis=0), [0.0, de_frente, 0.0], atol=1e-9)
    F, _, _ = _placa(math.radians(22))(8.0, ct=0.0)
    assert np.linalg.norm(F.sum(axis=0)) == pytest.approx(de_frente * math.sin(math.radians(22)))
    # De canto, solo el arrastre a lo largo.
    F, _, _ = _placa(0.0)(8.0)
    assert np.allclose(F.sum(axis=0), [0.0, 0.5 * W.RHO * W.CT * 8.0 ** 2, 0.0], atol=1e-9)
    # Una tela que va con el viento no siente nada, y el aire quieto frena a la que se mueve.
    assert np.abs(_placa(math.pi / 2)(8.0, 8.0)[0]).max() < 1e-12
    F, A, _ = _placa(math.pi / 2)(0.0, 3.0)
    assert F[:, 1].sum() == pytest.approx(-0.5 * W.RHO * W.CN * 3.0 ** 2)
    assert np.linalg.eigvalsh(A).min() > -1e-15                # nunca empuja a favor: A es semidefinida


def test_la_capa_de_aire_que_mueve_la_tela():
    Ma = _placa(math.pi / 2)(1.0)[2].sum(axis=0) / W.D_M       # en kg
    assert np.allclose(Ma, np.diag([0.0, W.RHO * W.CAPA, 0.0]), atol=1e-12)


def test_el_arrastre_de_una_cuerda():
    # Un tramo de 2 m, de través a 6 m/s: ½ρ·Cd·d·L·U². A lo largo del viento, nada.
    n = 41
    X = np.column_stack([np.linspace(0, 250.0, n), np.zeros(n), np.zeros(n)])
    l = np.full(n - 1, 250.0 / (n - 1))
    U = np.broadcast_to(np.array([0.0, 6.0, 0.0]), X.shape)
    ref = 0.5 * W.RHO * W.CD * 0.008 * 2.0 * 36.0
    A, f = W.aire_en_cuerda(X, l, np.zeros_like(X), U)
    assert np.allclose(f.sum(axis=0), [0.0, ref, 0.0], atol=1e-12)
    assert W.aire_en_cuerda(X, l, np.zeros_like(X), U, grosor=1.5)[1][:, 1].sum() == pytest.approx(1.5 * ref)
    assert np.abs(W.aire_en_cuerda(X[:, [1, 0, 2]], l, np.zeros_like(X), U)[1]).max() < 1e-12
    # Moviéndose con el aire, tampoco.
    A, f = W.aire_en_cuerda(X, l, U / W.D_M, U)
    assert np.abs(f - np.einsum("nij,nj->ni", A, U / W.D_M)).max() < 1e-12
