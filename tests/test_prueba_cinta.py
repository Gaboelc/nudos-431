"""La prueba de la cinta en la cuerda crema (nudos/prueba_cinta.py), sin Blender."""
import numpy as np

from nudos import prueba_cinta as C


def test_la_punta_es_la_cinta_mas_cercana(tmp_path):
    """Una cuerda con cinta en las dos puntas: da el centro de la que está más cerca del punto."""
    x = np.r_[np.linspace(0, 1, 4), np.linspace(50, 51, 4)]
    V = np.column_stack([x, 0 * x, 0 * x])
    np.savez(tmp_path / "m.npz", vertices=V, caras=np.array([[0, 1, 2, 3], [3, 4, 4, 3], [4, 5, 6, 7]]), material=np.array([2, 0, 2]))
    m = {"malla": str(tmp_path / "m.npz")}
    assert np.allclose(C.punta(m, [48, 0, 0]), [50.5, 0, 0]) and np.allclose(C.punta(m, [-3, 0, 0]), [0.5, 0, 0])


def test_la_primera_opcion_es_la_blanca_de_los_33():
    from nudos.armado import CINTA_33
    assert C.OPCIONES[0] == ("blanca", "Blanca", list(CINTA_33)) and len({tuple(o[2]) for o in C.OPCIONES}) == 4


def test_la_cinta_es_lo_que_cambia_entre_opciones():
    a, b = np.zeros((4, 4, 3)), np.zeros((4, 4, 3))
    a[..., 0], b[..., 0] = 50, 51
    b[1:3, 1:3, 0] = 90
    assert C.cambia([a, b]).sum() == 4


def test_el_recorte_no_se_sale_del_cuadro():
    assert C._recorte((10, 2150), 640, (3840, 2160)) == (0, 1800, 640, 2160)
    assert C._recorte((1920, 1080), 1920, (3840, 2160)) == (960, 540, 2880, 1620)
