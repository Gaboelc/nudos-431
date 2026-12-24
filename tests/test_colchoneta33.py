"""La escena del rizo en la colchoneta enrollada (nudos/escenas33/colchoneta.py). Sin el atado del motor ni el motor: dos
cuerdas de mentira que llegan como los firmes del rizo y suben hasta sus puntas, y una colchoneta que se abre de a poco."""
import math

import numpy as np
import pytest

from nudos import planos as PL
from nudos.escenas33 import ESCENAS, colchoneta as C, previa as EP, puesto as P

H = 0.2


def _cuerda(lado: float, sube: float) -> np.ndarray:
    """Una de las dos cuerdas, en la ficha: su firme derecho desde x = lado·28, por encima de la otra en medio, y su punta."""
    x = np.arange(-28.0, 9.0, 0.02)
    y = 1.2 * P.suave((x + 9.0) / 12.0)
    z = 0.5 + 0.5 + 0.5 * lado * np.cos(np.pi * np.clip(x / 8.0, -1, 1)) * sube + 0.0 * x
    z = 0.5 + (z - 0.5) * P.suave((x + 12.0) / 6.0)
    C_ = np.column_stack([-lado * x, lado * -y, z])
    return P.remuestrear(C_, P.largo(C_) / 185, 186)                # los mismos nodos en todos los pasos


def _ficha(sube: float = 1.0) -> np.ndarray:
    return np.vstack([_cuerda(-1.0, sube), _cuerda(1.0, sube)])


def _motor(levanta: float = 0.0, gira: float = 0.0, puntas: float = 0.0):
    """Una colchoneta que se abre sin el motor: la cuerda crece con ella, y si se pide, el nudo se levanta o se corre."""
    def corre(W0, rollo, fondo0, aviso=None):
        lleva, veces = C._va(fondo0, 1)
        X = []
        for i, (libre, fondo) in enumerate(lleva):
            q, _ = i / (len(lleva) - 1), 0
            F = rollo.a_ficha(W0, C.LIBRE[0], fondo0)
            n = np.arange(len(F))
            F[:, 2] += levanta * q * np.exp(-((n - len(F) // 4) / 20.0) ** 2) + puntas * q * (n < 15)
            F[:, 0] *= (fondo + 0.5) / (fondo0 + 0.5)
            F[:, 0] += math.radians(gira) * q * (fondo + 0.5)
            X.append(rollo.a_mundo(F, libre, fondo - 0.2))                  # la espuma cede un poco bajo la cuerda
        veces = [(a, min(b, len(X) - 1)) for a, b in veces]
        return C.Empujada(X, lleva.tolist(), [], {"veces": veces})
    return corre


def _escena(**kw):
    Xs = [_ficha(q) for q in np.linspace(0.6, 1.0, 6)]
    fases = {f"paso {k}": (k - 1, k) for k in range(1, 6)}
    return C.armar(Xs, fases, [], motor=_motor(**kw), aviso=lambda *_: None)


@pytest.fixture(scope="module")
def escena():
    return _escena()


def test_a_ficha_deshace_a_mundo():
    r = C.Rollo()
    Q = np.array([[0.0, 0.0, 0.5], [5.0, 3.0, 1.5], [-12.0, -2.0, 0.5], [20.0, 9.0, 0.7]])
    assert np.allclose(r.a_ficha(r.a_mundo(Q, 8.7, 7.3), 8.7, 7.3), Q)


def test_la_mesa_enrollada_no_cambia_el_largo_ni_la_mano():
    r = C.Rollo()
    X = _ficha()
    a, b = C.cuerda_de(X)[:2]
    W = r.a_mundo(X[a:b], C.LIBRE[0], C.LIBRE[0])               # sin surco: la cara es un cilindro
    acostada = np.abs(X[a:b, 2] - 0.5) < 1e-6
    l0, l1 = (np.linalg.norm(np.diff(q, axis=0), axis=1)[acostada[1:] & acostada[:-1]] for q in (X[a:b], W))
    assert np.allclose(l0, l1, rtol=2e-3)
    # Sin espejo: hacia los lados, hacia el fondo y hacia arriba siguen siendo una mano derecha.
    u, w = r.ejes
    assert np.cross(u, w) @ C.Z == pytest.approx(1.0)


def test_los_dos_firmes_se_encuentran_debajo():
    X = _ficha()
    cortes = C.cuerda_de(X)
    i = C.desde(X, cortes)
    W = C.Rollo().a_mundo(C.vuelta(X, cortes, i), C.LIBRE[0], C.al_cerrar(X, cortes, i))
    d = np.linalg.norm(np.diff(W, axis=0), axis=1)
    assert d.max() < 1.3 * H                                        # una sola cuerda, sin saltos
    k = cortes[1] - i[0]
    assert np.allclose(W[k][:2], C.EN, atol=0.5) and W[k][2] < C.ALTO - 7.0


def test_un_atado_de_una_cuerda_no_es_el_del_rizo():
    with pytest.raises(ValueError):
        C.cuerda_de(_cuerda(1.0, 1.0))


def test_la_espuma_empuja_hacia_afuera_y_sus_derivadas_son_las_suyas():
    r = C.Rollo()
    X = r.a_mundo([[0.0, 0.0, 0.2], [9.0, 2.5, 0.1], [-14.0, -5.0, 0.3], [4.0, 1.0, 2.0]], 9.0, 7.6)
    E, g, Hs = C.espuma(X, r, 9.0, 7.6)
    assert E > 0 and np.allclose(g[3], 0.0)                         # la que no la toca no siente nada
    fuera = (X - r.medio) - ((X - r.medio) @ r.ejes[1])[:, None] * r.ejes[1]
    assert np.all(np.einsum("ij,ij->i", -g[:3], fuera[:3]) > 0)
    e = 1e-5
    for i in range(3):
        for k in range(3):
            D = np.zeros_like(X)
            D[i, k] = e
            mas, menos = C.espuma(X + D, r, 9.0, 7.6), C.espuma(X - D, r, 9.0, 7.6)
            assert g[i, k] == pytest.approx((mas[0] - menos[0]) / (2 * e), abs=1e-4)
            assert np.allclose(Hs[i, :, k], (mas[1][i] - menos[1][i]) / (2 * e), atol=1e-3)


def test_la_colchoneta_se_abre_sin_tirones():
    lleva, veces = C._va(7.3, 1)
    paso = np.diff(lleva, axis=0)
    assert paso.min() >= -1e-12 and lleva[-1].tolist() == pytest.approx([C.LIBRE[-1], 7.3 + sum(C.SE_ABRE)])
    assert np.abs(np.diff(paso, axis=0)).max() < 0.002              # d por cuadro²: arranca y frena suave
    assert veces[0][0] == 0 and veces[0][1] == veces[1][0] and veces[1][1] == len(lleva)


def test_la_escena_tiene_las_fases_que_piden_sus_planos(escena):
    motores = [m for p in PL.PLANOS[C.ESCENA] for m in p.motor]
    motores += [m for planos in PL.REEL[C.ESCENA] for p in planos for m in p.motor]
    for m in motores:
        assert PL.fase({"fases": escena.fases}, m.de) is not None, m.de
        assert PL.fase({"fases": escena.fases}, m.a or m.de) is not None, m.a
    assert C.ESCENA in ESCENAS


def test_la_cuerda_es_la_misma_y_descansa_en_la_tierra(escena):
    assert len({len(x) for x in escena.X}) == 1
    assert not [f for f in escena.fallas if "tierra" in f or "encuentran" in f]
    c = escena.datos["colchoneta"]
    assert len(c["libre"]) == len(c["fondo"]) == len(escena.X)
    assert np.all(np.array(c["fondo"]) + 1.0 <= np.array(c["libre"]) + 1e-6)      # la cuerda cabe en su surco


def test_avisa_si_el_nudo_deja_de_ser_plano_o_se_corre():
    assert any("plano" in f for f in _escena(levanta=4.0).fallas)
    assert any("corre" in f for f in _escena(gira=25.0).fallas)
    assert any("punta" in f for f in _escena(puntas=4.0).fallas)
    assert not [f for f in _escena().fallas if "plano" in f or "corre" in f or "punta" in f]


def test_la_previa_dibuja_la_colchoneta_que_se_hincha(escena):
    cuadros = [0, len(escena.X) - 1]
    rodajas = [o for o in EP.objetos_previa(C.ESCENA, escena, cuadros) if o.get("r") == 1.0]
    c = escena.datos["colchoneta"]
    assert len(rodajas) == 50
    medio, orilla = rodajas[25], rodajas[0]
    lado = np.cross([0.0, 0.0, 1.0], c["eje"])
    for o, r0, r1 in ((medio, c["fondo"][0], c["fondo"][-1]), (orilla, c["libre"][0], c["libre"][-1])):
        assert [np.linalg.norm(M[:3, :3] @ lado) for M in o["matriz"]] == pytest.approx([r0, r1], abs=0.05)
    assert sum(np.linalg.norm(np.subtract(o["b"], o["a"])) for o in rodajas) == pytest.approx(C.LARGO)


def test_el_dibujo_pone_la_colchoneta_con_el_radio_de_cada_cuadro(escena, tmp_path):
    from nudos import lugares as L
    from nudos.escenas33 import dibujo as D
    l = D.lugar_sin_su_nudo(C.ESCENA, "rizo")
    o = l.objeto("colchoneta")
    assert o.datos["en"] == list(C.EN) and "colchoneta" not in [x.nombre for x in D.lugar_sin_su_nudo("linterna-en-la-entrada", "presilla-de-alondra").objetos]
    empieza, ultimo = escena.fases["apretar"][0], len(escena.X) - 1
    telas = D.telas_de(escena, C.ESCENA, [0, 5, empieza + 60, ultimo], tmp_path)
    rutas = [t["colchoneta"] for t in telas]
    assert rutas[0] == rutas[1] and len(set(rutas)) == 3           # mientras se ata no cambia
    c = escena.datos["colchoneta"]
    for k, ruta in zip((0, 5, empieza + 60, ultimo), rutas):
        z = np.load(ruta)
        assert float(z["alto"]) == c["libre"][k] and z["r"].min() == pytest.approx(c["fondo"][k], abs=1e-9)
        # La cuerda no entra en la malla que se dibuja: su centro queda a medio grueso o más.
        X, w = np.asarray(escena.X[k], float) - [*C.EN, float(z["alto"])], np.asarray(c["eje"])
        a = X @ w
        lejos = np.linalg.norm(X - a[:, None] * w, axis=1)
        assert (lejos - np.interp(a, np.asarray(o.datos["perfil"])[:, 0], z["r"])).min() > 0.45
        assert L.malla_colchoneta(o.datos, z["r"], float(z["alto"]))["V"][:, 2].min() > -1e-6


def _con_sol(P, S, V, F) -> np.ndarray:
    """Qué puntos P ven el sol (hacia S) sin que los tape ninguna cara de la malla (V, F de cuatro lados)."""
    F = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
    A, e1, e2 = V[F[:, 0]], V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]
    h = np.cross(S, e2)
    det = np.einsum("ij,ij->i", e1, h)
    m = np.abs(det) > 1e-9
    A, e1, e2, h, det = A[m], e1[m], e2[m], h[m], det[m]
    libre = []
    for p in P:
        s = p - A
        q = np.cross(s, e1)
        u, v, t = np.einsum("ij,ij->i", s, h) / det, q @ S / det, np.einsum("ij,ij->i", e2, q) / det
        libre.append(not ((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0.05)).any())
    return np.array(libre)


def test_al_rizo_le_da_el_sol_y_no_la_sombra_de_la_tienda():
    """Con el sol del lugar, la colchoneta entera queda a la sombra de la tienda, y de cerca la cuerda negra se pierde en la espuma
    (24 dic). En su escena el sol viene del lado de la cámara, como en los amarres: casi de frente."""
    from nudos import lugares as L, montaje as MO, utileria as U
    from nudos.escenas33 import dibujo as D
    m = L.malla_tienda()
    V, F = np.asarray(m["V"], float), np.asarray(m["F"])
    nudo = np.add([*C.EN, 18.0], [(a, b, c) for a in (-6, 0, 6) for b in (-6, 0, 6) for c in (0, 3)])
    da = {}
    for nombre, l in (("lugar", L.lugar("tienda")), ("escena", D.lugar_sin_su_nudo(C.ESCENA, "rizo"))):
        s, alto = U.sol_en_planta(l), math.radians(U.aspecto_de(l)["sol_elev"])
        da[nombre] = _con_sol(nudo, np.array([*(s * math.cos(alto)), math.sin(alto)]), V, F)
    assert not da["lugar"].any() and da["escena"].all()
    c = PL.tomas(l, None, 16 / 9)["colchoneta"]
    d = np.subtract(c["pos"], c["target"])[:2]
    assert math.degrees(math.acos(d @ s / np.linalg.norm(d))) == pytest.approx(math.degrees(MO.SOL_AMARRE), abs=2.0)


def test_el_sol_solo_se_gira_en_las_escenas_de_la_colchoneta_y_de_la_panoleta():
    """La luz y el suelo pintado de las demás escenas, de la tienda y de los otros lugares, son los que aprobó Gabriel."""
    from nudos import lugares as L, utileria as U
    from nudos.escenas33 import dibujo as D
    assert set(D.SOL) == {C.ESCENA, "anillo-de-panoleta"}
    otras = [e for e in PL.LUGAR if e in ESCENAS and e not in D.SOL]
    assert len([e for e in otras if PL.LUGAR[e] == "tienda"]) >= 6
    for e in otras:
        l, suyo = L.lugar(PL.LUGAR[e]), D.lugar_sin_su_nudo(e, "")
        assert U.aspecto_de(suyo) == U.aspecto_de(l) and np.array_equal(U.sol_en_planta(suyo), U.sol_en_planta(l)), e
    # En esas dos giran juntos el sol y el suelo pintado, y nada más: ni la altura del sol, ni la tienda.
    l = L.lugar("tienda")
    gira = lambda x: math.degrees(math.remainder(x, 2 * math.pi))   # noqa: E731
    for e in D.SOL:
        suyo = D.lugar_sin_su_nudo(e, "")
        a, b = U.aspecto_de(l), U.aspecto_de(suyo)
        assert {k for k in a if a[k] != b[k]} == {"hdri_giro"}
        s, t = U.sol_en_planta(l), U.sol_en_planta(suyo)
        assert gira(math.atan2(t[1], t[0]) - math.atan2(s[1], s[0])) == pytest.approx(D.SOL[e])
        assert gira(a["hdri_giro"] - b["hdri_giro"]) == pytest.approx(D.SOL[e])
    assert [o.nombre for o in D.lugar_sin_su_nudo(C.ESCENA, "").objetos] == [*(o.nombre for o in l.objetos), "colchoneta"]


def test_blender_sabe_dibujar_la_colchoneta():
    """Lo que lee render/blender/lugares.py, sin abrir Blender: su constructor y sus vértices de cada cuadro."""
    import ast
    from nudos.lugares import RENDER_LUGARES
    texto = RENDER_LUGARES.read_text(encoding="utf-8")
    funciones = {f.name for f in ast.parse(texto).body if isinstance(f, ast.FunctionDef)}
    assert {"colchoneta", "vertices_colchoneta", "material_espuma"} <= funciones
    assert '"colchoneta": colchoneta' in texto and '"colchoneta": vertices_colchoneta' in texto
