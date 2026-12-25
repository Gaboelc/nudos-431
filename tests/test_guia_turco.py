"""La guía de los pasos 2 a 5 de la cabeza de turco en el video (nudos/guia_turco.py), sin el motor: por dónde va la cuerda."""
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.spatial import cKDTree

from nudos import anillo_en_video as AV
from nudos import animar as an
from nudos import guia_turco as Q
from nudos import poses_turco
from nudos import video as V


@pytest.fixture(scope="module")
def pasos(turco_del_video):
    """Por paso: de qué pose a cuál va, su intermedia, sus estados y su guía."""
    P = {p.n: p for p in poses_turco.poses(turco_del_video)}
    M = {2: Q.intermedia_2(P[1], P[2]), 3: Q.intermedia_3(P[3])}
    estados = {2: Q.estados_2, 3: Q.estados_3}
    return {n: SimpleNamespace(A=P[n - 1], B=P[n], M=M[n], E=estados[n](M[n], P[n]), tr=Q.guia(P[n - 1], P[n]), h=P[n].h) for n in (2, 3)}


@pytest.fixture(scope="module")
def colas(turco_del_video):
    """Los pasos 4 y 5: de qué pose a cuál va, su guía, sus cuadros y de qué nodo sale el seno."""
    P = {p.n: p for p in poses_turco.poses(turco_del_video)}
    out = {}
    for n in (4, 5):
        tr = Q.guia(P[n - 1], P[n])
        out[n] = SimpleNamespace(A=P[n - 1], B=P[n], tr=tr, G=np.array([c.G for c in tr.guia]), h=P[n].h, sale=int(Q.SENOS[n][0] / P[n].h))
    return out


def _cruces(X, h):
    """(sa, sb, si va encima lo de antes) de cada cruce."""
    return an._referencia(X, h)


@pytest.mark.parametrize("n", [2, 3])
def test_va_de_una_pose_a_la_otra_sin_alargarse_ni_dar_saltos(pasos, n):
    p = pasos[n]
    G = np.array([c.G for c in p.tr.guia])
    assert np.allclose(G[-1], p.B.X) and np.allclose(p.tr.x0, p.A.X)
    assert np.allclose(p.E[0], p.M.X, atol=0.01) and np.allclose(p.E[-1], p.B.X, atol=0.01)
    largo = np.linalg.norm(np.diff(G, axis=1), axis=2).sum(axis=1) / ((len(p.B.X) - 1) * p.h)
    assert 0.995 < largo.min() and largo.max() < 1.02
    cierra = slice(p.tr.fases["cerrar"][0] - 1, p.tr.fases["cerrar"][1] + 1)
    va = np.linalg.norm(np.diff(G[cierra], axis=0), axis=2)[:, :int(p.M.fin / p.h)].max(axis=1)
    assert va.max() < 1.15 * an.VEL_TIRAR / an.FPS and np.abs(np.diff(va)).max() < 0.05
    # Las fases van una detrás de la otra, sin dejar cuadros afuera.
    f = sorted(p.tr.fases.values())
    assert f[0][0] == 0 and f[-1][1] == len(G) - 1 and all(0 <= b[0] - a[1] <= 1 for a, b in zip(f[:-1], f[1:]))


def test_en_el_2_el_chicote_rodea_el_firme_con_las_gazas_quietas(pasos):
    p = pasos[2]
    por_el_firme = sorted((c for c in _cruces(p.M.X, p.h) if c[0] < Q.FIRME), key=lambda c: c[1])
    assert [encima for _, _, encima in por_el_firme] == [True, False]          # por detrás, y vuelve por delante
    # Vistas desde arriba: la cuerda puede correr un poco por su camino, pero la forma no cambia.
    gazas, camino = slice(int(Q.FIRME / p.h), int(Q.SALE / p.h)), cKDTree(p.A.X[:, :2])
    for c in p.tr.guia[:p.tr.fases["cerrar"][0]:20]:
        assert camino.query(c.G[gazas, :2])[0].max() < 0.35


def test_al_cerrar_el_2_la_vuelta_no_suelta_el_firme(pasos):
    p = pasos[2]
    for X in p.E:
        ultimo = max(_cruces(X, p.h), key=lambda c: c[1])
        assert ultimo[0] < Q.FIRME + 2 and not ultimo[2]                       # el chicote, por delante del firme
        assert all(encima for *_, encima in _cruces(X, p.h) if (*_, encima) != ultimo)


def test_en_el_3_el_seno_no_se_cruza_y_el_nudo_queda_quieto(pasos):
    p = pasos[3]
    declarados = _cruces(p.B.X, p.h)
    for X in p.E[::6]:
        ahora = _cruces(X, p.h)
        assert len(ahora) == len(declarados)                                   # ninguno de más: el seno no hace un rollo
        for (a, _, encima), (b, _, declarado) in zip(ahora, declarados):
            assert abs(a - b) < 2.5 and encima == declarado
        assert np.allclose(X[:int(Q.SENO[0] / p.h) - 1], p.B.X[:int(Q.SENO[0] / p.h) - 1], atol=1e-6)


@pytest.mark.parametrize("n", [4, 5])
def test_la_mano_lleva_la_cola_y_teje_sin_alargarla_ni_dar_tirones(colas, n):
    p = colas[n]
    assert np.allclose(p.G[0], p.A.X) and np.allclose(p.G[-1], p.B.X)
    largo = np.linalg.norm(np.diff(p.G, axis=1), axis=2).sum(axis=1) / ((len(p.B.X) - 1) * p.h)
    assert 0.998 < largo.min() and largo.max() < 1.001
    va = np.linalg.norm(np.diff(p.G, axis=0), axis=2)
    assert va.max() < 1.02 * Q.VEL_LLEVA[n] / an.FPS
    assert np.linalg.norm(np.diff(p.G, n=2, axis=0), axis=2).max() < 0.05
    llega = p.tr.fases["enhebrar"][0]
    assert va[llega:, -1].max() < 1.4 * (an.VEL_TIRAR if n in Q.TEJE else Q.VEL_TEJE) / an.FPS      # la punta, desde la entrada
    f = sorted(p.tr.fases.values())
    assert f[0][0] == 0 and f[-1][1] == len(p.G) - 1 and all(0 <= b[0] - a[1] <= 1 for a, b in zip(f[:-1], f[1:]))


@pytest.mark.parametrize("n", [4, 5])
def test_lo_que_sobra_va_en_un_seno_ancho_y_acostado(colas, n):
    """Suelto, en el 5 se paraba en el aire a 9,8 d, doblado como una horquilla, y en el 4 se cruzaba consigo mismo."""
    p = colas[n]
    llega, fin = p.tr.fases["enhebrar"][0], p.tr.fases["asentar"][0]
    assert p.G[:llega, p.sale:, 2].max() < 4.0 and p.G[llega:fin, p.sale:, 2].max() < 3.0
    for t in range(llega, fin, 40):
        X = p.G[t]
        dentro = int(np.linalg.norm(p.B.X[int(Q.SENOS[n][1] / p.h):] - X[-1], axis=1).argmin())      # lo que ya entró, por su camino de B
        seno, largo = X[p.sale:len(X) - dentro], (len(X) - dentro - p.sale) * p.h
        assert not [c for c in _cruces(X, p.h) if p.sale * p.h < c[0] and c[1] < p.sale * p.h + largo]          # no se cruza consigo mismo
        if largo > 30.0:
            ancho = np.linalg.svd(seno[:, :2] - seno[:, :2].mean(axis=0), compute_uv=False)[1] / np.sqrt(len(seno))
            assert ancho > 0.06 * largo                                        # un círculo da 0,11, y una horquilla, casi 0
            assert np.median(seno[:, 2]) < 1.0                                 # en la mesa, salvo donde pasa por encima del firme


@pytest.mark.parametrize("n", [4, 5])
def test_mientras_teje_el_nudo_no_cambia_y_nada_se_atraviesa(colas, n):
    p = colas[n]
    hasta = p.sale * p.h - 3.0                 # lo de más allá sale hacia el seno
    declarados = [c for c in _cruces(p.B.X, p.h) if c[1] < hasta]
    for t in range(0, len(p.G), 20):
        X = p.G[t]
        ahora = [c for c in _cruces(X, p.h) if c[1] < hasta]
        assert [c[2] for c in ahora] == [c[2] for c in declarados]
        assert all(abs(a[0] - b[0]) < 1.5 and abs(a[1] - b[1]) < 1.5 for a, b in zip(ahora, declarados))
        q = np.array(sorted(cKDTree(X).query_pairs(0.75)))
        assert not len(q) or (q[:, 1] - q[:, 0]).max() * p.h < 2.5, t


def test_la_huella_del_atado_lleva_su_guia(turco_del_video, monkeypatch, tmp_path):
    """Si cambia guia_turco.py, el atado guardado de la cabeza de turco ya no sirve."""
    monkeypatch.setattr(AV, "atar", lambda spec, modelo: [])
    monkeypatch.setenv("NUDOS_CUADROS", str(tmp_path))
    antes = V.atar(turco_del_video)[1]
    leido = V._codigo
    monkeypatch.setattr(V, "_codigo", lambda *rutas: leido(*rutas) + b"#" * ("nudos/guia_turco.py" in rutas))
    assert V.atar(turco_del_video)[1] != antes
