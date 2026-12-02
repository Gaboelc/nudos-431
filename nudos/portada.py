"""La portada del libro (T11): una cuerda torcida de tres cabos que entra por la izquierda,
dibuja en línea continua los distintivos de las cuatro secciones (Manada, Tropa, Wak y Comunidad),
cada uno en su color, y sale por la derecha. Los cuatro tramos van atados entre sí con un pescador
chico, el nudo de unión del libro (Gabriel, 2 dic de 2026: la D2).

Aquí se arma la geometría, en milímetros de la página (x a la derecha, y hacia abajo, z hacia
arriba de la mesa), y Blender la dibuja (render/blender/portada.py):
- la línea central de cada distintivo sale de su ícono del kit de marca de la AGSCR, adelgazado
  hasta un píxel y recorrido como una sola línea cerrada que sigue derecho en cada cruce. El kit
  es entrada: vive fuera del repositorio (KIT) y aquí no se guarda nada de él;
- en cada cruce, el pase que va después pasa por encima: sube lo justo para no tocar al de
  abajo y vuelve a la mesa;
- la cuerda son tres cabos torcidos alrededor de la línea central, y cada cabo, sus hebras
  torcidas al revés. Las puntas sueltas se destuercen y se abren en hebras.
"""
from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image

from . import BUILD, RAIZ

KIT = Path(os.environ.get("NUDOS_KIT_MARCA", "A:/Scouts/06 Identidad/Kit de Marca"))
ICONOS = {"manada": "MANADA-ICONO-1.png", "tropa": "TROPA-ÍCONO-3.png", "wak": "WAK-ICONO-1.png",
          "comunidad": "COMUNIDAD-ICONO-1.png"}
ORDEN = ("manada", "tropa", "wak", "comunidad")
# Los colores de los distintivos, de la Guía de Uso de Marca (p. 28).
COLORES = {"manada": "#ffd300", "tropa": "#04bc99", "wak": "#00b0c6", "comunidad": "#ed1a39"}
GROSOR = 2.4          # mm, el diámetro de la cuerda
ALTO = 54.0           # mm, el alto de cada distintivo
Y0 = 136.0            # mm, donde empiezan los distintivos, desde arriba de la página
HUECO = 7.0           # mm entre distintivos
COLGADO = 16.0        # mm que baja cada unión por debajo de los distintivos
LAY = 3.0             # largo de una vuelta de los cabos, en diámetros
HEBRAS = 7            # hebras de cada cabo
DESHILACHADO = 2.4    # diámetros que se abre cada punta suelta
PPP = 300
MINIMO_TRAZO = 30      # px del ícono: los lacitos más cortos son del adelgazamiento
PUNTAS_JUNTAS = 14     # px: un trazo con sus puntas así de cerca es cerrado
DOBLADA = 1.12         # diámetros entre la cuerda y su doblez, donde vuelve junto a la línea
PESO_DOBLADA = 0.35     # cuánto cuesta cada mm de cuerda doblada frente a entrar más arriba
BLENDER = RAIZ / "render" / "blender" / "portada.py"


class PortadaError(Exception):
    """No se puede armar la portada así."""


# --------------------------------------------------------------------------
# La línea central de un distintivo
# --------------------------------------------------------------------------
VEC = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]


def adelgazar(b: np.ndarray) -> np.ndarray:
    """Zhang-Suen: el trazo, de un píxel de ancho."""
    b = b.astype(np.uint8).copy()
    while True:
        cambio = False
        for paso in (0, 1):
            p = np.pad(b, 1)
            n = [p[:-2, 1:-1], p[:-2, 2:], p[1:-1, 2:], p[2:, 2:], p[2:, 1:-1], p[2:, :-2], p[1:-1, :-2], p[:-2, :-2]]
            vecinos = sum(n)
            trans = sum(((n[k] == 0) & (n[(k + 1) % 8] == 1)) for k in range(8))
            c = ((n[0] * n[2] * n[4] == 0) & (n[2] * n[4] * n[6] == 0) if paso == 0 else
                 (n[0] * n[2] * n[6] == 0) & (n[0] * n[4] * n[6] == 0))
            quitar = (b == 1) & (vecinos >= 2) & (vecinos <= 6) & (trans == 1) & c
            if quitar.any():
                b[quitar] = 0
                cambio = True
        if not cambio:
            return b


def cadenas(esq: np.ndarray, minimo: int = 4) -> list[np.ndarray]:
    """Todo el esqueleto en cadenas de píxeles (x, y), sin dejar ninguno: se empieza en un píxel
    libre con pocos vecinos libres y se sigue derecho por los libres. Cada cadena empieza y
    termina pegada a otra en los cruces."""
    pts = set(zip(*np.nonzero(esq)))
    libres = set(pts)
    vec = lambda q: [(q[0] + dy, q[1] + dx) for dy, dx in VEC if (q[0] + dy, q[1] + dx) in pts]
    out = []
    while libres:
        inicio = min(libres, key=lambda q: (sum(v in libres for v in vec(q)), q))
        cad = [inicio]
        libres.discard(inicio)
        previos = [v for v in vec(inicio) if v not in libres]
        while True:
            y, x = cad[-1]
            atras = cad[max(0, len(cad) - 8)]
            r = np.array([y - atras[0], x - atras[1]], float)
            r /= np.linalg.norm(r) + 1e-9
            cand = [v for v in vec(cad[-1]) if v in libres]
            if not cand:
                fin = [v for v in vec(cad[-1]) if v not in cad[-3:]]
                if fin and len(cad) > 3:
                    cad.append(max(fin, key=lambda v: np.array([v[0] - y, v[1] - x], float) @ r))
                break
            sig = max(cand, key=lambda v: np.array([v[0] - y, v[1] - x], float) / math.hypot(v[0] - y, v[1] - x) @ r)
            cad.append(sig)
            libres.discard(sig)
        if previos:
            cad.insert(0, previos[0])
        if len(cad) >= minimo:
            out.append(np.array([(x, y) for y, x in cad], float))
    return out


def _rumbo(c: np.ndarray, al_final: bool, n: int = 10) -> np.ndarray:
    """La dirección con que la cadena sale de su extremo (hacia afuera de la cadena)."""
    a, b = (c[-1], c[max(0, len(c) - 1 - n)]) if al_final else (c[0], c[min(len(c) - 1, n)])
    v = a - b
    return v / (np.linalg.norm(v) + 1e-9)


@dataclass
class Trazo:
    """Un trazo del distintivo: una línea que sigue derecho en cada cruce. Cerrado o con sus dos
    puntas; una punta «metida» termina contra otra línea (una T) y va por debajo de ella."""
    puntos: np.ndarray
    cerrado: bool
    metidas: tuple[bool, bool] = (False, False)


def trazos(cads: list[np.ndarray], radio_nodo: float = 6.0) -> list[Trazo]:
    """Las cadenas, empalmadas en trazos: en cada nodo (donde terminan varias cadenas) se
    emparejan las puntas que siguen más derecho; en una T, la que sobra termina ahí. Las cadenas
    cortas entre dos nodos de un mismo cruce (el adelgazamiento parte un cruce en dos) no cuentan.
    Del más largo al más corto."""
    puntas = [(k, fin) for k in range(len(cads)) for fin in (False, True)]
    pos = {p: (cads[p[0]][-1] if p[1] else cads[p[0]][0]) for p in puntas}
    nodo, centros = {}, []
    for p in puntas:
        for i, c in enumerate(centros):
            if np.hypot(*(pos[p] - c)) < radio_nodo:
                nodo[p] = i
                break
        else:
            nodo[p] = len(centros)
            centros.append(pos[p])
    cortas = {k for k, c in enumerate(cads) if len(c) < 2.5 * radio_nodo and nodo[(k, False)] != nodo[(k, True)]}
    raiz = list(range(len(centros)))
    def de(i):
        while raiz[i] != i:
            i = raiz[i]
        return i
    for k in cortas:
        raiz[de(nodo[(k, False)])] = de(nodo[(k, True)])
    nodo = {p: de(i) for p, i in nodo.items()}
    usadas = [k for k in range(len(cads)) if k not in cortas]
    por_nodo: dict[int, list] = {}
    for k in usadas:
        for fin in (False, True):
            por_nodo.setdefault(nodo[(k, fin)], []).append((k, fin))
    pareja, sueltas = {}, {}
    for ps in por_nodo.values():
        ps = list(ps)
        grado = len(ps)
        while len(ps) >= 2:
            mejor = None
            for i in range(len(ps)):
                for j in range(i + 1, len(ps)):
                    a, b = ps[i], ps[j]
                    al = -float(_rumbo(cads[a[0]], a[1]) @ _rumbo(cads[b[0]], b[1]))
                    if mejor is None or al > mejor[0]:
                        mejor = (al, i, j)
            _, i, j = mejor
            pareja[ps[i]], pareja[ps[j]] = ps[j], ps[i]
            ps = [p for t, p in enumerate(ps) if t not in (i, j)]
        for p in ps:
            sueltas[p] = grado >= 3      # en una T, la punta que sobra va metida bajo la otra línea
    out, vistas = [], set()
    def seguir(k, al_derecho):
        partes, inicio = [], (k, al_derecho)
        while True:
            vistas.add(k)
            partes.append(cads[k] if al_derecho else cads[k][::-1])
            salida = (k, True) if al_derecho else (k, False)
            sig = pareja.get(salida)
            if sig is None:
                return partes, False, salida
            k, al_derecho = sig[0], not sig[1]
            if k in vistas:
                return partes, True, salida
    # Primero los que tienen puntas sueltas, desde una de ellas; después los cerrados.
    for p in sueltas:
        if p[0] in vistas:
            continue
        partes, cerrado, salida = seguir(p[0], not p[1])
        out.append(Trazo(np.concatenate(partes), False, (sueltas[p], sueltas.get(salida, False))))
    for k in usadas:
        if k in vistas:
            continue
        partes, cerrado, _ = seguir(k, True)
        out.append(Trazo(np.concatenate(partes), True))
    return sorted(out, key=lambda t: -len(t.puntos))


def suavizar(pts: np.ndarray, ventana: int = 9, cerrada: bool = True) -> np.ndarray:
    """Promedio móvil (circular si la línea es cerrada)."""
    k = np.ones(ventana) / ventana
    modo = "wrap" if cerrada else "edge"
    return np.stack([np.convolve(np.pad(pts[:, i], ventana // 2, mode=modo), k, mode="valid") for i in (0, 1)], -1)


def remuestrear(P: np.ndarray, paso: float) -> np.ndarray:
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = np.arange(0, d[-1] + 1e-9, paso) if d[-1] > 0 else np.zeros(1)
    return np.stack([np.interp(s, d, P[:, i]) for i in range(P.shape[1])], -1)


def distintivo(nombre: str, kit: Path = KIT) -> list[Trazo]:
    """Los trazos del distintivo, suavizados, en píxeles de su ícono (x, y), del más largo al
    más corto."""
    ruta = kit / "Stickers" / ICONOS[nombre]
    if not ruta.exists():
        raise PortadaError(f"No encuentro el ícono {ruta}. El kit de marca va en NUDOS_KIT_MARCA.")
    alfa = np.asarray(Image.open(ruta).convert("RGBA").getchannel("A")) > 128
    out = []
    for tz in trazos_del_dibujo(adelgazar(alfa)):
        P = remuestrear(np.vstack([tz.puntos, tz.puntos[:1]]) if tz.cerrado else tz.puntos, 1.0)
        out.append(Trazo(suavizar(P, 9, tz.cerrado), tz.cerrado, tz.metidas))
    return out


def trazos_del_dibujo(esq: np.ndarray) -> list[Trazo]:
    """Los trazos de un esqueleto, sin los lacitos del adelgazamiento: el principal (el más
    largo), cerrado si sus puntas quedan juntas, y en los demás, metidas las puntas que terminan
    pegadas a otra línea (una T)."""
    tzs = [tz for tz in trazos(cadenas(esq)) if len(tz.puntos) >= MINIMO_TRAZO]
    out = []
    for k, tz in enumerate(tzs):
        cerrado = tz.cerrado or (k == 0 and np.hypot(*(tz.puntos[0] - tz.puntos[-1])) < PUNTAS_JUNTAS)
        metidas = tz.metidas
        if not cerrado:
            otros = [o.puntos for j, o in enumerate(tzs) if j != k] + [tz.puntos[12:-12]]
            cerca = lambda q: any(len(o) and np.min(np.hypot(o[:, 0] - q[0], o[:, 1] - q[1])) < 4.5 for o in otros)
            metidas = (metidas[0] or cerca(tz.puntos[0]), metidas[1] or cerca(tz.puntos[-1]))
        out.append(Trazo(tz.puntos, cerrado, metidas))
    return out


# --------------------------------------------------------------------------
# La disposición en la página
# --------------------------------------------------------------------------
def bezier(p0, p1, p2, p3, n: int = 80) -> np.ndarray:
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = (np.asarray(p, float) for p in (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def rizo(d: float = GROSOR, nucleo: float = 3.2, cola: float = 5.0) -> tuple[np.ndarray, np.ndarray]:
    """El rizo apretado del libro (specs/rizo.yaml), el nudo de unión de dos cuerdas, en mm: la
    cuerda que entra por la izquierda (de su firme a su chicote, que vuelve hacia la izquierda) y
    la que entra por la derecha. Las firmes, recortadas donde empieza el nudo (`nucleo`, en
    diámetros desde el centro), y los chicotes, a `cola` diámetros del centro. Centrado en el nudo."""
    from .construir import construir
    from .spec import cargar
    m = construir(cargar("rizo"))
    a = m.apretado
    if a is None:
        raise PortadaError("El rizo no tiene su terminado apretado.")
    P, cual = np.asarray(a.puntos, float), np.asarray(a.reparto.cuerda)
    izq, der = P[cual == 0], P[cual == 1]
    if izq[0, 0] > der[0, 0]:
        izq, der = der, izq
    i0 = int(np.argmax(izq[:, 0] >= -nucleo))
    i1 = len(izq) - int(np.argmax(izq[::-1, 0] >= -cola))
    j0 = int(np.argmax(der[:, 0] <= nucleo))
    j1 = len(der) - int(np.argmax(der[::-1, 0] <= cola))
    izq, der = izq[i0:i1], der[j0:j1]
    centro = np.array([0.0, (np.r_[izq[:, 1], der[:, 1]].min() + np.r_[izq[:, 1], der[:, 1]].max()) / 2, 0.0])
    # El modelo está en diámetros, con la mesa en z = 0 y la cuerda apoyada en z = 0,5.
    return (izq - centro) * d, (der - centro) * d


@dataclass
class Tramo:
    """Un tramo de cuerda de un solo color: su línea central en 3D (mm) y qué puntas se deshilachan."""
    color: str
    P: np.ndarray
    puntas: tuple[bool, bool]
    fijo: np.ndarray = field(default=None)    # (N,) True donde la altura ya viene dada (el nudo)
    debajo: np.ndarray = field(default=None)  # (N,) True donde pasa por debajo de todo lo que cruza


def tramos(kit: Path = KIT, d: float = GROSOR) -> list[Tramo]:
    """Los cuatro tramos de la portada, en mm de la página carta. Cada uno entra a su distintivo
    por la esquina de abajo a la izquierda, lo recorre entero y sale por el mismo punto hacia la
    unión; en el fondo de cada unión va el rizo, con la cuerda de este tramo entrando por la
    izquierda y la del siguiente por la derecha."""
    R = d / 2
    principal, pedazos, anchos, cajas, dibujos = {}, {}, {}, {}, {}
    for n in ORDEN:
        dibujos[n] = distintivo(n, kit)
        todo = np.concatenate([tz.puntos for tz in dibujos[n]])
        cajas[n] = (*todo.min(0), *todo.max(0))
        anchos[n] = ALTO * (cajas[n][2] - cajas[n][0]) / (cajas[n][3] - cajas[n][1])
    x = (216 - sum(anchos.values()) - HUECO * (len(ORDEN) - 1)) / 2
    for n in ORDEN:
        x0, y0, x1, y1 = cajas[n]
        esc = ALTO / (y1 - y0)
        a_mm = lambda q: np.column_stack([x + (q[:, 0] - x0) * esc, Y0 + (q[:, 1] - y0) * esc])
        # La cuerda principal es el trazo que llega más cerca de las dos esquinas de abajo del
        # distintivo: por ahí entra y sale sin cruzar el dibujo. Los demás van como pedazos.
        todo = np.concatenate([a_mm(o.puntos) for o in dibujos[n]])
        bx0, bx1, by1 = todo[:, 0].min(), todo[:, 0].max(), todo[:, 1].max()
        lejania = lambda q: (q[0] - bx0) + 1.4 * (by1 - q[1])
        lejania_der = lambda q: (bx1 - q[0]) + 1.4 * (by1 - q[1])
        def puntaje(o):
            q = a_mm(o.puntos)
            return min(lejania(v) for v in q) + min(lejania_der(v) for v in q)
        k_principal = min(range(len(dibujos[n])), key=lambda k: puntaje(dibujos[n][k]))
        tz = dibujos[n][k_principal]
        resto = [o for k, o in enumerate(dibujos[n]) if k != k_principal]
        mm = a_mm(tz.puntos)
        if tz.cerrado:
            mm = remuestrear(np.vstack([mm, mm[:1]]), R * 0.25)
            # Entra y sale por el punto más cerca de la esquina de abajo a la izquierda, en el
            # sentido en que al salir va hacia la derecha.
            i = int(np.argmin([lejania(q) for q in mm]))
            mm = np.vstack([mm[i:], mm[1:i + 1]])
            if mm[8, 0] < mm[-9, 0]:
                mm = mm[::-1]
        else:
            mm = remuestrear(mm, R * 0.25)
            if lejania(mm[-1]) < lejania(mm[0]):
                mm = mm[::-1]
            # Las puntas del trazo quedan adentro del dibujo: la cuerda entra por el borde de abajo
            # y va doblada junto a la línea hasta la punta, y al terminar vuelve doblada al borde.
            mm = _doblada(mm, lejania, lejania_der, DOBLADA * d)
        principal[n] = mm
        piezas = [remuestrear(a_mm(o.puntos), R * 0.25) for o in resto]
        pedazos[n] = []
        for k2, (o, P) in enumerate(zip(resto, piezas)):
            # Dentro del distintivo no se ve ninguna punta: un pedazo con sus dos puntas juntas se
            # cierra en un lazo, y si no, cada punta se mete bajo la línea más cercana.
            if np.hypot(*(P[0] - P[-1])) < 1.5 * d:
                P = remuestrear(np.vstack([P, P[:1]]), R * 0.25)
                P = np.vstack([P, P[1:6]])            # un poco más, para que el cierre no deje costura
            else:
                otros = [mm] + [q for j, q in enumerate(piezas) if j != k2]
                P = _meter(P, (True, True), otros, d)
            pedazos[n].append((P, (True, True)))
        x += anchos[n] + HUECO
    izq, der = rizo(d)
    abajo = Y0 + ALTO + COLGADO
    out, desde_nudo = [], None
    for k, n in enumerate(ORDEN):
        for P, _ in pedazos[n]:
            P3 = np.column_stack([P, np.full(len(P), R)])
            # Sus puntas no se ven (van metidas o cerradas): no se deshilachan.
            out.append(Tramo(COLORES[n], P3, (False, False), np.zeros(len(P3), bool),
                             np.zeros(len(P3), bool)))
        mm = principal[n]
        e, f = mm[0], mm[-1]
        planas = []
        if desde_nudo is None:
            planas.append(bezier((-10, e[1] + 6), (e[0] * 0.5, e[1] + 10), (e[0] - 8, e[1] + 6), e))
        else:
            g = desde_nudo[-1, :2]
            planas.append(bezier(g, (g[0] + 10, g[1]), (e[0] - 6, e[1] + 10), e))
        planas.append(mm)
        nudo = None
        if k < len(ORDEN) - 1:
            sig = principal[ORDEN[k + 1]][0]
            cx = (f[0] + sig[0]) / 2
            nudo = izq + [cx, abajo, 0]                     # de su firme a su chicote
            a = nudo[0, :2]
            planas.append(bezier(f, (f[0] + 6, f[1] + 10), (a[0] - 10, a[1]), a))
        else:
            planas.append(bezier(f, (f[0] + 8, f[1] + 8), (f[0] + 14, f[1] + 4), (min(f[0] + 20, 206), f[1] - 2)))
        # Las uniones (todo menos el dibujo) pasan por debajo de lo que cruzan.
        trozos = [remuestrear(q, R * 0.25) for q in planas]
        plano = np.vstack([trozos[0]] + [q[1:] for q in trozos[1:]])
        debajo = np.concatenate([np.full(len(q) - (k2 > 0), k2 != 1) for k2, q in enumerate(trozos)])
        P = np.column_stack([plano, np.full(len(plano), R)])
        fijo = np.zeros(len(P), bool)
        if desde_nudo is not None:
            P = np.vstack([desde_nudo, P[1:]])
            fijo = np.r_[np.ones(len(desde_nudo), bool), fijo[1:]]
            debajo = np.r_[np.zeros(len(desde_nudo), bool), debajo[1:]]
        if nudo is not None:
            P = np.vstack([P, nudo[1:]])
            fijo = np.r_[fijo, np.ones(len(nudo) - 1, bool)]
            debajo = np.r_[debajo, np.zeros(len(nudo) - 1, bool)]
        out.append(Tramo(COLORES[n], P, (desde_nudo is not None, True), fijo, debajo))
        # El que sigue empieza en el chicote de la cuerda de la derecha del nudo y va hacia su firme.
        desde_nudo = None if nudo is None else der[::-1] + [cx, abajo, 0]
    return out


def _meter(P: np.ndarray, metidas: tuple[bool, bool], otros: list[np.ndarray], d: float) -> np.ndarray:
    """Cada punta metida, alargada hasta justo antes del eje de la línea contra la que termina,
    para que quede tapada por ella y no asome cortada."""
    otros = np.concatenate(otros)
    paso = np.linalg.norm(P[1] - P[0]) if len(P) > 1 else d * 0.1
    def hasta(punta, rumbo):
        dist = np.hypot(otros[:, 0] - punta[0], otros[:, 1] - punta[1])
        q = otros[int(np.argmin(dist))]
        v = q - punta
        largo = np.linalg.norm(v)
        v = v / largo if largo > 0.2 * d else rumbo
        # Hasta justo antes del eje de la otra línea: la punta queda debajo de ella, sin asomar
        # del otro lado.
        n = max(1, int(max(largo - 0.05 * d, 0.3 * d) / paso))
        return punta + v * paso * np.arange(1, n + 1)[:, None]
    if metidas[0]:
        r = P[0] - P[min(6, len(P) - 1)]
        P = np.vstack([hasta(P[0], r / (np.linalg.norm(r) + 1e-9))[::-1], P])
    if metidas[1]:
        r = P[-1] - P[max(0, len(P) - 7)]
        P = np.vstack([P, hasta(P[-1], r / (np.linalg.norm(r) + 1e-9))])
    return P


def _doblada(mm: np.ndarray, lejania, lejania_der, sep: float, peso: float = PESO_DOBLADA,
             maximo: float = 0.2) -> np.ndarray:
    """Un trazo abierto con sus puntas adentro del dibujo, con la cuerda doblada: entra por el
    punto del trazo cerca de la esquina de abajo a la izquierda, va junto a la línea hasta la
    primera punta, recorre el trazo y, desde la otra punta, vuelve junto a la línea hasta el punto
    cerca de la esquina de abajo a la derecha. «sep»: entre los ejes de la cuerda y su doblez."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mm, axis=0), axis=1))]
    i1 = int(np.argmin([lejania(q) + peso * s[i] for i, q in enumerate(mm)]))
    i2 = int(np.argmin([lejania_der(q) + peso * (s[-1] - s[i]) for i, q in enumerate(mm)]))
    # Doblada solo si el doblez es corto: si no, se vería medio dibujo doble, y es mejor que la
    # unión llegue a la punta por debajo del dibujo.
    if s[i1] > maximo * s[-1]:
        i1 = 0
    if s[-1] - s[i2] > maximo * s[-1]:
        i2 = len(mm) - 1
    centro = mm.mean(0)
    def junto(tramo):
        """El tramo, corrido «sep» hacia afuera del dibujo, del lado que más se aleja del centro."""
        if len(tramo) < 2:
            return tramo
        tg = np.gradient(tramo, axis=0)
        tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
        nor = np.column_stack([-tg[:, 1], tg[:, 0]])
        a, b = tramo + sep * nor, tramo - sep * nor
        return a if np.mean(np.hypot(*(a - centro).T)) > np.mean(np.hypot(*(b - centro).T)) else b
    if i1 == 0 and i2 == len(mm) - 1:
        return mm
    entrada = junto(mm[: i1 + 1])[::-1]          # del borde hasta la primera punta
    salida = junto(mm[i2:])[::-1]                # de la otra punta de vuelta al borde
    # Las vueltas en las puntas: un medio giro que une la cuerda con su doblez.
    def vuelta(p, q):
        m = (p + q) / 2
        v = q - p
        n = np.array([v[1], -v[0]]) / (np.linalg.norm(v) + 1e-9)
        t = np.linspace(0, np.pi, 12)[1:-1, None]
        return m - v / 2 * np.cos(t) + n * np.linalg.norm(v) / 2 * np.sin(t)
    partes = []
    if i1 > 0:
        partes += [entrada, vuelta(entrada[-1], mm[0])]
    partes.append(mm)
    if i2 < len(mm) - 1:
        partes += [vuelta(mm[-1], salida[0]), salida]
    return np.vstack(partes)


# --------------------------------------------------------------------------
# Los cruces
# --------------------------------------------------------------------------
def alturas(trs: list[Tramo], d: float = GROSOR, lejos: float = 5.0) -> list[Tramo]:
    """En cada cruce, una cuerda pasa por encima de la otra: la que va después en el recorrido,
    salvo que una de las dos sea una unión (`debajo`), que va por debajo. La de arriba sube lo
    justo para no tocar a la de abajo, con una subida suave, y vuelve a la mesa; lo que ya trae su
    altura (el nudo) no se toca. Más cerca que `lejos` diámetros a lo largo de la misma cuerda no
    es un cruce: es la misma cuerda."""
    from scipy.spatial import cKDTree
    R = d / 2
    X = np.concatenate([t.P for t in trs])
    cual = np.concatenate([np.full(len(t.P), k) for k, t in enumerate(trs)])
    s = np.concatenate([np.r_[0, np.cumsum(np.linalg.norm(np.diff(t.P[:, :2], axis=0), axis=1))] for t in trs])
    fijo = np.concatenate([t.fijo for t in trs])
    debajo = np.concatenate([t.debajo if t.debajo is not None else np.zeros(len(t.P), bool) for t in trs])
    orden = np.arange(len(X), dtype=float)
    prioridad = np.where(debajo, orden - 1e9, orden)
    pares = cKDTree(X[:, :2]).query_pairs(d * 1.05, output_type="ndarray")
    if len(pares):
        a, b = pares[:, 0], pares[:, 1]
        cruce = (cual[a] != cual[b]) | (np.abs(s[a] - s[b]) > lejos * d)
        a, b = a[cruce], b[cruce]
    else:
        a = b = np.zeros(0, int)
    arriba = np.where(prioridad[a] > prioridad[b], a, b)
    abajo = np.where(prioridad[a] > prioridad[b], b, a)
    z = np.where(fijo, X[:, 2], R)
    necesita = np.zeros(len(X))
    # De la prioridad más baja a la más alta: la de abajo ya tiene su altura cuando se usa.
    grupos: dict[int, list[int]] = {}
    for i, j in zip(arriba.tolist(), abajo.tolist()):
        grupos.setdefault(i, []).append(j)
    for i in sorted(grupos, key=lambda i: prioridad[i]):
        if fijo[i]:
            continue
        js = np.array(grupos[i])
        dist = np.hypot(*(X[js, :2] - X[i, :2]).T)
        h = z[js] + d * 1.02 * np.sqrt(np.clip(1 - (dist / (d * 1.05)) ** 2, 0, 1))
        necesita[i] = h.max()
        z[i] = max(z[i], necesita[i])
    out, ini = [], 0
    ancho = 2.6 * d
    for t in trs:
        n = len(t.P)
        zt, st, nt = z[ini:ini + n].copy(), s[ini:ini + n], necesita[ini:ini + n]
        for i in np.nonzero(nt > 0)[0]:
            cerca = np.abs(st - st[i]) < 2 * ancho
            zt[cerca] = np.maximum(zt[cerca], R + (nt[i] - R) * np.exp(-((st[cerca] - st[i]) / ancho) ** 2 * 1.6))
        P = t.P.copy()
        P[:, 2] = np.where(t.fijo, t.P[:, 2], zt)
        out.append(Tramo(t.color, P, t.puntas, t.fijo, t.debajo))
        ini += n
    return out


# --------------------------------------------------------------------------
# La malla de la cuerda torcida
# --------------------------------------------------------------------------
def marcos(P: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Tangente y dos normales sin torsión (transporte paralelo), empezando con la primera normal
    lo más cerca de +z."""
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    N = np.empty_like(P)
    n = np.array([0.0, 0.0, 1.0]) - T[0] * T[0, 2]
    if np.linalg.norm(n) < 1e-6:
        n = np.array([1.0, 0, 0]) - T[0] * T[0, 0]
    N[0] = n / np.linalg.norm(n)
    for i in range(1, len(P)):
        v = N[i - 1] - T[i] * (N[i - 1] @ T[i])
        N[i] = v / (np.linalg.norm(v) + 1e-12)
    return T, N, np.cross(T, N)


def _tubo(C: np.ndarray, radio: np.ndarray, lados: int, hebras: int = 0, giro_hebras: float = 0.0,
          s: np.ndarray | None = None, relieve: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
    """Un tubo por la curva C, con radio por anillo y, si se pide, `hebras` surcos torcidos."""
    _, N, B = marcos(C)
    phi = np.linspace(0, 2 * np.pi, lados, endpoint=False)
    s = np.zeros(len(C)) if s is None else s
    r = radio[:, None] * (1 + relieve * np.cos(hebras * phi[None, :] + giro_hebras * s[:, None]))
    V = (C[:, None, :] + r[..., None] * (np.cos(phi)[None, :, None] * N[:, None, :]
                                         + np.sin(phi)[None, :, None] * B[:, None, :]))
    a = np.arange(len(C) - 1)[:, None] * lados
    b = np.arange(lados)[None, :]
    F = np.stack([a + b, a + (b + 1) % lados, a + lados + (b + 1) % lados, a + lados + b], -1).reshape(-1, 4)
    # Las tapas: un abanico de cuadriláteros degenerados al centro de cada punta.
    V = V.reshape(-1, 3)
    centros = np.array([C[0], C[-1]])
    i0, i1 = len(V), len(V) + 1
    V = np.vstack([V, centros])
    k = np.arange(lados)
    ult = (len(C) - 1) * lados
    tapas = np.vstack([np.stack([np.full(lados, i0), (k + 1) % lados, k, np.full(lados, i0)], -1),
                       np.stack([np.full(lados, i1), ult + k, ult + (k + 1) % lados, np.full(lados, i1)], -1)])
    return V, np.vstack([F, tapas])


def cuerda_torcida(P: np.ndarray, d: float = GROSOR, puntas: tuple[bool, bool] = (True, True),
                   lados: int = 32, semilla: int = 431) -> tuple[np.ndarray, np.ndarray]:
    """La malla de una cuerda de tres cabos por la línea central P (mm): cada cabo, un tubo
    torcido alrededor del eje, con sus hebras torcidas al revés. En cada punta suelta los cabos se
    destuercen, se separan y se abren en hebras."""
    R = d / 2
    rs = R / 2.0              # radio de cada cabo: los tres juntos llenan el grosor
    a0 = R - rs               # distancia del eje de cada cabo al eje de la cuerda
    paso = d * 0.04
    P = remuestrear(P, paso)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    largo = s[-1]
    T, N, B = marcos(P)
    # Cuánto se abre cada punta: 0 en el cuerpo, 1 en la punta.
    abre = np.zeros(len(P))
    L = DESHILACHADO * d
    if puntas[0]:
        abre = np.maximum(abre, np.clip(1 - s / L, 0, 1))
    if puntas[1]:
        abre = np.maximum(abre, np.clip(1 - (largo - s) / L, 0, 1))
    abre = abre ** 1.6
    # La torsión se afloja hacia las puntas: el ángulo crece cada vez menos.
    dtheta = 2 * np.pi / (LAY * d) * (1 - 0.85 * abre)
    theta = np.r_[0, np.cumsum(dtheta[1:] * np.diff(s))]
    Vs, Fs, n = [], [], 0
    for k in range(3):
        fase = theta + 2 * np.pi * k / 3
        a = a0 * (1 + 1.6 * abre)
        C = P + a[:, None] * (np.cos(fase)[:, None] * N + np.sin(fase)[:, None] * B)
        radio = rs * (1 - 0.35 * abre)
        V, F = _tubo(C, radio, lados, HEBRAS, -2 * np.pi / (0.9 * d), s, relieve=0.10)
        Vs.append(V); Fs.append(F + n); n += len(V)
    # Las hebras sueltas de cada punta.
    rng = np.random.default_rng(semilla)
    for cual, sale in ((0, puntas[0]), (-1, puntas[1])):
        if not sale:
            continue
        base = P[cual]
        rumbo = -T[0] if cual == 0 else T[-1]
        for k in range(3 * 9):
            fase = rng.uniform(0, 2 * np.pi)
            off = a0 * 2.4 * rng.uniform(0.2, 1.0)
            ini = base + off * (np.cos(fase) * N[cual] + np.sin(fase) * B[cual])
            dirc = rumbo + rng.normal(0, 0.35, 3) * [1, 1, 0.4]
            dirc /= np.linalg.norm(dirc)
            lg = d * rng.uniform(0.7, 1.6)
            t = np.linspace(0, 1, 14)[:, None]
            curva = ini + dirc * lg * t + np.cross(dirc, [0, 0, 1]) * (0.25 * d * np.sin(t * np.pi * rng.uniform(0.5, 1.5)))
            curva[:, 2] = np.maximum(curva[:, 2], d * 0.06)
            V, F = _tubo(curva, np.full(len(curva), d * 0.045) * (1 - 0.6 * t[:, 0]), 6)
            Vs.append(V); Fs.append(F + n); n += len(V)
    return np.vstack(Vs).astype(np.float32), np.vstack(Fs).astype(np.int32)


# --------------------------------------------------------------------------
# El lote para Blender
# --------------------------------------------------------------------------
def region_prueba(trs: list[Tramo], ancho: float = 46.0, alto: float = 54.0) -> tuple[float, float, float, float]:
    """El recorte de la prueba chica: el primer nudo (el rizo entre la Manada y la Tropa) abajo, y
    arriba, los cruces de la parte baja de la Manada."""
    fijo = trs[0].P[trs[0].fijo] if trs[0].fijo.any() else None
    for t in trs:
        if t.fijo.any():
            fijo = t.P[t.fijo]
            break
    cx, cy = fijo[:, 0].mean(), fijo[:, 1].mean()
    return (cx - ancho * 0.62, cy - alto + 8, ancho, alto)


def recortar(trs: list[Tramo], region, margen: float) -> list[Tramo]:
    """Cada tramo, cortado a lo que cae en la región (con margen): los pedazos que salen del cuadro
    no se deshilachan, porque su punta no se ve."""
    x, y, w, h = region
    out = []
    for t in trs:
        dentro = ((t.P[:, 0] > x - margen) & (t.P[:, 0] < x + w + margen) &
                  (t.P[:, 1] > y - margen) & (t.P[:, 1] < y + h + margen))
        bordes = np.flatnonzero(np.diff(np.r_[0, dentro.astype(int), 0]))
        for a, b in zip(bordes[::2], bordes[1::2]):
            if b - a < 4:
                continue
            puntas = (t.puntas[0] and a == 0, t.puntas[1] and b == len(t.P))
            out.append(Tramo(t.color, t.P[a:b], puntas, t.fijo[a:b], t.debajo[a:b] if t.debajo is not None else None))
    return out


def preparar(carpeta: Path, prueba: bool = False, kit: Path = KIT, d: float = GROSOR, ppp: int = PPP,
             muestras: int = 256) -> dict:
    """Escribe en «carpeta» la malla de cada tramo (npz) y el lote de Blender: la franja de los
    distintivos entera o, con `prueba`, el recorte de un cruce y un nudo, al tamaño real."""
    import time
    carpeta.mkdir(parents=True, exist_ok=True)
    inicio = time.time()
    trs = alturas(tramos(kit, d), d)
    if prueba:
        region = region_prueba(trs)
    else:
        todo = np.concatenate([t.P for t in trs])
        x0, y0 = np.maximum(todo[:, :2].min(0) - 4, 0)
        x1, y1 = np.minimum(todo[:, :2].max(0) + 4, [216, 279])
        region = (x0, y0, x1 - x0, y1 - y0)
    trs = recortar(trs, region, 3 * d)
    trabajos, vertices = [], 0
    for k, t in enumerate(trs):
        V, F = cuerda_torcida(t.P, d, t.puntas)
        ruta = carpeta / f"tramo-{k}.npz"
        np.savez(ruta, vertices=V, caras=F)
        trabajos.append({"malla": str(ruta), "color": t.color})
        vertices += len(V)
    x, y, w, h = (float(v) for v in region)
    lote = {"region": [x, y, w, h], "ancho": round(w / 25.4 * ppp), "alto": round(h / 25.4 * ppp),
            "muestras": muestras, "grosor": d, "tramos": trabajos,
            "salida": str(carpeta / ("prueba-render.png" if prueba else "portada-render.png")),
            "final": str(carpeta / ("prueba-cuerda.png" if prueba else "portada-cuerda.png")),
            "vertices": vertices, "preparar_s": round(time.time() - inicio, 1)}
    (carpeta / "lote.json").write_text(json.dumps(lote), encoding="utf-8")
    return lote


# --------------------------------------------------------------------------
# La luz del lugar
# --------------------------------------------------------------------------
# Gabriel, 2 dic: la cuerda resaltaba mucho; eligió «La B, la luz» y, entre la B hecha en Blender y
# la del boceto, «Me gusta más como se ve en el boceto». Es esta: sobre el render de siempre, menos
# contraste entre los cabos, un tinte del azul del fondo, más fuerte en lo oscuro, y la sombra en
# azul oscuro. Las medidas van en mm de la página, para que dé lo mismo a cualquier ppp.
CONTRASTE = 0.7                     # lo que queda del contraste de cada cabo frente a su vecindad
VECINDAD_MM = 1.52                  # el ancho de esa vecindad
CELESTE = (70, 110, 170)            # el azul que la cuerda toma del lugar
TINTE = (0.14, 0.16)                # cuánto: lo mínimo en lo claro y lo que se suma en lo oscuro
NAVY = (2, 22, 52)                  # el color de la sombra
SOMBRA = (0.6, 1.0, 1.4, 0.3)       # la sombra suave que se suma: corrida x, y, radio (mm) y opacidad
SOMBRA_RENDER = 0.8                 # lo que queda de la sombra de Blender
BORDE_MM = 0.12                     # el suavizado del borde de la cuerda


def luz_del_lugar(rgba: np.ndarray, ppp: int = PPP) -> np.ndarray:
    """La cuerda de Blender (RGBA de 0 a 1: la cuerda opaca y su sombra translúcida) con la luz
    del lugar, en RGBA, para ponerla sobre el azul de la portada como se puso en el boceto."""
    from PIL import ImageFilter
    from scipy import ndimage
    mm = ppp / 25.4
    rgb, alfa = rgba[..., :3], rgba[..., 3]
    cuerda = alfa > 0.85
    a = np.asarray(Image.fromarray((cuerda * 255).astype(np.uint8))
                   .filter(ImageFilter.GaussianBlur(BORDE_MM * mm))).astype(np.float32) / 255
    # Menos contraste entre los cabos, y el tinte del lugar, más en lo oscuro.
    vecindad = max(1, round(VECINDAD_MM * mm))
    local = np.stack([ndimage.uniform_filter(rgb[..., i], size=vecindad) for i in range(3)], -1)
    plano = local + (rgb - local) * CONTRASTE
    lum = (0.2126 * plano[..., 0] + 0.7152 * plano[..., 1] + 0.0722 * plano[..., 2])[..., None]
    k = TINTE[0] + TINTE[1] * (1 - lum)
    luz = plano * (1 - k) + np.array(CELESTE) / 255 * k
    # La sombra: la de Blender, un poco más suave, y otra ancha y corrida, en azul oscuro.
    dx, dy, radio, opacidad = SOMBRA
    m = Image.fromarray((cuerda * 255).astype(np.uint8))
    m = m.transform(m.size, Image.AFFINE, (1, 0, -dx * mm, 0, 1, -dy * mm)).filter(ImageFilter.GaussianBlur(radio * mm))
    s = np.maximum(np.where(cuerda, 0, alfa) * SOMBRA_RENDER, np.asarray(m).astype(np.float32) / 255 * opacidad)
    # Una sola capa: la sombra debajo y la cuerda encima.
    total = a + s * (1 - a)
    color = (luz * a[..., None] + np.array(NAVY) / 255 * (s * (1 - a))[..., None]) / np.maximum(total, 1e-6)[..., None]
    return np.concatenate([np.clip(color, 0, 1), total[..., None]], -1)


def tenir(render: Path, final: Path, ppp: int = PPP) -> Path:
    """Escribe en «final» el render con la luz del lugar."""
    rgba = np.asarray(Image.open(render).convert("RGBA")).astype(np.float32) / 255
    out = luz_del_lugar(rgba, ppp)
    Image.fromarray((out * 255 + 0.5).astype(np.uint8), "RGBA").save(final, dpi=(ppp, ppp))
    return final


def dibujar(carpeta: Path = BUILD / "libro" / "portada", prueba: bool = False, muestras: int = 256) -> Path:
    """Arma la geometría, la dibuja con Blender y le pone la luz del lugar. Devuelve el PNG final
    (RGBA, la cuerda y su sombra); el render tal cual queda al lado."""
    import subprocess
    from .blender import ejecutable
    lote = preparar(carpeta, prueba, muestras=muestras)
    r = subprocess.run([ejecutable(), "--background", "--factory-startup", "--python-exit-code", "1",
                        "--python", str(BLENDER), "--", "--lote", str(carpeta / "lote.json")],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    salida = Path(lote["salida"])
    if r.returncode != 0 or not salida.exists():
        cola = "\n".join((r.stdout + r.stderr).splitlines()[-25:])
        raise PortadaError(f"Blender no pudo dibujar la portada (código {r.returncode}):\n{cola}")
    return tenir(salida, Path(lote["final"]))
