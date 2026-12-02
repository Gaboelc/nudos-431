"""Las cuerdas, las telas, sus uniones y el aire en un solo Newton (nudos/fisica/conjunto.py): cada
fenómeno contra su fórmula, y lo que no puede pasar (`tasks/t/viento.md`)."""
import math

import numpy as np
import pytest

from nudos.fisica import conjunto as C
from nudos.fisica import tela as T
from nudos.fisica import viento as W
from nudos.fisica.acoplado import SistemaAcoplado
from nudos.fisica.contacto import cilindro, rigidez_barrera
from nudos.fisica.cuerpos import Cuerpo, inercia_cilindro, malla_acoplada
from nudos.fisica.integrador import Sistema
from nudos.fisica.materiales import CUERDA_8MM
from nudos.fisica.varilla import Varilla

EA = CUERDA_8MM.EA
MU = CUERDA_8MM.peso_por_d / C.G        # la masa por d


def _recta(largo, n, z=0.0, tension=100.0):
    """Una cuerda derecha a lo largo de x, con esa tensión: sus puntos y sus largos de reposo."""
    X = np.column_stack([np.linspace(-largo / 2, largo / 2, n + 1), np.zeros(n + 1), np.full(n + 1, float(z))])
    return X, np.full(n, largo / n / (1 + tension / EA))


def _frecuencia(y, dt):
    """La frecuencia de una señal por sus cruces por cero."""
    s = np.flatnonzero((y[:-1] < 0) & (y[1:] >= 0))
    t = s + y[s] / (y[s] - y[s + 1])
    return (len(t) - 1) / ((t[-1] - t[0]) * dt)


# --------------------------------------------------------------------------
# El paso del tiempo
# --------------------------------------------------------------------------
@pytest.mark.parametrize("bdf2, queda", [(True, 0.95), (False, 0.36)])
def test_una_cuerda_tensa_vibra_con_su_frecuencia(bdf2, queda):
    """La cumbrera pulsada: f = √(T/μ)/2L, y lo que le queda de su amplitud en cada vaivén: con Euler,
    el movimiento se lo come el paso del tiempo."""
    L, tension, n = 687.0, 100.0, 40
    X, l = _recta(L, n, tension=tension)
    X[:, 1] = 2.0 * np.sin(math.pi * np.arange(n + 1) / n)
    cuerda = C.PiezaCuerda(Varilla(l, CUERDA_8MM, gravedad=False), rayleigh=0.0)
    c = C.Conjunto([(cuerda, X)], fijos=[0, n], rho=0.0, bdf2=bdf2)
    y = []
    for _ in range(90):
        c.paso(1 / 120)
        y.append(c.x[n // 2, 1])
    y = np.array(y)
    assert _frecuencia(y, 1 / 120) == pytest.approx(math.sqrt(tension / MU) / (2 * L), rel=0.05)
    picos = [abs(b) for a, b, d in zip(y, y[1:], y[2:]) if abs(b) > abs(a) and abs(b) >= abs(d)]
    assert (picos[3] / picos[1]) == pytest.approx(queda, abs=0.04)


def test_el_paso_es_de_segundo_orden_aunque_cambie():
    """Un resorte con una masa, con pasos desparejos (como cuando un subpaso se parte): el error baja
    cuatro veces al partir todos los pasos en dos."""
    X, l = _recta(1.0, 1)
    errores = []
    for k in (1, 2, 4):
        cuerda = C.PiezaCuerda(Varilla(l, CUERDA_8MM, gravedad=False), rayleigh=0.0)
        c = C.Conjunto([(cuerda, X)], fijos=[0], rho=0.0)
        # Un solo tramo, que no tira, y la masa de 80 g en su punta: solo cuenta el resorte (de 3 Hz).
        c.masa[1], w = 1e-2, 2 * math.pi * 3.0
        c.uniones = [C.Union(1, -1, k=c.masa[1] * w * w, tira=False, ancla=X[1] - [0.0, 1.0, 0.0])]
        cuerda.varilla.k_estirar = np.zeros(1)
        rng = np.random.default_rng(0)
        for dt in np.repeat(rng.uniform(0.6, 1.4, 60) / 600, k) / k:
            c.paso(dt)
        errores.append(abs(c.x[1, 1] + 1.0 - math.cos(w * c.t)))
    assert errores[0] / errores[1] == pytest.approx(4.0, rel=0.35)
    assert errores[1] / errores[2] == pytest.approx(4.0, rel=0.35)


def test_un_subpaso_que_no_converge_se_parte(monkeypatch):
    X, l = _recta(100.0, 20)
    X[:, 1] = np.sin(math.pi * np.arange(21) / 20)

    def uno():
        cuerda = C.PiezaCuerda(Varilla(l, CUERDA_8MM))
        return C.Conjunto([(cuerda, X)], fijos=[0, 20])
    a = uno()
    a.paso(1 / 120)
    assert a.partidos == 0 and a.medio == [] and a.sin_converger == 0
    # Sin las iteraciones que hacen falta, va en dos mitades, como si se dieran dos pasos.
    dos = uno()
    dos.paso(1 / 240)
    dos.paso(1 / 240)
    monkeypatch.setattr(C, "MAX_NEWTON", a.newton)         # falta la que comprueba que terminó
    b = uno()
    b.paso(1 / 120)
    assert b.partidos == len(b.medio) == 1 and b.sin_converger == 0 and b.t == pytest.approx(1 / 120)
    assert np.allclose(b.x, dos.x, atol=1e-7) and np.allclose(b.v, dos.v, atol=1e-4)


def test_agregar_una_pieza_no_cambia_a_las_demas():
    X, l = _recta(100.0, 20)
    X[:, 1] = 5.0 * np.sin(math.pi * np.arange(21) / 20)
    finales = []
    for agregar in (False, True):
        c = C.Conjunto([(C.PiezaCuerda(Varilla(l, CUERDA_8MM)), X)], fijos=[0, 20])
        for k in range(8):
            if agregar and k == 4:
                otra = C.PiezaCuerda(Varilla(l, CUERDA_8MM))
                s = c.agregar(otra, X + [0.0, 0.0, 50.0], V=np.tile([0.0, 0.0, 30.0], (21, 1)))
                assert s == slice(21, 42) and otra.nodos == s
            c.paso(1 / 120)
        finales.append(c.x[:21])
    assert np.allclose(*finales, atol=1e-7)
    assert c.x[21:, 2].min() > 50.0                            # y la nueva sigue con su velocidad


def test_da_lo_mismo_dos_veces():
    finales = []
    for _ in range(2):
        c, _, _ = _lona_sobre_cuerda(celdas=6)
        c.aire = W.Campo(np.array([0.3, -0.95, 0.0]), media=5.0, desde=-5.0, semilla=3)
        for _ in range(12):
            c.paso(1 / 120)
        finales.append(c.x)
    assert np.array_equal(*finales)


# --------------------------------------------------------------------------
# Las uniones y la tierra
# --------------------------------------------------------------------------
def test_la_energia_de_las_uniones():
    rng = np.random.default_rng(4)
    X = rng.normal(size=(3, 3))
    casos = [C.Union(0, 1, k=30.0, L=0.4), C.Union(0, 1, k=30.0, L=9.0), C.Union(0, 1, k=30.0, L=9.0, tira=False),
             C.Union(2, -1, k=30.0, tira=False, ancla=np.ones(3)),
             C.Union(2, -1, k=30.0, tira=False, ancla=np.ones(3), maximo=5.0),
             C.Union(0, 1, k=30.0, L=0.4, activa=False)]
    for u in casos:
        E, g, H = u.evaluar(X, 2)
        num = np.zeros(3)
        for k in range(3):
            d = np.zeros((3, 3))
            d[u.i, k] = 1e-6
            num[k] = (u.evaluar(X + d, 0)[0] - u.evaluar(X - d, 0)[0]) / 2e-6
        assert np.allclose(0.0 if g is None else g, num, atol=1e-5)
        assert u.fuerza(X) == pytest.approx(np.linalg.norm(num), abs=1e-5) or not u.tira
        if H is not None:
            assert np.linalg.eigvalsh(H).min() > -1e-9
    assert casos[1].fuerza(X) == 0.0                           # floja, no tira
    assert casos[4].fuerza(X) == 5.0                           # la mano no tira más que su máximo
    assert casos[5].fuerza(X) == 0.0


def test_la_mano_no_tira_mas_que_su_fuerza():
    """Una esquina quieta, y una mano que lleva la opuesta lejos, más de lo que la tela da: se queda donde
    la tela tira con toda su fuerza."""
    m = T.malla(60.0, celdas=6)
    lona = C.PiezaLona(T.Lona(m))
    X = np.column_stack([m.P, np.full(len(m.P), 0.15)])
    c = C.Conjunto([(lona, X)], suelos=[C.Suelo(slice(0, len(X)), T.GROSOR)], visc=2e-4)
    a, b = m.ojales()[0][0], m.ojales()[2][0]
    mano = C.Union(a, -1, k=100.0, tira=False, ancla=X[a].copy(), maximo=3.0)
    c.uniones = [C.Union(b, -1, k=100.0, tira=False, ancla=X[b].copy()), mano]

    def antes(t, dt):
        mano.ancla = X[a] + np.array([-1.0, -1.0, 0.0]) * min(t, 0.3) * 100.0
    C.correr(c, 1.0, antes)
    f = [u.fuerza(c.x) for u in c.uniones]
    assert f[1] == 3.0 and f[0] == pytest.approx(3.0, rel=0.05)
    assert float((c.x[a] - X[a]) @ [-1.0, -1.0, 0.0]) > 0.1
    assert c.x[:, 2].min() > T.GROSOR - 0.01                   # apoyada en la tierra


def test_la_tierra():
    m = T.malla_rect(40.0, 40.0, 4, 4)
    X = np.column_stack([m.P, np.full(25, 3.0)])
    c = C.Conjunto([(C.PiezaLona(T.Lona(m)), X)], suelos=[C.Suelo(np.arange(25), 0.5)])
    C.correr(c, 0.9)
    assert np.allclose(c.x[:, 2], 0.5, atol=0.01) and np.abs(c.v).max() < 0.5


# --------------------------------------------------------------------------
# El aire
# --------------------------------------------------------------------------
def test_una_lona_suelta_cae_con_su_velocidad_terminal():
    m = T.malla(60.0, celdas=6)
    X = np.column_stack([m.P, np.full(len(m.P), 4000.0)])
    c = C.Conjunto([(C.PiezaLona(T.Lona(m), capa=0.0), X)])
    for _ in range(80):
        c.paso(1 / 120)
    v = -float(c.v[:, 2].mean()) * T.D_M
    assert v == pytest.approx(math.sqrt(2 * T.GRAMAJE * 9.81 / (W.RHO * W.CN)), rel=2e-3)
    # El aire que la frena pesa lo mismo que ella.
    assert c.fuerza_del_aire()[:, 2].sum() == pytest.approx(c.piezas[0].lona.peso.sum(), rel=1e-2)


@pytest.mark.parametrize("capa", [0.0, 0.30])
def test_una_tela_tensa_vibra_con_el_aire_que_mueve(capa):
    """Una tela tensa entre dos bordes, en su primer modo: f = ½/L·√(N/m), con m la de la tela más la del
    aire que mueve con ella."""
    tira, L0 = 0.004, 125.0
    m = T.malla_rect(L0, 31.25, 16, 4)
    lona = T.Lona(m, k_cortar=0.0, flexion=0.0, dobladillo=0.0)
    lona.peso = lona.peso * 0
    L = L0 * (1 + tira)
    X = np.column_stack([m.P[:, 0] * (1 + tira), m.P[:, 1], np.sin(math.pi * m.P[:, 0] / L0)])
    bordes = np.flatnonzero((m.P[:, 0] == 0) | (m.P[:, 0] == L0))
    c = C.Conjunto([(C.PiezaLona(lona, cn=0.0, ct=0.0, capa=capa, interno=0.0), X)], fijos=bordes)
    y = []
    for _ in range(200):
        c.paso(1 / 240)
        y.append(c.x[m.vertice(2, 8), 2])
    por_m = T.GRAMAJE + W.RHO * capa                            # kg/m²
    ref = math.sqrt(T.K_ESTIRAR * tira * L0 / (por_m * 1.0)) / (2 * L * T.D_M)
    assert _frecuencia(np.array(y), 1 / 240) == pytest.approx(ref, rel=0.03)


def test_sin_viento_la_energia_no_sube():
    """Una lona colgada de una cuerda tensa, con un empujón: el aire y la lona la frenan, y la energía no
    sube en ningún subpaso."""
    m = T.malla_rect(60.0, 60.0, 5, 5)
    X, l = _recta(100.0, 20, z=100.0, tension=60.0)
    lona = C.PiezaLona(T.Lona(m))
    c = C.Conjunto([(C.PiezaCuerda(Varilla(l, CUERDA_8MM)), X)], fijos=[0, 20])
    c.agregar(lona, np.column_stack([m.P[:, 0] - 30.0, np.zeros(36), 98.0 - m.P[:, 1]]),
              V=np.column_stack([np.zeros(36), m.P[:, 1], np.zeros(36)]))
    c.uniones = [C.Union(21 + k, j, k=50.0, L=2.0) for k, j in ((0, 4), (5, 16))]
    E = [sum(c.energia())]
    for _ in range(120):
        c.paso(1 / 120)
        E.append(sum(c.energia()))
    E = np.array(E)
    cinetica = 0.5 * float(np.sum(lona.lona.masa[:, None] * np.column_stack([np.zeros(36), m.P[:, 1], np.zeros(36)]) ** 2))
    assert np.diff(E).max() < 0.02 * cinetica and E[-1] < E[0] - cinetica


# --------------------------------------------------------------------------
# La lona y la cuerda se sienten
# --------------------------------------------------------------------------
def _lona_sobre_cuerda(celdas=8, lado=80.0, sube=0.6, mu=C.MU_TELA):
    """Una lona cuadrada acostada sobre una cuerda tensa, con las dos mitades apenas caídas."""
    X, l = _recta(140.0, 70, z=100.0)
    m = T.malla_rect(lado, lado, celdas, celdas)
    Y = np.column_stack([m.P - lado / 2, np.full(len(m.P), 100.0 + sube)])
    Y[:, 2] -= 0.25 * np.maximum(0.0, np.abs(Y[:, 1]) - 2.0)
    cuerda, lona = C.PiezaCuerda(Varilla(l, CUERDA_8MM)), C.PiezaLona(T.Lona(m))
    c = C.Conjunto([(cuerda, X), (lona, Y)], fijos=[0, 70])
    c.contactos = [C.ContactoTela(c.x, C.separados(c.x, np.arange(71)), np.arange(71, c.N), m.idx, mu=mu)]
    return c, cuerda, lona


def test_la_lona_se_apoya_en_la_cuerda_y_la_hunde():
    c, cuerda, lona = _lona_sobre_cuerda()
    r = C.correr(c, 0.25)
    assert C.comprobar(r, c.contactos) == [] and c.sin_converger == 0
    # Nada se atraviesa: la lona no pasa de DMIN_TELA del eje, y cuelga a los dos lados.
    assert 0.0 < c.contactos[0].margen(c.x) < C.DHAT_TELA
    assert c.x[lona.nodos, 2].min() < 90.0
    # La cuerda baja con su peso, y tira más.
    assert c.x[cuerda.nodos, 2].min() < 99.9 and cuerda.tension(c.x).max() > 100.0


def test_la_cuerda_lleva_el_peso_de_la_lona():
    """En reposo, lo que la cuerda tira hacia arriba en sus dos puntas es el peso de las dos."""
    c, cuerda, lona = _lona_sobre_cuerda(celdas=4, lado=40.0)
    c.visc = 20 * c.masa
    C.correr(c, 1.0)
    X = c.x[cuerda.nodos]
    T0 = cuerda.tension(c.x)
    u = np.diff(X, axis=0) / np.linalg.norm(np.diff(X, axis=0), axis=1)[:, None]
    arriba = -T0[0] * u[0, 2] + T0[-1] * u[-1, 2]
    # Los nodos de las puntas están fijos: no los sostiene la cuerda, y la flexión lleva un poco de ahí.
    peso = lona.lona.peso.sum() + CUERDA_8MM.peso_por_d * 136.0
    assert arriba == pytest.approx(peso, rel=0.06)


@pytest.mark.parametrize("mu, resbala", [(0.6, False), (0.2, True)])
def test_el_roce_de_la_lona(mu, resbala):
    """Una lona acostada sobre dos cuerdas quietas, con una fuerza de lado de 0,4 veces su peso: con un roce
    de 0,6 se queda, y con 0,2 resbala, con la aceleración que le toca."""
    m = T.malla_rect(60.0, 60.0, 6, 6)
    X, l = _recta(80.0, 40, z=100.0)
    lona = C.PiezaLona(T.Lona(m), cn=0.0, ct=0.0, capa=0.0)
    cuerdas = [C.PiezaCuerda(Varilla(l, CUERDA_8MM)) for _ in range(2)]
    c = C.Conjunto([(p, X + [0.0, y, 0.0]) for p, y in zip(cuerdas, (-15.0, 15.0))], fijos=range(82))
    c.agregar(lona, np.column_stack([m.P - 30.0, np.full(49, 100.6)]))
    c.contactos = [C.ContactoTela(c.x, C.separados(c.x, np.arange(*p.nodos.indices(c.N))), np.arange(82, c.N), m.idx,
                                  mu=mu) for p in cuerdas]
    F = np.zeros((c.N, 3))
    F[82:, 1] = 0.4 * lona.lona.peso
    c.visc = 20 * c.masa
    C.correr(c, 0.3)
    c.visc = 0.0
    c.parar()
    y0 = float(c.x[82:, 1].mean())
    C.correr(c, 0.1, fuerzas=lambda t: F)
    corre = float(c.x[82:, 1].mean()) - y0
    if resbala:
        assert corre == pytest.approx(0.5 * (0.4 - mu) * C.G * 0.1 ** 2, rel=0.15)
    else:
        assert abs(corre) < 0.05


def test_comprobar_ve_lo_que_se_atraviesa():
    c, cuerda, lona = _lona_sobre_cuerda(celdas=4, lado=40.0)
    x0 = c.x.copy()
    x1 = x0.copy()
    x1[lona.nodos, 2] -= 3.0                                   # de un cuadro al otro, al otro lado
    r = C.Corrida([x0, x1], {1: []})
    fallas = C.comprobar(r, c.contactos)
    assert len(fallas) == 1 and "cuadro 1: entre el cuadro 0 y este" in fallas[0]
    x2 = x0.copy()
    x2[lona.nodos, 2] -= 0.15                                  # y demasiado cerca
    fallas = C.comprobar(C.Corrida([x2], {}), c.contactos)
    assert len(fallas) == 1 and "un par queda a" in fallas[0]


def test_los_nodos_de_una_cuerda_despareja():
    X = np.column_stack([np.r_[np.arange(0, 20, 4.0), np.arange(20, 30, 0.2)], np.zeros(55), np.zeros(55)])
    i = C.separados(X, np.arange(55))
    assert list(i[:6]) == [0, 1, 2, 3, 4, 5] and np.diff(X[i, 0]).min() >= C.SEPARA - 1e-9


# --------------------------------------------------------------------------
# Con los cuerpos de T21e (acoplado.py)
# --------------------------------------------------------------------------
def test_con_un_cuerpo_da_lo_mismo_que_la_suma_de_bloques():
    """Una cuerda que sostiene un palo, con Euler y sin aire: lo mismo que `SistemaAcoplado`."""
    r, g = 2.0, C.G
    a = np.linspace(math.pi, 2 * math.pi, 40)
    P = np.vstack([[0.0, -(r + 0.55), 6.0], np.column_stack([np.zeros(40), (r + 0.55) * np.cos(a), (r + 0.55) * np.sin(a)]),
                   [0.0, r + 0.55, 6.0]])
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    u = np.linspace(0, s[-1], int(round(s[-1] / 0.3)) + 1)
    X = np.column_stack([np.interp(u, s, P[:, j]) for j in range(3)])
    l = np.linalg.norm(np.diff(X, axis=0), axis=1)
    k, n = rigidez_barrera(3.0), len(X)

    def palo():
        solido = cilindro((0, 0, 0), (1, 0, 0), r - 0.5, 20.0, lados=48, anillos=9)
        return Cuerpo(solido, 4.0, inercia_cilindro(4.0 / g, r, 20.0, 0), (0, 0, 0))

    A, x, v = palo(), X.copy(), np.zeros_like(X)
    malla = malla_acoplada(X, [A])
    for _ in range(6):
        cuerda = Sistema([Varilla(l, CUERDA_8MM)], None, fijos=(0, n - 1), kappa=k)
        p = SistemaAcoplado(cuerda, malla, kappa=k, tol_fuerza=1e-7).paso(x, v, 1 / 120, rayleigh=0.003)
        x, v = p.x, p.v
    B = palo()
    c = C.Conjunto([(C.PiezaCuerda(Varilla(l, CUERDA_8MM)), X)], fijos=[0, n - 1], rho=0.0, bloques=[B], bdf2=False)
    c.contactos = [C.ContactoCuerda(X, np.arange(n), bloques=[B], kappa=k)]
    for _ in range(6):
        c.paso(1 / 120)
    assert np.abs(c.x - x).max() < 1e-3 and np.abs(B.p - A.p).max() < 1e-3
    assert np.abs(A.p).max() > 1e-3 and B.t == pytest.approx(6 / 120)


# --------------------------------------------------------------------------
# La 24: el Hessiano, solo si hace falta
# --------------------------------------------------------------------------
def _cuerda_con_palo():
    """La cuerda en U que sostiene un palo, de la prueba de arriba, con una unión y con su contacto."""
    r, g = 2.0, C.G
    a = np.linspace(math.pi, 2 * math.pi, 40)
    P = np.vstack([[0.0, -(r + 0.55), 6.0], np.column_stack([np.zeros(40), (r + 0.55) * np.cos(a), (r + 0.55) * np.sin(a)]),
                   [0.0, r + 0.55, 6.0]])
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    u = np.linspace(0, s[-1], int(round(s[-1] / 0.3)) + 1)
    X = np.column_stack([np.interp(u, s, P[:, j]) for j in range(3)])
    n = len(X)
    palo = Cuerpo(cilindro((0, 0, 0), (1, 0, 0), r - 0.5, 20.0, lados=48, anillos=9), 4.0,
                  inercia_cilindro(4.0 / g, r, 20.0, 0), (0, 0, 0))
    cuerda = C.PiezaCuerda(Varilla(np.linalg.norm(np.diff(X, axis=0), axis=1), CUERDA_8MM), rayleigh=0.003)
    c = C.Conjunto([(cuerda, X)], fijos=[0, n - 1], rho=0.0, bloques=[palo],
                   uniones=[C.Union(n // 2, -1, k=20.0, L=0.1, ancla=X[n // 2] - [0.3, 0.0, 0.0])])
    c.contactos = [C.ContactoCuerda(X, np.arange(n), bloques=[palo], kappa=rigidez_barrera(3.0))]
    return c, X, palo


def test_el_hessiano_del_conjunto_es_la_suma_de_sus_partes(monkeypatch):
    """Lo que resuelve la primera vuelta de Newton, contra la cuenta de antes de la 24, que hacía todo
    junto: la misma matriz y la misma fuerza, bit a bit."""
    import scipy.sparse as sp
    c, X, palo = _cuerda_con_palo()
    n3, dt, hoy, vistos = X.size, 1 / 120, C.resolver, []
    monkeypatch.setattr(C, "resolver", lambda H, b: vistos.append((H.tocsr().copy(), b.copy())) or hoy(H, b))
    c.paso(dt)
    c2, _, _ = _cuerda_con_palo()
    palo2 = c2.bloques[0]
    palo2.empezar(dt)
    total = n3 + palo2.n
    q = {id(palo2): np.zeros(palo2.n)}
    M = np.zeros((len(X), 3, 3))
    M[:, np.arange(3), np.arange(3)] += c2.masa[:, None]
    Hq = sp.bsr_matrix((M / dt ** 2 + np.zeros_like(M), np.arange(len(X)), np.arange(len(X) + 1)), shape=(n3, n3)).tocsr()
    Hq = Hq + sp.block_diag([c2.piezas[0].freno(X.ravel()) / dt], format="csr")
    Ee, ge, He = c2._propia(X.ravel(), 2, False)
    Eb, gb, Hb = palo2.propia(q[id(palo2)], 2, False)
    g = np.concatenate([0.0 + ge, gb])
    H = sp.block_diag([He + Hq, sp.csr_matrix(Hb)], format="csr")
    k = c2.contactos[0]
    V = k.V(X, q)
    roce = k.malla.roce_desde(k.V(X), k.kappa, k.eps)
    assert roce is not None
    for _, gc, Hc in (k.malla.barrera_en(V, k.kappa), roce(V)):
        P = k.lleva(len(X), {id(palo2): n3}, total, q)
        g = g + P @ gc
        H = H + (P @ Hc @ P.T).tocsr()
    dof = np.setdiff1d(np.arange(total), [0, 1, 2, n3 - 3, n3 - 2, n3 - 1])
    H, (Hv, b) = H[dof][:, dof].tocsr(), vistos[0]
    assert b.tobytes() == (-g[dof]).tobytes()
    assert Hv.data.tobytes() == H.data.tobytes() and Hv.indices.tobytes() == H.indices.tobytes()


def test_el_conjunto_calcula_el_hessiano_una_vez_por_vuelta(monkeypatch):
    """Ninguno en la última vuelta, si ya convergió: antes de la 24, uno más. Y con orden 1, `_propia` da
    lo mismo que con orden 2."""
    c, X, _ = _cuerda_con_palo()
    hoy, cuenta = C.Conjunto._propia, [0, 0]
    E, g, _ = hoy(c, X.ravel(), 2, False)
    E1, g1, nada = hoy(c, X.ravel(), 1, False)
    assert E == E1 and g.tobytes() == g1.tobytes() and nada is None

    def contada(self, x, orden, proyectar):
        cuenta[proyectar] += orden == 2
        return hoy(self, x, orden, proyectar)
    monkeypatch.setattr(C.Conjunto, "_propia", contada)
    for _ in range(5):
        c.paso(1 / 120)
    assert c.sin_converger == c.partidos == 0 and cuenta[0] == c.newton > 10
