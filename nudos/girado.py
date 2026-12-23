"""El palo girado de la ficha: el error de un amarre en el que, con los palos en su lugar, no se
distingue el flojo del bien hecho (el trípode; Gabriel, 30 nov, la C de las que vio).

Una mano empuja de lado la punta de un palo, con la física de las fallas (`fisica.cuerpos`): el palo
se abre GRADOS y la cuerda floja lo sigue, sin que nada se atraviese. Es solo la imagen `error` de la
ficha: el modelo, el `modelo.json` y el visor se quedan con el flojo de los palos en su lugar, y la
imagen del bien hecho no cambia.

La pose tarda unos minutos, así que se guarda. La saca la orden `python -m nudos girar <slug>` (con el
motor, `python -m nudos --motor girar <slug>`), y se guarda con su huella: los puntos del error, el
anfitrión, lo que dice GIRADOS y el código que la hace (este archivo y la física; no el que dibuja).
`imprimir` la lee de ahí; si no está, o si algo cambió, la ficha no se saca y dice qué orden correr. Una
prueba corta (tests/test_girado.py) avisa si las guardadas ya no son las del código. No entra en el
cierre de `construir` ni en el de `animar`: cambiarla no vuelve a construir ni a atar nada.

Unidades: diámetros (8 mm), newtons y segundos.
"""
from __future__ import annotations

import hashlib
import math
import os
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

from . import cache


class GiradoError(Exception):
    """El palo no se pudo girar como pide la ficha."""


@dataclass(frozen=True)
class Giro:
    """Qué palo se abre (su índice, de menor a mayor «y»), hacia dónde se empuja su punta de +x en «y»,
    y cuánto gira."""
    palo: int
    hacia: float
    grados: float = 7.5


# Los nudos que llevan el palo girado en la imagen de su error. En el trípode, hasta los 7,5° la cuerda
# conserva los cruces y la secuencia declarada; a los 8,3°, la comprobación, que supone los palos
# paralelos, ya no la reconoce.
GIRADOS = {"amarre-tripode": Giro(palo=0, hacia=-1.0)}

MADERA = 500.0          # kg/m³: pino
D = 0.008               # m
PUNTA = 0.9             # la mano empuja a esta parte de medio palo
VELOCIDAD, FUERZA = 8.0, 20.0   # d/s y N
RECORRIDO = 5.0         # d
MAXIMO = 2.0            # s
CONTACTO = 30.0         # N: lo más que se espera en un contacto, para la barrera

_PROPIO = Path(__file__).read_bytes()   # este archivo, tal como se cargó


def lleva(spec) -> bool:
    """Si la imagen del error de este nudo lleva un palo girado."""
    return spec.slug in GIRADOS and spec.error is not None and spec.error.variante == "floja"


def carpeta() -> Path:
    """Donde se guardan las poses: `girados`, dentro de la de los modelos (NUDOS_MODELOS)."""
    return cache.carpeta() / "girados"


def _codigo():
    """El código que hace la pose: este archivo y el cierre de la física, con NUDOS_MOTOR. Sin el cierre de
    `escena`, que solo dibuja: con él, la huella cambiaba con NUDOS_CHROME o con un arreglo de la impresión."""
    codigo = cache.huella_codigo("nudos.fisica.cuerpos")
    if codigo is None:
        raise GiradoError("el código cambió después de que empezó la orden: vuelve a correrla")
    h = hashlib.sha256(codigo.encode())
    h.update(_PROPIO)
    return h


def origen(spec) -> str:
    """De qué código y de qué especificación sale la pose. Va guardado con ella, para saber si está al día sin
    construir el modelo (`al_dia`)."""
    h = _codigo()
    h.update(repr((spec.huella, GIRADOS[spec.slug])).encode())
    return h.hexdigest()


def al_dia(spec) -> bool | None:
    """Si hay una pose guardada del código de ahora, con o sin el motor según NUDOS_MOTOR. None si nunca se ha
    guardado ninguna de este nudo en esta computadora."""
    guardadas, hoy = sorted(carpeta().glob(f"{spec.slug}-*.npz")), origen(spec)
    for f in guardadas:
        try:
            with np.load(f) as z:
                if "origen" in z.files and str(z["origen"]) == hoy:
                    return True
        except (OSError, ValueError):
            continue
    return False if guardadas else None


def huella(modelo) -> str:
    """La de lo que da la pose: la cuerda del error, el anfitrión, el giro y el código."""
    h = _codigo()
    h.update(repr((modelo.spec.slug, modelo.spec.anfitrion, GIRADOS[modelo.spec.slug])).encode())
    h.update(np.ascontiguousarray(modelo.error.puntos, np.float64).tobytes())
    return h.hexdigest()


def ruta(modelo) -> Path:
    return carpeta() / f"{modelo.spec.slug}-{huella(modelo)[:32]}.npz"


def leer(modelo) -> tuple[np.ndarray, np.ndarray] | None:
    """La cuerda y la matriz del palo, si ya están guardadas con la huella de ahora."""
    try:
        with np.load(ruta(modelo)) as z:
            return z["cuerda"], z["matriz"]
    except (OSError, KeyError, ValueError):
        return None


def falta(spec) -> str:
    """Lo que dice la ficha cuando no está la pose."""
    return (f"{spec.slug}: falta la pose del error con el palo girado, o la guardada es de antes de un cambio. "
            f"Sácala con: python -m nudos --motor girar {spec.slug} (unos minutos; sin --motor, si la ficha se "
            "saca sin él)")


def giro(matriz) -> float:
    """Los grados que giró el palo alrededor de la vertical."""
    return math.degrees(math.atan2(matriz[1, 0], matriz[0, 0]))


def simular(puntos, anfitrion, g: Giro, registro=None):
    """Los cuadros de la mano que empuja la punta del palo, hasta que gira lo que pide `g` o se acaba el
    tiempo: el `Movido`, el cuerpo y los palos quietos."""
    from .anfitrion import solido
    from .fisica.atar import FPS
    from .fisica.contacto import DHAT, DMIN, EPS_ROCE, cilindro
    from .fisica.cuerpos import ARRANCA, Cuerpo, Empuje, inercia_cilindro, mover
    from .fisica.integrador import GRAVEDAD
    from .fisica.usar import Mano
    X = np.asarray(puntos, float)
    so = solido(anfitrion)
    y, zc, r, L = so.ys[g.palo], so.zc, so.radio, so.largo
    adentro = r - (DMIN + DHAT / 2 - 0.5)
    peso = MADERA * math.pi * r * r * L * D ** 3 * 9.81
    mano = Empuje((PUNTA * L / 2, y, zc), (0.0, g.hacia, 0.0), VELOCIDAD, FUERZA, recorrido=RECORRIDO, desde=ARRANCA)
    c = Cuerpo(cilindro((0, y, zc), (1, 0, 0), adentro, L, lados=64, anillos=41), peso,
               inercia_cilindro(peso * D / GRAVEDAD, r, L, 0), (0, y, zc), corre=[(0, 1, 0)], gira=[(0, 0, 1)],
               empujes=[mano], freno=0.05)
    quietos = [cilindro((0, v, zc), (1, 0, 0), adentro, L, lados=64, anillos=31)
               for k, v in enumerate(so.ys) if k != g.palo]
    n = len(X)
    # Las dos puntas de la cuerda quedan donde están.
    puntas = [Mano(np.arange(2), (0, 0, 1), 0.0, 1e4, 0.0), Mano(np.arange(n - 2, n), (0, 0, 1), 0.0, 1e4, 0.0)]
    m = mover(X, [c], int(round(MAXIMO * FPS)), manos=puntas, quietos=quietos, mesa=0.0, fuerza=CONTACTO,
              eps_roce=EPS_ROCE, arranca=ARRANCA, registro=registro,
              parar=lambda i, x, cs: abs(giro(cs[0].matriz)) >= g.grados)
    return m, c, quietos


def secuencia_de(modelo, puntos):
    """Los cruces de la cuerda, en el mapa de los palos en su lugar, como los comprueba el paso del error:
    (los que tiene, los declarados)."""
    from .libre import relajar
    from .plantillas import pasos as P
    from .plantillas.floja import inflar
    s = modelo.spec
    g = P.geometria(s)
    n = s.error.paso
    c = g.cuerda()
    previo = s.pasos[n - 2].hasta if n > 1 else None
    t, X, h, s_ctrl, zonas, declarada, quietos, solido, penetracion = P._trazado(n, g, c, s.pasos[n - 1].hasta, previo)
    hitos = {k: float(s_ctrl[i]) for k, i in c.c.hitos.items() if i <= t.fin}
    X0 = relajar(X, h, anfitrion=solido, gravedad=np.zeros(len(X), bool), pasadas_largo=P.PASADAS_LARGO, quietos=quietos)
    Y, de = inflar(X0, h, hitos, float(s_ctrl[t.fin]), solido, quietos, getattr(g.plantilla, "tipo", ""))
    if len(Y) != len(puntos):
        raise GiradoError(f"{s.slug}: la cuerda del error tiene {len(puntos)} puntos y la plantilla da {len(Y)}")
    zn = P.zonas_materiales(de, zonas)
    r = P._resultado(n, np.asarray(puntos, float), h, declarada, modelo.error.resaltado,
                     buscar=lambda Q: g.buscar(Q, h, zn, t), medir=P._medir(n, solido, penetracion))
    return r.secuencia, r.esperada


def hacer(modelo, aviso=print) -> Path:
    """Gira el palo, comprueba la pose y la guarda con su huella: que gire lo que se pide, que nada quede
    a menos de dmin ni se atraviese de un cuadro al siguiente, y que la cuerda conserve la secuencia
    declarada. Da dónde quedó."""
    from .fisica.cuerpos import comprobar
    s = modelo.spec
    if not lleva(s):
        raise GiradoError(f"{s.slug} no lleva el palo girado (nudos/girado.py, GIRADOS)")
    if modelo.fallas or modelo.error is None:
        raise GiradoError(f"{s.slug}: el nudo tiene fallas:\n  " + "\n  ".join(modelo.fallas))
    g = GIRADOS[s.slug]
    destino = ruta(modelo)   # antes de simular: si el código acaba de cambiar, no se podría guardar

    def registro(i, x, cs):
        if i % 15 == 0:
            aviso(f"  cuadro {i}: gira {abs(giro(cs[0].matriz)):.1f}°")

    m, c, quietos = simular(modelo.error.puntos, s.anfitrion, g, registro)
    M, X = m.matrices[0][-1], m.X[-1]
    fallas = comprobar(m, [c], quietos, 0.0)
    if abs(giro(M)) < g.grados:
        fallas.append(f"el palo gira {abs(giro(M)):.1f}° y debía girar {g.grados}°")
    tiene, declarada = secuencia_de(modelo, X)
    if tiene != declarada:
        fallas.append(f"con el palo a {abs(giro(M)):.1f}°, la cuerda ya no tiene la secuencia declarada")
    if fallas:
        raise GiradoError(f"{s.slug}, con el palo girado:\n  " + "\n  ".join(fallas))
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_name(f"{destino.stem}.{os.getpid()}.tmp.npz")
    np.savez_compressed(tmp, cuerda=np.asarray(X, float), matriz=np.asarray(M, float), origen=origen(s))
    os.replace(tmp, destino)
    aviso(f"  el palo gira {abs(giro(M)):.1f}° en {len(m.X) - 1} cuadros; guardado en {destino}")
    return destino


def escena(modelo, par: dict, pose) -> dict:
    """La escena de la imagen del error con el palo girado: la de `par` (el paso bien hecho y el error,
    `exportar.datos_escena`), con la cuerda de la pose y el palo donde quedó, y encuadrada como `par`:
    el bien hecho de al lado se ve igual que siempre."""
    from .anfitrion import solido
    from .exportar import _paso_de_plantilla
    X, M = pose
    g = GIRADOS[modelo.spec.slug]
    so = solido(modelo.spec.anfitrion)
    c = np.array([0.0, so.ys[g.palo], so.zc])
    d = np.asarray(M, float)[:3, :3] @ c + np.asarray(M, float)[:3, 3] - c
    giros = [None] * len(so.ys)
    giros[g.palo] = {"angulo": round(math.radians(giro(np.asarray(M))), 6), "x": round(float(d[0]), 4),
                     "y": round(float(d[1]), 4)}
    paso = _paso_de_plantilla(modelo.spec, replace(modelo.error, puntos=np.asarray(X, float)))
    paso.pop("dedos", None)
    return {**par, "anfitrion": {**par["anfitrion"], "giros": giros}, "pasos": [par["pasos"][0], paso],
            "encuadra": par["pasos"]}
