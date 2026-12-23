"""Los tres nudos sobre un poste que Gabriel pidió apretar más al ver los 36 terminados (22 dic) y que van por
`apretar.AJUSTES`: el ballestrinque doble, la media llave y dos cotes y el tensor."""
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import animar as an, apretar as ap
from nudos.cruces import encontrar_cruces, ocurrencias

SLUGS = ("ballestrinque-doble", "media-llave-y-dos-cotes", "tensor")


@pytest.fixture(scope="module")
def modelos():
    from nudos.prueba_blender import construir_pilotos
    return construir_pilotos(list(SLUGS))


@pytest.fixture(scope="module")
def antes(modelos):
    """Cada uno apretado sin su fila, como salía."""
    out = {}
    for slug in SLUGS:
        with pytest.MonkeyPatch.context() as mp:
            mp.delitem(ap.AJUSTES, slug)
            out[slug] = ap.apretado_delante(modelos[slug].spec, modelos[slug].pasos[-1])
    return out


def _vueltas(r, spec, detras: bool = True) -> np.ndarray:
    """Dónde pasa la cuerda por el lomo del poste, por detrás o por delante: la x de cada vuelta."""
    X = np.asarray(r.puntos)
    y, z = X[:, 1], X[:, 2] - (spec.anfitrion.radio + 1.0)
    i = np.nonzero((y[:-1] * y[1:] <= 0) & ((z[:-1] > 0) != detras) & (np.abs(z[:-1]) < spec.anfitrion.radio + 1.6))[0]
    return np.sort(X[i, 0])


def _lejos_del_palo(r, spec) -> float:
    """A cuántos d del palo queda el cruce más lejano."""
    X = np.asarray(r.puntos)
    return max(abs(c.xy[1]) for c in encontrar_cruces(X, r.h)) - spec.anfitrion.radio - 1.0


def _se_aparta(tramo) -> float:
    a, b = tramo[0, :2], tramo[-1, :2]
    u = (b - a) / np.linalg.norm(b - a)
    v = tramo[:, :2] - a
    return float(np.abs(v[:, 0] * u[1] - v[:, 1] * u[0]).max())


@pytest.mark.parametrize("slug", SLUGS)
def test_los_mismos_cruces_y_sin_fallas(modelos, slug):
    m = modelos[slug]
    assert m.fallas == [] and m.apretado.fallas == [] and m.apretado is not m.pasos[-1]
    assert m.apretado.secuencia == m.pasos[-1].secuencia


@pytest.mark.parametrize("slug", SLUGS)
def test_mas_apretado_que_sin_su_ajuste(modelos, antes, slug):
    assert modelos[slug].apretado.medidas["largo"] < antes[slug].medidas["largo"]


@pytest.mark.parametrize("slug", SLUGS)
def test_el_video_termina_como_la_ficha(modelos, slug, monkeypatch):
    m = modelos[slug]
    X = an._rondas_como_ficha(m.spec, m.pasos[-1])[-1]
    F, h = np.asarray(m.apretado.puntos), m.pasos[-1].h
    X = X[5 - len(F):]      # el firme del video es más largo
    assert np.linalg.norm(X[:, None] - F[None], axis=2).min(axis=1).max() < h
    # Con el motor también va por rondas, y el video lo aprieta: antes salía sin apretar (22 dic).
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    assert ap._con_motor(m.spec, m.spec.pasos[-1], m.pasos[-1], m.spec.pasos[-1].secuencia) is None
    assert not an.apretado_quieto(m)


def test_el_ultimo_cote_del_ballestrinque_doble_queda_junto_a_las_otras_vueltas(modelos, antes):
    # «Con el ballestrinque doble, el ultimo nudo que se hace, queda junto al resto del nudo al apretar» (Gabriel).
    m = modelos["ballestrinque-doble"]
    hoy, r = antes[m.spec.slug], m.apretado
    assert len(_vueltas(r, m.spec)) == len(_vueltas(r, m.spec, False)) == 4
    # Por delante quedaba a 4 d de la más cercana; por detrás, las cuatro se tocan.
    assert np.diff(_vueltas(hoy, m.spec, False))[0] > 3.5 and np.diff(_vueltas(r, m.spec, False))[0] < 1.8
    assert np.diff(_vueltas(hoy, m.spec)).max() > 1.8 and np.diff(_vueltas(r, m.spec)).max() < 1.25


def test_los_dos_cotes_quedan_juntos_y_contra_el_palo(modelos, antes):
    m = modelos["media-llave-y-dos-cotes"]
    assert _lejos_del_palo(antes[m.spec.slug], m.spec) > 10.0 and _lejos_del_palo(m.apretado, m.spec) < 4.8


@pytest.mark.parametrize("radio, margen", [(0.5, 0.0), (4.375, 0.0), (18.75, 5.0)])
def test_los_cotes_tambien_en_los_postes_de_las_escenas(radio, margen):
    # El asa del balde, los postes de 35 cm y el árbol.
    from nudos.escenas33 import puntas as Q
    X, zc = Q.terminado(Q.LLAVE, radio, margen)          # falla si un paso no tiene los cruces de la ficha
    h = float(np.median(np.linalg.norm(np.diff(X, axis=0), axis=1)))
    assert max(abs(c.xy[1]) for c in encontrar_cruces(X, h)) - radio - 1.0 - margen < 4.8


@pytest.mark.parametrize("arbol", ["tendedero", "tienda"])
def test_en_un_arbol_los_cotes_quedan_junto_a_la_corteza(arbol):
    # Gabriel, 22 dic: «La tercera». Solo en los árboles: la ficha y los demás palos no cambian. `terminado` y la receta
    # del lugar fallan si un cruce cambia o la cuerda dobla a menos de 0,9 d.
    from nudos import lugares as L, piezas_lugar as PL
    from nudos.escenas33 import puntas as Q
    from nudos.construir import construir
    from nudos.spec import cargar, desde_datos
    if arbol == "tendedero":
        spec = Q.ficha_en(Q.LLAVE, 18.75, Q.MARGEN_ARBOL)
        X = Q.terminado(Q.LLAVE, 18.75, Q.MARGEN_ARBOL)[0]
        assert L.ARBOLES_R == 18.75
    else:
        spec = desde_datos(PL.datos_lugar(Q.LLAVE)[0], "el árbol de la tienda")
        final = construir(spec).pasos[-1]
        r = ap.apretado_delante(spec, final)
        assert L.ARBOL_TIENDA_R == spec.anfitrion.radio == 12.5
        assert r is not final and not r.fallas
        X = np.asarray(r.puntos, float)
        # Sin el gancho: la cuerda que baja del tronco entra al nudo sin pasarse y volver a subir (con él, 0,42 d).
        s = np.arange(len(X)) * r.h
        sale = float(s[np.argmax((s > 0.35 * s[-1]) & (X[:, 1] < -spec.anfitrion.radio - 0.3))])
        entra = min(q for q, _, _ in ocurrencias(encontrar_cruces(X, r.h)) if q > sale)
        baja = X[(s >= sale) & (s <= entra), 1]
        assert baja[-1] - baja.min() < 0.2
    h = float(np.median(np.linalg.norm(np.diff(X, axis=0), axis=1)))
    lejos = [-c.xy[1] - spec.anfitrion.radio - 1.0 for c in encontrar_cruces(X, h)]
    assert max(lejos) < 7.0 and min(q for q in lejos if q > 0.0) < 3.0
    ficha = cargar(Q.LLAVE)
    assert ap.ajuste_de(ficha) == ap.AJUSTES[Q.LLAVE] and ap.ajuste_de(Q.ficha_en(Q.LLAVE, 4.375)) == ap.AJUSTES[Q.LLAVE]


def test_el_tensor_queda_tenso_y_con_el_lazo_afuera(modelos, antes):
    m = modelos["tensor"]
    r, F = m.apretado, np.asarray(m.pasos[-1].puntos)
    X, s = np.asarray(r.puntos), np.arange(len(r.puntos)) * r.h
    pasa = [q for q, _, _ in ocurrencias(encontrar_cruces(X, r.h))]
    assert _se_aparta(X[s < min(pasa) - 1.0]) < 0.3                                 # el firme
    # La cuerda que baja al palo: del último cruce antes de él, al palo.
    def baja(q):
        Y, t = np.asarray(q.puntos), np.arange(len(q.puntos)) * q.h
        llega = t[np.argmax((t > 60.0) & (Y[:, 1] < m.spec.anfitrion.radio))]
        return _se_aparta(Y[(t > llega - 10.0) & (t < llega)])
    assert baja(antes["tensor"]) > 0.8 and baja(r) < 0.4
    # El lazo no se sale: es el que se jala para soltarlo.
    lazo = lambda Y: Y[(Y[:, 0] > -1.0) & (Y[:, 0] < 4.0), 1].max()
    assert lazo(X) > lazo(F) - 1.0


def test_gana_la_mas_corta_o_la_ultima():
    assert ap._gana(10.0, None, {}) and ap._gana(9.0, 10.0, {}) and not ap._gana(11.0, 10.0, {})
    assert ap._gana(11.0, 10.0, {"ultima": True})


def test_el_chicote_va_con_la_vuelta_de_la_que_sale():
    # La vuelta ya paró (a la altura 2) y el chicote sigue en 1: la mano lo lleva hasta ella, y no más rápido que `corre`.
    u = np.linspace(0.0, 10.0, 51)
    Y = np.zeros((51, 3))
    Y[u <= 6.5, 0] = 2.0
    Y[u > 6.5, 0] = 1.0
    mano = np.zeros((51, 2))
    ap._con_su_vuelta(mano, np.array([1.0, 0.0]), 0.01, 0.4, u, Y, 6.0)
    assert (mano[u <= 6.0] == 0.0).all() and np.allclose(mano[u > 6.5], [0.01, 0.0])
    assert np.allclose(mano[(u > 6.0) & (u <= 6.5)], 0.0)


def test_apretado_quieto_solo_da_por_apretado_por_rondas_a_los_de_la_tabla():
    r = lambda n: SimpleNamespace(puntos=np.zeros((n, 3)))
    m = lambda slug, a, b: SimpleNamespace(spec=SimpleNamespace(slug=slug), pasos=[a], apretado=b)
    assert an.apretado_quieto(m("rizo", r(10), r(8))) and not an.apretado_quieto(m("tensor", r(10), r(8)))
    assert an.apretado_quieto(m("tensor", r(10), r(10))) and an.apretado_quieto(m("tensor", r(10), None))


def test_si_el_apretado_no_llega_a_la_ficha_se_repite_firme(monkeypatch):
    # El remate del tensor ajustable paraba a 1,6 d de las vueltas y llegaba a ellas de un salto, en los últimos cuadros.
    from nudos.fisica import atar
    X = np.column_stack([np.arange(20) * 0.2, np.zeros(20), np.full(20, 0.5)])
    B = an.PoseVideo(n=4, X=X, h=0.2, o=0.0, largo=3.8, cola=0.0, ficha=X, h_ficha=0.2, resaltado=None, esperada=None,
                     modo="firme", apretar=[X, X])
    pedidos = []

    def tramo(A, B, firme=False):
        pedidos.append(firme)
        return an.Tramo(4, "apretar", X.copy(), X.copy(), [SimpleNamespace(G=X, firme=firme) for _ in range(30)], {"apretar": (0, 29)})

    def seguir(x0, g, solido=None, desde=None):
        return SimpleNamespace(X=[X, X + [lejos[g[0].firme], 0.0, 0.0]], esperas=0, newton=0, medio=None)
    monkeypatch.setattr(an, "_tramo_apretar", tramo)
    monkeypatch.setattr(an, "_huella_guia", lambda tr: tr.guia[0].firme)
    monkeypatch.setattr(atar, "seguir", seguir)
    monkeypatch.setattr(atar, "comprobar", lambda *a, **k: [])
    monkeypatch.setattr(atar, "saltos", lambda Y: [0.0])
    for lejos, espera in (({False: 0.1, True: 0.0}, [False]), ({False: 1.6, True: 0.05}, [False, True])):
        pedidos.clear()
        a = an.animar_largo(B, B)
        assert pedidos == espera and a.fallas == []
    lejos = {False: 0.5, True: 0.9}           # si firme queda más lejos, el de antes
    assert an.animar_largo(B, B).medidas["distancia_final"] == pytest.approx(0.5)
