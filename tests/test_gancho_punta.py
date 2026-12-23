"""El aviso de la punta que va doblada en gancho (`prueba_atar.avisos_de_punta`), sin motor."""
import json
from pathlib import Path

import numpy as np
import pytest

from nudos.prueba_atar import FPS, GANCHO_DOBLA, avisos_de_punta, gancho_punta

H = 0.2


def _cuerda(*tramos):
    """Una cuerda de 20 d derechos y luego los tramos (cuántos d, cuántos grados dobla en ellos)."""
    giro = np.concatenate([np.zeros(100)] + [np.full(round(d / H), np.radians(g) / round(d / H)) for d, g in tramos])
    a = np.cumsum(giro)
    return np.vstack([[0, 0, 0], np.cumsum(np.column_stack([np.cos(a), np.sin(a), 0 * a]) * H, axis=0)])


DERECHA, U = _cuerda((6, 0)), _cuerda((5, 180), (1, 0))
GANCHO = _cuerda((2.5, 90), (2.5, -90), (1, 0))


def test_una_u_no_es_un_gancho():
    assert gancho_punta(DERECHA, H) < 1 and gancho_punta(U, H) < 1
    assert gancho_punta(GANCHO, H) > GANCHO_DOBLA


@pytest.mark.parametrize("s,cuantos", [(0.5, 0), (1.2, 1)])
def test_solo_avisa_si_dura(s, cuantos):
    avisos = avisos_de_punta([DERECHA] * 60 + [GANCHO] * round(s * FPS) + [DERECHA] * 60)
    assert len(avisos) == cuantos
    assert not cuantos or "gancho 1.2 s" in avisos[0]


@pytest.mark.parametrize("pieza,cuantos", [("media-llave-y-dos-cotes-lugar-b", 1), ("fugitivo-22dic", 0)])
def test_en_las_piezas_atadas(pieza, cuantos):
    """La media llave del árbol como la vio la gestora el 22 dic, y el fugitivo, con sus U cerradas y sin gancho."""
    car = Path("D:/nudos/cuadros") / pieza
    if not (car / "atado.json").exists():
        pytest.skip(f"no está {car}")
    t = json.loads((car / "atado.json").read_text(encoding="utf-8"))["tramos"][0]
    with np.load(car / "atado.npz") as z:
        X = [z[f"t0c{i}"][-60:].astype(float) for i in range(t["cuadros"])]
    assert len(avisos_de_punta(X)) == cuantos
