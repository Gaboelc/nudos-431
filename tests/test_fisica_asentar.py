"""T15d: asentar y apretar con el motor (nudos/fisica/asentar.py y nudos/fisica/manos.py)."""
from __future__ import annotations

import math

import numpy as np
import pytest

from nudos.fisica.asentar import (FACTOR_AHORCADO, TENSIONES, apretar, asentar, contacto, material_de,
                                  separar, tensiones_de_amarre)
from nudos.fisica.contacto import ContactoCompuesto, Franja, MallaContacto
from nudos.fisica.manos import Manos, para_apretar, sostener
from nudos.fisica.materiales import CUERDA_8MM
from nudos.libre import Reparto


def cuerda_recta(desde, hasta, h=0.2):
    desde, hasta = np.asarray(desde, float), np.asarray(hasta, float)
    n = int(round(np.linalg.norm(hasta - desde) / h))
    return desde + np.linspace(0, 1, n + 1)[:, None] * (hasta - desde)


def test_el_material_de_una_cuerda_mas_gruesa():
    m = material_de(1.5)
    assert m.EA == pytest.approx(CUERDA_8MM.EA * 2.25)
    assert m.EI == pytest.approx(CUERDA_8MM.EI * 1.5 ** 4)
    assert m.peso_por_d == pytest.approx(CUERDA_8MM.peso_por_d * 2.25)
    assert material_de(1.0) is CUERDA_8MM


def test_dos_grosores_chocan_a_la_suma_de_sus_radios():
    """Una cuerda de 1,5 y una de 1 cruzadas: el contacto compuesto pone la barrera entre sus
    ejes a 1,25 (la suma de los radios) y cada una apoyada en la mesa a su radio."""
    a = cuerda_recta((-6, 0, 0.75), (6, 0, 0.75))
    b = cuerda_recta((0, -6, 0.5), (0, 6, 0.5))
    X = np.vstack([a, b])
    cortes = np.array([0, len(a), len(a) + len(b)])
    c = contacto(X, cortes, [1.5, 1.0])
    assert isinstance(c, ContactoCompuesto)
    assert len(c.partes) == 3            # la gruesa, la delgada y las dos juntas
    # Separadas (la gruesa a 2,0 sobre la delgada), ninguna barrera de una contra la otra.
    Y = X.copy()
    Y[:len(a), 2] = 0.5 + 2.0
    E_lejos = c.barrera(Y, 1.0, 0)
    # A 1,2 (menos que 1,25 · 0,95 = 1,19 no se puede, pero dentro de la franja sí hay barrera).
    Y[:len(a), 2] = 0.5 + 1.25
    assert c.barrera(Y, 1.0, 0) > E_lejos
    # El paso que las lleva a 1,1 se recorta antes de 0,95 · 1,25.
    Z = Y.copy()
    Z[:len(a), 2] = 0.5 + 1.1
    t = c.paso_libre(Y, Z)
    assert 0 < t < 1
    altura = 0.5 + 1.25 + t * (1.1 - 1.25)
    assert altura - 0.5 >= 0.95 * 1.25 - 1e-6


def test_el_contacto_compuesto_da_lo_que_dice_su_gradiente():
    a = cuerda_recta((-3, 0, 0.75), (3, 0, 0.75), h=0.5)
    b = cuerda_recta((0, -3, 0.5), (0, 3, 0.5), h=0.5)
    X = np.vstack([a, b])
    X[:len(a), 2] = 0.5 + 1.27
    c = contacto(X, np.array([0, len(a), len(a) + len(b)]), [1.5, 1.0])
    x = X.ravel()
    E, g, H = c.barrera(x, 1.0)
    h = 1e-7
    for i in np.flatnonzero(np.abs(g) > 1e-9)[:6]:
        u = np.zeros_like(x)
        u[i] = h
        assert (c.barrera(x + u, 1.0, 0) - c.barrera(x - u, 1.0, 0)) / (2 * h) == pytest.approx(g[i], rel=1e-4)
    assert H.shape == (x.size, x.size)


def test_el_contacto_compuesto_suma_sus_mallas_una_por_una():
    """La barrera y el roce compuestos, contra la suma de antes de la 24, bit a bit; con orden 1, lo
    tercero es la función que da el Hessiano."""
    import scipy.sparse as sp
    a = cuerda_recta((-3, 0, 0.75), (3, 0, 0.75), h=0.5)
    b = cuerda_recta((0.02, -3, 0.5), (0.02, 3, 0.5), h=0.5)
    X = np.vstack([a, b])
    X[:len(a), 2] = 0.5 + 1.27
    c = contacto(X, np.array([0, len(a), len(a) + len(b)]), [1.5, 1.0])
    roce = c.roce_retrasado(X, 1.0)
    y = (X + [0.003, 0.002, -0.001] * np.r_[np.zeros(len(a)), np.ones(len(b))][:, None]).ravel()
    partes = [(malla.barrera, (1.0,), nodos, gl, P) for malla, nodos, gl, P in c.partes]
    partes_roce = [(r.evaluar, (), nodos, gl, P) for r, nodos, gl, P in roce.partes if len(r)]
    assert len(partes) == 3 and len(partes_roce) >= 2
    for f, de in ((lambda o: c.barrera(y, 1.0, o), partes), (lambda o: roce.evaluar(y, o), partes_roce)):
        E, E0, g, H = 0.0, 0.0, np.zeros(y.size), sp.csr_matrix((y.size, y.size))
        for parte, otros, nodos, gl, P in de:
            r = parte(c._sub(y, nodos), *otros, 2)
            E0 += parte(c._sub(y, nodos), *otros, 0)
            E += r[0]
            g[gl] += r[1]
            H = H + (P.T @ r[2] @ P).tocsr()
        H.sort_indices()
        E1, g1, hessiano = f(1)
        E2, g2, H2 = f(2)
        assert f(0) == E0 and E1 == E2 == E > 0 and g.tobytes() == g1.tobytes() == g2.tobytes()
        for h in (hessiano(), H2):
            assert h.data.tobytes() == H.data.tobytes() and h.indices.tobytes() == H.indices.tobytes()


def test_las_energias_se_suman_de_a_una():
    """El `sum` de Python suma los flotantes con corrección desde la 3.12: daría otra cosa."""
    from nudos.fisica.contacto import _juntar
    partes = [(e, None, None) for e in (1e16, 1.0, -1e16)]
    assert _juntar(3, partes, 0) == 0.0
    assert _juntar(3, [((e, np.zeros(3), None), slice(None), None) for e, _, _ in partes], 1)[0] == 0.0


def test_con_un_grosor_el_contacto_es_una_malla():
    X = cuerda_recta((-3, 0, 0.5), (3, 0, 0.5))
    assert isinstance(contacto(X, np.array([0, len(X)]), [1.0]), MallaContacto)


def test_sostener_el_firme_y_el_chicote():
    m = sostener(np.array([0, 10, 25]), 25)
    assert m.fijos.tolist() == [0, 1, 2, 7, 8, 9, 10, 11, 12, 22, 23, 24]
    assert not m.fuerzas.any()


def test_para_apretar_sostiene_la_gaza_y_tira_del_firme():
    """Una cuerda que baja al nudo, sale a una gaza que vuelve al nudo y sale como chicote: se
    sostienen la gaza y el chicote y se tira del firme, hacia donde viene, y del chicote, más
    suave. Lo que está cerca del cruce no se sostiene."""
    firme = cuerda_recta((0, 20, 0.5), (0, 0.2, 0.5))
    izquierda = cuerda_recta((0, 0, 0.5), (-3, -15, 0.5))[1:]
    derecha = cuerda_recta((-3, -15, 0.5), (1, 0, 0.5))[1:]
    chicote = cuerda_recta((1, 0, 0.5), (1, -3, 0.5))[1:]
    X = np.vstack([firme, izquierda, derecha, chicote])
    m = para_apretar(X, np.array([0, len(X)]), [(0.0, 0.0)], 60.0)
    assert np.allclose(m.fuerzas[0], [0, 60.0, 0])        # el firme, hacia donde viene
    assert np.allclose(m.fuerzas[-1], [0, -20.0, 0])      # el chicote, con un tercio
    assert np.count_nonzero(np.linalg.norm(m.fuerzas, axis=1)) == 2
    gaza = np.arange(len(firme), len(firme) + len(izquierda) + len(derecha))
    lejos = gaza[np.linalg.norm(X[gaza, :2], axis=1) > 6.0]
    assert set(lejos) <= set(m.fijos.tolist())             # la gaza, sostenida
    cerca = np.flatnonzero(np.linalg.norm(X[:, :2], axis=1) <= 6.0)
    assert not set(cerca) & set(m.fijos.tolist())          # el nudo, libre
    assert 0 not in m.fijos                                 # el firme no se sostiene


def test_para_apretar_sin_lazos_sostiene_el_firme_y_tira_del_chicote():
    """Sin lazos (como el nudo simple o el ballestrinque), el firme queda sostenido en su punta
    y donde entra al nudo, y se tira del chicote: el nudo no viaja mientras se aprieta."""
    firme = cuerda_recta((0, 20, 0.5), (0, 0.2, 0.5))
    chicote = cuerda_recta((0, 0, 0.5), (10, 0, 0.5))[1:]
    X = np.vstack([firme, chicote])
    m = para_apretar(X, np.array([0, len(X)]), [(0.0, 0.0)], 60.0)
    entra = int(np.argmax(np.linalg.norm(X[:, :2], axis=1) <= 6.0))
    assert m.fijos.tolist() == [0, 1, 2, entra - 3, entra - 2, entra - 1]
    assert np.allclose(m.fuerzas[-1], [60.0, 0, 0])
    assert np.count_nonzero(np.linalg.norm(m.fuerzas, axis=1)) == 1


def test_las_tensiones_de_un_amarre():
    hitos = {"inicio": 2.0, "vuelta-1": 4.0, "vuelta-3": 8.0, "ahorcado-1": 9.0, "ahorcado-3": 12.0}
    T = tensiones_de_amarre(100, hitos, 0.2, 14.0, "apretada")
    s = np.arange(100) * 0.2
    assert np.all(T[s < 8.0] == TENSIONES["apretada"])
    assert np.all(T[(s >= 8.0) & (s < 12.0)] == TENSIONES["apretada"] * FACTOR_AHORCADO)
    assert np.all(T[(s >= 12.0) & (s < 14.0)] == TENSIONES["apretada"])
    assert np.all(T[s >= 14.0] == 0.0)


def test_separar_deja_cada_par_a_su_distancia():
    """Dos tramos que se atraviesan en el trazado quedan separados, sin atravesar la mesa."""
    a = cuerda_recta((-5, 0, 0.5), (5, 0, 0.5))
    b = cuerda_recta((0, -5, 0.5), (0, 5, 0.5))
    b[:, 2] = 0.5 + 0.6 * np.exp(-(b[:, 1] / 2) ** 2)    # sube, pero no lo bastante
    X = np.vstack([a, b])
    rep = Reparto(np.r_[np.zeros(len(a), int), np.ones(len(b), int)], np.ones(len(X)))
    Y = separar(X, 0.2, rep)
    c = contacto(Y, np.array([0, len(a), len(X)]), [1.0, 1.0])
    assert c.distancia_minima(Y) > 0.95
    assert Y[:, 2].min() >= 0.5 - 1e-12


def test_asentar_un_tramo_que_cruza_otro_lo_apoya():
    """Un tramo trazado alto sobre otro, sin memoria y con sus puntas sostenidas, baja hasta
    tocarlo; los dos quedan sobre la mesa y la cuerda deja de moverse."""
    a = cuerda_recta((-8, 0, 0.5), (8, 0, 0.5))
    b = cuerda_recta((0, -8, 0.5), (0, 8, 0.5))
    b[:, 2] = 0.5 + 1.6 * np.exp(-(b[:, 1] / 3) ** 2)
    X = np.vstack([a, b])
    cortes = np.array([0, len(a), len(X)])
    m = sostener(cortes, len(X))
    r = asentar(X, cortes, [1.0, 1.0], m, memoria=False, largos=np.full(len(X), 0.2))
    assert r.quieto
    medio = len(a) + len(b) // 2
    debajo = len(a) // 2
    # Tocándolo: dentro de la franja de la barrera, sin bajar de dmin.
    assert 0.95 - 1e-9 <= r.X[medio, 2] - r.X[debajo, 2] < 1.05
    assert r.X[medio, 2] < X[medio, 2] - 0.5
    assert np.abs(r.X[:len(a), 2] - 0.5).max() < 0.1


def test_apretar_dos_veces_da_lo_mismo():
    a = cuerda_recta((-8, 0, 0.5), (8, 0, 0.5))
    b = cuerda_recta((0, -8, 0.5), (0, 8, 0.5))
    b[:, 2] = 0.5 + 1.2 * np.exp(-(b[:, 1] / 3) ** 2)
    X = np.vstack([a, b])
    rep = Reparto(np.r_[np.zeros(len(a), int), np.ones(len(b), int)], np.ones(len(X)))
    r1 = apretar(X, rep, None, [(0.0, 0.0)], 20.0)
    r2 = apretar(X, rep, None, [(0.0, 0.0)], 20.0)
    assert np.array_equal(r1.X, r2.X)


# --- El nudo simple apretado, contra los nudos ideales (Pieranski y otros) ---

# Pieranski, Przybyl y Stasiak, «Tight open knots» (Eur. Phys. J. E 6, 123, 2001): con una
# cuerda ideal (perfectamente flexible, de diámetro D, sin roce), el nudo simple más apretado
# gasta Λ = (L − L')/D = 10,1, donde L es el largo de la cuerda y L' la distancia entre sus
# puntas tiradas hacia afuera. Con cuerda de verdad se midió 10,35 (Diao y otros), por el roce.
LAMBDA_IDEAL = 10.1


def test_el_nudo_simple_apretado_gasta_lo_que_dice_pieranski(monkeypatch):
    """El último paso del nudo simple, asentado con el motor, con el firme sostenido en su
    punta y el chicote tirado con 60 N hacia el otro lado, sin roce. Una cuerda con rigidez no
    llega al ideal, pero el motor no puede pasarlo: solo la deja comprimirse hasta dmin (0,95)."""
    from nudos.libre import construir_paso
    from nudos.spec import cargar
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    spec = cargar("simple")
    r = construir_paso(spec.pasos[-1], None, ())
    X = r.puntos
    N = len(X)
    d = X[-1] - X[0]
    d[2] = 0
    fuerzas = np.zeros((N, 3))
    fuerzas[-1] = 60.0 * d / np.linalg.norm(d)
    a = asentar(X, np.array([0, N]), [1.0], Manos(np.arange(3), fuerzas, None),
                memoria=False, roce=False, max_pasos=60)
    L = float(np.sum(np.linalg.norm(np.diff(a.X, axis=0), axis=1)))
    Lp = float(np.linalg.norm(a.X[-1] - a.X[0]))
    lam = L - Lp
    print(f"Λ = {lam:.2f} (ideal {LAMBDA_IDEAL}, cuerda real 10,35)")
    assert 0.95 * LAMBDA_IDEAL <= lam <= 1.1 * LAMBDA_IDEAL


def test_la_vuelta_de_escota_con_el_motor_no_dobla_de_mas(monkeypatch):
    """T15f: `separar` no llegaba nunca a dejar todos los tramos de su largo en el paso 4 de la
    vuelta de escota, y a las 2000 vueltas la gruesa doblaba con radio 0,86 en el seno, que la
    memoria guardaba. Ahora se queda con la mejor vuelta sin choques ni dobleces."""
    from nudos.libre import LIMITES_MOTOR, construir_paso
    from nudos.spec import cargar
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    spec = cargar("vuelta-de-escota")
    r = construir_paso(spec.pasos[3], spec.anfitrion, spec.cuerdas)
    assert r.fallas == []
    assert r.medidas["curvatura_min"] >= LIMITES_MOTOR["curvatura_min"] + 0.1


# --- Antes de T19: los nudos cuya cuerda de partida va apretada ---

def _con_vuelta(radio=1.0, h=0.2):
    """Una cuerda sobre la mesa que va, vuelve por una media vuelta de `radio` y sigue al revés,
    a 2·radio de sí misma, cada h. Devuelve la cuerda y qué nodos son de la media vuelta."""
    ida = cuerda_recta((-6, -radio, 0.5), (0, -radio, 0.5), h)
    t = np.linspace(-math.pi / 2, math.pi / 2, int(round(math.pi * radio / h)) + 1)[1:-1]
    vuelta = np.column_stack([radio * np.cos(t), radio * np.sin(t), np.full(len(t), 0.5)])
    vuelve = cuerda_recta((0, radio, 0.5), (-6, radio, 0.5), h)
    X = np.vstack([ida, vuelta, vuelve])
    quietos = np.zeros(len(X), bool)
    quietos[len(ida):len(ida) + len(vuelta)] = True
    return X, quietos


def test_separar_no_mueve_los_puntos_quietos():
    """Lo que la plantilla traza quieto (el amarre diagonal, el adujado) no se mueve al separar,
    aunque se doble más que RADIO_PARTIDA: la plantilla ya lo traza sin choques. Sin quietos,
    separar abre la vuelta de radio 1."""
    X, quietos = _con_vuelta()
    Y = separar(X, 0.2, quietos=quietos)
    assert np.array_equal(Y[quietos], X[quietos])
    Z = separar(X, 0.2)
    assert np.abs(Z[quietos] - X[quietos]).max() > 0.01


def test_el_amarre_diagonal_con_el_motor_no_dobla_su_vuelta_de_braza(monkeypatch):
    """Separar doblaba con radio 0,47 la vuelta de braza del amarre diagonal, que la plantilla
    traza quieta, y la IPC no podía partir de ahí. Sin moverla, el paso 2 sale sin fallas."""
    from nudos.plantillas.pasos import construir_paso, geometria
    from nudos.spec import cargar
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    spec = cargar("amarre-diagonal")
    g = geometria(spec)
    r = construir_paso(2, g, g.cuerda(), spec.pasos[1].hasta, spec.pasos[0].hasta)
    assert r.fallas == []


def test_el_amarre_cuadrado_con_el_motor_deja_el_firme_pegado_al_palo(monkeypatch):
    """Con el motor, el firme del amarre cuadrado va pegado al palo de abajo donde los ahorcados
    lo atrapan, sin zigzag: la plantilla lo sube al palo de arriba con una curva que separar no
    tiene que redondear (amarre.SEPARA_TREPA). El 29 nov, separar cortaba camino por esa esquina
    (de radio 0,67), despegaba el firme casi un diámetro del palo y la cuerda que sobraba quedaba
    en zigzag, que la memoria guardaba: en el paso 2, un nodo quedaba 0,26 d fuera de la recta de
    sus vecinos, y la comprobación de la curvatura no lo veía (mide cada dos tramos)."""
    from nudos.anfitrion import Cruz
    from nudos.plantillas.amarre import cuerda_y_medidas
    from nudos.plantillas.pasos import construir_paso, geometria
    from nudos.spec import cargar
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    spec = cargar("amarre-cuadrado")
    g = geometria(spec)
    r = construir_paso(2, g, g.cuerda(), spec.pasos[1].hasta, spec.pasos[0].hasta)
    assert r.fallas == []
    X = r.puntos
    assert np.linalg.norm(X[2:] - 2 * X[1:-1] + X[:-2], axis=1).max() < 0.12
    cruz = Cruz(spec.anfitrion)
    y = -cuerda_y_medidas(spec.plantilla, cruz)[2][0]["del"]   # donde lo cruza el primer ahorcado
    _, _, radio = cruz.abajo(X)
    # Bajo el primer ahorcado, que tapa medio diámetro a cada lado.
    firme = (np.abs(X[:, 0]) < 0.3) & (X[:, 2] > cruz.zb) & (np.abs(X[:, 1] - y) < 0.5)
    assert firme.sum() >= 4 and radio[firme].max() < cruz.rb + 0.1


def test_si_separar_no_puede_el_motor_parte_de_la_cuerda_relajada(monkeypatch):
    """Si separar no logra una cuerda de partida sin choques, el paso se asienta desde la cuerda
    relajada (relajar()), sin separarla. Si separar puede, no se relaja nada: los pasos que
    salían bien con el motor salen igual."""
    import nudos.fisica.asentar as asentar_mod
    import nudos.libre as libre
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    X, _ = _con_vuelta(radio=1.5)
    relajadas = []
    relajar = libre.relajar

    def contar(*a, **kw):
        relajadas.append(1)
        return relajar(*a, **kw)

    monkeypatch.setattr(libre, "relajar", contar)
    primero, limites = libre.asentar_o_relajar(X, 0.2)
    assert relajadas == [] and limites == libre.LIMITES_MOTOR
    assert np.array_equal(primero, asentar_mod.asentar_paso(X, 0.2).X)

    def no_puede(*a, **kw):
        raise libre.TrazadoError("no")

    monkeypatch.setattr(asentar_mod, "separar", no_puede)
    Xr, limites = libre.asentar_o_relajar(X, 0.2)
    assert relajadas == [1] and limites == libre.LIMITES_MOTOR
    assert np.array_equal(Xr, asentar_mod.asentar_paso(relajar(X, 0.2), 0.2, separada=True).X)


def test_el_tensor_ajustable_con_el_motor_no_queda_en_sierra(monkeypatch):
    """`separar` arrugaba el paso 4 en zigzag (81° entre tramos vecinos) y la curvatura no lo veía,
    así que no se volvía a asentar desde la relajada (21 dic)."""
    import nudos.fisica.asentar as asentar_mod
    from nudos.libre import SIERRA_MAX, _sierra, construir_paso
    from nudos.spec import cargar
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    asentadas = []
    asentar_paso = asentar_mod.asentar_paso
    monkeypatch.setattr(asentar_mod, "asentar_paso",
                        lambda *a, **kw: asentadas.append(asentar_paso(*a, **kw)) or asentadas[-1])
    spec = cargar("tensor-ajustable")
    r = construir_paso(spec.pasos[3], spec.anfitrion, spec.cuerdas)
    assert r.fallas == [] and _sierra(r.puntos, r.reparto)[0] < SIERRA_MAX / 2
    assert len(asentadas) == 2 and _sierra(asentadas[0].X)[0] > SIERRA_MAX


def test_un_paso_en_sierra_es_una_falla_en_cualquier_nudo():
    """La comprobación de todos los pasos, con y sin el motor, ve la sierra que la curvatura no ve;
    y con dos cuerdas no la confunde con el salto de una a la otra."""
    from nudos.libre import Reparto, _resultado, _sierra
    N, h = 60, 0.2
    X = np.c_[np.arange(N) * h, np.zeros(N), np.full(N, 0.5)]
    assert _resultado(4, X, h, "", None).fallas == []
    a = np.radians(30)
    S = np.c_[np.arange(N) * h * np.cos(a), (np.arange(N) % 2) * h * np.sin(a), np.full(N, 0.5)]
    fallas = _resultado(4, S, h, "", None).fallas
    assert len(fallas) == 1 and "Paso 4: la cuerda va en sierra" in fallas[0] and "60°" in fallas[0]
    dos = np.vstack([X, X[::-1] + [0.0, 3.0, 0.0]])
    assert _sierra(dos)[0] > 80
    assert _sierra(dos, Reparto(np.repeat([0, 1], N), np.ones(2 * N)))[0] < 1


# --- Tallar el terminado de un amarre (prototipo del 28 nov) ---
def test_las_partes_de_un_amarre():
    from nudos.fisica.asentar import partes_de_amarre
    hitos = {"inicio": 2.0, "vuelta-1": 4.0, "vuelta-3": 8.0, "ahorcado-1": 9.0, "ahorcado-3": 12.0}
    p = partes_de_amarre(100, hitos, 0.2)
    s = (np.arange(99) + 0.5) * 0.2
    assert np.all(p[s < 8.0] == 0)
    assert np.all(p[(s >= 8.0) & (s < 12.0)] == 1)
    assert np.all(p[s >= 12.0] == 2)
    assert np.all(partes_de_amarre(100, {"inicio": 2.0}, 0.2) == 0)


def _cuerda_en_ondas(h=0.2):
    """Una cuerda floja sobre la mesa, en ondas de 0,8 d entre x = -6 y x = 6, cada h."""
    u = np.linspace(-6, 6, 4001)
    D = np.column_stack([u, 0.8 * np.sin(u * math.pi / 3), np.full_like(u, 0.5)])
    S = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))])
    s = np.arange(0.0, S[-1] - 1e-9, h)
    return np.column_stack([np.interp(s, S, D[:, k]) for k in range(3)])


def test_tallar_quita_la_holgura_y_la_saca_por_el_chicote():
    """Con las dos puntas sostenidas, la holgura sale por el chicote: entre las puntas la cuerda
    tallada queda casi recta, y lo que sobra sigue después de la punta, por donde iba y sobre la
    mesa. Tiene los nodos de la de partida, cada uno a h del siguiente, con su coordenada
    material; los del chicote alargado vienen de más allá del último nodo."""
    from nudos.fisica.asentar import tallar
    X = _cuerda_en_ondas()
    a = tallar(X, 0.2, np.zeros(len(X) - 1, int), tensiones=(20.0,))
    assert a.aceptada == a.rondas
    assert len(a.X) == len(X) and np.allclose(a.X[0], X[0])
    assert np.allclose(np.linalg.norm(np.diff(a.X, axis=0), axis=1), 0.2, atol=0.004)
    # Entre las puntas hay 11,9 d: de los 13,8 d de cuerda salen casi 2 por el chicote.
    total = (len(X) - 1) * 0.2
    assert total - 1.02 * np.linalg.norm(X[-1] - X[0]) < a.sale < total - np.linalg.norm(X[-1] - X[0])
    entre = a.X[:, 0] <= X[-1, 0] + 1e-9
    assert np.abs(a.X[entre, 1]).max() < 0.1 * np.abs(X[:, 1]).max()
    fuera = a.material > len(X) - 1
    assert fuera.sum() == pytest.approx(a.sale / 0.2, abs=1)
    assert np.all(a.X[fuera, 0] > X[-1, 0]) and np.allclose(a.X[fuera, 2], 0.5, atol=0.06)
    assert a.material[0] == 0.0 and np.all(np.diff(a.material) > 0)


def test_tallar_deja_la_ultima_ronda_que_cumple():
    """Como al apretar un nudo libre: queda la última ronda que cumple, y después de ella se
    prueban `paciencia` rondas más. La ronda 0 es la cuerda asentada antes de acortar nada; si
    no cumple, no se sigue. Cada una se comprueba con todos sus nodos."""
    from nudos.fisica.asentar import tallar
    X = _cuerda_en_ondas()
    vistas = []

    def hasta_la_segunda(Y, m):
        vistas.append(Y.copy())
        return len(vistas) <= 2

    a = tallar(X, 0.2, np.zeros(len(X) - 1, int), tensiones=(20.0,), aceptar=hasta_la_segunda,
               paciencia=1)
    assert a.aceptada == 1 and a.rondas == 3
    assert {len(Y) for Y in vistas} == {len(X)} and np.array_equal(a.X, vistas[1])
    b = tallar(X, 0.2, np.zeros(len(X) - 1, int), tensiones=(20.0,), aceptar=lambda Y, m: False)
    assert b.aceptada is None and b.rondas == 0


def test_la_trayectoria_del_tallado_llega_a_la_ronda_que_queda():
    """El video aprieta el amarre con los estados del tallado: la cuerda del motor, sin
    remuestrear, de la ronda 0 y de cada paso hasta la ronda que queda; la última, remuestreada,
    es el tallado."""
    from nudos.fisica.asentar import TALLAR_PASOS, cuerda_tallada, tallar
    X = _cuerda_en_ondas()
    vistas = []

    def hasta_la_segunda(Y, m):
        vistas.append(Y.copy())
        return len(vistas) <= 2

    tray = []
    a = tallar(X, 0.2, np.zeros(len(X) - 1, int), tensiones=(20.0,), aceptar=hasta_la_segunda,
               paciencia=1, trayectoria=tray)
    assert a.aceptada == 1 and 2 <= len(tray) <= 1 + TALLAR_PASOS
    assert {len(Y) for Y in tray} == {len(X)}
    assert np.array_equal(cuerda_tallada(tray[0], 0.2, len(X))[0], vistas[0])
    assert np.array_equal(cuerda_tallada(tray[-1], 0.2, len(X))[0], a.X)
    # La cuerda del motor no se remuestrea: se acorta, con el chicote donde lo sostiene la mano.
    assert np.allclose(tray[-1][-1], tray[0][-1])
    # Sin cumplir nada, no queda trayectoria.
    vacia = []
    tallar(X, 0.2, np.zeros(len(X) - 1, int), tensiones=(20.0,), aceptar=lambda Y, m: False,
           trayectoria=vacia)
    assert vacia == []


def test_el_chicote_alargado_sigue_su_direccion_y_se_acuesta_en_la_mesa():
    from nudos.fisica.asentar import CHICOTE_RADIO, alargar_chicote
    u = np.arange(0.0, 30.0, 0.05)
    # Hacia arriba o sobre la mesa, derecho.
    P = alargar_chicote([0, 0, 0.5], [1, 0, 0], u)
    assert np.allclose(P, np.column_stack([u, np.zeros_like(u), np.full_like(u, 0.5)]))
    P = alargar_chicote([0, 0, 5.0], [0, 0.6, 0.8], u)
    assert np.allclose(P[-1], [0, 0.6 * u[-1], 5.0 + 0.8 * u[-1]])
    # Bajando a 45° desde 10 d de alto: derecho, dobla con CHICOTE_RADIO y sigue sobre la mesa.
    t0 = np.array([0.0, -1.0, -1.0]) / math.sqrt(2)
    P = alargar_chicote([3.0, 0.0, 10.0], t0, u, apoyo=0.55)
    assert np.allclose(np.linalg.norm(np.diff(P, axis=0), axis=1), 0.05, atol=1e-5)   # a lo largo
    assert P[:, 2].min() == pytest.approx(0.55) and np.allclose(P[:, 0], 3.0)
    assert np.allclose(P[1] - P[0], 0.05 * t0)
    assert np.allclose(P[-1] - P[-2], [0, -0.05, 0])                 # sigue sobre la mesa
    t = np.diff(P, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    giro = np.arccos(np.clip(np.einsum("ij,ij->i", t[:-1], t[1:]), -1, 1))
    assert 0.05 / giro.max() == pytest.approx(CHICOTE_RADIO, rel=0.01)   # el radio con que dobla
    # Con la punta cerca de la mesa, dobla más cerrado, pero llega a ella sin entrar.
    P = alargar_chicote([0.0, 0.0, 1.0], t0, u, apoyo=0.5)
    assert P[:, 2].min() == pytest.approx(0.5) and np.allclose(P[-1, 2], 0.5)
    # Con `hacia`, dobla con CHICOTE_RADIO hasta esa dirección y sigue por ella.
    P = alargar_chicote([0.0, 0.0, 5.0], [1.0, 0.0, 0.0], u, hacia=[0.0, 1.0, 0.0])
    assert np.allclose(P[1] - P[0], [0.05, 0, 0], atol=1e-3) and np.allclose(P[-1] - P[-2], [0, 0.05, 0])
    assert np.allclose(P[-1], [CHICOTE_RADIO, CHICOTE_RADIO + u[-1] - CHICOTE_RADIO * math.pi / 2, 5.0])


def test_la_cuerda_tallada_tiene_los_nodos_de_la_de_partida():
    """Una cuerda del motor más corta que (N − 1)·h, con sus tramos de 0,15: cada h desde el firme
    y, lo que falta, el chicote alargado por donde va."""
    from nudos.fisica.asentar import cuerda_tallada
    x = cuerda_recta((0, 0, 0.55), (3, 0, 0.55), h=0.15)          # 21 nodos, 3 d
    Y, m, sale = cuerda_tallada(x, 0.2, len(x))
    assert len(Y) == 21 and sale == pytest.approx(1.0)
    assert np.allclose(Y, np.column_stack([np.arange(21) * 0.2, np.zeros(21), np.full(21, 0.55)]))
    assert np.allclose(m[:16], np.arange(16) * 0.2 / 0.15)
    assert np.allclose(m[16:], 20 + (np.arange(16, 21) * 0.2 - 3.0) / 0.2)
    # Con `u`, a esos largos; con la cuerda tal cual, sus nodos.
    S = np.arange(21) * 0.15
    Y, m, sale = cuerda_tallada(x, 0.2, len(x), u=S)
    assert np.allclose(Y, x) and np.allclose(m, np.arange(21)) and sale == pytest.approx(0.0, abs=1e-12)


# --- La cuerda que se aplasta (prueba del 22 dic, nudos/prueba_cuerda.py) ---

def test_con_la_franja_blanda_el_apretado_deja_los_ejes_mas_cerca():
    from scipy.spatial import cKDTree
    from nudos.blender import curva_densa
    a = cuerda_recta((-8, 0, 0.5), (8, 0, 0.5))
    b = cuerda_recta((0, -8, 0.5), (0, 8, 0.5))
    b[:, 2] = 0.5 + 1.2 * np.exp(-(b[:, 1] / 3) ** 2)
    X = np.vstack([a, b])
    rep = Reparto(np.r_[np.zeros(len(a), int), np.ones(len(b), int)], np.ones(len(X)))
    Z = {}
    for nombre, franja in (("hoy", None), ("blanda", Franja.blanda(0.82))):
        r = apretar(X, rep, None, [(0.0, 0.0)], 20.0, franja=franja).X
        Z[nombre] = cKDTree(curva_densa(r[:len(a)], 8)).query(curva_densa(r[len(a):], 8))[0].min()
        print(nombre, Z[nombre], np.median(r[:, 2]))
        # Sobre la mesa descansa a la misma altura.
        assert np.median(r[:, 2]) == pytest.approx(0.55, abs=0.03)
    assert Z["blanda"] < Z["hoy"] - 0.02
    assert Z["blanda"] > Franja.blanda(0.82).dmin


def test_la_cuerda_que_se_aplasta_todavia_no_sabe_de_anfitriones():
    X = cuerda_recta((0, 0, 0.5), (4, 0, 0.5))
    with pytest.raises(ValueError, match="anfitriones"):
        contacto(X, np.array([0, len(X)]), [1.0], solido=object(), franja=Franja.blanda(0.9))
