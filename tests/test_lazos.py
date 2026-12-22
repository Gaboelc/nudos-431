"""Los lazos que se tuercen o se doblan como una página (`animar.LAZOS`, nudos/lazos.py): la silla de bombero 2 y el
as de guía español 4 y 5. Y el lazo que traba una gaza: la silla 6 y 7."""
import dataclasses
import math

import numpy as np
import pytest

from nudos import animar as an
from nudos import lazos
from nudos.atraviesa import en_la_guia

CASOS = [("silla-de-bombero", 2, "torcer", 5.0), ("as-de-guia-espanol", 3, "meter", 4.0),
         ("as-de-guia-espanol", 4, "doblar", 10.0),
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


def test_las_marcas_van_solo_en_esos_ocho_pasos():
    # El español 2 se prueba en tests/test_torcer_lazo.py.
    assert set(an.LAZOS) == ({(s, n) for s, n, _, _ in CASOS} | {("silla-de-bombero", n) for n in (3, 6, 7)}
                             | {("as-de-guia-espanol", 2)})


@pytest.mark.parametrize("slug, n, fase, alto", CASOS)
def test_el_lazo_gira_por_encima_sin_atravesar_nada(modelos, slug, n, fase, alto):
    A, B, tr = _tramo(modelos, slug, n)
    assert list(tr.fases) == [fase, "asentar"]
    assert np.allclose(tr.guia[0].G, A.X) and np.allclose(tr.guia[-1].G, B.X)
    # Nodo a nodo, el lazo pasaba por dentro de la cuerda de al lado, y las alturas lo subían a 16 y a 62 d.
    assert en_la_guia(tr.guia) == []
    z = np.array([[c.G[:, 2].min(), c.G[:, 2].max()] for c in tr.guia])
    assert z[:, 0].min() >= 0.49 and 2.5 < z[:, 1].max() < alto


@pytest.mark.parametrize("slug, n", [("silla-de-bombero", 2), ("as-de-guia-espanol", 3), ("as-de-guia-espanol", 4),
                                     ("as-de-guia-espanol", 5)])
def test_el_lazo_que_gira_mide_lo_que_mide_la_cuerda(modelos, slug, n):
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


# --- El lazo que traba una gaza ---------------------------------------------------------------------------------
@pytest.mark.parametrize("n, fases", [(6, ["trabar", "asentar"]),
                                      (7, ["bajar", "bolsa", "voltear", "crecer", "trabar", "asentar"])])
def test_el_lazo_pasa_la_punta_de_la_gaza_y_se_desliza_hasta_el_nudo(modelos, n, fases):
    A, B, tr = _tramo(modelos, "silla-de-bombero", n)
    assert list(tr.fases) == fases
    assert np.allclose(tr.guia[0].G, A.X) and np.allclose(tr.guia[-1].G, B.X)
    assert en_la_guia(tr.guia) == []
    # Sin rodeos por arriba: antes, las alturas subían el lazo a 16 y a 92 d.
    assert max(float(c.G[:, 2].max()) for c in tr.guia) < 4.5
    # El lazo va más allá de la punta de la gaza, que no se mueve.
    a, b = tr.fases["trabar"]
    signo = -1.0 if n == 6 else 1.0
    punta = float((signo * B.X[:, 0]).max())
    assert max(float((signo * c.G[:, 0]).max()) for c in tr.guia[a:b]) > punta + 3.0
    # Sin pliegues: un doblez mal unido encogía los tramos hasta 0,04 h.
    for c in tr.guia[a:b + 1]:
        assert np.linalg.norm(np.diff(c.G, axis=0), axis=1).min() / B.h > 0.6


def test_en_el_espanol_3_la_punta_pasa_por_la_mesa_debajo_de_los_firmes(modelos):
    A, B, tr = _tramo(modelos, "as-de-guia-espanol", 3)
    cuello = np.mean([an._en(A.X, B.h, s) for s in an._referencia(A.X, B.h)[0][:2]], axis=0)
    k = int(np.argmax(A.X[:, 1]))                 # la punta del lazo
    pasa = [c.G for c in tr.guia if abs(c.G[k, 1] - cuello[1]) < 0.4]
    assert pasa and all(G[k, 2] < 0.7 for G in pasa)
    # Y los firmes, ahí, por encima de ella.
    for G in pasa:
        cerca = (np.abs(G[:, 0] - cuello[0]) < 1.5) & (np.abs(G[:, 1] - cuello[1]) < 0.5) & (np.abs(np.arange(len(G)) - k) > 40)
        assert cerca.any() and G[cerca, 2].min() > 1.4


def test_en_la_silla_3_el_lazo_se_hace_a_la_derecha_y_despues_se_monta(modelos):
    A, B, tr = _tramo(modelos, "silla-de-bombero", 3)
    assert list(tr.fases) == ["bajar", "bolsa", "voltear", "crecer", "montar", "asentar"]
    assert np.allclose(tr.guia[0].G, A.X) and np.allclose(tr.guia[-1].G, B.X)
    assert en_la_guia(tr.guia) == []
    # Antes de montarse, el lazo nuevo está hecho y no toca al primero: solo se cruza cada uno consigo mismo.
    assert len(an._referencia(tr.guia[tr.fases["montar"][0] - 1].G, B.h)) == 2
    assert len(an._referencia(B.X, B.h)) == 4
    # El primero no se mueve de su lugar: la cuerda entra por el otro firme.
    quieto = slice(int(100 / B.h), int(138 / B.h))
    assert max(float(np.linalg.norm(c.G[quieto] - A.X[quieto], axis=1).max()) for c in tr.guia) < 1.5


def test_en_la_silla_la_cuerda_del_7_entra_por_el_firme_de_la_derecha(modelos):
    PV = {p.n: p for p in an.poses_video(modelos["silla-de-bombero"])}
    mas = an.FIRMES_DE_MAS["silla-de-bombero"]
    assert PV[7].modo == "punta" and PV[7].o == pytest.approx(PV[6].o)
    assert PV[6].cola - PV[7].cola == pytest.approx(PV[7].largo - PV[6].largo, abs=0.2)
    # Al final, los dos firmes quedan afuera lo mismo.
    assert PV[7].o == pytest.approx(mas) and PV[7].cola == pytest.approx(mas, abs=0.2)
    assert abs(PV[7].X[0, 1] - PV[7].X[-1, 1]) < 0.5


def test_los_demas_nudos_no_llevan_firme_de_mas(modelos):
    assert set(an.FIRMES_DE_MAS) == {"silla-de-bombero"}
    assert an.ENTRA_POR_EL_FINAL == {("silla-de-bombero", 3), ("silla-de-bombero", 7)}
    assert an.poses_video(modelos["as-de-guia-espanol"])[-1].o == pytest.approx(an.DEPOSITO_FINAL, abs=0.2)
