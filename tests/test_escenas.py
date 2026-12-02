"""Las formas de «En la práctica» (nudos/escenas.py) y sus recursos. Sin Blender y sin motor: lo que no se puede mover (el radio
con que choca la cuerda, el suelo donde se apoya, que nada tape el nudo ni quede detrás de la cuerda) se comprueba en las
formas, con las cámaras de planos.py, y cada comprobación, con un error puesto a propósito."""
import math
import re
import subprocess

import numpy as np
import pytest

from nudos import RAIZ, escenas as E, pasto as G, recursos, utileria as U
from test_pasto import _ap, _en, _planos, mesa, pasos  # noqa: F401 (mesa y pasos son fixtures)
from test_planos import PILOTOS

REGISTRO = recursos.registro()
CAPTURA = 212.5
LUGARES = sorted(set(U.LUGAR_DE.values()))


def _ruido(lado=256, semilla=3):
    """Un mapa de altura de mentira, que se repite: cada octava, el doble de fina."""
    r = np.random.default_rng(semilla)
    x = np.linspace(0, 2 * math.pi, lado, endpoint=False)
    h = np.zeros((lado, lado))
    for k in (2, 4, 8, 16, 32):
        for _ in range(4):
            a, b, p = r.integers(-k, k + 1), r.integers(-k, k + 1), r.uniform(0, 2 * math.pi)
            h += np.sin(a * x[None] + b * x[:, None] + p) / k
    return E.altura(h, lado)


@pytest.fixture(scope="module")
def mapa():
    return _ruido()


@pytest.fixture(scope="module")
def escaneo():
    """Un palo desenrollado de mentira: nunca más hundido que el 6 % de su radio."""
    h = _ruido(128, 7)
    return {"H": 0.94 + 0.06 * h, "largo": 60.0, "rad": 2.4}


def _objetos(clave):
    return [o.para_blender() for o in U.lugar(clave).objetos]


def _de(tipo):
    return [(clave, k, o) for clave in LUGARES for k, o in enumerate(_objetos(clave)) if o["tipo"] == tipo]


def _miran(slug, asp, ap):
    """(plano, su cámara) del video o de los reels de un nudo."""
    for e, cams in _planos(slug, ap, asp):
        for c in cams:
            yield e.clave, c


@pytest.fixture(scope="module")
def camaras(mesa):  # noqa: F811
    """Por lugar, todas las cámaras del video y de los reels: (nudo, plano, cámara)."""
    out = {clave: [] for clave in LUGARES}
    for slug in PILOTOS:
        for asp in (16 / 9, 9 / 16):
            out[U.LUGAR_DE[slug]] += [(slug, p, c) for p, c in _miran(slug, asp, _ap(slug, mesa))]
    return out


# --------------------------------------------------------------------------
# Los mapas
# --------------------------------------------------------------------------
def test_los_filtros_son_los_de_scipy(mapa):
    """Blender no tiene scipy: las crestas y el desenfoque van en numpy, y dan lo mismo."""
    from scipy import ndimage as nd
    for n in (11, 38, 46):
        assert np.array_equal(E._crestas(mapa, n), nd.maximum_filter(mapa, size=n, mode="wrap"))
    assert np.abs(E._borroso(mapa, 6.0) - nd.gaussian_filter(mapa.astype(float), 6.0, mode="wrap", truncate=8.0)).max() < 1e-3
    h = E.hondo(mapa, 20)
    assert h.min() == 0.0 and h.max() == 1.0


def test_el_modulo_no_usa_nada_que_blender_no_tenga():
    fuente = (RAIZ / "nudos" / "escenas.py").read_text(encoding="utf-8")
    assert set(re.findall(r"^\s*(?:import|from) (\S+)", fuente, re.M)) == {"__future__", "math", "pathlib", "numpy", ".", ".utileria"}


# --------------------------------------------------------------------------
# Los troncos, los palos y los postes: nada se sale del motor
# --------------------------------------------------------------------------
def _tronco_bien(o, mapa):
    d = E.tronco(o, E.hondo(mapa, 24), E.hondo(mapa, 8))
    arriba = d["Z"] >= E.LIBRE
    if (d["R"] - d["motor"])[arriba].max() > 1e-4:
        return False
    nudo = o.get("nudo", 0.0)
    franja = np.abs(d["Z"] - (nudo or 87.0)) <= (o.get("franja", 15.0) if nudo else 6.0)
    if nudo and np.abs(d["motor"][franja] - o["r"]).max() > 1e-4:
        return False
    # La cuerda se apoya en crestas: hundido, en promedio, menos de 2 mm.
    return (d["motor"] - d["R"])[franja].mean() < 0.25 and (d["motor"] - d["R"])[franja].max() <= E.HONDO_CUERDA + 1e-4


@pytest.mark.parametrize("clave,k,o", _de("arbol"))
def test_un_tronco_no_pasa_del_radio_con_que_choca_la_cuerda(clave, k, o, mapa):
    assert _tronco_bien(o, mapa)
    d = E.tronco(o, mapa, mapa)
    # Sin costura: la primera columna y la última se llevan como dos vecinas cualquiera.
    assert np.abs(d["R"][:, 0] - d["R"][:, -1]).mean() < 4 * np.abs(np.diff(d["R"], axis=1)).mean()
    assert d["uv"].shape == (d["F"].size, 2) and np.array_equal(d["V"], E.tronco(o, mapa, mapa)["V"])


@pytest.mark.parametrize("cual,valor", [("HONDO_TRONCO", -0.9), ("HONDO_CUERDA", -0.4), ("HONDO_CUERDA", 1.5)])
def test_si_la_corteza_sale_o_se_hunde_de_mas_se_sabe(cual, valor, mapa, monkeypatch):
    monkeypatch.setattr(E, cual, valor)
    assert not _tronco_bien(next(o for c, _, o in _de("arbol") if o.get("nudo")), mapa)


def _palo_bien(d, r, L):
    V, F, punta = d["V"], d["F"], d["punta"] == 1
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    c = V[F].mean(1)
    lado = ~punta & (np.abs(n[:, 2]) < 0.2 * np.linalg.norm(n, axis=1))
    arriba = punta & (c[:, 2] > L / 2)
    usados = np.unique(F[punta])
    # El borde de cada punta es el del costado: si no, queda una rendija oscura.
    costado = V[np.unique(F[~punta])]
    orilla = V[usados][np.abs(np.hypot(*V[usados][:, :2].T) - np.hypot(*V[usados][:, :2].T).max()) < 0.12 * r]
    sueltos = min(np.linalg.norm(costado[np.abs(costado[:, 2] - z) < 1e-9][:, None] - orilla[np.abs(orilla[:, 2] - z) < 1e-9][None], axis=2).min(0).max() for z in (0.0, L))
    return (d["R"].max() <= r + 1e-5 and abs(V[:, 2].min()) < 1e-9 and abs(V[:, 2].max() - L) < 1e-9
            and np.hypot(*V[usados][:, :2].T).max() <= r + 1e-5 and (n[lado, :2] * c[lado, :2]).sum(1).min() > 0
            and (n[arriba, 2] > 0).mean() > 0.99 and (n[punta & ~arriba, 2] < 0).mean() > 0.99 and sueltos < 0.12 * r
            and d["uv"].shape == (F.size, 2))


@pytest.mark.parametrize("clave,k,o", [x for x in _de("palo") if not x[2]["nombre"].startswith("tablero") or x[2]["nombre"] in ("tablero-1", "tablero-31")])
def test_un_palo_no_pasa_del_radio_del_motor_ni_esta_rajado(clave, k, o, escaneo):
    L = float(np.linalg.norm(np.subtract(o["b"], o["a"])))
    for fino in (True, False):
        d = E.palo(o, escaneo, 100 + k, fino)
        assert _palo_bien(d, o["r"], L) and d["hundido"] >= E.SIN_GRIETAS
    assert np.array_equal(d["V"], E.palo(o, escaneo, 100 + k, False)["V"])


@pytest.mark.parametrize("clave,k,o", _de("poste"))
def test_un_poste_no_pasa_del_radio_del_motor(clave, k, o, mapa, monkeypatch):
    L = o["alto"] + E.BAJO_TIERRA
    d = E.poste(o, E.hondo(mapa, 20), 11 + k)
    assert _palo_bien(d, o["r"], L) and len(d["mez"]) == len(d["V"]) and (d["r"] - d["R"]).max() < 0.75
    monkeypatch.setattr(E, "HONDO_SAUCE", -0.5)
    assert not _palo_bien(E.poste(o, E.hondo(mapa, 20), 11 + k), o["r"], L)


def test_un_palo_rajado_se_sabe(escaneo):
    """Regla del 1 dic: ningún palo se ve rajado. Una grieta en el escaneado se ve en lo hundido."""
    o = _de("palo")[0][2]
    H = escaneo["H"].copy()
    H[:, 40:43] = 0.7
    assert E.palo(o, {**escaneo, "H": H}, 1)["hundido"] < E.SIN_GRIETAS


@pytest.mark.parametrize("cual", E.ESCANEOS)
def test_los_palos_de_megascans_no_tienen_grietas(cual):
    if not (recursos.carpeta() / E.ESCANEO.format(cual)).exists():
        pytest.skip("sin los palos de Megascans, que no se reparten")
    m = E.escaneo(recursos.carpeta(), cual)
    assert m["H"].min() >= 0.93 and m["H"].max() <= 1.2 and m["largo"] > 20 * m["rad"]


@pytest.mark.parametrize("slug", sorted(U.LUGAR_DE))
def test_cada_palo_es_siempre_el_mismo(slug):
    """El escaneado y el pedazo de un palo salen de su lugar en la lista de objetos: lo que una escena no lleva va después de
    los palos y los postes, así que no los corre."""
    l = U.lugar(U.LUGAR_DE[slug])
    todos = [o.nombre for o in l.objetos]
    suyos = [o.nombre for o in l.objetos if l.solo.get(o.nombre, slug) == slug]
    for o in l.objetos:
        if o.tipo in ("palo", "poste"):
            assert suyos.index(o.nombre) == todos.index(o.nombre)


# --------------------------------------------------------------------------
# El suelo y el tazón
# --------------------------------------------------------------------------
def _suelo_bien(clave, mapa):
    ob = _objetos(clave)
    d = E.suelo(clave, ob, mapa)
    x, y = d["V"][:, 0], d["V"][:, 1]
    z = d["V"][:, 2] - E.alto_tazon(np.hypot(x, y) - E.atras(clave, x, y))
    apoyado = E.lejos_de_todo(clave, ob, x, y) < 1.5
    junta = E.lejos_de_la_junta(clave, x, y) < 1.5
    return z.max() <= 1e-9 and np.abs(z[apoyado | junta]).max(initial=0.0) < 1e-9 and apoyado.sum() > 100 and z.min() > -E.SUBE - E.BAJA - 1e-9


@pytest.mark.parametrize("clave", LUGARES)
def test_el_suelo_nunca_pasa_de_cero_y_esta_en_cero_donde_se_apoya_algo(clave, mapa, monkeypatch):
    assert _suelo_bien(clave, mapa)
    monkeypatch.setattr(E, "SUBE", -1.0)
    assert not _suelo_bien(clave, mapa)
    monkeypatch.undo()
    monkeypatch.setattr(E, "lejos_de_todo", lambda clave, ob, x, y: np.full(np.broadcast(x, y).shape, 99.0))
    d = E.suelo(clave, _objetos(clave), mapa)
    monkeypatch.undo()
    x, y = d["V"][:, 0], d["V"][:, 1]
    assert np.abs(d["V"][E.lejos_de_todo(clave, _objetos(clave), x, y) < 1.5][:, 2]).max() > 0.5


@pytest.mark.parametrize("clave", LUGARES)
def test_el_fondo_sigue_la_misma_curva_que_el_suelo(clave, mapa):
    V, F = E.fondo(clave)
    r = np.hypot(V[:, 0], V[:, 1]) - E.atras(clave, V[:, 0], V[:, 1])
    m = (V[:, 2] < E.R1 - E.R0 - 1.0) & (r < E.R1 - 1.0)
    assert np.abs(V[m, 2] - E.alto_tazon(r[m])).max() < 1e-6 and r[m].min() < E.JUNTA
    assert F.max() == len(V) - 1 and V[:, 2].max() > E.CIELO


def _adentro(clave, cams):
    """Lo que le falta a la cámara peor puesta para salirse de la parte plana del tazón."""
    return min(E.R0 + 100.0 + float(E.atras(clave, c["pos"][0], c["pos"][1])) - math.hypot(*c["pos"][:2]) for _, _, c in cams)


@pytest.mark.parametrize("clave", LUGARES)
def test_toda_camara_queda_adentro_del_tazon(clave, camaras, monkeypatch):
    """Si no, se ve la pared por afuera en lugar del lugar (el reel del as de guía, 1 dic)."""
    assert _adentro(clave, camaras[clave]) > 0
    if clave in E.ATRAS:
        monkeypatch.setattr(E, "ATRAS", {})
        assert _adentro(clave, camaras[clave]) < 0


def _rayos(c, n=15):
    """Las miradas de un cuadro: de dónde salen y hacia dónde van."""
    pos, mira = np.asarray(c["pos"], float), np.asarray(c["target"], float)
    f = (mira - pos) / np.linalg.norm(mira - pos)
    u = np.cross(f, [0.0, 0.0, 1.0])
    u /= np.linalg.norm(u)
    t = math.tan(math.radians(c["fov"]) / 2)
    a, b = np.meshgrid(np.linspace(-1, 1, n) * t * c["aspecto"], np.linspace(-1, 1, n) * t)
    return pos, (f + a[..., None] * u + b[..., None] * np.cross(u, f)).reshape(-1, 3)


def _donde_pega(c, R):
    """Dónde llega cada mirada: al suelo (z = 0) o a la pared de radio R."""
    pos, d = _rayos(c)
    A, B, C = (d[:, :2] ** 2).sum(1), d[:, :2] @ pos[:2], pos[:2] @ pos[:2] - R * R
    s = (-B + np.sqrt(np.maximum(B * B - A * C, 0.0))) / A
    s = np.minimum(s, np.where(d[:, 2] < 0, -pos[2] / np.minimum(d[:, 2], -1e-12), np.inf))
    return pos + s[:, None] * d


@pytest.mark.parametrize("clave", LUGARES)
def test_la_franja_de_la_foto_alcanza_para_todo_lo_que_se_ve(clave, camaras):
    """La foto de 16K va recortada (E.FRANJA): por arriba, hasta el follaje que se ve en la pared; por abajo, hasta antes de donde
    el suelo pasa a ser la foto tal cual."""
    alto = 0.0
    for _, _, c in camaras[clave][::3]:
        q = _donde_pega(c, E.R1 if math.hypot(*c["pos"][:2]) < E.R0 + 100.0 else E.R1 + E.ATRAS[clave][1])
        alto = max(alto, float(np.degrees(np.arctan2(q[:, 2] - CAPTURA, np.hypot(q[:, 0], q[:, 1]))).max()))
    assert 15.0 < alto < E.FRANJA[1] - 3.0
    assert -math.degrees(math.atan2(CAPTURA, E.LEJOS[0])) > E.FRANJA[0] + 6.0


def test_nadie_mira_hacia_donde_el_tazon_va_mas_atras(camaras):
    """Menos la cámara que se aleja: lo demás se ve como si no estuviera."""
    for slug, plano, c in camaras["comedor"][::2]:
        if math.hypot(*c["pos"][:2]) > E.R1:
            continue
        q = _donde_pega(c, E.R1)
        q = q[np.hypot(q[:, 0], q[:, 1]) > E.R0]
        assert E.atras("comedor", q[:, 0], q[:, 1]).max(initial=0.0) < 1.0, (plano, c["pos"])


def test_la_foto_corrida_cae_donde_no_se_ve_estirada(camaras):
    az, corre, desde, hasta = E.CORRIDA["comedor"]
    u = np.array([math.cos(math.radians(az)), math.sin(math.radians(az))])
    vistos = 0
    for _, _, c in camaras["comedor"]:
        q = _donde_pega(c, 2500.0)
        q = q[q[:, 2] < 1.0][:, :2]
        q = q[q @ u > hasta]
        vistos += len(q)
        if len(q):
            assert np.hypot(*(q - corre * u).T).max() < 950.0
    assert vistos > 50


# --------------------------------------------------------------------------
# El césped
# --------------------------------------------------------------------------
def test_las_camaras_de_las_que_sale_el_cesped_son_las_del_video(camaras):
    """Toda cámara del video y del reel ve césped hasta donde crece, con la densidad que le toca; y ninguna escrita sobra: todas
    están a menos de 70 d de una del video y miran casi hacia lo mismo."""
    assert set(E.MIRAN) == set(LUGARES)
    for clave in LUGARES:
        miran = np.asarray(E.MIRAN[clave], float)
        sobran = np.ones(len(miran), bool)
        for slug, plano, c in camaras[clave]:
            v = np.asarray(c["target"], float) - c["pos"]
            giro = np.abs((miran[:, 3] - math.degrees(math.atan2(v[1], v[0])) + 180.0) % 360.0 - 180.0)
            sobran &= ~((np.linalg.norm(miran[:, :3] - c["pos"], axis=1) < 70.0) & (giro < 25.0))
            q = _donde_pega(c, E.R1 + E.ATRAS.get(clave, (0, 0.0))[1])
            q = q[(q[:, 2] < 1.0) & (np.linalg.norm(q - c["pos"], axis=1) < E.NIVELES[-1][0] - 60.0)]
            if not len(q):
                continue
            d = E.distancia(E.MIRAN[clave], q[:, 0], q[:, 1])
            # Nunca queda más lejos de lo que está de verdad: el césped no es más ralo de lo que le toca.
            assert (d - np.linalg.norm(q - c["pos"], axis=1)).max() < 75.0, (slug, plano, np.round(c["pos"]).tolist())
        assert not sobran.any(), miran[sobran]


def test_una_camara_nueva_que_no_esta_escrita_se_sabe(camaras):
    _, _, c = camaras["cocina"][0]
    otra = {**c, "pos": np.asarray(c["pos"]) * [-1.0, -3.0, 1.0] + [0.0, -300.0, 0.0], "target": (0.0, -900.0, 0.0)}
    q = _donde_pega(otra, E.R1)
    q = q[(q[:, 2] < 1.0)]
    assert (E.distancia(E.MIRAN["cocina"], q[:, 0], q[:, 1]) - np.linalg.norm(q - otra["pos"], axis=1)).max() > 300.0


@pytest.fixture(scope="module")
def cesped(mapa):
    """Las briznas de cerca de las juntas acostadas de la cocina."""
    return _briznas_cerca(mapa)


def _briznas_cerca(mapa):
    ob = _objetos("cocina")
    out = []
    for nivel, x, y, tam, seca, ojo in E.matas("cocina", E.MIRAN["cocina"], E.estorbos(ob)):
        m = G.lejos_de_la_junta("cocina", x, y) < 60.0
        out.append((nivel, x[m], y[m], tam[m], seca[m], ojo[m]))
    out = [p for p in out if len(p[1])]
    return np.vstack([V for _, V, _, _ in E.briznas("cocina", out, lambda x, y: E.relieve("cocina", ob, mapa, x, y))]).astype(float)


def _tapan_la_junta(V):
    """Cuántos vértices quedan en el cono de una bola de la junta a una de las cámaras que la miran."""
    tapan = 0
    for bx, by, cams in G._bolas("cocina"):
        cerca = V[np.hypot(V[:, 0] - bx, V[:, 1] - by) < 120.0]
        b = np.array([bx, by, 0.0])
        for q in cams:
            w = cerca[(cerca[:, 2] > 0.02) & (cerca[:, 2] < q[2] - 0.5)]
            v = w - np.array(q)
            w, v = w[v[:, 2] < -1e-6], v[v[:, 2] < -1e-6]
            # De la brizna, por la mirada, hasta el suelo: ¿pasa a menos de RADIO de la bola?
            e = v * (w[:, 2] / -v[:, 2])[:, None]
            u = np.clip(((b - w) * e).sum(1) / np.maximum((e * e).sum(1), 1e-12), 0.0, 1.0)
            d = np.linalg.norm(w + u[:, None] * e - b, axis=1)
            tapan += int(((d < 0.98 * G.RADIO) & (np.hypot(w[:, 0] - bx, w[:, 1] - by) > G.RADIO)).sum())
    return tapan


def test_ninguna_brizna_tapa_un_nudo_ni_pasa_del_tope(cesped):
    assert len(cesped) > 50_000 and cesped[:, 2].max() < G.TOPE and _tapan_la_junta(cesped) == 0


def test_sin_las_reglas_las_briznas_tapan_el_nudo(mapa, monkeypatch):
    monkeypatch.setattr(G, "limite", lambda clave, x, y, alto, alcance: np.full(np.shape(x), 9.0))
    assert _tapan_la_junta(_briznas_cerca(mapa)) > 1000


def test_casi_ninguna_brizna_atraviesa_un_palo_acostado(cesped):
    metidos = 0
    for a, b, r in G.PALOS["cocina"]:
        a, b = np.asarray(a), np.asarray(b)
        u = np.clip((cesped[:, :2] - a) @ (b - a) / float(np.dot(b - a, b - a)), 0, 1)
        d = np.linalg.norm(cesped[:, :2] - a - u[:, None] * (b - a), axis=1)
        metidos += int((np.hypot(d, cesped[:, 2] - r) < r - 0.1).sum())
    assert metidos < 1e-3 * len(cesped)


def test_el_cesped_es_siempre_el_mismo_y_solo_crece_donde_se_ve():
    ex = E.estorbos(_objetos("comedor"))
    a, b = (E.matas("comedor", E.MIRAN["comedor"], ex) for _ in range(2))
    assert len(a) == 3 and all(np.array_equal(x, y) for p, q in zip(a, b) for x, y in zip(p, q))
    for nivel, x, y, *_ in a:
        d = E.distancia(E.MIRAN["comedor"], x, y)
        assert d.max() < E.NIVELES[nivel][0] and not G.tapado("comedor", x, y).any() and G.libres(x, y, ex).all()
    # Detrás de las cámaras no crece nada: entre todas, menos de la mitad de lo que habría sin mirar hacia dónde ven.
    todas = E.matas("comedor", [(*m[:4], 180.0) for m in E.MIRAN["comedor"]], ex)
    assert sum(len(p[1]) for p in a) < 0.75 * sum(len(p[1]) for p in todas)


def test_en_celdas_no_se_pierde_ni_se_repite_ninguna_brizna():
    V = np.random.default_rng(2).uniform(-400, 400, (900, 3))
    F = np.arange(900).reshape(-1, 3)
    t = np.random.default_rng(3).uniform(0, 1, (900, 3))
    partes = list(E.en_celdas(V, F, t))
    assert len(partes) > 4 and sum(len(f) for _, f, _ in partes) == 300
    assert {tuple(np.round(v[f].ravel(), 6)) for v, fs, _ in partes for f in fs} == {tuple(np.round(V[f].ravel(), 6)) for f in F}


# --------------------------------------------------------------------------
# El óvalo
# --------------------------------------------------------------------------
def _hoja():
    return np.array([(0, 0, 0), (9, 0, 1), (9, 5, 3), (0, 5, 1)], float), np.array([(0, 1, 2), (0, 2, 3)]), np.zeros((4, 2)), np.array([(0, 4, 0, 2)])


def test_lo_que_llena_el_ovalo_va_a_ras_y_no_donde_pisa_la_cuerda(mapa):
    ob = _objetos("cocina")
    d = E.relleno("cocina", ob, mapa, _hoja())
    assert set(d) == {"terrones", "ramitas", "hojas"} and E.relleno("comedor", [], mapa, _hoja()) == {}
    for k, x in d.items():
        V = x["V"]
        assert V[:, 2].max() <= E.RAS and len(x["F"]) > 20 and x["F"].max() == len(V) - 1, k
        assert (E.lejos_de_la_junta("cocina", V[:, 0], V[:, 1]) > 0.0).all(), k
    # Los terrones, de 1 a 2 mm: más grandes parecían piedras, y las piedras las dejó afuera.
    t = d["terrones"]["V"].reshape(-1, 12, 3)
    assert np.percentile(np.ptp(t, axis=1).max(1), 90) < 0.5


def test_el_suelo_del_ovalo_esta_en_cero_donde_pisa_la_cuerda(mesa, pasos, mapa, monkeypatch):  # noqa: F811
    """Donde el amarre terminado toca la tierra, el suelo no se hunde: si no, la cuerda flotaría. (Con los 2134 cuadros del
    motor, lo mismo: 1 dic.)"""
    P = _en(mesa.juntas[0]["matriz"][0], pasos[-1])
    toca = P[P[:, 2] - 0.5 < 0.3]
    lejos = lambda: E.lejos_de_la_junta("cocina", toca[:, 0], toca[:, 1]).max()    # noqa: E731
    assert len(toca) > 100 and lejos() < 1.0
    assert np.abs(E.relieve("cocina", _objetos("cocina"), mapa, toca[:, 0], toca[:, 1])).max() < 0.15
    # En lo demás del óvalo, sí: es lo que se llena.
    x, y = np.meshgrid(np.linspace(-82.0, -60.0, 60), np.linspace(34.0, 58.0, 60))
    m = G.lejos_de_la_junta("cocina", x, y) < 0.0
    assert (E.relieve("cocina", _objetos("cocina"), mapa, x, y)[m] < -0.1).mean() > 0.15
    monkeypatch.setattr(E, "PISA", {"cocina": tuple((a + 9.0, b + 9.0, c + 9.0, d + 9.0) for a, b, c, d in E.PISA["cocina"])})
    assert lejos() > 4.0


# --------------------------------------------------------------------------
# Lo que crece y lo caído
# --------------------------------------------------------------------------
@pytest.mark.parametrize("clave", LUGARES)
def test_una_planta_no_tapa_un_nudo_ni_queda_pegada_a_una_camara(clave):
    ob = _objetos(clave)
    ex = [(*o["en"], o["r"] * 1.9) for o in ob if o["tipo"] == "arbol"]
    x, y = E.sitios(clave, ob, ex, 900, 620.0, np.random.default_rng(1), 9.0, 9.0)
    assert len(x) > 50 and (G.lejos_de_la_junta(clave, x, y) > 8.0).all() and not G.tapado(clave, x, y).any()
    assert (G.limite(clave, x, y, np.full(len(x), 9.0), np.full(len(x), 9.0)) >= 1.0).all()
    assert min(np.hypot(x - c[0], y - c[1]).min() for c in E.MIRAN[clave]) > 34.0
    p = E.regados(4, x, y, np.zeros(len(x)), np.full(len(x), 0.3), np.random.default_rng(2))
    assert len(p["pos"]) == len(x) and p["cual"].max() == 3 and np.abs(p["giro"][:, :2]).max() <= 0.05


def _detras(arbustos, cams):
    """Cuántas veces un arbusto queda detrás de la cumbrera (o a menos de 10 px de 1080) en las cámaras que la miran."""
    l = U.lugar("comedor")
    a, b = (next(o.datos for o in l.objetos if o.nombre == n) for n in ("arbol-a", "arbol-b"))
    z = a["nudo"]
    t = np.linspace(0, 1, 400)[:, None]
    cuerda = np.column_stack([np.asarray(a["en"])[None] * (1 - t) + np.asarray(b["en"])[None] * t, np.full(400, z)])
    n = 0
    for _, plano, c in cams:
        pos, mira = np.asarray(c["pos"], float), np.asarray(c["target"], float)
        f = (mira - pos) / np.linalg.norm(mira - pos)
        u = np.cross(f, [0.0, 0.0, 1.0])
        u /= np.linalg.norm(u)
        E_ = np.array([u, np.cross(u, f), f])
        k = 540.0 / math.tan(math.radians(c["fov"]) / 2)

        def ver(P):
            q = (P - pos) @ E_.T
            q = q[q[:, 2] > 5.0]
            q = q[:, :2] / q[:, 2:] * k
            return q[(np.abs(q[:, 0]) < 540.0 * c["aspecto"]) & (np.abs(q[:, 1]) < 540.0)]

        q = ver(cuerda)
        if len(q) < 2:
            continue
        for _, az, d, esc, _ in arbustos:
            pie = np.array([d * math.cos(math.radians(az)), d * math.sin(math.radians(az)), float(E.alto_tazon(d))])
            r, h = 100.0 * esc, 200.0 * esc          # la mata más ancha y la más alta de `shrub_02`
            th, zz = np.meshgrid(np.linspace(0, 2 * math.pi, 12), np.linspace(0, h, 8))
            m = ver(pie + np.stack([r * np.cos(th), r * np.sin(th), zz], -1).reshape(-1, 3))
            if len(m) and (np.abs(m[:, None] - q[None]).max(2).min() < 10.0):
                n += 1
    return n


def test_ningun_arbusto_queda_detras_de_la_cumbrera(camaras):
    cams = [x for x in camaras["comedor"] if x[1] in ("atar", "tensar")]
    assert cams and _detras(E.ARBUSTOS["comedor"], cams) == 0
    # El que salió (Gabriel lo vio en el clip del 1 dic) se sabe.
    assert _detras([(0, -12.0, 1030.0, 1.2, 260.0)], cams) > 0
    assert set(E.ARBUSTOS) == set(LUGARES)


# --------------------------------------------------------------------------
# El lente
# --------------------------------------------------------------------------
def test_la_abertura_es_la_de_siempre_de_cerca_y_se_abre_de_lejos_poco_a_poco():
    foco = np.linspace(20.0, 2500.0, 2000)
    f = np.array([E.abertura(x, 34.0) for x in foco])
    assert E.abertura(69.0, 34.0) == E.abertura(330.0, 34.0) == 11.0 and E.abertura(1800.0, 34.0) == 2.8
    assert np.all(np.diff(f) <= 1e-12) and np.abs(np.diff(f)).max() < 0.06
    assert E.abertura(69.0, 34.0, 8.0) == 8.0


# --------------------------------------------------------------------------
# Los recursos
# --------------------------------------------------------------------------
def _fuente():
    return (RAIZ / "render" / "blender" / "utileria.py").read_text(encoding="utf-8")


def test_cada_archivo_nuevo_que_usa_blender_esta_en_el_registro():
    usa = {"texturas/je_gray_02/je_gray_02_16k.hdr", *(E.ESCANEO.format(c) for c in E.ESCANEOS)}
    usa |= {f"texturas/megascans/{c}-liso_{k}.jpg" for c in E.ESCANEOS for k in ("B", "N", "ORM")}
    usa |= {"texturas/megascans/hojas.npz", *(f"texturas/megascans/hojas_{k}.png" for k in ("B-O", "ORT", "N"))}
    usa |= {f"texturas/bark_bluegum/bark_bluegum_{k}_8k.jpg" for k in ("diff", "nor_gl", "arm")} | {"texturas/bark_bluegum/bark_bluegum_disp_4k.jpg"}
    usa |= {f"texturas/bark_willow_02/bark_willow_02_{k}_4k.{e}" for k, e in (("diff", "jpg"), ("nor_gl", "jpg"), ("arm", "jpg"), ("disp", "png"))}
    usa |= {f"texturas/leafy_grass/leafy_grass_{k}.jpg" for k in ("diff_4k", "nor_gl_4k", "rough_2k", "disp_2k")}
    for c, res in (("celandine_01", "4k"), ("dandelion_01", "2k"), ("grass_medium_01", "4k"), ("shrub_02", "4k")):
        usa |= {f"modelos/{c}/{c}_{res}.gltf", f"modelos/{c}/{c}.bin", f"modelos/{c}/textures/{c}_alpha_{res}.png"}
        usa |= {f"modelos/{c}/textures/{c}_{k}_{res}.jpg" for k in ("diff", "nor_gl", "arm")}
    for c in ("bark_debris_01", "dry_branches_medium_01"):
        usa |= {f"modelos/{c}/{c}_2k.gltf", f"modelos/{c}/{c}.bin", *(f"modelos/{c}/textures/{c}_{k}_2k.jpg" for k in ("diff", "nor_gl", "arm"))}
    assert usa <= set(REGISTRO), sorted(usa - set(REGISTRO))
    # Los verifica utileria.preparar antes de llamar a Blender, por cómo empiezan.
    assert all(k.startswith(("texturas/", "modelos/")) for k in usa)
    for k in usa:
        assert len(REGISTRO[k]["sha256"]) == 64 and REGISTRO[k]["bytes"] > 0
        assert REGISTRO[k]["licencia"] == "CC0" or "megascans" in k
    for carpeta in re.findall(r'"(celandine_01|dandelion_01|grass_medium_01|shrub_02|bark_debris_01|dry_branches_medium_01)"', _fuente()):
        assert any(k.startswith(f"modelos/{carpeta}/") for k in REGISTRO)


def test_lo_de_megascans_no_se_reparte():
    """La licencia de Fab: los archivos no salen de la computadora de Gabriel. Ni en git, ni en el sitio, ni en el visor."""
    suyos = [k for k in REGISTRO if "megascans" in k]
    assert len(suyos) == 12
    for k in suyos:
        d = REGISTRO[k]
        assert "no se reparte" in d["licencia"] and "no se reparte" in d["falta"] and d["autor"] == "Quixel"
        assert d["url"].startswith("https://www.fab.com/listings/")
    assert "recursos/" in (RAIZ / ".gitignore").read_text(encoding="utf-8").split()
    en_git = subprocess.run(["git", "ls-files"], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8").stdout.split("\n")
    nombres = {k.rsplit("/", 1)[1] for k in suyos}
    assert len(en_git) > 100 and not [f for f in en_git if f.rsplit("/", 1)[-1].strip('"') in nombres or "megascans" in f.lower()]
    for carpeta in ("sitio", "libro"):
        for f in (RAIZ / carpeta).rglob("*"):
            if f.suffix in (".py", ".js", ".html", ".css", ".yaml", ".json"):
                assert "megascans" not in f.read_text(encoding="utf-8", errors="replace").lower(), f


def test_si_falta_algo_de_megascans_se_dice_de_quien_es(tmp_path, monkeypatch):
    monkeypatch.setenv("NUDOS_RECURSOS", str(tmp_path))
    with pytest.raises(recursos.RecursoError, match="es de Megascans .* y no se reparte: solo lo tiene Gabriel"):
        recursos.recurso("texturas/megascans/vara-liso.npz")
    with pytest.raises(recursos.RecursoError, match="bájalo de https://dl.polyhaven.org"):
        recursos.recurso("modelos/shrub_02/shrub_02.bin")


@pytest.mark.parametrize("clave", sorted(k for k in REGISTRO if REGISTRO[k]["bajado"].isoformat() == "2026-12-01" and "sonidos" not in k))
def test_los_archivos_nuevos_son_los_del_registro(clave):
    if not (recursos.carpeta() / clave).exists():
        pytest.skip("sin recursos/")
    recursos.recurso(clave, comprobar=True)
