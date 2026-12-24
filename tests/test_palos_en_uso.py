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


def test_solo_los_palos_paralelos_y_el_diagonal_van_aqui(redondo, tripode):
    """El cuadrado no: si fuera de aquí, su error guardado se vencería con este archivo."""
    assert P.va_aqui(redondo) and P.va_aqui(tripode) and P.va_aqui(cargar("amarre-diagonal"))
    assert not any(P.va_aqui(cargar(s)) for s in ("amarre-cuadrado", "eslinga-de-andamio", "simple"))
    assert [s for s in ("amarre-cuadrado", "amarre-diagonal", "amarre-redondo", "amarre-tripode") if P.bien_quieto(cargar(s))] == ["amarre-diagonal"]


def test_los_cuatro_amarres_flojos_se_atan_con_el_motor():
    """Sin `uso`, el video dejaba el hueco pendiente en lugar del error (24 dic)."""
    from nudos import video as V
    for slug in ("amarre-cuadrado", "amarre-diagonal", "amarre-redondo", "amarre-tripode"):
        e = cargar(slug).error
        assert (e.uso, e.variante) == ("empujar", "floja") and e.uso in V.USOS_DEL_MOTOR, slug


def test_el_flojo_se_asienta_antes_del_empujon(monkeypatch):
    """Lo que se asienta no se ve ni se cuenta. Con el motor sustituido: el palo gira 5° al asentarse, y con el empujón, lo que diga `gira`."""
    from nudos.fisica.cuerpos import Movido
    palos, X, visto, gira = cargar("amarre-diagonal").anfitrion, _lejos(), [], 14.0

    def mover(x, cuerpos, cuadros, **k):
        e, = cuerpos[0].empujes
        visto.append((e.desde, e.hasta, cuadros))
        M = np.tile(np.eye(4), (cuadros + 1, 1, 1))
        for i in range(cuadros + 1):
            s = i / P.FPS
            u, a = np.clip((s - e.desde) / (e.hasta - e.desde), 0, 1), min(s / 1.0, 1.0) * 5.0
            c, z = np.cos(np.radians(a + gira * u)), np.sin(np.radians(a + gira * u))
            M[i, :2, :2], M[i, 1, 3] = [[c, -z], [z, c]], 1.1 * u
        return Movido([x + [0, 0, 1e-3 * i] for i in range(cuadros + 1)], [list(M)], [[i] for i in range(cuadros + 1)])
    monkeypatch.setattr(F, "mover", mover)
    monkeypatch.setattr(F, "comprobar", lambda *a, **k: [])
    siempre = F.empujar(X, palos)
    u = P.empujar_asentado(X, palos, 2.0)
    assert visto == [(0.3, 2.0, 156), (2.0, pytest.approx(3.7), 258)] and F.EMPUJA == (0.3, 2.0)
    # Los cuadros y las fases quedan como los de siempre; empiezan 0,3 s antes del empujón, con el palo ya asentado.
    assert u.fases == siempre.fases == {"quieto": (0, 18), "empujar": (18, 120), "soltar": (120, 156)}
    assert len(u.X) == len(u.manos) == len(u.movimientos["palo-arriba"]) == len(siempre.X) == 157
    assert u.X[0][0, 2] == pytest.approx(30 + 0.102) and u.manos[0] == [102]
    assert (u.medidas["cuadros"], u.medidas["segundos"], u.medidas["espera"]) == (157, 2.6, 2.0)
    assert np.allclose(u.movimientos["palo-arriba"][0], u.movimientos["palo-arriba"][18])
    assert (u.medidas["gira_max"], u.medidas["corre_max"], u.fallas) == (14.0, 1.1, [])
    # Con menos de los topes del cuadrado, no se ve; y si el motor se cae, los tiempos del cuadrado quedan como estaban.
    gira = 11.0
    assert "la falla no se ve" in P.empujar_asentado(X, palos, 2.0).fallas[0]
    monkeypatch.setattr(F, "empujar", lambda *a, **k: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        P.empujar_asentado(X, palos, 2.0)
    assert F.EMPUJA == (0.3, 2.0)


@pytest.mark.parametrize("slug, quien", [("amarre-redondo", "falla_del_redondo"), ("amarre-tripode", "falla_del_tripode")])
def test_el_bien_hecho_lleva_el_chicote_del_flojo(slug, quien, monkeypatch):
    """Los dos parten del último paso, y no del apretado, que saca el chicote hacia la mano: parecía que esa era la diferencia (24 dic)."""
    from types import SimpleNamespace

    from nudos import animar
    spec, X = cargar(slug), _lejos()
    monkeypatch.setattr(animar, "poses_atado", lambda m: [SimpleNamespace(X=X + 9, h=0.25), SimpleNamespace(X=X, h=0.25, visible=5.0)])
    monkeypatch.setattr(P, quien, lambda bien, flojo, a: (bien, flojo, a))
    bien, flojo, a = P.falla(spec, SimpleNamespace(spec=spec, apretado=SimpleNamespace(puntos=X + 5)), X + 1)
    assert np.array_equal(bien, X[:21]) and np.array_equal(flojo, X + 1) and a is spec.anfitrion


def test_el_diagonal_bien_hecho_va_quieto_y_con_el_chicote_del_flojo(monkeypatch):
    from types import SimpleNamespace

    from nudos import animar
    spec, X = cargar("amarre-diagonal"), _lejos()
    empujado, dicho = Usado([X] * 157, [[]] * 157, None, {}, [], {"gira_max": 13.0, "corre_max": 1.01}, [], {"palo-arriba": np.ones((157, 4, 4))}), []
    monkeypatch.setattr(P, "empujar_asentado", lambda x, a, espera: dicho.append((len(x), espera)) or empujado)
    monkeypatch.setattr(animar, "poses_atado", lambda m: [SimpleNamespace(X=X + 9, h=0.25), SimpleNamespace(X=X, h=0.25)])
    bien, mal = P.falla(spec, SimpleNamespace(spec=spec, apretado=SimpleNamespace(puntos=X + 5)), X)
    assert mal is empujado and dicho == [(len(X), 2.0)] and bien.fallas == []
    assert len(bien.X) == len(bien.manos) == 61 and all(np.array_equal(x, X) for x in bien.X)
    assert list(bien.movimientos) == ["palo-arriba"] and np.array_equal(bien.movimientos["palo-arriba"], np.tile(np.eye(4), (61, 1, 1)))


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


@pytest.mark.parametrize("cual, usa, falla", [("redondo", "tirar_a_lo_largo", "falla_del_redondo"), ("tripode", "abrir_las_patas", "falla_del_tripode")])
def test_en_el_uso_el_bien_hecho_conserva_su_forma(cual, usa, falla, redondo, tripode, monkeypatch):
    """Solo el bien hecho; el flojo y, después, los demás nudos van con la regla de siempre, aunque el uso falle."""
    from nudos.fisica import atar, cuerpos
    a, regla = {"redondo": redondo, "tripode": tripode}[cual].anfitrion, []

    def uso(X, a, tension=0.0):
        regla.append((tension, cuerpos.ENDEREZAR))
        return Usado([X], [[]], None, {}, [], {"corre_max": 0.0, "resbala_max": 0.0, "sigue": 0.0}, [], {"palo-2": np.eye(4)[None]})
    monkeypatch.setattr(P, usa, uso)
    getattr(P, falla)(_lejos(), _lejos(), a)
    assert regla == [(F.TENSION_AMARRE, np.inf), (0.0, atar.ENDEREZAR)] and cuerpos.ENDEREZAR == atar.ENDEREZAR
    monkeypatch.setattr(P, usa, lambda *a, **k: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        getattr(P, falla)(_lejos(), _lejos(), a)
    assert cuerpos.ENDEREZAR == atar.ENDEREZAR


def test_una_vuelta_doblada_se_endereza_si_no_conserva_su_forma(redondo):
    """Lo que arqueaba las vueltas de arriba: un arco de cuerda, sostenido de las dos puntas, se abre con la regla del motor y casi no con la otra."""
    a = np.linspace(0, np.pi, 41)
    X = np.column_stack([60 + 4 * np.cos(a), 4 * np.sin(a), np.full(41, 0.6)])
    mueve = lambda: float(np.linalg.norm(P.tirar_a_lo_largo(X, redondo.anfitrion, maximo=0.5).X[-1] - X, axis=1).max())   # noqa: E731
    suelta = mueve()
    with P.con_su_forma():
        firme = mueve()
    assert firme < 0.05 and suelta > 3 * firme, (suelta, firme)


def _abierta(p, grados, x=0.0):
    """La matriz de la pata del medio abierta esos grados alrededor del amarre y corrida x a lo largo."""
    a = np.radians(grados)
    M = np.eye(4)
    M[:3, :3] = [[np.cos(a), 0, -np.sin(a)], [0, 1, 0], [np.sin(a), 0, np.cos(a)]]
    O = np.array([0.0, p.ys[1], p.zc])
    M[:3, 3] = O - M[:3, :3] @ O + x * M[:3, 0]
    return M


@pytest.mark.parametrize("grados, x", [(0, 0), (-4, 0), (-53, -6.5), (-60, 3)])
def test_la_pata_que_se_levanta_no_atraviesa_la_mesa(tripode, grados, x):
    """Los pies de afuera no se mueven, la otra punta de la pata del medio se queda a la altura de los palos y el amarre sube entre los dos."""
    p = P._palos(tripode.anfitrion)
    M = _abierta(p, grados, x)
    assert (M @ (p.largo / 2, p.ys[1], p.zc, 1.0))[2] <= p.zc                   # el motor la baja
    T = P.apoyado(p, M)
    assert T[:3, :3] @ T[:3, :3].T == pytest.approx(np.eye(3)) and np.linalg.det(T[:3, :3]) == pytest.approx(1.0)
    for y in (p.ys[0], p.ys[2]):
        assert (T @ (-p.largo / 2, y, p.zc, 1.0))[:3] == pytest.approx([-p.largo / 2, y, p.zc])
    punta, pie, amarre = ((T @ q)[:3] for q in (M @ (p.largo / 2, p.ys[1], p.zc, 1.0), M @ (-p.largo / 2, p.ys[1], p.zc, 1.0), (0.0, p.ys[1], p.zc, 1.0)))
    assert punta[2] == pytest.approx(p.zc)
    if grados:
        assert p.zc < amarre[2] < pie[2]
    else:
        assert np.allclose(T, np.eye(4))
    # Abierta hacia el otro lado, la punta sube sola: no hay nada que apoyar.
    assert np.allclose(P.apoyado(p, _abierta(p, 5)), np.eye(4))


def test_al_apoyarlo_nada_se_deforma(tripode):
    """La cuerda va con los palos: entre ellos, nada cambia."""
    p = P._palos(tripode.anfitrion)
    X = np.random.default_rng(1).normal(size=(50, 3)) * 6
    Ms = np.array([_abierta(p, g) for g in (0, -25, -70)])
    u = P.en_la_mesa(Usado([X, X, X], [[X[0], None]] * 3, None, {}, [], {}, [], {"palo-2": Ms}), tripode.anfitrion)
    assert sorted(u.movimientos) == ["palo-1", "palo-2", "palo-3"] and u.manos[1][1] is None and u.manos[2][0] == pytest.approx(u.X[2][0])
    for i, M in enumerate(Ms):
        T = u.movimientos["palo-1"][i]
        assert (u.X[i] - T[:3, 3]) @ T[:3, :3] == pytest.approx(X) and np.linalg.inv(T) @ u.movimientos["palo-2"][i] == pytest.approx(M)


def test_la_falla_del_tripode_tiene_que_verse(tripode, monkeypatch):
    p = P._palos(tripode.anfitrion)
    hace = {98.0: (30, 0.1, 0.0), 0.0: (65, 1.0, 3.0)}           # cuánto se abre, cuánto resbala y cuánto sigue abriéndose

    def abre(X, a, tension=0.0):
        g, x, sigue = hace[tension]
        return Usado([X], [[]], None, {}, [], {"resbala_max": x, "sigue": sigue}, [], {"palo-2": np.array([_abierta(p, g, x)])})
    monkeypatch.setattr(P, "abrir_las_patas", abre)
    assert [u.fallas for u in P.falla_del_tripode(_lejos(), _lejos(), tripode.anfitrion)] == [[], []]
    hace.update({98.0: (30, 0.1, 4.0), 0.0: (35, 0.3, 0.0)})
    bien, mal = P.falla_del_tripode(_lejos(), _lejos(), tripode.anfitrion)
    assert "no aguanta" in bien.fallas[0] and "la falla no se ve" in mal.fallas[0]


def test_los_palos_para_dibujar(redondo, tripode):
    from nudos import cuerpos_video as C
    assert [c["nombre"] for c in C.cuerpos_de(redondo)] == ["palo-1", "palo-2"] and len(C.cuerpos_de(tripode)) == 3
    assert all([c["nombre"] for c in C.cuerpos_de(cargar(s))] == ["palo-abajo", "palo-arriba"] for s in ("amarre-cuadrado", "amarre-diagonal"))
    M = np.eye(4)
    M[0, 3] = 3.0
    assert C.esquinas(redondo, M, "palo-2")[:, 0].max() == pytest.approx(18.0)
