"""El final del video de los nudos que aprietan siempre con las rondas de la ficha (`animar.APRETAR_POR_RONDAS`): el as
de guía español (Gabriel, 22 dic: «lo quiero más apretado»), la silla de bombero, el arnés de hombre y
el fugitivo, que empataba con el del motor."""
import numpy as np
import pytest

from nudos import animar as an
from nudos.cruces import encontrar_cruces, ocurrencias


def _dentro(X, h: float) -> float:
    """La cuerda (d) entre el primer y el último cruce."""
    s = [q for q, _, _ in ocurrencias(encontrar_cruces(np.asarray(X, float), h))]
    return max(s) - min(s)


@pytest.fixture(scope="module")
def modelos():
    from nudos.prueba_blender import construir_pilotos
    return construir_pilotos(["as-de-guia-espanol", "silla-de-bombero", "arnes-de-hombre", "fugitivo"])


def test_solo_esos_cuatro_nudos():
    assert set(an.APRETAR_POR_RONDAS) == {"as-de-guia-espanol", "silla-de-bombero", "arnes-de-hombre", "fugitivo"}


def test_el_arnes_termina_parejo_y_no_torcido(modelos):
    m = modelos["arnes-de-hombre"]
    final = m.pasos[-1]
    F, Z = np.asarray(final.puntos, float), np.asarray(m.apretado.puntos, float)
    X = an._rondas_como_ficha(m.spec, final)[-1]
    # Casi tan apretado como el del motor, y con sus dos lazos acostados: el del motor deja uno de canto.
    assert _dentro(X, final.h) < _dentro(Z, final.h) + 3.0

    def alto(P):
        s = [q for q, _, _ in ocurrencias(encontrar_cruces(P, final.h))]
        return float(P[int(min(s) / final.h):int(max(s) / final.h), 2].max())
    assert alto(X) < alto(Z)


def test_el_espanol_termina_mas_apretado_que_la_ficha_impresa(modelos, monkeypatch):
    m = modelos["as-de-guia-espanol"]
    final = m.pasos[-1]
    mas = an._rondas_como_ficha(m.spec, final)
    monkeypatch.setattr(an, "APRETAR_POR_RONDAS", {})
    ficha = an._rondas_como_ficha(m.spec, final)
    assert len(mas) > len(ficha) + 10
    assert _dentro(mas[-1], final.h) < _dentro(ficha[-1], final.h) - 3.0
    # Las dos gazas no se achican ni quedan distintas: la punta de cada una, donde estaba.
    F = np.asarray(final.puntos, float)
    for lado in (F[:, 0] < 0, F[:, 0] > 0):
        k = int(np.argmax(np.where(lado, F[:, 1], -np.inf)))
        assert np.linalg.norm(mas[-1] - F[k], axis=1).min() < 0.6


def test_la_silla_se_cierra_pareja_y_conserva_sus_gazas(modelos):
    m = modelos["silla-de-bombero"]
    final = m.pasos[-1]
    F = np.asarray(final.puntos, float)
    X = an._rondas_como_ficha(m.spec, final)[-1]
    assert _dentro(X, final.h) < _dentro(F, final.h) - 12.0
    # Las puntas de las gazas, en su lugar, y los dos firmes a la misma altura y del mismo lado que antes.
    assert abs(X[:, 0].min() - F[:, 0].min()) < 0.5 and abs(X[:, 0].max() - F[:, 0].max()) < 0.5
    nudo = X[(np.abs(X[:, 0]) < 11.0) & (X[:, 1] > -5.0)]
    assert abs(nudo[:, 0].mean()) < 1.5 and abs(nudo[nudo[:, 0] < 0, 1].mean() - nudo[nudo[:, 0] > 0, 1].mean()) < 1.0


@pytest.mark.parametrize("slug", ["silla-de-bombero", "fugitivo"])
def test_no_se_comparan_con_el_motor(modelos, monkeypatch, slug):
    # En la silla, la medida del cuerpo daba por más apretado al del motor, que deja los lazos abiertos; en el
    # fugitivo los dos empatan, y al atarlo de nuevo podía salir cualquiera (22 dic).
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    def no(*a, **k):
        raise AssertionError("se comparó con el motor")
    monkeypatch.setattr(an, "aprieta_mas_el_motor", no)
    monkeypatch.setattr(an, "_animar_largo_paso", lambda spec, A, B: an.Animado(B.n, "x", [A.X, B.X], {}, {}, {}, [], {}))
    m = modelos[slug]
    a = an.animar_apretado(m.spec, m)
    assert a.modo == "apretar" and a.elige == "ficha" and not a.fallas
