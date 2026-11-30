"""El pasto y las hojas de los lugares (nudos/pasto.py), la exposición del campamento y sus recursos. Sin Blender y
sin motor: lo que tapa el nudo se comprueba proyectando cada brizna con la cámara de cada toma de planos.py."""
import importlib.util
import json
import math
import sys
from unittest.mock import MagicMock

import numpy as np
import pytest
from PIL import Image

from nudos import RAIZ, armado, aspecto, pasto as G, planos as PL, practica as PR, recursos, utileria as U, video
from nudos import camara as K
from nudos.construir import construir
from nudos.spec import cargar
from test_planos import AP, PILOTOS, _ideas

COSTADO = ((0, "pata-1", "travesano-largo-1"), (2, "pata-2", "travesano-largo-1"),
           (4, "pata-3", "travesano-largo-2"), (6, "pata-4", "travesano-largo-2"))
# Qué juntas están acostadas en la tierra en cada plano de la mesa: en los demás ya están paradas.
ACOSTADAS_EN = {"pata": (0,), "por-que": (0,), "costado": (0, 2), "mesa": (4, 6)}
REGISTRO = recursos.registro()


@pytest.fixture(scope="module")
def mesa():
    """La mesa del motor sin atar (sus juntas y sus palos en cada cuadro)."""
    return PR.armar_mesa(cargar("amarre-cuadrado"), [np.zeros((4, 3))] * 400, None, {}, [])


@pytest.fixture(scope="module")
def pasos():
    """La cuerda del amarre en cada paso, en el marco de la ficha."""
    return [np.asarray(p.puntos, float) for p in construir(cargar("amarre-cuadrado")).pasos]


def _en(M, P):
    return P @ M[:3, :3].T + M[:3, 3]


def _bermuda():
    """Las matas de grass_bermuda_01 como las lee Blender (z arriba, en d), o ninguna si faltan los recursos."""
    ruta = recursos.carpeta() / "modelos/grass_bermuda_01/grass_bermuda_01_2k.gltf"
    if not ruta.exists():
        return []
    g = json.loads(ruta.read_text(encoding="utf-8"))
    bufs = [(ruta.parent / b["uri"]).read_bytes() for b in g["buffers"]]
    out = []
    for n in g["nodes"]:
        if "mesh" not in n:
            continue
        assert not {"rotation", "matrix", "scale"} & set(n), n["name"]
        V = []
        for p in g["meshes"][n["mesh"]]["primitives"]:
            a = g["accessors"][p["attributes"]["POSITION"]]
            v = g["bufferViews"][a["bufferView"]]
            ini = v.get("byteOffset", 0) + a.get("byteOffset", 0)
            assert a["componentType"] == 5126 and v.get("byteStride", 12) == 12
            V.append(np.frombuffer(bufs[v["buffer"]], "<f4", a["count"] * 3, ini).reshape(-1, 3))
        V = np.vstack(V).astype(float)
        alto = n.get("translation", [0, 0, 0])[1]
        out.append(np.column_stack([V[:, 0], -V[:, 2], V[:, 1] + alto]) * 125.0)
    return out


def _cajas(cual):
    """Las briznas de un atlas, como las lee Blender, o unas de mentira si faltan los recursos."""
    ruta = recursos.carpeta() / f"texturas/{cual}/{cual}_2K-JPG_Opacity.jpg"
    if not ruta.exists():
        return [(0.1 * i, 0.0, 0.1 * i + 0.04, 0.9) for i in range(8)], 1.0
    op = np.asarray(Image.open(ruta).convert("L"), np.float32)[::-1] / 255.0
    return G.componentes(op), op.shape[1] / op.shape[0]


@pytest.fixture(scope="module")
def secas():
    """Los vértices de las plantillas de hoja seca."""
    return [V for V, _, _ in G.plantillas_hoja(*_cajas(G.ATLAS_HOJA))]


@pytest.fixture(scope="module")
def plantillas():
    """(vértices, peso) de las plantillas del pasto, como las arma Blender."""
    bermuda = _bermuda()
    n0 = 21
    pl = [(V, 1.0) for V in bermuda] or [(G.mata([(0, 0, 0.05, 1)], np.random.default_rng(k), largo=(3.0, 9.0))[0], 1.0) for k in range(n0)]
    for k, (_, n, peso, _) in enumerate(G.ATLAS):
        for V, _, _ in G.plantillas_mata(k, *_cajas(G.ATLAS[k][0])):
            pl.append((V, peso * n0 / n * 0.5))
    return pl


def _pasto(clave, plantillas):
    """El pasto de un lugar sin apartar los estorbos (árboles y patas): tiene todas las matas que pone Blender y
    algunas más, porque el azar se saca antes de apartar ninguna."""
    l = U.lugar(clave)
    return G.pasto(clave, l.hierba, l.tierra.get("cerca", 700.0), [], [p for _, p in plantillas], [G.medidas(V) for V, _ in plantillas])


# --------------------------------------------------------------------------
# Nada tapa el nudo
# --------------------------------------------------------------------------
def _ejes(cam):
    pos, mira = np.asarray(cam["pos"], float), np.asarray(cam["target"], float)
    f = (mira - pos) / np.linalg.norm(mira - pos)
    d = np.cross(f, [0.0, 0.0, 1.0])
    d /= np.linalg.norm(d)
    return pos, np.array([d, np.cross(d, f), f])


def tapan(cam: dict, Q: np.ndarray, r: np.ndarray, P: np.ndarray, alto: int = 540) -> int:
    """Cuántos puntos de P quedan, en el cuadro de la cámara, delante de las bolas (Q, r)."""
    pos, E = _ejes(cam)
    W, H = int(round(alto * cam["aspecto"])), alto
    foco = H / 2 / math.tan(math.radians(cam["fov"]) / 2)
    fondo = np.full((H, W), -np.inf)
    q = (Q - pos) @ E.T
    for (x, y, z), rr in zip(q, r):
        if z <= 1.0:
            continue
        u, v, k = W / 2 + foco * x / z, H / 2 - foco * y / z, max(1.0, foco * (rr + 0.2) / z)
        i0, i1, j0, j1 = int(max(0, v - k)), int(min(H, v + k + 2)), int(max(0, u - k)), int(min(W, u + k + 2))
        if i0 >= i1 or j0 >= j1:
            continue
        yy, xx = np.mgrid[i0:i1, j0:j1]
        m = (xx - u) ** 2 + (yy - v) ** 2 <= k * k
        zona = fondo[i0:i1, j0:j1]
        zona[m] = np.maximum(zona[m], z + rr)
    p = (P - pos) @ E.T
    p = p[p[:, 2] > 1.0]
    u, v = np.round(W / 2 + foco * p[:, 0] / p[:, 2]).astype(int), np.round(H / 2 - foco * p[:, 1] / p[:, 2]).astype(int)
    ok = (u >= 0) & (u < W) & (v >= 0) & (v < H)
    return int((p[ok, 2] < fondo[v[ok], u[ok]]).sum())


def _planos(slug: str, ap: dict, asp: float, cada: int = 15):
    """(plano, sus cámaras, una de `cada` cuadros) de un piloto: en el horizontal, los del video; en el vertical, los dos
    reels. Con los resortes de la cámara, como en el video."""
    escena = cargar(slug).video.aplicacion.escena
    area = video.FORMATOS["vertical" if asp < 1 else "horizontal"]["area"] if asp < 1 else None
    camaras = PL.tomas(U.lugar(U.LUGAR_DE[slug]), ap, asp, area)
    for planos in (PL.REEL[escena] if asp < 1 else (None,)):
        for e in PL.horario(escena, ap, _ideas(slug), 100.0, planos=planos).planos:
            taus = np.arange(int(e.desde * 30), int(e.hasta * 30)) / 30
            if len(taus):
                yield e, K.ruta(PL.metas(e, camaras, taus, 30, asp), 30).camaras()[::cada]


def _ap(slug, mesa):
    ap = AP[slug]()
    if slug == "amarre-cuadrado":
        ap["juntas"] = [{**ap["juntas"][0], "matriz": np.repeat(mesa.juntas[0]["matriz"][:1], ap["cuadros_escena"], axis=0)}]
    return ap


def _bolas_del_nudo(mesa, pasos, juntas):
    """Las bolas de las juntas acostadas: la cuerda de cada paso y sus dos palos, a 12 d del amarre."""
    Q, r = [], []
    for k, pata, largo in COSTADO:
        if k not in juntas:
            continue
        M = mesa.juntas[k]["matriz"][0]
        for p in pasos:
            Q.append(_en(M, p[::3]))
            r.append(np.full(len(Q[-1]), 0.55))
        for nombre in (pata, largo):
            o, N = U.lugar("cocina").objeto(nombre), mesa.movimientos[nombre][0]
            a, b = (_en(N, np.asarray(o.datos[e], float)) for e in "ab")
            eje = a + np.linspace(0, 1, 400)[:, None] * (b - a)
            eje = eje[np.linalg.norm((eje - M[:3, 3])[:, :2], axis=1) < 12.0]
            Q.append(eje)
            r.append(np.full(len(eje), 2.5))
    return np.vstack(Q), np.concatenate(r)


def _cerca(puntos, juntas, mesa, lejos=90.0):
    """Las matas a menos de `lejos` d de una de las juntas."""
    d = np.full(len(puntos["pos"]), 1e9)
    for k, *_ in COSTADO:
        if k in juntas:
            c = mesa.juntas[k]["matriz"][0][:2, 3]
            d = np.minimum(d, np.hypot(*(puntos["pos"][:, :2] - c).T))
    return {n: v[d < lejos] for n, v in puntos.items()}


def _tapados(asp, mesa, pasos, plantillas, puntos, secas, cada=15):
    """Por plano, cuántos puntos de las briznas y de las hojas secas tapan el nudo, sumados en todas sus cámaras."""
    out = {}
    caidas = G.hojas("cocina", U.lugar("cocina").tierra.get("cerca", 700.0), [], [], len(secas))
    for e, cams in _planos("amarre-cuadrado", _ap("amarre-cuadrado", mesa), asp, cada):
        juntas = ACOSTADAS_EN.get(e.clave)
        if juntas is None:
            continue
        Q, r = _bolas_del_nudo(mesa, pasos, juntas)
        V = np.vstack([G.vertices(_cerca(puntos, juntas, mesa), [p for p, _ in plantillas]),
                       G.vertices(_cerca(caidas, juntas, mesa), secas)])
        # La mesa se mira desde 700 d: con 540 px de alto, un píxel mide 0,8 d y una brizna al lado parece que tapa.
        out[e.clave] = out.get(e.clave, 0) + sum(tapan(c, Q, r, V, 2160 if e.clave == "mesa" else 540) for c in cams)
    return out


@pytest.mark.parametrize("asp", [16 / 9, 9 / 16])
def test_ninguna_brizna_pasa_por_delante_del_nudo(asp, mesa, pasos, plantillas, secas):
    """Con la cámara del video, dos cuadros por segundo, en cada plano en que una junta está acostada."""
    t = _tapados(asp, mesa, pasos, plantillas, _pasto("cocina", plantillas), secas)
    assert set(t) >= ({"pata", "por-que", "costado", "mesa"} if asp > 1 else {"por-que"})
    assert not any(t.values()), t


def test_sin_el_limite_las_briznas_tapan_el_nudo(mesa, pasos, plantillas, secas, monkeypatch):
    """La comprobación de arriba ve lo que tiene que ver."""
    monkeypatch.setattr(G, "limite", lambda clave, x, y, alto, alcance: G.TOPE / np.asarray(alto, float))
    t = _tapados(16 / 9, mesa, pasos, plantillas, _pasto("cocina", plantillas), secas, cada=60)
    assert t["pata"] > 100 and t["por-que"] > 100


def _sin_escribir(asp, mesa):
    """Las cámaras del video que miran una junta acostada y no están entre las escritas en pasto.py (a 2,5° de acimut, a
    0,5° de alto y al 15 % de distancia), y cuáles de las escritas usa alguna."""
    def polar(c, p):
        d = math.hypot(p[0] - c[0], p[1] - c[1])
        return math.degrees(math.atan2(p[1] - c[1], p[0] - c[0])), d, math.degrees(math.atan2(p[2], d))

    fuera, usadas = [], set()
    for e, cams in _planos("amarre-cuadrado", _ap("amarre-cuadrado", mesa), asp):
        for k in ACOSTADAS_EN.get(e.clave, ()):
            cx, cy, escritas = G.ACOSTADAS["cocina"][k // 2]
            for c in cams:
                az, d, sube = polar((cx, cy), c["pos"])
                cerca = [(k, q) for q in escritas for az1, d1, sube1 in [polar((cx, cy), q)]
                         if abs((az - az1 + 180) % 360 - 180) < 2.5 and abs(sube1 - sube) < 3.0 and sube1 - sube < 0.5
                         and abs(math.log(d / d1)) < 0.15]
                usadas.update(cerca)
                if not cerca:
                    fuera.append((e.clave, k, np.round(c["pos"], 1).tolist()))
    return fuera, usadas


def test_las_camaras_escritas_son_las_del_video(mesa):
    """Todas las que miran una junta acostada están en pasto.py, y ninguna de las de ahí sobra."""
    usadas = set()
    for asp in (16 / 9, 9 / 16):
        fuera, u = _sin_escribir(asp, mesa)
        assert not fuera, fuera[:3]
        usadas |= u
    for j, (_, _, escritas) in enumerate(G.ACOSTADAS["cocina"]):
        assert {q for k, q in usadas if k == 2 * j} == set(escritas)


@pytest.mark.parametrize("cambio", [{"giro": -60.0}, {"elev": 6.0}])
def test_si_una_toma_cambia_y_una_brizna_tapa_se_sabe(cambio, mesa, pasos, plantillas, secas, monkeypatch):
    """Una toma del otro lado, o más baja, que pasto.py no conoce: la comprobación de las briznas y la de las cámaras
    lo dicen."""
    toma = PL.TOMAS["cocina"]["junta-hueco"]
    monkeypatch.setitem(PL.TOMAS["cocina"], "junta-hueco", {**toma, **cambio})
    t = _tapados(16 / 9, mesa, pasos, plantillas, _pasto("cocina", plantillas), secas, cada=60)
    assert t["por-que"] > 0
    assert {c for c, *_ in _sin_escribir(16 / 9, mesa)[0]} == {"por-que"}


def test_lo_que_se_ve_parado_queda_por_encima_del_pasto(mesa):
    """En los demás planos de los tres pilotos, la línea de la cámara al nudo nunca baja hasta las matas: ni la
    cámara ni el nudo llegan a TOPE."""
    focos = {"as-de-guia": [U.lugar("comedor").focos["as-de-guia"]],
             "amarre-cuadrado": [j["final"] if "final" in j else j["matriz"][-1][:3, 3] for j in mesa.juntas],
             "eslinga-de-andamio": [U.lugar("cocina").objeto("tabla-repisa").datos["centro"]]}
    vistos = 0
    for slug in PILOTOS:
        for asp in (16 / 9, 9 / 16):
            for e, cams in _planos(slug, _ap(slug, mesa), asp):
                if slug == "amarre-cuadrado" and e.clave in ACOSTADAS_EN:
                    continue
                vistos += 1
                bajo = min(min(float(c["pos"][2]) for c in cams), min(float(f[2]) for f in focos[slug]) - 14.0)
                assert bajo > G.TOPE, (slug, e.clave, bajo)
    assert vistos > 10


def test_las_juntas_acostadas_son_las_del_motor(mesa, pasos):
    """Lo que está escrito en pasto.py es lo que hace practica.armar_mesa, y las bolas cubren la cuerda de todos los
    pasos y los dos palos, a 12 d del amarre."""
    lugares = [tuple(np.round(mesa.juntas[k]["matriz"][0][:2, 3], 6)) for k, *_ in COSTADO]
    assert [x[:2] for x in G.ACOSTADAS["cocina"]] == [pytest.approx(x) for x in lugares]
    for k, *_ in COSTADO:
        Q, r = _bolas_del_nudo(mesa, [p[::1] for p in pasos], (k,))
        assert (G.lejos_de_la_junta("cocina", Q[:, 0], Q[:, 1]) + np.where(r > 2, 2.5, 0.5)).max() < 0.25
    # Ninguna bola sobra ni está lejos de lo que cubre.
    c = np.array(G.CUBRE)
    M = mesa.juntas[0]["matriz"][0]
    Q, _ = _bolas_del_nudo(mesa, pasos, (0,))
    for i in range(len(c)):
        assert np.hypot(*(Q[:, :2] - M[:2, 3] - c[i]).T).min() < G.RADIO


def _tendidos(mesa):
    """Los palos que esperan en la tierra en el primer cuadro: nombre → (de dónde, a dónde, radio)."""
    out = {}
    for nombre, M in mesa.movimientos.items():
        o = U.lugar("cocina").objeto(nombre)
        if "a" not in o.datos:
            continue
        a, b = (_en(M[0], np.asarray(o.datos[e], float)) for e in "ab")
        if min(a[2], b[2]) < G.TOPE:
            out[nombre] = (a, b, o.datos["r"])
    return out


def test_lo_que_espera_en_la_tierra_es_lo_del_motor(mesa):
    """Los palos y la pila del tablero de la mesa, y la lona doblada del comedor."""
    from nudos import toldo
    t = _tendidos(mesa)
    tablas = {n: v for n, v in t.items() if n.startswith("tablero-")}
    palos = [v for n, v in t.items() if n not in tablas]
    assert len(palos) == len(G.PALOS["cocina"]) == 8 and len(tablas) == 31
    for a, b, r in palos:
        assert any((pa, pb, pr) == (pytest.approx(a[:2]), pytest.approx(b[:2]), pytest.approx(r)) for pa, pb, pr in G.PALOS["cocina"])
    x = [v + s * r for a, b, r in tablas.values() for v in (a[0], b[0]) for s in (-1, 1)]
    y = [v for a, b, _ in tablas.values() for v in (a[1], b[1])]
    pila = np.array(G.TAPADO["cocina"][0])
    assert len(pila) == 4
    assert max(np.hypot(*(pila - (a, b)).T).min() for a in (min(x), max(x)) for b in (min(y), max(y))) < 0.1
    n = 24
    u = np.linspace(0, toldo.LADO, n)
    P = toldo.en_el_toldo(type("M", (), {"P": np.array([(a, b) for a in u for b in u])}), doblado=True)
    assert P[:, 2].max() < 5.0
    V = np.array(G.TAPADO["comedor"][0])
    assert [V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max()] == pytest.approx(
        [P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max()], abs=0.1)
    assert G.tapado("comedor", P[:, 0], P[:, 1]).all()


@pytest.mark.parametrize("clave", U.PILOTOS)
def test_nada_atraviesa_lo_que_espera_en_la_tierra(clave, mesa, plantillas, secas):
    """Ningún vértice de una mata ni de una hoja seca cae adentro de la lona doblada, de la pila ni de un palo."""
    l = U.lugar(clave)
    V = np.vstack([G.vertices(_pasto(clave, plantillas), [p for p, _ in plantillas]),
                   G.vertices(G.hojas(clave, l.tierra.get("cerca", 700.0), [], [], len(secas)), secas)])
    for P in G.TAPADO[clave]:
        lados = np.min([((bx - ax) * (V[:, 1] - ay) - (by - ay) * (V[:, 0] - ax)) / math.hypot(bx - ax, by - ay)
                        for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1])], axis=0)
        # En el borde puede asomarse una brizna que se inclina, pero no por debajo de lo tendido.
        assert (lados > 2.0).sum() == 0 and (lados > 0.0).mean() < 2e-4
    if clave == "cocina":
        for a, b, r in _tendidos(mesa).values():
            u = np.clip((V - a) @ (b - a) / np.dot(b - a, b - a), 0.0, 1.0)
            assert (np.linalg.norm(V - a - u[:, None] * (b - a), axis=1) < r - 0.6).mean() < 2e-4


# --------------------------------------------------------------------------
# Dónde va cada cosa
# --------------------------------------------------------------------------
@pytest.mark.parametrize("clave", U.PILOTOS)
def test_el_pasto_es_siempre_el_mismo_y_quitar_un_estorbo_no_mueve_a_las_demas(clave, plantillas):
    a, b = _pasto(clave, plantillas), _pasto(clave, plantillas)
    assert all(np.array_equal(a[k], b[k]) for k in a) and len(a["pos"]) > 3000
    l = U.lugar(clave)
    fx, fy = l.hierba[0]
    c = G.pasto(clave, l.hierba, l.tierra.get("cerca", 700.0), [(fx, fy, 40.0)], [p for _, p in plantillas], [G.medidas(V) for V, _ in plantillas])
    fuera = np.hypot(*(a["pos"][:, :2] - (fx, fy)).T) > 40.4
    assert len(c["pos"]) < len(a["pos"])
    assert all(np.array_equal(a[k][fuera], c[k]) for k in a)


@pytest.mark.parametrize("clave", U.PILOTOS)
def test_las_matas_no_pasan_de_su_tope_ni_crecen_bajo_un_palo(clave, plantillas):
    p = _pasto(clave, plantillas)
    altos = np.array([G.medidas(V)[0] for V, _ in plantillas])
    assert (p["tam"] * altos[p["cual"]]).max() <= G.TOPE * 1.001 and ((p["tam"] > 0.15) | (p["tam"] * altos[p["cual"]] > 0.69)).all()
    assert not G.tapado(clave, *p["pos"][:, :2].T).any()
    assert p["pos"][:, 2].max() == 0.0 and np.abs(p["giro"][:, :2]).max() <= G.INCLINA


def test_el_pasto_va_espeso_en_sus_focos_y_por_todo_el_lugar(plantillas):
    """En el comedor no hay junta en el suelo: nada lo acorta."""
    p = _pasto("comedor", plantillas)
    l = U.lugar("comedor")
    d = np.min([np.hypot(*(p["pos"][:, :2] - f).T) for f in l.hierba], axis=0)
    cerca, lejos = (d < 60).sum() / (len(l.hierba) * math.pi * 60 ** 2), ((d > 250) & (d < 400)).sum()
    assert cerca > 0.03 and lejos > 500
    x = np.linspace(-600, 600, 50)
    assert np.allclose(G.limite("comedor", x, x, 10.0, 6.0), G.TOPE / 10.0)


def _tapa(V, t, x, y):
    """Si algún vértice de una mata, inclinada y girada como sea, queda en el pasillo de una bola a una de sus cámaras y
    por encima de la línea que sube entre las dos."""
    for az in np.linspace(0, 6.3, 12):
        for inc in (G.INCLINA, -G.INCLINA):
            P = G.vertices({"pos": np.array([[x, y, 0.0]]), "giro": np.array([[inc, inc, az]]), "tam": np.array([t]), "cual": np.array([0])}, [V])
            for bx, by, camaras in G._bolas("cocina"):
                v = P[:, :2] - (bx, by)
                for cx, cy, cz in camaras:
                    u = np.array([cx - bx, cy - by])
                    L = float(np.hypot(*u))
                    a, lado = v @ u / L, np.abs(v[:, 0] * u[1] - v[:, 1] * u[0]) / L
                    bajo = P[:, 2] <= np.maximum(a - G.RADIO, 0.0) * cz / (L - G.RADIO) + 1e-6
                    fuera = lado >= G.RADIO * np.clip(1 - a / L, 0.0, 1.0)
                    atras = (a < 0) & (np.hypot(v[:, 0], v[:, 1]) >= G.RADIO)
                    if not (bajo | fuera | atras).all():
                        return True
    return False


def test_una_mata_no_tapa_ninguna_bola_desde_sus_camaras():
    """Delante, a los lados y detrás de la primera junta, con una mata y con una brizna derecha, que solo llega lejos de
    su pie cuando se inclina."""
    rng = np.random.default_rng(7)
    for V in (G.mata([(0, 0, 0.05, 1)], rng, largo=(8.0, 14.0))[0], np.array([[0.0, 0.0, z] for z in range(11)])):
        alto, alcance = G.medidas(V)
        tt = []
        for x, y in ((-105.0, 72.0), (-95.0, 65.0), (-100.0, 54.0), (-69.0, 90.0), (-84.0, 66.0), (-95.0, 35.0), (-70.0, 72.0), (-40.0, 52.0), (-45.0, -30.0)):
            t = float(G.limite("cocina", x, y, alto, alcance))
            tt.append(t * alto / G.TOPE)
            assert t <= G.TOPE / alto + 1e-9 and not _tapa(V, t, x, y), (x, y, t)
        # Delante, corta; detrás y lejos del pasillo, entera.
        assert 0 < min(tt[:3]) < 0.4 and max(tt[:3]) < 1.0 and max(tt[7:]) == pytest.approx(1.0)


def test_donde_el_pasto_queda_corto_va_mas_tupido(plantillas, monkeypatch):
    p = _pasto("cocina", plantillas)
    monkeypatch.setattr(G, "TUPIDO", 1e-9)
    q = _pasto("cocina", plantillas)
    altos = np.array([G.medidas(V)[0] for V, _ in plantillas])
    n = len(q["pos"])
    assert all(np.array_equal(p[k][:n], q[k]) for k in p)          # las cortas van de más: no mueven a las otras
    d = G.lejos_de_la_junta("cocina", *p["pos"][n:, :2].T)
    alto = (p["tam"] * altos[p["cual"]])[n:]
    assert len(d) > 400 and 0.0 < d.min() and (d < 40).sum() > 250
    assert np.median(alto) < 6.0 and alto.min() > 0.69
    # Solo donde el pasto no puede crecer entero.
    M = np.array([G.medidas(V) for V, _ in plantillas])[p["cual"][n:]]
    assert (G.limite("cocina", *p["pos"][n:, :2].T, M[:, 0], M[:, 1]) < 0.8).all()
    monkeypatch.undo()
    assert G.ACOSTADAS.get("comedor") is None


def test_las_hojas_van_al_pie_de_los_arboles_y_lejos_de_la_junta(secas):
    l = U.lugar("comedor")
    arboles = [(o.datos["en"][0], o.datos["en"][1], o.datos["r"]) for o in l.objetos if o.tipo == "arbol"]
    R = l.tierra.get("cerca", 700.0)
    p, q = (G.hojas("comedor", R, arboles, [], G.HOJAS) for _ in range(2))
    assert all(np.array_equal(p[k], q[k]) for k in p) and p["cual"].max() == G.HOJAS - 1
    d = np.min([np.hypot(*(p["pos"][:, :2] - a[:2]).T) - a[2] for a in arboles], axis=0)
    assert d.min() > 0 and (d < 70).sum() / len(d) > 0.2
    c = G.hojas("cocina", 450.0, [], [], G.HOJAS)
    assert G.lejos_de_la_junta("cocina", *c["pos"][:, :2].T).min() > G.HOJA
    assert max(G.medidas(V)[1] * 1.25 for V in secas) < G.HOJA


def test_las_cajas_de_un_atlas_son_sus_briznas():
    op = np.zeros((256, 256), np.float32)
    op[10:250, 20:40] = 1.0      # una brizna
    op[30:200, 100:130] = 1.0    # otra
    op[220:224, 200:204] = 1.0   # una mota y un pedacito suelto: no
    op[20:40, 200:220] = 1.0
    cajas = G.componentes(op)
    assert len(cajas) == 2
    assert cajas[0] == pytest.approx((100 / 256, 30 / 256, 130 / 256, 200 / 256))
    with pytest.raises(ValueError):
        G.componentes(np.zeros((64, 64), np.float32))
    V, F, uv = G.mata(cajas, np.random.default_rng(1))
    assert F.max() == len(V) - 1 == len(uv) - 1 and V[:, 2].min() >= 0.0 and 0 <= uv.min() and uv.max() <= 1


# --------------------------------------------------------------------------
# Las huellas y los recursos
# --------------------------------------------------------------------------
def test_el_pasto_va_en_la_huella_del_dibujo_y_no_en_la_del_motor():
    from nudos import cache
    assert "nudos/pasto.py" in armado.CODIGO_PRACTICA and "render/blender/utileria.py" in armado.CODIGO_PRACTICA
    motor = video.CODIGO_PRACTICA + video.CODIGO_TOLDO + video.CODIGO_FALLAS
    assert not {"nudos/pasto.py", "nudos/aspecto.py", "render/blender/utileria.py"} & set(motor)
    assert not {"nudos.pasto", "nudos.aspecto"} & set(cache.cierre("nudos.animar"))


def test_cada_mapa_de_ambientcg_que_usa_blender_esta_en_el_registro():
    fuente = (RAIZ / "render" / "blender" / "utileria.py").read_text(encoding="utf-8")
    assert 'AMBIENTCG = "texturas/{0}/{0}_2K-JPG_{1}.jpg"' in fuente
    usa = {(c, t) for c, *_ in G.ATLAS for t in ("Color", "Opacity", "Roughness", "NormalGL")}
    usa |= {(G.ATLAS_HOJA, t) for t in ("Color", "Opacity", "Roughness", "NormalGL")}
    usa |= {("Wood096", t) for t in ("Color", "Roughness", "Displacement")}
    claves = {f"texturas/{c}/{c}_2K-JPG_{t}.jpg" for c, t in usa}
    assert claves == {k for k in REGISTRO if "_2K-JPG_" in k}
    for k in claves:
        assert REGISTRO[k]["licencia"] == "CC0" and len(REGISTRO[k]["sha256"]) == 64 and REGISTRO[k]["url"].startswith("https://ambientcg.com/")


def test_los_mapas_de_ambientcg_son_los_del_registro():
    if not (recursos.carpeta() / "texturas" / "Foliage001").exists():
        pytest.skip("sin recursos/")
    for k in REGISTRO:
        if "_2K-JPG_" in k:
            recursos.recurso(k, comprobar=True)


# --------------------------------------------------------------------------
# La exposición
# --------------------------------------------------------------------------
def test_el_campamento_lleva_su_exposicion_y_el_estudio_no():
    assert aspecto.AJUSTES_ESCENA["campamento"]["exposicion"] == 0.5
    assert aspecto.AJUSTES_ESCENA["campamento"]["exposicion_practica"] == 0.75
    assert aspecto.AJUSTES_ESCENA["estudio"]["exposicion"] == 0.0
    assert "exposicion_practica" not in aspecto.AJUSTES_ESCENA["estudio"]


@pytest.fixture
def blender(monkeypatch):
    """render/blender/utileria.py con un bpy de mentira."""
    for n in ("bpy", "mathutils"):
        monkeypatch.setitem(sys.modules, n, MagicMock())
    for n in ("aspecto", "escena"):
        monkeypatch.delitem(sys.modules, n, raising=False)
    monkeypatch.setattr(sys, "path", list(sys.path))
    s = importlib.util.spec_from_file_location("utileria_de_prueba", RAIZ / "render" / "blender" / "utileria.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    yield m
    for n in ("aspecto", "escena"):
        sys.modules.pop(n, None)


def test_en_la_practica_va_con_su_exposicion(blender, tmp_path, monkeypatch):
    visto = []
    monkeypatch.setattr(blender, "armar", lambda escena, a, L, carpeta: visto.append(escena.view_settings.exposure))
    monkeypatch.setattr(blender.asp, "motor", lambda *_: None)
    a = {**aspecto.AJUSTES_ESCENA["campamento"]}
    viejo = {k: v for k, v in a.items() if k != "exposicion_practica"}
    lote = tmp_path / "lote.json"
    lote.write_text(json.dumps({"motor": "BLENDER_EEVEE", "ajustes": {}, "ancho": 64, "alto": 36, "salida": str(tmp_path),
                                "lugares": [{"aspecto": x, "tomas": []} for x in (a, viejo, a)]}), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["blender", "--", "--lote", str(lote)])
    blender.main()
    assert visto == [0.75, 0.5, 0.75]


def test_la_calibracion_de_la_tierra_apaga_la_exposicion_y_la_devuelve(blender, tmp_path):
    escena, ob, en = MagicMock(), MagicMock(), []
    escena.view_settings.exposure = 0.75
    escena.view_settings.view_transform = "AgX"

    def dibuja(**_):
        en.append((escena.view_settings.exposure, escena.view_settings.view_transform))
        (tmp_path / "_calibra.exr").write_bytes(b"x")
    blender.bpy.ops.render.render = dibuja
    img = blender.bpy.data.images.load.return_value
    img.size = (48, 27)
    img.pixels.foreach_get = lambda px: px.fill(0.5)
    ob.data.materials = [object()]
    blender.principled = lambda nombre: (MagicMock(), MagicMock(), MagicMock())
    medio = blender.calibrar(escena, ob, (1.0, 0.0), str(tmp_path))
    assert np.allclose(medio, 0.5) and en == [(0.0, "Standard")]
    assert escena.view_settings.exposure == 0.75 and escena.view_settings.view_transform == "AgX"
