"""Las escenas de «En la práctica» de los 33 (nudos/escenas33): el atado puesto en su lugar (la pieza 0), la cuerda que
se tensa (la pieza 1) y la escena del ballestrinque en el perímetro. Sin el atado del motor: un nudo de mentira, unas
vueltas alrededor del poste de la ficha con su firme y su chicote, atado en unos pocos cuadros. Solo la prueba de
`tensar` corre el motor, con un tramo corto."""
import math
import os
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import lugares as L
from nudos import planos as PL
from nudos.escenas33 import ESCENAS, perimetro as E, puesto as P
from nudos.escenas33.tensar import Tensada, comba, tensar


@dataclass
class _Tramo:
    n: int
    X: list
    fallas: list
    visible: list | None = None


def _nudo(apretado: float) -> np.ndarray:
    """Un nudo de mentira en el marco de la ficha: el firme llega acostado, da dos vueltas al poste (eje x, a zc) y el
    chicote sale; con `apretado` de 0 a 1 las vueltas se cierran sobre el poste. Sin esquinas: el firme entra a las
    vueltas y el chicote sale de ellas con su dirección."""
    from nudos.utileria import _bezier
    zc, r = 2.5, 2.0 + 1.5 * (1 - apretado)
    t = np.linspace(0, 4 * np.pi, 160)
    vueltas = np.column_stack([np.linspace(-3, 3, len(t)), -r * np.sin(t), zc + r * np.cos(t)])
    entra = (vueltas[1] - vueltas[0]) / np.linalg.norm(vueltas[1] - vueltas[0])
    sale = (vueltas[-1] - vueltas[-2]) / np.linalg.norm(vueltas[-1] - vueltas[-2])
    firme = _bezier([16.0, -12.5, 0.5], [-1.0, 0, 0], vueltas[0], entra, 60)[:-1]
    chicote = vueltas[-1] + np.linspace(0, 9.0, 30)[1:, None] * sale
    return np.vstack([firme, vueltas, chicote])


def _tramos(n_pasos: int = 3, cuadros: int = 5) -> list:
    out = []
    pasos = np.linspace(0, 1, n_pasos + 1)
    for k in range(n_pasos):
        n = k + 2
        a, b = pasos[k], pasos[k + 1]
        out.append(_Tramo(n, [_nudo(a + (b - a) * i / (cuadros - 1)) for i in range(cuadros)], []))
    return out


def _pies():
    l = L.lugar("tienda")
    return [l.objeto(f"perimetro-{k}").datos["pie"] for k in range(1, 9)]


def _sin_motor(Q, **_):
    """Tensar sin el motor: la cuerda sube hacia la recta de golpe en unos cuadros, con los mismos nodos, sin mover sus
    puntas ni la dirección con que llega a ellas."""
    Q = np.asarray(Q, float)
    recta = np.linspace(Q[0], Q[-1], len(Q))
    cerca = np.sin(np.linspace(0, np.pi, len(Q)))[:, None] ** 2
    return Tensada([Q + (recta - Q) * cerca * w for w in np.linspace(0, 0.8, 6)], [], {"termina": "detenida"})


@pytest.fixture(scope="module")
def escena():
    tramos = _tramos(4)
    tramos.append(_Tramo(6, [_nudo(1.0)] * 3, []))   # el apretado
    Xs, fases, fallas = P.seguidos(tramos, 5, 0.2)
    return E.armar(Xs, fases, fallas, _pies(), 2.5, L.PERIMETRO_ALTO, E.COMBA, tensar=_sin_motor,
                   aviso=lambda *_: None)


def test_seguidos_pone_el_paso_1_quieto_al_principio():
    Xs, fases, _ = P.seguidos(_tramos(3, 5), 4, 0.2)
    n0 = int(round(P.PASO_1 * P.FPS))
    assert fases["paso 1"] == (0, n0)
    assert fases["paso 2"] == (n0, n0 + 4)
    assert fases["paso 4"][1] == len(Xs) - 1
    assert all(np.array_equal(Xs[i], Xs[0]) for i in range(n0 + 1))


def test_repartir_va_de_punta_a_punta_con_nan_al_final():
    C = np.linspace([0.0, 0.0, 0.0], [10.0, 0.0, 0.0], 50)
    Q = P.repartir(C, 1.5, 12)
    ok = np.all(np.isfinite(Q), axis=1)
    assert ok[:8].all() and not ok[8:].any()
    assert np.allclose(Q[0], C[0]) and np.allclose(Q[7], C[-1])
    assert np.diff(Q[:8, 0]).max() <= 1.5 + 1e-9
    with pytest.raises(ValueError):
        P.repartir(C, 1.5, 5)


def test_la_curva_no_baja_de_la_tierra():
    C = P.curva([0, 0, 50.0], [1, 0, 0], [400, 0, 50.0], [1, 0, 0], comba=200.0)
    assert C[:, 2].min() >= P.SUELO - 1e-12


def test_cada_ballestrinque_queda_en_su_estaca_con_las_puntas_hacia_las_de_al_lado(escena):
    Xf = _nudo(1.0)
    i_f, i_c = P.cortes(Xf)
    pies = _pies()
    for k, M in enumerate(E.matrices(Xf, i_f, i_c, 2.5, pies, L.PERIMETRO_ALTO)):
        assert np.allclose(M[:3, :3] @ M[:3, :3].T, np.eye(3)) and np.linalg.det(M[:3, :3]) > 0.999   # sin espejo
        eje = P.en_el_mundo(M, [[-3, 0, 2.5], [3, 0, 2.5]])
        assert np.allclose(eje[:, :2], np.asarray(pies[k])[:2])                                         # en la estaca
        antes = np.asarray(pies[k - 1]) - pies[k]
        f = M[:3, :3] @ P.salida(Xf, i_f, -1)
        assert f[:2] @ antes[:2] > 0                                                         # el firme, hacia la de antes


def test_la_escena_tiene_las_fases_que_piden_sus_planos(escena):
    motores = [m for p in PL.PLANOS["perimetro-de-estacas"] for m in p.motor]
    motores += [m for planos in PL.REEL["perimetro-de-estacas"] for p in planos for m in p.motor]
    for m in motores:
        assert PL.fase({"fases": escena.fases}, m.de) is not None, m.de
        assert PL.fase({"fases": escena.fases}, m.a or m.de) is not None, m.a


def test_las_fases_van_seguidas_y_cubren_la_escena(escena):
    orden = ["paso 1", "paso 2", "paso 3", "paso 4", "paso 5", "apretar", "llevar", "tensar", "las otras estacas"]
    for a, b in zip(orden, orden[1:]):
        assert escena.fases[a][1] == escena.fases[b][0]
    assert escena.fases["las otras estacas"][1] == len(escena.X) - 1


def test_las_cuerdas_se_juntan_y_cubren_hasta_el_final(escena):
    assert escena.fallas == []
    F = len(escena.X)
    nombres = {f"nudo-{k}" for k in E.ORDEN} | {"llega"}
    assert nombres <= set(escena.cuerdas)
    for c in escena.cuerdas.values():
        assert c["desde"] + len(c["pos"]) == F
        assert np.all(np.isfinite(c["pos"][:, 0]))        # el principio de cada cuerda siempre se ve


def test_al_final_todos_los_tramos_quedan_con_su_comba(escena):
    assert E.COMBA == 3.0 and L.PERIMETRO_COMBA == 6.0        # tensos solo en la escena (Gabriel, 23 dic: «Todos tensos»)
    for nombre, c in escena.cuerdas.items():
        if nombre.startswith("tramo-"):
            assert comba(c["pos"][-1]) == pytest.approx(E.COMBA, abs=0.3), nombre
    # El firme del nudo de mentira sale casi de lado y la que llega de la 1 sube al salir: no puede colgar más que las otras.
    assert comba(escena.cuerdas["llega"]["pos"][-1]) < E.COMBA + 0.3
    floja = escena.cuerdas[f"tramo-{E.FOCAL}-{E.ORDEN[0]}"]
    antes = floja["pos"][escena.fases["tensar"][0] - floja["desde"]]
    assert comba(antes) == pytest.approx(E.FLOJA, abs=1.0)


def test_cada_tramo_se_tensa_antes_de_cerrar_su_nudo_y_despues_no_se_mueve(escena):
    """Gabriel, 23 dic: una vez hechos los nudos, en la vida real no se puede tensar toda la cuerda. Se mira aquí en cada
    cuadro, sin `quietos`, que es la medida de la escena."""
    linea, F = escena.medidas["linea"], len(escena.X)
    llega = escena.cuerdas["llega"]["pos"]                    # de la 1 a la 2: tensa desde antes del paso 1
    hecho = escena.fases["apretar"][1]
    assert all(comba(llega[fr]) < E.COMBA + 0.3 for fr in range(hecho + 1))
    assert all(np.array_equal(llega[fr], llega[hecho], equal_nan=True) for fr in range(hecho, F))
    cadena = (E.FOCAL, *E.ORDEN)
    for a, b in zip(cadena, cadena[1:]):
        c = escena.cuerdas[f"tramo-{a}-{b}"]
        empieza, hecho = linea[f"atar {b}"]
        Q = c["pos"][hecho - c["desde"]:]
        assert len(Q) == F - hecho and all(np.array_equal(q, Q[0], equal_nan=True) for q in Q), (a, b)
        if a != E.FOCAL:                                      # la de la 2 a la 3 la tensa el motor
            assert comba(c["pos"][empieza - c["desde"]]) == pytest.approx(E.COMBA, abs=0.3), (a, b)
    assert linea["tensar"][1] == linea[f"atar {E.ORDEN[0]}"][0] and linea["tensar"][0] >= escena.fases["apretar"][1]


def test_el_perimetro_deja_ver_la_estaca_a_donde_se_tensa():
    """En «llevar» y en «tensar» se ven la estaca del nudo y la siguiente, en los dos formatos (en el vertical, la siguiente
    quedaba fuera justo al tensar)."""
    l = L.lugar("tienda")
    for asp, area in ((16 / 9, None), (9 / 16, (0.05, 0.22, 0.95, 0.62))):
        for toma in ("perimetro", "perimetro-tenso"):
            c = PL.tomas(l, None, asp, area)[toma]
            p = np.asarray(c["pos"])
            f = np.asarray(c["target"]) - p
            f = f / np.linalg.norm(f)
            r = np.cross(f, [0, 0, 1])
            r = r / np.linalg.norm(r)
            for x, y in ((q[0], q[1]) for q in (l.objeto(f"perimetro-{k}").datos["pie"] for k in (2, 3))):
                d = np.array([x, y, 50.0]) - p
                t = float(np.tan(np.radians(c["fov"]) / 2))
                u, v = d @ r / (d @ f) / t / asp, d @ np.cross(r, f) / (d @ f) / t
                assert abs(u) < 0.86 and abs(v) < 0.9, (asp, toma, x, u, v)


def test_ningun_viento_de_la_tienda_pasa_detras_del_nudo_del_perimetro():
    """En las tomas de cerca, un viento cruzaba detrás del nudo y parecía otra cuerda atada ahí (Gabriel, 23 dic)."""
    l = L.lugar("tienda")
    g = np.linspace(0.0, 2 * np.pi, 24, endpoint=False)
    nudo = np.vstack([np.column_stack([2.5 * np.cos(g), -425.0 + 2.5 * np.sin(g), np.full(24, z)]) for z in (47.0, 50.0, 53.0)])
    vientos = [v for v in next(d for n, _, d in l.nudos if n == "vientos")["vientos"] if v["estaca"]]
    lineas = []
    for v in vientos:                                     # el viento llega a su estaca a unos 8 d del suelo; y la estaca
        anilla, estaca = l.objeto(v["anilla"]).datos["centro"], l.objeto(v["estaca"]).datos
        lineas += [np.linspace(anilla, np.add(estaca["pie"], [0.0, 0.0, 8.0]), 300), np.linspace(estaca["pie"], estaca["b"], 60)]
    assert lineas

    def cerca(c, asp):
        p = np.asarray(c["pos"], float)
        f = np.asarray(c["target"], float) - p
        lejos = np.linalg.norm(f)
        f = f / lejos
        r = np.cross(f, [0.0, 0.0, 1.0])
        r /= np.linalg.norm(r)

        def en(X):
            d = X[(X - p) @ f > 5.0] - p
            return np.column_stack([d @ r, d @ np.cross(r, f)]) / (d @ f)[:, None] * lejos       # en diámetros, a la altura del nudo
        K = en(nudo)
        # Lo que queda a espaldas de la cámara no cuenta.
        return min((np.linalg.norm(K[:, None] - Y[None], axis=-1).min() for Y in map(en, lineas) if len(Y)), default=np.inf)
    for toma in ("estaca", "estaca-gira", "estaca-cerca", "estaca-diagonal", "estaca-diagonal-cerca"):
        for asp, area in ((16 / 9, None), (9 / 16, (0.05, 0.22, 0.95, 0.62))):
            c = PL.tomas(l, None, asp, area)[toma]
            assert cerca(c, asp) > 3.0, (toma, asp, cerca(c, asp))
    antes = {"pos": (-45.0, -470.0, 66.0), "target": (0.0, -425.0, 48.0)}
    assert cerca(antes, 16 / 9) < 0.5


def test_la_diagonal_se_ve_mientras_la_voz_la_nombra_y_ningun_corte_cambia_la_cuerda_de_lado():
    """Desde afuera se veían las dos vueltas de atrás mientras la voz decía «La diagonal pasa por encima» (la gestora, 23 dic)."""
    t = PL.tomas(L.lugar("tienda"), None, 16 / 9)
    D = np.array([-0.09, 1.0])                            # hacia dónde mira la diagonal en la estaca, medido en la pieza del motor

    def de_frente(toma):
        c = np.subtract(t[toma]["pos"], t[toma]["target"])
        return float(c[:2] @ D / np.linalg.norm(c[:2]))

    def lado(toma):                                       # de qué lado del cuadro queda el firme, que va hacia −x
        f = np.subtract(t[toma]["target"], t[toma]["pos"])
        return np.sign(np.cross(f, [0.0, 0.0, 1.0]) @ [-1.0, 0.0, 0.0])
    assert de_frente("estaca-diagonal") > 0.7 and de_frente("estaca-diagonal-cerca") > 0.7
    assert de_frente("estaca-cerca") < 0.0                # como estaba
    planos = {p.clave: [n for _, n in p.camara] for p in PL.PLANOS["perimetro-de-estacas"]}
    assert planos["por-que"][0] == planos["por-que"][1] == "estaca-diagonal-cerca"
    orden = [planos[p] for p in ("atar", "por-que", "llevar", "tensar", "estaca-tensa", "lejos")]
    for a, b in zip(orden, orden[1:]):
        assert lado(a[-1]) == lado(b[0]), (a[-1], b[0])


def test_la_cuerda_cuelga_de_la_mano_en_todos_los_tramos(escena):
    """Entre las otras estacas iba acostada: con la mano en el aire hacía un trapecio y una V (la gestora, 23 dic)."""
    linea, cadena = escena.medidas["linea"], (E.FOCAL, *E.ORDEN)
    for a, b in zip(cadena, cadena[1:]):
        c = escena.cuerdas[f"tramo-{a}-{b}"]
        a0, a1 = linea[f"caminar {b}"]
        for fr in range(a0 + (a1 - a0) // 2, a1 + 1, 6):
            Q = c["pos"][fr - c["desde"]]
            Q = Q[np.all(np.isfinite(Q), axis=1)]
            assert comba(Q) <= E.FLOJA + 1.0 and P.quiebre(Q)[0] < 15.0, (a, b, fr)
        assert comba(c["pos"][a1 - c["desde"]]) == pytest.approx(E.FLOJA, abs=1.0), (a, b)


def test_un_tramo_que_se_mueve_con_sus_dos_nudos_hechos_es_una_falla(escena):
    n = escena.cuerdas["tramo-4-5"]
    hechos = {"principio": 0, "X": escena.fases["apretar"][1], **{f"nudo-{k}": escena.medidas["linea"][f"atar {k}"][1] for k in E.ORDEN}}
    assert E.quietos(escena.cuerdas, hechos) == []
    movida = {**n, "pos": n["pos"].copy()}
    movida["pos"][-1, 5, 2] += 0.5
    fallas = E.quietos({**escena.cuerdas, "tramo-4-5": movida}, hechos)
    assert len(fallas) == 1 and fallas[0].startswith("tramo-4-5: se mueve en el cuadro")
    antes = {**n, "pos": n["pos"].copy()}
    antes["pos"][hechos["nudo-5"] - n["desde"] - 1, 5, 2] += 0.5       # mientras se ata, sí puede
    assert E.quietos({**escena.cuerdas, "tramo-4-5": antes}, hechos) == []


def test_la_cuerda_que_tira_la_mano_termina_en_el_firme_del_nudo_que_sigue():
    p, t = np.array([100.0, 0.0, 50.0]), np.array([1.0, 0.0, 0.0])
    Q = np.column_stack([np.linspace(0.0, 106.0, 72), np.full(72, 0.4), np.full(72, 50.0)])     # 6 d más allá y 0,4 al lado
    R = E._hasta(Q, p, t)
    assert np.allclose(R[-1], p) and np.allclose(R[:50], Q[:50]) and P.quiebre(R)[0] < 3.0
    assert np.allclose(E._hasta(Q[:60], Q[59], t), Q[:60])              # sin pasar de p, queda igual


def test_el_nudo_de_la_estaca_2_no_se_mueve_despues_del_apretado(escena):
    """Su cola se acomoda hacia la estaca 3 mientras la mano camina; el nudo, no."""
    f = escena.fases["apretar"][1]
    i_f, i_c = P.cortes(_nudo(1.0))
    j = i_c - i_f
    assert all(np.array_equal(escena.X[k][:j + 1], escena.X[f][:j + 1]) for k in range(f, len(escena.X)))
    g = escena.medidas["linea"][f"caminar {E.ORDEN[0]}"][1]
    assert all(np.array_equal(escena.X[k], escena.X[g]) for k in range(g, len(escena.X)))
    cola = escena.X[g][j:]
    assert np.diff(cola, axis=0)[-1] @ [1.0, 0.0, 0.0] > 0          # termina derecho hacia la estaca 3 (+x)


def test_la_escena_esta_en_ESCENAS():
    assert {"perimetro-de-estacas", "linterna-en-la-entrada", "saco-de-arroz", "viento-a-la-estaca",
            "driza-en-la-roldana", "tendedero-largo", "tripode-del-fogon",
            "diagonales-de-la-mesa", "ojal-del-toldo", "viento-a-la-anilla", "balde-en-el-poste",
            "atado-de-lena", "viento-al-arbol"} <= set(ESCENAS)


def test_el_perimetro_se_tensa_casi_sin_aire_y_el_del_motor_queda_como_estaba(monkeypatch):
    """Lo que eligió Gabriel (22 dic) es solo del perímetro: `usar` y las demás escenas siguen con su aire."""
    from nudos.escenas33 import tensar as TE
    from nudos.fisica import usar as U
    visto, hoy = [], U.VISC_USO

    def falso(x, manos, **_):
        visto.append(U.VISC_USO)
        if len(visto) == 3:
            raise RuntimeError("falla")
        return SimpleNamespace(X=[np.asarray(x, float)] * 2, fallas=[], medidas={})

    monkeypatch.setattr(U, "usar", falso)
    Q = np.column_stack([np.arange(40.0), np.zeros(40), np.full(40, 50.0)])
    TE.tensar(Q, aire=E.TENSA_AIRE)
    TE.tensar(Q)
    with pytest.raises(RuntimeError):
        TE.tensar(Q, aire=E.TENSA_AIRE)
    assert visto == [E.TENSA_AIRE, hoy, E.TENSA_AIRE] and U.VISC_USO == hoy == 0.003
    pide = []
    tramos = _tramos(4) + [_Tramo(6, [_nudo(1.0)] * 3, [])]
    Xs, fases, fallas = P.seguidos(tramos, 5, 0.2)
    E.armar(Xs, fases, fallas, _pies(), 2.5, L.PERIMETRO_ALTO, E.COMBA, aviso=lambda *_: None,
            tensar=lambda q, **k: pide.append(k) or _sin_motor(q))
    assert [k["aire"] for k in pide] == [E.TENSA_AIRE]


def test_tensar_con_el_motor_deja_la_cuerda_mas_tensa_y_quieta_en_su_principio():
    a, b = np.array([0.0, 0.0, 50.0]), np.array([60.0, 0.0, 50.0])
    Q = P.repartir(P.curva(a, [1, 0, 0], b, [1, 0, 0], comba=6.0, mano=4.0), 1.5, 60)
    Q = Q[np.all(np.isfinite(Q), axis=1)]
    r = tensar(Q, fuerza=8.0, maximo=3.0)
    assert r.fallas == []
    assert comba(r.X[-1]) < comba(Q) - 2.0
    assert np.linalg.norm(r.X[-1][0] - Q[0]) < 0.1


def test_caer_deja_el_nudo_conserva_el_largo_y_baja_las_puntas():
    W = P.en_el_mundo(P.matriz(np.column_stack([[0, 0, 1.0], [0, 1.0, 0], [-1.0, 0, 0]]), [0, 0, 50.0]), _nudo(0.6))
    c = W[60:220].mean(axis=0)
    Y = P.caer(W, c)
    cerca = np.linalg.norm(W - c, axis=1) < P.CAE_DESDE
    assert np.allclose(Y[cerca], W[cerca])
    largo = lambda Q: np.linalg.norm(np.diff(Q, axis=0), axis=1).sum()   # noqa: E731
    assert largo(Y) == pytest.approx(largo(W), rel=1e-9)
    assert Y[0, 2] < W[0, 2] - 2.0 and Y[-1, 2] <= W[-1, 2] + 1e-9


def test_caer_no_brinca_si_la_cuerda_no_brinca():
    """El peso de cada tramo depende de dónde está, no de qué nodo es el último dentro del nudo."""
    M = P.matriz(np.column_stack([[0, 0, 1.0], [0, 1.0, 0], [-1.0, 0, 0]]), [0, 0, 50.0])
    cuadros = [P.en_el_mundo(M, _nudo(a)) for a in np.linspace(0, 1, 40)]
    c = cuadros[-1][60:220].mean(axis=0)
    antes = max(np.abs(b - a).max() for a, b in zip(cuadros, cuadros[1:]))
    caidos = [P.caer(W, c) for W in cuadros]
    despues = max(np.abs(b - a).max() for a, b in zip(caidos, caidos[1:]))
    assert despues < 3 * antes + 0.05


def test_quiebre_mide_el_angulo_entre_tramos_vecinos():
    esquina = np.array([[0.0, 0, 0], [1, 0, 0], [2, 0, 0], [2, 1, 0], [2, 2, 0]])
    assert P.quiebre(esquina) == (pytest.approx(90.0), 2)
    t = np.linspace(0, np.pi, 200)
    arco = np.column_stack([10 * np.cos(t), 10 * np.sin(t), np.zeros_like(t)])
    assert P.quiebre(arco)[0] < 1.0
    con_nan = np.vstack([esquina, np.full((3, 3), np.nan)])
    assert P.quiebre(con_nan)[0] == pytest.approx(90.0)
    # Un nodo repetido (una junta) no cuenta como tramo.
    assert P.quiebre(P.unir(esquina[:3], esquina[2:]))[0] == pytest.approx(90.0)


def test_la_curva_sale_y_llega_con_sus_direcciones_sin_esquinas():
    """Con asas cortas y una curva larga, la cuerda doblaba de golpe en la punta; ahora las asas se alargan."""
    a, b = np.array([0.0, 0.0, 50.0]), np.array([400.0, 0.0, 50.0])
    C = P.curva(a, [0, 0.6, 0.8], b, [0, 0.6, -0.8], comba=6.0, mano=10.0)
    for punta, t in ((C[1] - C[0], [0, 0.6, 0.8]), (C[-1] - C[-2], [0, 0.6, -0.8])):
        assert punta / np.linalg.norm(punta) @ t > 0.99
    assert P.quiebre(P.remuestrear(C, 1.5))[0] < P.QUIEBRE
    # La que baja a la tierra se asienta en ella doblando.
    C = P.curva(a, [1, 0, 0], b, [1, 0, 0], comba=200.0, mano=15.0)
    assert C[:, 2].min() >= P.SUELO - 1e-9
    assert P.quiebre(P.remuestrear(C, 1.5))[0] < P.QUIEBRE


def test_la_escena_no_tiene_quiebres(escena):
    assert escena.medidas["quiebre"] < P.QUIEBRE
    assert {"X", "llega", "llega / X", f"X / tramo-{E.FOCAL}-{E.ORDEN[0]}"} <= set(escena.medidas["quiebres"])


def test_quiebres_encuentra_una_esquina_en_una_junta(escena):
    """Una esquina donde la cuerda del nudo de la estaca 2 sigue en el tramo a la 3, en un solo cuadro."""
    clave = f"tramo-{E.FOCAL}-{E.ORDEN[0]}"
    c = escena.cuerdas[clave]
    fr = c["desde"] + len(c["pos"]) // 2
    pos = c["pos"].copy()
    T = pos[fr - c["desde"]]
    T[1] = T[0] + 1.5 * np.cross(T[1] - T[0], [0, 0, 1.0]) / np.linalg.norm(np.cross(T[1] - T[0], [0, 0, 1.0]))
    cuerdas = {**escena.cuerdas, clave: {**c, "pos": pos}}
    fallas, peor = E.quiebres(escena.X, cuerdas, len(escena.X))
    assert peor[f"X / {clave}"][1] == fr and peor[f"X / {clave}"][0] > 60
    assert any(f"X / {clave}" in f for f in fallas)


def test_tensar_reparte_el_doblez_donde_la_mano_toma_la_cuerda():
    a, b = np.array([0.0, 0.0, 50.0]), np.array([60.0, 0.0, 50.0])
    Q = P.repartir(P.curva(a, [1, 0, 0], b, [0.6, 0.8, 0], comba=6.0, mano=4.0), 1.5, 60)   # como en una esquina
    Q = Q[np.all(np.isfinite(Q), axis=1)]
    r = tensar(Q, fuerza=8.0, maximo=3.0)
    assert max(P.quiebre(X)[0] for X in r.X) < P.QUIEBRE


# --------------------------------------------------------------------------
# La pieza 2 (colgar) y la escena de la presilla con la linterna
# --------------------------------------------------------------------------
from nudos.escenas33 import colgar as C, linterna as EL   # noqa: E402


def _colgar_sin_motor(P0, nodos, peso, recorrido):
    """Colgar sin el motor: la cuerda baja junto con lo que cuelga, en unos cuadros, sin mover sus puntas."""
    P0 = np.asarray(P0, float)
    n = len(P0)
    i = np.arange(n)
    lejos = np.minimum(i, n - 1 - i) / max(min(nodos.min(), n - 1 - nodos.max()), 1)
    w = np.clip(lejos, 0, 1) ** 2 * (3 - 2 * np.clip(lejos, 0, 1))
    baja = list(np.linspace(0, EL.ALZA, 8))
    return C.Colgada([P0 - b * w[:, None] * [0, 0, 1.0] for b in baja], baja, [], {"baja": EL.ALZA})


@pytest.fixture(scope="module")
def presilla():
    tramos = _tramos(4)
    tramos.append(_Tramo(6, [_nudo(1.0)] * 3, []))
    Xs, fases, fallas = P.seguidos(tramos, 5, 0.2)
    l = L.lugar("tienda")
    return EL.armar(Xs, fases, fallas, l.objeto("palo-adelante").datos, L.PRESILLA_ALTO, 2.5,
                    l.objeto("linterna").datos, 0.2, colgar=_colgar_sin_motor, aviso=lambda *_: None)


def test_la_presilla_tiene_las_fases_que_piden_sus_planos(presilla):
    motores = [m for p in PL.PLANOS[EL.ESCENA] for m in p.motor]
    motores += [m for planos in PL.REEL[EL.ESCENA] for p in planos for m in p.motor]
    for m in motores:
        assert PL.fase({"fases": presilla.fases}, m.de) is not None, m.de
    assert presilla.fases["colgar"][1] == len(presilla.X) - 1
    assert presilla.fases["apretar"][1] == presilla.fases["colgar"][0]


def test_la_presilla_no_tiene_fallas_y_sus_patas_se_juntan_bajo_la_barra(presilla):
    assert presilla.fallas == []
    assert presilla.medidas["quiebre"] < P.QUIEBRE
    F = len(presilla.X)
    for c in presilla.cuerdas.values():
        assert c["desde"] + len(c["pos"]) == F
    fin = [T[np.all(np.isfinite(T), axis=1)][-1] for T in (c["pos"][-1] for c in presilla.cuerdas.values())]
    assert np.linalg.norm(fin[0] - fin[1]) < 1e-6


def test_la_presilla_no_se_mueve_al_colgar_la_linterna(presilla):
    a = presilla.fases["colgar"][0]
    assert all(np.array_equal(presilla.X[k], presilla.X[a]) for k in range(a, len(presilla.X)))


def test_la_linterna_sube_desde_la_tierra_y_baja_lo_que_da_el_cordon(presilla):
    mov = presilla.movimientos["linterna"]
    a0, a1 = presilla.medidas["linea"]["traer"]
    assert mov[0][2, 3] < -50 and mov[a1][2, 3] == pytest.approx(EL.ALZA)
    assert np.allclose(mov[-1], np.eye(4))           # sin motor, baja justo lo que subió: queda en su lugar


def test_en_su_lugar_la_linterna_queda_sobre_la_tierra():
    l = L.lugar("tienda")
    assert EL._mas_bajo(l.objeto("linterna").datos) > 30.0


def test_colgar_con_el_motor_baja_hasta_que_el_cordon_aguanta():
    """Un cordón en U, con holgura, del que cuelga algo de 5 N por su fondo: baja, y sus puntas no se mueven."""
    t = np.linspace(0, np.pi, 40)
    fondo = np.column_stack([3 * np.cos(t), np.zeros_like(t), 40 - 3 * np.sin(t)])
    r2 = np.sqrt(0.5)
    U = P.unir(P.curva([3.0, 0, 60], [r2, 0, -r2], fondo[0], [0, 0, -1], n=100), fondo,     # abierto: con holgura
               P.curva(fondo[-1], [0, 0, 1], [-3.0, 0, 60], [r2, 0, r2], n=100))
    Q = P.repartir(U, 0.4, 200)
    Q = Q[np.all(np.isfinite(Q), axis=1)]
    nodos = C.debajo(Q, fondo, cerca=0.5)
    r = C.colgar(Q, nodos, 5.0, 6.0, maximo=3.0)
    assert r.fallas == []
    assert r.baja[-1] > 0.3
    assert np.array_equal(r.X[-1][:3], Q[:3]) and np.array_equal(r.X[-1][-3:], Q[-3:])
    assert max(P.quiebre(X)[0] for X in r.X) < P.QUIEBRE


# --------------------------------------------------------------------------
# La pieza 4: el viento en la cuerda
# --------------------------------------------------------------------------
from nudos.escenas33 import viento as VI   # noqa: E402
from nudos.fisica.viento import Campo, Racha   # noqa: E402


def test_gira_hace_girar_el_viento():
    base = Campo(np.array([1.0, 0, 0]), media=5.0, desde=0.0, subir=0.1, modos=0)
    g = VI.Gira(base, lambda t: np.pi / 2)
    v = g.velocidad(np.array([[0.0, 0.0, 150.0]]), 1.0)[0]
    assert v[1] > 4.0 and abs(v[0]) < 1e-6


def test_el_viento_mueve_la_cuerda_y_sus_puntas_no_se_mueven():
    a, b = np.array([0.0, 0, 150]), np.array([120.0, 0, 150])
    Q = P.repartir(P.curva(a, [1, 0, 0], b, [1, 0, 0], comba=2.0), 1.5, 100)
    Q = Q[np.all(np.isfinite(Q), axis=1)]
    campo = VI.Gira(Campo(np.array([0.0, 1, 0]), media=5.0, desde=0.0, subir=0.5, rachas=(Racha(1.0, 1.5, 4.0),)),
                    lambda t: 0.6 * np.sin(np.pi * t))
    r = VI.al_viento(Q, campo, 2.0, tension=15.0)
    assert r.fallas == []
    assert r.medidas["mueve"] > 0.5
    assert np.allclose(r.X[-1][[0, -1]], Q[[0, -1]])
    assert max(P.quiebre(x)[0] for x in r.X) < P.QUIEBRE


# --------------------------------------------------------------------------
# El dibujo en su lugar (sin Blender)
# --------------------------------------------------------------------------
from nudos.escenas33 import dibujo as DI   # noqa: E402


def test_el_viento_de_la_tienda_va_del_color_de_los_otros_siete():
    """El del tensor salía negro y el de la liberación crema, y es la misma cuerda (Gabriel, 22 dic: «Crema»)."""
    assert DI.ESTILO["viento-a-la-estaca"] == DI.ESTILO["viento-a-la-anilla"] == L.TIENDA_ESTILO == "crema"


def test_la_driza_de_la_roldana_y_el_tendedero_van_claros_como_en_su_lugar():
    """Salían negros, y la copia de su lugar es clara (Gabriel, 23 dic: «Claras las dos»)."""
    assert DI.ESTILO["driza-en-la-roldana"] == L.DRIZA_ESTILO == "crema"
    assert DI.ESTILO["tendedero-largo"] == L.TENDEDERO_ESTILO == "real-claro"
    assert DI.CHICOTES["driza-en-la-roldana"] and DI.CHICOTES["tendedero-largo"]        # con su cinta


@pytest.mark.parametrize("escena", ["ojal-del-toldo", "rama-alta", "tronco-entre-varios", "tronco-levantado",
                                    "tronco-disparejo", "farol-del-comedor", "cumbrera-tensa"])
def test_lo_que_de_lejos_se_perdia_en_la_sombra_va_crema(escena):
    """Con el sol de hoy, la negra no se veía contra el pasto y los árboles en sombra (la gestora, 24 dic)."""
    assert DI.ESTILO[escena] == "crema" and DI.CHICOTES[escena]        # con su cinta


@pytest.mark.parametrize("escena", ["esquina-en-la-cumbrera", "anillo-del-prusik", "cuerda-del-toldo"])
def test_las_otras_del_comedor_siguen_negras_junto_a_la_cuerda_blanca(escena):
    """El cordino del prusik y la cuerda gruesa son blancos: con la crema no se distinguirían (la gestora, 24 dic)."""
    assert escena in DI.CHICOTES and escena not in DI.ESTILO


def test_el_lugar_del_dibujo_no_trae_la_copia_del_nudo():
    l = DI.lugar_sin_su_nudo("perimetro-de-estacas", "ballestrinque")
    assert all(n[1] != "ballestrinque" for n in l.nudos)
    assert any(n[1] == "tensor-ajustable" for n in l.nudos)


@pytest.mark.parametrize("escena, slug, suyo", [("viento-a-la-anilla", "nudo-de-liberacion-rapida", "viento-alero-1"),
                                                ("viento-a-la-estaca", "tensor-ajustable", "viento-alero-1"),
                                                ("viento-al-arbol", "media-llave-y-dos-cotes", "viento-palo-atras")])
def test_de_los_vientos_de_la_tienda_solo_se_quita_el_de_la_escena(escena, slug, suyo):
    """Con el nudo de liberación se veía la copia del lugar encima del que se ata; con el tensor, ninguno de los ocho
    (22 dic). Con la media llave, del árbol salían dos cuerdas (24 dic)."""
    from nudos.escenas33 import anilla, tensor
    de = lambda l: [v["nombre"] for n in l.nudos if n[0] == "vientos" for v in n[2]["vientos"]]   # noqa: E731
    l = DI.lugar_sin_su_nudo(escena, slug)
    assert anilla.VIENTO == tensor.VIENTO == "viento-alero-1"
    assert len(de(l)) == 7 and de(l) == [v for v in de(L.lugar("tienda")) if v != suyo]
    assert len(l.nudos) == len(L.lugar("tienda").nudos)


def test_las_cuerdas_de_un_cuadro_y_su_malla_repetida(tmp_path):
    from nudos.escenas33.pieza import Escena33
    X = np.column_stack([np.linspace(0, 20, 60), np.zeros(60), np.full(60, 50.0)])
    tramo = np.full((3, 40, 3), np.nan)
    tramo[:, :30] = np.column_stack([np.linspace(20, 40, 30), np.full(30, 5.0), np.full(30, 50.0)])
    e = Escena33([X, X, X], {}, [], {}, cuerdas={"tramo-1-2": {"desde": 1, "pos": tramo[:2]}})
    hechas: dict = {}
    c0 = DI.cuadros_de(e, 0, tmp_path, "real-claro", hechas)
    c1 = DI.cuadros_de(e, 1, tmp_path, "real-claro", hechas)
    assert [c["nombre"] for c in c0] == ["cuerda-00000"]
    # La cuerda del nudo no cambió: usa la misma malla; el tramo aparece en el cuadro 1, sin los NaN.
    assert [c["nombre"] for c in c1] == ["cuerda-00000", "tramo-1-2-00001"]
    assert len(hechas) == 2 and all(Path(c["malla"]).exists() for c in c1)


def _recta(x0: float, x1: float, y: float = 0.0) -> np.ndarray:
    x = np.linspace(x0, x1, int(abs(x1 - x0) * 5) + 1)
    return np.column_stack([x, np.full(len(x), y), np.full(len(x), 50.0)])


def test_la_cinta_va_solo_en_las_puntas_que_la_llevan():
    from nudos.prueba_atar import REMATE
    n = round(REMATE / 0.2)
    assert DI.tramos_con_cinta(101, 0.2) == [[0, 100, 0]]
    assert DI.tramos_con_cinta(101, 0.2, (True, False)) == [[0, n, 2], [n, 100, 0]]
    assert DI.tramos_con_cinta(101, 0.2, (False, True)) == [[0, 100 - n, 0], [100 - n, 100, 2]]
    assert DI.tramos_con_cinta(101, 0.2, (True, True)) == [[0, n, 2], [n, 100 - n, 0], [100 - n, 100, 2]]
    assert DI.tramos_con_cinta(4, 0.2, (True, True)) == [[0, 3, 2]]            # más corta que la cinta


def _con_cinta(c: dict) -> list[bool]:
    """Si la malla guardada de una cuerda a lo largo de x lleva cinta en su punta de menos x y en la de más."""
    with np.load(c["malla"]) as z:
        V, F, m = z["vertices"], z["caras"], z["material"]
    x = V[F[m == 2].ravel(), 0]
    return [bool(len(x)) and bool(np.any(np.abs(x - q) < 1.0)) for q in (V[:, 0].min(), V[:, 0].max())]


def test_los_chicotes_de_las_cuerdas_claras_llevan_cinta_y_lo_demas_no(tmp_path):
    """El viento de la estaca: su línea va unida a la cuerda del nudo, y las dos puntas son chicotes. En el perímetro, la cuerda
    del nudo sigue en la mano, y solo la llevan el nudo del principio y el del final (Gabriel, 22 dic: «C, azul marino»)."""
    from nudos.escenas33.pieza import Escena33
    X = _recta(0, 20)
    viento = Escena33([X], {}, [], {}, cuerdas={"linea": {"desde": 0, "pos": np.asarray([_recta(-60, 0)])}})
    for escena, van in (("viento-a-la-estaca", [True, True]), ("linterna-en-la-entrada", [False, False])):
        (tmp_path / escena).mkdir()
        (c,) = DI.cuadros_de(viento, 0, tmp_path / escena, "crema", {}, DI.CHICOTES.get(escena, ()))
        assert _con_cinta(c) == van, escena
    perimetro = Escena33([X] * 2, {}, [], {}, cuerdas={"principio": {"desde": 0, "pos": np.asarray([_recta(-9, -30, 9.0)] * 2)},
                                                     "nudo-1": {"desde": 1, "pos": np.asarray([_recta(40, 60, 9.0)])}})
    hechas: dict = {}
    c0, c1 = (DI.cuadros_de(perimetro, k, tmp_path, "real-claro", hechas, DI.CHICOTES["perimetro-de-estacas"]) for k in (0, 1))
    assert {c["nombre"][:-6]: _con_cinta(c) for c in c1} == {"cuerda": [False, False], "principio": [True, False],
                                                             "nudo-1": [False, True]}
    assert [c["nombre"] for c in c0] == ["cuerda-00000", "principio-00000"]


def test_la_punta_de_un_amarre_que_se_va_viendo_lleva_su_cinta(tmp_path):
    """Como en la mesa: lo que falta de la cuerda todavía no se ve (`visible`), y la cinta va en la punta que se ve."""
    from nudos.escenas33.pieza import Escena33
    X = _recta(0, 40)
    e = Escena33([X, X], {}, [], {}, visible=[12.0, 40.0], h=0.2)
    hechas: dict = {}
    for k, largo in ((0, 12.0), (1, 40.0)):
        (c,) = DI.cuadros_de(e, k, tmp_path, "real", hechas, DI.CHICOTES["tripode-del-fogon"])
        assert _con_cinta(c) == [True, True]
        with np.load(c["malla"]) as z:
            assert np.ptp(z["vertices"][:, 0]) == pytest.approx(largo, abs=1.0)


def test_cada_escena_dice_sus_chicotes(arbol):
    """La linterna no tiene: su cordón es un anillo. En el árbol, la línea sale del nudo de la anilla y el chicote cuelga."""
    from nudos.escenas33 import ESCENAS
    assert set(ESCENAS) - set(DI.CHICOTES) == {"linterna-en-la-entrada"} and set(DI.CHICOTES) <= set(ESCENAS)
    assert {c for c, _ in DI.CHICOTES["asta-de-dos-palos"]} >= {v["nombre"] for n in L.lugar("asta").nudos if n[0] == "vientos"
                                                                for v in n[2]["vientos"]}
    k = arbol.fases["apretar"][1]
    a, b = DI.chicotes(arbol, k, DI.CHICOTES["viento-al-arbol"])
    puntas = [P[i] for _, P, _ in arbol.piezas(k) for i in (0, -1)]
    assert all(any(np.allclose(p, q, atol=1e-6) for p in puntas) for q in (a, b))
    assert np.linalg.norm(a - L.lugar("tienda").objeto("anilla-palo-atras").datos["centro"]) < 60.0 and np.allclose(b, arbol.X[k][-1])


def test_la_cuerda_del_nudo_se_dibuja_unida_a_la_que_sigue():
    """Las dos puntas juntas se veían como un corte en la cuerda (el tensor con la cámara B, 22 dic)."""
    from nudos.escenas33 import pieza as PZ
    X = _recta(0, 20)
    linea = np.vstack([_recta(-300, 0, 0.2), np.full((3, 3), np.nan)])        # termina a 0,2 d de X, como con el motor
    corta = _recta(50, 20)                                                      # al revés: su última punta es la de X
    e = PZ.Escena33([X] * 3, {}, [], {}, cuerdas={"linea": {"desde": 0, "pos": np.asarray([linea] * 3)},
                                                "corta": {"desde": 1, "pos": np.asarray([corta] * 2)},
                                                "cruza": {"desde": 0, "pos": np.asarray([_recta(20, 60, 0.3)[::-1] * [1, -1, 1]
                                                                                          + [0, 9.0, 0]] * 3)}})
    solo, todo = e.piezas(0), e.piezas(1)
    assert [n for n, _, _ in solo] == ["cuerda", "linea", "cruza"] and [n for n, _, _ in todo] == ["cuerda", "linea", "cruza"]
    _, P1, antes = todo[0]
    assert antes == pytest.approx(PZ.JUNTA_LARGO, abs=0.3)
    assert P1[0, 0] == pytest.approx(-antes, abs=0.05) and P1[-1, 0] == pytest.approx(50.0)
    paso = np.linalg.norm(np.diff(P1, axis=0), axis=1)
    assert paso.min() > 0.15 and paso.max() < 0.25                              # sin puntos repetidos ni huecos
    assert P.quiebre(P1)[0] < 3.0
    assert np.allclose(todo[1][1][-1], P1[0])                                    # lo demás de la línea empieza ahí
    assert len(e.cuerda(1)) == len(X)                                            # la de las medidas no cambia


def test_no_se_une_lo_que_no_es_la_misma_cuerda():
    from nudos.escenas33 import pieza as PZ
    X = _recta(0, 20)
    de_lado = X[-1] + np.arange(1.0, 100)[:, None] * [0.0, 0.2, 0.0]
    for otra, datos in ((de_lado, {}), (_recta(20, 40, 1.0), {}), (_recta(20, 40), {"estilos": {"otra": "crema"}})):
        e = PZ.Escena33([X], {}, [], {}, cuerdas={"otra": {"desde": 0, "pos": otra[None]}}, datos=datos)
        assert [len(q) for _, q, _ in e.piezas(0)] == [len(X), len(otra)]


def test_la_trenza_va_pegada_al_nudo_aunque_la_linea_se_acorte(tmp_path):
    X = _recta(0, 20)

    def en_el_nudo(largo, antes):
        V = np.load(DI.malla("c", np.vstack([_recta(-largo, 0)[:-1], X]), antes, tmp_path, "real-claro")["malla"])["vertices"]
        return V[(V[:, 0] > 2) & (V[:, 0] < 18)]
    a = en_el_nudo(40, 40.0)
    assert len(a) > 1000 and np.allclose(a, en_el_nudo(33, 33.0), atol=1e-3)
    assert not np.allclose(a, en_el_nudo(33, 0.0), atol=1e-3)           # contada desde la punta de la línea, se corre


def test_la_previa_lleva_la_linea_unida_al_nudo_desde_que_aparece():
    from nudos.escenas33 import pieza as PZ, previa as EPv
    X = _recta(0, 20)
    e = PZ.Escena33([X] * 4, {}, [], {}, cuerdas={"tramo": {"desde": 2, "pos": np.asarray([_recta(20, 300)] * 2)}})
    (C, cual, _), (R, cual_r, _) = EPv.cuerdas_previa(e, [0, 1, 2, 3])
    assert cual.tolist() == [0, 1, 2, 3] and cual_r.tolist() == [-1, -1, 0, 1]
    assert P.largo(C[0]) == pytest.approx(20.0) and P.largo(C[3]) == pytest.approx(20 + PZ.JUNTA_LARGO, abs=0.3)
    assert np.allclose(R[0][0], C[3][-1])


# --------------------------------------------------------------------------
# El simple en el ojal del toldo (pieza 5, correr por el ojal)
# --------------------------------------------------------------------------
from nudos.escenas33 import ojal as EO   # noqa: E402


def _simple(apretado: float) -> np.ndarray:
    """Un simple de mentira en el marco de la ficha, acostado en la mesa: el firme recto desde (0, 20) hacia −y, una
    vuelta tangente a él, que se cierra con `apretado`, y el chicote que sale con su dirección; sin esquinas."""
    firme = np.column_stack([np.zeros(81), np.linspace(20.0, 4.0, 81), np.full(81, 0.5)])
    r = 2.5 - apretado
    th = np.pi + np.linspace(0, 1.8 * np.pi, 120)[1:]
    vuelta = np.column_stack([r + r * np.cos(th), 4.0 + r * np.sin(th), 0.5 + 0.5 * (1 - np.cos(th - np.pi))])
    sale = np.array([-np.sin(th[-1]), np.cos(th[-1]), 0.0])
    chicote = vuelta[-1] + np.linspace(0, 10.0, 40)[1:, None] * sale
    return P.remuestrear(np.vstack([firme, vuelta, chicote]), 0.2)


def _toldo_quieto(jala: int = 60):
    """Un toldo de mentira: la lona plana, el ojal quieto mientras se ata y corre, y después `jala` cuadros en que la
    esquina va 4 d hacia el poste, con la cuerda del motor recta del ojal al ancla."""
    from nudos import utileria as U
    n = np.array([0.0, 0.1, 1.0]) / np.linalg.norm([0.0, 0.1, 1.0])
    c0 = np.array([0.0, -240.0, 140.0])
    a = np.array([1.0, 0.0, 0.0])
    b = np.cross(n, a)
    g = np.linspace(-60, 60, 25)
    lona0 = np.array([c0 + x * a + y * b for x in g for y in g])
    ancla = np.array([0.0, -425.0, 94.0])
    fin = U.vuelta((0.0, -430.0), 4.375, ancla[2], tuple(ancla[:2]))

    def toldo_de(n_atado, correr):
        quietos = n_atado + correr - 1
        cs, ns, lonas, abajos = [], [], [], []
        for f in range(quietos + jala):
            m = 0.0 if f < quietos else 4.0 * (f - quietos) / (jala - 1)
            c = c0 + m * np.array([0.0, -1.0, -0.25]) / np.linalg.norm([0.0, -1.0, -0.25])
            cs.append(c)
            ns.append(n)
            lonas.append(lona0 + (c - c0))
            abajos.append(None if f < quietos else np.linspace(c, ancla, 30))
        return EO.Toldo(cs, ns, lonas, abajos, ancla, fin), quietos + jala // 2

    return toldo_de


@pytest.fixture(scope="module")
def simple():
    tr = [_Tramo(k + 2, [_simple(a + (b - a) * i / 4) for i in range(5)], [])
          for k, (a, b) in enumerate(zip(np.linspace(0, 1, 4)[:-1], np.linspace(0, 1, 4)[1:]))]
    Xs, fases, fallas = P.seguidos(tr, 3, 0.2)
    return EO.armar(Xs, fases, fallas, _toldo_quieto(), 0.2)


def test_el_simple_tiene_las_fases_que_piden_sus_planos(simple):
    for f in ("paso 1", "paso 3", "apretar", "correr", "viento"):
        assert f in simple.fases
    assert simple.fases["correr"][1] == simple.fases["viento"][0] == simple.fases["correr"][1]
    assert simple.fases["viento"][1] == len(simple.X) - 1


def test_el_simple_no_tiene_fallas(simple):
    assert simple.fallas == []
    assert simple.medidas["quiebre"] < P.QUIEBRE


def test_el_nudo_topa_con_el_aro_del_ojal(simple):
    """Con la curva suave con que el firme llega al nudo, el nudo se quedaba a casi 6 d del ojal (21 dic)."""
    f = simple.fases["correr"][1]
    X = np.asarray(simple.X[f])
    i, j = EO.cuerpo(X, 0.2)
    c, n = (np.asarray(simple.datos["ojal"][k][f]) for k in ("c", "n"))
    d = X[i:j + 1] - c
    z = d @ n
    al_aro = np.hypot(np.linalg.norm(d - z[:, None] * n, axis=1) - 1.33, z).min() - 0.33 - 0.5
    assert -0.1 < al_aro < 1.0, al_aro
    assert -0.1 < simple.medidas["hueco_al_topar"] < 1.0


def test_la_cuerda_corre_por_el_ojal_hasta_que_el_nudo_topa(simple):
    def libre(f):
        c, n = np.array(simple.datos["ojal"]["c"][f]), np.array(simple.datos["ojal"]["n"][f])
        u = EO.hacia(c, n, np.array([0.0, -425.0, 94.0]))
        return float(np.linalg.norm(EO.entrada(c, n, u) - simple.X[f][0]))
    a = simple.fases["correr"][0]
    assert abs(libre(a) - EO.LIBRE) < 0.6
    assert libre(len(simple.X) - 1) < EO.SOBRE_EL_ARO + 0.1


def test_el_firme_pasa_por_el_ojal_y_baja_al_poste(simple):
    for f in (0, simple.fases["correr"][0] + 10, len(simple.X) - 1):
        Q = simple.cuerdas["firme"]["pos"][f]
        Q = Q[np.all(np.isfinite(Q), axis=1)]
        c = np.array(simple.datos["ojal"]["c"][f])
        assert np.linalg.norm(Q - c, axis=1).min() < 0.5          # por el agujero
        assert np.linalg.norm(Q[-1][:2] - [0.0, -430.0]) < 6.0    # termina dando la vuelta al poste


def test_la_cuerda_de_abajo_se_tensa_sin_cambiar_de_golpe(simple):
    """Pasaba de floja a tensa en un solo cuadro, 23 d (24 dic)."""
    from scipy.spatial import cKDTree
    Q = [q[np.isfinite(q).all(axis=1)] for q in simple.cuerdas["firme"]["pos"]]
    salta = [max(cKDTree(a).query(b)[0].max(), cKDTree(b).query(a)[0].max()) for a, b in zip(Q, Q[1:])]
    assert max(salta) < 3.0, int(np.argmax(salta))


def test_el_nudo_trabado_va_con_el_ojal(simple):
    f0, f1 = simple.fases["viento"][0], len(simple.X) - 1
    c0, c1 = np.array(simple.datos["ojal"]["c"][f0]), np.array(simple.datos["ojal"]["c"][f1])
    assert np.linalg.norm(c1 - c0) > 1.0
    assert np.allclose(simple.X[f1] - c1, simple.X[f0] - c0, atol=0.05)


@pytest.mark.parametrize("asp, area", [(16 / 9, None), (9 / 16, (0.05, 0.22, 0.95, 0.62))])
def test_la_toma_de_cerca_del_ojal_ve_el_nudo_en_todo_el_viento(asp, area):
    """Lo más lejos que llega el medio del nudo con el viento del toldo del as de guía y, en el video, donde se aprieta."""
    from nudos import lugares as L, montaje as MO, planos as PL
    cam = PL.tomas(L.lugar("comedor"), None, asp, area)["ojal-cerca"]
    W, H = (1920, 1080) if asp > 1 else (1080, 1920)
    lejos = [[-5.0, -238.0, 142.0], [-8.0, -254.0, 183.0]]
    for p in lejos + ([[-1.0, -223.0, 143.0]] if asp > 1 else []):
        x, y = MO._proyectar(cam, np.asarray(p, float), (W, H))
        assert 0.03 < x / W < 0.97 and 0.03 < y / H < 0.97, p


def _de_canto(cam, c, n) -> float:
    """Los grados entre la lona (con normal n, en c) y la línea por la que la mira la cámara: con 0 se ve de canto y con
    menos se ve por debajo."""
    v = np.asarray(cam["pos"], float) - np.asarray(c, float)
    return float(np.degrees(np.arcsin(np.dot(v, n) / np.linalg.norm(v) / np.linalg.norm(n))))


@pytest.mark.parametrize("toma, desde", [("ojal", 40.0), ("esquina-alta", 20.0), ("poste-lejos", 20.0)])
def test_la_lona_del_ojal_no_se_ve_de_canto(toma, desde):
    """Gabriel (21 dic): de canto no se leían los pasos y, de lejos, la lona desaparecía. Quieta baja 22° hacia el poste;
    con el viento su esquina sube hasta 183 d y queda casi a nivel."""
    from nudos import lugares as L, planos as PL
    cam = PL.tomas(L.lugar("comedor"), None, 16 / 9)[toma]
    baja = np.radians(22.0)
    assert _de_canto(cam, [0.0, -232.0, 141.0], [0.0, -np.sin(baja), np.cos(baja)]) > desde
    if toma != "ojal":                         # se ata sin viento
        assert _de_canto(cam, [-8.0, -254.0, 183.0], [0.0, 0.0, 1.0]) > desde


# --------------------------------------------------------------------------
# La pieza 3 (levantar) y el constrictor en el saco
# --------------------------------------------------------------------------
from nudos.escenas33 import levantar as LV, saco as ES   # noqa: E402


def test_levantar_sube_lo_pedido_y_se_aquieta():
    M, m = LV.levantar([0.0, 0.0, 55.0], 37.0, 30.0, [8.0, 0.0, 0.0], 2.0, 2.0)
    assert len(M) == 240
    assert m["sube"] == pytest.approx(30.0)
    assert 0.05 < m["inclina"] < 5.0
    assert m["mece_al_final"] < 0.2
    # La mano lleva el agarre por su camino, y el cuerpo cuelga de él.
    assert np.allclose((M[-1] @ [0.0, 0.0, 55.0, 1.0])[:3], [8.0, 0.0, 85.0], atol=1e-6)


def test_al_acelerar_de_lado_el_fondo_se_queda_atras():
    M, _ = LV.levantar([0.0, 0.0, 55.0], 37.0, 0.0, [10.0, 0.0, 0.0], 1.0, 0.0)
    k = 15                                     # todavía acelerando hacia +x
    mano = (M[k] @ [0.0, 0.0, 55.0, 1.0])[:3]
    fondo = (M[k] @ [0.0, 0.0, 18.0, 1.0])[:3]
    assert fondo[0] < mano[0]


def _saco_falso():
    return L.lugar("cocina").objeto("saco").datos


def test_sobre_el_saco_saca_la_cuerda_hasta_la_tela():
    sa = _saco_falso()
    en = np.asarray(sa["en"])
    W = np.array([en + [3.0, 0.0, 20.0], en + [30.0, 0.0, 20.0]])
    S = ES.sobre_el_saco(W, sa, 1.0)
    r = np.linalg.norm(S[:, :2] - en[:2], axis=1)
    assert r[0] == pytest.approx(ES.radio_del_saco(sa["perfil"], 20.0) + ES.SOBRE)
    assert np.allclose(S[1], W[1])


def test_la_punta_colgada_tiene_su_largo_baja_y_no_entra_en_el_saco():
    sa = _saco_falso()
    en = np.asarray(sa["en"])
    p0 = en + [2.5, 0.0, 46.0]
    C = ES.colgada(p0, [0.0, 0.0, 1.0], 20.0, 0.2, sa)       # sale hacia arriba, por la boca
    assert len(C) == 101 and np.allclose(C[0], p0)
    assert C[-1][2] < p0[2] - 8.0
    assert ES._dentro(C, sa) <= 1e-9
    assert P.quiebre(C)[0] < P.QUIEBRE


def _constrictor_falso(apretado: float) -> np.ndarray:
    """Un nudo de mentira alrededor del poste de la ficha (eje x, a zc = 2,5): el firme llega desde +x (hacia arriba en el
    saco), da dos vueltas y el chicote sale; sin esquinas."""
    zc, r = 2.5, 2.0 + 1.0 * (1 - apretado)
    t = np.linspace(0, 4 * np.pi, 160)
    vueltas = np.column_stack([np.linspace(1.2, -1.2, len(t)), -r * np.sin(t), zc + r * np.cos(t)])
    entra = (vueltas[1] - vueltas[0]) / np.linalg.norm(vueltas[1] - vueltas[0])
    sale = (vueltas[-1] - vueltas[-2]) / np.linalg.norm(vueltas[-1] - vueltas[-2])
    firme = vueltas[0] - np.linspace(20.0, 0.0, 100)[:-1, None] * entra
    chicote = vueltas[-1] + np.linspace(0, 8.0, 40)[1:, None] * sale
    return P.remuestrear(np.vstack([firme, vueltas, chicote]), 0.2)


@pytest.fixture(scope="module")
def saco():
    l = L.lugar("cocina")
    p = next(q for nombre, slug, q in l.nudos if slug == "constrictor")
    tr = [_Tramo(k + 2, [_constrictor_falso(a + (b - a) * i / 4) for i in range(5)], [])
          for k, (a, b) in enumerate(zip(np.linspace(0, 1, 6)[:-1], np.linspace(0, 1, 6)[1:]))]
    Xs, fases, fallas = P.seguidos(tr, 5, 0.2)
    return ES.armar(Xs, fases, fallas, p["matriz"], l.objeto("saco").datos, p["centro"])



def _en_el_cuadro(Q, c, asp: float) -> np.ndarray:
    """Los puntos Q en el cuadro de la cámara c (posición y mira): de 0 a 1, de la izquierda y de arriba."""
    pos, f = np.asarray(c[:3], float), np.asarray(c[3:], float) - np.asarray(c[:3], float)
    f /= np.linalg.norm(f)
    der = np.cross(f, [0.0, 0.0, 1.0])
    der /= np.linalg.norm(der)
    q = np.asarray(Q, float) - pos
    t = 2 * np.tan(np.radians(PL.FOV) / 2) * (q @ f)
    return np.column_stack([0.5 + q @ der / t / asp, 0.5 - q @ np.cross(der, f) / t])


@pytest.mark.parametrize("vertical", [False, True])
def test_la_subida_del_saco_no_muestra_su_boca_y_se_ve_que_se_despega(saco, vertical):
    """Gabriel (22 dic): «B, más cerca», con la boca fuera del cuadro."""
    from nudos.escenas33 import previa as PV
    asp, area = (9 / 16, (0.05, 0.22, 0.95, 0.62)) if vertical else (16 / 9, None)
    l = L.lugar("cocina")
    base, tomas = PL.tomas(l, None, 16 / 9), PL.tomas(l, None, asp, area)
    en, movs = np.asarray(saco.datos["saco"]["en"], float), saco.movimientos["saco"]
    saco.datos["sigue"] = {t: ES.siguiendo(movs, en, base[t], tarda)
                           for t, tarda in (("saco-sube-cerca", ES.TARDA), ("saco-nudo", 0.0))}
    a, b = saco.fases["levantar"]
    lin = [x for x in PV.linea(saco, "saco-de-arroz", vertical) if a <= x[0] <= b and x[1] not in ("saco-cerca", "saco-lejos")]
    cams = PV.camaras(saco, "saco-de-arroz", l, lin, tomas)
    del saco.datos["sigue"]
    th = np.linspace(0, 2 * np.pi, 24)
    anillo = lambda z, r: en + np.column_stack([r * np.cos(th), r * np.sin(th), np.full(24, z)])   # noqa: E731
    boca, nudo, fondo = np.vstack([anillo(50.6, 2.0), anillo(54.0, 4.6), anillo(57.0, 5.2)]), anillo(46.5, 1.5), anillo(0.0, 11.0)
    vistas = {}
    for (k, toma), c in zip(lin, cams):
        va = lambda Q: _en_el_cuadro(P.en_el_mundo(movs[k], Q), c, asp)[:, 1]   # noqa: E731, B023
        assert va(boca).max() < 0.0, (k, toma)
        sube = movs[k][2, 3] + (movs[k][2, :3] - [0, 0, 1]) @ en
        vistas.setdefault(toma, []).append((sube, va(nudo).min(), va(nudo).max(), va(fondo).max()))
    if vertical:
        assert list(vistas) == ["saco-pie", "saco-nudo"]
        assert len(vistas["saco-pie"]) == pytest.approx(PL.AL_PIE * PV.FPS_PREVIA, abs=2)
        pie, arriba = np.array(vistas["saco-pie"]), np.array(vistas["saco-nudo"])
        assert pie[0, 3] < 0.75 and pie[:, 3].min() > 0.1 and np.ptp(pie[:, 3]) > 0.3      # se ve subir, hasta el corte
        assert arriba[:, 1].min() > 0.12 and arriba[:, 2].max() < 0.62
    else:
        v = np.array(vistas["saco-sube-cerca"])
        assert v[:, 1].min() > 0.0 and v[:, 3].max() < 0.97
        # Al despegarse, el saco le gana a la cámara; después van juntos.
        quieto, subido = v[v[:, 0] < 0.05, 3].max(), v[v[:, 0] > 10.0, 3]
        assert quieto - subido.max() > 0.01


def test_el_reel_del_saco_pasa_del_pie_al_nudo_sin_parar_el_motor():
    for planos in PL.REEL["saco-de-arroz"]:
        assert [p.camara[0][1] for p in planos[:2]] == ["saco-pie", "saco-nudo"]
        assert planos[0].motor[-1].sigue and planos[0].sigue and not planos[1].motor
        assert planos[0].voces and planos[1].silencio is not None       # la voz sigue: no se corta con el cambio de toma

def test_el_saco_tiene_las_fases_que_piden_sus_planos(saco):
    for f in ("paso 1", "paso 5", "apretar", "levantar"):
        assert f in saco.fases
    assert saco.fases["levantar"] == (saco.fases["apretar"][1], len(saco.X) - 1)


def test_el_saco_sube_con_el_nudo_y_vuelve_a_su_lugar(saco):
    assert saco.fallas == []
    assert all(np.all(np.isfinite(x)) for x in saco.X)
    a = saco.fases["levantar"][0]
    M = np.asarray(saco.movimientos["saco"])
    # Lo que sube, medido en el agarre (la traslación de M incluye lo que la inclinación mueve el origen).
    g = np.append(np.asarray(saco.datos["saco"]["en"], float) + [0.0, 0.0, ES.AGARRE], 1.0)
    sube = (M @ g)[:, 2] - g[2]
    alto = int(np.argmax(sube))
    assert np.allclose(M[a], np.eye(4)) and sube[alto] == pytest.approx(ES.SUBE, abs=0.5)
    # El nudo va con el saco, y al final el saco queda donde estaba, con el nudo como al soltarlo.
    quieto = saco.X[a + ES._q(ES.ESPERA)]
    assert np.allclose(saco.X[alto], quieto @ M[alto][:3, :3].T + M[alto][:3, 3])
    assert np.allclose(M[-1], np.eye(4)) and np.allclose(saco.X[-1], quieto)
    assert saco.medidas["dentro_del_saco"] == 0.0


def test_las_vueltas_hunden_la_tela_del_cuello_sin_que_entre_en_la_cuerda(saco):
    sa = saco.datos["saco"]
    W = np.asarray(saco.X[-1], float)
    c = ES.tela_del_cuello(W, sa)
    R = np.minimum(c["libre"][:, None], c["tope"])
    assert R.shape == (len(c["z"]), ES.CUELLO_LADOS) and ES.CUELLO_LADOS % 72 == 0
    # Nunca más adentro que el saco donde se apoya la cuerda.
    assert (R - ES.radio_del_saco(sa["perfil"], c["z"])[:, None]).min() >= -1e-9
    th = np.linspace(0, 2 * np.pi, ES.CUELLO_LADOS, endpoint=False)
    V = np.stack([R * np.cos(th), R * np.sin(th), np.repeat(c["z"][:, None], len(th), 1)], -1).reshape(-1, 3) + sa["en"]
    Q = P.remuestrear(W, 0.1)
    d = np.concatenate([np.linalg.norm(v[:, None] - Q[None], axis=2).min(axis=1) for v in np.array_split(V, 40)])
    assert d.min() > 0.44          # la tela no entra en la cuerda (radio 0,5), salvo un pelo
    # Las vueltas la aprietan (más adentro que suelta) y, lejos de ellas, queda suelta.
    assert (c["libre"][:, None] - R).max() > 0.6
    assert np.allclose(R[0], c["libre"][0]) and np.allclose(R[-1], c["libre"][-1])


def test_mientras_lo_levantan_la_tela_del_saco_no_cambia(saco, tmp_path):
    from nudos.escenas33 import dibujo as DI
    quieto = saco.fases["levantar"][0] + ES._q(ES.ESPERA) + 1
    antes, *rutas = [t["saco"] for t in DI.telas_de(saco, "saco-de-arroz", [saco.fases["paso 2"][0], quieto, quieto + 60,
                                                                            len(saco.X) - 1], tmp_path)]
    assert len(set(rutas)) == 1 and antes not in rutas
    assert np.load(antes)["tope"].shape[1] == ES.CUELLO_LADOS
    assert DI.telas_de(saco, "perimetro-de-estacas", [0, 1], tmp_path) == [{}, {}]


def test_la_tela_del_saco_no_salta_ni_pasa_de_su_tope():
    # Una cuerda que hunde la tela de golpe, un solo cuadro.
    topes = [np.full((2, 3), 2.0) for _ in range(20)]
    topes[10] = np.full((2, 3), 1.4)
    S = ES.tela_suave(topes, list(range(0, 40, 2)))
    assert all(np.all(s <= t + 1e-12) for s, t in zip(S, topes))
    v = np.array([s[0, 0] for s in S])
    assert v[10] == pytest.approx(1.4) and np.abs(np.diff(v)).max() < 0.6 / ES.SUAVE_TELA
    # Dos cuadros sueltos, lejos uno del otro, no se mezclan.
    a, b = ES.tela_suave([topes[0], topes[10]], [0, 500])
    assert np.array_equal(a, topes[0]) and np.array_equal(b, topes[10])


# --------------------------------------------------------------------------
# El tensor ajustable en la estaca (correr por la línea, tensar quieta y el viento)
# --------------------------------------------------------------------------
from nudos.escenas33 import tensor as ET   # noqa: E402


def _tensor_falso() -> np.ndarray:
    """Un tensor de mentira en el marco de la ficha (la estaca parada en el origen): la línea llega por +x a y = 2, da
    media vuelta a la estaca, vuelve por y = −2 hasta x = 14, se da vuelta (más alto) y el chicote vuelve hacia −x."""
    from nudos.utileria import _bezier
    linea = np.column_stack([np.linspace(30.0, 0.0, 151), np.full(151, 2.0), np.full(151, 0.5)])
    a = np.linspace(np.pi / 2, 3 * np.pi / 2, 60)[1:]
    vuelta = np.column_stack([2.0 * np.cos(a), 2.0 * np.sin(a), np.full(len(a), 0.5)])
    vuelve = np.column_stack([np.linspace(0.0, 14.0, 71)[1:], np.full(70, -2.0), np.full(70, 0.5)])
    c = np.linspace(-np.pi / 2, np.pi / 2, 50)[1:]
    da_vuelta = np.column_stack([14.0 + 2.5 * np.cos(c), 0.5 + 2.5 * np.sin(c), 0.5 + 1.0 * (1 + np.sin(c))])
    chicote = np.column_stack([np.linspace(14.0, 5.0, 46)[1:], np.full(45, 3.0), np.full(45, 2.5)])
    return P.remuestrear(np.vstack([linea, vuelta, vuelve, da_vuelta, chicote]), 0.2)


def test_partes_del_tensor():
    X = _tensor_falso()
    a, b = ET.partes(X)
    assert np.hypot(*X[a, :2]) < ET.APOYO and X[a, 1] < 0
    assert X[b, 0] == pytest.approx(16.5, abs=0.3)


def test_correr_el_nudo_lo_lleva_por_la_linea_y_alarga_la_vuelta():
    X = _tensor_falso()
    a, b = ET.partes(X)
    C = ET.corrido(X, 5.0, a, b, len(X))
    assert len(C) == len(X)
    assert np.allclose(C[0], X[0]) and np.allclose(C[-1], X[-1] + [5.0, 0.0, 0.0], atol=1e-6)
    # Se alarga lo que corre, menos lo que la vuelta de mentira se curva antes de b.
    assert P.largo(X) + 4.0 < P.largo(C) <= P.largo(X) + 5.0 + 1e-6


def test_la_linea_tiene_el_largo_pedido_y_tensar_la_deja_con_menos_comba():
    # Como un viento: de la anilla, a 40 d, baja derecho a la estaca, a 150 d.
    X0 = np.array([0.0, -150.0, 1.0])
    d0 = (X0 - [0.0, -2.0, 40.0]) / np.linalg.norm(X0 - [0.0, -2.0, 40.0])
    seno = np.array([[0.0, 0.0, 40.0] - 2.0 * d0, [0.0, -2.0, 40.0]])
    largo = ET.largo_con_comba(seno, d0, X0, d0, ET.FLOJA)
    C = ET.linea(seno, d0, X0, d0, largo)
    assert P.largo(C) == pytest.approx(largo, rel=1e-3)
    L0 = P.remuestrear(C, 1.0)
    T, m = ET.tensar_quieta(L0, ET.VIENTO_COMBA, ET.TENSAR, ET.ASIENTA)
    from nudos.escenas33.tensar import comba
    assert comba(L0) > ET.VIENTO_COMBA + 1.5        # la comba de `P.curva` no es la que mide `comba`: va de cerca
    assert m["llega"] is not None
    assert comba(T[-1]) == pytest.approx(ET.VIENTO_COMBA, abs=0.3)
    assert np.allclose(T[-1][:ET.QUIETOS], L0[:ET.QUIETOS]) and np.allclose(T[-1][-ET.QUIETOS:], L0[-ET.QUIETOS:])
    assert m["tension"] > 0


@pytest.fixture(scope="module")
def tensor():
    X = _tensor_falso()
    tr = [_Tramo(k + 2, [X] * 3, []) for k in range(3)] + [_Tramo(5, [X] * 3, [])]
    tr[-1] = _Tramo(5, [X] * 3, [])
    Xs, fases, fallas = P.seguidos(tr[:3], 4, 0.2)
    fases = {**fases, "paso 4": fases["paso 3"]}
    M = np.eye(4)
    M[:3, 3] = [0.0, -300.0, 0.0]
    seno = np.array([[30.0, -150.0, 40.0], [30.0, -152.0, 40.0]])
    return ET.armar(Xs, fases, [], M, seno, [0.0, -1.0, 0.0], 0.2)


def test_el_tensor_tiene_sus_fases_seguidas(tensor):
    for f in ("paso 1", "correr", "tensar", "viento"):
        assert f in tensor.fases
    assert "apretar" not in tensor.fases
    assert tensor.fases["tensar"][0] == tensor.fases["correr"][1]
    assert tensor.fases["viento"] == (tensor.fases["tensar"][1], len(tensor.X) - 1)


def test_el_nudo_se_cierra_al_tensar():
    """Lo pidió Gabriel (21 dic): antes, el nudo ya estaba apretado cuando la línea se tensaba."""
    X = _tensor_falso()
    # Un apretado de mentira: la cuerda sale del nudo por el firme, 8 d, y al final se queda quieto.
    apretado = [X + np.outer(np.linspace(1, 0, len(X)) ** 8, [8.0 * P.suave(k / 80), 0, 0]) for k in range(81)]
    apretado += [apretado[-1]] * 20
    Xs = [X] * 10 + apretado
    fases = {"paso 1": (0, 2), "paso 4": (2, 10), "apretar": (10, len(Xs) - 1)}
    mano, cierra = ET.en_dos(Xs, fases)
    assert mano[-1][0, 0] - X[0, 0] == pytest.approx(8.0 * ET.A_MANO, abs=0.3)
    assert np.allclose(cierra[-1], Xs[-1], atol=0.02) and len(cierra) < 1.5 * 81
    M = np.eye(4)
    M[:3, 3] = [0.0, -300.0, 0.0]
    seno = np.array([[30.0, -150.0, 40.0], [30.0, -152.0, 40.0]])
    e = ET.armar(Xs, fases, [], M, seno, [0.0, -1.0, 0.0], 0.2)
    a, b = e.fases["tensar"]
    firme = [e.X[f][0, 0] for f in (a, a + len(cierra), b)]
    assert firme[1] - firme[0] == pytest.approx(e.medidas["cierra"], abs=0.05) and e.medidas["cierra"] > 3.0
    assert firme[2] == pytest.approx(firme[1])
    # Lo que sale del nudo lo corre: la línea no se afloja al cerrarlo.
    assert e.medidas["corre"] == pytest.approx(ET.CORRE + e.medidas["cierra"], abs=0.05)
    assert max(np.linalg.norm(e.X[f + 1] - e.X[f], axis=1).max() for f in range(a, b)) < 0.5


def test_al_correr_solo_se_estira_lo_que_va_derecho():
    """Estirar la cuerda donde ya dobla para entrar al nudo hacía una esquina de 57° (21 dic)."""
    X = _tensor_falso()
    a, b = ET.partes(X)
    i, j = ET.derecho(X, a, b)
    assert a <= i < j <= b
    assert P.quiebre(ET.corrido(X, 15.0, a, b, len(X)))[0] < P.quiebre(X)[0] + 5.0


def test_el_tensor_no_se_mueve_al_tensar_ni_con_el_viento(tensor):
    assert tensor.fallas == []
    a = tensor.fases["tensar"][0]
    assert all(np.allclose(x, tensor.X[a]) for x in tensor.X[a:])
    L = tensor.cuerdas["linea"]["pos"]
    fin = L[-1][np.all(np.isfinite(L[-1]), axis=1)]
    assert np.linalg.norm(fin[-1] - tensor.X[-1][0]) < 0.3


# --------------------------------------------------------------------------
# El ocho en la punta de la driza, que corre por la roldana hasta que topa
# --------------------------------------------------------------------------
from nudos.escenas33 import roldana as ER   # noqa: E402

_S = np.array([-8.7, 0.0, 600.0])           # la roldana de mentira, como la del asta: su eje es y


def _driza_falsa() -> dict:
    """Una asta de mentira, como la del lugar (el palo en x = 0, la driza por −x): la driza sube por fuera a la
    roldana, la rodea por arriba, baja junto al palo hasta la cornamusa (dos vueltas de mentira) y su punta cuelga."""
    rho = 2.9
    phi = np.linspace(np.pi, 0.0, 40)
    vuelta = _S + rho * np.column_stack([np.cos(phi), np.zeros(40), np.sin(phi)])
    K1, K2, C0 = np.array([-5.2, 0.0, 320.0]), np.array([-5.2, 0.0, 250.0]), np.array([-4.0, 0.0, 160.0])
    baja = P.unir(np.linspace(vuelta[-1], K1, 200), np.linspace(K1, K2, 60), np.linspace(K2, C0, 80))
    u = np.linspace(0.0, 1.0, 200)          # dos vueltas de mentira, sin esquinas: sale y llega derecha hacia abajo
    cornamusa = C0 + np.column_stack([-3.0 * np.sin(2 * np.pi * u) ** 2, 1.5 * np.sin(2 * np.pi * u) ** 2, -20.0 * u])
    return {"vuelta": vuelta, "baja": baja, "cornamusa": cornamusa,
            "K1": K1, "K2": K2, "adentro": vuelta[-1], "afuera": vuelta[0]}


def _ocho_falso(arriba) -> np.ndarray:
    """Un ocho de mentira, ya en el asta y sin esquinas: el firme baja 20 d desde `arriba`, da una vuelta entera de
    radio 1,5 (corrida 1 d de lado, para no cruzarse) y el chicote cuelga 15 d."""
    arriba = np.asarray(arriba, float)
    firme = np.linspace(arriba, arriba - [0.0, 0.0, 20.0], 101)
    p0 = firme[-1]
    th = np.linspace(np.pi, 3 * np.pi, 200)[1:]
    vuelta = p0 + [1.5, 0.0, 0.0] + np.column_stack([1.5 * np.cos(th), (th - np.pi) / (2 * np.pi), 1.5 * np.sin(th)])
    chicote = np.linspace(vuelta[-1], vuelta[-1] - [0.0, 0.0, 15.0], 76)[1:]
    return P.remuestrear(np.vstack([firme, vuelta, chicote]), 0.2)


@pytest.fixture(scope="module")
def roldana():
    d = _driza_falsa()
    W = _ocho_falso(d["cornamusa"][-1] - [0.0, 0.0, 6.0])
    fases = {"paso 1": (0, 1), "paso 2": (1, 2), "paso 3": (2, 3), "apretar": (3, 4)}
    rol = {"centro": _S.tolist(), "radio": 2.4, "sale": 1.2}
    return ER.armar([W] * 5, fases, [], d, rol, 0.2), d


def test_el_ocho_tiene_las_fases_que_piden_sus_planos(roldana):
    e, _ = roldana
    assert e.fallas == []
    assert e.fases["correr"][0] == e.fases["apretar"][1]
    assert e.fases["tiron"] == (e.fases["correr"][1], len(e.X) - 1)


def test_el_ocho_topa_en_la_caja_de_la_roldana_por_su_lado(roldana):
    e, _ = roldana
    assert e.medidas["topa_en"] == pytest.approx(2.4 + 1.2 + ER.TOPA, abs=0.05)
    final = e.X[-1]
    assert np.linalg.norm(final - _S, axis=1).min() > 2.0        # la cuerda pasa por la garganta, no por el eje
    ocho = final[-60:]
    assert ocho[:, 0].min() > _S[0] and ocho[:, 2].max() < _S[2]    # bajo la roldana, del lado de la punta


def test_la_driza_no_se_estira_al_correr(roldana):
    e, _ = roldana
    L0 = P.largo(e.X[e.fases["apretar"][1]])
    for k in range(e.fases["correr"][0], len(e.X), 15):
        assert P.largo(e.X[k]) == pytest.approx(L0, rel=0.01)


def test_la_driza_va_sola_y_el_otro_tramo_pasa_por_la_mano(roldana):
    """Una bandera nunca toca el suelo (Gabriel, 21 dic): aquí ya está guardada, y la driza la jala una mano."""
    e, d = roldana
    assert e.movimientos == {} and set(e.cuerdas) == {"tramo"}
    T, mano = e.cuerdas["tramo"]["pos"], ER.la_mano(d)
    assert np.isfinite(T).all() and len(T) == len(e.X)
    L0 = P.largo(T[0])

    def entera(k):
        return np.vstack([T[k], e.X[k][1:]])

    for k in range(0, len(T), 20):
        assert np.linalg.norm(T[k][-1] - e.X[k][0]) < 1e-9          # es la misma cuerda que `X`
        assert np.linalg.norm(entera(k) - mano, axis=1).min() < 0.2      # pasa por la mano
        assert T[k][:, 2].min() > P.SUELO - 0.05                    # no baja de la tierra
        assert P.largo(T[k]) == pytest.approx(L0, rel=0.01)
    # Lo que paso la mano es lo que corrió la driza.
    paso = [int(np.argmin(np.linalg.norm(entera(k) - mano, axis=1))) * 0.2 for k in (0, e.fases["correr"][1])]
    assert paso[1] - paso[0] == pytest.approx(e.medidas["corre"], abs=2.0)


def test_lo_que_ya_cayo_en_la_tierra_no_se_mueve(roldana):
    e, _ = roldana
    T = e.cuerdas["tramo"]["pos"]
    n = int((ER.EN_TIERRA - 10.0) / 0.2)
    assert np.allclose(T[:, :n], T[0, :n], atol=0.02) and np.allclose(T[0, :n, 2], P.SUELO, atol=0.02)
    D = ER.monton([0.0, 0.0, 130.0])
    assert P.quiebre(P.remuestrear(D, 0.2))[0] < 10.0


def test_el_monton_de_la_driza_cae_flojo_y_pasa_por_encima_de_si_mismo():
    """Las idas parejas se veían como una parrilla (24 dic). La driza se cruza, sin meterse en sí misma: ni la que ya está
    en la tierra ni la que va cayendo encima."""
    from scipy.spatial import cKDTree
    h, m = 0.25, np.array([0.0, 0.0, 130.0])
    D = P.remuestrear(ER.monton(m), h)
    pares = np.array([(i, j) for i, j in cKDTree(D[:, :2]).query_pairs(0.5) if (j - i) * h > 4.0])
    assert len(pares) > 20 and np.all(D[pares[:, 1], 2] > D[pares[:, 0], 2])       # se cruza, y la de después va arriba
    assert min(np.linalg.norm(D[i] - D[j]) for i, j in cKDTree(D).query_pairs(1.5) if (j - i) * h > 4.0) > 0.97
    assert D[:, 2].min() > P.SUELO - 1e-9 and D[:, 2].max() < 4.0
    baja = ER.BajoLaMano(m)
    for u in np.arange(40.0, baja.u[-1] - 5.0, 9.0):
        C = P.remuestrear(baja._cae(u), h)
        lejos, i = cKDTree(D[:int(u / h)]).query(C)
        otra = (np.arange(len(C))[::-1] * h + u - i * h) > 4.0
        assert lejos[otra].min() > 0.97


def test_la_mano_jala_a_brazadas_y_el_ocho_aguanta_el_segundo_tiron(roldana):
    s, n = ER.corrida(490.0)
    v = np.diff(s[:n - 1])
    assert v.min() >= 0.0 and v.max() <= ER.VEL / P.FPS + 1e-9
    assert s[:n].max() == s[n - 1] == 490.0
    assert 3.0 < n / P.FPS < 8.0
    # Afloja REBOTE y vuelve a quedar trabado, quieto.
    assert s[n:].min() == pytest.approx(490.0 - ER.REBOTE, abs=0.1)
    assert np.allclose(s[-int(0.5 * P.FPS):], 490.0)
    e, _ = roldana
    assert np.allclose(e.X[-1], e.X[e.fases["tiron"][0]])


def test_el_asta_del_ocho_no_dibuja_la_bandera():
    from nudos.escenas33 import dibujo as DI
    l = DI.lugar_sin_su_nudo("driza-en-la-roldana", "ocho")
    nombres = {o.nombre for o in l.objetos}
    assert not any("bandera" in n or "destorcedor" in n for n in nombres)
    assert {"asta-abajo", "asta-arriba", "roldana", "cornamusa"} <= nombres
    assert [n[0] for n in l.nudos] == ["amarres", "vientos"]        # la driza entera la trae la escena


def test_la_driza_suelta_dobla_sin_puntas():
    C = ER.colgada([0.0, 0.0, 100.0], [0.0, 0.0, 1.0], [-10.0, 0.0, 85.0])
    a, _ = P.quiebre(P.remuestrear(C, 0.2))
    assert a < 15.0
    assert C[-1][0] == pytest.approx(-10.0, abs=0.5) and C[-1][2] < 0


# --------------------------------------------------------------------------
# La margarita en el tendedero largo: se ata con la cuerda floja, recoge lo que sobra y se cuelga la ropa
# --------------------------------------------------------------------------
from nudos.escenas33 import tendedero as ETe   # noqa: E402


def _margarita_falsa(n: int = 401) -> tuple[np.ndarray, np.ndarray]:
    """Una cuerda de 80 d derecha a lo largo de x, y la misma doblada en una S (tres tramos y dos medias vueltas de
    radio 1,5), con sus puntas hacia afuera: lo que toma una margarita. Las dos empiezan por la punta de −x (la que va
    al árbol B)."""
    L = 80.0
    derecha = np.column_stack([np.linspace(L / 2, -L / 2, n), np.zeros(n), np.full(n, 0.5)])
    a = (L - 2 * np.pi * 1.5) / 3
    phi = np.linspace(-np.pi / 2, np.pi / 2, 40)[1:-1]
    S = np.vstack([np.column_stack([np.linspace(a, 0.0, 100), np.full(100, -3.0), np.zeros(100)]),
                   np.column_stack([-1.5 * np.cos(phi), -1.5 + 1.5 * np.sin(phi), np.zeros(len(phi))]),
                   np.column_stack([np.linspace(0.0, a, 100), np.zeros(100), np.zeros(100)]),
                   np.column_stack([a + 1.5 * np.cos(phi), 1.5 + 1.5 * np.sin(phi), np.zeros(len(phi))]),
                   np.column_stack([np.linspace(a, 0.0, 100), np.full(100, 3.0), np.zeros(100)])])
    S = S - [a / 2, 0.0, -0.5]
    S = P.remuestrear(S, P.largo(S) / (n - 1), n)
    return derecha[::-1], S[::-1]


@pytest.fixture(scope="module")
def tendedero():
    derecha, S = _margarita_falsa()
    Xs = [derecha] * 3 + [S] * 4
    fases = {"paso 1": (0, 3), "apretar": (3, 6)}
    B1, C1 = np.array([0.0, 0.0, 195.0]), np.array([500.0, 0.0, 195.0])
    # Las vueltas de mentira llegan a su ancla de lado, como las del lugar (que doblan en seco ahí).
    vb = B1 + np.column_stack([np.zeros(40), np.linspace(-8.0, 0.0, 40), np.zeros(40)])
    vc = C1 + np.column_stack([np.zeros(40), np.linspace(0.0, 8.0, 40), np.zeros(40)])
    ten = ETe.Tendedero(B1, C1, vb, vc, 0.2)
    ropa = [{"nombre": "toalla-1", "prenda": "toalla", "medio": [100.0, 0.0, 193.0],
             "prensas": [("prensa-1-1", [90.0, 0.0, 194.0])]},
            {"nombre": "media-4", "prenda": "media", "medio": [400.0, 0.0, 193.0], "prensas": []}]
    return ETe.armar(Xs, fases, [], ten, np.eye(3), np.array([0.0, 0.0, 0.5]), ropa, 0.2), ten


def test_el_tendedero_tiene_las_fases_que_piden_sus_planos(tendedero):
    e, _ = tendedero
    assert e.fallas == []
    assert list(e.fases) == ["paso 1", "apretar", "ropa"]             # nadie jala en los árboles (Gabriel, 23 dic)
    assert e.fases["ropa"] == (e.fases["apretar"][1], len(e.X) - 1)


def test_la_cuerda_no_se_estira_mientras_se_ata_y_empieza_floja(tendedero):
    e, _ = tendedero
    a = e.fases["apretar"][1]
    assert P.largo(e.X[0]) == pytest.approx(P.largo(e.X[a]), rel=0.005)
    assert min(e.medidas["flojo_al_empezar"]) > 5.0


def test_la_margarita_recoge_lo_que_sobra_sin_que_nadie_jale_en_los_arboles(tendedero):
    """Gabriel, 23 dic: «Sí, cámbialo». Las dos puntas siguen atadas; la cuerda queda tensa porque el cuerpo de la margarita se
    alarga, y mide siempre lo mismo."""
    e, ten = tendedero
    a, b = e.fases["apretar"]
    for X in e.X:
        assert np.allclose(X[0], ten.vb[0]) and np.allclose(X[-1], ten.vc[-1])
    largos = [P.largo(X) for X in e.X[:b + 1]]
    assert max(largos) - min(largos) < 0.5 and P.sin_tensar("tendedero", e.X, 0) == []
    baja = lambda X: ten.medio(ETe.TENSA)[2] - X[(X[:, 0] > 100.0) & (X[:, 0] < 150.0), 2].min()      # noqa: E731  (un lado)
    assert baja(e.X[a]) > 10.0 and baja(e.X[b]) < 0.3 * baja(e.X[a])
    assert np.linalg.norm(e.X[b + 1] - e.X[b], axis=1).max() < 0.2             # y no brinca al empezar la ropa
    assert e.medidas["crece_el_cuerpo"] == pytest.approx(ETe.SOBRA, abs=0.3)   # la de mentira no devuelve cuerda: solo lo que sobra


def test_el_cuerpo_de_la_margarita_se_alarga_solo_en_sus_tres_tramos():
    _, S = _margarita_falsa()
    e = np.array([1.0, 0.0, 0.0])
    medio, ancho = ETe.medio_del_cuerpo([S], e)
    assert abs(medio) < 0.5 and ancho > 8.0
    Y = ETe.alargada(S, e, medio, 2.0, 6.0)
    assert P.largo(Y) == pytest.approx(P.largo(S) + 18.0, abs=0.1)             # cada d que crece toma tres de cuerda
    afuera = np.abs(S[:, 0] - medio) > 2.0
    assert np.allclose(Y[afuera] - S[afuera], 3.0 * np.sign(S[afuera, 0] - medio)[:, None] * e)
    assert np.allclose(Y[:, 1:], S[:, 1:])
    with pytest.raises(ValueError):
        ETe.medio_del_cuerpo([np.column_stack([np.linspace(0, 80, 400), np.zeros(400), np.zeros(400)])], e)


def test_al_apretar_el_nudo_sube_y_con_la_ropa_vuelve_a_la_copia(tendedero):
    e, ten = tendedero
    from nudos.lugares import LARGO_COMBA
    medio = lambda x: x[np.argmin(np.abs(x[:, 0] - 250.0)), 2]   # noqa: E731  (el alto del nudo)
    a, t = e.fases["apretar"]
    assert medio(e.X[t]) > medio(e.X[a]) + 2.0
    assert medio(e.X[-1]) == pytest.approx(ten.medio(LARGO_COMBA)[2], abs=1.0)


def test_la_ropa_espera_lejos_y_termina_en_su_lugar(tendedero):
    e, _ = tendedero
    for nombre in ("toalla-1", "prensa-1-1", "media-4"):
        m = e.movimientos[nombre]
        assert m[0][2, 3] == ETe.LEJOS
        assert np.allclose(m[-1], np.eye(4), atol=1e-6)
    # La media se cuelga después de la toalla.
    llega = {n: int(np.argmax(e.movimientos[n][:, 2, 3] > ETe.LEJOS)) for n in ("toalla-1", "media-4")}
    assert llega["media-4"] > llega["toalla-1"]
    # Cada una entra por afuera del nudo, que está en el medio: en el reel, derecho desde abajo, aparecía dentro del cuadro.
    entra = {n: e.movimientos[n][llega[n]][0, 3] for n in llega}
    assert entra["toalla-1"] == pytest.approx(-ETe.DE_LADO, abs=0.5) and entra["media-4"] == pytest.approx(ETe.DE_LADO, abs=0.5)


# --------------------------------------------------------------------------
# El amarre trípode: se ata acostado, se para, se abren las patas y la olla se llena
# --------------------------------------------------------------------------
from nudos.escenas33 import tripode as ETr   # noqa: E402

_YS, _ZC, _RB = (-6.1, 0.0, 6.1), 4.6, 3.0


def _amarre_falso(n: int = 1200) -> np.ndarray:
    """Cuatro vueltas alrededor de los tres palos juntos de la ficha (a lo largo de x, en y = −6,1, 0 y 6,1, con su
    eje a 4,6 de la mesa): una elipse que los abraza, que avanza en x."""
    t = np.linspace(0.0, 8 * np.pi, n)
    return np.column_stack([np.linspace(-4.0, 4.0, n), 9.0 * np.cos(t), _ZC + 3.0 * np.sin(t)])


@pytest.fixture(scope="module")
def tripode():
    from nudos import lugares as L
    X = _amarre_falso()
    Xs = [X] * 8
    fases = {**{f"paso {i}": (i - 1, i) for i in range(1, 8)}, "apretar": (6, 7)}
    T = L.patas_del_tripode(159.0)
    # La copia de mentira: la cuerda llevada a las patas abiertas, sin relajar.
    W = ETr.pesos(X, _YS, _ZC, L.TRIPODE_MEZCLA)
    copia = sum(W[:, [i]] * (X @ np.asarray(p["M"])[:3, :3].T + np.asarray(p["M"])[:3, 3])
                for i, p in enumerate(T["patas"]))
    return ETr.armar(Xs, fases, [], T, copia, _YS, _ZC, _RB, L.TRIPODE_MEZCLA, aviso=lambda *a: None), T, copia


def test_el_tripode_tiene_las_fases_que_piden_sus_planos(tripode):
    e, _, _ = tripode
    assert e.fallas == []
    assert e.fases["paso 6"] == (e.fases["paso 6"][0], 7)
    assert e.fases["paso 7"][0] == 7
    assert e.fases["llenar"] == (e.fases["paso 7"][1], len(e.X) - 1)


def test_el_tripode_se_ata_acostado_y_termina_en_la_copia(tripode):
    e, T, copia = tripode
    # Acostados: el eje de cada palo, a lo largo de la tierra, a la misma altura.
    for k, p in enumerate(T["patas"]):
        m = e.movimientos[f"pata-{k}"]
        ab = np.array([p["a"] + [1.0], p["b"] + [1.0]]) @ m[0].T
        assert ab[0, 2] == pytest.approx(ab[1, 2], abs=1e-6)
        assert np.allclose(m[-1], np.eye(4), atol=1e-9)
    assert e.medidas["suelo_en_la_ficha"] == pytest.approx(_ZC - 3.0 - ETr.RADIO, abs=0.05)
    assert e.datos["junta"][0][2] < 10.0
    assert np.linalg.norm(e.datos["junta"][-1] - T["centro"]) < 3.0
    assert np.allclose(e.X[-1], copia)


def test_en_el_vertical_la_camara_acompana_al_amarre_cuando_el_tripode_se_para(tripode):
    """Arranca un ancho a la izquierda y en 2 s llega a la de la toma, sin girar (Gabriel, 22 dic: «Prueba 2»)."""
    from nudos.escenas33.previa import FPS_PREVIA, camaras, linea
    e, _, _ = tripode
    esc, l = "tripode-del-fogon", L.lugar("fogon")
    lin = [x for x in linea(e, esc) if x[1] == "tripode"]
    ancho = PL.tomas(l, None, 16 / 9)
    c = ancho["tripode"]
    assert np.allclose(camaras(e, esc, l, lin, ancho), [*c["pos"], *c["target"]])
    asp = 9 / 16
    tomas = PL.tomas(l, None, asp, (0.05, 0.22, 0.95, 0.62))
    pos, mira = (np.asarray(tomas["tripode"][q], float) for q in ("pos", "target"))
    C = camaras(e, esc, l, lin, tomas)
    corrida = C[:, 3:] - mira
    assert np.allclose(C[:, :3] - pos, corrida)
    f = mira - pos
    dist = np.linalg.norm(f)
    derecha = np.cross(f / dist, [0.0, 0.0, 1.0])
    derecha /= np.linalg.norm(derecha)
    x = corrida @ derecha / (2 * np.tan(np.radians(PL.FOV) / 2) * asp * dist)
    llega = 2 * FPS_PREVIA
    assert x[0] == pytest.approx(-1.0) and x[llega // 2] < -0.05 and np.all(np.diff(x) >= -1e-9)
    assert np.allclose(x[llega:], 0.0, atol=1e-3) and np.abs(np.diff(x)).max() * FPS_PREVIA < 1.5
    # Al volver a la toma, al final de la escena, ya no entra corrida.
    ultimo = camaras(e, esc, l, [(len(e.X) - 1, "tripode")], tomas)[0]
    assert np.allclose(ultimo, np.r_[pos, mira])


def test_las_patas_se_abren_sin_tocarse_ni_entrar_en_la_tierra(tripode):
    e, _, _ = tripode
    assert e.medidas["patas_mas_cerca"] >= 2 * 2.5
    assert e.medidas["pie_mas_bajo"] > -0.5


def test_la_olla_baja_al_final_y_se_llena(tripode):
    e, _, _ = tripode
    a, b = e.fases["paso 7"]
    for nombre in ETr.COLGADO:
        m = e.movimientos[nombre]
        assert m[a][2, 3] == ETr.LEJOS
        assert np.allclose(m[b], np.eye(4))
    assert e.datos["agua"][b] == 0.0 and e.datos["agua"][-1] == pytest.approx(1.0)


def test_la_olla_del_tripode_aparece_fuera_del_cuadro():
    """Con 150 d aparecía de golpe arriba del trípode (24 dic)."""
    from nudos import lugares as L, montaje as MO, planos as PL
    l = L.lugar("fogon")
    cam = PL.tomas(l, None, 16 / 9)["tripode"]          # en los reels ya está colgada
    for nombre in ETr.COLGADO:
        d = l.objeto(nombre).datos
        Q = np.vstack([np.asarray(d[c], float).reshape(-1, 3) for c in ("eslabones", "puntos", "en") if c in d])
        for q in Q[::20] + [0.0, 0.0, ETr.CUELGA_SUBE]:
            assert MO._proyectar(cam, q, (1920, 1080))[1] < 0, nombre


def test_la_cuerda_acostada_no_pasa_bajo_la_tierra():
    X = np.column_stack([np.linspace(0.0, 10.0, 101), np.zeros(101), np.linspace(-2.0, 6.0, 101)])
    Y = ETr.al_suelo(X, 1.0)
    assert Y[:, 2].min() > 1.0 + ETr.RADIO
    alto = X[:, 2] >= 1.0 + ETr.RADIO + ETr.SUAVE_SUELO
    assert np.array_equal(Y[alto], X[alto])


# --------------------------------------------------------------------------
# El amarre diagonal: se ata en el cruce de las diagonales y las ollas cargan la mesa
# --------------------------------------------------------------------------
from nudos.escenas33 import diagonal as EDi   # noqa: E402


@pytest.fixture(scope="module")
def diagonal():
    from nudos import lugares as L
    from nudos.practica import cosas_de_la_mesa
    l = L.lugar("cocina")
    M = np.asarray(next(p["matriz"] for _, slug, p in l.nudos if slug == "amarre-diagonal"), float)
    X = _amarre_falso()
    fases = {**{f"paso {i}": (i - 1, i) for i in range(1, 8)}, "apretar": (7, 8)}
    cosas = cosas_de_la_mesa(l)
    return EDi.armar([X] * 9, fases, [], M, cosas, aviso=lambda *a: None), M, X, cosas, l


def test_el_diagonal_tiene_las_fases_que_piden_sus_planos(diagonal):
    e, _, _, _, _ = diagonal
    assert e.fallas == []
    assert set(e.fases) == {f"paso {i}" for i in range(1, 8)} | {"ollas"}
    assert e.fases["paso 7"] == (6, 8)
    assert e.fases["ollas"] == (8, len(e.X) - 1)
    assert (e.fases["ollas"][1] - e.fases["ollas"][0]) / P.FPS == pytest.approx(6.1)
    from nudos.apoyo import llegadas
    assert max(a.cuadro for a in llegadas({"movimientos": e.movimientos}, diagonal[4])) < e.fases["ollas"][1] - 3


def test_el_cruce_no_se_mueve_y_es_la_copia_del_lugar(diagonal):
    e, M, X, _, _ = diagonal
    copia = X @ M[:3, :3].T + M[:3, 3]
    a, b = e.fases["ollas"]
    assert all(np.allclose(e.X[f], copia) for f in range(a, b + 1))


def test_las_ollas_del_diagonal_aparecen_fuera_del_cuadro(diagonal):
    """Con 150 d, el fondo de la olla grande aparecía de golpe en el borde del reel (24 dic)."""
    from nudos import montaje as MO, planos as PL
    _, _, _, cosas, l = diagonal
    cam = PL.tomas(l, None, 9 / 16, (0.05, 0.22, 0.95, 0.62))["mesa-lejos"]
    for nombre in cosas:
        d = l.objeto(nombre).datos
        for a in np.linspace(0.0, 2 * np.pi, 24):
            q = np.asarray(d["en"], float) + [d["r"] * np.cos(a), d["r"] * np.sin(a), EDi.OLLAS_ARRIBA]
            assert MO._proyectar(cam, q, (1080, 1920))[1] < 0, nombre


def test_las_ollas_bajan_una_tras_otra_sin_atravesarse(diagonal):
    from nudos.practica import OLLAS_ESPERAN, choques_de_mesa
    e, _, _, cosas, l = diagonal
    assert len(cosas) == 4 and cosas[-1] == "olla-4"     # la grande, al final
    llega = []
    for nombre in cosas:
        m = e.movimientos[nombre]
        assert m[0][2, 3] == OLLAS_ESPERAN
        assert np.allclose(m[-1], np.eye(4))
        llega.append(int(np.flatnonzero(m[:, 2, 3] == 0.0)[0]))
    assert llega == sorted(llega) and len(set(llega)) == 4
    F = len(e.X)
    quietos = {o.nombre: np.repeat(np.eye(4)[None], F, axis=0) for o in l.objetos if o.nombre.startswith("tablero-")}
    choca = choques_de_mesa({**quietos, **e.movimientos}, F, l, cada=6)
    assert not [par for par in choca if any(n in cosas for n in par)]


# --------------------------------------------------------------------------
# La cuerda que crece: los amarres guardan hasta dónde se ve (`visible`)
# --------------------------------------------------------------------------
def _tramos_que_crecen(X, h: float) -> list:
    """Los siete tramos de un amarre de siete pasos: la cuerda entera en cada cuadro y lo que se ve, que crece."""
    L = (len(X) - 1) * h
    v = np.linspace(0.1 * L, L, 7)
    tr = []
    for k in range(7):
        t = _Tramo(k + 2, [X] * 5, [])
        t.visible = np.linspace(v[k], v[min(k + 1, 6)], 5).tolist()
        tr.append(t)
    return tr


@pytest.mark.parametrize("slug", ["amarre-tripode", "amarre-diagonal"])
def test_en_los_amarres_la_cuerda_crece_mientras_se_ata(slug, monkeypatch):
    """La previa y el dibujo muestran solo lo que ya se ató: con la cuerda entera, el amarre salía terminado desde el
    paso 1 (la primera previa del trípode, 21 dic)."""
    from types import SimpleNamespace

    from nudos import lugares as L
    from nudos.escenas33 import ESCENAS, previa as EPv
    from nudos.spec import cargar
    spec = cargar(slug)
    X = _amarre_falso()
    h = P.largo(X) / (len(X) - 1)
    tr = _tramos_que_crecen(X, h)
    monkeypatch.setattr(L, "tripode_abierto", lambda X, T, h, pa: X @ np.asarray(T["patas"][1]["M"])[:3, :3].T
                        + np.asarray(T["patas"][1]["M"])[:3, 3])
    escena = spec.video.aplicacion.escena
    e = ESCENAS[escena](spec, SimpleNamespace(pasos=[SimpleNamespace(h=h)]), tr, lambda *a: None)
    F = len(e.X)
    assert len(e.visible) == F and e.extra(escena)["visible"] == e.visible
    largos = [P.largo(e.cuerda(k)) for k in (0, e.fases["paso 3"][0], e.fases["paso 5"][0], F - 1)]
    assert largos[0] < 0.15 * largos[-1] and largos == sorted(largos)
    assert len(e.cuerda(F - 1)) == len(X)
    dibujada = EPv.cuerdas_previa(e, [0, F - 1])[0][0]
    assert P.largo(dibujada[0]) == pytest.approx(largos[0])
    with pytest.raises(ValueError, match="crece"):
        P.seguidos(tr, 7, h)


def _amarre_de_verdad(modelo, de: str):
    """Un amarre de verdad, ya construido: su especificación, las poses de su ficha y sus tramos. `de`: «poses», del paso
    n − 1 al n con las poses de la especificación (atarlos tarda cerca de un minuto cada uno); «atado», los que
    guardó `video.atar`."""
    import json

    from nudos.animar import poses_plantilla
    from nudos.video import Tramo, carpeta_cuadros
    spec, slug = modelo.spec, modelo.spec.slug
    PP = poses_plantilla(modelo)
    if de == "poses":
        tr = [Tramo(B.n, "mano", [A.puntos, A.puntos, B.puntos], {}, [], {}, [A.visible, A.visible, B.visible])
              for A, B in zip(PP[:-1], PP[1:])]
        # El apretado, como lo da `animar.animar_apretado`: sin `visible`.
        tr.append(Tramo(len(spec.pasos) + 1, "apretar", [PP[-1].puntos] * 3, {}, [], {}, None))
        return spec, PP, tr
    d = carpeta_cuadros(slug)
    if not (d / "atado.json").exists() or not (d / "atado.npz").exists():
        pytest.skip(f"no hay atado guardado de {slug} en {d}")
    info = json.loads((d / "atado.json").read_text(encoding="utf-8"))
    with np.load(d / "atado.npz") as z:
        tr = [Tramo(t["n"], t["modo"], [z[f"t{k}c{i}"].astype(float) for i in range(t["cuadros"])], t["fases"],
                    t["fallas"], t["medidas"], z[f"t{k}v"].tolist() if t.get("visible") else None)
              for k, t in enumerate(info["tramos"])]
    return spec, PP, tr


@pytest.mark.parametrize("de", ["poses", "atado"])
@pytest.mark.parametrize("slug", ["amarre-tripode", "amarre-diagonal"])
def test_la_escena_de_un_amarre_muestra_cada_paso_de_su_ficha(slug, de, monkeypatch, modelo_amarre_tripode,
                                                              modelo_amarre_diagonal):
    """Con los tramos de verdad: al final de cada paso, en la escena se ve la misma cuerda que en ese paso de la
    ficha, y nada de los siguientes. Un atado falso sin `visible` no lo notaba (21 dic)."""
    from nudos import lugares as L
    from nudos.animar import cuerda_visible
    from nudos.escenas33 import ESCENAS, previa as EPv
    modelo = {"amarre-tripode": modelo_amarre_tripode, "amarre-diagonal": modelo_amarre_diagonal}[slug]
    spec, PP, tr = _amarre_de_verdad(modelo, de)
    # La copia con las patas abiertas (15 s) no cambia lo que se ve de la cuerda.
    monkeypatch.setattr(L, "tripode_abierto", lambda X, T, h, pa: X @ np.asarray(T["patas"][1]["M"])[:3, :3].T
                        + np.asarray(T["patas"][1]["M"])[:3, 3])
    e = ESCENAS[spec.video.aplicacion.escena](spec, modelo, tr, lambda *a: None)
    assert len(e.visible) == len(e.X)
    # En el trípode, el paso 6 de la escena es el cierre entero (los pasos 6 y 7 de la ficha).
    finales = {n: e.fases[f"paso {n}"][1] for n in range(1, 6)}
    if slug == "amarre-diagonal":
        finales[6] = e.fases["paso 6"][1]
    for n, k in finales.items():
        assert PP[n - 1].n == n
        assert e.visible[k] == pytest.approx(PP[n - 1].visible, abs=0.05), (n, k)
        ficha = cuerda_visible(PP[n - 1].puntos, PP[n - 1].h, PP[n - 1].visible)[0]
        for vista in (e.cuerda(k), EPv.cuerdas_previa(e, [k])[0][0][0]):
            # En el trípode, la cuerda que se asienta en la tierra se acorta hasta 1 % (`tripode.al_suelo`).
            assert P.largo(vista) == pytest.approx(P.largo(ficha), rel=0.02), (n, k)
    vistos = [e.visible[k] for k in finales.values()]
    assert all(a + 5.0 < b for a, b in zip(vistos, vistos[1:] + [e.visible[-1]]))
    assert np.all(np.diff(e.visible) >= -1e-6)
    assert e.visible[-1] == pytest.approx(PP[-1].visible, abs=0.05)


# --------------------------------------------------------------------------
# El atado guardado, con los cruces de la especificación de hoy (`al_dia`)
# --------------------------------------------------------------------------
def _tramos_de_las_poses(modelo) -> list:
    """Un atado con las poses de hoy de un nudo de una cuerda: un cuadro por paso y el apretado."""
    from nudos.animar import poses_video
    from nudos.video import Tramo
    PV = poses_video(modelo)
    tr = [Tramo(B.n, "punta", [np.array(B.X)], {}, [], {}) for B in PV[1:]]
    return tr + [Tramo(PV[-1].n + 1, "apretar", [np.array(PV[-1].X)], {}, [], {})]


def _voltear(tramo, modelo, n: int, k: int) -> None:
    """Pone al revés el cruce k del paso n: el tramo de encima pasa por debajo, por el mismo camino visto desde
    arriba."""
    from nudos.animar import poses_video
    from nudos.cruces import encontrar_cruces
    B = next(p for p in poses_video(modelo) if p.n == n)
    X = tramo.X[-1]
    a, b = B.tramo_ficha()
    c = encontrar_cruces(X[a:b + 1], B.h)[k]
    s = (np.arange(len(X)) - a) * B.h
    za, zb = np.interp(c.sa, s, X[:, 2]), np.interp(c.sb, s, X[:, 2])
    for en, sube in ((c.sa, zb - za), (c.sb, za - zb)):
        X[:, 2] += sube * np.exp(-((s - en) / 0.5) ** 2)


def test_un_atado_con_los_cruces_de_hoy_pasa(modelo_tensor_ajustable):
    from nudos.escenas33 import al_dia as AD
    tr = _tramos_de_las_poses(modelo_tensor_ajustable)
    fallas, distancias = AD.revisar(modelo_tensor_ajustable, tr)
    assert fallas == []
    assert set(distancias) == {f"paso {t.n}" for t in tr[:-1]} and max(distancias.values()) == 0.0


@pytest.mark.parametrize("cual", ["ultimo paso", "apretado"])
def test_un_atado_con_un_cruce_al_reves_detiene_la_escena(modelo_tensor_ajustable, cual, monkeypatch):
    """El tensor ajustable del 14 dic, con el chicote por encima en el cruce 8, entró a una previa después de que
    Gabriel aprobara pasarlo por debajo (21 dic)."""
    from nudos import escenas33 as E33
    from nudos.escenas33 import al_dia as AD, aplicacion
    monkeypatch.setattr(E33, "PIEZA", {})              # con el atado que se le da, y no con el de su carpeta
    tr = _tramos_de_las_poses(modelo_tensor_ajustable)
    k = -2 if cual == "ultimo paso" else -1
    _voltear(tr[k], modelo_tensor_ajustable, tr[-2].n, 0)
    fallas, _ = AD.revisar(modelo_tensor_ajustable, tr)
    assert len(fallas) == 1 and ("apretado" in fallas[0]) == (cual == "apretado")
    with pytest.raises(AD.AtadoViejo, match="volver a atarlo"):
        aplicacion(modelo_tensor_ajustable.spec, modelo_tensor_ajustable, tr, lambda *a: None)


FUGITIVO = "1U 2U 3O 4O 5U 5O 6U 7U 2O 6O 4U 3U 7O 1O"


@pytest.mark.parametrize("guardada, cruce", [
    ("1U 2U 3O 4O 5U 5O 6U 2O 6O 4U 3U 1O", "7"),               # el del fugitivo: la punta deja la vuelta de al lado
    ("1U 2O 3U 4U 4O 5U 1O 5O 3O 2U 6U 6O", None),              # le falta el 1, y los demás cambian
    ("1U 2U 3O 4O 5U 5O 6U 7O 2O 6O 4U 3U 7U 1O", None),        # el 7, al revés en la punta
    ("1O 2U 3O 4O 5U 5O 6U 7U 2O 6O 4U 3U 7O 1U", None),        # el 1, al revés en la punta
    ("1U 2U 3O 4O 5U 5O 6O 2O 6U 4U 3U 1O", None),              # falta el 7, y además el 6 va al revés
    ("1U 2U 3O 4U 5U 2O 5O 3U 6O 1O", None),                    # faltan dos
    ("1U 2U 3O 4O 5U 6U 2O 5O 4U 3U 6O 1O", None),              # falta el 5, que no es de la punta
])
def test_solo_la_punta_del_chicote_puede_perder_un_cruce_al_apretar(guardada, cruce):
    """24 dic: el fugitivo, bien atado, no dejaba armar su escena."""
    from nudos.escenas33 import al_dia as AD
    assert AD._corre_la_punta(guardada.split(), FUGITIVO.split()) == cruce
    assert AD._corre_la_punta(FUGITIVO.split(), guardada.split()) == cruce       # y si es el guardado el que lo tiene


@pytest.mark.parametrize("lecturas, pasa", [
    ({1.2: "1U 2O 3U 4U 3O 4O 1O 2U", 0.8: "1U 2O 1O 2U"}, True),       # con 1,2, la segunda vuelta cuenta como la primera
    ({1.2: "1U 2O 3U 4U 3O 4O 1O 2U", 0.6: "1U 2O 1O 2U"}, True),
    ({1.2: "1O 2O 1U 2U"}, False),                                       # al revés con todas
])
def test_el_apretado_sobre_un_palo_vale_si_con_una_lectura_da_los_cruces_de_hoy(lecturas, pasa, monkeypatch):
    """24 dic: la media llave y dos cotes, bien atada, detenía el toldo."""
    from nudos.escenas33 import al_dia as AD
    X = np.zeros((5, 3))
    poses = [SimpleNamespace(n=n, X=X, puntos=X, esperada="1U 2O 1O 2U".split()) for n in (1, 2)]
    monkeypatch.setattr("nudos.animar.poses_atado", lambda m: poses)
    monkeypatch.setattr(AD, "_leidos", lambda X, B, spec: list(B.esperada))
    monkeypatch.setattr(AD, "_leidos_apretado", lambda X, B, spec, en: lecturas.get(en, lecturas[1.2]).split())
    tramos = [SimpleNamespace(n=n, X=[X]) for n in (2, 3)]
    fallas, _ = AD.revisar(SimpleNamespace(spec=SimpleNamespace(plantilla=None)), tramos)
    assert (fallas == []) == pasa and all("apretado" in f for f in fallas)


def test_el_apretado_con_la_segunda_vuelta_mas_alta_se_lee(modelo_ballestrinque_doble):
    """24 dic: el ballestrinque doble que aprobó Gabriel el 23 daba «otros cruces». Al apretar, su segunda vuelta queda a 1,1 d
    de la que toca el palo; aquí se sube 0,3 d la de la pose, que hace lo mismo. Con los cruces al revés sigue sin pasar."""
    from nudos.animar import poses_atado
    from nudos.anfitrion import sobre_superficie
    from nudos.escenas33 import al_dia as AD
    m = modelo_ballestrinque_doble
    tr, poste = _tramos_de_las_poses(m), sobre_superficie(m.spec.anfitrion)
    X = tr[-1].X[-1]
    x, th, r = poste.cilindricas(X)
    segunda = (r > poste.rb + 0.5) & (r < poste.rb + 1.6)
    X[segunda] = poste.punto(x[segunda], np.degrees(th[segunda]), r[segunda] + 0.3)
    B = max(poses_atado(m), key=lambda p: p.n)
    assert [AD._leidos_apretado(X, B, m.spec, en) == list(B.esperada) for en in AD.EN_EL_PALO] == [False, False, False, True]
    assert AD.revisar(m, tr)[0] == []
    palo = r < poste.rb + 1.6
    X[palo] = poste.punto(x[palo], np.degrees(th[palo]), 2 * poste.rb + 1.0 - r[palo])       # la de abajo, encima
    assert ["apretado" in f for f in AD.revisar(m, tr)[0]] == [True]


@pytest.mark.parametrize("metido, salido", [("1O 2O 3U 2U 3O 1U", "1O 2U 1U 2O"), ("1O 2U 3O 2O 3O 1U", "1U 2O 1O 2O"),
                                            ("1U 2O 3U 2U 3U 1O", "1O 2U 1U 2U")])
def test_el_chicote_que_se_sale_de_donde_estaba_metido_no_pasa(metido, salido):
    """24 dic: con un solo cruce en la punta («… 3O 1U»), perderlo es que el nudo se deshizo."""
    from nudos.escenas33 import al_dia as AD
    # Quitado el 1, el único de la punta, y numerados otra vez los demás.
    n = {}
    assert [f"{n.setdefault(x[0], len(n) + 1)}{x[1]}" for x in metido.split() if x[0] != "1"] == salido.split()
    assert AD._corre_la_punta(salido.split(), metido.split()) is None
    assert AD._corre_la_punta(metido.split(), salido.split()) is None


def test_un_atado_que_solo_se_mueve_distinto_se_avisa(modelo_tensor_ajustable):
    from nudos.escenas33 import al_dia as AD
    tr = _tramos_de_las_poses(modelo_tensor_ajustable)
    tr[0].X[-1] += [2.0, 0.0, 0.0]
    dicho = []
    AD.exigir(modelo_tensor_ajustable, tr, dicho.append)
    assert len(dicho) == 1 and f"paso {tr[0].n} a 2.0 d" in dicho[0]


def test_un_atado_sin_un_paso_o_con_otra_cuerda_no_pasa(modelo_tensor_ajustable):
    from nudos.escenas33 import al_dia as AD
    tr = _tramos_de_las_poses(modelo_tensor_ajustable)
    assert "faltan" in AD.revisar(modelo_tensor_ajustable, tr[1:])[0][0]
    tr[0].X[-1] = tr[0].X[-1][:-3]
    assert "nodos" in AD.revisar(modelo_tensor_ajustable, tr)[0][0]


def test_un_amarre_guardado_es_el_de_hoy(modelo_amarre_diagonal):
    from nudos.escenas33 import al_dia as AD
    _, _, tr = _amarre_de_verdad(modelo_amarre_diagonal, "poses")
    assert AD.revisar(modelo_amarre_diagonal, tr)[0] == []
    tr[3].X[-1] = tr[3].X[-1] + [0.5, 0.0, 0.0]
    assert "paso 5" in AD.revisar(modelo_amarre_diagonal, tr)[0][0]


# --------------------------------------------------------------------------
# El amarre redondo: el asta que se para con sus vientos, y la bandera que sube
# --------------------------------------------------------------------------
from nudos.escenas33 import redondo as RE   # noqa: E402


def test_el_asta_acostada_queda_en_la_tierra_con_la_cara_de_la_ficha_hacia_arriba():
    M = RE.postura(0.0, 0.0, 3.5, 50.0)
    pie, punta = RE._aplicar(M, np.array([[0.0, 0.0, -50.0], [0.0, 0.0, 625.0]]))
    assert pie == pytest.approx([0.0, 0.0, 3.5], abs=1e-9) and punta[2] == pytest.approx(3.5, abs=1e-9)
    assert np.degrees(np.arctan2(punta[1], punta[0])) == pytest.approx(RE.ACUESTA)
    assert M[:3, :3] @ [-1.0, 0.0, 0.0] == pytest.approx([0.0, 0.0, 1.0], abs=1e-9)
    # Parada y dentro del hoyo, está en su lugar; en el camino, nada baja de la tierra.
    assert np.allclose(RE.postura(1.0, 1.0, 3.5, 50.0), np.eye(4), atol=1e-9)
    for s in np.linspace(0, 1, 9):
        z = RE._aplicar(RE.postura(s, 0.0, 3.5, 50.0), np.array([[0.0, 0.0, -50.0], [0.0, 0.0, 625.0]]))[:, 2]
        assert z.min() > -1e-9


def test_un_viento_suelto_cuelga_del_asta_y_se_arrastra_sin_estirarse():
    A = RE.Arrastrada([200.0, -350.0, 4.0], 5.0, 560.0)
    puntas = [A.cuadro([200.0, -350.0, 4.0])[-1].copy()]
    antes = None
    for u in np.linspace(0.0, 1.0, 120):
        p = np.array([200.0 * (1 - u), -350.0 * (1 - u), 4.0 + 440.0 * u])
        Q = A.cuadro(p)
        assert np.allclose(Q[0], p) and Q[:, 2].min() >= P.SUELO - 1e-9
        assert P.largo(Q) == pytest.approx(560.0, rel=0.03)
        if antes is not None:
            assert np.linalg.norm(Q - antes, axis=1).max() < 25.0           # no va a saltos (la punta sube 5 d)
        antes = Q
        puntas.append(Q[-1].copy())
    assert np.linalg.norm(puntas[1] - puntas[0]) < 1e-6                     # al empezar, su punta no se mueve
    assert np.linalg.norm(puntas[-1] - puntas[0]) > 50.0                    # y al final se arrastró
    # La que no se mueve se queda como estaba.
    quieta = A.cuadro(p)
    assert np.allclose(quieta, A.cuadro(p), atol=0.5)
    with pytest.raises(ValueError, match="mide"):
        A.cuadro([0.0, 0.0, 700.0])


def test_la_mano_lleva_el_viento_alrededor_del_asta_y_no_a_traves():
    """De un lado del asta al otro: la cuerda no pasa por el palo, que está en el origen."""
    s = np.linspace(0.0, 1.0, 200)[:, None]
    A = np.array([4.0, 0.0, 400.0]) * (1 - s) + np.array([200.0, 0.0, 0.5]) * s
    B = np.array([-3.0, 2.5, 400.0]) * (1 - s) + np.array([-150.0, 260.0, 2.0]) * s
    assert np.allclose(RE.rodea(A, B, 0.0), A) and np.allclose(RE.rodea(A, B, 1.0), B)
    for u in np.linspace(0.05, 0.95, 19):
        Q = RE.rodea(A, B, u)
        assert np.hypot(Q[100:, 0], Q[100:, 1]).min() > 60.0
        assert Q[0] == pytest.approx((1 - u) * A[0] + u * B[0])


class _DrizaDeMentira:
    """Una driza derecha junto al asta; la bandera, 150 d más abajo al empezar."""
    quieta = np.linspace([-11.6, 0.0, 420.0], [-5.0, 0.0, 100.0], 400)
    junta = 20.0
    largo = float(np.linalg.norm(quieta[-1] - quieta[0]))

    def baja(self, bandera):
        return 150.0

    def libre(self, s):
        return self.quieta + [0.0, 0.0, -s * 0.2]


@pytest.fixture(scope="module")
def redondo():
    from nudos import lugares as L, planos as PL
    # Un amarre de mentira: seis vueltas a los dos palos, a lo largo de x, que crecen.
    t = np.linspace(0.0, 12 * np.pi, 1500)
    X = P.remuestrear(np.column_stack([t / 3 - 6.0, 6.0 * np.cos(t), 4.0 + 3.4 * np.sin(t)]), 0.2)
    n = 40
    visible = np.linspace(5.0, (len(X) - 1) * 0.2, n)
    fases = {f"paso {k}": (5 * (k - 1), 5 * k) for k in range(1, 8)}
    fases["apretar"] = (35, n - 1)
    R = np.column_stack([[0.0, 0.0, 1.0], [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0]])
    amarres = [P.matriz(R, [4.0, 0.0, z]) for z in (266.0, 309.0)]
    l = L.lugar("asta")
    lugar = {"amarres": amarres, "zc": 4.0, "ys": [-2.7, 2.7], "rb": 2.5, "entierra": 50.0,
             "bandera": l.objeto("bandera").datos, "tomas": PL.tomas(l, None, 16 / 9)}
    arriba = []
    for k, (z, g) in enumerate(L.VIENTOS_ASTA, 1):
        u = RE._hacia(g)
        sale = RE._u(u * 0.6 - RE.Z)
        en = np.array([0.0, 0.0, z]) + 3.0 * u
        arriba.append({"nombre": f"viento-{k}", "nudo": np.linspace(en, en + 6.0 * sale, 31), "sale": sale,
                       "estaca": l.objeto(f"estaca-{k}").datos, "eje": np.zeros(3)})
    tensor = [_tensor_falso()] * 4
    return RE.armar([X] * n, visible, fases, [], lugar, arriba, tensor, _DrizaDeMentira(), 0.2), lugar


def test_el_asta_tiene_las_fases_que_piden_sus_planos(redondo):
    e, _ = redondo
    orden = [f"paso {k}" for k in range(1, 8)] + ["el otro amarre", "parar el asta", "izar", "viento"]
    assert list(e.fases) == orden
    # «izar» empieza un cuadro después: con el último de «parar el asta», la bandera aparecía antes del corte (24 dic).
    assert all(e.fases[b][0] - e.fases[a][1] == (b == "izar") for a, b in zip(orden, orden[1:]))
    assert e.fases["viento"][1] == len(e.X) - 1
    for nombre, c in e.cuerdas.items():
        assert int(c["desde"]) + len(c["pos"]) == len(e.X), nombre
        assert len({len(q) for q in c["pos"]}) == 1, nombre                 # la previa los pide parejos
    assert all(len(M) == len(e.X) for M in e.movimientos.values())


def test_los_vientos_van_atados_arriba_desde_el_principio_y_terminan_en_su_estaca(redondo):
    """Gabriel (21 dic): «A, atados arriba»."""
    from nudos import lugares as L
    e, _ = redondo
    palo = e.movimientos["asta-arriba"]
    for k, (z, g) in enumerate(L.VIENTOS_ASTA, 1):
        pos = e.cuerdas[f"viento-{k}"]["pos"]
        sale = np.array([0.0, 0.0, z]) + 3.0 * RE._hacia(g)
        for f in range(0, len(pos), 40):
            assert np.linalg.norm(pos[f][0] - RE._aplicar(palo[f], sale[None])[0]) < 6.0, (k, f)
            assert pos[f][:, 2].min() > P.SUELO - 1.0
        # Antes de pararse, su punta está suelta en el pasto; al final, en su estaca.
        pie = np.asarray(L.lugar("asta").objeto(f"estaca-{k}").datos["pie"], float)
        assert np.linalg.norm(pos[0][-1] - pie) > 60.0 and pos[0][-1][2] < 1.0
        assert np.linalg.norm(pos[-1] - pie, axis=1).min() < 6.0
        a = e.fases["parar el asta"][0]
        salto = max(np.linalg.norm(pos[f + 1] - pos[f], axis=1).max() for f in range(a, e.fases["izar"][0]))
        assert salto < 40.0, k                                              # el asta sube hasta 11 d por cuadro


def test_la_bandera_no_esta_hasta_que_sube_y_nunca_toca_el_suelo(redondo):
    """Gabriel (21 dic): «una bandera nunca puede tocar suelo»."""
    e, lugar = redondo
    M = e.movimientos["bandera"]
    i0, i1 = e.fases["izar"]
    b = lugar["bandera"]
    assert np.all(M[:i0, 2, 3] == RE.LEJOS) and e.cuerdas["driza"]["desde"] == i0
    assert np.all(np.diff(M[i0:i1 + 1, 2, 3]) >= -1e-9)                     # solo sube
    assert np.allclose(M[i1], np.eye(4))
    assert float(b["abajo"][2]) + M[i0:, 2, 3].min() - float(b["largo"]) > 10.0


def test_la_bandera_empieza_donde_la_mano_alcanza_la_driza():
    from nudos.escenas33 import roldana as ER
    d = _driza_falsa()
    d = {**d, "sube": np.linspace([-11.6, 0.0, 560.0], d["afuera"], 60),
         "cola": np.linspace([-11.6, 0.0, 440.0], [-11.6, 0.0, 480.0], 20),
         "ocho-abajo": np.linspace([-11.6, 0.0, 480.0], [-11.6, 0.0, 485.0], 5),
         "envuelve": np.linspace([-11.6, 0.0, 485.0], [-11.6, 0.0, 487.0], 3),
         "rabiza": np.linspace([-11.6, 0.0, 487.0], [-11.6, 0.0, 545.0], 40),
         "aguja": np.linspace([-11.6, 0.0, 545.0], [-11.6, 0.0, 560.0], 20),
         "cuelga": np.linspace(d["cornamusa"][-1], d["cornamusa"][-1] - [0.0, 0.0, 6.0], 10),
         "ocho": np.linspace(d["cornamusa"][-1] - [0.0, 0.0, 6.0], d["cornamusa"][-1] - [0.0, 0.0, 26.0], 20)}
    D = RE.Driza(d)
    s = D.baja({"abajo": [0.0, 0.0, 464.0], "largo": 125.0})
    assert 0.0 < s <= 464.0 - 125.0 - RE.LIBRE_SUELO
    for baja in (0.0, 0.5 * s, s):
        Q = D.libre(baja)
        assert P.largo(Q) == pytest.approx(D.largo, rel=0.005)              # es una sola cuerda
        assert Q[0] == pytest.approx(D.lado[0] - [0.0, 0.0, baja])
    assert D.libre(s)[-1][2] < RE.MANO + 5.0
    assert ER.LIBRE_X > 0


def test_las_tomas_siguen_al_amarre_y_terminan_en_la_aprobada(redondo):
    e, lugar = redondo
    izar = e.fases["izar"][0]
    for toma, c in e.datos["sigue"].items():
        t = lugar["tomas"][toma]
        assert len(c) == len(e.X)
        assert np.allclose(c[izar:], [*t["pos"], *t["target"]], atol=1e-6), toma
        assert c[0][2] > c[0][5] + 25.0, toma                               # acostado, se mira desde arriba
    # La cámara de cerca mira al amarre de abajo, donde está de verdad.
    J = RE._aplicar(np.asarray(e.movimientos["asta-abajo"][0]) @ lugar["amarres"][0], np.array([[0.0, 0.0, 4.0]]))[0]
    assert e.datos["sigue"]["amarre"][0][3:] == pytest.approx(J, abs=0.1)


def test_el_viento_mueve_el_asta_un_poco(redondo):
    e, _ = redondo
    assert 0.3 < e.medidas["punta_se_corre"] < 12.0
    assert 0.0 < e.medidas["bandera_gira"] < 45.0
    a = e.fases["viento"][0]
    M = e.movimientos["asta-arriba"]
    assert np.allclose(e.X[-1], e.X[a] @ M[-1][:3, :3].T + M[-1][:3, 3], atol=1e-6)     # el amarre va con el palo


def test_el_tensor_viejo_no_ata_los_vientos(monkeypatch, modelo_tensor_ajustable):
    """El del 14 dic lleva el chicote por encima en el cruce 8. Sin carpeta, van con el del remate pegado (`TENSOR`)."""
    from nudos import construir as CO
    from nudos.escenas33 import TENSOR
    from nudos.escenas33 import al_dia as AD
    tr = _tramos_de_las_poses(modelo_tensor_ajustable)
    monkeypatch.setattr(CO, "construir", lambda spec: modelo_tensor_ajustable)
    leidas = []
    monkeypatch.setattr(AD, "guardados", lambda carpeta: leidas.append(Path(carpeta).name) or tr)
    RE.tensor_al_dia(aviso=lambda *a: None)
    Xs = RE.tensor_al_dia("una-carpeta", aviso=lambda *a: None)
    assert leidas == [TENSOR, "una-carpeta"]
    assert Xs[-1][0, 0] > Xs[-1][-1, 0]                                     # del firme al chicote
    _voltear(tr[-2], modelo_tensor_ajustable, tr[-2].n, 0)
    with pytest.raises(AD.AtadoViejo):
        RE.tensor_al_dia("una-carpeta", aviso=lambda *a: None)


def test_el_final_del_ojal_sigue_con_el_viento_y_los_demas_se_quedan_quietos():
    """Gabriel (21 dic): que la lona se vea en todo el plano, con el viento."""
    from nudos.escenas33 import previa as PV
    from nudos.escenas33.pieza import Escena33
    X = [np.zeros((2, 3))] * 1201

    def final(escena):
        L = PV.LINEAS[escena]
        nombres = [f for de, *_ in L["fases"] for f in ([de] if isinstance(de, str) else de)]
        e = Escena33(X, {**{f: (0, 0) for f in nombres}, "viento": (0, 1200)}, [], {}, h=0.2)
        n = int(PV.QUIETO * PV.FPS_PREVIA)
        lin = PV.linea(e, escena)[-n * len(L["final"]):]
        assert [t for _, t in lin[::n]] == L["final"] and lin[-1][0] == 1200
        return [k for k, _ in lin]

    assert set(np.diff(final("ojal-del-toldo"))) == {2}
    assert set(final("asta-de-dos-palos")) == {1200}


def test_la_cuerda_suelta_sale_de_su_nudo_sin_esquina_aunque_cuelgue_hacia_atras():
    Q = np.column_stack([-np.linspace(0.0, 80.0, 200), np.zeros(200), 300.0 - np.linspace(0.0, 200.0, 200)])
    C = P.remuestrear(RE.desde_el_nudo(Q, Q[0], [1.0, 0.0, -0.5]), RE.H_VIENTO)
    assert C[0] == pytest.approx(Q[0]) and C[-1] == pytest.approx(Q[-1], abs=0.5)
    assert P.quiebre(C)[0] < 15.0


def test_un_viento_tenso_se_queda_cerca_de_su_comba_con_el_viento(redondo):
    """Con 8 N, su peso solo ya lo hundía casi 95 d (21 dic)."""
    e, _ = redondo
    for nombre, m in e.medidas["vientos"].items():
        assert 0.2 < m["viento"]["mueve"] < 10.0, nombre


def test_las_dos_puntas_de_la_margarita_tensa_quedan_en_la_linea_del_tendedero():
    """Con el giro de la copia recortada del lugar, un firme salía más abajo que la línea y el otro más arriba."""
    from nudos.escenas33.tendedero import en_linea
    x = np.linspace(-28.0, 28.0, 281)
    Xf = np.column_stack([x, 1.6 * np.tanh(x / 10.0), 0.5 + 2.0 * np.exp(-(x / 6.0) ** 2)])
    wl = RE._u(np.array([410.0, 287.0, 0.0]))
    R, centro = en_linea(Xf, np.array([0.5, 0.3, 1.5]), wl)
    Y = (Xf - centro) @ R.T
    for punta in (Y[0], Y[-1]):
        assert np.linalg.norm(punta - (punta @ wl) * wl) < 1e-6
    assert Y[0] @ wl < 0.0 < Y[-1] @ wl and abs(np.linalg.det(R) - 1.0) < 1e-9
    assert (R @ np.array([0.0, 0.0, 1.0])) @ np.cross([0.0, 0.0, 1.0], wl) > 0.99      # la cara de la ficha, adelante


def test_los_cotes_de_un_viento_van_sobre_su_linea_sin_codo():
    """En la copia, la línea salía horizontal del palo y doblaba 58° después de los cotes (la gestora, 21 dic)."""
    eje, w = np.array([0.0, 3.0, 250.0]), np.array([1.0, 0.0, 0.0])
    g = np.linspace(0.0, 2 * np.pi, 200)
    vuelta = np.column_stack([3.0 * np.cos(g), 3.0 + 3.0 * np.sin(g), np.full(200, 420.0)])
    cote = np.column_stack([np.linspace(8.0, 10.0, 200), 3.0 + np.cos(g), 420.0 + np.sin(g)])
    firme = np.column_stack([np.linspace(0.0, 17.0, 171), np.full(171, 3.0), np.full(171, 420.0)])
    q = np.array([250.0, 3.0, 20.0])
    Q = RE.inclinado(np.vstack([vuelta, cote, firme]), w, eje, q)
    assert np.allclose(Q[:200], np.vstack([vuelta]))                  # las vueltas del palo no cambian
    sale, linea = RE._u(Q[-1] - Q[-7]), RE._u(q - Q[-1])
    assert sale @ linea > 0.9999                                      # sale hacia su estaca
    f = Q[400:]
    assert abs(P.largo(f) - 17.0) < 0.05                              # el firme no se estira
    c = f[np.argmin(np.linalg.norm(f - Q[200:400].mean(0), axis=1))]
    assert np.abs(np.linalg.norm(Q[200:400] - f[:, None], axis=2).min(0) - 1.0).max() < 0.02 and np.linalg.norm(c - Q[200:400].mean(0)) < 0.1


def test_el_tensor_de_un_viento_se_inclina_hacia_su_linea():
    """Perpendicular a la estaca, la línea tensa doblaba 37° después del nudo."""
    from nudos import lugares as L
    e = L.lugar("asta").objeto("estaca-1").datos
    X, p = _tensor_falso(), np.array([15.0, 0.0, 385.0])
    M = L._en_la_estaca(X, e, p)[1]
    antes, Y = RE._aplicar(M, X), RE.tensores([X, X], M, e, p)[-1]
    sale = lambda C: float(RE._u(C[0] - C[4]) @ RE._u(p - C[0]))
    assert sale(antes) < np.cos(np.radians(25.0)) and sale(Y) > np.cos(np.radians(1.0))
    u, o = M[:3, 0], M[:3, 3]
    junto = (antes - o) @ u < float(e["r"]) + 0.5
    assert np.allclose(Y[junto], antes[junto])                        # la vuelta de la estaca no cambia


def test_el_chicote_de_un_viento_cuelga_de_los_cotes():
    """Inclinado con los cotes, quedaba tieso hacia afuera, como una antena."""
    firme = np.column_stack([np.linspace(0.0, 17.0, 171), np.zeros(171), np.linspace(400.0, 383.0, 171)])
    g = np.linspace(0.0, 2 * np.pi, 126)
    cote = np.column_stack([np.full(126, 8.0), np.cos(g), 392.0 + np.sin(g)])
    chicote = np.array([8.0, 1.0, 392.0]) + np.linspace(20.0, 0.0, 201)[:-1, None] * RE._u(np.array([1.0, 0.0, 0.5]))
    X = np.vstack([chicote, cote, firme])
    Q = RE.chicote_colgado(X, np.array([1.0, 0.0, 0.0]))
    assert abs(P.largo(Q) - P.largo(X)) < 0.3 and np.allclose(Q[-297:], X[-297:])
    assert RE._u(Q[0] - Q[20])[2] < -0.999 and Q[0][2] < X[0][2] - 20.0


def test_un_viento_dobla_en_sus_nudos_y_va_derecho_entre_ellos():
    p, q = np.array([3.0, 0.0, 400.0]), np.array([280.0, 0.0, 10.0])
    A, recto, B = RE.linea(p, [0.6, 0.0, 0.8], q, [1.0, 0.0, 0.0], 1.5)
    C = P.unir(A, recto, B)
    assert C[0] == pytest.approx(p) and C[-1] == pytest.approx(q)
    assert P.quiebre(P.remuestrear(C, RE.H_VIENTO))[0] < 15.0
    u = RE._u(recto[-1] - recto[0])
    d = recto - recto[0]
    assert np.linalg.norm(d - (d @ u)[:, None] * u, axis=1).max() < 1.6
    assert P.largo(A) + P.largo(B) < 15.0


def test_al_correr_el_tensor_la_onda_del_firme_va_con_las_vueltas(modelo_tensor_ajustable):
    """Quieta, el firme quedaba ondulado de la estaca al nudo, con la línea tensa, y las vueltas lo atravesaban."""
    from nudos.animar import poses_video
    X = np.asarray(poses_video(modelo_tensor_ajustable)[-1].X, float)
    X = X if X[0, 0] > X[-1, 0] else X[::-1]
    a, b = ET.partes(X)
    s = 5.0
    f = int(np.nonzero(np.hypot(X[:, 0], X[:, 1]) < ET.APOYO)[0][0])
    # Lo que las vueltas tienen de más cerca al firme no cambia al correrlas.
    C = X + s * np.r_[ET._onda(X, s, b, f), np.zeros(b - f), np.ones(len(X) - b)][:, None] * [1.0, 0.0, 0.0]

    def cerca(Q):
        return np.linalg.norm(Q[b:, None] - Q[None, :f], axis=2).min()

    assert cerca(C) == pytest.approx(cerca(X), abs=0.05)
    assert np.allclose(C[0], X[0]) and np.allclose(C[f - 1], X[f - 1])
    assert np.all(np.diff(C[:f, 0]) < 0.05)                 # el firme no se devuelve


@pytest.mark.parametrize("al_reves", [False, True])
def test_el_apretado_sobre_un_palo_se_lee_por_su_distancia_a_el(modelo_ballestrinque, al_reves):
    """Al apretar, la cuerda se corre a lo largo de sí misma y el mapa de la pose ya no dice qué va sobre el palo (la
    presilla de alondra del 21 dic). Un cruce al revés se sigue viendo."""
    from nudos.escenas33 import al_dia as AD
    from nudos.animar import poses_atado
    B = poses_atado(modelo_ballestrinque)[-1]
    X = np.array(B.X, float)
    k = 15                                                                  # 3 d más de firme y 3 d menos de chicote
    X = np.vstack([X[0] - np.arange(k, 0, -1)[:, None] * (X[1] - X[0]), X[:-k]])
    if al_reves:
        # Las dos cuerdas del primer cruce cambian su distancia al palo.
        from nudos.anfitrion import _buscar, sobre_superficie
        poste = sobre_superficie(modelo_ballestrinque.spec.anfitrion)
        i, j = B.tramo_ficha()
        x, th, r = poste.cilindricas(X[i:j + 1])
        sobre = (r < poste.rb + AD.EN_EL_PALO[0]) & (x > poste.desde) & (x < poste.hasta)
        c = _buscar(X[i:j + 1], B.h, sobre, poste)[0][0]
        s = np.arange(len(r)) * B.h
        ra, rb = np.interp(c.sa, s, r), np.interp(c.sb, s, r)
        r = r + (rb - ra) * np.exp(-((s - c.sa) / 0.5) ** 2) + (ra - rb) * np.exp(-((s - c.sb) / 0.5) ** 2)
        X[i:j + 1][sobre] = poste.punto(x[sobre], np.degrees(th[sobre]), r[sobre])
    leidos = AD._leidos_apretado(X, B, modelo_ballestrinque.spec)
    assert (leidos == list(B.esperada)) != al_reves
    assert len(leidos) == len(B.esperada)


def test_el_ocho_flojo_se_ata_apartado_del_palo_y_al_apretarlo_vuelve():
    """Donde está la copia del lugar, el ocho flojo entraba 0,9 d en el palo y se salía por arriba de la toma."""
    W = _ocho_falso([-4.0, 0.0, 134.0])
    alto = W + [0.0, 0.0, 6.0]                              # flojo, con su centro 6 d más arriba
    fases = {"paso 3": (0, 2), "apretar": (2, 6)}
    corre = ER.al_atar([alto] * 3 + [W] * 4, fases)
    assert np.allclose(corre[:3], [-ER.SEPARA, 0.0, -6.0], atol=0.05) and np.allclose(corre[-1], 0.0)
    assert np.all(np.diff([c[0] for c in corre]) >= 0)
    assert np.allclose(ER.al_atar([W] * 3, {"paso 3": (0, 2)}), 0.0)        # sin apretado, en su lugar


def test_la_camara_sube_con_el_ocho_de_una_toma_a_la_otra():
    """Con la curva sola de los planos, el ocho quedaba fuera del cuadro casi todo el camino."""
    tomas = {"ocho": {"pos": [-19.0, 20.0, 108.0], "target": [-3.0, -8.0, 104.0]},
             "roldana": {"pos": [-60.0, 55.0, 616.0], "target": [-9.0, 3.0, 604.0]}}
    z = np.r_[np.full(100, 104.0), 104.0 - 70.0 * P.suave(np.linspace(0, 1, 60)), np.linspace(34.0, 600.0, 400), np.full(50, 600.0)]
    O = np.column_stack([np.full(len(z), -5.0), np.zeros(len(z)), z])
    C = ER.siguiendo(O, 100, 560, tomas)
    a, b = ([*tomas[t]["pos"], *tomas[t]["target"]] for t in ("ocho", "roldana"))
    assert np.allclose(C[:101], a) and np.allclose(C[560:], b)
    lejos = np.linalg.norm(C[:, :3] - C[:, 3:], axis=1)
    alto = lejos * np.tan(np.radians(17.0))                       # la mitad de lo que ve la cámara (34°)
    assert np.all(np.abs(C[:, 5] - z) < alto)                     # el ocho, siempre en el cuadro
    assert np.abs(np.diff(C, axis=0)).max() < 4.0                 # y la cámara, sin saltos


def test_la_camara_que_sigue_al_ocho_tambien_va_en_el_vertical():
    """La que da la escena es la del horizontal: en el vertical salía 1,3 veces más cerca que su toma y sin subir lo que
    mira, y la cámara brincaba al llegar a la roldana."""
    from types import SimpleNamespace
    from nudos import lugares as L, planos as PL
    from nudos.escenas33.previa import camaras
    l = L.lugar("asta")
    area = (0.0, 0.22, 1.0, 0.62)
    base, tomas = PL.tomas(l, None, 16 / 9), PL.tomas(l, None, 9 / 16, area)
    a, b = np.array(base["ocho"]["target"]), np.array(base["roldana"]["target"])
    O = a + np.linspace(0.0, 1.0, 400)[:, None] * (b - a)
    C = ER.siguiendo(O, 0, 399, base)
    e = SimpleNamespace(datos={"sigue": {"roldana": C}})
    lin = [(k, "roldana") for k in range(400)]
    assert np.allclose(camaras(e, "driza-en-la-roldana", l, lin, base), C)
    V = camaras(e, "driza-en-la-roldana", l, lin, tomas)
    for k, t in ((0, "ocho"), (-1, "roldana")):
        assert np.allclose(V[k], [*tomas[t]["pos"], *tomas[t]["target"]], atol=0.05)
    pos, mira = V[:, :3], V[:, 3:]
    f = (mira - pos) / np.linalg.norm(mira - pos, axis=1)[:, None]
    lado = np.cross(f, [0.0, 0.0, 1.0])
    lado /= np.linalg.norm(lado, axis=1)[:, None]
    va = O - pos
    z = np.sum(va * f, axis=1) * np.tan(np.radians(PL.FOV / 2))
    x, y = np.sum(va * lado, axis=1) / (z * 9 / 16), np.sum(va * np.cross(lado, f), axis=1) / z
    assert np.abs(x).max() < 0.7 and np.abs(y).max() < 0.7        # el ocho, siempre en el cuadro


def test_la_subida_del_ocho_usa_la_toma_que_lo_sigue():
    from nudos import planos as PL
    from nudos.escenas33.previa import LINEAS
    correr = next(p for p in PL.PLANOS["driza-en-la-roldana"] if p.clave == "correr")
    assert [t for _, t in correr.camara] == ["roldana"]
    assert ("correr", 1.0, "roldana") in LINEAS["driza-en-la-roldana"]["fases"]
    final = [t for p in PL.PLANOS["driza-en-la-roldana"][-2:] for _, t in p.camara]
    assert final == LINEAS["driza-en-la-roldana"]["final"] == ["roldana", "asta-entera"]


def test_el_firme_del_tensor_corrido_va_derecho_de_la_linea_al_nudo():
    """Un brinco de 0,1 d del firme flojo se marcaba al acortarse, con la línea tensa (45° en 1,5 d)."""
    x = np.linspace(30.0, 0.0, 151)
    firme = np.column_stack([x, 0.05 * np.sin(x), 0.12 * np.exp(-((x - 22.0) / 0.5) ** 2)])
    nudo = np.column_stack([np.full(20, 12.0), np.linspace(-1.0, 1.0, 20), np.full(20, 1.0)])    # le cruza por encima
    C = np.vstack([firme, nudo])
    D = ET._enderezado(C, 151, 151, 1.0)
    lejos = x > 12.0 + ET.ENTRA_AL_NUDO + 1.5
    recta = D[0] + ((x[lejos] - x[0]) / (x[lejos][-1] - x[0]))[:, None] * (D[:151][lejos][-1] - D[0])
    assert np.abs(D[:151][lejos] - recta).max() < 1e-6
    assert np.allclose(D[151:], nudo) and np.allclose(D[:151][x < 11.0], firme[x < 11.0]) and np.allclose(D[0], C[0])
    assert ET._enderezado(C, 151, 151, 0.0) is C              # sin correr, como se ató


# --------------------------------------------------------------------------
# Los nudos en que terminan las cuerdas (Gabriel, 21 dic: «A, pero también el perímetro»)
# --------------------------------------------------------------------------
def _sin_roces(Y, salta: float = 3.0) -> float:
    """Lo más cerca que pasa la cuerda Y de sí misma, sin contar lo que queda a menos de `salta` d a lo largo."""
    Q = P.remuestrear(Y, 0.2)
    D = np.linalg.norm(Q[:, None] - Q[None], axis=2)
    i, j = np.indices(D.shape)
    return float(D[np.abs(i - j) > salta / 0.2].min())


def _cruces_en_su_ficha(Y, R, o, spec, zc: float) -> list:
    """Los cruces de la cuerda Y (el firme primero), leídos en la mesa de su ficha: R y o la llevaron de ella al lugar."""
    from nudos.anfitrion import _buscar, Poste
    from nudos.cruces import secuencia_obtenida
    poste = Poste(spec.anfitrion)
    X = P.remuestrear((np.asarray(Y, float) - o) @ R + [0.0, 0.0, zc], 0.2)
    sobre = poste.cilindricas(X)[2] < poste.rb + 1.2
    return list(secuencia_obtenida(X, 0.2, *_buscar(X, 0.2, sobre, poste)))


def _de_la_ficha(slug: str) -> list:
    """Los cruces del último paso de la ficha, numerados en el orden en que aparecen, como los leídos."""
    from nudos.dorados import renumerar
    from nudos.spec import cargar
    return list(renumerar([cargar(slug).pasos[-1].secuencia])[0][0])


@pytest.mark.parametrize("r, margen, meta", [(4.375, 0.0, (0.0, 200.0, 94.0)), (18.75, 5.0, (0.0, 250.0, 94.0))])
def test_la_media_llave_agrandada_tiene_los_cruces_de_la_ficha_y_abraza_su_poste(r, margen, meta):
    from nudos.escenas33 import puntas as Q
    Y = Q.media_llave((0.0, 0.0), r, 94.0, meta, margen)
    lejos = np.hypot(Y[:, 0], Y[:, 1])
    assert lejos.min() == pytest.approx(r + 0.5, abs=0.02)
    assert _sin_roces(Y) > 1.0 and P.quiebre(P.remuestrear(Y, 0.25))[0] < P.QUIEBRE
    # El firme termina en su línea, que va hacia `meta`, y el chicote cuelga.
    t = P.salida(Y, len(Y) - 1, +1)
    v = np.asarray(meta) - Y[-1]
    assert t @ v / np.linalg.norm(v) > 0.9995       # a menos de 2°
    assert Y[0, 2] < 94.0 - 10.0 and P.salida(Y, 0, -1)[2] < -0.99
    d = Q.hacia((0.0, 0.0), r, meta)
    Z = np.array([0.0, 0.0, 1.0])
    _, zc = Q.terminado(Q.LLAVE, r, margen)
    spec = Q.ficha_en(Q.LLAVE, r, margen)
    leidos = _cruces_en_su_ficha(Y[::-1], np.column_stack([Z, -d, np.cross(Z, -d)]), np.array([0.0, 0.0, 94.0]), spec, zc)
    assert leidos == _de_la_ficha(Q.LLAVE)


def test_la_media_llave_inclinada_llega_a_una_meta_mas_alta():
    from nudos.escenas33 import puntas as Q
    meta = np.array([3.0, 190.0, 140.0])
    Y = Q.media_llave((0.0, 0.0), 4.375, 94.0, meta)
    v = (meta - Y[-1]) / np.linalg.norm(meta - Y[-1])
    assert P.salida(Y, len(Y) - 1, +1) @ v > 0.9995 and _sin_roces(Y) > 1.0
    assert np.hypot(Y[:, 0], Y[:, 1]).min() > 4.375 + 0.48


def test_el_tendedero_se_ata_en_la_corteza_de_los_dos_arboles_con_una_sola_linea():
    from nudos import utileria as U
    from nudos.escenas33 import puntas as Q
    l = L.lugar("arboles")
    b, c = (l.objeto(n).datos for n in ("arbol-b", "arbol-c"))
    B1, C1 = Q.tendido(b, c, L.LARGO_ALTO)
    for o, de, a in ((b, B1, C1), (c, C1, B1)):
        Y = Q.en_el_arbol(o, L.LARGO_ALTO, a)
        assert np.linalg.norm(Y[-1] - de) < 0.01
        assert P.salida(Y, len(Y) - 1, +1) @ (a - de) / np.linalg.norm(a - de) > 0.9995       # a menos de 2°
        T = U.Tronco(o)
        d = [np.hypot(*(p[:2] - T.eje(p[2]))) - T.radio(np.arctan2(*(p[:2] - T.eje(p[2]))[::-1]), p[2]) for p in Y[::3]]
        assert min(d) > 0.45 and _sin_roces(Y) > 1.0


def test_el_nudo_de_la_anilla_tiene_los_cruces_de_su_ficha_y_sus_puntas_cuelgan():
    from nudos.escenas33 import puntas as Q
    d = L.lugar("tienda").objeto("anilla-alero-1").datos
    c, w, n = (np.asarray(d[k], float) for k in ("centro", "tira", "normal"))
    Y = Q.en_la_anilla(d)
    assert _sin_roces(Y) > 1.0 and P.quiebre(P.remuestrear(Y, 0.2))[0] < P.QUIEBRE
    assert P.salida(Y, len(Y) - 1, +1) @ w > 0.9995       # a menos de 2°
    assert (Y[0] - c) @ n < -3.0 and Y[:, 2].min() > 0.5
    X, zc = Q.terminado(Q.LIBERACION, Q.RADIO_ANILLA, Q.MARGEN_ANILLA)
    R = np.column_stack([np.cross(-w, n), -w, n])
    F = c + (d["R"] + Q.RADIO_ANILLA - d["r"]) * w - float(X[X[:, 1] > 0.0][:, 0].mean()) * R[:, 0]
    spec = Q.ficha_en(Q.LIBERACION, Q.RADIO_ANILLA, Q.MARGEN_ANILLA)
    assert _cruces_en_su_ficha(Y[::-1], R, F, spec, zc) == _de_la_ficha(Q.LIBERACION)
    # Control: con la cuerda del otro lado de la mesa, los cruces se voltean y se nota.
    assert _cruces_en_su_ficha((Y[::-1] - F) @ R * [1, 1, -1] @ R.T + F, R, F, spec, zc) != _de_la_ficha(Q.LIBERACION)


def test_una_copia_con_otros_cruces_no_sale(monkeypatch):
    """La ficha con los cotes demasiado cerca del poste dobla de más: `terminado` lo dice en vez de darla."""
    from nudos.escenas33 import puntas as Q
    with pytest.raises(ValueError, match="radio 18.75"):
        Q.terminado(Q.LLAVE, 18.75, 3.0)


def test_la_cuerda_tensa_del_perimetro_empieza_con_la_mano_en_la_punta():
    """Sin largo no hay comba que corregir: daba nan y la escena no se armaba (23 dic)."""
    p, t = np.array([10.0, 0.0, 90.0]), np.array([1.0, 0.0, 0.0])
    assert np.allclose(E._tensa(p, t, p, t, 0.0), p)
    C = E._tensa(p, t, p + [0.02, 0.0, 0.0], t, 0.01)
    assert np.all(np.isfinite(C)) and np.allclose(C[-1], p + [0.02, 0.0, 0.0], atol=0.01)


def test_lo_que_la_mano_jala_cuelga_de_ella_hasta_la_tierra():
    lado = np.array([0.0, 1.0, 0.0])
    for largo in (30.0, 90.0, 140.0):
        C = EO.en_la_mano([0.0, -407.0, 98.0], [0.0, -0.97, -0.26], largo, lado)
        assert P.largo(C) == pytest.approx(largo, abs=0.01) and np.allclose(C[0], [0.0, -407.0, 98.0])
        assert C[:, 2].min() >= EO.ENCIMA - 1e-6 and P.quiebre(P.remuestrear(C, 0.2)[:int(largo / 0.2) - 1])[0] < 8.0
    assert C[-1][1] > C[0][1] + 20.0                                            # lo que sobra, acostado hacia el toldo


def _llave_en_la_ficha(n: int = 40) -> tuple[list, dict]:
    """Una media llave de mentira en el poste de la ficha (radio 2,5, a lo largo de x): el firme, dos vueltas y el chicote, que
    baja (−x) mientras se ata. Al apretar, el firme avanza 2 d."""
    g = np.linspace(-np.pi / 2, 3.5 * np.pi, 400)
    vueltas = np.column_stack([np.linspace(0.0, -2.2, 400), 3.0 * np.cos(g), 3.5 + 3.0 * np.sin(g)])
    firme = np.column_stack([np.zeros(180), np.linspace(-36.0, -0.2, 180), np.full(180, 0.5)])
    Xs = []
    for k in range(n + 20):
        chicote = np.column_stack([np.linspace(-2.4, -2.4 - 0.4 * min(k, n), 120), np.linspace(3.0, -9.0, 120), np.full(120, 0.5)])
        X = np.vstack([firme, vueltas, chicote])
        if k >= n:
            X = P.remuestrear(np.vstack([[0.0, -40.0, 0.5], X]), 0.2)[int(10 * (1 - (k - n) / 19) + 10):]
            X = X[np.all(np.isfinite(X), axis=1)][:640]
        else:
            X = P.remuestrear(X, 0.2)[:640]
        Xs.append(X)
    return Xs, {"paso 3": (0, 5), "paso 4": (5, 20), "paso 5": (20, n), "apretar": (n, n + 19)}


def test_el_nudo_del_poste_del_toldo_lo_abraza_con_el_firme_quieto_en_la_mano():
    """Gabriel, 23 dic: la mano jala desde el poste, y con la cuerda tensa se ata. El poste del toldo es más grueso que el de la
    ficha."""
    Xs, fases = _llave_en_la_ficha()
    Xs = [x[np.all(np.isfinite(x), axis=1)] for x in Xs]
    n = min(len(x) for x in Xs)
    eje, r, meta = np.array([0.0, -430.0]), 4.375, np.array([0.0, -248.0, 139.0])
    ata, cierra = EO.nudo_del_poste([x[:n] for x in Xs], fases, 2.5, eje, r, 94.0, meta)
    assert len(ata) == len(Xs) - 5 and cierra == fases["apretar"][0] - 5
    for Y in ata:
        assert np.allclose(Y[0], ata[0][0], atol=1e-6)
        assert np.hypot(Y[:, 0], Y[:, 1] + 430.0).min() > r + 0.3
    assert np.linalg.norm(ata[0][0][:2] - eje) == pytest.approx(r + EO.FIRME_POSTE, abs=0.6)
    t = -P.salida(ata[0], 0, -1)                                                # va de la mano al poste, en la línea del ojal
    assert t @ ((ata[0][0] - meta) / np.linalg.norm(ata[0][0] - meta)) > 0.99
    X = np.column_stack([np.zeros(300), 3.0 * np.cos(np.linspace(0, 6, 300)), 3.5 + 3.0 * np.sin(np.linspace(0, 6, 300))])
    assert np.allclose(np.hypot(*(EO.en_otro_poste(X, 2.5, 4.375)[:, 1:] - [0.0, 3.5]).T), 4.875)


def test_la_cuerda_del_toldo_termina_en_el_nudo_del_poste():
    eje, ancla = np.array([0.0, -430.0]), np.array([-4.0, -407.0, 98.0])
    motor = P.curva([3.0, -236.0, 140.0], [0.0, -1.0, -0.2], [0.0, -425.0, 94.0], [0.0, -1.0, -0.2], n=200)
    C = EO.hasta_el_nudo(motor, eje, ancla)
    assert np.allclose(C[0], motor[0]) and np.allclose(C[-1], ancla)
    assert P.quiebre(C)[0] < 3.0 and np.abs(P.largo(C) - np.linalg.norm(C[-1] - C[0])) < 2.0


def test_en_la_estaca_1_quedan_dos_nudos_con_su_chicote(escena):
    pie = np.asarray(_pies()[0], float)
    a, b = escena.cuerdas["principio"]["pos"], escena.cuerdas["nudo-1"]["pos"]
    assert np.array_equal(a[0], a[-1]) and escena.cuerdas["principio"]["desde"] == 0       # atado desde antes
    for Q, otra in ((a[-1], _pies()[1]), (b[-1], _pies()[-1])):
        v = np.asarray(otra, float)[:2] - pie[:2]
        assert np.all(np.isfinite(Q)) and P.salida(Q, 0, -1)[:2] @ v > 0                    # el firme, hacia su cuerda
        assert P.salida(Q, len(Q) - 1, +1)[2] < -0.3                                        # y el chicote cuelga
    assert a[-1][:60, 2].mean() > b[-1][:60, 2].mean() + E.JUNTOS                            # el del final, debajo
    # El chicote del final sale de la mano mientras se ata.
    assert np.isnan(b[0][:, 0]).sum() >= int(E.CHICOTE / 0.5) > 0


@pytest.mark.parametrize("asp, area", [(16 / 9, None), (9 / 16, None), (9 / 16, (0.0, 0.22, 1.0, 0.62))])
def test_en_la_toma_final_la_estaca_1_y_sus_dos_chicotes_se_ven_enteros(escena, asp, area):
    """Gabriel, 21 dic: «B, más abajo». Con margen: un 8 % del cuadro en cada borde."""
    c = PL.tomas(L.lugar("tienda"), None, asp, area)["perimetro-lejos"]
    pos, mira = np.asarray(c["pos"], float), np.asarray(c["target"], float)
    f = (mira - pos) / np.linalg.norm(mira - pos)
    x = np.cross(f, [0.0, 0.0, 1.0])
    x /= np.linalg.norm(x)
    pie = np.asarray(_pies()[0], float)
    for n in ("principio", "nudo-1"):
        Q = np.asarray(escena.cuerdas[n]["pos"][-1], float)
        Q = Q[np.isfinite(Q).all(axis=1)]
        Q = Q[np.hypot(*(Q[:, :2] - pie[:2]).T) < 14.0] - pos
        alto = 2 * (Q @ f) * np.tan(np.radians(c["fov"]) / 2)
        assert np.abs(Q @ x / alto / asp).max() < 0.42 and np.abs(Q @ np.cross(x, f) / alto).max() < 0.42


@pytest.mark.parametrize("asp, area", [(16 / 9, None), (9 / 16, (0.0, 0.22, 1.0, 0.62))])
def test_en_la_toma_final_hay_suelo_bajo_la_estaca_1_y_la_tienda_se_ve_entera(asp, area):
    l = L.lugar("tienda")
    c = PL.tomas(l, None, asp, area)["perimetro-lejos"]
    pos, mira = np.asarray(c["pos"], float), np.asarray(c["target"], float)
    f = (mira - pos) / np.linalg.norm(mira - pos)
    x = np.cross(f, [0.0, 0.0, 1.0])
    x /= np.linalg.norm(x)

    def en_cuadro(Q):
        Q = np.asarray(Q, float) - pos
        alto = 2 * (Q @ f) * np.tan(np.radians(c["fov"]) / 2)
        return 0.5 + Q @ x / alto / asp, 0.5 - Q @ np.cross(x, f) / alto
    assert en_cuadro(l.objeto("perimetro-1").datos["pie"])[1] <= 0.97                   # un 3 % de suelo debajo
    tienda = [en_cuadro((a, *b)) for a in (-137.5, 137.5) for b in ((-112.5, 0.0), (112.5, 0.0), (0.0, 180.0))]
    assert np.min(tienda) > 0.02 and np.max(tienda) < 0.98


def _hasta_el_fondo(clave, pos) -> float:
    """Cuánto le falta a una cámara, en d, para llegar a la pared del tazón a su altura (negativo si quedó detrás)."""
    from nudos import escenas as E
    x, y, z = (float(v) for v in pos)
    R = E.R1 - E.R0
    pared = E.R0 + R * np.sqrt(1.0 - (1.0 - min(z / R, 1.0)) ** 2)
    return float(pared + E.atras(clave, x, y) - np.hypot(x, y))


@pytest.mark.parametrize("asp, area", [(16 / 9, None), (9 / 16, (0.05, 0.22, 0.95, 0.62))])
def test_ninguna_camara_queda_detras_del_fondo_del_lugar(asp, area):
    """Si no, se ve la foto por afuera (el vertical del final del perímetro, 22 dic). La previa sencilla no dibuja el fondo."""
    cerca = [f"{clave}/{n}" for clave in sorted(set(PL.LUGAR.values()))
             for n, c in PL.tomas(L.lugar(clave), None, asp, area).items() if _hasta_el_fondo(clave, c["pos"]) < 30.0]
    assert not cerca


@pytest.mark.parametrize("asp, area", [(16 / 9, None), (9 / 16, (0.05, 0.22, 0.95, 0.62))])
def test_ninguna_camara_que_se_aleja_termina_detras_del_fondo(asp, area):
    """25 dic: el reel del puño de mono empezaba su última toma a 39 d de la pared y, alejándose 6 s, terminaba 38 d detrás: 2,7 s
    borrosos. Con 7 s de alejarse, a ninguna le faltan menos de 15 d (la cámara además se mece un poco)."""
    videos = {e: [PL.PLANOS[e]] if asp > 1 else PL.REEL[e] for e in PL.LUGAR if e in (PL.PLANOS if asp > 1 else PL.REEL)}
    assert len(videos) > 25
    cerca = {}
    for escena, versiones in videos.items():
        T = PL.tomas(L.lugar(PL.LUGAR[escena]), None, asp, area)
        for p in (p for planos in versiones for p in planos if p.aleja):
            c = T[p.camara[-1][1]]
            mira = np.asarray(c["target"], float)
            falta = _hasta_el_fondo(PL.LUGAR[escena], mira + np.exp(7.0 * p.aleja) * (np.asarray(c["pos"], float) - mira))
            if falta < 15.0:
                cerca[f"{escena}/{p.clave}"] = round(falta)
    assert not cerca


def test_en_el_vertical_el_asta_cabe_entera_mientras_se_para_y_con_la_bandera():
    """`asta-se-para` se mira desde otro lado, con las tres estacas; `asta-entera`, más cerca (Gabriel, 22 dic: «Apruebo»)."""
    l = L.lugar("asta")
    tomas = PL.tomas(l, None, 9 / 16, (0.05, 0.22, 0.95, 0.62))

    def cuadro(toma, P):
        c = tomas[toma]
        pos, f = np.asarray(c["pos"], float), np.subtract(c["target"], c["pos"])
        f = f / np.linalg.norm(f)
        x = np.cross(f, [0.0, 0.0, 1.0])
        x /= np.linalg.norm(x)
        Q = np.asarray(P, float) - pos
        alto = 2 * (Q @ f) * np.tan(np.radians(c["fov"]) / 2)
        return np.column_stack([0.5 + Q @ x / alto / (9 / 16), 0.5 - Q @ np.cross(x, f) / alto])
    pie, punta = np.asarray(l.objeto("asta-abajo").datos["a"], float), np.asarray(l.objeto("asta-arriba").datos["b"], float)
    acostada = np.array([340.0, -583.0, 3.0])          # la punta, medida en la escena
    g = np.radians(np.arange(0.0, 91.0, 10.0))[:, None]
    sube = pie + np.cos(g) * (acostada - pie) + np.sin(g) * (punta - pie)
    estacas = [l.objeto(f"estaca-{i}").datos[q] for i in (1, 2, 3) for q in ("pie", "b")]
    b = l.objeto("bandera").datos
    bandera = [b["arriba"], b["abajo"], np.asarray(b["arriba"], float) - [b["largo"], 0.0, 0.0]]
    for toma, P in (("asta-se-para", np.vstack([pie, sube, estacas])), ("asta-entera", np.vstack([pie, punta, bandera]))):
        q = cuadro(toma, P)
        assert q.min() > 0.02 and q.max() < 0.98, (toma, q.min(axis=0), q.max(axis=0))


def test_en_el_vertical_la_margarita_cabe_entera_desde_que_se_dobla():
    """El doblez del paso 2 viene de la izquierda (+x) y la cámara entra con él; después, la margarita entera, con sus
    gazas. Las dos puntas del nudo en unos cuadros de la escena, medidas el 22 dic."""
    l = L.lugar("arboles")
    formatos = {16 / 9: PL.tomas(l, None, 16 / 9), 9 / 16: PL.tomas(l, None, 9 / 16, (0.05, 0.22, 0.95, 0.62))}
    atar = {100: ((228.3, 156.0, 193.8), (233.2, 158.9, 194.8)), 200: ((223.0, 152.9, 190.5), (229.8, 156.9, 191.4)),
            300: ((215.8, 148.7, 190.0), (224.6, 153.9, 194.0)), 480: ((202.8, 141.2, 189.2), (218.8, 150.5, 190.7)),
            708: ((196.2, 137.3, 192.0), (215.0, 148.3, 193.6)), 1846: ((196.9, 137.8, 188.8), (214.8, 148.2, 193.7))}
    # Al apretar, los senos se jalan hacia afuera y el nudo se alarga: medidas en la escena del 23 dic.
    apretar = {0: atar[1846], 61: ((195.5, 136.9, 190.5), (216.4, 149.1, 194.9)),
               94: ((194.9, 136.6, 191.8), (216.8, 149.3, 195.9)), 123: ((194.8, 136.5, 192.2), (217.0, 149.4, 196.2))}

    def a_lo_ancho(toma, puntos, s, asp=9 / 16):
        t = formatos[asp][toma]
        c = PL.entrando([*t["pos"], *t["target"]], PL.TOMAS["arboles"][toma], s, asp)
        f = (c[3:] - c[:3]) / np.linalg.norm(c[3:] - c[:3])
        x = np.cross(f, [0.0, 0.0, 1.0])
        x /= np.linalg.norm(x)
        Q = np.asarray(puntos, float) - c[:3]
        return 0.5 + Q @ x / (2 * (Q @ f) * np.tan(np.radians(PL.FOV) / 2)) / asp
    for k, puntos in atar.items():
        en = a_lo_ancho("margarita", puntos, k / P.FPS / 4.0)          # los pasos van a 4 veces
        assert en.min() > 0.08 and en.max() < 0.92, (k, en)
        en = a_lo_ancho("margarita", puntos, PL.TRAS_TITULO + k / P.FPS / 4.0, 16 / 9)      # espera a que salga el título
        assert en.min() > 0.08 and en.max() < 0.92, ("horizontal", k, en)
    for k, puntos in apretar.items():
        for asp in formatos:                                          # en el horizontal, el seno de la izquierda se salía
            en = a_lo_ancho("margarita-punta", puntos, k / P.FPS, asp)
            assert en.min() > 0.03 and en.max() < 0.97, (asp, k, en)
    # Sin entrar con él, el doblez empieza fuera del cuadro.
    for asp in formatos:
        assert a_lo_ancho("margarita", atar[100], 9.0, asp).max() < 0.0


def test_la_camara_del_balde_se_acerca_cuando_los_lazos_ya_caben():
    """El lazo del paso 2 se salía por arriba, y los de los pasos siguientes, por los lados. Los puntos más afuera del
    ballestrinque doble en unos cuadros del atado, puesto en el poste 1 de la repisa, medidos el 22 dic. En el vertical
    se piden los lazos de cada vuelta; la cola que espera se sale, para que el nudo se vea grande."""
    l = L.lugar("cocina")
    toma = PL.TOMAS["cocina"]["poste-balde"]
    lazo = {848: ((-93.9, 244.9, 123.8), (-91.0, 247.4, 126.9)), 898: ((-84.0, 240.5, 126.4), (-93.0, 235.1, 99.3)),
            958: ((-83.7, 239.4, 121.8), (-93.0, 235.1, 99.3)), 2052: ((-76.0, 234.2, 75.2), (-72.2, 238.1, 82.5)),
            2948: ((-74.3, 233.8, 83.7), (-75.3, 237.0, 83.7)), 3365: ((-81.0, 235.5, 99.2), (-107.7, 229.6, 108.7)),
            3425: ((-80.9, 235.4, 99.3), (-105.5, 232.7, 106.2)), 3475: ((-80.9, 235.4, 99.4), (-104.0, 236.5, 104.5))}
    cola = {2552: ((-82.7, 232.3, 100.7), (-61.7, 229.5, 83.5), (-58.7, 229.5, 86.6)),
            2748: ((-68.7, 229.7, 84.1), (-63.5, 231.8, 89.4)), 3318: ((-109.3, 229.6, 111.1), (-106.2, 229.6, 114.0)),
            3655: ((-93.0, 235.0, 103.8), (-67.2, 229.5, 101.3)), 3721: ((-68.0, 235.0, 101.3), (-68.0, 235.2, 101.3)),
            4149: ((-81.1, 235.8, 99.1), (-90.7, 239.4, 87.0), (-95.6, 229.5, 101.5))}
    larga = {618: ((-115.5, 234.7, 88.6), (-98.4, 234.0, 113.2)), 958: ((-51.5, 230.6, 67.4),),
             1752: ((-68.2, 229.6, 70.3), (-60.3, 231.2, 79.5))}

    # Medidos con la pieza sin girar: ahora va girada alrededor del poste.
    from nudos.escenas33 import balde as EB
    g, eje = np.radians(EB.GIRA), np.array([-87.5, 235.0, 0.0])
    G = np.array([[np.cos(g), -np.sin(g), 0.0], [np.sin(g), np.cos(g), 0.0], [0.0, 0.0, 1.0]])

    def en_cuadro(P, c, asp):
        f = (c[3:] - c[:3]) / np.linalg.norm(c[3:] - c[:3])
        x = np.cross(f, [0.0, 0.0, 1.0])
        x /= np.linalg.norm(x)
        Q = (np.asarray(P, float) - eje) @ G.T + eje - c[:3]
        alto = 2 * (Q @ f) * np.tan(np.radians(PL.FOV) / 2)
        return np.column_stack([0.5 + Q @ x / alto / asp, 0.5 - Q @ np.cross(x, f) / alto])
    for asp, area, casos in ((16 / 9, None, (lazo, cola, larga)), (9 / 16, (0.05, 0.22, 0.95, 0.62), (lazo,))):
        t = PL.tomas(l, None, asp, area)["poste-balde"]
        quieta = np.array([*t["pos"], *t["target"]], float)

        def camara(s):
            return PL.entrando(quieta, toma, s, asp)
        for k, puntos in (x for caso in casos for x in caso.items()):
            en = en_cuadro(puntos, camara(k / P.FPS / 4.0), asp)            # los pasos van a 4 veces
            assert en.min() > 0.01 and en.max() < 0.99, (asp, k, en)
        assert en_cuadro(lazo[848], quieta, asp).min() < 0.0           # sin alejarse, el lazo se sale por arriba
        nudo = en_cuadro((np.array([[-93.2, 235.0, 100.0], [-81.8, 235.0, 100.0]]) - eje) @ G + eje, camara(0.0), asp)
        assert asp > 1 or np.ptp(nudo[:, 0]) > 0.23                    # de lejos, el nudo todavía se lee
        # Se acerca una sola vez, sin brincos ni volver atrás, y termina en la toma aprobada, al terminar el paso 5.
        lejos = np.array([np.linalg.norm(camara(s)[:3] - quieta[3:]) for s in np.arange(0.0, 3661 / 240, 1 / 30)])
        assert np.all(np.diff(lejos) <= 1e-9) and -np.diff(lejos).min() < 0.03 * lejos[-1]
        assert np.allclose(camara(3661 / 240), quieta)


def _balde_quieto(fin, eje, r, aparta, alto, aviso=None):
    """En vez del motor, el balde que se llena sin que el nudo ceda."""
    from nudos.escenas33 import balde as EB
    x, nf = EB.tendido(fin, eje, aparta, alto)
    return {"X": [x] * 70, "peso": np.linspace(EB.VACIO, EB.LLENO, 70), "firme": nf, "fallas": []}


def _helice(n=600):
    """Dos vueltas a un poste de radio 5 en el origen, a 100 d de la tierra; la cuerda baja por encima de ellas (dos
    cruces)."""
    a = np.linspace(0.0, 4 * np.pi, n)
    vueltas = np.column_stack([5.5 * np.cos(a), 5.5 * np.sin(a), 98.0 + 4.0 * a / (4 * np.pi)])
    z = np.linspace(90.0, 106.0, 90)
    baja = np.column_stack([np.full(90, 6.5 * np.cos(1.0)), np.full(90, 6.5 * np.sin(1.0)), z])
    return np.vstack([baja, vueltas])


def test_perder_un_cruce_o_no_detenerse_con_el_balde_lleno_es_una_falla():
    from nudos.escenas33 import balde as EB
    x = _helice()
    assert EB.cruces(x, [0.0, 0.0], 5.0) == "1O 2O 1U 2U"
    fuera = x.copy()
    fuera[:90, 1] += 30.0                               # la cuerda ya no pasa por encima de las vueltas

    def baja(cuanto):
        return [x - [0.0, 0.0, q] for q in cuanto]
    lento = np.r_[np.linspace(0.0, 2.0, 60), np.full(80, 2.0)]
    assert EB.no_aguanta(baja(lento), 0, [0.0, 0.0], 5.0) == []
    assert "pierde sus cruces" in EB.no_aguanta([x] * 40 + [fuera] * 40, 0, [0.0, 0.0], 5.0)[0]
    sigue = EB.no_aguanta(baja(np.linspace(0.0, 2.5, 140)), 0, [0.0, 0.0], 5.0)
    assert len(sigue) == 1 and "no se detiene" in sigue[0]
    assert "baja 5.0 d" in EB.no_aguanta(baja(np.r_[np.linspace(0.0, 5.0, 60), np.full(80, 5.0)]), 0, [0.0, 0.0], 5.0)[0]


def test_el_balde_lleva_la_tension_del_apretado_y_su_umbral_del_roce(monkeypatch):
    """Son valores de esta escena: el motor sigue con los suyos."""
    from nudos.escenas33 import balde as EB
    from nudos.fisica import atar as FA
    from nudos.fisica.contacto import EPS_ROCE
    vistos = []

    def subpaso(armar, m0, m1, malla, x, y, v, dt, out, i, ultimo, **k):
        S = armar(m1)
        vistos.append((S.eps_roce, S.varillas[0].l.copy(), S.masa[0], S.manos[0]))
        return x, v
    monkeypatch.setattr(FA, "_subpaso", subpaso)
    monkeypatch.setattr(FA, "comprobar", lambda *a, **k: [])
    fin = _helice(800)[80:]
    m = EB.llenar(fin, [0.0, 0.0], 5.0, 20.0, 40.0, llena=0.2, sostiene=0.1)
    eps, l, masa, (nodos, metas, hacia, k, e0) = vistos[-1]
    a, b, parte = EB.TENSO
    largo = np.linalg.norm(np.diff(m["X"][0], axis=0), axis=1)[m["firme"]:]
    assert np.allclose(l[m["firme"]:][a:b], parte * largo[a:b]) and np.allclose(l[m["firme"]:][:a], largo[:a])
    assert eps == EB.EPS_ROCE < EPS_ROCE == 1e-3
    assert k * e0 == pytest.approx(EB.LLENO) and list(nodos) == [0] and hacia[2] == -1.0      # tira con lo que pesa
    assert masa * 9.81 / 0.008 == pytest.approx(EB.LLENO, rel=0.01)
    assert m["peso"][0] == pytest.approx(EB.VACIO) and m["peso"][-1] == pytest.approx(EB.LLENO)
    assert len(m["X"]) == len(m["peso"]) == 12 + 6 + 1


@pytest.mark.skipif(not os.environ.get("NUDOS_MOTOR_LARGO"), reason="ata y carga con el motor: unos 10 minutos")
def test_el_ballestrinque_doble_aguanta_el_balde_lleno_con_el_motor():
    """Con la pieza guardada del lugar: conserva los cinco cruces, baja poco y se detiene. Se corre a pedido, con la
    pieza en `D:/nudos/cuadros` (en `NUDOS_MOTOR_LARGO`, su carpeta)."""
    from nudos.escenas33 import balde as EB
    from nudos.escenas33.al_dia import guardados
    l = L.lugar("cocina")
    poste, balde = l.objeto("poste-repisa-1").datos, l.objeto("balde").datos
    eje = poste["en"][:2]
    fin = P.en_el_mundo(EB.matriz(eje, 6.0), guardados(os.environ["NUDOS_MOTOR_LARGO"])[-1].X[-1])
    m = EB.llenar(fin, eje, poste["r"], *EB.linea(fin[0], eje, poste["r"], balde))
    assert len(EB.cruces(m["X"][0][m["firme"]:], eje, poste["r"]).split()) == 10
    assert EB.no_aguanta(m["X"], m["firme"], eje, poste["r"]) == [] and m["fallas"] == []


def test_el_firme_del_balde_llega_al_asa_y_el_balde_cuelga_arrimado_al_poste():
    """El firme sale del nudo, primero suelto hasta la tierra y al final atado al asa, sin meterse en el poste ni en el
    alambre. En vez del atado, una vuelta al poste con el firme donde lo deja la pieza de su lugar."""
    from nudos.escenas33 import balde as EB
    l = L.lugar("cocina")
    poste, balde, asa = (l.objeto(n).datos for n in ("poste-repisa-1", "balde", "balde-asa"))
    eje = np.asarray(poste["en"], float)[:2]
    g = np.linspace(0.0, 2 * np.pi, 160)
    a0 = np.arctan2(4.4, 3.2)

    def ficha(x):                                       # el firme, por el poste, y una vuelta
        firme = np.column_stack([np.linspace(x, 1.0, 60), np.full(60, 3.2), np.full(60, 6.0 + 4.4)])
        r = np.hypot(3.2, 4.4)
        return np.vstack([firme, np.column_stack([1.0 - 0.3 * g[1:], r * np.cos(a0 + g[1:]), 6.0 + r * np.sin(a0 + g[1:])])])
    Xs = [ficha(13.0)] * 5 + [ficha(x) for x in np.linspace(13.0, 21.8, 10)]
    e = EB.armar(Xs, {"paso 1": (0, 4), "apretar": (4, 14)}, [], poste, 6.0, balde, asa, llena=_balde_quieto)
    pos = e.cuerdas["firme"]["pos"]
    assert e.fases["llenar"][0] == e.fases["colgado"][1] + 1 and e.fases["llenar"][1] == len(e.X) - 1
    assert e.datos["agua"][e.fases["colgado"][1]] == 0.0 and e.datos["agua"][-1] == pytest.approx(1.0)
    k = e.fases["colgado"][0]
    assert k == 15 and len(pos) == len(e.X) == len(e.movimientos["balde"]) == len(e.movimientos["balde-asa"])
    for j in (0, 9, 14, k, len(pos) - 1):
        f = pos[j][np.isfinite(pos[j][:, 0])]
        assert np.linalg.norm(f[0] - e.X[j][0]) < 0.06 and P.quiebre(f)[0] < P.QUIEBRE
        assert np.hypot(*(f[:, :2] - eje).T).min() > poste["r"] + 0.4, j
        assert f[:, 2].min() > 0.4                      # no entra en la tierra
        assert (f[-1, 2] < 1.0) == (j < k)              # suelto llega a la tierra; colgado, no
    # Hasta el corte, el balde está en su lugar; después cuelga derecho, arrimado al poste y sin tocar la tierra.
    for m in e.movimientos.values():
        assert np.allclose(m[k - 1], np.eye(4)) and np.allclose(m[k][:3, :3] @ m[k][:3, :3].T, np.eye(3))
    en = P.en_el_mundo(e.movimientos["balde"][k], [balde["en"]])[0]
    ancho = max(q[0] for q in balde["perfil"])
    assert 0.0 < np.hypot(*(en[:2] - eje)) - poste["r"] - ancho < 0.5 and en[2] == pytest.approx(EB.FONDO, abs=0.1)
    assert np.allclose(e.movimientos["balde"][k][:3, 2], [0.0, 0.0, 1.0])
    # El asa sigue en las orejas, y la cuerda la toca sin meterse.
    alambre = P.en_el_mundo(e.movimientos["balde-asa"][k], asa["puntos"])
    orejas = P.en_el_mundo(e.movimientos["balde"][k], np.asarray(balde["en"], float) + np.outer(
        [1.0, -1.0], np.linalg.norm(np.subtract(*np.asarray(asa["puntos"], float)[[0, -1]])) / 2 * np.asarray(balde["oreja"]))
        + [0.0, 0.0, balde["z_oreja"]])
    assert np.allclose(alambre[[0, -1]], orejas, atol=0.01)
    fino = P.remuestrear(alambre, 0.05)
    f = pos[k][np.isfinite(pos[k][:, 0])]
    cerca = np.linalg.norm(f[:, None] - fino[None], axis=2).min()
    assert 0.70 < cerca < 0.80                          # se tocan con 0,75
    # El nudo y el balde entero caben en la toma en que se llena, en los dos formatos.
    c = np.linspace(0.0, 2 * np.pi, 24)[:, None]
    aros = np.vstack([np.hstack([q * np.cos(c), q * np.sin(c), np.full_like(c, z)]) for q, z in balde["perfil"][:6]])
    todo = np.vstack([P.en_el_mundo(e.movimientos["balde"][k], aros + np.asarray(balde["en"], float)), e.X[k], f])
    for asp, area in ((16 / 9, None), (9 / 16, (0.05, 0.22, 0.95, 0.62))):
        t = PL.tomas(l, None, asp, area)["balde-colgado"]
        v = np.subtract(t["target"], t["pos"])
        v /= np.linalg.norm(v)
        x = np.cross(v, [0.0, 0.0, 1.0])
        x /= np.linalg.norm(x)
        Q = todo - t["pos"]
        alto = 2 * (Q @ v) * np.tan(np.radians(PL.FOV) / 2)
        u = np.column_stack([0.5 + Q @ x / alto / asp, 0.5 - Q @ np.cross(x, v) / alto])
        assert u.min() > 0.05 and u.max() < 0.95, (asp, u.min(axis=0), u.max(axis=0))


def _radio(Q) -> float:
    """El radio más cerrado con que dobla Q, medido en 1 d de cuerda."""
    Q = P.remuestrear(np.asarray(Q, float), 0.5)
    t = np.diff(Q, axis=0) / np.linalg.norm(np.diff(Q, axis=0), axis=1)[:, None]
    return 1.0 / max(np.arccos(np.clip((t[2:] * t[:-2]).sum(axis=1), -1.0, 1.0)).max(), 1e-9)


@pytest.mark.parametrize("sale", ([1.0, 0.0, 0.0], [0.8, 0.3, 0.5], [0.3, 0.2, -0.9]))
def test_la_punta_del_asa_cae_en_curva(sale):
    """Gabriel (24 dic): «Sí, en curva». Seguía derecha y doblaba 90° de una vez, y se veía falsa."""
    from nudos.escenas33 import balde as EB
    t = np.asarray(sale) / np.linalg.norm(sale)
    Q = EB.caida([1.0, 2.0, 60.0], t)
    d = np.diff(Q, axis=0) / np.linalg.norm(np.diff(Q, axis=0), axis=1)[:, None]
    assert np.allclose(Q[0], [1.0, 2.0, 60.0]) and P.largo(Q) == pytest.approx(EB.CUELGA, abs=0.3)
    assert d[0] @ t > 0.99 and d[-1][2] < -0.99            # sale como el nudo la deja y termina a plomo
    assert np.all(np.diff(d[:, 2]) <= 1e-9) and _radio(Q) > 3.0


def test_en_el_asa_la_punta_sale_del_nudo_y_no_toca_el_resto():
    from nudos.escenas33 import balde as EB
    Y = EB._llave()
    j = EB._sale(Y)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Y, axis=0), axis=1))]
    antes = Y[s < s[j] - 4.0]
    assert 0 < j < len(Y) - 1 and np.linalg.norm(antes - Y[j], axis=1).min() < 1.7          # justo donde deja el nudo
    assert all(np.linalg.norm(antes - q, axis=1).min() >= 1.6 for q in Y[j + 1:])


def test_la_liberacion_cabe_entera_en_los_dos_formatos_mientras_se_ata_y_se_aprieta():
    """El seno se salía por abajo y, en el vertical, medio nudo por la derecha. Lo más a la izquierda, a la derecha, arriba y
    abajo que llega el nudo en la escena, medido el 22 dic; al soltarlo, la punta, que en el vertical se salía por la derecha;
    en la ráfaga, la anilla y la estaca del viento."""
    l = L.lugar("tienda")
    estaca = l.objeto("estaca-1").datos
    ata = ((123.6, -125.9, 24.2), (158.5, -161.1, 20.6), (158.6, -129.8, 27.6))
    suelta = ((205.2, -139.9, 5.2), (195.9, -138.5, 0.6))     # la punta, cuando la mano la suelta y ya en el suelo
    casos = {"anilla": tuple((asp, ata + suelta) for asp in (16 / 9, 9 / 16)),
             "anilla-cerca": tuple((asp, ((125.4, -138.1, 23.8), (148.0, -140.0, 23.8), (137.8, -129.4, 28.0),
                                          (125.9, -139.7, 23.6))) for asp in (16 / 9, 9 / 16)),
             "anilla-tensa": tuple((asp, (l.objeto("anilla-alero-1").datos["centro"], estaca["pie"], estaca["b"]))
                                   for asp in (16 / 9, 9 / 16))}
    for toma, formatos in casos.items():
        for asp, puntos in formatos:
            c = PL.tomas(l, None, asp, None if asp > 1 else (0.05, 0.22, 0.95, 0.62))[toma]
            f = np.subtract(c["target"], c["pos"])
            f = f / np.linalg.norm(f)
            x = np.cross(f, [0.0, 0.0, 1.0])
            x /= np.linalg.norm(x)
            Q = np.asarray(puntos, float) - c["pos"]
            alto = 2 * (Q @ f) * np.tan(np.radians(PL.FOV) / 2)
            en = np.column_stack([0.5 + Q @ x / alto / asp, 0.5 - Q @ np.cross(x, f) / alto])
            assert en.min() > 0.02 and en.max() < 0.98, (toma, asp, en)


# Lo que más cerca del borde queda del nudo en cada toma del vertical (a la izquierda y a la derecha; en el saco, también la
# punta del chicote), medido en la escena, y la cámara del horizontal en las que siguen al amarre acostado.
VERTICALES = {
    "tienda/tensor": ([(135.5, -249.6, 7.9), (139.7, -270.0, 3.5)], None),
    "tienda/viento-tela": ([(135.7, -240.1, 9.3), (139.4, -251.1, 6.8)], None),
    "tienda/tienda-costado": ([(135.7, -240.1, 9.3), (139.4, -251.1, 6.8)], None),
    "tienda/perimetro": ([(-0.7, -422.1, 51.1), (1.9, -424.3, 49.2)], None),
    "tienda/perimetro-tenso": ([(-0.8, -422.2, 51.2), (1.9, -424.3, 49.2)], None),
    # El nudo del ojal y el del poste, donde se amarra la cuerda (Gabriel, 23 dic). En las dos de lejos, el ojal en lo que más se corre
    # con el viento, medido en la escena.
    "comedor/esquina-poste": ([(-1.7, -247.8, 142.3), (-2.5, -221.1, 143.6), (-2.0, -415.0, 90.0)], None),
    "comedor/esquina-alta": ([(-15.4, -249.7, 179.4), (-2.7, -246.8, 144.0), (-2.0, -415.0, 90.0)], None),
    "comedor/poste-lejos": ([(-15.9, -249.2, 178.4), (-15.1, -238.0, 149.1), (-2.0, -434.4, 93.7)], None),
    "cocina/saco": ([(-136.6, 163.1, 44.3), (-149.3, 168.0, 26.9), (-148.0, 169.6, 25.6)], None),
    "asta/amarre-cerca": ([(147.3, -268.8, 3.4), (156.9, -285.3, 3.3)],
                          (135.61, -286.59, 36.59, 158.0, -273.66, 3.49)),
    "fogon/amarre-cerca": ([(-70.5, 343.4, 2.9), (-67.7, 324.5, 3.3)], (-98.63, 339.55, 26.19, -59.53, 335.46, -1.34)),
}


@pytest.mark.parametrize("cual", VERTICALES)
def test_en_el_vertical_el_nudo_cabe_y_la_camara_no_gira(cual):
    """La cámara del vertical se corre (`angosto`) o se aleja (`alto`), y el horizontal no cambia (Gabriel, 22 dic). Solo
    giran (`lado`) la del perímetro al tensar, para que quepa la estaca a donde va la cuerda, y dos del toldo, para que quepa
    el poste (23 dic)."""
    from nudos.escenas33.previa import como_la_toma
    lugar, toma = cual.split("/")
    puntos, base = VERTICALES[cual]
    l = L.lugar(lugar)
    asp = 9 / 16
    h, v = PL.tomas(l, None, 16 / 9)[toma], PL.tomas(l, None, asp, (0.05, 0.22, 0.95, 0.62))[toma]
    assert np.allclose(h["target"], PL.TOMAS[lugar][toma]["mira"])
    ejes = [np.subtract(c["target"], c["pos"]) / np.linalg.norm(np.subtract(c["target"], c["pos"])) for c in (h, v)]
    lado = PL.TOMAS[lugar][toma].get("lado")
    assert (lado is not None) == (cual in ("tienda/perimetro-tenso", "comedor/esquina-poste", "comedor/esquina-alta"))
    assert np.allclose(ejes[1], ejes[0] if lado is None else np.negative(lado) / np.linalg.norm(lado), atol=1e-6)
    c = np.r_[v["pos"], v["target"]] if base is None else como_la_toma(base, h, v)
    f = (c[3:] - c[:3]) / np.linalg.norm(c[3:] - c[:3])
    x = np.cross(f, [0.0, 0.0, 1.0])
    x /= np.linalg.norm(x)
    Q = np.asarray(puntos, float) - c[:3]
    alto = 2 * (Q @ f) * np.tan(np.radians(v["fov"]) / 2)
    en = np.column_stack([0.5 + Q @ x / alto / asp, 0.5 - Q @ np.cross(x, f) / alto])
    assert en.min() > 0.01 and en.max() < 0.99 and en[:, 0].min() > 0.04 and en[:, 0].max() < 0.96


def test_la_camara_que_sigue_al_tensor_lo_deja_en_el_medio():
    """La cuerda va y vuelve pegada a sí misma (el nudo) y corre 15 d por la línea: la mira va con ella, sin tirones."""
    s = np.arange(0.0, 6.0, 0.2)[:, None]
    ida = np.hstack([10 + s, 0 * s, 0 * s + 8])
    vuelta = ida[::-1] + [0.0, 1.0, 0.0]
    suelta = np.hstack([10 - 4 * s[1:], 1 + 0 * s[1:], 8 + s[1:]])
    nudo = np.vstack([ida, vuelta, suelta])
    n = 90
    X = [nudo] * 30 + [nudo + [15.0 * P.suave(k / n), 0.0, 0.0] for k in range(n + 1)] + [nudo + [15.0, 0.0, 0.0]] * 60
    toma = {"pos": [0.0, -30.0, 20.0], "target": [0.0, 0.0, 8.0]}
    C = ET.siguiendo(X, 20, toma, [-60.0, 0.0, 0.0])
    assert C.shape == (len(X), 6) and np.allclose(C[:20], C[20])
    K = ET.centro_del_nudo(nudo, [-60.0, 0.0, 0.0])
    # La cámara sale un poco antes que el nudo: va suavizada.
    assert np.allclose(C[0, 3:], K, atol=0.3) and np.allclose(C[-1, 3:], K + [15.0, 0.0, 0.0], atol=0.05)
    assert np.allclose(C[:, :3] - C[:, 3:], [0.0, -30.0, 12.0])        # mira igual que la toma
    assert np.linalg.norm(np.diff(C[20:], 2, axis=0), axis=1).max() < 0.02     # antes del 20 es otra toma


# La liberación rápida, en la anilla de la tienda.
from nudos.escenas33 import anilla as EAN   # noqa: E402

ANILLA = {"centro": [0.0, 0.0, 27.0], "normal": [0.0, -0.14, 0.9901515], "tira": [0.0, -0.9901515, -0.14], "R": 1.625,
          "r": 0.25}


def _liberacion() -> tuple[np.ndarray, float]:
    """La liberación de su ficha en un poste de radio 0,5, del chicote al firme, y la altura del eje del poste."""
    from nudos.escenas33 import puntas as PU
    X, zc = PU.terminado(PU.LIBERACION, PU.RADIO_ANILLA, PU.MARGEN_ANILLA)
    return np.asarray(X)[::-1], zc


def test_el_nudo_de_liberacion_pasa_por_dentro_de_su_anilla_sin_tocarla():
    X, zc = _liberacion()
    M, F = EAN.en_la_anilla(ANILLA, X, 0.5, zc)
    W = P.en_el_mundo(M, X)
    assert EAN.en_el_alambre([W], ANILLA) == []
    c, n, w = (np.asarray(ANILLA[k]) for k in ("centro", "normal", "tira"))
    z = (W - c) @ n
    q = (W - c) - z[:, None] * n
    pasa = np.nonzero(z[:-1] * z[1:] < 0)[0]
    assert (np.linalg.norm(q[pasa], axis=1) < ANILLA["R"]).sum() % 2 == 1                       # y va por dentro del aro
    assert (P.salida(W, len(W) - 1, +1) @ w) > 0.95                                             # el firme, hacia la estaca


def test_mientras_se_ata_cuelga_la_cola_y_no_el_firme():
    s = np.arange(0.0, 60.0, 0.2)[:, None]
    W = np.hstack([40.0 - s, 0 * s, 0 * s + 27.0])         # la cola, de x = 40 al nudo, en el origen, y el firme
    C = EAN.colgado(W, np.array([0.0, 0.0, 27.0]))
    lejos = W[:, 0] > EAN.CAE_DESDE + 1.0
    assert np.allclose(C[~lejos & (W[:, 0] < EAN.CAE_DESDE - 1.0)], W[~lejos & (W[:, 0] < EAN.CAE_DESDE - 1.0)])
    assert C[0, 2] < W[0, 2] - 8.0
    # Cada tramo conserva su largo.
    a, b = (np.linalg.norm(np.diff(Q, axis=0), axis=1) for Q in (W, C))
    assert np.allclose(a, b, atol=0.02)


def test_la_escena_de_la_liberacion_va_seguida_y_termina_en_el_tensor_de_la_estaca():
    X, zc = _liberacion()
    i = int(np.argmax(X[::-1][:, 1] > -20.0))
    X = X[:len(X) - i]
    Xs, fases = [X] * 60, {"paso 1": (0, 10), "paso 2": (10, 30), "apretar": (30, 59)}
    Y = np.array([[0.0, -110.0, 11.0], [0.0, -110.6, 10.9], [0.0, -111.2, 10.8], [0.0, -111.8, 10.7], [0.0, -118.0, 9.8]])
    pide = []
    tiron = {"termina": "deshecho", "cruces": (9, 0)}

    def motor(W, s, chicote, maximo):
        pide.append(chicote)
        baja = 0.0 if chicote is None else 1.0
        return [W - [0.0, 0.0, 0.1 * k * baja] for k in range(5)], [], {"termina": "tiempo"} if chicote is None else tiron

    def caida(W, s):
        return [W - [0.0, 0.0, 0.1 * k] for k in range(5)], [], {"baja": 0.4}

    e = EAN.armar(Xs, dict(fases), [], ANILLA, Y, 0.5, zc, 0.2, motor=motor, caida=caida)
    assert not any("no se suelta" in f for f in e.fallas)
    # Apretado de más, el nudo se traba (22 dic): con 30 N seguía con 8 cruces a los 6 s.
    for tiron in ({"termina": "tiempo", "cruces": (9, 8)}, {"termina": "detenida", "cruces": (9, 9)}):
        malas = [f for f in EAN.armar(Xs, dict(fases), [], ANILLA, Y, 0.5, zc, 0.2, motor=motor, caida=caida).fallas if "no se suelta" in f]
        assert len(malas) == 1 and malas[0].startswith("tirón: ") and f"de 9 a {tiron['cruces'][1]}" in malas[0]
    pide = pide[:2]
    assert e.fases["apretar"][0] == 30 and e.fases["apretar"][1] == e.fases["viento"][0]
    assert e.fases["viento"][1] == e.fases["soltar"][0] and e.fases["soltar"][1] == len(e.X) - 1
    L = e.cuerdas["linea"]["pos"]
    assert len(L) == len(e.X) and len({len(x) for x in e.X}) == 1
    for k in range(len(e.X)):
        q = L[k][np.isfinite(L[k][:, 0])]
        assert np.allclose(q[0], e.X[k][-1], atol=1e-6) and np.linalg.norm(q[-1] - Y[-1]) < 0.2
    # Solo el tirón lleva mano: hacia el lado del chicote y hacia abajo.
    assert [m is None for m in pide] == [True, False] and pide[1][2] < 0
    assert (pide[1] @ (e.X[60][0] - np.asarray(e.datos["centro"]))) > 0
    # La ráfaga mueve la línea, y termina donde empezó.
    a, b = e.fases["viento"]
    mueve = [np.nanmax(np.linalg.norm(L[k] - L[a], axis=1)) for k in range(a, b + 1)]
    assert max(mueve) > 0.3 and mueve[-1] < 1e-6


def test_la_cuerda_suelta_cae_hasta_la_tierra():
    """Con el aire de `usar`, la punta quedaba flotando a 5 d de la tierra (22 dic)."""
    lejos = EAN.Aro((0.0, 40.0, 30.0), (0.0, 0.0, 1.0), ANILLA["R"], ANILLA["r"])
    y = np.arange(0.0, 30.01, 0.2)                     # los nodos de las escenas: con menos, el motor no la mueve
    W = np.column_stack([y, np.zeros_like(y), np.full_like(y, 10.0)])
    X, fallas, med = EAN.suelta(W, lejos, 1.0)
    assert fallas == [] and len(X) == 61 and med["baja"] > 9.0
    assert X[-1][:, 2].min() > 0.4 and np.allclose(X[-1][-EAN.QUIETOS:], W[-EAN.QUIETOS:], atol=1e-6)


def test_una_cuerda_que_atraviesa_el_alambre_de_la_anilla_es_una_falla():
    s = np.linspace(-5.0, 5.0, 50)[:, None]
    n, w = np.asarray(ANILLA["normal"]), np.asarray(ANILLA["tira"])
    libre = np.asarray(ANILLA["centro"]) + s * n                       # por el medio del hueco
    choca = libre + ANILLA["R"] * w
    assert EAN.en_el_alambre([libre, libre], ANILLA) == []
    f = EAN.en_el_alambre([libre, choca, choca, libre], ANILLA)
    assert len(f) == 1 and "2 cuadros, del 1 al 2" in f[0]


def test_el_aro_del_motor_deja_la_cuerda_tocando_el_alambre_por_dentro():
    s = EAN.Aro((0.0, 0.0, 27.0), (0.0, 0.0, 1.0), ANILLA["R"] + EAN.POR_FUERA, ANILLA["r"])
    V = s.mallas_motor(0.56)[0].V
    r = np.hypot(V[:, 0], V[:, 1])
    # La barrera deja el eje a 1 d de la malla: por dentro queda a 0,75 del eje del alambre, donde se tocan.
    assert ANILLA["R"] - (r.min() - 1.0) == pytest.approx(ANILLA["r"] + 0.5, abs=0.06)


def test_la_previa_lleva_la_lente_del_video_solo_si_se_la_piden(monkeypatch, tmp_path):
    """Los pilotos salen como siempre: su lote no la nombra, y Blender usa la fija de antes."""
    import json

    from nudos import blender, prueba_falla as PF
    lotes = []

    class Blender:
        stdout = ()

        def __init__(self, orden, **_):
            lotes.append(json.loads(Path(orden[orden.index("--lote") + 1]).read_text(encoding="utf-8")))

        def wait(self):
            return 0
    monkeypatch.setattr(blender, "ejecutable", lambda: "blender")
    monkeypatch.setattr(PF.subprocess, "Popen", Blender)
    monkeypatch.setattr(PF.subprocess, "run", lambda *a, **k: None)
    cuerdas = [(np.zeros((1, 2, 3)), np.zeros(1, int), np.eye(4)[None])]
    PF.previa_escena(cuerdas, [], np.zeros((1, 6)), tmp_path, "x")
    PF.previa_escena(cuerdas, [], np.zeros((1, 6)), tmp_path, "x", fov=PL.FOV)
    sin, con = ({k: v for k, v in q.items() if k not in ("datos", "salida")} for q in lotes)
    assert "fov" not in sin and con == {**sin, "fov": PL.FOV}


# --------------------------------------------------------------------------
# El puño de mono, por encima de la rama alta.
from nudos.escenas33 import rama as ERa   # noqa: E402

RAMA = ERa.Rama((0.0, 0.0, 454.0), (-0.9945, 0.0, 0.1045), 4.8)


def _puno_falso(h: float = 0.2) -> np.ndarray:
    """Una bola de cuerda en la mesa, con su firme hacia abajo y a la derecha de la ficha."""
    t = np.linspace(0.0, 1.0, 4000)
    a = 2 * np.pi * 9 * t
    z = 0.95 * (1 - 2 * t)
    bola = 5.75 * np.column_stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z])
    p, t = bola[0], (bola[8] - bola[0]) / np.linalg.norm(bola[8] - bola[0])
    firme = P.curva([p[0] + 60.0, p[1] - 60.0, p[2]], [-0.7071, 0.7071, 0.0], p, t)
    return P.remuestrear(P.unir(firme, bola), h) + [0.0, 0.0, 6.7]


def _tiro_falso(s, cuelga, bola, aviso=None):
    """El puño que sube, pasa a 30 d de la rama y baja del otro lado, con la cuerda detrás, por donde pasó."""
    f = np.linspace(0.0, np.pi, 60)[:, None]
    alto, r = s.centro[2], s.radio + 25.0
    vuelta = np.column_stack([np.zeros(60), r * np.cos(f[:, 0]), alto + r * np.sin(f[:, 0])])
    camino = P.unir(P.curva([0, ERa.PISA, 0.5], [0, 0, 1.0], vuelta[0], [0, 0, 1.0], n=300), vuelta,
                    np.linspace(vuelta[-1], [0.0, -r, cuelga - 6.0], 200))
    L_ = P.largo(camino)
    X = [P.remuestrear(P.prefijo(camino, a)[::-1], 1.0) for a in np.linspace(260.0, L_, 40)]
    return ERa.Tiro(X, [], {"termina": "quieto"})


@pytest.fixture(scope="module")
def puno():
    h = 0.2
    X = _puno_falso(h)
    fases = {**{f"paso {k}": (k - 1, k) for k in range(1, 6)}, "paso 6": (5, 9)}
    visible = [h * (len(X) - 1) * f for f in np.linspace(0.6, 1.0, 10)]
    s = ERa.Rama((-655.0, -6.0, 454.0), RAMA.eje, RAMA.radio)
    toma = PL.tomas(L.lugar("arboles"), None, 16 / 9)["puno"]
    return ERa.armar([X] * 10, visible, fases, [], s, [-655.0, -11.3, 160.0], toma, h, tira=_tiro_falso,
                     aviso=lambda *a: None)


def test_la_cuerda_antes_de_lanzar_mide_lo_que_llega_hasta_donde_cuelga_el_puno():
    total = ERa.largo_total(RAMA, 160.0)
    W, i0, i1 = ERa.en_la_mano(total)
    assert abs(P.largo(W) - total) < 1.0
    assert W[:, 2].min() > P.SUELO - 0.01 and np.allclose(W[-1], [0.0, ERa.PISA, P.SUELO], atol=0.6)
    assert W[0].tolist() == [ERa.DESDE_X, ERa.DESDE_Y, ERa.DESDE_Z]
    assert P.quiebre(W)[0] < P.QUIEBRE
    # Las adujas quedan debajo de lo que ven «lanzar» y «rama» a esa distancia (92 d), y del puño para afuera.
    assert W[i0:i1, 2].max() < 91.0 and W[i0:i1, 2].min() > 20.0 and P.largo(W[i0:i1]) > 300.0
    # No se toca a sí misma: dos nodos lejos a lo largo de la cuerda están a más de un grosor.
    D = np.linalg.norm(W[:, None] - W[None], axis=-1)
    i, j = np.indices(D.shape)
    assert D[np.abs(i - j) > 6].min() > 1.2


def test_un_mal_tiro_es_una_falla():
    f = np.linspace(0.0, np.pi, 80)
    bien = np.column_stack([0 * f, 40 * np.cos(f), 454 + 40 * np.sin(f)])
    baja = np.array([[0.0, -12.0, 160.0]])
    assert ERa.mal_tirado(np.vstack([bien, baja]), RAMA, 160.0) == []
    assert "no pasa al otro lado" in ERa.mal_tirado(bien[:30], RAMA, 160.0)[0]
    por_debajo = np.column_stack([0 * f, 40 * np.cos(f), 454 - 40 * np.sin(f)])
    assert any("por debajo" in q for q in ERa.mal_tirado(np.vstack([por_debajo, baja]), RAMA, 160.0))
    raspa = np.column_stack([0 * f, 9 * np.cos(f), 454 + 9 * np.sin(f)])
    assert any("se mete" in q for q in ERa.mal_tirado(np.vstack([raspa, baja]), RAMA, 160.0))
    assert any("no queda colgado" in q for q in ERa.mal_tirado(bien, RAMA, 160.0))
    assert any("corrido" in q for q in ERa.mal_tirado(np.vstack([bien, baja + [50.0, 0, 0]]), RAMA, 160.0))


def test_el_puno_que_atraviesa_su_cuerda_es_una_falla():
    x = np.column_stack([np.zeros(200), np.zeros(200), 1.25 * np.arange(200)])
    assert ERa.se_mete([x], 5, 1.25) == []
    y = x.copy()
    y[100:, 2] -= y[100, 2] - y[5, 2]
    assert "se mete en su cuerda" in ERa.se_mete([x, y], 5, 1.25)[0]


def test_el_puno_se_ata_de_cara_a_su_toma_con_el_firme_colgando(puno):
    a = puno.fases["apretar"][1]
    X = puno.X[a]
    foco = np.array([-655.0, -11.3, 160.0])
    bola = X[np.linalg.norm(X - foco, axis=1) < 7.0]
    assert np.linalg.norm((bola.min(0) + bola.max(0)) / 2 - foco) < 1.0
    assert abs(X[0, 2] - X[25, 2]) > 4.7                     # cada nodo, 0,2 d: baja derecho
    assert X[0, 2] < 120.0
    assert "paso 6" not in puno.fases and puno.visible[0] < puno.visible[-1]


def test_en_el_tiro_el_puno_va_entero_y_termina_donde_cuelga(puno):
    (a, pasa), (cuelga, b) = puno.fases["lanzar"], puno.fases["cuelga"]
    assert a == puno.fases["apretar"][1] + 1 and pasa == cuelga and b == len(puno.X) - 1
    n = len(puno.X[0])
    _, i0 = ERa.centro_del_puno(_puno_falso())
    dentro = np.arange(i0 + 20, n, 37)
    def forma(X):
        return np.linalg.norm(X[dentro][:, None] - X[dentro][None], axis=-1)
    F = forma(puno.X[a - 1])
    for k in (a, (a + b) // 2, b):
        assert np.abs(forma(puno.X[k]) - F).max() < 0.05
        assert abs(P.largo(puno.X[k]) - P.largo(puno.X[a - 1])) < 4.0    # lo que el firme se arrima al puño
        nombres = [q for q, _, _ in puno.piezas(k)]
        larga = puno.piezas(k)[0][1]
        assert nombres[0] == "cuerda" and np.linalg.norm(np.diff(larga, axis=0), axis=1).max() < 1.6
    Q = puno.X[b][i0 + 20:]
    c = (Q.min(0) + Q.max(0)) / 2
    assert abs(c[2] - 160.0) < 1.0 and c[1] < -6.0
    # Con su firme hacia arriba.
    assert puno.X[b][i0 - 20, 2] > c[2] + 6.0


def test_el_tiro_no_tiene_quiebres(puno):
    assert not [f for f in puno.fallas if "quiebre" in f], puno.fallas


def test_la_cuerda_del_tiro_no_se_roza_con_sus_propios_tramos():
    """Con tramos más cortos que donde empieza el contacto, la cuerda queda tiesa en el aire (22 dic)."""
    from nudos.fisica.contacto import DHAT, DMIN
    assert ERa.H > DMIN + DHAT + 0.05
    assert ERa.RAYLEIGH == 0.0                               # el otro freno que no la deja girar


def test_una_cuerda_que_hace_un_gancho_en_el_aire_es_una_falla():
    t = np.linspace(0.0, 1.0, 200)
    baja = np.column_stack([0 * t, 120 * t, 460 - 440 * t])
    assert ERa.con_gancho([baja], RAMA) == []
    con = baja.copy()
    con[:, 2] += 60 * np.exp(-((t - 0.5) / 0.03) ** 2)
    assert "gancho" in ERa.con_gancho([baja, con], RAMA)[0]


def test_la_rama_del_tiro_se_afina_como_la_del_lugar():
    l = L.lugar("arboles")
    s = ERa.la_del_lugar(l)
    d = l.objeto("rama").datos
    for q in (100.0, 140.0, 190.0):
        C, r, u = L.en_la_rama(d, q)
        assert abs(float(s.radio_en(q - L.PUNO_EN)) - r) < 1e-6
        assert abs(float(s.distancia(C + [0.0, r, 0.0]))) < 1e-6
    V = s.mallas_motor(0.1)[0].V
    assert np.abs(s.distancia(V) + 0.1).max() < 1e-6


def test_el_firme_del_puno_cuelga_a_plomo_sin_mover_las_vueltas():
    foco = np.array([0.0, 0.0, 160.0])
    X = _puno_falso()
    c, i0 = ERa.centro_del_puno(X)
    W = (X - c)[:, [0, 2, 1]] + foco                         # lo de arriba de la ficha, arriba
    Q = ERa.colgado(W, foco)
    assert np.abs(Q[i0:] - W[i0:]).max() < 1e-9
    assert np.abs(np.linalg.norm(np.diff(Q, axis=0), axis=1) - np.linalg.norm(np.diff(W, axis=0), axis=1)).max() < 1e-9
    bajo = np.flatnonzero(Q[:, 2] < 160.0 - ERa.CAE_DESDE - 2 * ERa.CAE_ANCHO)
    assert len(bajo) and np.linalg.norm(Q[bajo, :2] - Q[bajo[-1], :2], axis=1).max() < 0.5


def test_una_cuerda_que_se_arruga_en_ondas_y_vuelve_es_una_falla():
    h, t = 0.2, np.linspace(0.0, 2 * np.pi, 1000)
    aro = np.column_stack([32 * np.cos(t), 32 * np.sin(t), 0 * t])
    def cuadro(ondas, achica=1.0):
        return aro * (achica * (1 + ondas * np.sin(40 * t) / 32))[:, None]
    visible = [None] * 200
    assert ERa.con_ondas([cuadro(0.0, 1 - 0.002 * k) for k in range(200)], visible, h) == []            # se aprieta
    assert ERa.con_ondas([cuadro(0.3 * k / 200) for k in range(200)], visible, h) == []                 # se dobla y se queda
    con = [cuadro(0.5 * np.exp(-((k - 100) / 20.0) ** 2)) for k in range(200)]
    assert "se ondula" in ERa.con_ondas(con, visible, h)[0]


def test_el_puno_colgado_muestra_el_lado_en_que_se_cruzan_las_vueltas():
    h, Xf = 0.2, _puno_falso()
    c, i0 = ERa.centro_del_puno(Xf)
    z = np.linspace(160.0, 400.0, 241)
    cuelga = np.column_stack([0 * z, 0 * z, z])                 # del puño hacia arriba
    mira = np.array([0.6, -0.8, 0.0])
    X, _ = ERa.con_el_nudo([cuelga], Xf, h, mira, ERa.cara())
    a, b = Xf[i0:] - Xf[i0:].mean(0), X[-1][i0:] - X[-1][i0:].mean(0)
    U, _, V = np.linalg.svd(a.T @ b)
    R = V.T @ np.diag([1, 1, np.sign(np.linalg.det(V.T @ U.T))]) @ U.T
    d = R @ ERa.cara()
    assert abs(d[0] * mira[1] - d[1] * mira[0]) < 0.05 and d @ mira > 0


# --------------------------------------------------------------------------
# Las escenas apagadas: ninguna entra al video sin su dibujo
# --------------------------------------------------------------------------
class _Lugar(Exception):
    """El dibujo del video pidió este lugar."""


def _lugar_que_dibuja(slug: str, monkeypatch, tmp_path) -> str | None:
    """El lugar que el dibujo de «En la práctica» del video (`armado._dibujar_practica`) pide para un nudo, o None si no
    sabe cuál es: con un cuadro de mentira, hasta que lo pide, sin Blender. Las carpetas, en `tmp_path`: el dibujo borra
    la suya al empezar."""
    from types import SimpleNamespace

    from nudos import armado, utileria as U, video
    from nudos.spec import cargar

    def pide(clave, *_, **__):
        raise _Lugar(clave)
    monkeypatch.setattr(video, "carpeta_cuadros", lambda s: tmp_path / s)
    monkeypatch.setattr(U, "lugar", pide)
    monkeypatch.setattr(L, "lugar", pide)
    mo = SimpleNamespace(formato="horizontal", planos=[SimpleNamespace(tipo="practica", desde=0, hasta=1)],
                         cuadros=[SimpleNamespace(practica=0, camara={"pos": [9.0, 0, 5], "target": [0.0, 0, 0], "fov": 34.0})],
                         practica={})
    try:
        armado._dibujar_practica(SimpleNamespace(spec=cargar(slug)), mo, ["cuadro"], {"cuadro"}, lambda *_: None)
    except _Lugar as e:
        return str(e)
    except KeyError:
        return None
    raise AssertionError("el dibujo del video ya no pide su lugar: esta prueba no lo ve")


def _nudo_de(escena: str) -> str:
    from nudos import RAIZ
    from nudos.spec import cargar
    for ruta in sorted((RAIZ / "specs").glob("*.yaml")):
        v = cargar(ruta.stem).video
        if v is not None and v.aplicacion is not None and v.aplicacion.escena == escena:
            return ruta.stem
    raise AssertionError(f"ningún nudo lleva la escena {escena}")


def test_el_perimetro_se_arma_con_su_pieza_y_no_con_la_del_video(monkeypatch, tmp_path):
    """El video del ballestrinque lleva la cola en U, y la escena aprobada, la que cuelga (22 dic). La escena no mira los
    tramos que le da el video: lee los de su carpeta."""
    from types import SimpleNamespace

    from nudos import escenas33 as E33, video
    from nudos.escenas33 import al_dia
    from nudos.spec import cargar
    assert E33.PIEZA == {"perimetro-de-estacas": "ballestrinque-perimetro",
                         "viento-al-arbol": "media-llave-y-dos-cotes-lugar-f", "viento-a-la-estaca": E33.TENSOR,
                         "balde-en-el-poste": "ballestrinque-doble-lugar-e",
                         "viento-a-la-anilla": "nudo-de-liberacion-rapida-lugar-d"}
    monkeypatch.setattr(video, "carpeta_cuadros", lambda s: tmp_path / s)
    monkeypatch.setattr(al_dia, "guardados", lambda d: [d.name])
    pedidos = []
    monkeypatch.setattr(al_dia, "exigir", lambda modelo, tramos, aviso: (pedidos.append(tramos), radios.append(modelo.spec.anfitrion.radio)))
    radios = []
    import yaml

    from nudos import construir as CO, piezas_lugar as PLu
    # Con la especificación del lugar basta: construir su modelo tarda dos minutos.
    monkeypatch.setattr(CO, "construir", lambda spec: SimpleNamespace(spec=spec))
    lugar = tmp_path / "media-llave-y-dos-cotes-lugar-f" / "media-llave-y-dos-cotes-lugar.yaml"
    lugar.parent.mkdir()
    lugar.write_text(yaml.safe_dump(PLu.datos_lugar("media-llave-y-dos-cotes")[0]), encoding="utf-8")
    for escena in ("perimetro-de-estacas", "viento-al-arbol", "viento-a-la-estaca", "saco-de-arroz"):
        monkeypatch.setitem(E33.ESCENAS, escena, lambda spec, modelo, tramos, aviso: tramos)
        spec = cargar(_nudo_de(escena))
        assert E33.aplicacion(spec, SimpleNamespace(spec=spec), ["del video"]) == [E33.PIEZA.get(escena, "del video")]
    assert pedidos == [["ballestrinque-perimetro"], ["media-llave-y-dos-cotes-lugar-f"], ["tensor-ajustable-22dic"],
                       ["del video"]]
    # La del árbol se revisa contra su especificación, con el tronco de 20 cm, y no contra la ficha.
    assert radios[1] == 12.5 != cargar("media-llave-y-dos-cotes").anfitrion.radio


def test_una_pieza_del_lugar_atada_con_otra_ficha_no_pasa(monkeypatch, tmp_path):
    """La pieza trae su especificación: tiene que ser la ficha de hoy con otro poste, y nada más."""
    from types import SimpleNamespace

    import yaml

    from nudos import construir as CO, piezas_lugar as PLu
    from nudos.escenas33 import al_dia
    monkeypatch.setattr(CO, "construir", lambda spec: SimpleNamespace(spec=spec))
    slug = "media-llave-y-dos-cotes"

    def pieza(cambia=lambda d: None):
        datos = PLu.datos_lugar(slug)[0]
        cambia(datos)
        (tmp_path / f"{slug}-lugar.yaml").write_text(yaml.safe_dump(datos), encoding="utf-8")
        return al_dia.modelo_del_lugar(tmp_path, slug)

    assert pieza().spec.anfitrion.radio == 12.5
    # El error común no entra en cómo se ata.
    assert pieza(lambda d: d["error"].__setitem__("falla", "Otra.")).spec.anfitrion.radio == 12.5
    punto = next(k for k, v in PLu.datos_lugar(slug)[0]["segmentos"].items() if isinstance(v, list))
    for cambia, dice in ((lambda d: d["pasos"].pop(), "pasos"),
                         (lambda d: d["segmentos"][punto][0].__setitem__(0, 99.0), f"segmentos.{punto}"),
                         (lambda d: d["segmentos"][punto][0].__setitem__(1, -99.0), "no todo va corrido")):
        with pytest.raises(al_dia.AtadoViejo, match=dice):
            pieza(cambia)


def test_el_firme_del_arbol_sube_sin_esquina_y_solo_el():
    """La línea va tensa: el firme no se dobla de golpe en el aire al lado del tronco (23 dic)."""
    from nudos.escenas33.arbol import DEJA, sin_esquina
    o, d, v, ang, dobla = np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), math.radians(15), 13.6
    x = np.arange(50.0, -5.0, -0.2)
    firme = np.column_stack([x, np.full(len(x), 13.0), np.maximum(x - dobla, 0) * math.tan(ang)])
    resto = np.column_stack([np.linspace(-5, 30, 80), np.full(80, -13.0), np.full(80, -1.0)])
    W = np.vstack([firme, resto])
    Y = sin_esquina(W, o, d, v, dobla, ang)
    assert P.quiebre(firme)[0] > 14 and P.quiebre(Y[:len(firme)])[0] < 1.0
    lejos = (x < DEJA) | (x > 2 * dobla - DEJA)
    assert np.allclose(Y[:len(firme)][lejos], firme[lejos]) and np.array_equal(Y[len(firme):], resto)
    assert np.abs(Y - W).max() < 0.7


def test_que_escenas_de_los_33_entran_al_video():
    """Se encienden de a una, ya aprobadas por Gabriel y probadas en el video (23 dic). Las demás dejan el hueco."""
    from nudos import RAIZ
    from nudos import escenas33 as E33
    from nudos.spec import cargar
    assert E33.EN_EL_VIDEO == {"anillo-de-panoleta", "anillo-del-prusik", "asta-de-dos-palos", "atado-de-lena",
                               "balde-del-arroyo", "balde-en-el-poste", "colchoneta-enrollada", "cuerda-del-toldo",
                               "cuerda-en-el-gancho", "cumbrera-tensa", "destorcedor-de-la-bandera",
                               "diagonales-de-la-mesa", "driza-en-la-cornamusa", "driza-en-la-roldana",
                               "esquina-en-la-cumbrera", "farol-del-comedor", "linterna-en-la-entrada", "lona-de-la-lena",
                               "ojal-del-toldo", "perimetro-de-estacas", "punta-por-el-ojal", "rama-alta",
                               "saco-de-arroz", "tendedero-de-argollas", "tendedero-largo", "tripode-del-fogon",
                               "tronco-disparejo", "tronco-entre-varios", "tronco-levantado", "viento-a-la-anilla",
                               "viento-a-la-estaca", "viento-al-arbol", "viento-roto"}
    assert {r.stem for r in (RAIZ / "specs").glob("*.yaml") if E33.tiene(cargar(r.stem))} == {"adujado",
                                                                                              "amarre-diagonal",
                                                                                              "amarre-redondo",
                                                                                              "amarre-tripode",
                                                                                              "arnes-de-hombre",
                                                                                              "as-de-guia-espanol",
                                                                                              "ballestrinque",
                                                                                              "ballestrinque-doble",
                                                                                              "cabeza-de-turco",
                                                                                              "constrictor",
                                                                                              "eslinga-de-barril",
                                                                                              "fugitivo", "margarita",
                                                                                              "mariposa-alpina",
                                                                                              "media-llave-y-dos-cotes",
                                                                                              "nudo-aguja",
                                                                                              "nudo-de-liberacion-rapida",
                                                                                              "ocho", "ocho-doble",
                                                                                              "pescador",
                                                                                              "pescador-doble",
                                                                                              "presilla-de-alondra",
                                                                                              "prusik", "puno-de-mono",
                                                                                              "refuerzo-de-cabo", "rizo",
                                                                                              "silla-de-bombero",
                                                                                              "simple", "tensor",
                                                                                              "tensor-ajustable",
                                                                                              "vuelta-de-braza",
                                                                                              "vuelta-de-cornamusa",
                                                                                              "vuelta-de-escota"}


def test_una_escena_entra_al_video_solo_con_su_dibujo_conectado(monkeypatch, tmp_path):
    from nudos import escenas33 as E33
    assert E33.EN_EL_VIDEO <= set(ESCENAS)
    sin_dibujo = [e for e in sorted(E33.EN_EL_VIDEO)
                  if _lugar_que_dibuja(_nudo_de(e), monkeypatch, tmp_path) != PL.LUGAR[e]]
    assert not sin_dibujo, f"en EN_EL_VIDEO sin que el video las sepa dibujar en su lugar: {sin_dibujo}"


@pytest.mark.parametrize("escena", sorted(set(ESCENAS) - {"perimetro-de-estacas"}))
def test_las_escenas_apagadas_ya_saben_dibujarse_en_su_lugar(escena, monkeypatch, tmp_path):
    """Para que encender una sea solo ponerla en `EN_EL_VIDEO`: su nudo, su lugar, sus planos y los de su reel."""
    slug = _nudo_de(escena)
    assert _lugar_que_dibuja(slug, monkeypatch, tmp_path) == PL.LUGAR[escena]
    tomas = PL.TOMAS[PL.LUGAR[escena]]
    for planos in (PL.PLANOS[escena], *PL.REEL[escena]):
        assert planos and not [n for p in planos for _, n in p.camara if n not in tomas]


def test_la_prueba_del_dibujo_conectado_distingue(monkeypatch, tmp_path):
    """El piloto pide su lugar de la utilería; una de los 33, el de su escena, y una que no tiene lugar, ninguno."""
    assert _lugar_que_dibuja("as-de-guia", monkeypatch, tmp_path) == "comedor"
    monkeypatch.delitem(PL.LUGAR, "saco-de-arroz")
    assert _lugar_que_dibuja(_nudo_de("saco-de-arroz"), monkeypatch, tmp_path) is None


# --------------------------------------------------------------------------
# La vuelta de braza: el atado de leña que sube
# --------------------------------------------------------------------------
def _braza_falsa(apretado: float, h: float = 0.2) -> np.ndarray:
    """En la ficha: el firme a lo largo del palo, de este lado, una vuelta al palo de radio 5 y el chicote a lo largo."""
    r = 5.55 + 1.5 * (1.0 - apretado)
    a = np.linspace(np.radians(120.0), np.radians(480.0), 200)
    firme = np.column_stack([np.linspace(-22.0 - 5.0 * apretado, 2.0, 120), np.full(120, r * np.cos(a[0])),
                             np.full(120, 5.5 + r * np.sin(a[0]))])
    vuelta = np.column_stack([np.linspace(2.0, 8.0, 200), r * np.cos(a), 5.5 + r * np.sin(a)])
    chicote = np.column_stack([np.linspace(8.0, 40.0, 160), np.full(160, r * np.cos(a[-1])),
                               np.full(160, 5.5 + r * np.sin(a[-1]))])
    X = P.remuestrear(P.unir(firme, vuelta, chicote), h, 400)
    for _ in range(60):                                 # sin esquinas entre los tres pedazos
        X[1:-1] = (X[:-2] + 2 * X[1:-1] + X[2:]) / 4
    return X


def _lena():
    l = L.lugar("lena")
    return l, l.objeto("atado").datos, l.objeto("rama").datos


def _sube_sin_motor(recibe: list, sube: float = 36.0, vuelve: float = 0.0):
    """En vez del motor, la leña que sube derecha con su nudo y vuelve al suelo. Anota en `recibe` el nudo del que parte."""
    from nudos.escenas33 import braza as EB

    def motor(fin, atado, r, aviso=None):
        recibe.append(np.array(fin))
        x, nf = EB.partida(fin, atado)
        alto = np.r_[np.linspace(0.0, sube, 8), np.full(4, sube), np.linspace(sube, vuelve, 8), np.full(4, vuelve)]
        Ms = [P.matriz(np.eye(3), [0.0, 0.0, z]) for z in alto]
        return {"X": [x + [0.0, 0.0, z] for z in alto], "M": Ms, "firme": nf, "fallas": [],
                "fases": {"subir": (0, 7), "en el aire": (7, 11), "bajar": (11, 23)}}
    return motor


def _escena_de_la_lena(recibe=None, **kw):
    from nudos.escenas33 import braza as EB
    _, atado, rama = _lena()
    Xs = [_braza_falsa(0.0)] * 5 + [_braza_falsa(w) for w in np.linspace(0.0, 1.0, 10)]

    def caida(X, atado, r):                             # en vez del motor, el chicote baja un poco
        baja = np.linspace(0.0, 1.0, len(X))[:, None] ** 8 * [0.0, 0.0, 1.0]
        return [X - w * baja for w in (0.0, 0.05, 0.1)], [], {"cuadros": 3}
    return EB.armar(Xs, {"paso 1": (0, 1), "paso 4": (1, 2), "paso 5": (2, 4), "apretar": (4, 14)}, [], atado, rama, 5.5, 5.0, L.CUELGA["braza"],
                    motor=_sube_sin_motor([] if recibe is None else recibe, **kw), caida=caida), Xs


def test_la_lena_sube_con_la_vuelta_ya_apretada_y_nunca_con_la_floja():
    """El motor parte del último cuadro del apretado, y en el corte el nudo es el mismo, nodo por nodo."""
    from nudos.escenas33 import braza as EB
    recibe = []
    e, Xs = _escena_de_la_lena(recibe)
    M = EB.matriz(_lena()[1], 5.5)
    assert len(recibe) == 1 and np.allclose(recibe[0], P.en_el_mundo(M, Xs[-1]))
    assert np.linalg.norm(recibe[0] - P.en_el_mundo(M, Xs[4]), axis=1).max() > 1.0
    k = e.fases["subir"][0]
    assert k == e.fases["apretar"][1] + 1
    deja = Xs[-1][:, 0] >= EB.DEJA + 0.5
    assert np.allclose(e.X[k][deja], e.X[k - 1][deja])


def test_el_nudo_de_la_lena_va_en_el_medio_y_el_firme_sube_desde_el_por_la_rama():
    from nudos.escenas33 import braza as EB
    l, atado, rama = _lena()
    e, _ = _escena_de_la_lena()
    assert e.fallas == []
    c, w, largo = EB.centro_y_eje(atado)
    k = e.fases["subir"][0]
    firme = e.cuerdas["firme"]
    assert firme["desde"] == k and k + len(firme["pos"]) == e.fases["deshacer"][0] == e.fases["bajar"][1] + 1
    en_la_rama, r, _ = L.en_la_rama(rama, L.CUELGA["braza"])
    largos = []
    for i, f in enumerate(firme["pos"]):
        f = f[np.isfinite(f[:, 0])]
        assert np.linalg.norm(f[0] - e.X[k + i][0]) < 1e-6 and P.quiebre(f)[0] < P.QUIEBRE
        assert f[:, 2].max() == pytest.approx(en_la_rama[2] + r + 0.5, abs=0.5) and f[-1, 2] == pytest.approx(0.5, abs=0.1)
        assert f[:, 2].min() > 0.4
        largos.append(P.largo(f))
    assert np.ptp(largos) < 1.0                         # lo que sube de este lado baja del otro
    # La mano tira desde encima del medio de la leña, y el chicote de la ficha queda del lado de la cámara.
    mano = firme["pos"][0][np.argmin(np.abs(firme["pos"][0][:200, 2] - EB.MANO))]
    assert np.linalg.norm((mano - c)[:2]) < EB.FRENTE + 0.5
    # Mientras se ata, el firme sale por la punta del atado y se acuesta en la tierra.
    f = e.cuerdas["firme-suelto"]["pos"][0]
    f = f[np.isfinite(f[:, 0])]
    assert abs((f[-1] - c) @ w) > largo / 2 + 30.0 and f[-1, 2] == pytest.approx(0.5) and f[:, 2].min() > 0.4
    assert np.allclose(e.movimientos["atado"][:k], np.eye(4)) and e.movimientos["atado"][k + 7][2, 3] == pytest.approx(36.0)


@pytest.mark.parametrize("corre", (-6.0, 6.0))
def test_el_firme_baja_del_mismo_lado_de_la_rama_aunque_la_lena_se_meza(corre):
    """La leña se mece y pasa por debajo de la rama: el firme saltaba de un lado al otro en un cuadro (24 dic)."""
    from nudos.escenas33 import braza as EB
    _, _, rama = _lena()
    C, _, u = L.en_la_rama(rama, L.CUELGA["braza"])
    h = np.cross([0.0, 0.0, 1.0], u) / np.linalg.norm(np.cross([0.0, 0.0, 1.0], u))
    mano = C * [1.0, 1.0, 0.0] + [0.0, 0.0, 40.0]
    F = [EB.a_la_rama(mano + x * h, np.array([0.0, 0.0, 1.0]), rama, L.CUELGA["braza"], 1500, lado=-corre * h)
         for x in (-1.0, -0.1, 0.1, 1.0)]
    assert all((f[-1] - C) @ h * corre < 0 for f in F)          # baja del lado contrario al primer cuadro
    assert max(np.linalg.norm(b - a, axis=1).max() for a, b in zip(F, F[1:])) < 4.0


def test_la_vuelta_de_la_lena_se_deshace_como_se_hizo_al_reves():
    from nudos.escenas33 import braza as EB
    e, _ = _escena_de_la_lena()
    a, b = e.fases["deshacer"]
    de, hasta = e.fases["paso 4"][0], e.fases["paso 5"][1]
    c, d = e.fases["soltar"]
    assert b == c and d == len(e.X) - 1 and d - c == 2 and b - a == hasta - de
    assert all(np.array_equal(e.X[a + i], e.X[hasta - i]) for i in range(b - a + 1))
    assert np.allclose(e.movimientos["atado"][a:], np.eye(4))
    pos = e.cuerdas["firme-suelto"]["pos"]
    assert np.array_equal(pos[a], pos[hasta], equal_nan=True) and np.isnan(pos[e.fases["subir"][0]]).all()
    # Al caer, el firme suelto no se mueve, y el chicote empieza donde lo dejó la mano.
    assert np.array_equal(pos[b], pos[d], equal_nan=True) and not np.array_equal(e.X[b], e.X[d])
    assert EB.DESHACE == ("paso 4", "paso 5")


def test_la_mano_lleva_la_punta_de_la_lena_hacia_la_camara_y_la_suelta(monkeypatch):
    """Sin la mano, el chicote quedaba detrás de la leña, de punta a la cámara, y parecía parado en el aire (Gabriel, 23 dic)."""
    from nudos.escenas33 import anilla as EA, braza as EB
    from nudos.fisica import usar as FU
    X = _braza_falsa(0.0)
    van = {}

    def usar(x, manos, solido=None, maximo=0.0, **kw):
        van.update(manos=manos, solido=solido)
        return SimpleNamespace(X=[x, x + 0.1], fallas=["una"], medidas={"avance": [0.0, 34.0]})

    def suelta(W, s, segundos):
        van["suelta"] = W
        return [W, W - 0.1, W - 0.2], ["otra"], {"cuadros": 3}
    monkeypatch.setattr(FU, "usar", usar)
    monkeypatch.setattr(EA, "suelta", suelta)
    Y, fallas, med = EB.caer(X, _lena()[1], 5.0)
    assert len(Y) == 4 and np.array_equal(Y[0], X) and fallas == ["una", "otra"] and med["la_suelta_en"] == 1
    firme, punta = van["manos"]
    # El firme queda quieto; la mano toma solo la punta del chicote, para que gire, y la trae hacia la cámara (−x).
    assert firme.velocidad == 0.0 and firme.nodos.max() == len(X) - 1
    assert list(punta.nodos) == [0] and punta.direccion[0] < 0.0 and punta.recorrido == EB.LLEVA_LARGO
    # Suelta la cuerda donde la dejó la mano, y la leña del motor es la del lugar.
    assert np.allclose(van["suelta"], X[::-1] + 0.1)
    (malla,) = van["solido"].mallas_motor(0.5)
    c, w, _ = EB.centro_y_eje(_lena()[1])
    d = malla.V - c
    assert np.allclose(np.linalg.norm(d - (d @ w)[:, None] * w, axis=1).max(), 4.5, atol=0.05)


def test_la_previa_de_la_lena_dibuja_cada_palo_con_un_solo_grosor():
    """El tronco de al lado trae el radio de cada punta, y Blender no podía dibujar el cilindro (23 dic)."""
    from nudos.escenas33 import previa as EP
    e, _ = _escena_de_la_lena()
    palos = [o for o in EP.objetos_previa("atado-de-lena", e, [0, len(e.X) - 1]) if o["tipo"] == "cilindro"]
    assert len(palos) > 10
    assert all(np.ndim(o["r"]) == 0 and o["r"] > 0 for o in palos)


def test_la_lena_que_no_sube_o_que_no_vuelve_al_suelo_es_una_falla():
    assert any("sube" in f for f in _escena_de_la_lena(sube=20.0)[0].fallas)
    assert any("no vuelve al suelo" in f for f in _escena_de_la_lena(vuelve=3.0)[0].fallas)


@pytest.mark.parametrize("cuadro, dice", [(9, "cuelga"), (15, "baja")])
def test_la_lena_que_se_inclina_en_el_aire_es_una_falla_aunque_termine_pareja(cuadro, dice):
    """El 22 dic se volteó 41° al bajar y la revisión, que miraba un solo cuadro, no lo dijo (la gestora, 23 dic)."""
    from nudos.escenas33 import braza as EB
    _, atado, _ = _lena()
    m = _sube_sin_motor([])(_braza_falsa(0.0), atado, 5.0)
    assert EB.no_sube(m, atado) == []
    for grados, falla in ((8.0, False), (20.0, True), (-41.0, True)):
        c, w, _ = EB.centro_y_eje(atado)
        eje, g = np.cross(w, [0.0, 0.0, 1.0]), np.radians(grados)
        K = np.array([[0.0, -eje[2], eje[1]], [eje[2], 0.0, -eje[0]], [-eje[1], eje[0], 0.0]])
        R = np.eye(3) + np.sin(g) * K + (1 - np.cos(g)) * K @ K
        Ms = list(m["M"])
        Ms[cuadro] = Ms[cuadro] @ P.matriz(R, c - R @ c)
        f = EB.no_sube({**m, "M": Ms}, atado)
        assert (len(f) == 1 and f"la leña {dice} inclinada" in f[0]) if falla else f == []


def test_al_bajar_la_lena_la_mano_deja_el_firme_apenas_flojo():
    """Con 5 d de más, el firme quedaba con una onda parada encima de la leña (la gestora, 23 dic)."""
    from nudos.escenas33 import braza as EB
    assert 0.0 < EB.AFLOJA <= 1.0


def test_en_el_aire_del_motor_la_cuerda_suelta_cae_con_el_de_la_escena_y_flota_con_el_de_siempre():
    from nudos.escenas33 import braza as EB
    from nudos.fisica.cuerpos import mover
    x = np.c_[np.linspace(0.0, 4.0, 21), np.zeros(21), np.full(21, 30.0)]
    baja = {v: 30.0 - mover(x, [], 12, viscosidad=v).X[-1][:, 2].mean() for v in (None, EB.AIRE)}
    libre = 0.5 * 9.81 / 0.008 * 0.2 ** 2                    # d: lo que cae sin aire en 0,2 s
    assert baja[None] < 0.05 * libre and baja[EB.AIRE] > 0.4 * libre


def test_el_atado_de_lena_cuelga_con_su_peso():
    from nudos.escenas33 import braza as EB
    _, atado, _ = _lena()
    c, w, largo = EB.centro_y_eje(atado)
    k = EB.cuerpo(atado, 5.0)
    assert 9.0 <= k.peso <= 17.0 and np.allclose(k.centro0, c) and k.n == 6      # libre de moverse y de girar
    assert k.apoyos[:, 2].min() == pytest.approx(k.suelo) == pytest.approx(c[2] - 5.0)
    assert np.argmin(np.diag(k.inercia0)) == int(np.argmax(np.abs(w)))


def test_al_apretar_el_puno_la_camara_se_acerca_y_termina_quieta_mirando_donde_se_cruzan_las_vueltas(puno):
    """Lo que aprobó Gabriel (22 dic): empieza en la toma, termina a 1,1 veces la distancia de antes en el horizontal y 1,3
    en el vertical, con el puño en el mismo punto del cuadro."""
    from copy import copy
    from nudos.escenas33 import previa as EP
    l = L.lugar("arboles")
    e = copy(puno)
    e.datos = dict(puno.datos)
    e.fases = {**puno.fases, "apretar": (0, 9)}
    ancho = PL.tomas(l, None, 16 / 9)
    ERa.con_su_camara(e, ancho)
    lado = ERa.marco_del_atado(np.zeros(3), np.zeros(3), ancho["puno"])[:3, :3] @ ERa.cara()
    F = np.asarray(e.datos["centro"], float)
    antes = {True: 30.6, False: 30.6 * 1.3}                 # d: «puno-cerca», antes de alejarla
    for asp, area, veces in ((16 / 9, None, 1.1), (9 / 16, (0.05, 0.22, 0.95, 0.62), 1.3)):
        T = PL.tomas(l, None, asp, area)
        c = EP.camaras(e, "rama-alta", l, [(k, "puno-cerca") for k in range(10)], T)
        assert np.allclose(c[0], [*T["puno-cerca"]["pos"], *T["puno-cerca"]["target"]], atol=0.05)
        v = c[-1, :3] - c[-1, 3:]
        assert np.linalg.norm(v) == pytest.approx(veces * antes[asp > 1.0], rel=0.03)
        assert v @ lado / np.linalg.norm(v) > 0.999
        assert np.allclose(c[-1], c[-2])                    # termina quieta
        for k in (0, 9):                                    # el puño, a la misma altura del cuadro y en su medio
            f = (c[k, 3:] - c[k, :3]) / np.linalg.norm(c[k, 3:] - c[k, :3])
            r = np.cross(f, [0.0, 0.0, 1.0])
            q = F - c[k, :3]
            assert abs(q @ r / np.linalg.norm(r) / (q @ f)) < 0.02


def test_el_puno_colgado_se_ve_entero_desde_que_empieza_la_ultima_toma():
    """Con «rama», en el horizontal quedaba 1 s fuera del cuadro."""
    l = L.lugar("arboles")
    p = next(q for _, slug, q in l.nudos if slug == "puno-de-mono")["puno"]
    puno = np.asarray(p, float) + [[0, 0, -7.0], [0, 0, 7.0], [7.0, 0, 0], [-7.0, 0, 0]]
    for asp, area in ((16 / 9, None), (9 / 16, (0.05, 0.22, 0.95, 0.62))):
        T = PL.tomas(l, None, asp, area)
        a, b = (np.r_[T[t]["pos"], T[t]["target"]] for t in ("rama-baja", "rama-lejos"))
        for w in np.linspace(0.0, 1.0, 30):
            c = (1 - w) * a + w * b
            f = (c[3:] - c[:3]) / np.linalg.norm(c[3:] - c[:3])
            r = np.cross(f, [0.0, 0.0, 1.0])
            r /= np.linalg.norm(r)
            q = puno - c[:3]
            k = np.tan(np.radians(PL.FOV) / 2) * (q @ f)
            assert np.abs(q @ np.cross(r, f) / k).max() < 0.95 and np.abs(q @ r / k / asp).max() < 0.95
        if asp < 1.0:
            assert np.allclose(a, np.r_[T["rama"]["pos"], T["rama"]["target"]])     # el vertical no cambia


# --------------------------------------------------------------------------
# La media llave y dos cotes, en el árbol de atrás de la tienda
def _atado_en_el_tronco() -> tuple[list, dict]:
    """Un atado de mentira en el tronco de 12,5 d: el firme, dos vueltas y el chicote que rodea el firme. En el paso 2 la cuerda
    se va moviendo; lo último, casi nada."""
    g = np.linspace(-np.pi / 2, 3.5 * np.pi, 900)
    vueltas = np.column_stack([np.linspace(0.0, -2.2, 900), 13.0 * np.cos(g), 13.5 + 13.0 * np.sin(g)])
    firme = np.column_stack([np.zeros(280), np.linspace(-56.0, -0.2, 280), np.full(280, 0.5)])
    a = np.linspace(0.0, 2 * np.pi, 60)
    baja = np.column_stack([np.linspace(-2.2, -2.2, 90), np.linspace(-13.0, -26.0, 90), np.linspace(13.0, 1.2, 90)])
    cote = np.column_stack([-1.1 * np.cos(a) - 1.1, np.linspace(-26.0, -28.0, 60), 0.5 + 1.1 * np.sin(a) + 0.6])
    chicote = np.column_stack([np.linspace(-2.4, -20.0, 90), np.full(90, -28.5), np.full(90, 1.1)])
    X = np.vstack([firme, vueltas, baja, cote, chicote])
    n = 2145
    u = np.r_[np.linspace(1.0, 0.02, 1818), np.linspace(0.02, 0.0, n - 1818)]
    peso = np.linspace(0.0, 1.0, 90)[:, None]
    Xs = [X] * 19
    for w in u[1:]:
        Y = X.copy()
        Y[-90:] += 20.0 * w * peso * [0.0, -1.0, 0.0]
        Xs.append(Y)
    Xs += [X] * 61
    m = 18 + n - 1
    return Xs, {"paso 1": (0, 18), "paso 2": (18, m), "paso 3": (m, m + 20), "paso 4": (m + 20, m + 30), "paso 5": (m + 30, m + 40),
                "apretar": (m + 40, m + 61)}


@pytest.fixture(scope="module")
def arbol():
    from nudos.escenas33 import arbol as EAr
    from nudos.escenas33.puntas import en_la_anilla
    l = L.lugar("tienda")
    pide = []

    def viento(linea, X, i):
        pide.append((linea, X, i))
        return [linea + [0.0, 0.1 * k, 0.0] * np.sin(np.linspace(0, np.pi, len(linea)))[:, None] for k in range(4)], [X] * 4, [], {}

    Xs, fases = _atado_en_el_tronco()
    e = EAr.armar(Xs, fases, [], l.objeto(EAr.ARBOL).datos, L.ARBOL_NUDO, en_la_anilla(l.objeto(EAr.ANILLA)), 0.2, viento=viento)
    e.datos["pide"] = pide
    return e


def test_el_paso_2_del_arbol_pasa_rapido_lo_que_no_se_ve_y_llega_al_mismo_nudo():
    from nudos.escenas33 import arbol as EAr
    Xs, fases = _atado_en_el_tronco()
    Ys, f = EAr.mas_seguido(Xs, fases)
    a, b = f["paso 2"]
    assert f["paso 1"] == fases["paso 1"] and f["paso 3"][0] == b and f["apretar"][1] == len(Ys) - 1
    assert np.allclose(Ys[a], Xs[fases["paso 2"][0]]) and np.allclose(Ys[b], Xs[fases["paso 2"][1]])
    quita = (fases["paso 2"][1] - fases["paso 2"][0]) - (b - a)
    escondida = EAr.ESCONDIDA[1] - EAr.ESCONDIDA[0]
    assert 60 * (5.0 + 0.4 * escondida) < quita < 60 * (5.0 + escondida)
    for x, y in zip(list(f.values()), list(f.values())[1:]):
        assert x[1] == y[0]
    # Sin brincos: ningún cuadro avanza más de lo que manda la rapidez.
    paso = [np.abs(p - q).max() for p, q in zip(Ys[a:b], Ys[a + 1:b + 1])]
    antes = max(np.abs(p - q).max() for p, q in zip(Xs[18:1900], Xs[19:1901]))
    assert max(paso) <= 1.05 * EAr.ESCONDIDA_RAPIDO * antes


def test_la_media_llave_queda_en_el_arbol_a_su_altura_con_el_firme_hacia_la_tienda(arbol):
    from nudos.escenas33 import arbol as EAr
    l = L.lugar("tienda")
    o = l.objeto(EAr.ARBOL).datos
    assert [f for f in arbol.fallas if "tronco" in f] == []
    X = arbol.X[arbol.fases["apretar"][1]]
    r = np.hypot(X[:, 0] - o["en"][0], X[:, 1] - o["en"][1])
    assert r.min() == pytest.approx(o["r"] + 0.5, abs=0.1)
    vueltas = X[r < o["r"] + 1.0]
    assert np.abs(vueltas[:, 2] - L.ARBOL_NUDO).max() < 4.0
    assert X[0, 0] > o["en"][0] + 50.0 and X[0, 2] > L.ARBOL_NUDO + 5.0      # sube hacia la tienda
    assert X[-1, 2] < X[0, 2] - 20.0                                         # y el chicote cuelga
    # La línea va del nudo de la anilla al firme, en todos los cuadros.
    c = np.asarray(l.objeto(EAr.ANILLA).datos["centro"])
    pos = arbol.cuerdas["linea"]["pos"]
    assert len(pos) == len(arbol.X)
    for k in (0, 900, arbol.fases["apretar"][1], len(arbol.X) - 1):
        q = pos[k][np.isfinite(pos[k][:, 0])]
        assert np.allclose(q[-1], arbol.X[k][0], atol=1e-6) and np.linalg.norm(q - c, axis=1).min() < 3.0
    # Tensa desde que se empieza a atar, y quieta hasta el viento (Gabriel, 23 dic: «Sí, ya tensa»).
    def cuelga(k):
        q = pos[k][np.isfinite(pos[k][:, 0])]
        return comba(q[np.linalg.norm(q - c, axis=1) > 25.0])
    for k in (0, 900, arbol.fases["apretar"][1]):
        assert cuelga(k) == pytest.approx(EAr.COMBA, abs=0.3)
        assert np.linalg.norm(arbol.X[k][0] - arbol.X[0][0]) < 0.1


def test_una_cuerda_atada_en_sus_dos_puntas_que_se_acorta_es_una_falla(arbol):
    """La regla de las escenas (Gabriel, 23 dic): ninguna cuerda se tensa entre dos nudos ya hechos, salvo con un tensor."""
    u = np.linspace(0.0, 1.0, 400)
    cuelga = lambda c: np.column_stack([200.0 * u, 0.0 * u, 100.0 - 4 * c * u * (1 - u)])                        # noqa: E731
    pos = np.array([cuelga(c) for c in (14.0, 14.0, 10.0, 6.0, 1.0)])
    falla = P.sin_tensar("linea", pos, 1)
    assert len(falla) == 1 and falla[0].startswith("linea: se tensa con sus dos nudos hechos") and "cuadro 2" in falla[0]
    assert P.sin_tensar("linea", pos, 4) == []                                # se tensa antes de cerrar el segundo nudo
    sopla = np.array([cuelga(3.0) + [0.0, k, 0.0] * np.sin(np.pi * u)[:, None] for k in (0.0, 1.0, 2.0, 0.0)])
    assert P.sin_tensar("linea", sopla, 0) == []
    assert P.sin_tensar("linea", arbol.cuerdas["linea"]["pos"], arbol.fases["apretar"][0]) == []


def test_al_apretar_en_el_arbol_el_firme_queda_quieto_y_la_cuerda_sale_por_el_chicote():
    """El motor aprieta jalando el firme; con la línea ya tensa, el firme no avanza. La curva del nudo es la del motor."""
    from scipy.spatial import cKDTree
    from nudos.escenas33 import arbol as EAr
    Xs, fases = _atado_en_el_tronco()
    a, b = fases["apretar"]
    X = P.remuestrear(Xs[a], 0.2)                             # con sus nodos parejos, como el atado del motor
    X = X[np.all(np.isfinite(X), axis=1)]
    Xs[:a + 1] = [X] * (a + 1)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    # Un apretado en que la cuerda entera avanza 18 d por el firme, sin cambiar de curva.
    antes = X[0] + np.linspace(18.0, 0.0, 91)[:-1, None] * (X[0] - X[3]) / np.linalg.norm(X[0] - X[3])
    larga = np.vstack([antes, X])
    sl = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(larga, axis=0), axis=1))]
    for i, k in enumerate(range(a, b + 1)):
        c = 18.0 * i / (b - a)
        Xs[k] = np.column_stack([np.interp(s + 18.0 - c, sl, larga[:, j]) for j in range(3)])
    Ys = EAr.firme_quieto(Xs, fases)
    assert all(np.array_equal(p, q) for p, q in zip(Ys[:a + 1], Xs[:a + 1]))
    assert np.linalg.norm(Xs[b][0] - Xs[a][0]) > 17.0
    for k in range(a, b + 1):
        assert len(Ys[k]) == len(X) and np.abs(Ys[k][:250] - X[:250]).max() < 0.05
    fina = P.remuestrear(X, 0.05)
    fina = fina[np.all(np.isfinite(fina), axis=1)]
    d = cKDTree(fina).query(Ys[b])[0]
    assert d[:-95].max() < 0.1                                # la misma curva; los últimos 18 d son los que salen
    cola = np.diff(Ys[b][-88 + int(EAr.ENDEREZA / 0.2):], axis=0)     # derecho, ya sin la curva que trae la punta
    assert np.allclose(cola / np.linalg.norm(cola, axis=1)[:, None], cola[0] / np.linalg.norm(cola[0]), atol=1e-6)
    assert np.linalg.norm(np.diff(Ys[b], axis=0), axis=1).sum() == pytest.approx(s[-1], abs=0.2)


def test_una_punta_curva_se_alarga_sin_esquina():
    """24 dic: en el poste del toldo, la punta de la media llave termina curva, y al seguir derecho hacía una esquina de 35°."""
    from nudos.escenas33 import arbol as EAr
    s = np.arange(0.0, 40.01, 0.2)
    a = np.clip(s - 34.0, 0.0, None) / 5.0                    # los últimos 6 d, en un arco de radio 5
    D = np.column_stack([np.cos(a), np.sin(a), 0.0 * a])
    Q = np.vstack([np.zeros(3), np.cumsum((D[1:] + D[:-1]) * 0.1, axis=0)])
    avanza = Q + [-10.0, 0.0, 0.0]                            # el firme jala 10 d, y la punta sigue curva
    Y = EAr.firme_quieto([Q, avanza], {"apretar": (0, 1)})[1]
    assert np.allclose(Y[0], Q[0], atol=0.05) and len(Y) == len(Q)
    assert P.quiebre(Y)[0] < 6.0
    fin = np.diff(Y[-15:], axis=0)
    assert np.allclose(fin / np.linalg.norm(fin, axis=1)[:, None], fin[0] / np.linalg.norm(fin[0]), atol=1e-6)     # y después, derecho


def test_la_cola_que_espera_detras_del_arbol_cuelga_y_las_vueltas_no_cambian():
    from nudos.escenas33 import arbol as EAr
    o, d, r = np.array([0.0, 0.0, 125.0]), np.array([1.0, 0.0, 0.0]), 12.5
    cola = np.column_stack([-np.linspace(0.0, 116.0, 500), np.full(500, 13.0), np.full(500, 125.0)])
    Y = EAr.cola_colgada(cola, o, d, r)
    cerca = cola[:, 0] > -(r + EAr.DETRAS)
    assert np.allclose(Y[cerca], cola[cerca]) and EAr.DETRAS > 1.0
    assert Y[-1, 2] < 60.0 and Y[:, 2].min() > 0.5                            # cuelga, sin llegar a la tierra
    assert np.allclose(np.linalg.norm(np.diff(Y, axis=0), axis=1), 116.0 / 499, rtol=0.01)


def test_el_viento_del_arbol_cambia_de_lado_y_mueve_la_linea_solo_hasta_los_cotes(arbol, monkeypatch):
    from nudos.escenas33 import arbol as EAr, viento as V
    P0 = np.array([[-250.0, 0.0, 150.0]])
    c = EAr.campo()
    antes, despues = (np.mean([c.velocidad(P0, t)[0, 1] for t in np.linspace(*q, 40)]) for q in ((1.5, 4.0), (10.0, 14.0)))
    assert antes > 2.0 and despues < -2.0
    linea, X, i = arbol.datos["pide"][0]
    assert 100 < i < 220                                                       # el firme, de su punta a los cotes

    def sopla(S, campo, segundos, tension, fijos):
        w = np.sin(np.linspace(0.0, np.pi, len(S)))[:, None]
        w[fijos] = 0.0
        assert tension > 0.5
        return V.Ventada([S] + [S + [0.0, k, 0.0] * w for k in (1.0, 2.0)], [], {})

    monkeypatch.setattr(V, "al_viento", sopla)
    ls, xs, fallas, _ = EAr.al_viento(linea, X, i, 1.0)
    assert fallas == [] and len(ls) == len(xs) == 2
    for q, Y in zip(ls, xs):
        assert np.allclose(q[-1], Y[0]) and np.array_equal(Y[i + 1:], X[i + 1:])
        assert np.abs(Y[i - 3:i + 1] - X[i - 3:i + 1]).max() < 0.1 and np.allclose(q[0], linea[0])
    assert np.abs(ls[1] - linea).max() > 1.5
    assert arbol.fases["viento"] == (arbol.fases["apretar"][1], len(arbol.X) - 1)


def test_la_rafaga_del_arbol_cruza_el_cuadro_y_la_linea_no_tapa_el_nudo():
    """Lo que mueve el motor (1,7 d en x = -300) se nota de través a la línea dibujada: lo que corre a lo largo de ella no
    se ve (así, una toma de 78 píxeles mostraba 15)."""
    from nudos import montaje as MO
    for asp, area, px in ((16 / 9, None, (1920, 1080)), (9 / 16, (0.05, 0.22, 0.95, 0.62), (1080, 1920))):
        c = PL.tomas(L.lugar("tienda"), None, asp, area)["arbol-rafaga"]
        ve = lambda *p: np.array(MO._proyectar(c, np.array(p), px))      # noqa: E731, B023
        a, b, corrida = ve(-300.0, 0.0, 144.0), ve(-305.0, 0.0, 142.8), ve(-300.0, -1.7, 144.0)
        t = (b - a) / np.linalg.norm(b - a)
        assert abs(np.linalg.det([t, corrida - a])) > 40
        nudo, linea = ve(-359.0, 0.0, 129.0), ve(-335.0, 0.0, 135.0)
        assert linea[1] - nudo[1] > 0.03 * px[1] and 0.05 * px[0] < nudo[0] < 0.95 * px[0]


def test_la_previa_del_arbol_cambia_de_toma_en_los_segundos_de_sus_planos():
    from nudos.escenas33 import previa as PV
    from nudos.escenas33.pieza import Escena33
    f = {"paso 1": (0, 60), "paso 5": (60, 240), "apretar": (240, 300), "viento": (300, 1200)}
    lin = PV.linea(Escena33([np.zeros((2, 3))] * 1201, f, [], {}, h=0.2), "viento-al-arbol")
    assert [t for _, t in lin][-450::90] == ["arbol-viento", *["arbol-rafaga"] * 3, "arbol-lejos"] and lin[-1][0] >= 1196


def test_la_media_llave_y_sus_cotes_caben_en_los_dos_formatos(arbol):
    X = arbol.X[arbol.fases["apretar"][1]]
    en = np.asarray(L.lugar("tienda").objeto("arbol").datos["en"])
    cotes = X[np.linalg.norm(X[:, :2] - en, axis=1) > 20.0]
    cotes = cotes[np.linalg.norm(cotes[:, :2] - en, axis=1) < 31.0]
    for asp, area in ((16 / 9, None), (9 / 16, (0.05, 0.22, 0.95, 0.62))):
        T = PL.tomas(L.lugar("tienda"), None, asp, area)
        for toma in ("arbol", "arbol-cerca"):
            c, t = np.asarray(T[toma]["pos"]), np.asarray(T[toma]["target"])
            f = (t - c) / np.linalg.norm(t - c)
            r = np.cross(f, [0.0, 0.0, 1.0])
            r /= np.linalg.norm(r)
            q = cotes - c
            assert np.abs(q @ r / (q @ f) / np.tan(np.radians(PL.FOV) / 2) / asp).max() < 0.95, (toma, asp)
