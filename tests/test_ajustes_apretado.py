"""Los nudos que Gabriel pidió apretar más al ver los 36 terminados (22 dic: «le falta apretarlos más») y que van por
`apretar.AJUSTES`: la mariposa alpina, la silla de bombero y el nudo aguja. El tensor ajustable, en test_apretar.py. El
final del video, de todos los de la tabla."""
from unittest import mock

import numpy as np
import pytest

from nudos import animar as an, apretar as ap
from nudos.construir import construir
from nudos.cruces import encontrar_cruces, numerada, ocurrencias
from nudos.prueba_atar import revisar_apretado
from nudos.spec import cargar

SLUGS = ("mariposa-alpina", "silla-de-bombero", "nudo-aguja")
TODOS = sorted(ap.AJUSTES)      # un nudo nuevo de la tabla queda cubierto solo


@pytest.fixture(scope="module")
def modelos():
    """Como van en la ficha impresa, sin el motor: es lo que aprobó Gabriel."""
    return {s: construir(cargar(s)) for s in TODOS}


@pytest.fixture(scope="module")
def del_video():
    from nudos.prueba_blender import construir_pilotos
    return construir_pilotos([*TODOS, "eslinga-de-andamio"])


def _pasa(r) -> list[float]:
    return [s for s, _, _ in ocurrencias(encontrar_cruces(np.asarray(r.puntos, float), r.h))]


def _dentro(r) -> float:
    """La cuerda (d) entre el primer y el último cruce."""
    s = _pasa(r)
    return max(s) - min(s)


def _tramo(r, desde: float, hasta: float) -> np.ndarray:
    s = np.arange(len(r.puntos)) * r.h
    return np.asarray(r.puntos)[(s > desde) & (s < hasta)]


def _se_aparta(tramo) -> float:
    """Cuánto se aparta de la recta entre sus puntas (d), visto desde arriba."""
    a, b = tramo[0, :2], tramo[-1, :2]
    u = (b - a) / np.linalg.norm(b - a)
    v = tramo[:, :2] - a
    return float(np.abs(v[:, 0] * u[1] - v[:, 1] * u[0]).max())


@pytest.mark.parametrize("slug", SLUGS)
def test_los_mismos_cruces_y_sin_fallas_por_los_dos_lados(modelos, slug):
    m = modelos[slug]
    assert m.fallas == [] and m.apretado.fallas == [] and m.reverso_apretado.fallas == []
    assert m.apretado.secuencia == m.pasos[-1].secuencia
    assert m.reverso_apretado.secuencia == numerada(ap.invertida(m.pasos[-1].secuencia))


@pytest.mark.parametrize("slug", SLUGS)
def test_mas_apretado_que_sin_su_ajuste(modelos, slug):
    m = modelos[slug]
    paso = m.spec.pasos[-1]
    antes = ap.apretar(m.pasos[-1], paso.secuencia, paso.pasadas, **ap._mesa(m.spec, paso))
    assert _dentro(m.apretado) < _dentro(antes) - 4.0


@pytest.mark.parametrize("slug", TODOS)
def test_el_video_termina_como_la_ficha(modelos, del_video, slug, monkeypatch):
    # Desde el último paso del motor, las mismas rondas; y no se compara con el suyo, que deja el nudo abierto.
    m, f = del_video[slug], del_video[slug].pasos[-1]
    dentro = an.cuerda_dentro(m.apretado.puntos, m.apretado.h, m.apretado.reparto)
    ficha = modelos[slug].apretado
    assert dentro < an.cuerda_dentro(ficha.puntos, ficha.h, ficha.reparto) + 1.0      # nunca más flojo
    assert an.aprieta_como_ficha(m.spec) and slug not in an.APRETAR_POR_RONDAS
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    assert ap._con_motor(m.spec, m.spec.pasos[-1], m.pasos[-1], m.spec.pasos[-1].secuencia) is None

    def no(*a, **k):
        raise AssertionError("se comparó con el motor")
    monkeypatch.setattr(an, "aprieta_mas_el_motor", no)
    monkeypatch.setattr(an, "_animar_largo_paso", lambda spec, A, B: an.Animado(B.n, "x", [A.X, B.X], {}, {}, {}, [], {}))
    # Su apretado tiene otra cantidad de nodos que el último paso, y el video los daba por quietos: terminaban flojos.
    assert len(m.apretado.puntos) != len(f.puntos) and not an.apretado_quieto(m)
    a = an.animar_apretado(m.spec, m)
    assert a.modo == "apretar" and a.elige == "ficha" and not a.fallas
    # `prueba-atar` mide ese final, y no lo compara con uno del motor que no existe.
    r = revisar_apretado(m, a)
    assert list(r["dentro"]) == ["ficha"] and "aviso" not in r
    assert abs(r["dentro"]["ficha"] - dentro) < 0.5


def test_la_eslinga_de_andamio_sigue_quieta(del_video):
    # Por ella existe `apretado_quieto`: su apretado es el último paso, y su cola acostada se queda como está.
    m = del_video["eslinga-de-andamio"]
    assert an.apretado_quieto(m) and an.animar_apretado(m.spec, m) is None


@pytest.mark.parametrize("slug", SLUGS)
def test_lo_que_sale_del_nudo_va_derecho(modelos, slug):
    # La cuerda hacía una S al salir del nudo, por el firme y por el chicote.
    m = modelos[slug]
    for r in (m.apretado, m.reverso_apretado):
        s, fin = _pasa(r), (len(r.puntos) - 1) * r.h
        for tramo in (_tramo(r, -1.0, min(s) - 1.0), _tramo(r, max(s) + 1.0, fin + 1.0)):
            assert _se_aparta(tramo) < 0.1


def test_la_mariposa_se_cierra_alrededor_de_la_gaza(modelos):
    m = modelos["mariposa-alpina"]
    for r, paso in ((m.apretado, m.pasos[-1]), (m.reverso_apretado, m.reverso)):
        xy = np.array([c.xy for c in encontrar_cruces(np.asarray(r.puntos), r.h)])
        assert np.ptp(xy, axis=0).max() < 6.5     # en el último paso, 11 d de ancho y 10 de alto
        # La gaza no se come: su punta, donde estaba.
        assert abs(np.asarray(r.puntos)[:, 1].max() - np.asarray(paso.puntos)[:, 1].max()) < 0.5


def test_la_silla_se_cierra_con_los_cotes_junto_al_nudo_y_conserva_sus_gazas(modelos):
    m = modelos["silla-de-bombero"]
    for r, paso in ((m.apretado, m.pasos[-1]), (m.reverso_apretado, m.reverso)):
        X, F = np.asarray(r.puntos), np.asarray(paso.puntos)
        assert abs(X[:, 0].min() - F[:, 0].min()) < 0.5 and abs(X[:, 0].max() - F[:, 0].max()) < 0.5
        xy = np.array([c.xy for c in encontrar_cruces(X, r.h)])
        # De cote a cote, el nudo mide la mitad que en el último paso, y queda parejo: su medio, donde estaba.
        assert np.ptp(xy[:, 0]) < 11.5 and abs(xy[:, 0].mean()) < 1.0
        # Cada cote toca el nudo del centro.
        s = _pasa(r)
        izq, der, centro = _tramo(r, s[0], s[5]), _tramo(r, s[-6], s[-1]), _tramo(r, s[5] + 2.0, s[-6] - 2.0)
        centro = centro[np.abs(centro[:, 0]) < 3.0]
        for cote in (izq, der):
            assert np.linalg.norm(cote[:, None] - centro[None], axis=2).min() < 1.3


def test_las_vueltas_del_nudo_aguja_quedan_juntas(modelos):
    m = modelos["nudo-aguja"]
    for r, paso in ((m.apretado, m.pasos[-1]), (m.reverso_apretado, m.reverso)):
        def filas(q):
            """Las vueltas de abajo (sobre el firme, los cruces 1 a 4) y las de arriba (sobre el tramo que vuelve)."""
            s = _pasa(q)
            return _tramo(q, s[7], s[10]), _tramo(q, s[11], s[13])
        def entre(q):
            a, b = filas(q)
            return abs(a[:, 1].mean() - b[:, 1].mean())
        assert entre(r) < 2.6 and entre(r) < entre(paso) - 2.0


def test_derechos_va_de_lo_sujeto_al_cruce_mas_cercano():
    h = 0.2
    parte = np.full(300, ap.NUDO)
    parte[140:160] = ap.SUJETO
    parte[-ap.FIJOS:] = ap.SUJETO
    borde = int(ap.DERECHO_BORDE / h)
    with mock.patch.object(ap, "ocurrencias", lambda c: [(s, 0, True) for s in (50 * h, 100 * h, 200 * h, 250 * h)]):
        tramos = ap._derechos(parte, h, None)
    esperado = [(ap.FIJOS, 50 - borde), (100 + borde, 140), (159, 200 - borde), (250 + borde, 297)]
    assert all(abs(a - c) <= 1 and abs(b - d) <= 1 for (a, b), (c, d) in zip(tramos, esperado, strict=True))
    parte[-ap.FIJOS:] = ap.COLA      # con el chicote libre, la última recta llega a su punta
    with mock.patch.object(ap, "ocurrencias", lambda c: [(s, 0, True) for s in (50 * h, 100 * h, 200 * h, 250 * h)]):
        assert ap._derechos(parte, h, None)[-1][1] == 299
