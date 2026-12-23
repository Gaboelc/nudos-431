"""El comedor con la cumbrera y las cuerdas de los lados que mueve el motor (tasks/t/viento.md): lo que dibuja la
utilería en cada cuadro. Sin motor y sin Blender, con cuadros de mentira en el formato de `Practica`."""
import math

import numpy as np
import pytest
from scipy.spatial import cKDTree

from nudos import utileria as u
from nudos.practica import cuerda_en
from test_utileria import _tensor_sintetico

B = np.array([414.875, 0.0, 237.0])         # donde la cumbrera del motor llega a la corteza del árbol B
DESDE = 50                                  # el cuadro en que el motor empieza a mover la cumbrera
LONA, VIENTO, FIN = 60, 260, 320            # «colocar el toldo» termina en 240
FASES = {"tensar la cumbrera": [20, DESDE - 1], "quitar el apoyo": [DESDE - 1, LONA], "colocar el toldo": [LONA, 240],
         "tensar el toldo": [240, VIENTO], "viento": [VIENTO, FIN]}
NODO_B = 137             # en x = 291: a 25 cm del ojal 2, hacia el árbol
ESQUINA = 260.0


def _cae(k: int) -> tuple[float, float]:
    """Lo que la cumbrera baja y se corre de lado en el medio: casi nada hasta que llega la lona; con ella, 15 d,
    y en el viento, hasta 36."""
    if k < 240:
        return 1.2, 0.0
    if k < VIENTO:
        return 1.2 + 14.0 * (k - 240) / (VIENTO - 240), 0.0
    s = math.sin((k - VIENTO) / 12.0)
    return 15.2 + 20.0 * s * s, 9.0 * s


def _curva(k: int, x: np.ndarray) -> np.ndarray:
    """La cumbrera en el cuadro k: del nudo al árbol B, con su comba."""
    baja, lado = _cae(k)
    t = np.clip((x + 324.0) / (B[0] + 324.0), 0.0, 1.0)
    f = np.sin(math.pi * t)
    return np.column_stack([x, lado * f * 0.6, 237.0 - baja * f])


def _ap(con_motor: bool = True, corre: float = 0.0) -> dict:
    """La pieza `aplicacion` del toldo: la cuerda (del nodo 0, en x = −196, hacia A), la cumbrera, los lados y una
    lona de 5 × 5 vértices, con su ojal a OJAL_BORDE de los bordes de cada esquina. `corre`: lo que el viento aparta al ojal 0 de la cumbrera."""
    x = np.linspace(-196.6, -316.0, 600)
    X = np.array([_curva(k, x) for k in range(FIN + 1)])
    h = float(np.mean(np.linalg.norm(np.diff(X[0], axis=0), axis=1)))
    prusik = int(np.argmin(np.abs(x + ESQUINA)))
    s = np.concatenate([np.linspace(0, 8, 33)[:-1], np.linspace(8, B[0] + 196.6, 133)])
    cumbrera = np.array([_curva(k, -196.6 + s) for k in range(DESDE, FIN + 1)])
    cumbrera[:, -1] = B
    # La lona: la esquina 0 es la uv (0, 0), en −x; la 1, (1, 0), en −y; la 2, (1, 1), y la 3, (0, 1).
    n, c = 5, 375.0
    e = u.OJAL_BORDE / c
    g = [0.0, e, 0.5, 1 - e, 1.0]
    uv = np.array([(a, b) for b in g for a in g])
    P0 = np.column_stack([(uv[:, 0] + uv[:, 1] - 1) * c / math.sqrt(2), (uv[:, 1] - uv[:, 0]) * c / math.sqrt(2),
                          np.zeros(n * n)])
    pos = []
    for k in range(FIN + 1):
        P = P0.copy()
        C = _curva(k, P[:, 0])
        sube = 63.0 * (1 - u._suave((k - 180) / 60.0)) if k < 240 else 0.0
        P[:, 2] = C[:, 2] + 1.2 - 0.3 * np.abs(P[:, 1]) + sube
        P[:, 1] += C[:, 1] + (corre * u._suave((k - VIENTO) / 20.0))
        pos.append(P)
    v = lambda i, j: j * n + i   # noqa: E731
    ojales = [[v(i, j), v(i - 1, j), v(i, j - 1), v(i + 1, j), v(i, j + 1)] for i, j in ((1, 1), (3, 1), (3, 3), (1, 3))]
    caras = [(v(i, j), v(i + 1, j), v(i + 1, j + 1)) for j in range(n - 1) for i in range(n - 1)]
    ap = {"X": X, "fases": {a: list(b) for a, b in FASES.items()}, "cuadros": FIN + 1, "prusik": prusik,
          "deformables": {"toldo": {"pos": np.array(pos, np.float32), "idx": caras, "uv": uv.tolist(), "ojales": ojales}}}
    if not con_motor:
        return ap
    anclas = u.anclas_comedor(u.lugar("comedor"))
    t = np.linspace(0, 1, 22)[:, None]
    lados = {}
    for nombre, k0, ancla in (("lado-poste", 1, anclas[0]), ("lado-arbol", 3, anclas[1])):
        o = ojales[k0][0]
        L = [np.asarray(pos[k][o]) + t * (ancla - pos[k][o]) - np.array([0.0, 0.0, 7.0]) * 4 * t * (1 - t)
             for k in range(240, FIN + 1)]
        lados[nombre] = {"desde": 240, "pos": np.array(L, np.float32)}
    ap["prusiks"] = {"a": prusik + int(round(u.PRUSIK_DIST / h)), "b": NODO_B}
    ap["cuerdas"] = {"cumbrera": {"desde": DESDE, "pos": cumbrera.astype(np.float32)}, **lados}
    return ap


@pytest.fixture()
def comedor(monkeypatch):
    monkeypatch.setattr(u, "apretado", lambda slug, **kw: _tensor_sintetico())
    return u.lugar("comedor")


def _angulo(a, b) -> float:
    return math.degrees(math.acos(float(np.clip(u._unitario(a) @ u._unitario(b), -1, 1))))


# --- Las anclas de los lados ----------------------------------------------------------------------------
def test_las_anclas_de_los_lados_son_las_del_motor(comedor):
    """Gabriel, 30 nov: a unos 75 cm de la tierra en el poste y a 70 en el árbol C. Un solo número."""
    from nudos import toldo
    poste, arbol = u.anclas_comedor(comedor)
    assert np.allclose(poste, toldo.POSTE, atol=0.05) and np.allclose(arbol, toldo.ancla_del_arbol_c(), atol=1e-6)
    assert poste[2] / u.CM == pytest.approx(75.0, abs=0.5) and arbol[2] / u.CM == pytest.approx(70.0, abs=0.5)
    assert np.allclose(u._tensor_comedor(comedor).centro, toldo.TRONCO_B) and np.allclose(toldo.TRONCO_B, B)


def test_las_cuerdas_de_los_lados_llegan_a_su_ancla_y_abrazan_la_madera(comedor):
    ap = _ap()
    P = ap["deformables"]["toldo"]["pos"][300].astype(float)
    ojales = [u.ojal_de(P, i) for i in ap["deformables"]["toldo"]["ojales"]]
    formas = tuple(cuerda_en(ap, n, 300) for n in ("lado-poste", "lado-arbol"))
    anclas = u.anclas_comedor(comedor)
    tronco = u.Tronco(comedor.objeto("arbol-c").datos)
    for con in ((None, None), formas):
        poste, arbol = u._cuerdas_comedor(comedor, ojales, con)
        for c, e, ancla, forma, n in ((poste, 1, anclas[0], con[0], 0), (arbol, 3, anclas[1], con[1], 1)):
            s = cKDTree(c.puntos)
            assert np.linalg.norm(c.puntos[0] - ojales[e][0]) < 0.2            # sale de su ojal
            assert s.query(ancla)[0] < 1.0 and c.grosor == (1.0, 1.5)[n]
            if forma is not None:                                              # con la forma del motor
                assert s.query(forma)[0].max() < 0.2
        # En el árbol C, la vuelta va pegada a la corteza, que ahí no es un cilindro.
        for x, y, z in arbol.puntos[-160:]:
            ex, ey = (float(q) for q in tronco.eje(z))
            r = float(np.atleast_1d(tronco.radio(np.array([math.atan2(y - ey, x - ex)]), z))[0])
            assert 0.6 < math.hypot(x - ex, y - ey) - r < 1.0


# --- El tensor ------------------------------------------------------------------------------------------
PUNTAS = [(0.0, 0.0), (1.0, 0.0), (4.7, -1.0), (8.5, -3.4), (8.5, 3.4)]   # grados: hacia abajo y de lado


def _punta(T, baja: float, lado: float) -> np.ndarray:
    a, b = math.radians(baja), math.radians(lado)
    return T.centro + T.largo * np.array([-math.cos(a) * math.cos(b), math.sin(b), -math.sin(a) * math.cos(b)])


@pytest.mark.parametrize("baja,lado", PUNTAS)
def test_el_tensor_sigue_a_la_cumbrera_y_sus_vueltas_no_se_mueven(comedor, baja, lado):
    T = u._tensor_comedor(comedor)
    quieto, punta = T.cuerda(), _punta(T, baja, lado)
    P = T.cuerda(punta)
    assert np.allclose(P[0], punta)                                  # su firme empieza donde llega la cumbrera
    assert _angulo(P[40] - P[0], T.centro - punta) < 1.0             # y apunta al árbol
    # El nudo gira entero, sin deformarse.
    n = 150
    d0 = np.linalg.norm(quieto[:n, None] - quieto[None, :n:10], axis=2)
    d1 = np.linalg.norm(P[:n, None] - P[None, :n:10], axis=2)
    assert np.abs(d0 - d1).max() < 0.15
    # Las vueltas al tronco, en su lugar: lo que está pegado a la corteza es lo mismo.
    pegado = lambda Q: Q[np.hypot(Q[:, 0] - T.tronco.cx, Q[:, 1] - T.tronco.cy) < T.rho + 0.02]   # noqa: E731
    d = cKDTree(pegado(quieto)).query(pegado(P))[0]
    assert np.quantile(d, 0.9) < 0.35 and np.linalg.norm(P[-1] - quieto[-1]) < 0.05
    # No se atraviesa ni se quiebra más que quieto.
    h = float(np.mean(np.linalg.norm(np.diff(P, axis=0), axis=1)))
    assert all(abs(i - j) * h <= 3.0 for i, j in cKDTree(P).query_pairs(0.93))

    def quiebre(Q):
        v = np.diff(Q, axis=0)
        v /= np.linalg.norm(v, axis=1)[:, None]
        return float(np.degrees(np.arccos(np.clip((v[1:] * v[:-1]).sum(axis=1), -1, 1))).max())
    assert quiebre(P) < quiebre(quieto) + 1.0


def test_el_tensor_quieto_es_el_de_siempre(comedor):
    T = u._tensor_comedor(comedor)
    assert np.array_equal(T.cuerda(), u.tensor_en_arbol(T.tronco, 237.0)) and np.allclose(T.cuerda(T.punta), T.cuerda())


# --- La cumbrera ----------------------------------------------------------------------------------------
def _parejos(P):
    return u._parejos(P, 400)


def test_desde_que_el_motor_la_mueve_la_cumbrera_es_la_suya(comedor):
    ap = _ap()
    T = u._tensor_comedor(comedor)
    C = u.Cumbrera(comedor, ap, T)
    for k in (DESDE, 200, VIENTO, VIENTO + 19, FIN):
        P, punta, b = C.en(k)
        motor = cuerda_en(ap, "cumbrera", k)
        fina = np.vstack([motor[i] + np.linspace(0, 1, 40)[:, None] * (motor[i + 1] - motor[i]) for i in range(len(motor) - 1)])
        assert cKDTree(fina).query(P[2:])[0].max() < 0.2
        assert np.linalg.norm(P[0] - ap["X"][k][0]) == pytest.approx(0.4, abs=0.02)   # empieza adentro de la cuerda
        assert np.allclose(P[-1], punta) and np.linalg.norm(punta - T.centro) == pytest.approx(T.largo)
        assert _angulo(P[-1] - P[-4], T.centro - punta) < 1.5                         # sin quiebre con el tensor
        assert np.linalg.norm(u.punto_en(P, b) - motor[NODO_B]) < 0.05                # y el prusik, en su nodo


def test_antes_del_motor_la_cumbrera_va_como_siempre_y_el_paso_no_se_nota(comedor):
    ap, quieto = _ap(), _ap(con_motor=False)
    T = u._tensor_comedor(comedor)
    C, Q = u.Cumbrera(comedor, ap, T), u.Cumbrera(comedor, quieto, T)
    for k in (0, 10, 20):                                                             # mientras se ata: lo de hoy
        (P, punta, _), (P0, punta0, _) = C.en(k), Q.en(k)
        assert punta is None and punta0 is None
        assert np.linalg.norm(_parejos(P) - _parejos(P0), axis=1).max() < 0.02
    antes = None
    for k in range(18, DESDE + 4):
        P, punta, b = C.en(k)
        ahora = np.vstack([_parejos(P), T.cuerda(punta)[:700:20], u.punto_en(P, b)[None]])
        if antes is not None:
            assert np.linalg.norm(ahora - antes, axis=1).max() < 2.0, k
        if k in (DESDE - 1, DESDE):                                                   # y al pasar al motor, ni eso
            assert antes is None or k == DESDE - 1 or np.linalg.norm(ahora - antes, axis=1).max() < 0.1
        antes = ahora


def test_sin_la_cumbrera_del_motor_todo_queda_como_hoy(comedor):
    ap = _ap(con_motor=False)
    T = u._tensor_comedor(comedor)
    C = u.Cumbrera(comedor, ap, T)
    for k in (0, 100, FIN):
        P, punta, b = C.en(k)
        assert punta is None and np.allclose(P[-1], T.punta)
        assert u.punto_en(P, b)[0] == pytest.approx(ESQUINA + u.PRUSIK_DIST, abs=0.5)


# --- Los prusiks y su anillo ----------------------------------------------------------------------------
def _prusiks(comedor, ap, k):
    P, _, b = u.Cumbrera(comedor, ap, u._tensor_comedor(comedor)).en(k)
    return dict(u.prusiks_cuadro(ap, k, ap["X"][k], (P, b))), P, b


def test_los_prusiks_aparecen_con_el_corte_al_toldo(comedor):
    """Gabriel, 30 nov: el anillo colgaba delante del nudo mientras se ataba y se tensaba."""
    ap = _ap()
    for k in (0, 25, DESDE - 1, DESDE, LONA - 1):
        assert _prusiks(comedor, ap, k)[0] == {}, k
    for k in (LONA, LONA + 1, 240, FIN):
        assert list(_prusiks(comedor, ap, k)[0]) == ["prusik-0", "prusik-2"], k
    # Y la cumbrera no da un salto en ese corte: es la del motor de un lado y del otro.
    C = u.Cumbrera(comedor, ap, u._tensor_comedor(comedor))
    P, Q = (_parejos(C.en(k)[0]) for k in (DESDE - 1, LONA))
    assert np.linalg.norm(P - Q, axis=1).max() < 1.0


@pytest.mark.parametrize("k", [LONA, 200, 240, FIN])
def test_cada_prusik_va_en_su_nodo(comedor, k):
    ap = _ap()
    ap["prusiks"]["a"] += 7                 # no donde caería por la distancia: en el nodo que dice el motor
    c, P, b = _prusiks(comedor, ap, k)
    for nombre, nodo in (("prusik-0", ap["X"][k][ap["prusiks"]["a"]]), ("prusik-2", u.punto_en(P, b))):
        vueltas = c[nombre][0][0][:len(u.prusik_apretado(nodo, (1.0, 0.0, 0.0), (0.0, 0.0, 1.0))["cuerda"])]
        assert abs(float(vueltas[:, 0].min() + vueltas[:, 0].max()) / 2 - nodo[0]) < 0.6, nombre
        assert np.linalg.norm(vueltas - nodo, axis=1).max() < 4.0


def test_antes_del_motor_el_prusik_de_b_va_en_el_mismo_punto_de_la_cuerda(comedor):
    ap = _ap()
    largo = lambda Q: float(np.linalg.norm(np.diff(Q, axis=0), axis=1).sum())   # noqa: E731
    motor = cuerda_en(ap, "cumbrera", DESDE)[:NODO_B + 1]
    C = u.Cumbrera(comedor, ap, u._tensor_comedor(comedor))
    P, _, b = C.en(DESDE - 1)
    assert largo(P[:int(b) + 1]) + (b - int(b)) * 0.4 - 0.4 == pytest.approx(largo(motor), abs=1.0)


def test_el_prusik_de_b_se_mueve_como_su_nodo_sin_saltos(comedor):
    # Con su punto redondeado al paso de la cumbrera (0,4 d), daba un salto de 0,4 d de un cuadro al siguiente.
    ap = _ap()
    C = u.Cumbrera(comedor, ap, u._tensor_comedor(comedor))
    P = np.array([u.punto_en(*C.en(k)[::2]) for k in range(VIENTO, VIENTO + 40)])
    nodo = np.array([cuerda_en(ap, "cumbrera", k)[NODO_B] for k in range(VIENTO, VIENTO + 40)])
    d2 = lambda Q: np.linalg.norm(np.diff(Q, 2, axis=0), axis=1).max()   # noqa: E731
    assert d2(P) < d2(nodo) + 0.02
    assert np.allclose(u.punto_en(np.eye(3), 1.25), [0.0, 0.75, 0.25]) and np.allclose(u.punto_en(np.eye(3), 2.0), [0, 0, 1])


def test_el_anillo_llega_con_la_esquina_y_no_vuelve_a_colgar():
    ap = _ap(corre=6.0)                     # con el viento, el ojal se aparta 6 d de la cumbrera
    v = [u.anillo_pasa(ap, k) for k in range(FIN + 1)]
    assert v[0] == 0.0 and v[240 - u.PASAR_ANILLO] == 0.0 and v[240] == 1.0 and v[-1] == 1.0
    assert all(b >= a for a, b in zip(v, v[1:])) and 0.4 < v[240 - u.PASAR_ANILLO // 2] < 0.6
    assert u.anillo_pasa({"fases": {}}, 5) == 0.0


def test_el_anillo_no_pasa_de_colgar_al_ojal_de_un_cuadro_al_siguiente(comedor):
    ap = _ap()
    largos = {"prusik-0": [], "prusik-2": []}
    antes = {}
    for k in range(240 - u.PASAR_ANILLO - 2, 244, 2):
        c, P, b = _prusiks(comedor, ap, k)
        for nombre, cuerdas in c.items():
            A = u._parejos(cuerdas[0][0], 700)
            assert np.allclose(A[0], A[-1])                                  # un anillo cerrado
            largos[nombre].append(float(np.linalg.norm(np.diff(A, axis=0), axis=1).sum()))
            if nombre in antes:
                assert np.linalg.norm(A - antes[nombre], axis=1).max() < 6.0, (nombre, k)     # en dos cuadros
            antes[nombre] = A
            eje = cKDTree(u.remuestrear(ap["X"][k] if nombre == "prusik-0" else P, 0.1))
            for q, _ in cuerdas:
                assert eje.query(q)[0].min() > 0.5 + u.CORDINO / 2 - 0.05, (nombre, k)
    # Es el mismo cordino: colgado y pasado por el ojal mide lo mismo, y por el aire, casi.
    for nombre, L in largos.items():
        assert L[-1] == pytest.approx(L[0], rel=0.03) and max(L) / min(L) < 1.06, (nombre, min(L), max(L))


def test_por_el_aire_el_anillo_sale_por_un_lado_y_no_atraviesa_la_cumbrera(comedor):
    ap = _ap()
    k = 240 - u.PASAR_ANILLO
    punta = lambda A: A[int(np.argmax(np.linalg.norm(A - A[0], axis=1)))]   # noqa: E731
    cuelga, pasa = (punta(_prusiks(comedor, ap, q)[0]["prusik-0"][0][0]) for q in (k, k + 45))
    nodo = ap["X"][k][ap["prusiks"]["a"]]
    assert cuelga[2] < nodo[2] - 30 and abs(cuelga[1] - nodo[1]) < 1.0       # cuelga
    assert pasa[1] > nodo[1] + 8 and pasa[0] > nodo[0] + 5                   # por +y, hacia el ojal


@pytest.mark.parametrize("corre", [0.0, 6.0, -6.0])
def test_con_el_viento_el_anillo_bordea_la_cumbrera_y_llega_al_ojal(comedor, corre):
    ap = _ap(corre=corre)
    for k in (VIENTO, VIENTO + 10, VIENTO + 19, VIENTO + 38, FIN):
        c, P, b = _prusiks(comedor, ap, k)
        tela = ap["deformables"]["toldo"]
        for nombre, cuerdas in c.items():
            G, _ = u.ojal_de(tela["pos"][k].astype(float), tela["ojales"][int(nombre[-1])])
            A = u.remuestrear(cuerdas[0][0], 0.1)
            assert cKDTree(A).query(G)[0] < 1.6, (nombre, k)                 # pasa por el ojal
            eje = cKDTree(u.remuestrear(ap["X"][k] if nombre == "prusik-0" else P, 0.1))
            for q, _ in cuerdas:
                assert eje.query(q)[0].min() > 0.5 + u.CORDINO / 2 - 0.08, (nombre, k)


def test_lo_que_entra_en_la_cuerda_sale_por_su_lado():
    C = np.column_stack([np.linspace(0, 10, 11), np.zeros(11), np.zeros(11)])
    P = np.array([[3.3, 0.2, 0.0], [5.0, 0.0, 0.7], [7.4, -2.0, 0.0]])
    Q = u._afuera(P, C, 0.4)
    assert np.allclose(Q, [[3.3, 0.9, 0.0], [5.0, 0.0, 0.9], [7.4, -2.0, 0.0]])
    assert np.allclose(u._cerca(P, C), [[3.3, 0, 0], [5.0, 0, 0], [7.4, 0, 0]])


# --- La puntita de la lona -----------------------------------------------------------------------------
def _lona_parada(n: int = 45) -> dict:
    """Una lona de n × n como la del motor: tirante y en dos aguas sobre su diagonal, con las puntitas de las
    cuatro esquinas paradas, como las deja el tirón del anillo en el ojal, y la franja del borde parada con ellas."""
    c = 375.0
    b = u.OJAL_BORDE / c
    g = np.concatenate([[0.0], np.linspace(b, 1 - b, n - 2), [1.0]])
    uv = np.array([(a, q) for q in g for a in g])
    P = np.column_stack([(uv[:, 0] + uv[:, 1] - 1) * c / math.sqrt(2), (uv[:, 1] - uv[:, 0]) * c / math.sqrt(2) * 0.9,
                         240.0 - 0.4 * np.abs(uv[:, 1] - uv[:, 0]) * c / math.sqrt(2)])
    derecha = P.reshape(n, n, 3).copy()
    G = derecha.copy()
    for ci, cj, si, sj in ((0, 0, 1, 1), (n - 1, 0, -1, 1), (n - 1, n - 1, -1, -1), (0, n - 1, 1, -1)):
        for a in range(9):
            f, adentro = 1 - a / 9, max(a, 1)       # parada: sobre su vecina de adentro, 3,5 d más arriba
            for e, q in (((cj, ci + si * a), (cj + sj, ci + si * adentro)), ((cj + sj * a, ci), (cj + sj * adentro, ci + si))):
                G[e] = (1 - f) * derecha[e] + f * (derecha[q] + [0.0, 0.0, 3.5])
    v = lambda i, j: j * n + i   # noqa: E731
    ojales = [[v(i, j), v(i - 1, j), v(i, j - 1), v(i + 1, j), v(i, j + 1)] for i, j in ((1, 1), (n - 2, 1), (n - 2, n - 2), (1, n - 2))]
    return {"pos": np.array([G.reshape(-1, 3)], np.float32), "uv": uv.tolist(), "ojales": ojales, "derecha": derecha, "n": n}


def test_la_puntita_de_la_lona_sigue_la_tela_hacia_afuera_del_ojal():
    """Gabriel, 30 nov: en el motor se para más allá del ojal, y el aro de latón se veía suelto."""
    tela = _lona_parada()
    n, D = tela["n"], tela["derecha"].reshape(-1, 3)
    P0 = tela["pos"][0].astype(float)
    P = u.lona_en({"deformables": {"toldo": tela}}, 0)
    assert np.array_equal(tela["pos"][0].astype(float), P0)                     # la pieza no cambia
    for k, (o, izq, abajo, der, arriba) in enumerate(tela["ojales"]):
        i, j = o % n, o // n
        ci, cj = (0 if i == 1 else n - 1), (0 if j == 1 else n - 1)
        punta = cj * n + ci
        assert np.linalg.norm(P0[punta] - D[punta]) > 2.5                       # el motor la dejó parada
        assert np.linalg.norm(P[punta] - D[punta]) < 0.1                        # y vuelve a su plano
        # Las dos vecinas también, y el ojal, su lugar.
        for e in (cj * n + i, j * n + ci):
            assert np.linalg.norm(P[e] - D[e]) < 0.5 < np.linalg.norm(P0[e] - D[e])
        assert np.array_equal(P[o], P0[o])
        # El aro queda acostado sobre la tela: su normal es la de la lona.
        N = u.ojal_de(P, tela["ojales"][k])[1]
        assert abs(N[2]) > 0.9
    # Más allá de las puntitas solo cambia la franja del borde, y cada vez menos.
    cambia = np.linalg.norm(P - P0, axis=1).reshape(n, n)
    assert cambia[1:-1, 1:-1].max() == 0.0 and cambia[0, u.BORDE_LISO + 2:n // 2].max() == 0.0
    franja = cambia[0, 2:u.BORDE_LISO + 1]
    assert franja[0] > franja[-1] and franja[-1] < 0.3
    # Sin ser cuadrada, o con pocas celdas (los cuadros de mentira), queda como viene.
    chica = {"pos": np.zeros((1, 25, 3), np.float32), "uv": [(0.0, 0.0)] * 25, "ojales": [[6, 5, 1, 7, 11]]}
    assert np.array_equal(u.lona_en({"deformables": {"toldo": chica}}, 0), np.zeros((25, 3)))


def _sobre(P: np.ndarray, n: int, X: np.ndarray) -> np.ndarray:
    """Lo que hay de cada punto de una cuerda a la lona que tiene encima, de arriba abajo; nan si sale de la lona."""
    v = lambda i, j: j * n + i   # noqa: E731
    T = np.array([t for j in range(n - 1) for i in range(n - 1)
                  for t in ((v(i, j), v(i + 1, j), v(i + 1, j + 1)), (v(i, j), v(i + 1, j + 1), v(i, j + 1)))])
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    e, f = (b - a)[:, :2], (c - a)[:, :2]
    det = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]
    out = []
    for x in X:
        q = x[:2] - a[:, :2]
        s, t = (q[:, 0] * f[:, 1] - q[:, 1] * f[:, 0]) / det, (e[:, 0] * q[:, 1] - e[:, 1] * q[:, 0]) / det
        ok = (s >= -1e-9) & (t >= -1e-9) & (s + t <= 1 + 1e-9)
        z = (a[:, 2] + s * (b - a)[:, 2] + t * (c - a)[:, 2])[ok]
        out.append(z.max() - x[2] if len(z) else np.nan)
    return np.array(out)


def _con_cuerda(tela: dict, signo: int, aparta: float = 4.0, desde: float = 258.0, sube: float = 0.2) -> tuple[dict, np.ndarray]:
    """La pieza con su cuerda 0,7 d por debajo de la tela, a `aparta` de la diagonal, y que sube hacia la punta: en A
    (signo −1), la del nudo; en B, la cumbrera."""
    x = np.linspace(225.0, 285.0, 151)
    z = 240.0 - 0.4 * aparta / 0.9 - 0.7 + sube * np.maximum(x - desde, 0.0)
    X = np.column_stack([signo * x, np.full_like(x, -aparta), z])
    ap = {"deformables": {"toldo": tela}, "X": [X if signo < 0 else np.full((2, 3), 999.0)]}
    if signo > 0:
        ap["cuerdas"] = {"cumbrera": {"desde": 0, "pos": X[None]}}
    return ap, X


@pytest.mark.parametrize("signo", [-1, 1])
def test_la_cuerda_no_atraviesa_la_orilla_de_la_lona(signo):
    """Los cuadros clave, 30 nov: con el viento la esquina se corre de lado y la cuerda sale por la franja del borde.
    Derecha, la franja la dejaba pasar por encima: la orilla sube lo justo. En A, la cuerda del nudo; en B, la cumbrera."""
    tela = _lona_parada()
    n = tela["n"]
    ap, X = _con_cuerda(tela, signo)
    sin, con = u.lona_en(ap, 0, monta=False), u.lona_en(ap, 0)
    antes, ahora = _sobre(sin, n, X), _sobre(con, n, X)
    tapados = ~np.isnan(ahora)
    assert tapados.sum() > 60 and np.nanmin(antes) < 0.3                        # la atravesaba
    assert ahora[tapados].min() > 0.6                                           # y ya no
    # Sube la orilla de esa esquina, menos de 2 d y por donde pasa la cuerda, y nada más: ni el ojal, ni la tela,
    # ni las otras esquinas, ni la puntita, que se queda en la tela.
    cambia = np.linalg.norm(con - sin, axis=1).reshape(n, n)
    esquina = cambia[:n // 2, :n // 2] if signo < 0 else cambia[n // 2:, n // 2:][::-1, ::-1]
    orilla, otra = (esquina[0], esquina[:, 0]) if signo < 0 else (esquina[:, 0], esquina[0])
    assert 0.2 < orilla.max() < u.MONTA_TOPE and cambia[1:-1, 1:-1].max() == 0.0
    assert int(np.argmax(orilla)) in (1, 2) and orilla[4:].max() < 0.05 and otra[1:].max() == 0.0
    assert orilla[0] < 0.2 and (cambia > 0).sum() == (esquina > 0).sum()
    assert (con - sin)[:, 2].min() >= 0.0                                       # hacia arriba
    # Si la cuerda pasa por encima de la lona, o lejos, la orilla se queda.
    for lejos in ([0.0, 0.0, 12.0], [0.0, 0.0, -6.0], [0.0, -60.0, 0.0]):
        q = {**ap, "X": [X + lejos]} if signo < 0 else {**ap, "cuerdas": {"cumbrera": {"desde": 0, "pos": X[None] + lejos}}}
        assert np.array_equal(u.lona_en(q, 0), sin)


@pytest.mark.parametrize("signo", [-1, 1])
def test_sin_viento_la_cuerda_sale_por_la_puntita_y_la_puntita_sube(signo):
    tela = _lona_parada()
    n = tela["n"]
    ap, X = _con_cuerda(tela, signo, aparta=0.3, desde=261.0, sube=0.15)
    sin, con = u.lona_en(ap, 0, monta=False), u.lona_en(ap, 0)
    antes, ahora = _sobre(sin, n, X), _sobre(con, n, X)
    assert np.nanmin(antes) < 0.3 and np.nanmin(ahora) > 0.6
    punta = 0 if signo < 0 else n * n - 1
    assert 0.2 < (con - sin)[punta, 2] < u.MONTA_TOPE


def test_el_aro_no_se_inclina_cuando_la_orilla_sube():
    tela = _lona_parada()
    ap, _ = _con_cuerda(tela, -1)
    sin, con = u.lona_en(ap, 0, monta=False), u.lona_en(ap, 0)
    derecho, inclinado = u.ojal_de(sin, tela["ojales"][0]), u.ojal_de(con, tela["ojales"][0])
    pos, nor = u.ojales_en(ap, 0)[0]
    assert np.array_equal(pos, derecho[0]) and np.allclose(nor, derecho[1])
    assert math.degrees(math.acos(min(abs(float(derecho[1] @ inclinado[1])), 1.0))) > 2.0


def test_lo_menos_es_lo_justo():
    """Con una sola condición, el más chico la cumple exacta; las que ya se cumplen no mueven nada."""
    A = np.array([[0.5, 0.5, 0.0], [0.0, 0.2, 0.8]])
    assert np.allclose(u._lo_menos(A[:1], np.array([0.5])), [0.5, 0.5, 0.0])
    assert np.array_equal(u._lo_menos(A, np.array([-0.1, 0.0])), np.zeros(3))
    h = u._lo_menos(A, np.array([0.5, 0.3]))
    assert (A @ h >= np.array([0.5, 0.3]) - 1e-3).all()
    # Ninguno más chico la cumple: el de los mínimos cuadrados con las dos condiciones exactas.
    assert np.allclose(h, A.T @ np.linalg.solve(A @ A.T, [0.5, 0.3]), atol=2e-3)
    assert np.array_equal(u._lo_menos(np.zeros((0, 3)), np.zeros(0)), np.zeros(3))


def _lona_que_sube(ap: dict) -> None:
    """Pone en el último cuadro la lona de puntitas paradas, con la cuerda del nudo debajo y subiendo hacia la punta."""
    tela = _lona_parada()
    _, X = _con_cuerda(tela, -1, aparta=0.3, desde=261.0, sube=0.15)
    x = ap["X"][FIN]
    z = np.interp(-x[:, 0], -X[:, 0], X[:, 2], left=np.nan, right=np.nan)
    baja = float(np.interp(230.0, -X[:, 0], X[:, 2]) - x[np.argmin(np.abs(x[:, 0] + 230.0)), 2])
    ap["X"] = ap["X"].copy()
    ap["X"][FIN, :, 2] = np.where(np.isnan(z), x[:, 2], z - baja)
    ap["X"][FIN, :, 1] = -0.3
    pos = np.repeat(tela["pos"], FIN + 1, axis=0)
    pos[:, :, 2] -= baja
    ap["deformables"]["toldo"] = {"pos": pos, "uv": tela["uv"], "ojales": tela["ojales"], "idx": [(0, 1, 46)]}


def test_el_anillo_pasa_por_encima_de_la_puntita(comedor):
    """Los dos tramos del anillo, entre el prusik y el ojal, quedan sobre la orilla que sube: si no, la atraviesan."""
    ap = _ap()
    _lona_que_sube(ap)
    P, G, N = u.lona_en(ap, FIN), *u.ojales_en(ap, FIN)[0]
    N = N if N[2] > 0 else -N
    assert (P - u.lona_en(ap, FIN, monta=False))[0, 2] > 0.2                    # la puntita subió
    O = G + [-30.0, 0.0, -0.5]
    pr = u.prusik_apretado(O, np.array([1.0, 0.0, 0.0]), (0.0, 0.0, 1.0))
    E, NE = u._borde_del_ojal(P, np.asarray(ap["deformables"]["toldo"]["uv"]), (u.OJAL_BORDE / 375.0,) * 2, (0.0, 0.0))
    alto = lambda X, n: u._alto_de_la_punta(P, X, n, True)   # noqa: E731
    sobre = {}
    for nombre, tela in (("sin", None), ("con", alto)):
        C, _, _ = u._anillo_al_ojal(pr, G, N, E, NE, tela)
        a = alto(C, N)
        # Los tramos llegan del prusik; la vuelta rodea el borde y pasa por debajo de la tela.
        k = np.arange(len(C))
        tramos = (a > -1e8) & ((k < np.argmax(C[:, 0] > G[0] - 2.5)) | (k > len(C) - 1 - np.argmax(C[::-1, 0] > G[0] - 2.5)))
        assert tramos.sum() > 8
        sobre[nombre] = float((C @ N - a)[tramos].min())
        assert np.linalg.norm(np.diff(C, axis=0), axis=1).max() < 1.0           # sin saltos: la vuelta empieza donde terminan
    assert sobre["sin"] < u.CORDINO / 2 < u.CORDINO / 2 + 0.05 < sobre["con"]


def test_los_cuadros_llevan_el_aro_derecho_y_el_anillo_sobre_la_puntita(comedor, mallas, tmp_path, monkeypatch):
    ap = _ap()
    _lona_que_sube(ap)
    veces = []
    original = u._anillo_al_ojal
    monkeypatch.setattr(u, "_anillo_al_ojal", lambda *a: (veces.append(a[5]), original(*a))[1])
    (t,) = u.preparar_cuadros(comedor, ap, [(FIN, "", "")], tmp_path)["trabajos"]
    P = u.lona_en(ap, FIN)
    assert np.allclose(np.load(t["toldo"]), P, atol=1e-3)
    for o, (G, N), ind in zip(t["ojales"], u.ojales_en(ap, FIN), ap["deformables"]["toldo"]["ojales"]):
        assert np.allclose(o["pos"], G) and np.allclose(o["nor"], N)
    inclinado = u.ojal_de(P, ap["deformables"]["toldo"]["ojales"][0])[1]
    assert not np.allclose(t["ojales"][0]["nor"], inclinado, atol=0.005)
    # El de A mira su puntita, y el de B, la suya.
    N = np.array([0.0, 0.0, 1.0])
    for alto, punta, otra in zip(veces, (0, len(P) - 1), (len(P) - 1, 0)):
        Q = np.array([0.5 * (P[punta] + u.ojales_en(ap, FIN)[0 if punta == 0 else 2][0])])
        assert alto(Q, N)[0] > -1e8 and alto(P[[otra]] * 0.999, N)[0] < -1e8
    assert len(veces) == 2


def test_por_encima_sube_sin_quiebres():
    P = np.column_stack([np.linspace(0, 20, 201), np.zeros(201), np.zeros(201)])
    alto = np.where(np.abs(P[:, 0] - 10.0) < 1.0, 0.5, -1e9)
    N = np.array([0.0, 0.0, 1.0])
    Q = u._por_encima(P, alto, N, 0.3)
    assert np.allclose(Q[:, :2], P[:, :2]) and Q[np.abs(P[:, 0] - 10.0) < 1.0, 2] == pytest.approx(0.8)
    assert Q[np.abs(P[:, 0] - 10.0) > 4.1, 2].max() == 0.0
    assert np.abs(np.diff(Q[:, 2], 2)).max() < 0.01
    assert np.array_equal(u._por_encima(P, np.full(201, -1e9), N, 0.3), P)


def test_lo_que_se_dibuja_es_la_lona_con_sus_puntitas_derechas(comedor, mallas, tmp_path):
    ap = _ap()
    tela = _lona_parada()
    ap["deformables"]["toldo"] = {"pos": np.repeat(tela["pos"], FIN + 1, axis=0), "uv": tela["uv"], "ojales": tela["ojales"],
                                  "idx": [(0, 1, 46)]}
    cuad = u.preparar_cuadros(comedor, ap, [(FIN, "", "")], tmp_path)
    (t,) = cuad["trabajos"]
    P = u.lona_en(ap, FIN)
    assert np.allclose(np.load(t["toldo"]), P, atol=1e-3)
    for k, o in enumerate(t["ojales"]):
        G, N = u.ojales_en(ap, FIN)[k]
        assert np.allclose(o["pos"], G) and np.allclose(o["nor"], N)


# --- Los cuadros ----------------------------------------------------------------------------------------
@pytest.fixture()
def mallas(monkeypatch):
    """Las curvas de las que saldrían las mallas, por nombre, sin hacer la trenza."""
    hechas = {}

    def malla(nombre, P, carpeta, *a, **kw):
        hechas[nombre] = (np.asarray(P, float), kw)
        return {"nombre": nombre, "malla": str(carpeta / f"{nombre}.npz"), "estilo": "real"}
    from nudos import blender
    monkeypatch.setattr(u, "malla_cuerda", malla)
    monkeypatch.setattr(blender, "malla_trenza", lambda X, **kw: np.asarray(X, float))
    monkeypatch.setattr(blender, "guardar_trenza", lambda m, ruta: hechas.__setitem__(ruta.stem, (m, {})))
    return hechas


def test_los_cuadros_llevan_la_cumbrera_el_tensor_y_los_lados_del_motor(comedor, mallas, tmp_path):
    ap = _ap()
    cuad = u.preparar_cuadros(comedor, ap, [(5, "", ""), (8, "", ""), (DESDE + 5, "", ""), (300, "", "")], tmp_path)
    nombres = [[c["nombre"] for c in t["cuerdas"]] for t in cuad["trabajos"]]
    assert [any(n.startswith("prusik-") for n in ns) for ns in nombres] == [False, False, False, True]
    # Quieto, un solo tensor para todos los cuadros; cuando la sigue, el de cada uno.
    assert [[n for n in ns if n.startswith("tensor")] for ns in nombres] == [["tensor"], ["tensor"], ["tensor-00055"], ["tensor-00300"]]
    assert [any(n.startswith("viento-") for n in ns) for ns in nombres] == [False, False, False, True]
    assert np.allclose(mallas["cumbrera-00300"][0][-1], mallas["tensor-00300"][0][0])
    for nombre, lado in (("viento-poste-00300", "lado-poste"), ("viento-arbol-00300", "lado-arbol")):
        assert cKDTree(mallas[nombre][0]).query(cuerda_en(ap, lado, 300))[0].max() < 0.2
        assert mallas[nombre][1] == u.POR_CUADRO
    # Los nombres son los que espera render/blender/utileria.py: sin el cuadro, son el mismo objeto.
    assert all(len(set(ns)) == len(ns) for ns in nombres)
    clave = lambda n: n.rsplit("-", 1)[0] if n[-5:].isdigit() else n   # noqa: E731
    assert {clave(n) for n in nombres[0]} == {"cuerda", "cumbrera", "tensor"}
    assert {clave(n) for n in nombres[3]} == {"cuerda", "cumbrera", "tensor", "viento-poste", "viento-arbol",
                                              *(f"prusik-{j}-{i}" for j in (0, 2) for i in range(3))}


def test_sin_las_cuerdas_del_motor_los_lados_van_quietos(comedor, mallas, tmp_path):
    cuad = u.preparar_cuadros(comedor, _ap(con_motor=False), [(300, "", "")], tmp_path)
    ns = [c["nombre"] for c in cuad["trabajos"][0]["cuerdas"]]
    assert "tensor" in ns and {"viento-poste-00300", "viento-arbol-00300"} <= set(ns)


def test_el_lugar_de_los_cuadros_no_trae_el_tensor_dos_veces(comedor, mallas, tmp_path, monkeypatch):
    from nudos import recursos
    monkeypatch.setattr(recursos, "registro", lambda: {})
    monkeypatch.setattr(u, "aspecto_de", lambda l: {})
    datos = u.preparar(comedor, tmp_path, dinamico=True, slug="as-de-guia")
    assert not any(c["nombre"].startswith("tensor") for c in datos["cuerdas"])
