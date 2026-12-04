"""T15c: el contacto y el roce del motor (la barrera de IPC, la CCD y el roce de Coulomb, en
nudos/fisica/contacto.py, y el paso de nudos/fisica/integrador.py), contra la física conocida."""
from __future__ import annotations

import math

import ipctk
import numpy as np
import pytest
import scipy.sparse as sp

from nudos.fisica import integrador
from nudos.fisica.contacto import (DHAT, DMIN, FUERZA_MEDIA_FRANJA, MallaContacto, Solido,
                                   cilindro, rigidez_barrera)
from nudos.fisica.integrador import Sistema
from nudos.fisica.materiales import CUERDA_8MM, GRAVEDAD
from nudos.fisica.varilla import Varilla

G = GRAVEDAD / CUERDA_8MM.diametro_m    # la gravedad, en diámetros por segundo²


def recta(n, h, origen, direccion):
    d = np.asarray(direccion, float)
    return np.asarray(origen, float) + h * np.arange(n)[:, None] * d / np.linalg.norm(d)


def test_la_fuerza_de_la_barrera_a_media_franja():
    # Un nodo apoyado en una cara, a media franja: la barrera de rigidez 1 empuja
    # FUERZA_MEDIA_FRANJA, sea cual sea el largo de los tramos. Los nodos van lejos de la
    # diagonal de la mesa (x = y), que suma contactos con sus aristas.
    for h in (0.1, 0.25):
        X = recta(9, h, (0.013, -20.0, 0.5), (1, 0, 0))
        m = MallaContacto(X, altura_mesa=0.0)
        g = m.barrera(X, 1.0, 1)[1].reshape(-1, 3)
        assert -g[:, 2] == pytest.approx(np.full(9, FUERZA_MEDIA_FRANJA), rel=1e-4)
        assert np.abs(g[:, :2]).max() < 1e-9
    assert rigidez_barrera(2 * FUERZA_MEDIA_FRANJA) == pytest.approx(2.0)


def test_la_barrera_y_el_roce_dan_lo_que_dice_su_gradiente():
    # Contra diferencias finitas, en el borde de la franja y con el roce de un paso corrido.
    a = recta(11, 0.2, (-1, 0, 0), (1, 0, 0))
    b = recta(11, 0.2, (0, -1, DMIN + 0.03), (0.1, 1, 0))
    X = np.vstack([a, b])
    m = MallaContacto(X, nodos_por_cuerda=[11, 11])
    roce = m.roce_retrasado(X, 1.0)
    assert len(roce) > 0
    x = (X + [0.004, 0.002, 0.001] * np.r_[np.zeros(11), np.ones(11)][:, None]).ravel()
    for f in (lambda y, o: m.barrera(y, 1.0, o), roce.evaluar):
        g = f(x, 1)[1]
        h = 1e-7
        gfd = np.array([(f(x + h * u, 0) - f(x - h * u, 0)) / (2 * h) for u in np.eye(len(x))])
        assert np.abs(gfd - g).max() <= 1e-5 * np.abs(g).max()


# --- No atravesarse ---

@pytest.mark.parametrize("rapidez", [60.0, 600.0])
def test_dos_cuerdas_lanzadas_no_se_atraviesan(rapidez):
    # Dos cuerdas de 30 diámetros, cruzadas a 3 una de otra, lanzadas una contra otra a 0,5 y
    # a 5 m/s. A 5 m/s, en un paso cada una avanza 10 diámetros: sin la CCD, se atravesarían.
    # (Con cuerdas cortas, Newton puede llevar una por el costado de la otra dentro de un paso
    # largo, sin atravesarla: por eso las cuerdas son largas, y por eso T17 anima con subpasos.)
    n, dt = 151, 1 / 60
    a = recta(n, 0.2, (-15, 0, 0), (1, 0, 0))
    b = recta(n, 0.2, (0, -15, 3), (0, 1, 0))
    X = np.vstack([a, b])
    m = MallaContacto(X, nodos_por_cuerda=[n, n])
    s = Sistema([Varilla.desde_forma(a), Varilla.desde_forma(b)], m, kappa=rigidez_barrera(0.01))
    v = np.zeros_like(X)
    v[:n, 2], v[n:, 2] = rapidez, -rapidez
    assert rapidez * dt * 2 > 3 or rapidez < 100
    menor = math.inf
    for _ in range(20):
        p = s.paso(X, v, dt)
        assert p.convergio
        X, v = p.x, p.v
        menor = min(menor, m.distancia_minima(X))
        assert X[n + n // 2, 2] > X[n // 2, 2] + DMIN - 1e-9     # la de arriba sigue arriba
    assert DMIN - 1e-9 <= menor < DMIN + DHAT                      # se tocaron


def test_una_cuerda_lanzada_contra_un_palo_no_lo_atraviesa():
    # Una cuerda de 30 diámetros que cae a 5 m/s sobre un palo de 5 diámetros (4 cm): queda
    # arriba, con su eje a no menos de dmin de la malla del palo.
    R = 2.5
    palo = cilindro((0, 0, 0), (0, 1, 0), R - 0.5, 20.0)
    X = recta(151, 0.2, (-15, 0, R + 2.0), (1, 0, 0))
    m = MallaContacto(X, [palo])
    s = Sistema([Varilla.desde_forma(X)], m, kappa=rigidez_barrera(0.01))
    v = np.zeros_like(X)
    v[:, 2] = -600.0
    for _ in range(20):
        p = s.paso(X, v, 1 / 60)
        assert p.convergio
        X, v = p.x, p.v
        assert np.hypot(X[:, 0], X[:, 2]).min() >= R - 0.5 + DMIN - 1e-9
    assert X[75, 2] > 0                                            # sobre el palo, no debajo


def test_dar_pasos_dos_veces_da_lo_mismo():
    def correr():
        n = 21
        a = recta(n, 0.2, (-2, 0, 0), (1, 0, 0))
        b = recta(n, 0.2, (0, -2, 1.5), (0, 1, 0))
        X = np.vstack([a, b])
        m = MallaContacto(X, nodos_por_cuerda=[n, n])
        s = Sistema([Varilla.desde_forma(a), Varilla.desde_forma(b)], m, kappa=rigidez_barrera(0.01))
        v = np.zeros_like(X)
        v[n:, 2] = -100.0
        for _ in range(8):
            p = s.paso(X, v, 1 / 60)
            X, v = p.x, p.v
        return X
    assert correr().tobytes() == correr().tobytes()


# --- La 16: los mismos contactos no se buscan dos veces ---

class _SiempreBusca(MallaContacto):
    """El contacto de antes de la 16: cada vez busca los pares de nuevo."""

    def colisiones(self, x):
        col = ipctk.NormalCollisions()
        col.build(self.malla, self.V(x), self.dhat, self.dmin, self._bp)
        return col


def _choque(clase, pasos=8):
    """Una cuerda que cae sobre otra y la empuja, con roce: todo lo que pasa, byte a byte."""
    n = 21
    a, b = recta(n, 0.2, (-2, 0, 0), (1, 0, 0)), recta(n, 0.2, (0, -2, 1.2), (0, 1, 0))
    X = np.vstack([a, b])
    m = clase(X, nodos_por_cuerda=[n, n], altura_mesa=-0.5)
    s = Sistema([Varilla.desde_forma(a), Varilla.desde_forma(b)], m, kappa=rigidez_barrera(0.01))
    v = np.zeros_like(X)
    v[n:, 2] = -100.0
    todo = []
    for _ in range(pasos):
        p = s.paso(X, v, 1 / 60)
        X, v = p.x, p.v
        todo.append((X.tobytes(), v.tobytes(), p.iteraciones, p.fuerza, p.convergio))
    return todo


def _cruzadas():
    """Dos cuerdas que se cruzan a 1 diámetro, dentro de la franja de la barrera."""
    return np.vstack([recta(21, 0.2, (-2.05, 0, 0.5), (1, 0, 0)), recta(21, 0.2, (0, -2.05, 1.5), (0, 1, 0))])


def _contar(monkeypatch):
    """Las posiciones en que ipctk busca contactos, en orden."""
    vistas = []

    class Contadas(ipctk.NormalCollisions):
        def build(self, malla, V, *resto):
            vistas.append(np.asarray(V).tobytes())
            super().build(malla, V, *resto)

    monkeypatch.setattr("nudos.fisica.contacto.ipctk.NormalCollisions", Contadas)
    return vistas


def test_no_buscar_dos_veces_da_lo_mismo_bit_a_bit():
    con = _choque(MallaContacto)
    assert con == _choque(_SiempreBusca)
    assert max(it for _, _, it, _, _ in con) > 5       # hubo choque y vueltas de Newton


def test_los_contactos_de_una_posicion_se_buscan_una_sola_vez(monkeypatch):
    vistas = _contar(monkeypatch)
    _choque(MallaContacto)
    ahora = len(vistas)
    # Nunca la misma posición dos veces seguidas: ni al aceptar un paso de Newton ni al pasar de un
    # subpaso al siguiente, que son las que se repetían.
    assert all(a != b for a, b in zip(vistas, vistas[1:])) and ahora > 20
    vistas.clear()
    _choque(_SiempreBusca)
    assert len(vistas) > 1.8 * ahora


def test_los_contactos_guardados_son_los_de_esa_posicion(monkeypatch):
    X = _cruzadas()
    vistas = _contar(monkeypatch)
    m = MallaContacto(X, nodos_por_cuerda=[21, 21])
    cerca = m.barrera(X, 1.0)
    lejos = X.copy()
    lejos[21:, 2] += 1.0
    assert m.barrera(lejos, 1.0, 0) == 0.0 < cerca[0]            # otra posición, otros contactos
    assert m.barrera(X, 1.0)[0] == cerca[0] and len(vistas) == 3   # y de vuelta
    m.barrera(X.ravel(), 1.0, 0)                                  # la misma, aplanada o copiada
    m.distancia_minima(X.copy())
    m.roce_retrasado(X, 1.0)
    assert len(vistas) == 3
    # Lo que cuenta es lo que vale x, no el arreglo: si se cambia ahí mismo, se busca otra vez.
    Y = X.copy()
    m.barrera(Y, 1.0, 0)
    Y[21:, 2] += 1.0
    assert m.barrera(Y, 1.0, 0) == 0.0 and len(vistas) == 4
    # Y cuenta bit a bit: el corrimiento más chico ya es otra posición.
    Z = X.copy()
    Z[0, 0] = np.nextafter(Z[0, 0], 1.0)
    m.barrera(X, 1.0, 0)
    m.barrera(Z, 1.0, 0)
    assert len(vistas) == 6


def test_cada_malla_guarda_los_suyos():
    X = _cruzadas()
    una = MallaContacto(X, nodos_por_cuerda=[21, 21])
    otra = MallaContacto(X, nodos_por_cuerda=[21, 21], dhat=0.02)
    assert una.barrera(X, 1.0, 0) > 0.0 == otra.barrera(X, 1.0, 0)
    assert una.barrera(X, 1.0, 0) == _SiempreBusca(X, nodos_por_cuerda=[21, 21]).barrera(X, 1.0, 0)


# --- La 24: el Hessiano, solo si hace falta ---

def _mismas(a, b) -> bool:
    """Dos matrices dispersas, iguales bit a bit."""
    a, b = a.tocsr(), b.tocsr()
    return (a.indptr.tobytes(), a.indices.tobytes(), a.data.tobytes()) == (b.indptr.tobytes(), b.indices.tobytes(),
                                                                           b.data.tobytes())


def test_con_orden_1_lo_tercero_da_el_hessiano():
    X = _cruzadas()
    m = MallaContacto(X, nodos_por_cuerda=[21, 21], altura_mesa=0.0)
    roce = m.roce_retrasado(X, 1.0)
    assert len(roce) > 0
    y = (X + [0.004, 0.002, 0.001] * np.r_[np.zeros(21), np.ones(21)][:, None]).ravel()
    V, clamp = m.V(y), ipctk.PSDProjectionMethod.CLAMP
    de_ipctk = (ipctk.BarrierPotential(m.dhat, 1.0).hessian(m.colisiones(y), m.malla, V, project_hessian_to_psd=clamp),
                roce.potencial.hessian(roce.colisiones, m.malla, np.asfortranarray(V - m.V(X)), project_hessian_to_psd=clamp))
    for f, directo in zip((lambda o: m.barrera(y, 1.0, o), lambda o: roce.evaluar(y, o)), de_ipctk):
        (E, g, H), (E1, g1, hessiano) = f(2), f(1)
        directo = sp.csr_matrix(directo)[:126, :126]
        directo.sort_indices()
        assert _mismas(H, directo)
        assert E == E1 == f(0) and g.tobytes() == g1.tobytes()
        # También si, entre una cosa y la otra, la malla buscó los contactos de otra posición.
        m.barrera(X + 0.5, 1.0, 0)
        assert _mismas(hessiano(), H) and H.nnz > 0


def test_newton_pide_el_hessiano_solo_si_hace_falta():
    """Con E = (x² − 1)²/4, que cerca de 0 se curva hacia abajo: ahí pide también el proyectado, y donde ya
    llegó, ninguno."""
    pedidos, vistos = [], []

    def evaluar(x, orden):
        E = float(np.sum((x ** 2 - 1) ** 2)) / 4
        if orden == 0:
            return E
        assert orden == 1
        vistos.append(x.tobytes())

        def hessiano(proyectar):
            pedidos.append((x.tobytes(), proyectar))
            d = 3 * x ** 2 - 1
            return sp.diags(np.maximum(d, 0.5) if proyectar else d, format="csr")
        return E, x ** 3 - x, hessiano

    r = integrador.newton(evaluar, np.array([0.1, 0.1, 0.1]))
    assert r.convergio and np.allclose(r.x, 1.0, atol=1e-9) and r.fuerza < 1e-9
    assert [p for p in pedidos if p[0] == vistos[0]] == [(vistos[0], False), (vistos[0], True)]
    assert [x for x, proyectar in pedidos if not proyectar] == vistos[:-1]      # uno por vuelta, y al llegar ninguno
    assert len(vistos) == r.iteraciones + 1
    assert vistos[-1] == r.x.tobytes() and all(x != vistos[-1] for x, _ in pedidos)


def test_newton_sin_la_funcion_lo_pide_con_orden_2():
    pedidos = []

    def evaluar(x, orden, proyectar=False):
        E = float(np.sum((x ** 2 - 1) ** 2)) / 4
        if orden == 2:
            pedidos.append(proyectar)
        d = 3 * x ** 2 - 1
        return E if orden == 0 else (E, x ** 3 - x, None if orden == 1 else
                                     sp.diags(np.maximum(d, 0.5) if proyectar else d, format="csr"))
    r = integrador.newton(evaluar, np.array([0.1, 0.1, 0.1]))
    assert r.convergio and pedidos[:2] == [False, True] and pedidos.count(False) == r.iteraciones


@pytest.mark.parametrize("dt, rayleigh, resortes", [(1 / 60, 0.0, False), (1 / 60, 0.01, True), (None, 0.0, True)])
def test_el_paso_da_la_energia_de_antes_bit_a_bit(monkeypatch, dt, rayleigh, resortes):
    """Lo que `Sistema.paso` le da a Newton, contra la cuenta de antes de la 24, que hacía todo junto."""
    X = _cruzadas()
    n = len(X)
    m = MallaContacto(X, nodos_por_cuerda=[21, 21], altura_mesa=0.0)
    rng = np.random.default_rng(24)
    s = Sistema([Varilla.desde_forma(X[:21]), Varilla.desde_forma(X[21:], curvatura=np.zeros((19, 3)))], m, kappa=0.7,
                fuerzas=rng.normal(0, 0.1, (n, 3)), resortes=(np.full(n, 3.0), X + 0.01) if resortes else None)
    v = rng.normal(0, 0.5, (n, 3))
    dadas = []
    monkeypatch.setattr(integrador, "newton", lambda f, x0, **k: dadas.append(f) or integrador.Resultado(x0, 0, 0.0, True))
    s.paso(X, v, dt, viscosidad=0.2, rayleigh=rayleigh)
    evaluar, = dadas
    roce = m.roce_retrasado(X, 0.7)
    x0 = X.ravel()
    if dt is None:
        A, meta = np.full(3 * n, 2.0), x0
    else:
        A = np.repeat(s.masa, 3) / dt ** 2 + np.repeat(np.full(n, 0.2), 3) / dt
        meta = (X + dt * v * (s.masa / (s.masa + 0.2 * dt))[:, None]).ravel()
    D = None
    if rayleigh:
        D = (rayleigh / dt) * sp.block_diag([w.evaluar(x0[3 * a:3 * a + 63], 2, True)[2]
                                             for w, a in zip(s.varillas, (0, 21))], format="csr")

    def antes(y, proyectar):
        d = y - meta
        inercia = 0.5 * float(np.sum(A * d * d))
        E, g, H = s.elastica(y, 2, proyectar)
        g, H = g + A * d, H + sp.diags(A, format="csr")
        if D is not None:
            e = y - x0
            De = D @ e
            inercia += 0.5 * float(e @ De)
            g, H = g + De, H + D
        E += inercia
        for parte in (m.barrera(y, 0.7), roce.evaluar(y)):
            E, g, H = E + parte[0], g + parte[1], H + parte[2]
        return E, g, H

    for k in (0.0, 1.0):
        y = x0 + k * 1e-3 * rng.normal(size=3 * n)
        E, g, hessiano = evaluar(y, 1)
        for proyectar in (False, True):
            Ea, ga, Ha = antes(y, proyectar)
            assert E == Ea and g.tobytes() == ga.tobytes() and _mismas(hessiano(proyectar), Ha)
        assert evaluar(y, 0) == pytest.approx(E, rel=1e-12)


def test_el_hessiano_se_calcula_una_vez_por_vuelta(monkeypatch):
    """Ninguno en la última, que ya convergió: antes de la 24, uno más por subpaso."""
    cuenta = [0, 0]
    hoy = Sistema.elastica

    def contada(self, x, orden=2, proyectar=False):
        cuenta[proyectar] += orden == 2
        return hoy(self, x, orden, proyectar)
    monkeypatch.setattr(Sistema, "elastica", contada)
    todo = _choque(MallaContacto)
    assert all(convergio for *_, convergio in todo)
    assert cuenta[0] == sum(it for _, _, it, _, _ in todo) > 20


# --- El cabrestante (Euler-Eytelwein) ---

def cuerda_sobre_palo(R, h, colgado):
    """La cuerda colgada a los dos lados de un palo horizontal: media vuelta por arriba."""
    r = R + 0.5
    izq = [[-r, 0, z] for z in np.arange(-colgado, 0, h)]
    arco = [[r * math.cos(t), 0, r * math.sin(t)] for t in np.linspace(math.pi, 0, int(math.pi * r / h) + 1)]
    der = [[r, 0, z] for z in np.arange(-h, -colgado - 1e-9, -h)]
    return np.array(izq + arco + der)


def corrimiento_por_paso(cociente, T=100.0, pasos=20):
    """Una cuerda sobre un palo de 4 cm, con μ = 0,45 con la madera, media vuelta (θ = π), T
    de un lado y cociente·e^(μθ)·T del otro: cuánto se corre por paso al final, en diámetros."""
    R, h, mu = 2.5, 0.25, 0.45
    X = cuerda_sobre_palo(R, h, 5.0)
    N = len(X)
    W = cociente * math.exp(mu * math.pi) * T
    F = np.zeros((N, 3))
    F[0, 2], F[-1, 2] = -W, -T
    m = MallaContacto(X, [cilindro((0, 0, 0), (0, 1, 0), R - 0.5, 10.0)], mu_solidos=mu)
    s = Sistema([Varilla.desde_forma(X)], m, fuerzas=F, kappa=rigidez_barrera(W * h / R),
                tol_fuerza=1e-6 * T, eps_roce=1e-4)
    z = []
    for _ in range(pasos):
        p = s.paso(X)
        assert p.convergio
        X = p.x
        z.append(X[0, 2])
    return (z[-6] - z[-1]) / 5


def test_el_cabrestante_aguanta_debajo_del_limite():
    # Al 95 % de e^(μθ), el roce aguanta: la cuerda se corre menos que el roce estático
    # suavizado (eps_roce = 10⁻⁴ diámetros por paso).
    assert abs(corrimiento_por_paso(0.95)) < 3e-4


def test_el_cabrestante_desliza_encima_del_limite():
    assert corrimiento_por_paso(1.05, pasos=8) > 1e-2


# --- La tabla inclinada ---

def tabla(alfa, medio=50.0):
    """Una tabla que sube en x con el ángulo alfa: la malla, la dirección cuesta arriba y la
    normal."""
    s = np.array([math.cos(alfa), 0.0, math.sin(alfa)])
    y = np.array([0.0, 1.0, 0.0])
    V = np.array([-medio * (s + y), medio * (s - y), medio * (s + y), medio * (y - s)])
    return Solido(V, np.array([[0, 1, 2], [0, 2, 3]], np.int32)), s, np.cross(s, y)


def cuesta_abajo(grados, mu=0.45, pasos=60, dt=1 / 240):
    """Un trozo de cuerda de 3 diámetros apoyado en la tabla, suelto: cuánto baja, en
    diámetros, en pasos·dt segundos."""
    alfa = math.radians(grados)
    t, s, normal = tabla(alfa)
    h = 0.25
    X = (np.arange(13) * h - 1.5)[:, None] * s + [0, 0.3, 0] + (DMIN + DHAT / 2) * normal
    m = MallaContacto(X, [t], mu_solidos=mu)
    S = Sistema([Varilla.desde_forma(X)], m, eps_roce=1e-5, tol_fuerza=1e-10,
                kappa=rigidez_barrera(CUERDA_8MM.peso_por_d * h * math.cos(alfa)))
    Y, V = X, np.zeros_like(X)
    for _ in range(pasos):
        p = S.paso(Y, V, dt)
        assert p.convergio
        Y, V = p.x, p.v
        assert m.distancia_minima(Y) >= DMIN - 1e-9
    return -float((Y - X).mean(axis=0) @ s)


def test_la_tabla_inclinada_sostiene_debajo_del_angulo_del_roce():
    # Con μ = 0,45, el ángulo del roce es atan(0,45) = 24,2°.
    assert abs(cuesta_abajo(20.0)) < 0.002
    assert abs(cuesta_abajo(23.0)) < 0.005


@pytest.mark.parametrize("grados", [28.0, 35.0])
def test_la_tabla_inclinada_desliza_encima_del_angulo_del_roce(grados):
    # Desliza con la aceleración g (sen α − μ cos α).
    alfa, t = math.radians(grados), 60 / 240
    esperado = 0.5 * G * (math.sin(alfa) - 0.45 * math.cos(alfa)) * t ** 2
    assert cuesta_abajo(grados) == pytest.approx(esperado, rel=0.03)


def test_el_roce_con_un_anfitrion_es_el_suyo():
    # El roce de un par es el promedio de sus vértices (ipctk): cada vértice de un anfitrión
    # lleva 2·μ − μ_cuerda, así que cuerda con anfitrión da μ, y cuerda con cuerda, μ_cuerda.
    X = recta(5, 0.25, (0, 0, 0.5), (1, 0, 0))
    m = MallaContacto(X, [cilindro((0, 5, 0), (1, 0, 0), 1.0, 4.0, mu=0.2)], altura_mesa=0.0)
    mezcla = ipctk.TangentialCollisions.default_blend_mu
    assert mezcla(m.mu[0], m.mu[-1]) == pytest.approx(CUERDA_8MM.mu_madera)    # la mesa
    assert mezcla(m.mu[0], m.mu[5]) == pytest.approx(0.2)                       # el palo
    assert mezcla(m.mu[0], m.mu[1]) == pytest.approx(CUERDA_8MM.mu_cuerda)
