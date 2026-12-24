"""Las escenas de «En la práctica» del grupo 2 (plan del 25 dic): la driza en la cornamusa, el destorcedor de la bandera, la lona
de la leña y la punta por el ojal, con cuerdas de mentira.

El atado de verdad, con el motor, se revisa al armar cada escena; aquí se cuida lo que pone la escena.
"""
import numpy as np
import pytest
from scipy.interpolate import CubicSpline

from nudos import lugares as L
from nudos import planos as PL
from nudos.escenas33 import (aguja as EA, cornamusa as EC, dibujo as DI, fugitivo as EF, previa as EPv, puesto as P,
                             redondo as RE, refuerzo as ER)

CALLA = lambda *a: None         # noqa: E731


def por(puntos, h: float = 0.2) -> np.ndarray:
    """Una curva suave por los puntos, con un nodo cada h."""
    Q = np.asarray(puntos, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    C = CubicSpline(s, Q)(np.linspace(0.0, s[-1], 4000))
    return P.remuestrear(C, P.largo(C) / round(P.largo(C) / h))


# --------------------------------------------------------------------------
# La vuelta de cornamusa en el asta
# --------------------------------------------------------------------------
def driza_de_mentira(cornamusa) -> dict:
    """La driza por fuera del palo: la cola de la bandera, el nudo aguja, la roldana, la cornamusa y la punta con su nudo."""
    S, rho = np.array([-8.7, 0.0, 600.0]), 2.9
    a = np.linspace(np.pi, 0.0, 40)
    vuelta = S + rho * np.column_stack([np.cos(a), np.zeros(40), np.sin(a)])
    K1, K2 = np.array([-5.2, 1.0, 320.0]), np.array([-5.2, 1.0, 254.0])
    recta = lambda z0, z1, n: np.linspace([-11.6, 0.0, z0], [-11.6, 0.0, z1], n)      # noqa: E731
    C = np.asarray(cornamusa, float)
    pie = C[-1] + [0.0, -0.5, -30.0]
    t = np.linspace(0.0, 2 * np.pi, 80)
    nudo = pie + [-1.5, 0.0, -6.0] + np.column_stack([1.5 * np.cos(t), t / 6, -1.5 * np.sin(t)])
    ocho = P.unir(np.linspace(pie, nudo[0], 30), nudo, np.linspace(nudo[-1], nudo[-1] - [0.0, 0.0, 5.0], 25))
    return {"cola": recta(440, 470, 40), "ocho-abajo": recta(470, 485, 20), "envuelve": recta(485, 488, 5),
            "rabiza": recta(488, 545, 60), "aguja": recta(545, 580, 40), "sube": np.linspace([-11.6, 0.0, 580.0], vuelta[0], 30),
            "vuelta": vuelta, "baja": P.unir(np.linspace(vuelta[-1], K1, 300), np.linspace(K1, K2, 70), np.linspace(K2, C[0], 80)),
            "cornamusa": C, "cuelga": np.linspace(C[-1], pie, 60), "ocho": ocho, "K1": K1, "K2": K2, "adentro": vuelta[-1],
            "afuera": vuelta[0]}


def quieto(D, s_firme, n_fijo, punta, segundos):
    """El viento, sin motor: nada se mueve."""
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))]
    return [D[:int(np.searchsorted(s, s_firme)) + 1]] * 3, [D[n_fijo:]] * 3, [], {}


@pytest.fixture(scope="module")
def cornamusa():
    from nudos.anfitrion import Cornamusa
    from nudos.spec import cargar
    l = L.lugar("asta")
    c, b = l.objeto("cornamusa").datos, l.objeto("bandera").datos
    floja = por([*((x, -3.8, .5) for x in range(-18, 0, 2)), (2, -3.6, .5), (6, 0, .6), (2, 3.6, .8), (-5, 3, 1), (-7.5, -1, 3), (-2, -4, 4),
                 (6, -3, 3), (7, 2, 1), (0, 3, 4), (-6, 4, 1), (-7, 0, .6), (-4, -2, 3.6), (2, 3, 2), (6, 5, .8), (12, 5.2, .5)])
    n = len(floja)
    # La que se aprieta: el firme sube 6 d, y la vuelta queda igual.
    sube = floja - np.column_stack([6.0 * np.clip(1 - np.arange(n) / 60, 0, 1), np.zeros(n), np.zeros(n)])
    M = P.matriz(np.asarray(c["R"], float), np.asarray(c["base"], float))
    d = driza_de_mentira(P.en_el_mundo(M, sube))
    Xs = [floja] * 361 + [floja + (sube - floja) * k / 40 for k in range(1, 41)]
    fases = {"paso 1": (0, 10), "paso 2": (10, 80), "paso 3": (80, 150), "paso 4": (150, 200), "paso 5": (200, 210),
             "paso 6": (210, 360), "apretar": (360, 400)}
    sol = Cornamusa(cargar("vuelta-de-cornamusa").anfitrion)
    return EC.armar(Xs, fases, [], d, b, c, sol, 0.2, soplar=quieto, aviso=CALLA), d, b


def test_la_cornamusa_tiene_las_fases_que_piden_sus_planos(cornamusa):
    e, _, _ = cornamusa
    orden = ["izar", *(f"paso {k}" for k in range(1, 7)), "tirar", "viento", "soltar", "bajar"]
    assert list(e.fases) == orden
    assert all(e.fases[a][1] == e.fases[b][0] for a, b in zip(orden, orden[1:]))
    assert e.fases["izar"][0] == 0 and e.fases["bajar"][1] == len(e.X) - 1
    for p in PL.PLANOS["driza-en-la-cornamusa"]:
        for m in p.motor:
            assert m.de in e.fases and (m.a or m.de) in e.fases
    for nombre, c in e.cuerdas.items():
        assert c["desde"] == 0 and len(c["pos"]) == len(e.X) and len({len(q) for q in c["pos"]}) == 1, nombre
    assert all(len(M) == len(e.X) for M in e.movimientos.values())


def test_la_bandera_de_la_cornamusa_nunca_toca_el_suelo(cornamusa):
    """Gabriel (21 dic): «una bandera nunca puede tocar suelo», ni al subir ni al bajar, aunque cayera derecha."""
    e, _, b = cornamusa
    z = e.movimientos["bandera"][:, 2, 3]
    assert float(b["abajo"][2]) + z.min() - float(b["largo"]) >= RE.LIBRE_SUELO
    i, s, n = e.fases["izar"][1], e.fases["bajar"][0], len(z) - 1
    assert np.all(np.diff(z[:i + 1]) >= 0) and np.all(np.diff(z[s:]) <= 0) and z[0] < -50.0 and z[n] < z[0]
    assert np.allclose(z[i:s + 1], 0.0)                                      # atada, no se mueve de lo alto
    assert np.allclose(e.movimientos["destorcedor"][:, 2, 3], z)


def test_la_driza_de_la_cornamusa_es_una_sola_cuerda_que_no_se_estira(cornamusa):
    e, d, _ = cornamusa
    largo = RE.Driza(d).largo
    for k in range(0, len(e.X), 9):
        A, B = np.asarray(e.cuerdas["driza"]["pos"][k]), np.asarray(e.cuerdas["punta"]["pos"][k])
        assert np.allclose(A[-1], e.X[k][0], atol=1e-6) and np.allclose(B[0], e.X[k][-1], atol=1e-6), k
        se_ve = np.isfinite(B).all(axis=1)
        if se_ve.all():
            assert P.largo(A) + P.largo(e.X[k]) + P.largo(B) == pytest.approx(largo, rel=0.012), k
        else:
            assert e.fases["paso 1"][0] < k < e.fases["paso 6"][1], k        # solo la mano la recoge, mientras ata


def test_la_driza_se_tensa_desde_la_punta_y_la_bandera_no_se_mueve(cornamusa):
    """Ninguna cuerda se tensa entre dos nudos ya hechos (Gabriel, 23 dic): al cerrar la vuelta, el firme no se corre."""
    e, _, _ = cornamusa
    a, b = e.fases["paso 1"][0], e.fases["viento"][1]
    D = np.asarray(e.cuerdas["driza"]["pos"][a:b + 1])
    assert np.abs(D - D[0]).max() < 1.0
    assert not [f for f in e.fallas if "se tensa" in f]


def test_la_punta_de_la_driza_termina_en_su_ocho(cornamusa):
    """El ocho va entero, como un cuerpo: al izar, colgando de la vuelta y al bajar."""
    e, d, _ = cornamusa
    quiere = np.linalg.norm(d["ocho"][-1] - d["ocho"][0])
    m = int(round(P.largo(d["ocho"]) / 0.2))
    for k in (0, 100, e.fases["izar"][1], e.fases["tirar"][1], e.fases["viento"][1], e.fases["bajar"][0], len(e.X) - 1):
        Q = np.asarray(e.cuerdas["punta"]["pos"][k])
        assert np.linalg.norm(Q[-1] - Q[-1 - m]) == pytest.approx(quiere, abs=0.5), k


def test_al_terminar_la_driza_queda_libre_de_la_cornamusa(cornamusa):
    e, _, _ = cornamusa
    base = np.asarray(L.lugar("asta").objeto("cornamusa").datos["base"], float)
    Q = np.vstack([e.cuerdas["driza"]["pos"][-1], e.X[-1], e.cuerdas["punta"]["pos"][-1]])
    cerca = np.abs(Q[:, 2] - base[2]) < 10.0
    assert not cerca.any() or np.linalg.norm(Q[cerca] - base, axis=1).min() > 4.0
    # Y mientras la vuelta está hecha, sigue en la cornamusa.
    k = e.fases["viento"][1]
    assert np.linalg.norm(e.X[k] - base, axis=1).min() < 5.0


def test_el_seno_del_cote_sale_del_cuerno_sin_mover_lo_demas():
    C = np.column_stack([np.full(1200, -3.0), np.zeros(1200), 200.0 - np.arange(1200) * 0.1])
    Q = EC.saca_el_cote(C, 10.0, 1.0, 1.0)
    s = np.arange(1200) * 0.1 - 10.0
    quieto = (s < EC.SENO[0] - 4.0) | (s > EC.SENO[1] + 4.0)
    assert np.allclose(Q[quieto], C[quieto], atol=1e-6)
    medio = np.abs(s - sum(EC.SENO) / 2) < 2.0
    assert np.allclose(Q[medio] - C[medio], [-EC.SUBE, 0.0, EC.CORRE], atol=0.05)
    assert np.allclose(EC.saca_el_cote(C, 10.0, 0.0, 0.0), C)


# La vuelta de cornamusa ya floja, sin el cote, del firme a la punta: un punto cada 2 d, en el marco de la ficha.
ENROLLADA = [(-12, -3.7, .6), (-10, -3.7, .6), (-8, -3.6, .6), (-6, -3.6, .5), (-4, -3.6, .5), (-2, -3.5, .5), (0, -3.4, .6), (1.9, -3, .6),
             (3.3, -1.6, .6), (3.9, .3, .5), (3.1, 2.1, .6), (1.3, 2.8, .6), (-.7, 2.7, .6), (-2.6, 2.4, .5), (-3.6, .7, .5), (-3.7, -1.2, .8),
             (-4.2, -3, 1.5), (-4.6, -5, 1.4), (-3.5, -6.5, 1.1), (-1.7, -6.1, 1.1), (-1.3, -4.2, 1.4), (-1.4, -2.4, 2.2), (-.7, -.9, 3.3),
             (.8, .3, 3.5), (2.3, 1.3, 2.9), (3.9, 1.6, 1.7), (5.2, .6, .6), (5.3, -1.2, 1), (4.3, -1.5, 2.5), (2.9, -.8, 3.7), (1.3, .1, 4.5),
             (-.4, 1.2, 4.3), (-2.2, 1.9, 3.8)]


@pytest.fixture(scope="module")
def desenvuelta():
    """Los cuadros en que la mano desenvuelve la driza, en el marco de la ficha, y cuánto queda enrollado en cada uno."""
    from nudos.anfitrion import Cornamusa
    from nudos.spec import cargar
    c = L.lugar("asta").objeto("cornamusa").datos
    M = P.matriz(np.asarray(c["R"], float), np.asarray(c["base"], float))
    sol = Cornamusa(cargar("vuelta-de-cornamusa").anfitrion)
    d = driza_de_mentira(np.linspace([-3.0, 1.0, 174.0], [-3.0, 1.0, 140.0], 200))
    A = EC.Camino(P.en_el_mundo(M, por(ENROLLADA)))
    va = EC.a_su_paso(180)
    Q = EC.desenvuelve(A, va - 6.0, -6.0, M, sol, 160.0, EC.Punta(d["cuelga"], d["ocho"]))
    return [(q - M[:3, 3]) @ M[:3, :3] for q in Q], va, sol


def test_la_mano_desenvuelve_la_driza_por_fuera_de_los_cuernos(desenvuelta):
    Q, va, sol = desenvuelta
    assert va[0] < EC.SUELTA[0] and va[-1] == pytest.approx(EC.SUELTA[1]) and np.all(np.diff(va) < 0)
    assert max(EC.entra_en(q, sol) for q in Q) <= EC.ENTRA_MAX
    # Al terminar, la driza baja sin dar vueltas: toda queda del mismo lado del hierro.
    fin = Q[-1][np.abs(Q[-1][:, 0]) < sol.largo / 2]
    assert np.all(fin[:, 1] < -1.0) or np.all(fin[:, 2] > sol.zc + sol.radio)


def test_al_desenvolverla_la_driza_dobla_abierta_y_no_salta(desenvuelta):
    """Nada de ganchos (Gabriel): la mano la lleva en una curva abierta."""
    Q, va, _ = desenvuelta
    antes = None
    for q, s in zip(Q, va):
        C = P.remuestrear(q, 0.2)
        assert P.quiebre(C[:int(140 / 0.2)])[0] < P.QUIEBRE, s
        libre = C[int((s - 6.0 + 4.0) / 0.2):int(100 / 0.2)]        # de la cornamusa a la mano, y lo que cuelga de ella
        t = np.array([libre[k + 1] - libre[k] for k in range(len(libre) - 1)])
        t /= np.linalg.norm(t, axis=1)[:, None]
        assert np.degrees(np.arccos(np.clip((t[7:] * t[:-7]).sum(1), -1, 1))).max() < 75.0, s     # en 1,4 d, antes 67 a 90
        if antes is not None:
            m = min(len(C), len(antes), int(100 / 0.2))
            assert np.linalg.norm(C[:m] - antes[:m], axis=1).max() < 4.0, s
        antes = C


def test_la_cola_cuelga_o_queda_como_en_la_ficha_sin_estirarse():
    X = por([(-3, 0, 170), (-3, 0, 150), (-3, 3, 140), (-3, 6, 150), (-3, 6, 170), (-3, 9, 175), (-3, 12, 170), (-3, 12, 150)])
    assert np.allclose(EC.colgando(X, 0.0), X)
    abajo = EC.colgando(X, 1.0)
    assert np.allclose(abajo[:, :2], X[0, :2], atol=1e-6) and np.all(np.diff(abajo[:, 2]) < 0)
    for w in (0.2, 0.5, 0.8):
        assert np.allclose(np.linalg.norm(np.diff(EC.colgando(X, w), axis=0), axis=1), np.linalg.norm(np.diff(X, axis=0), axis=1))


def test_la_punta_que_la_mano_levanta_sube_en_una_curva_y_no_en_esquinas():
    X = por([(-3, 0, 170), (-3, 0, 150), (-3, 3, 140), (-3, 6, 150), (-3, 6, 170), (-3, 9, 175), (-3, 12, 170), (-3, 12, 150)])

    def dobla(C) -> float:
        """Lo que más dobla en 3 d, en grados."""
        t = np.diff(P.remuestrear(C, 0.2), axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        return float(np.degrees(np.arccos(np.clip((t[15:] * t[:-15]).sum(1), -1, 1))).max())
    # A medio camino, la mitad de lo que dobla la ficha sería una esquina repartida igual: va más abierta que eso.
    assert dobla(EC.colgando(X, 0.5)) < 0.7 * 0.5 * dobla(X)
    # Llega a la ficha sin salto.
    assert np.abs(EC.colgando(X, 0.002) - X).max() < 0.5


def test_el_viento_de_la_cornamusa_mueve_el_firme_y_la_punta_y_no_la_vuelta():
    d = driza_de_mentira(np.linspace([-3.0, 1.0, 174.0], [-3.0, 1.0, 140.0], 200))
    punta = EC.Punta(d["cuelga"], d["ocho"])
    D = P.unir(np.linspace(d["K2"], d["cornamusa"][0], 80), d["cornamusa"], d["cuelga"], d["ocho"])
    n = 79 + 199
    firmes, puntas, fallas, _ = EC.al_viento(D, 80.0, n, punta, 1.0)
    assert fallas == [] and len(firmes) == len(puntas) == 61
    assert np.allclose(firmes[0], D[:len(firmes[0])]) and np.allclose(puntas[0][0], D[n]) and np.allclose(puntas[-1][0], D[n])
    assert np.allclose(firmes[-1][-1], D[len(firmes[0]) - 1], atol=1e-3)
    assert np.linalg.norm(puntas[-1][-1] - puntas[0][-1]) > 0.5
    assert all(P.largo(q) == pytest.approx(P.largo(puntas[0]), rel=0.02) for q in puntas)


def test_el_dibujo_y_la_previa_de_la_cornamusa(cornamusa):
    e, _, _ = cornamusa
    E = EC.ESCENA
    assert DI.ESTILO[E] == L.DRIZA_ESTILO
    l = DI.lugar_sin_su_nudo(E, "vuelta-de-cornamusa")
    assert [n[0] for n in l.nudos] == ["amarres", "vientos"]                 # la driza entera la trae la escena
    assert any(o.nombre == "bandera" for o in l.objetos)
    lin = EPv.linea(e, E)
    tomas = {t for p in PL.PLANOS[E] for _, t in p.camara}
    assert {t for _, t in lin} == tomas
    k = len(e.X) - 1
    assert len(DI.chicotes(e, k, DI.CHICOTES[E])) == 2
    cuadros = [0, e.fases["viento"][0], k]
    cajas = [o for o in EPv.objetos_previa(E, e, cuadros) if o["tipo"] == "caja"]
    assert len(cajas) == 1 and np.allclose(np.asarray(cajas[0]["matriz"])[:, 2, 3], e.movimientos["bandera"][cuadros, 2, 3])


def test_el_viento_de_la_cornamusa_es_el_del_asta():
    from nudos import mece33
    from nudos.telas33 import pieza as TE
    assert EC.campo is RE.campo and mece33.VIENTOS[EC.ESCENA](None).media == RE.campo().media
    assert TE.TELAS[EC.ESCENA] == ("bandera", "cornamusa") and TE.viento(EC.ESCENA, None).media == RE.campo().media


# --------------------------------------------------------------------------
# El nudo aguja en el destorcedor de la bandera
# --------------------------------------------------------------------------
def en_calma(quieta, tramos, segundos):
    """El viento, sin motor: la driza no vibra."""
    return {n: np.zeros((2, 10, 3)) for n in tramos}, [], {}


def ojo_del_destorcedor() -> np.ndarray:
    des = L.lugar("asta").objeto("destorcedor").datos
    return np.asarray(des["base"], float) + L.OJO_DESTORCEDOR[2] * np.asarray(des["R"], float)[:, 2]


@pytest.fixture(scope="module")
def aguja():
    l = L.lugar("asta")
    c, b, des = (l.objeto(n).datos for n in ("cornamusa", "bandera", "destorcedor"))
    M = P.matriz(np.asarray(c["R"], float), np.asarray(c["base"], float))
    d = driza_de_mentira(P.en_el_mundo(M, por([(-18, -3.8, .5), (-6, -3.8, .5), (4, -3.6, .5), (6, 0, .6), (2, 3.6, .8), (12, 5.2, .5)])))
    # Del firme, por el ojo del destorcedor, al chicote, que vuelve junto al firme; al apretar, el firme sube 3 d.
    z = L.OJO_DESTORCEDOR[2]
    X = por([(-40, .6, .6), (-20, .6, .6), (-8, .6, 1), (0, .6, z), (1.2, 0, z), (0, -.8, z), (-8, -1, 1), (-14, -1, .6), (-20, -1, .6)])
    n = len(X)
    sube = X - np.column_stack([3.0 * np.clip(1 - np.arange(n) / 90, 0, 1), np.zeros(n), np.zeros(n)])
    Xs = [X] * 301 + [X + (sube - X) * k / 40 for k in range(1, 41)]
    fases = {"paso 1": (0, 10), "paso 2": (10, 80), "paso 3": (80, 150), "paso 4": (150, 180), "paso 5": (180, 300), "apretar": (300, 340)}
    return EA.armar(Xs, fases, [], d, des, b, PL.tomas(l, None, 16 / 9), 0.2, soplar=en_calma, aviso=CALLA), d, b


def test_el_destorcedor_tiene_las_fases_que_piden_sus_planos(aguja):
    e, _, _ = aguja
    assert list(e.fases) == [*(f"paso {k}" for k in range(1, 6)), "apretar", "izar", "viento"]
    assert e.fases["izar"][0] == e.fases["apretar"][1] + 1                    # la bandera aparece en el corte
    assert e.fases["viento"] == (e.fases["izar"][1], len(e.X) - 1)
    for p in PL.PLANOS[EA.ESCENA]:
        for m in p.motor:
            assert m.de in e.fases and (m.a or m.de) in e.fases
    assert all(c["desde"] == 0 and len(c["pos"]) == len(e.X) and len({len(q) for q in c["pos"]}) == 1 for c in e.cuerdas.values())
    assert all(len(M) == len(e.X) for M in e.movimientos.values())


def test_la_bandera_del_destorcedor_aparece_al_izar_y_nunca_toca_el_suelo(aguja):
    e, _, b = aguja
    z, (i, j) = e.movimientos["bandera"][:, 2, 3], e.fases["izar"]
    assert np.all(z[:i] == RE.LEJOS)
    assert float(b["abajo"][2]) + z[i:].min() - float(b["largo"]) >= RE.LIBRE_SUELO
    assert z[i] < -50.0 and np.all(np.diff(z[i:j + 1]) >= 0) and np.allclose(z[j:], 0.0)
    from nudos.telas33 import pieza as TE
    assert TE.desde(EA.ESCENA, e) == i                                        # la tela sale con la bandera, y no con su destorcedor


def test_la_driza_del_destorcedor_es_una_sola_cuerda(aguja):
    """Mientras se ata, lo que sigue del chicote está en la mano; desde que cae, la cuerda va entera de punta a punta."""
    e, d, _ = aguja
    largos = {k: [P.largo(q[np.isfinite(q).all(1)]) for q in (e.cuerdas["driza"]["pos"][k], e.X[k], e.cuerdas["cola"]["pos"][k])]
              for k in range(0, e.fases["izar"][1] + 1, 7)}
    entera = max(sum(v) for v in largos.values())
    for k, v in largos.items():
        A, B = e.cuerdas["driza"]["pos"][k], e.cuerdas["cola"]["pos"][k]
        assert np.allclose(A[-1], e.X[k][0], atol=0.02) and np.allclose(B[0], e.X[k][-1], atol=0.02), k
        assert v[0] == pytest.approx(largos[0][0], rel=0.01), k
        if k >= e.fases["paso 5"][1]:
            assert sum(v) == pytest.approx(entera, rel=0.01), k
        elif k < e.fases["paso 5"][1] - EA.CAE:
            assert v[2] == 0.0, k


def test_el_destorcedor_va_en_el_seno_del_nudo_en_la_mano_y_arriba(aguja):
    e, _, _ = aguja
    ojo = ojo_del_destorcedor()
    ojos = np.einsum("kij,j->ki", e.movimientos["destorcedor"][:, :3, :3], ojo) + e.movimientos["destorcedor"][:, :3, 3]
    for k in (0, 200, e.fases["apretar"][1]):
        assert np.linalg.norm(e.X[k] - ojos[k], axis=1).min() < 1.0, k
    k = e.fases["apretar"][1]
    assert np.linalg.norm((ojos[k] - ojo)[:2] - EA.APARTA) < 0.5               # se ata lejos del asta
    M = e.movimientos["destorcedor"][e.fases["izar"][1]]
    assert np.allclose(M, np.eye(4))


def test_el_destorcedor_gira_con_la_bandera_y_la_driza_no_se_tuerce(aguja):
    e, _, _ = aguja
    a, b = e.fases["viento"]
    G, D = e.movimientos["bandera"][a:b + 1], e.movimientos["destorcedor"][a:b + 1]
    assert np.allclose(G, D)
    gira = np.degrees(np.arctan2(G[:, 1, 0], G[:, 0, 0]))
    assert np.ptp(gira) > 30.0
    # Lo de arriba del seno solo se mece desde la roldana, menos mientras más arriba: ningún nodo gira.
    X = np.asarray(e.X[a:b + 1])
    arriba = X[0][:, 2] > ojo_del_destorcedor()[2] + EA.GAZA
    assert arriba.sum() > 20
    v = X[:, arriba] - X[0][arriba]
    guia = v[:, int(np.linalg.norm(v, axis=2).max(0).argmax())]                # el que más se mece
    parte = np.einsum("fij,fj->i", v, guia) / np.sum(guia ** 2)
    assert np.all((parte > -1e-6) & (parte < 1 + 1e-6))
    assert np.abs(v - parte[None, :, None] * guia[:, None]).max() < 0.05


def test_la_camara_va_con_el_nudo_mientras_se_ata_y_despues_es_la_de_la_toma(aguja):
    e, _, _ = aguja
    t = PL.tomas(L.lugar("asta"), None, 16 / 9)
    i = e.fases["izar"][0]
    for nombre in EA.TOMAS:
        C = e.datos["sigue"][nombre]
        quiere = np.r_[np.asarray(t[nombre]["pos"], float), np.asarray(t[nombre]["target"], float)]
        assert np.allclose(C[i:], quiere) and np.allclose(C[:i, :3] - quiere[:3], C[:i, 3:] - quiere[3:])
        assert np.allclose(C[0, :2] - quiere[:2], EA.APARTA, atol=0.5)


def test_lo_que_sigue_del_chicote_da_la_vuelta_sin_quebrarse():
    lado = np.linspace([5.0, 0.0, 0.0], [5.0, 0.0, 100.0], 400)
    for t in ([0.0, 0.0, 1.0], [0.3, 0.5, 0.8], [-0.4, 0.2, 0.9]):
        C = EA.lo_que_sigue([0.0, 0.0, 200.0], np.asarray(t) / np.linalg.norm(t), lado, 340, 110.0)
        assert P.largo(C) == pytest.approx(110.0, abs=0.5) and P.quiebre(C)[0] < P.QUIEBRE
        assert C[-1, 2] < 110.0


def test_el_dibujo_el_viento_y_la_previa_del_destorcedor(aguja):
    from nudos import mece33
    from nudos.telas33 import pieza as TE
    e, _, _ = aguja
    E = EA.ESCENA
    assert DI.ESTILO[E] == L.DRIZA_ESTILO
    assert "driza" not in [n[0] for n in DI.lugar_sin_su_nudo(E, "nudo-aguja").nudos]
    assert {t for _, t in EPv.linea(e, E)} == {t for p in PL.PLANOS[E] for _, t in p.camara}
    k = len(e.X) - 1
    assert len(DI.chicotes(e, k, DI.CHICOTES[E])) == 2
    cajas = [o for o in EPv.objetos_previa(E, e, [0, k]) if o["tipo"] == "caja"]
    assert len(cajas) == 1
    P0 = np.array([[-20.0, 0.0, 500.0]])
    assert TE.TELAS[E] == ("bandera", "aguja")
    assert np.allclose(mece33.VIENTOS[E](None).velocidad(P0, 3.0), TE.viento(E, None).velocidad(P0, 3.0))


# --------------------------------------------------------------------------
# El fugitivo que sostiene la lona de la leña
# --------------------------------------------------------------------------
def tirado(W, palo, d, cae, T, aviso=print):
    """Lo que hace la cuerda al soltar el nudo, sin motor: nada, y al final la esquina se va hacia `cae`."""
    n = {"cuelga": 5, "viento": 30, "tirón": 10, "cae": 20}
    X = [W]
    for k in range(1, 66):
        f = max(k - 45, 0) / 20
        w = np.linspace(0.0, 1.0, len(W))[:, None] ** 4
        X.append(W + f * w * (np.asarray(cae) - W[-1]))
    return {"X": X, "partes": n, "fallas": [], "medidas": {}}


@pytest.fixture(scope="module")
def lona():
    l = L.lugar("lena")
    p = next(q for _, slug, q in l.nudos if slug == "fugitivo")
    o, T = l.objeto("poste").datos, np.asarray(p["esquina"], float)
    M, d = EF.en_el_poste(o, 70.0, T, 5.5)
    # El firme, el seno alrededor del poste y el chicote que cuelga; al tomar cuerda el nudo, el firme se acorta 20 d.
    X = por([(1.6, -44, .5), (1.6, -20, .5), (1.6, -8, 1), (1, -5, 5), (0, 0, 10.5), (-1, 5, 5.5), (-1.5, 0, .5), (-3, -5, 5), (-5, -6, 6), (-20, -6.5, 6), (-40, -6.5, 6)])
    n = len(X) - 100
    toma = [X[round(100 * k / 60):][:n] for k in range(61)]
    Xs = [X[:n]] * 40 + toma + [toma[-1]] * 60
    fases = {"paso 1": (0, 10), "paso 2": (10, 40), "paso 3": (40, 100), "paso 4": (100, 130), "apretar": (130, 160)}
    mundo = [EF.colgado(P.en_el_mundo(M, x)[::-1], np.array([*o["en"], 70.0])) for x in Xs]
    palo = EF.Palo(tuple(o["en"]), o["r"], o["alto"])
    pila = l.objeto("lona-pila").datos["pila"]
    return EF.armar(mundo, fases, [], palo, d, T, np.array([-.5, -.2, .8]), EF.cae_la_esquina(pila, T), 0.2, motor=tirado, aviso=CALLA), T, pila


def test_la_lona_tiene_las_fases_que_piden_sus_planos(lona):
    e, _, _ = lona
    orden = [*(f"paso {k}" for k in range(1, 5)), "apretar", "viento", "soltar", "caer la cuerda"]
    assert list(e.fases) == orden and all(e.fases[a][1] == e.fases[b][0] for a, b in zip(orden, orden[1:]))
    assert e.fases["caer la cuerda"][1] == len(e.X) - 1 == len(e.cuerdas["linea"]["pos"]) - 1
    for p in PL.PLANOS[EF.ESCENA]:
        for m in p.motor:
            assert m.de in e.fases and (m.a or m.de) in e.fases
    assert e.fallas == []


def test_la_amarra_apunta_a_donde_va_su_cuerda():
    """Cuando la cuerda pasa de tirante a colgar, la amarra gira con ella: la junta no se quiebra."""
    s = np.arange(0.0, 20.0, 0.15)[:, None]
    van = [_dir(np.radians(a)) for a in np.r_[np.zeros(30), np.linspace(0.0, 80.0, 90), np.full(30, 80.0)]]
    R = EF.como_tira([(s * v)[::-1] for v in van], 0.15)
    assert np.allclose(R[0], np.eye(3)) and np.allclose(R @ np.swapaxes(R, 1, 2), np.eye(3))
    assert max(np.degrees(np.arccos(min(1.0, float(r @ van[0] @ v)))) for r, v in zip(R, van)) < 4.0


def _dir(a):
    return np.array([-np.cos(a), 0.0, -np.sin(a)])


def test_la_cuerda_de_la_lona_va_del_nudo_a_la_esquina_y_cuelga_lo_que_le_sobra(lona):
    e, T, _ = lona
    for k in range(0, e.fases["viento"][1], 11):
        Q = e.cuerdas["linea"]["pos"][k]
        Q = Q[np.isfinite(Q).all(1)]
        assert np.allclose(Q[0], e.X[k][-1], atol=0.03), k
        assert np.linalg.norm(Q - T, axis=1).min() < 1.2, k                    # la amarra rodea la esquina
    baja = [float(np.nanmin(e.cuerdas["linea"]["pos"][k][:, 2])) for k in (0, 100, e.fases["apretar"][1])]
    assert 3.0 < baja[0] < baja[1] - 5.0 and baja[1] <= baja[2] + 1.0


def test_la_esquina_de_la_lona_esta_quieta_hasta_que_el_nudo_se_suelta(lona):
    e, T, pila = lona
    q = e.datos["esquina"]
    E = np.asarray(q["pos"])
    assert q["desde"] == e.fases["viento"][0] and len(E) == len(e.X) - q["desde"]
    n = e.fases["viento"][1] - q["desde"]
    assert np.allclose(E[:n + 1], T, atol=1e-3)
    assert np.linalg.norm(E[-1] - T) > 10.0 and E[-1][2] < T[2]
    fuera = np.abs(E[:, :2] - pila["centro"]) - np.asarray(pila["medidas"][:2]) / 2
    assert np.all(fuera.max(1) > 0.5)                                          # nunca dentro de la pila


def test_la_lona_solo_tira_mas_y_nunca_menos():
    F = EF.tira_la_lona(np.array([-104.0, 27.0, 52.0]), 85.0, EF.VIENTO_S)
    assert len(F) == round(EF.VIENTO_S * 60) + 1
    assert np.all(np.diff(F) >= -1e-9) and F[-1] == pytest.approx(EF.TIRA) and 0.5 < F[0] < 4.0


def test_la_punta_que_la_mano_dobla_no_cuelga():
    F = np.array([0.0, 0.0, 70.0])
    recta = np.linspace([80.0, 0.0, 70.0], [0.0, 0.0, 70.0], 400)
    assert EF.colgado(recta, F)[0, 2] < 45.0 and P.quiebre(EF.colgado(recta, F))[0] < 5.0
    s = np.linspace(0.0, 1.0, 400)[:, None]
    doblada = np.where(s < 0.5, [[20.0, 0.0, 70.0]] + s * [[80.0, 0.0, 0.0]], [[60.0, 3.0, 70.0]] + (s - 0.5) * [[-120.0, 0.0, 0.0]])
    C = EF.colgado(doblada, F)
    assert np.linalg.norm(C - doblada, axis=1).max() < 4.0 and abs(C[0, 2] - 70.0) < 0.1


def test_el_codo_de_la_ficha_se_redondea_sin_cambiar_de_largo():
    F = np.zeros(3)
    codo = P.remuestrear(np.array([[40.0, 12.0, 0.0], [14.0, 0.0, 0.0], [5.0, 0.0, 0.0]]), 0.2)
    C = EF.redondo(codo, F)
    assert P.quiebre(codo)[0] > 15.0 and P.quiebre(C)[0] < 4.0
    assert P.largo(C) == pytest.approx(P.largo(codo), abs=1e-6)
    assert np.allclose(C[np.linalg.norm(codo, axis=1) < 6.0], codo[np.linalg.norm(codo, axis=1) < 6.0])


def test_el_motor_de_la_lona_tira_de_la_cuerda_y_la_mano_suelta_el_chicote():
    """Una cuerda corta que solo pasa por delante del poste: la lona se la lleva hacia `cae` y nada la detiene."""
    palo = EF.Palo((0.0, 0.0), 4.5, 150.0)
    W = np.linspace([8.0, 12.0, 20.0], [8.0, -28.0, 20.0], 101)
    q = EF.Tirada(W, palo, [0.0, -1.0, 0.0], W[-1] + [0.0, -10.0, -3.0])
    assert q.sigue(0.1, lambda t: EF.SOSTIENE, 0.0) == 6
    assert np.linalg.norm(q.x[-1] - W[-1]) < 0.1 and np.allclose(q._giro(), np.eye(3), atol=0.05)
    q.sigue(0.5, lambda t: 15.0, 45.0)
    assert len(q.out.X) == 37
    assert 2.0 < q.lleva <= q.recorre + 1e-9 and (q.x[-1] - W[-1]) @ q.va > 1.5
    assert not q.abraza()


def test_el_dibujo_el_viento_y_la_previa_de_la_lona(lona):
    from nudos import mece33
    from nudos.telas33 import pieza as TE
    e, T, _ = lona
    E = EF.ESCENA
    assert DI.ESTILO.get(E, "real") == L.LENA_ESTILO
    assert "fugitivo" not in [n[1] for n in DI.lugar_sin_su_nudo(E, "fugitivo").nudos]
    lin = EPv.linea(e, E)
    assert {t for _, t in lin} == {t for p in PL.PLANOS[E] for _, t in p.camara}
    k = len(e.X) - 1
    assert len(DI.chicotes(e, k, DI.CHICOTES[E])) == 2
    objetos = EPv.objetos_previa(E, e, [0, k])
    assert [o["tipo"] for o in objetos[:2]] == ["cilindro", "caja"] and len(objetos) > 50
    P0 = np.array([[-90.0, 60.0, 60.0]])
    assert TE.TELAS[E] == ("lona-pila", "fugitivo")
    assert np.allclose(mece33.VIENTOS[E](None).velocidad(P0, 3.0), TE.viento(E, None).velocidad(P0, 3.0))
    # La tela sigue a la esquina, y la huella cambia si la esquina va por otra parte.
    va, k0 = TE._esquina(e, e.fases["viento"][0]), e.fases["viento"][0]
    assert np.allclose(va(0.0), T, atol=1e-3) and np.allclose(va((k - k0) / 60), e.datos["esquina"]["pos"][-1])


# --------------------------------------------------------------------------
# La punta con su refuerzo, que pasa por el ojal
# --------------------------------------------------------------------------
@pytest.fixture(scope="module")
def punta():
    """La escena con un cordel de mentira: una hélice en el cabo de la ficha, de radio 3, con sus dos puntas."""
    from nudos import utileria as U
    l = L.lugar("comedor")
    z = l.lona
    V, _, _ = U.toldo(z["esquinas"], z["lado"], z["n"], z["cumbrera"], z["ancho"])
    G, N = U.punto_uv(V, z["n"], *U.uv_ojales(z["lado"])[L.OJAL_ALGODON])
    N = N if N[2] >= 0 else -N
    a = np.linspace(0.0, 18 * np.pi, 3000)
    vueltas = np.column_stack([-12.5 + a / (2 * np.pi), -3.5 * np.sin(a), 4.0 + 3.5 * np.cos(a)])
    X = P.unir(np.linspace([-25.0, 0.0, 7.5], vueltas[0], 60), vueltas, np.linspace(vueltas[-1], [5.0, 0.0, 7.5], 60))
    h = P.largo(X) / round(P.largo(X) / 0.2)
    X = P.remuestrear(X, h)
    fases = {f"paso {k}": (10 * (k - 1), 10 * k) for k in range(1, 7)}
    t = PL.TOMAS["comedor"]["algodon-cerca"]
    e = ER.armar([X] * 61, list(np.linspace(60.0, (len(X) - 1) * h, 61)), fases, [], X[60:-60], 4.0, G, N,
                 l.objeto("estaca").datos, U.OJAL_BORDE, t["mira"], t["pos"], h, aviso=CALLA)
    return e, G, N, np.asarray(t["mira"], float), h


def _fuera_del_ojal(C, G, N):
    """La cuerda de algodón, de su punta a donde pasa por el ojal: vacía si la punta está debajo."""
    d = np.linalg.norm(C - G, axis=1)
    i = int(np.argmin(d))
    return C[:i] if i > 3 else C[:0]


def test_la_punta_tiene_las_fases_que_piden_sus_planos_y_ninguna_falla(punta):
    e, _, _, _, _ = punta
    assert list(e.fases) == [*(f"paso {k}" for k in range(1, 7)), "pasar"]
    assert e.fases["pasar"] == (61, len(e.X) - 1) and len(e.cuerdas["algodon"]["pos"]) == len(e.X) == len(e.visible)
    for p in PL.PLANOS[ER.ESCENA]:
        for m in p.motor:
            assert m.de in e.fases and (m.a or m.de) in e.fases
    assert 5.5 < (e.fases["pasar"][1] - e.fases["pasar"][0]) / P.FPS < 8.0       # sus planos esperan unos 6 s
    assert e.fallas == []


def test_el_refuerzo_se_ata_en_la_mira_de_sus_tomas_y_a_lo_ancho_del_cuadro(punta):
    e, _, _, mira, _ = punta
    X = np.asarray(e.X[0])
    assert np.linalg.norm(X.mean(0) - mira) < 1.5
    v = mira - np.asarray(PL.TOMAS["comedor"]["algodon-cerca"]["pos"])
    eje = X[-1] - X[0]
    assert abs(eje @ v) / np.linalg.norm(eje) / np.linalg.norm(v) < 0.05
    assert np.cross(v, [0.0, 0.0, 1.0]) @ eje > 0.0                              # la punta, a la derecha, como en la ficha


def test_el_cordel_ya_esta_cortado_desde_el_primer_cuadro_de_la_toma_nueva(punta):
    e, _, _, _, h = punta
    n = e.fases["pasar"][0]
    s = ER.GROSOR / 6
    assert P.largo(e.cuerda(n)) == pytest.approx(P.largo(e.cuerda(n - 1)) - 120 * h * s, abs=0.1)
    assert np.allclose(e.cuerdas["algodon"]["pos"][n], e.cuerdas["algodon"]["pos"][n - 1])      # y nada más se mueve
    assert len(DI.chicotes(e, n - 1, DI.CHICOTES[ER.ESCENA])) == 3
    assert len(DI.chicotes(e, n, DI.CHICOTES[ER.ESCENA])) == 1                   # sin cinta: solo la del nudo de la estaca


def test_la_punta_pasa_por_el_ojal_varias_veces_y_al_final_cuelga(punta):
    e, G, N, _, _ = punta
    A = e.cuerdas["algodon"]["pos"]
    arriba = np.array([(C[0] - G) @ N > 0.0 or np.linalg.norm(C[0] - G) > 6.0 for C in A[e.fases["pasar"][0]:]])
    assert np.count_nonzero(~arriba[:-1] & arriba[1:]) == ER.PASADAS + 1
    fin = A[-1]
    assert np.allclose((fin[0] - fin[10]) / np.linalg.norm(fin[0] - fin[10]), [0.0, 0.0, -1.0], atol=0.02)
    largos = [P.largo(C) for C in A]
    assert max(largos) - min(largos) < 0.3
    assert min(C[:, 2].min() for C in A) > 2.0                                   # nunca llega a la tierra


def test_la_ultima_toma_de_cerca_enfoca_la_punta_que_cuelga(punta):
    """Con luz, el refuerzo salía borroso: la cámara enfocaba donde lo tenía la mano, 25 d más cerca."""
    e, _, _, _, _ = punta
    ultima = next(p for p in PL.PLANOS[ER.ESCENA] if p.clave == "punta-entera").camara[0][1]
    T = PL.TOMAS["comedor"]
    pos, mira, antes = (np.asarray(v, float) for v in (T[ultima]["pos"], T[ultima]["mira"], T["algodon-cerca"]["mira"]))
    va = (mira - pos) / np.linalg.norm(mira - pos)
    assert np.allclose(pos, T["algodon-cerca"]["pos"])                           # el mismo encuadre
    assert np.allclose(va, (antes - pos) / np.linalg.norm(antes - pos), atol=1e-3)
    assert np.abs((e.cuerda(len(e.X) - 1) - mira) @ va).max() < 4.0


def test_la_cuerda_de_algodon_no_se_mete_en_la_lona(punta):
    e, G, N, _, _ = punta
    f = G * [1.0, 1.0, 0.0]
    f = f - (f @ N) * N
    f /= np.linalg.norm(f)
    borde = 3.5
    for C in e.cuerdas["algodon"]["pos"][::4]:
        Q = _fuera_del_ojal(C, G, N) - G
        al_borde, alto = Q @ f, Q @ N
        encima = (al_borde < borde) & (np.linalg.norm(Q, axis=1) > 2.4)
        assert np.all(alto[encima] > ER.GROSOR / 2)
        assert np.all(np.hypot(al_borde - borde, alto)[~encima & (np.linalg.norm(Q, axis=1) > 2.4)] > ER.GROSOR / 2)
        # Por el aro, casi derecha: su hueco es apenas más ancho que la cuerda.
        aro = np.abs(alto) < 0.3
        assert np.all(np.linalg.norm(Q[aro] - alto[aro, None] * N, axis=1)[np.linalg.norm(Q[aro], axis=1) < 1.5] < 0.3)


def test_el_refuerzo_va_pegado_a_la_punta_y_no_se_estira(punta):
    e, _, _, _, h = punta
    n = e.fases["pasar"][0]
    t0 = np.linalg.norm(np.diff(e.cuerda(n), axis=0), axis=1)
    assert np.median(t0) == pytest.approx(h * ER.GROSOR / 6, rel=0.01)
    for k in range(n, len(e.X), 5):
        X, C = e.cuerda(k), e.cuerdas["algodon"]["pos"][k]
        t = np.linalg.norm(np.diff(X, axis=0), axis=1)
        assert abs(t - t0).max() < 0.01, k
        d = np.linalg.norm(X[::20, None] - C[None, :40], axis=2).min(1)
        assert 0.8 < d.min() and d.max() < 0.95, k                               # sobre la cuerda, ni adentro ni en el aire


def test_el_dibujo_y_la_previa_de_la_punta(punta, tmp_path):
    e, _, _, _, _ = punta
    E = ER.ESCENA
    s = ER.GROSOR / 6
    assert e.datos["grosores"] == {"X": s, "algodon": ER.GROSOR} and L.ALGODON == ER.GROSOR
    assert not [n for n in DI.lugar_sin_su_nudo(E, "refuerzo-de-cabo").nudos if n[1] == "refuerzo-de-cabo"]
    ancho = {}
    for m in DI.cuadros_de(e, len(e.X) - 1, tmp_path, "real", {}, DI.CHICOTES[E]):
        V = np.load(m["malla"])
        ancho[m["nombre"].rsplit("-", 1)[0]] = (m["estilo"], V[V.files[0]].shape)
    assert ancho["algodon"][0] == "real-claro" and ancho["cuerda"][0] == "real"
    lin = EPv.linea(e, E)
    assert {t for _, t in lin} == {t for p in PL.PLANOS[E] for _, t in p.camara}
    assert len(EPv.objetos_previa(E, e, [0])) > 50
