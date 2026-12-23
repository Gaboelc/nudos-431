"""La guía de los pasos 2 a 4 del prusik en el video (nudos/guia_tramos.py, tasks/t/dos-cuerdas.md): la mano lleva los dos
tramos del anillo con el pescador doble (Gabriel, 22 dic: «Apruebo»). Sin el motor ni Blender: donde hace falta un paso
atado, un motor de mentira sigue la guía."""
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import guia_tramos as gt
from nudos.construir import construir
from nudos.dos_cuerdas import _cruces_de_hebra, animar_cuerdas, poses_cuerdas
from nudos.fisica.atar import FPS, SALTO
from nudos.spec import cargar

PASOS = (2, 3, 4)


@pytest.fixture(scope="module")
def modelo():
    return construir(cargar("prusik"))


@pytest.fixture(scope="module")
def poses(modelo):
    return {p.n: p for p in poses_cuerdas(modelo)}


@pytest.fixture(scope="module")
def guias(poses):
    return {n: gt.guia_tramos(poses[n - 1], poses[n], poses[n].mueve) for n in PASOS}


def _visible(G, B, f):
    """Hasta dónde se ve el anillo en el cuadro f de la guía."""
    return gt.visible_de(G.ve[f] / B.h, B.cortes[B.mueve], B.cortes[B.mueve + 1])


def _visto(G, B, f):
    """En el cuadro f: la gruesa y lo que se ve del cordino."""
    c, m = B.cortes, B.mueve
    return np.asarray(G.X[f], float)[c[1 - m]:c[2 - m]], gt.se_ve(G.X[f], _visible(G, B, f))


# --------------------------------------------------------------------------
# Las poses: los tramos se abren donde entran en el pescador doble
# --------------------------------------------------------------------------
def test_los_tramos_se_abren_al_entrar_en_el_pescador_doble(poses):
    """En las pausas, los dos tramos entran en el pescador doble a JUNTO d de la gruesa, a LADO de su eje y a su altura, y
    parejos. Antes de ABRE d van juntos, como en la ficha."""
    for p in poses.values():
        C = p.cuerdas[1].X
        k = gt.hasta_el_pescador(C)
        lado = 1 if p.n == 1 else -1
        for idx in gt.nodos_del_medio(len(C)):
            entra = C[idx[k - 1]]
            assert entra[0] == pytest.approx(lado * gt.JUNTO[lado], abs=0.3)
            assert entra[1] == pytest.approx(np.sign(C[idx[-1], 1]) * gt.LADO, abs=1e-3)
            assert entra[2] == pytest.approx(gt.EJE - gt.CAE, abs=1e-3)
            antes = C[idx[k - 1 - int(round((gt.ABRE + 0.5) / p.h))]]
            assert abs(antes[1]) < 0.75 and antes[2] < 0.6


def test_el_anillo_abierto_mide_lo_mismo_y_en_el_apretado_el_pescador_sigue_en_su_cuerda(modelo):
    """`junto_al_pescador` no estira ningún pedazo ni toca el nudo; con `k`, se abre en ese pedazo del anillo aunque el nudo,
    al apretarse, haya soltado cuerda y el pescador doble esté más lejos."""
    from nudos.dos_cuerdas import tramos_derechos
    final = modelo.pasos[-1]
    a, b = final.reparto.tramos[1]
    C = tramos_derechos(np.asarray(final.puntos, float)[a:b + 1])
    k = gt.hasta_el_pescador(C)
    pedazos = lambda q: np.linalg.norm(np.diff(q, axis=0), axis=1)
    abiertos = gt.junto_al_pescador(C)
    assert np.allclose(pedazos(abiertos), pedazos(C), atol=1e-9)
    nudo = np.abs(C[:, 0]) < gt.JUNTO[-1] - gt.ABRE - 0.5
    assert np.array_equal(abiertos[nudo], C[nudo])
    # Con 3 d menos dentro del nudo: el mismo nodo entra en él, 3 d más lejos.
    suelta = C.copy()
    fuera = C[:, 0] < -9.0
    suelta[fuera, 0] -= 3.0
    arriba, _ = gt.nodos_del_medio(len(C))
    antes, despues = abiertos[arriba[k - 1]], gt.junto_al_pescador(suelta, k)[arriba[k - 1]]
    assert despues[0] == pytest.approx(antes[0] - 3.0, abs=0.05) and despues[1] == pytest.approx(antes[1], abs=1e-6)


# --------------------------------------------------------------------------
# La guía
# --------------------------------------------------------------------------
@pytest.mark.parametrize("n", PASOS)
def test_la_guia_va_de_a_a_b_sin_saltos(poses, guias, n):
    """Parte de la pose A y llega a la B, el motor sigue donde termina de voltear, y nada de lo que se ve se mueve más de SALTO
    entre dos cuadros."""
    A, B, G = poses[n - 1], poses[n], guias[n]
    assert np.allclose(G.X[0], A.X, atol=1e-6) and np.allclose(G.X[-1], B.X, atol=1e-6)
    assert np.allclose(G.cuadros[0].G, G.voltear[-1][G.activos], atol=1e-9)
    assert len(G.X) == len(G.ve) == len(G.giro) == len(G.voltear) + len(G.cuadros) - 1
    assert all(len(x) == len(B.X) for x in G.X)
    orden = ["voltear", "debajo", "dentro", "tirar", "asentar"] if n > 2 else ["voltear", "dentro", "tirar", "asentar"]
    assert list(G.fases) == orden and [G.fases[k][0] for k in orden[1:]] == [G.fases[k][1] + 1 for k in orden[:-1]]
    assert G.fases["voltear"][0] == 0 and G.fases["asentar"][1] == len(G.X) - 1
    m, c = B.mueve, B.cortes
    for f in range(1, len(G.X)):
        visto = lambda X: np.vstack([X[c[1 - m]:c[2 - m]], gt.se_ve(X, _visible(G, B, f - 1))])
        assert np.linalg.norm(visto(G.X[f]) - visto(G.X[f - 1]), axis=1).max() < SALTO, f
    # El pescador doble tampoco: ni su centro ni la punta del anillo.
    ce, d = np.array(G.centro), np.array([gt.rumbo(g) for g in G.giro])
    for q in (ce, ce + gt.ADELANTE * d):
        assert np.linalg.norm(np.diff(q, axis=0), axis=1).max() < SALTO


@pytest.mark.parametrize("n", PASOS)
def test_la_cuerda_sale_del_pescador_doble_solo_al_voltear(poses, guias, n):
    """El anillo de un paso no alcanza para el siguiente: lo que falta (unos 21 d por vuelta y por tramo) sale del pescador doble
    mientras la mano lo voltea. Después, lo que se ve mide siempre lo mismo, sin estirarse: es lo que ata el motor."""
    B, G = poses[n], guias[n]
    fin = G.fases["voltear"][1]
    ve = np.array(G.ve)
    k = gt.hasta_el_pescador(B.cuerdas[B.mueve].X)
    assert np.allclose(ve[fin:], (k - 0.5) * B.h, atol=0.01)
    assert np.diff(ve[:fin + 1]).min() > -0.03 and ve[fin] - ve[0] == pytest.approx(21.0 if n > 2 else 9.3, abs=0.3)
    assert (G.activos >= B.cortes[B.mueve]).sum() == 2 * k
    for g in G.cuadros:
        for a, b in zip(G.cortes[:-1], G.cortes[1:]):
            L = np.linalg.norm(np.diff(g.G[a:b], axis=0), axis=1) / B.h
            assert L.max() < 1.02 and L.sum() / (b - a - 1) == pytest.approx(1.0, abs=0.005)


@pytest.mark.parametrize("n", PASOS)
def test_el_movimiento_es_el_que_aprobo_gabriel(poses, guias, n):
    """Paso 2: por encima de la gruesa y, de arriba hacia abajo, por dentro de la gaza. Pasos 3 y 4: antes, por debajo de la gaza
    y de la gruesa. La mano voltea el pescador doble por el aire, y termina con la punta hacia quien ata."""
    B, G = poses[n], guias[n]
    centro, pasa = G.centro, []
    for f, ce in enumerate(centro):
        g, C = _visto(G, B, f)
        eje = g[int(np.argmin(np.abs(g[:, 1])))]
        gaza = C[len(C) // 2]                                                     # el medio de la gaza
        if f:
            for nombre, q, q0 in (("gruesa", eje, antes[0]), ("gaza", gaza, antes[1])):
                x, x0 = ce[0] - q[0], centro[f - 1][0] - q0[0]
                if x * x0 < 0:
                    pasa.append((nombre, "por encima" if ce[2] > q[2] else "por debajo"))
        antes = (eje, gaza)
    # El centro del pescador doble cruza cada una, en este orden.
    ida = [("gaza", "por debajo"), ("gruesa", "por debajo")] if n > 2 else []
    assert pasa == ida + [("gruesa", "por encima"), ("gaza", "por debajo")]
    a, b = G.fases["voltear"]
    assert max(c[2] for c in centro[a:b + 1]) > 7.0                                # por el aire
    vueltas = abs(G.giro[-1] - G.giro[0]) / np.pi
    assert vueltas == pytest.approx(1.0 if n == 2 else 0.0, abs=0.02)
    assert gt.rumbo(G.giro[-1])[0] == pytest.approx(-1.0, abs=1e-6)
    if n > 2:                                                                       # voltea para allá y para acá
        assert gt.rumbo(G.giro[G.fases["debajo"][0]])[0] > 0.99


@pytest.mark.parametrize("n", PASOS)
def test_nada_se_atraviesa_ni_el_pescador_doble_toca_nada(poses, guias, n):
    """Entre dos cuadros seguidos, ningún tramo de lo que se ve pasa a través de otro (`atraviesa.en_la_guia`), y el pescador
    doble no se mete en ninguna de las dos cuerdas. Tampoco hay quiebres: ninguna curva más cerrada que medio diámetro."""
    from nudos.atraviesa import en_la_guia
    B, G = poses[n], guias[n]
    assert en_la_guia(G.cuadros, G.cortes) == []
    m, c = B.mueve, B.cortes
    al_voltear = [np.vstack([x[c[1 - m]:c[2 - m]], gt.se_ve(x, _visible(G, B, 0))]) for x in G.voltear]
    assert en_la_guia(al_voltear, [0, int(c[2 - m] - c[1 - m]), len(al_voltear[0])]) == []
    for f, X in enumerate(G.X):
        cuerdas, mesa = gt.holgura_del_pescador(X, _visible(G, B, f), B.h)
        assert cuerdas > 0.0 and mesa > -gt.HUNDE, f
        _, C = _visto(G, B, f)
        dobla = np.linalg.norm(np.cross(C[1:-1] - C[:-2], C[2:] - C[1:-1]), axis=1).max() / B.h ** 3
        assert 1.0 / dobla > 0.5, f


@pytest.mark.parametrize("n", (3, 4))
def test_la_vuelta_nueva_queda_junto_a_los_tramos_y_las_viejas_salen(poses, guias, n):
    """Cada vuelta nueva queda junto a los tramos y empuja las viejas hacia afuera (Gabriel, 21 dic: «Junto a los tramos»):
    las viejas pasan de su lugar en A a su lugar en B, unos 9 d más afuera, sin cambiar de encima ni de debajo."""
    B, G = poses[n], guias[n]
    m, N = B.mueve, len(B.cuerdas[B.mueve].X)
    a = int(B.cortes[m])
    medio = N // 2 - 1

    def donde(X, k):
        p = SimpleNamespace(X=X, h=B.h, cortes=B.cortes)
        return [(abs(float(X[a + medio - int(round(u / B.h)), 1])), e) for u, e in _cruces_de_hebra(p, m, medio, True)[:k]]
    viejas = 2 * (n - 2)
    antes, medio_camino, al_final = (donde(G.X[f], viejas) for f in (0, G.fases["dentro"][1], -1))
    for q in (antes, medio_camino, al_final):
        assert [e for _, e in q] == [False, True] * (n - 2)
    assert all(y0 < y1 < y2 for (y0, _), (y1, _), (y2, _) in zip(antes, medio_camino, al_final))
    assert np.allclose([y2 - y0 for (y0, _), (y2, _) in zip(antes, al_final)], 9.1, atol=0.6)
    nueva = donde(G.X[-1], viejas + 2)[viejas:]
    assert [e for _, e in nueva] == [False, True] and max(y for y, _ in nueva) < min(y for y, _ in al_final)


# --------------------------------------------------------------------------
# El paso atado, con un motor de mentira
# --------------------------------------------------------------------------
def _motor(monkeypatch, G, cambia=lambda X: None):
    """El motor que sigue la guía exacta, con lo que le haga `cambia` a sus cuadros."""
    import nudos.fisica.atar as fa

    def seguir(x0, guia, solido=None, **kw):
        X = [np.array(x0, float)] + [np.array(g.G, float) for g in guia[1:]]
        cambia(X)
        return SimpleNamespace(X=X, medio={}, esperas=0, newton=0)
    monkeypatch.setattr(fa, "seguir", seguir)
    monkeypatch.setattr(gt, "guia_tramos", lambda A, B, m: G)


@pytest.mark.parametrize("n", PASOS)
def test_el_paso_atado_lleva_todos_los_cuadros_y_sus_medidas(poses, guias, monkeypatch, n):
    A, B, G = poses[n - 1], poses[n], guias[n]
    _motor(monkeypatch, G)
    r = animar_cuerdas(A, B)
    assert r.modo == "anillo" and r.n == n and list(r.fases)[-1] == "acercar"
    assert np.array_equal(r.X[0], G.X[0]) and np.allclose(r.X[-1], B.X, atol=1e-9)
    assert len(r.X) == len(r.visible) == r.fases["acercar"][1] + 1
    assert all(np.allclose(x, y, atol=1e-6) for x, y in zip(r.X, G.X))
    assert r.medidas["se_aparta"][0] == 0.0 and r.medidas["holgura_pescador"][0] > 0
    assert r.medidas["pescador_en_la_mesa"][0] == pytest.approx(0.0, abs=gt.HUNDE)
    # El pescador doble, donde lo pone la guía, sale del cuadro y de hasta dónde se ve.
    for f in range(0, len(G.X), 5):
        *_, centro, u = gt.lugar_del_pescador(r.X[f], r.visible[f])
        assert np.allclose(centro, G.centro[f], atol=0.3) and np.allclose(u, gt.rumbo(G.giro[f]), atol=1e-3), f
    # Y en las pausas de antes y de después, donde lo ponen las poses.
    assert np.allclose(r.visible[0], A.visible) and np.allclose(r.visible[-1], B.visible)
    # La guía roza hasta 0,01 d más que dmin al cerrar la vuelta: eso lo separa el motor. Nada más, y nada al voltear, que
    # va sin motor.
    for q in r.fallas:
        assert "más cerca que dmin" in q and float(q.split("queda ")[1].split(" d")[0]) < 0.02, q
        assert int(q.split("cuadro ")[1].split(":")[0]) >= G.fases["tirar"][0], q


def test_el_paso_atado_dice_si_no_llega_o_si_el_pescador_doble_se_mete(poses, guias, monkeypatch):
    A, B, G = poses[1], poses[2], guias[2]
    a = int(G.cortes[B.mueve])
    nv = G.fases["voltear"][1]
    # Al final, el cordino queda 2 d más lejos.
    def lejos(X):
        X[-1][a:, 0] -= 2.0
    _motor(monkeypatch, G, lejos)
    r = animar_cuerdas(A, B)
    assert any("quedan a 2.00 d de la pose" in f for f in r.fallas)
    # A mitad de camino, la gruesa sube al pescador doble.
    f = G.fases["dentro"][0] + int(0.6 * FPS)

    def sube(X):
        X[f - nv][:a, 2] += 2.5
    _motor(monkeypatch, G, sube)
    r = animar_cuerdas(A, B)
    assert any("el pescador doble se mete" in q and f"cuadro {f}" in q for q in r.fallas), r.medidas["holgura_pescador"]
    assert r.medidas["se_aparta"] == (2.5, f)


# --------------------------------------------------------------------------
# El dibujo: el anillo va hasta su pescador doble (nudos/dos_cuerdas_dibujo.py)
# --------------------------------------------------------------------------
@pytest.fixture(scope="module")
def reparto(modelo):
    from nudos.dos_cuerdas_dibujo import reparto_video
    return reparto_video(modelo)


def _fino(P):
    P = np.asarray(P, float)
    return np.vstack([P[:-1] + t * np.diff(P, axis=0) for t in (0.0, 1 / 3, 2 / 3)] + [P[-1:]])


def test_el_anillo_se_dibuja_entero_con_su_pescador_doble(poses, reparto):
    """Cada cuadro lleva la gruesa, el anillo y los dos barriles. El anillo es una sola cuerda seguida, que empieza y
    termina en el centro del pescador doble, y la vuelta nueva se resalta en los dos tramos, pero no en el pescador doble."""
    from nudos import dos_cuerdas_dibujo as dd
    assert len(dd.lote(reparto, "real-ambar")) == 2 + dd.BARRILES == 4
    assert dd.de_cada_malla(reparto, "colores")[1:] == [reparto["colores"][1]] * 3
    for p in poses.values():
        gruesa, anillo, *barriles = dd.piezas(p.X, p.h, p.resaltado, False, reparto, visible=p.visible)
        assert np.array_equal(gruesa["X"], p.X[:p.cortes[1]])
        X = anillo["X"]
        *_, centro, u = gt.lugar_del_pescador(p.X, p.visible)
        assert np.linalg.norm(X[0] - X[-1]) < 0.05 and np.linalg.norm(X[0] - centro) < gt.LADO + 0.01
        pedazos = np.linalg.norm(np.diff(X, axis=0), axis=1)
        assert 0.2 * p.h < pedazos.min() and pedazos.max() < 1.6 * p.h, p.n
        assert len(anillo["s"]) == len(X) and np.all(np.diff(anillo["s"]) > 0)
        # El resaltado: un pedazo en cada tramo, en espejo (en el paso 1, uno solo, la gaza), y ninguno en el pescador doble.
        ambar = [(i, j) for i, j, m in anillo["tramos"] if m]
        assert [i for i, *_ in anillo["tramos"]] + [len(X) - 1] == [0] + [j for _, j, _ in anillo["tramos"]]
        assert len(ambar) == {1: 1}.get(p.n, 2) and p.resaltado, p.n
        forma = reparto["pescador"]
        for i, j in ambar:
            assert i >= len(forma["llega"]) - 1 and j <= len(X) - len(forma["vuelve"]), p.n
        if len(ambar) == 2:
            (a0, a1), (b0, b1) = ambar
            assert abs((a1 - a0) - (b1 - b0)) <= 1 and abs(X[a0:a1, 0].mean() - X[b0:b1, 0].mean()) < 0.5
        for b in barriles:
            assert b["radio"] == anillo["radio"] and b["otras"] == [] and len(b["s"]) == len(b["X"])
            assert np.abs((b["X"] - centro) @ u).max() < gt.ATRAS + 0.5


@pytest.mark.parametrize("n", PASOS)
def test_lo_que_se_dibuja_del_pescador_doble_no_toca_nada(poses, guias, reparto, n):
    """En todo el movimiento, el pescador doble dibujado no se mete en la mesa, ni en la gruesa, ni en el resto del
    anillo. Con la punta más inclinada se hundía medio diámetro en la mesa, y una punta del barril rozaba la gaza."""
    from scipy.spatial import cKDTree
    from nudos.dos_cuerdas_dibujo import pescador_en
    B, G = poses[n], guias[n]
    a, medio = int(B.cortes[1]), int(B.cortes[1] + B.cortes[2]) // 2
    antes = None
    for f in range(0, len(G.X), 4):
        X, visible = np.asarray(G.X[f], float), _visible(G, B, f)
        partes = pescador_en(X, visible, reparto["pescador"])
        k = int(visible[0]) - int(round(gt.JUNTO_A_EL / B.h))              # sin los tramos que le entran
        for q, P in enumerate(partes):
            P = _fino(P)
            assert P[:, 2].min() - 0.5 > -gt.HUNDE, (f, q)
            assert cKDTree(_fino(X[:a])).query(P)[0].min() > 1.25 + 0.05, (f, q)
            assert cKDTree(_fino(X[medio - k:medio + k])).query(P)[0].min() > 1.0 + 0.05, (f, q)
        # De un cuadro al siguiente no salta.
        if antes is not None:
            assert max(np.linalg.norm(P - Q, axis=1).max() for P, Q in zip(partes, antes)) < 4 * 0.5, f
        antes = partes


@pytest.mark.parametrize("formato", ("horizontal", "vertical"))
def test_el_pescador_doble_sale_siempre_en_el_cuadro(modelo, poses, guias, reparto, formato):
    """Gabriel, 22 dic: «Apruebo» el movimiento, con el pescador doble siempre a la vista. Está entero en el cuadro de
    principio a fin de cada paso, y las puntas de la gruesa, nunca. El foco y la mano van con él."""
    from nudos import prueba_atar
    from nudos.dos_cuerdas_dibujo import pescador_en
    from nudos.video import Cuadro, mano, tomas
    sim = [Cuadro(G.X[f], n, "aire", None, visible=_visible(G, poses[n], f))
           for n, G in guias.items() for f in range(0, len(G.X), 6)]
    ts, _ = tomas(modelo, sim, formato)
    por = {n: [c for c in sim if c.paso == n] for n in PASOS}
    for n, cs in por.items():
        for i, c in enumerate(cs):
            cam = prueba_atar._mezclar(*ts[n], i / (len(cs) - 1))
            M, th = prueba_atar._mirar(np.asarray(cam["pos"]), np.asarray(cam["target"])), np.tan(np.radians(cam["fov"]) / 2)

            def borde(P, cam=cam, M=M, th=th):
                v = (P - M[:3, 3]) @ M[:3, :3]
                return np.maximum(np.abs(v[:, 0]) / cam["aspecto"], np.abs(v[:, 1])) / (-v[:, 2] * th)
            partes = pescador_en(c.X, c.visible, reparto["pescador"])
            assert borde(np.vstack(partes)).max() < 0.95, (n, i)
            assert borde(c.X[[0, int(c.visible[1]) - 1]]).min() > 1.0, (n, i)
            # Los barriles van en uno de los dos tramos, a LADO del eje.
            assert np.linalg.norm(mano(c.X, poses[n].h, c.visible) - np.vstack(partes[2:]).mean(axis=0)) < gt.LADO + 0.3


def test_lo_que_no_se_ve_del_anillo_va_recogido_en_el_pescador_doble(poses, guias):
    """Un cuadro del video no lleva cuerda que no se dibuja: ni la toma, ni la mesa, ni el sonido ven los tramos que
    siguen después del pescador doble. Lo que se ve no se mueve."""
    from nudos.video import Cuadro
    B, G = poses[3], guias[3]
    for f in range(0, len(G.X), 40):
        X, visible = np.asarray(G.X[f], float), _visible(G, B, f)
        c = Cuadro(X.copy(), 3, "aire", None, visible=visible)
        a, b = int(visible[1]), int(visible[2])
        medio, k = (a + b) // 2, int(visible[0]) - 1
        assert np.array_equal(c.X[:a], X[:a]) and np.array_equal(c.X[medio - k:medio + k], X[medio - k:medio + k])
        *_, centro, u = gt.lugar_del_pescador(X, visible)
        fuera = np.r_[a:medio - k - 2, medio + k + 2:b]
        assert np.linalg.norm(c.X[fuera] - centro, axis=1).max() < gt.ADELANTE + 0.5, f


def test_los_nudos_sin_anillo_se_dibujan_como_antes():
    """El reparto va en la huella de los cuadros: el de los demás nudos de dos cuerdas no lleva nada nuevo."""
    from nudos.dos_cuerdas_dibujo import BARRILES, lote, reparto_video
    for slug in ("vuelta-de-escota", "pescador", "pescador-doble", "rizo"):
        m = construir(cargar(slug))
        r = reparto_video(m)
        assert set(r) == {"cortes", "grosores", "colores", "estilos"} and len(lote(r, "real-ambar")) == 2 < 2 + BARRILES
        assert all(p.visible is None for p in poses_cuerdas(m)), slug


def test_lo_atado_se_guarda_se_lee_y_da_las_mallas_del_cuadro(modelo, poses, guias, reparto, monkeypatch, tmp_path):
    """Lo que guarda `video.atar` de un anillo vuelve igual, sin atar otra vez, con hasta dónde se ve en cada cuadro. De un
    cuadro salen sus cuatro mallas, con la velocidad del pescador doble."""
    import nudos.animar as animar
    from nudos import video as V
    from nudos.dos_cuerdas_dibujo import piezas, preparar_mallas, vecinos
    _motor(monkeypatch, guias[2])
    r = animar_cuerdas(poses[1], poses[2])
    monkeypatch.setattr(V, "carpeta_cuadros", lambda slug: tmp_path)
    monkeypatch.setattr(animar, "animar", lambda *a, **k: [r])
    monkeypatch.setattr(animar, "animar_apretado", lambda *a, **k: None)
    V.atar(modelo)
    monkeypatch.setattr(animar, "animar", lambda *a, **k: pytest.fail("lo ató otra vez"))
    (t,), _ = V.atar(modelo)
    assert len(t.X) == len(r.X) == len(t.visible) and np.allclose(np.array(t.visible), np.array(r.visible))
    assert all(np.allclose(x, y, atol=1e-4) for x, y in zip(t.X, r.X))
    f = guias[2].fases["dentro"][0] + int(0.5 * FPS)
    h = poses[2].h
    cs = [V.Cuadro(t.X[i], 2, "dentro", None, visible=t.visible[i]) for i in (f - 1, f, f + 1)]
    vel = (cs[2].X - cs[0].X) * FPS / 2
    pz = piezas(cs[1].X, h, None, False, reparto, vel, cs[1].visible, vecinos(cs, 1, FPS))
    va = [float(np.linalg.norm(p["velocidad"], axis=1).max()) for p in pz]
    assert va[0] < 6.0 and all(2.0 < v < 25.0 for v in va[1:]), va                  # la gruesa, casi quieta
    # En la malla, ni un salto de velocidad donde el tramo entra en el pescador doble.
    assert np.linalg.norm(np.diff(pz[1]["velocidad"], axis=0), axis=1).max() < 3.0
    rutas = [tmp_path / f"c-{i}.npz" for i in range(4)]
    preparar_mallas(pz, [str(q) for q in rutas], h)
    assert all(q.exists() for q in rutas)


def test_la_gruesa_sigue_derecho_en_el_campamento_solo_en_el_dibujo(modelo, poses, reparto):
    """En el campamento, la gruesa sigue SIGUE d más allá de cada punta: lo de antes queda igual, con su trenza en el mismo
    lugar, y el remate va en la punta nueva, fuera del cuadro. En el paso a paso no cambia nada."""
    from nudos.dos_cuerdas_dibujo import SIGUE, piezas, reparto_video
    lejos = reparto_video(modelo, "campamento")
    assert lejos == {**reparto, "sigue": SIGUE} and reparto_video(modelo, "estudio") == reparto
    p = poses[4]
    v = np.zeros_like(p.X)
    antes = piezas(p.X, p.h, None, False, reparto, v, p.visible)
    ahora = piezas(p.X, p.h, None, False, lejos, v, p.visible)
    g, G = antes[0]["X"], ahora[0]["X"]
    n = (len(G) - len(g)) // 2
    assert len(G) == len(g) + 2 * n and n * p.h >= SIGUE and "s" not in antes[0]
    assert np.array_equal(G[n:-n], g) and np.allclose(ahora[0]["s"][n:-n], np.arange(len(g)) * p.h)
    assert len(ahora[0]["s"]) == len(ahora[0]["velocidad"]) == len(G)
    for punta in (G[:n + 1], G[-n - 1:]):                                         # derecho y a su altura
        assert np.allclose(np.linalg.norm(np.diff(punta, axis=0), axis=1), p.h, atol=1e-6)
        assert np.ptp(punta[:, 2]) < 1e-9 and np.ptp(punta[:, 0]) < 2.0
    assert [t[2] for t in ahora[0]["tramos"]] == [0, 2] and ahora[0]["tramos"][-1][0] > len(G) - n
    # El cordino y su pescador doble, los mismos.
    assert all(np.array_equal(a["X"], b["X"]) and a["tramos"] == b["tramos"] for a, b in zip(antes[1:], ahora[1:]))


def test_en_el_campamento_no_se_ve_ninguna_punta_de_la_gruesa(modelo, poses):
    """En la apertura, la aplicación, la seguridad, el cierre y el final, en el video y en el reel, la gruesa sale del cuadro
    por los dos lados: en la tira del 22 dic se le veían las puntas, como si fueran chicotes."""
    from nudos import guion, montaje, prueba_atar
    from nudos import video as V
    from nudos.dos_cuerdas_dibujo import piezas, reparto_video
    lejos = reparto_video(modelo, "campamento")
    tramos = [V.Tramo(n, "anillo", [poses[n - 1].X] * 20 + [poses[n].X] * 20, {"tirar": (0, 39)}, [], {},
                      [poses[n - 1].visible] * 20 + [poses[n].visible] * 20) for n in PASOS]
    tramos.append(V.Tramo(5, "apretar", [poses[4].X] * 31, {"apretar": (1, 30)}, [], {}, [poses[4].visible] * 31))
    partes = guion.partes(modelo.spec)
    reel = guion.reel(modelo.spec, por_que=True)
    vistos = set()
    for mo in (montaje.montar(modelo, tramos, "horizontal", montaje.voces_estimadas(partes), partes),
               montaje.montar_reel(modelo, tramos, "vertical", montaje.voces_estimadas(reel))):
        for plano in mo.planos:
            if plano.escena != "campamento" or mo.cuadros[plano.desde].practica is not None:
                continue
            vistos.add((mo.formato, plano.tipo))
            for c in [*mo.cuadros[plano.desde:plano.hasta:40], mo.cuadros[plano.hasta - 1]]:
                puntas = piezas(c.X, mo.h, None, False, lejos, None, c.visible)[0]["X"][[0, -1]]
                M = prueba_atar._mirar(np.asarray(c.camara["pos"]), np.asarray(c.camara["target"]))
                th, v = np.tan(np.radians(c.camara["fov"]) / 2), (puntas - M[:3, 3]) @ M[:3, :3]
                fuera = (np.abs(v[:, 0]) > -v[:, 2] * th * c.camara["aspecto"]) | (np.abs(v[:, 1]) > -v[:, 2] * th)
                assert np.all(fuera | (v[:, 2] >= 0)), (mo.formato, plano.tipo, plano.desde)
    assert {("horizontal", t) for t in ("orbita", "cierre", "final")} | {("vertical", "orbita"), ("vertical", "cierre")} <= vistos
