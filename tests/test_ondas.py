"""Las ondas de una cuerda atada (`prueba_atar.fallas_de_ondas`), sin motor."""
from pathlib import Path

import numpy as np
import pytest

from nudos.prueba_atar import fallas_de_ondas

H = 0.2


def _cuerda(alto, largo=60.0, paso=4.0):
    """Una cuerda derecha con ondas de `alto` d en el medio, un ciclo cada `paso` d, con los nodos cada H."""
    x = np.linspace(0, largo, 6000)
    y = alto * np.sin(2 * np.pi * x / paso) * np.exp(-((x - largo / 2) / 8) ** 4)
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
    t = np.arange(0, largo, H)
    return np.column_stack([np.interp(t, s, x), np.interp(t, s, y), np.full(len(t), 0.5)])


def _paso(altos):
    return [_cuerda(a) for a in altos]


def test_una_cuerda_que_se_arruga_y_vuelve_a_quedar_lisa_es_una_falla():
    falla, = fallas_de_ondas(_paso(0.5 * np.sin(np.linspace(0, np.pi, 61))))
    assert "se ondula" in falla


def test_no_es_falla_lo_que_no_se_arruga_ni_lo_que_dura_poco():
    assert fallas_de_ondas(_paso(np.zeros(61))) == []
    assert fallas_de_ondas(_paso([0.0] * 30 + [0.5] * 6 + [0.0] * 30)) == []


def test_no_es_falla_lo_ondulado_que_ya_esta_en_la_pose():
    assert fallas_de_ondas(_paso(np.linspace(0, 0.5, 61))) == []


def test_no_cuenta_lo_que_todavia_lleva_la_mano():
    X = _paso(0.5 * np.sin(np.linspace(0, np.pi, 61)))
    assert fallas_de_ondas(X, visible=[15.0] * 61) == []


@pytest.mark.parametrize("pieza, mal", [("puno-de-mono", True), ("puno-de-mono-22dic-c", False)])
def test_el_puno_de_mono_antes_y_ahora(pieza, mal):
    ruta = Path("D:/nudos/cuadros") / pieza / "atado.npz"
    if not ruta.exists():
        pytest.skip("la pieza guardada no está en esta computadora")
    with np.load(ruta) as z:
        X = [z[f"t2c{i}"].astype(float) for i in range(457)]
        assert bool(fallas_de_ondas(X, z["t2v"])) == mal
