"""Los lugares de T19 (nudos/lugares.py): el comedor y la cocina de los pilotos con lo de las escenas de los demás
nudos, sin tocar lo de los pilotos; la tienda; las copias de los nudos en su lugar y, con Blender, los lugares armados."""
import math
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import armado, blender, recursos, video
from nudos import lugares as L
from nudos import utileria as U


@pytest.fixture(scope="module")
def lugares():
    return {c: L.lugar(c) for c in L.CLAVES}


# --------------------------------------------------------------------------
# Nudos de mentira, con la forma de los de las fichas, para no construirlos con el motor
# --------------------------------------------------------------------------
def _linea(a, b, n):
    return np.linspace(np.asarray(a, float), np.asarray(b, float), n)


def _arco(c, r, a0, a1, n, z):
    t = np.linspace(math.radians(a0), math.radians(a1), n)
    return np.column_stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t), np.full(n, z)])


def _ocho_doble():
    """El firme llega de lejos, el nudo se junta en el origen, la gaza baja hacia -y y el chicote sale junto al firme."""
    t = np.linspace(0, 6 * math.pi, 120)
    nudo = np.column_stack([1.2 * np.cos(t), 1.2 * np.sin(t), 1.0 + 0.05 * t])
    X = np.vstack([_linea((10, 18, 1), (1.2, 2.0, 1), 80), nudo, _linea((-1, -1, 1.5), (-2, -10, 1.5), 40),
                   _arco((0, -10), 2.0, 180, 360, 30, 1.5), _linea((2, -10, 1.5), (2, -1, 1.5), 40),
                   _linea((1, 0.5, 2), (-4, 8, 2), 40)])
    return X, 0.25


def _escota():
    """La gruesa (cuerda 0) llega de -x y hace el seno; la delgada (cuerda 1) sube de abajo a la derecha y lo rodea."""
    G = np.vstack([_linea((-30, 0, 0.75), (3, 0, 0.75), 130), _arco((4.5, 2.4), 2.4, -90, 90, 30, 0.75),
                   _linea((3, 4.8, 0.75), (-7, 4.8, 0.75), 40)])
    D = np.vstack([_linea((15, -23, 0.5), (7, -2, 0.5), 90), _arco((1.0, 2.4), 4.0, -30, 330, 80, 0.5),
                   _linea((4.5, 0.4, 0.5), (3.5, 8, 0.5), 20)])
    return np.vstack([G, D]), 0.25, np.r_[np.zeros(len(G), int), np.ones(len(D), int)]


def _refuerzo():
    """El cordel en vueltas alrededor del cabo de la ficha (a lo largo de x, con el eje en z = 4 y r 3)."""
    t = np.linspace(0, 16 * math.pi, 200)
    return np.column_stack([-9 + 8 * t / t[-1], -3.5 * np.sin(t), 4 + 3.5 * np.cos(t)]), 0.25


def _constrictor():
    """Vueltas alrededor del poste de la ficha (a lo largo de x, con el eje en z = 2,5) y el firme, largo, hacia afuera."""
    t = np.linspace(0, 4 * math.pi, 120)
    vueltas = np.column_stack([-1.5 + 3 * t / t[-1], -2.0 * np.sin(t), 2.5 + 2.0 * np.cos(t)])
    return np.vstack([_linea((16, -12.5, 0.5), (-1.5, -2.0, 2.5), 60), vueltas, _linea((1.5, 0, 4.5), (6, 1, 5), 20)]), 0.25


def _tensor():
    """La estaca de la ficha del tensor ajustable, parada en el origen: el firme llega por +x, rodea la estaca a 2 d de la
    mesa y la punta vuelve junto al firme."""
    return np.vstack([_linea((20, 0, 2), (2.5, 0, 2), 60), _arco((0, 0), 2.5, 0, 360, 40, 2.0)[1:],
                      _linea((2.5, 0.8, 2.2), (8, 0.8, 2.5), 20)]), 0.25


def _pescador():
    """Las dos cuerdas del pescador: cada una llega de lejos por su lado (-x y +x) y hace su nudo junto al origen."""
    t = np.linspace(0, 4 * math.pi, 60)
    A = np.vstack([_linea((-20, 0, 0), (0, 0, 0), 60), np.column_stack([3 * t / t[-1], np.sin(t), 0.5 - 0.5 * np.cos(t)])[1:],
                   _linea((3.2, 0.3, 0.3), (6, 0.3, 0.3), 12)])
    B = A * [-1, -1, 1] + [0, 0.4, 0]
    return np.vstack([A, B]), 0.25, np.r_[np.zeros(len(A), int), np.ones(len(B), int)]


def _ballestrinque():
    """Dos vueltas en el poste de la ficha (a lo largo de x, con el eje en zc); las puntas salen por -y y por +y."""
    from nudos.anfitrion import Poste
    from nudos.spec import cargar
    zc = Poste(cargar("ballestrinque").anfitrion).zc
    t = np.linspace(0, 3 * math.pi, 90)
    vueltas = np.column_stack([-2 + 4 * t / t[-1], -2.0 * np.cos(t), zc - 2.0 * np.sin(t)])
    return np.vstack([_linea((-2, -15, zc), (-2, -2, zc), 40)[:-1], vueltas, _linea((2, 2, zc), (2, 15, zc), 40)[1:]]), 0.25


def _presilla():
    """La presilla de alondra en el poste de la ficha (a lo largo de x, con el eje en zc): las dos patas salen por -y."""
    from nudos.anfitrion import Poste
    from nudos.spec import cargar
    zc = Poste(cargar("presilla-de-alondra").anfitrion).zc
    a = np.linspace(math.pi, 3 * math.pi, 120)
    vuelta = np.column_stack([np.linspace(1.0, -2.9, 120), 2.0 * np.cos(a), zc + 2.0 * np.sin(a)])
    return np.vstack([_linea((1, -12, zc), (1, -2, zc), 40)[:-1], vuelta, _linea((-2.9, -2, zc), (-2.9, -10, zc), 40)[1:]]), 0.25


def _apretado(slug, cuerdas=False, **kw):
    if slug in ("vuelta-de-escota", "pescador"):
        X, h, cu = (_escota if slug == "vuelta-de-escota" else _pescador)()
        return (X, h, cu) if cuerdas else (X, h)
    X, h = {"ocho-doble": _ocho_doble, "refuerzo-de-cabo": _refuerzo, "constrictor": _constrictor,
            "tensor-ajustable": _tensor, "ballestrinque": _ballestrinque, "presilla-de-alondra": _presilla}.get(
        slug, lambda: (np.column_stack([np.arange(30) * 0.2, np.zeros(30), np.zeros(30)]), 0.2))()
    return (X, h, np.zeros(len(X), int)) if cuerdas else (X, h)


@pytest.fixture
def preparado(tmp_path, monkeypatch):
    """`lugares.preparar` sin el motor, sin Blender y sin escribir mallas: las cuerdas y las copias que arma, por nombre."""
    cuerdas, copias = {}, {}

    def malla_cuerda(nombre, P, carpeta, grosor=1.0, estilo="real-claro", remates=2, **kw):
        cuerdas[nombre] = SimpleNamespace(P=np.asarray(P, float), grosor=grosor, estilo=estilo, remates=remates)
        return {"nombre": nombre, "malla": "", "estilo": estilo}

    def copia(nombre, X, h, carpeta, estilo, M, remates=True):
        copias[nombre] = SimpleNamespace(X=np.asarray(X, float), M=np.asarray(M, float), remates=remates)
        return {"nombre": nombre, "tipo": "copias", "malla": "", "estilo": estilo,
                "matrices": np.asarray(M, float).reshape(-1, 4, 4).tolist()}

    monkeypatch.setattr(U, "apretado", _apretado)
    monkeypatch.setattr(U, "aspecto_de", lambda l: {})
    monkeypatch.setattr(U, "malla_cuerda", malla_cuerda)
    monkeypatch.setattr(U, "_tensor_comedor", lambda l, aviso=print: SimpleNamespace(
        cuerda=lambda: np.array([[300.0, 0.0, 236.0], [310.0, 0.0, 236.0]])))
    monkeypatch.setattr(L, "_copia", copia)
    monkeypatch.setattr(recursos, "registro", lambda: {})

    def preparar(clave):
        l = L.lugar(clave)
        return l, L.preparar(l, tmp_path / clave, aviso=lambda *_: None), cuerdas, copias
    return preparar


def _rigida(M, escala=1.0):
    R = np.asarray(M, float)[:3, :3] / escala
    assert np.allclose(R @ R.T, np.eye(3), atol=1e-9)
    assert np.linalg.det(R) == pytest.approx(1.0)


def _distancia_a_segmento(p, a, b):
    p, a, b = (np.asarray(v, float) for v in (p, a, b))
    t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0.0, 1.0)
    return float(np.linalg.norm(p - a - t * (b - a)))


def _entre_segmentos(a, b, c, d, n=400):
    P = np.linspace(np.asarray(a, float), np.asarray(b, float), n)
    return min(_distancia_a_segmento(p, c, d) for p in P)


def _caja_en_planta(o):
    """Las cuatro esquinas de la caja de un modelo en planta, ya girado y en su lugar."""
    (x0, x1), (y0, y1), _ = L.CAJAS[o.datos["modelo"]]
    g = math.radians(o.datos["giro"])
    R = np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]])
    return np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]) @ R.T + o.datos["en"][:2]


def _fuera_de_la_caja(p, E):
    """Lo que hay de p a la caja E (sus esquinas en orden): 0 si cae adentro."""
    p = np.asarray(p, float)[:2]
    lados = [(E[k], E[(k + 1) % 4]) for k in range(4)]
    adentro = all((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0 for a, b in lados)
    return 0.0 if adentro else min(_distancia_a_segmento(p, a, b) for a, b in lados)


# --------------------------------------------------------------------------
# Lo de los pilotos no cambia
# --------------------------------------------------------------------------
def test_los_lugares_de_t19_salen_de_los_de_los_pilotos(lugares):
    for clave, l in lugares.items():
        if clave not in U.LUGARES:       # la tienda es nueva: no tiene piloto
            continue
        piloto = U.lugar(clave)
        nombres = [o.nombre for o in l.objetos]
        # Lo del piloto, en su orden y al principio: así cada palo conserva su escaneado (render/blender/utileria.py).
        assert nombres[:len(piloto.objetos)] == [o.nombre for o in piloto.objetos]
        assert len(nombres) > len(piloto.objetos) and len(nombres) == len(set(nombres))
        assert all(o.tipo in L.TIPOS for o in l.objetos)
        assert all(len(f) == 3 for f in l.focos.values()) and set(piloto.focos) < set(l.focos)
        assert l.tomas and all(t.nombre.startswith("lugares-") for t in l.tomas)
    # Armar los de T19 no les agrega nada a los de los pilotos.
    assert [o.nombre for o in U.lugar("comedor").objetos] == ["arbol-a", "arbol-b", "arbol-c", "poste"]
    assert not U.lugar("cocina").copias[1:]


def test_lugares_no_entra_en_la_huella_de_los_pilotos():
    for codigo in (armado.CODIGO_PRACTICA, video.CODIGO_PRACTICA, video.CODIGO_TOLDO):
        assert "nudos/lugares.py" not in codigo and "render/blender/lugares.py" not in codigo
    assert U.LUGARES["comedor"] is U.comedor and U.LUGARES["cocina"] is U.cocina


# --------------------------------------------------------------------------
# El comedor
# --------------------------------------------------------------------------
def test_la_mesa_del_comedor_va_bajo_el_toldo_con_sus_amarres(lugares):
    l = lugares["comedor"]
    _, slug, _, matrices = l.copias[-1]
    assert slug == "amarre-cuadrado" and len(matrices) == 8
    for M in matrices:
        _rigida(M)
    patas = [l.objeto(f"pata-{k}").datos for k in range(1, 5)]
    assert [p["a"][:2] for p in patas] == [[-56.0, -38.0], [56.0, -38.0], [-56.0, 38.0], [56.0, 38.0]]
    # Más chica y baja que la de la cocina, y entera bajo la cumbrera.
    assert max(p["b"][2] for p in patas) < U.lugar("cocina").objeto("pata-1").datos["b"][2]
    zc = l.lona["cumbrera"]["z"]
    for o in l.objetos:
        if o.tipo == "palo" and o.nombre != "estaca":
            assert max(o.datos["a"][2], o.datos["b"][2]) < zc - 100
    tablero = l.objeto("tablero-1").datos
    for k in (1, 2, 3):
        assert l.objeto(f"taza-{k}").datos["en"][2] == pytest.approx(tablero["a"][2] + tablero["r"])


def test_el_farol_cuelga_del_mosqueton_sobre_la_mesa(lugares):
    l = lugares["comedor"]
    m, f = l.objeto("mosqueton"), l.objeto("farol")
    P = np.asarray(m.datos["puntos"])
    asa = np.asarray(f.datos["asa"])
    abajo = P[np.argmin(P[:, 2])]
    # El asa toca la barra por dentro, por debajo de ella, y va de través al mosquetón.
    assert np.linalg.norm(asa - abajo) == pytest.approx(L.MOSQ_R + L.FAROL_ALAMBRE, abs=1e-6)
    assert (f.datos["giro"] - m.datos["giro"]) % 180 == pytest.approx(90.0)
    # El mosquetón mide 10 × 6 cm por fuera.
    assert np.ptp(P[:, 2]) + 2 * L.MOSQ_R == pytest.approx(L.MOSQ_ALTO)
    assert np.ptp(P[:, 0]) + 2 * L.MOSQ_R == pytest.approx(L.MOSQ_ANCHO)
    # Sobre el medio de la mesa, a más de 10 cm del tablero, y el ocho doble cerca de 1,2 m.
    tablero = l.objeto("tablero-1").datos
    assert f.datos["pie"] - (tablero["a"][2] + tablero["r"]) > 12.5
    assert np.hypot(asa[0], asa[1]) < 1e-9
    assert abs(l.focos["ocho-doble"][2] - 1.2 * U.M) < 0.15 * U.M
    for o in (m, f):
        assert o.choque.metal and len(o.choque.solido().F) > 0


def test_el_ocho_doble_cuelga_el_mosqueton_de_su_gaza(preparado):
    l, datos, cuerdas, _ = preparado("comedor")
    c = cuerdas["farol"]
    p = next(d for n, s, d in l.nudos if s == "ocho-doble")
    gaza = np.asarray(p["gaza"])
    # La gaza de la copia pasa justo debajo de la barra de arriba del mosquetón.
    assert np.linalg.norm(c.P - gaza, axis=1).min() < 1e-6
    tope = np.asarray(l.objeto("mosqueton").datos["puntos"][0])
    assert np.linalg.norm(tope - gaza) == pytest.approx(0.5 + L.MOSQ_R)
    # El cordel empieza con vuelta y media a la cumbrera, que nunca sube a la lona, y baja hasta el nudo.
    C = next(x for x in l.cuerdas if x.nombre == "cumbrera").puntos
    cerca = np.abs(C[:, 0]) < 50
    z0 = np.interp(0.0, C[cerca, 0][np.argsort(C[cerca, 0])], C[cerca, 2][np.argsort(C[cerca, 0])])
    vuelta = c.P[:40]
    assert np.allclose(np.hypot(vuelta[:, 1], vuelta[:, 2] - z0), L.VUELTA_CORDEL, atol=0.02)
    assert c.P[:, 2].max() <= l.lona["cumbrera"]["z"] + l.lona["cumbrera"]["r"] - 0.5
    assert c.grosor == 1.0 and c.remates == 2


def test_la_vuelta_de_escota_une_la_gruesa_y_el_cordel(preparado):
    l, datos, cuerdas, _ = preparado("comedor")
    assert "viento-arbol" not in {m["nombre"] for m in datos["cuerdas"]}
    assert "viento-poste" in {m["nombre"] for m in datos["cuerdas"]}
    g, d = cuerdas["escota-gruesa"], cuerdas["escota-cordel"]
    assert (g.grosor, d.grosor) == (1.5, 1.0)
    ojal3 = next(o for o in datos["objetos"] if o["nombre"] == "ojal-3")
    assert np.allclose(g.P[0], ojal3["pos"])
    # El cordel termina con su vuelta al árbol C, pegado a su corteza.
    o = l.objeto("arbol-c").datos
    fin = d.P[-60:]
    ex, ey = U.Tronco(o).eje(fin[:, 2])
    assert np.all(np.abs(np.hypot(fin[:, 0] - ex, fin[:, 1] - ey) - o["r"]) < 3.0)
    # Las dos se juntan en la unión, a medio camino, y nada cuelga hasta la tierra.
    union = np.asarray(l.focos["vuelta-de-escota"])
    for c in (g, d):
        assert np.linalg.norm(c.P - union, axis=1).min() < L.ESCOTA_ENTRA + 1
        assert c.P[:, 2].min() > 60


def test_la_cuerda_de_algodon_pasa_por_el_ojal_con_el_refuerzo_en_la_punta(preparado):
    l, datos, cuerdas, copias = preparado("comedor")
    c = cuerdas["algodon"]
    assert c.grosor == L.ALGODON and c.remates == 1
    G = np.asarray(next(o for o in datos["objetos"] if o["nombre"] == f"ojal-{L.OJAL_ALGODON}")["pos"])
    # Pasa por adentro del ojal (16 mm), empieza en la punta, colgada bajo el ojal, y termina en la estaca.
    assert np.linalg.norm(c.P - G, axis=1).min() < (U.OJAL_R - U.OJAL_TUBO) - L.ALGODON / 2
    punta = c.P[0]
    assert punta[2] < G[2] - 10
    e = l.objeto("estaca").datos
    assert _distancia_a_segmento(c.P[-1], e["a"], e["b"]) < e["r"] + L.ALGODON
    # Los últimos 8 d van derechos hacia abajo, y la copia del refuerzo, a la escala de su cabo, en la punta.
    s_ = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(c.P, axis=0), axis=1))])
    assert np.allclose(c.P[s_ < 7.9, :2], punta[:2], atol=1e-6)
    r = copias["algodon-refuerzo"]
    s = L.ALGODON / 2 / 3.0
    _rigida(r.M, s)
    assert np.allclose(r.M[:3, :3] @ [0, 0, 4.0] + r.M[:3, 3], punta)
    assert np.allclose(r.M[:3, :3] @ [1, 0, 0] / s, [0, 0, -1], atol=1e-6)
    # El foco y la toma de cerca van a la punta del toldo relajado, no a la del toldo de las esquinas.
    assert np.allclose(l.focos["refuerzo-de-cabo"], punta)
    t = next(t for t in l.tomas if t.nombre == "lugares-comedor-algodon")
    assert np.allclose(t.cerca["mira"], (G + punta) / 2)


# --------------------------------------------------------------------------
# La cocina
# --------------------------------------------------------------------------
def test_las_diagonales_se_cruzan_como_los_palos_de_la_ficha(lugares):
    from nudos.anfitrion import Cruz
    from nudos.spec import cargar
    l = lugares["cocina"]
    cruz = Cruz(cargar("amarre-diagonal").anfitrion)
    d1, d2 = (l.objeto(f"diagonal-{k}").datos for k in (1, 2))
    u1, u2 = (U._unitario(np.subtract(d["b"], d["a"])) for d in (d1, d2))
    assert abs(u1 @ u2) < 1e-9 and d1["r"] == d2["r"] == cruz.radio
    # Una sobre la otra, a 2 r entre los ejes, y la primera toca las patas 1 y 3 por dentro.
    n = np.cross(u1, u2)
    assert abs(np.subtract(d2["a"], d1["a"]) @ n) / np.linalg.norm(n) == pytest.approx(cruz.zt - cruz.zb)
    pata = l.objeto("pata-1").datos
    assert d1["a"][0] - pata["a"][0] == pytest.approx(pata["r"] + cruz.radio)
    # La copia lleva los palos de la ficha a las diagonales, sin espejo.
    M = np.asarray(next(p for n, s, p in l.nudos if s == "amarre-diagonal")["matriz"])
    _rigida(M)
    for x in (-10.0, 10.0):
        abajo = M[:3, :3] @ [0, x, cruz.zb] + M[:3, 3]
        arriba = M[:3, :3] @ [x, 0, cruz.zt] + M[:3, 3]
        assert _distancia_a_segmento(abajo, d1["a"], d1["b"]) < 1e-9
        assert _distancia_a_segmento(arriba, d2["a"], d2["b"]) < 1e-9
    # Sin tocar los travesaños ni el tablero.
    for o in l.objetos:
        if o.tipo == "palo" and o.nombre.startswith(("travesano", "tablero")):
            for d in (d1, d2):
                assert _entre_segmentos(d["a"], d["b"], o.datos["a"], o.datos["b"]) > d["r"] + o.datos["r"]


def test_el_balde_y_el_saco_van_en_la_tierra_sin_tocar_nada(lugares):
    from nudos.anfitrion import Poste
    from nudos.spec import cargar
    l = lugares["cocina"]
    b, asa, s = l.objeto("balde"), l.objeto("balde-asa"), l.objeto("saco")
    for o, r in ((b, 18.2), (s, 12.6)):
        x, y, z = o.datos["en"]
        assert z <= 0
        for n in ("poste-repisa-1", "poste-repisa-2"):
            p = l.objeto(n).datos
            assert math.hypot(x - p["en"][0], y - p["en"][1]) > r + p["r"]
    assert math.dist(b.datos["en"][:2], s.datos["en"][:2]) > 18.2 + 12.6
    # El asa cae por fuera del balde, sin entrar en él.
    o = np.asarray(b.datos["en"])
    for q in np.asarray(asa.datos["puntos"]):
        z = q[2] - o[2]
        if z < 32.8:
            assert math.hypot(q[0] - o[0], q[1] - o[1]) > L._radio_balde(z) + L.ASA_R
    assert asa.choque.metal and b.choque.tipo == "revolucion"
    # La boca del saco es del radio del poste de la ficha del constrictor: ahí va su copia.
    assert s.choque.datos["radio"] == Poste(cargar("constrictor").anfitrion).radio
    assert len(s.choque.solido().F) > 0


def test_el_constrictor_rodea_la_boca_del_saco_mirando_al_sol(lugares):
    from nudos.anfitrion import Poste
    from nudos.spec import cargar
    l = lugares["cocina"]
    p = next(d for n, s, d in l.nudos if s == "constrictor")
    M = np.asarray(p["matriz"])
    _rigida(M)
    zc = Poste(cargar("constrictor").anfitrion).zc
    boca = np.asarray(l.focos["constrictor"])
    for x in (-3.0, 0.0, 3.0):
        assert np.allclose(M[:3, :3] @ [x, 0, zc] + M[:3, 3], boca + [0, 0, x])
    sol = U.sol_en_planta(l)
    assert np.allclose((M[:3, :3] @ [0, -1, 0])[:2], sol)


def test_los_modelos_se_apoyan_donde_van_sin_tocar_nada(lugares):
    comedor, cocina = lugares["comedor"], lugares["cocina"]
    termo, tabla, bidon = comedor.objeto("termo"), cocina.objeto("tabla-de-picar"), cocina.objeto("bidon")
    assert comedor.objeto("farol").datos["modelo"] == L.LANTERN
    for o in (termo, tabla, bidon):
        assert o.choque is None
    for clave in L.CAJAS:
        assert clave in recursos.registro()
    # El termo y la tabla, en el tablero de su mesa y adentro de él, lejos de lo que ya está encima (las asas de las
    # ollas salen hasta un tercio de su radio).
    for l, o, encima in ((comedor, termo, ("taza-1", "taza-2", "taza-3")),
                         (cocina, tabla, ("olla-1", "olla-2", "olla-4", "taza-1"))):
        tablas = [x.datos for x in l.objetos if x.nombre.startswith("tablero-")]
        assert o.datos["en"][2] == pytest.approx(tablas[0]["a"][2] + tablas[0]["r"])
        E = _caja_en_planta(o)
        assert E[:, 0].min() > min(t["a"][0] for t in tablas) and E[:, 0].max() < max(t["a"][0] for t in tablas)
        assert E[:, 1].min() > tablas[0]["a"][1] and E[:, 1].max() < tablas[0]["b"][1]
        for n in encima:
            x = l.objeto(n).datos
            assert _fuera_de_la_caja(x["en"], E) > (x["r"] * 1.35 if x["r"] > 5 else x["r"] + 5.0)
    # El bidón, en la tierra junto al balde, sin tocarlo, ni al saco ni a los postes de la repisa.
    assert bidon.datos["en"][2] <= 0
    E = _caja_en_planta(bidon)
    for n in ("balde", "saco", "poste-repisa-1", "poste-repisa-2"):
        x = cocina.objeto(n).datos
        r = {"balde": 18.2, "saco": 12.6 * 1.1}.get(n) or x["r"]
        assert _fuera_de_la_caja(x["en"], E) > r


def test_las_copias_de_la_cocina_se_ponen_al_prepararla(preparado):
    l, datos, _, copias = preparado("cocina")
    assert {"diagonal", "constrictor"} <= set(copias)
    # El firme largo del constrictor se recorta; las vueltas, no.
    X, _ = _constrictor()
    c = copias["constrictor"].X
    assert len(c) < len(X) and np.linalg.norm(c - [0, 0, 2.5], axis=1).max() < 9.0 + 0.3
    assert np.allclose(copias["diagonal"].M, next(p for n, s, p in l.nudos if s == "amarre-diagonal")["matriz"])
    nombres = {o["nombre"] for o in datos["objetos"]}
    assert {"balde", "balde-asa", "saco", "diagonal-1", "diagonal-2", "tabla-de-picar", "bidon"} <= nombres


# --------------------------------------------------------------------------
# La tienda
# --------------------------------------------------------------------------
VIENTOS = {**{f"viento-alero-{k}": (f"anilla-alero-{k}", f"estaca-{k}") for k in (1, 3, 4, 5, 6)},
           "viento-palo-adelante": ("anilla-palo-adelante", "estaca-adelante")}


def test_la_lona_de_la_tienda_con_su_piso_y_la_puerta_recogida():
    m = L.malla_tienda()
    V, F = m["V"], m["F"]
    assert F.min() == 0 and F.max() == len(V) - 1 and len(m["uv"]) == len(V) and len(m["material"]) == len(F)
    assert V[:, 2].min() == pytest.approx(0.0) and V[:, 2].max() == pytest.approx(L.TIENDA_H)
    assert np.abs(V[:, 0]).max() == pytest.approx(L.TIENDA_L / 2)
    # El techo sale de las paredes hasta el alero, donde se cosen las cintas.
    assert np.abs(V[:, 1]).max() == pytest.approx(np.abs(L.alero(0.0, 1)[0, 1]))
    # El piso, cosido abajo y de pared a pared.
    piso = V[F[m["material"] == 1]].reshape(-1, 3)
    assert np.allclose(piso[:, 2], 0.4) and np.abs(piso[:, 1]).max() == pytest.approx(L.TIENDA_A / 2)
    # Nada de lona en la boca de la puerta.
    c = V[F].mean(axis=1)
    adelante = np.abs(c[:, 0] - L.TIENDA_L / 2) < 1e-6
    assert adelante.sum() > 100
    assert not np.any(adelante & (np.abs(c[:, 1]) < L._boca(c[:, 2]) - 0.5) & (c[:, 2] < L.PUERTA[1] - 1))
    # Las dos hojas, enrolladas afuera, a los lados de la boca, con dos amarras cada una.
    for R in m["rollos"]:
        assert (R[:, 0] > L.TIENDA_L / 2).all()
        assert np.abs(np.abs(R[:, 1]) - L._boca(R[:, 2]) - 0.8 * L.ROLLO_R).max() < 1e-9
    assert len(m["amarras"]) == 2 * len(L.AMARRAS)


def test_la_tienda_sus_palos_sus_anillas_y_sus_estacas(lugares):
    l = lugares["tienda"]
    nombres = [o.nombre for o in l.objetos]
    assert len(nombres) == len(set(nombres)) and all(o.tipo in L.TIPOS for o in l.objetos)
    assert set(l.focos) == {"ballestrinque", "cabeza-de-turco", "rizo", "pescador", "media-llave-y-dos-cotes",
                            "nudo-de-liberacion-rapida", "tensor-ajustable", "presilla-de-alondra"}
    assert all(len(f) == 3 for f in l.focos.values())
    assert len(l.tomas) == 8 and all(t.nombre.startswith("lugares-tienda") for t in l.tomas)
    # Los dos palos, parados adentro, salen por encima de la cumbrera.
    for n in ("palo-adelante", "palo-atras"):
        a, b = (np.asarray(l.objeto(n).datos[k], float) for k in "ab")
        assert np.allclose(a[:2], b[:2]) and a[2] == 0 and b[2] > L.TIENDA_H
        assert abs(a[0]) + L.PALO_TIENDA_R < L.TIENDA_L / 2
    # Ocho anillas, cada una en la punta de su cinta, acostadas como ella; las de los aleros, cosidas en su borde.
    anillas = {o.nombre: o.datos for o in l.objetos if o.tipo == "anilla"}
    assert len(anillas) == 8
    for nombre, d in anillas.items():
        c, w, n = (np.asarray(d[k], float) for k in ("centro", "tira", "normal"))
        D = np.asarray(d["cinta"]["desde"], float)
        assert np.linalg.norm(c - D - (L.CINTA[1] + L.ANILLA_R) * w) < 1e-9
        assert abs(n @ w) < 1e-9 and n[2] > 0.5 and np.linalg.norm(n) == pytest.approx(1.0)
        if "alero" in nombre:
            assert np.allclose(D, L.alero(D[0], np.sign(D[1]))[0])
    # Las estacas: clavadas, inclinadas a lo más ESTACA_INCLINA; las de los vientos, hacia afuera de su anilla.
    estacas = {o.nombre: o.datos for o in l.objetos if o.tipo == "estaca"}
    assert len(estacas) == 7 + 8
    for e in estacas.values():
        a, b, pie = (np.asarray(e[k], float) for k in ("a", "b", "pie"))
        eje = (b - a) / np.linalg.norm(b - a)
        assert pie[2] == 0 and a[2] < 0 < b[2] and _distancia_a_segmento(pie, a, b) < 1e-9
        assert math.degrees(math.acos(eje[2])) <= L.ESTACA_INCLINA + 1e-9
    for an, es in VIENTOS.values():
        e = estacas[es]
        lejos = np.asarray(e["pie"]) - np.asarray(anillas[an]["centro"])
        assert lejos[:2] @ np.subtract(e["b"], e["a"])[:2] > 0
        assert np.linalg.norm(lejos[:2]) > 0.9 * L.VIENTO_ESTACA
    # Las del perímetro, paradas a 2,5 m de la tienda.
    for k in range(1, 9):
        e = estacas[f"perimetro-{k}"]
        x, y, _ = e["pie"]
        assert e["a"][:2] == e["b"][:2]
        assert max(abs(x) - L.TIENDA_L / 2, abs(y) - L.TIENDA_A / 2) == pytest.approx(L.PERIMETRO)


def test_el_viento_pasa_por_su_anilla_sin_entrar_en_el_alambre(lugares):
    d = lugares["tienda"].objeto("anilla-alero-1").datos
    c, w, n = (np.asarray(d[k], float) for k in ("centro", "tira", "normal"))
    S = L.seno_en_la_anilla(d)
    th = np.linspace(0, 2 * math.pi, 400)
    alambre = c + L.ANILLA_R * (np.cos(th)[:, None] * w + np.sin(th)[:, None] * np.cross(n, w))
    # La cuerda, de 1 d, rodea el alambre sin entrar en él...
    assert np.linalg.norm(S[:, None] - alambre[None], axis=-1).min() >= L.ANILLA_ALAMBRE + 0.5 - 1e-6
    # ...pasando por adentro de la anilla, y sus dos puntas quedan del lado del viento.
    en_el_plano = np.abs((S - c) @ n) < 0.1
    assert np.any(en_el_plano & (np.linalg.norm(S - c, axis=1) < L.ANILLA_R - L.ANILLA_ALAMBRE))
    assert ((S[[0, -1]] - c) @ w > L.ANILLA_R).all()
    assert np.linalg.norm(np.diff(S, axis=0), axis=1).max() < 0.5


def test_los_vientos_de_la_tienda_se_ponen_al_prepararla(preparado):
    l, datos, cuerdas, _ = preparado("tienda")
    vientos = {n for n in cuerdas if n.startswith("viento-")}
    assert vientos == set(VIENTOS) | {"viento-palo-atras", "viento-alero-2-a", "viento-alero-2-b"}
    for n in vientos:
        assert cuerdas[n].estilo == L.TIENDA_ESTILO and cuerdas[n].remates == 2
        assert np.linalg.norm(np.diff(cuerdas[n].P, axis=0), axis=1).max() < 3.0
    # Cada uno sale de su anilla y termina en la copia del tensor, con la gaza alrededor de su estaca.
    for v, (an, es) in VIENTOS.items():
        P = cuerdas[v].P
        e = l.objeto(es).datos
        assert np.linalg.norm(P[0] - l.objeto(an).datos["centro"]) < L.ANILLA_R + L.SENO + 1
        assert np.linalg.norm(P[-1][:2] - np.asarray(e["pie"])[:2]) < 12
        assert e["r"] < min(_distancia_a_segmento(p, e["a"], e["b"]) for p in P) < e["r"] + 2.0
    # El roto: sus dos partes se juntan en la copia del pescador, entre la anilla y la estaca.
    K = np.asarray(l.focos["pescador"])
    a_, b_ = cuerdas["viento-alero-2-a"].P, cuerdas["viento-alero-2-b"].P
    an, es = l.objeto("anilla-alero-2").datos, l.objeto("estaca-2").datos
    assert np.linalg.norm(a_[-1] - K) < 8 and np.linalg.norm(b_[0] - K) < 8
    assert np.linalg.norm(a_[0] - an["centro"]) < L.ANILLA_R + L.SENO + 1
    assert np.linalg.norm(b_[-1][:2] - np.asarray(es["pie"])[:2]) < 12
    assert _distancia_a_segmento(K, an["centro"], es["pie"]) < 6      # el tensor va al pie de la estaca
    # El de atrás del palo le da una vuelta al árbol a 1 m.
    o = l.objeto("arbol").datos
    cx, cy = (float(v) for v in U.Tronco(o).eje(L.ARBOL_NUDO))
    fin = cuerdas["viento-palo-atras"].P[-40:]
    assert np.abs(fin[:, 2] - L.ARBOL_NUDO).max() < 6
    assert 0.5 * o["r"] < np.hypot(fin[:, 0] - cx, fin[:, 1] - cy).max() < 1.5 * o["r"] + 2
    # La lona va a su archivo, para Blender.
    t = next(o for o in datos["objetos"] if o["tipo"] == "tienda")
    assert set(np.load(t["malla"]).files) >= {"vertices", "caras", "uv", "material", "rollos", "rollo_r", "amarras"}


def test_la_linterna_cuelga_bajo_el_cordon_apoyada_en_el_palo(lugares):
    l = lugares["tienda"]
    o = l.objeto("linterna")
    d = o.datos
    assert d["modelo"] == L.LINTERNA and L.LINTERNA in recursos.registro() and o.choque is None
    R = L._giro_de_modelo(d["giro"], d["inclina"])
    assert np.allclose(R @ R.T, np.eye(3)) and np.linalg.det(R) == pytest.approx(1.0)
    en = np.asarray(d["en"])
    # Su masa queda bajo donde la toma el cordón, que pasa por debajo de la barra del asa, con el foco hacia abajo.
    masa = R @ L.LINTERNA_MASA + en
    ax, az, zb = L.LINTERNA_BARRA
    arriba = R @ [0.0, L.LINTERNA_CUELGA, zb + az] + en
    assert np.allclose(masa[:2], arriba[:2], atol=1e-9) and masa[2] < arriba[2]
    assert (R @ [0.0, -1.0, 0.0])[2] < 0
    W = L.cordon_bajo_la_barra(d)
    centro = R @ [0.0, L.LINTERNA_CUELGA, zb] + en
    assert np.linalg.norm(W - centro, axis=1).min() == pytest.approx(az + 0.5)
    assert W[len(W) // 2, 2] < centro[2] - az
    # Cuelga CORDON_CAE bajo la presilla y se apoya en el palo de la entrada, sin entrar en él.
    assert centro[2] == pytest.approx(L.PRESILLA_ALTO - L.CORDON_CAE)
    palo = l.objeto("palo-adelante").datos
    caja = np.array([[x, y, z] for x in L.LINTERNA_CAJA[0] for y in L.LINTERNA_CAJA[1] for z in L.LINTERNA_CAJA[2]])
    assert (caja @ R.T + en)[:, 0].min() - (palo["a"][0] + palo["r"]) == pytest.approx(0.3)


def test_la_presilla_de_alondra_cuelga_la_linterna_del_palo(preparado):
    l, _, cuerdas, _ = preparado("tienda")
    c = cuerdas["presilla"]
    assert c.remates == 0 and c.estilo == L.CORDON_ESTILO
    P = c.P
    # Un anillo cerrado, sin saltos, que rodea el palo a la altura de la presilla sin entrar en él.
    assert np.linalg.norm(P[0] - P[-1]) < 1e-9 and np.linalg.norm(np.diff(P, axis=0), axis=1).max() < 1.0
    palo = l.objeto("palo-adelante").datos
    lejos = np.hypot(P[:, 0] - palo["a"][0], P[:, 1] - palo["a"][1])
    assert lejos.min() >= palo["r"] + 0.5 - 1e-6
    assert np.abs(P[lejos < palo["r"] + 1.0, 2] - L.PRESILLA_ALTO).max() < 6
    # Y pasa por debajo de la barra del asa de la linterna.
    for w in L.cordon_bajo_la_barra(l.objeto("linterna").datos):
        assert np.linalg.norm(P - w, axis=1).min() < 1e-9
    assert np.linalg.norm(np.asarray(l.focos["presilla-de-alondra"])[:2] - palo["a"][:2]) < 3


def test_el_perimetro_lleva_el_ballestrinque_en_cada_estaca(preparado):
    from nudos.anfitrion import Poste
    from nudos.spec import cargar
    l, _, cuerdas, copias = preparado("tienda")
    zc = Poste(cargar("ballestrinque").anfitrion).zc
    cp = copias["perimetro-nudos"]
    assert cp.M.shape == (8, 4, 4) and not cp.remates
    X, _ = _ballestrinque()
    pie = lambda k: np.asarray(l.objeto(f"perimetro-{(k - 1) % 8 + 1}").datos["pie"], float)   # noqa: E731
    cos = lambda u, v: u[:2] @ v[:2] / np.linalg.norm(u[:2]) / np.linalg.norm(v[:2])          # noqa: E731
    for k, M in enumerate(cp.M, 1):
        _rigida(M)
        # El poste de la ficha (su x) es la estaca, parada, con el nudo a 40 cm.
        assert np.allclose(M[:3, 0], [0, 0, 1])
        assert np.allclose(M @ [0, 0, zc, 1], [*pie(k)[:2], L.PERIMETRO_ALTO, 1])
        # Sus dos puntas salen hacia las estacas de al lado.
        Y = X @ M[:3, :3].T + M[:3, 3]
        sale, vecinos = (Y[0] - Y[6], Y[-1] - Y[-7]), (pie(k - 1) - pie(k), pie(k + 1) - pie(k))
        assert max(min(cos(sale[0], vecinos[0]), cos(sale[1], vecinos[1])),
                   min(cos(sale[0], vecinos[1]), cos(sale[1], vecinos[0]))) > 0.6
    # La cuerda va de copia en copia, cerrada, colgando un poco.
    for k in range(1, 9):
        c = cuerdas[f"perimetro-{k}"]
        assert c.remates == 0 and c.estilo == L.PERIMETRO_ESTILO
        assert np.linalg.norm(c.P[0][:2] - pie(k)[:2]) < 20 and np.linalg.norm(c.P[-1][:2] - pie(k + 1)[:2]) < 20
        assert c.P[len(c.P) // 2, 2] < L.PERIMETRO_ALTO


def test_la_tienda_trae_sus_escenas_sin_tocar_las_tablas(lugares):
    import json
    from nudos import escenas as E, pasto as P
    l = lugares["tienda"]
    e = L.escenas_de(l)
    json.dumps(e)
    assert set(e["formas"]) == {"MIRAN", "FINOS", "ARBUSTOS"} and set(e["donde"]) == {"TAPADO"}
    assert len(e["formas"]["MIRAN"]) == len(l.tomas)
    for t, m in zip(l.tomas, e["formas"]["MIRAN"]):
        assert m[:3] == pytest.approx(U.camara_de(l, t)["pos"]) and 0 < m[4] < 90
    # Lo que tapa la tienda: su planta, en contra de las agujas del reloj, como las de nudos/pasto.py.
    (Q,) = e["donde"]["TAPADO"]
    assert sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1])) / 2 == pytest.approx(L.TIENDA_L * L.TIENDA_A)
    # Las tablas de los pilotos no cambian: se llenan en Blender, desde el lote.
    assert all("tienda" not in T for T in (E.MIRAN, E.FINOS, E.ARBUSTOS, P.TAPADO))
    assert L.escenas_de(lugares["comedor"]) == {} == L.escenas_de(lugares["cocina"])


# --------------------------------------------------------------------------
# Las piezas
# --------------------------------------------------------------------------
def test_el_giro_nunca_es_un_espejo():
    rng = np.random.default_rng(3)
    for _ in range(20):
        q = rng.normal(size=4)
        q /= np.linalg.norm(q)
        w, x, y, z = q
        R0 = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                       [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                       [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
        A = rng.normal(size=(3, 3))
        assert np.allclose(L.giro_que_lleva(A, A @ R0.T), R0, atol=1e-9)
        # Aunque lo que se pide sea un espejo, sale un giro.
        assert np.linalg.det(L.giro_que_lleva(A, -A)) == pytest.approx(1.0)


def test_una_copia_lleva_una_matriz_o_varias(tmp_path, monkeypatch):
    from nudos import blender as B
    monkeypatch.setattr(B, "guardar_trenza", lambda m, ruta: None)
    X, h = _ocho_doble()
    M = np.eye(4)
    for dada, cuantas in ((M, 1), (M.tolist(), 1), ([M, 2 * M], 2), (np.stack([M, M, M]), 3)):
        o = L._copia("c", X, h, tmp_path, "real", dada)
        assert np.asarray(o["matrices"]).shape == (cuantas, 4, 4)


def test_el_nucleo_y_el_recorte_de_una_copia():
    X, _ = _ocho_doble()
    c = L.nucleo(X)
    assert np.linalg.norm(c[:2]) < 1.0
    i = L.entra(X, c, L.OCHO_ENTRA)
    assert 0 < i < 80 and np.linalg.norm(X[i] - c) < L.OCHO_ENTRA <= np.linalg.norm(X[i - 1] - c)
    Y = L.recortar(X, c, 6.0)
    assert np.linalg.norm(Y - c, axis=1)[[0, -1]].max() < 6.0
    assert len(Y) < len(X)


@pytest.fixture
def con_blender():
    try:
        blender.ejecutable()
    except blender.BlenderError as e:
        pytest.skip(str(e))


def test_blender_arma_los_lugares_de_t19(con_blender, tmp_path, monkeypatch):
    from nudos.recursos import RecursoError
    monkeypatch.setattr(L, "pagina", lambda lugares, destino, rapido=False: destino / "prueba.pdf")
    monkeypatch.setattr(U, "apretado", _apretado)
    monkeypatch.setattr(U, "_tensor_comedor", lambda l, aviso=print: SimpleNamespace(
        cuerda=lambda: np.array([[300.0, 0.0, 236.0], [310.0, 0.0, 236.0]])))
    try:
        L.prueba(L.CLAVES, destino=tmp_path, rapido=True, aviso=lambda *_: None)
    except RecursoError as e:
        pytest.skip(str(e))
    for clave in L.CLAVES:
        for t in L.lugar(clave).tomas:
            assert (tmp_path / f"{t.nombre}.png").stat().st_size > 20_000
    # Blender usó los objetos nuevos, y nudos/utileria.py volvió a llamar al suyo.
    log = (tmp_path / "blender.log").read_text(encoding="utf-8")
    assert all(f"tierra y utilería de {clave}" in log for clave in L.CLAVES)
    assert U.RENDER_UTILERIA.name == "utileria.py"
