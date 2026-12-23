"""El nudo terminado apretado (T7c): una geometría aparte, solo para las dos vistas del nudo
terminado, con la cuerda ajustada como queda de verdad. Los pasos no cambian.

Al relajar un paso (nudos/libre.py), cada tramo conserva su largo, así que el último paso
queda flojo. Aquí la cuerda se acorta dentro del nudo, como si se tirara de sus cabos, y
después de cada poco se deshacen los choques. Es el método con que se calculan los nudos
apretados (SONO, «shrink on no overlaps»): ningún tramo atraviesa a otro, así que ningún
cruce cambia. Se parte del último paso ya relajado.

Cada punto de la cuerda pertenece a una de tres partes, según dónde estaba en el último paso:
- el nudo: lo que está a menos de DISTANCIA_NUDO, sobre la mesa, de algún cruce. Es lo
  único que se acorta;
- la cola: cada cuerda después de su último cruce, que es su chicote. No se acorta ni se
  sujeta: conserva su largo y el nudo la arrastra;
- lo sujeto: el resto, como el firme lejos del nudo o la gaza grande del as de guía. Se queda
  donde está, como si lo sostuvieras con las manos. La cuerda que se quita del nudo es la
  que sale por ahí, fuera de la imagen.
Con cuerdas de distinto grosor, la más delgada se ajusta alrededor de las más gruesas, que son
más rígidas y conservan su forma: lo que de ellas está en el nudo queda sujeto.

Se aprieta por rondas. En cada una, la cuerda se acorta (cada punto del nudo se acerca al
medio entre sus vecinos, que es lo que hace una cuerda al tensarla, y no puede estirarse), se
suelta (sin acortar y sin gravedad, para que el nudo recupere el largo que necesita para no
chocar) y se vuelve a muestrear a paso parejo. Al soltar, el nudo no tiene corrección de
largo: si se le impidiera encogerse, la cuerda comprimida se pandearía en dientes de sierra.
Cada punto recuerda dónde estaba en el último paso (su coordenada material), así que su
parte y, sobre un poste, si va sobre él no cambian aunque la cuerda se acorte. Después de
cada ronda la cuerda se comprueba como un paso, y el apretado es la ronda más apretada que
cumple la secuencia y los límites. Si ninguna los cumple, es el último paso tal cual, así que
el apretado nunca agrega fallas.

El nudo por detrás apretado no es el apretado volteado: al voltearlo, la relajación de un
paso (que choca a 1,0 y no a HOLGURA) lo estiraba y apoyaba la gruesa de la vuelta de escota
sobre la delgada con radio 0,83. Es el nudo por detrás de siempre (el último paso volteado y
relajado), apretado igual, con la secuencia invertida.

Un nudo de plantilla no se aprieta: su plantilla ya traza la cuerda tensa.

Un anillo que da vueltas a otra cuerda (el cordino del prusik) tampoco se aprieta así: con las rondas,
las vueltas quedaban separadas como en el paso, y de verdad quedan lado a lado. Es una forma ya
calculada (nudos/anillo_apretado.py), que se comprueba como un paso; si algo falla, se ve.

Con la opción del motor (T15d), el apretado es el modo 2 del motor (nudos/fisica/asentar.py,
`apretar`): el último paso asentado, con las manos de nudos/fisica/manos.py (`para_apretar`)
tirando fuerte. Se comprueba como un paso, y sus fallas sí cuentan: el motor no busca la ronda que
cumple, así que si algo falla, se ve. Sirve con cualquier anfitrión (T15f).

Los nudos de AJUSTES llevan algo propio, y van siempre con estas rondas, también con el motor. En el
tensor ajustable, una mano corre el remate por el firme hasta tocar las vueltas: al acortar la cuerda
no se arrima solo, porque la vuelta no corre por el firme. En la silla de bombero y el nudo aguja, los
dedos juntan el nudo hacia su medio mientras se tira de la cuerda, como con las manos. En los dos
pescadores, una mano por cuerda lleva las vueltas a su lugar, una al lado de la otra, y los dos nudos
hasta tocarse. En la vuelta de escota, la mano cierra la gaza de la gruesa, y la delgada se ciñe a ella.
Los de AJUSTES_FICHA lo llevan solo en la ficha impresa: con el motor y en el video, van como si no tuvieran fila.
"""
from __future__ import annotations

from typing import Callable

import numpy as np

from .cruces import encima, encontrar_cruces, ocurrencias
from .libre import Reparto, Resultado, _colisiones, _limitar_curva, _resultado
from .spec import Paso, Spec

DISTANCIA_NUDO = 6.0   # diámetros, sobre la mesa, desde algún cruce del último paso
# Mientras se aprieta, dos tramos chocan a 1,12 veces la suma de sus radios. Una cuerda
# que abraza a otra del mismo grosor se dobla con radio 1,0, así que un nudo apretado del
# todo queda al borde del límite de curvatura (0,9). Con esta holgura, las vueltas quedan
# con radio de 0,91 o más: en una cuerda de 8 mm es 1 mm de luz.
HOLGURA = 1.12
RONDAS = 30
ITERACIONES_ACORTAR = 20   # por ronda, acortando
ITERACIONES_SOLTAR = 40    # por ronda, sin acortar ni gravedad
TENSION = 0.25             # cuánto se acerca cada punto del nudo al medio de sus vecinos
CURVA = 0.35               # cuánto acerca `_limitar_curva` al medio de sus vecinos un punto que dobla de más, cada vez
GRAVEDAD = 0.003           # cuánto cae por iteración lo que no está sujeto, mientras se acorta
FIJOS = 3                  # los primeros puntos de cada firme no se mueven, como al relajar
CORRECCIONES = 3           # vueltas de curva, choques, mesa y largo por iteración
PASADAS_LARGO = 8          # correcciones de largo en cada una

# Los nudos que llevan algo propio al apretarse, uno por fila (Gabriel, 22 dic, al revisar los terminados). Van siempre con
# estas rondas: también con el motor, y en el video (`animar.animar_apretado`), que termina igual que la ficha. Cada fila
# puede llevar:
# - `rondas`: cuántas, en vez de RONDAS;
# - `ultima`: queda la última ronda que cumple, y no la más corta (`_gana`). Es para los nudos en que el remate llega a su
#   lugar cuando la cuerda ya no se acorta;
# - `junta`: una mano corre el remate por el firme (`_remate`, `_mano`). En las primeras `rondas`, `corre` d por iteración
#   (0,01 son 0,6 d por ronda), hasta que choca con lo demás; en las que siguen, `sigue` d, para sostenerlo contra ello
#   mientras el nudo se cierra. Deja de llevar la cuerda en los `borde` d antes del remate. Con `pases`, después de las
#   primeras `rondas` lleva todo lo que hay desde esos pases por un cruce, contados desde la punta. Con `chicote`, el
#   chicote va con la vuelta de la que sale, a esos d del último cruce (`_con_su_vuelta`);
# - `cola`: cuánto chicote queda, por lo menos, después del último cruce (d). Si al apretarse queda menos, sale más cuerda
#   por él (`_con_cola`): en el video corre por el nudo. En una sola cuerda;
# - `sostiene`: lo que en el último paso queda a más de esos d del medio del nudo, a lo largo de x, está sujeto. Es para
#   las gazas que quedan a menos de DISTANCIA_NUDO de un cruce: las rondas se las comían;
# - `lazo`: también queda sujeto lo que, entre el primer cruce y el último, pasa de esa y. Es para el lazo de un nudo
#   corredizo, que si nadie lo sostiene se sale del nudo;
# - `tira`: de cuántas puntas se tira: 1, del firme; 2, también de la otra, en un nudo de dos firmes. Van tensas hasta el
#   nudo, y la cuerda queda derecha de lo sujeto al cruce más cercano (`_derechos`). Con `rectas`, solo el firme y esos
#   tramos, en d a lo largo del último paso;
# - `dedos`: aprietan el nudo hacia su medio, a lo largo de `eje`: `corre` d por iteración en lo que está a `ancho` d o más
#   de él, y menos hacia el medio, para no doblar la cuerda. Dejan de llevarla en los `borde` d antes del primer cruce.
#   Con `chicote`, como en `junta`;
# - `peina`: en un nudo de dos cuerdas, cada una enrollada sobre las dos, una mano por cuerda lleva cada pasada a su lugar
#   (`_peina`): derecha, a `paso` d de la otra de su misma cara y con el mismo orden que en el último paso, y las dos
#   cuerdas hasta tocarse en el medio. `orden` son los d que dejan entre sí una pasada de arriba y una de abajo: con menos,
#   se tapan y aparecen cruces de más. Un punto corre lo sumo `corre` d por iteración, y la mano deja de llevar la cuerda
#   en los `borde` d antes de la primera pasada;
# - `gaza`: la mano cierra la gaza de la cuerda más gruesa, que si no conserva su forma (`_partes`), en las primeras
#   `rondas` (`_cierra`): la punta, hasta `cierra` de su ancho, y más allá de ella, donde la delgada la rodea, hasta
#   `cuello`, como la deja el motor. Encoge también los últimos `tramo` d de la gaza, hacia su firme. Los dos lados quedan
#   donde la mano los pone, y la que cede es la delgada: suelta, la gruesa se doblaba en un punto con radio 0,7 o la gaza
#   se daba vuelta. `lomo` alisa la altura con que la gruesa pasa sobre la delgada, para que suba y baje de a poco;
# - `rigidez`: cuánto se resiste la cuerda a doblarse en un solo punto (`_rigidez`). Sin ella, con una mano que la
#   lleva, el radio de curvatura sube y baja de un punto al siguiente (0,7 y 2,5) y pocas rondas cumplen;
# - `chicote`: cada chicote queda de `largo` d después de su último cruce. La cuerda que suelta el nudo sale por él hasta
#   ahí, y el resto, por el firme (`_alarga`). Con `junto`, dobla de a poco hasta seguir al firme de la otra cuerda, que
#   sale por el mismo lado; si no, sigue derecho;
# - `holgura`: a cuánto chocan dos tramos, en vez de HOLGURA. Más cerca de 1, las vueltas quedan más juntas;
# - `curva`: cuánto se corrige la curva cada vez, en vez de CURVA. Con 0,35, la corrección dobla de más los puntos vecinos y
#   la cuerda queda en un zigzag fino: con una holgura chica, pocas rondas cumplen la curva mínima (en el as de guía por
#   delante, 15 de 75; con 0,2, 72).
AJUSTES: dict[str, dict] = {
    # El remate, junto a las dos vueltas (Gabriel, después de atarlo: «el nudo que se hace con el chicote al final queda
    # completamente pegado a la vueltas no separado»): quedaba a unos 6 d. Si la mano lo suelta, vuelve 0,3 d hacia
    # afuera y queda luz; si lo sostiene con 0,006, las vueltas se encaraman unas en otras. Con la cola, el chicote no queda
    # más corto que antes de pegarlo (4,5 d por delante y 4,6 por detrás): quedaba en 2,1 y 3,0.
    "tensor-ajustable": {"junta": {"rondas": 14, "corre": 0.01, "sigue": 0.0025, "borde": 1.5}, "cola": 4.8},
    # Los tres, de la revisión de los 36 terminados (Gabriel, 22 dic: «le falta apretarlos más»).
    # El centro, cerrado alrededor de la base de la gaza: a las 30 rondas todavía se estaba cerrando.
    "mariposa-alpina": {"rondas": 75, "tira": 2},
    # El centro cerrado y los cotes junto a él, como dice la ficha («Cierra el cote junto al nudo»), sin perder las gazas.
    "silla-de-bombero": {"rondas": 42, "sostiene": 14.0, "tira": 2,
                         "dedos": {"eje": "x", "corre": 0.002, "ancho": 7.0, "borde": 5.0}},
    # Las vueltas de arriba y las de abajo, juntas: si los dedos las sueltan, se vuelven a abrir. Pasada la ronda 30, la
    # última vuelta de abajo se descuelga.
    "nudo-aguja": {"rondas": 28, "tira": 1, "dedos": {"eje": "y", "corre": 0.002, "ancho": 2.6, "borde": 1.5}},
    # El último cote, junto a las otras vueltas (Gabriel, 22 dic: «el ultimo nudo que se hace, queda junto al resto del nudo
    # al apretar»): quedaba a 2 d. Pasada la ronda 24, las vueltas aplastan la diagonal.
    "ballestrinque-doble": {"rondas": 20, "dedos": {"eje": "x", "corre": 0.002, "ancho": 3.0, "borde": 1.5, "chicote": 3.0}},
    # Los dos cotes, juntos y contra el palo: primero el de afuera contra el otro, y después los dos por el firme. Con la
    # ronda más corta (la 20) todavía quedaban a 2 o 3 d del palo.
    "media-llave-y-dos-cotes": {"rondas": 40, "ultima": True, "tira": 1,
                                "junta": {"rondas": 12, "corre": 0.005, "sigue": 0.003, "borde": 3.0, "chicote": 0.5,
                                          "pases": 8}},
    # El nudo de arriba cerrado y la cuerda derecha hasta el palo; el lazo queda afuera, que es el que se jala para soltarlo.
    "tensor": {"rondas": 32, "tira": 2, "lazo": 21.5, "rectas": ((73, 86), (31, 38), (102, 107), (115, 122))},
    # Los tres de dos cuerdas (Gabriel, 22 dic: «las vueltas del pescador doble quedan más juntas y apretadas, similar al
    # prusik, y el resto que no mencioné le falta apretarlos más»). Con más rondas solas, los dos nudos del pescador doble
    # quedaban a 6 d uno del otro y sus vueltas, abiertas en un ocho.
    "pescador-doble": {"rondas": 45, "chicote": {"largo": 7.0, "junto": True}, "rigidez": 0.03,
                       "peina": {"paso": 1.12, "orden": 0.45, "corre": 0.006, "borde": 3.0}},
    "pescador": {"rondas": 40, "chicote": {"largo": 6.0, "junto": True}, "rigidez": 0.03,
                 "peina": {"paso": 1.12, "orden": 0.45, "corre": 0.004, "borde": 3.0}},
    # Con la gaza cerrada pareja, por detrás se veía abierta y quedaba más floja que con el motor (21,0 d de la delgada
    # dentro del nudo contra 20,2); con la punta más cerrada que esto, la gruesa se dobla con radio 0,8.
    "vuelta-de-escota": {"rondas": 100, "chicote": {"largo": 5.0}, "rigidez": 0.05,
                         "gaza": {"cierra": 0.75, "cuello": 0.55, "tramo": 9.0, "rondas": 45, "corre": 0.02, "lomo": 0.45}},
}
# En un árbol, los cotes quedaban a un palmo de la corteza (Gabriel, 22 dic: «La tercera»): ahí sigue más rondas, según el
# radio de cada árbol, y los cotes quedan de 2 a 6,7 d de ella. Más cerca, la cuerda dobla a menos de 0,9 d. `cerca` es
# DISTANCIA_NUDO: en el de la tienda, los cotes empiezan más lejos, y la cuerda que baja del tronco quedaba sujeta y hacía un
# gancho antes de entrar al nudo.
EN_UN_ARBOL: dict[str, dict[float, dict]] = {
    "media-llave-y-dos-cotes": {18.75: {"rondas": 66},                       # los del tendedero
                                12.5: {"rondas": 102, "cerca": 12.0}},       # el de la tienda
}
# Lo mismo, solo para la ficha impresa: con el motor, el nudo se aprieta con él y el video queda como estaba. Va aparte
# porque una fila de AJUSTES cambia los dos.
AJUSTES_FICHA: dict[str, dict] = {
    # Gabriel, 23 dic: «Más junta», al ver el terminado con la holgura de siempre, este y uno con la cuerda aplastada. El
    # video no cambia (22 dic: «A, el de hoy»). Deja 35,7 d de cuerda dentro del nudo, sin la gaza, contra 40,3.
    "as-de-guia": {"rondas": 75, "holgura": 1.03, "curva": 0.2},
}
PUNTA = 1.5                # d: el chicote se alarga desde esto antes de su punta (`_alarga`)
GIRA = 2.0                 # d: el radio con que dobla lo que se alarga
CUELLO = 3.0, 9.0          # d desde la punta de la gaza: de dónde a dónde se angosta (`_cierra`)
DERECHO = 0.05             # cuánto se acerca cada punto a la recta, por iteración, donde la cuerda va derecha (`_derechos`)
# d: la recta termina esto antes del cruce. Con 1,5, la cuerda hacía una S al salir del nudo; con 0,4, los cotes de la
# silla de bombero quedaban separados del centro.
DERECHO_BORDE = 0.6

COLA_RONDAS = 14           # en cuántas rondas sale el chicote que falta (`_con_cola`)

NUDO, COLA, SUJETO = 0, 1, 2


def ajuste_de(spec: Spec) -> dict:
    """La fila de AJUSTES del nudo de `spec`, con lo que cambia en su poste si es un árbol (EN_UN_ARBOL)."""
    ajuste = AJUSTES.get(spec.slug, {})
    if spec.anfitrion is None or spec.slug not in EN_UN_ARBOL:
        return ajuste
    return {**ajuste, **EN_UN_ARBOL[spec.slug].get(float(spec.anfitrion.radio or 0.0), {})}


def _gana(largo: float, mejor: float | None, ajuste: dict) -> bool:
    """Si una ronda que cumple, de este largo, le gana a la mejor de las anteriores (None, si no hay): la más corta, o la
    última si la fila de AJUSTES lo pide. La usa también el video (`animar._rondas_como_ficha`), para terminar igual."""
    return mejor is None or largo < mejor or bool(ajuste.get("ultima"))


def apretar(r: Resultado, secuencia, pasadas=None, *, rondas: int = RONDAS, anfitrion=None,
            gravedad: Callable | None = None, buscar: Callable | None = None,
            medir: Callable | None = None, registro: list | None = None,
            ajuste: dict | None = None) -> Resultado:
    """El último paso `r`, apretado. `secuencia` y `pasadas` son las declaradas del paso.

    Devuelve un Resultado como el de un paso, sin resaltado y con su propio número de puntos
    y su propio h. Si ninguna ronda cumple la secuencia y los límites, devuelve `r`.

    Sobre un anfitrión (nudos/anfitrion.py) se pasa lo mismo que a la relajación y a la
    comprobación de un paso: `anfitrion.empujar(X, libre)` saca la cuerda de él,
    `gravedad(X)` dice qué puntos pueden caer, `buscar(X, h, u)` busca los cruces (`u` es la
    coordenada material de cada punto: dónde estaba en el último paso, a lo largo de la
    polilínea) y `medir(X)` agrega medidas y fallas propias. `registro`, si se da, recibe
    una fila por ronda: (ronda, largo, separación, curvatura, estiramiento, cumple). `ajuste`,
    lo propio del nudo (AJUSTES)."""
    rep0 = r.reparto or Reparto.una(len(r.puntos))
    h0 = r.h
    u0 = np.arange(len(r.puntos)) * h0
    if buscar is None:
        cruces0 = encontrar_cruces(r.puntos, h0, rep0.seguido)
    else:
        cruces0, _ = buscar(r.puntos, h0, u0)
    ajuste = ajuste or {}
    partes0 = _partes(r.puntos, h0, rep0, cruces0, ajuste.get("cerca", DISTANCIA_NUDO))
    lleva = _lleva(ajuste, r.puntos, h0, cruces0, partes0, rep0)

    X, u, rep, h = r.puntos.copy(), u0.copy(), rep0, h0
    mejor, mejor_largo, largo0 = r, None, [(b - a) * h0 for a, b in rep0.tramos]
    for ronda in range(1, rondas + 1):
        parte = partes0[np.clip(np.round(u / h0).astype(int), 0, len(partes0) - 1)]
        _ronda(X, h, rep, parte, anfitrion, gravedad, **lleva(ronda, u, X, h, parte, rep))
        X, u, rep, h = _remuestrear(X, u, rep, h)
        P, uu, repP = _terminada(ajuste, X, u, h, rep, largo0, ronda)
        hh = h
        a = _resultado(r.n, P, h, secuencia, None,
                       buscar=None if buscar is None else (lambda Y: buscar(Y, hh, uu)),
                       medir=medir, reparto=None if r.reparto is None else repP, pasadas=pasadas)
        cumple = not a.fallas
        if registro is not None:
            m = a.medidas
            registro.append((ronda, m["largo"], m["separacion_min"], m["curvatura_min"],
                             m["estiramiento_max"], cumple))
        # No se para en la primera ronda que falla: la curvatura sube y baja unas centésimas
        # de una ronda a otra.
        if cumple and _gana(a.medidas["largo"], mejor_largo, ajuste):
            mejor, mejor_largo = a, a.medidas["largo"]
    return mejor


def apretado(spec: Spec, final: Resultado, reverso: Resultado | None = None,
             rondas: int = RONDAS) -> tuple[Resultado | None, Resultado | None]:
    """El último paso de la especificación, ya construido (`final`), apretado, y el nudo por
    detrás (`reverso`, el último paso volteado), apretado. Sobre un poste no hay reverso: se
    mira el mismo nudo desde el otro lado. Con el destorcedor o la estaca, todo el nudo va
    sobre la mesa y se aprieta como sin anfitrión, con el anfitrión sacando la cuerda de él. En un nudo de
    plantilla, que no se aprieta, los dos son None."""
    if spec.plantilla is not None:
        return None, None
    # Por delante y por detrás no dependen uno del otro: se aprietan a la vez, cada uno en un
    # proceso (nudos/procesos.py).
    from .procesos import ejecutor
    ex = ejecutor(1 if reverso is None else 2)
    f_delante = ex.submit(en_otro_proceso, apretado_delante, spec, final, rondas)
    f_detras = None if reverso is None else ex.submit(en_otro_proceso, apretado_detras, spec,
                                                       reverso, rondas)
    return (de_otro_proceso(f_delante.result(), final),
            None if f_detras is None else de_otro_proceso(f_detras.result(), reverso))


def en_otro_proceso(fn, spec: Spec, base: Resultado | None, *args):
    """fn(spec, base, *args), para hacerlo en otro proceso. Si fn devuelve `base` tal cual
    (no se pudo apretar), lo dice en vez de mandarlo: de vuelta llegaría una copia, y quien
    lo usa distingue «es el mismo» con `is`. de_otro_proceso() lo deshace."""
    r = fn(spec, base, *args)
    return (True, None) if r is base and r is not None else (False, r)


def de_otro_proceso(respuesta, base):
    mismo, r = respuesta
    return base if mismo else r


def apretado_delante(spec: Spec, final: Resultado, rondas: int = RONDAS) -> Resultado:
    """El nudo terminado apretado, por delante (lo primero de apretado())."""
    paso: Paso = spec.pasos[-1]
    r = _vueltas_juntas(spec, paso, final, paso.secuencia) or _con_motor(spec, paso, final, paso.secuencia)
    if r is not None:
        return r
    ajuste = _ajuste_ficha(spec)
    rondas = ajuste.get("rondas", rondas)
    if spec.anfitrion is not None and not spec.anfitrion.en_la_mesa:
        from .anfitrion import apretar_paso
        return apretar_paso(paso, spec.anfitrion, final, rondas, ajuste=ajuste)
    return apretar(final, paso.secuencia, paso.pasadas, rondas=rondas, ajuste=ajuste, **_mesa(spec, paso))


def apretado_detras(spec: Spec, reverso: Resultado | None, rondas: int = RONDAS) -> Resultado | None:
    """El nudo terminado apretado, por detrás (lo segundo de apretado()). Sobre un poste, o
    sin reverso, None."""
    paso: Paso = spec.pasos[-1]
    if reverso is None or (spec.anfitrion is not None and not spec.anfitrion.en_la_mesa):
        return None
    al_reves = invertida(paso.secuencia)
    r = _vueltas_juntas(spec, paso, reverso, al_reves, detras=True) or _con_motor(spec, paso, reverso, al_reves)
    if r is not None:
        return r
    ajuste = _ajuste_ficha(spec)
    return apretar(reverso, al_reves, paso.pasadas, rondas=ajuste.get("rondas", rondas),
                   ajuste=ajuste, **_mesa(spec, paso))


def _ajuste_ficha(spec: Spec) -> dict:
    """Lo propio de un nudo en la ficha impresa: su fila de AJUSTES (`ajuste_de`) o de AJUSTES_FICHA."""
    return ajuste_de(spec) or AJUSTES_FICHA.get(spec.slug, {})


def _vueltas_juntas(spec: Spec, paso: Paso, base: Resultado, secuencia, detras: bool = False) -> Resultado | None:
    """El nudo de un anillo que da vueltas a la otra cuerda (`dos_firmes` en una de las dos), con las vueltas lado a lado
    (nudos/anillo_apretado.py); en los demás, None. Las dos cuerdas llegan hasta donde llegan en `base`."""
    m = next((k for k, c in enumerate(spec.cuerdas or ()) if c.dos_firmes), None)
    if m is None or base.reparto is None:
        return None
    from .anillo_apretado import cuerdas, volteadas
    rep, X = base.reparto, base.puntos
    (g0, g1), (a, b) = rep.tramos[1 - m], rep.tramos[m]
    G, C = cuerdas(float(rep.radio[g0]), float(rep.radio[a]), (X[g0, 1], X[g1, 1]), float(np.abs(X[a:b + 1, 0]).max()))
    if X[a, 1] < 0:                                      # el anillo se recorre como en el paso
        C = C[::-1]
    partes = [G, C] if m == 1 else [C, G]
    cuerda = np.repeat([0, 1], [len(P) for P in partes])
    grosor = np.array([float(rep.grosor[i]) for i, _ in rep.tramos])[cuerda]
    Y = np.vstack(partes)
    if detras:
        Y = volteadas(Y, grosor / 2, cuerda != m)
    Y, _, rep, h = _remuestrear(Y, np.arange(len(Y)) * base.h, Reparto(cuerda, grosor, rep.nombres), base.h)
    return _resultado(base.n, Y, h, secuencia, None, reparto=rep, pasadas=paso.pasadas)


def _con_motor(spec: Spec, paso: Paso, base: Resultado, secuencia,
               trayectoria: list | None = None) -> Resultado | None:
    """`base` apretado con el motor, si está la opción; si no, o en un nudo de AJUSTES, None. Con
    `trayectoria`, se le agrega la cuerda de cada paso del motor (el video de T18)."""
    from .fisica import usar_motor
    if not usar_motor() or spec.slug in AJUSTES:
        return None
    from .fisica.asentar import apretar as apretar_motor
    from .libre import LIMITES_MOTOR
    solido = buscar = medir = None
    a = spec.anfitrion
    if a is not None and a.en_la_mesa:
        m = _mesa(spec, paso)
        solido, medir = m["anfitrion"], m["medir"]
    elif a is not None:
        from .anfitrion import _buscar, _curva, _medir, sobre_superficie
        solido = sobre_superficie(a)
        X, h, _, sobre = _curva(paso, solido)
        if len(X) != len(base.puntos):
            return None

        def buscar(Y):
            return _buscar(Y, base.h, sobre, solido)
        medir = _medir(paso.n, solido)

    def comprobar(Y):
        return _resultado(base.n, Y, base.h, secuencia, None, buscar=buscar, medir=medir,
                          reparto=base.reparto, pasadas=paso.pasadas, limites=LIMITES_MOTOR)

    # Apretado del todo, un nudo se para sobre la mesa y, visto desde arriba, puede mostrar
    # otro diagrama: queda lo más apretado que todavía se ve como en la ficha (la secuencia
    # declarada y los límites), como en apretar().
    r = apretar_motor(base.puntos, base.reparto, solido, base.cruces.values(),
                      aceptar=lambda Y: not comprobar(Y).fallas, trayectoria=trayectoria)
    if trayectoria is not None:
        del trayectoria[r.aceptado or 0:]
    return base if r.aceptado == 0 else comprobar(r.X)


def _mesa(spec: Spec, paso: Paso) -> dict:
    if spec.anfitrion is None:
        return {}
    from .anfitrion import en_la_mesa
    return en_la_mesa(spec.anfitrion, paso.n)


def invertida(secuencia) -> tuple[str, ...]:
    """La secuencia con todos los cruces al revés, como queda al voltear el nudo."""
    return tuple(t[:-1] + ("U" if encima(t) else "O") for t in secuencia)


def _partes(X, h, rep: Reparto, cruces, distancia: float = DISTANCIA_NUDO) -> np.ndarray:
    """La parte (NUDO, COLA o SUJETO) de cada punto del último paso; el nudo llega a `distancia` de un cruce. Lo que
    las cuerdas más gruesas tienen en el nudo queda sujeto: conservan su forma y se ajusta la más delgada."""
    s_cruces = np.array([s for s, _, _ in ocurrencias(cruces)])
    xy = np.array([c.xy for c in cruces]).reshape(-1, 2)
    if len(xy):
        cerca = np.linalg.norm(X[:, None, :2] - xy[None, :, :], axis=2).min(axis=1) <= distancia
    else:
        cerca = np.zeros(len(X), bool)
    s = np.arange(len(X)) * h
    parte = np.full(len(X), SUJETO)
    for a, b in rep.tramos:
        en = s_cruces[(s_cruces >= a * h) & (s_cruces <= b * h)]
        if not len(en):
            continue   # una cuerda sin cruces queda sujeta entera
        k = np.arange(a, b + 1)
        cola = s[k] > en.max()
        parte[k[cola]] = COLA
        if rep.grosor[a] <= rep.grosor.min():
            parte[k[~cola & cerca[k]]] = NUDO
    return parte


def _remate(X, h, cruces, pases: int | None = None) -> tuple[float, np.ndarray]:
    """El remate: desde dónde, a lo largo de la cuerda, y hacia dónde se corre sobre la mesa. Empieza donde
    el chicote pasa la primera vez por el último cruce, que es el que cierra su vuelta, y va hasta la punta; con
    `pases`, a esos pases por un cruce de la punta. Se corre en la dirección del firme, de su punta hacia el nudo."""
    pasa = ocurrencias(cruces)
    ultimo = pasa[-1][1]
    desde = min(s for s, k, _ in pasa if k == ultimo) if pases is None else pasa[-pases][0]
    hacia = X[FIJOS, :2] - X[0, :2]
    return float(desde), hacia / np.linalg.norm(hacia)


def _mano(junta: dict | None, remate, u, ronda: int) -> np.ndarray | None:
    """Lo que la mano corre cada punto en una iteración de esta ronda, o None. `u`, su coordenada material."""
    if not junta:
        return None
    desde, hacia = remate
    d = junta["corre"] if ronda <= junta["rondas"] else junta["sigue"]
    return d * np.clip((u - desde) / junta["borde"] + 1.0, 0.0, 1.0)[:, None] * hacia


def _pasadas(F, h0: float, rep: Reparto, cruces) -> list[tuple[int, bool, list[float]]]:
    """Las pasadas de cada cuerda sobre los dos firmes, en su orden: (cuerda, si va por encima, dónde los cruza). De dos
    cuerdas que se cruzan, la que se enrolla es la que lleva más cuerda desde su firme."""
    def alto(s):
        return float(np.interp(s / h0, np.arange(len(F)), F[:, 2]))
    donde = [(rep.de(c.sa, h0), rep.de(c.sb, h0), c.sa, c.sb) for c in cruces]
    firme = [a * h0 for a, _ in rep.tramos]
    out: list[tuple[int, bool, list[float]]] = []
    for k in range(len(rep.tramos)):
        otra = []
        for ka, kb, sa, sb in donde:
            if ka != kb and k in (ka, kb):
                mio, suyo = (sa, sb) if ka == k else (sb, sa)
                if mio - firme[k] > suyo - firme[kb if ka == k else ka]:
                    otra.append((mio, suyo))
        if not otra:
            continue
        dobla = min(s for s, _ in otra)      # hasta aquí, la cuerda va derecha: es su firme
        propias = [(max(sa, sb), min(sa, sb)) for ka, kb, sa, sb in donde if ka == kb == k and min(sa, sb) < dobla]
        pasadas: list[tuple[int, bool, list[float]]] = []
        for s, q in sorted(otra + propias):
            encima_ = alto(s) > alto(q)
            if pasadas and pasadas[-1][1] == encima_:
                pasadas[-1][2].append(s)
            else:
                pasadas.append((k, encima_, [s]))
        out += pasadas
    return out


def _peina(peina: dict, F, h0: float, rep0: Reparto, cruces) -> Callable:
    """La mano que lleva cada pasada a su lugar, lado a lado (AJUSTES). El lugar es una distancia al medio de los cruces,
    a lo largo del firme de la primera cuerda; de cada lado se reparten desde el medio, en el orden en que están."""
    eje = F[FIJOS, :2] - F[0, :2]
    eje = eje / np.linalg.norm(eje)
    medio = np.mean([c.xy for c in cruces], axis=0)
    pasadas = _pasadas(F, h0, rep0, cruces)
    ahora = [float(np.mean([[np.interp(s / h0, np.arange(len(F)), F[:, j]) for j in (0, 1)] for s in ss], axis=0) @ eje
                   - medio @ eje) for _, _, ss in pasadas]
    lugar = np.zeros(len(pasadas))
    for lado in (-1, 1):
        cara = {True: -peina["paso"] / 2, False: -peina["paso"] / 2}
        antes = -np.inf
        for i in sorted((i for i, x in enumerate(ahora) if lado * x > 0), key=lambda i: lado * ahora[i]):
            encima_ = pasadas[i][1]
            antes = cara[encima_] = max(antes + peina["orden"], cara[encima_] + peina["paso"])
            lugar[i] = lado * antes
    controles = [[(s, lugar[i]) for i, (kk, _, ss) in enumerate(pasadas) if kk == k for s in ss] for k in range(len(rep0.tramos))]

    def mano(X, u, rep, ronda):
        m = np.zeros((len(X), 2))
        for (a, b), c in zip(rep.tramos, controles):
            if not c:
                continue
            s, meta = np.array(c).T
            en = slice(a, b + 1)
            va = np.interp(s, u[en], (X[en, :2] - medio) @ eje)
            d = np.clip((meta - va) / (ITERACIONES_ACORTAR + ITERACIONES_SOLTAR), -peina["corre"], peina["corre"])
            m[en] = np.interp(u[en], np.r_[s[0] - peina["borde"], s], np.r_[0.0, d])[:, None] * eje
        return m
    return mano


def _cierra(gaza: dict, F, h0: float, rep0: Reparto) -> Callable:
    """La mano que cierra la gaza de la cuerda más gruesa (AJUSTES): su firme no se mueve, y lo demás se le acerca."""
    k = int(np.argmax([rep0.grosor[a] for a, _ in rep0.tramos]))
    a0, b0 = rep0.tramos[k]
    G, u0 = F[a0:b0 + 1, :2].copy(), np.arange(a0, b0 + 1) * h0
    eje = G[FIJOS] - G[0]
    eje = eje / np.linalg.norm(eje)
    lado = np.array([-eje[1], eje[0]])
    largo, ancho = (G - G[0]) @ eje, (G - G[0]) @ lado
    desde = largo.max() - gaza["tramo"]
    # De la punta al cuello, de a poco (una S sin esquinas).
    x = np.clip((largo.max() - largo - CUELLO[0]) / (CUELLO[1] - CUELLO[0]), 0.0, 1.0)
    angosta = gaza["cierra"] + (gaza["cuello"] - gaza["cierra"]) * x * x * (3 - 2 * x)

    def mano(X, u, rep, ronda):
        t = min(1.0, ronda / gaza["rondas"])
        f = 1.0 + t * (gaza["cierra"] - 1.0)
        Q = (G[0] + np.outer(np.where(largo > desde, desde + (largo - desde) * f, largo), eje)
             + np.outer(ancho * (1.0 + t * (angosta - 1.0)), lado))
        a, b = rep.tramos[k]
        en = slice(a, b + 1)
        va = np.column_stack([np.interp(u[en], u0, Q[:, j]) for j in (0, 1)])
        m = np.zeros((len(X), 2))
        m[en] = np.clip((va - X[en, :2]) / (ITERACIONES_ACORTAR + ITERACIONES_SOLTAR), -gaza["corre"], gaza["corre"])
        return m
    return mano


def _rigidez(X, rigidez: float, libre, rep: Reparto) -> None:
    """Cada punto se acerca a la curva suave que pasa por sus cuatro vecinos: quita las esquinas sin encoger las vueltas,
    que es lo que haría acercarlo al medio de los dos de al lado."""
    d = X[:-4] - 4 * X[1:-3] + 6 * X[2:-2] - 4 * X[3:-1] + X[4:]
    en = libre[2:-2] & (rep.cuerda[:-4] == rep.cuerda[4:])
    X[2:-2] -= rigidez * d * en[:, None]


def _dedos(d: dict, X, h, cruces, dos_firmes: bool) -> np.ndarray:
    """(N, 2): lo que los dedos corren cada punto del último paso en una iteración, hacia el medio del nudo a lo largo
    de `d["eje"]` (AJUSTES). El chicote va con el nudo; un firme, no."""
    s = np.arange(len(X)) * h
    pasa = [q for q, _, _ in ocurrencias(cruces)]
    lleva = np.clip((s - min(pasa)) / d["borde"] + 1.0, 0.0, 1.0)
    if dos_firmes:
        lleva = lleva * np.clip((max(pasa) - s) / d["borde"] + 1.0, 0.0, 1.0)
    e = "xy".index(d["eje"])
    medio = np.mean([c.xy[e] for c in cruces])
    out = np.zeros((len(X), 2))
    out[:, e] = -d["corre"] * lleva * np.clip((X[:, e] - medio) / d["ancho"], -1.0, 1.0)
    return out


def _con_cola(X, u, h: float, cola: float, ronda: int) -> tuple[np.ndarray, np.ndarray]:
    """La cuerda X con `cola` d de chicote después del último cruce, por lo menos, y su coordenada material `u`: lo que
    falta sale derecho por la punta. Las primeras COLA_RONDAS piden menos, para que salga poco a poco. Las rondas siguen
    con X: esto es solo lo que se ve. El último cruce y la punta conservan su `u`, así que un resaltado llega a la punta."""
    pasa = max(q for q, _, _ in ocurrencias(encontrar_cruces(X, h)))
    n = int(np.ceil((cola * min(1.0, ronda / COLA_RONDAS) - ((len(X) - 1) * h - pasa)) / h))
    if n <= 0:
        return X, u
    t = X[-1] - X[-4]
    mas = X[-1] + h * np.arange(1, n + 1)[:, None] * t / np.linalg.norm(t)
    mas[:, 2] = np.maximum(mas[:, 2], min(float(X[-1, 2]), 0.5))
    k = int(pasa / h)
    return np.vstack([X, mas]), np.concatenate([u[:k], np.linspace(u[k], u[-1], len(X) + n - k)])


def _terminada(ajuste: dict, X, u, h: float, rep: Reparto, largo0: list[float], ronda: int):
    """Lo que se ve de una ronda (X, u, rep): las puntas de las que se tira, derechas, y con el chicote que pide la fila
    de AJUSTES (`cola` o `chicote`). Las rondas siguen con X. La usa también el video (`animar._rondas_como_ficha`)."""
    P = _puntas_derechas(X, ajuste.get("tira", 0))
    if "cola" in ajuste:
        P, u = _con_cola(P, u, h, ajuste["cola"], ronda)
        return P, u, Reparto.una(len(P))
    return _alarga(ajuste.get("chicote"), P, u, h, rep, largo0)


def _con_su_vuelta(mano, hacia, corre: float, a: float, u, Y, ultimo: float) -> None:
    """El chicote, desde el último cruce (`ultimo`, su coordenada material), va con la vuelta de la que sale: a lo largo
    de `hacia` se corre a la altura que ella tiene a `a` d del cruce. Sin esto, la mano lo seguía llevando cuando la vuelta
    ya había chocado con lo demás, y salía en S. Cambia `mano` en su lugar."""
    cola = u > ultimo
    p = Y[:, :2] @ hacia
    falta = np.interp(ultimo + a, u, p) - p[cola]
    mano[cola] = np.clip(falta / (ITERACIONES_ACORTAR + ITERACIONES_SOLTAR), -corre, corre)[:, None] * hacia


def _derechos(parte, h, cruces) -> list[tuple[int, int]]:
    """De qué punto a qué punto va derecha la cuerda en un nudo del que se tira (`tira`, en AJUSTES): de cada punta de la
    que se tira, o de donde está sujeta, al cruce más cercano a lo largo de ella, menos DERECHO_BORDE. También el
    chicote."""
    pasa = np.array([q for q, _, _ in ocurrencias(cruces)]) / h
    sujeto, N, borde = parte == SUJETO, len(parte), DERECHO_BORDE / h
    cortes = np.concatenate([[0], np.nonzero(sujeto[1:] != sujeto[:-1])[0] + 1, [N]])
    out = []
    for i, j in zip(cortes[:-1], cortes[1:]):
        en = pasa[(pasa >= i) & (pasa < j)]
        if sujeto[i] or not len(en):
            continue
        out.append((max(int(i) - 1, FIJOS), int(en.min() - borde)))
        out.append((int(en.max() + borde), min(int(j), N - 1)))
    return [(a, b) for a, b in out if b - a > 3]


def _puntas_derechas(X, tira: int) -> np.ndarray:
    """Una copia de X con los puntos fijos de cada punta de la que se tira (`tira`, en AJUSTES) en la recta que les
    sigue: quietos, dejaban un doblez en la punta. No vuelve a las rondas: el nudo queda igual."""
    X = X.copy()
    for Y in (X, X[::-1])[:tira]:
        Y[:FIJOS, :2] = Y[FIJOS, :2] + np.arange(FIJOS, 0, -1)[:, None] * (Y[FIJOS, :2] - Y[FIJOS + 1, :2])
    return X


def _lleva(ajuste: dict, X, h, cruces, partes, rep: Reparto) -> Callable:
    """Lo propio de un nudo al apretarlo (su fila de AJUSTES), desde el último paso `X`: cambia en su lugar las `partes`
    y devuelve lo que se le pasa a `_ronda` en cada una: f(ronda, u, X, h, parte, rep). `sostiene`, `tira` y `dedos` son
    para una sola cuerda sobre la mesa; `peina` y `gaza`, para dos."""
    junta, dedos, tira = ajuste.get("junta"), ajuste.get("dedos"), ajuste.get("tira", 0)
    pasa = [q for q, _, _ in ocurrencias(cruces)]
    s = np.arange(len(X)) * h
    if "lazo" in ajuste:
        partes[(X[:, 1] > ajuste["lazo"]) & (s > min(pasa)) & (s < max(pasa))] = SUJETO
    if "sostiene" in ajuste:
        partes[np.abs(X[:, 0] - np.mean([c.xy[0] for c in cruces])) > ajuste["sostiene"]] = SUJETO
    if tira:
        partes[s < min(pasa)] = NUDO
    if tira == 2:
        partes[s > max(pasa)] = NUDO
        partes[-FIJOS:] = SUJETO
    remate = _remate(X, h, cruces) if junta else None
    entero = _remate(X, h, cruces, junta["pases"]) if junta and "pases" in junta else remate
    corre = _dedos(dedos, X, h, cruces, tira == 2) if dedos else None
    gaza, rigidez = ajuste.get("gaza"), ajuste.get("rigidez", 0.0)
    dos = (_peina(ajuste["peina"], X, h, rep, cruces) if "peina" in ajuste else
           _cierra(gaza, X, h, rep) if gaza else None)

    def lleva(ronda, u, Y, hY, parte, rep) -> dict:
        mano = (_mano(junta, remate if junta and ronda <= junta["rondas"] else entero, u, ronda) if dos is None else
                dos(Y, u, rep, ronda))
        if corre is not None:
            mano = np.stack([np.interp(u, s, corre[:, k]) for k in (0, 1)], axis=1)
            if "chicote" in dedos:
                _con_su_vuelta(mano, np.eye(2)["xy".index(dedos["eje"])], dedos["corre"], dedos["chicote"], u, Y, max(pasa))
        elif junta and "chicote" in junta:
            _con_su_vuelta(mano, remate[1], junta["corre"], junta["chicote"], u, Y, max(pasa))
        # La cuerda corre por el nudo, así que los cruces se buscan en cada ronda.
        derechos = _derechos(parte, hY, encontrar_cruces(Y, hY)) if tira else []
        if "rectas" in ajuste:   # el firme, y los tramos que se dicen
            derechos = derechos[:1] + [(int(np.searchsorted(u, a)), int(np.searchsorted(u, b))) for a, b in ajuste["rectas"]]
        return {"mano": mano, "derechos": derechos, "rigidez": rigidez, "gaza": gaza,
                "holgura": ajuste.get("holgura", HOLGURA), "curva": ajuste.get("curva", CURVA)}
    return lleva


def _alarga(chicote: dict | None, X, u, h, rep: Reparto, largo0: list[float]):
    """La cuerda (X, u, rep) con cada chicote de `largo` d (`chicote`, en AJUSTES), sin pasar de lo que esa cuerda medía
    en el último paso (`largo0`): es de lo que soltó el nudo. Sin `chicote`, la misma."""
    if not chicote:
        return X, u, rep
    pasa = np.array([s for s, _, _ in ocurrencias(encontrar_cruces(X, h, rep.seguido))])
    partes = []
    for k, ((a, b), largo) in enumerate(zip(rep.tramos, largo0)):
        en = pasa[(pasa >= a * h) & (pasa <= b * h)]
        falta = min(chicote["largo"] - (b * h - en.max()), largo - (b - a) * h) if len(en) else 0.0
        # Sigue desde un poco antes de la punta: el último tramo queda doblado, y a mitad de la cuerda sería una esquina.
        c = min(b, max(b - int(round(PUNTA / h)), int(en.max() / h) + 2)) if falta > h else b
        Y, v = X[a:c + 1], u[a:c + 1]
        if falta > h:
            m = b - c + int(falta / h)
            t = X[c] - X[c - 1]
            plano, rumbo = float(np.hypot(t[0], t[1])), float(np.arctan2(t[1], t[0]))
            gira = 0.0
            if chicote.get("junto"):
                a2 = rep.tramos[1 - k][0]      # el firme de la otra cuerda, hacia afuera
                f = X[a2, :2] - X[a2 + FIJOS, :2]
                gira = float((np.arctan2(f[1], f[0]) - rumbo + np.pi) % (2 * np.pi) - np.pi)
            s = np.arange(1, m + 1) * h
            r = rumbo + np.sign(gira) * np.minimum(s / GIRA, abs(gira))
            # Lo que baja se acaba de a poco, y llega a la mesa sin pasarla.
            sube, alto = float(t[2]) / max(plano, 1e-9), float(X[c, 2] - rep.radio[a])
            en_ = float(np.clip(alto / -sube, 0.3, GIRA)) if sube < 0 else GIRA / 2
            z = np.maximum(X[c, 2] + sube * en_ * (1.0 - np.exp(-np.r_[0.0, s] / en_)), rep.radio[a])
            plano = np.sqrt(np.maximum(h ** 2 - np.diff(z) ** 2, 0.0))
            Z = np.column_stack([X[c, :2] + np.cumsum(plano[:, None] * np.column_stack([np.cos(r), np.sin(r)]), axis=0), z[1:]])
            i = np.arange(c + 1, c + m + 1)
            Y, v = np.vstack([Y, Z]), np.r_[v, np.interp(i, np.arange(a, b + 1), u[a:b + 1]) + np.maximum(i - b, 0) * h]
        partes.append((Y, v, np.full(len(Y), rep.cuerda[a]), np.full(len(Y), rep.grosor[a])))
    Y, v, cuerda, grosor = (np.concatenate(p) for p in zip(*partes))
    return Y, v, Reparto(cuerda, grosor)


def _ronda(X, h, rep: Reparto, parte, anfitrion, gravedad, mano=None, derechos=(), rigidez: float = 0.0,
           gaza: dict | None = None, holgura: float = HOLGURA, curva: float = CURVA) -> None:
    """Una ronda sobre X, en su lugar: se acorta el nudo y después se suelta. `mano` (N, 2), lo que una mano corre
    cada punto sobre la mesa en cada iteración (`_mano`, `_dedos`, `_peina`, `_cierra`). `derechos`, de qué punto a qué
    punto va derecha (`_derechos`). Con `gaza`, la mano lleva también lo sujeto de la gruesa, y ningún choque lo saca de
    donde ella lo pone. `holgura` y `curva`, como en AJUSTES."""
    N = len(X)
    nudo, sujeto = parte == NUDO, parte == SUJETO
    libre = np.ones(N, bool)
    for i in rep.inicios:
        libre[i:i + FIJOS] = False
    salto, radio, seguido, interior = rep.salto(h), rep.radio, rep.seguido, rep.interior
    tensa = (nudo & interior & libre)[1:-1, None]
    nudo_seg = nudo[:-1] | nudo[1:]
    agarre = sujeto & libre
    ancla = X[agarre, :2].copy()
    gruesa = rep.grosor > rep.grosor.min() if gaza else None
    if gaza:
        nudo_seg = nudo_seg | gruesa[1:]     # la cuerda que la gaza suelta sale por su firme
    for it in range(ITERACIONES_ACORTAR + ITERACIONES_SOLTAR):
        acorta = it < ITERACIONES_ACORTAR
        if mano is not None:
            X[:, :2] += mano
            if gaza:
                ancla += mano[agarre]
        if acorta:
            X[1:-1] += TENSION * (X[:-2] + X[2:] - 2 * X[1:-1]) * tensa
            cae = libre & ~sujeto
            if gravedad is not None:
                cae &= gravedad(X)
            X[cae, 2] -= GRAVEDAD
        for a, b in derechos:
            X[a:b + 1, :2] += DERECHO * (np.linspace(X[a, :2], X[b, :2], b - a + 1) - X[a:b + 1, :2])
        X[agarre, :2] = ancla
        if rigidez:
            _rigidez(X, rigidez, libre & interior, rep)
        if gaza:
            alisa = (gruesa & libre & interior)[1:-1]
            X[1:-1, 2] += gaza["lomo"] * (X[:-2, 2] + X[2:, 2] - 2 * X[1:-1, 2]) * alisa
        for _ in range(CORRECCIONES):
            _limitar_curva(X, h, libre, rmin=1.1, ganancia=curva, grosor=rep.grosor,
                           interior=interior)
            _colisiones(X, salto, libre, rep, radio * holgura)
            X[:, 2] = np.maximum(X[:, 2], radio)
            if anfitrion is not None:
                anfitrion.empujar(X, libre)
            _largos(X, h, libre, nudo_seg, seguido, PASADAS_LARGO, acorta)
            if gaza:
                X[agarre, :2] = ancla


def _largos(X, h, libre, nudo_seg, seguido, pasadas, acorta) -> None:
    """Como la corrección de largo de la relajación (Gauss-Seidel rojo-negro), pero en el
    nudo solo impide que la cuerda se estire mientras se acorta, y mientras se suelta no
    corrige nada: ahí la cuerda recupera el largo que necesita para no chocar. Fuera del nudo,
    cada tramo conserva su largo."""
    N = len(X)
    for _ in range(pasadas):
        for paridad in (0, 1):
            i = np.arange(paridad, N - 1, 2)
            i = i[seguido[i] & (acorta | ~nudo_seg[i])]
            seg = X[i + 1] - X[i]
            L = np.linalg.norm(seg, axis=1)
            exceso = L - h
            exceso = np.where(nudo_seg[i], np.maximum(exceso, 0.0), exceso)
            c = (exceso / np.maximum(L, 1e-9))[:, None] * seg
            fa, fb = libre[i], libre[i + 1]
            wa = np.where(fa & fb, 0.5, np.where(fa, 1.0, 0.0))
            wb = np.where(fa & fb, 0.5, np.where(fb, 1.0, 0.0))
            X[i] += wa[:, None] * c
            X[i + 1] -= wb[:, None] * c


def _remuestrear(X, u, rep: Reparto, h):
    """Cada cuerda otra vez a paso parejo, el mismo para todas, como al construir un paso
    (libre._curva): ninguna cambia de largo en más de medio tramo y la posición a lo largo de
    la polilínea sigue siendo índice × h. Cada punto nuevo lleva su coordenada material."""
    partes = []
    for a, b in rep.tramos:
        Xi = X[a:b + 1]
        S = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Xi, axis=0), axis=1))])
        partes.append((Xi, u[a:b + 1], S))
    tramos = [max(1, int(round(S[-1] / h))) for _, _, S in partes]
    hn = sum(S[-1] for _, _, S in partes) / sum(tramos)
    Xs, us, cs = [], [], []
    for k, ((Xi, ui, S), n) in enumerate(zip(partes, tramos)):
        sg = np.linspace(0.0, S[-1], n + 1)
        Xs.append(np.stack([np.interp(sg, S, Xi[:, j]) for j in range(3)], axis=1))
        us.append(np.interp(sg, S, ui))
        cs.append(np.full(n + 1, k))
    cuerda = np.concatenate(cs)
    grosor = np.array([float(rep.grosor[a]) for a, _ in rep.tramos])[cuerda]
    return np.vstack(Xs), np.concatenate(us), Reparto(cuerda, grosor, rep.nombres), hn
