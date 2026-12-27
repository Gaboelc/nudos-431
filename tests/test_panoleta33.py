"""El anillo de la pañoleta (`nudos/escenas33/panoleta.py`): la cabeza de turco ya hecha, que sube por los dos brazos torcidos."""
import json
import math

import numpy as np
import pytest

from nudos import lugares as L, planos as PL
from nudos.construir import construir
from nudos.escenas33 import ESCENAS, aplicacion, dibujo as DI, panoleta as N, previa as EP
from nudos.spec import cargar


@pytest.fixture(scope="module")
def modelo():
    return construir(cargar("cabeza-de-turco"))


@pytest.fixture(scope="module")
def palo():
    return L.lugar("tienda").objeto("palo-adelante").datos


@pytest.fixture(scope="module")
def escena(modelo):
    return aplicacion(modelo.spec, modelo, None, lambda *a: None)          # sin ningún atado


def test_el_anillo_es_el_de_la_ficha_con_su_cordon_de_4_mm(modelo, escena):
    m = escena.datos["panoleta"]["medidas"]
    assert 2 * m["hueco"] * 0.8 == pytest.approx(2.8, abs=0.05)            # cm: lo que aprobó Gabriel
    X, P = np.asarray(escena.X[0]), np.asarray(modelo.pasos[-1].puntos)
    assert np.linalg.norm(np.diff(X, axis=0), axis=1).sum() == pytest.approx(N.ESCALA * np.linalg.norm(np.diff(P, axis=0), axis=1).sum())
    assert escena.datos["grosores"] == {"X": N.ESCALA} and escena.h == pytest.approx(N.ESCALA * modelo.pasos[-1].h)
    # Girado, no en espejo: el volumen con signo de cuatro puntos no cambia de lado.
    i = np.linspace(0, len(P) - 1, 7).astype(int)
    for a, b, c, d in (i[:4], i[2:6], i[3:]):
        assert np.sign(np.linalg.det(np.diff(X[[a, b, c, d]], axis=0))) == np.sign(np.linalg.det(np.diff(P[[a, b, c, d]], axis=0)))


def test_sube_de_un_tiron_y_ahi_se_queda(escena, palo):
    z = np.array([np.asarray(x)[:, 2].mean() for x in escena.X])
    a, b = escena.fases["subir"]
    assert np.diff(z).min() >= 0 and z[-1] - z[0] == pytest.approx(N.ARRIBA - N.ABAJO)
    assert np.ptp(z[:a + 1]) == 0 and np.ptp(z[b:]) < 1e-9
    assert abs(np.diff(z, 2)).max() < 0.02                                 # arranca y llega despacio
    # Se queda a la altura del foco del nudo en la tienda, apartado del palo: el triángulo cuelga entre los dos.
    centro, foco = np.asarray(escena.X[-1]).mean(axis=0), np.asarray(L.lugar("tienda").focos["cabeza-de-turco"])
    assert abs(centro[2] - foco[2]) < 0.5 and abs(centro[1] - palo["a"][1]) < 0.5
    assert centro[0] == pytest.approx(palo["a"][0] + palo["r"] + N.SEPARA, abs=0.5)
    for x in escena.X[::20]:
        assert np.asarray(x) - np.asarray(x).mean(axis=0) == pytest.approx(np.asarray(escena.X[0]) - np.asarray(escena.X[0]).mean(axis=0))


def test_la_tela_no_se_mete_en_nada(escena, palo):
    T, m = N.tela_de(escena), escena.medidas
    assert not escena.fallas and m["aire"] >= 0 and m["al_palo"] >= 1.0 and m["a_la_percha"] >= 0 and m["a_las_hojas"] >= 0.8
    for k in (0, 60, 80, len(escena.X) - 1):
        V, R = T.V(k), T.rollo(k)
        assert np.isfinite(V).all() and V.shape == (len(T.uv), 3) and T.F.min() == 0 and T.F.max() == len(V) - 1
        brazos = T.u > 30.0                                                # cada uno, de su lado
        assert (R[brazos][..., 1] * T.lado[brazos][:, None]).min() > 0
        assert R[:, 0] == pytest.approx(R[:, -1]) and np.linalg.norm(R[:, 0] - R[:, -2], axis=1).max() < 1.3 * N.ORILLA    # se cierra


def test_a_la_altura_de_antes_atravesaba_las_hojas_de_la_puerta(modelo, palo, monkeypatch):
    """Con el gancho a 1,3 m, la percha y los brazos se metían en las dos hojas enrolladas (24 dic, visto con luz), y la escena no lo
    decía. Bajar todo 24 cm la libra: ahí la boca de la puerta es más ancha."""
    p = modelo.pasos[-1]
    for n in ("ABAJO", "ARRIBA", "PERCHA_ALTO"):
        monkeypatch.setattr(N, n, getattr(N, n) + 30.0)
    monkeypatch.setattr(N, "PASOS", (2, 2))
    assert any("hojas de la puerta" in f for f in N.armar(p.puntos, p.h, palo).fallas)


def test_las_caras_siguen_el_filo_donde_se_tocan_los_dos_brazos(escena):
    """Con luz, encima del anillo, el filo salía dentado (24 dic): los puntos de cada fila giran con la tela, y las caras cruzaban el
    filo, que va derecho. Ahora cada arista entre dos filas va por el mismo ángulo del brazo, y la malla sigue cerrada."""
    T = N.tela_de(escena)
    (n, l), rollo = T.del_rollo, T.del_rollo[0] * T.del_rollo[1]
    F = T.F[(T.F < rollo).all(axis=1)]
    assert len(F) == 2 * (n - 1) * (l - 2) and len(np.unique(np.sort(F, axis=1), axis=0)) == len(F)
    E = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1)
    E, veces = np.unique(E, axis=0, return_counts=True)
    assert veces.max() == 2
    i, j = E // l, E % l
    entre = (i[:, 0] != i[:, 1]) & (j < l - 2).all(axis=1)
    orilla = ((j == 0) | (j == l - 3)).any(axis=1)                         # ahí empieza y termina la tela: las caras se abren
    assert (veces[entre & ~orilla] == 2).all()
    fi = np.arctan2(T.sen, T.cos)
    gira = np.abs(np.angle(np.exp(1j * (fi[i[:, 0], j[:, 0] % (l - 2)] - fi[i[:, 1], j[:, 1] % (l - 2)]))))
    assert gira[entre & ~orilla].max() < 1.1 * 2 * np.pi / N.LADOS


def test_el_ribete_sube_en_espiral_por_los_dos_brazos_en_espejo(escena):
    T = N.tela_de(escena)
    color = N.que_color(T.uv).reshape(-1) [: T.del_rollo[0] * T.del_rollo[1]].reshape(T.del_rollo)
    # Por el frente de un brazo, el rojo y el azul se turnan; en el cuello, por delante, solo se ve rojo.
    frente = color[np.arange(len(T.a)), np.argmax(T.cos, axis=1)]
    cambia = lambda m: int(np.count_nonzero(np.diff(frente[m])))
    assert cambia((T.a > N.hasta_el_triangulo()) & (T.a < N.ANCHO / 2)) >= 6
    assert not frente[T.u < 12.0].any()
    assert (color == color[::-1]).all()                                    # los dos brazos, en espejo
    # Y no es un dibujo: el escalón de la orilla está donde empieza el ribete, y da la vuelta con él.
    R = T.rollo(0)
    c = R[:, :-2].mean(axis=1)
    orilla = np.linalg.norm(R[:, 0] - c, axis=1) - np.linalg.norm(R[:, -2] - c, axis=1)
    sueltos = (T.u > 26.0) & (T.u < 45.0)
    assert orilla[sueltos].min() > 0.05 and (color[T.u > 21.0][:, 0] == 1).all()


def test_el_anillo_aprieta_los_brazos_donde_esta_y_se_queda_donde_son_mas_gruesos(escena):
    T, m = N.tela_de(escena), escena.datos["panoleta"]["medidas"]
    fin = len(escena.X) - 1

    def ancho(k, z):
        R, brazos = T.rollo(k), T.u > 30.0
        c = R[..., 2].mean(axis=1)
        return float(np.ptp(R[brazos & (np.abs(c - z) < 0.4)][..., 1]))
    for k, z, abajo in ((0, N.ABAJO, 1.03), (fin, N.ARRIBA, 1.1)):         # al principio, casi en las puntas, hay menos tela
        assert ancho(k, z) == pytest.approx(2 * m["hueco"], abs=0.15)
        assert ancho(k, z - 4.0) > abajo * ancho(k, z) and ancho(k, z + 4.5) > 1.3 * ancho(k, z)
    assert 1.0 < escena.medidas["brazos"][0] < escena.medidas["brazos"][1] and escena.medidas["llena"] >= 1.0
    # Las puntas quedan abajo, y ningún punto de la tela salta.
    assert escena.medidas["puntas"][0] > 8 and escena.medidas["puntas"][1] - escena.medidas["puntas"][0] > 8
    V = np.stack([T.V(k)[::5] for k in range(*escena.fases["subir"])])
    assert np.linalg.norm(np.diff(V, axis=0), axis=-1).max() < 0.25


def test_atras_queda_un_pedazo_con_su_ribete_y_el_cuadro_blanco_entero(escena):
    T = N.tela_de(escena)
    rollo = T.del_rollo[0] * T.del_rollo[1]
    color = N.que_color(T.uv)
    assert not (color[:rollo] == 2).any() and (color[rollo:] == 2).any() and (color[rollo:] == 1).any()
    abajo, arriba = T.atras
    assert N.PERCHA_ALTO - arriba[:, 2].min() == pytest.approx(N.ATRAS, abs=3.0)       # 15 cm
    assert escena.medidas["estira"] < 1.1 and escena.medidas["quieta"] < 0.02
    assert np.linalg.norm(arriba - abajo, axis=1).max() < 3.0                          # sigue a los brazos sin volar


def test_cuanto_queda_atras_es_un_solo_numero(modelo, palo, monkeypatch):
    p = modelo.pasos[-1]
    monkeypatch.setattr(N, "PASOS", (120, 40))
    monkeypatch.setattr(N, "ATRAS", 12.5)
    e = N.armar(p.puntos, p.h, palo)
    assert not e.fallas
    T = N.tela_de(e)
    assert (N.que_color(T.uv[:T.del_rollo[0] * T.del_rollo[1]]) == 2).any()            # con 10 cm, el cuadro blanco entra en el rollo


def test_si_la_tela_no_llena_el_hueco_el_anillo_queda_flojo(modelo, palo, monkeypatch):
    p = modelo.pasos[-1]
    monkeypatch.setattr(N, "PASOS", (2, 2))
    monkeypatch.setattr(N, "GRUESO", 0.6 * N.GRUESO)
    assert any("flojo" in f for f in N.armar(p.puntos, p.h, palo).fallas)


def test_la_escena_tiene_las_fases_que_piden_sus_planos(escena):
    assert N.ESCENA in ESCENAS and EP.LINEAS[N.ESCENA]["lugar"] == PL.LUGAR[N.ESCENA] == "tienda"
    pide = {m.de for p in PL.PLANOS[N.ESCENA] for m in p.motor}
    assert pide <= set(escena.fases) and {f for f, _, _ in EP.LINEAS[N.ESCENA]["fases"]} == set(escena.fases)
    cuadros = [k for k, _ in EP.linea(escena, N.ESCENA)][::40]
    objetos = EP.objetos_previa(N.ESCENA, escena, cuadros)
    assert all(np.asarray(o["matriz"]).shape == (len(cuadros), 4, 4) for o in objetos)
    hojas = [o for o in objetos if o["tipo"] == "cilindro" and o["r"] == L.ROLLO_R]        # las de la puerta también se ven
    for o, h in zip(hojas, L.malla_tienda()["rollos"], strict=True):
        assert N.a_la_barra(np.asarray(h), np.array([o["a"], o["b"]])) < 1e-6
        assert max(N.a_la_barra(q[None], np.array([o["a"], o["b"]])) for q in np.asarray(h)) < 0.05


@pytest.mark.parametrize("aspecto, tam, area", ((16 / 9, (1920, 1080), None), (9 / 16, (1080, 1920), (0.05, 0.22, 0.95, 0.62))))
def test_las_tomas_ven_la_panoleta_entera_y_el_anillo_donde_esta(escena, aspecto, tam, area):
    """De lejos, la pañoleta con su percha y sus puntas, en todos los cuadros. De cerca, el anillo entero: en las puntas mientras la
    voz dice por qué, y arriba cuando ya subió. Lejos de los bordes."""
    from nudos import montaje as MO
    T, C = N.tela_de(escena), PL.tomas(L.lugar("tienda"), None, aspecto, area)
    fin = len(escena.X) - 1
    planos = {p.clave: [t for _, t in p.camara] for p in PL.PLANOS[N.ESCENA]}
    ganchos = np.vstack([Q for Q, _ in N.percha_en_la_tienda().values()])

    def cabe(toma, puntos, orilla):
        q = np.array([MO._proyectar(C[toma], x, tam) for x in puntos]) / tam
        assert orilla < q.min() and q.max() < 1 - orilla, (toma, q.min(axis=0), q.max(axis=0))

    assert planos["panoleta"] == planos["subir"] == ["panoleta"]
    for k in (0, fin):
        cabe("panoleta", np.vstack([T.V(k)[::40], ganchos]), 0.02)
    for clave, k in (("por-que", 0), ("anillo-quieto", fin)):
        for toma in planos[clave]:
            cabe(toma, np.asarray(escena.X[k])[::4], 0.1)
    # El reel corto: el anillo de cerca con las puntas por dentro y, con la cámara quieta, mientras sube (Gabriel, 27 dic).
    abajo, sube = PL.REEL[N.ESCENA][0]
    assert not abajo.motor and [m.de for m in sube.motor] == ["subir"] and sube.empieza == "y lo subes"
    for toma, k in (*((t, 0) for _, t in abajo.camara), *((t, k) for _, t in sube.camara for k in (0, fin))):
        cabe(toma, np.asarray(escena.X[k])[::4], 0.1)
    assert PL.REEL[N.ESCENA][1][0].camara[0][1] == "panoleta"


def test_el_dibujo_pone_la_panoleta_y_quita_la_linterna(escena, tmp_path):
    l = DI.lugar_sin_su_nudo(N.ESCENA, "cabeza-de-turco")
    nombres = {o.nombre: o for o in l.objetos}
    assert "linterna" not in nombres and not any(n[0] == "presilla" for n in l.nudos)
    assert all(nombres[n].tipo in L.TIPOS for n in ("panoleta", "madera-panoleta", "alambre-panoleta", "gancho-panoleta"))
    assert {o.nombre for o in L.lugar("tienda").objetos} >= {"linterna"} and "panoleta" not in {o.nombre for o in L.lugar("tienda").objetos}
    json.dumps([o.datos for o in l.objetos if "panoleta" in o.nombre])
    json.dumps(escena.datos)
    fin = len(escena.X) - 1
    telas = DI.telas_de(escena, N.ESCENA, [0, 10, 70, fin], tmp_path)
    assert telas[0] == telas[1] and len({t["panoleta"] for t in telas}) == 3
    z = np.load(telas[2]["panoleta"])
    assert z["V"] == pytest.approx(N.tela_de(escena).V(70)) and len(z["uv"]) == len(z["V"]) and z["F"].max() < len(z["V"])
    # Lo que se ve es de la tela: la uv no sale del triángulo de la pañoleta.
    u, v = z["uv"].T
    assert (v >= 0).all() and (v <= N.alto_en(u - N.ANCHO / 2) + 1e-9).all()


def test_al_anillo_le_da_el_sol_en_su_escena(escena):
    """Con el sol del lugar, la entrada queda a la sombra de la tienda. En la escena viene del lado de la cámara, y le da a buena parte
    de lo que se ve del anillo, abajo y arriba, aunque las hojas de la puerta y la misma pañoleta le hagan sombra."""
    from nudos import utileria as U
    from test_colchoneta33 import _con_sol
    m, T, X = L.malla_tienda(), N.tela_de(escena), escena.X
    lona = np.asarray(m["F"])
    hojas = [(np.asarray(Q), L.ROLLO_R) for Q in m["rollos"]]
    da = {}
    for nombre, l in (("lugar", L.lugar("tienda")), ("escena", DI.lugar_sin_su_nudo(N.ESCENA, "cabeza-de-turco"))):
        s, alto = U.sol_en_planta(l), math.radians(U.aspecto_de(l)["sol_elev"])
        S = np.array([*(s * math.cos(alto)), math.sin(alto)])
        for toma, k in (("anillo-abajo-b", 0), ("anillo-a", len(X) - 1)):
            ojo = np.asarray(PL.tomas(l, None, 16 / 9)[toma]["pos"], float)
            c = np.asarray(X[k], float)
            afuera = c - c.mean(axis=0)
            P = c[(afuera[:, :2] @ (ojo - c.mean(axis=0))[:2]) > 0][::12] + 0.4 * S          # la mitad que ve la cámara
            V, F = T.V(k), T.F
            tela = np.column_stack([F, F[:, 2]])
            libre = _con_sol(P, S, np.asarray(m["V"], float), lona) & _con_sol(P, S, V, tela)
            for Q, r in hojas:
                rayo = P[:, None] + np.linspace(0.0, 120.0, 400)[None, :, None] * S
                libre &= np.array([N.a_la_barra(R, Q) > r for R in rayo])
            da[nombre, toma] = float(libre.mean())
    assert max(v for (n, _), v in da.items() if n == "lugar") < 0.05 and min(v for (n, _), v in da.items() if n == "escena") > 0.3, da


def test_blender_sabe_dibujar_la_panoleta():
    from pathlib import Path
    codigo = (Path(L.__file__).parents[1] / "render" / "blender" / "lugares.py").read_text(encoding="utf-8")
    assert '"panoleta-enrollada": panoleta_enrollada' in codigo and '"panoleta-enrollada": lambda o, tela' in codigo
    compile(codigo, "lugares.py", "exec")
