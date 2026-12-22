"""Las salidas de la prueba de la tarjeta (nudos/prueba_tarjeta.py), sin montar ningún nudo."""
import numpy as np

from nudos import prueba_tarjeta as T

CAJA = [96, 760, 1038, 1004]


def test_en_esquina_guarda_el_margen():
    assert T.en_esquina(CAJA, "abajo-izquierda") == CAJA and T.en_esquina(CAJA, "abajo-derecha") == [882, 760, 1824, 1004]


def por(**kw):
    libre = {"resaltada": 0.0, "otra": 0.0, "numeros": 0.0, "palo": 0.0}
    return {e: {**libre, **kw.get(e.replace("-", "_"), {})} for e in T.ESQUINAS}


def test_la_tarjeta_se_queda_donde_estaba_si_no_tapa():
    izq, der = T.ESQUINAS
    tapa_izq, tapa_der, nada = por(abajo_izquierda={"resaltada": 5.0}), por(abajo_derecha={"otra": 5.0}), por()
    assert T.al_lado([nada, tapa_izq, nada, tapa_der, nada], [{"resaltada": 9.0}] * 5) == [izq, der, der, izq, izq]


def test_no_se_muda_si_no_gana_la_mitad_ni_encima_de_un_numero():
    assert T.al_lado([por(abajo_izquierda={"resaltada": 3.0}, abajo_derecha={"resaltada": 2.0})], [{"resaltada": 3.0}]) == ["abajo-izquierda"]
    assert T.al_lado([por(abajo_izquierda={"otra": 4.0}, abajo_derecha={"numeros": 1.0})], [{"resaltada": 0.0}]) == ["abajo-izquierda"]
    assert T.choca(CAJA, (1050, 900), 30) and not T.choca(CAJA, (1080, 900), 30) and T.choca(CAJA, (500, 900), 30)


def test_la_franja_sube_el_fondo_del_area_solo_si_la_tarjeta_llega():
    area = (0.05, 0.05, 0.95, 0.78)
    assert T.franja(area, CAJA)[3] == (760 - T.AIRE) / 1080 and T.franja(area, CAJA)[:3] == area[:3]
    assert T.franja(area, [96, 900, 700, 1004]) == area


def test_las_muestras_del_palo_van_en_su_superficie_segun_el_area():
    grande = [0, 0, 0, 10, 0, 0, 0, 10, 0]
    chico = [20, 0, 0, 21, 0, 0, 20, 1, 0]
    P = T.muestras([{"pos": grande, "idx": [0, 1, 2]}, {"pos": chico, "idx": [0, 1, 2]}])
    assert np.allclose(P[:, 2], 0) and (P[:, 0] + P[:, 1] <= 21.001).all() and (P[:, 0] >= 20).mean() < 0.03
    assert len(T.muestras([])) == 0


def test_nunca_tapa_lo_resaltado_mas_que_la_de_hoy():
    izq, der = T.ESQUINAS
    pasos = [por(abajo_izquierda={"resaltada": 5.0}), por(abajo_izquierda={"resaltada": 2.2}, abajo_derecha={"resaltada": 4.0})]
    assert T.al_lado(pasos, [{"resaltada": 5.0}, {"resaltada": 2.2}]) == [der, izq]
