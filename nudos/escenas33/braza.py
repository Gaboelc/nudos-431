"""«En la práctica» de la vuelta de braza: el atado de leña que sube desde la rama (`atado-de-lena`).

Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`, y la lámina que aprobó Gabriel el 22 dic):
1. **Los pasos,** en el atado acostado en la tierra, girado media vuelta respecto de la copia del lugar: el nudo se ve como
   en la ficha, de este lado, y queda en el medio de la leña. El firme sale por la punta del atado y sigue en la tierra.
2. **Apretar,** a lo largo del atado: el del atado del video.
3. **Subir** (después de un corte): el firme ya pasa por la rama. Una mano, fuera del cuadro, tira de él, y el motor dice lo
   demás: la leña rueda, se despega y cuelga de su nudo, con su peso. Parte del nudo apretado en 2, nunca del flojo.
4. **En el aire:** cuelga, casi quieta.
5. **Bajar:** la leña vuelve al suelo y el firme queda flojo.
6. **Deshacer** (después de otro corte): la mano desenrolla el chicote por donde lo enrolló: los pasos de `DESHACE`, al revés.
   Con el firme flojo, la vuelta no se cae sola: en el motor, el chicote sigue apretado contra la leña, y tirando del lazo o
   de una vuelta con 20 a 60 N corre pocos d y se traba (22 dic).
7. **Soltar:** cuando la punta ya salió de la vuelta, la mano la lleva hacia la cámara y la suelta, y el chicote cae con su
   peso y queda acostado en la tierra, todo con el motor. Con el paso 4 al revés hasta el final quedaba detrás de la leña, de
   punta a la cámara, y parecía parado en el aire (Gabriel, 23 dic: «Apruebo con arreglo»); y suelto encima de la leña se
   abría como un aro y se iba también hacia atrás.

La pieza: la cuerda del nudo en `X`, el firme en `cuerdas` («firme-suelto», mientras se ata; «firme», del nudo a la rama y a
la tierra del otro lado) y el atado en `movimientos`.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "atado-de-lena"
Z = np.array([0.0, 0.0, 1.0])
# De la ficha al mundo: el palo de la ficha, a lo largo del atado, con el firme hacia +y; así las tomas ven su cara.
GIRO = np.column_stack([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], Z])
MEDIO = 5.2             # d: la x de la ficha que va en el medio del atado, para que cuelgue parejo: con 4,9 o 5,9 se inclina
                        # 30° para un lado o para el otro
PESO = 13.0             # N: 1,3 kg de leña menuda
DEJA = -1.0             # d: la x de la ficha donde el firme deja la leña para subir
DOBLA = 2.5             # d: el radio con que la deja
FRENTE = 4.0            # d: lo que la mano queda hacia la cámara desde el medio del atado
MANO = 36.0             # d: la altura de la mano al empezar
SUBE = 52.0             # d: lo que sube la mano
RAPIDO = 9.0            # d/s: la mano que sube y baja la leña
FUERZA = 80.0           # N: lo más que tira
ASIENTA = 1.0           # s: lo que se sigue mirando después de subir, antes del corte
CUELGA = 4.0            # s: en el aire
AFLOJA = 0.5            # d: lo que la mano sigue bajando con la leña ya en el suelo; con 14, el firme hacía un gancho, y
#   con 5, una onda parada en el aire
AIRE = 3e-6             # N·s/d por nodo: el aire en la cuerda, el de `anilla.AIRE`. Con el de `usar` (3e-3), a 9 d/s cada
#   nodo se frenaba con 80 veces su peso: el chicote, que cuelga hacia un lado, empujaba la leña con 9 N y la volteaba al
#   bajar, y lo flojo se quedaba parado en el aire
EPS_ROCE = 1e-4         # d por paso: con el de siempre (1e-3), la vuelta se corría por la leña mientras colgaba
DESHACE = ("paso 4", "paso 5")  # los pasos del atado que se ven al revés para soltarlo
SUELTA = 300            # cuadros del principio del paso 4 que no se deshacen: la punta ya salió, y de ahí la lleva la mano
LLEVA = (-0.35, 0.93, -0.1)     # hacia dónde la lleva: a la cámara y hacia el firme
LLEVA_LARGO, LLEVA_RAPIDO, LLEVA_FUERZA = 34.0, 25.0, 10.0      # d, d/s y N
CAE_S = 2.5             # s: lo que se ve caer
LLEGA, INCLINA = 30.0, 12.0     # d y grados: lo menos que sube la leña, y lo más que se inclina mientras cuelga o baja
BAJA_EN = 34.0          # d: en lo que el firme, mientras se ata, baja de la punta del atado a la tierra
SIGUE = 45.0            # d: y lo que sigue por ella
FIRME = 860.0           # d: de la mano a la punta del firme, por encima de la rama
H = 0.5                 # d: entre nodo y nodo del firme de la rama


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def centro_y_eje(atado: dict) -> tuple[np.ndarray, np.ndarray, float]:
    a, b = np.asarray(atado["a"], float), np.asarray(atado["b"], float)
    return (a + b) / 2, (b - a) / np.linalg.norm(b - a), float(np.linalg.norm(b - a))


def matriz(atado: dict, zc: float) -> np.ndarray:
    """La del nudo en el atado acostado: `MEDIO` en el medio de la leña."""
    c, _, _ = centro_y_eje(atado)
    return P.matriz(GIRO, c - GIRO @ np.array([MEDIO, 0.0, zc]))


def firme_suelto(p, t, h: float) -> np.ndarray:
    """El firme mientras se ata: de la punta de la pieza (p, con su dirección t) baja a la tierra y sigue en ella."""
    t = np.array([t[0], t[1], 0.0]) / np.hypot(t[0], t[1])
    q = np.asarray(p, float) * [1.0, 1.0, 0.0] + BAJA_EN * t + [0.0, 0.0, 0.5]
    return P.remuestrear(P.unir(P.curva(p, t, q, t), np.vstack([q, q + SIGUE * t])), h)


def partida(fin, atado: dict) -> tuple[np.ndarray, int]:
    """La cuerda con que empieza a subir: el nudo apretado `fin` (en el mundo, con el firme en su primer nodo), con el firme
    que deja la leña y sube a la mano; y cuántos nodos van antes de los que siguen en su lugar."""
    fin = np.asarray(fin, float)
    c, _, _ = centro_y_eje(atado)
    h = float(np.median(np.linalg.norm(np.diff(fin, axis=0), axis=1)))
    i = int(np.argmax((fin - c) @ GIRO[:, 0] >= DEJA - MEDIO))
    fuera = -GIRO[:, 1]                                   # hacia la cámara
    A, q, _ = P.arco(fin[i], P.salida(fin, i, -1), fuera, DOBLA)
    mano = np.array([c[0], c[1], MANO]) + FRENTE * fuera
    F = P.remuestrear(P.unir(A, P.curva(q, fuera, mano, Z, n=300)), h)
    return np.vstack([F[:0:-1], fin[i:]]), len(F) - 1


def cuerpo(atado: dict, r: float, peso: float = PESO):
    """El atado como un cuerpo rígido, apoyado en la tierra por los bordes de sus puntas."""
    from ..fisica.contacto import DHAT, DMIN, cilindro
    from ..fisica.cuerpos import Cuerpo, inercia_cilindro
    from ..fisica.integrador import GRAVEDAD
    c, w, largo = centro_y_eje(atado)
    u = np.cross(w, Z)
    apoyos = [c + s * largo / 2 * w + r * (math.cos(t) * u + math.sin(t) * Z)
              for s in (-1, 1) for t in np.linspace(0.0, 2 * math.pi, 24, endpoint=False)]
    return Cuerpo(cilindro(tuple(c), tuple(w), r - (DMIN + DHAT / 2 - 0.5), largo, lados=64, anillos=41), peso,
                  inercia_cilindro(peso / (GRAVEDAD / 0.008), r, largo, int(np.argmax(np.abs(w)))), c, apoyos=apoyos,
                  suelo=float(c[2]) - r)


@dataclass(frozen=True)
class Lena:
    """El atado quieto en el suelo, para el motor."""
    atado: dict
    r: float

    def mallas_motor(self, adentro: float) -> list:
        from ..fisica.contacto import cilindro
        c, w, largo = centro_y_eje(self.atado)
        return [cilindro(tuple(c), tuple(w), self.r - adentro, largo, lados=64, anillos=41)]


def colgar(fin, atado: dict, r: float, aviso=None) -> dict:
    """La leña que sube, cuelga y baja, con el motor. `fin`: el nudo apretado, en el mundo; `r`: el radio del
    palo de la ficha. Da los cuadros (`X`, de la mano al chicote, y `M`, la matriz del atado), los nodos que el nudo no
    trae (`firme`), dónde empieza cada fase (`fases`) y las fallas."""
    from ..fisica.cuerpos import comprobar, mover
    from ..fisica.usar import Mano
    x, nf = partida(fin, atado)
    c, w, _ = centro_y_eje(atado)
    k = cuerpo(atado, r)
    X, Ms, fases, fallas = [x], [np.eye(4)], {}, []

    def corre(nombre, segundos, manos):
        def registro(i, y, cs):
            X.append(y.copy())
            Ms.append(cs[0].matriz.copy())
            if aviso is not None and i % 30 == 0:
                q, e = P.en_el_mundo(Ms[-1], [c])[0], Ms[-1][:3, :3] @ w
                aviso(f"  {nombre} {i / P.FPS:5.2f} s: la leña a {q[2] - c[2]:5.1f} d, inclinada "
                      f"{math.degrees(math.asin(e[2])):5.1f}°")
        de = len(X) - 1
        m = mover(X[-1], [k], _q(segundos), manos=manos, mesa=0.0, fuerza=40.0, eps_roce=EPS_ROCE, arranca=0.3,
                  registro=registro, viscosidad=AIRE)
        fases[nombre] = (de, len(X) - 1)
        fallas.extend(f"al {nombre}: {f}" for f in comprobar(m, [k], (), 0.0))

    punta = np.arange(3)
    corre("subir", 0.8 + SUBE / RAPIDO + ASIENTA, [Mano(punta, Z, RAPIDO, FUERZA, SUBE)])
    corre("en el aire", CUELGA, [Mano(punta, Z, 0.0, FUERZA, 0.0)])
    baja = float(P.en_el_mundo(Ms[-1], [c])[0, 2] - c[2]) + AFLOJA
    corre("bajar", 0.8 + baja / RAPIDO + 0.7, [Mano(punta, -Z, RAPIDO, FUERZA, baja)])
    return {"X": X, "M": Ms, "firme": nf, "fases": fases, "fallas": fallas}


def a_la_rama(p, t, rama: dict, cuelga: float, n: int, lado=None) -> np.ndarray:
    """El firme de la mano (p, con su dirección t) a la punta que queda en la tierra, por encima de la rama: siempre con el
    mismo largo, así que lo que sube de este lado baja del otro. `lado`: hacia dónde baja (`lugares.sobre_la_rama`)."""
    from .. import lugares as L
    cola = FIRME - P.largo(L.sobre_la_rama(rama, cuelga, p, t, cola=0.0, lado=lado))
    if cola < 10.0:
        raise ValueError(f"el firme no llega a la tierra del otro lado de la rama: le quedan {cola:.0f} d")
    return P.remuestrear(L.sobre_la_rama(rama, cuelga, p, t, cola=cola, lado=lado), H, n)


def no_sube(m: dict, atado: dict) -> list[str]:
    """Las fallas de la leña: si no llega arriba, si cuelga inclinada o si no vuelve al suelo."""
    c, w, _ = centro_y_eje(atado)
    alto = np.array([P.en_el_mundo(M, [c])[0, 2] - c[2] for M in m["M"]])
    k = m["fases"]["en el aire"][1]
    inclina = np.array([math.degrees(math.asin(float(np.clip((M[:3, :3] @ w)[2], -1.0, 1.0)))) for M in m["M"]])
    fallas = []
    if alto[k] < LLEGA:
        fallas.append(f"la leña sube {alto[k]:.1f} d; por lo menos, {LLEGA}")
    for fase, dice in (("en el aire", "cuelga"), ("bajar", "baja")):
        a, b = m["fases"][fase]
        peor = a + int(np.argmax(np.abs(inclina[a:b + 1])))
        if abs(inclina[peor]) > INCLINA:
            fallas.append(f"la leña {dice} inclinada {inclina[peor]:.0f}° (cuadro {peor}); como mucho, {INCLINA:.0f}°")
    if alto[m["fases"]["bajar"][1]] > 0.5:
        fallas.append(f"la leña no vuelve al suelo: queda a {alto[m['fases']['bajar'][1]]:.1f} d")
    return fallas


def caer(X, atado: dict, r: float, segundos: float = CAE_S) -> tuple[list, list[str], dict]:
    """La cuerda X, del firme al chicote, con la leña quieta en el suelo: la mano lleva la punta del chicote hacia la cámara y
    la suelta. Sus cuadros, las fallas y las medidas. La caída es la de la liberación (`anilla.suelta`), con el firme quieto."""
    from ..fisica.usar import Mano, usar
    from .anilla import QUIETOS, SOSTIENE, suelta
    W, lena = np.asarray(X, float)[::-1], Lena(atado, r)
    n = len(W)
    # Solo de la punta, para que gire con la cuerda: tomada de más nodos, hacía un gancho.
    u = usar(W, [Mano(np.arange(n - QUIETOS, n), Z, velocidad=0.0, fuerza=SOSTIENE, recorrido=0.0),
                 Mano(np.arange(1), LLEVA, velocidad=LLEVA_RAPIDO, fuerza=LLEVA_FUERZA, recorrido=LLEVA_LARGO)], solido=lena,
             maximo=LLEVA_LARGO / LLEVA_RAPIDO + 0.8, antes=0.1)
    Y, fallas, med = suelta(np.asarray(u.X[-1], float), lena, segundos)
    med = {**med, "lleva": round(u.medidas["avance"][1], 1), "la_suelta_en": len(u.X) - 1}
    return [np.asarray(y)[::-1] for y in list(u.X) + Y[1:]], list(u.fallas) + fallas, med


def armar(Xs, fases: dict, fallas: list, atado: dict, rama: dict, zc: float, r: float, cuelga: float, motor=colgar,
          caida=caer, aviso=None) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en la ficha, con sus fases y fallas), el atado de leña y la rama del lugar
    (sus datos). `motor` da los cuadros de la leña que sube y baja (`colgar`)."""
    from .. import lugares as L
    M0 = matriz(atado, zc)
    X = [P.en_el_mundo(M0, x) for x in Xs]
    n_atado, n = len(X), len(X[0])
    h = float(np.median(np.linalg.norm(np.diff(X[-1], axis=0), axis=1)))
    sueltos, hecho = [], {}
    for W in X:
        clave = tuple(np.round(np.r_[W[0], W[6]], 6))
        if clave not in hecho:
            hecho[clave] = firme_suelto(W[0], P.salida(W, 0, -1), h)
        sueltos.append(hecho[clave])
    m = motor(X[-1], atado, r, aviso=aviso)
    cuadros = [np.asarray(x, float) for x in m["X"]]
    corte = len(cuadros[0]) - n                           # de aquí al chicote, los mismos nodos que en el atado
    if corte < 0:
        raise ValueError(f"la cuerda de la subida tiene {-corte} nodos menos que la del atado")
    n_f = int(round(FIRME / H)) + 1
    # Hacia dónde baja, desde el primer cuadro: la leña se mece por debajo de la rama, y el firme saltaba al otro lado.
    hacia = L.en_la_rama(rama, cuelga)[0] - cuadros[0][0]
    firmes = []
    for x in cuadros:
        arriba = a_la_rama(x[0], P.salida(x, 0, -1), rama, cuelga, n_f, lado=hacia)
        firmes.append(np.vstack([x[corte::-1], arriba[1:]]))
    a, b = fases[DESHACE[0]]
    alreves = list(range(a + min(SUELTA, (b - a) // 2), fases[DESHACE[1]][1] + 1))[::-1]
    cae, malas, med = caida(X[alreves[-1]], atado, r)
    X += [x[corte:] for x in cuadros] + [X[k] for k in alreves] + [np.asarray(x, float) for x in cae[1:]]
    suelta = n_atado + len(cuadros)
    F, libre = len(X), suelta + len(alreves) - 1            # en `libre` la mano suelta el chicote
    alreves += [alreves[-1]] * (len(cae) - 1)              # el firme suelto no se mueve mientras cae
    fases = {**fases, **{f: (n_atado + a, n_atado + b) for f, (a, b) in m["fases"].items()}, "deshacer": (suelta, libre),
             "soltar": (libre, F - 1)}
    Ms = np.repeat(np.eye(4)[None], F, axis=0)
    Ms[n_atado:suelta] = m["M"]
    suelto = np.full((F, max(len(f) for f in sueltos), 3), np.nan)
    for k, i in [*enumerate(range(n_atado)), *enumerate(alreves, suelta)]:
        suelto[k, :len(sueltos[i])] = sueltos[i]
    cuerdas = {"firme-suelto": {"desde": 0, "pos": suelto}, "firme": {"desde": n_atado, "pos": np.asarray(firmes)}}
    con_quiebre, peor = [], {}
    for nombre, de, a in (("firme-suelto", 0, n_atado), ("firme", n_atado, suelta), ("firme-suelto", libre, F)):
        i = de - cuerdas[nombre]["desde"]
        q, w = P.quiebres(X[de:a], {nombre: {"desde": 0, "pos": cuerdas[nombre]["pos"][i:i + a - de]}}, a - de,
                          [(nombre, True), ("X", False)], atado=n_atado if not de else 0)
        con_quiebre += q
        peor[nombre if de != libre else "soltar"] = w
    c, w, _ = centro_y_eje(atado)
    k = m["fases"]["en el aire"][1]
    medidas = {"cuadros": F, "segundos": round(F / P.FPS, 2), "cuadros_atado": n_atado,
               "sube": round(float(P.en_el_mundo(m["M"][k], [c])[0, 2] - c[2]), 1),
               "inclina": round(math.degrees(math.asin(float((m["M"][k][:3, :3] @ w)[2]))), 1), "quiebres": peor,
               "soltar": med}
    return Escena33(X, fases, list(fallas) + list(m["fallas"]) + no_sube(m, atado) + [f"al soltar: {x}" for x in malas] + con_quiebre, medidas, cuerdas,
                    {"atado": Ms}, datos={"atado": atado})


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del atado de leña con los tramos del atado del video (`video.atar`)."""
    from .. import lugares as L
    from ..anfitrion import Poste
    l = L.lugar("lena")
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), float(modelo.pasos[-1].h))
    return armar(Xs, fases, fallas, l.objeto("atado").datos, l.objeto("rama").datos, Poste(spec.anfitrion).zc,
                 float(spec.anfitrion.radio), L.CUELGA["braza"], aviso=aviso)
