"""«En la práctica» de los 33 nudos que no son pilotos, con el motor.

Cada escena hace las fases que piden sus planos aprobados (`tasks/t/planos-33.md`, «Las fases que cada escena le
pide al motor»), con piezas comunes:
- `puesto`: la pieza 0, el atado del video puesto en su lugar;
- `tensar`: la pieza 1, la cuerda que se tensa con el motor;
- `colgar`: la pieza 2, el peso que cuelga;
- `levantar`: la pieza 3, un cuerpo que lleva una mano;
- `viento`: la pieza 4, el viento en la cuerda;
- `roldana`: el ocho en la punta de la driza, que corre por la roldana (la pieza 5) hasta que topa;
- `tendedero`: la margarita en el tendedero largo, que se tensa, con la ropa (piezas 1 y 2);
- `tensor`: el tensor ajustable en la estaca, que corre por la línea (la pieza 5) y la tienda tensa;
- `anilla`: el nudo de liberación rápida en la anilla de la tienda, con su ráfaga, que se suelta de un tirón;
- `diagonal`: el amarre diagonal en las patas de la mesa, con las ollas que la cargan;
- `tripode`: el amarre trípode, que se ata acostado y se para, con la olla que se llena;
- `redondo`: el amarre redondo, que se ata acostado, y el asta que se para con sus vientos y su bandera;
- `ojal`: el simple que corre por el ojal del toldo (la pieza 5), con el toldo del as de guía;
- `rama`: el puño de mono, que se lanza por encima de la rama alta, con el motor;
- `balde`: el ballestrinque doble en el poste de la repisa, con su firme hasta el asa del balde, que se llena con el
  motor;
- `braza`: la vuelta de braza en el atado de leña, que sube desde la rama, cuelga con su peso y baja, con el motor;
- `argollas`: las tres mariposas alpinas del tendedero de argollas, que se tensa y mueve el viento con lo que cuelga, con el motor;
- `colchoneta`: el rizo alrededor de la colchoneta enrollada, que lo aprieta cuando empuja, con el motor;
- `anillo_prusik`: el pescador doble que cierra el anillo del prusik en la cumbrera, con el toldo del as de guía (`comedor`);
- `aduja`: la cuerda adujada del almacén, que la mano descuelga, deshace y suelta en la tierra, con el motor;
- `panoleta`: el anillo de la cabeza de turco, que sube por los dos brazos de la pañoleta torcida, en la entrada de la tienda;
- `arbol`: la media llave y dos cotes en el árbol de atrás de la tienda, con el viento que cambia de lado;
- `al_dia`: si los cruces del atado guardado son los de la especificación de hoy; una escena no se arma si no lo son;
- `dibujo`: la escena dibujada en su lugar, con Blender.

`ESCENAS` dice qué función arma cada escena: recibe la especificación, el modelo y los tramos del atado del video
(`video.atar`) y da una `Escena33` (`pieza.py`). Estos módulos no tocan los de los pilotos (`nudos/practica.py`,
`nudos/utileria.py`, `nudos/animar.py`): solo los usan.
"""
from __future__ import annotations

from .pieza import Escena33


def _perimetro(spec, modelo, tramos, aviso=print) -> Escena33:
    from .perimetro import escena
    return escena(spec, modelo, tramos, aviso)


def _linterna(spec, modelo, tramos, aviso=print) -> Escena33:
    from .linterna import escena
    return escena(spec, modelo, tramos, aviso)


def _saco(spec, modelo, tramos, aviso=print) -> Escena33:
    from .saco import escena
    return escena(spec, modelo, tramos, aviso)


def _tensor(spec, modelo, tramos, aviso=print) -> Escena33:
    from .tensor import escena
    return escena(spec, modelo, tramos, aviso)


def _anilla(spec, modelo, tramos, aviso=print) -> Escena33:
    from .anilla import escena
    return escena(spec, modelo, tramos, aviso)


def _tendedero(spec, modelo, tramos, aviso=print) -> Escena33:
    from .tendedero import escena
    return escena(spec, modelo, tramos, aviso)


def _tripode(spec, modelo, tramos, aviso=print) -> Escena33:
    from .tripode import escena
    return escena(spec, modelo, tramos, aviso)


def _diagonal(spec, modelo, tramos, aviso=print) -> Escena33:
    from .diagonal import escena
    return escena(spec, modelo, tramos, aviso)


def _ojal(spec, modelo, tramos, aviso=print) -> Escena33:
    from .ojal import escena
    return escena(spec, modelo, tramos, aviso)


def _roldana(spec, modelo, tramos, aviso=print) -> Escena33:
    from .roldana import escena
    return escena(spec, modelo, tramos, aviso)


def _redondo(spec, modelo, tramos, aviso=print) -> Escena33:
    from .redondo import escena
    return escena(spec, modelo, tramos, aviso)


def _rama(spec, modelo, tramos, aviso=print) -> Escena33:
    from .rama import escena
    return escena(spec, modelo, tramos, aviso)


def _balde(spec, modelo, tramos, aviso=print) -> Escena33:
    from .balde import escena
    return escena(spec, modelo, tramos, aviso)


def _braza(spec, modelo, tramos, aviso=print) -> Escena33:
    from .braza import escena
    return escena(spec, modelo, tramos, aviso)


def _arbol(spec, modelo, tramos, aviso=print) -> Escena33:
    from .arbol import escena
    return escena(spec, modelo, tramos, aviso)


def _colchoneta(spec, modelo, tramos, aviso=print) -> Escena33:
    from .colchoneta import escena
    return escena(spec, modelo, tramos, aviso)


def _argollas(spec, modelo, tramos, aviso=print) -> Escena33:
    from .argollas import escena
    return escena(spec, modelo, tramos, aviso)


def _aduja(spec, modelo, tramos, aviso=print) -> Escena33:
    from .aduja import escena
    return escena(spec, modelo, tramos, aviso)


def _anillo(spec, modelo, tramos, aviso=print) -> Escena33:
    from .anillo_prusik import escena
    return escena(spec, modelo, tramos, aviso)


def _panoleta(spec, modelo, tramos, aviso=print) -> Escena33:
    from .panoleta import escena
    return escena(spec, modelo, tramos, aviso)


ESCENAS = {"perimetro-de-estacas": _perimetro, "linterna-en-la-entrada": _linterna, "saco-de-arroz": _saco,
           "viento-a-la-estaca": _tensor, "viento-a-la-anilla": _anilla,
           "driza-en-la-roldana": _roldana, "tendedero-largo": _tendedero,
           "tripode-del-fogon": _tripode, "diagonales-de-la-mesa": _diagonal,
           "ojal-del-toldo": _ojal, "asta-de-dos-palos": _redondo,
           "rama-alta": _rama, "balde-en-el-poste": _balde,
           "atado-de-lena": _braza, "viento-al-arbol": _arbol,
           "colchoneta-enrollada": _colchoneta, "tendedero-de-argollas": _argollas,
           "cuerda-en-el-gancho": _aduja, "anillo-del-prusik": _anillo,
           "anillo-de-panoleta": _panoleta}
# Las que muestran el nudo ya hecho, sin atarlo: se arman con el de la especificación y no piden ningún atado.
SIN_ATADO = frozenset({"anillo-de-panoleta"})
# La pieza de una escena que no se arma con el atado de su video: su carpeta de `video.carpeta_cuadros`. El video del
# ballestrinque va con la cola en U (Gabriel, 16 dic: «Sí, apruebo»), y el perímetro que aprobó es el de antes, con la cola
# que cuelga: se quedan las dos (22 dic). La media llave va en el árbol de la tienda, de 20 cm, con la pieza de
# `piezas_lugar`: apretada sin el gancho en la cuerda que baja del tronco (23 dic). El tensor ajustable, el del remate
# pegado a las vueltas (Gabriel, 22 dic: «Apruebo»), va también en los vientos del asta (`redondo.tensor_al_dia`). El balde
# y la liberación también van con la de su lugar: el poste de la repisa y la anilla no miden lo que el de la ficha.
TENSOR = "tensor-ajustable-22dic"
PIEZA = {"perimetro-de-estacas": "ballestrinque-perimetro", "viento-al-arbol": "media-llave-y-dos-cotes-lugar-f",
         "viento-a-la-estaca": TENSOR, "balde-en-el-poste": "ballestrinque-doble-lugar-e",
         "viento-a-la-anilla": "nudo-de-liberacion-rapida-lugar-d"}
# Las que ya entran al video (`video.practica`): las aprobadas por Gabriel que ya se probaron en él, de a una (23 dic). Las
# dibuja nudos/practica33.py en su lugar de nudos/lugares.py. Las demás dejan el hueco.
EN_EL_VIDEO: frozenset = frozenset({"driza-en-la-roldana", "perimetro-de-estacas"})


def tiene(spec) -> bool:
    """Si la escena de «En la práctica» del nudo ya está en el motor y entra al video."""
    ap = spec.video.aplicacion if spec.video is not None else None
    return ap is not None and ap.escena in ESCENAS and ap.escena in EN_EL_VIDEO


def aplicacion(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena de «En la práctica» del nudo, con los tramos de su atado o, si tiene la suya, con los de su `PIEZA`. Si el
    atado tiene otros cruces que la especificación de hoy (la de su lugar, si es una pieza del lugar), no la arma
    (`al_dia.AtadoViejo`)."""
    from .al_dia import exigir, guardados, modelo_del_lugar
    escena = spec.video.aplicacion.escena
    if escena in SIN_ATADO:
        return ESCENAS[escena](spec, modelo, (), aviso)
    if escena in PIEZA:
        from ..video import carpeta_cuadros
        carpeta = carpeta_cuadros(PIEZA[escena])
        tramos = guardados(carpeta)
        if PIEZA[escena].startswith(f"{spec.slug}-lugar"):      # su poste no es el de la ficha: se revisa contra la suya
            modelo = modelo_del_lugar(carpeta, spec.slug)
            spec = modelo.spec
    exigir(modelo, tramos, aviso)
    return ESCENAS[escena](spec, modelo, tramos, aviso)
