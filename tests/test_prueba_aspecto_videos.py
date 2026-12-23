"""La medida de las pruebas de aspecto de los videos (nudos/prueba_aspecto_videos.py), sin Blender."""
import numpy as np

from nudos import prueba_aspecto_videos as P


def test_lab_de_colores_conocidos():
    assert np.allclose(P.lab([255, 255, 255]), [100, 0, 0], atol=0.02)
    assert np.allclose(P.lab([0, 0, 0]), [0, 0, 0], atol=0.02)
    assert np.allclose(P.lab([255, 0, 0]), [53.24, 80.09, 67.20], atol=0.05)


def test_encoger_quita_el_borde():
    m = np.zeros((20, 20), bool)
    m[5:15, 5:15] = True
    assert P.encoger(m, 3).sum() == 16 and P.encoger(m, 3)[8:12, 8:12].all()


def test_la_medida_no_cuenta_la_sombra_ni_el_borde():
    zonas = np.zeros((60, 120, 3), np.uint8)
    zonas[:, :60], zonas[:, 60:] = P.ZONAS["naranja"], P.ZONAS["mesa"]
    im = np.zeros_like(zonas)
    im[:, :60], im[:, 60:] = (220, 140, 40), (150, 150, 150)
    sin = im.copy()
    im[:40, 60:] = 20                       # casi toda la mesa, en sombra
    im[:, 58:62] = (0, 0, 255)              # y el borde, de otro color
    sin[:, 58:62] = (0, 0, 255)
    ms = P.mascaras(zonas, im, sin)
    d = P.diferencias(im, ms)
    bien = np.linalg.norm(P.lab([220, 140, 40]) - P.lab([150, 150, 150]))
    assert set(d) == {"naranja-mesa"}       # sin cuerda azul ni palos en el cuadro, no se miden
    assert abs(d["naranja-mesa"] - bien) < 0.1
