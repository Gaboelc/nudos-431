"""La cuenta del relleno (nudos/luz_practica.py) y la medida de su prueba (nudos/prueba_luz.py), sin Blender; y, con él, desde dónde
se mueven los objetos (render/blender/luz_practica.py)."""
import json
import subprocess

import numpy as np
import pytest

from nudos import RAIZ, blender, luz_practica as L, prueba_luz as P


def foto():
    """Mitad a la sombra y mitad al sol, con hojas claras y oscuras en las dos."""
    im = np.full((80, 160), 0.006)
    im[:, 80:] = 0.12
    im[::4, ::4] *= 0.6
    return im


def test_el_relleno_abre_la_sombra_y_deja_el_sol():
    g = L.ganancia(foto(), 0.7)
    assert np.allclose(g[:, :70], 1.7, atol=0.01) and np.allclose(g[:, 90:], 1.0, atol=0.01)
    assert (L.ganancia(foto(), 0.0) == 1.0).all()


def test_el_relleno_guarda_el_contraste_de_las_hojas_y_no_deja_halo():
    im = foto()
    out = im * L.ganancia(im, 1.6)
    assert abs(out[40, 40] / out[41, 41] - 0.6) < 0.02
    assert out[41, 77] / out[41, 41] > 0.9 and abs(out[41, 82] / out[41, 141] - 1) < 0.1


def test_cerca_del_sol_no_hay_relleno():
    im = np.full((90, 180), 0.01)
    im[60, 30] = 500.0
    p = L.lejos_del_sol(im)
    assert p.shape == im.shape and p[60, 30] == 0 and p[62, 33] == 0 and p[60, 120] == 1
    assert p[60, 29] == 0 and 0 < p[60, 46] < 1


def test_media_en_el_borde():
    x = np.arange(20.0).reshape(4, 5)
    m = L.media(x, 1)
    assert m[0, 0] == x[:2, :2].mean() and m[2, 2] == x[1:4, 1:4].mean()


def test_la_medida():
    im = np.full((100, 100, 3), 200, np.uint8)
    im[:38] = 10
    q = P.medida(im)
    assert q["negro"] == 38.0 and q["contraste"] > 50 and q["piso"] == 10


def test_el_parpadeo_no_cuenta_el_movimiento_parejo():
    x = np.tile(np.arange(100.0) / 2, (40, 1))
    parejo = P.parpadeo([x + i for i in range(6)])
    salta = P.parpadeo([x + 3 * (i == 3) for i in range(6)])
    assert parejo == {"media": 0.0, "peor": 0.0, "todo": 0.0}
    assert salta["peor"] == 3.0 and salta["todo"] == 3.0


def test_los_siete_son_los_lugares_que_faltaban():
    from nudos import lugares
    assert set(P.SIETE) == set(lugares.LUGARES) - {"comedor", "asta"}
    for clave, (_, de_cerca) in P.SIETE.items():
        assert de_cerca in {t.nombre for t in lugares.lugar(clave).tomas[1:]}


# --------------------------------------------------------------------------
# El pasto delante de los nudos que se atan acostados
# --------------------------------------------------------------------------
# De lo que se ata en la tierra, en planta: las esquinas de la cuerda en todos sus pasos, medidas en las escenas (23 y 24 dic),
# en el orden de ACOSTADAS_33. De la vuelta de braza, la que toca la tierra al atarla y al deshacerla; de
# la aduja que cae del gancho, las vueltas y no las puntas regadas.
CUERDA = {("asta", 0): ((147.3, 164.3), (-285.3, -265.7)), ("fogon", 0): ((-74.8, -50.2), (320.6, 343.6)),
          ("lena", 0): ((122.7, 137.1), (-290.7, -265.7)), ("lena", 1): ((44.6, 56.5), (135.0, 177.5)),
          ("tienda", 0): ((127.5, 141.7), (-276.9, -244.1)), ("almacen", 0): ((-25.9, 25.9), (-50.2, -29.8)),
          ("almacen", 1): ((-8.0, 20.0), (-20.0, 5.0))}
ALTO, ALCANCE = 14.0, 7.0            # d: una mata con espiga


def _tablas(monkeypatch, despejado: bool):
    from nudos import escenas, pasto
    monkeypatch.setattr(pasto, "ACOSTADAS", dict(pasto.ACOSTADAS))
    monkeypatch.setattr(escenas, "MIRAN", {**escenas.MIRAN, **{c: [(-800.0, -950.0, 275.0, 50.0, 30.0)] for c in L.ACOSTADAS_33}})
    if despejado:
        for clave in L.ACOSTADAS_33:
            L.despejar(clave, pasto.ACOSTADAS, escenas.MIRAN)
    return pasto, escenas


def _delante(pasto, clave: str, cual: int) -> int:
    """Cuántas matas pasan por delante de la cuerda, desde alguna de sus cámaras."""
    _, mira, camaras = L.ACOSTADAS_33[clave][cual]
    m = pasto.pasto(clave, [mira], 420.0, [], [1.0], [(ALTO, ALCANCE)])
    pie, tam = np.asarray(m["pos"], float)[:, :2], np.asarray(m["tam"], float)
    (x0, x1), (y0, y1) = CUERDA[clave, cual]
    tapan = np.zeros(len(pie), bool)
    for c in np.array(camaras):
        for q in ((x, y, 3.0) for x in np.linspace(x0, x1, 5) for y in np.linspace(y0, y1, 5)):
            a = np.linspace(0.05, 1.0, 60)[:, None] * (c - np.array(q)) + np.array(q)       # del nudo a la cámara
            lejos = np.hypot(pie[:, None, 0] - a[None, :, 0], pie[:, None, 1] - a[None, :, 1])
            tapan |= ((lejos < 0.5 * ALCANCE * tam[:, None]) & (a[None, :, 2] < 0.8 * ALTO * tam[:, None])).any(axis=1)
    return int(tapan.sum())


def test_cada_nudo_acostado_tiene_su_cuerda_medida():
    assert set(CUERDA) == {(clave, i) for clave, nudos in L.ACOSTADAS_33.items() for i in range(len(nudos))}


@pytest.mark.parametrize("clave, cual", sorted(CUERDA))
def test_ninguna_mata_tapa_el_nudo_acostado(clave, cual, monkeypatch):
    """El amarre redondo salía con tres espigas por delante (23 dic), la vuelta de braza, con una
    brizna borrosa, y el tensor ajustable, con pasto en un tercio de la cuerda, y el
    adujado, con pasto en una cuarta parte (24 dic)."""
    pasto, _ = _tablas(monkeypatch, False)
    assert _delante(pasto, clave, cual) > 0
    pasto, _ = _tablas(monkeypatch, True)
    assert _delante(pasto, clave, cual) == 0


@pytest.mark.parametrize("clave, cual", sorted(CUERDA))
def test_el_suelo_de_cerca_lleva_cesped_fino(clave, cual, monkeypatch):
    _, (mx, my), _ = L.ACOSTADAS_33[clave][cual]

    def finas(escenas):
        return sum(int((np.hypot(x - mx, y - my) < 60.0).sum()) for nivel, x, y, *_ in escenas.matas(clave, escenas.MIRAN[clave], []) if nivel == 0)
    antes, ahora = finas(_tablas(monkeypatch, False)[1]), finas(_tablas(monkeypatch, True)[1])
    assert antes == 0 and ahora > 300


@pytest.mark.parametrize("clave", sorted(L.ACOSTADAS_33))
def test_ninguna_hoja_seca_cae_encima_del_nudo_acostado(clave, monkeypatch):
    """Una tapaba medio arnés (24 dic). Las demás hojas del lugar se quedan donde estaban."""
    cuerdas = [c for (lugar, _), c in CUERDA.items() if lugar == clave]

    def hojas(despejado):
        pasto, _ = _tablas(monkeypatch, despejado)
        return pasto.hojas(clave, 700.0, [], [], pasto.HOJAS, 1 / 420, 1 / 100)["pos"]
    antes, ahora = hojas(False), hojas(True)

    def fuera(P):
        """Lo que hay de cada hoja a la cuerda más cercana."""
        return np.min([np.hypot(np.maximum(np.maximum(x0 - P[:, 0], P[:, 0] - x1), 0), np.maximum(np.maximum(y0 - P[:, 1], P[:, 1] - y1), 0))
                       for (x0, x1), (y0, y1) in cuerdas], axis=0)
    assert fuera(ahora).min() > 5.0
    lejos = fuera(antes) > 40.0
    assert np.array_equal(antes[lejos], ahora[fuera(ahora) > 40.0]) and len(antes) - len(ahora) < 25 * len(cuerdas)


@pytest.mark.parametrize("clave, cual", sorted(CUERDA))
def test_junto_al_nudo_hay_cesped_y_llega_a_menos_que_la_cuerda(clave, cual, monkeypatch):
    """Sin esto, el suelo de alrededor quedaba pelado y con el borde marcado (la gestora, 24 dic)."""
    pasto, escenas = _tablas(monkeypatch, True)
    partes = escenas.matas(clave, escenas.MIRAN[clave], [])
    V = np.vstack([v.reshape(-1, 3) for _, v, _, _ in escenas.briznas(clave, partes, lambda x, y: np.zeros(len(x)))])
    d = pasto.lejos_de_la_junta(clave, V[:, 0], V[:, 1])
    (x0, x1), (y0, y1) = CUERDA[clave, cual]
    # En cada cuadrado de 2 cm de donde está el nudo hay briznas, menos debajo de lo que se apoya ahí.
    gx, gy = np.meshgrid(np.arange(x0, x1, 2.5), np.arange(y0, y1, 2.5), indexing="ij")
    libre = ~pasto.tapado(clave, gx, gy, 3.0)
    cerca = V[(V[:, 0] > x0 - 3) & (V[:, 0] < x1 + 5) & (V[:, 1] > y0 - 3) & (V[:, 1] < y1 + 5)]
    hay = np.zeros(gx.shape, int)
    np.add.at(hay, tuple(np.clip(np.floor((cerca[:, :2] - (x0, y0)) / 2.5).astype(int), 0, np.array(gx.shape) - 1).T), 1)
    assert (hay[libre] > 20).mean() > 0.97
    assert V[d < -1.0, 2].max() < 1.0          # la cuerda mide 1 d


@pytest.mark.parametrize("clave", sorted(L.ACOSTADAS_33))
def test_el_pasto_sube_poco_a_poco_desde_el_nudo(clave, monkeypatch):
    pasto, _ = _tablas(monkeypatch, True)
    for _, (mx, my), _ in L.ACOSTADAS_33[clave]:
        for g in np.linspace(0, 2 * np.pi, 24, endpoint=False):
            r = np.arange(0.0, 60.0, 0.5)
            alto = np.minimum(L.alto_del_pasto(pasto, clave, mx + r * np.cos(g), my + r * np.sin(g)), L.HASTA)
            assert alto.min() == L.PISO and np.abs(alto[5:] - alto[:-5]).max() < 2.4         # en 2 cm; era de más de 3


def test_las_camaras_de_la_lena_son_las_de_sus_tomas():
    from nudos import lugares, planos
    l = lugares.lugar("lena")
    tomas = [planos.tomas(l, None, asp)[n] for asp in (16 / 9, 9 / 16) for n in ("arnes", "arnes-cerca")]
    _, mira, camaras = L.ACOSTADAS_33["lena"][0]
    assert np.allclose(camaras, [t["pos"] for t in tomas], atol=0.5)
    assert np.allclose([mira] * 4, [t["target"][:2] for t in tomas], atol=0.5)
    # La vuelta de braza se ve de cerca solo en el horizontal.
    tomas = [planos.tomas(l, None, 16 / 9)[n] for n in ("braza", "braza-cerca", "braza-suelta")]
    _, mira, camaras = L.ACOSTADAS_33["lena"][1]
    assert np.allclose(camaras[::2], [t["pos"] for t in tomas], atol=0.5)
    assert np.allclose([mira] * 2, [t["target"][:2] for t in tomas[:2]], atol=0.5)


def test_las_camaras_de_la_tienda_son_las_de_sus_tomas():
    from nudos import lugares, planos
    _, mira, camaras = L.ACOSTADAS_33["tienda"][0]
    t = planos.tomas(lugares.lugar("tienda"), None, 16 / 9)["tensor"]
    # Las de «tensor-cerca» no se comparan: esa toma sigue al nudo, que se corre por la cuerda.
    assert np.linalg.norm(np.array(camaras) - t["pos"], axis=1).min() < 2.5
    assert np.allclose(mira, t["target"][:2], atol=0.5)


def test_los_pilotos_no_llevan_nada_nuevo():
    from nudos import escenas, pasto
    acostadas, miran = dict(pasto.ACOSTADAS), dict(escenas.MIRAN)
    for clave in ("cocina", "comedor"):
        L.despejar(clave, acostadas, miran)
    assert acostadas == pasto.ACOSTADAS and miran == escenas.MIRAN
    # Y con lo de los 33 ya puesto, sus matas son las mismas.
    for clave in ("cocina", "comedor"):
        antes = escenas.matas(clave, escenas.MIRAN[clave], [])
        L._sembrar(pasto, escenas)
        L.despejar("lena", dict(acostadas), {**miran, "lena": []})
        ahora = escenas.matas(clave, escenas.MIRAN[clave], [])
        assert len(antes) == len(ahora) and all(np.array_equal(u, v) for p, q in zip(antes, ahora) for u, v in zip(p, q))


# La taza en la mesa, armada con el `armar` de verdad y sin nada más: ni tierra, ni pasto, ni luz.
_LA_TAZA = """
import json, sys
sys.path.insert(0, sys.argv[-1])
import bpy, luz_practica as lp
U = lp.U
U.asp.mundo_campamento = lambda *_: None
for x in ("tierra", "matas", "cesped", "relleno", "plantas", "hojas"):
    setattr(U, x, lambda *_: None)
U.armar(bpy.context.scene, {"hdri": ""}, {"clave": "mesa", "recursos": "", "cuerdas": [],
        "objetos": [{"nombre": "taza-1", "tipo": "taza", "en": [44.0, -24.0, 93.75], "r": 5.0}]}, "")
bases = {ob.name: base for ob, base in U.S.objetos["taza-1"]}
bpy.context.view_layer.update()
print("BASES " + json.dumps({n: [[list(f) for f in b], [list(f) for f in bpy.data.objects[n].matrix_world]] for n, b in bases.items()}))
"""


def test_blender_mueve_el_asa_con_su_taza(tmp_path):
    """El asa se pone con `location`, y `utileria.armar` la guardaba sin moverla: al bajar la taza a la mesa, el asa quedaba en el
    suelo (la mesa del amarre diagonal, 23 dic)."""
    try:
        exe = blender.ejecutable()
    except blender.BlenderError as e:
        pytest.skip(str(e))
    guion = tmp_path / "taza.py"
    guion.write_text(_LA_TAZA, encoding="utf-8")
    r = subprocess.run([exe, "--background", "--factory-startup", "--python-exit-code", "1", "--python", str(guion), "--",
                        str(RAIZ / "render" / "blender")], capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    bases = json.loads(next(x for x in r.stdout.splitlines() if x.startswith("BASES "))[6:])
    assert set(bases) == {"taza-1", "taza-1-asa"}
    for guardada, de_verdad in bases.values():
        assert np.allclose(guardada, de_verdad, atol=1e-4)
    assert np.allclose(np.array(bases["taza-1-asa"][0])[:3, 3], [50.6, -24.0, 93.75 + 2.1 * 5.0 * 0.55], atol=1e-3)
