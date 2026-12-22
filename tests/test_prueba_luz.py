"""La cuenta del relleno (nudos/luz_practica.py) y la medida de su prueba (nudos/prueba_luz.py), sin Blender."""
import numpy as np

from nudos import luz_practica as L, prueba_luz as P


def foto():
    """Mitad a la sombra y mitad al sol, con hojas claras y oscuras en las dos."""
    im = np.full((80, 160), 0.006)
    im[:, 80:] = 0.12
    im[::4, ::4] *= 0.6
    return im


def test_el_relleno_abre_la_sombra_y_deja_el_sol():
    g = L.ganancia(foto(), 0.7)
    assert np.allclose(g[:, :70], 1.7, atol=0.01) and np.allclose(g[:, 90:], 1.0, atol=0.01)
    assert (L.ganancia(foto(), 0.0) == 1.0).all()


def test_el_relleno_guarda_el_contraste_de_las_hojas_y_no_deja_halo():
    im = foto()
    out = im * L.ganancia(im, 1.6)
    assert abs(out[40, 40] / out[41, 41] - 0.6) < 0.02
    assert out[41, 77] / out[41, 41] > 0.9 and abs(out[41, 82] / out[41, 141] - 1) < 0.1


def test_cerca_del_sol_no_hay_relleno():
    im = np.full((90, 180), 0.01)
    im[60, 30] = 500.0
    p = L.lejos_del_sol(im)
    assert p.shape == im.shape and p[60, 30] == 0 and p[62, 33] == 0 and p[60, 120] == 1
    assert p[60, 29] == 0 and 0 < p[60, 46] < 1


def test_media_en_el_borde():
    x = np.arange(20.0).reshape(4, 5)
    m = L.media(x, 1)
    assert m[0, 0] == x[:2, :2].mean() and m[2, 2] == x[1:4, 1:4].mean()


def test_la_medida():
    im = np.full((100, 100, 3), 200, np.uint8)
    im[:38] = 10
    q = P.medida(im)
    assert q["negro"] == 38.0 and q["contraste"] > 50 and q["piso"] == 10


def test_el_parpadeo_no_cuenta_el_movimiento_parejo():
    x = np.tile(np.arange(100.0) / 2, (40, 1))
    parejo = P.parpadeo([x + i for i in range(6)])
    salta = P.parpadeo([x + 3 * (i == 3) for i in range(6)])
    assert parejo == {"media": 0.0, "peor": 0.0, "todo": 0.0}
    assert salta["peor"] == 3.0 and salta["todo"] == 3.0


def test_los_siete_son_los_lugares_que_faltaban():
    from nudos import lugares
    assert set(P.SIETE) == set(lugares.LUGARES) - {"comedor", "asta"}
    for clave, (_, de_cerca) in P.SIETE.items():
        assert de_cerca in {t.nombre for t in lugares.lugar(clave).tomas[1:]}
