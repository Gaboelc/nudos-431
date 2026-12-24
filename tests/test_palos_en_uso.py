"""El uso del error en los amarres sobre palos paralelos (nudos/palos_en_uso.py). Las corridas enteras son largas: van con
`python -m nudos prueba-falla`."""
import numpy as np
import pytest

from nudos import fallas as F
from nudos import palos_en_uso as P
from nudos.fisica.usar import Usado
from nudos.spec import cargar


@pytest.fixture(scope="module")
def redondo():
    return cargar("amarre-redondo")


@pytest.fixture(scope="module")
def tripode():
    return cargar("amarre-tripode")


def _lejos():
    """Una cuerda que no toca ningún palo."""
    return np.column_stack([np.linspace(60, 70, 41), np.zeros(41), np.full(41, 30.0)])


def test_solo_los_palos_paralelos_van_aqui(redondo, tripode):
    assert P.va_aqui(redondo) and P.va_aqui(tripode)
    assert not any(P.va_aqui(cargar(s)) for s in ("amarre-cuadrado", "amarre-diagonal", "eslinga-de-andamio", "simple"))


def test_tirar_de_un_palo_sin_amarre(redondo, monkeypatch):
    """Sin nada que lo sostenga, la mano lleva el palo de atrás a lo largo, y no se corre de costado ni gira."""
    monkeypatch.setattr(F, "EMPUJA", (0.05, 0.4))
    u = P.tirar_a_lo_largo(_lejos(), redondo.anfitrion, maximo=0.5)
    M = u.movimientos["palo-2"][-1]
    assert u.fallas == [] and len(u.X) == 31 and u.fases == {"quieto": (0, 3), "empujar": (3, 24), "soltar": (24, 30)}
    assert 0.5 < M[0, 3] < F.RECORRIDO_EMPUJE + 4.0 and M[1:3, 3] == pytest.approx(0.0, abs=1e-6)
    assert u.medidas["corre_max"] == pytest.approx(M[0, 3], abs=0.05) and u.medidas["gira_max"] == pytest.approx(0.0, abs=1e-3)


def test_abrir_las_patas_sin_amarre(tripode, monkeypatch):
    """Sin amarre, la pata del medio se abre; las de afuera quedan quietas."""
    monkeypatch.setattr(F, "EMPUJA", (0.05, 0.4))
    u = P.abrir_las_patas(_lejos(), tripode.anfitrion, maximo=0.5)
    assert u.fallas == [] and list(u.movimientos) == ["palo-2"] and u.medidas["abre_max"] > 1.0


def test_lo_atado_va_tenso(redondo):
    """La tensión acorta lo que está junto a los palos, y nada de lo que sale lejos del amarre."""
    p = P._palos(redondo.anfitrion)
    X = np.column_stack([np.linspace(0, 30, 61), np.full(61, p.ys[0]), np.full(61, p.zc + p.rb)])
    corto = P.tensos(X, p, 98.0) / np.linalg.norm(np.diff(X, axis=0), axis=1)
    assert np.all(corto[:23] < 1.0) and np.all(corto[25:] == 1.0) and np.all(P.tensos(X, p, 0.0) == pytest.approx(0.5))


def test_la_falla_del_redondo_tiene_que_verse(redondo, monkeypatch):
    corre = {98.0: 0.05, 0.0: 5.0}
    monkeypatch.setattr(P, "tirar_a_lo_largo", lambda X, a, tension=0.0: Usado([X], [], None, {}, [], {"corre_max": corre[tension]}, [], {}))
    assert [u.fallas for u in P.falla_del_redondo(_lejos(), _lejos(), redondo.anfitrion)] == [[], []]
    corre.update({98.0: 1.0, 0.0: 1.0})
    bien, mal = P.falla_del_redondo(_lejos(), _lejos(), redondo.anfitrion)
    assert "se corre con el tirón" in bien.fallas[0] and "la falla no se ve" in mal.fallas[0]


def _abierta(p, grados, x=0.0):
    """La matriz de la pata del medio abierta esos grados alrededor del amarre y corrida x a lo largo."""
    a = np.radians(grados)
    M = np.eye(4)
    M[:3, :3] = [[np.cos(a), 0, -np.sin(a)], [0, 1, 0], [np.sin(a), 0, np.cos(a)]]
    O = np.array([0.0, p.ys[1], p.zc])
    M[:3, 3] = O - M[:3, :3] @ O + x * M[:3, 0]
    return M


@pytest.mark.parametrize("grados", [0, 30, 60, -60])
def test_el_tripode_se_para(tripode, grados):
    """Con los pies en la mesa, el amarre arriba, y las patas abiertas hacia los dos lados."""
    p = P._palos(tripode.anfitrion)
    M = _abierta(p, grados)
    T = P.de_pie(p, M)
    assert T[:3, :3] @ T[:3, :3].T == pytest.approx(np.eye(3)) and np.linalg.det(T[:3, :3]) == pytest.approx(1.0)
    pie = lambda y, N: (T @ N @ (-p.largo / 2, y, p.zc, 1.0))[:3]   # noqa: E731
    pies = np.array([pie(p.ys[0], np.eye(4)), pie(p.ys[1], M), pie(p.ys[2], np.eye(4))])
    assert pies[:, 2] == pytest.approx(p.radio, abs=1e-9) and pies[0, 0] == pytest.approx(pies[2, 0]) == pytest.approx(-pies[1, 0])
    assert (T @ (0.0, p.ys[1], p.zc, 1.0))[:3] == pytest.approx([0, 0, p.radio + p.largo / 2 * np.cos(np.radians(grados / 2))])


def test_al_pararlo_nada_se_deforma(tripode):
    """La cuerda va con los palos: entre ellos, nada cambia; y al abrirse las patas, el amarre baja."""
    p = P._palos(tripode.anfitrion)
    X = np.random.default_rng(1).normal(size=(50, 3)) * 6
    Ms = np.array([_abierta(p, g) for g in (0, 25, 70)])
    u = P.parado(Usado([X, X, X], [[X[0], None]] * 3, None, {}, [], {}, [], {"palo-2": Ms}), tripode.anfitrion)
    assert sorted(u.movimientos) == ["palo-1", "palo-2", "palo-3"] and u.manos[1][1] is None and u.manos[2][0] == pytest.approx(u.X[2][0])
    for i, M in enumerate(Ms):
        T = u.movimientos["palo-1"][i]
        assert (u.X[i] - T[:3, 3]) @ T[:3, :3] == pytest.approx(X) and np.linalg.inv(T) @ u.movimientos["palo-2"][i] == pytest.approx(M)
    assert u.medidas["alto"] == pytest.approx(p.radio + p.largo / 2 * np.cos(np.radians(35)), abs=0.01)


def test_la_falla_del_tripode_tiene_que_verse(tripode, monkeypatch):
    p = P._palos(tripode.anfitrion)
    hace = {98.0: (30, 0.1, 0.0), 0.0: (65, 1.0, 3.0)}           # cuánto se abre, cuánto resbala y cuánto sigue abriéndose

    def abre(X, a, tension=0.0):
        g, x, sigue = hace[tension]
        return Usado([X], [[]], None, {}, [], {"resbala_max": x, "sigue": sigue}, [], {"palo-2": np.array([_abierta(p, g, x)])})
    monkeypatch.setattr(P, "abrir_las_patas", abre)
    assert [u.fallas for u in P.falla_del_tripode(_lejos(), _lejos(), tripode.anfitrion)] == [[], []]
    hace.update({98.0: (30, 0.1, 4.0), 0.0: (35, 1.0, 0.0)})
    bien, mal = P.falla_del_tripode(_lejos(), _lejos(), tripode.anfitrion)
    assert "no aguanta" in bien.fallas[0] and "la falla no se ve" in mal.fallas[0]


def test_los_palos_para_dibujar(redondo, tripode):
    from nudos import cuerpos_video as C
    assert [c["nombre"] for c in C.cuerpos_de(redondo)] == ["palo-1", "palo-2"] and len(C.cuerpos_de(tripode)) == 3
    assert [c["nombre"] for c in C.cuerpos_de(cargar("amarre-cuadrado"))] == ["palo-abajo", "palo-arriba"]
    M = np.eye(4)
    M[0, 3] = 3.0
    assert C.esquinas(redondo, M, "palo-2")[:, 0].max() == pytest.approx(18.0)
