"""La «En la práctica» del prusik (nudos/escenas33/esquina.py): la esquina del toldo en la cumbrera. Sin el motor: con el atado
guardado y el toldo del as de guía. Sin ellos, las que los piden se saltan."""
from pathlib import Path

import numpy as np
import pytest
from scipy.spatial import cKDTree

from nudos import lugares as L, planos as PL, utileria as U
from nudos.escenas33 import comedor as Co, esquina as S, puesto as P

CUADROS = Path("D:/nudos/cuadros/prusik")
CADA = 40


@pytest.fixture(scope="module")
def piloto():
    try:
        return Co.piloto()
    except (FileNotFoundError, RuntimeError) as e:
        pytest.skip(f"falta el toldo del as de guía: {e}")


@pytest.fixture(scope="module")
def forma():
    from nudos.dos_cuerdas_dibujo import forma_del_pescador
    return forma_del_pescador(0.2, 0.5)


@pytest.fixture(scope="module")
def atado():
    if not CUADROS.is_dir():
        pytest.skip("falta el atado guardado")
    from nudos.escenas33.al_dia import guardados
    return P.seguidos_creciendo(guardados(CUADROS), 4, 0.2)


@pytest.fixture(scope="module")
def esquina(atado, forma, piloto):
    """La escena con uno de cada 10 cuadros del viento, que es lo que tarda: los prusiks de los otros son los de ese."""
    de_verdad, hechos = U.prusiks_cuadro, {}

    def uno_de_diez(ap, k, X, cumbrera):
        j = k - k % 10
        if j not in hechos:
            hechos[j] = de_verdad(ap, j, np.asarray(ap["X"][j], float),
                                  (Co.cuerda(ap, "cumbrera", [j])[0].astype(float), cumbrera[1]))
        return hechos[j]
    with pytest.MonkeyPatch.context() as m:
        m.setattr(U, "prusiks_cuadro", uno_de_diez)
        return S.armar(*atado, piloto, forma)


def _anillo(e, k):
    return np.asarray(e.cuerdas["anillo"]["pos"][k], float)


def _eje(e, k):
    """El eje de la cuerda del as de guía, que es la cumbrera, con un punto cada 0,05 d."""
    X = np.asarray(e.X[k], float)
    return P.remuestrear(X, 0.05)


def _en_la_cumbrera(e, k):
    """Por dónde va el prusik: el nodo de la cumbrera más cerca del medio de sus vueltas."""
    X, A = np.asarray(e.X[k], float), _anillo(e, k)
    d, _ = cKDTree(_eje(e, k)).query(A)
    c = A[d < 0.95]
    c = 0.5 * (c.min(axis=0) + c.max(axis=0))
    return int(np.argmin(np.linalg.norm(X - c, axis=1))), c


def _en_cuadro(c: dict, Q, aspecto: float) -> np.ndarray:
    """Dónde caen los puntos Q en el cuadro de la cámara c: de -1 a 1, a lo ancho y a lo alto."""
    pos, mira = np.asarray(c["pos"], float), np.asarray(c["target"], float)
    f = (mira - pos) / np.linalg.norm(mira - pos)
    r = np.cross(f, [0.0, 0.0, 1.0])
    r /= np.linalg.norm(r)
    v = np.asarray(Q, float) - pos
    alto = (v @ f) * np.tan(np.radians(c["fov"]) / 2)
    return np.column_stack([(v @ r) / (alto * aspecto), (v @ np.cross(r, f)) / alto])


def _con_el_toldo(e, piloto, desde: str = "tensar") -> list[tuple[int, int]]:
    """Los cuadros con el toldo puesto que llevan sus prusiks y no los de al lado (`esquina`), con el del as de guía."""
    a, b = e.fases[desde][0], e.fases["viento"][1]
    mas = Co.antes_del_viento(piloto) - e.fases["viento"][0]
    return [(k, k + mas) for k in range(a, b + 1) if (k + mas) % 10 == 0][::4]


def test_tiene_las_fases_que_piden_sus_planos(esquina):
    f = esquina.fases
    assert list(f) == ["paso 1", "paso 2", "paso 3", "paso 4", "correr", "tensar", "viento"]
    v = list(f.values())
    # Entre correr y tensar, un corte que ningún plano muestra: se pone el toldo.
    assert all(a[1] == b[0] for i, (a, b) in enumerate(zip(v, v[1:])) if i != 4) and v[5][0] == v[4][1] + 1
    assert v[-1][1] == len(esquina.X) - 1 == len(esquina.deformables["toldo"]["pos"]) - 1


def test_el_corte_a_tensar_no_queda_a_la_vista(esquina):
    """Entre «correr» y «tensar» el prusik pasa de colgar a estar tenso: el plano que los corta no puede esperar en lo de antes."""
    cuelga, tenso = (_anillo(esquina, k)[:, 2].min() for k in (esquina.fases["correr"][1], esquina.fases["tensar"][0]))
    assert cuelga < tenso - 10.0
    p = next(p for p in PL.PLANOS[S.ESCENA] if p.clave == "por-que")
    assert [(m.de, m.espera) for m in p.motor] == [("tensar", 0.0)]


def test_no_tiene_fallas(esquina):
    assert not esquina.fallas, esquina.fallas


def test_el_anillo_es_uno_solo_y_va_con_su_pescador_doble(esquina):
    """Cerrado en cada cuadro (sus dos puntas, juntas dentro del pescador doble), y los barriles, sobre él."""
    for k in range(0, len(esquina.X), CADA):
        A = _anillo(esquina, k)
        assert np.linalg.norm(A[0] - A[-1]) < 2.5, k
        for b in ("barril-1", "barril-2"):
            assert cKDTree(A).query(np.asarray(esquina.cuerdas[b]["pos"][k]))[0].min() < 1.3, (b, k)


def test_el_cordino_va_a_escala_y_no_se_mete_en_la_cumbrera(esquina, piloto):
    """La ficha, con la gruesa de 1,5: aquí, el cordino de 5,3 mm en la cumbrera de 8. Sus ejes, a 0,83 d."""
    assert U.CORDINO * 1.5 == pytest.approx(1.0)
    assert {esquina.datos["grosores"][n] for n in (*S.ANILLO, *S.ANILLO_B)} == {U.CORDINO}
    for k in (*range(0, esquina.fases["tensar"][0], CADA), *(k for k, _ in _con_el_toldo(esquina, piloto))):
        t = cKDTree(_eje(esquina, k))
        assert min(t.query(np.asarray(esquina.cuerdas[n]["pos"][k]))[0].min() for n in S.ANILLO) > 0.78, k


def test_termina_con_tres_vueltas_a_cada_lado_de_los_tramos(esquina):
    """El ángulo del anillo alrededor de la cumbrera, terminado el paso 4: seis vueltas en las que la abraza, la mitad a cada
    lado."""
    k = esquina.fases["paso 4"][1]
    X, A = np.asarray(esquina.X[k], float), _anillo(esquina, k)
    i, c = _en_la_cumbrera(esquina, k)
    t = X[i - 5] - X[i + 5]
    t /= np.linalg.norm(t)
    n = np.cross(t, [0.0, 0.0, 1.0])
    n /= np.linalg.norm(n)
    v = A - c
    w = v - np.outer(v @ t, t)
    junto = np.linalg.norm(w, axis=1) < 1.1
    ang = np.unwrap(np.arctan2(w @ np.cross(t, n), w @ n))
    vueltas = np.abs(np.diff(ang))[junto[1:] & junto[:-1]].sum() / (2 * np.pi)
    lado = (v @ t)[junto]
    assert 5.0 < vueltas < 7.5
    assert np.mean(lado > 0) == pytest.approx(0.5, abs=0.1)


def test_los_tramos_que_cuelgan_se_abren_de_a_poco(atado, forma):
    """Desde el nudo hasta el pescador doble, sin el escalón de la ficha, y sin mover el nudo ni el pescador doble."""
    Xs, visible, fases, _ = atado
    A = S.del_atado(Xs[-1], visible[fases["apretar"][0]], forma)[0]
    B = S.abierto(A)
    fijo = (A[:, 0] > -S.JUNTOS) | (A[:, 0] < A[0, 0] + S.ENTRA_AL_PESCADOR)
    assert np.array_equal(A[fijo], B[fijo]) and not np.allclose(A, B)
    medio = len(B) // 2
    for Q, lado in ((B[:medio], 1), (B[medio:], -1)):
        Q = Q[(Q[:, 0] < -S.JUNTOS) & (Q[:, 0] > A[0, 0] + S.ENTRA_AL_PESCADOR)]
        abre = np.abs(np.diff(Q[:, 1]) / np.diff(Q[:, 0]))
        assert (lado * Q[:, 1] > 0.5).all() and abre.max() < 0.05


def test_al_correr_va_entero_por_la_cumbrera_hasta_su_lugar(esquina, piloto):
    a, b = esquina.fases["correr"]
    h = float(np.median(np.linalg.norm(np.diff(np.asarray(esquina.X[a], float), axis=0), axis=1)))
    i0, i1 = (_en_la_cumbrera(esquina, k)[0] for k in (a, b))
    assert (i1 - i0) * h == pytest.approx(S.CORRE, abs=1.0)
    assert abs(i1 - piloto["prusiks"]["a"]) * h < 1.0                   # el nodo del as de guía: a 25 cm de la esquina
    assert max(P.largo(_anillo(esquina, k)) for k in (a, b)) - min(P.largo(_anillo(esquina, k)) for k in (a, b)) < 0.5
    v = np.linalg.norm(np.diff([_en_la_cumbrera(esquina, k)[1] for k in range(a, b + 1)], axis=0), axis=1)
    assert v.max() < 0.35                                               # sin tirones: 21 d/s


def test_con_carga_no_se_corre(esquina, piloto):
    """Lo que dice la voz: en el viento, el prusik sigue en el mismo nodo de la cumbrera, aunque los dos se muevan."""
    ks = [k for k, _ in _con_el_toldo(esquina, piloto, "viento")]
    sale = np.array([_anillo(esquina, k)[0] for k in ks])               # por donde el anillo sale del nudo
    nodo = [int(np.argmin(np.linalg.norm(np.asarray(esquina.X[k], float) - p, axis=1))) for k, p in zip(ks, sale)]
    assert np.ptp(nodo) <= 1
    assert np.ptp(sale, axis=0).max() > 0.5                             # y sí se mueve, con la cumbrera


def test_en_el_viento_el_anillo_sigue_en_el_ojal_de_la_esquina(esquina, piloto):
    for k, del_piloto in _con_el_toldo(esquina, piloto, "viento"):
        ojal = U.ojales_en(piloto, del_piloto)[0][0]
        assert np.linalg.norm(_anillo(esquina, k) - ojal, axis=1).min() < 1.0, k


def test_mientras_se_ata_y_se_corre_el_toldo_no_esta_puesto(esquina):
    """La lona espera en la tierra, fuera de las tomas, y ninguna cuerda va a ella."""
    b = esquina.fases["correr"][1]
    assert np.asarray(esquina.deformables["toldo"]["pos"][b]).reshape(-1, 3)[:, 2].max() < 20.0
    assert all(esquina.cuerdas[n]["desde"] == b + 1 for n in (*S.ANILLO_B, *Co.LADOS))


def test_la_cara_de_la_ficha_mira_a_sus_tomas(piloto):
    k0 = int(piloto["fases"]["colocar el toldo"][0]) - 1
    T = S.EnLaCumbrera(piloto["X"][k0], piloto["prusiks"]["a"])
    toma = PL.tomas(L.lugar("comedor"), None, 16 / 9)["prusik"]
    v = np.asarray(toma["pos"], float) - toma["target"]
    assert v @ T.lado / np.linalg.norm(v) > 0.8
    assert T.arriba[2] > 0.95                                           # y los tramos cuelgan


def test_todo_el_atado_cabe_en_la_toma_horizontal(esquina):
    toma = PL.tomas(L.lugar("comedor"), None, 16 / 9)["prusik"]
    a, b = esquina.fases["paso 1"][0], esquina.fases["correr"][1]
    for k in range(a, b + 1, CADA):
        A = _anillo(esquina, k)
        d, _ = cKDTree(_eje(esquina, k)).query(A)
        u = _en_cuadro(toma, A[d < 3.0], 16 / 9)                        # las vueltas: el anillo que cuelga sale por abajo
        assert np.abs(u[:, 0]).max() < 0.9 and np.abs(u[:, 1]).max() < 0.9, k
