"""El paso 6 de la cabeza de turco en el video, del nudo plano al anillo parado (nudos/parar_anillo.py)."""
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from scipy.spatial import cKDTree

from nudos import cache, parar_anillo as PA
from nudos.anillo import giros
from nudos.atraviesa import atraviesa
from nudos.cruces import emparejar, encontrar_cruces, ocurrencias
from nudos.fisica.contacto import DMIN


@pytest.fixture(scope="module")
def modelo(modelo_cabeza_de_turco):
    """La cabeza de turco con el paso 5 del motor, el del video (sin él, sus pasadas quedan más juntas). El 6 es el mismo."""
    m = modelo_cabeza_de_turco
    with np.load(Path(__file__).parent / "datos" / "turco-paso-5.npz") as z:
        cinco = replace(m.pasos[4], puntos=z["X"], h=float(z["h"]))
    return replace(m, pasos=[*m.pasos[:4], cinco, m.pasos[5]])


@pytest.fixture(scope="module")
def parado(modelo):
    return PA.parar(modelo)


def _dobleces(X) -> np.ndarray:
    T = np.diff(X, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    return np.degrees(np.arccos(np.clip((T[1:] * T[:-1]).sum(axis=1), -1.0, 1.0)))


def test_empieza_en_la_ficha_del_paso_5(modelo, parado):
    P = np.asarray(modelo.pasos[4].puntos)
    X = parado.X[0]
    assert parado.h == modelo.pasos[4].h
    assert np.abs(X[-len(P):] - P).max() < 1e-6
    lleva = X[:-len(P)]                                          # el firme de más, derecho y en la mesa
    assert len(lleva) * parado.h == pytest.approx(PA.LLEVA, abs=0.2) and _dobleces(lleva).max() < 0.01


def test_termina_en_el_anillo_de_la_ficha_apoyado_en_su_firme(modelo, parado):
    """El mismo anillo, con el firme todavía sin cortar: solo está inclinado, menos de 8 grados."""
    Y = np.asarray(modelo.pasos[5].puntos)
    M, p = parado.superficies[-1]._giro()
    X = (parado.X[-1] - p) @ M + p
    dentro = cKDTree(X).query(Y)[0]
    assert dentro.max() < 0.11                                   # a menos de medio nodo de cada punto
    assert np.linalg.norm(X[-1] - Y[-1]) < 0.02                  # el chicote, ya en su lugar
    assert np.degrees(np.arccos(M[2, 2])) < 8.0
    assert np.array_equal(PA.cortado(modelo), Y)


def test_son_los_32_cruces_del_paso_5_en_todo_el_movimiento(modelo, parado):
    """Con la superficie otra vez extendida, cada cuadro da la secuencia del paso 5, y cada cruce gira como en él."""
    sec = modelo.spec.pasos[4].secuencia
    h = parado.h
    gira = None
    for f in range(0, len(parado.X), 15):
        Q = parado.superficies[f].extender(parado.X[f])
        cruces = encontrar_cruces(Q, h)
        ets = emparejar(cruces, sec)
        assert len(cruces) == 32 and ets is not None, f
        s = np.arange(len(Q)) * h
        alto = [(np.interp(c.sa, s, Q[:, 2]), np.interp(c.sb, s, Q[:, 2])) for c in cruces]
        lee = [ets[i] + ("O" if alto[i][cual] > alto[i][1 - cual] else "U") for _, i, cual in ocurrencias(cruces)]
        assert lee == list(sec), f
        g = dict(zip(ets, giros(Q, h, cruces, alto, lambda p: (0, 0, 1))))
        gira = gira or g
        assert g == gira, f


def test_la_cuerda_no_se_atraviesa_ni_choca(parado):
    h = parado.h
    for f in range(len(parado.X) - 1):
        assert not atraviesa(parado.X[f], parado.X[f + 1]), f
    for f in range(0, len(parado.X), 10):
        X = parado.X[f]
        pares = cKDTree(X).query_pairs(DMIN, output_type="ndarray")
        assert not (np.abs(pares[:, 0] - pares[:, 1]) * h > 1.5).any(), f
        assert X[:, 2].min() > PA.R - 0.01, f                    # ni entra en la mesa


def test_la_cuerda_no_se_estira_y_la_que_falta_entra_por_el_firme(parado):
    for f in range(0, len(parado.X), 30):
        tramos = PA._tramos(parado.X[f])
        assert tramos.sum() == pytest.approx(PA._tramos(parado.X[0]).sum(), rel=0.002), f
        assert tramos.min() > 0.99 * parado.h and tramos.max() < 1.01 * parado.h, f
    n1 = parado.fases["levantar"][1]
    assert np.diff(parado.entra[:n1 + 1]).min() > -1e-3          # mientras se levanta, no sale
    assert parado.entra[-1] == pytest.approx(24.0, abs=2.0)
    assert parado.entra.max() < parado.entra[-1] + 9.0 < PA.LLEVA    # al ajustar sale un poco, y siempre queda firme de más


def test_ni_se_quiebra_ni_salta(parado):
    X = np.asarray(parado.X)
    de_la_ficha = _dobleces(X[0]).max()
    assert max(_dobleces(x).max() for x in X[::5]) < de_la_ficha + 2.0
    paso = np.linalg.norm(np.diff(X, axis=0), axis=2).max(axis=1)
    assert paso[0] < 0.01 and paso[-1] < 0.01                    # empieza y termina quieta
    assert paso.max() * PA.FPS < 16.0                            # d/s: a la vista, 6 cm por segundo
    assert np.linalg.norm(np.diff(X, axis=0, n=2), axis=2).max() < 0.03
    # Donde el firme roza el seno de afuera no se abolla: su curva cambia poco de un nodo al que sigue.
    firme = X[260:400:20, :110]
    assert np.abs(np.diff(firme, axis=1, n=3)).max() < 0.02


def test_no_entra_en_la_huella_de_lo_atado_ni_de_los_modelos():
    for raiz in ("nudos.animar", "nudos.construir"):
        cierre = cache.cierre(raiz)
        assert "nudos.anillo" in cierre and "nudos.parar_anillo" not in cierre
