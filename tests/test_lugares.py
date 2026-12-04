"""Los lugares de T19 (nudos/lugares.py): el comedor y la cocina de los pilotos con lo de las escenas de los demás
nudos, sin tocar lo de los pilotos; las copias de los nudos en su lugar y, con Blender, los dos lugares armados."""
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


def _apretado(slug, cuerdas=False, **kw):
    if slug == "vuelta-de-escota":
        X, h, cu = _escota()
        return (X, h, cu) if cuerdas else (X, h)
    X, h = {"ocho-doble": _ocho_doble, "refuerzo-de-cabo": _refuerzo, "constrictor": _constrictor}.get(
        slug, lambda: (np.column_stack([np.arange(30) * 0.2, np.zeros(30), np.zeros(30)]), 0.2))()
    return (X, h, np.zeros(len(X), int)) if cuerdas else (X, h)


@pytest.fixture
def preparado(tmp_path, monkeypatch):
    """`lugares.preparar` sin el motor, sin Blender y sin escribir mallas: las cuerdas y las copias que arma, por nombre."""
    cuerdas, copias = {}, {}

    def malla_cuerda(nombre, P, carpeta, grosor=1.0, estilo="real-claro", remates=2, **kw):
        cuerdas[nombre] = SimpleNamespace(P=np.asarray(P, float), grosor=grosor, estilo=estilo, remates=remates)
        return {"nombre": nombre, "malla": "", "estilo": estilo}

    def copia(nombre, X, h, carpeta, estilo, M):
        copias[nombre] = SimpleNamespace(X=np.asarray(X, float), M=np.asarray(M, float))
        return {"nombre": nombre, "tipo": "copias", "malla": "", "estilo": estilo, "matrices": [np.asarray(M).tolist()]}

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
    assert "tierra y utilería de comedor" in log and "tierra y utilería de cocina" in log
    assert U.RENDER_UTILERIA.name == "utileria.py"
