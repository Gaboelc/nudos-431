"""Las fallas con cuerpos que se mueven (T21e): la tabla de la eslinga y el palo del amarre.

Como `fisica.usar.usar_error`, pero lo que la cuerda sostiene también se mueve (`fisica.cuerpos`). Cada
uso se le da al nudo con el error y al bien hecho, con las mismas manos y la misma fuerza, y da un
`Usado`, con la matriz de cada cuerpo en cada cuadro en `movimientos`. Va en su propio módulo, que
`animar` no importa: agregar una falla no vuelve a atar los pilotos.

- **`subir-la-tabla`** (la eslinga con el seno por debajo, y bien hecha): la otra punta de la tabla
  descansa en la mesa y dos manos tiran del firme y del chicote hacia arriba, por los costados de la
  tabla. Con cuerda real (Gabriel, 29 nov), con el error «Giró y se zafó».
- **`levantar-de-una-punta`** (con una sola eslinga, bien hecha): las mismas manos, hasta levantar la
  tabla de verdad. Con cuerda real «Se inclinó»: quedó colgando de esa punta.
- **`empujar`** (el amarre flojo, y bien hecho): una mano empuja la punta del palo de arriba. Con cuerda
  real, flojo, «Gira y también se corre».

La tabla entera y los palos van con su peso de madera. Unidades: diámetros (8 mm), newtons y segundos.
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

from .fisica import solidos as _solidos
from .fisica.atar import FPS
from .fisica.contacto import DHAT, DMIN, EPS_ROCE, cilindro
from .fisica.cuerpos import ARRANCA, Cuerpo, Empuje, comprobar, inercia_caja, inercia_cilindro, mover
from .fisica.integrador import GRAVEDAD
from .fisica.usar import Mano, Usado

MADERA = 500.0                  # kg/m³: pino
D = 0.008                       # m: el diámetro de la cuerda
ADENTRO = DMIN + DHAT / 2 - 0.5 # d: lo que la malla de un sólido va por dentro de su superficie

# La tabla.
LARGO_TABLA = 125.0             # d: la tabla entera, de 1 m
TOMA = 3                        # nodos que toma cada mano
A_LOS_LADOS = 15.5              # d: dónde toma la mano cada extremo, desde el medio de la tabla
ADENTRO_Y = 0.22                # las manos van hacia arriba y un poco hacia adentro; con una sola eslinga, que
                                # sube 60 d, derecho: si no, se cruzarían
VEL_SUBIR = 10.0                # d/s
FUERZA_SUBIR = 20.0             # N, cada mano
SUBE = 12.0                     # d: lo que sube la punta de la tabla con la eslinga bien hecha
SUBE_SOLA = 60.0                # d: y con una sola, hasta levantarla (28° de inclinación)
QUIETO = 1.0                    # s que se mira después
MAXIMO, MAXIMO_SOLA = 10.0, 14.0    # s
GIRA_POCO = 8.0                 # grados alrededor de su largo: lo más que gira con la eslinga bien hecha
GIRA_MUCHO = 30.0               # y lo menos que gira con el error
VOLTEA = 150.0                  # con el error, las manos siguen hasta que la tabla se voltea o la cuerda
ZAFADA = 0.3                    # se zafa: da menos de esto de vuelta alrededor de la tabla
INCLINA = 25.0                  # grados: con una sola eslinga, lo que se inclina

# El palo.
VEL_EMPUJE = 10.0               # d/s
FUERZA_EMPUJE = 20.0            # N
RECORRIDO_EMPUJE = 8.0          # d: a 18 d del cruce, 24°
EMPUJA = (0.3, 2.0)             # s: desde cuándo y hasta cuándo empuja; después, suelta
TOTAL_EMPUJE = 2.6              # s
MALLA_PALO = 32.0               # d: el largo de la malla del palo, alrededor del cruce
FUERZA_CONTACTO = 30.0          # N: lo más que se espera en un contacto, para la barrera
FLOJO_GIRA, FLOJO_CORRE = 12.0, 0.5   # grados y d: lo menos que gira y se corre el flojo
BIEN_GIRA, BIEN_CORRE = 3.0, 0.2      # y lo más que se mueve el bien hecho, desde que se empuja (Gabriel, 30 nov)
TENSION_AMARRE = 98.0           # N: la de las vueltas del amarre tallado (medida el 28 nov, tasks/t/t21e.md)
ATADO_CERCA, ATADO_HASTA = 2.0, 12.0  # d: lo atado es lo que está a menos de esto de la madera y del cruce


def _peso(volumen_d3: float) -> float:
    return MADERA * volumen_d3 * D ** 3 * 9.81


# --------------------------------------------------------------------------
# La tabla
# --------------------------------------------------------------------------
def tabla(anfitrion, largo: float = LARGO_TABLA) -> Cuerpo:
    """La tabla entera, con la punta en x = 0 como en la ficha: suelta, con su peso, apoyada por sus
    esquinas a la altura de la ficha (la cuerda pasa por debajo). La mesa es la de la cuerda."""
    from .anfitrion import Tablon
    tab = Tablon(replace(anfitrion, largo=largo))
    malla, = _solidos.mallas(tab, ADENTRO)
    lados = (largo, tab.ancho, tab.grueso)
    peso = _peso(float(np.prod(lados)))
    g = GRAVEDAD / D
    abajo = tab.zc - tab.grueso / 2
    # Las ocho: con el error se voltea, y cae sobre la otra cara.
    esquinas = [(x, y, z) for x in (-largo, 0.0) for y in (-tab.ancho / 2, tab.ancho / 2)
                for z in (abajo, abajo + tab.grueso)]
    c = Cuerpo(malla, peso, inercia_caja(peso / g, lados), (-largo / 2, 0.0, tab.zc), apoyos=esquinas, suelo=abajo)
    c.tab = tab
    return c


def postura(M, largo: float = LARGO_TABLA) -> tuple[float, float, float]:
    """Cómo está la tabla con la matriz M: cuánto subió su punta, y en grados cuánto se inclina a lo largo
    y cuánto gira alrededor de su largo."""
    R = np.asarray(M, float)[:3, :3]
    u = R[:, 0]
    inclina = math.degrees(math.asin(np.clip(u[2], -1.0, 1.0)))
    # El giro: el costado de la tabla contra la horizontal perpendicular a su largo.
    h = np.cross([0.0, 0.0, 1.0], u)
    h = h / max(np.linalg.norm(h), 1e-9)
    n = np.cross(u, h)
    gira = math.degrees(math.atan2(float(R[:, 1] @ n), float(R[:, 1] @ h)))
    punta = np.array([0.0, 0.0, 2.5])
    return float((R @ punta + np.asarray(M, float)[:3, 3])[2] - punta[2]), inclina, gira


def manos_de_la_tabla(X, recorrido: float, adentro: float = ADENTRO_Y) -> list[Mano]:
    """Las dos manos: toman el firme y el chicote a A_LOS_LADOS del medio de la tabla (lo que sobra
    cuelga de la mano) y van hacia arriba y, `adentro` por cada d que suben, hacia el medio."""
    X = np.asarray(X, float)
    out = []
    for orden, s in ((range(len(X)), -1.0), (range(len(X) - 1, -1, -1), 1.0)):
        k = next(i for i in orden if abs(X[i, 1]) <= A_LOS_LADOS)
        nodos = np.arange(k, k + TOMA) if s < 0 else np.arange(k - TOMA + 1, k + 1)
        d = np.array([0.0, -s * adentro, 1.0])
        out.append(Mano(nodos, d, VEL_SUBIR, FUERZA_SUBIR, recorrido))
    return out


def abraza(X, M, tab) -> float:
    """Cuántas vueltas da la cuerda alrededor de la tabla, en su marco."""
    M = np.asarray(M, float)
    Y = (np.asarray(X, float) - M[:3, 3]) @ M[:3, :3]
    a = np.unwrap(np.arctan2(Y[:, 2] - tab.zc, Y[:, 1]))
    return float((a[-1] - a[0]) / (2 * math.pi))


def _usado(m, cuerpo, nombre: str, fases: dict, medidas: dict, fallas, utileria=()) -> Usado:
    from .fisica.calidad import largo, medir
    L = np.array([largo(x) for x in m.X])
    L = L / L[0]
    fallas = list(fallas)
    if L.min() < 0.995 or L.max() > 1.005:
        fallas.append(f"el largo de la cuerda va de {L.min():.4f} a {L.max():.4f} del de partida; el máximo es ±0,5 %")
    q = medir(m.X, FPS)
    medidas = {**medidas, "cuadros": len(m.X), "segundos": round((len(m.X) - 1) / FPS, 2), "newton": m.newton,
               "sin_converger": m.sin_converger, "largo": (round(float(L.min()), 4), round(float(L.max()), 4)),
               "brincos": q["brincos"], "picos": q["picos"], "temblores": q["temblores"]}
    return Usado(m.X, m.manos, None, fases, fallas, medidas, list(utileria),
                 {nombre: np.array(m.matrices[0])})


def subir_la_tabla(X, anfitrion, sube: float = SUBE, maximo: float = MAXIMO, derecha: float = GIRA_POCO,
                   adentro: float = ADENTRO_Y, registro=None) -> Usado:
    """Las dos manos suben la punta de la tabla con la eslinga X (en el marco de la ficha, sobre la
    mesa), hasta que la punta sube `sube` sin girar más de `derecha` grados, la tabla se voltea, la
    cuerda sale o pasan `maximo` s."""
    X = np.asarray(X, float)
    c = tabla(anfitrion)
    manos = manos_de_la_tabla(X, 400.0, adentro)
    estado = {"frena": None, "termina": "tiempo"}

    def frenar(i, x, cs):
        alto, _, gira = postura(cs[0].matriz)
        if abs(abraza(x, cs[0].matriz, c.tab)) < ZAFADA:
            estado["termina"] = "suelta"
        elif abs(gira) >= VOLTEA:
            estado["termina"] = "volteada"
        elif alto >= sube and abs(gira) <= derecha:
            estado["termina"] = "arriba"
        else:
            return False
        estado["frena"] = i
        return True

    def parar(i, x, cs):
        return estado["frena"] is not None and i >= estado["frena"] + round((QUIETO + 0.6) * FPS)

    m = mover(X, [c], round(maximo * FPS), manos=manos, mesa=0.0, fuerza=FUERZA_SUBIR, registro=registro,
              frenar=frenar, parar=parar, arranca=ARRANCA)
    fallas = comprobar(m, [c], mesa=0.0)
    alto, inclina, gira = postura(m.matrices[0][-1])
    v0, v1 = abraza(X, np.eye(4), c.tab), abraza(m.X[-1], m.matrices[0][-1], c.tab)
    medidas = {"sube": round(alto, 2), "inclina": round(inclina, 1), "gira": round(gira, 1),
               "gira_max": round(max(abs(postura(M)[2]) for M in m.matrices[0]), 1),
               "vueltas": (round(v0, 2), round(v1, 2)),
               "termina": estado["termina"]}
    n = len(m.X) - 1
    fases = {"quieto": (0, min(18, n)), "subir": (min(18, n), estado["frena"] or n)}
    if estado["frena"]:
        fases[estado["termina"]] = (estado["frena"], n)
    return _usado(m, c, "tablon", fases, medidas, fallas)


def falla_de_la_eslinga(bien, mal, anfitrion) -> tuple[Usado, Usado]:
    """`subir-la-tabla` con la eslinga bien hecha y con el error: (bien, mal)."""
    ub, um = subir_la_tabla(bien, anfitrion), subir_la_tabla(mal, anfitrion)
    if ub.medidas["termina"] != "arriba" or ub.medidas["gira_max"] > GIRA_POCO:
        ub.fallas.append(f"bien hecha, la eslinga no sube la tabla sin que gire ({ub.medidas})")
    if um.medidas["gira_max"] < GIRA_MUCHO and um.medidas["termina"] != "suelta":
        um.fallas.append(f"con el error, la tabla sube igual: la falla no se ve ({um.medidas})")
    return ub, um


def levantar_de_una_punta(bien, anfitrion) -> Usado:
    """Con una sola eslinga, las manos levantan la tabla: se inclina hasta colgar de esa punta."""
    u = subir_la_tabla(bien, anfitrion, sube=SUBE_SOLA, maximo=MAXIMO_SOLA, derecha=VOLTEA, adentro=0.0)
    if u.medidas["inclina"] < INCLINA:
        u.fallas.append(f"con una sola eslinga, la tabla no se inclina ({u.medidas})")
    return u


# --------------------------------------------------------------------------
# El amarre
# --------------------------------------------------------------------------
def palo_de_arriba(cruz, empujes=(), largo: float | None = None) -> Cuerpo:
    """El palo de arriba de la cruz: gira alrededor del eje vertical del cruce y se corre a lo largo del
    de abajo, apoyado en él."""
    largo = cruz.largo if largo is None else largo
    r = cruz.radio
    # La malla, solo hasta donde llega la cuerda: el resto no la toca.
    s = cilindro((0.0, 0.0, cruz.zt), (1, 0, 0), r - ADENTRO, min(largo, MALLA_PALO), lados=64, anillos=41)
    peso = _peso(math.pi * r * r * largo)
    return Cuerpo(s, peso, inercia_cilindro(peso * D / GRAVEDAD, r, largo, 0), (0.0, 0.0, cruz.zt),
                  corre=[(0.0, 1.0, 0.0)], gira=[(0.0, 0.0, 1.0)], empujes=empujes, freno=0.05)


def tensos(X, cruz, tension: float) -> np.ndarray:
    """Los largos de reposo de la cuerda de un amarre apretado: lo atado (lo que está junto a la madera,
    cerca del cruce), más corto que como está, con esa tensión. El apretado de la ficha no la lleva."""
    from .fisica.materiales import CUERDA_8MM
    X = np.asarray(X, float)
    L = np.linalg.norm(np.diff(X, axis=0), axis=1)
    m = (X[1:] + X[:-1]) / 2
    a_madera = np.minimum(np.hypot(m[:, 1], m[:, 2] - cruz.zt), np.hypot(m[:, 0], m[:, 2] - cruz.zb)) - cruz.radio
    atado = (a_madera < ATADO_CERCA) & (np.hypot(m[:, 0], m[:, 1]) < ATADO_HASTA)
    return L / (1.0 + tension * atado / CUERDA_8MM.EA)


def medidas_del_empuje(matrices) -> dict:
    """Lo que gira (grados) y se corre (d) el palo, lo más y al final, desde que la mano empieza a
    empujar. Antes la cuerda se acomoda, porque la pose no trae su tensión, y eso no es del empujón."""
    k = min(len(matrices) - 1, int(round(EMPUJA[0] * FPS)))
    M = np.asarray(matrices, float)[k:]
    gira, corre = np.degrees(np.arctan2(M[:, 1, 0], M[:, 0, 0])), M[:, 1, 3]
    gira, corre = gira - gira[0], corre - corre[0]
    return {"gira_max": round(float(np.abs(gira).max()), 1), "corre_max": round(float(np.abs(corre).max()), 2),
            "gira": round(float(gira[-1]), 1), "corre": round(float(corre[-1]), 2)}


def empujar(X, anfitrion, tension: float = 0.0, maximo: float = TOTAL_EMPUJE, registro=None) -> Usado:
    """Una mano empuja de lado la punta del palo de arriba del amarre X (en el marco de la ficha), con
    FUERZA_EMPUJE como mucho; después lo suelta. Lo atado va con esa `tension`: un amarre flojo, sin
    ninguna."""
    from .anfitrion import Cruz
    X = np.asarray(X, float)
    cruz = Cruz(anfitrion)
    punta = (0.9 * cruz.largo / 2, 0.0, cruz.zt)
    e = Empuje(punta, (0.0, 1.0, 0.0), VEL_EMPUJE, FUERZA_EMPUJE, recorrido=RECORRIDO_EMPUJE, desde=EMPUJA[0],
               hasta=EMPUJA[1])
    c = palo_de_arriba(cruz, [e])
    abajo = cilindro((0.0, 0.0, cruz.zb), (0, 1, 0), cruz.radio - ADENTRO, cruz.largo, lados=64, anillos=2)
    n = len(X)
    # Las dos puntas de la cuerda quedan donde están: el chicote del comienzo y el del final.
    manos = [Mano(np.arange(2), (0, 0, 1), 0.0, 1e4, 0.0), Mano(np.arange(n - 2, n), (0, 0, 1), 0.0, 1e4, 0.0)]
    m = mover(X, [c], round(maximo * FPS), manos=manos, quietos=[abajo], mesa=0.0, fuerza=FUERZA_CONTACTO,
              eps_roce=EPS_ROCE, largos=tensos(X, cruz, tension), registro=registro, arranca=ARRANCA)
    fallas = comprobar(m, [c], [abajo], mesa=0.0)
    medidas = medidas_del_empuje(m.matrices[0])
    q = lambda s: min(len(m.X) - 1, int(round(s * FPS)))   # noqa: E731
    fases = {"quieto": (0, q(EMPUJA[0])), "empujar": (q(EMPUJA[0]), q(EMPUJA[1])), "soltar": (q(EMPUJA[1]), len(m.X) - 1)}
    return _usado(m, c, "palo-arriba", fases, medidas, fallas)


def falla_del_amarre(bien, flojo, anfitrion) -> tuple[Usado, Usado]:
    """`empujar` con el amarre bien hecho y con el flojo: (bien, flojo)."""
    ub, um = empujar(bien, anfitrion, tension=TENSION_AMARRE), empujar(flojo, anfitrion)
    if ub.medidas["gira_max"] > BIEN_GIRA or ub.medidas["corre_max"] > BIEN_CORRE:
        ub.fallas.append(f"bien hecho, el palo se mueve con el empujón ({ub.medidas})")
    if um.medidas["gira_max"] < FLOJO_GIRA or um.medidas["corre_max"] < FLOJO_CORRE:
        um.fallas.append(f"flojo, el palo no gira o no se corre ({um.medidas}): la falla no se ve")
    return ub, um


# El uso de la especificación (`uso`) → su falla: (bien, mal, anfitrión) → (bien, mal).
USOS = {"subir-la-tabla": falla_de_la_eslinga, "empujar": falla_del_amarre}


def bien_hecho(spec, modelo) -> np.ndarray:
    """La cuerda del nudo bien hecho, como se usa en su falla."""
    from .animar import cuerda_visible, poses_atado
    if spec.error.uso == "empujar" and modelo.apretado is not None:
        return np.asarray(modelo.apretado.puntos, float)
    pose = poses_atado(modelo)[-1]
    return cuerda_visible(pose.X, pose.h, getattr(pose, "visible", None))[0]


def falla(spec, modelo, terminado, visible=None) -> tuple[Usado, Usado]:
    """El uso del error de la especificación con cuerpos que se mueven: (bien, mal), con el nudo bien
    hecho (la última pose del video; en un amarre, el apretado de la ficha) y con el terminado con el
    error (el último cuadro de su atado)."""
    from .animar import cuerda_visible
    X = bien_hecho(spec, modelo)
    mal = np.asarray(terminado, float)
    if visible is not None:
        mal = cuerda_visible(mal, float(np.linalg.norm(np.diff(mal, axis=0), axis=1).mean()), visible)[0]
    return USOS[spec.error.uso](X, mal, spec.anfitrion)


def otros(spec, modelo) -> dict[str, Usado]:
    """Las fallas de los «otros errores» que llevan escena con cuerpos: su `cambio` (o su
    `uso`) → su `Usado`."""
    from .animar import poses_atado
    out = {}
    for o in spec.error.otros if spec.error is not None else ():
        if o.uso == "levantar-de-una-punta":
            out[o.cambio or o.uso] = levantar_de_una_punta(poses_atado(modelo)[-1].X, spec.anfitrion)
    return out


def cuerpos_de(spec) -> list[dict]:
    """Los cuerpos de las fallas de una especificación, para dibujarlos: el nombre (el de `movimientos`),
    y un cilindro (`a`, `b` y `r`) o una caja (`centro` y `medio`), en el marco de la ficha."""
    if spec.anfitrion.tipo == "cruz":
        from .anfitrion import Cruz
        c = Cruz(spec.anfitrion)
        L = c.largo / 2
        return [{"nombre": "palo-abajo", "a": [0, -L, c.zb], "b": [0, L, c.zb], "r": c.radio},
                {"nombre": "palo-arriba", "a": [-L, 0, c.zt], "b": [L, 0, c.zt], "r": c.radio}]
    t = tabla(spec.anfitrion).tab
    return [{"nombre": "tablon", "centro": [-LARGO_TABLA / 2, 0.0, t.zc],
             "medio": [LARGO_TABLA / 2, t.ancho / 2, t.grueso / 2]}]
