"""La «En la práctica» del pescador doble (nudos/escenas33/anillo_prusik.py): el anillo del prusik en la cumbrera. Sin el motor: con el
atado guardado y el toldo del as de guía. Sin ellos, las que los piden se saltan."""
import math
from pathlib import Path

import numpy as np
import pytest
from scipy.spatial import cKDTree

from nudos import lugares as L, planos as PL, utileria as U
from nudos.escenas33 import anillo_prusik as N, comedor as Co, dibujo as DI, previa as PV, puesto as P

CUADROS = Path("D:/nudos/cuadros/pescador-doble")
CADA = 20               # de los pasos, uno de cada 20 cuadros
VIENTO = 240            # cuadros: con la primera ráfaga, que lleva el ojal 4 d hacia las tomas


def _mide(X):
    return float(np.linalg.norm(np.diff(np.asarray(X, float), axis=0), axis=1).sum())


def _espera(lado: float, n: int = 400) -> np.ndarray:
    """Una punta de mentira que espera en la mesa: el firme derecho, y el chicote doblado hacia arriba y de vuelta."""
    r = np.linspace(-30, 14, 300)
    a = np.linspace(-math.pi / 2, math.pi / 2, 120)
    Q = np.vstack([np.column_stack([r, 0 * r]), np.column_stack([14 + 3 * np.cos(a), 3 + 3 * np.sin(a)])[1:],
                   np.column_stack([np.linspace(14, -8, 150), np.full(150, 6.0)])[1:]])
    Q = np.column_stack([lado * Q[:, 0], Q[:, 1], np.full(len(Q), 0.5)])
    return N._parejos(Q, n)


@pytest.fixture(scope="module")
def piloto():
    try:
        return Co.piloto()
    except (FileNotFoundError, RuntimeError) as e:
        pytest.skip(f"falta el toldo del as de guía: {e}")


@pytest.fixture(scope="module")
def atado():
    if not CUADROS.is_dir():
        pytest.skip("falta el atado guardado")
    from nudos.escenas33.al_dia import guardados
    Xs, fases, fallas = P.seguidos(guardados(CUADROS), 6, 0.2)
    return [np.asarray(x, float) for x in Xs], fases, fallas


@pytest.fixture(scope="module")
def anillo(atado, piloto):
    """La escena con uno de cada `CADA` cuadros de los pasos, y el principio del viento."""
    Xs, fases, fallas = atado
    k0, k1 = fases["apretar"]
    q = [*range(0, k0, CADA), *range(k0, k1 + 1)]
    pasa = {p: tuple(int(np.searchsorted(q, v)) for v in r) for p, r in fases.items()}
    f = piloto["fases"]
    ap = {**piloto, "fases": {**f, "viento": (f["viento"][0], f["viento"][0] + VIENTO)}}
    with pytest.MonkeyPatch.context() as m:
        m.setattr(N, "LEVANTA", {p: int(round(v / CADA)) for p, v in N.LEVANTA.items()})
        return N.armar([Xs[k] for k in q], pasa, fallas, ap, lambda *_: None)


def _cordino(e, k):
    return np.asarray(e.cuerdas["cordino"]["pos"][k], float)


@pytest.mark.parametrize("lado,cruza", [(1.0, False), (-1.0, True)])
def test_el_chicote_que_espera_cuelga_derecho(lado, cruza):
    Q = _espera(lado)
    C = N.colgado(Q, cruza)
    assert C.shape == Q.shape and _mide(C) == pytest.approx(_mide(Q), rel=0.01)
    firme = lado * Q[:, 0] < N.CUELGA_EN - 7
    firme[int(np.argmax(~firme)):] = False
    assert np.allclose(C[firme][:, :2], Q[firme][:, :2], atol=0.05)     # el firme no se mueve
    d = C[-1] - C[-60]
    assert d[1] / np.linalg.norm(d) < -0.99 and C[-1, 1] < -20          # y el chicote baja a plomo
    assert P.quiebre(C)[0] < P.QUIEBRE
    assert (C[:, 2].max() - Q[:, 2].max() > 1.0) == cruza               # el que cruza, por delante del otro


def test_la_mano_levanta_el_chicote_sin_alargarlo():
    Q = _espera(1.0)
    C = N.colgado(Q, False)
    pasos = [N.levanta(C, Q, float(w)) for w in np.linspace(0, 1, 41)]
    assert np.allclose(pasos[0], C) and np.allclose(pasos[-1], Q)
    assert max(abs(_mide(q) - _mide(Q)) for q in pasos) < 0.01 * _mide(Q)
    assert max(np.linalg.norm(b - a, axis=1).max() for a, b in zip(pasos, pasos[1:])) < 4.0


def test_al_apretar_los_firmes_salen_parejo_hasta_el_final(atado):
    Xs, fases, _ = atado
    sale = N.al_apretar(Xs, fases)
    falta = np.array([v for _, v in sale])
    assert falta[0] == pytest.approx(N.EMPIEZA, abs=0.1) and falta[-1] == pytest.approx(0.0, abs=1e-6)
    assert (np.diff(falta) <= 1e-9).all() and np.abs(np.diff(falta)).max() < 0.08
    assert len(sale) == round(N.TIRA_S * P.FPS) + 1
    assert np.allclose(sale[-1][0], Xs[fases["apretar"][1]], atol=0.02)


def test_tiene_las_fases_que_piden_sus_planos(anillo):
    f = anillo.fases
    assert list(f) == [*(f"paso {q}" for q in range(1, 7)), "apretar", "viento"]
    # Entre atar y apretar, un corte que ningún plano muestra: la cuerda que sobra sale por los chicotes.
    assert f["apretar"][0] == f["paso 6"][1] + 1 and f["viento"][0] == f["apretar"][1]
    assert f["viento"][1] == len(anillo.X) - 1 == len(anillo.deformables["toldo"]["pos"]) - 1
    assert all(len(c["pos"]) == len(anillo.X) and c["desde"] == 0 for c in anillo.cuerdas.values())


def test_no_tiene_fallas(anillo):
    assert not anillo.fallas, anillo.fallas


def test_el_cordino_es_uno_solo_y_no_cambia_de_largo(anillo):
    a = anillo.fases["apretar"][0]
    mide = np.array([_mide(_cordino(anillo, k)) for k in range(a, len(anillo.X), 5)])
    assert mide.max() / mide.min() - 1.0 < 0.02
    assert {anillo.datos["grosores"][q] for q in ("cordino", *N.ANILLO_B)} == {U.CORDINO}


def test_el_cordino_no_se_mete_en_si_mismo_ni_en_la_cumbrera(anillo):
    """De eje a eje, los que se tocan van a 0,67 d (el cordino mide 5,3 mm y la cumbrera, 8)."""
    for k in range(0, len(anillo.X), 9):
        Q = _cordino(anillo, k)
        h = _mide(Q) / (len(Q) - 1)
        par = cKDTree(Q).query_pairs(0.58, output_type="ndarray")
        assert not (np.abs(par[:, 0] - par[:, 1]) * h > 1.8).any(), k
        assert N.de_la_cumbrera(Q, anillo.X[k]) > (1.0 + U.CORDINO) / 2 - N.ENTRA, k


def test_el_anillo_pasa_por_el_ojal_y_el_prusik_agarra_la_cumbrera(anillo, piloto):
    f = anillo.fases
    for k in range(f["viento"][0], f["viento"][1] + 1, 20):
        del_piloto = piloto["fases"]["viento"][0] + k - f["viento"][0]
        Q = _cordino(anillo, k)
        ojal = U.ojales_en(piloto, del_piloto)[0][0]
        assert np.linalg.norm(Q - ojal, axis=1).min() < 1.0, k
        prusik = U.punto_en(np.asarray(anillo.X[k], float), float(piloto["prusiks"]["a"]))
        junto = np.linalg.norm(Q - prusik, axis=1) < 3.0
        assert junto.sum() * _mide(Q) / (len(Q) - 1) > 20.0, k           # las vueltas del prusik


def test_con_viento_el_nudo_va_en_la_linea_del_anillo(anillo):
    """Lo que dice la voz: los dos nudos quedan trabados. Su forma no cambia; solo van con el anillo."""
    a, b = anillo.fases["viento"]
    n = 200                                                             # los nodos del chicote y el nudo de A
    entre = lambda k: np.linalg.norm(_cordino(anillo, k)[:n:10, None] - _cordino(anillo, k)[None, :n:10], axis=2)  # noqa: E731
    assert max(np.abs(entre(k) - entre(a)).max() for k in range(a, b + 1, 30)) < 0.35
    medio = np.array([_cordino(anillo, k)[:n].mean(axis=0) for k in range(a, b + 1, 10)])
    assert np.ptp(medio[:, 1]) > 1.0                                    # la ráfaga lo lleva hacia las tomas


def _nudo(e, k: int, aspecto: float) -> np.ndarray:
    """El pescador doble en el cuadro `k`: los nodos de sus dos nudos (en vertical, sin las puntas de los chicotes)."""
    Q = _cordino(e, k)
    n = int(29.5 / (_mide(Q) / (len(Q) - 1)))
    nudo = np.vstack([Q[:n], Q[-n:]])
    if aspecto < 1:
        medio = (nudo[:, 0].min() + nudo[:, 0].max()) / 2
        nudo = nudo[np.abs(nudo[:, 0] - medio) < 3.2]
    return nudo


def _en_el_cuadro(toma: str, aspecto: float, Q) -> float:
    """Lo más lejos del medio del cuadro que cae un punto de `Q` en esa toma: 1 es el borde."""
    T = PL.tomas(L.lugar("comedor"), None, aspecto, None if aspecto > 1 else (0.05, 0.22, 0.95, 0.62))[toma]
    pos, mira = np.asarray(T["pos"], float), np.asarray(T["target"], float)
    fw = (mira - pos) / np.linalg.norm(mira - pos)
    r = np.cross(fw, [0.0, 0.0, 1.0])
    r /= np.linalg.norm(r)
    v = np.asarray(Q, float) - pos
    alto = (v @ fw) * math.tan(math.radians(PL.FOV) / 2)
    return float(max(np.abs((v @ r) / (alto * aspecto)).max(), np.abs((v @ np.cross(r, fw)) / alto).max()))


@pytest.mark.parametrize("aspecto", [16 / 9, 9 / 16])
def test_la_cara_del_nudo_mira_a_su_toma_y_cabe(anillo, aspecto):
    """Apretado, mientras la voz dice por qué se traban. En vertical caben los dos nudos; las puntas de los chicotes, no."""
    k = anillo.fases["apretar"][1]
    nudo = _nudo(anillo, k, aspecto)
    assert _en_el_cuadro("anillo-cerca", aspecto, nudo) < 0.97
    eje = np.interp(nudo[:, 0], *np.asarray(anillo.X[k], float)[np.argsort(anillo.X[k][:, 0])][:, :2].T)
    assert (nudo[:, 1] - eje).mean() > 0.8                              # delante de la cumbrera, del lado de las tomas


@pytest.mark.parametrize("aspecto", [16 / 9, 9 / 16])
def test_con_viento_el_nudo_no_se_sale_de_su_toma(anillo, aspecto):
    """El viento baja la cumbrera: con «anillo-cerca», el nudo salía del cuadro por abajo. «anillo-viento» la aprobó Gabriel (24 dic)."""
    a, b = anillo.fases["viento"]
    assert max(_en_el_cuadro("anillo-viento", aspecto, _nudo(anillo, k, aspecto)) for k in range(a, b + 1, 15)) < 0.97
    planos = PL.PLANOS[N.ESCENA] if aspecto > 1 else PL.REEL[N.ESCENA][1]
    clave = "anillo-en-el-viento" if aspecto > 1 else "por-que"
    assert next(p for p in planos if p.clave == clave).camara == ((0.0, "anillo-viento"),)


def test_esta_en_las_piezas_comunes():
    from nudos.escenas33 import ESCENAS
    assert N.ESCENA in ESCENAS and PV.LINEAS[N.ESCENA]["lugar"] == "comedor"
    assert ("cordino", 0) in DI.CHICOTES[N.ESCENA] and ("cordino", -1) in DI.CHICOTES[N.ESCENA]
