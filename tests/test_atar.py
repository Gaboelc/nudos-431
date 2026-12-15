"""T17: atar con el motor, con cuerdas cortas.

Una cuerda en forma de gancho cuya punta, en el paso siguiente, cruza el primer tramo por encima
o por debajo. La guía (`nudos/animar.py`) tiene que llevarla por el lado declarado, el motor
(`nudos/fisica/atar.py`) no tiene que dejar que se atraviese, y la comprobación de los cuadros
tiene que ver cuando una cuerda pasa a través de otra.
"""
import numpy as np
import pytest

from nudos.animar import animar_tramo, tramo
from nudos.cruces import encimas, encontrar_cruces, secuencia_obtenida
from nudos.fisica.asentar import separar
from nudos.fisica.atar import comprobar, seguir
from nudos.libre import TrazadoError, catmull_rom, elevar, remuestrear

# El gancho: un tramo recto a lo largo de x, una vuelta y la cola que vuelve por arriba.
BASE = [[-8.0, 0.0], [-4.0, 0.0], [0.0, 0.0], [4.0, 0.0], [6.5, 1.5], [6.5, 4.5], [4.0, 6.0],
        [1.0, 6.0]]
# La cola sigue y baja cruzando el primer tramo en x = -1.
COLA = [[-1.0, 5.0], [-1.5, 2.5], [-1.5, -0.5], [-1.5, -3.0]]


def _pose(puntos, encima=None):
    D, ctrl = catmull_rom(np.asarray(puntos, float))
    X2, h, s_ctrl = remuestrear(D, ctrl)
    cruces = encontrar_cruces(X2, h)
    if cruces:
        X = elevar(X2, h, cruces, [encima] * len(cruces))
    else:
        X = np.column_stack([X2, np.full(len(X2), 0.5)])
    return separar(X, h), h, s_ctrl


@pytest.fixture(scope="module")
def gancho():
    A, hA, _ = _pose(BASE)
    out = {}
    for encima in (True, False):
        # La segunda pasada (la cola) va encima si la primera va debajo.
        B, h, s_ctrl = _pose(BASE + COLA, encima=not encima)
        out[encima] = (A, B, h, (float(s_ctrl[len(BASE) - 1]), float(s_ctrl[-1])))
    return out


@pytest.mark.parametrize("encima", [True, False])
def test_la_punta_cruza_por_el_lado_declarado(gancho, encima):
    A, B, h, resaltado = gancho[encima]
    cruces = encontrar_cruces(B, h)
    esperada = secuencia_obtenida(B, h, cruces)
    assert esperada == (["1U", "1O"] if encima else ["1O", "1U"])
    a = animar_tramo(2, A, B, h, resaltado, esperada=esperada)
    assert a.fallas == []
    assert a.medidas["distancia_encaje"] < 0.3
    # El último cuadro del motor, antes de la recta, ya tiene el cruce del lado declarado.
    x = a.X[a.fases["encaje"][0] - 1]
    assert secuencia_obtenida(x, h, encontrar_cruces(x, h)) == esperada
    assert np.array_equal(a.X[-1], B)
    # La mano dio cuerda: la cuerda crece y termina con los nodos de B.
    assert len(a.X[0]) == len(A) and len(a.X[-1]) == len(B)


def test_por_debajo_la_guia_levanta_el_tramo(gancho):
    A, B, h, resaltado = gancho[False]
    tr = tramo(2, A, B, h, resaltado)
    # El tramo de abajo del cruce (la base, en x = -1.5) sube antes de que llegue la punta.
    s = np.arange(len(A)) * h
    i = int(np.argmin(np.abs(A[:, 0] + 1.5) + np.abs(A[:, 1])))
    alto = max(g.G[i, 2] for g in tr.guia[:tr.fases["enhebrar"][1]])
    assert alto > A[i, 2] + 1.5


def test_un_cruce_al_reves_en_los_dos_pasos_falla_antes_de_simular(gancho):
    _, B_debajo, h, _ = gancho[False]
    _, B_encima, _, _ = gancho[True]
    # Sin cuerda nueva: la cola no se recoge, así que el cruce sigue de un paso al otro.
    # (Con la cola resaltada, la guía la recogería y la volvería a pasar por debajo.)
    fin = (len(B_debajo) - 1) * h
    with pytest.raises(TrazadoError, match="al revés"):
        tramo(3, B_encima, B_debajo, h, (fin, fin))


def test_atar_dos_veces_da_lo_mismo(gancho):
    A, B, h, resaltado = gancho[True]
    tr = tramo(2, A, B, h, resaltado)
    c1 = seguir(tr.x0, tr.guia[:40])
    c2 = seguir(tr.x0, tr.guia[:40])
    assert all(np.array_equal(a, b) for a, b in zip(c1.X, c2.X))


def _iguales(c1, c2):
    """Los mismos cuadros, byte a byte, y lo mismo en lo que `comprobar` y las medidas usan."""
    assert len(c1.X) == len(c2.X)
    assert all(np.array_equal(a, b) for a, b in zip(c1.X, c2.X))
    assert c1.medio.keys() == c2.medio.keys()
    assert all(len(c1.medio[k]) == len(c2.medio[k])
               and all(np.array_equal(a, b) for a, b in zip(c1.medio[k], c2.medio[k])) for k in c1.medio)
    assert (c1.partido, c1.quitado, c1.anadido.keys(), c1.esperas, c1.newton) == \
        (c2.partido, c2.quitado, c2.anadido.keys(), c2.esperas, c2.newton)


@pytest.mark.parametrize("suelto", [False, True])
def test_seguir_desde_donde_quedo_da_lo_mismo_que_atar_entero(gancho, suelto):
    # Al asentar en tandas, `animar_largo` volvía a atar el paso entero en cada una: la media llave 2, 4
    # veces (14 dic). Con `desde`, el motor sigue desde su último cuadro con su estado entero (la cuerda,
    # las velocidades, el contacto y la memoria de lo suelto), y da lo mismo que atar la guía alargada.
    import dataclasses
    A, B, h, resaltado = gancho[True]
    tr = tramo(2, A, B, h, resaltado)
    guia = tr.guia[:40]
    if suelto:
        # Con cuerda suelta, la memoria de su forma también va en el estado.
        def soltar(g):
            s = np.zeros(len(g.G))
            s[3:12] = 1.0
            return dataclasses.replace(g, suelto=s)
        guia = [guia[0]] + [soltar(g) for g in guia[1:]]
    larga = guia + [guia[-1]] * 6 + [guia[-1]] * 9
    entera = seguir(tr.x0, larga)
    c = seguir(tr.x0, guia[:25])          # a media guía, como un corte cualquiera
    c = seguir(tr.x0, guia, desde=c)
    c = seguir(tr.x0, larga[:46], desde=c)
    primera = c
    c = seguir(tr.x0, larga, desde=c)
    _iguales(entera, c)
    # El estado se gasta: desde el mismo resultado no se sigue dos veces, se empieza de nuevo.
    assert primera.estado is None
    _iguales(entera, seguir(tr.x0, larga, desde=primera))


def test_la_comprobacion_ve_una_cuerda_que_atraviesa_a_otra(gancho):
    _, B, h, _ = gancho[True]
    assert comprobar([B, B]) == []
    # El primer tramo salta por encima de la cola, que lo cruzaba por arriba: los dos cuadros
    # están bien, pero entre uno y otro una cuerda atraviesa a la otra.
    D = B.copy()
    D[np.arange(len(B)) * h < 10.0, 2] += 2.5
    fallas = comprobar([B, D])
    assert fallas == ["cuadro 1: entre el cuadro 0 y este, dos tramos pasan a menos de 0.90 d"]


def test_recoger_no_empuja_la_cuerda(gancho):
    """T18: al recoger la cola, la mano empujaba al nodo de al lado en vez de alcanzarlo; el
    último tramo llegaba a 2,3 d, la cuerda de adelante se arrugaba y la punta saltaba."""
    from nudos.fisica.atar import SALTO
    A, B, h, _ = gancho[True]
    a = animar_tramo(2, B, A, h, None)
    assert a.fallas == []
    f0, f1 = a.fases["recoger"]
    assert f1 > f0 + 30
    largo = max(float(np.linalg.norm(x[-1] - x[-2])) for x in a.X[f0:f1 + 1])
    assert largo < 1.6 * h
    # Medido también en los cuadros en que se quita un nodo.
    assert a.medidas["salto_max"] <= SALTO


def test_al_atar_newton_termina_en_1e_4_y_solo_ahi(gancho, monkeypatch):
    """La 27: la tolerancia de `seguir` y de `encajar`; lo demás del motor sigue con la suya."""
    import inspect

    from nudos import repisa
    from nudos.fisica import acoplado, asentar, atar, conjunto, cuerpos, integrador, usar
    dadas = []

    class Vista(atar.Sistema):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            dadas.append(self.tol_fuerza)
    monkeypatch.setattr(atar, "Sistema", Vista)
    A, B, h, resaltado = gancho[True]
    tr = tramo(2, A, B, h, resaltado)
    c = seguir(tr.x0, tr.guia[:3])
    assert len(dadas) >= 4
    atar.encajar(c.X[-1], c.X[-1], cuadros=2)
    assert set(dadas) == {atar.TOL_ATAR} == {1e-4} and atar.TOL_ATAR < 1e-3 * atar.RESORTE
    por_omision = lambda f: inspect.signature(f).parameters["tol_fuerza"].default   # noqa: E731
    assert por_omision(integrador.Sistema) == 1e-7 and por_omision(acoplado.SistemaAcoplado) == 1e-5
    assert por_omision(integrador.newton) == 1e-9
    assert usar.TOL_USO == 1e-5 and conjunto.TOL == 2e-5
    for m in (asentar, usar, cuerpos, conjunto, acoplado, integrador, repisa):
        assert not hasattr(m, "TOL_ATAR") and "TOL_ATAR" not in inspect.getsource(m)


@pytest.mark.parametrize("ida", [True, False])
def test_con_la_tolerancia_de_atar_la_cuerda_queda_donde_quedaba(gancho, monkeypatch, ida):
    """Atar (y desatar) el gancho con 1e-4 N y con 1e-6 N, como antes de la 27: los mismos cuadros, sin
    fallas, y la cuerda a menos de una diezmilésima de diámetro (un micrón, en la de 8 mm)."""
    from nudos.fisica import atar
    A, B, h, resaltado = gancho[True]

    def correr():
        return animar_tramo(2, A, B, h, resaltado) if ida else animar_tramo(2, B, A, h, None)
    hoy = correr()
    monkeypatch.setattr(atar, "TOL_ATAR", 1e-6)
    antes = correr()
    assert hoy.fallas == antes.fallas == [] and hoy.fases == antes.fases
    assert len(hoy.X) == len(antes.X) and hoy.partido == antes.partido and hoy.quitado == antes.quitado
    assert 0 < max(float(np.abs(a - b).max()) for a, b in zip(hoy.X, antes.X)) < 1e-4
    assert hoy.medidas["newton"] < antes.medidas["newton"]


# --------------------------------------------------------------------------
# Dos cuerdas (los nudos de dos cuerdas, fase 2): una varilla por cuerda
# --------------------------------------------------------------------------
def _dos_cuerdas(cuadros: int = 40):
    """Una cuerda gruesa (1,5 d) quieta a lo largo de x y una delgada (1 d) paralela, en y = 4, que
    la mano lleva por encima de la gruesa hasta y = −4. Sostenidas por su primer nodo."""
    from nudos.fisica.atar import CuadroGuia
    h, n = 0.5, 21
    t = np.linspace(-5.0, 5.0, n)
    gruesa = np.column_stack([t, np.zeros(n), np.full(n, 0.75)])
    A = np.column_stack([t, np.full(n, 4.0), np.full(n, 0.5)])
    B = A.copy()
    B[:, 1] = -4.0
    x0 = np.vstack([gruesa, A])
    cortes, grosores = np.array([0, n, 2 * n]), (1.5, 1.0)
    guia = []
    for f in range(cuadros + 1):
        u = 0.5 - 0.5 * np.cos(np.pi * f / cuadros)
        D = A + u * (B - A)
        D[:, 2] += 2.5 * np.sin(np.pi * u)
        G = np.vstack([gruesa, D])
        guia.append(CuadroGuia(G=G, k=np.full(2 * n, 5.0), manos=np.array([0, n, 2 * n - 1]),
                               largos=np.full(2 * n - 1, h), curvatura=np.zeros((2 * n - 2, 3)),
                               largo_fijo=True))
    return x0, guia, cortes, grosores, B


def test_dos_cuerdas_cada_una_con_su_varilla_y_su_contacto():
    x0, guia, cortes, grosores, B = _dos_cuerdas()
    c = seguir(x0, guia, cortes=cortes, grosores=grosores)
    assert len(c.X) == len(guia) and all(len(x) == len(x0) for x in c.X)
    assert comprobar(c.X, cortes=cortes, grosores=grosores, medio=c.medio) == []
    n = cortes[1]
    # La delgada llegó al otro lado y la gruesa, que nadie movió, sigue donde estaba.
    assert np.max(np.linalg.norm(c.X[-1][n:] - B, axis=1)) < 0.5
    assert np.max(np.linalg.norm(c.X[-1][:n] - x0[:n], axis=1)) < 0.2
    # Cada cuerda mide lo que medía: el tramo entre las dos no es cuerda.
    for a, b in zip(cortes[:-1], cortes[1:]):
        largo = float(np.sum(np.linalg.norm(np.diff(c.X[-1][a:b], axis=0), axis=1)))
        assert abs(largo / 10.0 - 1) < 0.005


@pytest.mark.parametrize("suelto", [False, True])
def test_dos_cuerdas_seguir_desde_donde_quedo_da_lo_mismo_que_atar_entero(suelto):
    # Como con una cuerda (`desde`), con el estado de las dos: cada varilla, el contacto entre ellas y la
    # memoria de lo suelto. Se corta a media pasada, con la delgada sobre la gruesa.
    import dataclasses
    x0, guia, cortes, grosores, _ = _dos_cuerdas()
    n = cortes[1]
    if suelto:
        def soltar(g):
            s = np.zeros(len(g.G))
            s[n + 6:n + 15] = 1.0
            k = np.array(g.k, float)
            k[n + 6:n + 15] = 0.0
            return dataclasses.replace(g, suelto=s, k=k)
        guia = [guia[0]] + [soltar(g) for g in guia[1:]]
    larga = guia + [guia[-1]] * 8
    entera = seguir(x0, larga, cortes=cortes, grosores=grosores)
    c = seguir(x0, guia[:21], cortes=cortes, grosores=grosores)
    c = seguir(x0, guia, cortes=cortes, grosores=grosores, desde=c)
    c = seguir(x0, larga, cortes=cortes, grosores=grosores, desde=c)
    _iguales(entera, c)


def test_dos_cuerdas_la_comprobacion_ve_una_que_atraviesa_a_la_otra():
    x0, _, cortes, grosores, _ = _dos_cuerdas()
    n = cortes[1]
    D = x0.copy()
    D[n:, 1] = -4.0     # la delgada pasa de un lado al otro por dentro de la gruesa
    fallas = comprobar([x0, D], cortes=cortes, grosores=grosores)
    assert fallas == ["cuadro 1: entre el cuadro 0 y este, dos tramos pasan a menos de 0.95 dmin"]
    E = x0.copy()
    E[n:, 1] = 0.6      # la delgada, pegada a la gruesa: a 0,6 d de eje a eje, y dmin es 1,19
    assert comprobar([E], cortes=cortes, grosores=grosores)[0].startswith("cuadro 0: un par queda ")


def test_dos_cuerdas_sin_cambiar_de_nodos():
    from dataclasses import replace
    x0, guia, cortes, grosores, _ = _dos_cuerdas(4)
    with pytest.raises(ValueError):
        seguir(x0, [guia[0], replace(guia[1], largo_fijo=False)], cortes=cortes, grosores=grosores)
    with pytest.raises(ValueError):
        seguir(x0, guia, cortes=cortes, grosores=(1.0,))
