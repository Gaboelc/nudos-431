"""La escena de la mariposa alpina en el tendedero de argollas (`nudos/escenas33/argollas.py`), sin el motor del nudo."""
import numpy as np
import pytest

from nudos.escenas33 import argollas as G, puesto as P

H = 0.2
N = 833


def _mide(C):
    return float(np.linalg.norm(np.diff(C, axis=0), axis=1).sum())


def forma(ancho: float, n: int = 460) -> np.ndarray:
    """Un nudo de mentira colgado: un firme que dobla (radio 2) hacia abajo, la gaza y el otro firme, en n nodos parejos."""
    q = np.linspace(0.0, np.pi, 60)
    baja = ((n - 1) * H - (ancho - 8.0) - 4 * np.pi) / 2
    dobla = np.column_stack([4.0 - 2.0 * np.sin(q / 2), 0 * q, -2.0 + 2.0 * np.cos(q / 2)])
    gaza = np.column_stack([2.0 * np.cos(q), 0 * q, -2.0 - baja - 2.0 * np.sin(q)])
    C = np.vstack([[ancho / 2, 0, 0], dobla, gaza, (dobla * [-1, 1, 1])[::-1], [-ancho / 2, 0, 0]])
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    t = np.linspace(0.0, s[-1], n)
    return np.column_stack([np.interp(t, s, C[:, j]) for j in range(3)])


def test_la_cara_mira_a_quien_mira_y_la_gaza_queda_abajo():
    c = np.array([1.0, 2.0, 0.5])
    X = c + np.array([[10.0, 0, 0], [0, 10.0, 0], [0, 0, 1.0]])
    for lado in (1, -1):
        Y = G.al_tendedero(X, c, lado)
        assert Y[1] == pytest.approx([0, 0, -10])                     # la y de la ficha (la gaza), hacia abajo
        assert Y[2] == pytest.approx([0, lado, 0])                    # su cara, hacia +y
        assert np.linalg.det(Y) == pytest.approx(100.0)               # sin espejo: el nudo es el mismo


def test_cada_parte_de_la_cuerda_a_su_largo():
    a, b = np.array([[0, 0, 0], [10.4, 0, 0.0]]), np.array([[10.4, 0, 0], [10.4, 5.0, 0]])
    C = G.Largos([a, b], [10.0, None])
    assert G.en_largo(C, [10.0, 12.0]) == pytest.approx(np.array([[10.4, 0, 0], [10.4, 2.0, 0]]))


def test_la_cuerda_floja_mide_lo_que_se_le_pide():
    p, q = np.array([0, 0, 200.0]), np.array([40.0, 0, 205.0])
    C = G.floja(p, np.array([0.8, 0, 0.6]), q, np.array([0.9, 0, -0.4]), 48.0)
    assert _mide(C) == pytest.approx(48.0, abs=0.3)
    assert C[0] == pytest.approx(p) and C[-1] == pytest.approx(q)
    with pytest.raises(ValueError, match="no caben"):
        G.floja(p, np.array([0.8, 0, 0.6]), q, np.array([0.9, 0, -0.4]), 200.0)


@pytest.mark.parametrize("d", [(0.8, 0, 0.6), (-0.8, 0, 0.6), (-0.8, 0, -0.6), (0.98, 0, -0.2)])
def test_la_cuerda_libre_cuelga_por_delante_sin_esquinas(d):
    p, en = np.array([-240.0, 1.0, 200.0]), np.array([-470.0, 5.0, 212.0])
    for frente in (7.0, -7.0):
        C = P.remuestrear(G.colgada(p, d, en, 130.0, frente), 0.5)
        assert P.quiebre(C)[0] < 10.0
        baja = C[(C[:, 2] < 195.0) & (np.abs(C[:, 0] - p[0]) < 40)]
        assert np.all((baja[:, 1] - p[1]) * np.sign(frente) > 0)
        assert C[:, 2].min() > 60.0


def test_el_nudo_queda_con_sus_puntas_en_la_linea_y_la_gaza_hacia_donde_cuelga():
    S = forma(30.0)
    x = np.column_stack([np.linspace(15.0, -15.0, 9), np.zeros(9), np.full(9, 200.0)])
    for lado in (1, -1):
        for baja in (-G.Z, G._u([0.2, 0.3, -1.0])):
            Y, _ = G.poner(S, {"X": x, "baja": [baja]}, 0, [(0, 4, 8)], lado)
            puntas = Y[[0, -1]] if lado > 0 else Y[[-1, 0]]
            assert puntas == pytest.approx(x[[0, -1]], abs=1e-6)
            assert _mide(Y) == pytest.approx(_mide(S), rel=0.05)
            hacia = G._u(Y[np.argmin(Y[:, 2])] - x[4])
            assert float(hacia @ baja) > 0.97


def test_la_cuerda_se_va_del_nudo_de_a_poco():
    """Cuando la mano saca la punta, el nodo por donde la cuerda deja el nudo salta: con 25 por cuadro se veía un latigazo (25 dic)."""
    n = 200
    dentro, fuera_ = np.zeros((n, 3)), np.column_stack([np.zeros(n), np.zeros(n), np.where(np.arange(n) < 60, 0.0, 99.0)])
    e = G.hasta_donde([fuera_] * 20 + [dentro] * 5 + [fuera_] * 20, np.zeros(3), n - 1)
    assert set(e[20:25]) == {n - 1} and e[0] == e[-1] == 59          # nunca le falta cuerda al nudo
    assert np.abs(np.diff(e)).max() == G.CORRE == 12


@pytest.fixture(scope="module")
def hecha():
    """La escena entera con un nudo de mentira y poco viento."""
    antes = {k: getattr(G, k) for k in ("VIENTO_S", "RAPIDO")}
    G.VIENTO_S, G.RAPIDO = 1.0, 3
    try:
        i0, n = 370, 460
        S = [forma(a, n) for a in np.r_[np.linspace(19.0, 30.0, 133), 30.0, 30.0]]   # en 2,2 s, como el de verdad
        # El atado de mentira: la cuerda de la ficha, con el nudo ya hecho, que se acomoda un poco.
        cola = N - i0 - n
        firme = S[0][0] + np.arange(i0, 0, -1)[:, None] * H * G._u([1.0, 0, 0.4])
        fin = S[0][-1] + np.arange(1, cola + 1)[:, None] * H * G._u([-1.0, 0, 0.4])
        W = np.vstack([firme, S[0], fin])
        X = np.column_stack([W[:, 0], -W[:, 2], W[:, 1] + 0.5])       # de vuelta a la ficha
        Xs = [X.copy() for _ in range(60)]
        fases = {"paso 1": (0, 10), "paso 4": (10, 30), "paso 7": (30, 40), "apretar": (40, 59)}
        B1, A1 = np.array([-22.0, -19.0, 212.5]), np.array([-478.0, 19.0, 212.5])
        va, vb = (np.linspace(p + 20.0 * G._u((p - q) * [1, 1, 0]), p, 60) for p, q in ((A1, B1), (B1, A1)))
        frente = np.array([0.0, 1.0, 0.0])
        cosas = {q: {"nudo": 3 - k, "gaza": [-500 + 125.0 * k, 0, 187.0], "frente": frente, "objetos": [f"gancho-{k}", q]}
                 for k, q in enumerate(("bolsa", "taza", "farol"), 1)}
        nudo = {"X": S, "tensa": 132, "i0": i0, "gaza": int(np.argmin(S[132][:, 2])), "fallas": []}
        yield G.armar(Xs, fases, [], nudo, np.array([0.0, 0.0, 0.5]), B1, A1, vb, va, cosas, aviso=lambda *_: None)
    finally:
        for k, v in antes.items():
            setattr(G, k, v)


def test_las_fases_van_una_detras_de_otra(hecha):
    f = hecha.fases
    assert f["las otras argollas"][0] == f["apretar"][1] + 1          # cambia la toma
    assert f["las otras argollas"][1] == f["tensar el tendedero"][0]
    assert f["tensar el tendedero"][1] < f["colgar"][0] and f["colgar"][1] == f["viento"][0]
    assert f["viento"][1] == len(hecha.X) - 1
    assert all(len(x) == N for x in hecha.X)


def test_la_cuerda_es_una_sola_y_cada_nudo_tiene_siempre_el_mismo_pedazo(hecha):
    c = hecha.cuerdas
    for k in range(0, len(hecha.X), 25):
        assert c["argolla-3"]["pos"][k][0] == pytest.approx(hecha.X[k][0], abs=0.05)
        assert c["argolla-1"]["pos"][k][0] == pytest.approx(hecha.X[k][-1], abs=0.05)
        assert c["hacia-a"]["pos"][k][0] == pytest.approx(c["argolla-1"]["pos"][k][-1], abs=0.05)
    for k in range(hecha.fases["tensar el tendedero"][0], len(hecha.X), 25):
        for X in (hecha.X[k], c["argolla-1"]["pos"][k], c["argolla-3"]["pos"][k]):
            assert np.linalg.norm(np.diff(X, axis=0), axis=1).max() < 1.25 * H


def test_esta_atada_en_b_y_se_ata_en_a_cuando_ya_esta_tensa(hecha):
    assert hecha.cuerdas["nudo-b"]["desde"] == 0
    assert hecha.cuerdas["nudo-a"]["desde"] == hecha.fases["tensar el tendedero"][1]
    assert not [f for f in hecha.fallas if "tensa" in f]


def test_la_cuerda_baja_con_el_peso_y_las_cosas_van_en_su_gaza(hecha):
    a, b = hecha.fases["colgar"]
    alto = lambda k: hecha.X[k][:, 2].max()
    assert alto(a) - alto(b) > 4.0
    M = hecha.movimientos["taza"]
    assert M[a, 2, 3] == G.LEJOS                                       # todavía no llega
    G2 = np.array([-250.0, 0, 187.0, 1.0])
    en = (M[b] @ G2)[:3]
    assert np.linalg.norm(hecha.X[b] - en, axis=1).min() < 0.3         # el gancho, en lo más bajo de la gaza
    assert hecha.movimientos["gancho-2"] is M


def test_cada_cosa_nace_fuera_del_cuadro_en_los_dos_formatos(hecha):
    """En los reels, la toma aprobada de «carga» ve más abajo, y la taza y el farol aparecían de la nada."""
    from nudos import lugares as L, montaje as MO, planos as PL
    l = L.lugar("arboles")
    for asp, area, W, H in ((16 / 9, None, 1920, 1080), (9 / 16, (0.05, 0.22, 0.95, 0.62), 1080, 1920)):
        toma = PL.tomas(l, None, asp, area)["carga"]
        for que, alto in (("taza", 12.0), ("farol", 38.0), ("bolsa", 40.0)):
            M = hecha.movimientos[que]
            nace = int(np.argmax(M[:, 2, 3] > G.LEJOS + 1.0))
            gaza = np.array([{"bolsa": -375.0, "taza": -250.0, "farol": -125.0}[que], 0.0, 187.0])
            # El gancho y lo que cuelga de él: unos 6 d a cada lado, y del gancho al pie.
            for dx in (-6.0, 6.0):
                for z in (0.0, -9.0 - alto):
                    x, y = MO._proyectar(toma, (M[nace] @ np.array([*(gaza + [dx, 0.0, z]), 1.0]))[:3], (W, H))
                    assert not (0 < x < W and 0 < y < H), (que, asp, x / W, y / H)
            # Y llega a su gaza sin saltos: ningún cuadro mueve la mano más de 7 d (4 m/s).
            llega = nace + G._q(G.TRAE)
            assert np.linalg.norm(np.diff(M[nace:llega, :3, 3], axis=0), axis=1).max() < 7.0
