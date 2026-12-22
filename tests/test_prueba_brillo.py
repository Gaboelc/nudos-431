"""La medida del brillo de la cuerda en los videos: los cruces, el reflejo y el titileo. Sin Blender."""
import numpy as np

from nudos import prueba_brillo as B


def cruce(claro_a: float, claro_b: float, ruido: float):
    """Dos tramos del mismo color, uno al lado del otro, con la trenza variando `ruido`."""
    u = np.full((80, 120), np.nan)
    u[:, 20:60], u[:, 60:100] = 1.0, 9.0
    L = np.zeros((80, 120, 3))
    L[:, 20:60, 0], L[:, 60:100, 0] = claro_a, claro_b
    L[..., 0] += np.random.default_rng(2).normal(0, ruido, u.shape)
    return L, u, np.zeros((80, 120, 3), int)


def test_los_bordes_estan_donde_un_tramo_pasa_sobre_otro_y_no_contra_la_mesa():
    _, u, _ = cruce(0, 0, 0)
    ps = B.bordes(u)
    assert len(ps) == 80 and set(ps[:, 1]) == {59}


def test_un_cruce_se_lee_si_se_separa_mas_de_lo_que_varia_la_trenza():
    bien, mal = B.cruces(*cruce(20, 50, 2)), B.cruces(*cruce(20, 22, 8))
    assert abs(bien["separa"] - 30) < 1.5 and bien["pierde"] == 0 and mal["pierde"] > 90


def test_los_cruces_de_dos_colores_no_cuentan():
    L, u, z = cruce(20, 50, 2)
    z[:, 60:] = 255
    assert B.cruces(L, u, z)["bordes"] == 0


def test_el_reflejo_es_lo_claro_sin_color():
    L = np.array([[[80, 0, 0], [80, 40, 40], [10, 0, 0], [60, 5, 5]]], float)
    assert B.brillo(L, np.ones((1, 4), bool))["reflejo"] == 50.0


def test_lo_que_cambia_parejo_no_es_titileo():
    m = np.ones((4, 4), bool)
    assert B.titileo([np.full((4, 4), 10.0 + i) for i in range(5)], m) == 0
    assert B.titileo([np.full((4, 4), 10.0 + 4 * (i % 2)) for i in range(5)], m) == 4.0
