"""`nudos.atraviesa`: dónde una cuerda pasa a través de sí misma o de otra de un cuadro al siguiente."""
import numpy as np

from nudos.atraviesa import atraviesa, en_la_guia


def _recta(a, b, n=11):
    return np.linspace(a, b, n)


def _dos(z0, z1, x=5.37, angulo=90.0):
    """Dos cuerdas: la primera, de (0,0,0) a (10,0,0); la segunda, de 11 nodos centrada en (x, 0, z), en el
    ángulo dado con la primera, que va de la altura z0 a la z1."""
    A = _recta([0.0, 0.0, 0.0], [10.0, 0.0, 0.0])
    t = np.radians(angulo)
    d = 5.0 * np.array([np.cos(t), np.sin(t), 0.0])
    c0, c1 = np.array([x, 0.0, z0]), np.array([x, 0.0, z1])
    # Corrida a lo largo: el corte no cae justo en un nodo.
    return np.vstack([A, _recta(c0 - 1.03 * d, c0 + 0.97 * d)]), np.vstack([A, _recta(c1 - 1.03 * d, c1 + 0.97 * d)])


def test_un_tramo_que_baja_a_traves_de_otro():
    X0, X1 = _dos(1.0, -1.0)
    ev = atraviesa(X0, X1, cortes=[0, 11, 22])
    assert len(ev) == 1
    a = ev[0]
    assert a.i < 11 <= a.j and abs(a.t - 0.5) < 1e-6
    assert np.allclose(a.punto, [5.37, 0.0, 0.0], atol=1e-6)


def test_uno_que_pasa_por_al_lado_no():
    # Más allá de la punta de la primera: baja sin tocarla.
    X0, X1 = _dos(1.0, -1.0, x=12.5)
    assert atraviesa(X0, X1, cortes=[0, 11, 22]) == []
    # O se queda del mismo lado.
    X0, X1 = _dos(1.0, 0.3)
    assert atraviesa(X0, X1, cortes=[0, 11, 22]) == []


def test_casi_paralelos_tambien_cuentan():
    """La prueba de la guía del paso 3 del prusik no veía dos tramos a menos de 17° que se atravesaban."""
    X0, X1 = _dos(0.4, -0.4, angulo=5.0)
    assert len(atraviesa(X0, X1, cortes=[0, 11, 22])) >= 1


def test_una_sola_cuerda_que_se_atraviesa_y_sus_vecinos_no():
    # Una cuerda: un brazo por la mesa a lo largo de x, sube por un costado y vuelve a lo largo de y, por
    # encima del primero en x = 4,3; ese tramo baja de z = 1 a z = −1 a través de él.
    def cuerda(z):
        a = _recta([0.0, 0.0, 0.0], [8.0, 0.0, 0.0], 9)
        b = _recta([8.0, 0.0, 0.0], [8.0, 3.0, z], 5)[1:]
        c = _recta([8.0, 3.0, z], [4.3, 3.0, z], 5)[1:]
        d = _recta([4.3, 3.0, z], [4.3, -3.4, z], 9)[1:]
        return np.vstack([a, b, c, d])
    X0, X1 = cuerda(1.0), cuerda(-1.0)
    ev = atraviesa(X0, X1)
    assert [(a.i, a.j) for a in ev] == [(4, 19)]      # el tramo 19, de y = 0,6 a y = −0,2
    # Si baja solo hasta 0,3, no.
    assert atraviesa(X0, cuerda(0.3)) == []
    # Los tramos vecinos a lo largo de la cuerda no cuentan: el que sube del nodo 8 sale del mismo punto.
    assert all(a.j - a.i > 3 for a in ev)


def test_el_tramo_entre_dos_cuerdas_no_es_cuerda():
    # Sin cortes, el tramo del nodo 10 al 11 une las dos cuerdas y cruza la primera al bajar la segunda.
    X0, X1 = _dos(1.0, -1.0)
    X0[11:, 0] += 0.0
    sin = {(a.i, a.j) for a in atraviesa(X0, X1)}
    con = {(a.i, a.j) for a in atraviesa(X0, X1, cortes=[0, 11, 22])}
    assert all(10 not in par for par in con)
    assert con <= sin


def test_en_la_guia_lo_suelto_no_cuenta():
    X0, X1 = _dos(1.0, -1.0)

    class C:
        def __init__(self, G, k):
            self.G, self.k = G, k
    k = np.full(22, 5.0)
    assert len(en_la_guia([C(X0, k), C(X1, k)], cortes=[0, 11, 22])) == 1
    k_suelta = k.copy()
    k_suelta[11:] = 0.0
    assert en_la_guia([C(X0, k), C(X1, k_suelta)], cortes=[0, 11, 22]) == []
    assert len(en_la_guia([C(X0, k), C(X1, k_suelta)], cortes=[0, 11, 22], guiados=False)) == 1
    # Con arreglos (sin k), cuenta todo; el número es el del cuadro de después.
    ev = en_la_guia([X0, X0, X1], cortes=[0, 11, 22])
    assert [f for f, _ in ev] == [2]
