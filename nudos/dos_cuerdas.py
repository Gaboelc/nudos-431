"""Los nudos de dos cuerdas en el video: la vuelta de escota, el pescador, el pescador doble, el
rizo y el prusik (`tasks/t/dos-cuerdas.md`).

La ficha de un nudo de varias cuerdas es una sola polilínea, con las cuerdas una detrás de otra
(`libre.Reparto`). El video no puede atarla así: `animar.poses_video` le daba a la vuelta de escota
una sola cuerda de 594 nodos, con un tramo falso de 18 d entre el chicote de la gruesa y el firme
de la delgada, y el motor armaba una sola varilla con él. Aquí cada cuerda tiene su pose: su
depósito, su cola y su largo fijo, que mide lo mismo en todos los pasos, como el de un nudo de una
cuerda (T21b). Las cuerdas van una detrás de otra en `X`, repartidas por `cortes`, que no cambian en
todo el video: el motor arma una varilla por cuerda (`cortes`, como `asentar.contacto`), y el dibujo
una malla por cuerda, con su grosor y su color (`cuerdas_del_cuadro`).

Fase 1 (10 dic): las poses, el dibujo y la revisión. El motor y la guía con dos cuerdas van en la
fase 2, después del atado de los 33; su diseño está en la tarea.
"""
from __future__ import annotations

import types
from dataclasses import dataclass

import numpy as np

from .cruces import encontrar_cruces
from .libre import TrazadoError

ALTURA_MESA = 0.6   # d: lo de la ficha más bajo que esto descansa sobre la mesa (como `animar._cola`)
COLA_CERCA = 3.0    # d: junto a la punta, la cola no mira la otra cuerda (como `animar._cola` la suya)
COLA_ENCIMA = 1.05   # la cola que pasa encima de la otra cuerda va a esto de la suma de los radios
COLA_CAIDA = 0.15    # 1/d: donde la cruza, sube y baja en la parábola z = alto − COLA_CAIDA·u²


@dataclass
class PoseCuerdas:
    """La pose de un paso en el video de un nudo de varias cuerdas: la de cada cuerda (una
    `animar.PoseVideo` cada una, con su σ desde su firme) y, juntas, X con sus `cortes`. El σ de
    `resaltado` es el de X (σ = j·h en el nodo j), como el de los cuadros del video."""
    n: int
    cuerdas: tuple            # una PoseVideo por cuerda, en el orden de la especificación
    nombres: tuple[str, ...]
    grosores: tuple[float, ...]
    colores: tuple[str, ...]
    esperada: tuple | None
    mueve: int | None         # la cuerda con el resaltado: la que se mueve para llegar a este paso
    resaltado: tuple | None   # en σ de X

    @property
    def h(self) -> float:
        return float(self.cuerdas[0].h)

    @property
    def X(self) -> np.ndarray:
        return np.vstack([p.X for p in self.cuerdas])

    @property
    def puntos(self) -> np.ndarray:
        return self.X

    @property
    def cortes(self) -> np.ndarray:
        """El primer nodo de cada cuerda en X y, al final, la cantidad de nodos."""
        return np.cumsum([0, *(len(p.X) for p in self.cuerdas)])

    @property
    def seguido(self) -> np.ndarray:
        """(N-1,) True si el segmento une dos nodos de la misma cuerda (como `Reparto.seguido`)."""
        out = np.ones(int(self.cortes[-1]) - 1, bool)
        out[self.cortes[1:-1] - 1] = False
        return out


def es_de_varias(modelo) -> bool:
    """Si el nudo se ata con varias cuerdas: las tiene la especificación y no es una plantilla."""
    return len(modelo.spec.cuerdas) > 1 and modelo.spec.plantilla is None


def _de_la_cuerda(r, k: int):
    """El paso r de la ficha con solo la cuerda k: sus puntos, su h y su resaltado, si cae en ella."""
    a, b = r.reparto.tramos[k]
    h = float(r.h)
    resaltado = None
    if r.resaltado is not None:
        s0, s1 = a * h, b * h
        if s0 - 1e-9 <= r.resaltado[0] <= s1 + 1e-9:
            resaltado = (r.resaltado[0] - s0, min(r.resaltado[1], s1) - s0)
    return types.SimpleNamespace(n=r.n, puntos=np.asarray(r.puntos[a:b + 1], float), h=h,
                                 resaltado=resaltado, esperada=r.esperada)


def _apoyar(p, grosor: float) -> None:
    """Lo que la pose de una cuerda agrega a su ficha (el depósito y la cola) descansa a la
    altura de lo que la ficha de esa cuerda tiene sobre la mesa: con una cuerda más gruesa que 1,
    `animar._cola` la dejaba a 0,5 d, hundida en la mesa."""
    if grosor <= 1.0:
        return
    F = p.ficha
    apoyo = F[F[:, 2] < ALTURA_MESA * grosor, 2]
    z = float(np.median(apoyo)) if len(apoyo) else 0.5 * grosor
    a, b = p.tramo_ficha()
    fuera = np.ones(len(p.X), bool)
    fuera[a:b + 1] = False
    p.X[fuera, 2] = np.maximum(p.X[fuera, 2], z)


def _cruza(C, P) -> bool:
    """Si la polilínea C cruza la P, vistas desde arriba."""
    if len(C) < 2 or len(P) < 2:
        return False
    Y = np.vstack([C[:, :2], P[:, :2]])
    validos = np.ones(len(Y) - 1, bool)
    validos[len(C) - 1] = False
    return any((c.sa < (len(C) - 1)) != (c.sb < (len(C) - 1)) for c in encontrar_cruces(Y, 1.0, validos))


def _cola_entre(q, otras):
    """La cola de la pose q de una cuerda (`animar._cola`), acostada lejos también de `otras`
    (las otras cuerdas, con lo que ya tienen puesto): los puntos (M, 3) y su largo desde la punta,
    o None si no cabe. Junto a la punta, la otra cuerda puede estar pegada: en el paso 2 del
    pescador, la punta de la azul sale de la vuelta que la crema le da alrededor. Lo de las otras
    a menos de COLA_CERCA de la punta no cuenta, como lo de la misma cuerda en `animar._cola`,
    mientras la cola no lo cruce; si lo cruza, cuenta cada vez más cerca."""
    from .animar import _cola
    sig = np.arange(len(q.X)) * q.h
    dep = q.X[sig < q.o - 1e-9]
    punta = q.ficha[-1, :2]
    for cerca in (COLA_CERCA, COLA_CERCA / 2, COLA_CERCA / 4, 0.0):
        otros = [dep] + [P[np.linalg.norm(P[:, :2] - punta, axis=1) > cerca] for P in otras]
        C = _cola(q.ficha, q.h_ficha, q.cola + q.h, otros)
        if C is not None and not any(_cruza(C[0], P) for P in otras):
            return C
    return None


def _cola_encima(q, otras, grosor: float, grosores) -> tuple[np.ndarray, np.ndarray] | None:
    """La cola de la pose q que no cabe acostada junto a las otras cuerdas: acostada como la de
    `animar._cola` (lejos de su propia cuerda), en la dirección que pasa menos largo sobre las
    otras, y encima de ellas donde las cruza, a COLA_ENCIMA de la suma de los radios, con una
    parábola (COLA_CAIDA) que sube y baja sin codos. En el paso 1 del rizo, las dos puntas quedan
    frente a frente y la cola de la derecha cruza por encima de la izquierda.

    Es la versión corta de la del atado de los 33 (`animar._cola_encima`, en su rama, para la cola
    que la mano deja caer): en la fase 2 se cambia por esa, con las otras cuerdas en `otros`."""
    from scipy.spatial import cKDTree

    from .animar import COLA_ARRANQUE, COLA_JUNTO, COLA_LIBRE, _camino_cola, _direccion
    Xf, hf, largo = q.ficha, q.h_ficha, q.cola + q.h
    p0, t0, z0 = Xf[-1, :2], _direccion(Xf, hf, True, largo=hf), float(Xf[-1, 2])
    sobre_mesa = Xf[Xf[:, 2] < ALTURA_MESA * grosor, 2]
    apoyo = float(np.median(sobre_mesa)) if len(sobre_mesa) else 0.5 * grosor
    sig = np.arange(len(q.X)) * q.h
    propios = np.vstack([Xf[:max(0, len(Xf) - 1 - int(round(3.0 / hf)))], q.X[sig < q.o - 1e-9]])
    propio = cKDTree(propios[:, :2])
    ajenos = np.vstack(otras)
    alto = np.concatenate([np.full(len(P), 0.5 * (grosor + g)) for P, g in zip(otras, grosores)])
    ajeno = cKDTree(ajenos[:, :2])
    mejor = None
    for g in [0.0] + [s * np.radians(a) for a in range(15, 181, 15) for s in (1.0, -1.0)]:
        pts, u = _camino_cola(p0, t0, largo, g)
        pide = COLA_JUNTO + (COLA_LIBRE - COLA_JUNTO) * np.clip(u / COLA_ARRANQUE, 0, 1)
        if not np.all(propio.query(pts)[0] >= pide):
            continue
        sobre = np.zeros(len(u))
        for i, vecinos in enumerate(ajeno.query_ball_point(pts, float(alto.max()) * COLA_ENCIMA)):
            for j in vecinos:
                R = alto[j] * COLA_ENCIMA
                d = float(np.linalg.norm(pts[i] - ajenos[j, :2]))
                if d < R:
                    sobre[i] = max(sobre[i], ajenos[j, 2] + np.sqrt(R * R - d * d))
        cruzado = float(np.count_nonzero(sobre)) * (u[1] - u[0])
        if mejor is None or cruzado < mejor[0] - 1e-9:
            mejor = (cruzado, pts, u, sobre)
        if cruzado == 0.0:
            break
    if mejor is None:
        return None
    _, pts, u, sobre = mejor
    # La altura: baja de la punta a la mesa en 1 d y, donde cruza, la envolvente de las parábolas.
    t = np.clip(u / 1.0, 0.0, 1.0)
    z = apoyo + (z0 - apoyo) * (1 - t * t * (3 - 2 * t))
    for i in np.flatnonzero(sobre):
        z = np.maximum(z, sobre[i] - COLA_CAIDA * (u - u[i]) ** 2)
    P = np.column_stack([pts, z])
    return P, np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def _poner_cola(q, C) -> None:
    C, l = C
    sig = np.arange(len(q.X)) * q.h
    co = sig > q.fin + 1e-9
    uu = sig[co] - q.fin
    for i in range(3):
        q.X[co, i] = np.interp(uu, l, C[:, i])


def _acostar_colas(cuerdas, nombres, grosores) -> None:
    """Vuelve a acostar la cola de cada cuerda lejos también de las otras (`_cola_entre`): la
    pose de cada una la acostaba sin verlas, y en el paso 2 del pescador la cola de la azul pasaba
    sobre la crema, las dos sobre la mesa. Una por una, cada cola evita lo que las otras ya
    tienen puesto: la ficha, el depósito y las colas ya acostadas. Si en un orden alguna no cabe, se
    prueba en otro. Si en ninguno caben todas, la que no cabe pasa por encima de las otras
    (`_cola_encima`): en el paso 1 del rizo y en el 3 del pescador doble."""
    import itertools
    con_cola = [k for k, q in enumerate(cuerdas) if q.cola > 1e-9 and q.bolsa is None
                and q.fin < (len(q.X) - 1) * q.h - 1e-9]
    if not con_cola:
        return
    sin_cola = [q.X[:q.tramo_ficha()[1] + 1] if k in con_cola else q.X for k, q in enumerate(cuerdas)]
    for encima in (False, True):
        for orden in itertools.permutations(con_cola):
            puestas = list(sin_cola)
            colas = {}
            for k in orden:
                otras = [j for j in range(len(cuerdas)) if j != k]
                C = _cola_entre(cuerdas[k], [puestas[j] for j in otras])
                if C is None and encima:
                    C = _cola_encima(cuerdas[k], [puestas[j] for j in otras], grosores[k],
                                     [grosores[j] for j in otras])
                if C is None:
                    break
                colas[k] = C
                puestas[k] = np.vstack([sin_cola[k], C[0]])
            else:
                for k, C in colas.items():
                    _poner_cola(cuerdas[k], C)
                return
    raise TrazadoError(f"Paso {cuerdas[0].n}: la cola de la {nombres[orden[-1]]} no cabe acostada "
                       "ni por encima de la otra cuerda.")


def poses_cuerdas(modelo, deposito: float | None = None) -> list[PoseCuerdas]:
    """Las poses de los pasos en el video de un nudo de varias cuerdas: las de cada cuerda con
    `animar.poses_video`, como si fuera un nudo de una cuerda, juntas en cada paso. Cada cuerda
    mide lo mismo en todos los pasos; la que no se mueve en un paso queda igual."""
    from .animar import DEPOSITO_FINAL, poses_video
    if not es_de_varias(modelo):
        raise ValueError(f"{modelo.spec.slug}: no es un nudo libre de varias cuerdas")
    spec = modelo.spec
    deposito = DEPOSITO_FINAL if deposito is None else deposito
    for r in modelo.pasos:
        if r.reparto is None or len(r.reparto.tramos) != len(spec.cuerdas):
            raise TrazadoError(f"Paso {r.n}: la ficha no trae sus {len(spec.cuerdas)} cuerdas.")
    por_cuerda = []
    for k, c in enumerate(spec.cuerdas):
        falso = types.SimpleNamespace(spec=spec, pasos=[_de_la_cuerda(r, k) for r in modelo.pasos])
        try:
            poses = poses_video(falso, deposito)
            # La cuerda que no se mueve en un paso «firme» gana lo que su ficha mide de más o de
            # menos por el h de ese paso: en el pescador doble, la crema empezaba 0,03 d dentro de su
            # ficha en el paso 3 (o < 0). Se le da ese poco más de depósito.
            falta = -min(p.o for p in poses)
            if falta > 1e-9:
                poses = poses_video(falso, deposito + falta)
        except TrazadoError as e:
            raise TrazadoError(f"La cuerda {c.nombre}: {e}") from e
        por_cuerda.append(poses)
    out = []
    for i, r in enumerate(modelo.pasos):
        cuerdas = tuple(poses[i] for poses in por_cuerda)
        _acostar_colas(cuerdas, [c.nombre for c in spec.cuerdas], [float(c.grosor) for c in spec.cuerdas])
        for p, c in zip(cuerdas, spec.cuerdas):
            _apoyar(p, float(c.grosor))
        mueve = next((k for k, p in enumerate(cuerdas) if p.resaltado is not None), None)
        resaltado = None
        if mueve is not None:
            s0 = sum(len(p.X) for p in cuerdas[:mueve]) * float(cuerdas[mueve].h)
            resaltado = (s0 + cuerdas[mueve].resaltado[0], s0 + cuerdas[mueve].resaltado[1])
        out.append(PoseCuerdas(r.n, cuerdas, tuple(c.nombre for c in spec.cuerdas),
                               tuple(float(c.grosor) for c in spec.cuerdas),
                               tuple(c.color for c in spec.cuerdas),
                               tuple(r.esperada) if r.esperada is not None else None, mueve, resaltado))
    _colas_quietas(out)
    return out


def _colas_quietas(poses: list[PoseCuerdas]) -> None:
    """La cola de la cuerda que no se mueve para llegar al paso siguiente queda en la pose de antes
    como en la del siguiente, si ahí no cruza ni roza a la otra: acostada en cada pose por su cuenta,
    en el paso 2 del pescador la de la azul (quieta) giraba 13 d para dejarle lugar a la crema, y en
    el 3 del pescador doble la de la crema, 20 d. Va del último paso al primero, como la mano que
    deja la cola donde la va a necesitar."""
    from .animar import ALINEAR, COLA_LIBRE
    for A, B in zip(poses[-2::-1], poses[:0:-1]):
        if B.mueve is None:
            continue
        for j, (qa, qb) in enumerate(zip(A.cuerdas, B.cuerdas)):
            if j == B.mueve or qa.cola <= 1e-9 or qb.cola <= 1e-9 or qa.bolsa is not None or qb.bolsa is not None:
                continue
            if np.linalg.norm(qa.ficha[-1] - qb.ficha[-1]) > ALINEAR:
                continue
            sig = np.arange(len(qa.X)) * qa.h
            co_a, co_b = sig > qa.fin + 1e-9, sig > qb.fin + 1e-9
            C = np.vstack([qb.ficha[-1:], qb.X[co_b]])
            l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
            uu = sig[co_a] - qa.fin
            if uu[-1] > l[-1] + qa.h:
                continue
            nueva = np.column_stack([np.interp(uu, l, C[:, i]) for i in range(3)])
            punta = qa.ficha[-1, :2]
            otras = [q.X for k, q in enumerate(A.cuerdas) if k != j]
            if any(_cruza(nueva, P) for P in otras):
                continue
            lejos = [P[np.linalg.norm(P[:, :2] - punta, axis=1) > COLA_CERCA] for P in otras]
            if any(len(P) and np.min(np.linalg.norm(nueva[:, None, :2] - P[None, :, :2], axis=2)) < COLA_LIBRE
                   for P in lejos):
                continue
            qa.X[co_a] = nueva


# --------------------------------------------------------------------------
# La revisión
# --------------------------------------------------------------------------
def _lado(p: PoseCuerdas, s: float) -> tuple[int, float, bool]:
    """De qué cuerda es el punto a s a lo largo de X, a qué σ de ella y si cae en el tramo de su
    ficha."""
    h = p.h
    cortes = p.cortes
    k = int(np.searchsorted(cortes, int(round(s / h)), side="right") - 1)
    k = min(k, len(p.cuerdas) - 1)
    sk = s - cortes[k] * h
    q = p.cuerdas[k]
    return k, sk, q.o - 1e-6 <= sk <= q.fin + 1e-6


def _secuencias(X, h, cruces, cuerda_de) -> list[list[str]]:
    """Por cuerda, el «O» o «U» de cada pasada por un cruce, en su orden a lo largo de ella."""
    s = np.arange(len(X)) * h
    pasadas = []
    for c in cruces:
        za, zb = np.interp(c.sa, s, X[:, 2]), np.interp(c.sb, s, X[:, 2])
        pasadas += [(c.sa, "O" if za > zb else "U"), (c.sb, "O" if zb > za else "U")]
    out: dict[int, list] = {}
    for sp, ou in sorted(pasadas):
        out.setdefault(cuerda_de(sp), []).append(ou)
    return out


def comprobar_cuerdas(poses: list[PoseCuerdas], ficha=None) -> list[str]:
    """Las fallas de las poses de un nudo de varias cuerdas, cuerda por cuerda:

    - el largo: cada cuerda tiene los mismos nodos en todos los pasos;
    - la ficha: el tramo de la ficha de cada cuerda (fuera de su bolsa) a más de TOL_FICHA de ella;
    - los cruces: en el tramo de la ficha, cada cuerda pasa por los cruces de la ficha, con su
      encima y su debajo, en el mismo orden, también los que cruza con la otra cuerda; lo agregado
      a la ficha (el depósito y la cola) solo pasa por encima, también de la otra cuerda;
    - el contacto: dos tramos, de la misma cuerda o de las dos, a menos de dmin, con sus grosores.

    `ficha` son los pasos de la ficha (`modelo.pasos`), de donde salen los cruces que se esperan;
    sin ella, solo los de cada cuerda con la ficha de su pose."""
    from .animar import TOL_FICHA, _distancia_a
    from .fisica.asentar import contacto
    fallas = []
    nodos = [len(q.X) for q in poses[0].cuerdas]
    fichas = {r.n: r for r in (ficha or [])}
    for p in poses:
        tienen = [len(q.X) for q in p.cuerdas]
        if tienen != nodos:
            for nombre, a, b in zip(p.nombres, tienen, nodos):
                if a != b:
                    fallas.append(f"Paso {p.n}: la {nombre} tiene {a} nodos y no {b}.")
            continue
        X, h = p.X, p.h
        for nombre, q in zip(p.nombres, p.cuerdas):
            a, b = q.tramo_ficha()
            F = q.ficha
            if q.bolsa_ficha is not None:
                s_f = np.arange(len(F)) * q.h_ficha
                F = F[(s_f < q.bolsa_ficha[0] - 1e-9) | (s_f > q.bolsa_ficha[1] + 1e-9)]
            d = _distancia_a(F, q.X[max(0, a - 1):b + 2])
            if d > TOL_FICHA:
                fallas.append(f"Paso {p.n}: el tramo de la ficha de la {nombre} queda a {d:.3f} d de ella.")
        cruces = encontrar_cruces(X, h, p.seguido)
        en_ficha = []
        for c in cruces:
            ka, sa, fa = _lado(p, c.sa)
            kb, sb, fb = _lado(p, c.sb)
            if fa and fb:
                en_ficha.append(c)
                continue
            s = np.arange(len(X)) * h
            za, zb = np.interp(c.sa, s, X[:, 2]), np.interp(c.sb, s, X[:, 2])
            if fa == fb or (zb > za) != fa:
                fallas.append(f"Paso {p.n}: lo agregado a la ficha pasa por debajo, en la {p.nombres[ka]} "
                              f"a {sa:.1f} d y en la {p.nombres[kb]} a {sb:.1f} d.")
        r = fichas.get(p.n)
        if r is not None:
            Xf, hf = np.asarray(r.puntos, float), float(r.h)
            de_f = _secuencias(Xf, hf, encontrar_cruces(Xf, hf, r.reparto.seguido),
                               lambda s, R=r.reparto: R.de(s, hf))
            del_v = _secuencias(X, h, en_ficha, lambda s: _lado(p, s)[0])
            for k, nombre in enumerate(p.nombres):
                v, f = "".join(del_v.get(k, [])), "".join(de_f.get(k, []))
                if v != f:
                    fallas.append(f"Paso {p.n}: la {nombre} pasa por los cruces «{v or '-'}» en el video "
                                  f"y «{f or '-'}» en la ficha.")
        malla = contacto(X, p.cortes, list(p.grosores))
        m = malla.margen(X)
        if m < -1e-9:
            fallas.append(f"Paso {p.n}: dos tramos quedan {-m:.3f} d más cerca que dmin.")
    return fallas


TOL_CRUCE = 1.0   # d: dos cruces de pasos seguidos son el mismo si sus dos pasadas están a esto


def _cruces_por_cuerda(p: PoseCuerdas) -> list[tuple]:
    """Los cruces de la pose p: ((cuerda, σ en ella) de arriba, (cuerda, σ en ella) de abajo, xy)."""
    s = np.arange(len(p.X)) * p.h
    out = []
    for c in encontrar_cruces(p.X, p.h, p.seguido):
        ka, sa, _ = _lado(p, c.sa)
        kb, sb, _ = _lado(p, c.sb)
        za, zb = np.interp(c.sa, s, p.X[:, 2]), np.interp(c.sb, s, p.X[:, 2])
        out.append(((ka, sa), (kb, sb), c.xy) if za > zb else ((kb, sb), (ka, sa), c.xy))
    return out


def cruces_al_reves(poses: list[PoseCuerdas]) -> list[tuple]:
    """Los cruces que quedan al revés de un paso al siguiente: las mismas dos pasadas (la misma
    cuerda, a menos de TOL_CRUCE de su mismo σ, que con largo fijo es el mismo punto de la cuerda),
    con la de arriba abajo. Atarlo pediría que una cuerda atraviese a la otra (el atado de los 33
    lo vio en el prusik, 10 dic). Da (paso, paso siguiente, arriba, abajo, xy), con arriba y abajo
    como en el primero; la etiqueta la decide Gabriel, con una imagen."""
    out = []
    for A, B in zip(poses, poses[1:]):
        en_B = _cruces_por_cuerda(B)
        for arriba, abajo, xy in _cruces_por_cuerda(A):
            for arriba_B, abajo_B, _ in en_B:
                if (arriba_B[0] == abajo[0] and abajo_B[0] == arriba[0]
                        and abs(arriba_B[1] - abajo[1]) < TOL_CRUCE and abs(abajo_B[1] - arriba[1]) < TOL_CRUCE):
                    out.append((A.n, B.n, arriba, abajo, xy))
                    break
    return out


# --------------------------------------------------------------------------
# El dibujo
# --------------------------------------------------------------------------
def partir(X, cortes) -> list[np.ndarray]:
    """Los nodos de cada cuerda de X."""
    X = np.asarray(X)
    return [X[a:b] for a, b in zip(cortes[:-1], cortes[1:])]


def resaltado_de(resaltado, cortes, h: float, k: int):
    """El resaltado (en σ de X) que cae en la cuerda k, en σ de ella, o None."""
    if resaltado is None:
        return None
    s0, s1 = cortes[k] * h, (cortes[k + 1] - 1) * h
    a, b = max(resaltado[0], s0), min(resaltado[1], s1)
    if b <= a:
        return None
    return a - s0, b - s0


@dataclass(frozen=True)
class CuerdaDibujo:
    """Lo que el dibujo necesita de una cuerda de un cuadro."""
    X: np.ndarray
    radio: float
    grosor: float
    color: str
    resaltado: tuple | None


def cuerdas_del_cuadro(X, cortes, h: float, grosores, colores, resaltado) -> list[CuerdaDibujo]:
    """Las cuerdas de un cuadro del video para dibujarlas, cada una con su grosor (el radio es la
    mitad), su color y su parte del resaltado. Una sola cuerda, si `cortes` es None."""
    if cortes is None:
        return [CuerdaDibujo(np.asarray(X), 0.5, 1.0, colores[0] if colores else "azul", resaltado)]
    return [CuerdaDibujo(Xk, 0.5 * float(g), float(g), c, resaltado_de(resaltado, cortes, h, k))
            for k, (Xk, g, c) in enumerate(zip(partir(X, cortes), grosores, colores))]


def reparto_video(modelo) -> dict | None:
    """Las cuerdas del video de un nudo de varias cuerdas, fijas en todo el video: el primer nodo
    de cada una en X (`cortes`, con la cantidad de nodos al final), su grosor, su color y el estilo
    con que se dibuja (`aspecto.estilo_video`: la azul, «real»; la crema, «real-claro»). None si se
    ata con una sola cuerda. Va en la huella de los cuadros: así, la de los de una cuerda no cambia."""
    from .aspecto import estilo_video
    if not es_de_varias(modelo):
        return None
    p = poses_cuerdas(modelo)[0]
    return {"cortes": [int(c) for c in p.cortes], "grosores": list(p.grosores), "colores": list(p.colores),
            "estilos": [estilo_video(c) for c in p.colores]}


def piezas(X, h: float, resaltado, dos: bool, reparto: dict, velocidad=None) -> list[dict]:
    """Lo que `video._preparar_malla` necesita para la malla de cada cuerda de un cuadro: sus nodos,
    sus tramos de material (`prueba_atar._tramos`, con su parte del resaltado), su velocidad, su
    radio, su grosor y las otras cuerdas, que la aplastan donde aprietan (`blender.malla_trenza`).
    El σ de la trenza de cada una va desde su firme."""
    from .prueba_atar import _tramos
    cortes = reparto["cortes"]
    X = np.asarray(X, float)
    if len(X) != cortes[-1]:
        raise ValueError(f"el cuadro tiene {len(X)} nodos y sus cuerdas suman {cortes[-1]}")
    dibujo = cuerdas_del_cuadro(X, cortes, h, reparto["grosores"], reparto["colores"], resaltado)
    out = []
    for j, c in enumerate(dibujo):
        a, b = cortes[j], cortes[j + 1]
        otras = [(o.X, np.arange(len(o.X)) * h, o.radio, False) for i, o in enumerate(dibujo) if i != j]
        out.append({"X": c.X, "tramos": _tramos(len(c.X), h, c.resaltado, dos), "estilo": reparto["estilos"][j],
                    "velocidad": None if velocidad is None else np.asarray(velocidad)[a:b],
                    "radio": c.radio, "grosor": c.grosor, "otras": otras})
    return out


def escena_cuerdas(X, h: float, resaltado, dos: bool, reparto: dict) -> list[dict]:
    """Las cuerdas de un cuadro como las exporta render/escena.js (`blender.malla_cuerda`): la
    espina, el radio, el grosor, el color de la ficha y los tramos de material de cada una, para la
    prueba del motor (`prueba_atar.renderizar_cuadros`)."""
    return [{"espina": np.asarray(p["X"], float).ravel().tolist(), "radio": p["radio"], "grosor": p["grosor"],
             "color": color, "tramos": p["tramos"]}
            for p, color in zip(piezas(X, h, resaltado, dos, reparto), reparto["colores"])]


def preparar_mallas(piezas_cuadro: list[dict], rutas: list[str], h: float, cuerpos=None, trenza=None) -> None:
    """Las mallas de las cuerdas de un cuadro (`piezas`), una en cada ruta, con
    `video._preparar_malla`: en los procesos que preparan las mallas del video, una sola tarea
    por cuadro."""
    from .video import _preparar_malla
    for p, ruta in zip(piezas_cuadro, rutas):
        _preparar_malla(np.asarray(p["X"], np.float32), p["tramos"], ruta, h, p["velocidad"], p["estilo"], None,
                        cuerpos, trenza, radio=p["radio"], grosor=p["grosor"], otras=p["otras"])


def lote(reparto: dict, resaltado: str) -> list[dict]:
    """Las cuerdas del lote de render/blender/video.py: el estilo de cada una y el del resaltado."""
    return [{"estilo": e, "resaltado": resaltado} for e in reparto["estilos"]]
