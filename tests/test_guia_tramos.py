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


def _visto(G, B, f):
    """En el cuadro f: la gruesa y lo que se ve del cordino."""
    c, m = B.cortes, B.mueve
    return np.asarray(G.X[f], float)[c[1 - m]:c[2 - m]], gt.se_ve(G.X[f], c, m, B.h, G.ve[f])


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
        visto = lambda X: np.vstack([X[c[1 - m]:c[2 - m]], gt.se_ve(X, c, m, B.h, G.ve[f - 1])])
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
    al_voltear = [np.vstack([x[c[1 - m]:c[2 - m]], gt.se_ve(x, c, m, B.h, G.ve[0])]) for x in G.voltear]
    assert en_la_guia(al_voltear, [0, int(c[2 - m] - c[1 - m]), len(al_voltear[0])]) == []
    for f, X in enumerate(G.X):
        assert gt.holgura_del_pescador(X, c, m, B.h, G.ve[f], G.centro[f], G.giro[f]) > 0.0, f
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
    assert len(r.X) == len(r.medidas["ve"]) == len(r.medidas["pescador"]) == r.fases["acercar"][1] + 1
    assert all(np.allclose(x, y, atol=1e-6) for x, y in zip(r.X, G.X))
    assert r.medidas["se_aparta"][0] == 0.0 and r.medidas["holgura_pescador"][0] > 0
    # El pescador doble, donde lo pone la guía: al voltear, por ella; con el motor, por los dos nodos que le entran.
    va = np.array(r.medidas["pescador"])[:len(G.X)]
    assert np.allclose(va[:, :3], G.centro, atol=0.02) and np.allclose(va[:, 3], G.giro, atol=1e-3)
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
