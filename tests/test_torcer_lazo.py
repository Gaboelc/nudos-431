"""El lazo que se tuerce en un solo eje («torcer-un-eje», nudos/lazos.py): el paso 2 del as de guía español, «Cruza los
firmes»."""
import dataclasses
import math

import numpy as np
import pytest

from nudos import animar as an
from nudos import lazos
from nudos.atraviesa import en_la_guia


@pytest.fixture(scope="module")
def espanol():
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["as-de-guia-espanol"])["as-de-guia-espanol"]
    return m, {p.n: p for p in an.poses_video(m)}


def test_solo_el_espanol_2_se_tuerce_en_un_eje():
    assert [k for k, (como, _) in an.LAZOS.items() if como == "torcer-un-eje"] == [("as-de-guia-espanol", 2)]


def test_media_vuelta_por_rebanadas_sin_bajar_de_la_mesa():
    # Una cuerda doblada en U sobre la mesa, con la punta hacia +y: lo de más allá del cuello (y > 1) da media
    # vuelta; lo de antes no se mueve, cada tramo mide lo mismo y nada baja de la mesa.
    ida = np.column_stack([np.full(100, -0.5), np.linspace(-10, 10, 100), np.full(100, 0.5)])
    vuelta = np.column_stack([np.full(100, 0.5), np.linspace(10, -10, 100), np.full(100, 0.5)])
    X = np.vstack([ida, vuelta])
    marco = np.array([0.0, 0.0, 0.5]), np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0])
    Y = lazos._torcer(X, marco, math.pi / 2, np.ones(len(X)))
    antes = X[:, 1] < -lazos.TORCER_RAMPA
    assert np.allclose(Y[antes], X[antes])
    assert Y[:, 2].min() >= 0.5 - 1e-9
    lejos = X[:, 1] > lazos.TORCER_RAMPA
    # A un cuarto de vuelta, los dos lados de la U quedan uno sobre el otro, a 1 d.
    assert np.allclose(Y[lejos, 0], 0.0, atol=1e-9)
    assert np.allclose(np.abs(Y[:100][lejos[:100], 2] - Y[100:][lejos[100:], 2][::-1]), 1.0)


def test_el_espanol_2_cruza_los_firmes_torciendo_el_lazo(espanol):
    m, PV = espanol
    A, B = PV[1], dataclasses.replace(PV[2], lazo=an.LAZOS[("as-de-guia-espanol", 2)])
    tr, tira = an._tramo_atado(A, B, an._solido_libre(m.spec, 2), False)
    assert not tira and list(tr.fases) == ["torcer", "asentar"]
    assert np.allclose(tr.guia[0].G, A.X) and np.allclose(tr.guia[-1].G, B.X)
    # Nodo a nodo, los firmes se pasaban uno por dentro del otro.
    assert en_la_guia(tr.guia) == []
    G = np.array([c.G for c in tr.guia])
    assert G[..., 2].min() >= 0.5 - 1e-6
    # La guía de antes medía hasta un 8,5 % menos que la cuerda, y el motor ondulaba lo que sobraba (Gabriel, 22 dic).
    seg = np.linalg.norm(np.diff(G, axis=1), axis=2) / B.h
    assert seg.min() > 0.85 and seg.max() < 1.1 and seg.mean(axis=1).min() > 0.99
    # Con el eje de la U de la silla, los firmes se iban 2 d a un lado, y la punta del lazo hacía un gancho.
    (sa, sb, _), = an._referencia(B.X, B.h)
    s = np.arange(G.shape[1]) * B.h
    firmes = (s < min(sa, sb) - 3) | (s > max(sa, sb) + 3)
    x = G[:, firmes, 0]
    assert (x >= np.minimum(A.X, B.X)[firmes, 0] - 0.5).all() and (x <= np.maximum(A.X, B.X)[firmes, 0] + 0.5).all()


def test_sin_la_marca_el_espanol_2_no_se_tuerce(espanol):
    m, PV = espanol
    tr, _ = an._tramo_atado(PV[1], PV[2], an._solido_libre(m.spec, 2), False)
    assert "torcer" not in tr.fases
