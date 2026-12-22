"""El trozo en movimiento y el resumen de nudos/prueba_tarjeta.py, sin montar ningún nudo."""
from nudos import prueba_tarjeta as T
from nudos.montaje import Montaje, Plano


def test_el_trozo_corre_los_planos_y_las_tarjetas():
    paso = [{"tipo": "paso", "desde": d, "hasta": d + 3.0, "n": i + 1} for i, d in enumerate((2.0, 6.0))]
    planos = [Plano("apertura", "campamento", "orbita", 0, 30), Plano("pasos", "estudio", "pasos", 30, 300)]
    mo = Montaje("ocho", "previa", 30, list(range(300)), planos, [*paso, {"tipo": "cierre", "desde": 9.0, "hasta": 10.0}], [], [],
                 [], 1.0, {"q": 1})
    r = T.trozo(mo, 4.0, 8.0)
    assert r.cuadros == list(range(120, 240)) and [(p.tipo, p.desde, p.hasta) for p in r.planos] == [("pasos", 0, 120)]
    assert [(t["n"], t["desde"], t["hasta"]) for t in r.tarjetas] == [(1, -2.0, 1.0), (2, 2.0, 5.0)] and r.quietos == {}


def test_cuenta_los_cambios_de_lado():
    assert T.cambios(["izquierda", "derecha", "derecha", "izquierda"]) == 2 and T.cambios(["izquierda"]) == 0
