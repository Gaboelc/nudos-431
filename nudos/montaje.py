"""El montaje del video completo de un nudo (T22b): los capítulos de T22a, con el tiempo que marca
la voz.

`montar(modelo, tramos, formato, voces)` arma el video entero cuadro por cuadro, con la cámara de
cada cuadro (nudos/camara.py), las tarjetas que dibuja Edge (render/tarjetas/), las locuciones y los
eventos del sonido. `montar_reel` arma el reel vertical, con sus subtítulos.

| Capítulo | Escena | Lo que se ve |
|---|---|---|
| Apertura | campamento | El nudo apretado, con la cámara girando despacio a su alrededor. |
| Lo que necesitas | estudio | Un cuadro quieto de la cuerda del paso 1, con un acercamiento lento que termina justo en el primer cuadro del paso a paso. |
| Paso a paso | estudio | Cada paso con su movimiento, que empieza MOVER_TRAS s después de su voz y se estira o se encoge (ESTIRAR) para terminar TERMINAR_TRAS s después de ella. |
| Cómo saber que quedó bien | estudio | El nudo apretado de cerca: la cámara va a cada cosa y, por detrás, el nudo se voltea. |
| Errores comunes | estudio | Un hueco: el error quieto, el paso correcto y el nudo, hasta que T21e los anime. |
| En la práctica | campamento | Un hueco: el nudo en el campamento, hasta que T21e arme la escena. |
| Seguridad | campamento | Un cuadro quieto del nudo de lejos, con un acercamiento lento. |
| Cierre | campamento | La cámara se aleja; en el golpe entra el nombre. Después, la pantalla final, quieta. |

- **Los capítulos caen en el pulso** de la canción del nudo (`musica.al_pulso`): el comienzo de cada
  capítulo se corre hasta medio pulso, nunca la voz. Cada uno empieza con su tarjeta de capítulo,
  salvo la apertura, el paso a paso y el cierre, y el cambio de escena va detrás de ella (CORTE s
  después de que empieza a abrirse).
- **La voz manda el tiempo:** cada parte dura su voz más lo que la imagen necesita. La tarjeta de
  cada paso aparece TARJETA_ANTES s antes de su voz, con el clic.
- **Los huecos** (los errores y la aplicación, que esperan a T21e) llevan su tarjeta y su voz sobre
  un cuadro quieto, con un aviso de que la imagen está pendiente: `Plano.pendiente`.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

import numpy as np

from . import camara as K

# --------------------------------------------------------------------------
# Los tiempos (s)
# --------------------------------------------------------------------------
CORTE = 0.35            # el cambio de escena, después de que empieza la tarjeta de capítulo
CAPITULO = 1.9          # lo que dura la tarjeta de capítulo (2,6 la de la aplicación, con su título)
VOZ_CAPITULO = 0.8      # la voz empieza esto después de la tarjeta de capítulo
DESPUES_CAPITULO = 1.75  # una tarjeta de contenido, no antes de esto desde la de capítulo
TARJETA_ANTES = 0.25    # la tarjeta de un paso aparece esto antes de su voz
ENTRE_TARJETAS = 0.3    # entre que sale una tarjeta y entra la siguiente
CLIC = 0.04             # el clic de una tarjeta, cuando ya se ve
MOVER_TRAS = 0.3        # el movimiento de un paso empieza esto después de su voz
TERMINAR_TRAS = 0.8     # y termina esto después de ella, si cabe
ESTIRAR = (0.75, 1.35)  # cuánto se puede estirar o encoger el tiempo del motor
PAUSA_PASO = 1.0        # quieto después de la voz y del movimiento de cada paso
PAUSA_ULTIMO = 2.0      # y después del nudo apretado
VOZ_PASOS = 0.6         # la voz del paso 1, después del corte
VOZ_APERTURA = 1.0
FIN_APERTURA = 1.0      # quieto después de la voz de la apertura
MARGEN = {"materiales": 1.0, "verificacion": 1.2, "seguridad": 1.0, "aplicacion": 1.5}
MINIMO = {"apertura": 6.0, "materiales": 3.0}
VOLTEAR = 1.4           # lo que tarda el nudo en voltearse
# El capítulo de errores con el error animado (T21e; T22b, segunda parte): la velocidad de cada pieza.
TERMINAR_RAPIDO = 4.0   # s: el nudo terminado con el error, en cámara rápida
LENTO_PUNTAS = 0.6      # cuánto se frena la cámara rápida al empezar y al terminar (0: pareja; 1: se detiene)
VEL_FALLA = 1.5         # el uso (la falla y el bien hecho que aguanta), a esta velocidad
PAUSA_FALLA = 0.6       # s quieto al terminar el uso con el error, antes del corte
VEL_VUELTA = 2.0        # la vuelta atrás del error: sus cuadros al revés
VEL_CORRECTO = (1.0, 3.0)   # el paso correcto, entre estas velocidades, para terminar con su frase
PAUSA_CORRECTO = 1.0    # s en el paso correcto, con la ✓, antes del corte al uso bien hecho
PAUSA_BIEN = 1.2        # s quieto al final del uso bien hecho
CERCA_POSTE = 11.0      # d: en un uso, la cámara encuadra la cuerda a menos de esto del poste
# «En la práctica» con el motor y la utilería (T21e y T22c; T22b, segunda parte): la velocidad de cada fase.
VEL_PRACTICA = {"rodear el tronco": 4.0, "tensar la cumbrera": 2.0, "colocar el toldo": 2.5,
                "tensar el toldo": 1.5, "quitar el apoyo": 2.5, "viento": 1.0}
PASOS_PRACTICA = 6.0    # los pasos de la ficha, en cámara rápida (más lenta al empezar y al terminar)
PAUSA_PRACTICA = 0.3    # s quieto con la cumbrera tensa, antes del corte al toldo
FIN_PRACTICA = 0.8      # s quieto al final del viento
VEL_PATA = 3.0          # en la mesa del amarre, la pata explicada (el amarre entero, que ya explicó el paso a paso)
VEL_MESA = 5.0          # y lo demás de la mesa (en la escena, las otras siete juntas ya van 6 veces más rápido)
CERCA_NUDO_PRACTICA = 0.72   # la toma del nudo de la utilería (a 95 d), más cerca: el nudo se veía chico
ABRIR_PRACTICA = 3.2    # s que tarda la cámara en ir del nudo a la cumbrera (de golpe, 153 d/s²)
ABRE_ANTES = 1.2        # s antes de que se tense la cumbrera, la cámara empieza a abrirse
HOLGURA_VOLTEO = 0.5    # mientras se voltea, ningún punto de la cuerda a menos de esto por la distancia de la cámara
VOLTEO_ANTES, VOLTEO_DESPUES = 0.5, 0.3   # s: la cámara se aleja esto antes del volteo y vuelve esto después
GOLPE_TRAS = 0.4        # el golpe del cierre, después del corte
VOZ_CIERRE = 1.1        # la voz del cierre, después del golpe
FIN_CIERRE = 1.2
PANTALLA_FINAL = 10.0   # los últimos 10 s, libres a la derecha para YouTube
ANTICIPA = 0.7          # la cámara sale hacia el paso siguiente esto antes de que empiece a moverse

# --------------------------------------------------------------------------
# La cámara
# --------------------------------------------------------------------------
# Una cámara más quieta (Gabriel, 28 nov): sigue menos a la mano, se acerca menos a los cruces y gira
# menos en la apertura y el cierre.
PESO_MANO = {"libre": 0.15, "plantilla": 0.07}   # cuánto mira la cámara a la mano mientras ata
ACERCA_CRUCE = 0.07     # lo que se acerca a un cruce nuevo (en el logaritmo de la distancia)
LIMITE_MANO = 0.3       # lo más que se corre el blanco hacia la mano, en fracción del medio alto
GIRO_ENTRE_PASOS = math.radians(60)   # en una plantilla, lo más que cambia el ángulo de la cámara de un paso al siguiente
POLAR_REVISA = 0.42     # el plano cenital de la revisión, desde la vertical (unos 24°)
SEMIANCHO_REVISA = 4.5  # d: lo más cerca que encuadra la revisión
POLAR_APERTURA = 1.2     # la apertura, el cierre y los quietos del campamento, bajos: se ven los árboles (T20a)
GIRO_APERTURA = 0.3     # rad que gira la cámara alrededor del nudo en la apertura
AREA_APERTURA = (0.32, 0.06, 0.95, 0.70)   # el nudo, lejos de la tarjeta del nombre (abajo a la izquierda)
# En el cierre, el nudo va abajo: el nombre ocupa la izquierda a media altura y, en los últimos 10 s,
# los elementos de YouTube la derecha (T22a). En el reel, entre el nombre y los subtítulos.
AREA_CIERRE = (0.30, 0.70, 0.92, 0.95)
AREA_CIERRE_VERTICAL = (0.08, 0.47, 0.92, 0.63)
GIRO_CIERRE = 0.1       # rad que gira la cámara alrededor del nudo en el cierre
TASA_CIERRE = 0.04      # por segundo, en el logaritmo de la distancia: el alejamiento del cierre
TASA_FINAL = 0.03       # y el de la pantalla final, quieta, hecho en la composición
ACERCA_QUIETO = 0.06    # lo que se acerca un cuadro quieto (en el logaritmo)
X_TARJETA = -0.35       # dónde suena una tarjeta del horizontal (de −1 a 1)
X_TARJETA_VERTICAL = 0.0

PENDIENTE = {"errores": "Pendiente: la animación de cada error y de lo que pasa al usarlo",
             "aplicacion": "Pendiente: la escena de la aplicación, con su utilería"}


class MontajeError(ValueError):
    """El video no se puede montar así."""


# --------------------------------------------------------------------------
# Lo que sale
# --------------------------------------------------------------------------
@dataclass
class Dicho:
    """Una locución puesta en el video: cuándo empieza (s), su parte y su capítulo."""
    t: float
    clave: str
    capitulo: str
    locucion: object

    @property
    def fin(self) -> float:
        return self.t + float(self.locucion.segundos)


@dataclass
class Plano:
    """Un tramo seguido de cuadros con la misma escena: [desde, hasta) en cuadros del video."""
    capitulo: str
    escena: str
    tipo: str               # «orbita», «pasos», «revisa», «quieto», «cierre», «anima» (el error, T22b)
    desde: int
    hasta: int
    pendiente: str | None = None
    utileria: list | None = None   # las mallas de la utilería que se ve en el plano (el poste de la falla)


@dataclass
class Quieto:
    """El render de un cuadro quieto: la cuerda, su cámara (la del render entero) y su escena."""
    X: np.ndarray
    camara: dict
    escena: str
    resaltado: tuple | None = None
    visible: float | None = None
    foco: np.ndarray | None = None
    zoom: float = 1.0       # lo más que se acerca la composición: el render va a esta escala


@dataclass
class Montaje:
    slug: str
    formato: str
    fps: int
    cuadros: list           # video.Cuadro, con su cámara, su escena y su capítulo
    planos: list
    tarjetas: list          # las de render/tarjetas/tarjetas.js, en s del video
    dichos: list
    eventos: list           # foley.Evento: las tarjetas y el golpe
    capitulos: list         # (capítulo, inicio, fin) en s
    golpe: float | None
    quietos: dict           # clave → Quieto
    pasos: tuple = (0.0, 0.0)    # (inicio, fin) del paso a paso: el video del visor
    h: float = 0.2
    practica: object = None      # los cuadros de «En la práctica» (`video.practica`), para dibujarlos

    @property
    def duracion(self) -> float:
        return len(self.cuadros) / self.fps


# --------------------------------------------------------------------------
# Las voces
# --------------------------------------------------------------------------
@dataclass
class Estimada:
    """Una locución que todavía no se generó: su texto, lo que dura (`guion.estimar`) y sus
    palabras con los tiempos estimados. Sirve para medir el video sin la tarjeta."""
    texto: str
    segundos: float
    palabras: list
    audio: object = None


def estimada(texto: str) -> Estimada:
    from .guion import estimar
    from .tarjetas import palabras
    from .voz import Palabra
    ps = [Palabra(p["texto"], p["texto"], p["desde"], p["hasta"]) for p in palabras(texto, 0.0)]
    seg = max(estimar(texto), (ps[-1].fin + 0.3) if ps else 0.0)
    return Estimada(texto, seg, ps)


def voces_estimadas(partes) -> dict:
    return {p.clave: estimada(p.voz) for p in partes}


def frases(L) -> list:
    """Las frases de una locución (las que terminan en punto), cada una como una locución aparte:
    su pedazo de audio y sus palabras con los tiempos desde su comienzo. Se corta en el medio del
    silencio entre una frase y la siguiente. Así el video pone cada frase sobre lo que dice (los
    errores, T22b). Con una sola frase, la locución tal cual."""
    from dataclasses import replace

    from .voz import SR
    grupos, actual = [], []
    for p in L.palabras:
        actual.append(p)
        if p.texto.rstrip().endswith((".", "?", "!")):
            grupos.append(actual)
            actual = []
    if actual:
        grupos.append(actual)
    if len(grupos) < 2:
        return [L]
    cortes = [0.0] + [(a[-1].fin + b[0].inicio) / 2 for a, b in zip(grupos, grupos[1:])] + [float(L.segundos)]
    out = []
    for k, g in enumerate(grupos):
        c0, c1 = cortes[k], cortes[k + 1]
        palabras = [replace(p, inicio=round(p.inicio - c0, 4), fin=round(p.fin - c0, 4)) for p in g]
        texto = " ".join(p.texto for p in g)
        if L.audio is None:
            out.append(Estimada(texto, c1 - c0, palabras))
        else:
            audio = L.audio[int(round(c0 * SR)):int(round(c1 * SR))]
            out.append(replace(L, texto=texto, audio=audio, palabras=palabras, huella=f"{L.huella}-{k + 1}"))
    return out


def _fin_palabras(L) -> float:
    return float(L.palabras[-1].fin) if L.palabras else float(L.segundos)


def _clausula(L, k: int) -> float:
    """Cuándo empieza, en una frase, lo que va después de su coma número k (o la frase, si tiene menos)."""
    ps = L.palabras
    comas = [i for i, p in enumerate(ps[:-1]) if p.texto.rstrip().endswith(",")]
    if k <= 0 or len(comas) < k:
        return float(ps[0].inicio) if ps else 0.0
    return float(ps[comas[k - 1] + 1].inicio)


def _ultima_clausula(L) -> float:
    """Cuándo empieza, en una frase, lo que va después de su última coma (o la frase, sin coma)."""
    ps = L.palabras
    for i in range(len(ps) - 2, -1, -1):
        if ps[i].texto.rstrip().endswith(","):
            return float(ps[i + 1].inicio)
    return float(ps[0].inicio) if ps else 0.0


def voces(partes, aviso=print, revisar: bool = True) -> dict:
    """Las locuciones de las partes con la voz de los videos, como las genera T22a: sin titubeos
    y, con `revisar`, con el reconocimiento de voz revisando que cada una diga su texto. Quedan en
    el caché de la voz y no se generan dos veces."""
    from . import voz as V
    textos = [p.voz for p in partes]
    rev = None
    if revisar:
        from .prueba_sonido import _se_entiende
        rev = lambda ts, ls: _se_entiende(ts, ls, aviso)  # noqa: E731
    locs = V.locuciones_sin_titubeos(textos, V.VOZ, aviso=aviso, revisar=rev)
    return {p.clave: L for p, L in zip(partes, locs)}


# --------------------------------------------------------------------------
# Ayudas
# --------------------------------------------------------------------------
def _pulso(t: float, pulso: float, minimo: float) -> float:
    """El pulso más cercano a t que no cae antes de `minimo`."""
    from .musica import al_pulso
    p = al_pulso(t, 0.0, pulso)
    while p < minimo - 1e-9:
        p += pulso
    return round(p, 6)


def _componentes(c: dict) -> tuple[np.ndarray, float, float, float]:
    d, polar, az = K.angulos(c)
    return np.asarray(c["target"], float), d, polar, az


def _proyectar(c: dict, p, css: tuple[int, int], zoom: float = 1.0) -> tuple[float, float]:
    """Dónde cae el punto p en el cuadro (en px de CSS), con la cámara c y el acercamiento de la
    composición."""
    from .video import _mirar
    M = _mirar(np.asarray(c["pos"], float), np.asarray(c["target"], float))
    q = (np.asarray(p, float) - M[:3, 3]) @ M[:3, :3]
    th = math.tan(math.radians(c["fov"]) / 2)
    x = q[0] / (-q[2] * th * c["aspecto"])
    y = q[1] / (-q[2] * th)
    w, h = css
    return (w / 2 + x * zoom * w / 2, h / 2 - y * zoom * h / 2)


def _ancho(c: dict, factor: float) -> dict:
    """La misma cámara con el campo de visión abierto `factor` veces (en la tangente)."""
    out = dict(c)
    out["fov"] = math.degrees(2 * math.atan(math.tan(math.radians(c["fov"]) / 2) * factor))
    return out


def equivalente(c: dict, zoom: float) -> dict:
    """La cámara que vería lo mismo que el render de c acercado `zoom` en la composición: más
    cerca del blanco. Sirve para medir la cámara y para el foley."""
    if abs(zoom - 1.0) < 1e-9:
        return c
    out = dict(c)
    t = np.asarray(c["target"], float)
    out["pos"] = t + (np.asarray(c["pos"], float) - t) / zoom
    return out


def _con_minimo(pts: np.ndarray, semi: float) -> np.ndarray:
    c = (pts[:, :2].min(axis=0) + pts[:, :2].max(axis=0)) / 2
    caja = np.array([[c[0] + sx * semi, c[1] + sy * semi, 0.0] for sx in (-1, 1) for sy in (-1, 1)])
    return np.vstack([pts, caja])


def _voltear(X: np.ndarray, centro: np.ndarray, u: float, alto: float) -> np.ndarray:
    """El nudo volteado de a poco sobre el eje y (como una página, igual que la vista de atrás
    de la ficha), levantado para que no toque la mesa: u = 0 de frente, 1 de espaldas."""
    th = _giro_volteo(u)
    c, s = math.cos(th), math.sin(th)
    Y = np.asarray(X, float) - centro
    out = np.empty_like(Y)
    out[:, 0] = c * Y[:, 0] + s * Y[:, 2]
    out[:, 1] = Y[:, 1]
    out[:, 2] = -s * Y[:, 0] + c * Y[:, 2]
    out += centro
    out[:, 2] += alto * math.sin(th)
    return out


def _toma_mas_cerca(toma_en, az0: float, pasos: int = 4) -> dict:
    """De las tomas cada 22,5° alrededor de az0 (hasta 90° a cada lado), la más cercana: la que ve
    el nudo más grande en su área. En la franja baja del cierre, visto de punta, el nudo se veía
    diminuto (28 nov)."""
    tomas_ = [toma_en(az0 + k * math.pi / 8) for k in range(-pasos, pasos + 1)]
    return min(tomas_, key=lambda c: K.angulos(c)[0])


def _giro_volteo(u: float) -> float:
    """El ángulo del nudo cuando lleva u del volteo: arranca y llega despacio."""
    return math.pi * u * u * (3 - 2 * u)


def distancia_libre(X, blanco, polar: float, az: float, holgura: float = HOLGURA_VOLTEO) -> float:
    """Lo más cerca de `blanco` que puede ir una cámara que mira desde (polar, az) sin que ningún
    punto de X le quede a menos de `holgura` veces esa distancia: con la cámara en blanco + d·u, el
    punto p cumple |blanco + d·u − p| ≥ holgura·d para toda d más allá de la raíz mayor de
    (1 − holgura²)·d² − 2·d·(u·(p − blanco)) + |p − blanco|² = 0."""
    u = K.direccion(polar, az)
    P = np.asarray(X, float) - np.asarray(blanco, float)
    q = P @ u
    r2 = np.einsum("ij,ij->i", P, P)
    a = 1.0 - holgura * holgura
    disc = q * q - a * r2
    hay = disc >= 0.0
    return float(np.max((q[hay] + np.sqrt(disc[hay])) / a)) if hay.any() else 0.0


# --------------------------------------------------------------------------
# Lo que mira la revisión (`mira`)
# --------------------------------------------------------------------------
def _partes_del_trazado(slug: str, n: int) -> list[tuple[str, list[int]]]:
    """(segmento, índices de sus puntos) del trazado del paso n, como los lee la especificación."""
    import yaml

    from . import SPECS
    from .spec import _ref
    datos = yaml.safe_load((SPECS / f"{slug}.yaml").read_text(encoding="utf-8"))
    segmentos = datos.get("segmentos") or {}
    trazado = datos["pasos"][n - 1]["trazado"]
    if isinstance(trazado, dict):
        trazado = [r for lista in trazado.values() for r in lista]
    out = []
    for ref in trazado:
        nombre, sel = _ref(ref, MontajeError)
        puntos = segmentos[nombre]
        if isinstance(puntos, dict):
            puntos = next(iter(puntos.values()))
        out.append((nombre, list(range(len(puntos)))[sel]))
    return out


def region_mira(modelo, P: dict, mira: str | None) -> tuple[float, float] | None:
    """El tramo de la cuerda del video (en σ) que mira una cosa de la revisión: un segmento, un
    punto (`chicote-baja[-1]`) o un hito de la plantilla. None si no mira nada: el nudo entero."""
    if mira is None:
        return None
    spec = modelo.spec
    ultimo = max(n for n in P if n <= len(spec.pasos))
    if spec.plantilla is not None:
        return _region_hito(spec, P, mira)
    from .spec import _ref
    nombre, sel = _ref(mira, MontajeError)
    partes = _partes_del_trazado(spec.slug, ultimo)
    base = 0
    for usado, indices in partes:
        if usado == nombre:
            break
        base += len(indices)
    else:
        return None
    paso = spec.pasos[ultimo - 1]
    if spec.anfitrion is not None and not spec.anfitrion.en_la_mesa:
        from .anfitrion import _curva, sobre_superficie
        _, _, ctrl_s, _ = _curva(paso, sobre_superficie(spec.anfitrion))
    else:
        from .libre import _curva
        _, _, ctrl_s, _ = _curva(paso, spec.cuerdas)
    pose = P[ultimo]
    if isinstance(sel, int):
        i = sel if sel >= 0 else sel + len(_indices_completos(spec.slug, nombre))
        if i not in indices:
            return None
        s = float(ctrl_s[base + indices.index(i)])
        return pose.en_video(s) - 0.8, pose.en_video(s) + 0.8
    s0, s1 = float(ctrl_s[base]), float(ctrl_s[base + len(indices) - 1])
    return pose.en_video(s0), pose.en_video(s1)


def _indices_completos(slug: str, nombre: str) -> list:
    import yaml

    from . import SPECS
    datos = yaml.safe_load((SPECS / f"{slug}.yaml").read_text(encoding="utf-8"))
    puntos = datos["segmentos"][nombre]
    return next(iter(puntos.values())) if isinstance(puntos, dict) else puntos


def _region_hito(spec, P: dict, hito: str) -> tuple[float, float] | None:
    """En una plantilla, el tramo de un hito: lo que agregan los pasos que llegan a él o a uno de
    su familia (`vueltas` es de la familia de `vuelta-2`; `cierre`, de `cierre-1`)."""
    familia = hito.rstrip("s").split("-")[0]
    desde, hasta = [], []
    for p in spec.pasos:
        h = (p.hasta or "")
        if h == hito or h.rstrip("s").split("-")[0] == familia:
            r = P[p.n].resaltado
            if r:
                desde.append(r[0])
                hasta.append(r[1])
    if not desde:
        return None
    return min(desde), max(hasta)


# --------------------------------------------------------------------------
# El paso a paso
# --------------------------------------------------------------------------
@dataclass
class _Paso:
    n: int
    voz: float                    # cuándo empieza su voz
    dura_voz: float
    fin: float                    # cuándo empieza el siguiente (su voz)
    cuadros: list | None = None   # los del motor (a 60 por segundo): (X, visible, fase, resaltado, apretado)
    m0: float = 0.0               # el movimiento, de m0 a m1, al tiempo del motor por `s`
    m1: float = 0.0
    s: float = 1.0
    inicio_apretado: int | None = None   # el primer cuadro del motor que es del apretado


def _cuadros_motor(tramo, pose, apretar: bool) -> list:
    """Los cuadros de un tramo del atado: (X, visible, fase, resaltado, apretado)."""
    fase_de = {}
    for nombre, (f0, f1) in tramo.fases.items():
        for f in range(f0, f1 + 1):
            fase_de[f] = nombre
    vis = tramo.visible
    res = None if apretar else pose.resaltado
    return [(np.asarray(X, float), None if vis is None else float(vis[i]), fase_de.get(i, "recta"), res, apretar)
            for i, X in enumerate(tramo.X)]


def horario_pasos(modelo, tramos, P: dict, voces: dict, t0: float, fps_motor: float = 60.0,
                  estirar=ESTIRAR) -> list[_Paso]:
    """Cuándo dice cada paso su voz y cuándo se mueve: el movimiento empieza MOVER_TRAS s después
    de la voz y se estira o se encoge entre `estirar` veces su tiempo del motor para terminar
    TERMINAR_TRAS s después de ella. Si aun así no cabe, el paso dura más; si sobra, la pose se
    queda. El último paso lleva el apretado."""
    spec = modelo.spec
    por_n = {t.n: t for t in tramos if t.modo != "apretar"}
    apretado = next((t for t in tramos if t.modo == "apretar"), None)
    N = len(spec.pasos)
    out = []
    t = t0
    for p in spec.pasos:
        L = voces[f"paso-{p.n}"]
        v = float(L.segundos)
        paso = _Paso(p.n, t, v, 0.0)
        tramo = por_n.get(p.n)
        if tramo is not None:
            cs = _cuadros_motor(tramo, P[p.n], False)
            if p.n == N and apretado is not None:
                paso.inicio_apretado = len(cs)
                cs = cs + _cuadros_motor(apretado, P[p.n], True)[1:]
            paso.cuadros = cs
            T = (len(cs) - 1) / fps_motor
            paso.s = float(np.clip((v + TERMINAR_TRAS - MOVER_TRAS) / max(T, 1e-6), *estirar))
            paso.m0 = t + MOVER_TRAS
            paso.m1 = paso.m0 + T * paso.s
            fin = max(paso.m1, t + v)
        else:
            fin = t + v
        paso.fin = fin + (PAUSA_ULTIMO if p.n == N else PAUSA_PASO)
        out.append(paso)
        t = paso.fin
    return out


def _estado_pasos(pasos: list[_Paso], P: dict, tau: float, h: float, fps_motor: float = 60.0):
    """Lo que se ve en el instante tau del paso a paso: (X, visible, fase, paso, resaltado, foco,
    índice del paso en `pasos`, avance del movimiento o None en una pausa)."""
    from .video import _foco_de, _foco_mano, mano
    k = 0
    while k + 1 < len(pasos) and tau >= pasos[k + 1].voz - 1e-9:
        k += 1
    p = pasos[k]
    if p.cuadros is not None and p.m0 - 1e-9 <= tau < p.m1:
        q = (tau - p.m0) / p.s * fps_motor
        j = min(int(q), len(p.cuadros) - 2)
        u = q - j
        a, b = p.cuadros[j], p.cuadros[j + 1]
        X = a[0] + u * (b[0] - a[0])
        # En una plantilla, el apretado no dice hasta dónde se ve: ya se ve toda la cuerda.
        vis = None if (a[1] is None or b[1] is None) else a[1] + u * (b[1] - a[1])
        destino = None if a[4] else _foco_de(P[p.n])
        return X, vis, a[2], p.n, a[3], _foco_mano(mano(X, h, vis), destino), k, q / (len(p.cuadros) - 1)
    if p.cuadros is not None and tau >= p.m1:
        if p.inicio_apretado is not None:
            X, vis = p.cuadros[-1][0], p.cuadros[-1][1]
            return X, vis, "pausa", p.n + 1, None, None, k, None
        pose = P[p.n]
    else:
        pose = P[p.n - 1] if (p.cuadros is not None and p.n - 1 in P) else P[p.n]
    return (pose.puntos, getattr(pose, "visible", None), "pausa", pose.n, pose.resaltado, _foco_de(pose), k, None)


def _cruces_nuevos(modelo, n: int) -> list[tuple[float, float]]:
    """Los cruces que forma el paso n (vistos desde arriba, en la mesa), en un nudo libre."""
    if modelo.spec.plantilla is not None or (modelo.spec.anfitrion is not None
                                              and not modelo.spec.anfitrion.en_la_mesa):
        return []
    por_n = {r.n: r for r in modelo.pasos}
    if n not in por_n or n - 1 not in por_n:
        return []
    antes = set(por_n[n - 1].cruces)
    return [tuple(xy) for k, xy in por_n[n].cruces.items() if k not in antes]


def metas_pasos(modelo, pasos: list[_Paso], P: dict, ts: dict, cuadros: list, fps: int, t_desde: float,
                h: float) -> K.Metas:
    """Las metas de la cámara del paso a paso: dentro de un paso, de su toma de partida a la de
    llegada, con el blanco corrido hacia la mano (PESO_MANO) y un acercamiento a cada cruce nuevo;
    en las pausas, la toma del paso con el acimut que sigue girando y el alejamiento que revela, y
    ANTICIPA s antes de moverse, la toma del paso siguiente."""
    from .video import mano
    n_cuadros = len(cuadros)
    plantilla = "plantilla" if modelo.spec.plantilla is not None else "libre"
    pesos = PESO_MANO[plantilla]
    movidos = sorted(ts)
    B, D, PO, AZ = np.zeros((n_cuadros, 3)), np.zeros(n_cuadros), np.zeros(n_cuadros), np.zeros(n_cuadros)
    quieto = np.zeros(n_cuadros, bool)
    comp = {n: (_componentes(a), _componentes(b)) for n, (a, b) in ts.items()}

    def mezcla(n, u):
        (b0, d0, p0, a0), (b1, d1, p1, a1) = comp[n]
        u = u * u * (3 - 2 * u)
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        return b0 + u * (b1 - b0), math.exp(math.log(d0) + u * (math.log(d1) - math.log(d0))), p0 + u * (p1 - p0), a0 + u * da

    for i, c in enumerate(cuadros):
        tau = t_desde + i / fps
        X, vis, fase, n, res, foco, k, avance = _estado_pasos(pasos, P, tau, h)
        p = pasos[k]
        if avance is not None:
            if p.inicio_apretado is not None and avance * (len(p.cuadros) - 1) >= p.inicio_apretado and (p.n + 1) in comp:
                a = p.inicio_apretado
                u = (avance * (len(p.cuadros) - 1) - a) / max(1, len(p.cuadros) - 1 - a)
                b, d, po, az = mezcla(p.n + 1, u)
            elif p.n in comp:
                u = avance if p.inicio_apretado is None else min(1.0, avance * (len(p.cuadros) - 1) / p.inicio_apretado)
                b, d, po, az = mezcla(p.n, u)
            else:
                b, d, po, az = mezcla(movidos[0], 0.0)
            # El blanco, corrido hacia la mano (con un tope, para que el nudo no salga del cuadro).
            m = mano(X, h, vis)
            off = pesos * (m - b)
            off[2] = 0.0
            tope = LIMITE_MANO * d * math.tan(math.radians(ts[movidos[0]][0]["fov"]) / 2)
            norma = float(np.linalg.norm(off))
            if norma > tope:
                off *= tope / norma
            b = b + off
        else:
            quieto[i] = True
            # Después del paso que se movió: su toma de llegada; ANTICIPA s antes de que se mueva
            # el siguiente, la de partida de ese.
            if p.cuadros is not None and tau >= p.m1:
                hecho = p.n + 1 if p.inicio_apretado is not None else p.n
                j = k + 1
            else:
                hecho = p.n - 1 if p.cuadros is not None else None
                j = k
            while j < len(pasos) and pasos[j].cuadros is None:
                j += 1
            sig = pasos[j] if j < len(pasos) else None
            if sig is not None and sig.n in comp and tau >= sig.m0 - ANTICIPA:
                b, d, po, az = mezcla(sig.n, 0.0)
            elif hecho is not None and hecho in comp:
                b, d, po, az = mezcla(hecho, 1.0)
            elif sig is not None and sig.n in comp:
                b, d, po, az = mezcla(sig.n, 0.0)
            else:
                b, d, po, az = mezcla(movidos[-1], 1.0)
        B[i], D[i], PO[i], AZ[i] = b, d, po, az
    c0 = ts[movidos[0]][0]
    fov, asp = c0["fov"], c0["aspecto"]
    metas = K.Metas(B, D, PO, np.unwrap(AZ), fov, asp)
    # El acercamiento a cada cruce nuevo, cuando la mano pasa junto a él (dos por paso como mucho).
    for p in pasos:
        if p.cuadros is None or p.m1 - p.m0 < 2.0:
            continue
        hechos = []
        for xy in _cruces_nuevos(modelo, p.n):
            j0 = max(0, int((p.m0 - t_desde) * fps))
            j1 = min(n_cuadros, int((p.m1 - t_desde) * fps))
            if j1 <= j0:
                continue
            dist = [np.linalg.norm(mano(cuadros[j].X, h, cuadros[j].visible)[:2] - np.asarray(xy)) for j in range(j0, j1)]
            j = j0 + int(np.argmin(dist))
            tc = j / fps
            if hechos and min(abs(tc - x) for x in hechos) < 1.8:
                continue
            if len(hechos) >= 2:
                break
            hechos.append(tc)
            K.acercar(metas, tc - 0.5, fps, punto=(xy[0], xy[1], 1.0), cuanto=ACERCA_CRUCE)
    K.deriva(metas, quieto, fps)
    return metas


# --------------------------------------------------------------------------
# El montaje del video completo
# --------------------------------------------------------------------------
def _nudo(P: dict, X: np.ndarray, h: float, modelo) -> np.ndarray:
    """Los puntos del nudo terminado que encuadra la cámara: el tramo de la ficha del último paso
    (sin el depósito ni lo que sale del cuadro)."""
    from .video import _nudo_del_video
    ultimo = P[max(n for n in P if n <= len(modelo.spec.pasos))]
    if modelo.spec.plantilla is None and hasattr(ultimo, "tramo_ficha"):
        a, b = _nudo_del_video(ultimo)
        return np.asarray(X, float)[a:b + 1]
    return np.asarray(X, float)


def _nudo_de(pose, modelo) -> np.ndarray | None:
    """Los puntos de una pose que encuadra la cámara: en un nudo libre, su tramo de la ficha desde
    antes del primer cruce; en una plantilla, lo que se ve."""
    from .animar import cuerda_visible
    from .video import _nudo_del_video
    if modelo.spec.plantilla is None and hasattr(pose, "tramo_ficha"):
        a, b = _nudo_del_video(pose)
        return np.asarray(pose.puntos, float)[a:b + 1]
    return cuerda_visible(pose.puntos, pose.h, getattr(pose, "visible", None))[0]


def _final(tramos, P: dict, modelo):
    """El nudo terminado y apretado: el último cuadro del apretado (o la última pose) y lo que se
    ve de él."""
    apretado = next((t for t in tramos if t.modo == "apretar"), None)
    if apretado is not None:
        vis = None if apretado.visible is None else float(apretado.visible[-1])
        return np.asarray(apretado.X[-1], float), vis
    ultimo = P[len(modelo.spec.pasos)]
    return np.asarray(ultimo.puntos, float), getattr(ultimo, "visible", None)


def montar(modelo, tramos, formato: str, voces: dict, partes=None, errores=None, practica=None) -> Montaje:
    """El video completo de un nudo ya atado, en `formato` («horizontal» o «previa»): sus cuadros
    con la cámara, sus tarjetas, sus locuciones y los eventos del sonido. `voces` da la locución de
    cada parte (`voces()` o `voces_estimadas()`). Con `errores` (`video.errores`), el capítulo de
    errores muestra el error con imagen atado, la falla y el paso correcto; sin él, va su hueco. Con
    `practica` (`video.practica`), «En la práctica» muestra la escena de la utilería con el motor."""
    from . import guion as G
    from . import tarjetas as T
    from .animar import poses_atado
    from .foley import Evento
    from .musica import cancion_de
    from .video import FORMATOS, POLAR, Cuadro, toma, tomas, simulacion, visto
    spec = modelo.spec
    F = FORMATOS[formato]
    fps = F["fps"]
    W, H = F["css"]
    asp = F["tam"][0] / F["tam"][1]
    area = F["area"]
    h = modelo.pasos[-1].h
    partes = partes if partes is not None else G.partes(spec)
    faltan = [p.clave for p in partes if p.clave not in voces]
    if faltan:
        raise MontajeError(f"{spec.slug}: faltan las voces de {', '.join(faltan)}")
    por_clave = {p.clave: p for p in partes}
    pulso = cancion_de(spec.slug).pulso
    P = {p.n: p for p in poses_atado(modelo)}
    X_f, vis_f = _final(tramos, P, modelo)
    nudo_f = _nudo(P, X_f, h, modelo)
    centro_f = np.array([*((nudo_f[:, :2].min(axis=0) + nudo_f[:, :2].max(axis=0)) / 2), 0.8])
    sim, _ = simulacion(modelo, tramos)
    ts, az_libre = tomas(modelo, sim, formato, continuo=GIRO_ENTRE_PASOS)

    tarjetas, dichos, eventos, caps = [], [], [], []
    planos_t: list[dict] = []     # cada plano, con su comienzo en s
    quietos: dict = {}

    def decir(clave, t):
        p = por_clave[clave]
        d = Dicho(round(t, 4), clave, p.capitulo, voces[clave])
        dichos.append(d)
        return d

    def tarjeta(d: dict, x=X_TARJETA, sonar=True):
        tarjetas.append(d)
        if sonar:
            eventos.append(Evento("tarjeta", round(d["desde"] + CLIC, 4), x))

    def capitulo(nombre, t_fin_previo, voz_previa, sub="", con_tarjeta=True):
        t0 = 0.0 if not caps else _pulso(t_fin_previo, pulso, voz_previa + 0.2)
        caps.append([nombre, t0])
        if con_tarjeta:
            tarjeta(T._capitulo(nombre, t0, G.NOMBRES[nombre], sub, dura=2.6 if sub else CAPITULO))
        return t0

    def plano(capitulo_, escena, tipo, desde, **kw):
        planos_t.append({"capitulo": capitulo_, "escena": escena, "tipo": tipo, "desde": desde, **kw})

    # ---- La apertura --------------------------------------------------------------------
    t = 0.0
    ultima_voz = 0.0
    if "apertura" in por_clave:
        capitulo("apertura", 0.0, 0.0, con_tarjeta=False)
        d = decir("apertura", VOZ_APERTURA)
        fin = max(d.fin + FIN_APERTURA, MINIMO["apertura"])
        tarjeta({"tipo": "nombre", "desde": 0.5, "hasta": round(fin - 0.4, 3), "nombre": spec.nombre,
                 "sub": T.GRUPO}, sonar=False)
        plano("apertura", "campamento", "orbita", 0.0)
        t, ultima_voz = fin, d.fin
    # ---- Lo que necesitas ---------------------------------------------------------------
    if "materiales" in por_clave:
        t0 = capitulo("materiales", t, ultima_voz)
        d = decir("materiales", t0 + VOZ_CAPITULO)
        fin = max(d.fin + MARGEN["materiales"], t0 + MINIMO["materiales"])
        tarjeta({"tipo": "materiales", "desde": round(max(d.t - TARJETA_ANTES, t0 + DESPUES_CAPITULO), 3),
                 "hasta": round(fin - 0.3, 3), "texto": spec.materiales or ""})
        plano("materiales", "estudio", "quieto", t0 + CORTE, clave="materiales")
        t, ultima_voz = fin, d.fin
    # ---- El paso a paso -----------------------------------------------------------------
    t0 = capitulo("pasos", t, ultima_voz, con_tarjeta=False)
    pasos = horario_pasos(modelo, tramos, P, voces, t0 + (VOZ_PASOS if caps[:-1] else VOZ_APERTURA))
    total = len(spec.pasos)
    for k, p in enumerate(pasos):
        decir(f"paso-{p.n}", p.voz)
        hasta = (pasos[k + 1].voz - TARJETA_ANTES - ENTRE_TARJETAS) if k + 1 < len(pasos) else p.fin - 0.3
        tarjeta({"tipo": "paso", "desde": round(p.voz - TARJETA_ANTES, 3), "hasta": round(hasta, 3), "n": p.n,
                 "total": total, "titulo": spec.pasos[p.n - 1].titulo})
    plano("pasos", "estudio", "pasos", t0)
    pasos_t = (t0, pasos[-1].fin)
    t, ultima_voz = pasos[-1].fin, pasos[-1].voz + pasos[-1].dura_voz
    # ---- Cómo saber que quedó bien ------------------------------------------------------
    revisiones = []
    if spec.video.verificacion:
        t0 = capitulo("verificacion", t, ultima_voz)
        tt = t0 + VOZ_CAPITULO
        lado = "delante"
        for i, r in enumerate(spec.video.verificacion, 1):
            volteo = None
            if r.lado != lado:
                volteo = (tt, tt + VOLTEAR, r.lado)
                tt += VOLTEAR + 0.2
                lado = r.lado
            d = decir(f"revisa-{i}", tt)
            revisiones.append({"i": i, "revisa": r, "voz": d.t, "fin": d.fin, "volteo": volteo, "lado": lado,
                               "region": region_mira(modelo, P, r.mira),
                               "tarjeta": {"tipo": "revisa", "desde": round(d.t - TARJETA_ANTES, 3),
                                           "hasta": round(d.fin + 0.9, 3), "etiqueta": r.etiqueta or ""}})
            tt = d.fin + MARGEN["verificacion"]
        plano("verificacion", "estudio", "revisa", t0)
        t, ultima_voz = tt, revisiones[-1]["fin"]
    # ---- Errores comunes: el error con imagen atado (T21e) o, sin él, su hueco -----------
    horario_err = None
    if spec.error is not None and "error" in por_clave and errores is not None:
        t0 = capitulo("errores", t, ultima_voz)
        horario_err = _horario_errores(spec, errores, tramos, voces["error"], t0)
        for tt_, fr in horario_err["frases"]:
            dichos.append(Dicho(round(tt_, 4), "error", "errores", fr))
        for d_ in horario_err["tarjetas"]:
            tarjeta(d_)
        for clave_, desde_ in horario_err["planos"]:
            plano("errores", "estudio", "anima", desde_, clave=clave_,
                  utileria=errores.utileria if clave_ in ("mal", "bien") else None)
        tt, ultima = horario_err["fin"], horario_err["ultima_voz"]
        # Los demás errores todavía no se animan (T21e, segunda tanda): van con su hueco.
        otros = [k for k in por_clave if k.startswith("otro-")]
        if otros:
            plano("errores", "estudio", "quieto", tt, clave="otros", pendiente=PENDIENTE["errores"])
            desde_otros = tt
            tt += 0.1
            for clave in otros:
                i = int(clave.split("-")[1])
                d = decir(clave, tt + 0.25)
                tarjeta({"tipo": "error", "mono": "Otro error", "desde": round(tt, 3),
                         "hasta": round(d.fin + 0.6, 3), "titulo": spec.error.otros[i - 1].titulo})
                tt, ultima = d.fin + 0.9 + ENTRE_TARJETAS, d.fin
            tarjetas.append({"tipo": "pendiente", "desde": round(desde_otros, 3), "hasta": round(tt - 0.2, 3),
                             "texto": PENDIENTE["errores"]})
        t, ultima_voz = tt, ultima
    elif spec.error is not None and "error" in por_clave:
        t0 = capitulo("errores", t, ultima_voz)
        d = decir("error", t0 + VOZ_CAPITULO)
        tarjeta({"tipo": "error", "desde": round(max(d.t - TARJETA_ANTES, t0 + DESPUES_CAPITULO), 3),
                 "hasta": round(d.fin + 0.6, 3), "titulo": spec.error.titulo})
        plano("errores", "estudio", "quieto", t0 + CORTE, clave="error", pendiente=PENDIENTE["errores"])
        tc = d.fin + 0.8
        tarjeta({"tipo": "error", "si": True, "desde": round(tc, 3), "hasta": round(tc + 2.6, 3),
                 "titulo": spec.pasos[spec.error.paso - 1].titulo})
        plano("errores", "estudio", "quieto", tc - 0.1, clave="correcto", pendiente=PENDIENTE["errores"])
        tt, ultima = tc + 2.9, d.fin
        otros = [k for k in por_clave if k.startswith("otro-")]
        if otros:
            plano("errores", "estudio", "quieto", tt - 0.1, clave="otros", pendiente=PENDIENTE["errores"])
        for clave in otros:
            i = int(clave.split("-")[1])
            d = decir(clave, tt + 0.25)
            tarjeta({"tipo": "error", "mono": "Otro error", "desde": round(tt, 3), "hasta": round(d.fin + 0.6, 3),
                     "titulo": spec.error.otros[i - 1].titulo})
            tt, ultima = d.fin + 0.9 + ENTRE_TARJETAS, d.fin
        tarjetas.append({"tipo": "pendiente", "desde": round(t0 + CORTE, 3), "hasta": round(tt - 0.2, 3),
                         "texto": PENDIENTE["errores"]})
        t, ultima_voz = tt, ultima
    # ---- En la práctica: la escena de la utilería con el motor (T21e y T22c) o su hueco ----
    horario_practica = None
    if spec.video.aplicacion is not None and "aplicacion" in por_clave and practica is not None:
        t0 = capitulo("aplicacion", t, ultima_voz, sub=spec.video.aplicacion.titulo)
        horario_practica = _horario_practica(spec, practica, voces["aplicacion"], t0)
        for tt_, fr in horario_practica["frases"]:
            dichos.append(Dicho(round(tt_, 4), "aplicacion", "aplicacion", fr))
        for clave_, desde_ in horario_practica["planos"]:
            # La escena es el lugar de la utilería (el comedor del as de guía, la cocina del amarre).
            from .utileria import LUGAR_DE
            plano("aplicacion", LUGAR_DE.get(spec.slug, "comedor"), "practica", desde_, clave=clave_)
        t, ultima_voz = horario_practica["fin"], horario_practica["ultima_voz"]
    elif spec.video.aplicacion is not None and "aplicacion" in por_clave:
        t0 = capitulo("aplicacion", t, ultima_voz, sub=spec.video.aplicacion.titulo)
        d = decir("aplicacion", t0 + VOZ_CAPITULO + 0.3)
        fin = d.fin + MARGEN["aplicacion"]
        plano("aplicacion", "campamento", "quieto", t0 + CORTE, clave="aplicacion",
              pendiente=PENDIENTE["aplicacion"])
        tarjetas.append({"tipo": "pendiente", "desde": round(t0 + CORTE, 3), "hasta": round(fin - 0.2, 3),
                         "texto": PENDIENTE["aplicacion"]})
        t, ultima_voz = fin, d.fin
    # ---- Seguridad ----------------------------------------------------------------------
    if "seguridad" in por_clave:
        t0 = capitulo("seguridad", t, ultima_voz)
        d = decir("seguridad", t0 + VOZ_CAPITULO)
        fin = d.fin + MARGEN["seguridad"]
        tarjeta({"tipo": "seguridad", "desde": round(max(d.t - TARJETA_ANTES, t0 + DESPUES_CAPITULO), 3),
                 "hasta": round(fin - 0.3, 3), "frases": frases_dichas(d)})
        plano("seguridad", "campamento", "quieto", t0 + CORTE, clave="seguridad")
        t, ultima_voz = fin, d.fin
    # ---- El cierre ----------------------------------------------------------------------
    golpe = None
    t_final = None
    if "cierre" in por_clave:
        t0 = capitulo("cierre", t, ultima_voz, con_tarjeta=False)
        golpe = round(t0 + GOLPE_TRAS, 4)
        eventos.append(Evento("golpe", golpe, 0.0))
        d = decir("cierre", golpe + VOZ_CIERRE)
        fin_cierre = d.fin + FIN_CIERRE
        t_final = fin_cierre + PANTALLA_FINAL
        tarjetas.append({"tipo": "cierre", "desde": round(t0, 3), "golpe": golpe, "final": round(golpe + 1.6, 3),
                         "hasta": round(t_final, 3), "nombre": spec.nombre,
                         "url": G.url(spec.slug).removeprefix("https://"), "grupo": T.GRUPO})
        plano("cierre", "campamento", "cierre", t0)
        plano("cierre", "campamento", "quieto", fin_cierre, clave="final")
        t = t_final
    duracion = t
    n_total = int(round(duracion * fps))

    # ---- Los cuadros de cada plano --------------------------------------------------------
    for k, pt in enumerate(planos_t):
        pt["a"] = int(round(pt["desde"] * fps))
        pt["b"] = int(round(planos_t[k + 1]["desde"] * fps)) if k + 1 < len(planos_t) else n_total
    cuadros: list = [None] * n_total
    planos: list[Plano] = []
    camaras_de: dict = {}       # tipo de plano → cámaras, para continuar o para los cuadros quietos

    def poner(pt, lista):
        for j, c in enumerate(lista):
            c.escena, c.capitulo = pt["escena"], pt["capitulo"]
            cuadros[pt["a"] + j] = c
        planos.append(Plano(pt["capitulo"], pt["escena"], pt["tipo"], pt["a"], pt["b"], pt.get("pendiente"),
                            pt.get("utileria")))

    def de(tipo):
        return next(p for p in planos_t if p["tipo"] == tipo)

    # El paso a paso primero: su primer cuadro es el último de lo que necesitas.
    pp = de("pasos")
    lista = []
    for j in range(pp["b"] - pp["a"]):
        tau = (pp["a"] + j) / fps
        X, vis, fase, n, res, foco, _, _ = _estado_pasos(pasos, P, tau, h)
        lista.append(Cuadro(X, n, fase, res, n if n <= total else 0, foco=foco, visible=vis))
    metas = metas_pasos(modelo, pasos, P, ts, lista, fps, pp["a"] / fps, h)
    camaras = K.ruta(metas, fps).camaras()
    for c, cam in zip(lista, camaras):
        c.camara = cam
    camaras_de["pasos"] = camaras
    poner(pp, lista)

    az_base = K.angulos(camaras[0])[2]
    fov = camaras[0]["fov"]

    def toma_nudo(X, polar, az, area_=area, semi=7.0, nudo=None):
        pts = nudo if nudo is not None else X
        return toma(_con_minimo(np.asarray(pts, float), semi), polar, az, asp, area_, fov)

    for pt in planos_t:
        if pt["tipo"] == "pasos":
            continue
        n = pt["b"] - pt["a"]
        if n <= 0:
            continue
        if pt["tipo"] == "orbita":
            c0 = toma_nudo(X_f, POLAR_APERTURA, az_base - GIRO_APERTURA / 2, AREA_APERTURA, 6.0, nudo_f)
            b, dd, po, az = _componentes(c0)
            metas = K.orbita(b, dd, po, az, GIRO_APERTURA, n, fov, asp)
            camaras = K.ruta(metas, fps).camaras()
            lista = [Cuadro(X_f, total + 1, "pausa", None, 0, camara=cam, foco=centro_f, visible=vis_f)
                     for cam in camaras]
            camaras_de["orbita"] = camaras
            poner(pt, lista)
        elif pt["tipo"] == "revisa":
            lista, cams = _cuadros_revision(modelo, revisiones, X_f, vis_f, nudo_f, h, pt, fps,
                                            camaras_de["pasos"][-1], asp, area, fov, total, W, H, tarjetas)
            for r in revisiones:
                tarjeta(r["tarjeta"], x=r.get("x_sonido", X_TARJETA))
            camaras_de["revisa"] = cams
            poner(pt, lista)
        elif pt["tipo"] == "cierre":
            # El nudo, abajo y quieto en su lugar del cuadro: la cámara gira alrededor de él y
            # retrocede por la recta que la une con él (antes, el nombre lo tapaba, 28 nov).
            c0 = _toma_mas_cerca(lambda az_: toma_nudo(X_f, POLAR_APERTURA - 0.08, az_, AREA_CIERRE, 6.0, nudo_f),
                                 az_base + GIRO_APERTURA)
            b, dd, po, az = _componentes(c0)
            metas = K.Metas(np.tile(b, (n, 1)), np.full(n, dd), np.full(n, po), np.full(n, az), fov, asp)
            K.girar_alrededor(metas, centro_f, GIRO_CIERRE)
            K.retroceder(metas, centro_f, TASA_CIERRE, fps)
            camaras = K.ruta(metas, fps).camaras()
            lista = [Cuadro(X_f, total + 1, "pausa", None, 0, camara=cam, foco=centro_f, visible=vis_f)
                     for cam in camaras]
            camaras_de["cierre"] = camaras
            poner(pt, lista)
        elif pt["tipo"] == "anima":
            lista = _cuadros_errores(pt["clave"], pt["a"], pt["b"], fps, horario_err, errores, modelo, P,
                                     az_base, toma_nudo)
            poner(pt, lista)
        elif pt["tipo"] == "practica":
            poner(pt, _cuadros_practica(pt["clave"], pt["a"], pt["b"], fps, horario_practica, practica, spec, asp))
    # Los cuadros quietos: cada uno, un render que la composición acerca despacio.
    for pt in planos_t:
        if pt["tipo"] != "quieto":
            continue
        n = pt["b"] - pt["a"]
        if n <= 0:
            continue
        clave = pt["clave"]
        quieto, zooms = _quieto(clave, modelo, P, X_f, vis_f, nudo_f, centro_f, camaras_de, n, fps, asp,
                                area, fov, az_base, toma_nudo)
        quietos[clave] = quieto
        lista = [Cuadro(quieto.X, total + 1, "pausa", quieto.resaltado, 0, camara=quieto.camara,
                        foco=quieto.foco, visible=quieto.visible, quieto=clave, zoom=float(z)) for z in zooms]
        poner(pt, lista)
    if any(c is None for c in cuadros):
        raise MontajeError(f"{spec.slug}: quedaron cuadros sin plano")
    planos.sort(key=lambda p: p.desde)
    capitulos = [(nombre, t0, caps[k + 1][1] if k + 1 < len(caps) else duracion) for k, (nombre, t0) in enumerate(caps)]
    tarjetas.sort(key=lambda d: d["desde"])
    return Montaje(spec.slug, formato, fps, cuadros, planos, tarjetas, dichos, eventos, capitulos, golpe,
                   quietos, pasos_t, h, practica if horario_practica is not None else None)


def _quieto(clave, modelo, P, X_f, vis_f, nudo_f, centro_f, camaras_de, n, fps, asp, area, fov, az_base, toma_nudo):
    """El render de un cuadro quieto y el acercamiento de cada cuadro del plano."""
    from .video import POLAR, _foco_de
    sube = np.exp(ACERCA_QUIETO * np.linspace(0.0, 1.0, n))       # de 1 a e^ACERCA_QUIETO, parejo
    if clave == "materiales":
        # Termina justo en el primer cuadro del paso a paso: el mismo render, más abierto.
        c = camaras_de["pasos"][0]
        primero = P[min(P)]
        Z = float(sube[-1])
        return Quieto(primero.puntos, _ancho(c, Z), "estudio", primero.resaltado, getattr(primero, "visible", None),
                      _foco_de(primero), Z), sube
    if clave == "final":
        # Sigue alejándose desde el último cuadro del cierre: el render, abierto, y la composición
        # que empieza cerca y va soltando.
        c = camaras_de["cierre"][-1]
        Z = math.exp(TASA_FINAL * n / fps)
        zooms = Z * np.exp(-TASA_FINAL * np.arange(n) / fps)
        return Quieto(X_f, _ancho(c, Z), "campamento", None, vis_f, centro_f, Z), zooms
    if clave == "seguridad" or clave == "aplicacion":
        lejos = 2.1 if clave == "seguridad" else 1.5
        c0 = toma_nudo(X_f, POLAR_APERTURA, az_base + (0.9 if clave == "seguridad" else -0.6), area, 6.0, nudo_f)
        b, dd, po, az = _componentes(c0)
        cam = {**c0, "pos": b + dd * lejos * K.direccion(po, az)}
        Z = float(sube[-1])
        return Quieto(X_f, _ancho(cam, 1.0), "campamento", None, vis_f, centro_f, Z), sube
    spec = modelo.spec
    if clave == "error" and modelo.error is not None:
        X = np.asarray(modelo.error.puntos, float)
        e = spec.error.encuadre or spec.encuadre
        pts = X
        if e is not None:
            dentro = ((X[:, 0] > e.x[0]) & (X[:, 0] < e.x[1]) & (X[:, 1] > e.y[0]) & (X[:, 1] < e.y[1]))
            pts = X[dentro] if dentro.any() else X
        c = toma_nudo(X, POLAR, az_base, area, 6.0, pts)
        return Quieto(X, c, "estudio", modelo.error.resaltado, None, None, float(sube[-1])), sube
    if clave == "correcto" and spec.error is not None:
        pose = P[spec.error.paso]
        Xv = pose.puntos
        c = toma_nudo(Xv, POLAR, az_base, area, 6.0, _nudo_de(pose, modelo))
        return Quieto(Xv, c, "estudio", pose.resaltado, getattr(pose, "visible", None), _foco_de(pose),
                      float(sube[-1])), sube
    c = toma_nudo(X_f, POLAR, az_base, area, 6.0, nudo_f)
    return Quieto(X_f, c, "estudio", None, vis_f, centro_f, float(sube[-1])), sube


# --------------------------------------------------------------------------
# El error con imagen (T21e; T22b, segunda parte)
# --------------------------------------------------------------------------
def _horario_errores(spec, err, tramos, L, t0: float, fps_motor: float = 60.0) -> dict:
    """Cuándo va cada pieza del error con imagen (`video.Errores`) y cada frase de su voz. Cuatro
    planos, con un corte entre cada uno:
    - «error»: el error se ata desde el paso anterior mientras la primera frase lo nombra y se
      queda con la ✗; después el nudo se termina con el error en cámara rápida;
    - «mal»: el uso, que falla; lo que va después de la última coma de la segunda frase («y al tirar
      del firme se deshace») empieza con él;
    - «correcto»: con la tercera frase, el error vuelve atrás («deshaz la gaza») y se ata el paso
      correcto, que se queda con la ✓;
    - «bien»: el nudo bien hecho aguanta el mismo uso.
    Si la voz tiene menos frases, las piezas van seguidas igual."""
    fr = frases(L)
    correcto = next(t for t in tramos if t.n == spec.error.paso and t.modo != "apretar")
    dA = (len(err.error) - 1) / fps_motor
    v = t0 + VOZ_CAPITULO
    tA = max(t0 + CORTE + 0.3, v - 0.5)
    salida = [(v, fr[0])]
    fin_voz = v + _fin_palabras(fr[0])
    tB = max(tA + dA + 0.6, fin_voz + 0.2)
    tC = tB + TERMINAR_RAPIDO
    if len(fr) >= 2:
        off = _ultima_clausula(fr[1])
        tS2 = max(fin_voz + 0.5, tC - off)
        tC = max(tC, tS2 + off)
        salida.append((tS2, fr[1]))
        fin_voz = tS2 + _fin_palabras(fr[1])
    dC = (len(err.mal) - 1) / fps_motor / VEL_FALLA
    tD = max(tC + dC + PAUSA_FALLA, fin_voz + 0.3)
    tD0 = tD + 0.3
    dD = dA / VEL_VUELTA
    tE = tD0 + dD
    for k, f in enumerate(fr[2:]):
        t_f = tD + 0.2 if k == 0 else fin_voz + 0.4
        salida.append((t_f, f))
        fin_voz = t_f + _fin_palabras(f)
    T_correcto = (len(correcto.X) - 1) / fps_motor
    sE = float(np.clip(T_correcto / max(1.5, fin_voz + 0.2 - tE), *VEL_CORRECTO))
    dE = T_correcto / sE
    tF = max(tE + dE + PAUSA_CORRECTO, fin_voz + 0.3)
    fin = tF + (len(err.bien) - 1) / fps_motor / VEL_FALLA + PAUSA_BIEN
    tarjetas = [{"tipo": "error", "desde": round(tA + dA - 0.4, 3), "hasta": round(tD - 0.15, 3),
                 "titulo": spec.error.titulo},
                {"tipo": "error", "si": True, "desde": round(tE + dE - 0.2, 3), "hasta": round(fin - 0.3, 3),
                 "titulo": spec.pasos[spec.error.paso - 1].titulo}]
    return {"frases": salida, "tarjetas": tarjetas, "fin": fin, "ultima_voz": fin_voz,
            "planos": [("error", t0 + CORTE), ("mal", tC), ("correcto", tD), ("bien", tF)],
            "tA": tA, "dA": dA, "tB": tB, "dB": tC - tB, "tC": tC, "tD0": tD0, "tE": tE, "sE": sE, "dE": dE,
            "tF": tF, "correcto": correcto}


REEL_VEL_ERROR = 1.5    # en el reel, el error se ata a esta velocidad
REEL_VEL_VUELTA = 4.0   # y vuelve atrás a esta
REEL_CORRECTO = 1.6     # s que dura, más o menos, el paso correcto en el reel


def _horario_errores_reel(spec, err, tramos, L, t0: float, fps_motor: float = 60.0) -> dict:
    """El error del reel, corto: el error se ata con su frase y se queda con la ✗; corte: vuelve atrás
    y se ata el paso correcto, que se queda con la ✓. Sin el nudo terminado ni el uso. Las claves,
    como las de `_horario_errores` (`_cuadros_errores` dibuja los dos planos)."""
    correcto = next(t for t in tramos if t.n == spec.error.paso and t.modo != "apretar")
    dA = (len(err.error) - 1) / fps_motor / REEL_VEL_ERROR
    tA, voz = t0 + 0.1, t0 + 0.3
    fin_voz = voz + _fin_palabras(L)
    tD = max(tA + dA + 0.5, fin_voz + 0.2)
    tD0 = tD + 0.15
    tE = tD0 + (len(err.error) - 1) / fps_motor / REEL_VEL_VUELTA
    T_correcto = (len(correcto.X) - 1) / fps_motor
    sE = float(np.clip(T_correcto / REEL_CORRECTO, *VEL_CORRECTO))
    dE = T_correcto / sE
    fin = tE + dE + 1.0
    tarjetas = [{"tipo": "error", "desde": round(tA + dA - 0.4, 3), "hasta": round(tD - 0.1, 3),
                 "titulo": spec.error.titulo},
                {"tipo": "error", "si": True, "desde": round(tE + dE - 0.2, 3), "hasta": round(fin - 0.15, 3),
                 "titulo": spec.pasos[spec.error.paso - 1].titulo}]
    return {"voz": voz, "tarjetas": tarjetas, "fin": fin, "planos": [("error", t0), ("correcto", tD)],
            "tA": tA, "dA": dA, "vA": REEL_VEL_ERROR, "tB": math.inf, "dB": 1.0, "tD0": tD0, "vD": REEL_VEL_VUELTA,
            "tE": tE, "sE": sE, "dE": dE, "correcto": correcto}


def _en(frames: list, q: float) -> np.ndarray:
    """La cuerda en el cuadro q (con decimales) de una pieza a 60 por segundo: entre dos cuadros, en
    línea recta, como `_estado_pasos`."""
    n = len(frames)
    q = float(np.clip(q, 0.0, n - 1))
    j = min(int(q), n - 2) if n > 1 else 0
    if n == 1:
        return np.asarray(frames[0], float)
    u = q - j
    a, b = np.asarray(frames[j], float), np.asarray(frames[j + 1], float)
    return a + u * (b - a)


def _rapida(x: float) -> float:
    """La cámara rápida: de 0 a 1, lenta al empezar y al terminar (LENTO_PUNTAS) y rápida al medio."""
    x = float(np.clip(x, 0.0, 1.0))
    return x - LENTO_PUNTAS * math.sin(2 * math.pi * x) / (2 * math.pi)


def _dentro(X, encuadre) -> np.ndarray:
    """Los puntos de X dentro del encuadre (x, y) de la especificación; todos si no hay ninguno."""
    X = np.asarray(X, float)
    if encuadre is None:
        return X
    m = ((X[:, 0] > encuadre.x[0]) & (X[:, 0] < encuadre.x[1]) & (X[:, 1] > encuadre.y[0])
         & (X[:, 1] < encuadre.y[1]))
    return X[m] if m.sum() >= 2 else X


def _con_margen(pts, margen: float) -> np.ndarray:
    """Los puntos y las esquinas de su caja agrandada `margen` d hacia los lados (y la mitad hacia
    arriba): la cámara de un plano gira y se aleja despacio, y lo encuadrado no debe tocar el borde."""
    P = np.asarray(pts, float)
    lo, hi = P.min(axis=0), P.max(axis=0)
    caja = np.array([[x, y, z] for x in (lo[0] - margen, hi[0] + margen) for y in (lo[1] - margen, hi[1] + margen)
                     for z in (0.0, hi[2] + margen / 2)])
    return np.vstack([P, caja])


def _cerca_del_poste(frames: list, solido: dict) -> np.ndarray:
    """Lo que encuadra un uso (como nudos/prueba_falla.py): la cuerda a menos de CERCA_POSTE del
    poste, en un cuadro de cada seis, y el poste hasta 4 d de alto."""
    c = np.array([solido["x"], solido["y"]])
    pts = [np.asarray(x, float)[np.linalg.norm(np.asarray(x, float)[:, :2] - c, axis=1) < CERCA_POSTE]
           for x in frames[::6]]
    r, alto = solido["radio"], min(solido["alto"], 4.0)
    pts.append(np.array([[solido["x"] + sx * r, solido["y"] + sy * r, z]
                         for sx in (-1, 1) for sy in (-1, 1) for z in (0.0, alto)]))
    return np.vstack([p for p in pts if len(p)])


def _cuadros_errores(clave: str, a: int, b: int, fps: int, hz: dict, err, modelo, P: dict, az_base: float,
                     toma_nudo) -> list:
    """Los cuadros de un plano del error con imagen (`_horario_errores`), con su cámara: cerca del
    `encuadre` del error mientras se ata y vuelve atrás, sobre el nudo terminado con el error en
    la cámara rápida, y la misma toma del uso con el error y con el bien hecho, para compararlos.
    La cámara nunca se queda quieta: gira despacio (`camara.deriva`) y, en el uso, se aleja."""
    from .video import POLAR, Cuadro
    spec = modelo.spec
    paso = spec.error.paso
    fm = 60.0
    E, T, M, G = err.error, err.terminar, err.mal, err.bien
    C = hz["correcto"].X
    res_err, res_ok = err.resaltado, P[paso].resaltado
    vA, vD = hz.get("vA", 1.0), hz.get("vD", VEL_VUELTA)
    n = b - a
    lista, partes = [], []
    for j in range(n):
        tau = (a + j) / fps
        if clave == "error":
            if tau < hz["tA"]:
                X, fase, res, parte = E[0], "pausa", res_err, "error"
            elif tau < hz["tA"] + hz["dA"]:
                X, fase, res, parte = _en(E, (tau - hz["tA"]) * fm * vA), "error", res_err, "error"
            elif tau < hz["tB"]:
                X, fase, res, parte = E[-1], "pausa", res_err, "error"
            else:
                X, fase, res, parte = _en(T, (len(T) - 1) * _rapida((tau - hz["tB"]) / hz["dB"])), "terminar", None, \
                    "terminar"
        elif clave == "mal":
            X, fase, res, parte = _en(M, (tau - hz["tC"]) * fm * VEL_FALLA), "usar", None, "uso"
        elif clave == "correcto":
            if tau < hz["tD0"]:
                X, fase, res = E[-1], "pausa", res_err
            elif tau < hz["tE"]:
                X, fase, res = _en(E, (len(E) - 1) - (tau - hz["tD0"]) * fm * vD), "vuelta", res_err
            elif tau < hz["tE"] + hz["dE"]:
                X, fase, res = _en(C, (tau - hz["tE"]) * fm * hz["sE"]), "correcto", res_ok
            else:
                X, fase, res = C[-1], "pausa", res_ok
            parte = "error"
        else:
            X, fase, res, parte = _en(G, (tau - hz["tF"]) * fm * VEL_FALLA), "usar", None, "uso"
        lista.append(Cuadro(np.asarray(X, float), paso, fase, res, 0))
        partes.append(parte)
    # Lo que encuadra cada parte, y su foco.
    regiones = {"error": _con_margen(_dentro(E[-1], spec.error.encuadre or spec.encuadre), 1.5),
                "terminar": _con_margen(_dentro(T[-1], getattr(getattr(spec, "terminado", None), "encuadre", None)
                                                or spec.encuadre), 1.5),
                "uso": _con_margen(_cerca_del_poste(list(M) + list(G), err.solido) if err.solido else
                                   _dentro(G[0], spec.encuadre), 2.5)}
    camaras = {k: toma_nudo(v, POLAR, az_base, semi=6.0, nudo=v) for k, v in regiones.items()}
    focos = {}
    for k, v in regiones.items():
        f = (v.min(axis=0) + v.max(axis=0)) / 2
        f[2] = 0.8
        focos[k] = f
    # La meta de cada cuadro: la toma de su parte, ANTICIPA s antes de que cambie.
    adelante = int(round(ANTICIPA * fps))
    metas_de = [partes[min(j + adelante, n - 1)] for j in range(n)]
    comp = {k: _componentes(c) for k, c in camaras.items()}
    metas = K.Metas(np.array([comp[p][0] for p in metas_de], float), np.array([comp[p][1] for p in metas_de]),
                    np.array([comp[p][2] for p in metas_de]), np.array([comp[p][3] for p in metas_de]),
                    camaras["error"]["fov"], camaras["error"]["aspecto"])
    if clave in ("mal", "bien"):
        K.alejar(metas, 0.01, fps)
    K.deriva(metas, np.ones(n, bool), fps, aleja=False)
    for c, cam, p in zip(lista, K.ruta(metas, fps).camaras(), partes):
        c.camara = cam
        c.foco = focos[p]
    return lista


# --------------------------------------------------------------------------
# «En la práctica» con el motor y la utilería (T21e y T22c; T22b, segunda parte)
# --------------------------------------------------------------------------
def _horario_practica(spec, ap: dict, L, t0: float, fps_motor: float = 60.0) -> dict:
    """Cuándo va cada fase de «En la práctica» (`video.practica`) y cada frase de su voz. Dos planos,
    con un corte entre los dos:
    - «atar», cerca del nudo: la punta rodea el tronco y los pasos de la ficha se atan en cámara
      rápida, mientras la primera frase dice para qué sirve; la cumbrera se tensa y la cámara se abre;
    - «toldo», de lejos: el toldo se coloca y se tensa, se quita el apoyo y sopla el viento. Lo que
      sigue a la primera coma de la segunda frase («y aunque el viento tire del cabo») empieza con él.
    Cada fase va a su velocidad (VEL_PRACTICA); «colgar», donde la cuerda se asienta, no se ve. La mesa
    del amarre (con `juntas`) va en `_horario_mesa`."""
    if ap.get("juntas"):
        return _horario_mesa(spec, ap, L, t0, fps_motor)
    f = ap["fases"]
    pasos = sorted((k for k in f if k.startswith("paso ")), key=lambda k: int(k.split()[1]))
    atar = [("rodear el tronco", *f["rodear el tronco"], VEL_PRACTICA["rodear el tronco"], False),
            ("pasos", f[pasos[0]][0], f[pasos[-1]][1], PASOS_PRACTICA, True),
            ("tensar la cumbrera", *f["tensar la cumbrera"], VEL_PRACTICA["tensar la cumbrera"], False)]
    toldo = [("colocar el toldo", f["tensar la cumbrera"][1], f["colocar el toldo"][1],
              VEL_PRACTICA["colocar el toldo"], False)]
    toldo += [(k, *f[k], VEL_PRACTICA[k], False) for k in ("tensar el toldo", "quitar el apoyo")]
    viento = ("viento", *f["viento"], VEL_PRACTICA["viento"], False)
    dura = lambda s: (s[2] - s[1]) / fps_motor / s[3]
    fr = frases(L)
    v = t0 + VOZ_CAPITULO + 0.3
    salida = [(v, fr[0])]
    fin_voz = v + _fin_palabras(fr[0])
    t = t0 + CORTE + 0.3
    segs = {"atar": [], "toldo": []}
    for s in atar:
        segs["atar"].append((t, s))
        t += dura(s)
    t_cumbrera = segs["atar"][-1][0]
    corte = t + PAUSA_PRACTICA
    t = corte + 0.2
    for s in toldo:
        segs["toldo"].append((t, s))
        t += dura(s)
    t_viento = t
    if len(fr) >= 2:
        off = _clausula(fr[1], 1)
        tS2 = max(fin_voz + 0.5, t_viento - off)
        t_viento = max(t_viento, tS2 + off)
        salida.append((tS2, fr[1]))
        fin_voz = tS2 + _fin_palabras(fr[1])
        for extra in fr[2:]:
            salida.append((fin_voz + 0.4, extra))
            fin_voz = salida[-1][0] + _fin_palabras(extra)
    segs["toldo"].append((t_viento, viento))
    fin = max(t_viento + dura(viento) + FIN_PRACTICA, fin_voz + MARGEN["aplicacion"])
    return {"frases": salida, "fin": fin, "ultima_voz": fin_voz, "planos": [("atar", t0 + CORTE), ("toldo", corte)],
            "segmentos": segs, "t_cumbrera": t_cumbrera, "t_viento": t_viento}


def _horario_mesa(spec, ap: dict, L, t0: float, fps_motor: float = 60.0) -> dict:
    """«En la práctica» del amarre cuadrado: la mesa de la cocina que se arma (`practica.Mesa`, de T21e).
    Dos planos, con un corte entre los dos:
    - «pata», cerca de su junta: el amarre de la pata explicada, a VEL_PATA (el paso a paso ya lo
      explicó a su velocidad), mientras la primera frase dice para qué sirve;
    - «mesa», de lejos: lo demás de la mesa en cámara rápida (las otras juntas, los costados que se
      paran, el tablero y las ollas), con la segunda frase."""
    f = ap["fases"]
    p0, p1 = f["pata explicada"]
    fin_escena = max(b for _, b in f.values())
    pata = ("pata explicada", p0, p1, VEL_PATA, False)
    mesa = ("armar la mesa", p1, fin_escena, VEL_MESA, True)
    dura = lambda s: (s[2] - s[1]) / fps_motor / s[3]
    fr = frases(L)
    v = t0 + VOZ_CAPITULO + 0.3
    salida = [(v, fr[0])]
    fin_voz = v + _fin_palabras(fr[0])
    t = t0 + CORTE + 0.3
    corte = t + dura(pata) + PAUSA_PRACTICA
    t_mesa = corte + 0.2
    for k, extra in enumerate(fr[1:]):
        t_f = max(fin_voz + 0.4, corte + 0.3) if k == 0 else fin_voz + 0.4
        salida.append((t_f, extra))
        fin_voz = t_f + _fin_palabras(extra)
    fin = max(t_mesa + dura(mesa) + FIN_PRACTICA, fin_voz + MARGEN["aplicacion"])
    return {"frases": salida, "fin": fin, "ultima_voz": fin_voz, "planos": [("pata", t0 + CORTE), ("mesa", corte)],
            "segmentos": {"pata": [(t, pata)], "mesa": [(t_mesa, mesa)]}, "mesa": True}


def _motor_en(segmentos: list, tau: float, fps_motor: float = 60.0) -> tuple[int, str]:
    """El cuadro del motor (y su fase) que se ve en el instante tau de un plano de «En la práctica»:
    dentro de una fase, a su velocidad (la cámara rápida, más lenta en las puntas); entre dos, quieto
    en el último de la anterior; antes de la primera, en su primer cuadro."""
    (t_ini, s_ini) = segmentos[0]
    if tau < t_ini:
        return int(s_ini[1]), "pausa"
    for t_s, (nombre, f0, f1, vel, rampa) in reversed(segmentos):
        if tau >= t_s:
            d = (f1 - f0) / fps_motor / vel
            u = min((tau - t_s) / d, 1.0) if d > 0 else 1.0
            if u >= 1.0:
                return int(f1), "pausa"
            u = _rapida(u) if rampa else u
            return int(round(f0 + (f1 - f0) * u)), nombre
    return int(s_ini[1]), "pausa"


def _tomas_practica(spec, asp: float, ap: dict | None = None) -> dict:
    """Las tomas de «En la práctica» del lugar del nudo (las de utileria.TOMAS_APLICACION: en el comedor,
    el nudo, la cumbrera y el toldo; en la cocina, la junta de la pata explicada y la mesa), como cámaras
    del video, todas con el campo de visión de la primera: la distancia se corrige para que cada una
    encuadre lo mismo que con el suyo."""
    from dataclasses import replace

    from . import utileria as U
    l = U.lugar(U.LUGAR_DE[spec.slug])
    tomas = dict(U.TOMAS_APLICACION[l.clave])
    if "junta" in tomas and ap is not None and ap.get("juntas"):
        # La junta de la pata explicada, a la mitad de su amarre (no se mueve mientras se ata).
        a, b = ap["fases"]["pata explicada"]
        mira = np.asarray(ap["juntas"][0]["matriz"][(a + b) // 2], float)[:3, 3] + [0.0, 0.0, 2.0]
        tomas["junta"] = replace(tomas["junta"], cerca={**tomas["junta"].cerca, "mira": tuple(mira.tolist())})
    camaras = {k: U.camara_de(l, t) for k, t in tomas.items()}
    primera = "nudo" if "nudo" in camaras else next(iter(camaras))
    fov0 = float(camaras[primera]["fov"])
    out = {}
    for k, c in camaras.items():
        mira, pos = np.asarray(c["mira"], float), np.asarray(c["pos"], float)
        f = math.tan(math.radians(float(c["fov"])) / 2) / math.tan(math.radians(fov0) / 2)
        if k == "nudo":
            f *= CERCA_NUDO_PRACTICA
        out[k] = {"pos": (mira + (pos - mira) * f).tolist(), "target": mira.tolist(), "fov": fov0, "aspecto": asp}
    return out


def _cuadros_practica(clave: str, a: int, b: int, fps: int, hp: dict, ap: dict, spec, asp: float) -> list:
    """Los cuadros de un plano de «En la práctica» (`_horario_practica`), con su cámara: en «atar», la
    toma del nudo y, desde que se tensa la cumbrera, la de la cumbrera; en «toldo», la del toldo, que
    se aleja despacio. En la mesa, «pata» con la toma de su junta y «mesa» con la de la mesa, que se
    aleja despacio. La cámara nunca se queda quieta (`camara.deriva`). En la mesa, `practica` es el
    cuadro de la escena y la cuerda del cuadro es la del amarre de la pata explicada que se ve."""
    from .video import Cuadro
    camaras = _tomas_practica(spec, asp, ap)
    total = len(spec.pasos)
    n = b - a
    lista, pesos = [], []
    for j in range(n):
        tau = (a + j) / fps
        k, fase = _motor_en(hp["segmentos"][clave], tau)
        if hp.get("mesa"):
            i = int(ap["juntas"][0]["atado"][k])
            X = ap["X"][i if i >= 0 else 0]
        else:
            X = ap["X"][k]
        lista.append(Cuadro(np.asarray(X, float), total + 1, fase, None, 0, practica=k))
        # El peso de la cumbrera en la toma: en «atar», de 0 a 1 en ABRIR_PRACTICA s desde ABRE_ANTES s antes
        # de que se tense; en «toldo», la del toldo.
        u = (tau - (hp.get("t_cumbrera", math.inf) - ABRE_ANTES)) / ABRIR_PRACTICA
        pesos.append(float(np.clip(u, 0.0, 1.0)))
    pesos = np.array(pesos)
    w = pesos * pesos * (3 - 2 * pesos)
    if clave in ("pata", "mesa"):
        toma_ = "junta" if clave == "pata" else "mesa"
        b2, d2, p2, a2 = _componentes(camaras[toma_])
        metas = K.Metas(np.tile(b2, (n, 1)), np.full(n, d2), np.full(n, p2), np.full(n, a2), camaras[toma_]["fov"], asp)
        partes = [toma_] * n
        if clave == "mesa":
            K.alejar(metas, 0.008, fps)
        K.deriva(metas, np.ones(n, bool), fps, aleja=False)
        for c, cam, p in zip(lista, K.ruta(metas, fps).camaras(), partes):
            c.camara = cam
            c.foco = np.asarray(camaras[p]["target"], float)
        return lista
    if clave == "atar":
        (b0, d0, p0, a0), (b1, d1, p1, a1) = _componentes(camaras["nudo"]), _componentes(camaras["cumbrera"])
        a1 = a0 + (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        metas = K.Metas(np.outer(1 - w, b0) + np.outer(w, b1), np.exp((1 - w) * math.log(d0) + w * math.log(d1)),
                        (1 - w) * p0 + w * p1, (1 - w) * a0 + w * a1, camaras["nudo"]["fov"], asp)
        partes = ["cumbrera" if x >= 0.5 else "nudo" for x in w]
    else:
        b2, d2, p2, a2 = _componentes(camaras["toldo"])
        metas = K.Metas(np.tile(b2, (n, 1)), np.full(n, d2), np.full(n, p2), np.full(n, a2), camaras["nudo"]["fov"], asp)
        partes = ["toldo"] * n
    if clave == "toldo":
        K.alejar(metas, 0.008, fps)
    K.deriva(metas, np.ones(n, bool), fps, aleja=False)
    for c, cam, p in zip(lista, K.ruta(metas, fps).camaras(), partes):
        c.camara = cam
        c.foco = np.asarray(camaras[p]["target"], float)
    return lista


def _cuadros_revision(modelo, revisiones, X_f, vis_f, nudo_f, h, pt, fps, cam_previa, asp, area, fov, total,
                      W, H, tarjetas):
    """Los cuadros de la revisión: el nudo apretado (volteado para lo que se mira por detrás) y la
    cámara que va a cada cosa, cenital, y la ruta de cada ✓ sobre su punto."""
    from .video import Cuadro, toma
    n = pt["b"] - pt["a"]
    t_desde = pt["a"] / fps
    centro = np.array([*((nudo_f[:, :2].min(axis=0) + nudo_f[:, :2].max(axis=0)) / 2),
                       float(nudo_f[:, 2].mean())])
    alto = float(np.max(np.abs(nudo_f[:, 0] - centro[0]))) + 1.0
    sin_vuelta = modelo.spec.plantilla is not None or modelo.spec.anfitrion is not None
    N = len(X_f)

    def lado_en(tau):
        """(u del volteo: 0 delante, 1 detrás)."""
        u = 0.0
        for r in revisiones:
            v = r["volteo"]
            if v is None or sin_vuelta:
                continue
            a, b, hacia = v
            if tau >= b:
                u = 1.0 if hacia == "detras" else 0.0
            elif tau >= a:
                w = (tau - a) / (b - a)
                u = w if hacia == "detras" else 1.0 - w
        return u

    def geometria(u):
        return X_f if u <= 0.0 else _voltear(X_f, centro, u, alto)

    def nodos(r):
        reg = r["region"]
        if reg is None:
            return None
        a = max(0, int(reg[0] / h))
        b = min(N - 1, int(math.ceil(reg[1] / h)))
        return a, max(b, a + 1)

    # Las metas: hasta el primer cambio, la cámara del final del paso a paso; ANTICIPA s antes de
    # cada voz (o del volteo), la toma de lo que mira.
    b0, d0, p0, a0 = _componentes(cam_previa)
    B, D, PO, AZ = np.tile(b0, (n, 1)), np.full(n, d0), np.full(n, p0), np.full(n, a0)
    quieto = np.ones(n, bool)
    def nudo_en(u):
        return _voltear(nudo_f, centro, u, alto) if u else nudo_f

    for r in revisiones:
        u_final = 1.0 if (r["lado"] == "detras" and not sin_vuelta) else 0.0
        ij = nodos(r)
        pts = geometria(u_final)[ij[0]:ij[1] + 1] if ij is not None else nudo_en(u_final)
        c = toma(_con_minimo(pts, SEMIANCHO_REVISA), POLAR_REVISA, a0, asp, area, fov)
        bb, dd, po, az = _componentes(c)
        empieza = (r["volteo"][0] if r["volteo"] is not None else r["voz"]) - ANTICIPA - t_desde
        j = max(0, int(empieza * fps))
        B[j:], D[j:], PO[j:], AZ[j:] = bb, dd, po, az
        r["punto_local"] = (ij, u_final)
    # Mientras el nudo se voltea, la cuerda sube hacia la cámara: en el as de guía, la gaza pasaba
    # casi por el lente (28 nov). La meta sube con el nudo y se aleja lo que haga falta para que
    # ningún punto de la cuerda quede a menos de HOLGURA_VOLTEO veces su distancia.
    from .animar import cuerda_visible
    for r in revisiones:
        v = r["volteo"]
        if v is None or sin_vuelta:
            continue
        a, b, _hacia = v
        j0 = max(0, int((a - VOLTEO_ANTES - t_desde) * fps))
        j1 = min(n, int(math.ceil((b + VOLTEO_DESPUES - t_desde) * fps)))
        if j1 <= j0:
            continue
        for j in range(j0, j1):
            B[j, 2] += alto * math.sin(_giro_volteo(lado_en(t_desde + j / fps)))
        lejos = max(distancia_libre(cuerda_visible(geometria(w), h, vis_f)[0], B[j], PO[j], AZ[j])
                    for w in np.linspace(0.0, 1.0, 13) for j in (j0, (j0 + j1) // 2, j1 - 1))
        D[j0:j1] = np.maximum(D[j0:j1], lejos)
    # El acimut sigue girando todo el capítulo, también mientras el nudo se voltea: si no, la cámara
    # llegaba a su toma y se quedaba quieta hasta que terminaba el volteo.
    metas = K.Metas(B, D, PO, np.unwrap(AZ), fov, asp)
    K.deriva(metas, quieto, fps, aleja=False)
    ruta = K.ruta(metas, fps)
    cams = ruta.camaras()
    lista = []
    for j in range(n):
        tau = t_desde + j / fps
        u = lado_en(tau)
        X = geometria(u)
        lista.append(Cuadro(X, total + 1, "voltear" if 0.0 < u < 1.0 else "pausa", None, 0, camara=cams[j],
                            foco=None, visible=vis_f))
    # La ✓ de cada cosa, sobre su punto, proyectado con la cámara de cada cuadro.
    for r in revisiones:
        ij, u_final = r["punto_local"]
        d = r["tarjeta"]
        ruta_ = []
        j0 = max(0, int((d["desde"] - t_desde) * fps))
        j1 = min(n - 1, int((d["hasta"] - t_desde) * fps) + 1)
        for j in range(j0, j1 + 1):
            X = lista[j].X
            if ij is not None:
                seg = X[ij[0]:ij[1] + 1]
                p = seg[len(seg) // 2] + np.array([0.0, 0.0, 0.5])
            else:
                p = nudo_en(lado_en(t_desde + j / fps)).mean(axis=0) + np.array([0.0, 0.0, 0.5])
            x, y = _proyectar(lista[j].camara, p, (W, H))
            ruta_.append([round(t_desde + j / fps, 4), round(x, 1), round(y, 1)])
            if lista[j].foco is None:
                lista[j].foco = p
        if ruta_:
            d["x"], d["y"] = ruta_[0][1], ruta_[0][2]
            d["ruta"] = ruta_
            r["x_sonido"] = float(np.clip(ruta_[0][1] / (W / 2) - 1.0, -1, 1))
    for c in lista:
        if c.foco is None:
            c.foco = centro
    return lista, cams


# --------------------------------------------------------------------------
# Las frases de la seguridad, los subtítulos y los capítulos para YouTube
# --------------------------------------------------------------------------
def palabras_de(d: Dicho) -> list[tuple[str, float, float]]:
    """Las palabras de una locución puesta en el video, con su tiempo en el video."""
    return [(p.texto, d.t + float(p.inicio), d.t + float(p.fin)) for p in d.locucion.palabras]


def frases_dichas(d: Dicho) -> list[dict]:
    """La seguridad frase por frase (por punto o punto y coma), con el tiempo de la voz."""
    out, actual = [], []
    for texto, a, b in palabras_de(d):
        actual.append((texto, a, b))
        if texto.endswith((".", ";", "?", "!")):
            out.append(actual)
            actual = []
    if actual:
        out.append(actual)
    frases = []
    for k, f in enumerate(out):
        desde = f[0][1] - 0.15
        hasta = (out[k + 1][0][1] - 0.15) if k + 1 < len(out) else f[-1][2] + 0.4
        frases.append({"texto": " ".join(w for w, _, _ in f).rstrip(";"), "desde": round(desde, 3),
                       "hasta": round(hasta, 3)})
    return frases


LARGO_LINEA = 42
DURA_SUBTITULO = (1.0, 6.0)


def _en_lineas(texto: str, largo: int = LARGO_LINEA) -> list[str] | None:
    """El texto en una o dos líneas de `largo` letras como mucho, cortado en el espacio más
    parejo; None si no cabe."""
    if len(texto) <= largo:
        return [texto]
    mejor = None
    for m in re.finditer(" ", texto):
        a, b = texto[:m.start()], texto[m.end():]
        if len(a) <= largo and len(b) <= largo:
            k = abs(len(a) - len(b))
            if mejor is None or k < mejor[0]:
                mejor = (k, [a, b])
    return None if mejor is None else mejor[1]


def subtitulos(dichos: list[Dicho]) -> list[tuple[float, float, list[str]]]:
    """Los subtítulos de la voz para YouTube: hasta dos líneas de LARGO_LINEA letras, cortados en
    la puntuación, de DURA_SUBTITULO s cada uno."""
    out = []
    for d in sorted(dichos, key=lambda x: x.t):
        actual: list = []
        palabras = palabras_de(d)
        for k, (w, a, b) in enumerate(palabras):
            prueba = " ".join([x[0] for x in actual] + [w])
            if actual and (_en_lineas(prueba) is None or b - actual[0][1] > DURA_SUBTITULO[1]):
                out.append(actual)
                actual = []
            actual.append((w, a, b))
            fin_frase = w.endswith((".", "?", "!", ";", ":"))
            coma = w.endswith(",") and len(" ".join(x[0] for x in actual)) > LARGO_LINEA
            if (fin_frase or coma) and actual[-1][2] - actual[0][1] >= DURA_SUBTITULO[0] * 0.8:
                out.append(actual)
                actual = []
        if actual:
            if out and out[-1][-1][2] > actual[0][1] - 0.6 and _en_lineas(
                    " ".join(x[0] for x in out[-1] + actual)) is not None and actual[-1][2] - actual[0][1] < 1.0:
                out[-1] = out[-1] + actual
            else:
                out.append(actual)
    subs = []
    for k, grupo in enumerate(out):
        a, b = grupo[0][1], grupo[-1][2]
        sig = out[k + 1][0][1] if k + 1 < len(out) else b + DURA_SUBTITULO[0]
        b = min(max(b + 0.3, a + DURA_SUBTITULO[0]), sig - 0.04, a + DURA_SUBTITULO[1])
        subs.append((a, max(b, a + 0.5), _en_lineas(" ".join(w for w, _, _ in grupo)) or [" ".join(w for w, _, _ in grupo)]))
    return subs


def _reloj_srt(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def srt(dichos: list[Dicho]) -> str:
    return "\n".join(f"{k}\n{_reloj_srt(a)} --> {_reloj_srt(b)}\n" + "\n".join(lineas) + "\n"
                     for k, (a, b, lineas) in enumerate(subtitulos(dichos), 1))


def youtube(m: Montaje, spec) -> str:
    """La descripción de YouTube: los capítulos (el primero en 0:00, cada uno de 10 s o más), la
    dirección del visor y el nudo que sigue."""
    from . import guion as G
    from .tarjetas import GRUPO, _siguiente
    yt = G.youtube(spec, m.capitulos)
    lineas = [f"{G.reloj(a)} {t}" for a, t in yt]
    return ("\n".join(lineas) + f"\n\nEl modelo 3D y la ficha: {G.url(spec.slug)}\n"
            f"El que sigue: {_siguiente(spec)}\n\n{spec.nombre} · {GRUPO}\n")


# --------------------------------------------------------------------------
# El reel vertical
# --------------------------------------------------------------------------
REEL_ESTIRAR = (0.55, 0.75)    # unas dos veces la velocidad del motor: con (0,35, 0,65), los títulos
                               # dichos (de 1,3 a 2,2 s) dejaban los pasos casi al triple y el reel en 39 s
REEL_PAUSA = 0.5
REEL_FIN = 2.8                 # el nombre, quieto, antes de que el reel vuelva a empezar
REEL_GANCHO = 1.0              # después del gancho


def montar_reel(modelo, tramos, formato: str, voces: dict, errores=None) -> Montaje:
    """El reel vertical (45 a 60 s): el gancho sobre el nudo girando en el campamento, el título de
    cada paso dicho mientras se ata a unas dos veces la velocidad, el error con la ✗ y la ✓ (con
    `errores`, el error atado y el paso correcto; sin él, un hueco), la aplicación (un hueco) y el
    cierre, con los subtítulos palabra por palabra quemados entre el 65 % y el 75 % del alto."""
    from . import guion as G
    from . import tarjetas as T
    from .animar import poses_atado
    from .foley import Evento
    from .video import FORMATOS, POLAR, Cuadro, toma, tomas, simulacion
    spec = modelo.spec
    F = FORMATOS[formato]
    fps = F["fps"]
    W, H = F["css"]
    asp = F["tam"][0] / F["tam"][1]
    area = F["area"]
    h = modelo.pasos[-1].h
    rl = {p.clave: p for p in G.reel(spec)}
    P = {p.n: p for p in poses_atado(modelo)}
    X_f, vis_f = _final(tramos, P, modelo)
    nudo_f = _nudo(P, X_f, h, modelo)
    centro_f = np.array([*((nudo_f[:, :2].min(axis=0) + nudo_f[:, :2].max(axis=0)) / 2), 0.8])
    sim, _ = simulacion(modelo, tramos)
    ts, az_libre = tomas(modelo, sim, formato, continuo=GIRO_ENTRE_PASOS)
    from .musica import cancion_de
    pulso = cancion_de(spec.slug).pulso
    tarjetas, dichos, eventos, caps, planos_t = [], [], [], [], []
    quietos: dict = {}

    def decir(clave, t):
        p = rl[clave]
        d = Dicho(round(t, 4), clave, p.capitulo, voces[clave])
        dichos.append(d)
        return d

    def plano(capitulo_, escena, tipo, desde, **kw):
        planos_t.append({"capitulo": capitulo_, "escena": escena, "tipo": tipo, "desde": desde, **kw})

    # El gancho.
    caps.append(["apertura", 0.0])
    d = decir("gancho", 0.5)
    fin = d.fin + REEL_GANCHO
    tarjetas.append({"tipo": "nombre", "desde": 0.3, "hasta": round(fin - 0.3, 3), "nombre": spec.nombre, "sub": T.GRUPO})
    plano("apertura", "campamento", "orbita", 0.0)
    # Los pasos, a unas dos veces la velocidad.
    t0 = _pulso(fin, pulso, d.fin + 0.2)
    caps.append(["pasos", t0])
    voces_pasos = {f"paso-{p.n}": voces[f"paso-{p.n}"] for p in spec.pasos}
    pasos = horario_pasos(modelo, tramos, P, voces_pasos, t0 + 0.3, estirar=REEL_ESTIRAR)
    total = len(spec.pasos)
    # El mismo horario, con las pausas cortas del reel.
    t = t0 + 0.3
    for p in pasos:
        corrido = t - p.voz
        p.voz += corrido
        p.m0 += corrido
        p.m1 += corrido
        fin_p = max(p.m1 if p.cuadros is not None else 0.0, p.voz + p.dura_voz)
        p.fin = fin_p + (REEL_PAUSA if p.n < total else 1.0)
        t = p.fin
    for k, p in enumerate(pasos):
        decir(f"paso-{p.n}", p.voz)
        hasta = (pasos[k + 1].voz - TARJETA_ANTES - ENTRE_TARJETAS) if k + 1 < len(pasos) else p.fin - 0.3
        tarjetas.append({"tipo": "paso", "desde": round(p.voz - TARJETA_ANTES, 3), "hasta": round(hasta, 3), "n": p.n,
                         "total": total, "titulo": spec.pasos[p.n - 1].titulo})
        eventos.append(Evento("tarjeta", round(p.voz - TARJETA_ANTES + CLIC, 4), X_TARJETA_VERTICAL))
    plano("pasos", "estudio", "pasos", t0)
    t, ultima = pasos[-1].fin, pasos[-1].voz + pasos[-1].dura_voz
    # El error: atado y con el paso correcto (T21e) o, sin él, su hueco.
    hz_reel = None
    if spec.error is not None and "error" in rl and errores is not None:
        t0 = _pulso(t, pulso, ultima + 0.2)
        caps.append(["errores", t0])
        hz_reel = _horario_errores_reel(spec, errores, tramos, voces["error"], t0)
        d = decir("error", hz_reel["voz"])
        for d_ in hz_reel["tarjetas"]:
            tarjetas.append(d_)
            eventos.append(Evento("tarjeta", round(d_["desde"] + CLIC, 4), X_TARJETA_VERTICAL))
        for clave_, desde_ in hz_reel["planos"]:
            plano("errores", "estudio", "anima", desde_, clave=clave_)
        t, ultima = hz_reel["fin"], d.fin
    elif spec.error is not None and "error" in rl:
        t0 = _pulso(t, pulso, ultima + 0.2)
        caps.append(["errores", t0])
        d = decir("error", t0 + 0.3)
        tarjetas.append({"tipo": "error", "desde": round(t0 + 0.05, 3), "hasta": round(d.fin + 0.4, 3),
                         "titulo": spec.error.titulo})
        eventos.append(Evento("tarjeta", round(t0 + 0.05 + CLIC, 4), X_TARJETA_VERTICAL))
        plano("errores", "estudio", "quieto", t0, clave="error", pendiente=PENDIENTE["errores"])
        tc = d.fin + 0.6
        tarjetas.append({"tipo": "error", "si": True, "desde": round(tc, 3), "hasta": round(tc + 1.8, 3),
                         "titulo": spec.pasos[spec.error.paso - 1].titulo})
        eventos.append(Evento("tarjeta", round(tc + CLIC, 4), X_TARJETA_VERTICAL))
        plano("errores", "estudio", "quieto", tc - 0.1, clave="correcto", pendiente=PENDIENTE["errores"])
        tarjetas.append({"tipo": "pendiente", "desde": round(t0, 3), "hasta": round(tc + 1.9, 3),
                         "texto": PENDIENTE["errores"]})
        t, ultima = tc + 2.1, d.fin
    # La aplicación (hueco hasta T21e).
    if "aplicacion" in rl:
        t0 = _pulso(t, pulso, ultima + 0.2)
        caps.append(["aplicacion", t0])
        d = decir("aplicacion", t0 + 0.3)
        fin = d.fin + 0.6
        plano("aplicacion", "campamento", "quieto", t0, clave="aplicacion", pendiente=PENDIENTE["aplicacion"])
        tarjetas.append({"tipo": "pendiente", "desde": round(t0, 3), "hasta": round(fin - 0.2, 3),
                         "texto": PENDIENTE["aplicacion"]})
        t, ultima = fin, d.fin
    # El cierre.
    golpe = None
    if "cierre" in rl:
        t0 = _pulso(t, pulso, ultima + 0.2)
        caps.append(["cierre", t0])
        golpe = round(t0 + 0.3, 4)
        eventos.append(Evento("golpe", golpe, 0.0))
        d = decir("cierre", golpe + 0.8)
        t = d.fin + REEL_FIN
        tarjetas.append({"tipo": "cierre", "desde": round(t0, 3), "golpe": golpe, "final": round(golpe + 1.6, 3),
                         "hasta": round(t, 3), "nombre": spec.nombre,
                         "url": G.url(spec.slug).removeprefix("https://"), "grupo": T.GRUPO})
        plano("cierre", "campamento", "cierre", t0)
    duracion = t
    # Los subtítulos, palabra por palabra.
    palabras = [{"texto": w, "desde": round(a, 3), "hasta": round(b, 3)} for dd in sorted(dichos, key=lambda x: x.t)
                for w, a, b in palabras_de(dd)]
    tarjetas.append({"tipo": "subtitulos", "desde": 0.0, "hasta": round(duracion, 3), "palabras": T.trozos(palabras)})
    n_total = int(round(duracion * fps))
    for k, pt in enumerate(planos_t):
        pt["a"] = int(round(pt["desde"] * fps))
        pt["b"] = int(round(planos_t[k + 1]["desde"] * fps)) if k + 1 < len(planos_t) else n_total
    cuadros: list = [None] * n_total
    planos: list[Plano] = []
    camaras_de: dict = {}

    def poner(pt, lista):
        for j, c in enumerate(lista):
            c.escena, c.capitulo = pt["escena"], pt["capitulo"]
            cuadros[pt["a"] + j] = c
        planos.append(Plano(pt["capitulo"], pt["escena"], pt["tipo"], pt["a"], pt["b"], pt.get("pendiente")))

    pp = next(p for p in planos_t if p["tipo"] == "pasos")
    lista = []
    for j in range(pp["b"] - pp["a"]):
        tau = (pp["a"] + j) / fps
        X, vis, fase, n, res, foco, _, _ = _estado_pasos(pasos, P, tau, h)
        lista.append(Cuadro(X, n, fase, res, n if n <= total else 0, foco=foco, visible=vis))
    metas = metas_pasos(modelo, pasos, P, ts, lista, fps, pp["a"] / fps, h)
    camaras = K.ruta(metas, fps).camaras()
    for c, cam in zip(lista, camaras):
        c.camara = cam
    camaras_de["pasos"] = camaras
    poner(pp, lista)
    az_base = K.angulos(camaras[0])[2]
    fov = camaras[0]["fov"]

    def toma_nudo(X, polar, az, area_=area, semi=6.0, nudo=None):
        pts = nudo if nudo is not None else X
        return toma(_con_minimo(np.asarray(pts, float), semi), polar, az, asp, area_, fov)

    for pt in planos_t:
        n = pt["b"] - pt["a"]
        if n <= 0 or pt["tipo"] == "pasos":
            continue
        if pt["tipo"] == "orbita":
            c0 = toma_nudo(X_f, POLAR_APERTURA, az_base - 0.2, area, 5.0, nudo_f)
            b, dd, po, az = _componentes(c0)
            metas = K.orbita(b, dd, po, az, 0.35, n, fov, asp)
        if pt["tipo"] == "cierre":
            # Como en el video: el nudo, quieto en su lugar, entre el nombre y los subtítulos.
            c0 = _toma_mas_cerca(lambda az_: toma_nudo(X_f, POLAR_APERTURA, az_, AREA_CIERRE_VERTICAL, 5.0, nudo_f),
                                 az_base - 0.2)
            b, dd, po, az = _componentes(c0)
            metas = K.Metas(np.tile(b, (n, 1)), np.full(n, dd), np.full(n, po), np.full(n, az), fov, asp)
            K.girar_alrededor(metas, centro_f, GIRO_CIERRE)
            K.retroceder(metas, centro_f, TASA_CIERRE, fps)
        if pt["tipo"] in ("orbita", "cierre"):
            camaras = K.ruta(metas, fps).camaras()
            camaras_de[pt["tipo"]] = camaras
            poner(pt, [Cuadro(X_f, total + 1, "pausa", None, 0, camara=cam, foco=centro_f, visible=vis_f)
                       for cam in camaras])
        if pt["tipo"] == "anima":
            poner(pt, _cuadros_errores(pt["clave"], pt["a"], pt["b"], fps, hz_reel, errores, modelo, P, az_base,
                                       toma_nudo))
    for pt in planos_t:
        n = pt["b"] - pt["a"]
        if n <= 0 or pt["tipo"] != "quieto":
            continue
        clave = pt["clave"]
        quieto, zooms = _quieto(clave, modelo, P, X_f, vis_f, nudo_f, centro_f, camaras_de, n, fps, asp, area, fov,
                                az_base, toma_nudo)
        quietos[clave] = quieto
        poner(pt, [Cuadro(quieto.X, total + 1, "pausa", quieto.resaltado, 0, camara=quieto.camara, foco=quieto.foco,
                          visible=quieto.visible, quieto=clave, zoom=float(z)) for z in zooms])
    if any(c is None for c in cuadros):
        raise MontajeError(f"{spec.slug}: quedaron cuadros del reel sin plano")
    planos.sort(key=lambda p: p.desde)
    capitulos = [(nombre, t0, caps[k + 1][1] if k + 1 < len(caps) else duracion) for k, (nombre, t0) in enumerate(caps)]
    tarjetas.sort(key=lambda d: d["desde"])
    return Montaje(spec.slug, formato, fps, cuadros, planos, tarjetas, dichos, eventos, capitulos, golpe, quietos,
                   (capitulos[1][1], capitulos[1][2]) if len(capitulos) > 1 else (0.0, 0.0), h)


# --------------------------------------------------------------------------
# La calidad
# --------------------------------------------------------------------------
def voces_disponibles(partes) -> dict:
    """Las locuciones que ya están en el caché de la voz de los videos y, las que faltan, estimadas:
    para medir el video sin la tarjeta."""
    from . import voz as V
    try:
        hechas = V.en_cache([p.voz for p in partes], V.VOZ)
    except Exception:            # sin la muestra de la voz (un clon sin entradas): todo estimado
        hechas = [None] * len(partes)
    return {p.clave: (L if L is not None else estimada(p.voz)) for p, L in zip(partes, hechas)}


def calidad(modelo, tramos, formato: str = "horizontal", errores=None) -> dict:
    """La calidad del video completo, sin dibujarlo: la cámara de cada plano (las paradas y el
    tiempo quieta, cuya meta es cero) y el movimiento de la cuerda en el paso a paso, al tiempo que
    marca la voz (las voces del caché, o estimadas). Con `errores` (`video.errores`), también el del
    error con imagen, sin la cámara rápida. La medida de T21 (`video.calidad`) no cambia."""
    from . import guion as G
    from .fisica.calidad import largo, medir
    from .video import visto
    partes = G.partes(modelo.spec)
    mo = montar(modelo, tramos, formato, voces_disponibles(partes), partes, errores=errores)
    pp = next(p for p in mo.planos if p.tipo == "pasos")
    cuadros = mo.cuadros[pp.desde:pp.hasta]
    puntas = None
    if any(c.visible is not None for c in cuadros):
        puntas = [visto(c, mo.h)[0][-1] for c in cuadros]
    pasos = medir([c.X for c in cuadros], mo.fps, fases=[c.fase for c in cuadros], puntas=puntas,
                  largos=[largo(c.X) for c in cuadros])
    out = {"segundos": round(mo.duracion, 2), "capitulos": [(c, round(a, 2), round(b, 2)) for c, a, b in mo.capitulos],
           "camara": camara_por_plano(mo), "pasos": pasos}
    # El error con imagen, plano por plano: cada uno es un corte, y la cámara rápida no se mide (va a
    # propósito a saltos de casi un segundo del motor por cuadro).
    errs = {}
    for p in mo.planos:
        if p.tipo != "anima":
            continue
        cs = [c for c in mo.cuadros[p.desde:p.hasta] if c.fase != "terminar"]
        if len(cs) >= 4:
            m = medir([c.X for c in cs], mo.fps, fases=[c.fase for c in cs], largos=[largo(c.X) for c in cs])
            errs[f"{p.capitulo}-{p.desde}"] = {k: m[k] for k in ("brincos", "picos", "temblores", "aceleracion")}
    if errs:
        out["errores"] = errs
    return out
def camara_por_plano(m: Montaje) -> dict:
    """La cámara de cada plano (la equivalente en los cuadros quietos), medida aparte: un corte
    entre planos no es una parada. Da las paradas, la parte del tiempo quieta y la aceleración
    máxima, en total y por plano."""
    from .fisica.calidad import medir
    out, paradas, quietos, cuadros = [], 0, 0.0, 0
    acel = 0.0
    for p in m.planos:
        cams = [equivalente(c.camara, c.zoom) for c in m.cuadros[p.desde:p.hasta]]
        if len(cams) < 4:
            continue
        r = medir([np.asarray(c["pos"], float).reshape(1, 3) for c in cams], m.fps)
        out.append({"capitulo": p.capitulo, "tipo": p.tipo, "paradas": r["paradas"], "quietos": r["quietos"],
                    "aceleracion": r["aceleracion"]["max"] if r["aceleracion"] else 0.0})
        paradas += r["paradas"]
        quietos += r["quietos"] * len(cams)
        cuadros += len(cams)
        acel = max(acel, out[-1]["aceleracion"])
    return {"paradas": paradas, "quietos": round(quietos / max(1, cuadros), 4), "aceleracion_max": round(acel, 2),
            "planos": out}
