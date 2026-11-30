"""Los pasos de un nudo de plantilla: cada uno es el comienzo de la cuerda entera.

La plantilla calcula una sola vez la cuerda entera (nudos/plantillas/amarre.py y
nudos/plantillas/cabeza_turco.py). Cada paso toma su comienzo, hasta el hito que dice `hasta`,
y le agrega lo que sale del nudo y cae a la mesa. Así un cruce es el mismo en todos los pasos
y conserva su etiqueta. Aquí se construye cada paso igual en las dos plantillas; lo propio de
cada una lo da su geometría (geometria()): el sólido del anfitrión, la cuerda y cómo buscar
sus cruces.

1. Una curva suave pasa por los puntos de control del paso y se muestrea cada H. Cada punto
   conserva la zona del tramo de donde viene: en el amarre, el palo de abajo, el de arriba, la
   cintura entre los dos o la mesa; en la cabeza de turco, el tubo o la mesa.
2. Los cruces se buscan zona por zona, cada una en su mapa: la superficie desenrollada de su
   cilindro, donde encima es lo más lejos del eje, y en la mesa la proyección de siempre. Entre
   zonas no se buscan; ahí la comprobación es solo de separación.
   En los palos paralelos, cada palo, cada hueco entre dos palos, sus costados (sin mapa) o la
   mesa.
3. La cuerda entera ya pasa por encima donde debe. Aquí solo se comprueba que los cruces de la
   cuerda son los del método.
4. Se relaja sin gravedad, como si la cuerda estuviera tensa, con choques entre tramos y sin
   entrar en el anfitrión. Lo que cae a la mesa ya va trazado hasta ella.
"""
from __future__ import annotations

import math

import numpy as np

from ..anfitrion import PASADAS_LARGO, PENETRACION_MAX, Cabo, Cruz, Palos, Tubo
from ..cruces import Cruce, cruces_2d, emparejar
from ..libre import (R, Resultado, TrazadoError, _resultado, asentar_o_relajar, catmull_rom, relajar,
                     remuestrear)
from ..procesos import ejecutor
from ..spec import Spec
from .amarre import AmarreCuadrado, cuerda
from .amarre_diagonal import AmarreDiagonal, cuerda as cuerda_diagonal
from .paralelos import _Paralelos
from .puno import PunoDeMono
from .refuerzo import RefuerzoDeCabo
from .trazo import ABAJO, ARRIBA, CINTURA, MESA, TrazoDePaso

RADIO_CINTURA = 6.0   # radio con que se desenrolla la cintura; solo cambia la escala del mapa


def geometria(spec: Spec):
    """Lo propio de la plantilla del nudo: su sólido, su cuerda y cómo buscar sus cruces."""
    from .adujado import Adujado
    if isinstance(spec.plantilla, Adujado):
        return _Adujado(spec)
    if isinstance(spec.plantilla, (AmarreCuadrado, AmarreDiagonal)):
        return _Amarre(spec)
    if isinstance(spec.plantilla, _Paralelos):
        return _AmarreParalelo(spec)
    if isinstance(spec.plantilla, RefuerzoDeCabo):
        return _Refuerzo(spec)
    if isinstance(spec.plantilla, PunoDeMono):
        return _Puno(spec)
    return _CabezaDeTurco(spec)


class _Amarre:
    """Un amarre (cuadrado o diagonal) sobre la cruz. `penetracion` es la clave de la medida y
    dónde entra."""
    penetracion = ("penetracion_palos", "en un palo")

    def __init__(self, spec: Spec):
        self.plantilla, self.solido = spec.plantilla, Cruz(spec.anfitrion)

    def cuerda(self, variante: str | None = None):
        f = cuerda_diagonal if isinstance(self.plantilla, AmarreDiagonal) else cuerda
        return _CuerdaDeAmarre(f(self.plantilla, self.solido, variante))

    def buscar(self, X, h, zonas, trazo: TrazoDePaso):
        return buscar(X, h, zonas, self.solido)


class _AmarreParalelo:
    """El amarre redondo o el trípode, sobre los palos paralelos (nudos/plantillas/paralelos.py).
    Sus cuerdas tienen la forma de la del amarre cuadrado."""
    penetracion = ("penetracion_palos", "en un palo")

    def __init__(self, spec: Spec):
        self.plantilla, self.solido = spec.plantilla, Palos(spec.anfitrion)

    def cuerda(self, variante: str | None = None):
        from .paralelos import cuerda as de_los_palos
        return _CuerdaDeAmarre(de_los_palos(self.plantilla, self.solido, variante))

    def buscar(self, X, h, zonas, trazo: TrazoDePaso):
        from .paralelos import buscar as en_los_palos
        return en_los_palos(X, h, zonas, self.solido)


class _CuerdaDeAmarre:
    """La cuerda del amarre (amarre.Cuerda) con lo que pide construir_paso: el paso hasta un
    hito es su comienzo, más el resto que cae a la mesa."""

    def __init__(self, c):
        self.c, self.secuencias, self.alias = c, c.secuencias, c.alias

    def trazo(self, hito: str, previo: str | None) -> TrazoDePaso:
        c = self.c
        hito, previo = c.alias.get(hito, hito), c.alias.get(previo, previo)
        i = c.hitos[hito]
        resto = c.restos.get(hito)
        P = c.puntos[:i + 1] if resto is None else np.vstack([c.puntos[:i + 1], resto])
        Z = c.zonas[:i + 1] if resto is None else np.concatenate([c.zonas[:i + 1], np.full(len(resto), MESA)])
        q = None
        if c.quietos is not None:
            q = c.quietos[:i + 1] if resto is None else np.concatenate([c.quietos[:i + 1], np.zeros(len(resto), bool)])
        return TrazoDePaso(P, Z, i, None if previo is None else c.hitos[previo], quietos=q)


class _Refuerzo:
    """El refuerzo de cabo sobre la punta del cabo. La plantilla da la cuerda de cada hito
    entera (nudos/plantillas/refuerzo.py); los cruces se buscan como en el tubo, en la
    superficie desenrollada del cabo, y en la mesa."""
    penetracion = ("penetracion_cabo", "en el cabo")

    def __init__(self, spec: Spec):
        self.plantilla, self.solido = spec.plantilla, Cabo(spec.anfitrion)
        self._cuerdas = {}

    def cuerda(self, variante: str | None = None):
        from .refuerzo import Cuerda
        if variante not in self._cuerdas:
            self._cuerdas[variante] = Cuerda(self.plantilla, self.solido, variante)
        return self._cuerdas[variante]

    def buscar(self, X, h, zonas, trazo: TrazoDePaso):
        from .refuerzo import buscar_en_el_cabo
        return buscar_en_el_cabo(X, h, zonas, self.solido)


class _Adujado:
    """El adujado, libre sobre la mesa (nudos/plantillas/adujado.py): no tiene sólido, y sus
    cruces se buscan desde arriba, como en un nudo libre."""
    penetracion = None
    solido = None

    def __init__(self, spec: Spec):
        self.plantilla = spec.plantilla
        self._cuerdas = {}

    def cuerda(self, variante: str | None = None):
        from .adujado import Cuerda
        if variante not in self._cuerdas:
            self._cuerdas[variante] = Cuerda(self.plantilla, variante)
        return self._cuerdas[variante]

    def buscar(self, X, h, zonas, trazo: TrazoDePaso):
        from .adujado import buscar_en_la_mesa
        return buscar_en_la_mesa(X, h)


class _Puno:
    """El puño de mono, sin anfitrión (nudos/plantillas/puno.py). La plantilla da la cuerda de
    cada hito entera, como el refuerzo de cabo; los cruces de las vueltas se buscan en el puño
    desenrollado, mirado desde su centro, y los del nudo simple y la mesa, desde arriba. No hay
    sólido, así que no se mide la penetración."""
    penetracion = None
    solido = None

    def __init__(self, spec: Spec):
        self.plantilla = spec.plantilla
        self._cuerdas = {}

    def cuerda(self, variante: str | None = None):
        from .puno import Cuerda
        if variante not in self._cuerdas:
            self._cuerdas[variante] = Cuerda(self.plantilla, variante)
        return self._cuerdas[variante]

    def buscar(self, X, h, zonas, trazo: TrazoDePaso):
        from .puno import buscar as en_el_puno
        return en_el_puno(X, h, zonas, trazo.marco["centro"], trazo.marco["nudo"])


class _CabezaDeTurco:
    """La cabeza de turco sobre el tubo. El ángulo de la onda se elige una vez para el nudo."""
    penetracion = ("penetracion_tubo", "en el tubo")

    def __init__(self, spec: Spec):
        from .cabeza_turco import elegir_angulo
        self.plantilla, self.solido = spec.plantilla, Tubo(spec.anfitrion)
        self.angulo = elegir_angulo(spec.plantilla, spec.anfitrion.radio)

    def cuerda(self, variante: str | None = None):
        from .cabeza_turco import Cuerda
        return Cuerda(self.plantilla, self.solido, self.angulo, variante)

    def buscar(self, X, h, zonas, trazo: TrazoDePaso):
        from .cabeza_turco import buscar_en_el_tubo
        return buscar_en_el_tubo(X, h, zonas, self.solido, trazo.giro, self.plantilla.senos)


def construir_pasos(spec: Spec, ex=None) -> tuple[list[Resultado], list[str], list[tuple[int, tuple[str, ...]]]]:
    """Construye los pasos de un nudo de plantilla. Devuelve los resultados, las fallas de
    cada paso en orden y la secuencia del método en cada paso. La cuerda entera se calcula
    aquí una vez; cada paso se relaja en su propio proceso (`ex`, por omisión el grupo de
    nudos/procesos.py), que recibe una copia de la geometría y de la cuerda."""
    try:
        g = geometria(spec)
    except TrazadoError as e:
        return [], [str(e)], []
    c = g.cuerda()
    if ex is None:
        ex = ejecutor(len(spec.pasos))
    futuros, secuencias, previo = [], [], None
    for paso in spec.pasos:
        hito = paso.hasta
        secuencias.append((paso.n, c.secuencias[hito]))
        futuros.append(ex.submit(construir_paso, paso.n, g, c, hito, previo))
        previo = hito
    resultados, fallas = [], []
    for f in futuros:
        try:
            r = f.result()
        except TrazadoError as e:
            fallas.append(str(e))
        else:
            resultados.append(r)
            fallas.extend(r.fallas)
    return resultados, fallas, secuencias


def construir_error(spec: Spec) -> tuple[Resultado | None, list[str]]:
    """El error común de un nudo de plantilla: la cuerda de su variante del método
    (Error.variante) hasta el mismo hito que el paso del error. Se construye y se comprueba
    como un paso más, con la secuencia de cruces que la plantilla escribe para la variante,
    y resalta lo mismo que el paso bien hecho. Devuelve el resultado y sus fallas."""
    e = spec.error
    if e is None:
        return None, []
    try:
        g = geometria(spec)
    except TrazadoError as err:
        return None, [f"Error común: {err}"]
    previo = spec.pasos[e.paso - 2].hasta if e.paso > 1 else None
    try:
        r = construir_variante(e.variante, e.paso, g, spec.pasos[e.paso - 1].hasta, previo)
    except TrazadoError as err:
        return None, [f"Error común: {err}"]
    return r, [f"Error común: {f}" for f in r.fallas]


def construir_variante(variante: str, n: int, g, hito: str, previo: str | None) -> Resultado:
    """El paso n de una variante del método (el error común, o el que se ve con «otro error»): la cuerda
    que traza la plantilla o, si es `floja`, la del bien hecho con holgura (`construir_flojo`)."""
    from .floja import NOMBRE
    if variante == NOMBRE:
        return construir_flojo(n, g, g.cuerda(), hito, previo)
    return construir_paso(n, g, g.cuerda(variante), hito, previo)


def construir_flojo(n: int, g, c, hito: str, previo: str | None) -> Resultado:
    """El paso n de un amarre flojo (nudos/plantillas/floja.py): la cuerda del bien hecho, relajada y
    con holgura, con los mismos cruces. Cada punto lleva la zona del punto del bien hecho de donde viene.
    Con el motor, además, se asienta sin tensión de atado, con las dos puntas sostenidas: se acomoda con
    su peso. Si así dejara de cumplir, queda la que dio la holgura."""
    from .floja import inflar
    t, X, h, s_ctrl, zonas, secuencia, quietos, solido, penetracion = _trazado(n, g, c, hito, previo)
    s_fin = float(s_ctrl[t.fin])
    s_ini = 0.0 if t.inicio is None else float(s_ctrl[t.inicio])
    hitos = {k: float(s_ctrl[i]) for k, i in c.c.hitos.items() if i <= t.fin}
    X0 = relajar(X, h, anfitrion=solido, gravedad=np.zeros(len(X), bool), pasadas_largo=PASADAS_LARGO,
                 quietos=quietos)
    if not any(k.startswith("vuelta-") for k in hitos):
        Y, de = X0, np.arange(len(X0), dtype=float)       # el comienzo: igual que el bien hecho
    else:
        Y, de = inflar(X0, h, hitos, s_fin, solido, quietos, getattr(g.plantilla, "tipo", ""))
    zn = zonas_materiales(de, zonas)
    en = lambda s: float(np.interp(s / h, de, np.arange(len(de))) * h)   # noqa: E731

    def medido(Z, limites=None):
        r = _resultado(n, Z, h, secuencia, (en(s_ini), en(s_fin)), buscar=lambda Q: g.buscar(Q, h, zn, t),
                       medir=_medir(n, solido, penetracion), limites=limites)
        r.giro = t.giro
        return r

    r = medido(Y)
    from ..fisica import usar_motor
    if not usar_motor():
        return r
    from ..fisica.asentar import asentar_paso
    from ..libre import LIMITES_MOTOR
    q = None if quietos is None else quietos[np.clip(np.round(de).astype(int), 0, len(quietos) - 1)]
    try:
        Z = asentar_paso(Y, h, None, solido, tension=np.zeros(len(Y)), chicote=True, nodos_mano=1, quietos=q,
                         separada=True).X
    except TrazadoError:
        return r
    m = medido(Z, LIMITES_MOTOR)
    return r if m.fallas and not r.fallas else m


def construir_paso(n: int, g, c, hito: str, previo: str | None, tension: str = "ajustada") -> Resultado:
    """El paso n: la cuerda hasta `hito`, con lo que cae a la mesa. Se resalta lo que agrega
    desde `previo`. `hito` puede ser también un alias, como «vueltas».

    Con la opción del motor (T15d, T15f), la cuerda se asienta en vez de relajarse: lo ya atado,
    con la tensión de atado `tension` (en un amarre, más en los ahorcados), y lo que sigue suelto
    sobre la mesa. Una plantilla puede fijar la suya (`TENSION`), como el adujado, que va
    suelto."""
    t, X, h, s_ctrl, zonas, secuencia, quietos, solido, penetracion = _trazado(n, g, c, hito, previo)
    s_fin = float(s_ctrl[t.fin])
    s_ini = 0.0 if t.inicio is None else float(s_ctrl[t.inicio])
    limites = None
    from ..fisica import usar_motor
    if usar_motor():
        # Con el motor (T15d, T15f), cualquier plantilla se asienta: lo ya atado, con la tensión
        # de atado `tension` (en un amarre, más en los ahorcados) y las dos puntas sostenidas de
        # un nodo, y lo que sigue suelto sobre la mesa, sin tensión. Sin una mano en el hito: la
        # cuerda dobla ahí hacia la mesa, y sostenerla donde la deja la plantilla comprimía un
        # tramo un 4 % (T15d). El roce y la memoria de lo que sigue suelto bastan para que lo
        # atado no se afloje. Los puntos `quietos` no se sostienen: la memoria ya guarda la
        # forma con que la plantilla los traza; separar no los mueve. Si separar no puede, el
        # paso se asienta desde la cuerda relajada como sin el motor (asentar_o_relajar).
        from ..fisica.asentar import tensiones_de_amarre
        tension = getattr(g.plantilla, "TENSION", tension)
        hitos = c.c.hitos if isinstance(c, _CuerdaDeAmarre) else {}
        s_hitos = {k: float(s_ctrl[i]) for k, i in hitos.items() if i <= t.fin}
        motor = {"tension": tensiones_de_amarre(len(X), s_hitos, h, s_fin, tension),
                 "chicote": True, "nodos_mano": 1, "quietos": quietos}
        Xr, limites = asentar_o_relajar(X, h, anfitrion=solido, motor=motor,
                                        gravedad=np.zeros(len(X), bool),
                                        pasadas_largo=PASADAS_LARGO, quietos=quietos)
    elif quietos is not None and quietos.all():
        # Nada se relaja, como en el adujado; solo se apoya en la mesa lo que la curva suave
        # dejó apenas por debajo.
        Xr = X.copy()
        Xr[:, 2] = np.maximum(Xr[:, 2], R)
    else:
        Xr = relajar(X, h, anfitrion=solido, gravedad=np.zeros(len(X), bool),
                     pasadas_largo=PASADAS_LARGO, quietos=quietos)
    r = _resultado(n, Xr, h, secuencia, (s_ini, s_fin),
                   buscar=lambda Y: g.buscar(Y, h, zonas, t), medir=_medir(n, solido, penetracion),
                   limites=limites)
    r.giro = t.giro
    return r


def _trazado(n: int, g, c, hito: str, previo: str | None):
    """Lo que construir_paso prepara antes de relajar el paso n: el trazo, la cuerda muestreada
    cada h (X), la posición de cada punto de control, la zona de cada punto, la secuencia del
    método, los puntos quietos y el sólido, con la clave de su penetración. Si los cruces de la
    cuerda no son los del método, TrazadoError."""
    t = c.trazo(hito, previo)
    P, Z = t.puntos, t.zonas
    D, ctrl = catmull_rom(P)
    X, h, s_ctrl = remuestrear(D, ctrl)
    s = np.arange(len(X)) * h
    tramo = np.clip(np.searchsorted(s_ctrl, s, side="right") - 1, 0, len(P) - 1)
    siguiente = np.minimum(tramo + 1, len(P) - 1)
    # La zona de cada punto: la del tramo de control donde cae, si sus dos extremos la
    # comparten; si no, ninguna (-1), y ese pedacito no entra en ningún mapa.
    zonas = np.where(Z[tramo] == Z[siguiente], Z[tramo], -1)
    secuencia = c.secuencias[c.alias.get(hito, hito)]
    cruces, _ = g.buscar(X, h, zonas, t)
    declarados = len(secuencia) // 2
    if len(cruces) != declarados:
        raise TrazadoError(f"Paso {n}: la cuerda tiene {len(cruces)} cruces y el método "
                           f"declara {declarados}.")
    if cruces and emparejar(cruces, secuencia) is None:
        raise TrazadoError(f"Paso {n}: los cruces de la cuerda aparecen en otro orden que en "
                           "la secuencia del método.")
    # La cuerda va tensa, como cuando se ata, y lo que cae ya está trazado sobre la mesa: no
    # cae nada. Si cayera, tiraría del nudo y lo estiraría.
    # Lo que la plantilla ya traza tenso y la relajación deshace no se mueve: los puntos que
    # caen entre dos puntos de control quietos.
    quietos = None if t.quietos is None else t.quietos[tramo] & t.quietos[siguiente]
    # El sólido es el de la plantilla; en el puño de mono, los dedos del paso, si los tiene.
    # Sin anfitrión, como el adujado, no hay sólido en el que entrar.
    solido, penetracion = g.solido, g.penetracion
    if t.marco is not None and t.marco.get("solido") is not None:
        solido, penetracion = t.marco["solido"], ("penetracion_dedos", "en un dedo")
    return t, X, h, s_ctrl, zonas, secuencia, quietos, solido, penetracion


def _medir(n: int, solido, penetracion):
    """La medida de cuánto entra la cuerda en el sólido, con su falla si pasa del máximo (None
    sin sólido)."""
    if penetracion is None:
        return None
    clave, donde = penetracion

    def medir(Y):
        pen = solido.penetracion(Y)
        f = [] if pen <= PENETRACION_MAX else [
            f"Paso {n}: la cuerda entra {pen:.2f} diámetros {donde}; el máximo es "
            f"{PENETRACION_MAX}."]
        return {clave: pen}, f
    return medir


def apretado_con_motor(spec: Spec, trayectoria: list | None = None) -> Resultado | None:
    """Con la opción del motor (T15d), el terminado apretado de un nudo de plantilla: el último
    paso asentado con la tensión «apretada» (T15f: en cualquier plantilla, no solo en los
    amarres). Una plantilla que se deja suelta, como el adujado (`APRETAR = False`), no se
    aprieta. Sin la opción, None, como siempre.

    Un amarre (con vueltas y ahorcados) se talla (`tallado`, prototipo del 28 nov): sus partes se
    acortan hasta su tensión, como al atarlo de verdad, y lo que sobra sale por el chicote, así que
    tiene los nodos del último paso. Con `trayectoria` (una lista), se le agregan los estados del
    tallado, las cuerdas del motor sin remuestrear (`tallar`): el video aprieta el amarre con ellas
    (animar.animar_apretado). Si ninguna ronda del tallado cumple, queda el apretado de siempre, y
    la trayectoria queda vacía. Con NUDOS_TALLAR=0, el amarre se aprieta como antes del prototipo,
    para comparar."""
    from ..fisica import usar_motor
    if not usar_motor() or not spec.pasos or not getattr(spec.plantilla, "APRETAR", True):
        return None
    try:
        g = geometria(spec)
    except TrazadoError:
        return None
    c = g.cuerda()
    previo = spec.pasos[-2].hasta if len(spec.pasos) > 1 else None
    n, hito = spec.pasos[-1].n, spec.pasos[-1].hasta
    if _se_talla(c):
        tray = None if trayectoria is None else []
        try:
            r = tallado(n, g, c, hito, previo, trayectoria=tray)
        except TrazadoError:
            r = None
        if r is not None:
            if trayectoria is not None:
                trayectoria.extend(tray)
            return r
    try:
        return construir_paso(n, g, c, hito, previo, tension="apretada")
    except TrazadoError:
        return None


def _se_talla(c) -> bool:
    """Si el terminado de la cuerda se talla: la de un amarre, con vueltas y ahorcados, salvo con
    NUDOS_TALLAR=0. Se lee en cada llamada, así que los procesos de nudos/procesos.py la heredan."""
    import os
    if os.environ.get("NUDOS_TALLAR", "") == "0" or not isinstance(c, _CuerdaDeAmarre):
        return False
    hitos = c.c.hitos
    return any(k.startswith("vuelta") for k in hitos) and any(k.startswith("ahorcado") for k in hitos)


def tallado(n: int, g, c, hito: str, previo: str | None,
            trayectoria: list | None = None) -> Resultado | None:
    """El paso n de un amarre, tallado con el motor (`nudos/fisica/asentar.py`, `tallar`): las
    vueltas, los ahorcados y el cierre se acortan hasta su tensión, la cuerda corre por el nudo y
    lo que sobra sale por el chicote, así que tiene los puntos del paso, cada h desde el firme.
    Cada punto lleva la zona del punto de la cuerda de partida de donde viene (su coordenada
    material; el chicote alargado, la de la punta), y cada ronda se comprueba como un paso: queda
    la más apretada que tiene la secuencia del método y cumple los límites, también con el chicote
    alargado. Con `trayectoria`, se le agregan las cuerdas del motor del tallado que queda
    (`tallar`). Las medidas dicen cuánto se alargó el chicote (`chicote_alargado`).

    Como al asentar un paso (`libre.asentar_o_relajar`), si la cuerda asentada antes de acortar
    nada no cumple (en el trípode, separar deja un codo), se talla desde la cuerda relajada. Si
    no se pudo acortar nada que cumpla, None: queda el apretado de antes."""
    from ..fisica.asentar import partes_de_amarre, tallar, tensiones_de_amarre
    from ..libre import LIMITES_MOTOR
    t, X, h, s_ctrl, zonas, secuencia, quietos, solido, penetracion = _trazado(n, g, c, hito, previo)
    s_hitos = {k: float(s_ctrl[i]) for k, i in c.c.hitos.items() if i <= t.fin}
    medir = _medir(n, solido, penetracion)

    def comprobar(Y, material):
        zn = zonas_materiales(material, zonas)
        return _resultado(n, Y, h, secuencia, None, buscar=lambda Z: g.buscar(Z, h, zn, t),
                          medir=medir, limites=LIMITES_MOTOR)

    def talla(Xp, separada=False):
        tray = None if trayectoria is None else []
        a = tallar(Xp, h, partes_de_amarre(len(X), s_hitos, h), solido,
                   tension_inicial=tensiones_de_amarre(len(X), s_hitos, h, float(s_ctrl[t.fin]),
                                                       "apretada"),
                   quietos=quietos, aceptar=lambda Y, m: not comprobar(Y, m).fallas,
                   separada=separada, trayectoria=tray)
        return a, tray

    a, tray = talla(X)
    if a.aceptada is None:
        a, tray = talla(relajar(X, h, anfitrion=solido, gravedad=np.zeros(len(X), bool),
                                pasadas_largo=PASADAS_LARGO, quietos=quietos), separada=True)
    if not a.aceptada:     # None, o la ronda 0: nada se acortó
        return None
    if trayectoria is not None:
        trayectoria.extend(tray)
    r = comprobar(a.X, a.material)
    r.giro = t.giro
    r.medidas["chicote_alargado"] = round(a.sale, 3)
    return r


def zonas_materiales(material, zonas) -> np.ndarray:
    """La zona de cada punto de una cuerda remuestreada, por su coordenada material (el índice
    fraccionario del punto de la cuerda de partida donde cae): la de los dos puntos entre los que
    cae, si la comparten; si no, ninguna (-1), como en construir_paso."""
    a = np.clip(np.floor(np.asarray(material, float)).astype(int), 0, len(zonas) - 1)
    b = np.minimum(a + 1, len(zonas) - 1)
    return np.where(zonas[a] == zonas[b], zonas[a], -1)


def voltear_sin_relajar(r: Resultado, secuencia) -> Resultado:
    """El paso visto por detrás, en un nudo de plantilla sin anfitrión: la cuerda se voltea
    sobre el eje y, como una página, y queda apoyada en la mesa. Es un giro rígido y no se relaja,
    porque la plantilla ya la traza sin relajar; cada cruce queda al revés."""
    from ..cruces import encima
    from .adujado import buscar_en_la_mesa
    X = r.puntos.copy()
    X[:, 0] *= -1
    X[:, 2] = (X[:, 2] + 0.5).max() - X[:, 2]
    X[:, 2] += 0.5 - X[:, 2].min()
    invertida = tuple(tk[:-1] + ("U" if encima(tk) else "O") for tk in secuencia)
    return _resultado(r.n, X, r.h, invertida, None, buscar=lambda Y: buscar_en_la_mesa(Y, r.h))


def mapas(X, cruz: Cruz) -> dict[int, tuple[np.ndarray, np.ndarray, float | None]]:
    """Para cada zona del amarre, las coordenadas de cada punto en su mapa, su «altura» (lo
    que va encima es lo más alto) y el periodo de la segunda coordenada, si es periódica."""
    y_ab, a_ab, r_ab = cruz.abajo(X)
    x_ar, a_ar, r_ar = cruz.arriba(X)
    giro = np.unwrap(np.arctan2(X[:, 1], X[:, 0]))
    return {
        ABAJO: (np.column_stack([y_ab, np.unwrap(a_ab) * cruz.rb]), r_ab, 2 * math.pi * cruz.rb),
        ARRIBA: (np.column_stack([x_ar, np.unwrap(a_ar) * cruz.rb]), r_ar, 2 * math.pi * cruz.rb),
        CINTURA: (np.column_stack([X[:, 2], giro * RADIO_CINTURA]), np.hypot(X[:, 0], X[:, 1]),
                  2 * math.pi * RADIO_CINTURA),
        MESA: (X[:, :2], X[:, 2], None),
    }


def buscar(X, h, zonas, cruz: Cruz) -> tuple[list[Cruce], list[tuple[float, float]]]:
    """Los cruces de la cuerda del amarre, zona por zona, ordenados por su primera pasada, con
    la altura de sus dos pasadas."""
    s = np.arange(len(X)) * h
    cruces, alturas = [], []
    for zona, (M, alto, periodo) in mapas(X, cruz).items():
        validos = (zonas[:-1] == zona) & (zonas[1:] == zona)
        for sa, sb, seno, _ in cruces_2d(M, validos, h, periodo=periodo):
            p = (float(np.interp(sa, s, X[:, 0])), float(np.interp(sa, s, X[:, 1])))
            cruces.append(Cruce(sa, sb, p, seno))
            alturas.append((float(np.interp(sa, s, alto)), float(np.interp(sb, s, alto))))
    orden = sorted(range(len(cruces)), key=lambda k: cruces[k].sa)
    return [cruces[k] for k in orden], [alturas[k] for k in orden]
