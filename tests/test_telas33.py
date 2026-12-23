"""Las telas de prueba con el motor (`escenas33.telas`) y lo que les hizo falta: los apoyos lisos, las capas, la tela cosida
de varios paños y el aire sobre un cuerpo cerrado (`tasks/t/prueba-telas.md`)."""
import numpy as np
import pytest

from nudos import lugares as L
from nudos.escenas33 import telas as S
from nudos.fisica import conjunto as C
from nudos.fisica import tela as T
from nudos.fisica import viento as W

Z = np.array([0.0, 0.0, 1.0])


def _pano(n=6, m=5, lado=4.0, z=0.0):
    x, y = np.meshgrid(lado * np.arange(n), lado * np.arange(m), indexing="ij")
    return np.stack([x, y, np.full(x.shape, float(z))], -1)


def _lona(*panos, **kw):
    return T.LonaCosida([T.Pano(P, afuera=Z) for P in panos],
                        **{"gramaje": 0.3, "k_estirar": 100.0, "k_cortar": 15.0, "flexion": 0.02, "blando": 0.3, **kw})


def _derivada(que, X, i):
    """El gradiente de una energía en el nodo i, por diferencias."""
    g = np.zeros(3)
    for k in range(3):
        d = np.zeros_like(X)
        d[i, k] = 1e-5
        g[k] = (que.evaluar(X + d, 0)[0] - que.evaluar(X - d, 0)[0]) / 2e-5
    return g


def _suma(que, X):
    F = np.zeros_like(X)
    for i, g in que.evaluar(X, 1)[1]:
        np.add.at(F, i, g)
    return F


def test_un_apoyo_empuja_por_su_normal():
    X = np.random.default_rng(1).normal(0, 1.0, (12, 3))
    a = C.Apoyo(np.arange(12), S.cilindro([0, 0, 0], [1, 0, 0], 1.2))
    F = _suma(a, X)
    dentro = np.linalg.norm(X[:, 1:], axis=1) < 1.2
    assert dentro.any() and not dentro.all()
    for i in range(12):
        assert F[i] == pytest.approx(_derivada(a, X, i), abs=1e-3)
        assert dentro[i] or not F[i].any()


def test_la_caja_da_su_distancia_y_su_normal():
    f = S.caja([0, 0, 0], [10, 5, 3], 1.0)
    d, n = f(np.array([[0, 0, 5.0], [0, 0, 2.0], [12, 0, 0], [0, -9, 0], [13, 8, 0.0]]))
    assert d == pytest.approx([2, -1, 2, 4, np.hypot(4, 4) - 1])
    assert n[0] == pytest.approx([0, 0, 1]) and n[1] == pytest.approx([0, 0, 1]) and n[3] == pytest.approx([0, -1, 0])


def test_una_tela_apoyada_se_queda_con_el_roce_y_sin_el_se_corre():
    """Empujada de lado a 20 d/s, el roce la para en menos de 1 d (v²/2μg); sin él, sigue."""
    corre = []
    assert 20.0 ** 2 / (2 * 0.6 * C.G) < 1.0
    for mu in (0.6, 0.0):
        lona = _lona(_pano())
        mesa = C.Apoyo(np.arange(lona.n), S.caja([10, 8, -5], [60, 60, 5], 1.0), mu=mu)
        c = C.Conjunto([(C.PiezaLona(lona), lona.X0)], apoyos=[mesa])
        c.v[:] = [20.0, 0.0, 0.0]
        for _ in range(60):
            c.paso(1 / 120)
        corre.append(float(c.x[:, 0].mean() - lona.X0[:, 0].mean()))
        assert c.x[:, 2].min() > -0.5 and c.x[:, 2].max() < 0.5
    assert corre[0] < 1.0 and corre[1] == pytest.approx(10.0, abs=0.5)


def test_dos_capas_no_se_cruzan():
    lona = _lona(_pano(z=0.0), _pano(z=1.0))
    n = lona.n // 2
    abajo, arriba = lona.donde
    X = lona.X0.copy()
    capas = C.Capas(arriba, abajo, np.full(n, 0.3), lambda X: np.tile(Z, (n, 1)), k=10.0, pega=0.05)
    capas.empezar(X, None)
    X[arriba, 2] = -0.5
    F = _suma(capas, X)
    assert np.all(F[arriba, 2] < 0) and np.all(F[abajo, 2] > 0)      # el gradiente: la fuerza va al revés
    assert F[arriba[7]] == pytest.approx(_derivada(capas, X, arriba[7]), abs=1e-3)


def test_dos_panos_cosidos_comparten_su_orilla():
    A = _pano()
    B = _pano()
    B[..., 0] = A[-1, 0, 0]
    B[..., 2] = -4.0 * np.arange(6)[:, None]           # cae desde la orilla de A
    lona = _lona(A, B)
    assert lona.n == 2 * 30 - 5
    assert np.array_equal(lona.donde[0].reshape(6, 5)[-1], lona.donde[1].reshape(6, 5)[0])
    assert lona.X0[lona.donde[1]].reshape(6, 5, 3) == pytest.approx(B)
    area = 2 * 20 * 16 * T.D_M ** 2
    assert lona.area_m2.sum() == pytest.approx(area)
    g = lona.evaluar(lona.X0, 1)[1].reshape(-1, 3) - lona.peso[:, None] * Z
    assert np.abs(g).max() < 1e-9                      # puesta, está en reposo: solo siente su peso


def test_una_casa_cerrada_en_el_viento():
    """El viento aprieta la pared que le da la cara y chupa las demás y el techo."""
    N = np.array([[-1.0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]])
    A, f, M = W.aire_en_cuerpo(N, np.ones(4), np.zeros((4, 3)), np.tile([10.0, 0, 0], (4, 1)))
    q = 0.5 * W.RHO * 100
    afuera = np.einsum("ni,ni->n", f, N) / q
    assert afuera == pytest.approx([-0.3 - 0.8, -0.3 + 0.45, -0.3 + 0.8, -0.3 + 0.8], abs=1e-6)


def test_los_cruces_de_una_tela():
    V = np.array([[0, 0, 0], [4, 0, 0], [0, 4, 0], [1, 1, -1], [1, 1, 2], [5, 5, 2.0]])
    c = S.Cruces([[0, 1, 2], [3, 4, 5]], 6)
    n, hondo = c.en(V)
    assert n >= 1 and hondo == pytest.approx(1.0)
    V[3:, 2] += 1.5
    assert c.en(V) == (0, 0.0)


def test_la_bandera_va_de_sus_ojales():
    d = L.lugar("asta").objeto("bandera").datos
    campo = S.ya_sopla(W.Campo(np.array([-1.0, 0, 0])))
    mueve = np.array([1.0, 0.5, 3.0])
    anclas = lambda t: [np.asarray(d[k], float) + mueve * t for k in ("arriba", "abajo")]
    t = S.bandera(d, campo, 0.3, previo=0.2, anclas=anclas, n=(17, 13), aviso=lambda *a, **k: None)
    m = L.malla_bandera(d, (17, 13))
    assert t.X.shape == (19, *m["V"].shape) and np.array_equal(t.caras, m["F"])
    G = t.X.reshape(19, 17, 13, 3)
    for f in (0, 9, 18):
        a, b = anclas(f / 60)
        assert np.linalg.norm(G[f, 1, 1] - a) < 0.3 and np.linalg.norm(G[f, 1, 11] - b) < 0.3
    assert t.medidas["sin_converger"] == 0


@pytest.mark.parametrize("cuando", ["asentando", -0.4, 0.8])
def test_una_corrida_que_se_para_sigue_donde_iba(tmp_path, cuando):
    """La misma tela, de una vez y parada (recién asentada o a la mitad): los mismos cuadros."""
    campo, calla = S.ya_sopla(W.Campo(np.array([1.0, 0, 0]))), (lambda *a, **k: None)

    def arma():
        lona = _lona(_pano(4, 4))
        return C.Conjunto([(C.PiezaLona(lona), lona.X0)], fijos=[0, 1])
    X, _ = S.mover(arma(), campo, 1.5, 0.5, None, calla, 0.3)
    ruta = tmp_path / "va.npz"

    def para(t):
        if t > cuando:
            raise KeyboardInterrupt
    c = arma()
    if cuando == "asentando":
        paso, van = c.paso, []

        def a_medias(dt):
            van.append(dt)
            if len(van) > 20:
                raise KeyboardInterrupt
            return paso(dt)
        c.paso = a_medias
    with pytest.raises(KeyboardInterrupt):
        S.mover(c, campo, 1.5, 0.5, para, calla, 0.3, guarda=ruta)
    Y, med = S.mover(arma(), campo, 1.5, 0.5, None, calla, 0.3, guarda=ruta)
    assert len(Y) == len(X) == 91 and med["cuadros"] == 91
    assert np.asarray(Y) == pytest.approx(np.asarray(X), abs=1e-4)


def test_la_tienda_del_motor_es_la_de_hoy():
    k = S._nudos_tienda()
    V = L.malla_tienda()["V"]
    for (que, P, _), (s, Bi, Bj) in zip(S.panos_tienda(k), S._a_la_malla(k)):
        R = np.einsum("ai,ijk,bj->abk", Bi, P, Bj).reshape(-1, 3)
        bajo = V[s][:, 2] < 160 if que == "frente" else slice(None)
        assert np.linalg.norm(R - V[s], axis=1)[bajo].max() < 0.4


def test_la_pared_no_asoma_por_el_techo():
    """La costura del alero, con una fila del techo justo en ella: la pared cuelga de ahí, quieta y movida."""
    k, panos, lona = S.lona_tienda()
    X = np.stack([lona.X0, lona.X0 + 3.0 * np.sin(lona.X0 / 40.0)])
    V, _ = S.tienda_en_su_malla(X, lona.X0, panos, lona.donde, k)
    techo, pared = V[:, :1170].reshape(2, 45, 26, 3), V[:, 1170:1485].reshape(2, 45, 7, 3)
    lejos = np.linalg.norm(techo - pared[:, :, :1], axis=3).min(2)
    assert lejos.max() < 1e-3


def test_la_espalda_de_la_camisa_sigue_al_frente():
    """Quieta, la camisa es la de hoy; corrida de lado, se corre entera, con la espalda detrás."""
    o = next(q for q in L.lugar("arboles").objetos if q.tipo == "ropa" and q.datos["prenda"] == "camisa")
    V = np.asarray(L.malla_ropa(o.datos)["V"], float)
    calla = lambda *a, **k: None
    guarda, S.mover = S.mover, lambda c, *a, **k: ([c.x, c.x + [3.0, 0, 0]], {})
    try:
        t = S.prenda(o.datos, S.campo_ropa(o.datos["w"]), 1.0, aviso=calla)
    finally:
        S.mover = guarda
    assert t.X[0] == pytest.approx(V, abs=1e-3) and t.X[1] == pytest.approx(V + [3.0, 0, 0], abs=1e-3)


def test_la_lona_de_la_lena_sale_de_la_aprobada_y_en_calma_se_queda():
    """El primer cuadro es la lona de hoy; sin viento no se mueve, y con él, sí."""
    o = L.lugar("lena").objeto("lona-pila").datos
    V = np.asarray(L.lona_sobre_la_pila(o["pila"], o["esquina"])["V"], float)
    calla = lambda *a, **k: None
    calma = S.lona_de_la_lena(o, W.Campo(np.array([1.0, 0, 0]), media=0.0), 0.1, aviso=calla)
    assert calma.X[0] == pytest.approx(V, abs=1e-4) and calma.X[-1] == pytest.approx(V, abs=2e-3)
    viento = S.lona_de_la_lena(o, S.ya_sopla(S.campo_lena()), 0.1, aviso=calla)
    assert viento.X[0] == pytest.approx(V, abs=1e-4) and np.abs(viento.X[-1] - V).max() > 0.02
    assert calma.medidas["sin_converger"] == viento.medidas["sin_converger"] == 0


def test_una_tela_choca_consigo_misma():
    """Dos hojas de una misma malla: la de arriba cae sobre la de abajo y se para antes de cruzarla; sin el choque, la pasa."""
    alto = {}
    for choca in (True, False):
        lona = _lona(_pano(z=0.0), _pano(z=1.5) + [1.0, 1.0, 0.0])
        n = lona.n // 2
        abajo = np.sort(lona.donde[0])
        idx = lona.idx if lona.idx.shape[1] == 3 else S.triangulos(lona.idx)
        malla = S.MallaPropia(lona.X0, idx, dmin=0.3, dhat=0.3, mu=0.4)
        c = C.Conjunto([(C.PiezaLona(lona), lona.X0)], fijos=abajo, contactos=[C.Contacto(malla, np.arange(2 * n), kappa=0.2)] * choca)
        for _ in range(30):
            c.paso(1 / 120)
        alto[choca] = float(c.x[lona.donde[1]].reshape(6, 5, 3)[:5, :4, 2].min())
        assert c.sin_converger == 0
    assert alto[True] > 0.28 and alto[False] < -1.0
