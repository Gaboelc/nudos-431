"""La gaza por el chicote que cambia también el arco hasta la cola (`GAZA_CON_ARCO`): el paso 3 del tensor, «Haz
un lazo del otro lado»."""
import dataclasses

import numpy as np
import pytest

from nudos import animar as an
from nudos.atraviesa import en_la_guia
from nudos.cruces import encontrar_cruces


@pytest.fixture(scope="module")
def tensor():
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["tensor"])["tensor"]
    return m, {p.n: p for p in an.poses_video(m)}


def test_la_marca_va_solo_en_el_tensor_3():
    assert an.GAZA_CON_ARCO == {("tensor", 3)}


def test_la_gaza_de_siempre_no_toma_el_tensor_3(tensor):
    # Pasado el cruce nuevo, la cuerda de B se aparta del camino de A: no se sabe lo que entra por el chicote.
    m, PV = tensor
    assert an._entra_por_el_chicote(PV[2], PV[3]) is None
    assert an._tramo_largo_gaza(PV[2], PV[3], por_chicote=True, solido=an._solido_libre(m.spec, 3)) is None


def test_sin_el_lazo_la_cuerda_tiene_un_cruce_menos_y_cada_tramo_mide_h(tensor):
    m, PV = tensor
    A, B = PV[2], PV[3]
    sin = an._tramo_largo_gaza(A, B, por_chicote=True, solido=an._solido_libre(m.spec, 3), sin_lazo=True)
    assert sin.shape == A.X.shape
    seg = np.linalg.norm(np.diff(sin, axis=0), axis=1) / B.h
    assert seg.min() > 0.99 and seg.max() < 1.001
    # El primer lazo, del otro lado del cruce nuevo, no se mueve.
    k = int(40.0 / B.h)
    assert np.allclose(sin[:k], A.X[:k])
    assert len(encontrar_cruces(sin, B.h)) == len(encontrar_cruces(B.X, B.h)) - 1


def test_el_tensor_3_acomoda_el_arco_y_despues_hace_el_lazo_por_el_chicote(tensor):
    m, PV = tensor
    A, B = PV[2], dataclasses.replace(PV[3], gaza_arco=True)
    tr, tira = an._tramo_atado(A, B, an._solido_libre(m.spec, 3), False)
    assert tr.modo == "gaza-chicote" and not tira
    assert list(tr.fases) == ["arco", "bolsa", "voltear", "crecer", "asentar"]
    assert np.allclose(tr.guia[0].G, A.X) and np.allclose(tr.guia[-1].G, B.X)
    # Forzada sin partir, la guía de la gaza estiraba un tramo hasta 12 veces su largo y se atravesaba.
    assert en_la_guia(tr.guia) == []
    for c in tr.guia:
        seg = np.linalg.norm(np.diff(c.G, axis=0), axis=1) / B.h
        assert seg.min() > 0.55 and seg.max() < 1.4
