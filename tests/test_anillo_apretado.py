"""El terminado de la ficha del prusik, con las vueltas lado a lado (nudos/anillo_apretado.py; Gabriel, 22 dic: «B, juntas»).
Sin el motor ni Blender."""
import numpy as np
import pytest

from nudos import SPECS, anillo_apretado as aa, apretar as ap, cache
from nudos.cruces import encontrar_cruces, numerada
from nudos.imprimir import espejo, imagenes
from nudos.libre import LIMITES
from nudos.spec import cargar
from nudos.traba import trabadas


@pytest.fixture(scope="module")
def prusik(modelos):
    return modelos["prusik"]


def _vueltas(r) -> list[np.ndarray]:
    """De cada lado, la distancia al medio de cada pasada del cordino por el lado de arriba de la gruesa."""
    (g0, g1), (a, b) = r.reparto.tramos
    G, C = r.puntos[g0:g1 + 1], r.puntos[a:b + 1]
    arriba = C[:, 2] > np.interp(C[:, 1], G[:, 1], G[:, 2]) + 0.8
    cruza = np.flatnonzero(arriba[1:] & arriba[:-1] & (C[1:, 0] * C[:-1, 0] <= 0))
    y = C[cruza, 1]
    return [np.sort(np.abs(y[y * lado > 0])) for lado in (-1, 1)]


def test_por_delante_y_por_detras_cumple_como_un_paso(prusik):
    final = prusik.pasos[-1]
    assert prusik.fallas == []
    for r, secuencia in ((prusik.apretado, final.secuencia), (prusik.reverso_apretado, prusik.reverso.secuencia)):
        assert r.fallas == [] and r.secuencia == r.esperada == secuencia
        assert r.medidas["separacion_min"] >= 1.0 and r.medidas["curvatura_min"] >= LIMITES["curvatura_min"]
        cruces = encontrar_cruces(r.puntos, r.h, r.reparto.seguido)
        altura = lambda s: np.interp(s / r.h, np.arange(len(r.puntos)), r.puntos[:, 2])
        assert trabadas(r.puntos, r.h, r.reparto.cuerda, cruces, [altura(c.sa) > altura(c.sb) for c in cruces])
    assert prusik.reverso_apretado.secuencia == numerada(ap.invertida(final.secuencia))


def test_las_vueltas_van_lado_a_lado_por_los_dos_lados(prusik):
    """Tres a cada lado, a poco más de un grueso una de otra. En el paso 4 siguen abiertas, para que se lean los cruces."""
    for r in (prusik.apretado, prusik.reverso_apretado):
        for y in _vueltas(r):
            assert len(y) == aa.VUELTAS and 1.0 <= np.diff(y).min() and np.diff(y).max() < 1.2, y
            assert y.max() < 4.0
    for y in _vueltas(prusik.pasos[-1]):
        assert len(y) == aa.VUELTAS and np.diff(y).min() > 5.0


def test_las_cuerdas_llegan_hasta_donde_llegaban_y_por_detras_vuelven_a_la_mesa(prusik):
    """Salen del cuadro por los mismos lados que en los pasos, y no quedan en el aire."""
    for r, base in ((prusik.apretado, prusik.pasos[-1]), (prusik.reverso_apretado, prusik.reverso)):
        assert r.reparto.nombres == base.reparto.nombres
        for (a, b), (a0, b0) in zip(r.reparto.tramos, base.reparto.tramos):
            for i, i0 in ((a, a0), (b, b0)):
                assert np.abs(r.puntos[i, :2] - base.puntos[i0, :2]).max() < 1.5
                assert r.puntos[i, 2] == pytest.approx(r.reparto.radio[i], abs=0.1)


def test_la_imagen_del_terminado_se_acerca_y_entra_el_nudo_entero(prusik):
    e = prusik.spec.terminado.encuadre
    assert e.y[1] - e.y[0] < 25.0 < prusik.spec.encuadre.y[1] - prusik.spec.encuadre.y[0]
    for r, enc in ((prusik.apretado, e), (prusik.reverso_apretado, espejo(e))):
        a, b = r.reparto.tramos[1]
        nudo = r.puntos[a:b + 1][np.abs(r.puntos[a:b + 1, 0]) < 2.5]
        assert enc.x[0] < nudo[:, 0].min() and nudo[:, 0].max() < enc.x[1]
        assert enc.y[0] + 3.0 < nudo[:, 1].min() and nudo[:, 1].max() < enc.y[1] - 3.0
    assert [i.nombre for i in imagenes(prusik)[-2:]] == ["terminado-frente", "terminado-reverso"]


def test_solo_el_prusik_lleva_esta_forma(modelo_vuelta_de_escota, modelo_as_de_guia):
    """Los demás se aprietan como antes: sin un anillo que dé vueltas a otra cuerda, no se toca nada."""
    con = [r.stem for r in sorted(SPECS.glob("*.yaml")) if any(c.dos_firmes for c in cargar(r).cuerdas or ())]
    assert con == ["prusik"]
    for m in (modelo_vuelta_de_escota, modelo_as_de_guia):
        paso = m.spec.pasos[-1]
        assert ap._vueltas_juntas(m.spec, paso, m.pasos[-1], paso.secuencia) is None


def test_el_modelo_no_depende_del_codigo_del_video():
    """Lo que importa `construir` entra en la huella de los 36 modelos: con el código del video adentro, cada cambio en él los
    construiría todos otra vez."""
    c = cache.cierre("nudos.construir")
    assert "nudos.anillo_apretado" in c
    assert not {"nudos.vueltas_juntas", "nudos.guia_tramos", "nudos.dos_cuerdas", "nudos.animar"} & set(c)
