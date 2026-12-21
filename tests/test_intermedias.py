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
