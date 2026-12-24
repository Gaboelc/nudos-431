"""El simple en el ojal del toldo (nudos/escenas33/ojal.py) con la lona del as de guía: acompaña a su cuerda y no se la cambia. Sin
el motor: con un simple de mentira y el toldo guardado del as de guía. Sin él, se saltan."""
from collections import Counter

import numpy as np
import pytest
from test_dibujo33 import _cuadros
from test_escenas33 import _simple, _Tramo

from nudos import lugares as L, utileria as U
from nudos.escenas33 import comedor as Co, dibujo as D, ojal as EO, puesto as P

CADA = 60


@pytest.fixture(scope="module")
def toldo():
    try:
        ap = Co.piloto()
    except (FileNotFoundError, RuntimeError) as e:
        pytest.skip(f"falta el toldo del as de guía: {e}")

    def poste(eje, r, z, meta):
        """Una vuelta al poste, ya hecha, en vez de los dos cotes."""
        lado = np.array([meta[0] - eje[0], meta[1] - eje[1]]) / np.hypot(meta[0] - eje[0], meta[1] - eje[1])
        return [U.vuelta(tuple(eje[:2]), r, z, tuple(np.asarray(eje[:2]) + (r + 0.5) * lado))] * 6, 3
    return EO.toldo_del_piloto(ap, L.lugar("comedor"), poste)


@pytest.fixture(scope="module")
def atado():
    return P.seguidos([_Tramo(k + 2, [_simple((k + i / 4) / 3) for i in range(5)], []) for k in range(3)], 3, 0.2)


@pytest.fixture(scope="module")
def ojal(atado, toldo):
    return EO.armar(*atado, toldo, 0.2)


def test_la_lona_que_se_dibuja_es_la_que_sigue_la_cuerda(ojal):
    """En cada cuadro, el ojal del poste está donde la cuerda pasa por él: mientras se ata, al correr y con el viento."""
    assert len(ojal.deformables["toldo"]["pos"]) == len(ojal.X)
    ap = {"X": ojal.cuerdas["nudo-a"]["pos"], "cuerdas": ojal.cuerdas, "deformables": ojal.deformables,
          "fases": {"colocar el toldo": (-1, -1)}}
    cs = []
    for k in [*range(0, len(ojal.X), CADA), len(ojal.X) - 1]:
        c, n = U.ojales_en(ap, k)[1]
        assert np.allclose(c, ojal.datos["ojal"]["c"][k], atol=1e-6) and np.allclose(n, ojal.datos["ojal"]["n"][k], atol=1e-6)
        F = D._sin_nan(ojal.cuerdas["firme"]["pos"][k])
        assert np.linalg.norm(F - c, axis=1).min() < 0.5
        cs.append(c)
    assert np.ptp(cs, axis=0).max() > 1.0                       # y se mueve


def test_la_lona_no_cambia_la_cuerda(ojal, atado, toldo):
    """Lo aprobado queda igual, número por número: la cuerda, su firme, las fases y las medidas."""
    def sin_lona(*a):
        T, viento = toldo(*a)
        T.tela, T.otras = {}, {}
        return T, viento
    antes = EO.armar(*atado, sin_lona, 0.2)
    assert list(antes.cuerdas) == ["firme"] and not D.con_lona(antes)
    assert all(np.array_equal(a, b) for a, b in zip(antes.X, ojal.X))
    assert np.array_equal(antes.cuerdas["firme"]["pos"], ojal.cuerdas["firme"]["pos"], equal_nan=True)
    assert (antes.fases, antes.fallas, antes.medidas) == (ojal.fases, ojal.fallas, ojal.medidas)
    for k in (0, len(ojal.X) - 1):
        assert all(np.array_equal(a[1], b[1]) for a, b in zip(antes.piezas(k), ojal.piezas(k)))


def test_en_el_dibujo_cada_cuerda_va_una_vez(ojal, tmp_path):
    """La del poste es la de la escena, con el simple: la del as de guía no se dibuja."""
    _, _, ts = _cuadros(ojal, EO.ESCENA, tmp_path, (0, ojal.fases["viento"][1]))
    va = Counter(["cuerda", *(n for n, _, _ in ojal.piezas(0)[1:]), "farol", "escota-gruesa", "escota-cordel", "algodon",
                  *(f"prusik-{j}-{i}" for j in (0, 2) for i in range(3))])
    del va["lado-arbol"]                                        # la del árbol C es la vuelta de escota del lugar
    assert "lado-poste" not in va
    for t in ts:
        assert Counter(c["nombre"][:-6] for c in t["cuerdas"]) == va
