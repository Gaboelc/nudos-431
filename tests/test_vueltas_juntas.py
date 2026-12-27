"""El apretado del prusik en el video (nudos/vueltas_juntas.py, tasks/t/dos-cuerdas.md): al tallarlo, las vueltas quedan lado a
lado (Gabriel, 22 dic: «que al tallar las vueltas queden más juntas»). Es geometría: sin el motor ni Blender."""
import math
import re

import numpy as np
import pytest

from nudos import animar, vueltas_juntas as vj
from nudos.construir import construir
from nudos.cruces import encontrar_cruces
from nudos.dos_cuerdas import fallas_al_terminar, poses_cuerdas
from nudos.fisica.atar import FPS
from nudos.guia_tramos import ADELANTE, lugar_del_pescador, recogido
from nudos.spec import cargar
from nudos.traba import trabadas


@pytest.fixture(scope="module")
def modelo():
    return construir(cargar("prusik"))


@pytest.fixture(scope="module")
def poses(modelo):
    return {p.n: p for p in poses_cuerdas(modelo)}


@pytest.fixture(scope="module")
def apretado(modelo):
    return animar.animar_apretado(modelo.spec, modelo)


def _hebras(B, X):
    """Las dos hebras del cordino, del medio de la gaza hacia afuera, con y del lado de cada una positiva."""
    a, b = B.cortes[1], B.cortes[2]
    C = np.asarray(X, float)[a:b]
    out = []
    for idx in vj.nodos_del_medio(b - a):
        H = C[idx]
        out.append(H * [1, np.sign(H[40, 1]), 1])
    return out


def _pasadas(B, X) -> list[np.ndarray]:
    """De cada hebra, la y de cada vuelta donde pasa por encima de la gruesa, de adentro hacia afuera."""
    out = []
    for H in _hebras(B, X):
        arriba = H[:, 2] > 1.25          # abajo va a 0,5 d y arriba, a 2
        cruza = np.flatnonzero(arriba[1:] & arriba[:-1] & (H[1:, 0] * H[:-1, 0] <= 0))
        out.append(np.sort(np.abs(H[cruza, 1])))
    return out


def test_el_apretado_pasa_sin_fallas_y_sale_de_la_pose(apretado, poses):
    B = poses[4]
    assert apretado.modo == "apretar" and apretado.n == 5
    # El video sale de la pose que ata el motor, y ahí no hay ninguna falla. Sin el motor sale de la de la ficha, a 0,65 d
    # de ella como mucho, y al empezar roza por milésimas.
    for f in apretado.fallas:
        par = re.search(r"un par queda ([\d.]+) d más cerca que dmin", f)
        assert (par and float(par[1]) <= 0.002) or "un nodo salta" in f, f
    assert apretado.medidas["salto_max"] < 0.36
    assert np.allclose(apretado.X[0], B.X, atol=1e-9) and np.allclose(apretado.visible[0], B.visible)
    assert len(apretado.X) == len(apretado.visible) and all(len(x) == len(B.X) for x in apretado.X)
    # La fase del tirón se llama como en los demás nudos: de ella sale su sonido (`foley`).
    assert list(apretado.fases) == ["juntar", "apretar"] and apretado.fases["apretar"][1] == len(apretado.X) - 1
    assert 4.0 < len(apretado.X) / FPS < 6.0


def test_las_vueltas_quedan_lado_a_lado(apretado, poses):
    """Tres de cada lado, a poco más de un grueso una de otra: casi se tocan y no se pisan. En el paso 4 siguen abiertas,
    porque así se leen los cruces."""
    B = poses[4]
    for antes, ahora in zip(_pasadas(B, B.X), _pasadas(B, apretado.X[-1])):
        assert len(antes) == len(ahora) == vj.VUELTAS
        assert np.diff(antes).min() > 5.0
        assert 1.0 <= np.diff(ahora).min() and np.diff(ahora).max() < 1.2, ahora
        assert ahora.max() < 4.5
    # Lo primero es juntarlas: antes del tirón ya están casi en su lugar.
    for y in _pasadas(B, apretado.X[apretado.fases["juntar"][1]]):
        assert np.diff(y).max() < 1.5, y


def test_la_gaza_queda_corta_y_derecha_por_encima_de_los_tramos(apretado, poses):
    B = poses[4]
    a, b = B.cortes[1], B.cortes[2]
    medio = (a + b) // 2
    X = np.asarray(apretado.X[-1])
    gaza = X[medio - 5:medio + 5]
    tramos = X[a:b][np.abs(X[a:b, 0] - gaza[:, 0].mean()) < 0.3]
    tramos = tramos[(np.abs(tramos[:, 1]) < 1.2) & (tramos[:, 2] < gaza[:, 2].min() - 0.5)]
    assert len(tramos) >= 2                                              # los dos pasan por debajo
    puente = X[medio - int(3.0 / B.h):medio + int(3.0 / B.h)]
    assert np.ptp(puente[:, 0]) < 1.0 and np.ptp(puente[:, 1]) > 5.0     # atravesada, casi una recta


def test_los_cruces_no_cambian_en_ningun_momento_y_queda_trabado(apretado, poses):
    B = poses[4]
    cuerda = np.repeat([0, 1], np.diff(B.cortes))
    altura = lambda X, s: np.interp(s / B.h, np.arange(len(X)), X[:, 2])
    for i in [*range(0, len(apretado.X), 20), len(apretado.X) - 1]:
        X = np.asarray(apretado.X[i], float)
        assert not [f for f in fallas_al_terminar(B, X)[0] if "cruces" in f], i
        cruces = encontrar_cruces(X, B.h, B.seguido)
        assert trabadas(X, B.h, cuerda, cruces, [altura(X, c.sa) > altura(X, c.sb) for c in cruces]), i


def test_la_cuerda_que_sobra_sale_derecha_por_los_tramos(apretado, poses):
    """Unos 30 d por cada tramo, sin ondas: de la gaza al pescador doble van derechos y juntos."""
    B = poses[4]
    X, ve = np.asarray(apretado.X[-1], float), apretado.visible[-1]
    for i in (apretado.fases["juntar"][1], len(apretado.X) - 1):
        for H in _hebras(B, apretado.X[i]):
            tramo = H[(H[:, 0] < -vj.CERCA + 4.0) & (H[:, 0] > -vj.JUNTO_APRETADO + 6.0)]
            rumbo = np.degrees(np.abs(np.arctan2(np.diff(tramo[:, 1]), -np.diff(tramo[:, 0]))))
            assert len(tramo) > 10 and rumbo.max() < 6.0 and np.abs(tramo[:, 1]).max() < 1.2, i
    # El pescador doble termina donde lo busca `JUNTO_APRETADO`, y se fue bastante más lejos con el tirón.
    arriba, *_, centro, u = lugar_del_pescador(X, ve)
    assert arriba[0] == pytest.approx(-vj.JUNTO_APRETADO, abs=0.4)
    anillo = recogido(X, ve)[B.cortes[1]:B.cortes[2]]
    assert anillo[:, 0].min() == pytest.approx((centro + ADELANTE * u)[0], abs=0.5)
    assert apretado.medidas["pescador_lejos"] > vj.JUNTO_APRETADO + 20.0


def test_cada_cosa_de_la_revision_cae_en_su_lugar_del_nudo_apretado(modelo, apretado, poses):
    """La cuerda corre por el nudo al juntar las vueltas: lo que mira cada ✓ se busca otra vez en él (`donde_queda`). Con el σ del
    paso 4, el de las vueltas caía en un tramo."""
    from nudos import montaje
    B = poses[4]
    X = np.asarray(apretado.X[-1], float)
    en = lambda Y, s: np.array([np.interp(s / B.h, np.arange(len(Y)), Y[:, i]) for i in range(3)])
    for mira in [r.mira for r in modelo.spec.video.verificacion if r.mira]:
        s = montaje.region_mira(modelo, poses, mira)
        q = vj.donde_queda(B, X, s)
        assert B.cortes[1] * B.h <= q[0] <= q[1] < B.cortes[2] * B.h, mira
        p = en(X, 0.5 * (q[0] + q[1]))
        assert abs(p[1]) < 5.0 and p[0] > -5.0, (mira, p)
        # En el extremo del nudo hacia donde sale la etiqueta: desde el medio tapaba las vueltas y el cruce de la gaza.
        assert p[1] < -2.0, (mira, p)
    # En la pose misma no se corre, y lo de la otra cuerda tampoco cambia.
    for u in (2.0, 20.0, 45.0):
        s = 0.5 * (B.cortes[1] + B.cortes[2] - 1) * B.h + np.array([u, u + 1.0])
        assert vj.donde_queda(B, B.X, tuple(s)) == pytest.approx(tuple(s), abs=0.05)
    assert vj.donde_queda(B, X, (10.0, 12.0)) == (10.0, 12.0)


def test_el_pescador_doble_solo_vuelve_cuando_no_se_ve(modelo, apretado, poses):
    """En el video y en el reel, con las tomas de verdad: mientras cambia lo que se ve del anillo, el pescador doble está fuera
    del cuadro. Y el cierre mira la gruesa atravesada, como la ficha."""
    from nudos import guion, montaje
    from nudos import video as V
    from nudos.aspecto import _profundidad, focos
    from nudos.dos_cuerdas_dibujo import pescador_en, reparto_video
    pescador = reparto_video(modelo)["pescador"]
    tramos = [V.Tramo(n, "anillo", [poses[n - 1].X] * 20 + [poses[n].X] * 20, {"tirar": (0, 39)}, [], {},
                      [poses[n - 1].visible] * 20 + [poses[n].visible] * 20) for n in (2, 3, 4)]
    tramos.append(V.Tramo(5, "apretar", apretado.X, apretado.fases, [], {}, apretado.visible))
    partes = guion.partes(modelo.spec)
    reel = guion.reel(modelo.spec, por_que=True)
    for mo in (montaje.montar(modelo, tramos, "horizontal", montaje.voces_estimadas(partes), partes),
               montaje.montar_reel(modelo, tramos, "vertical", montaje.voces_estimadas(reel))):
        antes, vio = None, 0
        for c in (c for c in mo.cuadros if c.fase in apretado.fases):
            if antes is not None and abs(c.visible[0] - antes) > 0.01:
                pos, t = np.asarray(c.camara["pos"], float), np.asarray(c.camara["target"], float)
                adelante = (t - pos) / np.linalg.norm(t - pos)
                derecha = np.cross(adelante, (0.0, 0.0, 1.0))
                derecha /= np.linalg.norm(derecha)
                W = np.vstack(pescador_en(c.X, c.visible, pescador)) - pos
                # El 1 %: desde que el reel del prusik gira (25 dic), un punto entra 2 px por el borde de abajo al terminar. No se ve.
                k = 0.99 * (W @ adelante) * math.tan(math.radians(c.camara["fov"]) / 2)
                fuera = (np.abs(W @ derecha) > k * c.camara["aspecto"]) | (np.abs(W @ np.cross(derecha, adelante)) > k)
                assert np.all(fuera | (k <= 0)), mo.formato
                vio += 1
            antes = c.visible[0]
        assert vio > 5
        cierre = next(p for p in mo.planos if p.tipo == "cierre")
        assert montaje._de_frente(modelo.spec, mo.cuadros[cierre.desde].camara), mo.formato
        # Al apretar, el foco sigue en el nudo. Iba en el pescador doble: con el tirón él queda detrás de la cámara, y la imagen
        # salía negra y después borrosa (la previa del 23 dic).
        pasos = next(p for p in mo.planos if p.tipo == "pasos")
        lista = mo.cuadros[pasos.desde:pasos.hasta]
        for c, foco in zip(lista, focos(lista, mo.fps)):
            if c.fase in ("juntar", "apretar") or c.paso == 5:
                a, b = int(c.visible[1]), int(c.visible[2])
                assert abs(foco - _profundidad(c.camara, c.X[(a + b) // 2])) < 3.0, (mo.formato, c.fase)
        # Y las vueltas, con su grueso, quedan dentro del área del formato: en el reel tocaban la tarjeta del paso.
        c, B = lista[-1], poses[4]
        pos, t = np.asarray(c.camara["pos"], float), np.asarray(c.camara["target"], float)
        adelante = (t - pos) / np.linalg.norm(t - pos)
        sube = np.cross(np.cross(adelante, (0.0, 0.0, 1.0)), adelante)
        sube /= np.linalg.norm(sube)
        W = c.X[B.cortes[1]:B.cortes[2]]
        W = W[W[:, 0] > -2.0] + 0.5 * B.grosores[1] * sube - pos
        arriba = 0.5 - (W @ sube) / (W @ adelante) / math.tan(math.radians(c.camara["fov"]) / 2) / 2
        assert arriba.min() > V.FORMATOS[mo.formato]["area"][1], (mo.formato, arriba.min())
    assert montaje._de_frente(cargar("rizo"), {"pos": [5.0, 0.0, 5.0], "target": [0.0, 0.0, 0.0]})


def test_las_ondas_se_buscan_en_lo_que_se_ve_del_anillo(apretado, poses):
    """`video` las busca antes de dibujar, y lo que se ve de un anillo no es un número (`guia_tramos.visible_de`): se caía."""
    from nudos.video import Tramo, ondas_del_atado
    assert ondas_del_atado("prusik", [Tramo(5, "apretar", apretado.X, apretado.fases, [], {}, apretado.visible)]) == []
    B = poses[4]
    a, b, nodos = B.cortes[1], B.cortes[2], int(B.visible[0])
    medio = (a + b) // 2
    onda = 0.6 * np.sin(np.arange(b - a) * B.h * np.pi)                   # un doblez cada 1 d
    def con_onda(i, j):
        X = np.array(B.X, float)
        X[i:j, 1] += onda[:j - i]
        return [B.X, *[X] * 40, B.X]
    ve = [B.visible] * 42
    se_nota, = ondas_del_atado("prusik", [Tramo(4, "anillo", con_onda(medio + nodos - 90, medio + nodos - 5), {}, [], {}, ve)])
    assert se_nota.startswith("prusik, paso 4: ")
    assert ondas_del_atado("prusik", [Tramo(4, "anillo", con_onda(medio + nodos + 20, b - 5), {}, [], {}, ve)]) == []
