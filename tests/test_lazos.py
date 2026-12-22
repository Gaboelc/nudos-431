"""Los lazos que se tuercen o se doblan como una página (`animar.LAZOS`, nudos/lazos.py): la silla de bombero 2 y el
as de guía español 4 y 5."""
import dataclasses
import math

import numpy as np
import pytest

from nudos import animar as an
from nudos import lazos
from nudos.atraviesa import en_la_guia

CASOS = [("silla-de-bombero", 2, "torcer", 5.0), ("as-de-guia-espanol", 4, "doblar", 10.0),
         ("as-de-guia-espanol", 5, "doblar", 14.0)]


@pytest.fixture(scope="module")
def modelos():
    from nudos.prueba_blender import construir_pilotos
    return construir_pilotos(["silla-de-bombero", "as-de-guia-espanol"])


def _tramo(modelos, slug, n):
    m = modelos[slug]
    PV = {p.n: p for p in an.poses_video(m)}
    A, B = PV[n - 1], dataclasses.replace(PV[n], lazo=an.LAZOS[(slug, n)])
    tr, tira = an._tramo_atado(A, B, an._solido_libre(m.spec, n), False)
    assert not tira
    return A, B, tr


def test_las_marcas_van_solo_en_esos_tres_pasos():
    assert set(an.LAZOS) == {(s, n) for s, n, _, _ in CASOS}


@pytest.mark.parametrize("slug, n, fase, alto", CASOS)
def test_el_lazo_gira_por_encima_sin_atravesar_nada(modelos, slug, n, fase, alto):
    A, B, tr = _tramo(modelos, slug, n)
    assert list(tr.fases) == [fase, "asentar"]
    assert np.allclose(tr.guia[0].G, A.X) and np.allclose(tr.guia[-1].G, B.X)
    # Nodo a nodo, el lazo pasaba por dentro de la cuerda de al lado, y las alturas lo subían a 16 y a 62 d.
    assert en_la_guia(tr.guia) == []
    z = np.array([[c.G[:, 2].min(), c.G[:, 2].max()] for c in tr.guia])
    assert z[:, 0].min() >= 0.49 and 3.0 < z[:, 1].max() < alto


@pytest.mark.parametrize("slug, n", [("as-de-guia-espanol", 4), ("as-de-guia-espanol", 5)])
def test_la_pagina_mide_lo_que_mide_la_cuerda(modelos, slug, n):
    # Mezcladas, las dos formas son más cortas que la cuerda, y el motor arrugaba lo que sobraba (tramos de 0,4 h).
    _, B, tr = _tramo(modelos, slug, n)
    for c in tr.guia:
        seg = np.linalg.norm(np.diff(c.G, axis=0), axis=1) / B.h
        assert seg.min() > 0.85 and seg.max() < 1.1


def test_la_cuerda_que_gana_el_espanol_4_entra_por_el_firme(modelos):
    A, B, tr = _tramo(modelos, "as-de-guia-espanol", 4)
    # Lo de después de los dos lazos, el otro firme, no corre.
    fin = int(round(184.0 / B.h))
    assert max(float(np.linalg.norm(c.G[fin:] - A.X[fin:], axis=1).max()) for c in tr.guia) < 0.6
    assert float(np.linalg.norm(tr.guia[-1].G[0] - A.X[0])) > 20.0


def test_una_pagina_gira_por_encima_y_queda_del_otro_lado():
    X = np.array([[1.0, 0.0, 0.5], [4.0, 1.0, 0.5], [6.0, 2.0, 1.5]])
    medio, entera = lazos._girar_pagina(X, 1.0, math.pi / 2), lazos._girar_pagina(X, 1.0, math.pi)
    assert np.allclose(medio, [[1.0, 0.0, 0.5], [1.0, 1.0, 3.5], [1.0, 2.0, 6.5]])
    assert np.allclose(entera, [[1.0, 0.0, 0.5], [-2.0, 1.0, 0.5], [-4.0, 2.0, 1.5]])
