"""Las posiciones intermedias del video (`video.intermedias`, formato v2.1): la del ocho doble 4, con el seno que
pasa por la vuelta todavía abierta."""
import copy
from pathlib import Path

import numpy as np
import pytest
import yaml

from nudos import animar as an
from nudos.spec import SpecError, desde_datos

RAIZ = Path(__file__).resolve().parent.parent


@pytest.fixture()
def datos():
    return yaml.safe_load((RAIZ / "specs" / "ocho-doble.yaml").read_text(encoding="utf-8"))


def test_la_intermedia_es_el_paso_con_otro_trazado_y_los_mismos_cruces(datos):
    spec = desde_datos(datos)
    (x,) = spec.video.intermedias
    paso = spec.pasos[x.paso - 1]
    assert x.paso == 4 and x.como.n == 4
    assert x.como.secuencia == paso.secuencia
    assert not np.array_equal(x.como.puntos, paso.puntos)


def test_sin_intermedias_los_pasos_son_los_mismos(datos):
    con = desde_datos(copy.deepcopy(datos))
    del datos["video"]["intermedias"]
    sin = desde_datos(datos)
    assert sin.video.intermedias == ()
    assert all(np.array_equal(a.puntos, b.puntos) and a.secuencia == b.secuencia for a, b in zip(con.pasos, sin.pasos))


@pytest.mark.parametrize("cambio, dice", [
    (lambda x: x.update(paso=1), "de 2 a 4"),
    (lambda x: x.update(paso=5), "de 2 a 4"),
    (lambda x: x.update(secuencia="1O 1U"), "y nada más"),
    (lambda x: x.pop("trazado"), "y nada más"),
    (lambda x: x.update(trazado=["firme", "no-existe"]), "no existe"),
])
def test_una_intermedia_mal_escrita(datos, cambio, dice):
    cambio(datos["video"]["intermedias"][0])
    with pytest.raises(SpecError, match=dice):
        desde_datos(datos)


def test_una_intermedia_igual_al_paso_o_repetida(datos):
    lista = datos["video"]["intermedias"]
    lista.append(copy.deepcopy(lista[0]))
    with pytest.raises(SpecError, match="ya tiene una"):
        desde_datos(copy.deepcopy(datos))
    lista.pop()
    lista[0]["trazado"] = list(datos["pasos"][3]["trazado"])
    with pytest.raises(SpecError, match="es el mismo del paso 4"):
        desde_datos(datos)


def test_la_intermedia_no_lleva_los_numeros_ni_la_flecha_del_paso(datos):
    """Los números y la flecha (v2.2) van en la imagen del paso y señalan puntos de su trazado, que la intermedia
    puede no tener: aquí, «vuelta-ida», que en la intermedia es «vuelta-abierta-ida»."""
    paso = datos["pasos"][datos["video"]["intermedias"][0]["paso"] - 1]
    paso["numeros"] = [{"numero": 1, "en": ["vuelta-ida[2]"]}]
    paso["flecha"] = {"alrededor": "vuelta-ida[3]", "hacia": "derecha"}
    spec = desde_datos(datos)
    (x,) = spec.video.intermedias
    assert spec.pasos[x.paso - 1].numeros and spec.pasos[x.paso - 1].flecha
    assert x.como.numeros == () and x.como.flecha is None


def test_una_plantilla_no_lleva_intermedias():
    datos = yaml.safe_load((RAIZ / "specs" / "adujado.yaml").read_text(encoding="utf-8"))
    datos["video"]["intermedias"] = [{"paso": 2, "trazado": ["firme"]}]
    with pytest.raises(SpecError, match="no son de plantilla"):
        desde_datos(datos)


@pytest.fixture(scope="module")
def ocho():
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["ocho-doble"])["ocho-doble"]
    return m, {p.n: p for p in an.poses_video(m)}


def test_solo_el_paso_4_lleva_intermedia_y_las_demas_poses_no_cambian(ocho):
    m, PV = ocho
    assert [n for n, p in PV.items() if p.intermedia is not None] == [4]
    M, B = PV[4].intermedia, PV[4]
    assert M.X.shape == B.X.shape and M.modo == "firme"
    # Lo que la vuelta abierta mide de más sale por el firme: la punta de la gaza queda en el mismo nodo.
    assert abs((M.o + M.largo) - (B.o + B.largo)) < 1e-9


def test_la_guia_pasa_por_la_intermedia_y_despues_cierra_la_vuelta(ocho):
    m, PV = ocho
    A, B = PV[3], PV[4]
    tr, tira = an._tramo_atado(A, B, an._solido_libre(m.spec, 4), False)
    assert not tira and list(tr.fases)[-2:] == ["cerrar", "asentar"]
    assert np.allclose(tr.guia[0].G, A.X) and np.allclose(tr.guia[-1].G, B.X)
    assert np.allclose(tr.guia[tr.fases["cerrar"][0]].G, B.intermedia.X)
    # Sin huecos entre una fase y la siguiente.
    fases = list(tr.fases.values())
    assert fases[0][0] == 0 and fases[-1][1] == len(tr.guia) - 1
    assert all(b[0] - a[1] in (0, 1) for a, b in zip(fases[:-1], fases[1:]))


def _esquina(G, h: float) -> float:
    """Lo más que dobla la gaza del seno en medio diámetro (°), vista desde arriba."""
    i, j, _ = an._gaza_del_seno(G, h)
    k = int(round(0.5 / h))
    T = G[k:, :2] - G[:-k, :2]
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    gira = np.degrees(np.arccos(np.clip((T[k:] * T[:-k]).sum(1), -1, 1)))
    return float(gira[max(i - k, 0):j].max())


def test_una_gaza_cuadrada_queda_redonda_y_mide_lo_mismo():
    # Un seno acostado: dos patas a 1 d y, en la punta, un cuadrado de 5 d de lado.
    h = 0.2
    P = np.array([[0, -0.5], [20, -0.5], [20, -2.5], [25, -2.5], [25, 2.5], [20, 2.5], [20, 0.5], [0, 0.5]], float)
    L = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = np.arange(0.0, L[-1], h)
    G = np.column_stack([np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1]), np.full_like(s, 0.5)])
    H = an._gaza_lisa(G, h)
    assert _esquina(G, h) > 60.0 and _esquina(H, h) < 35.0
    a, b = (np.linalg.norm(np.diff(X, axis=0), axis=1).sum() for X in (G, H))
    assert abs(a - b) < 0.02 * a
    # Las patas, lejos del cuello, no se mueven.
    lejos = np.minimum(s, s[-1] - s) < 15.0
    assert np.allclose(H[lejos], G[lejos])


def test_el_ocho_doble_4_lleva_la_gaza_lisa_y_no_toca_la_entrada(ocho):
    import dataclasses
    m, PV = ocho
    A, B = PV[3], PV[4]
    ida, _ = an._tramo_atado(A, dataclasses.replace(B.intermedia, corre=True), None, False)
    lisa = an._seno_sin_esquinas(ida, B.h)
    n_aire, F = ida.fases["aire"][1], ida.fases["enhebrar"][1]
    # Por el aire, y al volver a salir, sin esquinas.
    for f in range(30, int(an.GAZA_AIRE * n_aire), 20):
        assert _esquina(lisa.guia[f].G, B.h) < 25.0 < _esquina(ida.guia[f].G, B.h)
    # La entrada por la vuelta es la misma: alisada, el seno se enredaba.
    sale = int(n_aire + an.GAZA_SALE * (F - n_aire))
    for f in range(int(an.GAZA_AIRE * n_aire) + 31, sale, 10):
        assert lisa.guia[f] is ida.guia[f]
    # La gaza se abre más despacio, con la punta del firme suelta, que se sujeta otra vez al llegar.
    F1 = lisa.fases["enhebrar"][1]
    assert F1 - F > 60 and F1 == lisa.fases["asentar"][0] - 1
    assert 0 not in lisa.guia[(sale + F1) // 2].manos and 0 in lisa.guia[F1].manos and 0 in lisa.guia[sale - 1].manos
    assert np.allclose(lisa.guia[F1].G, B.intermedia.X)
