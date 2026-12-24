"""El pasto que se mece en las escenas de los 33 (nudos/mece33.py): cuáles, en qué tomas y qué cuadros. Sin Blender y sin motor."""
import copy
import json
import math

import numpy as np
import pytest

from nudos import lugares as L, mece as M, mece33 as M3, planos as PL
from nudos.escenas33 import ESCENAS, dibujo as DI, viento as VI
from nudos.escenas33.pieza import Escena33
from nudos.fisica.viento import Campo, Racha

CON_VIENTO = {e for e, planos in PL.PLANOS.items() if any(p.pide == "viento" for p in planos)}
AMPLIO, ALTO = 16 / 9, 9 / 16
DESDE = 60              # el cuadro en que empieza a soplar en la escena de mentira


def escena(viento: bool = True) -> Escena33:
    """Una cuerda a 1 d del suelo que va de la estaca-1 de la tienda hacia su alero, quieta 1 s y con viento otros 4 s."""
    x = np.linspace(0, 1, 400)[:, None]
    P = np.array([137.5, -274.5, 1.0]) * (1 - x) + np.array([137.5, -127.0, 26.8]) * x
    n = DESDE + 240
    fases = {"paso 1": (0, DESDE), **({"viento": (DESDE, n)} if viento else {"cerrar": (DESDE, n)})}
    return Escena33([P] * n, fases, [], {}, cuerdas={"linea": {"desde": 0, "pos": np.broadcast_to(P, (n, *P.shape))}})


def camara(clave: str, toma: str, aspecto: float = AMPLIO) -> dict:
    c = PL.tomas(L.lugar(clave), None, aspecto)[toma]
    return {"pos": [float(v) for v in c["pos"]], "mira": [float(v) for v in c["target"]], "fov": float(c["fov"])}


def datos(cams, ks) -> dict:
    """El lote de un lugar con una estaca cerca y otra lejos, y un cuadro por cada cámara."""
    estaca = {"tipo": "estaca", "nombre": "estaca-1", "a": [137.5, -270.0, -24.6], "b": [137.5, -280.0, 30.5], "r": 1.5}
    lejos = {"tipo": "estaca", "nombre": "otra", "a": [5000.0, 0.0, -25.0], "b": [5000.0, 0.0, 30.0], "r": 1.5}
    return {"clave": "tienda", "objetos": [estaca, lejos], "cuerdas": [],
            "cuadros": {"toldo": None, "trabajos": [{"k": k, "camara": c} for k, c in zip(ks, cams)]}}


# --------------------------------------------------------------------------
# Qué escenas
# --------------------------------------------------------------------------
def test_toda_escena_con_viento_mece_su_pasto():
    assert {e for e in ESCENAS if e in CON_VIENTO} <= set(M3.VIENTOS)
    assert set(M3.VIENTOS) <= CON_VIENTO
    # La que falta en el motor viene en la rama de las escenas (claude/escenas-33-fila).
    assert set(M3.VIENTOS) - set(ESCENAS) <= {"viento-al-arbol"}


@pytest.mark.parametrize("nombre", sorted(set(ESCENAS) - set(M3.VIENTOS)))
def test_las_escenas_sin_viento_salen_iguales(nombre, tmp_path):
    """Su lote no cambia ni en una coma, la dibuja el guion de siempre y sus cuadros siguen con su huella."""
    c = camara("tienda", "tensor")
    for e in (escena(False), escena(True)):                         # ni aunque tuviera la fase
        d = datos([c, c], [DESDE + 100, DESDE + 200])
        antes = copy.deepcopy(d)
        assert M3.poner(d, e, nombre, tmp_path, AMPLIO, lambda _: None) is False
        assert d == antes and not list(tmp_path.iterdir())
        assert M3.clave(nombre, e, DESDE + 100, c, AMPLIO) is None


def _lote(monkeypatch, carpeta, nombre, slug, cuadros, toca=True):
    """El lote que arma nudos/escenas33/dibujo.py, sin preparar las mallas del lugar, y el guion con que se dibuja."""
    monkeypatch.setattr(L, "preparar", lambda l, *_: {"clave": l.clave, "aspecto": {}, "objetos": [], "cuerdas": []})
    monkeypatch.setattr(DI, "CHICOTES", {}, raising=False)          # las cintas de las puntas (claude/escenas-33-fila)
    if not toca:
        monkeypatch.setattr(M3, "poner", lambda *_: False)
    e = escena(nombre in M3.VIENTOS)
    monkeypatch.setattr(DI, "camaras", lambda e, n, l, cu, tomas: np.array([[*tomas[t]["pos"], *tomas[t]["target"]] for _, t in cu]))
    ruta = DI.lote(e, nombre, slug, carpeta, cuadros, 1920, 1080, 24, lambda _: None)
    orden = []
    monkeypatch.setattr(DI.subprocess, "run", lambda o, **_: orden.extend(o) or type("R", (), {"returncode": 0}))
    DI.dibujar(ruta, lambda _: None)
    texto = ruta.read_text(encoding="utf-8")
    monkeypatch.undo()
    return texto, orden[orden.index("--python") + 1].replace("\\", "/")


def test_el_dibujo_de_una_escena_sin_viento_es_el_de_siempre(monkeypatch, tmp_path):
    cuadros = [(0, "estaca-cerca"), (200, "perimetro-lejos")]
    con, guion = _lote(monkeypatch, tmp_path, "perimetro-de-estacas", "ballestrinque", cuadros)
    sin, _ = _lote(monkeypatch, tmp_path, "perimetro-de-estacas", "ballestrinque", cuadros, toca=False)
    assert con == sin and "mece" not in con
    assert guion.endswith("render/blender/viento33.py")         # el del video: sin «mece», el pasto va quieto


def test_el_dibujo_de_una_escena_con_viento_mece_solo_lo_de_cerca(monkeypatch, tmp_path):
    cuadros = [(0, "tensor-cerca"), (DESDE + 150, "tensor-cerca"), (DESDE + 151, "tensor-cerca"), (DESDE + 151, "tienda-costado")]
    texto, guion = _lote(monkeypatch, tmp_path, "viento-a-la-estaca", "tensor-ajustable", cuadros)
    d = json.loads(texto)["lugares"][0]
    assert [j["mece"] for j in d["cuadros"]["trabajos"]] == [0, 1, 2, 0]          # antes del viento y de lejos, el quieto
    assert guion.endswith("render/blender/viento33.py")
    with np.load(d["mece"]["mapas"]) as z:
        assert z["mapas"].shape == (3, M.LADO, M.LADO, 2) and not z["mapas"][0].any() and np.abs(z["mapas"][1]).max() > 0.01
        assert z["t"] == pytest.approx([0.0, 2.5, 2.5 + 1 / 60])
        assert z["focos"][1] == pytest.approx(d["cuadros"]["trabajos"][1]["camara"]["pos"])
    # Si ningún cuadro lo mece (solo la toma de lejos), también es el de siempre.
    texto, guion = _lote(monkeypatch, tmp_path, "viento-a-la-estaca", "tensor-ajustable", cuadros[3:])
    assert "mece" not in texto


# --------------------------------------------------------------------------
# Qué tomas
# --------------------------------------------------------------------------
@pytest.mark.parametrize("clave, cerca, lejos", [
    ("tienda", ("tensor", "tensor-cerca", "viento-tela", "anilla", "anilla-cerca", "anilla-tensa"),
     ("tienda-costado", "arbol-viento", "arbol-lejos")),
    ("comedor", ("esquina-poste",), ("ojal-cerca", "esquina-alta", "poste-lejos")),
    ("asta", (), ("asta-medio", "amarres-cerca", "amarres", "bandera"))])
def test_las_tomas_de_lejos(clave, cerca, lejos):
    assert [t for t in cerca if M3.de_lejos(camara(clave, t), AMPLIO)] == []
    assert [t for t in lejos if not M3.de_lejos(camara(clave, t), AMPLIO)] == []
    assert [t for t in lejos if not M3.de_lejos(camara(clave, t, ALTO), ALTO)] == []


def test_el_suelo_mas_cercano_que_se_ve():
    c = {"pos": [0.0, 0.0, 100.0], "mira": [100.0, 0.0, 0.0], "fov": 34.0}
    assert M3.pasto_a(c, AMPLIO) == pytest.approx(100.0 / math.sin(math.radians(45 + 17)), rel=1e-3)
    assert M3.pasto_a({**c, "mira": [100.0, 0.0, 200.0]}, AMPLIO) == math.inf      # hacia el cielo


def test_al_alejarse_la_camara_el_movimiento_se_apaga_de_a_poco():
    m = M3.movimiento("viento-a-la-estaca", escena())
    a, b = camara("tienda", "tensor"), camara("tienda", "tienda-costado")
    e, k, antes, fuerzas = escena(), DESDE + 150, None, []
    en = np.asarray(a["mira"][:2])
    for s in np.linspace(0, 1, 121):
        c = {n: (np.asarray(a[n]) * (1 - s) + np.asarray(b[n]) * s).tolist() for n in ("pos", "mira")} | {"fov": a["fov"]}
        D = np.zeros(2) if M3.de_lejos(c, AMPLIO) else m.desde(c["pos"]).doblez(en[:1], en[1:], M3.tiempo(e, k))[0]
        fuerzas.append(np.hypot(*D))
        assert antes is None or np.linalg.norm(D - antes) < 0.004                  # rad de un cuadro al otro: sin brincos
        antes = D
    assert fuerzas[0] > 0.02 and fuerzas[-1] == 0.0


# --------------------------------------------------------------------------
# Qué cuadros
# --------------------------------------------------------------------------
def test_antes_del_viento_el_pasto_esta_quieto_y_arranca_sin_brinco():
    e, c = escena(), camara("tienda", "tensor-cerca")
    m = M3.movimiento("viento-a-la-estaca", e)
    assert M3.tiempo(e, DESDE) == 0.0 and M3.mapa(m, e, DESDE - 1, c, AMPLIO) is None and M3.mapa(m, e, DESDE, c, AMPLIO) is None
    va = [np.zeros((M.LADO, M.LADO, 2)) if D is None else D for D in (M3.mapa(m, e, DESDE + k, c, AMPLIO) for k in range(60))]
    assert max(np.abs(b - a).max() for a, b in zip(va, va[1:])) < 0.01


def test_la_clave_cambia_solo_en_los_cuadros_que_se_mecen(monkeypatch):
    e, cerca = escena(), camara("tienda", "tensor-cerca")
    de = lambda k, c=cerca: M3.clave("viento-a-la-estaca", e, k, c, AMPLIO)      # noqa: E731
    assert de(0) is None and de(DESDE) is None and de(DESDE + 150, camara("tienda", "tienda-costado")) is None
    a = de(DESDE + 150)
    assert a is not None and a == de(DESDE + 150) and a != de(DESDE + 151) and a != de(DESDE + 150, camara("tienda", "tensor"))
    # Del video llega la pieza, un diccionario: da lo mismo.
    assert M3.clave("viento-a-la-estaca", {"fases": e.fases, "cuerdas": e.cuerdas}, DESDE + 150, cerca, AMPLIO) == a
    monkeypatch.setattr(M3, "FUERZA", 0.1)
    assert de(DESDE + 150) != a


def test_el_pasto_no_entra_en_las_huellas_de_hoy():
    """Cambiar el pasto no vuelve a atar nada ni a dibujar lo que no se mece."""
    from nudos import armado, cache, video
    assert not set(M3.CODIGO) & {*armado.CODIGO_PRACTICA, *video.CODIGO_TOLDO, *video.CODIGO_PRACTICA, *video.codigo_33()}
    atado = {str(r).replace("\\", "/") for r in cache.cierre("nudos.animar").values()}
    assert len(atado) > 5 and not [r for r in atado if r.endswith(M3.CODIGO)]


@pytest.mark.parametrize("nombre", sorted(set(M3.VIENTOS) & set(ESCENAS)))
def test_el_viento_del_pasto_es_el_de_su_cuerda(nombre):
    m = M3.movimiento(nombre, escena())
    assert (m.fuerza, m.cerca, m.lejos) == (M.FUERZAS["un-poco-mas"], M3.CERCA, M3.LEJOS) and m.tope > 0
    # Hasta los 9,5 s: la ráfaga de la lona de la leña llega después de los 6.
    D = np.array([m.desde([0.0, 0.0, 50.0]).doblez([0.0], [0.0], t)[0] for t in np.arange(0.25, 9.5, 0.25)])
    # Se mece con ganas en alguna ráfaga, sin pasarse mucho de la fuerza.
    assert 0.25 * m.fuerza < np.hypot(*D.T).max() < 1.6 * m.fuerza


def test_el_viento_que_cambia_de_lado_tambien_mece():
    c = Campo([-1.0, 0.0, 0.0], 5.0, subir=0.5, rachas=(Racha(1.0, 2.0, 4.0),))
    gira = M.Mece(VI.Gira(c, lambda t: math.pi / 2), 0.2, (0.0, 0.0))
    recto = M.Mece(c, 0.2, (0.0, 0.0))
    assert gira.tope == recto.tope
    a, b = (x.doblez([0.0], [0.0], 2.0)[0] for x in (gira, recto))
    assert np.hypot(*a) == pytest.approx(np.hypot(*b), rel=0.05) and abs(a @ b) < 0.1 * np.hypot(*a) ** 2


# --------------------------------------------------------------------------
# Lo que el pasto no puede atravesar
# --------------------------------------------------------------------------
def test_los_estorbos_son_los_de_cerca_y_a_la_altura_del_pasto(tmp_path):
    e, c = escena(), camara("tienda", "tensor-cerca")
    malla = tmp_path / "tienda.npz"
    np.savez(malla, vertices=np.array([[100.0, -127, 0], [170, -127, 0], [170, -127, 80], [100, -127, 80]]), caras=np.array([[0, 1, 2, 3]]))
    d = datos([c], [DESDE + 10])
    d["objetos"] += [{"tipo": "tienda", "nombre": "tienda", "malla": str(malla)}, {"tipo": "arbol", "nombre": "arbol", "en": [200.0, -200.0], "r": 12.5},
                      {"tipo": "tronco", "nombre": "tronco", "a": [120.0, -120.0, 6.0], "b": [140.0, -120.0, 6.0], "r": [6.0, 4.0]}]
    por = {r: P for P, r in M3.estorbos(d, e, [DESDE + 10, DESDE + 11], [c["pos"]])}
    assert set(por) == {0.55, 1.5, 0.05, 12.5 * 1.35, 6.0}                 # el tronco, con su punta más gruesa
    for P in por.values():
        assert P[:, 2].max() < M3.ALTO and P[:, 2].min() > -1.0
    assert por[1.5][:, 0].max() < 1000                                   # la otra estaca queda lejos
    X = e.X[0][e.X[0][:, 2] < M3.ALTO - 1]                               # toda la cuerda baja, sin huecos
    assert max(np.linalg.norm(por[0.55] - x, axis=1).min() for x in X) < 2 * M3.JUNTOS
    assert abs(por[0.05][:, 1] + 127).max() < 1e-9 and np.ptp(por[0.05][:, 0]) == pytest.approx(70.0, abs=M3.TELA)


def test_mirar_solo_a_los_vecinos_da_lo_mismo():
    rng = np.random.default_rng(3)
    Q, eje = rng.uniform(-60, 60, (3000, 3)), rng.uniform(-20, 25, (900, 3))
    todas = np.sqrt(((Q[:, None] - eje[None]) ** 2).sum(-1)).min(1)
    assert M.cerca_de(Q, eje, 6.0) == pytest.approx(np.minimum(todas, 6.0))
    assert (M.cerca_de(Q, np.zeros((0, 3)), 6.0) == 6.0).all() and len(M.cerca_de(Q[:0], eje, 6.0)) == 0
    alto = np.column_stack([rng.uniform(2, 12, 3000), rng.uniform(1, 6, 3000)])
    plano = np.hypot(Q[:, None, 0] - eje[None, :, 0], Q[:, None, 1] - eje[None, :, 1])
    h = np.hypot(np.maximum(plano - alto[:, None, 1], 0), np.maximum(eje[None, :, 2] - Q[:, None, 2] - alto[:, None, 0], 0)).min(1)
    x = M.hueco(Q, alto, eje)
    libre = M.SE_CORRE * alto[:, 0] + 4.0
    assert (np.isclose(x, h) | ((x > libre) & (h > libre))).all()        # las que quedan libres no hace falta medirlas


def test_lo_que_alcanzan_las_camaras():
    xy = np.array([[0.0, 0.0], [100.0, 0.0], [400.0, 0.0], [1000.0, 0.0]])
    assert M.alcanza(xy, [[0.0, 0.0, 50.0]], 360.0).tolist() == [True, True, False, False]
    assert M.alcanza(xy, [[0.0, 0.0, 50.0], [700.0, 0.0, 10.0]], 360.0).tolist() == [True, True, True, True]
    assert not M.alcanza(xy, [[0.0, 0.0, 500.0]], 360.0).any()


# --------------------------------------------------------------------------
# La toma de prueba con la cámara que se aleja (nudos/prueba_pasto.py, «camara»)
# --------------------------------------------------------------------------
def test_la_toma_con_la_camara_en_movimiento_pasa_por_todas_las_distancias(tmp_path):
    from nudos import prueba_pasto as PP
    cams = PP.camaras_del_plano(DI.lugar_sin_su_nudo(*PP.ESCENA[:2]))
    a = [M3.pasto_a(c, AMPLIO) for c in cams]
    assert len(cams) == PP.LARGO and a[0] < 60 and a[-1] >= M3.LEJOS and min(np.diff(a)) > -0.1
    assert max(PP.VENTANAS_CAMARA) + PP.SEGUIDOS <= PP.LARGO
    # Las zonas de la medida: por lo lejos que quedan de la cámara, sin pisarse y sin lo que tapa la estaca.
    estaca = {"tipo": "estaca", "a": [137.5, -270.0, 0.0], "b": [137.5, -280.0, 30.5], "r": 1.5}
    z = {"camaras": cams, "cuerdas": [], "nudo": {"0": [], "252": []}, "objetos": [estaca]}
    cerca, medio = PP._zonas_de_la_camara(z, 0, 240, 135), PP._zonas_de_la_camara(z, 252, 240, 135)
    assert not medio["mece"].any() and cerca["mece"].mean() > 0.5 and medio["medio"].mean() > 0.2
    assert not (cerca["mece"] & cerca["medio"]).any() and not (cerca["medio"] & cerca["atras"]).any()
    p, _ = PP.proyectar(cams[0], 240, 135)(np.array([[137.5, -277.0, 21.0]]))
    x, y = p[0].astype(int)
    assert PP._tapado(z, 0, 240, 135)[y, x] and not cerca["mece"][y, x]


def test_la_parte_de_abajo_de_un_cuadro_va_en_su_lugar(tmp_path):
    from PIL import Image

    from nudos import prueba_pasto as PP
    rng = np.random.default_rng(2)
    entero = rng.integers(0, 255, (2160, 96, 3), np.uint8)
    n = int(2160 * PP.ABAJO)
    Image.fromarray(entero).save(tmp_path / "entero.png")
    Image.fromarray(entero[-n:]).save(tmp_path / "abajo.png")
    for reduce in (4, 2):
        H = 2160 // reduce
        a, b = PP._luz(tmp_path / "entero.png", reduce, H), PP._luz(tmp_path / "abajo.png", reduce, H)
        assert a.shape == b.shape == (H, 96 // reduce)
        assert (a[H - int(H * PP.ABAJO):] == b[H - int(H * PP.ABAJO):]).all() and not b[:H - int(H * PP.ABAJO)].any()


def test_cada_corrida_va_en_su_carpeta():
    from nudos import prueba_pasto as PP
    nombres = [PP.carpeta("quieto", "4k", *a).name for a in ((), (256,), (None, "", True), (256, "", True), (None, "", True, 0.15))]
    assert nombres == ["quieto-4k", "quieto-4k-256", "quieto-4k-abajo", "quieto-4k-256-abajo", "quieto-4k-abajo-f0.15"]
