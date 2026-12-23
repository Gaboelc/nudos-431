"""La guía propia de la eslinga de barril (nudos/barril.py; no-atan, 22 dic), sin el motor.

Con las guías de siempre, el motor no la ataba en 8 a 13 h: toda la cuerda de más iba en el chicote, corría de 4 a 14 d
por debajo del barril en cada paso, y en el 4 el chicote recorría el nudo otra vez."""
import types

import numpy as np
import pytest

from nudos import animar as an
from nudos import barril
from nudos.anfitrion import construir_paso
from nudos.atraviesa import en_la_guia
from nudos.fisica.atar import FPS
from nudos.libre import curvatura_min, separacion_min
from nudos.prueba_atar import fallas_de_ondas
from nudos.spec import CANTO_BARRIL, cargar

CENTRO = 222        # el nodo del medio de la cuerda, bajo el centro del barril


@pytest.fixture(scope="module")
def poses():
    """Las poses del video con la ficha construida sin el motor, y el barril."""
    s = cargar("eslinga-de-barril")
    m = types.SimpleNamespace(spec=s, pasos=[construir_paso(p, s.anfitrion) for p in s.pasos])
    return s, an.poses_video(m), an._solido_libre(s, 1)


@pytest.fixture(scope="module")
def guias(poses):
    _, PV, sol = poses
    return {B.n: (A, B, an._tramo_atado(A, B, sol, False)) for A, B in zip(PV[:-1], PV[1:])}


def test_la_cuerda_de_mas_va_entre_las_dos_puntas(poses):
    s, PV, sol = poses
    assert an.comprobar_poses(PV, sol, s) == []
    # «Igual de largos», dice la ficha. En el último paso no sobra nada.
    assert [p.o for p in PV] == [p.cola for p in PV] and PV[-1].o == 0.0 and PV[0].o > 25
    for p in PV:
        assert np.linalg.norm(p.X[CENTRO] - PV[-1].X[CENTRO]) < 0.1
        t = np.linalg.norm(np.diff(p.X, axis=0), axis=1) / p.h
        assert t.min() > 0.99 and t.max() < 1.01
        assert curvatura_min(p.X, p.h)[0] > 0.9 and sol.penetracion(p.X) < 0.05
        # Lo que cuelga se acuesta en la mesa: las dos puntas de los pasos 1 a 3.
        assert p.n == PV[-1].n or max(p.X[0, 2], p.X[-1, 2]) < 4.0


def test_cada_paso_del_barril_va_por_su_guia(guias):
    assert {n: list(tr.fases) for n, (_, _, (tr, _)) in guias.items()} == {
        2: ["firme", "levantar", "pasar", "asentar"], 3: ["abrir", "asentar"], 4: ["bajar", "puntas", "asentar"]}
    for A, B, (tr, tira) in guias.values():
        assert not tira
        assert np.array_equal(tr.guia[0].G, A.X) and np.array_equal(tr.guia[-1].G, B.X)
        # Las fases van seguidas y cubren todos los cuadros.
        f = list(tr.fases.values())
        assert f[0][0] == 0 and f[-1][1] == len(tr.guia) - 1 and all(a[1] + 1 == b[0] for a, b in zip(f[:-1], f[1:]))


@pytest.mark.parametrize("n", [2, 3, 4])
def test_cada_cuadro_es_una_cuerda_entera(guias, poses, n):
    sol = poses[2]
    _, B, (tr, _) = guias[n]
    G = np.array([c.G for c in tr.guia])
    t = np.linalg.norm(np.diff(G, axis=1), axis=2) / B.h
    # Ni falta ni sobra cuerda en ningún cuadro: por eso no se arruga.
    assert t.min() > 0.95 and t.max() < 1.05
    assert np.abs(t.mean(axis=1) - 1).max() < 0.002
    assert max(sol.penetracion(X) for X in G) < 0.05 and G[..., 2].min() > 0.49
    assert min(separacion_min(X, B.h) for X in G[::3]) > 0.97
    assert min(curvatura_min(X, B.h)[0] for X in G[::3]) > 0.75
    assert en_la_guia(tr.guia) == [] and fallas_de_ondas(list(G)) == []


@pytest.mark.parametrize("n", [2, 3, 4])
def test_va_suave_y_la_base_no_corre(guias, n):
    G = np.array([c.G for c in guias[n][2][0].guia])
    assert np.linalg.norm(np.diff(G, axis=0), axis=2).max() * FPS < 1.1 * barril.VEL
    # Como en el tablón: ningún nodo acelera como un brinco del motor (360 d/s²).
    assert np.linalg.norm(G[2:] - 2 * G[1:-1] + G[:-2], axis=2).max() * FPS ** 2 < 300
    # Antes, la cuerda corría de 4 a 14 d por debajo del barril en cada paso.
    assert np.linalg.norm(G[:, CENTRO] - G[0, CENTRO], axis=1).max() < 0.1


def test_el_chicote_pasa_por_encima_del_firme_y_despues_por_debajo(guias):
    # Las dos veces que la punta pasa junto al firme en el paso 2, en el orden de la ficha (el chicote: 1O 2U), y su
    # cuerda no sube en un lazo: lo que falta por pasar cuelga por detrás.
    _, B, (tr, _) = guias[2]
    a, b = tr.fases["pasar"]
    lados = []
    for c in tr.guia[a:b + 1]:
        punta, firme = c.G[-1], c.G[:CENTRO]
        d = np.linalg.norm(firme[:, :2] - punta[:2], axis=1)
        if d.min() < 0.3 and punta[2] > 11:
            arriba = bool(punta[2] > firme[int(d.argmin()), 2])
            if not lados or lados[-1] != arriba:
                lados.append(arriba)
        assert c.G[CENTRO:, 2].max() < 14.0
    assert lados == [True, False]


def test_el_anillo_baja_por_el_borde_y_despues_suben_las_puntas(guias):
    _, B, (tr, _) = guias[4]
    G = np.array([c.G for c in tr.guia])
    a, b = tr.fases["bajar"]
    anillo = np.r_[int(18 / B.h):int(28 / B.h), len(B.X) - int(28 / B.h):len(B.X) - int(18 / B.h)]
    z = G[a:b + 1][:, anillo, 2]
    # Baja de la tapa al costado sin subir por el aire ni volver.
    assert z[0].min() > 11 and z[-1].max() < 10 and z.max() < z[0].max() + 0.3
    assert np.diff(z.mean(axis=1)).max() < 0.005
    # Las puntas esperan colgando, y al final suben a la tapa por fuera del anillo.
    assert G[b, [0, -1], 2].max() < 6 and G[-1, [0, -1], 2].min() > 11


def test_la_ficha_termina_con_las_puntas_por_fuera_del_anillo(poses):
    # Gabriel, 22 dic: «Sí, corregirlo». Al bajar el anillo del paso 3, cada punta queda por fuera; dibujadas por
    # dentro, no se llega sin sacarlas y volver a meterlas.
    s, PV, _ = poses
    assert list(s.pasos[-1].secuencia) == ["3O", "4U", "5U", "6O", "4O", "3U", "6U", "5O"]
    X, h = PV[-1].X, PV[-1].h
    lejos = np.hypot(X[:, 0], X[:, 1])
    lado = (X[:, 2] > 5) & (X[:, 2] < 10.5)
    s_ = np.arange(len(X)) * h
    for punta in (s_ < 14, s_ > s_[-1] - 14):
        P = np.flatnonzero(lado & punta)
        otro = np.flatnonzero(lado & ~punta)
        d = np.linalg.norm(X[P][:, None] - X[otro][None], axis=2)
        i, j = np.unravel_index(int(np.where(X[P][:, None, 2] > 9.0, d, np.inf).argmin()), d.shape)
        assert d[i, j] < 1.1 and lejos[P[i]] > lejos[otro[j]] + 0.8


def test_la_malla_ligera_es_la_misma_superficie():
    from nudos.anfitrion import Barril
    from nudos.fisica.contacto import DMIN
    from nudos.fisica.solidos import mallas
    a = cargar("eslinga-de-barril").anfitrion
    (antes,), (ahora,) = mallas(Barril(a), DMIN / 2), mallas(barril.Ligero(a), DMIN / 2)
    assert len(ahora.V) < len(antes.V) / 4
    # Cada anillo de la malla de antes queda sobre el perfil de la nueva.
    _, r, z, _ = Barril(a)._contorno(CANTO_BARRIL - DMIN / 2, paso=0.25)
    Q = np.unique(np.round(np.column_stack([np.hypot(ahora.V[:, 0], ahora.V[:, 1]), ahora.V[:, 2]]), 6), axis=0)
    en = [min(range(len(r)), key=lambda i: np.hypot(r[i] - q[0], z[i] - q[1])) for q in Q]
    en = np.unique(en)
    m = np.r_[0.0, np.cumsum(np.hypot(np.diff(r), np.diff(z)))]
    assert np.abs(np.interp(m, m[en], r[en]) - r).max() < 1e-6 and np.abs(np.interp(m, m[en], z[en]) - z).max() < 1e-6
