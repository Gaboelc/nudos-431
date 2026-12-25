"""La guía de los pasos 2 y 3 de la cabeza de turco en el video (nudos/guia_turco.py), sin el motor: por dónde va la cuerda."""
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


def test_la_huella_del_atado_lleva_su_guia(turco_del_video, monkeypatch, tmp_path):
    """Si cambia guia_turco.py, el atado guardado de la cabeza de turco ya no sirve."""
    monkeypatch.setattr(AV, "atar", lambda spec, modelo: [])
    monkeypatch.setattr(V, "carpeta_cuadros", lambda slug: tmp_path)
    antes = V.atar(turco_del_video)[1]
    leido = V._codigo
    monkeypatch.setattr(V, "_codigo", lambda *rutas: leido(*rutas) + b"#" * ("nudos/guia_turco.py" in rutas))
    assert V.atar(turco_del_video)[1] != antes
