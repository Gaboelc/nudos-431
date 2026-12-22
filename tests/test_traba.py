"""nudos/traba.py: un nudo de dos cuerdas queda trabado con las puntas fijas (Gabriel, 22 dic: «El prusik está mal porque si
sigues tirando del firme se desata»)."""
from pathlib import Path

import numpy as np
import pytest

from nudos import SPECS
from nudos.cruces import encontrar_cruces
from nudos.spec import cargar
from nudos.traba import paso_trabado, trabadas

DE_DOS = [s for s in (cargar(r) for r in sorted(SPECS.glob("*.yaml"))) if len(s.cuerdas) == 2]


def test_estan_los_nudos_de_dos_cuerdas():
    assert {"pescador", "pescador-doble", "prusik", "rizo", "vuelta-de-escota"} <= {s.slug for s in DE_DOS}


@pytest.mark.parametrize("spec", DE_DOS, ids=lambda s: s.slug)
def test_el_nudo_terminado_queda_trabado(spec):
    assert paso_trabado(spec, spec.pasos[-1])


@pytest.mark.parametrize("n", [2, 3, 4])
def test_cada_vuelta_del_prusik_queda_trabada(n):
    prusik = cargar(SPECS / "prusik.yaml")
    assert paso_trabado(prusik, prusik.pasos[n - 1])


@pytest.mark.parametrize("n", [2, 3, 4])
def test_el_prusik_que_se_desataba_no_queda_trabado(n):
    """La ficha del 21 dic: sus cruces eran los declarados y el motor la ataba con 0 fallas."""
    vieja = cargar(Path(__file__).parent / "datos" / "prusik-se-desata.yaml")
    assert not paso_trabado(vieja, vieja.pasos[n - 1])


def test_el_error_comun_del_prusik_no_queda_trabado():
    prusik = cargar(SPECS / "prusik.yaml")
    assert not paso_trabado(prusik, prusik.pasos[prusik.error.paso - 1], prusik.error.invierte)


def test_el_prusik_terminado_con_el_error_no_queda_trabado():
    """Lo que se suelta en el video. Con los mismos dos cruces al revés en el último paso no bastaba: seguía trabado."""
    prusik = cargar(SPECS / "prusik.yaml")
    assert [p.n for p in prusik.error.terminado] == [3, 4]
    assert not any(paso_trabado(prusik, p) for p in prusik.error.terminado)
    assert paso_trabado(prusik, prusik.pasos[-1], prusik.error.invierte)


def _dos(A, B, encima_en):
    """Dos polilíneas, con un punto cada 0,1, y si la primera pasada de cada cruce va por encima, en su orden."""
    def linea(Q):
        Q = np.asarray(Q, float)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        u = np.arange(int(s[-1] / 0.1) + 1) * 0.1
        return np.column_stack([np.interp(u, s, Q[:, 0]), np.interp(u, s, Q[:, 1])])
    A, B = linea(A), linea(B)
    P, cuerda = np.vstack([A, B]), np.r_[np.zeros(len(A), int), np.ones(len(B), int)]
    cruces = encontrar_cruces(P, 0.1, cuerda[1:] == cuerda[:-1])
    assert len(cruces) == len(encima_en)
    return P, 0.1, cuerda, cruces, [encima_en[k] for k in np.argsort(np.argsort([c.sa for c in cruces]))]


# Una cuerda derecha y un seno que se le asoma desde la izquierda; y otro, que viene desde la derecha y se cruza con él.
DERECHA = [(0, -5.03), (0, 5.03)]
SENO = [(-6, 1.02), (3, 1.02), (3, -1.02), (-6, -1.02)]
OTRO_SENO = [(6, 2.04), (-1.5, 2.04), (-1.5, 0.03), (6, 0.03)]


@pytest.mark.parametrize("otra", [DERECHA, OTRO_SENO], ids=["cuerda derecha", "otro seno"])
def test_un_seno_solo_encima_o_solo_debajo_no_queda_trabado(otra):
    assert not trabadas(*_dos(SENO, otra, [True, True]))
    assert not trabadas(*_dos(SENO, otra, [False, False]))


@pytest.mark.parametrize("otra", [DERECHA, OTRO_SENO], ids=["cuerda derecha", "otro seno"])
def test_un_seno_que_abraza_la_otra_queda_trabado(otra):
    assert trabadas(*_dos(SENO, otra, [True, False]))
    assert trabadas(*_dos(SENO, otra, [False, True]))
