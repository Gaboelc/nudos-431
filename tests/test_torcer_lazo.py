"""El lazo que se tuerce (`TORCER_LAZO`): el paso 2 del as de guía español, «Cruza los firmes»."""
import dataclasses
import math

import numpy as np
import pytest

from nudos import animar as an
from nudos.atraviesa import en_la_guia


@pytest.fixture(scope="module")
def espanol():
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["as-de-guia-espanol"])["as-de-guia-espanol"]
    return m, {p.n: p for p in an.poses_video(m)}


def test_la_marca_va_solo_en_el_espanol_2():
    assert an.TORCER_LAZO == {("as-de-guia-espanol", 2)}


def test_media_vuelta_por_rebanadas_sin_bajar_de_la_mesa():
    # Una cuerda doblada en U sobre la mesa, con la punta hacia +y: lo de más allá del cuello (y > 1) da media
    # vuelta; lo de antes no se mueve, cada tramo mide lo mismo y nada baja de la mesa.
    ida =np.column_stack([np.full(100, -0.5), np.linspace(-10, 10, 100), np.full(100, 0.5)])
    vuelta = np.column_stack([np.full(100, 0.5), np.linspace(10, -10, 100), np.full(100, 0.5)])
    X = np.vstack([ida, vuelta])
    N, ex, ey = np.array([0.0, 0.0, 0.5]), np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0])
    Y = an._torcer(X, N, ex, ey, math.pi / 2)
    antes = X[:, 1] < -an.TORCER_RAMPA
    assert np.allclose(Y[antes], X[antes])
    assert Y[:, 2].min() >= 0.5 - 1e-9
    lejos = X[:, 1] > an.TORCER_RAMPA
    # A un cuarto de vuelta, los dos lados de la U quedan uno sobre el otro, a 1 d.
    assert np.allclose(Y[lejos, 0], 0.0, atol=1e-9)
    assert np.allclose(np.abs(Y[:100][lejos[:100], 2] - Y[100:][lejos[100:], 2][::-1]), 1.0)


def test_el_espanol_2_cruza_los_firmes_torciendo_el_lazo(espanol):
    m, PV = espanol
    A, B = PV[1], dataclasses.replace(PV[2], torcer=True)
    tr, tira = an._tramo_atado(A, B, an._solido_libre(m.spec, 2), False)
    assert not tira and list(tr.fases) == ["torcer", "asentar"]
    assert np.allclose(tr.guia[0].G, A.X) and np.allclose(tr.guia[-1].G, B.X)
    # Nodo a nodo, los firmes se pasaban uno por dentro del otro.
    assert en_la_guia(tr.guia) == []
    assert min(float(c.G[:, 2].min()) for c in tr.guia) >= 0.5 - 1e-6
    for c in tr.guia:
        seg = np.linalg.norm(np.diff(c.G, axis=0), axis=1) / B.h
        assert seg.min() > 0.3 and seg.max() < 1.75


def test_sin_la_marca_el_espanol_2_va_como_antes(espanol):
    m, PV = espanol
    tr, _ = an._tramo_atado(PV[1], PV[2], an._solido_libre(m.spec, 2), False)
    assert "torcer" not in tr.fases
