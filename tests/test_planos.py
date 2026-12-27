"""Los planos de «En la práctica» (más presencia, 29 nov): cuándo va cada idea de la voz, cada fase del
motor y cada toma, en el video y en el reel. Sin motor, sin Blender y sin la voz: con las fases de los
cuadros guardados y voces estimadas."""
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import json
import math
import numpy as np
import pytest

from nudos import camara as K
from nudos import guion as G
from nudos import montaje as MO
from nudos import planos as PL
from nudos import utileria as U
from nudos.spec import cargar

PILOTOS = ("as-de-guia", "amarre-cuadrado", "eslinga-de-andamio")
ARBOLES = ("mariposa-alpina", "margarita", "puno-de-mono")
TIENDA = ("ballestrinque", "tensor-ajustable", "nudo-de-liberacion-rapida", "pescador", "media-llave-y-dos-cotes",
          "presilla-de-alondra", "rizo", "cabeza-de-turco")
ASTA = ("ocho", "nudo-aguja", "vuelta-de-cornamusa", "amarre-redondo")
COMEDOR = ("simple", "ocho-doble", "vuelta-de-escota", "pescador-doble", "prusik", "tensor", "refuerzo-de-cabo")
LENA = ("as-de-guia-espanol", "vuelta-de-braza", "arnes-de-hombre", "silla-de-bombero", "fugitivo")
FOGON = ("amarre-tripode",)
COCINA = ("amarre-diagonal", "ballestrinque-doble", "constrictor")
ALMACEN = ("adujado",)
ARROYO = ("eslinga-de-barril",)
LOS_33 = ARBOLES + TIENDA + ASTA + COMEDOR + LENA + FOGON + COCINA + ALMACEN + ARROYO
CON_PLANOS = PILOTOS + LOS_33
T0 = 100.0
CORTE = T0 + MO.CORTE


def _arbol(viento: float = 6.0, mueve: bool = False) -> dict:
    """Las fases del as de guía, como las guarda el motor (tasks/t/viento.md). El viento dura `viento` s y,
    con `mueve`, tira de la cuerda."""
    fin = 3508 + int(round(viento * 60))
    fases = {"colgar": [0, 90], "rodear el tronco": [90, 573], "paso 2": [573, 815], "paso 3": [815, 911],
             "paso 7": [1871, 2046], "peinar": [2046, 2184], "tensar la cumbrera": [2184, 2428],
             "quitar el apoyo": [2428, 2638], "colocar el toldo": [2638, 3268], "tensar el toldo": [3268, 3508],
             "viento": [3508, fin]}
    X = [np.zeros((4, 3))] * (fin + 1)
    if mueve:
        X = X[:3508] + [np.full((4, 3), 0.5 * np.sin(k / 20)) for k in range(fin + 1 - 3508)]
    return {"fases": fases, "X": X, "cuadros": fin + 1}


def _mesa(ollas: float = 1.5) -> dict:
    """Las de la mesa: las de la escena y, en las medidas, los pasos del amarre de la pata explicada."""
    fin = 4668 + int(round(ollas * 60))
    J = {"nombre": "pata-1", "matriz": np.repeat(np.eye(4)[None], fin + 1, axis=0),
         "atado": np.minimum(np.arange(fin + 1), 2178)}
    return {"fases": {"pata explicada": [0, 2178], "la otra pata": [2178, 2541], "parar el costado": [2541, 2661],
                      "el otro costado": [2661, 3024], "parar el otro costado": [3024, 3264],
                      "tablero": [4170, 4668], "ollas": [4668, fin]},
            "medidas": {"pasos_amarre": {"paso 2": [0, 368], "paso 3": [368, 834], "paso 4": [834, 1140],
                                         "paso 5": [1140, 1621], "paso 6": [1621, 1883], "paso 7": [1883, 2067],
                                         "apretar": [2067, 2178]}},
            "X": [np.zeros((4, 3))] * 2179, "juntas": [J], "cuadros_escena": fin + 1}


def _repisa() -> dict:
    """Las de la repisa (nudos/repisa.py, `tiempos`): la tabla ya colgada, cada cosa en su fase y el final,
    en el que entra el peso de la última (en 0,4 s) y todo queda quieto."""
    f = {"colgada": [0, 60], "taza-2": [60, 150], "taza-3": [174, 264], "olla-3": [288, 378], "quieta": [378, 552]}
    J = {"nombre": "eslinga-1", "matriz": np.repeat(np.eye(4)[None], 553, axis=0), "atado": np.arange(553)}
    return {"fases": f, "X": [np.zeros((4, 3))] * 553, "juntas": [J], "cuadros_escena": 553}


def _fases(fases: dict, mueve: str | None = None) -> dict:
    """Las fases de una escena de los 33, como las guardaría el motor: la cuerda se mueve en la fase `mueve`."""
    fin = max(b for _, b in fases.values())
    X = [np.zeros((4, 3))] * (fin + 1)
    if mueve is not None:
        a = fases[mueve][0]
        X = X[:a] + [np.full((4, 3), 0.5 * np.sin(k / 20)) for k in range(fin + 1 - a)]
    return {"fases": fases, "X": X, "cuadros": fin + 1}


_PASOS = {f"paso {k}": [120 * (k - 1), 120 * k] for k in range(1, 7)}


def _argollas(viento: float = 30.0, mueve: bool = True) -> dict:
    """La mariposa alpina en el tendedero de argollas: sus pasos, el apretado, las otras dos, el tendedero que se
    tensa, las tres cargas y el viento (30 s: el reel con «por-que», alargado hasta 45 s, sopla más que el video)."""
    return _fases({**_pasos(7), "apretar": [840, 1020], "las otras argollas": [1020, 1920],
                   "tensar el tendedero": [1920, 2160], "colgar": [2160, 2424],
                   "viento": [2424, 2424 + int(round(viento * 60))]}, "viento" if mueve else None)


def _largo() -> dict:
    """La margarita en el tendedero largo: sus pasos, el apretado, el tendedero que se tensa y la ropa."""
    return _fases({**_PASOS, "apretar": [720, 900], "ropa": [900, 1260]})


def _rama() -> dict:
    """El puño de mono: sus cinco primeros pasos, el apretado vuelta por vuelta y el lanzamiento."""
    pasos = {k: v for k, v in _PASOS.items() if k != "paso 6"}
    return _fases({**pasos, "apretar": [600, 1140], "lanzar": [1140, 1440], "cuelga": [1440, 1620]})


def _pasos(n: int) -> dict:
    return {f"paso {k}": [120 * (k - 1), 120 * k] for k in range(1, n + 1)}


def _viento_desde(fases: dict, a: int, mueve: bool, sigue: dict | None = None) -> dict:
    """Las fases con 30 s de viento desde el cuadro `a` (y lo que va después de él, `sigue`)."""
    return _fases({**fases, "viento": [a, a + 1800], **(sigue or {})}, "viento" if mueve else None)


def _perimetro() -> dict:
    return _fases({**_pasos(5), "apretar": [600, 780], "llevar": [780, 984], "tensar": [984, 1175],
                   "las otras estacas": [1175, 2700]})


def _estaca(mueve: bool = True) -> dict:
    return _viento_desde({**_pasos(4), "correr": [480, 720], "tensar": [720, 900]}, 900, mueve)


def _anilla(mueve: bool = True) -> dict:
    return _viento_desde({**_pasos(4), "apretar": [480, 660]}, 660, mueve, {"soltar": [2460, 2580]})


def _roto(mueve: bool = True) -> dict:
    return _viento_desde(_pasos(6), 720, mueve)


def _al_arbol(mueve: bool = True) -> dict:
    return _viento_desde({**_pasos(5), "apretar": [600, 780]}, 780, mueve)


def _con(fase: str):
    """Los cinco pasos, el apretado y lo que carga: la linterna, la colchoneta que empuja."""
    return lambda: _fases({**_pasos(5), "apretar": [600, 780], fase: [780, 960]})


def _pasos_desde(a: int, n: int) -> dict:
    return {f"paso {k}": [a + 120 * (k - 1), a + 120 * k] for k in range(1, n + 1)}


def _aguja(mueve: bool = True) -> dict:
    return _viento_desde({**_pasos(5), "apretar": [600, 780], "izar": [780, 996]}, 996, mueve)


def _cornamusa(mueve: bool = True) -> dict:
    """La bandera sube, la vuelta, la driza que tira, el viento, y la vuelta que se suelta y la bandera que baja."""
    return _viento_desde({"izar": [0, 300], **_pasos_desde(300, 6), "tirar": [1020, 1200]}, 1200, mueve,
                         {"soltar": [3000, 3246], "bajar": [3246, 3462]})


def _redondo(mueve: bool = True) -> dict:
    return _viento_desde({**_pasos(7), "el otro amarre": [840, 1500], "parar el asta": [1500, 1740],
                          "izar": [1740, 2040]}, 2040, mueve)


def _simple(mueve: bool = True) -> dict:
    return _viento_desde({**_pasos(3), "apretar": [360, 540], "correr": [540, 720], "atar al poste": [720, 1530],
                          "apretar en el poste": [1530, 1628]}, 1628, mueve)


def _escota(mueve: bool = True) -> dict:
    return _viento_desde({**_pasos(4), "apretar": [480, 660]}, 660, mueve)


def _pescador_doble(mueve: bool = True) -> dict:
    return _viento_desde({**_pasos(6), "apretar": [720, 900]}, 900, mueve)


def _prusik(mueve: bool = True) -> dict:
    return _viento_desde({**_pasos(4), "correr": [480, 720], "tensar": [720, 900]}, 900, mueve)


def _tensor(mueve: bool = True) -> dict:
    """El paso 6 dura unos 13 s: la cumbrera sube y se atan los dos cotes."""
    return _viento_desde({**_pasos(5), "paso 6": [600, 1380]}, 1380, mueve)


def _fugitivo(mueve: bool = True) -> dict:
    """La lona que levanta el viento y, al final, el tirón del chicote y la cuerda que cae."""
    return _viento_desde({**_pasos(4), "apretar": [480, 660]}, 660, mueve, {"soltar": [2460, 2780], "caer la cuerda": [2780, 2930]})


def _braza() -> dict:
    """El atado sube, cuelga y baja, y la vuelta se deshace y cae."""
    return _fases({**_pasos(5), "apretar": [600, 780], "subir": [780, 1236], "en el aire": [1236, 1476], "bajar": [1476, 1791],
                   "deshacer": [1791, 3175], "soltar": [3175, 3455]})


VIENTO = {"fugitivo": _fugitivo, "simple": _simple, "vuelta-de-escota": _escota, "pescador-doble": _pescador_doble, "prusik": _prusik,
          "tensor": _tensor, "nudo-aguja": _aguja, "vuelta-de-cornamusa": _cornamusa, "amarre-redondo": _redondo,
          "mariposa-alpina": _argollas, "tensor-ajustable": _estaca, "nudo-de-liberacion-rapida": _anilla,
          "pescador": _roto, "media-llave-y-dos-cotes": _al_arbol}
AP = {"as-de-guia": lambda: _arbol(15.0, True), "amarre-cuadrado": lambda: _mesa(7.2), "eslinga-de-andamio": _repisa,
      "margarita": _largo, "puno-de-mono": _rama, "ballestrinque": _perimetro, "presilla-de-alondra": _con("colgar"),
      "rizo": _con("empujar"), "cabeza-de-turco": lambda: _fases({"subir": [0, 180]}),
      "ocho": lambda: _fases({**_pasos(3), "apretar": [360, 540], "correr": [540, 998], "tiron": [998, 1094]}),
      "ocho-doble": lambda: _fases({**_pasos(4), "enganchar": [480, 600], "apretar": [600, 780], "colgar": [780, 960]}),
      "refuerzo-de-cabo": lambda: _fases({**_pasos(6), "pasar": [720, 1080]}),
      "as-de-guia-espanol": lambda: _fases({**_pasos(7), "poner las gazas": [840, 960], "apretar": [960, 1140],
                                            "levantar": [1140, 1440]}),
      "vuelta-de-braza": _braza,
      "amarre-tripode": lambda: _fases({**_pasos(6), "paso 7": [720, 1038], "llenar": [1038, 1338]}),
      "amarre-diagonal": lambda: _fases({**_pasos(7), "ollas": [840, 1200]}),
      "ballestrinque-doble": lambda: _fases({**_pasos(6), "apretar": [720, 900], "llenar": [900, 1200]}),
      "constrictor": lambda: _fases({**_pasos(5), "apretar": [600, 780], "levantar": [780, 1020]}),
      "eslinga-de-barril": lambda: _fases({**_pasos(4), "tensar": [480, 660], "despegar": [660, 900],
                                           "subir": [900, 1260]}),
      "adujado": lambda: _fases({**_pasos(2), "colgar": [240, 270], "sacar el seno": [270, 456], "deshacer": [456, 702],
                                 "caer": [702, 822], "quedar": [822, 882]}),
      "arnes-de-hombre": lambda: _fases({**_pasos(5), "apretar": [600, 780], "arrastrar": [780, 1080]}),
      "silla-de-bombero": lambda: _fases({**_pasos(5), "ajustar": [600, 720], "paso 6": [720, 840],
                                          "paso 7": [840, 960], "arrastrar": [960, 1260]}),
      **VIENTO}


def _ideas(slug: str) -> dict:
    return PL.ideas_de(MO.voces_estimadas(G.partes(cargar(slug))))


def _horario(slug: str, ap) -> PL.Horario:
    return PL.horario(cargar(slug).video.aplicacion.escena, ap, _ideas(slug), CORTE, primera=T0 + MO.VOZ_CAPITULO + 0.3)


def _plano(hp: PL.Horario, clave: str) -> PL.EnTiempo:
    return next(e for e in hp.planos if e.clave == clave)


def _palabra(hp: PL.Horario, texto: str) -> float:
    """Cuándo empieza a decirse `texto` en el video."""
    buscado = texto.split()
    for t, _, L in hp.frases:
        ps = L.palabras
        for i in range(len(ps) - len(buscado) + 1):
            if [p.texto for p in ps[i:i + len(buscado)]] == buscado:
                return t + ps[i].inicio
    raise AssertionError(f"nadie dice «{texto}»")


# --------------------------------------------------------------------------
# La voz
# --------------------------------------------------------------------------
@pytest.mark.parametrize("slug", CON_PLANOS)
@pytest.mark.parametrize("cuadros", [True, False])
def test_cada_idea_se_dice_una_vez_en_orden_y_sin_pisarse(slug, cuadros):
    ideas = _ideas(slug)
    hp = _horario(slug, AP[slug]() if cuadros else None)
    dicho = " ".join(L.texto for _, _, L in hp.frases)
    assert dicho.split() == cargar(slug).video.aplicacion.voz.split()
    assert list(dict.fromkeys(c for _, c, _ in hp.frases)) == [f"aplicacion-{i}" for i in ideas]
    finales = [t + MO._fin_palabras(L) for t, _, L in hp.frases]
    assert all(t2 >= fin for fin, (t2, _, _) in zip(finales, hp.frases[1:]))
    assert hp.ultima_voz == pytest.approx(finales[-1]) and hp.fin >= finales[-1] + PL.FIN_CAPITULO - 1e-3


@pytest.mark.parametrize("slug", CON_PLANOS)
@pytest.mark.parametrize("cuadros", [True, False])
def test_los_planos_van_uno_detras_del_otro_y_no_cortan_lo_que_se_mueve(slug, cuadros):
    hp = _horario(slug, AP[slug]() if cuadros else None)
    assert hp.planos[0].desde == pytest.approx(CORTE)
    assert all(a.hasta == pytest.approx(b.desde) and a.hasta > a.desde for a, b in zip(hp.planos, hp.planos[1:]))
    assert hp.planos[-1].hasta == pytest.approx(hp.fin)
    # Cada fase termina en su plano; solo siguen en el siguiente el viento, la carga de la repisa y la cuerda de la lona, que
    # se corta a verla mientras cae. Las banderas, solo en su corte (CORTADAS): terminan de moverse en el segundo plano. Y lo que
    # se corta andando (`Plano.empieza`) termina en el plano donde cae el corte.
    empiezan = {p.clave for p in PL.PLANOS[cargar(slug).video.aplicacion.escena] if p.empieza is not None}
    assert empiezan == ({"vueltas", "cuerda-en-el-suelo"} if slug == "adujado" else set())
    for t, s in hp.segmentos:
        i = next(i for i, e in enumerate(hp.planos) if e.desde - 1e-4 <= t < e.hasta - 1e-4)      # los planos van redondeados a 0,1 ms
        while i + 1 < len(hp.planos) and hp.planos[i + 1].clave in empiezan and t + PL.dura(s) > hp.planos[i].hasta + 1e-6:
            i += 1
        e = hp.planos[i]
        if (slug, e.clave, s[0]) in CORTADAS:
            e = _plano(hp, CORTADAS[slug, e.clave, s[0]])
        assert s[0] in ("viento", "taza-2", "caer la cuerda") or t + PL.dura(s) <= e.hasta + 1e-6, s


# La bandera que se corta a ver mientras se mueve: (nudo, plano en el que empieza, fase) → el plano en el que termina.
CORTADAS = {("vuelta-de-cornamusa", "soltar", "bajar"): "baja", ("nudo-aguja", "sube", "izar"): "bandera"}


@pytest.mark.parametrize("slug", CON_PLANOS)
def test_sin_los_cuadros_del_motor_los_tiempos_son_casi_los_mismos(slug):
    con, sin = _horario(slug, AP[slug]()), _horario(slug, None)
    assert [e.clave for e in con.planos] == [e.clave for e in sin.planos] and sin.segmentos == []
    assert sin.fin == pytest.approx(con.fin, abs=1.5) and sin.real == []


# Los nudos en que la tarjeta «En la práctica» tapaba más de un tercio de lo que se movía, medido en su montaje.
TRAS_EL_TITULO = ("margarita", "media-llave-y-dos-cotes", "amarre-tripode", "amarre-redondo", "rizo", "refuerzo-de-cabo", "pescador",
                  "tensor-ajustable", "nudo-de-liberacion-rapida", "vuelta-de-escota", "as-de-guia-espanol", "fugitivo")


@pytest.mark.parametrize("slug", CON_PLANOS)
def test_donde_la_tapaba_el_titulo_la_cuerda_lo_espera_y_el_video_solo_se_alarga_en_el_fugitivo(slug, monkeypatch):
    assert PL.TRAS_TITULO == pytest.approx(MO.CAPITULO_TITULO - MO.CORTE)
    ap = AP[slug]()
    if slug == "fugitivo":              # lo que dura de verdad su atado: con el de `_pasos`, tan corto, el plano no crece
        ap = _viento_desde({"paso 1": [0, 18], "paso 2": [18, 1328], "paso 3": [1328, 1887], "paso 4": [1887, 2701], "apretar": [2701, 3004]},
                           3004, True, {"soltar": [4804, 5124], "caer la cuerda": [5124, 5274]})
    hp = _horario(slug, ap)
    if slug not in TRAS_EL_TITULO:
        assert all(m.espera != PL.TRAS_TITULO for p in _planos_de(slug) for m in p.motor)
        return
    assert hp.segmentos[0][0] == pytest.approx(hp.planos[0].desde + PL.TRAS_TITULO)
    escena = cargar(slug).video.aplicacion.escena
    primero, *otros = PL.PLANOS[escena]
    toma = PL.TOMAS[PL.LUGAR[escena]][primero.camara[0][1]]           # y mientras espera, la cámara se mueve
    assert ("entra_ancho" if slug == "margarita" else "acerca_ancho") in toma
    antes = (replace(primero, motor=(replace(primero.motor[0], espera=PL.MOVER_PLANO), *primero.motor[1:])), *otros)
    monkeypatch.setitem(PL.PLANOS, escena, antes)
    sin = _horario(slug, ap)
    if slug == "fugitivo":                                          # todo lo de después se corre lo mismo (Gabriel, 25 dic: «Sí a todo»)
        mas = hp.fin - sin.fin
        assert 1.5 < mas < 2.5 and hp.planos[0].desde == sin.planos[0].desde
        assert [(e.desde, e.hasta) for e in hp.planos[1:]] == [pytest.approx((e.desde + mas, e.hasta + mas)) for e in sin.planos[1:]]
        return
    assert [(t, c) for t, c, _ in hp.frases] == [(t, c) for t, c, _ in sin.frases] and hp.planos == sin.planos
    assert hp.segmentos[len(primero.motor):] == sin.segmentos[len(primero.motor):]


# Las voces que esperan al motor (`Voz.con`): lo que dicen, y en qué fase y a qué segundos de ella se ve, medido en la escena
# armada. La cuerda del árbol cambia de lado con el viento (`arbol.CAMBIA`).
SE_VE = {"tensor": ("Sopla el viento,", "viento", 0.0), "amarre-cuadrado": ("tablero.", "tablero", 0.0),
         "ocho": ("llega a la roldana,", "correr", 7.5), "mariposa-alpina": ("mueve lo que cuelga,", "viento", 0.5),
         "nudo-aguja": ("girar,", "viento", 0.5), "amarre-tripode": ("La olla se llena,", "llenar", 0.0),
         "vuelta-de-braza": ("se afloja y la vuelta se deshace.", "deshacer", 0.0),
         "media-llave-y-dos-cotes": ("cambia de dirección,", "viento", 4.5)}


def _planos_de(slug: str) -> tuple:
    return PL.PLANOS[cargar(slug).video.aplicacion.escena]


@pytest.mark.parametrize("slug", [s for s in CON_PLANOS if any(v.con for p in _planos_de(s) for v in p.voces)])
def test_la_voz_que_espera_no_nombra_nada_antes_de_que_se_vea(slug):
    texto, fase, s = SE_VE[slug]
    ap = AP[slug]()
    sin = tuple(replace(p, voces=tuple(replace(v, con=None) for v in p.voces)) for p in _planos_de(slug))

    def adelanto(planos) -> float:
        hp = PL.horario(cargar(slug).video.aplicacion.escena, ap, _ideas(slug), CORTE, planos=planos,
                        primera=T0 + MO.VOZ_CAPITULO + 0.3)
        return PL.cuando(hp.segmentos, ap["fases"][fase][0] + round(s * 60)) - _palabra(hp, texto)
    # Ni antes de que se vea ni mucho después; sin la espera, se adelantaba.
    assert -1.5 <= adelanto(None) <= PL.CON_LA_VOZ
    assert adelanto(sin) > 1.0


def test_una_voz_espera_a_los_segundos_que_lleva_una_fase():
    ap = _fases({"subir": [0, 120], "viento": [120, 420]})
    mueve = (PL.Motor("subir", 2.0, espera=0.0), PL.Motor("viento", 1.0, espera=0.0))

    def empieza(con) -> float:
        hp = PL.horario("x", ap, {"uso": _ideas("tensor")["uso"]}, 10.0, planos=(PL.Plano("a", (PL.Voz("uso", 0, con=con),), mueve),))
        return hp.frases[0][0]
    # «subir» va al doble: dura 1 s, y sus segundos son los del motor.
    assert empieza(None) == empieza("subir") == pytest.approx(10.0 + PL.VOZ_PLANO)
    assert empieza(("subir", 1.0)) == pytest.approx(10.5)
    assert empieza("viento") == empieza(("viento", 0.0)) == pytest.approx(11.0)
    assert empieza(("viento", 2.5)) == pytest.approx(13.5)
    # Una fase más corta, hasta su final; y una que la escena no tiene no se espera.
    assert empieza(("viento", 9.0)) == pytest.approx(16.0)
    assert empieza(("caer", 1.0)) == empieza(None)


def test_un_nudo_sin_sus_ideas_lleva_toda_su_voz_en_un_solo_plano():
    # Un nudo con un solo texto, de los que esperan su tanda: va entero, y su escena no tiene planos.
    spec = cargar("ballestrinque")
    texto = "Con ballestrinques se arma el perímetro. Se hace rápido."
    ap = replace(spec.video.aplicacion, voz=texto, ideas=())
    spec = replace(spec, video=replace(spec.video, aplicacion=ap))
    ideas = PL.ideas_de(MO.voces_estimadas(G.partes(spec)))
    hp = PL.horario(spec.video.aplicacion.escena, None, ideas, CORTE)
    (e,), ((t, clave, L),) = hp.planos, hp.frases
    assert clave == "aplicacion" and L.texto == spec.video.aplicacion.voz
    assert e.hasta == pytest.approx(t + MO._fin_palabras(L) + PL.FIN_CAPITULO, abs=1e-3)


# --------------------------------------------------------------------------
# El motor
# --------------------------------------------------------------------------
def test_el_as_de_guia_ata_en_camara_rapida_y_la_prueba_va_a_velocidad_real():
    hp = _horario("as-de-guia", AP["as-de-guia"]())
    s = {x[0]: (t, x) for t, x in hp.segmentos}
    assert s["paso 2"][1][1:3] == (573, 2046) and s["paso 2"][1][3] > 1 and s["paso 2"][1][4]
    assert s["tensar la cumbrera"][1][3] == 1.0 and s["viento"][1][3] == 1.0
    # Antes de tensarla, la mano tira del chicote, en cámara rápida y de cerca.
    t, peinar = s["peinar"]
    assert peinar[3] == 2.0 and t > _plano(hp, "tensar").desde
    assert s["tensar la cumbrera"][0] == pytest.approx(t + PL.dura(peinar))
    assert s["tensar la cumbrera"][0] + PL.dura(s["tensar la cumbrera"][1]) < _palabra(hp, "Por eso la gaza")
    # El apoyo se quita apenas tensa, sin que se mire: el plano del toldo lo espera en su último cuadro.
    t, apoyo = s["quitar el apoyo"]
    assert apoyo[1:3] == (2638, 2638) and t == pytest.approx(_plano(hp, "toldo").desde)
    # El viento empieza con su plano y sigue en los dos que vienen, sin volver a empezar.
    assert s["viento"][0] == pytest.approx(_plano(hp, "lona").desde)
    k = [PL.motor_en(hp.segmentos, e.desde + 0.5)[0] for e in hp.planos[4:]]
    assert k == sorted(k) and k[0] > 3508
    # El nudo, en el viento, sigue varios segundos después de que calla la voz.
    uso = next(t + MO._fin_palabras(L) for t, c, L in hp.frases if c == "aplicacion-uso")
    assert _plano(hp, "nudo-en-el-viento").hasta >= uso + 3.0 - 1e-3
    # Solo lo que va a velocidad real suena.
    reales = sum(b - a for a, b in hp.real)
    assert reales == pytest.approx(244 / 60 + 15.0, abs=0.1)


def test_las_cuerdas_de_los_lados_del_toldo_salen_en_un_corte():
    """El motor las tiene desde que empieza «tensar el toldo»: sin el corte, aparecían de golpe en el plano de lejos (24 dic).
    La toma nueva sigue en «lona» sin que la cámara brinque."""
    ap = AP["as-de-guia"]()
    hp = _horario("as-de-guia", ap)
    toldo, tensa, lona = (_plano(hp, c) for c in ("toldo", "lona-tensa", "lona"))
    s = {x[0]: (t, x) for t, x in hp.segmentos}
    salen = ap["fases"]["tensar el toldo"][0]
    assert s["tensar el toldo"][0] == pytest.approx(tensa.desde, abs=1e-3)
    # El plano de antes dura lo que tarda la lona en colocarse, si su voz no dura más: el corte no la interrumpe ni la espera.
    colocada = s["colocar el toldo"][0] + PL.dura(s["colocar el toldo"][1])
    assert colocada - toldo.desde == pytest.approx(next(p for p in PL.PLANOS["toldo"] if p.clave == "toldo").minimo, abs=1e-3)
    assert colocada <= toldo.hasta + 1e-3
    # En el cuadro `salen`, que es también el último de «colocar el toldo», todavía no están: se ven desde el siguiente.
    assert PL.motor_en(hp.segmentos, tensa.desde - 1e-3)[0] == salen and PL.motor_en(hp.segmentos, tensa.desde + 1e-4)[0] == salen + 1
    assert PL.motor_en(hp.segmentos, lona.desde - 1e-3)[0] == ap["fases"]["tensar el toldo"][1]
    assert lona.desde - tensa.desde == pytest.approx(2.1, abs=1e-3) and not any(tensa.desde < x < lona.desde for x, _, _ in hp.frases)
    # Un cuadro después de otro, a los dos lados de la unión: la cámara se mueve lo mismo que dentro de cada plano.
    cams = PL.tomas(U.lugar("comedor"), None, 16 / 9)
    ruta = [K.ruta(PL.metas(e, cams, np.arange(e.desde, e.hasta - 1e-6, 1 / 60), 60, 16 / 9), 60).camaras() for e in (tensa, lona)]
    pos = [np.array([[*c["pos"], *c["target"]] for c in r]) for r in ruta]
    dentro = max(np.linalg.norm(np.diff(p, axis=0), axis=1).max() for p in pos)
    assert np.linalg.norm(pos[1][0] - pos[0][-1]) <= 1.5 * dentro < 0.5


def test_los_tres_planos_del_viento_calzan_con_sus_rafagas():
    """3,3, 5,6 y 5,7 s: los del diseño de «más presencia», en los 15 s que sopla, con una o dos ráfagas cada
    uno."""
    from nudos import toldo
    hp = _horario("as-de-guia", AP["as-de-guia"]())
    v = next(t for t, s in hp.segmentos if s[0] == "viento")
    tres = [_plano(hp, c) for c in ("lona", "nudo-en-el-viento", "lejos")]
    assert [e.hasta - e.desde for e in tres] == pytest.approx([3.3, 5.6, 5.7], abs=0.01)
    assert hp.planos[-1].hasta - v <= toldo.VIENTO_DURA and not any(e.pendiente for e in hp.planos)
    for e in tres:
        assert 1 <= sum(e.desde - v < r.t < e.hasta - v for r in toldo.RACHAS) <= 2, e.clave
    # La cámara se queda con la esquina que tira hasta que pasa la primera ráfaga, y llega al nudo con la segunda.
    _, (t1, toma), (t2, nudo) = tres[1].camara
    assert (toma, nudo) == ("esquina-viento", "nudo-viento")
    assert t1 - v >= toldo.RACHAS[1].t and t2 - v <= toldo.RACHAS[2].t + toldo.RACHAS[2].dura / 2


def test_con_el_viento_la_camara_ve_la_esquina_y_despues_el_nudo():
    """Donde quedan con la cumbrera que cede (la corrida del 30 nov): la esquina y el prusik, y el nudo con su
    chicote."""
    esquina, prusik, nudo, chicote = (-261.1, 2.5, 228.8), (-291.0, 0.0, 232.5), (-311.0, 0.0, 233.0), (-311.5, 0.0, 219.0)
    cams = PL.tomas(U.lugar("comedor"), None, 16 / 9)

    def ve(toma, p):
        x, y = MO._proyectar(cams[toma], np.array(p), (1920, 1080))
        return 0.04 < x / 1920 < 0.96 and 0.04 < y / 1080 < 0.96
    assert all(ve("esquina-viento", p) for p in (esquina, prusik, nudo, chicote))
    assert all(ve("nudo-viento", p) for p in (prusik, nudo, chicote)) and not ve("nudo-viento", esquina)


def test_en_el_as_de_guia_la_camara_no_se_va_del_nudo_mientras_se_ata():
    hp = _horario("as-de-guia", AP["as-de-guia"]())
    atado = next(t + PL.dura(s) for t, s in hp.segmentos if s[0] == "paso 2")
    (_, a), (tv, b), (t2, c) = _plano(hp, "atar").camara
    assert (a, b, c) == ("nudo", "nudo", "cumbrera") and t2 == pytest.approx(tv + PL.ABRIR)
    assert tv >= atado - PL.ANTES_DE_QUIETO - 1e-6 and tv >= _palabra(hp, "y el firme") - 1e-3
    assert _plano(hp, "atar").hasta >= t2 - 1e-3


def test_en_la_mesa_cada_cosa_se_mueve_cuando_se_nombra():
    hp = _horario("amarre-cuadrado", AP["amarre-cuadrado"]())
    s = {x[0]: (t, x) for t, x in hp.segmentos}
    # Las vueltas, con lo que hace; los ahorcados y el cierre, con sus palabras del porqué.
    assert s["paso 2"][1][1:3] == (0, 834)
    assert s["paso 4"][1][1:3] == (834, 1621) and s["paso 4"][0] >= _palabra(hp, "y los ahorcados,") - PL.CON_LA_VOZ - 1e-3
    assert s["paso 6"][1][1:3] == (1621, 2178) and s["paso 6"][0] >= _palabra(hp, "Con los palos") - PL.CON_LA_VOZ - 1e-3
    # «Encima va el tablero» se dice cuando llega el tablero, no antes.
    llega = PL.cuando(hp.segmentos, 4170)
    assert _palabra(hp, "Encima va el tablero.") >= llega
    assert s["ollas"][1][3] == 1.0 and s["parar el costado"][1][3] == 1.0


def test_en_la_repisa_la_tabla_empieza_colgada_y_la_carga_va_a_velocidad_real():
    hp = _horario("eslinga-de-andamio", AP["eslinga-de-andamio"]())
    for clave in ("repisa", "eslinga", "punta"):
        e = _plano(hp, clave)
        assert {PL.motor_en(hp.segmentos, t)[0] for t in np.linspace(e.desde + 0.4, e.hasta - 0.01, 9)} == {60}
    (t, s), = [(t, x) for t, x in hp.segmentos if x[0] == "taza-2"]
    assert s[1:4] == (60, 552, 1.0) and t == pytest.approx(_plano(hp, "carga").desde + PL.MOVER_PLANO)
    assert hp.real == [(pytest.approx(t), pytest.approx(t + 492 / 60))]


def _entra_todo_el_peso(hp: PL.Horario) -> float:
    """Cuándo termina de entrar el peso de la última cosa que se apoya en la repisa."""
    return PL.cuando(hp.segmentos, _repisa()["fases"]["olla-3"][1]) + 0.4


def test_en_la_repisa_se_ve_entrar_el_peso_de_la_ultima_cosa_y_que_aguanta():
    # El motor se queda en el último cuadro del segmento: si terminara con «olla-3», ese peso no entraría nunca.
    hp = _horario("eslinga-de-andamio", AP["eslinga-de-andamio"]())
    t = _entra_todo_el_peso(hp)
    assert t <= _plano(hp, "carga").hasta and _plano(hp, "eslinga-cargada").hasta >= t + 2.0
    for t0 in (10.0, 35.0):        # en el reel, con «por-que» y sin ella
        hp = _reel("eslinga-de-andamio", AP["eslinga-de-andamio"](), 5.0, t0=t0 + 10.0)
        assert hp.fin >= _entra_todo_el_peso(hp) + 2.0


def test_cada_instante_muestra_su_cuadro_del_motor():
    segs = [(10.0, ("a", 100, 220, 2.0, False)), (12.0, ("b", 300, 600, 3.0, True))]
    assert PL.motor_en(segs, 9.0) == (100, "pausa")
    assert PL.motor_en(segs, 10.5) == (160, "a")          # a 2×: medio segundo son 60 cuadros
    assert PL.motor_en(segs, 11.5) == (220, "pausa")      # terminó «a»: quieto hasta «b»
    k, fase = PL.motor_en(segs, 12.0 + 300 / 60 / 3.0 / 2)
    assert fase == "b" and k == 450                       # la mitad de la cámara rápida es la mitad
    assert PL.motor_en(segs, 99.0) == (600, "pausa")
    # `cuando` es lo contrario, también en la cámara rápida.
    for cuadro in (100, 160, 220, 300, 345, 450, 590):
        assert PL.motor_en(segs, PL.cuando(segs, cuadro) + 1e-6)[0] == pytest.approx(cuadro, abs=1)
    assert PL.cuando(segs, 250) is None


def _del_motor(slug: str, planos, t0: float, fps: int) -> list:
    """Los planos de un piloto puestos en el video a `fps` desde `t0`, con los del video o los del reel: por cada
    uno, su nombre, los cuadros del motor que muestra y lo más que puede avanzar de un cuadro del video al otro."""
    spec, ap = cargar(slug), AP[slug]()
    escena = spec.video.aplicacion.escena
    ideas = _ideas(slug) if planos is None else {i: L for i, L in _ideas(slug).items() if i in ("para", "por-que")}
    hp = PL.horario(escena, ap, ideas, t0, planos=planos)
    out = []
    for e in hp.planos:
        a, b = int(round(e.desde * fps)), int(round(e.hasta * fps))
        ks = [c.practica for c in PL.cuadros(e, a, b, fps, hp, ap, spec, 16 / 9)]
        corre = [s[3] * (1 + MO.LENTO_PUNTAS if s[4] else 1) for t, s in hp.segmentos if t < e.hasta and t + PL.dura(s) > e.desde]
        out.append((e.clave, ks, max(corre, default=0.0) * 60 / fps + 1))
    return out


@pytest.mark.parametrize("slug", CON_PLANOS)
@pytest.mark.parametrize("variante", ["video", "reel", "reel con por-que"])
@pytest.mark.parametrize("fps", [30, 60])
def test_dentro_de_un_plano_el_motor_no_salta_cuadros(slug, variante, fps):
    """La frontera entre dos fases de un plano: el motor no pasa de golpe a otro cuadro (lo que no muestra no se
    ve, pero lo de antes y lo de después sí, sin un corte que lo tape), ni vuelve atrás. Un plano que espera antes
    de moverse muestra el cuadro con que empieza lo suyo, no el último de lo que se vio antes. Y el primer cuadro
    del plano es del plano, caiga donde caiga el corte."""
    escena = cargar(slug).video.aplicacion.escena
    planos = {"video": None, "reel": PL.REEL[escena][0], "reel con por-que": PL.REEL[escena][1]}[variante]
    for corrido in (0.0, 0.3, 0.45, 0.7):
        for clave, ks, tope in _del_motor(slug, planos, 100.0 + corrido / fps, fps):
            d = np.diff(ks)
            malos = np.flatnonzero((d < 0) | (d > tope))
            assert not len(malos), (slug, variante, clave, [(int(j), ks[j], ks[j + 1]) for j in malos[:3]], f"no más de {tope:.0f}")


@pytest.mark.parametrize("fps", [30, 60])
def test_un_tramo_que_empieza_a_mitad_de_un_cuadro_no_repite_ni_salta(fps):
    """A velocidad real, de un cuadro del video al otro el motor avanza siempre lo mismo, empiece donde empiece el tramo."""
    for ini in (10.0, 10.0 + 0.5 / 60, 34.6333, 34.625, 33.2 + 1 / 240):
        segs = [(ini, ("levantar", 1568, 1850, 1.0, False))]
        a = math.ceil(ini * fps)
        ks = np.array([PL.motor_en(segs, i / fps)[0] for i in range(a, a + 4 * fps)])
        assert set(np.diff(ks)) == {60 // fps}, (ini, ks[:8])


def test_todas_las_escenas_con_planos_tienen_su_prueba():
    """Una escena nueva (de los otros 33) necesita las fases de su motor en AP: sin ellas, nadie mira sus
    fronteras."""
    con = {cargar(s).video.aplicacion.escena for s in CON_PLANOS}
    assert con == set(PL.PLANOS) == set(PL.REEL), "agrega a AP y a CON_PLANOS las fases de las escenas nuevas"
    assert set(AP) == set(CON_PLANOS)


def test_lo_que_el_motor_todavia_no_tiene_queda_marcado():
    def pendientes(slug, ap):
        return [e.clave for e in _horario(slug, ap).planos if e.pendiente]

    # El viento de hoy: 6 s, y la cuerda no se mueve.
    assert pendientes("as-de-guia", _arbol()) == ["nudo-en-el-viento", "lejos"]
    assert pendientes("as-de-guia", _arbol(15.0, mueve=False)) == ["nudo-en-el-viento", "lejos"]
    assert pendientes("as-de-guia", _arbol(6.0, mueve=True)) == ["nudo-en-el-viento", "lejos"]
    assert pendientes("as-de-guia", _arbol(15.0, mueve=True)) == []
    # En el reel con «por-que» el viento empieza dos veces: ninguna pasa de lo que sopla.
    ideas = {i: L for i, L in _ideas("as-de-guia").items() if i in ("para", "por-que")}
    for planos in PL.REEL["toldo"]:
        for sopla, falta in ((15.0, False), (1.0, True)):
            hp = PL.horario("toldo", _arbol(sopla, mueve=True), ideas, 30.0, planos=planos)
            assert any(e.pendiente for e in hp.planos) == falta
    # Las ollas de hoy: las tres a la vez, en 1,5 s.
    assert pendientes("amarre-cuadrado", _mesa()) == ["carga", "junta-cargada", "lejos"]
    assert pendientes("amarre-cuadrado", _mesa(7.2)) == []
    assert pendientes("eslinga-de-andamio", _repisa()) == []


# --------------------------------------------------------------------------
# La cámara
# --------------------------------------------------------------------------
def _todos():
    for escena, planos in PL.PLANOS.items():
        yield escena, planos
        for lista in PL.REEL[escena]:
            yield escena, lista


def test_cada_plano_nombra_tomas_de_su_lugar():
    lugar = {"toldo": "comedor", "mesa-de-campamento": "cocina", "repisa-colgante": "cocina", **PL.LUGAR}
    assert set(PL.PLANOS) == set(PL.REEL) == set(lugar) == {cargar(s).video.aplicacion.escena for s in CON_PLANOS}
    for escena, planos in _todos():
        assert {n for p in planos for _, n in p.camara} <= set(PL.TOMAS[lugar[escena]]), escena
        assert all(p.camara for p in planos) and all(p.pide in (None, *PL.PIDE) for p in planos)


def _lugar(clave: str, tabla: float | None = None):
    """Un lugar de la utilería; con `tabla`, la de la repisa a esa altura (T22c la baja a 116)."""
    l = U.lugar(clave)
    if tabla is not None:
        l.objeto("tabla-repisa").datos["centro"] = [0.0, 235.0, tabla]
    return l


@pytest.mark.parametrize("slug,lugar,tabla", [("as-de-guia", "comedor", None), ("amarre-cuadrado", "cocina", None),
                                              ("eslinga-de-andamio", "cocina", 131.0),
                                              ("eslinga-de-andamio", "cocina", 116.0)])
def test_la_camara_no_se_para_ni_da_tirones(slug, lugar, tabla):
    from nudos.fisica.calidad import medir
    ap = AP[slug]()
    hp = _horario(slug, ap)
    fps, asp = 30, 16 / 9
    camaras = PL.tomas(_lugar(lugar, tabla), ap, asp)
    for e in hp.planos:
        taus = np.arange(int(round(e.desde * fps)), int(round(e.hasta * fps))) / fps
        cams = K.ruta(PL.metas(e, camaras, taus, fps, asp), fps).camaras()
        r = medir([np.asarray(c["pos"], float).reshape(1, 3) for c in cams], fps)
        # 71 d/s² es lo que la apertura de la cumbrera ya tenía (de golpe, 153).
        assert r["paradas"] == 0 and r["quietos"] == 0, e.clave
        assert r["aceleracion"]["max"] < 71, (e.clave, r["aceleracion"])


def test_en_el_vertical_la_toma_se_aleja_y_lo_que_mira_sube_al_medio_de_su_area():
    l = U.lugar("comedor")
    area = (0.05, 0.22, 0.95, 0.62)
    h, v = PL.tomas(l, None, 16 / 9), PL.tomas(l, None, 9 / 16, area)
    for nombre, t in PL.TOMAS["comedor"].items():
        d = [np.linalg.norm(np.subtract(c[nombre]["pos"], c[nombre]["target"])) for c in (h, v)]
        assert d[1] == pytest.approx(d[0] * t["alto"])
        mira = t.get("angosto", h[nombre]["target"])              # el vertical puede mirar a otro punto (el toldo, 23 dic)
        _, y = MO._proyectar(v[nombre], np.asarray(mira, float), (1080, 1920))
        assert y / 1920 == pytest.approx(0.42, abs=0.02), nombre


def test_el_ocho_junto_a_la_roldana_queda_sobre_el_subtitulo_del_reel():
    """El subtítulo empieza en el 65 % del alto (la previa, 26 dic); la argolla de la roldana sigue en el cuadro."""
    from nudos import lugares as L
    l = L.lugar("asta")
    h, v = PL.tomas(l, None, 16 / 9)["roldana-cerca"], PL.tomas(l, None, 9 / 16, (0.05, 0.22, 0.95, 0.62))["roldana-cerca"]
    assert np.allclose(h["target"], PL.TOMAS["asta"]["roldana-cerca"]["mira"])                      # el horizontal no cambia
    alto = lambda p: MO._proyectar(v, np.array(p), (1080, 1920))[1] / 1920                         # noqa: E731
    assert alto((-5.6, 2.9, 596.8)) < 0.6 and alto((-8.7, 3.0, 612.0)) > 0.04


def test_el_reel_del_tensor_ajustable_muestra_el_nudo_que_se_corre_y_se_traba():
    """Con la previa (26 dic) se oía cómo se corre y se traba, y se veía la tienda de lejos. La cámara va con el nudo: cabe entero
    al empezar y corrido del todo, sobre el subtítulo, que empieza en el 65 % del alto, y con el pie de la estaca."""
    from nudos import lugares as L
    corto, largo = PL.REEL["viento-a-la-estaca"]
    assert [m.de for m in corto[0].motor] == ["correr", "tensar"] and [p.clave for p in corto] == ["prueba", "lejos"]
    assert [p.clave for p in largo] == ["prueba", "por-que", "lejos"] and largo[0].motor == PL._VIENTO
    l = L.lugar("tienda")
    tomas = PL.tomas(l, None, 9 / 16, (0.05, 0.22, 0.95, 0.62))
    # Las esquinas del nudo en el motor, recién atado y corrido del todo.
    for nombre, (x0, y0, z0), (x1, y1, z1) in ((corto[0].camara[0][1], (134.4, -271.2, 3.5), (139.7, -254.2, 7.2)),
                                               (corto[0].camara[-1][1], (134.7, -251.2, 6.8), (139.1, -244.0, 9.9))):
        puntos = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)] + [(137.5, -272.0, 0.0)]
        q = np.array([MO._proyectar(tomas[nombre], np.array(p), (1080, 1920)) for p in puntos]) / (1080, 1920)
        assert q[:, 0].min() > 0.05 and q[:, 0].max() < 0.95 and q[:, 1].min() > 0.22 and q[:, 1].max() < 0.63, nombre


def test_el_reel_de_la_vuelta_de_braza_muestra_el_nudo_que_aguanta_y_se_deshace():
    """Con la previa (26 dic), «mientras tiras, aguanta» y «se deshace casi sola» se oían con el atado de lejos. El nudo se ve de
    cerca en las dos, sobre el subtítulo, que empieza en el 65 % del alto. El que lleva «por-que» no cambia."""
    from nudos import lugares as L
    corto, largo = PL.REEL["atado-de-lena"]
    assert [p.clave for p in corto] == ["prueba", "aguanta", "deshacer"] and corto[1].empieza == ("subir", 3.0)
    assert [m.de for m in corto[2].motor] == ["deshacer"]
    assert [p.clave for p in largo] == ["prueba", "por-que", "lejos"] and largo[0].camara[0][1] == "atado-sube"
    tomas = PL.tomas(L.lugar("lena"), None, 9 / 16, (0.05, 0.22, 0.95, 0.62))
    # Los bordes del nudo en el motor: al empezar «aguanta», al terminarla y recién llegado al suelo.
    for clave, puntos in (("aguanta", ((51.4, 141.3, 4.3), (47.8, 146.8, 17.5))),
                          ("aguanta", ((47.3, 150.3, 34.7), (49.5, 143.8, 19.7), (44.2, 152.5, 26.0))),
                          ("deshacer", ((52.0, 148.5, 11.4), (45.3, 159.3, 5.7), (50.4, 150.6, 0.6)))):
        toma = next(p for p in corto if p.clave == clave).camara[0][1]
        q = np.array([MO._proyectar(tomas[toma], np.array(p), (1080, 1920)) for p in puntos]) / (1080, 1920)
        assert q[:, 0].min() > 0.05 and q[:, 0].max() < 0.95 and q[:, 1].min() > 0.12 and q[:, 1].max() < 0.655, (clave, q)


@pytest.mark.parametrize("slug,palabras,tomas_", [
    ("cabeza-de-turco", ("y",), ("anillo-abajo-a", "anillo-sube")),
    ("pescador", ("unes",), ("viento-roto", "pescador-cerca")),
    ("pescador-doble", ("firme",), ("esquina-a", "anillo-viento")),
    ("amarre-diagonal", ("se",), ("mesa-diagonal", "diagonal-cerca")),
    ("mariposa-alpina", ("y",), ("carga", "mariposa-viento")),
    ("nudo-de-liberacion-rapida", ("el", "y"), ("anilla-tensa", "anilla-cerca", "tienda-costado")),
    ("ballestrinque-doble", ("el", "con"), ("balde-colgado", "poste-balde-cerca", "balde-lejos"))])
def test_en_siete_reels_el_nudo_se_ve_de_cerca_mientras_la_voz_lo_nombra(slug, palabras, tomas_):
    """De lejos no se veía (Gabriel, 27 dic). Cada corte cae CON_LA_VOZ antes de su palabra, y el reel dura y dice lo mismo que
    con la prueba y el plano de lejos (`planos._reel_33`)."""
    spec = cargar(slug)
    escena, voz = spec.video.aplicacion.escena, MO.voces_estimadas(G.reel(spec, por_que=True))["aplicacion"]
    ap = _fases(FASES_33[slug], "viento" if slug in VIENTO else None)
    corto, largo = PL.REEL[escena]
    hp = PL.horario(escena, ap, {"para": voz}, 20.0, planos=corto)
    ini = hp.frases[0][0]
    assert tuple(e.camara[0][1] for e in hp.planos) == tomas_
    for e, palabra in zip(hp.planos[1:], palabras):
        w = min(voz.palabras, key=lambda w: abs(ini + w.inicio - PL.CON_LA_VOZ - e.desde))
        assert abs(ini + w.inicio - PL.CON_LA_VOZ - e.desde) < 1e-3 and w.texto.strip(",.:").lower() == palabra
    # Como era: los mismos movimientos en la prueba, y de lejos hasta el final.
    motor = tuple(m for p in corto for m in p.motor)
    antes = PL.horario(escena, ap, {"para": voz}, 20.0, planos=PL._reel_33(motor, tomas_[0], tomas_[1], tomas_[-1])[0])
    assert abs(hp.fin - antes.fin) < 1e-3 and [a for a, *_ in hp.frases] == [a for a, *_ in antes.frases]
    assert [p.clave for p in largo] == ["prueba", "por-que", "lejos"]


def test_un_plano_que_empieza_con_palabras_que_la_voz_no_dice_avisa():
    voz = MO.voces_estimadas(G.reel(cargar("pescador"), por_que=True))["aplicacion"]
    with pytest.raises(ValueError, match="no dice «amarras las dos»"):
        PL._al_decir({("para", 0): (0.0, voz)}, "amarras las dos")


def test_el_anillo_de_la_panoleta_sube_entero_sobre_el_subtitulo():
    """La cámara no se mueve: el anillo cabe abajo y arriba, y el subtítulo empieza en el 65 % del alto."""
    from nudos import lugares as L
    t = PL.tomas(L.lugar("tienda"), None, 9 / 16, (0.05, 0.22, 0.95, 0.62))["anillo-sube"]
    for z in (90.4, 103.6):         # el borde de abajo antes de subir y el de arriba al terminar (el motor)
        q = np.array([MO._proyectar(t, np.array((x, y, z)), (1080, 1920)) for x in (139.8, 145.2) for y in (-2.7, 2.7)]) / (1080, 1920)
        assert q[:, 0].min() > 0.05 and q[:, 0].max() < 0.95 and q[:, 1].min() > 0.12 and q[:, 1].max() < 0.65, q


def test_el_prusik_de_la_cumbrera_cabe_entero_en_sus_tomas():
    """Quedaba cortado en el borde derecho de «prusik-cerca» y de «anillo»: miraban 16 d más allá (22 dic)."""
    l = U.lugar("comedor")
    C = next(c for c in l.cuerdas if c.nombre == "cumbrera").puntos
    z = l.lona["esquinas"][0]
    x = z[0] + U.OJAL_BORDE * np.sqrt(2) - U.PRUSIK_DIST
    O = U.punto_en(C, np.interp(x, C[:, 0], np.arange(len(C))))
    nudo = U.prusik_apretado(O, (1.0, 0.0, 0.0), (0.0, 0.0, 1.0))["cuerda"]
    # Quieto y con el viento, que lo baja hasta 7 d y lo corre 1,5 (los cuadros del toldo del as de guía).
    donde = np.vstack([nudo + d for d in ([0.0, 0.0, 0.0], [1.5, 1.0, -4.0], [1.0, 0.0, -7.0])])
    for asp, tam, area, nombres in ((16 / 9, (1920, 1080), None, ("prusik", "prusik-cerca", "anillo")),
                                    (9 / 16, (1080, 1920), (0.05, 0.22, 0.95, 0.62), ("prusik-cerca",))):
        T = PL.tomas(l, None, asp, area)
        for nombre in nombres:
            q = np.array([MO._proyectar(T[nombre], p, tam) for p in donde[::5]]) / tam
            assert 0.05 < q.min() and q.max() < 0.95, (nombre, asp, q.min(axis=0), q.max(axis=0))


def test_las_tomas_de_la_repisa_siguen_a_la_tabla():
    # T22c la baja de 35 a 48 cm bajo el palo: el encuadre va con ella. El de arriba, con el palo.
    antes, despues = (PL.tomas(_lugar("cocina", z), None, 16 / 9) for z in (131.0, 116.0))
    for nombre, t in PL.TOMAS["cocina"].items():
        if "pos" not in t or not {"tabla", "palo"} & set(t):
            continue
        baja = 15.0 if "tabla" in t else 0.0
        for k in ("pos", "target"):
            assert np.subtract(antes[nombre][k], despues[nombre][k]) == pytest.approx([0, 0, baja], abs=1e-9), nombre


def test_el_plano_de_la_eslinga_sube_por_la_cuerda_cuando_la_voz_lo_dice():
    # «Como en mis fotos» (29 nov): un as de guía une los extremos a 16 d de la tabla, de ahí sube una sola
    # cuerda y arriba hay otro, pegado al palo.
    hp = _horario("eslinga-de-andamio", _repisa())
    e = _plano(hp, "eslinga")
    (tv, abajo), (t2, arriba) = e.camara[-2:]
    assert (abajo, arriba) == ("atras", "arriba") and t2 == pytest.approx(tv + PL.ABRIR) and e.hasta >= t2 - 1e-3
    assert tv >= _palabra(hp, "De ahí,") - 1e-3
    assert [x for x, _ in e.camara] == sorted(x for x, _ in e.camara)
    l = _lugar("cocina", 116.0)
    cams = PL.tomas(l, None, 16 / 9)
    palo, tabla = l.objeto("palo-repisa").datos["a"][2], 116.0
    x, y = 54.0, 235.0
    ve = lambda toma, z: 0 < MO._proyectar(cams[toma], np.array([x, y, z]), (1920, 1080))[1] < 1080   # noqa: E731
    # Cada toma ve su as de guía, y la de abajo, también la eslinga.
    assert ve("atras", tabla + 16) and ve("atras", tabla) and ve("delante", tabla + 16) and ve("punta", tabla + 16)
    assert ve("arriba", palo) and ve("arriba", palo - 10) and not ve("arriba", tabla)


def _mesa_con_ollas() -> list:
    """Las orillas de la mesa del amarre y de lo que lleva encima, con las asas de la olla grande (T22c)."""
    p = _aro(0.0) + _aro(36.6) + [(8.0, -30.0, 140.9)] + [(x, y, 102.0) for x in (-69, 69) for y in (-44, 44)]
    p += [(x, y, 92.0) for x in (-60, 60) for y in (-58, 58)] + [(x, y, 110.0) for x, y in ((-28, -2), (24, 12))]
    return p + [(8.0 + s * 37.0 * np.cos(np.radians(105)), -30.0 + s * 37.0 * np.sin(np.radians(105)), z)
                for s in (-1, 1) for z in (115.0, 125.0)]


@pytest.mark.parametrize("toma", ["repisa", "repisa-cerca", "repisa-media", "atras", "punta", "cocina-repisa"])
def test_del_lado_del_sol_la_mesa_queda_a_un_lado_de_la_eslinga(toma):
    """Los cuadros clave (30 nov): desde −y la cuerda, negra, se veía a contraluz. Las tomas van con el sol detrás
    o de lado, y la mesa, que queda de ese lado, no se ve detrás de la eslinga de la punta derecha."""
    l = _lugar("cocina", 116.0)
    cam = PL.tomas(l, None, 16 / 9)[toma]
    x = lambda p: MO._proyectar(cam, np.array(p, float), (1920, 1080))[0]   # noqa: E731
    eslinga = min(x((54.0 + a, 235.0 + b, z)) for a in (-4.0, 4.0) for b in (-8.0, 8.0) for z in (114.0, 130.0))
    assert max(x(p) for p in _mesa_con_ollas()) < eslinga and 0 < eslinga < 1920
    d = np.subtract(cam["pos"], cam["target"])[:2]
    assert d @ U.sol_en_planta(l) / np.linalg.norm(d) > 0.1


def test_arriba_la_mesa_no_tapa_el_as_de_guia():
    l = _lugar("cocina", 116.0)
    cams = PL.tomas(l, None, 16 / 9)
    GRANDE = (8.0, -30.0, l.objeto("olla-1").datos["en"][2] + 49.6)      # la olla grande, con su tapa (T22c)
    y = lambda toma, p: MO._proyectar(cams[toma], np.array(p, float), (1920, 1080))[1]   # noqa: E731
    alto_mesa = max([o.datos["en"][2] + o.datos.get("alto", 9.0) for o in l.objetos
                     if o.nombre in ("olla-1", "olla-2", "taza-1")])
    for p in [GRANDE, *((x, yy, alto_mesa) for x in (-98.0, 0.0, 98.0) for yy in (-58.0, 58.0))]:
        assert y("arriba", p) > y("arriba", (54.0, 235.0, 176 - 12))
    # Arriba, la mesa ya está fuera del cuadro: detrás de la cuerda que sube no hay nada.
    assert min(y("arriba", (x, yy, alto_mesa)) for x in (-98.0, 0.0, 98.0) for yy in (-58.0, 58.0)) > 1080


def test_en_la_carga_el_amarre_es_lo_mas_grande_y_su_pata_no_tapa_las_ollas():
    l = U.lugar("cocina")
    cams = PL.tomas(l, None, 16 / 9)
    cam = cams["carga"]
    dist = lambda p, c=cam: float(np.linalg.norm(np.subtract(p, c["pos"])))   # noqa: E731
    juntas = [(x, y, z) for x in (-69.0, 69.0) for y in (-44.0, 44.0) for z in (87.5, 60.0)]
    primera, segunda = sorted(juntas, key=dist)[:2]
    assert primera == (-69.0, 44.0, 87.5)
    otra = min((j for j in juntas if j[:2] != primera[:2]), key=dist)
    assert dist(otra) > 1.7 * dist(primera)
    u = lambda p: MO._proyectar(cam, np.array(p, float), (1920, 1080))   # noqa: E731
    assert 0 < u(primera)[0] < 1920 and 0 < u(primera)[1] < 1080
    # La pata (radio 2,5) y cada cosa, en el ancho del cuadro: no se cruzan.
    k = 1080 / 2 / np.tan(np.radians(cam["fov"]) / 2)
    pata, rp = u((-69.0, 44.0, 98.0))[0], 2.5 * k / dist((-69.0, 44.0, 98.0))
    for n in ("olla-1", "olla-2", "taza-1"):
        o = l.objeto(n)
        p = np.add(o.datos["en"], [0, 0, 5.0])
        assert 0 < u(p)[1] < 1080 and abs(u(p)[0] - pata) > rp + o.datos["r"] * k / dist(p), n


# La olla grande de T22c en la mesa: su centro, su radio y su alto con la tapa. Lo demás de la mesa, por arriba.
GRANDE, R_GRANDE, ALTO_GRANDE = (8.0, -30.0, 91.25), 25.0, 49.6


def _aro(z: float, n: int = 24) -> list:
    return [(GRANDE[0] + R_GRANDE * np.cos(a), GRANDE[1] + R_GRANDE * np.sin(a), GRANDE[2] + z)
            for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]


@pytest.mark.parametrize("asp,tam,area", [(16 / 9, (1920, 1080), None), (9 / 16, (1080, 1920), (0.05, 0.22, 0.95, 0.62))])
def test_la_olla_grande_cabe_entera_en_la_carga_y_de_lejos(asp, tam, area):
    cams = PL.tomas(U.lugar("cocina"), None, asp, area)
    puntos = _aro(0.0) + _aro(36.6) + [(GRANDE[0], GRANDE[1], GRANDE[2] + ALTO_GRANDE)]
    # En el reel no sale «esquina».
    for toma in ("carga", "cocina", *(("esquina",) if asp > 1 else ())):
        for p in puntos:
            x, y = MO._proyectar(cams[toma], np.array(p), tam)
            assert 0.02 * tam[0] < x < 0.98 * tam[0] and 0.03 * tam[1] < y < 0.97 * tam[1], (toma, p, x, y)
    # En la carga, la pata de adelante no la tapa.
    cam = cams["carga"]
    u = lambda p: MO._proyectar(cam, np.array(p, float), tam)   # noqa: E731
    k = tam[1] / 2 / np.tan(np.radians(cam["fov"]) / 2)
    dist = lambda p: float(np.linalg.norm(np.subtract(p, cam["pos"])))   # noqa: E731
    pata = (-69.0, 44.0, 98.0)
    assert abs(u(GRANDE)[0] - u(pata)[0]) > 2.5 * k / dist(pata) + R_GRANDE * k / dist(GRANDE)


def test_de_lejos_la_repisa_se_ve_entera_con_la_mesa_al_lado():
    l = _lugar("cocina", 116.0)
    cam = PL.tomas(l, None, 16 / 9)["cocina-repisa"]
    u = lambda p: MO._proyectar(cam, np.array(p, float), (1920, 1080))   # noqa: E731
    dentro = lambda p: 0 < u(p)[0] < 1920 and 0 < u(p)[1] < 1080   # noqa: E731
    # La tabla, el palo, y la olla que baja por encima de él.
    for p in ((-62, 235, 116), (62, 235, 116), (-108, 235, 178), (108, 235, 178), (22, 215, 200)):
        assert dentro(p), p
    assert all(dentro(p) for p in _mesa_con_ollas())
    assert max(u(p)[0] for p in _mesa_con_ollas()) < min(u((x, 235, z))[0] for x in (-108, 108) for z in (0, 178))


def test_la_mesa_se_arma_del_lado_del_sol():
    # De frente a él, los palos y los amarres se veían negros (los cuadros clave, 30 nov).
    l = U.lugar("cocina")
    cams = PL.tomas(l, None, 16 / 9)
    for toma in ("costado", "mesa", "cocina"):
        d = np.subtract(cams[toma]["pos"], cams[toma]["target"])[:2]
        assert d @ U.sol_en_planta(l) / np.linalg.norm(d) > 0.6, toma
    # Se ve todo lo que se mueve: el costado que se ata acostado, 260 d más allá, y la mesa.
    u = lambda p: MO._proyectar(cams["mesa"], np.array(p, float), (1920, 1080))   # noqa: E731
    for p in ((-69, -44, 0), (69, 44, 0), (-85, 49, 87), (250, -40, 5), (330, 60, 5), (-69, 44, 102)):
        assert 0 < u(p)[0] < 1920 and 0 < u(p)[1] < 1080, p


def test_la_junta_cargada_se_ve_por_debajo_de_las_tablas_y_entera():
    cams = PL.tomas(U.lugar("cocina"), None, 16 / 9)
    for toma in ("debajo", "debajo-cerca"):
        c = cams[toma]
        # La cámara está más abajo que el tablero (z = 92) y del lado de afuera del travesaño (y = 49).
        assert c["pos"][2] < 90 and c["pos"][1] > 90
        # Y mira casi de lado: desde más abajo, las tablas llenan el cuadro y cortan el amarre.
        baja = (c["target"][2] - c["pos"][2]) / np.hypot(*np.subtract(c["target"], c["pos"])[:2])
        assert 0 < np.degrees(np.arctan(baja)) < 12
        ys = [MO._proyectar(c, np.array([-69.0, 47.0, z]), (1920, 1080)) for z in (74.0, 100.0)]
        assert all(0.1 * 1920 < x < 0.9 * 1920 and 0.05 * 1080 < y < 0.95 * 1080 for x, y in ys)
        assert abs(ys[0][1] - ys[1][1]) > 0.45 * 1080      # el amarre (unos 26 d) llena la mitad del alto


def test_la_repisa_se_ve_por_su_punta_derecha():
    # En la izquierda va la misma eslinga girada media vuelta: ahí el firme sube por detrás.
    for nombre in ("repisa-cerca", "delante", "adentro", "atras", "arriba", "punta"):
        assert PL.TOMAS["cocina"][nombre].get("tabla", PL.TOMAS["cocina"][nombre].get("palo"))[0] > 0, nombre
    # «Por delante» es −y: la toma de delante está de ese lado, y la de atrás, del otro.
    assert PL.TOMAS["cocina"]["delante"]["pos"][1] < 0 < PL.TOMAS["cocina"]["atras"]["pos"][1]


# --------------------------------------------------------------------------
# El reel
# --------------------------------------------------------------------------
def _reel(slug: str, ap, resto: float, t0: float = 35.0, pulso: float = 0.001):
    spec = cargar(slug)
    rl = G.reel(spec, por_que=True)
    return MO._aplicacion_reel(spec, ap, MO.voces_estimadas(rl), {p.clave: p for p in rl}, t0, resto, pulso)


@pytest.mark.parametrize("slug", CON_PLANOS)
@pytest.mark.parametrize("cuadros", [True, False])
def test_el_reel_sigue_mostrando_el_uso_despues_de_la_voz(slug, cuadros):
    hp = _reel(slug, AP[slug]() if cuadros else None, 20.0)
    assert [c for _, c, _ in hp.frases] == ["aplicacion"]
    assert hp.frases[0][2].texto == G.frase_aplicacion_reel(cargar(slug))
    assert hp.fin >= hp.ultima_voz + G.USO_REEL - 1e-3
    # El saco sube en dos planos: su pie, que se despega del pasto, y el nudo (`planos._al_pie`). La aduja, de cerca y entera
    # (`planos._de_cerca`).
    # La vuelta de braza termina de cerca, con el nudo que se deshace (`planos._aguanta_y_se_deshace`).
    sigue = {"constrictor": ["nudo-que-sube", "lejos"], "adujado": ["vueltas", "lejos"],
             "vuelta-de-braza": ["aguanta", "deshacer"],
             # El nudo de cerca mientras la voz lo nombra (`planos._al_oirlo`, `planos._sube_al_decirlo`).
             "cabeza-de-turco": ["sube"], **dict.fromkeys(("pescador", "pescador-doble", "amarre-diagonal", "mariposa-alpina"),
                                                          ["de-cerca"]),
             **dict.fromkeys(("nudo-de-liberacion-rapida", "ballestrinque-doble"), ["de-cerca", "lejos"])}.get(slug, ["lejos"])
    assert [e.clave for e in hp.planos] == ["prueba", *sigue]


@pytest.mark.parametrize("slug", CON_PLANOS)
def test_el_reel_lleva_el_porque_solo_si_sin_el_no_llega_a_45_s(slug):
    claves = lambda hp: [c for _, c, _ in hp.frases]   # noqa: E731
    ap = AP[slug]()
    # Corto: lo lleva. Con 45 s o más, no. Y si con él se pasa de 60, tampoco.
    corto = _reel(slug, ap, 5.0, t0=20.0)
    assert corto.fin + 5.0 < G.REEL[1] and claves(corto) == ["aplicacion", "aplicacion-por-que"]
    assert corto.frases[1][2].texto == G.idea(cargar(slug), "por-que")
    sin = _reel(slug, ap, 20.0)
    assert claves(_reel(slug, ap, G.REEL[0] - sin.fin + 0.1)) == ["aplicacion"]
    assert claves(_reel(slug, ap, G.REEL[0] - sin.fin - 0.1)) in (
        [["aplicacion", "aplicacion-por-que"]] if corto.fin - 20.0 + 35.0 + G.REEL[0] - sin.fin <= G.REEL[1] - 1 else
        [["aplicacion"], ["aplicacion", "aplicacion-por-que"]])


@pytest.mark.parametrize("slug", CON_PLANOS)
@pytest.mark.parametrize("cuadros", [True, False])
@pytest.mark.parametrize("pulso,resto", [(0.6, 4.0), (0.723, 4.31), (0.6, 0.0)])
def test_si_ni_con_el_porque_llega_a_45_s_el_uso_se_alarga(slug, cuadros, pulso, resto):
    ap = AP[slug]() if cuadros else None
    voces = MO.voces_estimadas(G.reel(cargar(slug), por_que=True))
    escena = cargar(slug).video.aplicacion.escena
    natural = lambda t0: PL.horario(escena, ap, {"para": voces["aplicacion"], "por-que": voces["aplicacion-por-que"]},  # noqa: E731
                                    t0, planos=PL.REEL[escena][1])
    # Le faltan 2 s para llegar, también con «por-que».
    t0 = G.REEL[0] - resto - natural(0.0).fin - 2.0
    hp, sin_alargar = _reel(slug, ap, resto, t0=t0, pulso=pulso), natural(t0)
    assert [c for _, c, _ in hp.frases] == ["aplicacion", "aplicacion-por-que"]
    # El cierre empieza en el primer pulso con que llega a 45 s.
    cierre = MO._pulso(hp.fin, pulso, hp.ultima_voz + 0.2) if resto else hp.fin
    assert G.REEL[0] - 1e-3 <= cierre + resto < G.REEL[0] + pulso + 1e-3
    assert abs(hp.fin - cierre) < 1e-3
    # Lo único que cambia es el último plano, el del uso, que sigue sin voz.
    assert hp.planos[:-1] == sin_alargar.planos[:-1] and hp.segmentos == sin_alargar.segmentos
    assert [a for a, *_ in hp.frases] == [a for a, *_ in sin_alargar.frases]
    assert hp.planos[-1].desde == sin_alargar.planos[-1].desde and hp.fin > sin_alargar.fin + 1.0
    # El que ya llega a 45 s no se toca.
    llega = natural(0.0).fin
    assert _reel(slug, ap, 45.0 - llega + 2.0, t0=0.0, pulso=pulso).fin <= llega


# Las fases de las 33 escenas con lo que duran de verdad (las del 24 dic): las de AP son más cortas y parejas.
FASES_33 = json.loads((Path(__file__).parent / "datos" / "fases-33.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("slug", LOS_33)
def test_ningun_plano_de_los_33_queda_en_cero_ni_se_encima_con_el_cierre(slug):
    """En el video y en el reel, con las voces que haya (las que falten, estimadas) y las fases de verdad. El reel del tensor se
    quedaba sin su toma de lejos, y el cierre le pisaba 12 cuadros a la prueba, que salían sin escena (24 dic)."""
    spec, fps = cargar(slug), 60
    ap = _fases(FASES_33[slug], "viento" if slug in VIENTO else None)

    def revisar(hp, fin):
        desde = [int(round(e.desde * fps)) for e in hp.planos] + [int(round(fin * fps))]
        assert all(b - a >= fps for a, b in zip(desde, desde[1:])), [(e.clave, round(e.hasta - e.desde, 2)) for e in hp.planos]
        assert desde[-1] - desde[-2] >= 2.0 * fps

    hp = PL.horario(spec.video.aplicacion.escena, ap, PL.ideas_de(MO.voces_disponibles(G.partes(spec))), CORTE,
                    primera=T0 + MO.VOZ_CAPITULO + 0.3)
    revisar(hp, hp.fin)
    rl = G.reel(spec, por_que=True)
    voces, partes = MO.voces_disponibles(rl), {p.clave: p for p in rl}
    for pulso in (0.6, 0.723):                          # el cierre empieza en el pulso más cercano: antes o después del fin
        for t0 in (25.0, *np.arange(48.0, 48.0 + pulso, 0.1)):              # con «por-que» y sin ella
            hp = MO._aplicacion_reel(spec, ap, voces, partes, float(t0), 6.0, pulso)
            revisar(hp, MO._pulso(hp.fin, pulso, hp.ultima_voz + 0.2))


def test_el_montaje_se_para_si_un_plano_se_queda_sin_su_escena():
    plano = lambda a, b, tipo="practica": SimpleNamespace(clave="prueba", tipo=tipo, desde=a, hasta=b)   # noqa: E731
    cuadros = [SimpleNamespace(practica=k) for k in (0, 1, None)]
    spec = cargar("tensor")
    MO._sin_huecos(spec, [plano(0, 2), plano(2, 3, "cierre")], cuadros, {})
    MO._sin_huecos(spec, [plano(0, 3)], cuadros, None)                      # sin la escena, el plano es un hueco avisado
    for malos in ([plano(0, 3)], [plano(1, 1)]):
        with pytest.raises(MO.MontajeError, match="prueba"):
            MO._sin_huecos(spec, malos, cuadros, {})


def test_en_el_reel_de_la_mesa_la_olla_grande_se_apoya_y_todo_queda_quieto():
    ap = _mesa(7.2)
    for t0 in (20.0, 40.0):        # con «por-que» y sin ella
        hp = _reel("amarre-cuadrado", ap, 5.0, t0=t0)
        assert hp.fin >= PL.cuando(hp.segmentos, ap["fases"]["ollas"][1]) + 2.0


def test_el_reel_termina_con_el_plano_del_uso():
    # Es el que se alarga.
    for listas in PL.REEL.values():
        assert all(planos[-1].silencio is not None for planos in listas)


def test_la_duracion_del_uso_en_el_reel_es_la_del_guion():
    assert PL._USO_REEL == G.USO_REEL


# --------------------------------------------------------------------------
# El sonido y la huella
# --------------------------------------------------------------------------
def test_el_foley_solo_oye_lo_que_va_a_velocidad_real():
    hp = PL.Horario([], [(10.0, ("a", 0, 600, 5.0, True)), (12.0, ("b", 600, 720, 1.0, False)),
                         (13.0, ("c", 720, 1320, 1.0, False))], [], 30.0, 0.0)
    # «b» se corta donde empieza «c».
    assert hp.real == [(12.0, 13.0), (13.0, 23.0)]
    assert MO._tramos_reales(hp, 300, 450, 30) == [(360, 390), (390, 450)]
    assert MO._tramos_reales(hp, 0, 360, 30) == []


def test_en_la_mesa_el_foley_no_oye_el_amarre_que_gira_con_su_costado():
    from nudos import foley as FO
    from nudos.armado import _Visto, _paso_cuerda
    # Dos vueltas de cuerda pegadas, que giran enteras con el costado: en su marco no se deslizan.
    a = np.linspace(0, 4 * np.pi, 200)
    X = np.column_stack([3 * np.cos(a), 3 * np.sin(a), a / (2 * np.pi)])
    n = 30
    giro = np.linspace(0, np.pi / 2, n)
    M = np.repeat(np.eye(4)[None], n, axis=0)
    M[:, 1, 1], M[:, 1, 2], M[:, 2, 1], M[:, 2, 2] = np.cos(giro), -np.sin(giro), np.sin(giro), np.cos(giro)
    ap = {"X": [X], "juntas": [{"matriz": M, "atado": np.zeros(n, int)}]}
    cam = {"pos": np.array([0.0, -40.0, 10.0]), "target": np.zeros(3), "fov": 34.0, "aspecto": 16 / 9}
    vs = [_Visto(X_, "apretar", c) for X_, c in (PL.para_oir(ap, k, cam) for k in range(n))]
    assert FO.del_motor(vs, 30, _paso_cuerda(X), ()) == []
    # La cámara va al mismo marco: lo que se ve de la cuerda queda en el mismo lugar del cuadro.
    X0, c0 = PL.para_oir(ap, 0, cam)
    assert np.allclose(c0["pos"], cam["pos"]) and np.allclose(X0, X)


def test_cambiar_la_voz_no_vuelve_a_atar_en_la_practica(tmp_path, monkeypatch):
    from types import SimpleNamespace

    from nudos import video as V
    poses = [SimpleNamespace(puntos=np.ones((3, 3)))]
    monkeypatch.setenv("NUDOS_CUADROS", str(tmp_path))
    monkeypatch.setattr("nudos.animar.poses_atado", lambda modelo: poses)
    monkeypatch.setattr(V, "codigo_practica", lambda escena=None: "codigo")
    monkeypatch.setattr(U, "cargar_aplicacion", lambda carpeta: {"cuadros": 1})
    spec = cargar("as-de-guia")
    d = tmp_path / "as-de-guia" / "practica"
    d.mkdir(parents=True)
    (d / "cuadros.npz").write_bytes(b"")
    (d / "huella.txt").write_text(V._huella(poses[0].puntos, "toldo", "codigo"), encoding="utf-8")

    def con(**cambia):
        ap = replace(spec.video.aplicacion, **cambia)
        m = SimpleNamespace(spec=replace(spec, video=replace(spec.video, aplicacion=ap)))
        return V.practica(m, solo_guardado=True)

    assert con()["cuadros"] == 1
    assert con(voz="Otra voz.", ideas=(), titulo="Otro título")["huella"] == con()["huella"]
    (d / "huella.txt").write_text("otra", encoding="utf-8")
    assert con() is None


# --------------------------------------------------------------------------
# Los árboles (los 33, tasks/t/practica.md)
# --------------------------------------------------------------------------
def _segmentos(hp: PL.Horario) -> dict:
    """El primer pedazo del motor de cada fase."""
    out: dict = {}
    for t, s in hp.segmentos:
        out.setdefault(s[0], (t, s))
    return out


USO = {"mariposa-alpina": "colgar", "margarita": "ropa", "puno-de-mono": "lanzar", "ballestrinque": "tensar",
       "presilla-de-alondra": "colgar", "rizo": "empujar", "cabeza-de-turco": "subir", "ocho": "correr",
       "nudo-aguja": "izar", "simple": "viento", "ocho-doble": "colgar", "tensor": "paso 6",
       "refuerzo-de-cabo": "pasar", "as-de-guia-espanol": "levantar", "vuelta-de-braza": "subir",
       "arnes-de-hombre": "arrastrar", "silla-de-bombero": "arrastrar", "amarre-tripode": "llenar",
       "amarre-diagonal": "ollas", "ballestrinque-doble": "llenar", "constrictor": "levantar", "adujado": "sacar el seno", "eslinga-de-barril": "despegar",
       **dict.fromkeys(("fugitivo", "tensor-ajustable", "nudo-de-liberacion-rapida", "pescador",
                                              "media-llave-y-dos-cotes", "vuelta-de-cornamusa", "amarre-redondo",
                                              "vuelta-de-escota", "pescador-doble", "prusik"),
                                             "viento")}


@pytest.mark.parametrize("slug", LOS_33)
def test_en_los_33_se_ata_en_camara_rapida_y_la_prueba_va_a_velocidad_real(slug):
    """La regla para los 36: el nudo se ata de 2 a 5 veces su velocidad; el porqué, a 3 como mucho; la prueba, a
    velocidad real, con 2 a 3 s sin voz al final en otro plano; y de lejos, 3 s o más, con el cierre si lo hay."""
    hp = _horario(slug, AP[slug]())
    s = _segmentos(hp)
    if slug != "cabeza-de-turco":          # ya está hecha: no se ata
        assert 2.0 <= s["paso 1"][1][3] <= 5.0 and s["paso 1"][1][4]
        assert s["paso 1"][0] < hp.planos[1].desde    # se ata en el primer plano
    assert all(x[3] <= 3.0 for n, (_, x) in s.items() if n == "apretar")
    claves = [e.clave for e in hp.planos]
    assert claves[1] == "por-que" and len(claves) == len(set(claves))
    uso = next(t + MO._fin_palabras(L) for t, c, L in hp.frases if c == "aplicacion-uso")
    # El final va en el último plano; el de la cornamusa, en dos: la vuelta que se suelta y, de lejos, la bandera que baja.
    final = ["soltar", "baja"] if slug == "vuelta-de-cornamusa" else claves[-1:]
    assert claves[-len(final):] == final
    prueba = hp.planos[-len(final) - 1]
    assert prueba.clave not in ("atar", "por-que") and prueba.hasta >= uso + 2.0 - 1e-3
    assert all(t >= prueba.hasta for t, c, _ in hp.frases if c == "aplicacion-cierre")
    assert hp.planos[-1].hasta - hp.planos[-1].desde >= 3.0
    # La mano que suelta la aduja va más rápido, para no quedarse atrás de la voz (Gabriel, 24 dic: «Apruebo»).
    assert s[USO[slug]][1][3] == (1.5 if slug == "adujado" else 1.0) and s[USO[slug]][0] < prueba.desde + 1.0
    # El viento lo llevan los que su diseño dice, y ninguno más.
    escena = cargar(slug).video.aplicacion.escena
    planos = [*PL.PLANOS[escena], *(p for lista in PL.REEL[escena] for p in lista)]
    assert any(m.de == "viento" for p in planos for m in p.motor) == (slug in VIENTO)
    assert any(p.pide for p in planos) == (slug in VIENTO)


@pytest.mark.parametrize("slug", sorted(VIENTO))
def test_sin_el_viento_que_mueve_la_cuerda_sus_planos_quedan_marcados(slug):
    hp = _horario(slug, VIENTO[slug]())
    assert not any(e.pendiente for e in hp.planos)
    sin = _horario(slug, VIENTO[slug](mueve=False))
    assert [e.clave for e in sin.planos if e.pendiente] == [e.clave for e in sin.planos if
                                                           next(p for p in PL.PLANOS[cargar(slug).video.aplicacion.escena]
                                                                if p.clave == e.clave).pide]
    assert sum(1 for e in sin.planos if e.pendiente) >= 3


def test_el_viento_que_mueve_otra_cuerda_de_la_escena_tambien_cuenta():
    """En la liberación, la ráfaga mueve la línea de la tienda y el nudo queda quieto en su anilla: con la escena ya
    armada, el video le ponía encima la tarjeta de «Pendiente» (23 dic)."""
    slug = "nudo-de-liberacion-rapida"
    ap = VIENTO[slug](mueve=False)
    assert any(e.pendiente for e in _horario(slug, ap).planos)
    a, b = ap["fases"]["viento"]
    linea = np.zeros((b - a + 1, 4, 3))
    linea[:, 1, 2] = np.sin(np.arange(b - a + 1) / 20.0)
    linea[:, 3] = np.nan                                 # un punto que todavía no se ve
    for pos, falta in ((linea, False), (linea * 0.0, True)):
        ap["cuerdas"] = {"linea": {"desde": a, "pos": pos}}
        assert any(e.pendiente for e in _horario(slug, ap).planos) == falta


def test_una_rafaga_que_termina_quieta_puede_durar_menos_que_el_plano():
    """La de la liberación dura 7 s y su reel, casi 11: lo que falta es su último cuadro, ya quieto. Si al terminar todavía
    se mueve, se vería que se detuvo de golpe, y queda marcada."""
    n, X = 421, np.zeros((421, 4, 3))
    s = np.arange(n) / 60.0
    ap = {"X": X, "fases": {"viento": (0, n - 1)}}
    for calma, falta in ((np.clip(6.0 - s, 0.0, 1.0), False), (np.ones(n), True)):
        linea = np.zeros((n, 4, 3))
        linea[:, 1, 2] = 3.0 * np.sin(4.0 * s) * calma
        ap["cuerdas"] = {"linea": {"desde": 0, "pos": linea}}
        assert PL.falta(ap, "viento", 11.0) == falta and not PL.falta(ap, "viento", 7.0)


def test_la_cornamusa_aguanta_y_despues_se_suelta_y_la_bandera_baja():
    hp = _horario("vuelta-de-cornamusa", _cornamusa())
    s = _segmentos(hp)
    t, soltar = s["soltar"]
    assert soltar[3] == 1.0 and t >= _palabra(hp, "sacas el cote") - PL.CON_LA_VOZ - 1e-3
    baja = _plano(hp, "baja")
    assert s["bajar"][0] == pytest.approx(t + PL.dura(soltar)) and s["bajar"][0] + PL.dura(s["bajar"][1]) <= baja.hasta == hp.fin
    # Se corta a verla apenas empieza a bajar: desde la cornamusa no se ve.
    assert s["bajar"][0] < baja.desde <= s["bajar"][0] + 0.2 and [n for _, n in baja.camara] == ["asta-baja"]
    # La bandera sube en cámara rápida antes de la vuelta.
    assert s["izar"][1][3] > 1 and s["izar"][0] + PL.dura(s["izar"][1]) <= s["paso 1"][0] + 1e-6


def test_la_bandera_del_destorcedor_sube_en_dos_tomas_y_el_viento_empieza_cuando_llega():
    from nudos.escenas33 import redondo as RE
    ap = _aguja()
    assert ap["fases"]["izar"][1] - ap["fases"]["izar"][0] == round(RE.IZA * 60)      # lo que dura de verdad
    hp = _horario("nudo-aguja", ap)
    s = _segmentos(hp)
    t, izar = s["izar"]
    sube, bandera = _plano(hp, "sube"), _plano(hp, "bandera")
    # La bandera aparece en el corte: antes, el nudo está donde se ató, lejos del asta.
    assert PL.motor_en(hp.segmentos, sube.desde + 1e-4) == (ap["fases"]["izar"][0], "izar")
    assert bandera.desde == sube.hasta == pytest.approx(t + 2.0)
    assert s["viento"][0] == pytest.approx(t + PL.dura(izar)) and bandera.hasta >= s["viento"][0] + 0.5
    assert [n for e in hp.planos[2:] for _, n in e.camara] == ["asta-medio", "bandera-driza", "aguja-cerca", "aguja", "bandera-aguja"]


def test_el_cordel_ya_esta_cortado_cuando_se_corta_a_ver_la_punta_que_pasa():
    hp = _horario("refuerzo-de-cabo", AP["refuerzo-de-cabo"]())
    # Desde el primer cuadro del plano: antes, las puntas del cordel todavía están largas.
    assert _segmentos(hp)["pasar"][0] == pytest.approx(_plano(hp, "pasar").desde, abs=1e-4)
    assert PL.motor_en(hp.segmentos, _plano(hp, "pasar").desde + 1e-4) == (720, "pasar")


def test_en_el_amarre_redondo_los_ahorcados_van_con_su_palabra():
    hp = _horario("amarre-redondo", _redondo())
    s = _segmentos(hp)
    assert s["paso 4"][1][3] <= 3.0 and s["paso 4"][0] >= _palabra(hp, "y los ahorcados,") - PL.CON_LA_VOZ - 1e-3
    assert s["el otro amarre"][0] >= _palabra(hp, "Con la cuerda tensa") - PL.CON_LA_VOZ - 1e-3
    # El asta se para en su propio plano, de lejos (Gabriel, 21 dic).
    parar = _plano(hp, "parar")
    assert [toma for _, toma in parar.camara] == ["asta-se-para"] and s["parar el asta"][0] >= parar.desde - 1e-6
    assert s["parar el asta"][0] + PL.dura(s["parar el asta"][1]) <= parar.hasta + 1e-6


def test_en_el_tensor_la_cumbrera_sube_y_sopla_cuando_la_voz_lo_dice():
    hp = _horario("tensor", _tensor())
    s = _segmentos(hp)
    assert s["paso 5"][1][3] <= 3.0 and s["paso 6"][1][3] == 1.0
    assert s["paso 6"][0] >= _palabra(hp, "Tiras del chicote,") - PL.CON_LA_VOZ - 1e-3
    # La voz no nombra los cotes: calla hasta que terminan, y su frase empieza con el viento.
    assert s["viento"][0] <= _palabra(hp, "Sopla el viento,") <= s["viento"][0] + 0.3
    # Los reels no la dicen: llevan solo «para» y, si cabe, «por-que».
    for reel in (_reel("tensor", _tensor(), 20.0), _reel("tensor", _tensor(), 5.0, t0=25.0)):
        assert "Sopla" not in " ".join(L.texto for _, _, L in reel.frases)


def test_el_de_liberacion_rapida_aguanta_y_despues_se_suelta_con_el_tiron():
    hp = _horario("nudo-de-liberacion-rapida", _anilla())
    s = _segmentos(hp)
    t, soltar = s["soltar"]
    assert soltar[3] == 1.0 and t >= _palabra(hp, "un tirón del chicote") - PL.CON_LA_VOZ - 1e-3
    assert t >= _plano(hp, "anilla-en-el-viento").hasta and t + PL.dura(soltar) <= hp.fin


def test_la_vuelta_de_braza_aguanta_callada_y_se_deshace_cuando_la_voz_lo_dice():
    """El atado baja callado, y la voz lo dice cuando está por llegar al suelo."""
    hp = _horario("vuelta-de-braza", _braza())
    s = _segmentos(hp)
    arriba = _plano(hp, "atado-en-el-aire")
    assert s["subir"][0] + PL.dura(s["subir"][1]) <= arriba.desde + 1e-6
    t, bajar = s["bajar"]
    assert bajar[3] == 1.0 and t + 3.5 < _palabra(hp, "Cuando el atado vuelve al suelo,") < t + PL.dura(bajar)
    assert t >= arriba.hasta and arriba.hasta - arriba.desde >= 2.0
    # Con la leña ya en el suelo se corta de cerca: la vuelta se deshace rápido, y el chicote se suelta a su velocidad.
    cerca, suelta = _plano(hp, "deshacer"), _plano(hp, "suelta")
    assert s["en el aire"][0] >= arriba.desde - 1e-6
    assert t + PL.dura(bajar) <= cerca.desde + 1e-6 <= s["deshacer"][0] + 2e-6 and s["deshacer"][1][3] == 4.0
    assert s["deshacer"][0] + PL.dura(s["deshacer"][1]) <= cerca.hasta + 1e-6
    assert s["soltar"][0] >= suelta.desde - 1e-6 and s["soltar"][1][3] == 1.0
    assert s["soltar"][0] + PL.dura(s["soltar"][1]) <= suelta.hasta + 1e-6


def test_el_fugitivo_aguanta_la_lona_y_se_suelta_con_el_tiron_del_chicote():
    hp = _horario("fugitivo", _fugitivo())
    s = _segmentos(hp)
    t, soltar = s["soltar"]
    assert soltar[3] == 1.0 and t >= _palabra(hp, "un tirón del chicote:") - PL.CON_LA_VOZ - 1e-3
    assert t >= _plano(hp, "aguanta").hasta and t + PL.dura(soltar) <= _plano(hp, "soltar").hasta + 1e-6
    # La cuerda que cae ya va cayendo cuando se corta a verla, y termina en ese plano: ni se detiene en el corte ni queda el
    # poste solo.
    cae, (t, caer) = _plano(hp, "cae"), s["caer la cuerda"]
    assert t == pytest.approx(s["soltar"][0] + PL.dura(soltar)) and t < cae.desde <= t + 0.2
    assert cae.desde < t + PL.dura(caer) <= cae.hasta + 1e-6


def test_en_la_silla_de_bombero_se_ajustan_las_gazas_antes_de_trabarlas():
    hp = _horario("silla-de-bombero", AP["silla-de-bombero"]())
    s = _segmentos(hp)
    assert s["ajustar"][0] + PL.dura(s["ajustar"][1]) <= _plano(hp, "por-que").desde + 1e-6
    assert s["paso 6"][1][3] == 1.0 and s["paso 6"][0] >= _plano(hp, "por-que").desde - 1e-6


def test_en_el_tripode_los_ahorcados_van_con_su_palabra_y_las_patas_se_abren_antes_de_la_olla():
    hp = _horario("amarre-tripode", AP["amarre-tripode"]())
    s = _segmentos(hp)
    assert s["paso 4"][1][3] <= 3.0
    assert s["paso 4"][0] >= _palabra(hp, "Lo que aprieta son los ahorcados,") - PL.CON_LA_VOZ - 1e-3
    llenar = _plano(hp, "llenar")
    assert s["paso 7"][0] == pytest.approx(llenar.desde)
    assert s["llenar"][0] >= s["paso 7"][0] + PL.dura(s["paso 7"][1]) - 1e-6 and s["llenar"][1][3] == 1.0


def test_en_el_amarre_diagonal_los_ahorcados_van_con_su_palabra():
    hp = _horario("amarre-diagonal", AP["amarre-diagonal"]())
    s = _segmentos(hp)
    assert s["paso 5"][1][3] <= 3.0
    assert s["paso 5"][0] >= _palabra(hp, "y los ahorcados aprietan todo:") - PL.CON_LA_VOZ - 1e-3
    assert s["paso 7"][0] + PL.dura(s["paso 7"][1]) <= _plano(hp, "por-que").hasta + 1e-6


def test_el_adujado_se_suelta_como_dice_su_ficha_cada_cosa_con_su_palabra():
    hp = _horario("adujado", AP["adujado"]())
    s = _segmentos(hp)
    # Los senos, en cámara rápida en el primer plano; las vueltas y el colgarla quedan en el corte.
    assert s["paso 1"][0] + PL.dura(s["paso 1"][1]) <= _plano(hp, "por-que").desde + 1e-6 and "paso 3" not in s
    # La mano, más rápida; la caída, a velocidad real (Gabriel, 24 dic: «Apruebo»).
    for fase, dicho, vel in (("sacar el seno", "Sacas el seno", 1.5), ("deshacer", "deshaces las vueltas,", 2.0),
                             ("caer", "y la cuerda cae", 1.0)):
        assert s[fase][1][3] == vel and s[fase][0] >= _palabra(hp, dicho) - PL.CON_LA_VOZ - 1e-3, fase
    assert s["caer"][0] >= s["deshacer"][0] + PL.dura(s["deshacer"][1]) - 1e-6


def test_en_el_adujado_los_cortes_caen_con_la_cuerda_andando():
    """Lo que aprobó Gabriel (24 dic): de cerca hasta que baja la primera vuelta, y al suelo mientras la cuerda cae."""
    ap = AP["adujado"]()
    hp = _horario("adujado", ap)
    s = _segmentos(hp)
    vueltas, suelo = _plano(hp, "vueltas"), _plano(hp, "cuerda-en-el-suelo")
    assert [t for _, t in _plano(hp, "soltar").camara] == ["aduja-cerca"] and [t for _, t in vueltas.camara] == ["aduja-cae"]
    assert vueltas.desde == pytest.approx(s["deshacer"][0] + 1.8 / 2.0, abs=1e-3)
    assert suelo.desde == pytest.approx(s["caer"][0] + 1.1, abs=1e-3)
    # El motor no se detiene ni salta en ninguno de los dos cortes, y termina con la cuerda quieta en el suelo.
    for corte, vel in ((vueltas.desde, 2.0), (suelo.desde, 1.0)):
        antes, despues = (PL.motor_en(hp.segmentos, corte + x)[0] for x in (-0.05, 0.05))
        assert despues - antes == pytest.approx(0.1 * 60 * vel, abs=1.01)
    assert PL.motor_en(hp.segmentos, suelo.hasta)[0] == ap["fases"]["quedar"][1]
    # En el vertical la caída se ve entera: la cuerda llega al suelo antes de que la cámara baje.
    escena = cargar("adujado").video.aplicacion.escena
    ideas = {i: L for i, L in _ideas("adujado").items() if i in ("para", "por-que")}
    for planos in PL.REEL[escena]:
        hr = PL.horario(escena, ap, ideas, 0.0, planos=planos)
        assert [e.clave for e in hr.planos][:2] == ["prueba", "vueltas"]
        assert hr.planos[0].camara[0][1] == "aduja-cerca" and hr.planos[1].camara[0][1] == "aduja-cae"
        assert hr.planos[1].desde == pytest.approx(_segmentos(hr)["deshacer"][0] + 0.9, abs=1e-3)
    assert hr.planos[2].desde >= _segmentos(hr)["caer"][0] + PL.dura(_segmentos(hr)["caer"][1])


def test_un_plano_que_empieza_con_el_motor_sin_esa_fase_va_despues_del_de_antes():
    planos = (PL.Plano("a", (), (PL.Motor("uno", 1.0, espera=0.0),), ((0.0, "x"),), minimo=3.0),
              PL.Plano("b", (), (), ((0.0, "y"),), minimo=2.0, empieza=("dos", 1.0)))
    for ap in (None, _fases({"uno": [0, 60]})):
        a, b = PL.horario("x", ap, {}, 10.0, planos=planos).planos
        assert (a.desde, a.hasta, b.desde, b.hasta) == (10.0, 13.0, 13.0, 15.0)
    # Con la fase, corta en su segundo, y el plano que sigue no termina antes que el motor.
    a, b = PL.horario("x", _fases({"uno": [0, 300], "dos": [300, 400]}), {}, 10.0,
                      planos=(planos[0], replace(planos[1], empieza=("uno", 1.0)))).planos
    assert a.hasta == b.desde == pytest.approx(11.0) and b.hasta == pytest.approx(15.1)


def test_de_lejos_la_camara_sube_con_el_balde_hasta_el_puente():
    hp = _horario("eslinga-de-barril", AP["eslinga-de-barril"]())
    s = _segmentos(hp)
    lejos = _plano(hp, "lejos")
    assert s["subir"][0] == pytest.approx(lejos.desde) and s["subir"][1][3] == 1.0
    assert s["subir"][0] + PL.dura(s["subir"][1]) <= lejos.hasta + 1e-6
    assert s["tensar"][1][3] == 1.0 and s["tensar"][0] >= _plano(hp, "por-que").desde - 1e-6


def test_en_el_arbol_el_tiron_mas_grande_del_viento_se_ve_de_cerca():
    """La gestora (23 dic): de lejos la línea no se mueve a la vista. En el motor, su tirón más grande es a los 11 s."""
    hp = _horario("media-llave-y-dos-cotes", AP["media-llave-y-dos-cotes"]())
    sopla = _segmentos(hp)["viento"][0]
    de, cerca = _plano(hp, "rafaga"), _plano(hp, "arbol-en-el-viento")
    assert de.hasta - de.desde <= 4.0 and [t for _, t in cerca.camara] == ["arbol-rafaga"]
    assert cerca.desde < sopla + 10.5 and cerca.hasta > sopla + 11.6 and hp.planos[-1].hasta - sopla <= 15.0


def test_en_el_perimetro_la_cuerda_se_tensa_antes_de_atar_las_demas_estacas_y_al_final_nada_se_mueve():
    """Gabriel, 23 dic: con los nudos hechos, la cuerda ya no se puede tensar. La voz aprobada no cambia."""
    hp = _horario("ballestrinque", _perimetro())
    s = _segmentos(hp)
    tensar, otras, lejos = s["tensar"], s["las otras estacas"], _plano(hp, "lejos")
    assert s["llevar"][0] >= _palabra(hp, "Atas la cuerda") and s["llevar"][0] + PL.dura(s["llevar"][1]) <= tensar[0]
    assert tensar[1][3] == 1.0 and tensar[0] >= _palabra(hp, "Ahora la cuerda se tensa") - PL.CON_LA_VOZ - 1e-3
    assert [t for _, t in _plano(hp, "tensar").camara] == ["perimetro-tenso"]
    assert tensar[0] + PL.dura(tensar[1]) <= otras[0] and otras[0] >= lejos.desde
    assert lejos.hasta - (otras[0] + PL.dura(otras[1])) >= 1.5 and hp.planos[-1] is lejos
    # En los reels, la prueba se ve entera y de lejos está todo atado.
    ap = _perimetro()
    for lista in PL.REEL["perimetro-de-estacas"]:
        prueba, ultimo = lista[0].motor[0], lista[-1].motor[0]
        assert (prueba.de, prueba.sigue) == ("tensar", False)
        assert PL._tramo(ap, ultimo)[1:3] == (2700, 2700)


def test_en_los_reels_del_tendedero_la_ropa_no_aparece_en_el_aire():
    """De lejos se ve la tierra de donde sale la ropa: aparecía y desaparecía a la vista (24 dic). De lejos ya está toda, y
    esa toma no queda en un parpadeo."""
    ap = AP["margarita"]()
    ideas = {i: L for i, L in _ideas("margarita").items() if i in ("para", "por-que")}
    fin = PL.fase(ap, "ropa")[1]
    for lista in PL.REEL["tendedero-largo"]:
        assert PL._tramo(ap, lista[-1].motor[0])[1:3] == (fin, fin)
        hp = PL.horario("tendedero-largo", ap, ideas if len(lista) > 2 else {"para": ideas["para"]}, 30.0, planos=lista)
        assert hp.planos[0].hasta - hp.planos[0].desde >= 4.6 and hp.planos[-1].hasta - hp.planos[-1].desde >= 2.0


def test_la_mariposa_aguanta_el_viento_y_lo_que_le_falta_queda_marcado():
    hp = _horario("mariposa-alpina", _argollas())
    s = _segmentos(hp)
    # La construcción, en cámara rápida; las cargas entran a velocidad real y el viento sigue hasta el final.
    assert s["las otras argollas"][1][3] > 1 and s["tensar el tendedero"][1][3] > 1
    assert s["colgar"][1][3] == 1.0 and s["viento"][0] == pytest.approx(s["colgar"][0] + PL.dura(s["colgar"][1]))
    assert hp.planos[-1].hasta - s["viento"][0] <= 15.0
    assert not any(e.pendiente for e in hp.planos)
    # Sin el viento que mueve la cuerda, los tres planos del viento quedan marcados.
    falta = [e.clave for e in _horario("mariposa-alpina", _argollas(mueve=False)).planos if e.pendiente]
    assert falta == ["carga", "argolla-en-el-viento", "lejos"]


@pytest.mark.parametrize("slug,clave,fase", [("mariposa-alpina", "argollas", "las otras argollas"),
                                             ("pescador-doble", "por-que", "apretar")])
def test_una_fase_que_empieza_con_otra_forma_no_espera_en_su_plano(slug, clave, fase):
    """Entre estas fases y la de antes la cuerda cambia entera. El cambio cae en el corte; con espera, se veía de golpe."""
    ap = AP[slug]()
    hp = _horario(slug, ap)
    p = _plano(hp, clave)
    assert _segmentos(hp)[fase][0] == pytest.approx(p.desde, abs=1e-6)
    assert PL.motor_en(hp.segmentos, p.desde + 1e-4)[0] == ap["fases"][fase][0]


def test_la_mariposa_se_ata_entera_antes_de_apretarla():
    """La ficha tiene siete pasos, y el último saca la gaza: con el plano hasta el sexto, el video se lo saltaba."""
    pasos = cargar("mariposa-alpina").pasos
    atar = PL.PLANOS["tendedero-de-argollas"][0].motor[0]
    assert (atar.de, atar.a) == ("paso 1", f"paso {len(pasos)}") == ("paso 1", "paso 7")


def test_en_el_vertical_el_tendedero_termina_con_sus_dos_arboles_y_sus_tres_cargas():
    """La última toma, aprobada por Gabriel (24 dic): entero y más cerca que antes. El horizontal no cambia."""
    lugar = _de_los_33("arboles")
    alta, ancha = (PL.tomas(lugar, None, asp, area)["tendedero-b"] for asp, area in
                   ((9 / 16, (0.05, 0.22, 0.95, 0.62)), (16 / 9, None)))
    assert np.allclose(ancha["target"], (-260.0, 0.0, 170.0)) and np.allclose(ancha["pos"], (-430.0, 640.0, 235.0))
    assert np.linalg.norm(np.subtract(alta["pos"], alta["target"])) < 700.0
    arboles = [o.datos for o in lugar.objetos if o.nombre in ("arbol-a", "arbol-b")]
    for d in arboles:
        for lado in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            x, y = MO._proyectar(alta, np.array([d["en"][0] + lado[0] * d["r"], d["en"][1] + lado[1] * d["r"], 185.0]), (1080, 1920))
            assert 0.02 < x / 1080 < 0.98 and 0.22 < y / 1920 < 0.62, (d["en"], x, y)
    argollas = next(p for n, _, p in lugar.nudos if n == "argollas")["argollas"]
    for q in argollas:
        # De la mariposa al pie de lo que cuelga, con lo que lo mece el viento a cada lado.
        for z, corre in ((q["centro"][2], 0.0), (q["gaza"][2] - 45.0, -20.0), (q["gaza"][2] - 45.0, 20.0)):
            x, y = MO._proyectar(alta, np.array([q["centro"][0] + corre, 0.0, z]), (1080, 1920))
            assert 0.05 < x / 1080 < 0.95 and 0.22 < y / 1920 < 0.62, (q["que"], x, y)


def test_la_colchoneta_termina_entera_junto_a_su_tienda():
    """De lejos, aprobada por Gabriel (24 dic): la colchoneta y la entrada, del suelo a la cumbrera, enteras en los dos
    formatos. Es solo suya: la linterna y la pañoleta siguen en «entrada»."""
    from nudos import lugares as L
    from nudos.escenas33 import colchoneta as C
    lugar = _de_los_33("tienda")
    p = lugar.objeto("palo-adelante").datos
    puntos = [np.asarray(p["a"], float), np.asarray(p["b"], float) - [0.0, 0.0, L.ESPIGA]]
    puntos += [np.array([C.EN[0] + dx, C.EN[1] + dy, z]) for dx in (-27, 27) for dy in (-27, 27) for z in (0.0, 18.0)]
    for asp, tam, area in ((16 / 9, (1920, 1080), None), (9 / 16, (1080, 1920), (0.05, 0.22, 0.95, 0.62))):
        T = PL.tomas(lugar, None, asp, area)["colchoneta-lejos"]
        q = np.array([MO._proyectar(T, x, tam) for x in puntos]) / tam
        assert 0.02 < q.min() and q.max() < 0.98, (asp, q.min(axis=0), q.max(axis=0))
    usa = {e: {t for v in (PL.PLANOS[e], *PL.REEL[e]) for x in v for _, t in x.camara} for e in
           ("colchoneta-enrollada", "linterna-en-la-entrada", "anillo-de-panoleta")}
    assert "entrada" not in usa["colchoneta-enrollada"]
    assert all("entrada" in usa[e] and "colchoneta-lejos" not in usa[e] for e in ("linterna-en-la-entrada", "anillo-de-panoleta"))


def test_un_nudo_de_los_33_va_en_su_lugar():
    assert PL.lugar_de(cargar("margarita")).clave == "arboles"
    assert PL.lugar_de(cargar("as-de-guia")).clave == "comedor"


_LUGARES: dict = {}


def _de_los_33(clave: str):
    from nudos import lugares
    if clave not in _LUGARES:
        _LUGARES[clave] = lugares.lugar(clave)
    return _LUGARES[clave]


@pytest.mark.parametrize("slug", LOS_33)
def test_en_los_33_la_camara_no_se_para_ni_da_tirones(slug):
    from nudos.fisica.calidad import medir
    ap = AP[slug]()
    hp = _horario(slug, ap)
    fps, asp = 30, 16 / 9
    camaras = PL.tomas(_de_los_33(PL.LUGAR[cargar(slug).video.aplicacion.escena]), ap, asp)
    for e in hp.planos:
        taus = np.arange(int(round(e.desde * fps)), int(round(e.hasta * fps))) / fps
        cams = K.ruta(PL.metas(e, camaras, taus, fps, asp), fps).camaras()
        r = medir([np.asarray(c["pos"], float).reshape(1, 3) for c in cams], fps)
        assert r["paradas"] == 0 and r["quietos"] == 0, e.clave
        assert r["aceleracion"]["max"] < 71, (slug, e.clave, r["aceleracion"])


CERCA = {
    "arboles": {"mariposa-alpina": ("mariposa", "mariposa-cerca", "argollas", "carga", "tendedero-b"),
                "margarita": ("margarita", "margarita-punta", "margarita-tensa", "ropa", "largo-lejos"),
                "puno-de-mono": ("puno", "puno-cerca", "puno-colgado")},
    "tienda": {"ballestrinque": ("estaca", "estaca-gira", "estaca-cerca", "estaca-diagonal", "estaca-diagonal-cerca",
                                 "perimetro", "perimetro-tenso"),
               "tensor-ajustable": ("tensor", "tensor-cerca", "anilla-tensa"),
               "nudo-de-liberacion-rapida": ("anilla", "anilla-cerca", "anilla-tensa", "viento-tela"),
               "pescador": ("pescador", "viento-roto"),
               "media-llave-y-dos-cotes": ("arbol", "arbol-cerca", "arbol-rafaga", "arbol-viento"),
               "presilla-de-alondra": ("palo", "palo-cerca", "linterna"),
               "rizo": ("colchoneta", "colchoneta-arriba", "colchoneta-lejos"),
               "cabeza-de-turco": ("panoleta", "anillo-a", "anillo-b", "anillo-c")},
    "asta": {"ocho": ("ocho", "ocho-cerca"), "nudo-aguja": ("aguja", "aguja-cerca"),
             "vuelta-de-cornamusa": ("cornamusa", "cornamusa-cerca"),
             "amarre-redondo": ("amarres", "amarres-cerca", "asta-medio")},
    "comedor": {"ocho-doble": ("farol", "farol-cerca", "mesa-farol"),
                "vuelta-de-escota": ("escota", "escota-cerca", "esquina-c")},
    "lena": {"as-de-guia-espanol": ("espanol", "espanol-cerca"), "vuelta-de-braza": ("braza", "braza-cerca"),
             "arnes-de-hombre": ("arnes", "arnes-cerca", "arneses"), "silla-de-bombero": ("silla", "silla-cerca"),
             "fugitivo": ("poste", "poste-cerca")},
    "fogon": {"amarre-tripode": ("amarre", "amarre-cerca", "tripode")},
    "cocina": {"amarre-diagonal": ("diagonal", "diagonal-cerca", "mesa-diagonal"),
               "constrictor": ("saco", "saco-cerca", "saco-sube")},
    "almacen": {"adujado": ("aduja-cae", "aduja-cerca")},
    "arroyo": {"eslinga-de-barril": ("balde", "balde-cerca", "balde-sube")}}
# El ballestrinque doble no va: no está en el lugar (lo ata el motor) y no tiene foco.
# El refuerzo de cabo no va: su foco en el lugar es el del toldo sin relajar, unos 30 d más arriba de su punta.
# «pescador-cerca» tampoco: el nudo de su escena cuelga 13 d más abajo que el del lugar; la cuida test_escenas33_roto.py.


@pytest.mark.parametrize("clave", sorted(CERCA))
def test_las_tomas_de_cerca_ven_su_nudo(clave):
    """Cada toma de cerca tiene su nudo (el del lugar aprobado) en el cuadro, lejos de los bordes."""
    lugar = _de_los_33(clave)
    cams = PL.tomas(lugar, None, 16 / 9)
    focos = lugar.focos
    for nudo, tomas_ in CERCA[clave].items():
        for t in tomas_:
            x, y = MO._proyectar(cams[t], np.asarray(focos[nudo], float), (1920, 1080))
            assert 0.1 < x / 1920 < 0.9 and 0.1 < y / 1080 < 0.9, (nudo, t, x, y)


@pytest.mark.parametrize("clave", sorted(CERCA))
def test_ninguna_toma_de_los_33_ve_la_pared_del_tazon_mas_arriba_de_la_foto(clave):
    """Como las de la página de los lugares (tests/test_lugares.py): más arriba de escenas.FRANJA, la pared del tazón
    muestra el pasto de abajo de la foto, como un techo."""
    from nudos import escenas as E
    from test_lugares import _lo_mas_alto_de_la_pared
    for nombre, c in PL.tomas(_de_los_33(clave), None, 16 / 9).items():
        c = {"pos": c["pos"], "mira": c["target"], "fov": c["fov"]}
        assert _lo_mas_alto_de_la_pared(clave, c) < E.FRANJA[1] - 2.0, nombre
