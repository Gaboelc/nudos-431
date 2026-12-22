"""Las salidas de la prueba de la tarjeta (nudos/prueba_tarjeta.py), sin montar ningún nudo."""
from nudos import prueba_tarjeta as T

CAJA = [96, 760, 1038, 1004]


def test_en_esquina_guarda_los_margenes():
    assert T.en_esquina(CAJA, "abajo-izquierda") == CAJA
    assert T.en_esquina(CAJA, "abajo-derecha") == [882, 760, 1824, 1004]
    assert T.en_esquina(CAJA, "arriba-derecha") == [882, 76, 1824, 320]


def por(**kw):
    libre = {"resaltada": 0.0, "otra": 0.0}
    return {e: {**libre, **kw.get(e.replace("-", "_"), {})} for e in T.ESQUINAS}


def test_la_tarjeta_se_queda_si_no_tapa_o_si_mudarla_no_ayuda():
    assert T.elegir(por()) == "abajo-izquierda"
    todas = {e.replace("-", "_"): {"resaltada": 3.0} for e in T.ESQUINAS}
    assert T.elegir(por(**{**todas, "arriba_derecha": {"resaltada": 2.0}})) == "abajo-izquierda"


def test_la_tarjeta_se_muda_a_la_que_menos_tapa_y_abajo_antes_que_arriba():
    assert T.elegir(por(abajo_izquierda={"resaltada": 10.0})) == "abajo-derecha"
    assert T.elegir(por(abajo_izquierda={"resaltada": 10.0}, abajo_derecha={"resaltada": 1.0})) == "arriba-izquierda"
    assert T.elegir(por(abajo_izquierda={"resaltada": 1.0}, abajo_derecha={"otra": 1.0}, arriba_izquierda={"otra": 2.0},
                        arriba_derecha={"otra": 2.0})) == "abajo-derecha"


def test_la_franja_sube_el_fondo_del_area_solo_si_la_tarjeta_llega():
    area = (0.05, 0.05, 0.95, 0.78)
    assert T.franja(area, CAJA)[3] == (760 - T.AIRE) / 1080 and T.franja(area, CAJA)[:3] == area[:3]
    assert T.franja(area, [96, 900, 700, 1004]) == area
