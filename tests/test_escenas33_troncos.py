"""Los troncos de la leña en «En la práctica» (nudos/escenas33): la pieza común (`tronco`) y las escenas del tronco disparejo, del
tronco entre varios y del tronco levantado. Sin el motor: los cuadros del atado son todos el nudo ya apretado, guardado en `tests/datos`."""
from pathlib import Path

import numpy as np
import pytest

from nudos import lugares as L
from nudos import planos as PL
from nudos.escenas33 import ESCENAS, arnes as A, disparejo as D, espanol as E, puesto as P, tronco as T

DATOS = Path(__file__).parent / "datos"
TRONCO = {"a": [0.0, -60.0, 8.0], "b": [0.0, 60.0, 4.5], "r": [7.5, 4.0]}


@pytest.fixture(scope="module")
def lena():
    return L.lugar("lena")


# --------------------------------------------------------------------------
# La pieza común
# --------------------------------------------------------------------------
def test_el_lomo_dobla_la_mesa_sin_acercar_la_cuerda_ni_meterla_en_nada():
    lomo = T.Lomo(TRONCO, (0.0, 0.0), (1.0, 0.0, 0.0))
    v = np.arange(-80.0, 80.0, 0.25)
    for q in (-70.0, -55.0, 0.0, 40.0, 58.0, 75.0):
        X = lomo.poner(np.full(len(v), q), v, np.full(len(v), T.SUELO))
        paso = np.linalg.norm(np.diff(X, axis=0), axis=1)
        assert abs(paso - 0.25).max() < 0.03 if abs(q) < 60 else paso.max() < 0.35
        assert X[:, 2].min() > T.SUELO - 1e-6
        assert T.al_tronco(X, TRONCO) > 0.45
        assert P.quiebre(X)[0] < 8.0


def test_lo_que_va_encima_en_la_ficha_va_por_afuera_en_el_tronco():
    lomo = T.Lomo(TRONCO, (0.0, 0.0), (1.0, 0.0, 0.0))
    v = np.linspace(-20.0, 20.0, 81)
    abajo, encima = (lomo.poner(np.zeros(81), v, np.full(81, z)) for z in (0.5, 1.5))
    assert np.linalg.norm(encima - abajo, axis=1) == pytest.approx(np.ones(81), abs=1e-6)


def test_estira_corre_cada_parte_entera_y_nunca_junta():
    e = T.Estira([(6.0, 6.0, 0.0), (12.0, np.inf, 30.0)], [(6.0, 6.0, 0.0), (9.0, 14.0, 5.0), (20.0, np.inf, 40.0)])
    q = np.linspace(-40.0, 40.0, 4001)
    c = e(q)
    assert (np.diff(c) >= np.diff(q) - 1e-9).all()
    adentro = np.abs(q) <= 6.0
    assert np.array_equal(c[adentro], q[adentro])
    assert c[(q >= 9.0) & (q <= 14.0)] == pytest.approx(q[(q >= 9.0) & (q <= 14.0)] + 5.0)
    assert c[q <= -12.0] == pytest.approx(q[q <= -12.0] - 30.0)


def test_el_ritmo_no_lleva_la_cuerda_mas_aprisa_que_una_mano():
    mide = lambda k: 4.0 if 100 <= k < 140 else 0.2                       # noqa: E731
    ks = T.ritmo(mide, 300, lleva=60.0, aprisa=3.0)
    assert ks[0] == 0 and ks[-1] == 299 and (np.diff(ks) > 0).all()
    aprisa = (ks[:-1] >= 110) & (ks[:-1] < 130)                           # lejos de los cambios, que van repartidos
    assert 4.0 * P.FPS * np.diff(ks)[aprisa].max() < 66.0
    assert np.diff(ks).max() < 3.0 * 1.05


def test_la_gaza_abraza_el_tronco_y_sus_patas_salen_sin_esquinas():
    lomo = T.Lomo(TRONCO, (0.0, 0.0), (1.0, 0.0, 0.0))
    nudo = np.array([26.0, 0.0, 6.0])
    A = T.aro(lomo, 15.0, nudo)
    s = (A - lomo.a) @ lomo.w
    C, r = lomo.eje(np.array([15.0]))
    assert s == pytest.approx(np.full(len(A), 15.0))
    assert np.linalg.norm(A - C, axis=1) == pytest.approx(np.full(len(A), r[0] + 0.5))
    p, tp = nudo + [0.0, -3.0, 0.0], np.array([0.0, -1.0, 0.0])
    tensa = T.pata(p, tp, A[0], A[0] - A[1])
    floja = T.pata(p, tp, A[0], A[0] - A[1], largo=P.largo(tensa) + 2.0, comba=(1.0, 0.0, 0.0))
    assert P.largo(floja) == pytest.approx(P.largo(tensa) + 2.0, abs=0.01)
    for C_ in (tensa, floja):
        assert P.quiebre(T.desde(C_, 0.0, 0.25, 0, int(P.largo(C_) / 0.25) - 1))[0] < 12.0
    with pytest.raises(ValueError):
        T.pata(p, tp, A[0], A[0] - A[1], largo=P.largo(tensa) - 3.0)


def test_juntas_ve_la_cuerda_pegada_a_otra_metida_en_el_tronco_y_en_la_tierra():
    x = np.arange(-30.0, 30.0, 0.25)
    sana = np.column_stack([x, np.zeros_like(x), np.full_like(x, 20.0)])
    vuelta = np.vstack([sana, sana[::-1] + [0.0, 0.0, 1.2]])
    assert T.juntas([vuelta], 0.25, TRONCO)[0] == []
    pegada = np.vstack([sana, sana[::-1] + [0.0, 0.0, 0.6]])
    assert len(T.juntas([pegada], 0.25, TRONCO)[0]) == 1
    fallas, peor = T.juntas([sana, sana - [0.0, 0.0, 19.8]], 0.25, TRONCO)
    assert len(fallas) == 2 and peor["tronco"][1] == peor["tierra"][1] == 1
    # Con el tronco corrido, la misma cuerda ya no lo toca.
    M = np.eye(4)
    M[1, 3] = 90.0
    assert T.al_tronco(sana - [0.0, 0.0, 15.0], TRONCO, M) > 0.5 > T.al_tronco(sana - [0.0, 0.0, 15.0], TRONCO)


# --------------------------------------------------------------------------
# La silla de bombero en el tronco disparejo
# --------------------------------------------------------------------------
@pytest.fixture(scope="module")
def silla(lena):
    """La silla ya apretada en todos los cuadros: lo que se prueba es lo que la escena le hace."""
    X = np.load(DATOS / "silla-apretada.npz")["X"].astype(float)
    fases = {f"paso {k}": (2 * k - 2, 2 * k) for k in range(1, 8)}
    toma = PL.tomas(lena, None, 16 / 9)["silla-cerca"]
    return D.armar([X] * 15, fases, [], lena.objeto(D.ESCENA).datos, (0.0, 1.0, 0.0), (toma["pos"], toma["target"]))


def test_el_disparejo_esta_en_ESCENAS_con_las_fases_que_piden_sus_planos(silla):
    assert D.ESCENA in ESCENAS
    planos = list(PL.PLANOS[D.ESCENA]) + [p for r in PL.REEL[D.ESCENA] for p in r]
    for m in (m for p in planos for m in p.motor):
        assert PL.fase({"fases": silla.fases}, m.de) is not None, m.de
    a = [silla.fases[f] for f in ("paso 5", "ajustar", "paso 6", "paso 7", "arrastrar")]
    assert [x[1] for x in a[:3]] == [x[0] for x in a[1:4]]
    assert a[4] == (a[3][1] + 1, len(silla.X) - 1)


def test_el_disparejo_no_tiene_fallas(silla):
    assert silla.fallas == []


def test_cada_gaza_crece_hasta_la_punta_de_su_tronco_y_mide_lo_mismo_al_arrastrar(silla, lena):
    d = lena.objeto(D.ESCENA).datos
    a, b = np.asarray(d["a"]), np.asarray(d["b"])
    L_ = float(np.linalg.norm(b - a))
    w = (b - a) / L_
    antes, despues = silla.X[silla.fases["paso 7"][1]], silla.X[silla.fases["arrastrar"][0]]
    s = (antes - a) @ w
    encima = np.abs(antes[:, 1] - a[1]) < 6.0
    assert -8.0 < s[encima].min() < D.DE_LA_PUNTA and L_ - D.DE_LA_PUNTA < s[encima].max() < L_ + 8.0
    s = (despues - a) @ w
    for q in (D.DE_LA_PUNTA, L_ - D.DE_LA_PUNTA):                  # abrazan el tronco, por detrás y por debajo
        X = despues[np.abs(s - q) < 0.3]
        assert X[:, 1].min() < a[1] - 5.0 and X[:, 1].max() > a[1]
    grande, chica = max(silla.medidas["gazas"]), min(silla.medidas["gazas"])
    assert grande > chica + 5.0


def test_el_tronco_avanza_con_la_cuerda_ya_tensa_y_su_camara_sigue_al_nudo(silla):
    i0, i1 = silla.fases["arrastrar"]
    y = silla.movimientos[D.ESCENA][:, 1, 3]
    assert (y[:i0 + 1] == 0).all() and y[i1] == pytest.approx(D.AVANZA) and (np.diff(y) >= 0).all()
    k = i0 + int(np.argmax(y[i0:] > 5.0))
    corre = silla.X[i1] - silla.X[k] - [0.0, y[i1] - y[k], 0.0]
    assert np.abs(corre).max() < 1e-3                                     # ya tensa, la silla no cambia de forma
    cam = silla.datos["sigue"]["silla-cerca"]
    assert len(cam) == len(silla.X) and np.abs(cam[i1, [1, 4]] - cam[k, [1, 4]] - (y[i1] - y[k])).max() < 1e-6


# --------------------------------------------------------------------------
# El tronco entre varios
# --------------------------------------------------------------------------
@pytest.fixture(scope="module")
def apretado():
    with np.load(DATOS / "arnes-apretado.npz") as z:
        return np.asarray(z["X"], float), (np.asarray(z["braza"], float), float(z["r"]))


@pytest.fixture(scope="module")
def tres(lena, apretado):
    """El arnés ya apretado en todos los cuadros: lo que se prueba es lo que la escena le hace."""
    X, braza = apretado
    p = next(q for _, slug, q in lena.nudos if slug == "arnes-de-hombre")
    toma = PL.tomas(lena, None, 16 / 9)["arnes-cerca"]
    return A.armar([X] * 101, {"paso 1": (0, 5), "paso 4": (5, 10), "paso 5": (10, 90)}, [], lena.objeto(p["tronco"]).datos, braza, p["arneses"],
                   (toma["pos"], toma["target"]))


def test_la_vuelta_de_braza_abraza_el_tronco_y_sale_por_arriba(lena, apretado):
    d = lena.objeto(A.TRONCO).datos
    W = A.cabo(apretado[1], d)
    assert T.al_tronco(W, d) > 0.45 and T.entre_cuerdas(W, A.H) > T.CERCA and P.quiebre(W)[0] < P.QUIEBRE
    x, z = W[:, 0] - d["a"][0], W[:, 2] - d["a"][2]
    assert min(-x.min(), x.max(), -z.min(), z.max()) > d["r"][0]              # le da toda la vuelta
    # Y el firme pasa la testa por arriba, sobre la corteza.
    assert W[-1, 1] < d["a"][1] and np.hypot(x[-1], z[-1]) > d["r"][0] + 0.45 and z[-1] > 0.9 * d["r"][0]


def test_la_gaza_sale_sin_mover_el_nudo(apretado):
    X = apretado[0]
    Y = A.sacada(X, 40.0, A.SUBE)
    quieto = X[:, 0] > A.GAZA
    assert np.abs(X[quieto][:, None] - Y).sum(axis=2).min(axis=1).max() < 1e-9
    assert X[:, 0].min() - Y[:, 0].min() == pytest.approx(40.0 * np.cos(A.SUBE), abs=1e-6)
    Y = T.desde(Y, 0.0, A.H, 0, int(P.largo(Y) / A.H) - 1)
    assert T.entre_cuerdas(Y, A.H) > T.CERCA and P.quiebre(Y)[0] < P.QUIEBRE


def test_el_arnes_esta_en_ESCENAS_con_las_fases_que_piden_sus_planos(tres):
    assert "tronco-entre-varios" in ESCENAS
    planos = list(PL.PLANOS["tronco-entre-varios"]) + [p for r in PL.REEL["tronco-entre-varios"] for p in r]
    for m in (m for p in planos for m in p.motor):
        assert PL.fase({"fases": tres.fases}, m.de) is not None, m.de
    fin = 0
    for f in ("paso 5", "apretar", "arrastrar"):
        assert tres.fases[f][0] >= fin and tres.fases[f][1] > tres.fases[f][0]
        fin = tres.fases[f][1]
    assert fin == len(tres.X) - 1 and len({len(x) for x in tres.X}) == 1


def test_la_cuerda_del_otro_lado_no_sigue_un_bajon_de_la_mano():
    """A cuatro veces la velocidad, el bajón de medio segundo era un tirón (la previa, 26 dic). Lo que baja y se queda, igual."""
    z = np.full(400, 0.5)
    z[100:140] -= 0.9 * np.sin(np.linspace(0.0, np.pi, 40))                 # baja y vuelve en 0,7 s
    z[200:240] -= 0.2 * np.sin(np.linspace(0.0, np.pi, 40))                 # apenas
    z[300:] = -0.4                                                          # baja y se queda
    t = np.column_stack([-np.sqrt(1 - z ** 2), 0 * z, z])
    s = A.sin_bajones(t)
    assert np.linalg.norm(s, axis=1) == pytest.approx(1.0) and s[100:140, 2].min() > 0.45
    assert (s[:100] == t[:100]).all() and (s[140:] == t[140:]).all()
    p = np.array([132.8, -280.0, 1.4])
    alto = lambda s: np.ptp([A.del_otro_lado(p, *x)[:, 2].max() for x in zip(t[95:145:5], s[95:145:5])])    # noqa: E731
    assert alto(t) > 2.5 and alto(s) < 0.4 * alto(t)


def test_el_arnes_no_tiene_fallas(tres):
    assert tres.fallas == []


def test_las_tres_gazas_tiran_del_tronco_con_la_cuerda_tensa(tres):
    i0, i1 = tres.fases["arrastrar"]
    y = tres.movimientos[A.TRONCO][:, 1, 3]
    assert (y[:i0 + 1] == 0).all() and y[i1] == pytest.approx(-A.AVANZA) and (np.diff(y) <= 0).all()
    k = i0 + int(np.argmax(y[i0:] < -5.0))
    va = [0.0, y[i1] - y[k], 0.0]
    for nombre in ("arnes-2", "arnes-3"):
        c = tres.cuerdas[nombre]
        assert c["desde"] == i0 and len(c["pos"]) == len(tres.X) - i0
        assert np.abs(c["pos"][-1] - c["pos"][k - i0] - va).max() < 1e-3      # ya tensa, no cambia de forma
    assert np.abs(tres.X[i1] - tres.X[k] - va).max() < 1e-3
    # Cada cuerda sigue donde termina la anterior, y las tres van seguidas hacia donde se tira.
    X, dos, tercera = tres.X[i1], tres.cuerdas["arnes-2"]["pos"][-1], tres.cuerdas["arnes-3"]["pos"][-1]
    assert np.linalg.norm(X[-1] - dos[0]) < 0.06 and np.linalg.norm(dos[-1] - tercera[0]) < 0.06
    assert X[-1, 1] > dos[-1, 1] > tercera[:, 1].min()
    cam = tres.datos["sigue"]["arnes-cerca"]
    assert len(cam) == len(tres.X) and np.abs(cam[i1] - cam[k] - np.tile(va, 2)).max() < 1e-6


# --------------------------------------------------------------------------
# El tronco levantado
# --------------------------------------------------------------------------
@pytest.fixture(scope="module")
def espanol(lena):
    """El as de guía español ya apretado en todos los cuadros: lo que se prueba es lo que la escena le hace."""
    X = np.load(DATOS / "espanol-apretado.npz")["X"].astype(float)
    p = next(q for _, slug, q in lena.nudos if slug == "as-de-guia-espanol")
    return E.armar([X] * 81, {f"paso {k}": (2 * k - 2, 2 * k) for k in range(1, 8)}, [], lena.objeto(p["tronco"]).datos,
                   lena.objeto(p["rama"]).datos, p["cuelga"])


def test_el_levantado_esta_en_ESCENAS_con_las_fases_que_piden_sus_planos(espanol):
    assert E.ESCENA in ESCENAS
    planos = list(PL.PLANOS[E.ESCENA]) + [p for r in PL.REEL[E.ESCENA] for p in r]
    for m in (m for p in planos for m in p.motor):
        assert PL.fase({"fases": espanol.fases}, m.de) is not None, m.de
    a = [espanol.fases[f] for f in ("paso 7", "poner las gazas", "apretar", "levantar")]
    assert a[0][1] == a[1][0] and a[1][1] + 1 == a[2][0] and a[2][1] == a[3][0] and a[3][1] == len(espanol.X) - 1


def test_el_levantado_no_tiene_fallas(espanol):
    assert espanol.fallas == []


def test_la_gaza_crece_con_sus_dos_patas_a_la_par_y_su_punta_igual():
    X = np.load(DATOS / "espanol-apretado.npz")["X"].astype(float)
    i, j = E.Atado([X]).gazas(X)[0]
    G = np.column_stack([X[i:j + 1, 0], E.ARRIBA - X[i:j + 1, 1], X[i:j + 1, 2]])
    lado = 1 if G[:, 0].mean() > 0 else -1
    Y = E.crecida(G, lado, 50.0, 1.0)
    assert np.abs(Y[[0, -1]] - G[[0, -1]]).max() < 0.5                      # sale del mismo lugar de su lazo
    assert P.largo(Y) == pytest.approx(P.largo(G) + 100.0, abs=3.0)
    assert (lado * Y[:, 0]).max() > (lado * G[:, 0]).max() + 45.0
    n = len(Y) // 2                                                         # y las patas no se cruzan ni se juntan
    una, otra = Y[:n - 300], Y[n + 300:]
    assert np.linalg.norm(una[:, None, :2] - otra[None, :, :2], axis=2).min() > T.CERCA


def test_el_tronco_sube_horizontal_con_las_dos_gazas_iguales_y_los_firmes_con_su_largo(espanol):
    i0, i1 = espanol.fases["levantar"]
    M = espanol.movimientos["tronco-10"]
    assert np.abs(M[:, :3, :3] - np.eye(3)).max() == 0 and np.abs(M[:, :2, 3]).max() == 0
    z = M[:, 2, 3]
    assert (z[:i0 + 1] == 0).all() and z[i1] == pytest.approx(E.SUBE) and (np.diff(z) >= 0).all()
    una, otra = espanol.medidas["gazas"]
    assert una == pytest.approx(otra, abs=2.0)
    # Los dos firmes pasan por encima de la rama y llegan a la tierra del mismo lado; lo que sube de uno baja del otro.
    for nombre in ("firme-1", "firme-2"):
        pos = espanol.cuerdas[nombre]["pos"]
        assert np.allclose(np.linalg.norm(np.diff(pos[-1], axis=0), axis=1).sum(), np.linalg.norm(np.diff(pos[0], axis=0), axis=1).sum(), atol=0.3)
        assert pos[-1][:, 2].max() > espanol.datos["rama"]["a"][2] - 40.0 and pos[-1][-1, 2] == pytest.approx(T.SUELO)
        assert pos[-1][-1, 1] - pos[i0 - espanol.cuerdas[nombre]["desde"]][-1, 1] == pytest.approx(E.SUBE, abs=1.0)


# --------------------------------------------------------------------------
# Las tomas que aprobó Gabriel (23 y 24 dic)
# --------------------------------------------------------------------------
ANCHO, ALTO = 16 / 9, 9 / 16


def _en_el_cuadro(lugar, toma: str, Q, asp: float) -> np.ndarray:
    """Dónde cae cada punto en una toma: de 0 a 1, de izquierda a derecha y de arriba a abajo."""
    from nudos.lado import proyectar
    return proyectar(PL.tomas(lugar, None, asp, None if asp > 1 else (0.05, 0.22, 0.95, 0.62))[toma], np.asarray(Q, float), (1.0, 1.0))


def _adentro(q, borde: float = 0.0) -> np.ndarray:
    return ((q > borde) & (q < 1 - borde)).all(axis=1)


def _eje(e, tronco: str, k: int, d: dict) -> np.ndarray:
    M = e.movimientos[tronco][k]
    return np.linspace(d["a"], d["b"], 41) @ M[:3, :3].T + M[:3, 3]


def test_en_el_vertical_se_ve_la_punta_fina_por_donde_pasa_el_lazo(lena):
    d = lena.objeto(D.ESCENA).datos
    r = np.broadcast_to(d["r"], 2)
    punta = np.asarray(d["a"] if r[0] < r[1] else d["b"], float)
    assert _adentro(_en_el_cuadro(lena, "silla-cerca", [punta, punta + [0.0, 0.0, r.min()]], ALTO), 0.02).all()


def test_en_el_vertical_el_disparejo_sus_gazas_y_su_nudo_se_ven_todo_el_arrastre(lena, silla):
    d = lena.objeto(D.ESCENA).datos
    i0, i1 = silla.fases["arrastrar"]
    for k in range(i0, i1 + 1, 20):
        eje = _eje(silla, D.ESCENA, k, d)
        X = np.asarray(silla.X[k], float)
        cerca = X[X[:, 1] < eje[:, 1].mean() + D.DELANTE + 3.0]              # las gazas y el nudo, sin los firmes que tiran
        assert len(cerca) > 200 and _adentro(_en_el_cuadro(lena, "silla-tira", np.vstack([eje, cerca]), ALTO)).all(), k


def test_en_el_vertical_el_tronco_se_ve_todo_el_arrastre(lena, tres):
    d = lena.objeto(A.TRONCO).datos
    i0, i1 = tres.fases["arrastrar"]
    for k in range(i0, i1 + 1, 20):
        assert _adentro(_en_el_cuadro(lena, "arneses-tiran", _eje(tres, A.TRONCO, k, d), ALTO)).all(), k


@pytest.mark.parametrize("asp", [ANCHO, ALTO])
def test_de_lejos_no_queda_la_punta_de_la_primera_gaza_en_el_aire(lena, tres, asp):
    X = tres.X[-1]
    punta = X[np.argsort(X[:, 0])[:5]]
    assert not _adentro(_en_el_cuadro(lena, "lena-sur", punta, asp)).any()
    eje = _eje(tres, A.TRONCO, len(tres.X) - 1, lena.objeto(A.TRONCO).datos)
    assert _adentro(_en_el_cuadro(lena, "lena-sur", eje, asp), 0.05).all()


def test_el_paso_5_del_arnes_va_a_la_mitad_de_rapido():
    atar = next(p for p in PL.PLANOS["tronco-entre-varios"] if p.clave == "atar")
    assert [(m.de, m.a or m.de, m.vel) for m in atar.motor] == [("paso 1", "paso 4", 4.0), ("paso 5", "paso 5", 2.0)]


def test_en_el_horizontal_el_tronco_se_ve_entero_mientras_sube(lena, espanol):
    d = lena.objeto("tronco-10").datos
    a, b = np.asarray(d["a"], float), np.asarray(d["b"], float)
    u = (b - a) / np.linalg.norm(b - a)
    v = np.cross(u, [0.0, 0.0, 1.0])
    v /= np.linalg.norm(v)
    g = np.linspace(0.0, 2 * np.pi, 25)[:, None]
    piel = np.vstack([c + r * (np.cos(g) * v + np.sin(g) * np.cross(u, v)) for c, r in zip((a, b), np.broadcast_to(d["r"], 2))])
    i0, i1 = espanol.fases["levantar"]
    for k in range(i0, i1 + 1):
        M = espanol.movimientos["tronco-10"][k]
        assert _adentro(_en_el_cuadro(lena, "tronco-sube", piel @ M[:3, :3].T + M[:3, 3], ANCHO)).all(), k


def _detras_de_la_caja(ojo, Q, lo, hi) -> np.ndarray:
    """Qué puntos Q quedan detrás de la caja [lo, hi], vistos desde `ojo`."""
    d = np.asarray(Q, float) - ojo
    a, b = (lo - ojo) / d, (hi - ojo) / d
    entra, sale = np.minimum(a, b).max(axis=1), np.maximum(a, b).min(axis=1)
    return (entra < sale) & (sale > 0) & (entra < 1)


@pytest.mark.parametrize("toma, fin", [("tronco-sube", False), ("rama-lejos", True)])
def test_en_el_vertical_la_pila_no_tapa_el_nudo_ni_el_tronco(lena, espanol, toma, fin):
    """La cámara del reel quedaba detrás de la pila de leña, que la previa en líneas no dibuja (24 dic)."""
    c, m = (np.asarray(lena.objeto("pila").datos[k], float) for k in ("centro", "medidas"))
    borde = np.array([20.0, 32.0])                      # lo que la lona cae por fuera de la pila
    lo, hi = np.r_[c - m[:2] / 2 - borde, 0.0], np.r_[c + m[:2] / 2 + borde, m[2] + 5.0]
    ojo = np.asarray(PL.tomas(lena, None, ALTO, (0.05, 0.22, 0.95, 0.62))[toma]["pos"], float)
    i0, i1 = espanol.fases["levantar"]
    for k in (i1,) if fin else range(i0, i1 + 1, 10):
        Q = np.vstack([_eje(espanol, "tronco-10", k, lena.objeto("tronco-10").datos), espanol.X[k][::10]])
        Q = Q[np.isfinite(Q).all(axis=1)]
        assert not _detras_de_la_caja(ojo, Q, lo, hi).any(), k
        assert _adentro(_en_el_cuadro(lena, toma, Q[:41], ALTO), 0.05).all(), k


@pytest.mark.parametrize("asp", [ANCHO, ALTO])
def test_el_espanol_apretado_cabe_en_su_toma_de_cerca(lena, espanol, asp):
    """La toma ya mira el nudo colgado: la escena no la corre."""
    assert "sigue" not in espanol.datos
    d = lena.objeto("tronco-10").datos
    for k, alto in zip(espanol.fases["apretar"], (E.BAJO, E.ALTO)):         # del nudo flojo al apretado, que queda más alto
        X = np.asarray(espanol.X[k], float)
        medio = (np.asarray(d["a"]) + d["b"]) / 2 * [1.0, 1.0, 0.0] + [0.0, 0.0, alto]
        nudo = X[np.linalg.norm(X - medio, axis=1) < 6.0]
        q = _en_el_cuadro(lena, "espanol-cerca", nudo, asp)
        assert len(nudo) > 100 and _adentro(q).all(), (k, len(nudo), q.min(axis=0), q.max(axis=0))


@pytest.mark.parametrize("nombre", ["silla", "tres", "espanol"])
def test_nada_cambia_de_golpe_mientras_un_plano_espera(nombre, request):
    """Un plano que espera después del corte muestra el último cuadro de la fase anterior. Si la siguiente empieza de otra
    forma (las otras dos gazas, el nudo ya colgado), tiene que empezar en el corte."""
    e = request.getfixturevalue(nombre)
    escena = {"silla": D.ESCENA, "tres": A.ESCENA, "espanol": E.ESCENA}[nombre]
    seguidas = [(m, PL.fase({"fases": e.fases}, m.de), PL.fase({"fases": e.fases}, m.a or m.de))
                for p in PL.PLANOS[escena] for m in p.motor]
    golpes = 0
    for (_, _, antes), (m, desde, _) in zip(seguidas, seguidas[1:]):
        a, b = antes[1], desde[0]
        salta = (np.shape(e.X[a]) != np.shape(e.X[b]) or np.abs(np.asarray(e.X[a]) - e.X[b]).max() > 1.0
                 or any(a < c["desde"] <= b for c in e.cuerdas.values()))
        golpes += salta
        assert not (salta and m.espera > 0), (m.de, m.espera)
    assert golpes == 1
