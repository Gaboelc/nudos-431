"""El sonido de lo que se apoya en «En la práctica»: cómo suena, y que suene en el cuadro en que cada cosa
toca la madera. Sin motor, sin Blender, sin la tarjeta y sin los bancos de la música."""
from dataclasses import dataclass, replace
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import apoyo as AP
from nudos import audio as A
from nudos import guion as G
from nudos import montaje as MO
from nudos import planos as PL
from nudos import utileria as U
from nudos.spec import cargar

SR = AP.SR


def _db(x) -> float:
    return 20 * np.log10(max(float(np.abs(x).max()), 1e-12))


def _apagado(x, db: float = -60.0) -> float:
    """Cuánto tarda en quedar `db` por debajo de toda su energía (s)."""
    e = np.cumsum(np.asarray(x)[::-1] ** 2)[::-1]
    return int(np.argmax(10 * np.log10(np.maximum(e / e[0], 1e-15)) < db)) / SR


def _centro(x) -> float:
    S = np.abs(np.fft.rfft(x)) ** 2
    return float((S * np.fft.rfftfreq(len(x), 1 / SR)).sum() / S.sum())


# --------------------------------------------------------------------------
# El sonido
# --------------------------------------------------------------------------
@pytest.mark.parametrize("tamano,nivel", [("grande", -14.0), ("mediana", -16.0), ("taza", -18.5)])
def test_cada_tamano_suena_al_nivel_de_la_pagina_que_oyo_gabriel(tamano, nivel):
    s = AP.apoyar(tamano, t=2.5, x=0.3)
    assert _db(s.audio) == pytest.approx(nivel, abs=0.1)
    assert (s.t, s.x, s.bus) == (2.5, 0.3, "foley") and np.isfinite(s.audio).all()
    assert np.array_equal(s.audio, AP.apoyar(tamano, t=2.5, x=0.3).audio)
    # Empieza con el golpe (a la vista, cuando toca) y termina en silencio, sin un corte.
    assert np.argmax(np.abs(s.audio)) / SR < 0.03 and abs(s.audio[-1]) < 1e-6


def test_lo_mas_grande_es_mas_grave_mas_largo_y_mas_fuerte():
    g, m, t = (AP.apoyar(x).audio for x in ("grande", "mediana", "taza"))
    assert _centro(g) < _centro(m) < _centro(t)
    assert _apagado(g) > _apagado(m) > _apagado(t)
    assert _db(g) > _db(m) > _db(t)


@pytest.mark.parametrize("tamano", AP.TAMANOS)
def test_es_madera_nada_timbra(tamano):
    # Gabriel no quiere campanas ni timbres metálicos: de 1,2 kHz para arriba, todo se apaga en un suspiro.
    x = AP.apoyar(tamano).audio
    assert _apagado(A._filtro(x, "high", 1200, 4)) < 0.06
    assert _apagado(x) < AP.DURA - 0.03


# --------------------------------------------------------------------------
# Las escenas, como las entrega T21e
# --------------------------------------------------------------------------
def _T(v) -> np.ndarray:
    M = np.eye(4)
    M[:3, 3] = v
    return M


def _suave(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x ** 3 * (x * (6 * x - 15) + 10)


def _camino(puntos, u: float) -> np.ndarray:
    P = np.asarray(puntos, float)
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return np.array([np.interp(_suave(u) * l[-1], l, P[:, j]) for j in range(3)])


def _baja(puntos, n: int, a: int, b: int, va=None) -> np.ndarray:
    """La matriz de una cosa en cada cuadro: de `puntos` (desde su lugar) hasta él, del cuadro a al b;
    después va con lo que la sostiene (`va`, lo que le falta por bajar en cada cuadro)."""
    va = np.zeros(n) if va is None else va
    return np.array([_T(_camino([*puntos, (0, 0, 0)], (k - a) / (b - a)) + [0, 0, va[max(k, b)]]) for k in range(n)])


BAJAR, ENTRE = 90, 24      # cuadros de 60 por segundo: 1,5 y 0,4 s


def _cocina_con_la_grande():
    """La cocina con la olla grande de T22c (en `claude/t22c-cocina`; hasta que entre, puesta aquí)."""
    l = U.lugar("cocina")
    if all(o.nombre != "olla-4" for o in l.objetos):
        l.objetos.append(U.olla("olla-4", (8.0, -30.0, l.objeto("olla-1").datos["en"][2]), 25.0, 49.6))
    return l


def _mesa(l, junto: bool = False) -> dict:
    """La mesa: las ollas bajan derecho, una tras otra, y la última es la grande; con `junto`, como hoy:
    suben las tres a la vez del suelo, pasan por encima y se apoyan."""
    nombres = ["olla-1", "olla-2", "taza-1"] + ([] if junto else ["olla-4"])
    f0 = 4668
    fin = f0 + (BAJAR if junto else len(nombres) * BAJAR + (len(nombres) - 1) * ENTRE)
    n = fin + 31
    mov = {}
    for k, nombre in enumerate(nombres):
        en = np.array(l.objeto(nombre).datos["en"])
        a = f0 if junto else f0 + k * (BAJAR + ENTRE)
        espera = np.array([-60.0 + 25 * k, -190.0, 0.0]) - en
        puntos = [espera, espera + [0, 0, 125.0], (0, 0, 125.0 - en[2])] if junto else [(0, 0, 150.0)]
        mov[nombre] = _baja(puntos, n, a, a + BAJAR)
    J = {"nombre": "pata-1", "matriz": np.repeat(np.eye(4)[None], n, axis=0), "atado": np.minimum(np.arange(n), 2178)}
    return {"fases": {"pata explicada": [0, 2178], "la otra pata": [2178, 2541], "parar el costado": [2541, 2661],
                      "el otro costado": [2661, 3024], "tablero": [4170, 4668], "ollas": [f0, fin]},
            "medidas": {"pasos_amarre": {"paso 2": [0, 368], "paso 3": [368, 834], "paso 4": [834, 1140],
                                         "paso 5": [1140, 1621], "paso 6": [1621, 1883], "apretar": [2067, 2178]}},
            "X": [np.zeros((4, 3))] * 2179, "juntas": [J], "cuadros_escena": n, "movimientos": mov}


def _repisa(l) -> dict:
    """La repisa: las dos tazas y la olla entran por delante del palo, y la tabla baja con cada una (aquí
    mucho más que de verdad, 2 d cada vez), con todo lo que ya tiene encima."""
    nombres = ("taza-2", "taza-3", "olla-3")
    a = {x: 60 + k * (BAJAR + ENTRE) for k, x in enumerate(nombres)}
    n = a["olla-3"] + BAJAR + 24 + 150
    falta = np.zeros(n)
    for x in nombres:
        falta += np.array([2.0 * (1 - _suave((k - a[x] - BAJAR) / 24)) for k in range(n)])
    mov = {"tabla-repisa": np.array([_T((0, 0, f)) for f in falta])}
    for x in nombres:
        mov[x] = _baja([(0, -20.0, 170.0), (0, -20.0, 14.0), (0, 0, 6.0)], n, a[x], a[x] + BAJAR, falta)
    J = {"nombre": "eslinga-derecha", "matriz": np.repeat(np.eye(4)[None], n, axis=0), "atado": np.arange(n)}
    return {"fases": {"colgada": [0, 60], **{x: [a[x], a[x] + BAJAR] for x in nombres}, "quieta": [n - 175, n - 1]},
            "X": [np.zeros((4, 3))] * n, "juntas": [J], "cuadros_escena": n, "movimientos": mov}


@dataclass
class _Caso:
    slug: str
    lugar: object
    ap: dict
    nombres: tuple
    tamanos: tuple


def _caso(cual: str) -> _Caso:
    l = _cocina_con_la_grande()
    if cual == "mesa":
        return _Caso("amarre-cuadrado", l, _mesa(l), ("olla-1", "olla-2", "taza-1", "olla-4"),
                     ("mediana", "mediana", "taza", "grande"))
    return _Caso("eslinga-de-andamio", l, _repisa(l), ("taza-2", "taza-3", "olla-3"), ("taza", "taza", "mediana"))


def _sobre(caso: _Caso, nombre: str, k: int) -> float:
    """Cuánto le falta a una cosa por tocar, en un cuadro de la escena: sobre la mesa, que no se mueve, o
    sobre la tabla, que baja."""
    z = caso.ap["movimientos"][nombre][k][2, 3]
    return z - (caso.ap["movimientos"]["tabla-repisa"][k][2, 3] if caso.slug == "eslinga-de-andamio" else 0.0)


# --------------------------------------------------------------------------
# Cuándo toca
# --------------------------------------------------------------------------
@pytest.mark.parametrize("cual", ["mesa", "repisa"])
def test_cada_cosa_toca_en_su_cuadro_y_en_su_orden(cual):
    caso = _caso(cual)
    ls = AP.llegadas(caso.ap, caso.lugar)
    assert tuple(a.nombre for a in ls) == caso.nombres and tuple(a.tamano for a in ls) == caso.tamanos
    for a in ls:
        # Toca en ese cuadro y no en el anterior, y de ahí en adelante ya no se separa.
        assert _sobre(caso, a.nombre, a.cuadro) <= AP.TOCA < _sobre(caso, a.nombre, a.cuadro - 1)
        assert max(_sobre(caso, a.nombre, k) for k in range(a.cuadro, caso.ap["cuadros_escena"])) <= AP.TOCA
        assert np.allclose(a.en[:2], caso.lugar.objeto(a.nombre).datos["en"][:2], atol=0.3)
    # Una tras otra: cada 1,9 s.
    assert np.diff([a.cuadro for a in ls]) == pytest.approx(BAJAR + ENTRE, abs=1)


def test_la_tabla_que_baja_no_adelanta_ni_atrasa_el_golpe():
    # La taza ya apoyada baja 6 d más con la tabla: medida contra el suelo, su golpe se iría al final.
    caso = _caso("repisa")
    a = AP.llegadas(caso.ap, caso.lugar)[0]
    assert caso.ap["fases"]["taza-2"][1] - 12 < a.cuadro <= caso.ap["fases"]["taza-2"][1]
    sin_tabla = {**caso.ap, "movimientos": {k: v for k, v in caso.ap["movimientos"].items() if k != "tabla-repisa"}}
    assert AP.llegadas(sin_tabla, caso.lugar)[0].cuadro > a.cuadro + 60


def test_una_cosa_que_espera_abajo_no_suena_antes_de_llegar():
    # Los cuadros de hoy: las ollas esperan en el suelo, suben, pasan por encima y se apoyan.
    l = U.lugar("cocina")
    ap = _mesa(l, junto=True)
    ls = AP.llegadas(ap, l)
    assert len(ls) == 3 and all(ap["fases"]["ollas"][1] - 12 < a.cuadro <= ap["fases"]["ollas"][1] for a in ls)


def test_lo_que_no_se_mueve_o_no_es_una_olla_no_suena():
    l = U.lugar("cocina")
    ap = _mesa(l, junto=True)
    quieta = np.repeat(np.eye(4)[None], ap["cuadros_escena"], axis=0)
    ap["movimientos"] = {"olla-1": quieta, "tablero-1": ap["movimientos"]["olla-2"]}
    assert AP.llegadas(ap, l) == [] and AP.llegadas({"movimientos": None}, l) == []


# --------------------------------------------------------------------------
# En el video
# --------------------------------------------------------------------------
def _montado(caso: _Caso, fps: int, reel: bool = False):
    """Los planos de «En la práctica» de un caso, con sus cuadros y su cámara, como los deja el montaje."""
    spec = cargar(caso.slug)
    if reel:
        partes = G.reel(spec, por_que=True)
        hp = MO._aplicacion_reel(spec, caso.ap, MO.voces_estimadas(partes), {p.clave: p for p in partes}, 10.0, 60.0,
                                 0.6)
        asp, area = 9 / 16, (0.05, 0.22, 0.95, 0.62)
    else:
        hp = PL.horario(spec.video.aplicacion.escena, caso.ap, PL.ideas_de(MO.voces_estimadas(G.partes(spec))), 10.0)
        asp, area = 16 / 9, None
    camaras = PL.tomas(caso.lugar, caso.ap, asp, area)
    X = np.zeros((4, 3))
    antes = SimpleNamespace(practica=None, camara=None, X=X, fase="", visible=None, zoom=1.0)
    cuadros = [antes] * int(round(hp.planos[0].desde * fps))
    planos = []
    for e in hp.planos:
        a, b = int(round(e.desde * fps)), int(round(e.hasta * fps))
        cuadros += [SimpleNamespace(practica=PL.motor_en(hp.segmentos, j / fps)[0], camara=camaras[e.camara[0][1]], X=X,
                                    fase="", visible=None, zoom=1.0) for j in range(a, b)]
        planos.append(MO.Plano("aplicacion", "cocina", "practica", a, b, e.pendiente, real=MO._tramos_reales(hp, a, b, fps)))
    return cuadros, planos


@pytest.mark.parametrize("cual", ["mesa", "repisa"])
@pytest.mark.parametrize("fps", [30, 60])
@pytest.mark.parametrize("reel", [False, True])
def test_el_sonido_cae_en_el_cuadro_en_que_la_cosa_toca_la_madera(cual, fps, reel):
    caso = _caso(cual)
    cuadros, planos = _montado(caso, fps, reel)
    salen = [(p.desde + s.t * fps, s) for p in planos for s in AP.sonidos(cuadros, fps, p, caso.ap, caso.lugar)]
    # En el reel, el plano puede cortar antes de que bajen todas: suena lo que se ve.
    assert len(salen) == len(caso.nombres) or (reel and len(salen) >= 2)
    assert [s.tipo for _, s in salen] == [f"apoyo-{t}" for t in caso.tamanos[:len(salen)]]
    for (tf, s), nombre, tam in zip(salen, caso.nombres, caso.tamanos):
        j = int(round(tf))
        assert tf == pytest.approx(j, abs=1e-6)
        # En ese cuadro del video la cosa ya toca; en el de antes, todavía no.
        assert _sobre(caso, nombre, cuadros[j].practica) <= AP.TOCA
        assert _sobre(caso, nombre, cuadros[j - 1].practica) > AP.TOCA
        # Y suena del lado en que se ve, a su nivel.
        x, _ = MO._proyectar(cuadros[j].camara, np.array(caso.lugar.objeto(nombre).datos["en"]), (2, 2))
        assert s.x == pytest.approx(np.clip(x - 1.0, -1, 1), abs=0.08)
        assert _db(s.audio) == pytest.approx(AP.TAMANOS[tam].nivel, abs=0.1)


def test_en_un_plano_pendiente_no_suena_nada():
    # Con los cuadros de hoy, la carga de la mesa está pendiente: muestra otra cosa, y no lleva el golpe.
    l = U.lugar("cocina")
    caso = _Caso("amarre-cuadrado", l, _mesa(l, junto=True), (), ())
    cuadros, planos = _montado(caso, 30)
    assert any(p.pendiente for p in planos)
    assert [s for p in planos for s in AP.sonidos(cuadros, 30, p, caso.ap, l)] == []
    # Lo que lo calla es que el plano está pendiente, y no otra cosa.
    sin = [replace(p, pendiente=None) for p in planos]
    assert len([s for p in sin for s in AP.sonidos(cuadros, 30, p, caso.ap, l)]) == 3


def test_fuera_de_lo_que_va_a_velocidad_real_no_suena_nada():
    caso = _caso("mesa")
    cuadros, planos = _montado(caso, 30)
    assert [s for p in planos for s in AP.sonidos(cuadros, 30, replace(p, real=[]), caso.ap, caso.lugar)] == []


@pytest.mark.parametrize("cual", ["mesa", "repisa"])
def test_la_pista_del_video_lleva_lo_que_se_apoya_en_su_momento(cual, monkeypatch):
    # De punta a punta en `armado.pista`: el tiempo de cada golpe, en el video entero.
    from nudos import armado, foley, mezcla
    caso, fps = _caso(cual), 30
    cuadros, planos = _montado(caso, fps)
    visto = {}
    monkeypatch.setattr(mezcla, "pista", lambda dur, **kw: visto.update(kw))
    monkeypatch.setattr(foley, "de_la_camara", lambda *a, **k: [])
    monkeypatch.setattr(foley, "del_motor", lambda *a, **k: [])
    monkeypatch.setattr(U, "LUGAR_DE", {**U.LUGAR_DE, "eslinga-de-andamio": "cocina"})
    monkeypatch.setattr(U, "lugar", lambda clave: caso.lugar)
    mo = SimpleNamespace(planos=planos, cuadros=cuadros, fps=fps, h=0.2, practica=caso.ap, capitulos=[], dichos=[],
                         duracion=len(cuadros) / fps, golpe=None, eventos=[])
    armado.pista(SimpleNamespace(spec=cargar(caso.slug)), mo, [])
    tocan = [next(j for j in range(1, len(cuadros)) if (cuadros[j].practica or 0) >= a.cuadro) / fps
             for a in AP.llegadas(caso.ap, caso.lugar)]
    assert [s.t for s in visto["sonidos"]] == pytest.approx(tocan)
    assert [s.tipo for s in visto["sonidos"]] == [f"apoyo-{t}" for t in caso.tamanos]
