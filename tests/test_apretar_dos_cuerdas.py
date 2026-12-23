"""El terminado de los tres nudos de dos cuerdas que llevan una mano al apretarse (`apretar.AJUSTES`). Gabriel, 22 dic, al
revisar los terminados: «las vueltas del pescador doble quedan más juntas y apretadas, similar al prusik, y el resto que no
mencioné le falta apretarlos más». Que el video termine igual y sin fallas en ningún cuadro lo mira test_ajustes_apretado.py."""
import numpy as np
import pytest

from nudos import animar, apretar as ap
from nudos.cruces import encontrar_cruces, numerada, ocurrencias
from nudos.libre import Reparto

TRES = ("pescador-doble", "pescador", "vuelta-de-escota")


@pytest.fixture(scope="module")
def modelos():
    """Como van en la ficha impresa, sin el motor: es lo que aprobó Gabriel."""
    from nudos.procesos import construir_varios
    from nudos.spec import cargar
    return {m.spec.slug: m for m in construir_varios([cargar(s) for s in TRES])}


def caras(m):
    return (m.pasos[-1], m.apretado), (m.reverso, m.reverso_apretado)


def _dentro(r):
    return animar.cuerda_dentro(r.puntos, r.h, r.reparto)


def pasadas(r):
    """Por cuerda, sus pasadas sobre los dos firmes, de adentro (donde se tocan los dos nudos) hacia afuera: (si va por
    encima, la distancia al medio a lo largo del eje, los puntos de la pasada)."""
    X, rep = np.asarray(r.puntos), r.reparto
    cruces = encontrar_cruces(X, r.h, rep.seguido)
    medio = np.mean([c.xy for c in cruces], axis=0)
    eje = X[ap.FIJOS, :2] - X[0, :2]
    eje = eje / np.linalg.norm(eje)
    out = [[], []]
    for k, encima, ss in ap._pasadas(X, r.h, rep, cruces):
        en = X[int(min(ss) / r.h) - 1:int(max(ss) / r.h) + 3]
        out[k].append((encima, abs(float((en[:, :2].mean(axis=0) - medio) @ eje)), en))
    return [sorted(p, key=lambda q: q[1]) for p in out]


@pytest.mark.parametrize("slug", TRES)
def test_los_mismos_cruces_y_sin_fallas_por_las_dos_caras(modelos, slug):
    m = modelos[slug]
    assert m.fallas == []
    for paso, r in caras(m):
        assert r is not paso and r.fallas == []
        assert r.secuencia == paso.secuencia == r.esperada
    assert m.reverso_apretado.secuencia == numerada(ap.invertida(m.pasos[-1].secuencia))


@pytest.mark.parametrize("slug", TRES)
def test_aprietan_mas_que_las_rondas_solas(modelos, slug):
    # Las de antes del 22 dic, que dejaban los nudos separados y la gaza abierta. Se mide la cuerda entre el primer y el
    # último cruce: el largo entero cuenta también los chicotes, que ahora son más largos.
    m = modelos[slug]
    paso = m.spec.pasos[-1]
    solas = ap.apretar(m.pasos[-1], paso.secuencia, paso.pasadas)
    assert _dentro(m.apretado) < _dentro(solas) - 8.0


def test_las_vueltas_del_pescador_doble_van_lado_a_lado_y_pegadas(modelos):
    for _, r in caras(modelos["pescador-doble"]):
        for p in pasadas(r):
            assert len(p) == 5       # dos vueltas y media: tres pasadas por una cara y dos por la otra
            for cara in (True, False):
                x = [q[1] for q in p if q[0] == cara]
                assert len(x) in (2, 3)
                # Del medio de una pasada al de la siguiente, y van en diagonal: pegadas quedan de 0,5 a 2,1 d. Las rondas
                # solas las dejaban de 2,8 a 7,9 d.
                assert all(0.4 < b - a < 2.3 for a, b in zip(x, x[1:]))


@pytest.mark.parametrize("slug", ["pescador-doble", "pescador"])
def test_los_dos_nudos_corren_hasta_tocarse(modelos, slug):
    for _, r in caras(modelos[slug]):
        azul, crema = pasadas(r)
        cerca = min(np.linalg.norm(a[2][:, None] - c[2][None], axis=2).min() for a in azul[:2] for c in crema[:2])
        assert cerca < 1.4       # de eje a eje; un grueso es 1 d


def _gaza(r):
    """El ancho de la gaza de la gruesa (de eje a eje, entre su chicote y su firme) y la punta, a lo largo del firme."""
    a, b = r.reparto.tramos[0]
    G = np.asarray(r.puntos)[a:b + 1, :2]
    eje = G[ap.FIJOS] - G[0]
    eje = eje / np.linalg.norm(eje)
    return abs(float((G[-1] - G[0]) @ [-eje[1], eje[0]])), float(((G - G[0]) @ eje).max())


def test_la_gaza_de_la_escota_se_cierra_y_la_delgada_se_cine_a_ella(modelos):
    m = modelos["vuelta-de-escota"]
    cuello = ap.AJUSTES["vuelta-de-escota"]["gaza"]["cuello"]
    for paso, r in caras(m):
        (ancho0, punta0), (ancho, punta) = _gaza(paso), _gaza(r)
        assert ancho == pytest.approx(cuello * ancho0, abs=0.1)
        assert punta < punta0 - 2.0          # la gaza se acorta hacia el firme, que no se mueve de lugar
        assert np.allclose(r.puntos[:3], paso.puntos[:3], atol=0.02)
        # La delgada, dentro del nudo: 24,8 y 26,0 d con las rondas solas, y 20,2 con el motor, que era el video.
        assert animar.cuerpo_cuerdas(r.puntos, list(r.reparto.tramos))[1] < 20.2


def test_la_rigidez_quita_una_esquina_y_no_encoge_una_vuelta():
    recta = np.c_[np.arange(41) * 0.2, np.zeros(41), np.zeros(41)]
    libre = np.ones(41, bool)
    X = recta.copy()
    ap._rigidez(X, 0.05, libre, Reparto.una(41))
    assert np.allclose(X, recta)
    X[20, 1] = 0.1
    ap._rigidez(X, 0.05, libre, Reparto.una(41))
    assert 0 < X[20, 1] < 0.08
    t = np.linspace(0, 2 * np.pi, 41)
    vuelta = np.c_[np.cos(t), np.sin(t), np.zeros(41)]
    X = vuelta.copy()
    for _ in range(60):
        ap._rigidez(X, 0.05, libre, Reparto.una(41))
    assert np.abs(np.linalg.norm(X[5:-5], axis=1) - 1).max() < 0.01


def _con_tres_de_chicote(monkeypatch, X, h, sale):
    """Una sola pasada en `sale`: lo que sigue es el chicote."""
    monkeypatch.setattr(ap, "encontrar_cruces", lambda *a: None)
    monkeypatch.setattr(ap, "ocurrencias", lambda c: [(s, 0, True) for s in sale])


def test_el_chicote_sigue_derecho_con_la_cuerda_que_solto_el_nudo(monkeypatch):
    h, N = 0.2, 101
    X = np.c_[np.arange(N) * h, np.zeros(N), np.full(N, 0.5)]
    u, rep = np.arange(N) * h, Reparto.una(N)
    _con_tres_de_chicote(monkeypatch, X, h, [17.0])
    assert ap._alarga(None, X, u, h, rep, [60.0])[0] is X
    Y, v, r = ap._alarga({"largo": 8.0}, X, u, h, rep, [60.0])
    assert Y[-1] == pytest.approx([25.0, 0.0, 0.5], abs=h) and np.allclose(Y[:N], X) and len(r.cuerda) == len(v) == len(Y)
    assert np.allclose(np.diff(v), h)
    assert len(ap._alarga({"largo": 8.0}, X, u, h, rep, [21.0])[0]) - N in (4, 5)     # solo lo que el nudo soltó
    assert len(ap._alarga({"largo": 2.0}, X, u, h, rep, [60.0])[0]) == N


def test_el_chicote_dobla_de_a_poco_hasta_seguir_al_otro_firme(monkeypatch):
    # La primera cuerda sale en diagonal y bajando; el firme de la otra sale hacia la derecha.
    h, N = 0.2, 51
    s = np.arange(N) * h
    una = np.c_[s * 0.6, s * 0.64, 0.5 + (s[-1] - s) * 0.48]
    otra = np.c_[40.0 - s, np.full(N, -5.0), np.full(N, 0.5)]
    X, u = np.vstack([una, otra]), np.arange(2 * N) * h
    rep = Reparto(np.r_[np.zeros(N, int), np.ones(N, int)], np.ones(2 * N))
    _con_tres_de_chicote(monkeypatch, X, h, [7.0, N * h + 9.9])      # la otra no tiene cuerda de más: queda igual
    Y, _, r = ap._alarga({"largo": 9.0, "junto": True}, X, u, h, rep, [60.0, N * h])
    a, b = r.tramos[0]
    P = Y[a:b + 1]
    paso = np.diff(P, axis=0)
    assert np.allclose(np.linalg.norm(paso, axis=1), h, atol=1e-6)                    # ni se estira ni se encoge
    t = paso / h
    assert np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1)).max() < h / 0.9        # ni hace una esquina
    assert P[:, 2].min() >= 0.5 - 1e-9 and t[-1] == pytest.approx([1.0, 0.0, 0.0], abs=0.02)


@pytest.mark.parametrize("slug", TRES)
def test_los_chicotes_son_mas_largos_y_la_punta_se_ve(modelos, slug):
    # Las fichas piden que sobre el ancho o el largo de la mano: en la imagen va lo más largo que cabe sin alejarla.
    m = modelos[slug]
    x, y = m.spec.terminado.encuadre.x, m.spec.terminado.encuadre.y
    for i, (_, r) in enumerate(caras(m)):
        X = np.asarray(r.puntos)
        pasa = np.array([s for s, _, _ in ocurrencias(encontrar_cruces(X, r.h, r.reparto.seguido))])
        for a, b in r.reparto.tramos:
            queda = b * r.h - pasa[(pasa >= a * r.h) & (pasa <= b * r.h)].max()
            assert queda > ap.AJUSTES[slug]["chicote"]["largo"] - 0.6
            px, py = X[b, 0] * (-1 if i else 1), X[b, 1]
            # La imagen deja 1 d de margen alrededor del encuadre (render/escena.js).
            assert x[0] - 1 < px < x[1] + 1 and y[0] - 1 < py < y[1] + 1


def test_entre_dos_rondas_la_cuerda_corre_por_la_curva_y_no_corta_camino():
    # La misma vuelta, con la cuerda 0,8 d más adelante: el nodo i pasa de un punto de ella a otro.
    def vuelta(desde, hasta):
        s = np.linspace(desde, hasta, 31)
        return np.c_[np.cos(s), np.sin(s), np.zeros(31)], s
    antes, ahora = vuelta(0.0, 3.0), vuelta(0.0, 2.2)
    formas = animar._entre_rondas([antes], [ahora])
    assert len(formas) == animar.ENTRE_RONDAS and formas[-1][0] is ahora
    assert all(np.abs(np.linalg.norm(Y, axis=1) - 1).max() < 0.01 for ((Y, _),) in formas)
    recta = (antes[0] + ahora[0]) / 2
    assert np.abs(np.linalg.norm(recta, axis=1) - 1).max() > 0.05      # nodo a nodo, por dentro de la vuelta
