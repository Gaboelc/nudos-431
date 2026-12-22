"""Las gazas que salen por un lazo mientras crecen con la cuerda del firme (`SACAR_GAZAS`): el paso 4 de la silla
de bombero, «Saca las gazas»."""
import dataclasses

import numpy as np
import pytest

from nudos import animar as an
from nudos.atraviesa import cruces_de_alturas, en_la_guia, triangulos_en_la_guia


@pytest.fixture(scope="module")
def silla():
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["silla-de-bombero"])["silla-de-bombero"]
    return m, {p.n: p for p in an.poses_video(m)}


def test_la_marca_va_en_la_silla_4_y_el_espanol_6_y_7():
    assert an.SACAR_GAZAS == {("silla-de-bombero", 4), ("as-de-guia-espanol", 6), ("as-de-guia-espanol", 7)}


def test_el_espanol_7_agranda_las_dos_gazas_que_ya_asoman():
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["as-de-guia-espanol"])["as-de-guia-espanol"]
    PV = {p.n: p for p in an.poses_video(m)}
    A, B = PV[6], dataclasses.replace(PV[7], saca=True)
    gazas = an._sacar_gazas(A, B)
    # Lo que ganan las dos es lo que entra por el firme.
    gana = sum((g["g1"] - g["g0"]) - (g["a1"] - g["a0"]) for g in gazas)
    assert len(gazas) == 2 and gana == pytest.approx(A.o - B.o, abs=1.0)
    tr, tira = an._tramo_atado(A, B, an._solido_libre(m.spec, 7), False)
    assert not tira and list(tr.fases) == ["sacar", "asentar"] and en_la_guia(tr.guia) == []


def test_el_espanol_6_sube_los_dos_lados_con_la_cuerda_del_firme():
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["as-de-guia-espanol"])["as-de-guia-espanol"]
    PV = {p.n: p for p in an.poses_video(m)}
    A, B = PV[5], dataclasses.replace(PV[6], saca=True)
    gazas = an._sacar_gazas(A, B)
    assert len(gazas) == 2 and all(g["a1"] - g["a0"] < 7.0 and g["g1"] - g["g0"] > 30.0 for g in gazas)
    with cruces_de_alturas() as reg:
        tr, tira = an._tramo_atado(A, B, an._solido_libre(m.spec, 6), False)
    assert not tira and list(tr.fases) == ["sacar", "asentar"]
    assert np.allclose(tr.guia[0].G, A.X) and np.allclose(tr.guia[-1].G, B.X)
    assert en_la_guia(tr.guia) == []
    assert triangulos_en_la_guia(reg, B.h) == []


def test_cada_gaza_de_b_esta_en_lugar_de_un_pedazo_corto_de_a(silla):
    m, PV = silla
    A, B = PV[3], PV[4]
    gazas = an._sacar_gazas(A, B)
    assert len(gazas) == 2
    for g in gazas:
        assert g["a1"] - g["a0"] < 6.0 and g["g1"] - g["g0"] > 30.0
    # Lo que ganan las dos gazas es lo que entra por el firme.
    gana = sum((g["g1"] - g["g0"]) - (g["a1"] - g["a0"]) for g in gazas)
    assert abs(gana - (A.o - B.o)) < 1.5


def test_la_silla_4_saca_la_gaza_izquierda_y_despues_la_derecha(silla):
    m, PV = silla
    A, B = PV[3], dataclasses.replace(PV[4], saca=True)
    with cruces_de_alturas() as reg:
        tr, tira = an._tramo_atado(A, B, an._solido_libre(m.spec, 4), False)
    assert not tira and list(tr.fases) == ["sacar", "asentar"]
    assert np.allclose(tr.guia[0].G, A.X) and np.allclose(tr.guia[-1].G, B.X)
    # Nodo a nodo, la guía cerraba triángulos alternados, apilaba las alturas hasta 24 d y se atravesaba.
    assert en_la_guia(tr.guia) == []
    assert triangulos_en_la_guia(reg, B.h) == []
    assert max(float(c.G[:, 2].max()) for c in tr.guia) < 5.0
    # La cuerda de más allá de las gazas no corre: la gaza crece con la cuerda del firme.
    fin = int(round(170.0 / B.h))
    assert max(float(np.linalg.norm(c.G[fin:] - A.X[fin:], axis=1).max()) for c in tr.guia) < 0.5
    # A la mitad, la izquierda (la más cerca del final quieto, como dice la ficha) ya salió y la derecha no.
    izq, der = sorted(an._sacar_gazas(PV[3], PV[4]), key=lambda g: -g["a0"])
    mitad = tr.guia[tr.fases["sacar"][1] // 2].G
    s = np.arange(len(B.X)) * B.h
    en_izq = (s > izq["g0"] + 3) & (s < izq["g1"] - 3)
    assert float(np.linalg.norm(mitad[en_izq] - B.X[en_izq], axis=1).max()) < 1.5
    punta_der = int(round((der["g0"] + der["g1"]) / 2 / B.h))
    assert float(np.linalg.norm(mitad[punta_der] - B.X[punta_der])) > 5.0
