"""El balde del arroyo (nudos/escenas33/eslinga.py): la eslinga de barril en el balde lleno, unida encima con un as de guía, que lo
sube al puente. Sin el motor: con los últimos cuadros de los dos atados (`tests/datos/eslinga-apretada.npz`)."""
from pathlib import Path

import numpy as np
import pytest

from nudos import lugares as L, planos as PL
from nudos.escenas33 import ESCENAS, eslinga as E, puesto as P, tronco as T

DATOS = Path(__file__).parent / "datos"
Z = np.array([0.0, 0.0, 1.0])
CENTRO = np.asarray(L.BALDE_ARROYO, float)


def _cuadros(ks, Xs) -> list:
    """Los cuadros de un atado, con los que no se guardaron entre sus dos vecinos."""
    out = []
    for k in range(int(ks[-1]) + 1):
        i = int(np.clip(np.searchsorted(ks, k), 1, len(ks) - 1))
        f = float(np.clip((k - ks[i - 1]) / (ks[i] - ks[i - 1]), 0.0, 1.0))
        out.append(((1 - f) * Xs[i - 1] + f * Xs[i]) if 0 < f < 1 else Xs[i - 1 + int(f)])
    return out


@pytest.fixture(scope="module")
def atados():
    d = np.load(DATOS / "eslinga-apretada.npz")
    return _cuadros(d["ke"], d["E"].astype(float)), _cuadros(d["kg"], d["G"].astype(float))


@pytest.fixture(scope="module")
def balde():
    l = L.lugar("arroyo")
    return l.objeto("balde").datos, l.objeto("balde-asa").datos


@pytest.fixture(scope="module")
def tope():
    return E.Palo(L.lugar("arroyo").objeto("palo-balde").datos, CENTRO)


def _a_los_palos(X) -> float:
    """Lo más cerca que pasa la cuerda X (su eje) de la madera del palo de donde cuelga y de sus dos ramitas."""
    l, out = L.lugar("arroyo"), []
    for d in (l.objeto(o).datos for o in ("palo-balde", "ramita-1", "ramita-2")):
        a, b = np.asarray(d["a"]), np.asarray(d["b"])
        t = np.clip((X - a) @ (b - a) / ((b - a) @ (b - a)), 0.0, 1.0)
        out.append(np.linalg.norm(X - a - t[:, None] * (b - a), axis=1).min() - d["r"])
    return min(out)


@pytest.fixture(scope="module")
def escena(atados, balde, tope):
    """La escena, corta: con el anillo ya abajo y el as de guía ya hecho, las manos suben las puntas, se tensa y sube."""
    from unittest import mock
    a, b, m = E.Atada.ABAJO, E.Atada.SUBIDO, 60
    ata = [(a, a, 18.0, 0.0)] * 3
    ata += [(a + (b - a) * i / m, a, 18.0, float(P.suave(i / m))) for i in range(1, m + 1)]
    ata += [(b, a + (b - a) * i / m, 18.0 + 1532.0 * i / m, 1.0) for i in range(1, m + 1)]
    fases = {"paso 1": (0, 0), "paso 2": (0, 1), "paso 3": (1, 2), "paso 4": (2, 3)}
    with mock.patch.multiple(E, pasos=lambda *_: ata, TENSA_S=1.0, DESPEGA=(25.0, 0.3, 0.1), LLEGA=(62.0, 0.4)):
        return E.armar(atados[0], fases, [], atados[1], {"apretar": (1550, 1640)}, *balde, tope)


def test_esta_en_ESCENAS_con_las_fases_que_piden_sus_planos(escena):
    assert E.ESCENA in ESCENAS
    planos = list(PL.PLANOS[E.ESCENA]) + [p for r in PL.REEL[E.ESCENA] for p in r]
    for m in (m for p in planos for m in p.motor):
        assert PL.fase({"fases": escena.fases}, m.de) is not None, m.de
    a = [escena.fases[f] for f in ("paso 4", "tensar", "despegar", "subir")]
    assert a[0][1] + 1 == a[1][0] and a[1][1] == a[2][0] and a[2][1] == a[3][0] and a[3][1] == len(escena.X) - 1


def test_tensa_no_dobla_de_mas_ni_se_encima(escena):
    t0 = escena.fases["tensar"][0]
    for k in (t0, len(escena.X) - 1):
        X = np.asarray(escena.X[k], float)
        assert P.quiebre(X)[0] < 25.0
        assert T.entre_cuerdas(X, E.H) > T.CERCA


def test_la_cuerda_mide_siempre_lo_mismo(escena):
    for X in escena.X[::20]:
        paso = np.linalg.norm(np.diff(X, axis=0), axis=1)
        assert len(X) == len(escena.X[0]) and paso.max() < E.H + 1e-3 and paso.mean() > E.H - 0.002


def test_el_balde_y_todo_lo_que_cuelga_del_palo_suben_juntos(escena, tope):
    d, s = escena.fases["despegar"][0], escena.movimientos["balde"][:, 2, 3]
    assert np.all(np.diff(s) >= 0) and s[d] == 0.0 and s[-1] == pytest.approx(E.LLEGA[0])
    X0, X1 = np.asarray(escena.X[d], float), np.asarray(escena.X[-1], float)
    abajo = slice(1 + np.argmin(np.linalg.norm(X0 - [*CENTRO, L.BALDE_SOBRE + L.BALDE[5][1] + E.BOCA + 8.0], axis=1)), None)
    assert np.abs(X1[abajo] - s[-1] * Z - X0[abajo]).max() < 0.1
    # El fondo queda por encima del piso del puente, y el as de guía, debajo del palo.
    assert L.BALDE_SOBRE + s[-1] > tope.PISO + 10.0
    assert L.BALDE_SOBRE + L.BALDE[5][1] + E.BOCA + s[-1] + 8.0 < tope.Z - tope.R


def test_la_cuerda_no_entra_en_el_balde_ni_en_la_tierra_ni_en_el_palo(escena):
    for k in range(0, len(escena.X), 15):
        X, s = np.asarray(escena.X[k], float), escena.movimientos["balde"][k, 2, 3]
        assert X[:, 2].min() > T.SUELO - 0.02
        Y = X - s * Z
        assert np.linalg.norm(L.fuera_del_balde(Y, CENTRO, 0.5) - Y, axis=1).max() < 0.12
        assert _a_los_palos(X) > 0.5


def test_el_asa_queda_caida_hacia_atras_apoyada_en_el_borde_y_sin_tocar_la_cuerda(balde, escena):
    d, asa = balde
    A = P.en_el_mundo(E.del_asa(d), np.asarray(asa["puntos"], float))
    v = A - np.asarray(d["en"], float)
    medio = v[len(v) // 2]
    assert medio[1] > 17.0 and 0 < medio[2] - d["z_oreja"] < 2.0            # atrás (+y), y casi a la altura de donde gira
    assert np.linalg.norm(L.fuera_del_balde(A, CENTRO, float(asa["r"])) - A, axis=1).max() < 0.05
    X = np.asarray(escena.X[escena.fases["tensar"][1]], float)
    assert np.linalg.norm(X[:, None] - A[None], axis=2).min() > 0.5 + float(asa["r"]) - 0.1


def test_el_balde_de_la_escena_lleva_el_anillo_como_el_de_su_lugar(atados):
    """La copia quieta que aprobó Gabriel y el atado, llevados al balde: el anillo, a la misma altura y del mismo largo."""
    X = atados[0][-1]
    Y, a, b = E.Puesta(atados[0], E.Balde(CENTRO, E.GIRO)).en(len(atados[0]) - 1)
    Q = L.eslinga_en_el_balde(X, CENTRO, E.GIRO)
    anillo = (X[:, 2] > 7.0) & (X[:, 2] < 9.5) & (np.arange(len(X)) > 60) & (np.arange(len(X)) < 390)
    assert anillo.sum() > 100
    from scipy.spatial import cKDTree
    assert cKDTree(Q).query(Y[anillo])[0].max() < 0.4


def test_lo_que_pasa_por_encima_de_la_tapa_pasa_por_encima_de_la_boca():
    B = E.Balde(CENTRO, 0.0)
    tapa = float(B.b[2].max())
    q = B.llevar(np.array([[0.0, 0.0, tapa + 0.5], [3.0, 0.0, tapa + 1.5]]))
    boca = float(B.k[2].max())
    assert boca == pytest.approx(L.BALDE_SOBRE + L.BALDE[5][1], abs=0.6)
    assert q[:, 2] == pytest.approx([boca + 0.5, boca + 1.5], abs=0.05)
    assert np.hypot(*(q[1, :2] - CENTRO)) == pytest.approx(3.0 * B.krl.max() / 6.0, rel=0.1)
    assert np.all(np.diff(B.altura(np.arange(0.5, 14.0, 0.1))) > 0)


def test_la_cuerda_floja_no_se_estira_y_se_apoya():
    p, q = np.array([*CENTRO, 0.0]) + [19.0, 0.0, 20.0], np.array([*CENTRO, 0.0]) + [40.0, 0.0, 10.0]
    c = E.Cadena(np.linspace(p, q, 50), CENTRO)
    for i in range(120):
        X = c.cuadro(p, -Z, q, Z, 24.0 + 22.0 * min(i / 60, 1.0))
    assert P.largo(X) == pytest.approx(46.0, abs=0.1)
    assert X[:, 2].min() == pytest.approx(T.SUELO, abs=0.05)
    assert np.linalg.norm(L.fuera_del_balde(X, CENTRO, 0.5) - X, axis=1).max() < 0.05


def test_la_cuerda_llega_al_palo_y_baja_del_otro_lado_entre_las_dos_ramitas(tope):
    q = np.array([*CENTRO, 70.0])
    C = T.parejos(tope.cuerda(q, 300.0), 1500)
    assert C[0] == pytest.approx(q)
    assert _a_los_palos(C) > 0.5
    assert C[-1, 2] == pytest.approx(tope.PISO) and P.largo(C) == pytest.approx(300.0, abs=0.6)
    # Sube derecho del balde al palo.
    assert np.abs(C[C[:, 2].argmax(), :2] - CENTRO).max() < 4.0 and tope.donde(q)[:2] == pytest.approx(CENTRO, abs=0.1)


def test_parejo_arranca_y_se_detiene_sin_tirones():
    u = np.linspace(0, 1, 201)
    v = np.diff([E._parejo(x) for x in u])
    assert E._parejo(0) == 0 and E._parejo(1) == pytest.approx(1.0) and v.min() >= 0
    assert np.abs(np.diff(v)).max() < 0.0003 and v[0] < 0.1 * v.max() and v[-1] < 0.1 * v.max()


@pytest.mark.parametrize("asp, area", [(16 / 9, None), (9 / 16, (0.05, 0.22, 0.95, 0.62))])
def test_en_el_aire_el_as_de_guia_no_queda_pegado_al_borde(escena, asp, area):
    """Con el balde quieto en el aire se ven el as de guía entero, con aire encima, y el medio cote (Gabriel, 24 dic)."""
    from nudos.lado import proyectar
    X = np.asarray(escena.X[escena.fases["despegar"][1]], float)
    toma = PL.tomas(L.lugar("arroyo"), None, asp, area)["balde-aire"]
    # Lo más alto del nudo: hasta donde, junto a la cuerda que sube, pasan más pedazos que ella.
    eje = X[np.argmax(X[:, 2])][:1]
    cerca = np.abs(X[:, 0] - eje) < 4.0
    alturas = [z for z in np.arange(60.0, 130.0, 0.25)
               if (cerca[:-1] & ((X[:-1, 2] - z) * (X[1:, 2] - z) < 0)).sum() >= 3]
    arriba = np.array([[eje[0], X[np.argmax(X[:, 2])][1] - 2.5, max(alturas)]])
    assert proyectar(toma, arriba, (1.0, 1.0))[0, 1] > 0.08
    anillo = np.array([[CENTRO[0], CENTRO[1] - 14.0, escena.movimientos["balde"][escena.fases["despegar"][1]][2, 3] + 25.0]])
    assert proyectar(toma, anillo, (1.0, 1.0))[0, 1] < 0.95
