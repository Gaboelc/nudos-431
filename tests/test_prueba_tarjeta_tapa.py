"""La proyección de nudos/prueba_tarjeta_tapa.py, contra la del montaje."""
import numpy as np

from nudos import montaje
from nudos import prueba_tarjeta_tapa as T


def test_proyecta_como_el_montaje():
    c = {"pos": [3.0, -40.0, 30.0], "target": [1.0, 2.0, 0.0], "fov": 30.0, "aspecto": 16 / 9}
    P = np.array([[0.0, 0, 0], [5, 3, 1], [-8, 2, 0.5]])
    bien = [montaje._proyectar(c, p, (1920, 1080)) for p in P]
    assert np.allclose(T.proyectar(c, P, (1920, 1080)), bien)


def test_dentro_de_la_caja():
    assert T.dentro(np.array([[5.0, 5], [15, 5]]), [0, 0, 10, 10]).tolist() == [True, False]
