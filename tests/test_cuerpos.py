"""Los cuerpos rígidos que la cuerda mueve (T21e, nudos/fisica/cuerpos.py) y la suma de bloques en el
Newton de la cuerda (nudos/fisica/acoplado.py)."""
import math

import numpy as np
import pytest

from nudos.fisica.acoplado import SistemaAcoplado
from nudos.fisica.asentar import material_de
from nudos.fisica.contacto import MallaContacto, cilindro, rigidez_barrera
from nudos.fisica.cuerpos import (GIRO_MAX, RADIO, Cuerpo, Empuje, comprobar, giro, inercia_caja, inercia_cilindro,
                                  malla_acoplada, mover)
from nudos.fisica.integrador import GRAVEDAD, Sistema
from nudos.fisica.varilla import Varilla

G = GRAVEDAD / 0.008


def _palo(largo=20.0, radio=2.0, z=0.0, peso=5.0, **kw):
    """Un palo acostado a lo largo de x."""
    s = cilindro((0, 0, z), (1, 0, 0), radio - 0.5, largo, lados=48, anillos=9)
    return Cuerpo(s, peso, inercia_cilindro(peso / G, radio, largo, 0), (0, 0, z), **kw)


def _cuerda(P, h=0.25):
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    u = np.linspace(0, l[-1], int(round(l[-1] / h)) + 1)
    return np.column_stack([np.interp(u, l, P[:, j]) for j in range(3)])


def test_el_giro_y_su_derivada():
    rng = np.random.default_rng(2)
    w = rng.normal(size=3) * 0.4
    R = giro(w)
    assert np.allclose(R @ R.T, np.eye(3)) and np.linalg.det(R) == pytest.approx(1.0)
    c = _palo()
    c.terminar(np.array([0.3, -0.2, 0.5, 1.0, 2.0, -1.5]), 0.01)
    q = rng.normal(size=6) * 0.3
    P0 = rng.normal(size=(4, 3)) * 5
    J = c._J(P0, q)
    for k in range(6):
        e = np.zeros(6)
        e[k] = 1e-6
        assert np.allclose((c.de(P0, q + e) - c.de(P0, q - e)) / 2e-6, J[:, :, k], atol=1e-6)


def test_la_energia_del_cuerpo():
    """El gradiente y el Hessiano de lo propio (inercia, peso, apoyos, topes y empuje) son los de su
    energía; el Hessiano deja afuera la segunda derivada del giro, que con giros chicos casi no pesa."""
    e = Empuje((9.0, 0, 0), (0, 1, 0), 10.0, 20.0)
    c = _palo(apoyos=[(9.0, 0, -2.0), (-9.0, 0, -2.0)], suelo=-1.9, empujes=[e], topes={0: (-0.01, 0.01)})
    c.empezar(1 / 120)
    c.empezar(1 / 120)
    rng = np.random.default_rng(3)
    q = rng.normal(size=6) * 0.02
    E, g, H = c.propia(q, 2)
    for k in range(6):
        d = np.zeros(6)
        d[k] = 1e-6
        assert (c.propia(q + d, 0) - c.propia(q - d, 0)) / 2e-6 == pytest.approx(g[k], rel=1e-4, abs=1e-4)
        dg = (c.propia(q + d, 1)[1] - c.propia(q - d, 1)[1]) / 2e-6
        assert np.allclose(dg, H[k], atol=0.02 * np.abs(H).max())
    assert np.allclose(H, H.T)


def test_un_cuerpo_suelto_cae_y_se_apoya():
    """Sin nada que lo sostenga, cae con la gravedad; con apoyos, se queda en el suelo y quieto."""
    x = _cuerda(np.array([[50.0, 0, 0], [60.0, 0, 0]]))
    c = _palo(freno=0.0)
    mover(x, [c], 6, mesa=-400.0, fuerza=1.0)
    t = 6 / 60
    assert c.p[2] == pytest.approx(-0.5 * G * t * t, rel=0.1)
    c = _palo(apoyos=[(9, 1, -2), (9, -1, -2), (-9, 1, -2), (-9, -1, -2)], suelo=-2.0)
    m = mover(x, [c], 12, mesa=-400.0, fuerza=1.0)
    assert abs(c.p[2]) < 0.05 and np.abs(c.R - np.eye(3)).max() < 1e-3
    assert m.sin_converger == 0


def test_los_grados_de_libertad():
    """Un cuerpo se mueve solo por donde puede: este gira alrededor de z y se corre en y, y una mano lo
    empuja hasta su fuerza, y lo suelta."""
    x = _cuerda(np.array([[50.0, 0, 0], [60.0, 0, 0]]))
    e = Empuje((9.0, 0, 0), (0, 1, 0), 10.0, 20.0, recorrido=4.0, hasta=0.6)
    c = _palo(corre=[(0, 1, 0)], gira=[(0, 0, 1)], empujes=[e], freno=0.05)
    mover(x, [c], 30, mesa=-400.0, fuerza=1.0)
    assert c.p[0] == c.p[2] == 0.0 and c.p[1] > 0.1
    assert np.allclose(c.R[2], [0, 0, 1]) and math.atan2(c.R[1, 0], c.R[0, 0]) > 0.05
    assert c.de((9.0, 0, 0))[0, 1] <= 4.0 + 1.0
    assert c.tope(np.array([0.0, 2 * GIRO_MAX * RADIO])) == pytest.approx(0.5)


def test_la_cuerda_sostiene_un_palo():
    """Un palo que cuelga de una cuerda que pasa por debajo, sostenida de las dos puntas: la cuerda lo
    aguanta con su peso, nada se atraviesa y la fuerza pasa de uno a otra."""
    r, peso = 2.0, 6.0
    a = np.linspace(math.pi, 2 * math.pi, 60)
    U = np.column_stack([np.zeros(60), (r + 0.55) * np.cos(a), (r + 0.55) * np.sin(a)])
    P = np.vstack([[0.0, -(r + 0.55), 8.0], U, [0.0, r + 0.55, 8.0]])
    x = _cuerda(P)
    from nudos.fisica.usar import Mano
    n = len(x)
    manos = [Mano(np.arange(3), (0, 0, 1), 0.0, 50.0, 0.0), Mano(np.arange(n - 3, n), (0, 0, 1), 0.0, 50.0, 0.0)]
    c = _palo(radio=r, peso=peso, corre=[(0, 0, 1)], gira=[])
    m = mover(x, [c], 40, manos=manos, mesa=-400.0, fuerza=10.0)
    assert comprobar(m, [c], mesa=-400.0) == []
    assert m.sin_converger == 0
    assert -0.6 < c.p[2] < 0.05 and abs(c.v[0]) < 2.0       # baja un poco y la cuerda lo aguanta
    # La cuerda tira de las manos con el peso del palo (y el suyo).
    f = sum(200.0 * 3 * float((x[mm.nodos] - m.X[-1][mm.nodos])[:, 2].mean()) for mm in manos)
    assert f == pytest.approx(peso, rel=0.35)


def test_el_roce_arrastra_la_cuerda():
    """Un palo que gira arrastra la cuerda que lo abraza: el roce va con el movimiento relativo."""
    r = 2.0
    a = np.linspace(1.5 * math.pi, 2.4 * math.pi, 60)
    P = np.column_stack([np.zeros(60), (r + 0.53) * np.cos(a), (r + 0.53) * np.sin(a)])
    x = _cuerda(P)
    c = _palo(radio=r, peso=5.0, corre=[], gira=[(1, 0, 0)], freno=0.0)
    c.v = np.array([40.0])                                    # gira hacia arriba por el costado +y
    antes = x[:, 2].mean()
    m = mover(x, [c], 4, mesa=-400.0, fuerza=2.0)
    assert comprobar(m, [c], mesa=-400.0) == []
    quieto = _palo(radio=r, peso=5.0, corre=[], gira=[(1, 0, 0)], freno=1e6)
    k = mover(x, [quieto], 4, mesa=-400.0, fuerza=2.0)
    assert m.X[-1][:, 2].mean() > k.X[-1][:, 2].mean() + 0.005, antes


def test_sin_bloques_da_lo_de_siempre():
    """Con un cuerpo que no se puede mover, el paso acoplado da el mismo que `Sistema` con el mismo palo
    de anfitrión."""
    r = 2.0
    P = np.array([[0.0, -6, r + 0.6], [0.0, 6, r + 0.6]])
    x = _cuerda(P)
    L = np.linalg.norm(np.diff(x, axis=0), axis=1)
    var = Varilla(L, material_de(1.0), curvatura=Varilla.curvatura_de(x))
    s = cilindro((0, 0, 0), (1, 0, 0), r - 0.5, 20.0, lados=48, anillos=9)
    k = rigidez_barrera(1.0)
    malla = MallaContacto(x, [s], altura_mesa=-10.0)
    a = Sistema([var], malla, kappa=k, roce=True, tol_fuerza=1e-7).paso(x, np.zeros_like(x), dt=1 / 120,
                                                                       viscosidad=0.01)
    fijo = Cuerpo(s, 1.0, np.eye(3), (0, 0, 0), corre=[], gira=[])
    m = malla_acoplada(x, [fijo], mesa=-10.0)
    b = SistemaAcoplado(Sistema([var], None, kappa=k), m, kappa=k, eps_roce=1e-3,
                        tol_fuerza=1e-7).paso(x, np.zeros_like(x), 1 / 120, viscosidad=0.01)
    assert np.allclose(a.x, b.x, atol=1e-7)


def test_comprobar_ve_lo_que_se_atraviesa():
    """Si el cuerpo queda dentro de la cuerda, o la cruza de un cuadro al siguiente, se dice."""
    x = _cuerda(np.array([[0.0, -6, 3.0], [0.0, 6, 3.0]]))
    c = _palo(radio=2.0, corre=[(0, 0, 1)], gira=[])
    m = mover(x, [c], 1, mesa=-400.0, fuerza=1.0)
    M = m.matrices[0][-1].copy()
    M[2, 3] += 1.0
    m.matrices[0][-1] = M
    assert any("menos de dmin" in f for f in comprobar(m, [c], mesa=-400.0))
    M[2, 3] += 9.0
    assert any("pasa a menos" in f for f in comprobar(m, [c], mesa=-400.0))


def test_la_inercia():
    assert np.allclose(np.diag(inercia_caja(12.0, (1, 2, 3))), [13, 10, 5])
    assert np.allclose(np.diag(inercia_cilindro(2.0, 1.0, 6.0, 0)), [1.0, 6.5, 6.5])


def test_frenar_detiene_las_manos():
    """Cuando `frenar` da True, las manos recorren todavía un poco, cada vez más despacio, y se quedan ahí
    con su fuerza; y `parar` termina los cuadros."""
    from nudos.fisica.usar import FRENAR, Mano
    x = _cuerda(np.array([[0.0, 0, 0], [8.0, 0, 0]]))
    n = len(x)
    manos = [Mano(np.arange(n - 3, n), (1, 0, 0), 10.0, 50.0, 400.0)]
    c = _palo(peso=5.0, corre=[(0, 0, 1)], gira=[], z=-60.0)
    m = mover(x, [c], 200, manos=manos, mesa=-400.0, fuerza=2.0, antes=0.0,
              frenar=lambda i, x, cs: i >= 40, parar=lambda i, x, cs: i >= 100)
    assert len(m.X) == 101
    p = np.array([h[0][0] for h in m.manos])
    v = np.diff(p) * 60
    assert v[38] > 8.0 and abs(v[-1]) < 0.5
    assert p[-1] - p[40] == pytest.approx(FRENAR, abs=0.6)


def test_los_candidatos_dan_los_mismos_contactos():
    """Los contactos y el paso libre que salen de los candidatos guardados son los de buscarlos cada vez,
    también cuando algo se movió poco desde la búsqueda."""
    import ipctk
    r = 2.0
    a = np.linspace(math.pi, 2 * math.pi, 60)
    P = np.column_stack([np.zeros(60), (r + 0.53) * np.cos(a), (r + 0.53) * np.sin(a)])
    x = _cuerda(P)
    c = _palo(radio=r)
    m = malla_acoplada(x, [c], mesa=-10.0)
    rng = np.random.default_rng(5)
    V = m.todos(x, [c.vertices(np.zeros(6))])
    for k in range(6):
        W = np.asfortranarray(V + rng.normal(size=V.shape) * 0.003 * k)
        col = ipctk.NormalCollisions()
        col.build(m.malla, W, m.dhat, m.dmin, m._bp)
        mio = m.pares(W)
        assert len(mio) == len(col) > 0
        B = ipctk.BarrierPotential(m.dhat, 1.0)
        assert B(mio, m.malla, W) == pytest.approx(B(col, m.malla, W), rel=1e-9)
        for lejos in (0.01, 1.0):
            D = np.zeros_like(W)
            D[:len(x), 2] = lejos
            otro = np.asfortranarray(W + D)
            libre = ipctk.compute_collision_free_stepsize(m.malla, W, otro, min_distance=m.dmin, broad_phase=m._bp,
                                                          narrow_phase_ccd=m._ccd)
            assert m.libre(W, otro) == pytest.approx(min(1.0, libre), abs=1e-9)


def test_el_paso_acoplado_da_la_energia_de_antes_bit_a_bit(monkeypatch):
    """Lo que `SistemaAcoplado.paso` le da a Newton, contra la cuenta de antes de la 24, que hacía todo
    junto; y el Hessiano se calcula una vez por vuelta, ninguno en la última."""
    import scipy.sparse as sp

    from nudos.fisica import acoplado
    r, k, dt = 2.0, 3.0, 1 / 120
    x = _cuerda(np.array([[0.0, -6, r + 0.52], [0.0, 6, r + 0.52]]))
    c = _palo(radio=r)
    m = malla_acoplada(x, [c], mesa=-10.0)
    var = Varilla(np.linalg.norm(np.diff(x, axis=0), axis=1), material_de(1.0), curvatura=Varilla.curvatura_de(x))
    cuerda = Sistema([var], None, kappa=k)
    s = SistemaAcoplado(cuerda, m, kappa=k)
    dadas, hoy = [], acoplado.newton
    monkeypatch.setattr(acoplado, "newton", lambda f, y0, **kw: dadas.append((f, y0)) or hoy(f, y0, **kw))
    cuenta = [0, 0]
    elastica = Sistema.elastica

    def contada(self, y, orden=2, proyectar=False):
        cuenta[proyectar] += orden == 2
        return elastica(self, y, orden, proyectar)
    monkeypatch.setattr(Sistema, "elastica", contada)
    rng = np.random.default_rng(24)
    v = rng.normal(0, 0.3, x.shape)
    p = s.paso(x, v, dt, viscosidad=0.2, rayleigh=0.003)
    assert p.convergio and cuenta[0] == p.iteraciones > 1
    (evaluar, y0), = dadas
    # Las cuentas de antes, con un cuerpo igual puesto donde el paso empezó.
    otro = _palo(radio=r)
    otro.empezar(dt)
    s.bloques[:] = m.bloques[:] = [otro]
    nx, masa = 3 * len(x), cuerda.masa
    A = np.repeat(masa, 3) / dt ** 2 + np.repeat(np.full(len(x), 0.2), 3) / dt
    meta = (x + dt * v * (masa / (masa + 0.2 * dt))[:, None]).ravel()
    D = (0.003 / dt) * sp.block_diag([var.evaluar(x.ravel(), 2, True)[2]], format="csr")
    V0 = s.vertices(y0)
    roce = m.roce_desde(V0, k, s.eps)
    assert roce is not None
    for paso in (0.0, 1e-3):
        y = y0 + paso * rng.normal(size=len(y0))
        xq, q = y[:nx], y[nx:]
        E, g, hessiano = evaluar(y, 1)
        for proyectar in (False, True):
            d, e = xq - meta, xq - x.ravel()
            De = D @ e
            Ea = 0.5 * float(np.sum(A * d * d))
            Ea += 0.5 * float(e @ De)
            V = s.vertices(y)
            Ee, ge, He = cuerda.elastica(xq, 2, proyectar)
            gx = ge + A * d + De
            Hx = He + sp.diags(A, format="csr") + D
            Ea += Ee
            Eb, gb, Hb = otro.propia(q, 2, proyectar)
            Ea += Eb
            ga, Ha = np.concatenate([gx, gb]), sp.block_diag([Hx, sp.csr_matrix(Hb)], format="csr")
            P = s._lleva([q])
            for parte in (m.barrera_en(V, k), roce(V)):
                Ea += parte[0]
                ga = ga + P.T @ parte[1]
                Ha = Ha + P.T @ parte[2] @ P
            Ha, H = sp.csr_matrix(Ha), hessiano(proyectar)
            assert E == Ea and g.tobytes() == ga.tobytes()
            assert H.data.tobytes() == Ha.data.tobytes() and H.indices.tobytes() == Ha.indices.tobytes()


def test_el_comienzo_va_frenado():
    """Al empezar, la cuerda y los cuerpos van frenados y se sueltan de a poco: una cuerda que sale de una
    pose sin su tensión no brinca en el primer cuadro, y después cae como siempre."""
    from nudos.fisica import cuerpos as C
    assert C.soltado(0.0, 0.3) == 1.0 and C.soltado(0.3, 0.3) == C.soltado(9.0, 0.3) == C.soltado(0.0, 0.0) == 0.0
    c = _palo(corre=[(0, 0, 1)], gira=[], freno=0.0)
    c.arranca = C.ARRANCA
    c.empezar(1 / 120)
    antes = c.C[0, 0]
    c.terminar(np.zeros(1), C.ARRANCA)
    c.empezar(1 / 120)
    assert antes == pytest.approx(C.FRENO_ARRANCA * 120) and c.C[0, 0] == 0.0
    # Una cuerda con una punta corrida de donde iría: sin el freno se acomoda en un cuadro.
    x = _cuerda(np.array([[50.0, 0, 0], [60.0, 0, 0]]))
    x[:, 2] += 0.3 * np.exp(-((x[:, 0] - 55.0) / 0.6) ** 2)

    def primera(arranca):
        m = mover(x, [_palo()], 4, mesa=-400.0, fuerza=1.0, memoria=False, arranca=arranca)
        X = np.array(m.X)
        return np.linalg.norm(X[2] - 2 * X[1] + X[0], axis=1).max() * 3600
    assert primera(C.ARRANCA) < 0.5 * primera(0.0)
