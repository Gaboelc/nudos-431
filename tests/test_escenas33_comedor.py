"""Las escenas de los 33 en el comedor (nudos/escenas33/comedor.py y cumbrera.py). Sin el motor: con los cuadros guardados del
atado del tensor, del de la media llave (los dos cotes) y del as de guía, y una cumbrera de mentira que se tensa. Sin esos cuadros, las que los piden se saltan."""
import math
from pathlib import Path

import numpy as np
import pytest

from nudos import lugares as L
from nudos.escenas33 import comedor as CO, cumbrera as K, puesto as P

CUADROS = Path("D:/nudos/cuadros")
LLAVE = "media-llave-y-dos-cotes"


def _hay(slug: str) -> bool:
    return (CUADROS / slug).is_dir()


# --------------------------------------------------------------------------
# Las piezas
# --------------------------------------------------------------------------
@pytest.mark.parametrize("largo", [95.0, 110.0, 200.0, 300.0])
def test_la_cuerda_floja_mide_lo_suyo_y_no_se_dobla_en_pico(largo):
    A, B = np.array([415.0, 20.0, 235.0]), np.array([324.0, 2.0, 215.0])
    C = K.catenaria(A, B, largo)
    assert np.allclose(C[0], A) and np.allclose(C[-1], B)
    assert P.largo(C) == pytest.approx(max(largo, np.linalg.norm(B - A)), rel=0.02)
    junta = K.catenaria(A, A + [-8.0, 0.0, -9.0], largo)
    assert P.largo(junta) == pytest.approx(largo, rel=0.02)
    assert P.quiebre(P.remuestrear(junta, 0.3))[0] < 15.0


def test_el_nudo_queda_en_la_linea_con_la_cara_hacia_la_camara():
    p, c, X0 = np.array([298.0, -2.0, 216.0]), np.array([414.9, 0.0, 237.0]), np.array([-3.0, 30.0, 0.5])
    R, o = K.marco(p, c, X0)
    assert np.allclose(R @ R.T, np.eye(3)) and np.linalg.det(R) == pytest.approx(1.0)      # un giro, nunca un espejo
    polea = (np.asarray(K.POLEA) - X0) @ R.T + o
    assert np.linalg.norm(np.cross(polea - p, c - p)) / np.linalg.norm(c - p) < 1e-6        # en la línea de la cumbrera
    assert R[:, 2] @ K.CAMARA > 0.95


def test_redondear_no_toca_el_nudo():
    C = np.vstack([np.column_stack([np.arange(0, 20, K.H), np.zeros(100), np.zeros(100)]),
                   np.column_stack([np.full(100, 20.0), np.arange(0, 20, K.H), np.zeros(100)])])
    Q = K.redondeada(C, [(0, 40)])
    assert np.allclose(Q[:41], C[:41]) and P.quiebre(C)[0] > 80.0 and P.quiebre(Q)[0] < 10.0


def test_la_pieza_lleva_la_lona():
    e = CO.ConToldo([np.zeros((3, 3))], {"viento": (0, 0)}, [], {}, deformables={"toldo": {"pos": [1]}})
    assert e.pieza("cumbrera-tensa")["deformables"] == {"toldo": {"pos": [1]}}


# --------------------------------------------------------------------------
# El tensor
# --------------------------------------------------------------------------
@pytest.fixture(scope="module")
def tensor():
    """La escena, con la cumbrera de mentira: la del as de guía, que baja lo que cede sin el motor."""
    if not (_hay("tensor") and _hay("as-de-guia") and _hay(LLAVE)):
        pytest.skip("faltan los cuadros guardados")
    from nudos.escenas33.al_dia import guardados
    ap = CO.piloto()
    Xs, fases, fallas = P.seguidos(guardados(CUADROS / "tensor"), 6, 0.2)
    k = CO.antes_del_viento(ap)
    ap["fases"]["viento"] = (k, k + 60)                     # 1 s de viento basta
    Q = CO.cuerda(ap, "cumbrera", [k])[0].astype(float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    n = K._q(K.TENSA_S)
    w = 1.0 - P.suave(np.arange(n + 1) / n)
    baja = 36.0 * 4 * (s / s[-1]) * (1 - s / s[-1])
    quieto = lambda q: [CO.cuerda(ap, q, [k])[0]] * (n + 1)     # noqa: E731
    t = K.Tensada([Q - np.outer(baja * v, [0, 0, 1.0]) for v in w], quieto("nudo-a"), [ap["deformables"]["toldo"]["pos"][k]] * (n + 1),
                  {q: quieto(q) for q in CO.LADOS}, list(K.CEDE * w), [], {})
    Ls, fl, _ = P.seguidos(guardados(CUADROS / LLAVE), 5, 0.2)
    return K.armar(Xs, fases, fallas, ap, t, L.lugar("comedor").objeto("arbol-b").datos, K.Cotes(Ls, fl))


def test_el_tensor_tiene_las_fases_que_piden_sus_planos(tensor):
    assert list(tensor.fases) == ["paso 1", "paso 2", "paso 3", "paso 4", "paso 5", "paso 6", "viento"]
    fines = list(tensor.fases.values())
    assert all(a[1] == b[0] for a, b in zip(fines, fines[1:])) and fines[-1][1] == len(tensor.X) - 1


def test_el_tensor_no_tiene_fallas(tensor):
    assert not tensor.fallas, tensor.fallas


def test_el_chicote_mide_lo_mismo_y_no_baja_de_la_tierra(tensor):
    largos = [P.largo(X) for X in tensor.X[::20]]
    assert max(largos) - min(largos) < 0.02 * max(largos)
    assert min(X[:, 2].min() for X in tensor.X[::20]) > -1.0


def test_la_cumbrera_termina_donde_empieza_el_tensor_y_solo_sube_en_el_paso_6(tensor):
    C = tensor.cuerdas["cumbrera"]["pos"]
    assert max(np.linalg.norm(C[k][-1] - tensor.X[k][0]) for k in range(0, len(tensor.X), 20)) < 0.05
    a, b = tensor.fases["paso 6"]
    assert np.array_equal(C[0], C[a]) and C[b][len(C[b]) // 2, 2] - C[a][len(C[a]) // 2, 2] > 20.0


def test_el_seno_viene_hacia_el_arbol_al_tirar(tensor):
    """Con el chicote por el seno se tensa el firme: la cuerda que ya está hecha corre hacia el árbol."""
    a, b = tensor.fases["paso 6"]
    assert 3.0 < tensor.X[b][0][0] - tensor.X[a][0][0] < K.CEDE + 1.0                  # el firme, un punto de la cumbrera
    assert tensor.medidas["corre"] > 20.0


def test_el_chicote_rodea_el_arbol_por_fuera(tensor):
    o = tensor.datos["arbol"]
    cerca = min(np.linalg.norm(X[:, :2] - o["en"], axis=1).min() for X in tensor.X[::10])
    assert o["r"] + 0.3 < cerca < o["r"] + 0.8
    X = tensor.X[-1]
    v = X[np.linalg.norm(X[:, :2] - o["en"], axis=1) < o["r"] + 1.0][:, :2] - o["en"]
    giro = np.abs(np.diff(np.unwrap(np.arctan2(v[:, 1], v[:, 0])))).sum()
    assert giro > math.radians(180 + 500)                   # media vuelta y, después del seno, vuelta y media


def test_la_mano_no_da_saltos(tensor):
    """De un cuadro al siguiente, ningún nodo corre más que una mano: 6 d (3 m/s), y 9 al enrollar, con la punta a 1,2 m del
    tronco. Menos lo que queda acostado en la tierra, que gira con la mano y no se ve en ninguna toma."""
    X = np.stack(tensor.X)
    v = np.linalg.norm(np.diff(X, axis=0), axis=2) * (X[1:, :, 2] > 8.0)
    a, b = tensor.fases["paso 6"]
    assert np.delete(v, np.s_[a:b], axis=0).max() < 6.0 and v[a:b].max() < 9.0


def test_la_punta_pasa_por_encima_de_las_lineas(tensor):
    """Al enrollar, la cuerda no atraviesa ninguna otra: la mano lleva la punta por encima."""
    from scipy.spatial import cKDTree
    a, b = tensor.fases["paso 6"]
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(tensor.X[b], axis=0), axis=1))]
    for k in range(a, b + 1, 2):
        X = tensor.X[k][::2]
        i, j = cKDTree(X).query_pairs(0.8, output_type="ndarray").T
        lejos = (np.abs(s[::2][i] - s[::2][j]) > 3.5) & (X[i][:, 2] > 1.5)
        assert not lejos.any(), (k, X[i[lejos][0]])


# Los dos cotes con que se asegura (Gabriel, 24 dic: «Sí, con los cotes»).
def _junto_a_la_linea(X, o) -> np.ndarray:
    """El chicote desde que deja el tronco: a lo largo de la cuerda que vuelve al seno (desde el tronco), hacia arriba de ella y
    hacia la cámara. La línea es la de esa cuerda, a 30 d del tronco."""
    X = np.asarray(X, float)
    pega = np.linalg.norm(X[:, :2] - o["en"], axis=1) < o["r"] + 0.7
    fin = int(np.flatnonzero(pega)[-1])
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    deja = int(np.flatnonzero(pega & (s < 320.0))[-1])          # la que vuelve al seno: la primera que deja el tronco
    a, b = (X[int(np.argmin(np.abs(s - s[deja] - q)))] for q in (2.0, 70.0))
    w = (b - a) / np.linalg.norm(b - a)
    arriba = K._u(K.Z - (K.Z @ w) * w)
    fuera = np.cross(arriba, w)
    return (X[fin:] - a) @ np.column_stack([w, arriba, fuera * np.sign(fuera @ K.CAMARA)])


def test_termina_con_dos_cotes_iguales_y_apretados(tensor):
    """Como los pide la ficha: cada uno pasa por encima de la cuerda y vuelve por debajo, los dos hacia el mismo lado."""
    C = P.remuestrear(_junto_a_la_linea(tensor.X[tensor.fases["paso 6"][1]], tensor.datos["arbol"]), 0.1)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    i = np.flatnonzero(np.diff(np.sign(C[:, 1])))
    i = i[np.linalg.norm(C[i, 1:], axis=1) < 2.0]               # las veces que cruza la cuerda
    assert len(i) <= 5                                          # la quinta, si está cerca, es la punta, que cuelga por delante
    i = i[:4]
    assert [("baja" if C[k + 1, 1] < C[k, 1] else "sube", "encima" if C[k, 2] > 0 else "debajo") for k in i] == [
        ("baja", "encima"), ("sube", "debajo")] * 2
    ata = C[i[0]:i[-1] + 1]
    r = np.linalg.norm(ata[:, 1:], axis=1)
    assert 0.8 < r.min() and r.max() < 2.6                      # pegados a la cuerda, sin entrar en ella
    assert np.ptp(ata[:, 0]) < 6.0 and ata[0, 0] > 30.0         # y juntos
    assert 12.0 < s[-1] - s[i[-1]] < 32.0                       # la punta, un palmo
    # Del árbol a los cotes el chicote va derecho: no queda flojo.
    va = C[:i[0] - 60]                                          # hasta 6 d antes, donde ya empieza a rodearla
    assert P.largo(va) - np.linalg.norm(va[-1] - va[0]) < 1.0


def test_mientras_hace_los_cotes_nada_se_afloja_ni_se_tensa(tensor):
    a, b = tensor.fases["paso 6"]
    a += K._q(K.TENSA_S) + K._q(K.ENROLLA_S)
    X = np.stack([np.asarray(x, float) for x in tensor.X[a:b + 1]])
    o = tensor.datos["arbol"]
    fin = int(np.flatnonzero(np.linalg.norm(X[0][:, :2] - o["en"], axis=1) < o["r"] + 0.7)[-1])
    mueve = np.linalg.norm(X - X[0], axis=2).max(axis=0)
    assert mueve[:fin - 10].max() < 0.15                        # el nudo, las líneas y las vueltas: solo se mueve el chicote
    C = tensor.cuerdas["cumbrera"]["pos"]
    assert np.array_equal(C[a], C[b]) and not P.sin_tensar("cumbrera", C, a)
    # Y con el viento, los cotes van con la cuerda y no se corren por ella.
    antes, despues = (_junto_a_la_linea(tensor.X[k], o) for k in (b, len(tensor.X) - 1))
    assert np.linalg.norm(antes[20:] - despues[20:len(antes)], axis=1).max() < 0.5
