"""El armado del video completo (T22b): Blender por escena, las tarjetas de Edge, la composición y
ffmpeg por tramos.

`armar(modelo, montaje, salida)` hace, en orden:

1. **Las tarjetas** de todo el video, dibujadas por Edge cuadro por cuadro (`tarjetas.dibujar_video`),
   mientras Blender ya dibuja, si todavía no hay ningún tramo.
2. **Los cuadros quietos** (lo que necesitas, la seguridad, la pantalla final y los huecos): un render
   cada uno, en Blender, un poco más grande que el cuadro, porque la composición los acerca.
3. **Los cuadros que se mueven,** una llamada a Blender por cada tramo seguido de una misma escena
   (el estudio o el campamento), con la escena armada una vez, como en T18, o dos a la vez que se
   reparten los cuadros (`cuantos_blender`).
4. **El armado por tramos:** mientras Blender dibuja, otro hilo compone cada tramo de TRAMO s en
   cuanto tiene sus cuadros (el color del video, la viñeta y el grano de T20b, el vidrio desenfocado
   bajo cada tarjeta y las tarjetas encima), lo codifica en un intermedio sin pérdida (FFV1) y borra los cuadros que
   ya no usa ningún tramo que falte. Un video de 3 min en 4K son unos 350 GB de cuadros, y así en
   D: nunca hay más que unos pocos tramos.
5. **El video:** los intermedios, uno detrás del otro, codificados con los ajustes del formato. Va
   codificando los que ya están mientras se dibujan los demás.

Todo se retoma: un tramo con su intermedio (la huella de sus cuadros, sus tarjetas y cómo se
compone) no se vuelve a componer, y sus cuadros no se vuelven a dibujar. Y un video que ya está con
lo mismo que entra (su sello, `<video>.imagen.json`) no abre ni Edge ni Blender.
"""
from __future__ import annotations

import datetime
import json
import math
import os
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

# Los procesos de las mallas y de la composición arrancan con un hilo de OpenBLAS, como los de
# construir: si no, cada uno compromete 1,5 GB al importar numpy, y con otras sesiones
# corriendo la previa del as de guía se quedó sin memoria a la mitad (28 nov).
from . import avance as AV
from .procesos import _Contexto

TRAMO = 10.0             # s: cada tramo se compone y se codifica aparte
ARMADO = "1"              # súbela si cambia cómo se compone un cuadro
ALCANCE_LUZ = 2.9         # escalas de la luz del estudio hasta donde llega bien: en la tabla, el 80 % de la de su centro
LUZ_ABIERTA = 70.0        # la escala con que se abre, elegida por Gabriel en un cuadro («La C», 1 dic): alcanza también el fondo
DESENFOQUE_VIDRIO = 22.0  # px de CSS: el desenfoque del vidrio (el backdrop-filter de tarjetas.css)
SATURA_VIDRIO = 1.5
EN_VUELO = 2              # cuadros compuestos por proceso que esperan a ffmpeg
EXT = ".tif"              # los cuadros, sin comprimir: los mismos píxeles que un PNG, en la mitad de tiempo
ESPERA = 0.3              # s entre dos miradas a si ya están los cuadros de un tramo
GUARDA = ("previa", "previa-vertical")   # los formatos cuyos cuadros se guardan al terminar
# «En la práctica»: las mallas de un cuadro del toldo son 66 MB y tardan de 1 a 2 s en un proceso (30 nov).
TANDA = 8                 # cuadros seguidos que prepara cada tarea, y los que le tocan a cada Blender
ADELANTE_PRACTICA = 48    # los que se preparan sin dibujar, como mucho, por Blender: con la tanda en curso, unos 4 GB
# Los procesos que preparan esas mallas. Cada uno lleva la pieza entera del motor: con 8, el as de guía comprometió 10 GB en
# 2 s y se quedó sin memoria (1 dic). Con 2, el Blender nunca espera: le toma 2 s cada cuadro en 4K.
PROCESOS_PRACTICA = 2
# En el 4K y el reel, «En la práctica» se reparte entre varios Blender, uno después de otro: la memoria que ocupa cada uno va
# creciendo, y uno nuevo vuelve a la del principio con los mismos cuadros (medido el 25 dic en el ballestrinque: de unos 7,5 a
# 9,5 GB en uso, y otra vez 7,4; tasks/t/aspecto-videos.md). Cada cambio son unos 50 s: los 2 700 de esa escena van en 3 partes.
CADA_BLENDER = 900        # cuadros: los que dibuja cada uno, como mucho
# También en la previa: en la del pescador doble subió de 7,8 a 10,1 GB en 18 min y se cortó con 2,7 libres (27 dic).
CADA_BLENDER_PREVIA = 300
# Varios Blender a la vez (NUDOS_BLENDERS dice cuántos, y con 1 va uno solo). Dos sirven donde la tarjeta espera al
# procesador, en el estudio y la mesa: en la previa, 0,23 s por cuadro contra 0,28 (30 nov). En 4K, con OpenGL, uno la
# ocupaba entera (30 nov); con Vulkan y los ajustes de la 28, la tarjeta pasaba de 1 a 1,5 s de cada cuadro en 0 % mientras
# Blender ponía la malla y escribía el TIFF (3 dic, mejora 34), y con dos uno dibuja mientras el otro prepara: medido el
# 3 dic con 60 cuadros seguidos del amarre cuadrado, el estudio en 4K pasa de 2,16 a 1,72 s por cuadro, la mesa de 1,23 a
# 0,92 y el estudio del reel de 1,16 a 0,88. Los cuadros salen como con uno: dos corridas con uno se apartan lo mismo
# (el 99,6 % de los píxeles iguales; nunca son iguales bit a bit, porque el TIFF lleva la hora). «En la
# práctica» va siempre con uno: con las escenas del 1 dic ocupa en 4K 6,6 GB de la tarjeta con OpenGL (de 8,9 a 10,0 con
# Vulkan) y compromete 16,5 de la memoria, y dos no caben en ninguna de las dos.
CUADRO_CHICO = 960 * 540  # px: hasta aquí, cada Blender pide MEMORIA; más grande, MEMORIA_GRANDE
MINIMO_DOS = 64           # cuadros: con menos, abrir otro Blender tarda más que lo que ahorra
MEMORIA = 5000            # MB libres de la tarjeta que pide cada uno: con Vulkan, 2 814 en la previa del as de guía (con OpenGL, 1 353;
                          # el más pesado con OpenGL usó 2 400). En 4K, «En la práctica» pide de 8,9 a 10,0 GB: va sola (1 dic)
MEMORIA_GRANDE = 5500     # MB libres que pide cada uno en 4K y en el reel (Gabriel: «Sí, a 5500», 3 dic): con dos, la mesa
                          # del amarre en 4K usó 10 397 más que la tarjeta en reposo en la 34 (el estudio, 9 531; el reel,
                          # 6 796), y en la medida de los tres ajustes, el estudio del amarre 10 802 con los de main y lo
                          # más, 10 954, la mesa del as de guía con un ajuste cambiado. Solo, uno llega a 6 045, pero dos
                          # caben: el pico fue 11 339 de 12 282 (3 dic)
# La malla de la cuerda en la previa de 960 × 540 (la mejora 29, 1 dic): de un vértice al siguiente de un anillo de 96 lados
# hay menos de un píxel, y lo mismo de un anillo al siguiente con 5 por tramo. Con 3 y 48 la malla es 3,3 veces más chica y
# Blender dibuja un 24 % más rápido; cambia el 1 % de los píxeles, en la cuerda, y ampliada se ve la trenza más blanda.
# Gabriel la vio y dijo «Solo en la previa» (1 dic): la previa vertical, el 4K y el reel siguen con la de siempre
# (blender.TRENZA_SUB y TRENZA_LADOS), y la huella de sus cuadros no cambia (`_base`).
TRENZA = {"previa": (3, 48)}
# Los tres ajustes de la medida del 3 dic (Gabriel, «Sí, los tres»): sin trazado de rayos, el enfoque sin temblor y 24
# muestras, en el 4K y el reel del estudio y la mesa: de 36 a 39 % menos de render en las tomas limpias, y a ciegas Gabriel
# nunca eligió la base (tasks/t/velocidad.md). Los dibuja GUION_AJUSTES, que es render/blender/video.py con los dos que
# `aspecto.motor` no lee: render/blender/aspecto.py no cambia, y los tres pilotos, ya hechos y que no se rehacen, siguen
# con los de antes, con la misma huella en sus cuadros y con su sello.
TRES_AJUSTES = {"muestras": 24, "sin_trazado": True, "sin_temblor": True}
FORMATOS_AJUSTES = ("horizontal", "vertical")
PILOTOS_HECHOS = ("as-de-guia", "eslinga-de-andamio", "amarre-cuadrado")
GUION_AJUSTES = "render/blender/video_ajustes.py"
# El mismo, para los lotes con un cuerpo que se mueve y no es de madera (el balde de la eslinga de barril). No entra en
# ninguna huella: los cuadros que lo piden no se podían dibujar antes.
GUION_CUERPOS = "render/blender/video_cuerpos.py"
# La cinta de la punta en los videos de los 33 (Gabriel, «C, blanca», 22 dic), en la mesa y en «En la práctica»: junto al
# naranja más vivo del tramo resaltado, la roja casi se confunde (tasks/t/aspecto-videos.md). Va en todos los formatos,
# también en las previas. Los tres pilotos, la ficha y el visor siguen con la roja: aquí, y no en nudos/aspecto.py ni en
# render/blender/aspecto.py, la huella de los cuadros de los pilotos no cambia.
CINTA_33 = (236, 233, 226)
# En la cuerda crema la blanca casi se pierde: ahí va una azul marino (Gabriel, «C, azul marino», 22 dic). La pone
# render/blender/cuerda_33.py, según el estilo de cada cuerda («cintas»).
CINTA_CLARA_33 = (20, 38, 92)
ESTILOS_CLAROS = ("crema", "real-claro")
# El tramo resaltado de los 33, con el naranja más vivo (Gabriel, «La D», 22 dic): el de siempre (trenza.ESTILOS["real-ambar"]),
# con menos amarillo y más saturado. También lo pone render/blender/cuerda_33.py.
NARANJA_33 = {"claro": [255, 190, 96], "medio": [255, 112, 0], "oscuro": [116, 38, 0]}
# El brillo de la cuerda de los 33 (Gabriel, «B, menos brillo», 22 dic): menos reflejo blanco y más fibra. Lo lee
# aspecto.material_cuerda. La cabuya trae los cinco valores propios y no cambia; el mecate trae tres (su rugosidad, su
# anisotropía y su pelusa) y toma de aquí el especular y los filamentos.
BRILLO_33 = {"rugosidad": 0.5, "especular": 0.35, "anisotropia": 0.6, "sheen": 0.3, "filamentos": 0.7}
GUION_CUERDA = "render/blender/cuerda_33.py"


class ArmadoError(RuntimeError):
    """El video no se pudo armar."""


# --------------------------------------------------------------------------
# Lo que dibuja Blender
# --------------------------------------------------------------------------
def _cuerda(slug: str, estilos=ESTILOS_CLAROS) -> dict:
    """La cuerda de un nudo, para el aspecto que leen aspecto.py y cuerda_33.py: en los 33, su naranja, su brillo y la cinta de
    la punta, CINTA_33 y, en las cuerdas claras que haya entre `estilos`, CINTA_CLARA_33; en los pilotos, nada: la de siempre."""
    if slug in PILOTOS_HECHOS:
        return {}
    claras = {e: list(CINTA_CLARA_33) for e in ESTILOS_CLAROS if e in estilos}
    return {**BRILLO_33, "naranja": NARANJA_33, "cinta": list(CINTA_33), **({"cintas": claras} if claras else {})}


# Media mesa (d), como poco, del estudio de los 33: la misma para todos, así ninguno enseña el canto (24 dic: en los pasos se veía en 29 de
# 32 en el video y en 31 en el reel). La de `escenario_video` llega 10 d más allá de la cuerda, y la vista, más lejos: hasta 183 en los
# pasos (el reel del adujado) y hasta 319 en los errores del puño. La veta no se mueve con ella y la luz, casi nada: en tres nudos, de
# 0 a 6 niveles de 255. Los tres pilotos ya están hechos y se quedan con la suya.
MESA_ESTUDIO = 330.0


def info_escena(modelo, mo, escena: str, mallas) -> dict:
    """El lote de render/blender/video.py de una escena del video: el motor, el aspecto (con el
    HDRI bajado para que la cámara baja vea los árboles), la mesa, el fondo y la luz, que cubren la
    cuerda de todos los cuadros de esa escena, y la base de la huella de sus cuadros."""
    from .aspecto import VIDEO, agrandar_mesa, escenario_video, estilo_video, inclinacion_fondo, lote_video
    cuadros = [c for c in mo.cuadros if c.escena == escena]
    if not cuadros:
        return {}
    c0 = (escena == "campamento" and getattr(mo, "sol_de", None)) or cuadros[0].camara
    d = np.asarray(c0["pos"], float) - np.asarray(c0["target"], float)
    az = float(math.atan2(d[0], -d[1]))
    lote = lote_video(escena, az)
    if mo.formato in FORMATOS_AJUSTES and modelo.spec.slug not in PILOTOS_HECHOS:
        lote["ajustes"].update(TRES_AJUSTES)
    if escena == "campamento":
        lote["aspecto"]["hdri_inclinacion"] = inclinacion_fondo(c0)
    color = modelo.spec.cuerdas[0].color if modelo.spec.cuerdas else "azul"
    esc = escenario_video([c.X for c in cuadros], mallas, az)
    if escena == "estudio" and modelo.spec.slug not in PILOTOS_HECHOS:
        agrandar_mesa(esc, MESA_ESTUDIO)
    # El fondo de papel del estudio encierra todas las cámaras de la escena: el reel encuadra el
    # nudo entre el 22 % y el 62 % del alto, y con la gaza grande del as de guía la cámara quedaba
    # fuera del fondo, que por fuera es negro.
    f = esc["fondo"]
    # La cámara del final del video, que se mueve (Gabriel, 2 dic, la C), cuenta como la del último cuadro del cierre,
    # que era la suya cuando el final era quieto: el fondo no se dibuja en el campamento, y así la huella de la escena no
    # cambia y no se dibuja otra vez lo demás.
    fin = next((p for p in getattr(mo, "planos", []) if p.tipo == "final" and p.escena == escena), None)

    def donde(i):
        if fin is not None and fin.desde <= i < fin.hasta:
            i = fin.desde - 1
        return np.asarray(mo.cuadros[i].camara["pos"], float)

    idx = [i for i, c in enumerate(mo.cuadros) if c.escena == escena]
    pos = np.array([donde(i) for i in idx[::5]] + [np.asarray(c0["pos"], float)])
    lejos = float(np.max(np.hypot(pos[:, 0] - f["centro"][0], pos[:, 1] - f["centro"][1])))
    f["radio"] = float(max(f["radio"], lejos + 20.0 - f["curva"]))
    f["alto"] = float(max(f["alto"], float(pos[:, 2].max()) + 40.0))
    info = {**lote, **esc, "estilo": estilo_video(color), "resaltado": VIDEO[escena].resaltado, "escena": escena}
    # Un nudo de varias cuerdas se dibuja con una malla por cuerda, cada una con su grosor y su color
    # (nudos/dos_cuerdas_dibujo.py). Solo entonces va en `info`: la huella de los cuadros de una cuerda no cambia.
    from .dos_cuerdas_dibujo import reparto_video
    reparto = reparto_video(modelo, escena)
    if reparto is not None:
        info["cuerdas"] = reparto
    info["aspecto"].update(_cuerda(modelo.spec.slug, (reparto or {}).get("estilos", [info["estilo"]])))
    info["base"] = _base(mo.formato, mallas, info)
    return info


def _base(formato: str, mallas, info: dict) -> str:
    """La base de la huella de los cuadros de una escena. Con la malla chica de la previa (TRENZA) lleva también la malla,
    y en los 33 (TRES_AJUSTES o su cuerda, que van en `info`), el código que los pone; sin ellos, la de antes."""
    from . import blender
    from .video import CODIGO_RENDER, CYCLES, FORMATOS, GPU_VIDEO, PUNTA, _codigo, _huella
    F = FORMATOS[formato]
    extra = [("trenza", list(TRENZA[formato]))] if formato in TRENZA else []
    if _con_ajustes(info):
        extra.append(_codigo(GUION_AJUSTES, GUION_CUERDA))
    return _huella(mallas, F["muestras"], F["tam"], _codigo(*CODIGO_RENDER), blender.APLASTAR, CYCLES, PUNTA,
                   "tapas", "sigma", {k: v for k, v in info.items() if k != "base"}, "T22b", GPU_VIDEO, *extra)


def _con_ajustes(info: dict) -> bool:
    """Si los cuadros de una escena llevan algo que solo pone GUION_AJUSTES: dos de TRES_AJUSTES o el naranja y la cinta de los 33."""
    return bool({"sin_trazado", "sin_temblor"} & info.get("ajustes", {}).keys()) or "naranja" in info.get("aspecto", {})


def guion(info: dict, mallas=()) -> Path:
    """El guion de Blender que dibuja los cuadros de una escena: render/blender/video.py o, en los 33,
    GUION_AJUSTES; con un cuerpo que se mueve y no es de madera entre las `mallas`, GUION_CUERPOS."""
    from .video import RAIZ, RENDER_VIDEO
    if any(m.get("cuerpo") and m["rol"] not in ("madera", "testa") for m in mallas):
        return RAIZ / GUION_CUERPOS
    return RAIZ / GUION_AJUSTES if _con_ajustes(info) else RENDER_VIDEO


def utileria(mo, escena: str | None = None) -> list:
    """Las mallas de la utilería de los planos del video (o de una escena), una por nombre: el poste
    de la falla del error (T22b, segunda parte)."""
    vistas: dict = {}
    for p in mo.planos:
        if p.utileria and (escena is None or p.escena == escena):
            for m in p.utileria:
                vistas.setdefault(m.get("nombre", str(len(vistas))), m)
    return list(vistas.values())


def _nombres(p) -> tuple:
    return tuple(sorted(m.get("nombre", "") for m in (p.utileria or [])))


def mallas_de(mallas, p) -> list:
    """Las mallas con que se dibuja un plano: las del anfitrión y las de su utilería; en una falla con
    cuerpos que se mueven, solo las de los cuerpos, que van en el lugar del anfitrión."""
    return list(p.utileria or []) if p.cuerpos else list(mallas) + list(p.utileria or [])


def _base_cuadro(base: str, c) -> str:
    """La base de la huella de un cuadro: la de su plano y, con cuerpos que se mueven, dónde están."""
    from .video import _huella
    if not c.cuerpos:
        return base
    return _huella(base, {n: np.round(np.asarray(M, float), 5).tolist() for n, M in sorted(c.cuerpos.items())})


def _base_plano(escenas: dict, p) -> str:
    """La base de la huella de los cuadros de un plano: la de su escena y, si tiene utilería, sus
    nombres (el mismo cuadro con el poste y sin él no comparten render)."""
    from .video import _huella
    base = escenas[p.escena]["base"]
    return base if not p.utileria else _huella(base, list(_nombres(p)))


# El sol de la apertura, a un lado del nudo y no atrás: a contraluz, la cuerda se veía casi negra (Gabriel, el ballestrinque, 23
# dic: «Sí, sol de lado»; los demás, 24 dic: «Sí, en los 30»). En grados desde la cámara, como `aspecto.SOL_CAMPAMENTO`, que
# sigue en los demás planos del campamento y en los tres pilotos, que ya están hechos. En el refuerzo de cabo, que abre desde
# el otro lado (`montaje.APERTURA_LADO`), va a la izquierda de la cámara de la mitad de su apertura («B, a la izquierda»).
# También en «Seguridad» y en el cierre (25 dic: a contraluz en 14 videos y 8 reels), menos en los cuatro con su 4K hecho
# (`montaje.SEGURIDAD_HECHA`) y en los amarres, que ya buscan el sol de frente.
SOL_APERTURA = -55.0


def _az(c: dict) -> float:
    d = np.subtract(c["pos"], c["target"])
    return math.atan2(d[0], -d[1])


def _cielo(spec, escenas: dict, p, mo=None) -> float | None:
    """El giro del HDRI de un plano con el sol de lado (SOL_APERTURA), o None si lleva el de su escena, como en los pilotos. El
    de la escena va con `mo.sol_de` o con su primera cámara: si no es la del plano, se cuenta desde la de la mitad. El final,
    que se mueva o sea un cuadro quieto, sigue la toma del cierre, y lleva su mismo sol."""
    from .aspecto import SOL_CAMPAMENTO
    from .montaje import SEGURIDAD_HECHA, SOL_OTRO_LADO, _amarre
    fin = p.capitulo in ("seguridad", "cierre") and p.escena == "campamento"
    if not fin and p.capitulo != "apertura" or spec.slug in (SEGURIDAD_HECHA if fin else PILOTOS_HECHOS) or fin and _amarre(spec):
        return None
    giro = escenas[p.escena]["aspecto"]["hdri_giro"] + math.radians(SOL_CAMPAMENTO - (-SOL_APERTURA if fin and spec.slug in SOL_OTRO_LADO else SOL_APERTURA))
    c0 = getattr(mo, "sol_de", None) or (next(c for c in mo.cuadros if c.escena == p.escena).camara if fin else None)
    if c0:
        q = next((q for q in mo.planos if q.tipo == "cierre"), p) if "final" in (p.tipo, p.clave) else p
        giro += _az(c0) - _az(mo.cuadros[(q.desde + q.hasta) // 2].camara)
    return giro


def _cielo_quieto(spec, escenas: dict, clave: str, mo) -> float | None:
    """El de un cuadro quieto: el de su plano."""
    p = next((p for p in mo.planos if p.desde < p.hasta and mo.cuadros[p.desde].quieto == clave), None)
    return None if p is None else _cielo(spec, escenas, p, mo)


def _con_cielo(info: dict, cielo: float | None) -> dict:
    """La información de una escena, con el HDRI girado así."""
    return info if cielo is None else {**info, "aspecto": {**info["aspecto"], "hdri_giro": cielo}}


def _luz(spec, escenas: dict, p, lista: list) -> dict | None:
    """La luz de un plano, o None si es la de su escena. La del estudio va alrededor del nudo; en una falla con
    cuerpos se ve la tabla entera, de 1 m, y la mancha no la alcanzaba (Gabriel, 30 nov y «Sí, la misma luz», 1 dic): es
    la misma luz, desde el mismo lado, abierta. Va igual de abierta en todos los planos, para que el fondo no salte de
    uno al otro, y más si lo que se mueve no cabe. En «Cómo saber que quedó bien», la de `montaje.LUZ_REVISA`, girada."""
    from .montaje import LUZ_REVISA
    if p.tipo == "revisa" and spec.slug in LUZ_REVISA:
        luz = escenas[p.escena]["luz"]
        return {**luz, "az": luz["az"] + LUZ_REVISA[spec.slug]}
    if not p.cuerpos:
        return None
    from .cuerpos_video import esquinas
    luz = escenas[p.escena]["luz"]
    P = np.vstack([esquinas(spec, M, n) for c in lista for n, M in c.cuerpos.items()])
    escala = float(np.hypot(*(P[:, :2] - luz["centro"]).T).max()) / ALCANCE_LUZ
    return None if escala <= luz["escala"] else {**luz, "escala": max(round(escala, 2), LUZ_ABIERTA)}


def _foco_quieto(spec, q, h: float) -> float:
    """La distancia de enfoque de un cuadro quieto: la de su foco o, sin él, la de la punta de la cuerda. Si la punta no se ve (no
    entra en el cuadro, o es de lo que falta por atar) o queda más cerca o más lejos que todo lo resaltado, la que deja más
    nítido lo resaltado, que es lo que explica el error: enfocar la punta lo dejaba borroso, y casi negro en el prusik (25 dic).
    Sin nada resaltado a la vista, lo último que se ve. Los que ya tienen su 4K (SEGURIDAD_HECHA) quedan como están."""
    from .aspecto import _profundidad
    from .lado import proyectar
    from .montaje import SEGURIDAD_HECHA
    from .video import visto
    p = q.foco if q.foco is not None else np.asarray(q.X, float)[-1]
    if q.foco is None and spec.slug not in SEGURIDAD_HECHA:
        X = visto(q, h)[0]
        d, xy = (X - q.camara["pos"]) @ np.subtract(q.camara["target"], q.camara["pos"]), proyectar(q.camara, X, (1.0, 1.0))
        dentro = np.flatnonzero((d > 0) & (xy > 0).all(axis=1) & (xy < 1).all(axis=1))
        if len(dentro):
            a, b = np.round(np.asarray(q.resaltado) / h) if q.resaltado else (0, -1)      # va en σ, como en `prueba_atar._tramos`
            z, ve = [_profundidad(q.camara, X[i]) for i in dentro if a <= i <= b], np.array_equal(X[dentro[-1]], p)
            p = X[dentro[-1]]
            if z and not (ve and min(z) - 1 <= _profundidad(q.camara, p) <= max(z) + 1):      # a menos de un diámetro es la misma distancia
                return 2 * min(z) * max(z) / (min(z) + max(z))      # lo más cercano y lo más lejano, igual de nítidos
    return _profundidad(q.camara, p)


def rutas(modelo, mo, mallas, carpeta: Path) -> tuple[list, dict, dict]:
    """La ruta del render de cada cuadro (las de un cuadro quieto, la de su render), por cuadro; el
    render de cada cuadro quieto, con su lote, y la información de cada escena. Cuadros iguales
    comparten ruta. La mesa de cada escena cubre también la utilería de sus planos."""
    from . import practica33 as D33, utileria as U
    from .aspecto import focos
    from .video import FORMATOS, _clave, _clave_lejos, _huella, dibujada, velocidad_vista
    F = FORMATOS[mo.formato]
    dos = modelo.spec.plantilla is not None
    from .aspecto import VIDEO
    # «En la práctica» va en el lugar de la utilería (T22c), que arma render/blender/utileria.py.
    escenas = {e: info_escena(modelo, mo, e, list(mallas) + utileria(mo, e))
               for e in sorted({c.escena for c in mo.cuadros}) if e in VIDEO}
    out: list = [None] * len(mo.cuadros)
    for p in mo.planos:
        lista = mo.cuadros[p.desde:p.hasta]
        if not lista or lista[0].quieto is not None:
            continue
        if p.tipo == "practica":
            base = _base_practica(mo, modelo.spec.slug)
            de_33 = modelo.spec.slug not in U.LUGAR_DE
            for j, c in enumerate(lista):
                pasto = D33.clave_pasto(mo.practica, c, F["tam"][0] / F["tam"][1]) if de_33 else None
                tela = D33.clave_tela(mo.practica, c) if de_33 else None
                suya = base if pasto is None else _huella(base, pasto)
                out[p.desde + j] = carpeta / f"p-{_clave_practica(c, suya if tela is None else _huella(suya, tela))}{EXT}"
            continue
        fs = focos(lista, F["fps"])
        base = _base_plano(escenas, p)
        luz = _luz(modelo.spec, escenas, p, lista)
        base = base if luz is None else _huella(base, luz)
        cielo = _cielo(modelo.spec, escenas, p, mo)
        base = base if cielo is None else _huella(base, {"hdri_giro": round(cielo, 6)})
        for j, c in enumerate(lista):
            vel = velocidad_vista(lista, j, F["fps"], mo.h)
            out[p.desde + j] = carpeta / f"r-{_clave(c, mo.h, dos, mo.formato, _base_cuadro(base, c), fs[j], vel)}{EXT}"
    quietos = {}
    for clave, q in mo.quietos.items():
        escala = math.ceil(q.zoom * 20 - 1e-9) / 20
        foco = _foco_quieto(modelo.spec, q, mo.h)
        cinta = () if getattr(q, "cinta", True) else ("sin cinta",)
        cielo = _cielo_quieto(modelo.spec, escenas, clave, mo)
        h = _huella(np.round(dibujada(q, mo.h)[0] if getattr(q, "firme", None) is not None else np.asarray(q.X, float), 5), q.resaltado, q.visible,
                    np.round(np.asarray(q.camara["pos"], float), 6).tolist(),
                    np.round(np.asarray(q.camara["target"], float), 6).tolist(), round(q.camara["fov"], 6),
                    round(foco, 3), escala, escenas[q.escena]["base"], mo.formato, *_clave_lejos(q.camara), *cinta,
                    *([] if q.mallas is None else [q.mallas]), *([] if cielo is None else [{"hdri_giro": round(cielo, 6)}]))
        quietos[clave] = {"ruta": carpeta / f"q-{h}{EXT}", "escala": escala, "foco": foco, "quieto": q, "cielo": cielo}
    for i, c in enumerate(mo.cuadros):
        if c.quieto is not None:
            out[i] = quietos[c.quieto]["ruta"]
    return out, quietos, escenas


def _escribe(ruta) -> Path:
    """Con qué nombre escribe Blender un cuadro: otro, para que uno a medias no parezca entero."""
    ruta = Path(ruta)
    return ruta.with_suffix(".tmp" + ruta.suffix)


class _Blender:
    """Una llamada a Blender que dibuja `rutas`, en ese orden. `soltar(k)` borra lo que se preparó para el cuadro k, ya
    dibujado."""

    def __init__(self, guion, lote: Path, rutas: list, soltar, gpu: str):
        from .video import orden_blender
        self.rutas, self.soltar = rutas, soltar
        self.listos, self.codigo, self.cola = 0, None, []
        self.hay_lugar = threading.Condition()
        self.proc = subprocess.Popen(orden_blender(guion, lote, gpu), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     text=True, encoding="utf-8", errors="replace")

    @property
    def termino(self) -> bool:
        return self.listos == len(self.rutas)

    def lugar(self, k: int, adelante: int) -> bool:
        """Espera a que el cuadro k esté a menos de `adelante` del que se dibuja. False si Blender ya terminó."""
        with self.hay_lugar:
            self.hay_lugar.wait_for(lambda: k < self.listos + adelante or self.proc.poll() is not None)
        return self.proc.poll() is None

    def leer(self, contar) -> None:
        from .video import _reemplazar
        try:
            for linea in self.proc.stdout:
                self.cola = (self.cola + [linea.rstrip()])[-25:]
                if not linea.startswith("listo:"):
                    continue
                ruta = Path(self.rutas[self.listos])
                _reemplazar(_escribe(ruta), ruta)
                self.soltar(self.listos)
                with self.hay_lugar:
                    self.listos += 1
                    self.hay_lugar.notify_all()
                contar()
        except BaseException:
            self.proc.kill()
            raise
        finally:
            self.codigo = self.proc.wait()
            with self.hay_lugar:
                self.hay_lugar.notify_all()
            # Lo que quedó a medias si se cayó (render/blender/seguidos.py).
            for f in Path(self.rutas[0]).parent.glob(f"tmp-{getattr(self.proc, 'pid', '')}-*"):
                f.unlink(missing_ok=True)


class _Grupo:
    """Los Blender que dibujan los cuadros de un tramo del video, y los procesos que les preparan las mallas. `cada`: los que
    dibuja un Blender, como mucho, antes de cerrarse y dejarle lo que falta a otro (None, todos)."""

    def __init__(self, aviso, nombre: str, total: int, tipo: str = "estudio", cada: int | None = None):
        self.aviso, self.nombre, self.total, self.cada = aviso, nombre, total, cada
        self.errores, self.abiertos, self.listos, self.t0 = [], [], 0, time.time()
        self.candado = threading.Lock()
        AV.marcar(aviso, "seccion", nombre=nombre, tipo=tipo, total=total)

    def contar(self) -> None:
        from .video import AVISO_CADA
        with self.candado:
            self.listos += 1
            n, seg = self.listos, (time.time() - self.t0) / self.listos
        # Con el avance de la cola (nudos/avance.py), el bloque que se reescribe; con otro aviso, una línea cada tanto.
        if AV.marcar(self.aviso, "cuadro"):
            return
        if n % AVISO_CADA == 0 or n == self.total:
            falta = seg * (self.total - n)
            self.aviso(f"  {self.nombre}: {n}/{self.total} cuadros ({100 * n / self.total:.0f} %), {seg:.1f} s cada uno, "
                       f"faltan {int(falta // 3600)} h {int(falta % 3600 // 60)} min")

    def fallo(self, e) -> None:
        """Sin una malla, Blender la esperaría ESPERA_MALLA: se corta todo."""
        self.errores.append(e)
        for b in self.abiertos:
            b.proc.kill()

    def al_terminar(self, hacer=None):
        """Lo que se le pone a una malla que se prepara: si falla, se corta; si no, `hacer` con lo que dio."""
        def revisar(f):
            try:
                r = f.result()
                if hacer is not None:
                    hacer(r)
            except BaseException as e:  # noqa: BLE001 (la vuelve a lanzar `dibujar`)
                self.fallo(e)
        return revisar

    def _cuidado(self, f, *a) -> None:
        try:
            f(*a)
        except BaseException as e:  # noqa: BLE001
            self.fallo(e)

    def _correr(self, pares: list) -> None:
        self.abiertos = [b for b, _ in pares]
        hilos = [threading.Thread(target=self._cuidado, args=(f, *a), daemon=True)
                 for b, dar in pares for f, a in ((dar, (b,)), (b.leer, (self.contar,)))]
        for h in hilos:
            h.start()
        for h in hilos:
            h.join()

    def dibujar(self, pendientes: list, abrir, cuantos: int = 1) -> None:
        """Dibuja los `pendientes` con `cuantos` Blender a la vez, que se los reparten por tandas. `abrir(parte, nombre,
        grupo)` abre uno con su parte y da (el _Blender, lo que le va dando las mallas). Con `cada`, van por trozos seguidos, y
        cada trozo empieza cuando los Blender del anterior ya se cerraron."""
        for i, trozo in enumerate(_trozos(list(pendientes), self.cada and self.cada * max(1, cuantos))):
            self._dibujar(trozo, abrir, cuantos, f"b{i}")
        AV.marcar(self.aviso, "seccion_lista")

    def _dibujar(self, pendientes: list, abrir, cuantos: int, cual: str) -> None:
        """Un trozo de `dibujar`. Si un Blender se cae, los demás siguen, y lo que le faltaba se vuelve a dibujar una vez, con uno
        solo."""
        from .blender import BlenderError
        from .video import VideoError
        partes = _repartir(pendientes, cuantos)
        for vuelta in range(2):
            self.abiertos = []
            try:
                pares = []
                for k, p in enumerate(partes):
                    pares.append(abrir(p, f"{cual}-{vuelta}{k}", self))
                    self.abiertos.append(pares[-1][0])
                self._correr(pares)
            except BaseException:
                for b in self.abiertos:
                    b.proc.kill()
                raise
            if self.errores:
                raise VideoError(f"{self.nombre}: no se pudo preparar o guardar un cuadro: {self.errores[0]}") from self.errores[0]
            caidos = [(b, p) for (b, _), p in zip(pares, partes) if not b.termino]
            if not caidos:
                return
            b = caidos[0][0]
            falta = [x for c, p in caidos for x in p[c.listos:]]
            # Si no dibujó ninguno, otra vez daría lo mismo.
            if vuelta or not any(c.listos for c, _ in pares):
                raise BlenderError(f"Blender no pudo dibujar {self.nombre} (código {b.codigo}):\n" + "\n".join(b.cola))
            self.aviso(f"  {self.nombre}: un Blender se cayó (código {b.codigo}); los {len(falta)} cuadros que le faltaban "
                       f"se vuelven a dibujar")
            partes = [falta]


def _trozos(lista: list, tope: int | None) -> list[list]:
    """La lista en trozos seguidos y parejos, de `tope` como mucho (None: uno solo). Parejos, para no volver a armar el lugar por
    los pocos que sobran."""
    n = -(-len(lista) // tope) if tope else 1
    return [lista[len(lista) * i // n:len(lista) * (i + 1) // n] for i in range(n)]


def _repartir(lista: list, n: int) -> list[list]:
    """La lista en n partes (o menos, si no alcanza), por tandas seguidas de TANDA: así van todas al mismo paso."""
    partes = [[x for i, x in enumerate(lista) if i // TANDA % max(1, n) == k] for k in range(max(1, n))]
    return [p for p in partes if p]


def _memoria_libre() -> int:
    """Los MB libres de la tarjeta, o 0 si no se sabe."""
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=30)
        return int(r.stdout.split()[0])
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        return 0


def cuantos_blender(practica: bool, tam, n: int) -> int:
    """Cuántos Blender a la vez dibujan n cuadros de `tam` píxeles, de «En la práctica» o del estudio y la mesa."""
    pedido = os.environ.get("NUDOS_BLENDERS", "").strip()
    if pedido:
        if not pedido.isdigit() or int(pedido) < 1:
            raise ArmadoError(f"NUDOS_BLENDERS tiene que ser un número entero, no «{pedido}».")
        return int(pedido)
    if practica or n < MINIMO_DOS:
        return 1
    pide = MEMORIA if tam[0] * tam[1] <= CUADRO_CHICO else MEMORIA_GRANDE
    return 2 if _memoria_libre() >= 2 * pide else 1


def _lote(info: dict, tam, fps: int, muestras, trabajos: list, ruta: Path, escena: Path) -> Path:
    from .video import CYCLES
    ajustes = {**info["ajustes"], "umbral": CYCLES["umbral_adaptativo"]}
    if muestras:
        ajustes["muestras"] = muestras
    from .dos_cuerdas_dibujo import lote as lote_cuerdas
    cuerdas = ([{"estilo": info["estilo"], "resaltado": info["resaltado"]}] if "cuerdas" not in info
               else lote_cuerdas(info["cuerdas"], info["resaltado"]))
    ruta.write_text(json.dumps({"ancho": tam[0], "alto": tam[1], "fps": fps, "motor": info["motor"], "ajustes": ajustes,
                                "aspecto": info["aspecto"], "escena": str(escena), "cuerdas": cuerdas,
                                "desenfoque": True, "obturador": 0.5, "trabajos": trabajos}), encoding="utf-8")
    return ruta


def blender(pendientes: list, info: dict, tam, fps: int, muestras, h: float, dos: bool, mallas, aviso=print,
            nombre: str = "", cuantos: int = 1, trenza: tuple[int, int] | None = None) -> None:
    """Dibuja con `cuantos` Blender a la vez los `pendientes`: (ruta, cuadro, lista, j, foco), con la
    velocidad de cada nodo sacada de la lista de su plano. Mientras dibujan, varios procesos
    preparan las mallas, a lo más ADELANTE cuadros por delante de cada uno, como `video.dibujar`. `trenza`: la malla de
    la cuerda (`TRENZA`; None, la de siempre)."""
    from concurrent.futures import ProcessPoolExecutor

    from . import blender as B
    from .dos_cuerdas_dibujo import de_cada_malla, piezas, preparar_mallas, vecinos
    from .video import (ADELANTE, GPU_VIDEO, _datos_camara, _iniciar_mallas, _preparar_malla, _procesos, tramos_de,
                        dibujada, velocidad_vista)
    if not pendientes:
        return
    with tempfile.TemporaryDirectory(prefix="nudos-armado-") as tmp:
        tmp = Path(tmp)
        esc = tmp / "escena.json"
        esc.write_text(json.dumps({"mallas": mallas, "mesa": info["mesa"], "fondo": info["fondo"], "luz": info["luz"]}),
                       encoding="utf-8")
        with ProcessPoolExecutor(_procesos(), mp_context=_Contexto(), initializer=_iniciar_mallas,
                                 initargs=(str(esc), B.APLASTAR)) as pool:
            reparto = info.get("cuerdas")   # varias cuerdas: una malla por cuerda (nudos/dos_cuerdas_dibujo.py)
            cuantas = 1 if reparto is None else len(de_cada_malla(reparto, "estilos"))

            def nombres_mallas(cual, k):
                if reparto is None:
                    return [{"malla": str(tmp / f"{cual}-{k:05d}.npz")}]
                return [{"malla": str(tmp / f"{cual}-{k:05d}-{j}.npz")} for j in range(cuantas)]

            def abrir(parte, cual, grupo):
                trabajos = [{"cuerdas": nombres_mallas(cual, k), "camara": _datos_camara(c.camara),
                             "foco": foco, "salida": str(_escribe(ruta)),
                             # En una falla con cuerpos, dónde va cada uno.
                             "cuerpos": {n: np.asarray(M, float).tolist() for n, M in (c.cuerpos or {}).items()}}
                            for k, (ruta, c, lista, j, foco) in enumerate(parte)]
                lote = _lote(info, tam, fps, muestras, trabajos, tmp / f"{cual}.json", esc)

                def soltar(k):
                    for m in trabajos[k]["cuerdas"]:
                        Path(m["malla"]).unlink(missing_ok=True)

                def dar(b):
                    for k, (ruta, c, lista, j, foco) in enumerate(parte):
                        if not b.lugar(k, ADELANTE):
                            return
                        X, s = dibujada(c, h)
                        vel = velocidad_vista(lista, j, fps, h) if lista is not None else np.zeros_like(X)
                        if reparto is not None:
                            f = pool.submit(preparar_mallas, piezas(X, h, c.resaltado, dos, reparto, vel, c.visible,
                                                                    vecinos(lista, j, fps)),
                                            [m["malla"] for m in trabajos[k]["cuerdas"]], h, c.cuerpos, trenza)
                            f.add_done_callback(grupo.al_terminar())
                            continue
                        f = pool.submit(_preparar_malla, np.asarray(X, np.float32), tramos_de(c, len(X), h, dos),
                                        trabajos[k]["cuerdas"][0]["malla"], h, vel, info["estilo"],
                                        None if c.visible is None and s[0] == 0 else s, c.cuerpos, *(() if trenza is None else (trenza,)))
                        f.add_done_callback(grupo.al_terminar())
                return _Blender(guion(info, mallas), lote, [p[0] for p in parte], soltar, GPU_VIDEO), dar
            _Grupo(aviso, nombre, len(pendientes)).dibujar(pendientes, abrir, cuantos)


# --------------------------------------------------------------------------
# «En la práctica»: el lugar de la utilería (T22c) con los cuadros del motor (T21e)
# --------------------------------------------------------------------------
CODIGO_PRACTICA = ("render/blender/utileria.py", "render/blender/seguidos.py", "render/blender/aspecto.py",
                   "render/blender/escena.py", "nudos/utileria.py", "nudos/pasto.py", "nudos/escenas.py", "nudos/blender.py",
                   "nudos/trenza.py", "nudos/aspecto.py")
MUESTRAS_PREVIA = 64      # las de «En la práctica» en la previa y su reel (Gabriel, 1 dic)
GPU_PRACTICA = "vulkan"   # con qué dibuja Blender «En la práctica» (video.GPU_VIDEO): medido el 1 dic, ver MEMORIA
# «En la práctica» de los 33, en el 4K y el reel: el enfoque sin temblor y 24 muestras, y el trazado de rayos se queda
# (Gabriel, «Todos menos el del trazado», 4 dic). Medido el 4 dic: los dos juntos, del 21 al 22 % menos de render, y el
# parpadeo del pasto no sube; a ciegas, Gabriel eligió 3 veces el ajuste, 1 la base y 8 sin diferencia (tasks/t/velocidad.md).
# Los dibuja GUION_UTILERIA_AJUSTES; los tres pilotos, como antes, con la misma huella en sus cuadros, y las previas, sin ellos.
AJUSTES_PRACTICA = {"muestras": 24, "sin_temblor": True}
GUION_UTILERIA_AJUSTES = "render/blender/utileria_ajustes.py"
# Y en las previas de los 33: cada cuadro, al doble de lado y con un cuarto de las muestras, y la composición lo achica al
# armar el video. Cada píxel que se ve junta las mismas 64 miradas de MUESTRAS_PREVIA, que son las que quitan el parpadeo del
# pasto, pero Blender pasa por la escena 16 veces y no 64: en la previa casi todo el tiempo se va en esas pasadas, y no en los
# píxeles (tasks/t/aspecto-videos.md). Los tres pilotos siguen como estaban.
PREVIA_PRACTICA = {"muestras": 16, "sin_temblor": True}
ESCALA_PREVIA = 2
# La luz de relleno de «En la práctica» de los 33 (Gabriel, «C, relleno fuerte», 22 dic): a la sombra llega 1 + RELLENO_33
# veces la de antes, sin tocar el sol (nudos/luz_practica.py). Va en todos los formatos, también en las previas, y por eso
# todos los de los 33 se dibujan con GUION_UTILERIA_AJUSTES. En los pilotos, la de siempre.
RELLENO_33 = 1.6
# El reflejo del pasto de los 33 (Gabriel, «Quítalo», 22 dic): con el de siempre, a contraluz sale casi blanco.
PASTO_BRILLO_33 = 0.0
CODIGO_PRACTICA_33 = (GUION_UTILERIA_AJUSTES, GUION_AJUSTES, GUION_CUERDA, "render/blender/luz_practica.py", "nudos/luz_practica.py",
                      "render/blender/por_partes.py")


def aspecto_practica(slug: str) -> dict:
    """Lo que «En la práctica» de un nudo le cambia al aspecto de su lugar: en los 33, su cuerda, la luz de relleno y
    el pasto sin brillo; en los pilotos, nada. El naranja, la cinta de la cuerda clara, la luz y el pasto los pone
    render/blender/luz_practica.py: el guion que dibuje tiene que importarlo."""
    return {} if slug in PILOTOS_HECHOS else {**_cuerda(slug), "relleno": RELLENO_33, "pasto_brillo": PASTO_BRILLO_33}


def _ajustes_practica(slug: str, formato: str) -> dict:
    """Los ajustes de «En la práctica» de un nudo en un formato: en los 33, AJUSTES_PRACTICA en el 4K y el reel y PREVIA_PRACTICA
    en las previas; en los pilotos, ninguno."""
    if slug in PILOTOS_HECHOS:
        return {}
    return dict(AJUSTES_PRACTICA if formato in FORMATOS_AJUSTES else PREVIA_PRACTICA)


def _tam_practica(slug: str, formato: str) -> tuple[int, int]:
    """A qué tamaño dibuja Blender «En la práctica»: el del formato y, en las previas de los 33, ESCALA_PREVIA veces."""
    from .video import FORMATOS
    k = 1 if slug in PILOTOS_HECHOS or formato in FORMATOS_AJUSTES else ESCALA_PREVIA
    return tuple(k * x for x in FORMATOS[formato]["tam"])


def _muestras_practica(formato: str) -> int:
    """Las de «En la práctica»: las del motor del video y, en las previas, MUESTRAS_PREVIA. El césped es más fino que un
    píxel de la previa, y con las 16 de los demás capítulos Gabriel veía parpadear lo que en el video no parpadea (30 nov).
    Con las 32 del video, la pata pasa del límite (2,0 de 255 contra 1,7), y con 64 queda en 1,3."""
    from .aspecto import MOTOR_VIDEO, motor_y_muestras
    return MUESTRAS_PREVIA if formato.startswith("previa") else motor_y_muestras(MOTOR_VIDEO)[1]


def _base_practica(mo, slug: str) -> str:
    """La base de la huella de los cuadros de «En la práctica»: el código que los dibuja, el formato y
    la huella de los cuadros del motor (`video.practica`). En los 33, también sus ajustes (`_ajustes_practica`), su aspecto
    (`aspecto_practica`) y el código que los pone; en los pilotos, la de antes."""
    from . import practica33 as D33, utileria as U
    from .video import _codigo, _huella
    aspecto = aspecto_practica(slug)
    extra = [_ajustes_practica(slug, mo.formato), aspecto, _codigo(*CODIGO_PRACTICA_33)] if aspecto else []
    if slug not in U.LUGAR_DE:                  # en su lugar de nudos/lugares.py
        extra.append(_codigo(*D33.CODIGO))
    return _huella("practica", _codigo(*CODIGO_PRACTICA), mo.formato, _tam_practica(slug, mo.formato), _muestras_practica(mo.formato),
                   (mo.practica or {}).get("huella"), GPU_PRACTICA, *extra)


def _clave_practica(c, base: str) -> str:
    from .video import _huella
    cam = c.camara
    return _huella(int(c.practica), np.round(np.asarray(cam["pos"], float), 4),
                   np.round(np.asarray(cam["target"], float), 4), round(float(cam["fov"]), 4), base)


_AP = _LUGAR = None       # en cada proceso que prepara: la aplicación y su lugar


def _iniciar_practica(ap: dict, clave: str) -> None:
    global _AP, _LUGAR
    from . import utileria as U
    _AP, _LUGAR = ap, U.lugar(clave)


def _preparar_tanda(ks: list, carpeta: str) -> list:
    from . import utileria as U
    return U.preparar_cuadros(_LUGAR, _AP, [(k, "", "") for k in ks], Path(carpeta))["trabajos"]


def _dar_tanda(parte: list, hechos: list, ruta: Path, mas: dict | None = None) -> None:
    """Le deja a Blender una tanda ya preparada: cada cuadro con su cámara, dónde se escribe y lo suyo de `mas`, por ruta. Va
    con otro nombre y se renombra, para que no la lea a medias."""
    por_k = {t["k"]: t for t in hechos}
    out = [{**por_k[c.practica], **(mas or {}).get(r, {}), "salida": str(_escribe(r)),
            "camara": {"pos": [float(x) for x in c.camara["pos"]], "mira": [float(x) for x in c.camara["target"]],
                       "fov": float(c.camara["fov"])}} for r, c in parte]
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(json.dumps(out), encoding="utf-8")
    tmp.replace(ruta)


def _dibujar_practica(modelo, mo, rr, falta, aviso=print) -> None:
    """Los cuadros de «En la práctica» que faltan, con render/blender/utileria.py (T22c): el lugar se arma una vez
    (`utileria.preparar`, sin lo que mueve el motor) y en cada cuadro cambian la cuerda, la cumbrera quieta, el toldo
    con sus ojales y las cuerdas de sus esquinas (`utileria.preparar_cuadros`), con la cámara del video. Mientras
    Blender dibuja, varios procesos arman las mallas por tandas, a lo más ADELANTE_PRACTICA cuadros por delante, y
    cada tanda se borra al terminar de dibujarla. Lo que se prepara va en NUDOS_CUADROS. La escena de uno de los 33 va
    igual, en su lugar de nudos/lugares.py (nudos/practica33.py)."""
    from concurrent.futures import ProcessPoolExecutor

    from . import practica33 as D33, utileria as U
    from .aspecto import AJUSTES_MOTOR, MOTOR_VIDEO, motor_y_muestras
    from .video import RAIZ, _procesos, carpeta_cuadros
    pend, vistos = [], set()
    for p in mo.planos:
        if p.tipo != "practica":
            continue
        for j, c in enumerate(mo.cuadros[p.desde:p.hasta]):
            r = rr[p.desde + j]
            if r in falta and r not in vistos:
                vistos.add(r)
                pend.append((Path(r), c))
    if not pend:
        return
    slug = modelo.spec.slug
    tam = _tam_practica(slug, mo.formato)
    trabajo, mas = carpeta_cuadros(slug) / f"practica-{mo.formato}", {}
    shutil.rmtree(trabajo, ignore_errors=True)
    if slug in U.LUGAR_DE:
        l = U.lugar(U.LUGAR_DE[slug])
        datos = U.preparar(l, trabajo / "mallas", aviso, dinamico=True, slug=slug)
        # Sin cuadros, lo que no cambia entre ellos: la lona.
        datos["cuadros"] = U.preparar_cuadros(l, mo.practica, [], trabajo / "cuadros")
        iniciar, con, preparar_tanda = _iniciar_practica, (mo.practica, l.clave), _preparar_tanda
        guion_blender = U.RENDER_UTILERIA if slug in PILOTOS_HECHOS else RAIZ / GUION_UTILERIA_AJUSTES
    else:
        escena = modelo.spec.video.aplicacion.escena
        datos, fijo, suyo = D33.preparar(mo.practica, escena, slug, [(c.practica, c.camara) for _, c in pend], trabajo,
                                         tam[0] / tam[1], aviso)
        mas = {r: x for (r, _), x in zip(pend, suyo)}
        iniciar, con, preparar_tanda, guion_blender = D33.iniciar, (mo.practica, escena, fijo), D33.tanda, D33.GUION
    datos["aspecto"] = {**datos["aspecto"], **aspecto_practica(slug)}
    datos["tomas"] = []
    motor, _ = motor_y_muestras(MOTOR_VIDEO)
    aj = _ajustes_practica(slug, mo.formato)
    ajustes = {**AJUSTES_MOTOR[motor], "muestras": _muestras_practica(mo.formato), **aj}
    with ProcessPoolExecutor(min(_procesos(), PROCESOS_PRACTICA), mp_context=_Contexto(), initializer=iniciar,
                             initargs=con) as pool:
        def abrir(parte, nombre, grupo):
            carpeta = trabajo / nombre
            carpeta.mkdir(parents=True)
            tandas = [parte[a:a + TANDA] for a in range(0, len(parte), TANDA)]
            cuadros = {**datos["cuadros"], "trabajos": [{"tanda": str(carpeta / f"{i:05d}.json"), "cuantos": len(t)}
                                                        for i, t in enumerate(tandas)]}
            lote = carpeta / "lote.json"
            lote.write_text(json.dumps({"motor": motor, "ajustes": ajustes, "ancho": tam[0], "alto": tam[1],
                                        "salida": str(carpeta), "lugares": [{**datos, "cuadros": cuadros}]}),
                            encoding="utf-8")

            def soltar(k):
                if (k + 1) % TANDA == 0 or k + 1 == len(parte):
                    shutil.rmtree(carpeta / f"{k // TANDA:05d}", ignore_errors=True)

            def dar(b):
                for i, t in enumerate(tandas):
                    if not b.lugar(i * TANDA, ADELANTE_PRACTICA):
                        return
                    f = pool.submit(preparar_tanda, list(dict.fromkeys(c.practica for _, c in t)),
                                    str(carpeta / f"{i:05d}"))
                    f.add_done_callback(grupo.al_terminar(
                        lambda hechos, t=t, i=i: _dar_tanda(t, hechos, carpeta / f"{i:05d}.json", mas)))
            return _Blender(guion_blender, lote, [r for r, _ in parte], soltar, GPU_PRACTICA), dar
        cada = CADA_BLENDER if mo.formato in FORMATOS_AJUSTES else CADA_BLENDER_PREVIA
        _Grupo(aviso, f"{slug}, {mo.formato}, En la práctica", len(pend), "practica", cada).dibujar(
            pend, abrir, cuantos_blender(True, tam, len(pend)))
    shutil.rmtree(trabajo, ignore_errors=True)


# --------------------------------------------------------------------------
# La composición de cada cuadro
# --------------------------------------------------------------------------
_ULTIMO: tuple = (None, None)


def recorte(im: Image.Image, zoom: float, escala: float, tam) -> Image.Image:
    """El cuadro de un render quieto acercado `zoom` en la composición: el render mide `escala`
    veces el cuadro, y se toma su centro, de 1/zoom de su tamaño, llevado al tamaño del cuadro."""
    W, H = im.size
    k = escala / max(zoom, 1e-9)
    # El render se redondea a px pares: la caja nunca pasa de su borde.
    w, h = min(W, tam[0] * k), min(H, tam[1] * k)
    caja = ((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2)
    return im.resize(tuple(tam), Image.Resampling.LANCZOS, box=caja)


def vidrio(im: Image.Image, mascara: Image.Image, pos, radio: float) -> Image.Image:
    """El vidrio esmerilado: el cuadro desenfocado (`radio` px) y más saturado, solo bajo la forma
    del vidrio (`mascara`, en gris, puesta en `pos`)."""
    x, y = int(pos[0]), int(pos[1])
    W, H = im.size
    m = int(math.ceil(3 * radio))
    caja = (max(0, x - m), max(0, y - m), min(W, x + mascara.width + m), min(H, y + mascara.height + m))
    if caja[2] <= caja[0] or caja[3] <= caja[1]:
        return im
    zona = im.crop(caja)
    borroso = ImageEnhance.Color(zona.filter(ImageFilter.GaussianBlur(radio))).enhance(SATURA_VIDRIO)
    forma = Image.new("L", zona.size, 0)
    forma.paste(mascara, (x - caja[0], y - caja[1]))
    im.paste(Image.composite(borroso, zona, forma), caja[:2])
    return im


def _componer(args) -> str:
    """Un cuadro del video: el render (acercado, si es quieto) con el color del video (nudos/color.py), la
    viñeta y el grano de T20b, el vidrio desenfocado bajo las tarjetas y las tarjetas encima, que no
    llevan el color. Lo escribe en RGB crudo en `crudo`."""
    global _ULTIMO
    from . import color
    from .aspecto import posproceso_video
    ruta, zoom, escala, indice, tarjeta, mascara, radio, tam, crudo = args
    clave = (ruta, color.huella())
    if _ULTIMO[0] != clave:
        with Image.open(ruta) as im:
            _ULTIMO = (clave, color.revelar(im.convert("RGB")))
    base = _ULTIMO[1]
    if escala is not None:
        base = recorte(base, zoom, escala, tam)
    elif base.size != tuple(tam):
        base = base.resize(tuple(tam), Image.Resampling.LANCZOS)
    im = posproceso_video(base, indice)
    if mascara is not None:
        with Image.open(mascara[0]) as m:
            im = vidrio(im, m.convert("L"), mascara[1], radio)
    if tarjeta is not None:
        im = im.convert("RGBA")
        with Image.open(tarjeta[0]) as t:
            im.alpha_composite(t.convert("RGBA"), tuple(int(v) for v in tarjeta[1]))
    Path(crudo).write_bytes(im.convert("RGB").tobytes())
    return crudo


def _codificar_tramo(args_cuadros: list, tam, fps: int, salida: Path, procesos: int) -> None:
    """Compone los cuadros de un tramo en varios procesos y los codifica en orden, sin pérdida
    (FFV1, en YUV 4:2:0 BT.709, que es lo que ve el codificador final)."""
    from collections import deque
    from concurrent.futures import ProcessPoolExecutor

    from .video import COLOR, ETIQUETAS
    tmp = salida.with_suffix(".tmp.mkv")
    orden = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{tam[0]}x{tam[1]}",
             "-r", str(fps), "-i", "-", "-an",
             "-vf", f"scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,{ETIQUETAS}",
             "-c:v", "ffv1", "-level", "3", "-g", "1", "-slices", "12", "-slicecrc", "0", *COLOR, str(tmp)]
    with tempfile.TemporaryDirectory(prefix="nudos-tramo-") as carpeta:
        args = iter([(*a, str(Path(carpeta) / f"c{k:06d}.rgb")) for k, a in enumerate(args_cuadros)])
        proc = subprocess.Popen(orden, stdin=subprocess.PIPE)
        try:
            with ProcessPoolExecutor(procesos, mp_context=_Contexto()) as pool:
                en_vuelo = deque()

                def lanzar():
                    a = next(args, None)
                    if a is not None:
                        en_vuelo.append(pool.submit(_componer, a))

                for _ in range(EN_VUELO * procesos):
                    lanzar()
                while en_vuelo:
                    crudo = Path(en_vuelo.popleft().result())
                    proc.stdin.write(crudo.read_bytes())
                    crudo.unlink()
                    lanzar()
            proc.stdin.close()
        except BrokenPipeError:
            pass
        if proc.wait() != 0:
            raise ArmadoError(f"ffmpeg no pudo codificar {salida.name}")
    tmp.replace(salida)


def _codificar_video(archivos: list, formato: str, tam, fps: int, salida: Path, cortado) -> bool:
    """El video de los intermedios `archivos`, uno detrás del otro, con los ajustes del formato. Codifica los que ya
    están y espera los que faltan, así que al terminar de dibujar falta poco. Los mismos cuadros que uniéndolos
    (con un solo hilo, x264 da el mismo archivo). False si se cortó: `cortado()` dice cuándo."""
    from .video import COLOR, ETIQUETAS, _codificar
    # Con menos prioridad: que no le quite el procesador a Blender ni a las mallas.
    baja = {"creationflags": getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)}
    crudo = ["-f", "rawvideo", "-pix_fmt", "yuv420p"]
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", *crudo, "-s", f"{tam[0]}x{tam[1]}", "-r", str(fps),
                             "-colorspace", "bt709", "-color_range", "tv", "-i", "-", "-an", "-vf", ETIQUETAS,
                             "-pix_fmt", "yuv420p", *_codificar(formato), *COLOR, "-r", str(fps), "-movflags", "+faststart",
                             str(salida)],
                            stdin=subprocess.PIPE, **baja)
    entero = False
    try:
        for r in archivos:
            while not r.exists():
                if cortado():
                    return False
                time.sleep(ESPERA)
            with subprocess.Popen(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(r), "-an", *crudo, "-"],
                                  stdout=subprocess.PIPE, **baja) as lee:
                while trozo := lee.stdout.read(1 << 22):
                    if cortado():
                        return False
                    proc.stdin.write(trozo)
            if lee.returncode != 0:
                raise ArmadoError(f"ffmpeg no pudo leer {r.name}")
        proc.stdin.close()
        entero = proc.wait() == 0
        if not entero:
            raise ArmadoError(f"ffmpeg no pudo codificar {salida.name}")
        return True
    except OSError as e:
        raise ArmadoError(f"ffmpeg no pudo codificar {salida.name}: {e}") from e
    finally:
        if not entero:
            proc.kill()
            proc.wait()
            try:
                proc.stdin.close()
            except OSError:
                pass     # lo que no alcanzó a leer
            salida.unlink(missing_ok=True)


# --------------------------------------------------------------------------
# El video
# --------------------------------------------------------------------------
def _carpetas(slug: str, formato: str) -> tuple[Path, Path, Path]:
    from .video import carpeta_cuadros
    base = carpeta_cuadros(slug) / f"completo-{formato}"
    return base, base / "tarjetas", base / "tramos"


def armar(modelo, mo, salida: Path, mallas, aviso=print) -> dict:
    """Arma el video del montaje `mo` en `salida` (sin audio): tarjetas, renders, tramos y el
    video. Da un informe con los tiempos. Si `salida` ya está con lo mismo que entra (la «entrada» de su sello), no
    dibuja nada. Con un sello de antes, sin «entrada», dibuja las tarjetas y comprueba la imagen: si es la del sello, le
    agrega lo que entra sin abrir Blender."""
    from . import color
    from . import tarjetas as T
    from .video import FORMATOS, _codificar, _huella, _procesos, COLOR
    slug = modelo.spec.slug
    F = FORMATOS[mo.formato]
    tam, fps = F["tam"], F["fps"]
    css_f = "vertical" if F["css"][0] < F["css"][1] else "horizontal"
    carpeta, c_tarjetas, c_tramos = _carpetas(slug, mo.formato)
    informe = {"cuadros": len(mo.cuadros), "segundos": round(mo.duracion, 2)}
    t0 = time.time()
    h_tarj = T.huella_video(mo.tarjetas, css_f, tam, fps, len(mo.cuadros))
    # 0. Las rutas y los tramos, y si el video ya está con lo mismo que entra (la «entrada» de su sello): lo que decide el
    # sello de la imagen (`sello`), con la huella de las tarjetas en lugar de dónde va cada una, que se sabe al dibujarlas
    # (la misma huella, el mismo lugar, como en `tarjetas.guardadas`). En 4K y en el reel la carpeta de las tarjetas se
    # borra al terminar, y sin esto Edge y Blender volvían a dibujar todo para llegar a «ya está armado» (el as de guía
    # en 4K, unas 5 h, el 3 dic).
    rr, quietos, escenas = rutas(modelo, mo, mallas, carpeta)
    radio = DESENFOQUE_VIDRIO * tam[0] / F["css"][0]
    n = len(mo.cuadros)
    largo = max(1, int(round(TRAMO * fps)))
    tramos = [(a, min(n, a + largo)) for a in range(0, n, largo)]
    informe["tramos"] = len(tramos)
    ruta_sello = salida.with_suffix(".imagen.json")
    hecho = _leer(ruta_sello)
    entrada = _huella([r.name for r in rr], [round(c.zoom, 6) for c in mo.cuadros], largo, ARMADO, color.huella(), radio,
                      SATURA_VIDRIO, list(tam), fps, h_tarj, _codificar(mo.formato), COLOR)
    if salida.exists() and hecho.get("entrada") == entrada:
        AV.marcar(aviso, "dibujo", cuadros={}, tramos=len(tramos), hechos=len(tramos))
        aviso(f"  {salida.name}: ya está armado con lo mismo que entra; no se dibuja nada")
        if mo.formato not in GUARDA:
            shutil.rmtree(carpeta, ignore_errors=True)     # lo que dejó una corrida cortada, como al terminar
        informe.update(imagen=hecho.get("imagen"), minutos=round((time.time() - t0) / 60, 1))
        return informe
    for c in (carpeta, c_tarjetas, c_tramos):
        c.mkdir(parents=True, exist_ok=True)
    # 1. Las tarjetas. Si todavía no están, Edge las dibuja mientras Blender dibuja los cuadros; pero si ya hay tramos,
    # antes: sin ellas no se sabe cuáles sirven, y en 4K los cuadros de un tramo hecho ya se borraron. Con un sello de
    # antes, sin lo que entra (los de los pilotos, 2 y 3 dic), también antes: con ellas se comprueba su imagen sin Blender.
    viejo = salida.exists() and "imagen" in hecho and "entrada" not in hecho
    tarj = T.guardadas(h_tarj, c_tarjetas) or {}
    a_la_vez = not tarj and not viejo and (mo.formato in GUARDA or not any(c_tramos.glob("t*.mkv")))

    def poner_tarjetas():
        tt = time.time()
        tarj.update(T.dibujar_video(mo.tarjetas, css_f, F["css"], tam, fps, len(mo.cuadros), c_tarjetas,
                                    procesos=max(1, min(4, _procesos() // 2)), aviso=aviso))
        informe["tarjetas_s"] = round(time.time() - tt, 1)

    if not a_la_vez:
        poner_tarjetas()

    # 2. Los tramos.
    def args_de(i):
        c = mo.cuadros[i]
        e = tarj.get(i)
        tarjeta = None if e is None else (str(c_tarjetas / f"t{i:06d}.png"), (e[0], e[1]))
        mascara = None if (e is None or e[2] is None) else (str(c_tarjetas / f"v{i:06d}.png"), tuple(e[2]))
        escala = quietos[c.quieto]["escala"] if c.quieto is not None else None
        return (str(rr[i]), float(c.zoom), escala, i, tarjeta, mascara, radio, tuple(tam))

    def huella_tramo(a, b):
        return _huella([rr[i].name for i in range(a, b)], [round(mo.cuadros[i].zoom, 6) for i in range(a, b)],
                       [tarj.get(i) for i in range(a, b)], ARMADO, color.huella(), radio, SATURA_VIDRIO, list(tam), fps,
                       h_tarj)

    huellas: list = []
    archivos: list = []

    def nombrar_tramos():
        huellas.extend(huella_tramo(a, b) for a, b in tramos)
        archivos.extend(c_tramos / f"t{k:04d}-{h}.mkv" for k, h in enumerate(huellas))
        informe["tramos_hechos"] = sum(r.exists() for r in archivos)

    def sello():
        return _huella(huellas, _codificar(mo.formato), COLOR)

    if not a_la_vez:
        nombrar_tramos()
    if viejo and hecho["imagen"] == sello():
        # No es a ciegas: es la comprobación de `codificar`, hecha antes de Blender y no después (Gabriel, 3 dic).
        AV.marcar(aviso, "dibujo", cuadros={}, tramos=len(tramos), hechos=len(tramos))
        aviso(f"  {salida.name}: ya está armado, con la imagen de su sello; se le agrega lo que entra, sin abrir Blender")
        ruta_sello.write_text(json.dumps({**hecho, "entrada": entrada}), encoding="utf-8")
        if mo.formato not in GUARDA:
            shutil.rmtree(carpeta, ignore_errors=True)
        informe.update(imagen=hecho["imagen"], minutos=round((time.time() - t0) / 60, 1))
        return informe
    faltan = [k for k in range(len(tramos)) if a_la_vez or not archivos[k].exists()]
    usados_por: dict = {}
    for k in faltan:
        a, b = tramos[k]
        for i in range(a, b):
            usados_por.setdefault(rr[i], set()).add(k)
    # 3. Lo que falta dibujar: solo lo de los tramos que faltan.
    falta_render = {r for r in usados_por if not (r.exists() and r.stat().st_size > 0)}
    de_practica = {rr[i] for p in mo.planos if p.tipo == "practica" for i in range(p.desde, p.hasta)} & falta_render
    AV.marcar(aviso, "dibujo", cuadros={"estudio": len(falta_render) - len(de_practica), "practica": len(de_practica)},
              tramos=len(tramos), hechos=len(tramos) - len(faltan))
    aviso(f"  {slug}, {mo.formato}: {n} cuadros en {len(tramos)} tramos, faltan {len(faltan)} tramos y "
          f"{len(falta_render)} cuadros por dibujar")
    # 4. El hilo que arma los tramos en cuanto tienen sus cuadros, y 5, el que codifica el video con los que ya están. En el 4K
    # y el reel, el segundo espera a que termine «En la práctica», y ella a las tarjetas (`_dibujar_lo_que_falta`).
    estado = {"error": None, "hecho": 0, "tarjetas": threading.Event(), "practica": threading.Event()}
    if not (de_practica and mo.formato in FORMATOS_AJUSTES):
        estado["practica"].set()
    tmp = salida.with_suffix(".tmp.mp4")

    def codificar():
        try:
            if salida.exists() and hecho.get("imagen") == sello():
                aviso(f"  {salida.name}: ya está armado")
                estado["ya"] = True
                return
            salida.parent.mkdir(parents=True, exist_ok=True)
            if not _esperar("practica", estado):
                return
            if _codificar_video(archivos, mo.formato, tam, fps, tmp, lambda: estado["error"] is not None):
                estado["codificado"] = True
        except Exception as e:  # noqa: BLE001 (se informa en el hilo principal)
            estado["error"] = estado["error"] or e

    hilo_video = threading.Thread(target=codificar, daemon=True, name="armar-video")

    def armar_tramos():
        try:
            if a_la_vez:
                poner_tarjetas()
                nombrar_tramos()
            estado["tarjetas"].set()
            hilo_video.start()
            esperan = {k: {rr[i] for i in range(*tramos[k])} for k in faltan}
            while esperan:
                # El primero que ya tiene todos sus cuadros: no siempre se dibujan en el orden del video.
                k = next((k for k, q in esperan.items() if all(r.exists() for r in q)), None)
                if estado["error"] is not None:
                    return
                if k is None:
                    time.sleep(ESPERA)
                    continue
                (a, b), necesarios = tramos[k], esperan.pop(k)
                if not archivos[k].exists():
                    _codificar_tramo([args_de(i) for i in range(a, b)], tam, fps, archivos[k], max(1, _procesos() // 2))
                estado["hecho"] += 1
                AV.marcar(aviso, "tramo", k=k)
                # Los cuadros que ya no usa ningún tramo que falte, fuera (en 4K pesan 33 MB cada uno).
                if mo.formato not in GUARDA:
                    for r in necesarios:
                        usados_por[r].discard(k)
                        if not usados_por[r]:
                            r.unlink(missing_ok=True)
        except Exception as e:  # noqa: BLE001 (se informa en el hilo principal)
            estado["error"] = estado["error"] or e

    hilo = threading.Thread(target=armar_tramos, daemon=True, name="armar-tramos")
    hilo.start()
    t1 = time.time()
    try:
        _dibujar_lo_que_falta(modelo, mo, mallas, rr, quietos, escenas, falta_render, aviso, estado)
    except BaseException as e:
        estado["error"] = estado["error"] or RuntimeError("se cortó el dibujo")
        aviso(f"  {slug}, {mo.formato}: se cortó el dibujo ({str(e).splitlines()[:1]}); se espera a lo que se está armando")
        raise
    finally:
        # Con un error, los dos lo ven y se cortan; hay que esperarlos: si no, siguen con su ffmpeg abierto y lo que se
        # escribe se cruza con lo que arme la próxima vez.
        hilo.join()
        hilo_video.join() if hilo_video.ident is not None else None
    if estado["error"] is not None:
        raise ArmadoError(f"no se pudo armar el video: {estado['error']}")
    informe["render_s"] = round(time.time() - t1, 1)
    if estado.get("codificado"):
        tmp.replace(salida)
        hecho = {"imagen": sello(), "cuadros": n, "fecha": datetime.datetime.now().isoformat(timespec="seconds")}
    if estado.get("codificado") or estado.get("ya"):
        # Con lo que entra, la próxima vez se sabe sin dibujar. Uno sellado antes de que el sello lo trajera lo recibe
        # aquí, con su imagen ya comprobada, y con su fecha.
        ruta_sello.write_text(json.dumps({**hecho, "entrada": entrada}), encoding="utf-8")
    informe["imagen"] = sello()
    if mo.formato not in GUARDA:
        shutil.rmtree(carpeta, ignore_errors=True)
    informe["minutos"] = round((time.time() - t0) / 60, 1)
    return informe


def _leer(ruta: Path) -> dict:
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _esperar(que: str, estado: dict) -> bool:
    """Espera a lo que marca `estado[que]`. False si antes hubo un error."""
    while not estado[que].wait(ESPERA):
        if estado["error"] is not None:
            return False
    return True


def _dibujar_lo_que_falta(modelo, mo, mallas, rr, quietos, escenas, falta, aviso, estado) -> None:
    """Primero los cuadros quietos (un lote por escena y escala), después los que se mueven, un lote
    por cada tramo seguido de una misma escena, en el orden del video, y de última «En la práctica».

    En el 4K y el reel, «En la práctica» va antes que el lote más largo (el estudio). Es la que más memoria pide, y va sin Edge y
    sin el x264 del video, que tiene 2,1 GB en uso y no los suelta aunque no tenga qué codificar (medido el 25 dic): espera a las
    tarjetas, y el x264 empieza al terminar ella, así que codifica mientras se dibuja lo que queda."""
    from .video import FORMATOS
    F = FORMATOS[mo.formato]
    dos = modelo.spec.plantilla is not None
    # Los quietos.
    grupos: dict = {}
    for clave, q in quietos.items():
        if q["ruta"] in falta:
            grupos.setdefault((q["quieto"].escena, q["escala"], "" if q["quieto"].mallas is None and q.get("cielo") is None else clave), []).append(q)
    for (escena, escala, _), lista in sorted(grupos.items()):
        tam = (int(round(F["tam"][0] * escala / 2) * 2), int(round(F["tam"][1] * escala / 2) * 2))
        from .video import Cuadro
        pend = [(q["ruta"], Cuadro(q["quieto"].X, 0, "pausa", q["quieto"].resaltado, camara=q["quieto"].camara,
                                   visible=q["quieto"].visible, cinta=getattr(q["quieto"], "cinta", True),
                                   firme=getattr(q["quieto"], "firme", None)),
                 None, 0, q["foco"]) for q in lista]
        propias = lista[0]["quieto"].mallas
        blender(pend, _con_cielo(escenas[escena], lista[0].get("cielo")), tam, F["fps"], F["muestras"], mo.h, dos,
                mallas if propias is None else propias, aviso,
                f"{modelo.spec.slug}, {mo.formato}, cuadros quietos ({escena})", trenza=TRENZA.get(mo.formato))
    # Los que se mueven, por tramos seguidos de la misma escena, la misma utilería, la misma luz y el mismo cielo.
    from .aspecto import focos
    corridas: list = []
    for p in mo.planos:
        lista = mo.cuadros[p.desde:p.hasta]
        if not lista or lista[0].quieto is not None or p.tipo == "practica":
            continue
        luz = _luz(modelo.spec, escenas, p, lista)
        cual = (p.escena, _nombres(p), luz, _cielo(modelo.spec, escenas, p, mo))
        if corridas and corridas[-1][0] == cual:
            corridas[-1][1].append(p)
        else:
            corridas.append((cual, [p]))
    lotes = []
    for cual, planos in corridas:
        pend, vistos = [], set()
        for p in planos:
            lista = mo.cuadros[p.desde:p.hasta]
            fs = focos(lista, F["fps"])
            for j, c in enumerate(lista):
                r = rr[p.desde + j]
                if r in falta and r not in vistos:
                    vistos.add(r)
                    pend.append((r, c, lista, j, fs[j]))
        lotes.append((cual, planos, pend))

    antes = "practica" in estado and not estado["practica"].is_set()
    largo = [lotes.pop(max(range(len(lotes)), key=lambda i: len(lotes[i][2])))] if antes and lotes else []
    for lote in [*lotes, None, *largo]:         # None: «En la práctica»
        if estado.get("error") is not None:
            return
        if lote is None:
            if antes and not estado["tarjetas"].is_set():
                aviso(f"  {modelo.spec.slug}, {mo.formato}: «En la práctica» espera a que terminen las tarjetas")
                if not _esperar("tarjetas", estado):
                    return
            _dibujar_practica(modelo, mo, rr, falta, aviso)
            if antes:
                estado["practica"].set()
            continue
        (escena, _, luz, cielo), planos, pend = lote
        info = escenas[escena] if luz is None else {**escenas[escena], "luz": luz}
        blender(pend, _con_cielo(info, cielo), F["tam"], F["fps"], F["muestras"], mo.h, dos,
                mallas_de(mallas, planos[0]), aviso,
                f"{modelo.spec.slug}, {mo.formato}, {escena} ({', '.join(dict.fromkeys(p.capitulo for p in planos))})",
                cuantos_blender(False, F["tam"], len(pend)), trenza=TRENZA.get(mo.formato))


# --------------------------------------------------------------------------
# El sonido
# --------------------------------------------------------------------------
class _Visto:
    """Un cuadro como lo oye el foley: lo que se ve de la cuerda y la cámara con la que se ve."""
    __slots__ = ("X", "fase", "camara")

    def __init__(self, X, fase, camara):
        self.X, self.fase, self.camara = X, fase, camara


def _paso_cuerda(X) -> float:
    """La distancia entre los nodos de la cuerda: la de «En la práctica» no es la de la ficha."""
    d = np.linalg.norm(np.diff(np.asarray(X, float), axis=0), axis=1)
    return float(np.median(d)) if len(d) else 0.2


def _para_oir(mallas, p, c) -> list:
    """Las mallas contra las que se oye la cuerda de un plano: las suyas o, con un cuerpo que se mueve, solo
    las de ese cuerpo, en cuyo marco se la oye."""
    suyas = mallas_de(mallas, p)
    return [m for m in suyas if m.get("cuerpo") in c.cuerpos] if p.cuerpos and c.cuerpos else suyas


def _oida(v, c) -> tuple:
    """La cuerda y la cámara como se oyen: con un cuerpo que se mueve, en su marco, donde lo puso el motor."""
    from .cuerpos_video import en_su_marco
    return en_su_marco(v.X, v.camara, c.para_oir) if c.cuerpos else (v.X, v.camara)


def pista(modelo, mo, mallas, aviso=print):
    """La pista del video (`mezcla.pista`): todas las voces, las tarjetas, el golpe, el foley del
    motor en el paso a paso, los soplidos de la cámara en cada plano, la canción del nudo, con sus
    capítulos ya en el pulso, y en «En la práctica», el ambiente del campamento y el viento en la lona."""
    from . import foley as FO
    from . import mezcla as MZ
    from . import musica as M
    from . import rafagas as RF
    from .montaje import equivalente
    from .video import visto
    sonidos = []
    for p in mo.planos:
        lista = mo.cuadros[p.desde:p.hasta]
        if len(lista) < 3:
            continue
        vistos = [_Visto(visto(c, mo.h)[0], c.fase, equivalente(c.camara, c.zoom)) for c in lista]
        nuevos = FO.de_la_camara(vistos, mo.fps)
        if p.tipo == "pasos":
            nuevos += FO.del_motor(vistos, mo.fps, mo.h, mallas)
        elif p.tipo == "anima":
            # El error, la falla y el paso correcto suenan como el paso a paso; la cámara rápida del
            # nudo terminado con el error, no (sería un chorro de roces): ahí va la música sola.
            j = 0
            while j < len(vistos):
                if vistos[j].fase == "terminar":
                    j += 1
                    continue
                k = j
                while k < len(vistos) and vistos[k].fase != "terminar":
                    k += 1
                if k - j >= 3:
                    vs = vistos[j:k]
                    if p.cuerpos:
                        # Con un cuerpo que se mueve, la cuerda se oye en su marco, sobre su madera.
                        marcos = [_oida(v, c) for v, c in zip(vs, lista[j:k])]
                        vs = [_Visto(X, v.fase, cam) for v, (X, cam) in zip(vs, marcos)]
                    for s in FO.del_motor(vs, mo.fps, mo.h, _para_oir(mallas, p, lista[j])):
                        s.t += j / mo.fps
                        nuevos.append(s)
                j = k
        elif p.tipo == "practica":
            # El crujido y el roce de la carga, en lo que va a velocidad real (el nudo que se tensa, el
            # viento): la cámara rápida sería un chorro de roces. La cuerda cruje como al apretarla.
            from .apoyo import sonidos as apoyos
            from .planos import lugar_de, para_oir
            for a, b in p.real or []:
                oidos = [para_oir(mo.practica, c.practica, c.camara) for c in mo.cuadros[a:b]]
                vs = [_Visto(X, "apretar", cam) for X, cam in oidos]
                # En el viento la cuerda no suena: rozaba y crujía sin parar (Gabriel, 30 nov).
                calla = RF.CALLA if RF.sopla(mo.practica, [c.practica for c in mo.cuadros[a:b]]) else ()
                for s in FO.del_motor(vs, mo.fps, _paso_cuerda(vs[0].X), ()):
                    if s.tipo not in calla:
                        s.t += (a - p.desde) / mo.fps
                        nuevos.append(s)
            # Y lo que se apoya (las ollas en la mesa, las tazas y la olla en la repisa), cuando toca.
            nuevos += apoyos(mo.cuadros, mo.fps, p, mo.practica, lugar_de(modelo.spec))
        for s in nuevos:
            s.t += p.desde / mo.fps
        sonidos += nuevos
    capitulos = [M.Capitulo(c, a, b) for c, a, b in mo.capitulos]
    # Las voces estimadas (`montaje.Estimada`) no tienen audio: el video sale sin voz.
    dichos = [MZ.Dicho(d.t, d.locucion) for d in mo.dichos if getattr(d.locucion, "audio", None) is not None]
    return MZ.pista(mo.duracion, capitulos=capitulos, golpe=mo.golpe, slug=modelo.spec.slug,
                    dichos=dichos, eventos=mo.eventos, sonidos=sonidos, ambiente=tramos_de_practica(mo),
                    viento=RF.tramos(mo), aviso=aviso)


def tramos_de_practica(mo) -> list[tuple[float, float]]:
    """Los tramos (s) de «En la práctica» con su escena dibujada (no su hueco): los que llevan el ambiente."""
    return [(p.desde / mo.fps, p.hasta / mo.fps) for p in mo.planos if p.tipo == "practica"]


# --------------------------------------------------------------------------
# Un nudo, de punta a punta
# --------------------------------------------------------------------------
NOMBRES = {"horizontal": "{slug}-4k.mp4", "vertical": "{slug}-vertical.mp4", "previa": "{slug}-previa.mp4",
           "previa-vertical": "{slug}-previa-vertical.mp4"}


def hacer(modelo, previa: bool = False, solo: str | None = None, aviso=print, estimadas: bool = False,
          con_ondas: bool = False) -> dict:
    """El video completo de un nudo ya construido con el motor (T22b): lo ata (o lee su atado),
    genera las voces (o, con `estimadas`, usa lo que durarían, sin voz), lo monta, lo arma y le
    pega la pista. Con `previa`, el video y el reel en 960 × 540 y 540 × 960 a 30 cuadros por
    segundo; si no, en 4K y en 1080 × 1920 a 60, con la copia del visor. Con `solo`, «horizontal» o «vertical»,
    hace nada más ese, también en la previa. Escribe también los
    subtítulos (.srt) y la descripción con los capítulos para YouTube. Si la cuerda se arruga en ondas,
    la previa lo avisa y el 4K se detiene antes de dibujar, salvo con `con_ondas`."""
    from . import guion as G
    from . import lado
    from . import mezcla as MZ
    from . import montaje as MO
    from .prueba_atar import mallas_anfitrion
    from .video import VideoError, al_repositorio, atar, carpeta_videos, errores, ondas_del_atado, practica
    slug = modelo.spec.slug
    os.environ["NUDOS_MOTOR"] = "1"
    if modelo.fallas:
        raise VideoError(f"{slug}: el nudo tiene fallas con el motor:\n  " + "\n  ".join(modelo.fallas))
    formatos = [({"horizontal": "previa", "vertical": "previa-vertical"}[f] if previa else f, f == "vertical")
                for f in ("horizontal", "vertical") if solo in (None, f)]
    AV.marcar(aviso, "formatos", lista=[f for f, _ in formatos])
    t0 = time.time()
    tramos, _ = atar(modelo)
    fallas = [f for t in tramos for f in t.fallas]
    if fallas:
        raise VideoError(f"{slug}: el atado tiene fallas:\n  " + "\n  ".join(fallas))
    ondas = ondas_del_atado(slug, tramos)
    if ondas and not previa and not con_ondas:
        raise VideoError("la cuerda se arruga en ondas; no se dibujó nada (con --con-ondas se dibuja igual):\n  "
                         + "\n  ".join(ondas))
    for o in ondas:
        aviso(f"  OJO, ondas: {o}")
    # El error con imagen atado y usado (T21e), si el motor ya lo arma; si no, su hueco.
    err = errores(modelo, aviso=aviso)
    # «En la práctica» con el motor y la utilería (T21e y T22c), si su escena la tiene; si no, su hueco.
    pr = practica(modelo, aviso=aviso, mover_tela=False)
    informe = {"slug": slug, "segundos_atar": round(time.time() - t0, 1),
               "errores": "animados" if err is not None else "hueco",
               "practica": "con la utilería" if pr is not None else "hueco", "ondas": ondas}
    partes = G.revisado(modelo.spec)
    reel = G.reel(modelo.spec, por_que=True)   # «por-que» la usa el reel que sin ella no llega a 45 s
    if estimadas:
        voces_video, voces_reel = MO.voces_estimadas(partes), MO.voces_estimadas(reel)
    else:
        voces_video, voces_reel = MO.voces(partes, aviso), MO.voces(reel, aviso)
    dest = carpeta_videos(slug)
    dest.mkdir(parents=True, exist_ok=True)
    mallas = mallas_anfitrion(modelo)
    for formato, vertical in formatos:
        t1 = time.time()
        AV.marcar(aviso, "formato", formato=formato)
        mo = (MO.montar_reel(modelo, tramos, formato, voces_reel, errores=err, practica=pr) if vertical
              else MO.montar(modelo, tramos, formato, voces_video, partes, errores=err, practica=pr))
        lado.poner(modelo, mo, mallas, aviso=aviso)       # la tarjeta de cada paso, del lado libre (los 33)
        if vertical and mo.duracion > G.REEL_LARGO:
            aviso(f"  OJO, reel largo: dura {mo.duracion:.0f} s, más de {G.REEL_LARGO:.0f}")
        salida = dest / NOMBRES[formato].format(slug=slug)
        inf = armar(modelo, mo, salida, mallas, aviso)
        p = pista(modelo, mo, mallas, aviso)
        MZ.pegar(salida, p)
        inf.update({"ruta": str(salida), "mb": round(salida.stat().st_size / 1e6, 1), "lufs": round(p.lufs, 2),
                    "pico_dbtp": round(p.pico, 2), "ambiente": p.ambiente, "viento": p.viento,
                    "capitulos": [(c, round(a, 2), round(b, 2)) for c, a, b in mo.capitulos],
                    "camara": {k: v for k, v in MO.camara_por_plano(mo).items() if k != "planos"},
                    "minutos": round((time.time() - t1) / 60, 1)})
        if not vertical:
            # <slug>.srt y <slug>-youtube.txt los del 4K; los de la previa llevan su nombre.
            base = dest / (slug if formato == "horizontal" else salida.stem)
            Path(f"{base}.srt").write_text(MO.srt(mo.dichos), encoding="utf-8")
            Path(f"{base}-youtube.txt").write_text(MO.youtube(mo, modelo.spec), encoding="utf-8")
            (dest / f"{base.name}.montaje.json").write_text(json.dumps({
                "capitulos": mo.capitulos, "pasos": mo.pasos, "golpe": mo.golpe,
                "dichos": [{"t": d.t, "clave": d.clave, "segundos": round(float(d.locucion.segundos), 3)} for d in mo.dichos],
                "planos": [{"capitulo": q.capitulo, "escena": q.escena, "tipo": q.tipo, "desde": q.desde / mo.fps,
                            "hasta": q.hasta / mo.fps, "pendiente": q.pendiente} for q in mo.planos]},
                ensure_ascii=False, indent=1), encoding="utf-8")
        if formato == "horizontal":
            v = dest / f"{slug}-visor.mp4"
            mb = visor(salida, v, *mo.pasos)
            inf["visor"] = {"mb": round(mb, 1), "ruta": str(v)}
            al_repositorio(slug, v, mb)
        informe[formato] = inf
        aviso(f"  {salida}: {inf['segundos']} s, {inf['mb']} MB, en {inf['minutos']} min")
        AV.marcar(aviso, "formato_listo")
    return informe


# --------------------------------------------------------------------------
# La copia del visor: solo el paso a paso
# --------------------------------------------------------------------------
FPS_VISOR = 30


def visor(origen: Path, salida: Path, desde: float, hasta: float, tope: float | None = None) -> float:
    """El capítulo del paso a paso del video en 4K, para el visor: 1920 × 1080 a FPS_VISOR cuadros
    por segundo, en dos pasadas para que quepa en `tope` MB sin perder detalle, con su audio (que
    entra y sale en medio segundo). Da los MB."""
    from .video import COLOR, ETIQUETAS, TOPE_VISOR, VideoError
    tope = TOPE_VISOR if tope is None else tope
    dura = max(1.0, hasta - desde)
    kbps_audio = 128
    kbps = int((tope * 0.94 * 8e6 / dura - kbps_audio * 1000) / 1000)
    if kbps < 300:
        raise VideoError(f"el paso a paso dura {dura:.0f} s: no cabe en {tope} MB")
    tmp = salida.with_suffix(".tmp.mp4")
    with tempfile.TemporaryDirectory(prefix="nudos-visor-") as carpeta:
        log = str(Path(carpeta) / "pasada")
        comun = ["-ss", f"{desde:.3f}", "-to", f"{hasta:.3f}", "-i", str(origen),
                 "-vf", f"scale=1920:1080:flags=lanczos,fps={FPS_VISOR},{ETIQUETAS}", "-c:v", "libx264", "-preset", "slow",
                 "-profile:v", "high", "-level", "4.2", "-b:v", f"{kbps}k", "-maxrate", f"{int(kbps * 1.8)}k",
                 "-bufsize", f"{int(kbps * 3)}k", "-g", str(2 * FPS_VISOR), "-pix_fmt", "yuv420p", *COLOR,
                 "-passlogfile", log]
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", *comun, "-pass", "1", "-an", "-f", "mp4",
                        os.devnull], check=True)
        af = f"afade=t=in:st=0:d=0.5,afade=t=out:st={max(0.0, dura - 0.5):.3f}:d=0.5"
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", *comun, "-pass", "2", "-af", af,
                        "-c:a", "aac", "-b:a", f"{kbps_audio}k", "-movflags", "+faststart", str(tmp)], check=True)
    mb = tmp.stat().st_size / 1e6
    tmp.replace(salida)
    if mb > tope:
        raise VideoError(f"{salida.name} pesa {mb:.1f} MB; el tope del visor es {tope} MB.")
    return mb
