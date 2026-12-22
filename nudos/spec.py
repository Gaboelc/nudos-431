"""Especificación de un nudo: lectura y validación de `specs/<slug>.yaml`.

El formato está descrito en `docs/formato-spec.md`.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import re
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np
import yaml

from . import SPECS
from .cruces import SecuenciaError, leer_secuencias
from .plantillas import TIPOS as TIPOS_PLANTILLA

_NOMBRE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_REF = re.compile(r"^([a-z0-9]+(?:-[a-z0-9]+)*)(?:\[([^\]]*)\])?$")
DISTANCIA_MIN = 0.05   # entre puntos de control seguidos, en diámetros
RESULTADOS = ("aprobado", "no aprobado")
# Estado de producción, en el orden en que avanza (nudos/estado.py).
ESTADOS = ("borrador", "modelado", "cuerda-ok", "publicado")

_CAMPOS = {"slug", "nombre", "otros_nombres", "familia", "abok", "usos", "materiales",
           "verificacion", "precauciones", "alternativas", "seguridad", "encuadre", "anfitrion",
           "cuerdas", "segmentos", "plantilla", "pasos", "error", "terminado", "filtros",
           "estado", "dos_firmes", "video", "giro"}
_CAMPOS_ALTERNATIVA = {"nudo", "cuando"}
_CAMPOS_PASO = {"titulo", "texto", "voz", "trazado", "secuencia", "resaltar", "numeros", "flecha"}
# Lo que se dibuja encima de la imagen de un paso (formato v2.2): un número en cada vuelta y una flecha que
# rodea una cuerda. Y cuánto se gira el nudo en las imágenes (`giro`), en cuartos de vuelta.
_CAMPOS_NUMERO = {"numero", "en"}
_CAMPOS_FLECHA = {"alrededor", "hacia"}
GIROS = (0, 90, 180, 270)
HACIA = ("derecha", "izquierda")
_CAMPOS_PASO_PLANTILLA = {"titulo", "texto", "voz", "hasta"}
# El último paso de un nudo que termina en un anillo (v1.17): no lleva trazado, es el paso anterior.
_CAMPOS_PASO_ANILLO = {"titulo", "texto", "voz", "anillo"}
_CAMPOS_ERROR = {"paso", "invierte", "variante", "titulo", "texto", "voz", "falla", "uso", "encuadre",
                 "otros", "terminado"}
_CAMPOS_TERMINADO_ERROR = {"paso", "trazado", "secuencia", "resaltar"}
_CAMPOS_OTRO_ERROR = {"titulo", "texto", "voz", "falla", "uso", "cambio", "variante"}
# Cómo se usa el nudo terminado en la falla del video (T21e, formato v1.15): el motor lo arma
# (nudos/fisica/usar.py y nudos/fallas.py). La lista crece con los 36 nudos. «ninguno» (v1.16) dice que
# el error no lleva escena de falla: se ve, se marca con la ✗ y va el paso correcto.
USOS = ("tirar-del-firme", "empujar", "subir-la-tabla", "levantar-de-una-punta", "ninguno")
# Lo que cambia del nudo bien hecho en un error sin imagen (`otros`), para su falla.
CAMBIOS = ("floja", "lejos", "sola")
# El video (T22, formato v1.14): lo que dice la voz fuera de los pasos y los errores.
_CAMPOS_VIDEO = {"apertura", "materiales", "verificacion", "aplicacion", "seguridad", "cierre", "reel",
                 "intermedias"}
# Una posición por la que pasa la cuerda del video entre dos pasos (formato v2.1).
_CAMPOS_INTERMEDIA = {"paso", "trazado"}
_CAMPOS_REVISA = {"voz", "mira", "lado", "etiqueta"}
_CAMPOS_APLICACION = {"escena", "titulo", "voz"}
# Lo que dice la voz en «En la práctica», idea por idea y en este orden (formato v1.16): para qué sirve
# el nudo en esa construcción, qué hace en ella, por qué funciona, cómo se arma, cómo aguanta y el cierre.
IDEAS = ("para", "hace", "por-que", "arma", "uso", "cierre")
IDEAS_OBLIGATORIAS = ("para", "hace", "por-que", "uso")
_CAMPOS_REEL = {"gancho", "cierre"}
LADOS = ("delante", "detras")
_CAMPOS_TERMINADO = {"encuadre", "apretar"}
_CAMPOS_FILTRO = {"filtro", "fecha", "resultado", "ficha"}
# Campos de cada tipo de anfitrión, además de «tipo»; todos son medidas en diámetros.
_MEDIDAS_ANFITRION = {"poste": ("radio", "desde", "hasta"), "cruz": ("radio", "largo"),
                      "cabo": ("radio", "largo"),
                      "destorcedor": ("radio", "alto"), "estaca": ("radio", "alto"),
                      "palos": ("cantidad", "radio", "largo"),
                      "tablon": ("ancho", "grueso", "largo"),
                      "cornamusa": ("radio", "largo"),
                      "barril": ("radio", "alto")}
TIPOS_ANFITRION = tuple(_MEDIDAS_ANFITRION)
# Los anfitriones que solo se usan con una plantilla, con la plantilla de ejemplo.
_SOLO_CON_PLANTILLA = {"cruz": "amarre-cuadrado",
                       "cabo": "refuerzo-de-cabo", "palos": "amarre-redondo"}
# Cómo se nombra el anfitrión en los mensajes.
_DEL_ANFITRION = {"poste": "del poste", "cruz": "de los palos", "cabo": "del cabo",
                  "destorcedor": "del destorcedor", "estaca": "de la estaca",
                  "palos": "de los palos", "tablon": "del tablón",
                  "cornamusa": "de la cornamusa", "barril": "del barril"}
# Cuántos palos puede tener el anfitrión «palos».
CANTIDAD_PALOS = (2, 3)
# Los anfitriones con segmentos sobre su superficie, [x, ángulo], y la clave con que se escriben:
# {poste: …} o {tablon: …}. Se construyen por el camino del poste (nudos/anfitrion.py). El
# barril tiene dos: su costado, {barril: [[ángulo, altura], ...]}, y su tapa, {tapa: [[x, y], ...]}.
CLAVE_SOBRE = {"poste": "poste", "tablon": "tablon", "cornamusa": "cornamusa", "barril": "barril"}
CLAVE_TAPA = "tapa"
# El ancho y el grueso mínimos del tablón, en diámetros: con menos, sus cantos redondeados
# (nudos/anfitrion.py, CANTO) no dejan cara plana.
GROSOR_TABLON = 2.0
# La cornamusa: el largo de su pie, el bloque del medio que la une a la mesa y por donde no
# pasa la cuerda, y el hueco entre la mesa y cada cuerno, por donde sí pasa: el de una cuerda,
# así que la barra se apoya sobre la cuerda que pasa bajo un cuerno, como el poste.
PIE_CORNAMUSA = 5.0
HUECO_CORNAMUSA = 1.0
# Lo más corta que puede ser: el pie y, a cada lado, un cuerno bajo el que quepan dos pasadas.
LARGO_MIN_CORNAMUSA = PIE_CORNAMUSA + 2 * 2.5
# El barril: el radio que acepta, su alto mínimo y el radio de los bordes de su tapa y de su
# base, fijo: la cuerda que los rodea se dobla con radio CANTO_BARRIL + 0,5. Se apoya sobre la
# cuerda que pasa por debajo, así que su base queda a la altura BASE_BARRIL.
RADIO_BARRIL = (3.0, 12.0)
ALTO_MIN_BARRIL = 4.0
CANTO_BARRIL = 0.6
BASE_BARRIL = 1.0
# Los anfitriones con los que todo el nudo va sobre la mesa: se construye, se voltea y se
# aprieta como un nudo libre, y el anfitrión solo empuja la cuerda (nudos/anfitrion.py).
EN_LA_MESA = ("destorcedor", "estaca")
# El radio más chico de un anillo, en diámetros: con menos, la cuerda de adentro se dobla demasiado.
RADIO_MIN_ANILLO = 1.5
# El radio que acepta el cabo, en diámetros de cordel: con menos, el cordel no lo rodea bien;
# con más, el cordel se ve muy delgado en la ficha.
RADIO_CABO = (1.5, 8.0)
# Una medida de la plantilla dentro del texto, como {vueltas}.
_MEDIDA = re.compile(r"\{([^{}]*)\}")
_CAMPOS_CUERDA = {"nombre", "grosor", "color", "dos_firmes"}
# Colores de cuerda de render/escena.js. El ámbar no está: es el del tramo que se mueve.
# Azul y crema siguen distinguiéndose en gris (oscuro y claro, con el ámbar en medio).
COLORES = ("azul", "crema")


class SpecError(ValueError):
    """La especificación tiene un error. El mensaje dice dónde."""


@dataclass(frozen=True)
class Flecha:
    """La flecha que rodea una cuerda en la imagen de un paso: por encima de ella hacia un lado, por detrás y
    de vuelta por debajo."""
    punto: int    # índice del punto de control de la cuerda que rodea
    hacia: str    # uno de HACIA: el lado al que va por encima, siguiendo la cuerda desde su comienzo


@dataclass(frozen=True)
class Paso:
    n: int
    titulo: str
    texto: str
    # (N, 2) puntos de control, en orden de la cuerda. Sobre la mesa son [x, y]; sobre el
    # anfitrión son [x, ángulo en grados] (ver Anfitrion). `sobre` dice cuáles son cuáles.
    # Con varias cuerdas van una tras otra, en el orden de Spec.cuerdas; `cuerda` dice de cuál es cada punto.
    puntos: np.ndarray
    # Con varias cuerdas, las secuencias de todas, una tras otra en el mismo orden;
    # `pasadas` dice cuántos pasos por cruces lleva cada una.
    secuencia: tuple[str, ...]
    # Índices de puntos de control, de una misma cuerda: desde y hasta; y otra vez, si son dos tramos (v2.3).
    resaltar: tuple[int, ...] | None
    sobre: np.ndarray | None = None    # (N,) True si el punto va sobre el anfitrión
    # (N,) True si el punto va sobre la tapa del barril, como [x, y]; None sin barril.
    tapa: np.ndarray | None = None
    cuerda: np.ndarray | None = None   # (N,) índice en Spec.cuerdas; None con una sola cuerda
    pasadas: tuple[int, ...] | None = None
    # En un nudo de plantilla, hasta dónde llega el paso (un hito de la plantilla). Ahí no
    # hay puntos de control ni secuencia: `puntos` queda vacío y la plantilla calcula la cuerda.
    hasta: str | None = None
    # Lo que dice la voz en el video (T22): el mismo paso, dicho como lo diría quien enseña.
    voz: str | None = None
    # El último paso de un nudo que termina en un anillo: el radio del eje de la cuerda de adentro.
    # Sus puntos y su secuencia son los del paso anterior, y nudos/anillo.py lo enrolla.
    anillo: float | None = None
    # Encima de la imagen del paso (formato v2.2): cada número con el índice del punto de control donde va, y
    # la flecha que rodea una cuerda.
    numeros: tuple[tuple[int, int], ...] = ()
    flecha: Flecha | None = None


@dataclass(frozen=True)
class Cuerda:
    """Una de las cuerdas de un nudo de varias. Cada una se recorre desde su firme."""
    nombre: str
    grosor: float   # diámetro, relativo al de la cuerda de siempre, que mide 1
    color: str      # uno de COLORES
    # Una cuerda que termina en otro firme y no en un chicote, como el cordino del prusik, cuyos
    # dos tramos van al pescador doble que lo cierra: ningún extremo lleva «Chicote».
    dos_firmes: bool = False


@dataclass(frozen=True)
class Anfitrion:
    """El objeto rígido alrededor del que se ata el nudo.

    Poste: un cilindro horizontal a lo largo de x, con el eje en y = 0. Se apoya sobre la
    cuerda que pasa por debajo, así que su eje queda a la altura radio + 1 (un diámetro de
    cuerda sobre la mesa). Sobre el poste, un punto es [x, ángulo]: el ángulo va en grados
    alrededor del eje, 0 arriba, 90 hacia quien ata, 180 abajo y 270 atrás. Se escribe sin
    volver a 0, de modo que una vuelta completa por arriba va, por ejemplo, de 90 a -270.

    Cruz: dos palos del mismo radio, cruzados en ángulo recto en x = y = 0, para los
    amarres. El de abajo va a lo largo de y y se apoya en la cuerda que pasa por debajo,
    con el eje a la altura radio + 1, como el poste. El de arriba va a lo largo de x y se
    apoya sobre el de abajo. Cada palo mide `largo` y está centrado en el cruce.

    Destorcedor: el ojo de un destorcedor de pesca, un cilindro corto parado sobre la mesa,
    con el eje vertical en x = y = 0 y `alto` desde la mesa. La cuerda le da la vuelta a ras
    de la mesa y nunca pasa por encima, así que todo el nudo va sobre la mesa (EN_LA_MESA).

    Estaca: la del tensor ajustable, clavada en el suelo. Es el mismo cilindro parado que el
    destorcedor, de madera y más alto.

    Palos: dos o tres palos del mismo radio, acostados uno junto al otro a lo largo de x, para
    el amarre redondo y el trípode. Están centrados en x = 0 y van a lo largo de y, simétricos
    alrededor de y = 0, con un hueco entre sus caras por donde pasan los ahorcados. Sus ejes
    quedan a la altura radio + 2: por debajo del hueco pasan dos capas de cuerda. Cada uno
    mide `largo` (nudos/anfitrion.py, Palos).

    Tablón: una tabla acostada a lo largo de x, de `ancho` (a lo largo de y) y `grueso`, con
    los cantos redondeados, para la eslinga de andamio. La punta está en x = 0 y la tabla sigue
    hacia x negativo hasta -`largo`. Se apoya sobre la cuerda que pasa por debajo, como el
    poste. Sobre el tablón, un punto es [x, ángulo], como sobre el poste: el ángulo se reparte
    parejo a lo largo del contorno, así que 0, 90, 180 y 270 caen en el medio de la cara de
    arriba, la de delante, la de abajo y la de atrás (nudos/anfitrion.py, Tablon).

    Cornamusa: la de la vuelta de cornamusa, fija a la mesa, a lo largo de x y centrada en
    x = y = 0. Sus cuernos son una barra de `radio`, de `largo` de punta a punta, con las
    puntas redondeadas y el eje a la altura HUECO_CORNAMUSA + radio, como el poste: bajo cada
    cuerno pasa la cuerda. En el medio, un pie de PIE_CORNAMUSA de largo y del ancho de la barra
    la une a la mesa. Lo que va pegado a la barra se escribe [x, ángulo], como sobre el poste, y
    lo que va por la mesa, también bajo los cuernos y alrededor del pie, [x, y]
    (nudos/anfitrion.py, Cornamusa).

    Barril: un cilindro parado, con el eje vertical en x = y = 0, de `radio` y `alto`, con los
    bordes de la tapa y de la base redondeados (CANTO_BARRIL), para la eslinga de barril. Se
    apoya sobre la cuerda que pasa por debajo, así que su base queda a la altura BASE_BARRIL. La
    cuerda le pasa por debajo, sobre la mesa, [x, y]; por el costado, [ángulo, altura], con el
    ángulo alrededor del eje (0 hacia quien ata, 90 a la derecha, 180 al fondo, sin volver a 0)
    y la altura del eje de la cuerda sobre la mesa, y por la tapa, [x, y]
    (nudos/anfitrion.py, Barril)."""
    tipo: str
    radio: float | None = None   # todos menos el tablón
    desde: float | None = None   # poste: extremos a lo largo de x
    hasta: float | None = None
    largo: float | None = None   # cruz y palos: largo de cada palo
    alto: float | None = None    # destorcedor, estaca y barril: su alto
    # Cruz: cuántas capas de cuerda pasan bajo el palo de abajo, donde se cruzan. No se
    # escribe en la especificación: lo dice la plantilla (CAPAS_DEBAJO), al cargarla.
    capas: int = 1
    cantidad: int | None = None  # palos: cuántos son, 2 o 3
    ancho: float | None = None   # tablón: su ancho, a lo largo de y
    grueso: float | None = None  # tablón: su grueso, de la cara de abajo a la de arriba

    @property
    def en_la_mesa(self) -> bool:
        """Si todo el nudo va sobre la mesa y se trata como un nudo libre (EN_LA_MESA)."""
        return self.tipo in EN_LA_MESA


@dataclass(frozen=True)
class Segmento:
    puntos: np.ndarray   # (N, 2)
    sobre: bool          # True: [x, ángulo] sobre el anfitrión; False: [x, y] sobre la mesa
    tapa: bool = False   # True: [x, y] sobre la tapa del barril (y `sobre` también es True)


@dataclass(frozen=True)
class Encuadre:
    x: tuple[float, float]
    y: tuple[float, float]


@dataclass(frozen=True)
class OtroError:
    """Un error común que no se ve en una imagen, como no mantener la cuerda tensa."""
    titulo: str
    texto: str
    voz: str | None = None             # lo que dice la voz en el video; sin ella, no entra
    falla: str | None = None           # lo que pasa en el video si el nudo se usa con este error
    uso: str | None = None             # cómo se usa en su falla (uno de USOS)
    cambio: str | None = None          # lo que cambia del nudo bien hecho (uno de CAMBIOS)
    variante: str | None = None        # en una plantilla (v1.16), la variante del método que se ve


@dataclass(frozen=True)
class Error:
    """El error más común: un paso con algunos cruces invertidos o, en un nudo de
    plantilla, una variante del método que la plantilla sabe construir."""
    paso: int
    invierte: tuple[str, ...]          # etiquetas de los cruces que quedan al revés
    titulo: str
    texto: str
    encuadre: Encuadre | None          # zona que se muestra del error y del paso correcto
    variante: str | None = None        # solo en un nudo de plantilla; entonces `invierte` va vacío
    otros: tuple[OtroError, ...] = ()  # errores comunes sin imagen
    voz: str | None = None             # lo que dice la voz en el video
    falla: str | None = None           # lo que pasa en el video cuando el nudo con el error se usa
    uso: str | None = None             # cómo se usa en su falla (uno de USOS)
    # Los pasos que siguen al del error, con el error, cuando no alcanza con los mismos cruces al revés
    # (v1.16): cada uno, con su trazado y su secuencia. No entran al modelo.json.
    terminado: tuple[Paso, ...] = ()


@dataclass(frozen=True)
class Revisa:
    """Una cosa que se revisa en el capítulo «Cómo saber que quedó bien» del video: lo que dice
    la voz, dónde mira la cámara (un segmento, un punto como `chicote-baja[-1]` o, en un nudo de
    plantilla, un hito; sin `mira`, el nudo entero), de qué lado y el texto corto junto a la ✓."""
    voz: str
    mira: str | None = None
    lado: str = "delante"              # uno de LADOS
    etiqueta: str | None = None


@dataclass(frozen=True)
class Idea:
    """Una de las ideas que dice la voz en «En la práctica»: cuál es (una de IDEAS) y lo que dice."""
    idea: str
    dice: str


@dataclass(frozen=True)
class Aplicacion:
    """El nudo en uso, en el capítulo «En la práctica»: la escena (de `guion.ESCENAS`), el título
    de su tarjeta y lo que dice la voz, entero (`voz`) y, si la especificación la da por ideas
    (formato v1.16), idea por idea (`ideas`)."""
    escena: str
    titulo: str
    voz: str
    ideas: tuple[Idea, ...] = ()


@dataclass(frozen=True)
class Reel:
    """Lo que dice la voz del reel vertical al empezar y al terminar, si no es lo de siempre (la
    primera frase de la apertura y la primera del cierre)."""
    gancho: str | None = None
    cierre: str | None = None


@dataclass(frozen=True)
class Intermedia:
    """Una posición del video por la que pasa la cuerda antes de llegar a un paso (formato v2.1): no va en la
    ficha. `como` es ese paso con el trazado de la intermedia, y con sus mismos cruces."""
    paso: int
    como: Paso


@dataclass(frozen=True)
class Video:
    """Lo que dice la voz en el video del nudo fuera de los pasos y los errores (T22)."""
    apertura: str | None = None
    materiales: str | None = None
    verificacion: tuple[Revisa, ...] = ()
    aplicacion: Aplicacion | None = None
    seguridad: str | None = None
    cierre: str | None = None
    reel: Reel = Reel()
    intermedias: tuple[Intermedia, ...] = ()


@dataclass(frozen=True)
class Terminado:
    """Cómo se muestra el nudo terminado (el último paso), por delante y por detrás. Sin `apretar`,
    es el último paso tal cual (nudos/apretar.py no se usa)."""
    encuadre: Encuadre | None = None
    apretar: bool = True


@dataclass(frozen=True)
class Filtro:
    """Una prueba humana de la ficha impresa. El filtro 1: Gabriel ata cada paso con cuerda real."""
    filtro: int
    fecha: dt.date
    resultado: str               # «aprobado» o «no aprobado»
    ficha: str | None = None     # commit de la ficha que se probó


@dataclass(frozen=True)
class Alternativa:
    """Otro nudo que conviene en lugar de este, y cuándo."""
    nudo: str
    cuando: str


@dataclass(frozen=True)
class Spec:
    slug: str
    nombre: str
    familia: str
    abok: int | None
    encuadre: Encuadre | None
    pasos: tuple[Paso, ...]
    anfitrion: Anfitrion | None = None
    cuerdas: tuple[Cuerda, ...] = ()   # vacío en un nudo de una sola cuerda
    plantilla: object | None = None    # una de nudos/plantillas; None en un nudo de segmentos
    error: Error | None = None
    terminado: Terminado = Terminado()
    # Texto de la ficha. Es opcional al cargar, para poder modelar un nudo antes de
    # escribirlo; la ficha no se genera si falta algo (nudos/ficha.py).
    otros_nombres: tuple[str, ...] = ()
    usos: str | None = None              # para qué sirve
    materiales: str | None = None
    verificacion: tuple[str, ...] = ()   # criterios que se pueden observar en el nudo
    precauciones: tuple[str, ...] = ()   # cuidados y peligros al usarlo
    alternativas: tuple[Alternativa, ...] = ()
    seguridad: str | None = None         # solo cuando aplica
    filtros: tuple[Filtro, ...] = ()
    estado: str = "borrador"             # uno de ESTADOS; sin «estado», borrador
    # Un nudo en medio de la cuerda, como la mariposa alpina: la cuerda termina en otro firme y
    # no en un chicote, así que en las imágenes su final también lleva «Firme».
    dos_firmes: bool = False
    # Cuánto se gira el nudo sobre la mesa en las imágenes de la ficha y en el visor, en grados y en contra
    # del reloj visto desde arriba (formato v2.2). La cuerda, los cruces y el video no cambian.
    giro: int = 0
    # Lo que dice la voz en el video, fuera de los pasos y los errores (T22). Como el texto de
    # la ficha, es opcional al cargar; `python -m nudos guion` dice qué falta.
    video: Video = Video()
    # La huella de los datos de los que salió (huella_datos), para el caché de los modelos
    # (nudos/cache.py). La pone desde_datos; dataclasses.replace() la pierde, porque no sabe si
    # cambió algo que importa, y entonces la especificación no usa el caché.
    huella: str | None = field(default=None, init=False, compare=False, repr=False)

    @property
    def en_anillo(self) -> bool:
        """Si el nudo termina en un anillo: su último paso es el anterior enrollado."""
        return bool(self.pasos) and self.pasos[-1].anillo is not None


def huella_datos(datos) -> str | None:
    """La huella de los datos de una especificación tal como salen del YAML: la misma con los
    mismos datos, aunque el archivo cambie en comentarios o espacios, y otra con cualquier dato
    distinto, también con otro orden de las claves o el mismo número como texto. None si traen
    algo que no sale de un YAML, como un arreglo de numpy: esa especificación no usa el caché."""
    partes: list[str] = []

    def poner(x) -> bool:
        t = type(x)
        if x is None:
            partes.append("n")
        elif t is bool:
            partes.append("v" if x else "f")
        elif t is int:
            partes.append(f"i{x};")
        elif t is float:
            partes.append(f"r{x!r};")
        elif t is str:
            partes.append(f"s{len(x)}:{x}")
        elif t is dt.date or t is dt.datetime:
            partes.append(f"{'d' if t is dt.date else 't'}{x.isoformat()};")
        elif t is list or t is tuple:
            partes.append(f"{'l' if t is list else 'u'}{len(x)}:")
            return all(poner(v) for v in x)
        elif t is dict:
            partes.append(f"m{len(x)}:")
            return all(poner(k) and poner(v) for k, v in x.items())
        else:
            return False
        return True

    if not poner(datos):
        return None
    return hashlib.sha256("".join(partes).encode("utf-8", "surrogatepass")).hexdigest()


def cargar(slug_o_ruta: str | Path) -> Spec:
    """Carga una especificación por su slug o por la ruta del archivo."""
    ruta = Path(slug_o_ruta)
    if ruta.suffix not in (".yaml", ".yml"):
        ruta = SPECS / f"{slug_o_ruta}.yaml"
    if not ruta.exists():
        raise SpecError(f"no existe {ruta}")
    with open(ruta, encoding="utf-8") as f:
        datos = yaml.safe_load(f)
    spec = desde_datos(datos, origen=ruta.name)
    if spec.slug != ruta.stem:
        raise SpecError(f"{ruta.name}: el slug «{spec.slug}» no coincide con el nombre del archivo")
    return spec


def desde_datos(datos, origen: str = "especificación") -> Spec:
    def falla(msg: str) -> SpecError:
        return SpecError(f"{origen}: {msg}")

    huella = huella_datos(datos)   # antes de leerlos, por si algo los cambiara al leer
    if not isinstance(datos, dict):
        raise falla("el archivo debe ser un mapa YAML")
    sobran = set(datos) - _CAMPOS
    if sobran:
        raise falla(f"campos desconocidos: {', '.join(sorted(sobran))}")
    slug = _texto(datos, "slug", falla)
    if not _NOMBRE.match(slug):
        raise falla(f"slug «{slug}»: usa minúsculas, números y guiones")
    abok = datos.get("abok")
    if abok is not None and (not isinstance(abok, int) or isinstance(abok, bool)):
        raise falla("abok debe ser un número entero")
    anfitrion = _anfitrion(datos.get("anfitrion"), falla)
    cuerdas = _cuerdas(datos.get("cuerdas"), falla)
    if cuerdas and anfitrion is not None:
        # Se agrega con el primer nudo de varias cuerdas que se ate sobre un anfitrión.
        raise falla("por ahora, un nudo de varias cuerdas no lleva anfitrión")
    plantilla = _plantilla(datos.get("plantilla"), anfitrion, cuerdas, falla)
    if (plantilla is not None and anfitrion is not None
            and getattr(plantilla, "CAPAS_DEBAJO", 1) != anfitrion.capas):
        anfitrion = replace(anfitrion, capas=plantilla.CAPAS_DEBAJO)
    pasos = datos.get("pasos")
    if not isinstance(pasos, list) or not pasos:
        raise falla("falta la lista de pasos")
    segmentos = None
    if plantilla is None:
        if anfitrion is not None and anfitrion.tipo in _SOLO_CON_PLANTILLA:
            raise falla(f"el anfitrión {anfitrion.tipo} va con una plantilla, como "
                        f"{_SOLO_CON_PLANTILLA[anfitrion.tipo]}")
        segmentos = _segmentos(datos.get("segmentos"), anfitrion, falla)
        duenos: dict[str, tuple[int, int]] = {}
        barril = anfitrion is not None and anfitrion.tipo == "barril"
        hechos: list[Paso] = []
        for n, p in enumerate(pasos, 1):
            if isinstance(p, dict) and "anillo" in p:
                hechos.append(_paso_anillo(n, p, hechos, len(pasos), falla))
            else:
                hechos.append(_paso(n, p, segmentos, cuerdas, duenos, falla, barril))
        pasos = tuple(hechos)
    else:
        if "segmentos" in datos:
            raise falla("un nudo de plantilla no lleva «segmentos»: la plantilla calcula la cuerda")
        pasos = _pasos_plantilla(pasos, plantilla, falla)
    spec = Spec(
        slug=slug,
        nombre=_texto(datos, "nombre", falla),
        familia=_texto(datos, "familia", falla),
        abok=abok,
        encuadre=_encuadre(datos.get("encuadre"), falla),
        pasos=pasos,
        anfitrion=anfitrion,
        cuerdas=cuerdas,
        plantilla=plantilla,
        error=_error(datos.get("error"), pasos, plantilla, falla, segmentos, cuerdas,
                     anfitrion is not None and anfitrion.tipo == "barril"),
        terminado=_terminado(datos.get("terminado"), falla),
        otros_nombres=_lista_textos(datos, "otros_nombres", falla),
        usos=_texto_opcional(datos, "usos", falla),
        materiales=_texto_opcional(datos, "materiales", falla),
        verificacion=_lista_textos(datos, "verificacion", falla),
        precauciones=_lista_textos(datos, "precauciones", falla),
        alternativas=_alternativas(datos.get("alternativas"), falla),
        seguridad=_texto_opcional(datos, "seguridad", falla),
        filtros=_filtros(datos.get("filtros"), falla),
        estado=_estado(datos.get("estado"), falla),
        dos_firmes=_dos_firmes(datos.get("dos_firmes"), cuerdas, plantilla, falla),
        giro=_giro(datos.get("giro"), falla),
        video=_video(datos.get("video"), segmentos, plantilla, falla,
                     lambda lista, vf: _intermedias(lista, datos["pasos"], segmentos, cuerdas, plantilla, anfitrion, vf)),
    )
    if (plantilla is not None or anfitrion is not None or spec.en_anillo) and (
            spec.giro or any(p.numeros or p.flecha or len(p.resaltar or ()) > 2 for p in spec.pasos)):
        # Con el primer nudo que lo pida: habría que girar también el anfitrión.
        raise falla("por ahora, «giro», «numeros», «flecha» y «resaltar» con dos tramos van solo en un nudo "
                    "sin anfitrión, sin plantilla y sin anillo")
    if spec.en_anillo:
        _comprobar_anillo(spec, falla)
    if plantilla is not None:
        spec = _con_medidas(spec, plantilla.medidas(), falla)
    object.__setattr__(spec, "huella", huella)
    return spec


def _plantilla(datos, anfitrion: Anfitrion | None, cuerdas: tuple[Cuerda, ...], falla):
    if datos is None:
        return None

    def pf(msg: str) -> SpecError:
        return falla(f"plantilla: {msg}")

    if not isinstance(datos, dict):
        raise pf("debe ser un mapa con «tipo» y las medidas de la plantilla")
    clase = TIPOS_PLANTILLA.get(datos.get("tipo"))
    if clase is None:
        raise pf(f"«tipo» es uno de: {', '.join(TIPOS_PLANTILLA)}")
    plantilla = clase.leer(datos, pf)
    if clase.ANFITRION is None:
        # Una plantilla sin anfitrión, como el adujado y el puño de mono.
        if anfitrion is not None:
            raise pf(f"la plantilla {clase.tipo} va sin anfitrión, libre sobre la mesa: no lleva «anfitrion»")
    elif anfitrion is None or anfitrion.tipo != clase.ANFITRION:
        raise pf(f"la plantilla {clase.tipo} va sobre el anfitrión {clase.ANFITRION}")
    palos = getattr(clase, "PALOS", None)
    if palos is not None and anfitrion.cantidad != palos:
        raise pf(f"la plantilla {clase.tipo} va sobre {palos} palos; el anfitrión tiene "
                 f"{anfitrion.cantidad}")
    if cuerdas:
        raise pf("por ahora, un nudo de plantilla es de una sola cuerda")
    if hasattr(plantilla, "comprobar"):
        plantilla.comprobar(anfitrion, pf)
    return plantilla


def _pasos_plantilla(datos: list, plantilla, falla) -> tuple[Paso, ...]:
    """Cada paso dice `hasta` dónde llega; tienen que avanzar por la cuerda y el último
    llega al final. Los puntos y la secuencia los calcula la plantilla."""
    hitos = plantilla.hitos()
    pasos: list[Paso] = []
    for n, p in enumerate(datos, 1):
        def pf(msg: str) -> SpecError:
            return falla(f"paso {n}: {msg}")
        if not isinstance(p, dict):
            raise pf("debe ser un mapa")
        ajenos = sorted(set(p) & {"trazado", "secuencia", "resaltar"})
        if ajenos:
            raise pf(f"en un nudo de plantilla, el paso no lleva «{ajenos[0]}»: la plantilla "
                     "lo calcula desde «hasta»")
        sobran = set(p) - _CAMPOS_PASO_PLANTILLA
        if sobran:
            raise pf(f"campos desconocidos: {', '.join(sorted(sobran))}")
        hasta = p.get("hasta")
        if not isinstance(hasta, str) or hasta not in hitos:
            raise pf(f"«hasta» es uno de: {', '.join(hitos)}")
        if pasos and hitos[hasta] <= hitos[pasos[-1].hasta]:
            raise pf(f"«hasta: {hasta}» no avanza; el paso {n - 1} ya llega a {pasos[-1].hasta}")
        pasos.append(Paso(n=n, titulo=_texto(p, "titulo", pf), texto=_texto(p, "texto", pf),
                          puntos=np.empty((0, 2)), secuencia=(), resaltar=None, hasta=hasta,
                          voz=_voz(p, "voz", pf)))
    final = max(hitos, key=hitos.get)
    if hitos[pasos[-1].hasta] != hitos[final]:
        raise falla(f"paso {len(pasos)}: el último paso llega a «{final}», el final de la cuerda")
    return tuple(pasos)


def _con_medidas(spec: Spec, medidas: dict[str, str], falla) -> Spec:
    """Reemplaza {vueltas} y las demás medidas de la plantilla en todo el texto, en letras."""
    def poner(texto: str | None) -> str | None:
        if texto is None:
            return None

        def una(m: re.Match) -> str:
            if m.group(1) not in medidas:
                raise falla(f"«{m.group(0)}» no es una medida de la plantilla; puede ser "
                            + " o ".join(f"{{{k}}}" for k in medidas))
            return medidas[m.group(1)]
        return _MEDIDA.sub(una, texto)

    error = spec.error
    if error is not None:
        error = replace(error, titulo=poner(error.titulo), texto=poner(error.texto), voz=poner(error.voz),
                        falla=poner(error.falla),
                        otros=tuple(replace(o, titulo=poner(o.titulo), texto=poner(o.texto), voz=poner(o.voz),
                                            falla=poner(o.falla)) for o in error.otros))
    v = spec.video
    video = replace(
        v, apertura=poner(v.apertura), materiales=poner(v.materiales), seguridad=poner(v.seguridad),
        cierre=poner(v.cierre),
        verificacion=tuple(replace(r, voz=poner(r.voz), etiqueta=poner(r.etiqueta)) for r in v.verificacion),
        aplicacion=(None if v.aplicacion is None else
                    replace(v.aplicacion, titulo=poner(v.aplicacion.titulo), voz=poner(v.aplicacion.voz),
                            ideas=tuple(replace(i, dice=poner(i.dice)) for i in v.aplicacion.ideas))),
        reel=replace(v.reel, gancho=poner(v.reel.gancho), cierre=poner(v.reel.cierre)))
    return replace(
        spec,
        pasos=tuple(replace(p, titulo=poner(p.titulo), texto=poner(p.texto), voz=poner(p.voz))
                    for p in spec.pasos),
        video=video,
        error=error,
        usos=poner(spec.usos),
        materiales=poner(spec.materiales),
        verificacion=tuple(map(poner, spec.verificacion)),
        precauciones=tuple(map(poner, spec.precauciones)),
        alternativas=tuple(replace(a, cuando=poner(a.cuando)) for a in spec.alternativas),
        seguridad=poner(spec.seguridad),
    )


def _alternativas(datos, falla) -> tuple[Alternativa, ...]:
    if datos is None:
        return ()
    if not isinstance(datos, list) or not datos:
        raise falla("«alternativas» es una lista de otros nudos, cada uno con «nudo» y «cuando»")
    out = []
    for i, a in enumerate(datos, 1):
        def af(msg: str) -> SpecError:
            return falla(f"alternativa {i}: {msg}")
        if not isinstance(a, dict):
            raise af("debe ser un mapa con «nudo» y «cuando»")
        sobran = set(a) - _CAMPOS_ALTERNATIVA
        if sobran:
            raise af(f"campos desconocidos: {', '.join(sorted(sobran))}")
        out.append(Alternativa(_texto(a, "nudo", af), " ".join(_texto(a, "cuando", af).split())))
    return tuple(out)


def _filtros(datos, falla) -> tuple[Filtro, ...]:
    if datos is None:
        return ()
    if not isinstance(datos, list):
        raise falla("«filtros» es una lista")
    out = []
    for i, f in enumerate(datos, 1):
        def ff(msg: str) -> SpecError:
            return falla(f"filtro {i}: {msg}")
        if not isinstance(f, dict):
            raise ff("debe ser un mapa")
        sobran = set(f) - _CAMPOS_FILTRO
        if sobran:
            raise ff(f"campos desconocidos: {', '.join(sorted(sobran))}")
        n = f.get("filtro")
        if n != 1 or isinstance(n, bool):
            raise ff("«filtro» es 1: Gabriel ata cada paso con cuerda real")
        fecha = f.get("fecha")
        if not isinstance(fecha, dt.date) or isinstance(fecha, dt.datetime):
            raise ff("«fecha» va como AAAA-MM-DD")
        if f.get("resultado") not in RESULTADOS:
            raise ff(f"«resultado» es {' o '.join(RESULTADOS)}")
        ficha = f.get("ficha")
        if ficha is not None and (not isinstance(ficha, str) or not re.fullmatch(r"[0-9a-f]{7,40}", ficha)):
            raise ff("«ficha» es el commit de la ficha que se probó, por ejemplo e1dbffd")
        out.append(Filtro(n, fecha, f["resultado"], ficha))
    return tuple(out)


def _estado(datos, falla) -> str:
    if datos is None:
        return "borrador"
    if datos not in ESTADOS:
        raise falla(f"«estado» es {', '.join(ESTADOS[:-1])} o {ESTADOS[-1]}")
    return datos


def _dos_firmes(datos, cuerdas: tuple[Cuerda, ...], plantilla, falla) -> bool:
    if datos is None:
        return False
    if not isinstance(datos, bool):
        raise falla("«dos_firmes» es true o false")
    if datos and cuerdas:
        raise falla("con varias cuerdas, «dos_firmes» va en la cuerda que termina en otro "
                    "firme, dentro de «cuerdas»")
    if datos and plantilla is not None:
        raise falla("«dos_firmes» no va en un nudo de plantilla: la plantilla dice qué "
                    "nombres lleva cada paso")
    return datos


def _texto_opcional(datos: dict, clave: str, falla) -> str | None:
    if datos.get(clave) is None:
        return None
    return _texto(datos, clave, falla)


def _lista_textos(datos: dict, clave: str, falla) -> tuple[str, ...]:
    valor = datos.get(clave)
    if valor is None:
        return ()
    if (not isinstance(valor, list) or not valor
            or not all(isinstance(v, str) and v.strip() for v in valor)):
        raise falla(f"«{clave}» es una lista de textos")
    return tuple(" ".join(v.split()) for v in valor)


def _error(datos, pasos: tuple[Paso, ...], plantilla, falla, segmentos=None, cuerdas=(),
           barril: bool = False) -> Error | None:
    if datos is None:
        return None

    def ef(msg: str) -> SpecError:
        return falla(f"error: {msg}")

    if not isinstance(datos, dict):
        raise ef("debe ser un mapa")
    sobran = set(datos) - _CAMPOS_ERROR
    if sobran:
        raise ef(f"campos desconocidos: {', '.join(sorted(sobran))}")
    n = datos.get("paso")
    if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n <= len(pasos):
        raise ef(f"«paso» es el número del paso que se muestra con el error, de 1 a {len(pasos)}")
    variante = None
    etiquetas: tuple[str, ...] = ()
    if plantilla is None:
        if "variante" in datos:
            raise ef("«variante» es el error de un nudo de plantilla; aquí los cruces al revés "
                     "van en «invierte»")
        invierte = datos.get("invierte")
        if not isinstance(invierte, list) or not invierte:
            raise ef("«invierte» es la lista de cruces que quedan al revés, por ejemplo [1]")
        etiquetas = tuple(str(e) for e in invierte)
        if len(set(etiquetas)) != len(etiquetas):
            raise ef("un cruce aparece dos veces en «invierte»")
        del_paso = {t[:-1] for t in pasos[n - 1].secuencia}
        faltan = [e for e in etiquetas if e not in del_paso]
        if faltan:
            raise ef(f"el paso {n} no tiene el cruce {', '.join(faltan)}")
    else:
        if "invierte" in datos:
            raise ef("en un nudo de plantilla, el error es una «variante» del método, no "
                     "cruces al revés")
        variante = datos.get("variante")
        if not plantilla.VARIANTES:
            raise ef(f"con estas medidas, la plantilla {plantilla.tipo} no sabe construir "
                     "ningún error común")
        if not isinstance(variante, str) or variante not in plantilla.VARIANTES:
            raise ef(f"«variante» es una de: {', '.join(plantilla.VARIANTES)}")
        desde, hitos = plantilla.VARIANTES[variante], plantilla.hitos()
        if hitos[pasos[n - 1].hasta] < hitos[desde]:
            raise ef(f"la variante {variante} se ve desde «{desde}», y el paso {n} llega "
                     f"solo a {pasos[n - 1].hasta}")
    return Error(
        paso=n,
        invierte=etiquetas,
        titulo=_texto(datos, "titulo", ef),
        texto=_texto(datos, "texto", ef),
        encuadre=_encuadre(datos.get("encuadre"), ef),
        variante=variante,
        otros=_otros_errores(datos.get("otros"), ef, plantilla),
        voz=_voz(datos, "voz", ef),
        falla=_voz(datos, "falla", ef),
        uso=_uno_de(datos, "uso", USOS, ef),
        terminado=_terminado_error(datos.get("terminado"), n, pasos, plantilla, segmentos, cuerdas, barril, ef),
    )


def _terminado_error(datos, n: int, pasos, plantilla, segmentos, cuerdas, barril: bool, falla) -> tuple:
    """Los pasos que siguen al del error, con el error (`error.terminado`, v1.16): una lista con todos,
    cada uno con su `paso`, su `trazado` y su `secuencia`, y el título y el texto del paso bien hecho. Una
    etiqueta que ya está en el paso del error conserva su encima o debajo."""
    if datos is None:
        return ()
    if plantilla is not None:
        raise falla("en un nudo de plantilla, «terminado» lo da la variante")
    quedan = list(range(n + 1, len(pasos) + 1))
    if not isinstance(datos, list) or any(not isinstance(p, dict) for p in datos):
        raise falla("«terminado» es una lista con los pasos que siguen al del error")
    if [p.get("paso") for p in datos] != quedan:
        raise falla(f"«terminado» lleva los pasos que siguen al del error: {', '.join(map(str, quedan)) or 'ninguno'}")
    out = []
    for p in datos:
        sobran = set(p) - _CAMPOS_TERMINADO_ERROR
        if sobran:
            raise falla(f"terminado: campos desconocidos: {', '.join(sorted(sobran))}")
        bien = pasos[p["paso"] - 1]
        out.append(_paso(p["paso"], {**{k: v for k, v in p.items() if k != "paso"}, "titulo": bien.titulo,
                                      "texto": bien.texto}, segmentos, cuerdas, {}, falla, barril))
    return tuple(out)


def _uno_de(datos: dict, clave: str, valores: tuple[str, ...], falla) -> str | None:
    """Un campo opcional que es uno de `valores` (T21e: `uso` y `cambio`)."""
    v = datos.get(clave)
    if v is None:
        return None
    if not isinstance(v, str) or v not in valores:
        raise falla(f"«{clave}» es uno de: {', '.join(valores)}")
    return v


def _otros_errores(datos, falla, plantilla=None) -> tuple[OtroError, ...]:
    if datos is None:
        return ()
    if not isinstance(datos, list) or not datos:
        raise falla("«otros» es una lista de errores sin imagen, cada uno con «titulo» y «texto»")
    out = []
    for i, o in enumerate(datos, 1):
        def of(msg: str) -> SpecError:
            return falla(f"otro error {i}: {msg}")
        if not isinstance(o, dict):
            raise of("debe ser un mapa con «titulo» y «texto»")
        sobran = set(o) - _CAMPOS_OTRO_ERROR
        if sobran:
            raise of(f"campos desconocidos: {', '.join(sorted(sobran))}")
        variantes = tuple(getattr(plantilla, "VARIANTES", None) or ())
        if o.get("variante") is not None and not variantes:
            raise of("«variante» es el error de un nudo de plantilla que sabe construirlo")
        out.append(OtroError(_texto(o, "titulo", of), _texto(o, "texto", of), _voz(o, "voz", of),
                             _voz(o, "falla", of), _uno_de(o, "uso", USOS, of),
                             _uno_de(o, "cambio", CAMBIOS, of), _uno_de(o, "variante", variantes, of)))
    return tuple(out)


def _voz(datos: dict, clave: str, falla) -> str | None:
    """Un texto opcional de lo que dice la voz, en una sola línea."""
    if datos.get(clave) is None:
        return None
    return " ".join(_texto(datos, clave, falla).split())


def _intermedias(lista, pasos: list, segmentos: dict | None, cuerdas, plantilla, anfitrion, falla
                 ) -> tuple[Intermedia, ...]:
    """`video.intermedias` (formato v2.1): por cada una, el paso al que se llega por ella, con su trazado. La
    secuencia y lo resaltado son los del paso: entre la intermedia y él no cambia ningún cruce."""
    if lista is None:
        return ()
    if plantilla is not None or cuerdas:
        raise falla("«intermedias» es, por ahora, de los nudos de una cuerda que no son de plantilla")
    if not isinstance(lista, list) or not lista:
        raise falla("«intermedias» es una lista de posiciones, cada una con «paso» y «trazado»")
    out: list[Intermedia] = []
    for i, x in enumerate(lista, 1):
        def f(msg: str, i=i) -> SpecError:
            return falla(f"intermedia {i}: {msg}")
        if not isinstance(x, dict) or set(x) != _CAMPOS_INTERMEDIA:
            raise f("es un mapa con «paso» y «trazado», y nada más")
        n = x["paso"]
        if not isinstance(n, int) or isinstance(n, bool) or not 2 <= n <= len(pasos):
            raise f(f"«paso» es el paso al que se llega por ella, de 2 a {len(pasos)}")
        if any(y.paso == n for y in out):
            raise f(f"el paso {n} ya tiene una; por ahora va una sola por paso")
        if "trazado" not in pasos[n - 1]:
            raise f(f"el paso {n} no lleva trazado")
        if x["trazado"] == pasos[n - 1]["trazado"]:
            raise f(f"su trazado es el mismo del paso {n}")
        barril = anfitrion is not None and anfitrion.tipo == "barril"
        # Los números y la flecha (v2.2) son de la imagen del paso y señalan puntos de su trazado.
        como = {k: v for k, v in pasos[n - 1].items() if k not in ("numeros", "flecha")}
        out.append(Intermedia(n, _paso(n, {**como, "trazado": x["trazado"]}, segmentos, cuerdas, {}, f, barril)))
    return tuple(out)


def _video(datos, segmentos: dict | None, plantilla, falla, intermedias=lambda lista, vf: ()) -> Video:
    """El bloque `video` (formato v1.14). `mira` se comprueba contra los segmentos del nudo o,
    en un nudo de plantilla, contra sus hitos. `intermedias` lee las posiciones intermedias."""
    if datos is None:
        return Video()

    def vf(msg: str) -> SpecError:
        return falla(f"video: {msg}")

    if not isinstance(datos, dict):
        raise vf("debe ser un mapa")
    sobran = set(datos) - _CAMPOS_VIDEO
    if sobran:
        raise vf(f"campos desconocidos: {', '.join(sorted(sobran))}")
    revisa = datos.get("verificacion")
    if revisa is not None and (not isinstance(revisa, list) or not revisa):
        raise vf("«verificacion» es la lista de lo que se revisa, cada cosa con «voz»")
    lista = []
    for i, r in enumerate(revisa or [], 1):
        def rf(msg: str, i=i) -> SpecError:
            return vf(f"verificacion {i}: {msg}")
        if not isinstance(r, dict):
            raise rf("debe ser un mapa con «voz» y, si hace falta, «mira», «lado» y «etiqueta»")
        sobran = set(r) - _CAMPOS_REVISA
        if sobran:
            raise rf(f"campos desconocidos: {', '.join(sorted(sobran))}")
        lado = r.get("lado", "delante")
        if lado not in LADOS:
            raise rf(f"«lado» es uno de: {', '.join(LADOS)}")
        mira = r.get("mira")
        if mira is not None:
            _mira(mira, segmentos, plantilla, rf)
        lista.append(Revisa(voz=" ".join(_texto(r, "voz", rf).split()), mira=mira, lado=lado,
                            etiqueta=_voz(r, "etiqueta", rf)))
    aplicacion = datos.get("aplicacion")
    if aplicacion is not None:
        def af(msg: str) -> SpecError:
            return vf(f"aplicacion: {msg}")
        if not isinstance(aplicacion, dict):
            raise af("debe ser un mapa con «escena», «titulo» y «voz»")
        sobran = set(aplicacion) - _CAMPOS_APLICACION
        if sobran:
            raise af(f"campos desconocidos: {', '.join(sorted(sobran))}")
        escena = _texto(aplicacion, "escena", af)
        if not _NOMBRE.match(escena):
            raise af(f"escena «{escena}»: usa minúsculas, números y guiones")
        voz, ideas = _voz_aplicacion(aplicacion, af)
        aplicacion = Aplicacion(escena=escena, titulo=_texto(aplicacion, "titulo", af), voz=voz, ideas=ideas)
    reel = datos.get("reel")
    if reel is not None:
        if not isinstance(reel, dict):
            raise vf("«reel» es un mapa con «gancho» y «cierre»")
        sobran = set(reel) - _CAMPOS_REEL
        if sobran:
            raise vf(f"reel: campos desconocidos: {', '.join(sorted(sobran))}")
        reel = Reel(gancho=_voz(reel, "gancho", vf), cierre=_voz(reel, "cierre", vf))
    return Video(apertura=_voz(datos, "apertura", vf), materiales=_voz(datos, "materiales", vf),
                 verificacion=tuple(lista), aplicacion=aplicacion, seguridad=_voz(datos, "seguridad", vf),
                 cierre=_voz(datos, "cierre", vf), reel=reel or Reel(),
                 intermedias=intermedias(datos.get("intermedias"), vf))


def _voz_aplicacion(datos: dict, falla) -> tuple[str, tuple[Idea, ...]]:
    """Lo que dice la voz en «En la práctica»: un texto o, desde el formato v1.16, la lista de sus
    ideas, cada una con `idea` y `dice`, en el orden de IDEAS y sin repetir ninguna. Da el texto entero
    y las ideas."""
    if not isinstance(datos.get("voz"), list):
        return " ".join(_texto(datos, "voz", falla).split()), ()
    ideas: list[Idea] = []
    for i, x in enumerate(datos["voz"], 1):
        def f(msg: str, i=i) -> SpecError:
            return falla(f"voz {i}: {msg}")
        if not isinstance(x, dict) or set(x) != {"idea", "dice"}:
            raise f("cada idea es un mapa con «idea» y «dice»")
        if x["idea"] not in IDEAS:
            raise f(f"«idea» es una de: {', '.join(IDEAS)}")
        if ideas and IDEAS.index(x["idea"]) <= IDEAS.index(ideas[-1].idea):
            raise f(f"las ideas van en este orden y sin repetir: {', '.join(IDEAS)}")
        ideas.append(Idea(x["idea"], " ".join(_texto(x, "dice", f).split())))
    if not ideas:
        raise falla("«voz» es un texto o la lista de sus ideas")
    return " ".join(i.dice for i in ideas), tuple(ideas)


def _mira(ref, segmentos: dict | None, plantilla, falla) -> None:
    """Que `mira` nombre algo del nudo: un segmento o uno de sus puntos, o un hito de la plantilla."""
    if plantilla is not None:
        hitos = plantilla.hitos()
        if ref not in hitos:
            raise falla(f"«mira» es un hito de la plantilla: {', '.join(hitos)}")
        return
    nombre, sel = _ref(ref, falla)
    if nombre not in (segmentos or {}):
        raise falla(f"«mira»: el segmento «{nombre}» no existe")
    if isinstance(sel, int) and not -len(segmentos[nombre].puntos) <= sel < len(segmentos[nombre].puntos):
        raise falla(f"«mira»: el segmento {nombre} no tiene el punto {sel}")


def _terminado(datos, falla) -> Terminado:
    if datos is None:
        return Terminado()
    if not isinstance(datos, dict):
        raise falla("terminado: debe ser un mapa")
    sobran = set(datos) - _CAMPOS_TERMINADO
    if sobran:
        raise falla(f"terminado: campos desconocidos: {', '.join(sorted(sobran))}")
    apretar = datos.get("apretar", True)
    if not isinstance(apretar, bool):
        raise falla("terminado: «apretar» es true o false")
    return Terminado(encuadre=_encuadre(datos.get("encuadre"), lambda m: falla(f"terminado: {m}")),
                     apretar=apretar)


def _texto(datos: dict, clave: str, falla) -> str:
    valor = datos.get(clave)
    if not isinstance(valor, str) or not valor.strip():
        raise falla(f"falta «{clave}»")
    return valor.strip()


def _anfitrion(datos, falla) -> Anfitrion | None:
    if datos is None:
        return None

    def af(msg: str) -> SpecError:
        return falla(f"anfitrion: {msg}")

    if not isinstance(datos, dict):
        raise af("debe ser un mapa")
    tipo = datos.get("tipo")
    if tipo not in TIPOS_ANFITRION:
        raise af(f"«tipo» es uno de: {', '.join(TIPOS_ANFITRION)}")
    sobran = set(datos) - {"tipo", *_MEDIDAS_ANFITRION[tipo]}
    if sobran:
        raise af(f"campos desconocidos: {', '.join(sorted(sobran))}")
    numeros = {}
    for clave in _MEDIDAS_ANFITRION[tipo]:
        v = datos.get(clave)
        if clave == "cantidad":
            if not isinstance(v, int) or isinstance(v, bool) or v not in CANTIDAD_PALOS:
                raise af("«cantidad» es cuántos palos van uno junto al otro: "
                         + " o ".join(map(str, CANTIDAD_PALOS)))
            numeros[clave] = v
            continue
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            raise af(f"falta «{clave}», en diámetros de cuerda")
        numeros[clave] = float(v)
    if "radio" in numeros and numeros["radio"] < 0.5:
        raise af(f"el radio {_DEL_ANFITRION[tipo]} es de al menos medio diámetro de cuerda")
    if tipo == "poste" and numeros["desde"] >= numeros["hasta"]:
        raise af("«desde» va antes que «hasta»")
    if tipo in ("cruz", "palos") and numeros["largo"] <= 2 * numeros["radio"]:
        raise af("«largo» es el largo de cada palo; tiene que ser mayor que su grosor")
    if tipo == "cabo" and not RADIO_CABO[0] <= numeros["radio"] <= RADIO_CABO[1]:
        raise af(f"el radio del cabo va de {RADIO_CABO[0]:g} a {RADIO_CABO[1]:g} diámetros de cordel")
    if tipo == "cabo" and numeros["largo"] <= 2 * numeros["radio"]:
        raise af("«largo» es el largo del cabo desde la punta; tiene que ser mayor que su grosor")
    if tipo == "tablon":
        for clave in ("ancho", "grueso"):
            if numeros[clave] < GROSOR_TABLON:
                raise af(f"«{clave}» {_DEL_ANFITRION[tipo]} es de al menos {GROSOR_TABLON:g} "
                         "diámetros de cuerda")
        if numeros["largo"] <= numeros["grueso"]:
            raise af("«largo» es lo que se ve del tablón desde la punta; tiene que ser mayor que "
                     "su grueso")
    if tipo == "cornamusa" and numeros["largo"] < LARGO_MIN_CORNAMUSA:
        raise af(f"«largo» es el de la cornamusa, de punta a punta; es de al menos "
                 f"{LARGO_MIN_CORNAMUSA:g}, para que bajo cada cuerno quepa la cuerda")
    if tipo == "barril":
        if not RADIO_BARRIL[0] <= numeros["radio"] <= RADIO_BARRIL[1]:
            raise af(f"el radio del barril va de {RADIO_BARRIL[0]:g} a {RADIO_BARRIL[1]:g} "
                     "diámetros de cuerda")
        if numeros["alto"] < ALTO_MIN_BARRIL:
            raise af(f"«alto» es el alto del barril; es de al menos {ALTO_MIN_BARRIL:g} "
                     "diámetros de cuerda")
    if tipo in EN_LA_MESA and numeros["alto"] <= 1:
        raise af(f"«alto» es el alto {_DEL_ANFITRION[tipo]} desde la mesa; tiene que ser mayor "
                 "que 1, el grosor de la cuerda que le da la vuelta")
    return Anfitrion(tipo, **numeros)


def _cuerdas(datos, falla) -> tuple[Cuerda, ...]:
    if datos is None:
        return ()
    if not isinstance(datos, list) or len(datos) < 2:
        raise falla("«cuerdas» es la lista de las cuerdas de un nudo de dos o más; un nudo "
                    "de una sola cuerda no lo lleva")
    out: list[Cuerda] = []
    for i, c in enumerate(datos, 1):
        def cf(msg: str) -> SpecError:
            return falla(f"cuerda {i}: {msg}")
        if not isinstance(c, dict):
            raise cf("debe ser un mapa con nombre, grosor y color")
        sobran = set(c) - _CAMPOS_CUERDA
        if sobran:
            raise cf(f"campos desconocidos: {', '.join(sorted(sobran))}")
        nombre = c.get("nombre")
        if not isinstance(nombre, str) or not _NOMBRE.match(nombre):
            raise cf("«nombre» usa minúsculas, números y guiones, como gruesa")
        if any(o.nombre == nombre for o in out):
            raise cf(f"ya hay una cuerda que se llama {nombre}")
        grosor = c.get("grosor")
        if not isinstance(grosor, (int, float)) or isinstance(grosor, bool) or grosor <= 0:
            raise cf("«grosor» es el diámetro de la cuerda: 1 es la de siempre, 1.5 una más gruesa")
        color = c.get("color")
        if color not in COLORES:
            raise cf(f"«color» es uno de: {', '.join(COLORES)}")
        if any(o.color == color for o in out):
            raise cf(f"la cuerda {nombre} tiene el mismo color que otra; cada cuerda lleva el suyo")
        dos_firmes = c.get("dos_firmes", False)
        if not isinstance(dos_firmes, bool):
            raise cf("«dos_firmes» es true o false")
        out.append(Cuerda(nombre, float(grosor), color, dos_firmes))
    return tuple(out)


def _segmentos(datos, anfitrion: Anfitrion | None, falla) -> dict[str, Segmento]:
    if not isinstance(datos, dict) or not datos:
        raise falla("falta el mapa de segmentos")
    out = {}
    for nombre, puntos in datos.items():
        if not isinstance(nombre, str) or not _NOMBRE.match(nombre):
            raise falla(f"segmento «{nombre}»: usa minúsculas, números y guiones")
        sobre = isinstance(puntos, dict)
        tapa = False
        barril = anfitrion is not None and anfitrion.tipo == "barril"
        if sobre:
            clave = CLAVE_SOBRE.get(anfitrion.tipo, "poste") if anfitrion is not None else "poste"
            if barril and set(puntos) == {CLAVE_TAPA}:
                clave, tapa = CLAVE_TAPA, True
            elif barril and set(puntos) != {clave}:
                raise falla(f"segmento {nombre}: un segmento sobre el barril se escribe "
                            "{barril: [[ángulo, altura], ...]} por el costado o {tapa: [[x, y], ...]} "
                            "por la tapa")
            elif set(puntos) != {clave}:
                raise falla(f"segmento {nombre}: un segmento sobre el anfitrión se escribe "
                            f"{{{clave}: [[x, ángulo], ...]}}")
            if anfitrion is None:
                raise falla(f"segmento {nombre}: va sobre el poste y la especificación no "
                            "declara «anfitrion»")
            if anfitrion.en_la_mesa:
                raise falla(f"segmento {nombre}: va sobre el poste, y con el anfitrión "
                            f"{anfitrion.tipo} todo el nudo va sobre la mesa, como [x, y]")
            puntos = puntos[clave]
        try:
            arr = np.asarray(puntos, dtype=float)
        except (TypeError, ValueError):
            arr = None
        if arr is None or arr.ndim != 2 or arr.shape[1] != 2 or len(arr) == 0:
            forma = ("[x, y]" if tapa or not sobre else "[ángulo, altura]" if barril
                     else "[x, ángulo]")
            raise falla(f"segmento {nombre}: los puntos deben ser pares {forma}")
        if anfitrion is not None and anfitrion.tipo == "cornamusa":
            _sobre_la_cornamusa(nombre, arr, sobre, anfitrion, falla)
        if barril and sobre:
            _sobre_el_barril(nombre, arr, tapa, anfitrion, falla)
        out[nombre] = Segmento(arr, sobre, tapa)
    return out


def _sobre_la_cornamusa(nombre: str, arr: np.ndarray, sobre: bool, a: Anfitrion, falla) -> None:
    """Sobre la cornamusa, la cuerda no puede pasar por el pie: ni sobre la mesa ni rodeando
    la barra por debajo, donde está el pie."""
    recto = PIE_CORNAMUSA / 2 - a.radio
    if sobre:
        # Por debajo de la barra, entre los dos cuernos, está el pie.
        abajo = np.cos(np.radians(arr[:, 1])) < -0.5
        dentro = abajo & (np.abs(arr[:, 0]) < PIE_CORNAMUSA / 2)
        if dentro.any():
            x, ang = arr[int(np.argmax(dentro))]
            raise falla(f"segmento {nombre}: ({x:g}, {ang:g}) pasa por debajo de la barra donde "
                        "está el pie de la cornamusa; la cuerda rodea la barra solo bajo los cuernos")
        return
    # El pie, visto desde arriba: un rectángulo con las puntas redondeadas, del ancho de la barra.
    d = np.hypot(np.maximum(np.abs(arr[:, 0]) - recto, 0), arr[:, 1])
    dentro = d < a.radio
    if dentro.any():
        x, y = arr[int(np.argmax(dentro))]
        raise falla(f"segmento {nombre}: ({x:g}, {y:g}) está dentro del pie de la cornamusa; "
                    "la cuerda pasa por debajo de los cuernos, alrededor del pie")


def _sobre_el_barril(nombre: str, arr: np.ndarray, tapa: bool, a: Anfitrion, falla) -> None:
    """Sobre el barril, la cuerda va por el costado entre los dos bordes redondeados, y por la
    tapa dentro de su parte plana: al pasar de una cara a otra, rodea el borde sola."""
    if tapa:
        plano = a.radio - CANTO_BARRIL
        fuera = np.hypot(arr[:, 0], arr[:, 1]) > plano + 1e-9
        if fuera.any():
            x, y = arr[int(np.argmax(fuera))]
            raise falla(f"segmento {nombre}: ({x:g}, {y:g}) está fuera de la parte plana de la tapa, "
                        f"que llega a {plano:g} del centro; el borde lo rodea la cuerda sola")
        return
    bajo, alto = BASE_BARRIL + CANTO_BARRIL, BASE_BARRIL + a.alto - CANTO_BARRIL
    fuera = (arr[:, 1] < bajo - 1e-9) | (arr[:, 1] > alto + 1e-9)
    if fuera.any():
        ang, z = arr[int(np.argmax(fuera))]
        raise falla(f"segmento {nombre}: [{ang:g}, {z:g}] va fuera del costado del barril; la altura "
                    f"va de {bajo:g} a {alto:g}, entre los bordes redondeados")


def _encuadre(datos, falla) -> Encuadre | None:
    if datos is None:
        return None
    try:
        x, y = datos["x"], datos["y"]
        x = (float(x[0]), float(x[1]))
        y = (float(y[0]), float(y[1]))
    except (TypeError, KeyError, IndexError, ValueError):
        raise falla("encuadre lleva x: [mín, máx] e y: [mín, máx]") from None
    if x[0] >= x[1] or y[0] >= y[1]:
        raise falla("en el encuadre, el mínimo va antes que el máximo")
    return Encuadre(x, y)


def _giro(datos, falla) -> int:
    if datos is None:
        return 0
    if isinstance(datos, bool) or datos not in GIROS:
        raise falla(f"giro es uno de: {', '.join(map(str, GIROS))}")
    return int(datos)


def _numeros(datos, partes, segmentos, pf) -> tuple[tuple[int, int], ...]:
    """Los números que van encima de la imagen del paso, cada uno con el punto de control donde va. Un mismo
    número puede ir en varios puntos: una vuelta a cada lado de los tramos."""
    if datos is None:
        return ()
    if not isinstance(datos, list) or not datos:
        raise pf("«numeros» es una lista, y cada uno lleva «numero» y «en»")
    out: list[tuple[int, int]] = []
    vistos: set[int] = set()
    for x in datos:
        if not isinstance(x, dict) or set(x) != _CAMPOS_NUMERO:
            raise pf("cada uno de «numeros» lleva «numero» y «en», y nada más")
        k, en = x["numero"], x["en"]
        if not isinstance(k, int) or isinstance(k, bool) or not 1 <= k <= 9:
            raise pf("en numeros, «numero» es un entero de 1 a 9")
        if k in vistos:
            raise pf(f"en numeros, el {k} aparece dos veces; sus puntos van juntos en «en»")
        vistos.add(k)
        if not isinstance(en, list) or not en:
            raise pf(f"en numeros, «en» del {k} es una lista de puntos, como [vuelta[3]]")
        out += [(k, _punto(ref, partes, segmentos, None, pf, "numeros")) for ref in en]
    if len({p for _, p in out}) != len(out):
        raise pf("en numeros, un mismo punto lleva dos números")
    return tuple(out)


def _flecha(datos, partes, segmentos, pf) -> Flecha | None:
    if datos is None:
        return None
    if not isinstance(datos, dict) or set(datos) != _CAMPOS_FLECHA:
        raise pf("flecha lleva «alrededor» y «hacia»")
    if datos["hacia"] not in HACIA:
        raise pf(f"en flecha, «hacia» es uno de: {', '.join(HACIA)}")
    return Flecha(_punto(datos["alrededor"], partes, segmentos, None, pf, "flecha"), datos["hacia"])


def _paso(n: int, datos, segmentos: dict[str, Segmento], cuerdas: tuple[Cuerda, ...],
          duenos: dict[str, tuple[int, int]], falla, barril: bool = False) -> Paso:
    """`duenos` guarda, de un paso al siguiente, en qué cuerda y en qué paso apareció por
    primera vez cada segmento: un segmento es un tramo de una cuerda y no cambia de cuerda.
    `barril` dice si el anfitrión es el barril, donde los grados van primero: [ángulo, altura]."""
    def pf(msg: str) -> SpecError:
        return falla(f"paso {n}: {msg}")

    if not isinstance(datos, dict):
        raise pf("debe ser un mapa")
    sobran = set(datos) - _CAMPOS_PASO
    if sobran:
        raise pf(f"campos desconocidos: {', '.join(sorted(sobran))}")
    nombres = [c.nombre for c in cuerdas]
    trazado = _por_cuerda(datos.get("trazado"), "trazado", nombres, pf)

    # (segmento, índices de sus puntos, índice de la cuerda), en el orden de la cuerda.
    partes: list[tuple[str, list[int], int]] = []
    for k, lista in enumerate(trazado):
        de = f" de la cuerda {nombres[k]}" if cuerdas else ""
        if not isinstance(lista, list) or not lista:
            raise pf(f"falta el trazado{de}")
        antes = len(partes)
        for ref in lista:
            nombre, sel = _ref(ref, pf)
            if nombre not in segmentos:
                raise pf(f"el segmento «{nombre}» no existe")
            if isinstance(sel, int):
                raise pf(f"«{ref}»: en el trazado va un segmento o un tramo [a:b], no un punto")
            if any(nombre == usado for usado, _, _ in partes):
                raise pf(f"el segmento {nombre} aparece dos veces")
            indices = list(range(len(segmentos[nombre].puntos)))[sel]
            if not indices:
                raise pf(f"«{ref}» no tiene puntos")
            if cuerdas:
                k0, n0 = duenos.setdefault(nombre, (k, n))
                if k0 != k:
                    raise pf(f"el segmento {nombre} va en la cuerda {nombres[k0]} en el paso {n0} "
                             f"y aquí en la cuerda {nombres[k]}; un segmento es de una sola cuerda")
            partes.append((nombre, indices, k))
        if sum(len(indices) for _, indices, _ in partes[antes:]) < 2:
            raise pf(f"el trazado{de} necesita al menos dos puntos")

    puntos = np.vstack([segmentos[nombre].puntos[indices] for nombre, indices, _ in partes])
    sobre = np.concatenate([np.full(len(indices), segmentos[nombre].sobre) for nombre, indices, _ in partes])
    tapa = np.concatenate([np.full(len(indices), segmentos[nombre].tapa) for nombre, indices, _ in partes])
    cuerda = np.concatenate([np.full(len(indices), k) for _, indices, k in partes])
    # Entre dos puntos sobre el poste, la segunda coordenada son grados: 1° cuenta como
    # 0,02 diámetros, más o menos lo que mide en la superficie de un poste delgado. Sobre el
    # costado del barril, los grados son la primera.
    grados = sobre & ~tapa
    escala = [0.02, 1.0] if barril else [1.0, 0.02]
    paso_xy = np.diff(puntos, axis=0) * np.where((grados[1:] & grados[:-1])[:, None], escala, 1.0)
    misma = cuerda[1:] == cuerda[:-1]
    cerca = ((np.linalg.norm(paso_xy, axis=1) < DISTANCIA_MIN) & (sobre[1:] == sobre[:-1])
             & (tapa[1:] == tapa[:-1]) & misma)
    # Entre la tapa y la mesa, la cuerda pasa por el costado del barril.
    salta = ((tapa[1:] & ~sobre[:-1]) | (tapa[:-1] & ~sobre[1:])) & misma
    if salta.any():
        p = puntos[int(np.argmax(salta)) + 1]
        raise pf(f"de la tapa a la mesa, la cuerda baja por el costado del barril: falta un "
                 f"segmento {{barril: …}} junto a ({p[0]:g}, {p[1]:g})")
    if cerca.any():
        p = puntos[int(np.argmax(cerca))]
        raise pf(f"hay dos puntos seguidos casi iguales cerca de ({p[0]:g}, {p[1]:g})")

    if "secuencia" not in datos:
        raise pf("falta «secuencia» (escribe \"\" si el paso no tiene cruces)")
    if cuerdas:
        textos = dict(zip(nombres, _por_cuerda(datos["secuencia"], "secuencia", nombres, pf)))
        for nombre, texto in textos.items():
            if not isinstance(texto, str):
                raise pf(f"falta la secuencia de la cuerda {nombre} (escribe \"\" si no pasa por cruces)")
    else:
        textos = {"": str(datos["secuencia"])}
    try:
        leidas = leer_secuencias(textos)
    except SecuenciaError as e:
        raise pf(str(e)) from None

    return Paso(
        n=n,
        titulo=_texto(datos, "titulo", pf),
        texto=_texto(datos, "texto", pf),
        puntos=puntos,
        secuencia=tuple(t for sec in leidas.values() for t in sec),
        resaltar=_resaltar(datos.get("resaltar"), partes, segmentos, cuerda, pf),
        sobre=sobre if sobre.any() else None,
        tapa=tapa if tapa.any() else None,
        cuerda=cuerda if cuerdas else None,
        pasadas=tuple(len(sec) for sec in leidas.values()) if cuerdas else None,
        voz=_voz(datos, "voz", pf),
        numeros=_numeros(datos.get("numeros"), partes, segmentos, pf),
        flecha=_flecha(datos.get("flecha"), partes, segmentos, pf),
    )


def _paso_anillo(n: int, datos: dict, antes: list[Paso], total: int, falla) -> Paso:
    """El último paso de un nudo que termina en un anillo (v1.17): el paso anterior, con sus puntos y
    su secuencia, enrollado con el radio que dice `anillo` (nudos/anillo.py)."""
    def pf(msg: str) -> SpecError:
        return falla(f"paso {n}: {msg}")

    ajenos = sorted(set(datos) & {"trazado", "secuencia", "resaltar"})
    if ajenos:
        raise pf(f"el paso del anillo no lleva «{ajenos[0]}»: es el paso anterior, enrollado")
    sobran = set(datos) - _CAMPOS_PASO_ANILLO
    if sobran:
        raise pf(f"campos desconocidos: {', '.join(sorted(sobran))}")
    if n != total or n == 1:
        raise pf("el anillo es el último paso, y enrolla el anterior")
    a = datos["anillo"]
    radio = a.get("radio") if isinstance(a, dict) and set(a) == {"radio"} else None
    if not isinstance(radio, (int, float)) or isinstance(radio, bool) or radio < RADIO_MIN_ANILLO:
        raise pf("«anillo» lleva su radio, el del eje de la cuerda de adentro, en diámetros: "
                 f"{{radio: 4}}. Es de al menos {RADIO_MIN_ANILLO:g}")
    return replace(antes[-1], n=n, titulo=_texto(datos, "titulo", pf), texto=_texto(datos, "texto", pf),
                   resaltar=None, voz=_voz(datos, "voz", pf), anillo=float(radio))


def _comprobar_anillo(spec: Spec, falla) -> None:
    """Lo que no puede llevar un nudo que termina en un anillo."""
    if spec.anfitrion is not None or spec.cuerdas or spec.dos_firmes:
        raise falla("un nudo que termina en un anillo es de una sola cuerda con chicote, libre sobre la "
                    "mesa: no lleva «anfitrion», «cuerdas» ni «dos_firmes»")
    if spec.terminado.apretar:
        raise falla("un anillo no se aprieta: «terminado» lleva «apretar: false»")
    if spec.terminado.encuadre is not None:
        raise falla("terminado: el anillo se encuadra entero, sin «encuadre»")
    if spec.error is not None and (spec.error.paso == len(spec.pasos) or spec.error.terminado):
        raise falla("error: el anillo no puede llevar el error, ni «terminado»: el paso del error es uno "
                    "de los que van sobre la mesa")


def _por_cuerda(valor, campo: str, nombres: list[str], pf) -> list:
    """El trazado o la secuencia de un paso, como lista con un valor por cuerda. Con una
    sola cuerda (`nombres` vacío) es el valor tal cual; con varias, un mapa por cuerda."""
    if not nombres:
        if isinstance(valor, dict):
            raise pf(f"«{campo}» va por cuerda solo cuando el nudo declara «cuerdas»")
        return [valor]
    if not isinstance(valor, dict):
        ejemplo = ", ".join(f"{c}: [...]" if campo == "trazado" else f'{c}: "..."' for c in nombres)
        raise pf(f"con varias cuerdas, «{campo}» es un mapa por cuerda: {{{ejemplo}}}")
    sobran = [c for c in valor if c not in nombres]
    if sobran:
        raise pf(f"en «{campo}», la cuerda «{sobran[0]}» no existe")
    faltan = [c for c in nombres if c not in valor]
    if faltan:
        raise pf(f"falta «{campo}» de la cuerda {faltan[0]}; cada paso lleva todas las cuerdas")
    return [valor[c] for c in nombres]


def _ref(texto, pf):
    """«seg» → (seg, slice(None)); «seg[a:b]» → (seg, slice); «seg[i]» → (seg, i)."""
    m = _REF.match(texto.strip()) if isinstance(texto, str) else None
    if not m:
        raise pf(f"referencia mal escrita: «{texto}»")
    nombre, dentro = m.group(1), m.group(2)
    if dentro is None:
        return nombre, slice(None)
    try:
        if ":" in dentro:
            a, b = dentro.split(":", 1)
            return nombre, slice(int(a) if a.strip() else None, int(b) if b.strip() else None)
        return nombre, int(dentro)
    except ValueError:
        raise pf(f"referencia mal escrita: «{texto}»") from None


def _resaltar(datos, partes, segmentos, cuerda: np.ndarray, pf) -> tuple[int, ...] | None:
    """Con varias cuerdas, el tramo resaltado va en una sola y «fin» es el último punto
    de la cuerda donde empieza. Una lista son dos tramos de la misma cuerda (v2.3), en su orden:
    (desde, hasta, desde, hasta)."""
    if datos is None:
        return None
    if isinstance(datos, list):
        if len(datos) != 2 or None in datos:
            raise pf("resaltar es un tramo, o una lista de dos")
        uno, dos = (_resaltar(d, partes, segmentos, cuerda, pf) for d in datos)
        if cuerda[uno[0]] != cuerda[dos[0]] or dos[0] <= uno[1]:
            raise pf("en resaltar, los dos tramos van en la misma cuerda, y el segundo, después del primero")
        return uno + dos
    if not isinstance(datos, dict) or set(datos) != {"desde", "hasta"}:
        raise pf("resaltar lleva «desde» y «hasta»")
    varias = len(set(cuerda.tolist())) > 1
    if varias and datos["desde"] == "fin":
        raise pf("en resaltar, «desde» es un punto de una cuerda, como segmento[0]; «fin» va en «hasta»")
    a = _punto(datos["desde"], partes, segmentos, len(cuerda) - 1, pf)
    fin = int(np.nonzero(cuerda == cuerda[a])[0][-1])
    b = _punto(datos["hasta"], partes, segmentos, fin, pf)
    if cuerda[b] != cuerda[a]:
        raise pf("en resaltar, «desde» y «hasta» van en la misma cuerda")
    if b <= a:
        raise pf("en resaltar, «hasta» debe ir después de «desde»")
    return a, b


def _punto(ref, partes, segmentos, fin: int | None, pf, donde: str = "resaltar") -> int:
    """Índice, dentro del paso, del punto al que apunta una referencia. `fin` es el
    índice al que apunta «fin»; None donde «fin» no va. `donde` es el campo, para el error."""
    if ref == "fin" and fin is not None:
        return fin
    nombre, sel = _ref(ref, pf)
    if not isinstance(sel, int):
        raise pf(f"«{ref}»: en {donde} va un punto, como segmento[0] o segmento[-1]")
    base = 0
    for usado, indices, _ in partes:
        if usado == nombre:
            largo = len(segmentos[nombre].puntos)
            original = sel + largo if sel < 0 else sel
            if original not in indices:
                raise pf(f"«{ref}» no está en el tramo de {nombre} que usa este paso")
            return base + indices.index(original)
        base += len(indices)
    raise pf(f"«{ref}»: el segmento {nombre} no está en el trazado de este paso")
