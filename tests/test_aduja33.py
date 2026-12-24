"""La escena del adujado en el almacén (`nudos/escenas33/aduja.py`), sin el motor."""
import math

import numpy as np
import pytest

from nudos import lugares as L
from nudos.escenas33 import aduja as A, dibujo as DI, previa as PV, puesto as P

H = 0.2
N = 600


def _mide(X):
    return float(np.linalg.norm(np.diff(X, axis=0), axis=1).sum())


def manojo(n: int = 400) -> np.ndarray:
    """Una aduja de mentira: un seno que sube y baja alrededor de la punta, a z = 220, y el que la abraza, que entra al ojo por
    delante, da la vuelta por detrás, sale por él y deja el chicote colgando por delante."""
    t = np.linspace(0, np.pi, 60)
    arco = np.column_stack([-5 * np.cos(t), 0 * t, 215 + 5 * np.sin(t)])
    entra = np.array([[5.0, 0, 190], [2.5, -3.0, 199], [0, -1.3, 207.4]])
    f = np.linspace(np.pi / 2, -3 * np.pi / 2, 80)
    abraza = np.column_stack([5.2 * np.cos(f), -0.5 + 2.0 * np.sin(f), np.interp(np.abs(f + np.pi / 2), [0, np.pi], [208, 211])])
    sale = np.array([[0, -1.5, 213.5], [-0.5, -4.0, 212.5], [-0.8, -5.0, 209], [-0.8, -5.0, 184]])
    return A.fina(np.vstack([[[-5.0, 0, 180]], arco, entra, abraza, sale]), n)


def test_la_mano_pasa_por_sus_puntos_sin_tirones():
    via = [(0, (0, 0, 0)), (0.4, (0, -2, 4)), (1, (0, -13, 3.6))]
    for h, p in via:
        assert A.por_puntos(via, h) == pytest.approx(p)
    Q = np.array([A.por_puntos(via, t) for t in np.linspace(0, 1, 49)])
    assert np.linalg.norm(np.diff(Q, axis=0), axis=1).max() < 0.8
    assert A.por_puntos(via, 1.3) == pytest.approx(via[-1][1])          # después de la última, ahí se queda


def test_pasar_el_seno_no_alarga_la_cuerda_y_la_aduja_no_se_mueve():
    X = manojo()
    a = 5 + int(np.argmin(np.linalg.norm(X - [0, -1.3, 207.4], axis=1)))
    b = a + 5 + int(np.argmin(np.linalg.norm(X[a + 5:] - [0, 1.5, 211], axis=1)))
    S = A.pasar_el_seno(X, a, b, 40)
    assert len(S) == 40 and all(Y.shape == X.shape and np.isfinite(Y).all() for Y in S)
    assert all(np.allclose(Y[:a], X[:a]) for Y in S)
    assert max(abs(_mide(Y) - _mide(X)) for Y in S) < 0.015 * _mide(X)
    # Va por delante, pasa por encima de la punta y termina detrás.
    punta, medio = X[:a + 1, 2].max(), X[:a + 1, 1].mean()
    frente = [Y[a:][np.argmin(np.abs(Y[a:, 1] - Y[a:, 1].min()))] for Y in S[:12]]
    assert min(q[1] for q in frente) < medio - 4
    assert max(Y[a:, 2].max() for Y in S) > punta + 1.0
    assert S[-1][a:, 1].max() > medio + 4 and S[-1][a:, 2].max() < punta


def test_mas_juntas_mide_de_cuerda_a_cuerda():
    x = np.arange(0, 40, H)
    ida = np.column_stack([x, 0 * x, 0 * x])
    t = np.linspace(-np.pi / 2, np.pi / 2, 60)
    lado = np.column_stack([40 + 0.6 * np.cos(t), 0.6 + 0.6 * np.sin(t), 0 * t])
    for separa in (1.2, 0.7):
        vuelve = np.column_stack([x[::-1], 0 * x + separa, 0 * x])
        X = np.vstack([ida, lado * [1, separa / 1.2, 1], vuelve])
        X = A.parejos(X, int(_mide(X) / H) + 1)
        d, _ = A.mas_juntas(X, H)
        assert d == pytest.approx(separa, abs=0.02) if separa < 1 else d >= 1.0
    assert A.mas_juntas(ida, H)[0] == math.inf                          # sola, no se toca


def test_la_cuerda_fina_pasa_por_la_del_motor():
    t = np.linspace(0, 6 * np.pi, 200)
    X = np.column_stack([5 * np.cos(t), 5 * np.sin(t), 100 - t])
    Y = A.fina(X, 900)
    assert len(Y) == 900
    assert np.ptp(np.linalg.norm(np.diff(Y, axis=0), axis=1)) < 2e-3
    assert max(np.linalg.norm(Y - q, axis=1).min() for q in X) < 0.06
    assert P.quiebre(Y)[0] < P.quiebre(X)[0]


def _sueltas(baja=0.5, junta=2.0, largo=60.0, mueve=0.0):
    """Lo que da `soltar`, de mentira: la cuerda quieta en el gancho, y después en la tierra, en zigzag."""
    x = np.linspace(0, largo / 2, 60)
    alto = lambda z: np.vstack([np.column_stack([x, 0 * x, 0 * x + z]),                     # noqa: E731
                                np.column_stack([largo / 2 + junta / 2 * np.sin(np.linspace(0, np.pi, 12)[1:-1]),
                                                 junta / 2 * (1 - np.cos(np.linspace(0, np.pi, 12)[1:-1])), 0 * x[:10] + z]),
                                np.column_stack([x[::-1], 0 * x + junta, 0 * x + z])])
    X = [alto(200.0)] * 31 + [alto(z) for z in np.linspace(150, baja, 20)] + [alto(baja) + [mueve * k, 0, 0] for k in range(20)]
    return X, {"colgar": (0, 30), "sacar el seno": (30, 40), "deshacer": (40, 45), "caer": (45, 70)}, []


def _pasos():
    X = np.column_stack([np.arange(N) * H, np.zeros(N), np.full(N, 0.5)])
    fases = {"paso 1": (0, 4), "paso 2": (4, 9), "paso 3": (9, 15)}
    return [X.copy() for _ in range(16)], list(np.linspace(40, 119, 16)), fases, []


def test_la_escena_trae_los_pasos_que_se_ven_y_lo_que_sigue():
    e = A.armar(*_pasos(), H, _sueltas())
    assert e.fallas == []
    assert list(e.fases) == ["paso 1", "paso 2", "colgar", "sacar el seno", "deshacer", "caer"]
    assert e.fases["colgar"][0] == e.fases["paso 2"][1] + 1             # el corte
    assert e.fases["caer"][1] == len(e.X) - 1
    assert {len(x) for x in e.X} == {N}
    assert e.X[0][0] == pytest.approx([2.5, -40.0, 0.5])                # en la tierra, delante del perchero
    assert len(e.cuerda(0)) < N and len(e.cuerda(e.fases["colgar"][0])) == N


@pytest.mark.parametrize("mal, dice", [(dict(baja=0.1), "en la tierra"), (dict(junta=0.6), "se atraviesa"),
                                       (dict(mueve=0.5), "no queda quieta")])
def test_las_fallas_de_la_caida(mal, dice):
    assert any(dice in f for f in A.armar(*_pasos(), H, _sueltas(**mal)).fallas)


def test_si_la_cuerda_cambia_de_largo_es_una_falla():
    X, fases, _ = _sueltas()
    X = X[:-1] + [X[-1] * [1.1, 1, 1]]
    assert any("cambia de largo" in f for f in A.armar(*_pasos(), H, (X, fases, [])).fallas)


def test_en_el_almacen_solo_falta_la_aduja_del_medio():
    de = lambda l: next(p for n, _, p in l.nudos if n == "aduja")       # noqa: E731
    todas, quedan = de(L.lugar("almacen")), de(DI.lugar_sin_su_nudo(A.ESCENA, "adujado"))
    assert DI.SIN[A.ESCENA]["adujas"] == (L.ADUJA_FOCO,)
    for c in DI.POR_ADUJA:
        assert quedan[c] == [v for k, v in enumerate(todas[c]) if k != L.ADUJA_FOCO] and len(quedan[c]) == 6
    assert quedan["h"] == todas["h"]


def test_la_escena_esta_en_su_lista_y_en_la_previa():
    from nudos import escenas33 as E, planos as PL
    assert A.ESCENA in E.ESCENAS and A.ESCENA in DI.CHICOTES
    lin = PV.LINEAS[A.ESCENA]
    assert lin["lugar"] == PL.LUGAR[A.ESCENA] == "almacen"
    tomas = PL.TOMAS["almacen"]
    assert {t for _, _, t in lin["fases"]} | set(lin["final"]) <= set(tomas)
    cosas = PV._almacen(np.eye(4)[None])
    assert sum(1 for o in cosas if o["color"] == PV.ESPUMA) == 6        # las otras adujas


def test_al_caer_detras_el_seno_devuelve_la_cuerda_en_un_solo_sentido():
    """La punta del chicote bajaba, subía 5 d en tres cuadros y se frenaba en seco (24 dic): a 1,5 veces se veía el tirón."""
    X = manojo()
    a = 5 + int(np.argmin(np.linalg.norm(X - [0, -1.3, 207.4], axis=1)))
    b = a + 5 + int(np.argmin(np.linalg.norm(X[a + 5:] - [0, 1.5, 211], axis=1)))
    F = 84
    S = A.pasar_el_seno(X, a, b, F)
    z = np.array([Y[-1, 2] for Y in S])[int(math.ceil(A.DEVUELVE * F)) - 1:]
    baja = -np.diff(z)
    assert baja.min() > -0.05                       # no vuelve a subir
    assert baja[-1] < 0.35 * baja.max()             # y llega despacio
