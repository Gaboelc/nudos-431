"""La utilería de «En la práctica» (T22c): el catálogo, los lugares de los pilotos, las formas de choque
para el motor y, con Blender, el comedor armado."""
import math

import numpy as np
import pytest

from nudos import blender
from nudos import utileria as u


@pytest.fixture(scope="module")
def lugares():
    return {c: u.lugar(c) for c in u.PILOTOS}


def test_los_lugares_de_los_pilotos_usan_el_catalogo(lugares):
    for l in lugares.values():
        nombres = [o.nombre for o in l.objetos]
        assert len(nombres) == len(set(nombres)), l.clave
        assert all(o.tipo in u.TIPOS for o in l.objetos)
        assert l.focos and l.tomas and l.hierba
        assert all(len(f) == 3 for f in l.focos.values())


def test_la_mesa_lleva_los_nombres_y_el_orden_del_motor(lugares):
    l = lugares["cocina"]
    for n in ("pata-1", "pata-2", "pata-3", "pata-4", "travesano-largo-1", "travesano-largo-2",
              "travesano-corto-1", "travesano-corto-2"):
        assert l.objeto(n).choque.tipo == "cilindro"
    # El orden de T21e: pata-1 (−69, −44) es la que se explica, con travesano-largo-1 en y < 0.
    assert l.objeto("pata-1").datos["a"][:2] == [-69.0, -44.0]
    assert l.objeto("pata-2").datos["a"][:2] == [69.0, -44.0]
    assert l.objeto("pata-3").datos["a"][:2] == [-69.0, 44.0]
    assert l.objeto("travesano-largo-1").datos["a"][1] < 0 < l.objeto("travesano-largo-2").datos["a"][1]


def test_las_juntas_de_la_mesa_son_giros_sin_espejo(lugares):
    _, slug, _, matrices = lugares["cocina"].copias[0]
    assert slug == "amarre-cuadrado" and len(matrices) == 8
    for M in matrices:
        R = np.asarray(M)[:3, :3]
        assert np.allclose(R @ R.T, np.eye(3), atol=1e-9)
        assert np.linalg.det(R) == pytest.approx(1.0)


def test_en_la_franja_del_nudo_el_tronco_es_el_cilindro_del_motor(lugares):
    a = lugares["comedor"].objeto("arbol-a")
    c = a.choque.datos
    T = u.Tronco(a.para_blender())
    th = np.linspace(0, 2 * math.pi, 180, endpoint=False)
    for z in np.linspace(c["centro"][2] - u.FRANJA, c["centro"][2] + u.FRANJA, 7):
        ex, ey = T.eje(z)
        assert math.hypot(float(ex) - c["centro"][0], float(ey) - c["centro"][1]) < 1e-9
        # La corteza no se sale más de 0,3 d del cilindro (lo acordado con T21e).
        assert np.abs(T.radio(th, z) - c["radio"]).max() < 0.3
    # Lejos del nudo el tronco ya no es redondo, y al pie se abre en raíces.
    R = T.radio(th, 600.0)
    assert R.max() - R.min() > 0.3
    assert T.radio(th, 0.0).mean() > 1.3 * c["radio"]


def test_el_toldo_queda_tenso_en_rombo_sobre_la_cumbrera(lugares):
    z = lugares["comedor"].lona
    c = z["cumbrera"]
    X, caras, uv = u.toldo(z["esquinas"], z["lado"], 15, c, z["ancho"], pasos=400)
    G = X.reshape(15, 15, 3)
    assert np.allclose([G[0, 0], G[14, 0], G[14, 14], G[0, 14]], z["esquinas"])
    sobre = (np.abs(X[:, 1] - c["y"]) < c["r"]) & (X[:, 0] > c["x0"]) & (X[:, 0] < c["x1"])
    assert (X[sobre, 2] >= c["z"] - 1e-6).all()
    assert caras.shape == (14 * 14, 4) and uv.shape == (225, 2)
    # Tenso: de una esquina de los lados a la otra, por la cumbrera, el camino casi da la diagonal de
    # la tela (con las esquinas a 190 d, como se acordó primero, sobraban 40 cm y colgaba como vela).
    cumbre = np.array([0.0, 0.0, c["z"]])
    camino = sum(np.linalg.norm(np.asarray(z["esquinas"][k]) - cumbre) for k in (1, 3))
    assert 0.97 < camino / (z["lado"] * math.sqrt(2)) < 1.0


def test_la_cumbrera_de_la_tela_es_una_cadena_de_aristas():
    n = 5
    i, j = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
    uv = np.column_stack([i.ravel() / (n - 1), j.ravel() / (n - 1)])
    quads = [[p * n + q, (p + 1) * n + q, (p + 1) * n + q + 1, p * n + q + 1]
             for p in range(n - 1) for q in range(n - 1)]
    caras, aristas = u.cumbrera_como_arista(quads, uv)
    # Los cuatro cuadriláteros que cruzan la diagonal se parten en dos triángulos a lo largo de ella.
    assert len(caras) == len(quads) + (n - 1)
    assert aristas == [(k * n + k, (k + 1) * n + k + 1) for k in range(n - 1)]
    # Con triángulos que la cruzan (la arista común fuera de la cumbrera), se voltea esa arista.
    tris = []
    for f in quads:
        a, b, c, d = f
        tris += [(a, b, d), (b, c, d)]
    caras_t, aristas_t = u.cumbrera_como_arista(tris, uv)
    assert aristas_t == aristas and len(caras_t) == len(tris)
    def area(a, b, c):   # con signo: positiva si la cara conserva su sentido
        (x1, y1), (x2, y2) = uv[b] - uv[a], uv[c] - uv[a]
        return 0.5 * (x1 * y2 - y1 * x2)
    assert all(area(*f) > 0 for f in caras_t)
    assert sum(area(*f) for f in caras_t) == pytest.approx(1.0)


def test_la_cumbrera_quieta_sigue_a_la_cuerda_del_motor():
    # La cuerda del motor llega a su nodo 0 subiendo hacia +x; la quieta sigue sin quiebre hasta B.
    X = np.array([[-200.0, 0.0, 236.0], [-201.0, 0.0, 235.8], [-202.0, 0.0, 235.6]])
    fin = np.array([321.0, 0.0, 237.0])
    P = u.tramo_quieto(X, fin, 20.0, n=4000)   # con pasos chicos, para medir la dirección al salir
    t0 = (X[0] - X[1]) / np.linalg.norm(X[0] - X[1])
    assert np.allclose(P[0], X[0] - 0.4 * t0)           # empieza adentro de la cuerda del motor
    d = (P[1] - P[0]) / np.linalg.norm(P[1] - P[0])
    assert d @ t0 > 0.999                                # con su misma dirección
    assert np.allclose(P[-1], fin)
    # Cuelga `comba` d en el medio, con la pendiente en cero en las puntas.
    tensa = u.tramo_quieto(X, fin, 0.0, n=4000)
    medio = np.argmin(np.abs(np.linspace(0, 1, len(P)) - 0.5))
    assert tensa[medio, 2] - P[medio, 2] == pytest.approx(20.0, abs=0.05)
    assert np.allclose(P[[0, -1]], tensa[[0, -1]])
    # Tensa (sin mango) va recta a B: no sube sobre la recta aunque la punta del motor suba empinada.
    empinada = np.array([[-200.0, 0.0, 236.0], [-200.3, 0.0, 235.0], [-200.6, 0.0, 234.0]])
    R = u.tramo_quieto(empinada, fin, 0.0, mango=0.0)
    s = np.linspace(0, 1, len(R))[:, None]
    assert (R[:, 2] <= (R[0] + s * (fin - R[0]))[:, 2] + 1e-9).all()


def test_la_cumbrera_llega_derecha_al_firme_del_tensor():
    X = np.array([[-200.0, 0.0, 236.0], [-201.0, 0.0, 235.8], [-202.0, 0.0, 235.6]])
    fin = u.punta_tensor((437.25, 0.0), 21.875, 237.0)
    P = u.tramo_quieto(X, fin, 20.0, n=4000, llega=(1.0, 0.0, 0.0))
    d = (P[-1] - P[-2]) / np.linalg.norm(P[-1] - P[-2])
    assert np.allclose(P[-1], fin) and d @ np.array([1.0, 0.0, 0.0]) > 0.9999


def _tensor_sintetico():
    """Una cuerda con la forma del tensor apretado de la ficha (el poste a lo largo de x, en y = 0): el
    firme hacia +y, el nudo, y cuatro pasadas por y = TENSOR_CORTE: baja al poste, sube por el seno,
    vuelve a bajar y sube el chicote."""
    def tramo(a, b, n=None):
        a, b = np.asarray(a, float), np.asarray(b, float)
        n = n or max(2, int(np.linalg.norm(b - a) / 0.2))
        return a + np.linspace(0, 1, n)[:, None] * (b - a)

    def arco(c, r, t0, t1, z=0.6):
        t = np.linspace(t0, t1, 40)
        return np.column_stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t), np.full(40, z)])

    P = np.vstack([tramo((-1.8, 45.0, 1.55), (-1.8, 12.0, 1.55)), tramo((-1.8, 12.0, 1.55), (1.5, 9.0, 0.6)),
                   tramo((1.5, 9.0, 0.6), (1.5, 3.0, 0.6)), arco((0.0, 3.0), 1.5, 0.0, -math.pi),
                   tramo((-1.5, 3.0, 0.6), (-1.5, 10.0, 0.6)), arco((-3.5, 10.0), 2.0, math.pi, 0.0)[::-1],
                   tramo((-5.5, 10.0, 0.6), (-5.5, 3.0, 0.6)), arco((-6.9, 3.0), 1.4, 0.0, -math.pi),
                   tramo((-8.3, 3.0, 0.6), (-8.3, 20.0, 0.6))])
    return u.remuestrear(P, 0.2), 0.2


def test_el_tensor_rodea_el_arbol_sin_atravesarse(monkeypatch):
    from scipy.spatial import cKDTree
    monkeypatch.setattr(u, "apretado", lambda slug, **kw: _tensor_sintetico())
    l = u.lugar("comedor")
    B = l.objeto("arbol-b").datos
    T = u.Tronco(B)
    P = u._tensor_comedor(l).cuerda()
    assert np.allclose(P[0], u.punta_tensor(B["en"], B["r"], B["nudo"]))
    # Empieza en el firme, con el fondo del seno a 60 cm del tronco, del lado de A.
    assert P[0, 0] == pytest.approx(B["en"][0] - B["r"] - u.TENSOR_DIST - u.TENSOR_FIRME)
    # No entra en la corteza (en la franja del nudo, el cilindro; afuera, la forma del eucalipto).
    for p in P:
        ex, ey = T.eje(p[2])
        th = math.atan2(p[1] - ey, p[0] - ex)
        assert math.hypot(p[0] - ex, p[1] - ey) >= float(np.atleast_1d(T.radio(np.array([th]), p[2]))[0]) + 0.5
    # No se atraviesa: dos puntos a menos de un diámetro son vecinos a lo largo de la cuerda.
    h = float(np.mean(np.linalg.norm(np.diff(P, axis=0), axis=1)))
    assert all(abs(i - j) * h <= 3.0 for i, j in cKDTree(P).query_pairs(0.95))
    # Rodea el tronco por detrás (del lado de +x) y el chicote cuelga.
    assert P[:, 0].max() > B["en"][0] + B["r"]
    assert P[-1, 2] < B["nudo"] - u.TENSOR_COLA


def _se_atraviesa(P, minimo, separacion, cerrada=False):
    """Pares de puntos a menos de `minimo` que estén a más de `separacion` a lo largo de la cuerda."""
    from scipy.spatial import cKDTree
    h = float(np.mean(np.linalg.norm(np.diff(P, axis=0), axis=1)))
    n = len(P)
    return [(i, j) for i, j in cKDTree(P).query_pairs(minimo)
            if (min(abs(i - j), n - abs(i - j)) if cerrada else abs(i - j)) * h > separacion]


def test_el_prusik_apretado_va_lado_a_lado_y_no_se_atraviesa():
    rc = u.CORDINO / 2
    pr = u.prusik_apretado((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, -1.0))
    P = u.remuestrear(pr["cuerda"], 0.05)
    assert not _se_atraviesa(P, 2 * rc - 0.01, 1.5)
    # Abraza la cuerda sin entrar en ella, y es corto: las seis vueltas lado a lado, unos 4 cm.
    assert np.hypot(P[:, 1], P[:, 2]).min() >= 0.5 + rc
    assert np.ptp(P[:, 0]) < 5.0
    # Los tramos salen del lado s (abajo), uno a cada lado del centro.
    for (q, d), lado in ((pr["entra"], 1), (pr["sale"], -1)):
        assert q[2] < -1.0 and 0 < q[0] * lado < 2 * rc and d[2] * lado > 0.8


def test_en_el_prusik_apretado_la_gaza_va_por_encima_de_los_tramos_y_queda_trabado():
    """Como el terminado de la ficha (Gabriel, 22 dic: «B, juntas»). Aquí iba al revés, con los tramos por encima de la gaza."""
    from nudos.cruces import encontrar_cruces
    from nudos.traba import trabadas
    pr = u.prusik_apretado((0.0, 0.0, 0.0), (0.0, 1.0, 0.0), (1.0, 0.0, 0.0))      # e1, e2 y e3 son x, y, z
    P = pr["cuerda"]
    gaza = P[len(P) // 2]
    assert gaza[1] == pytest.approx(0.0, abs=0.1)
    f = np.arctan2(gaza[2], gaza[0])
    for tramo in (P[:60], P[-60:]):
        bajo = tramo[np.argmin(np.abs(np.arctan2(tramo[:, 2], tramo[:, 0]) - f))]
        assert np.hypot(*bajo[[0, 2]]) < np.hypot(*gaza[[0, 2]]) - u.CORDINO + 0.05
    h = 0.05
    cordino = u.remuestrear(np.vstack([P[0] + [9.0, 0.0, 0.0], P, P[-1] + [9.0, 0.0, 0.0]]), h)
    cuerda = u.recta((0.0, -6.0, 0.0), (0.0, 6.0, 0.0), n=int(12.0 / h) + 1)
    Q, cual = np.vstack([cuerda, cordino]), np.r_[np.zeros(len(cuerda), int), np.ones(len(cordino), int)]
    cruces = encontrar_cruces(Q, h, cual[1:] == cual[:-1])
    alto = lambda s: Q[min(int(s / h), len(Q) - 1), 2]   # noqa: E731
    assert trabadas(Q, h, cual, cruces, [alto(c.sa) > alto(c.sb) for c in cruces])


def test_el_anillo_del_prusik_cuelga_o_pasa_por_el_ojal():
    from scipy.spatial import cKDTree
    l = u.lugar("comedor")
    z = l.lona
    X, _, uv = u.toldo(z["esquinas"], z["lado"], z["n"], z["cumbrera"], z["ancho"])
    ojales = u._ojales_cumbrera(z, [u.punto_uv(X, z["n"], a, b) for a, b in u.uv_ojales(z["lado"])])
    G, N = ojales[0]
    assert G[2] == pytest.approx(z["esquinas"][0][2]) and G[0] > z["esquinas"][0][0]   # sobre la cumbrera
    C = next(c for c in l.cuerdas if c.nombre == "cumbrera").puntos
    cumbre = cKDTree(u.remuestrear(C, 0.1))
    i = int(np.argmin(np.abs(C[:, 0] - (G[0] - u.PRUSIK_DIST))))
    ojal = {"pos": G, "nor": N, "borde": lambda lado: u._borde_del_ojal(X, uv, u.uv_ojales()[0], (0.0, 0.0), lado)}
    rc = u.CORDINO / 2
    for o in (None, ojal):
        (anillo, cintas), *pescador = u.prusik_en_cumbrera(C, i, 1.0, o)
        assert cintas == 0 and np.allclose(anillo[0], anillo[-1])          # un anillo cerrado
        A = u.remuestrear(anillo, 0.1)[:-1]
        assert not _se_atraviesa(A, 2 * rc - 0.04, 2.0, cerrada=True)
        assert cumbre.query(A)[0].min() >= 0.5 + rc - 0.03
        assert len(pescador) == 2 and all(c == 1 for _, c in pescador)
        if o is None:
            assert A[:, 2].min() < C[i, 2] - 20      # cuelga
        else:
            V = A - G
            a = V @ N
            r = np.linalg.norm(V - a[:, None] * N, axis=1)
            assert ((np.abs(a) < 0.2) & (r < u.OJAL_R)).any()                 # pasa por el ojal
            assert np.hypot(r - u.OJAL_R, a).min() >= rc + u.OJAL_TUBO - 0.05  # sin atravesar su aro


def test_la_cumbrera_va_de_floja_a_tensa():
    ap = {"fases": {"tensar la cumbrera": [100, 200]}}
    assert u.comba_cumbrera(ap, 0) == pytest.approx(u.COMBA_FLOJA)
    assert u.comba_cumbrera(ap, 150) == pytest.approx((u.COMBA_FLOJA + u.COMBA_TENSA) / 2)
    assert u.comba_cumbrera(ap, 300) == pytest.approx(u.COMBA_TENSA)


def test_lo_que_entrega_el_motor_se_carga_y_da_los_cuadros_clave(tmp_path):
    fases = {"colgar": [0, 9], "rodear el tronco": [9, 20], "paso 4": [20, 30], "paso 7": [30, 40],
             "peinar": [40, 44], "tensar la cumbrera": [44, 50], "quitar el apoyo": [50, 55],
             "colocar el toldo": [55, 65], "tensar el toldo": [65, 75], "viento": [75, 99]}
    n, v = 100, 9
    info = {"aplicacion": {"cuadros": n, "fases": fases, "hacia": [1.0, 0.0, 0.0], "prusik": 2,
                           "deformables": {"toldo": {"idx": [[0, 1, 4]], "uv": [[0, 0]] * v,
                                                     "ojales": [[4, 3, 1, 5, 7]]}}}}
    (tmp_path / "cuadros.json").write_text(__import__("json").dumps(info), encoding="utf-8")
    arr = {f"aplicacion-{i:05d}": np.full((5, 3), i, np.float32) for i in range(n)}
    rejilla = np.array([[x, y, 0.0] for x in range(3) for y in range(3)], np.float32)
    arr["aplicacion-toldo-pos"] = np.repeat(rejilla[None], n, axis=0)
    np.savez(tmp_path / "cuadros.npz", **arr)
    ap = u.cargar_aplicacion(tmp_path)
    assert len(ap["X"]) == n and ap["X"][7][0, 0] == 7.0
    assert ap["deformables"]["toldo"]["pos"].shape == (n, v, 3)
    claves = u.cuadros_clave(ap)
    assert [k for k, _, _ in claves] == [20, 30, 40, 50, 55, 60, 75, 75, 87, 99, 99]
    assert [t for _, t, _ in claves][-2:] == ["prusik", "tensor"]
    p, nor = u.ojal_de(rejilla.astype(float), ap["deformables"]["toldo"]["ojales"][0])
    assert np.allclose(p, rejilla[4]) and np.allclose(np.abs(nor), [0.0, 0.0, 1.0])


def test_la_mesa_del_motor_se_carga_con_sus_juntas_y_movimientos(tmp_path):
    fases = {"pata explicada": [0, 4], "la otra pata": [4, 6], "parar el costado": [6, 8],
             "el otro costado": [8, 10], "parar el otro costado": [10, 12], "travesano-corto-2": [12, 14],
             "tablero": [14, 18], "ollas": [18, 19]}
    n, escena = 5, 20
    info = {"aplicacion": {"cuadros": n, "cuadros_escena": escena, "fases": fases, "visible": [3.0] * n,
                           "juntas": ["pata-1+travesano-largo-1", "pata-2+travesano-largo-1"],
                           "movimientos": ["pata-1", "olla-1"]}}
    (tmp_path / "cuadros.json").write_text(__import__("json").dumps(info), encoding="utf-8")
    recta = np.column_stack([np.arange(30) * 0.2, np.zeros(30), np.zeros(30)]).astype(np.float32)
    arr = {f"aplicacion-{i:05d}": recta for i in range(n)}
    atado = np.full(escena, -1, np.int32)
    atado[2:] = np.minimum(np.arange(escena - 2), n - 1)
    for k in range(2):
        arr[f"aplicacion-junta-{k}-matriz"] = np.repeat(np.eye(4, dtype=np.float32)[None], escena, axis=0)
        arr[f"aplicacion-junta-{k}-atado"] = atado if k == 0 else np.full(escena, -1, np.int32)
    for nombre in ("pata-1", "olla-1"):
        arr[f"aplicacion-mov-{nombre}"] = np.repeat(np.eye(4, dtype=np.float32)[None], escena, axis=0)
    np.savez(tmp_path / "cuadros.npz", **arr)
    ap = u.cargar_aplicacion(tmp_path)
    assert [j["nombre"] for j in ap["juntas"]] == info["aplicacion"]["juntas"]
    assert ap["juntas"][0]["matriz"].shape == (escena, 4, 4) and ap["juntas"][0]["atado"].shape == (escena,)
    assert set(ap["movimientos"]) == {"pata-1", "olla-1"}
    claves = u.cuadros_clave(ap)
    assert claves[0] == (2, "junta-0", "Se ata la pata que se explica") and claves[-1][0] == escena - 1
    assert u._junta_activa(ap, 4) == 0 and u._junta_activa(ap, 1) is None
    cuad = u.preparar_cuadros(u.lugar("cocina"), ap, [(4, "junta-0", "atándose"), (1, "mesa", "antes")],
                              tmp_path / "cuadros")
    ante, primero = cuad["trabajos"][1], cuad["trabajos"][0]
    assert ante["juntas"] == [None, None] and ante["toma"] == "mesa"
    assert primero["juntas"][0] is not None and primero["juntas"][1] is None and primero["toma"] == "junta"
    assert set(primero["movimientos"]) == {"pata-1", "olla-1"}
    # Lo que se ve de la cuerda sale de la mano: la cinta, solo en la punta de partida.
    assert u._tramos_mano(16, 0.2) == [[0, 4, 2], [4, 15, 0]]


# --- La repisa y la olla grande, en la cocina -----------------------------------------------------------

def test_la_tabla_cuelga_48_cm_bajo_su_palo_y_sin_cuerda_de_utileria(lugares):
    l = lugares["cocina"]
    tabla, palo = l.objeto("tabla-repisa").datos, l.objeto("palo-repisa").datos
    assert palo["a"][2] - tabla["centro"][2] == pytest.approx(48 * u.CM) and tabla["centro"][2] == pytest.approx(116.0)
    # Su cuerda, con los dos as de guía, la trae el motor: la utilería no dibuja ninguna.
    assert l.cuerdas == []
    for n in ("taza-2", "taza-3", "olla-3"):
        x, y, z = l.objeto(n).datos["en"]
        assert z == pytest.approx(tabla["centro"][2] + tabla["grueso"] / 2)
        assert abs(x) < tabla["largo"] / 2 and y == tabla["centro"][1]
    # El foco, en la eslinga de la punta derecha.
    x, y, z = l.focos["eslinga-de-andamio"]
    assert 0 < tabla["largo"] / 2 - x < 10 and (y, z) == (tabla["centro"][1], tabla["centro"][2])


def test_cada_piloto_tiene_su_lugar_y_su_foco():
    assert set(u.LUGAR_DE) == {"as-de-guia", "amarre-cuadrado", "eslinga-de-andamio"}
    for slug, clave in u.LUGAR_DE.items():
        assert slug in u.lugar(clave).focos and clave in u.TOMAS_APLICACION


ASA = 0.13146506 / 0.09023721     # lo que salen las asas del modelo, en radios de su cuerpo (pot_enamel_01)


def test_la_olla_grande_cabe_en_la_mesa_sin_tocar_nada(lugares):
    l = lugares["cocina"]
    g = l.objeto("olla-4").datos
    assert 2 * g["r"] == pytest.approx(40 * u.CM)
    assert g["alto"] == pytest.approx(g["r"] * 0.17840639 / 0.09023721, abs=0.2)     # con su tapa
    assert g["en"][2] == l.objeto("olla-1").datos["en"][2]
    # Entera sobre las tablas.
    tablas = [o.datos for o in l.objetos if o.nombre.startswith("tablero-")]
    x, y = g["en"][:2]
    assert min(t["a"][0] for t in tablas) <= x - g["r"] and x + g["r"] <= max(t["a"][0] for t in tablas)
    assert min(t["a"][1] for t in tablas) <= y - g["r"] and y + g["r"] <= max(t["b"][1] for t in tablas)
    # Ni su cuerpo ni sus asas llegan a las otras, aunque el azar les ponga las suyas de ese lado.
    asas = [np.array([x, y]) + s * k * np.array([math.cos(g["giro"]), math.sin(g["giro"])])
            for s in (-1, 1) for k in np.linspace(g["r"], ASA * g["r"], 5)]
    for n in ("olla-1", "olla-2", "taza-1"):
        o = l.objeto(n).datos
        alcance = ASA * o["r"] if n != "taza-1" else o["r"] + 1.6 + 2.6 + 0.45      # el asa de la taza
        c = np.array(o["en"][:2])
        assert np.linalg.norm(c - [x, y]) > g["r"] + alcance + 1.0, n
        assert min(np.linalg.norm(c - p) for p in asas) > alcance + 4.0, n
    # Y va de última, para no cambiar el azar de las demás.
    assert [o.nombre for o in l.objetos if o.tipo == "olla"] == ["olla-1", "olla-2", "olla-3", "olla-4"]
    assert all("giro" not in l.objeto(n).datos for n in ("olla-1", "olla-2", "olla-3"))


def test_cada_escena_de_la_cocina_lleva_lo_suyo(tmp_path, monkeypatch):
    from nudos import recursos
    pedidos = []

    def apretado(slug, **kw):
        pedidos.append(slug)
        return np.column_stack([np.arange(30) * 0.2, np.zeros(30), np.zeros(30)]), 0.2

    monkeypatch.setattr(u, "apretado", apretado)
    monkeypatch.setattr(u, "aspecto_de", lambda l: {})
    monkeypatch.setattr(recursos, "registro", lambda: {})

    def nombres(**kw):
        return [o["nombre"] for o in u.preparar(u.lugar("cocina"), tmp_path, **kw)["objetos"]]

    repisa = {"tabla-repisa", "taza-2", "taza-3", "olla-3"}
    # Quieta, todo. En la mesa, sin sus amarres (los trae el motor) ni lo que colgaría sin cuerda, pero con
    # los postes y el palo. En la repisa, con la mesa entera y sus amarres quietos.
    quieta = nombres()
    assert repisa | {"amarres", "olla-4"} <= set(quieta) and pedidos == ["amarre-cuadrado"]
    mesa = nombres(dinamico=True, slug="amarre-cuadrado")
    assert not (repisa | {"amarres"}) & set(mesa) and {"poste-repisa-1", "palo-repisa", "olla-4"} <= set(mesa)
    assert pedidos == ["amarre-cuadrado"]
    assert nombres(dinamico=True, slug="eslinga-de-andamio") == quieta
    # Sin decir de quién son los cuadros, como antes: sin copias y con todos los objetos.
    assert nombres(dinamico=True) == [n for n in quieta if n != "amarres"]


def _repisa(carpeta, n: int = 40) -> dict:
    """Lo que entrega el motor de la repisa (T21e, nudos/repisa.py), en chico: la cuerda de una eslinga en
    el marco de su ficha, con su as de guía de abajo y el de arriba dentro de ella, las dos eslingas, una
    media vuelta de la otra, y lo que se mueve."""
    d = u.lugar("cocina").objeto("tabla-repisa").datos
    fases = {"colgada": [0, 5], "taza-2": [5, 12], "taza-3": [14, 21], "olla-3": [23, 30], "quieta": [30, n - 1]}
    nombres = ["tabla-repisa", "taza-2", "taza-3", "olla-3"]
    info = {"aplicacion": {"cuadros": n, "cuadros_escena": n, "fases": fases, "visible": None,
                           "juntas": ["eslinga-derecha", "eslinga-izquierda"], "movimientos": nombres}}
    (carpeta / "cuadros.json").write_text(__import__("json").dumps(info), encoding="utf-8")
    # Del palo a la tabla (el chicote de arriba), por debajo de ella y de vuelta al as de guía de abajo.
    P = u.remuestrear([(-6.5, 2.6, 55.0), (-6.5, 0.0, 63.0), (-6.5, 0.0, 20.0), (-6.5, -6.6, 1.0), (-6.5, -6.6, -2.0),
                       (-6.5, 6.6, -2.0), (-6.5, 6.6, 1.0), (-6.5, 0.0, 20.0), (-6.5, 1.5, 12.0)], 0.2)
    arr = {f"aplicacion-{i:05d}": (P + [0.0, 0.0, 0.01 * i]).astype(np.float32) for i in range(n)}
    for k, (s, giro) in enumerate(((1, 0.0), (-1, math.pi))):
        M = np.eye(4)
        M[:2, :2] = [[math.cos(giro), -math.sin(giro)], [math.sin(giro), math.cos(giro)]]
        M[:3, 3] = np.asarray(d["centro"]) + [s * d["largo"] / 2, 0.0, 0.0]
        arr[f"aplicacion-junta-{k}-matriz"] = np.repeat(M[None], n, axis=0)
        arr[f"aplicacion-junta-{k}-atado"] = np.arange(n, dtype=np.int32)
    for nombre in nombres:
        M = np.repeat(np.eye(4)[None], n, axis=0)
        if nombre != "tabla-repisa":
            M[:, 2, 3] = np.clip((fases[nombre][1] - np.arange(n)) / 7.0, 0, 1) * 170.0
        arr[f"aplicacion-mov-{nombre}"] = M
    np.savez(carpeta / "cuadros.npz", **arr)
    return u.cargar_aplicacion(carpeta)


def test_los_cuadros_de_la_repisa_llevan_sus_dos_eslingas_enteras(tmp_path):
    ap = _repisa(tmp_path)
    claves = u.cuadros_clave(ap)
    assert {t for _, t, _ in claves} == {"repisa", "eslinga", "eslinga-atras", "guia-abajo", "guia-arriba"}
    assert {t for _, t, _ in claves} <= set(u.TOMAS_APLICACION["cocina"])
    assert [k for k, _, _ in claves] == sorted(k for k, _, _ in claves) and claves[0][0] == 5 and claves[-1][0] == 39
    # Las cosas van llegando, una por una.
    for k, t, titulo in claves:
        arriba = {n for n in ("taza-2", "taza-3", "olla-3") if ap["movimientos"][n][k][2, 3] > 1.0}
        assert len(arriba) == {"La primera taza": 2, "La segunda taza": 1, "La olla baja": 1}.get(titulo, 0 if k > 30 else 3)
    cuad = u.preparar_cuadros(u.lugar("cocina"), ap, claves, tmp_path / "cuadros")
    assert cuad["toldo"] is None and len(cuad["trabajos"]) == len(claves)
    for t, (k, toma, _) in zip(cuad["trabajos"], claves):
        # La utilería no pone ninguna cuerda suya: las dos eslingas son del motor, con la misma malla girada.
        assert t["toma"] == toma and t["cuerdas"] == [] and "mira" not in t
        der, izq = t["juntas"]
        assert der["malla"] == izq["malla"] and np.allclose(np.linalg.det(np.array(der["matriz"])[:3, :3]), 1.0)
        assert np.allclose(np.array(izq["matriz"])[:3, :3], np.diag([-1.0, -1.0, 1.0]), atol=1e-9)
        assert set(t["movimientos"]) == {"tabla-repisa", "taza-2", "taza-3", "olla-3"}
        # La cuerda entera, de la punta de un chicote a la del otro.
        X = ap["X"][k]
        with np.load(der["malla"]) as z:
            V = max((z[c] for c in z.files if z[c].ndim == 2 and z[c].shape[1] == 3 and z[c].dtype.kind == "f"), key=len)
        assert np.allclose(V.min(axis=0), X.min(axis=0) - 0.5, atol=0.15)
        assert np.allclose(V.max(axis=0), X.max(axis=0) + 0.5, atol=0.15)
    # Cada cuadro de la cuerda se arma una sola vez.
    assert len(list((tmp_path / "cuadros").glob("*.npz"))) == len({k for k, _, _ in claves})


def _en_cuadro(camara: dict, P, asp: float = 16 / 9, margen: float = 0.0) -> np.ndarray:
    """Cuáles de los puntos P se ven en la toma, a `margen` (de 0 a 1) de los bordes o más."""
    pos, mira = np.asarray(camara["pos"], float), np.asarray(camara["mira"], float)
    f = (mira - pos) / np.linalg.norm(mira - pos)
    der = np.cross(f, [0.0, 0.0, 1.0])
    der /= np.linalg.norm(der)
    d = np.atleast_2d(np.asarray(P, float)) - pos
    z, k = d @ f, 1 / math.tan(math.radians(camara["fov"]) / 2)
    x, y = d @ der * k / z / asp, d @ np.cross(der, f) * k / z
    return (z > 0) & (np.abs(x) < 1 - margen) & (np.abs(y) < 1 - margen)


def test_cada_toma_de_la_repisa_ve_lo_suyo(lugares):
    l = lugares["cocina"]
    t, o = u.TOMAS_APLICACION["cocina"], l.objeto("tabla-repisa").datos
    c = {n: u.camara_de(l, t[n]) for n in ("repisa", "eslinga", "eslinga-atras", "guia-abajo", "guia-arriba")}
    (_, y, z), medio = o["centro"], o["largo"] / 2
    x, palo = l.focos["eslinga-de-andamio"][0], l.objeto("palo-repisa").datos["a"][2]
    eslinga = [(x, y - 6.6, z - 2), (x, y + 6.6, z - 2), (x, y, z + 2)]
    abajo, arriba = [(x, y, z + 16), (x, y, z + 22)], [(x, y, palo + 3), (x, y, palo - 11)]
    # La repisa, entera: la tabla, el palo, los postes y la cosa que baja por encima del palo.
    entera = [(-medio, y, z), (medio, y, z), (-87.5, y, palo), (87.5, y, palo), (22.0, y - 20, palo + 25)]
    assert _en_cuadro(c["repisa"], entera, margen=0.04).all()
    for n in ("eslinga", "eslinga-atras"):
        assert _en_cuadro(c[n], eslinga + abajo, margen=0.05).all(), n
    assert _en_cuadro(c["guia-abajo"], abajo, margen=0.2).all()
    assert _en_cuadro(c["guia-arriba"], arriba, margen=0.2).all()
    # Por delante es −y, por donde sube el firme: las tomas de delante están de ese lado, y las de atrás, del otro.
    assert all(c[n]["pos"][1] < y for n in ("repisa", "eslinga", "guia-abajo"))
    assert all(c[n]["pos"][1] > y for n in ("eslinga-atras", "guia-arriba"))
    # Ninguna cámara está dentro de la mesa ni de un poste.
    for n, k in c.items():
        px, py, pz = k["pos"]
        assert not (abs(px) < 100 and abs(py) < 70 and pz < 145), n
        assert all(math.hypot(px - s * 87.5, py - y) > 15 for s in (-1, 1)), n


def test_los_ojales_van_donde_los_pone_el_motor():
    e = u.OJAL_BORDE / 375.0
    uv = u.uv_ojales(375.0)
    assert uv[:4] == [(e, e), (1 - e, e), (1 - e, 1 - e), (e, 1 - e)]
    assert uv[4:] == [(0.5, e), (1 - e, 0.5), (0.5, 1 - e), (e, 0.5)]


def test_un_punto_de_la_tela_y_su_normal():
    n = 5
    i, j = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
    X = np.column_stack([i.ravel() * 10.0, j.ravel() * 10.0, np.zeros(n * n)])
    p, nor = u.punto_uv(X, n, 0.5, 0.25)
    assert np.allclose(p, [20.0, 10.0, 0.0]) and np.allclose(nor, [0.0, 0.0, 1.0])


def test_las_formas_de_choque_dan_los_solidos_del_motor():
    adentro = 0.2
    s = u.palo("p", (0, 0, 0), (0, 0, 50), 2.5).choque.solido(adentro)
    assert np.allclose(np.hypot(s.V[:, 0], s.V[:, 1]), 2.5 - adentro)
    o = u.ojal("o", (0, 0, 0), (0, 0, 1)).choque
    assert o.metal and o.solido().mu is not None
    s = o.solido(adentro)
    tubo = np.hypot(np.hypot(s.V[:, 0], s.V[:, 1]) - u.OJAL_R, s.V[:, 2])
    assert np.allclose(tubo, u.OJAL_TUBO - adentro)
    s = u.tabla("t", (0, 0, 0), 100, 12, 3).choque.solido(adentro)
    assert s.V[:, 1].max() == pytest.approx(6 - adentro)
    assert s.V[:, 2].max() == pytest.approx(1.5 - adentro)
    assert s.V[:, 0].max() == pytest.approx(50.0)
    b = u.Choque("barrido", {"puntos": [[0, 0, 0], [10, 0, 0], [20, 5, 0]], "radio": 0.3}).solido(0.1)
    assert len(b.F) > 0 and b.mu is None
    r = u.Choque("revolucion", {"perfil": [[17.5, 0.0], [17.5, 30.0]], "origen": [0, 0, 0], "eje": [0, 0, 1]})
    assert np.hypot(r.solido(adentro).V[:, 0], r.solido(adentro).V[:, 1]).max() == pytest.approx(17.5 - adentro)


def test_la_toma_de_cerca_va_con_el_sol_detras(lugares):
    l = lugares["comedor"]
    s = u.sol_en_planta(l)
    assert np.linalg.norm(s) == pytest.approx(1.0)
    t = next(t for t in l.tomas if t.cerca)
    c = u.camara_de(l, t)
    d = np.subtract(c["pos"], c["mira"])[:2]
    giro = math.degrees(math.atan2(d[1], d[0]) - math.atan2(s[1], s[0]))
    assert (giro - t.cerca["giro"] + 180) % 360 - 180 == pytest.approx(0.0, abs=1e-6)


@pytest.fixture
def con_blender():
    try:
        blender.ejecutable()
    except blender.BlenderError as e:
        pytest.skip(str(e))


def test_blender_arma_el_comedor(con_blender, tmp_path, monkeypatch):
    from nudos.recursos import RecursoError
    monkeypatch.setattr(u, "pagina", lambda lugares, destino, rapido=False: destino / "prueba.pdf")
    # El tensor de B, con la forma del de la ficha sin construirlo con el motor.
    monkeypatch.setattr(u, "apretado", lambda slug, **kw: _tensor_sintetico())
    try:
        u.prueba(("comedor",), destino=tmp_path, rapido=True, aviso=lambda *_: None)
    except RecursoError as e:
        pytest.skip(str(e))
    for t in u.lugar("comedor").tomas:
        assert (tmp_path / f"{t.nombre}.png").stat().st_size > 20_000
    log = (tmp_path / "blender.log").read_text(encoding="utf-8")
    assert "pasto:" in log and "hojas:" in log and "tierra: E/π medido" in log
