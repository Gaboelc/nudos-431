"""Las escenas de «En la práctica» del grupo 2 (plan del 25 dic): la driza en la cornamusa y el destorcedor de la
bandera, con cuerdas de mentira.

El atado de verdad, con el motor, se revisa al armar cada escena; aquí se cuida lo que pone la escena.
"""
import numpy as np
import pytest
from scipy.interpolate import CubicSpline

from nudos import lugares as L
from nudos import planos as PL
from nudos.escenas33 import aguja as EA, cornamusa as EC, dibujo as DI, previa as EPv, puesto as P, redondo as RE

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


def test_la_cola_cuelga_o_queda_como_en_la_ficha_sin_estirarse():
    X = por([(-3, 0, 170), (-3, 0, 150), (-3, 3, 140), (-3, 6, 150), (-3, 6, 170), (-3, 9, 175), (-3, 12, 170), (-3, 12, 150)])
    assert np.allclose(EC.colgando(X, 0.0), X)
    abajo = EC.colgando(X, 1.0)
    assert np.allclose(abajo[:, :2], X[0, :2], atol=1e-6) and np.all(np.diff(abajo[:, 2]) < 0)
    for w in (0.2, 0.5, 0.8):
        assert np.allclose(np.linalg.norm(np.diff(EC.colgando(X, w), axis=0), axis=1), np.linalg.norm(np.diff(X, axis=0), axis=1))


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
