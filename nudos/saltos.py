"""Lo que cambia de golpe a la vista dentro de un plano de «En la práctica»: una cuerda, un objeto o una tela que aparece,
desaparece o salta de un cuadro del video al siguiente, sin corte (24 dic: la bandera del destorcedor).

Pasa por dos cosas. Un plano que empieza con `espera` muestra mientras tanto el último cuadro de la fase anterior
(`planos.motor_en`), y si la escena cambia de golpe entre esas dos fases, el cambio cae a la vista: se arregla con
`espera=0.0`, para que caiga en el corte. O la escena misma hace aparecer algo a mitad de una fase. La previa en líneas no
enseña el primero, porque no lleva las esperas: aquí el tiempo y la cámara son los del video (`planos.cuadros`).

    python -m nudos.saltos <slug> [escena.pkl]     # con lo guardado en cuadros/<slug>/practica, o con una escena armada

No usa el motor ni la tarjeta."""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass

import numpy as np

from . import planos as PL

FPS = 60
SALTO = 2.5              # d (2 cm): lo que tiene que cambiar de un cuadro al siguiente; menos es una cuerda que va rápido
VECES = 4.0              # y cuántas veces lo que cambia en los cuadros de al lado: lo que solo va rápido no salta
VENTANA = 2              # cuadros a cada lado
MENOR = SALTO / VECES    # d: lo que se anota de cada cuadro, para comparar
CHICO = 0.01             # del alto del cuadro: lo que salta y mide menos no se nota
PASO = 0.6               # d entre los puntos con que se compara una cuerda
_PUNTOS = ("a", "b", "en", "centro", "medio", "base", "arriba", "abajo", "asa", "pos", "puntos", "oreja", "eslabones")
_MEDIDAS = ("r", "R", "alto", "ancho", "largo", "radio")


@dataclass(frozen=True)
class Salto:
    """Una cosa que cambia de golpe: en qué plano, a los cuántos segundos de «En la práctica» y del plano, entre cuáles
    cuadros de la escena, lo que cambia (d) y lo que mide en el cuadro (partes de su alto)."""
    plano: str
    segundo: float
    del_plano: float
    cuadros: tuple[int, int]
    cosa: str
    cambia: float
    mide: float

    def __str__(self) -> str:
        a, b = self.cuadros
        return (f"{self.plano}, a los {self.segundo:.2f} s ({self.del_plano:.2f} s del plano), del cuadro {a} al {b}: "
                f"«{self.cosa}» cambia {self.cambia:.0f} d y mide {100 * self.mide:.0f} % del alto")


def _rala(Q) -> np.ndarray:
    """La cuerda en puntos cada `PASO` d, sin los nodos que todavía están en la mano (NaN)."""
    Q = np.asarray(Q, float)
    Q = Q[np.isfinite(Q).all(axis=1)]
    if len(Q) < 2:
        return Q
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    u = np.linspace(0.0, s[-1], max(int(s[-1] / PASO), 1) + 1)
    return np.column_stack([np.interp(u, s, Q[:, j]) for j in range(3)])


def cuerdas(ap: dict, k: int) -> dict[str, np.ndarray]:
    """Las cuerdas que se ven en el cuadro k de la escena, cada una con su nombre; la del nudo es «X»."""
    out = {}
    if ap.get("juntas"):                                    # la mesa y la repisa: la misma cuerda, en cada junta
        for J in ap["juntas"]:
            i = int(J["atado"][k])
            if i >= 0:
                M = np.asarray(J["matriz"][k], float)
                out[J["nombre"]] = _hasta(ap, i) @ M[:3, :3].T + M[:3, 3]
        return out
    out["X"] = _hasta(ap, min(k, len(ap["X"]) - 1))
    for nombre, c in (ap.get("cuerdas") or {}).items():
        i = k - int(c["desde"])
        if 0 <= i < len(c["pos"]):
            out[nombre] = np.asarray(c["pos"][i], float)
    return out


def _hasta(ap: dict, i: int) -> np.ndarray:
    """La cuerda del nudo en el cuadro i, hasta donde se ve (`visible`)."""
    X, visible = np.asarray(ap["X"][i], float), ap.get("visible")
    if visible is None:
        return X
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])
    return X[s <= float(visible[min(i, len(visible) - 1)]) + 1e-6]


def _del_objeto(datos: dict) -> np.ndarray:
    """Unos puntos de un objeto del lugar, los de sus datos y su medida a cada lado: para saber si se ve y cuánto mide."""
    P = [np.asarray(datos[c], float).reshape(-1, np.shape(datos[c])[-1]) for c in _PUNTOS
         if c in datos and np.ndim(datos[c]) and np.shape(datos[c])[-1] in (2, 3)]
    if "matriz" in datos:
        P.append(np.asarray(datos["matriz"], float)[None, :3, 3])
    P = np.vstack([np.column_stack([p, np.zeros((len(p), 3 - p.shape[1]))]) for p in P]) if P else np.zeros((1, 3))
    m = max([float(np.max(datos[c])) for c in _MEDIDAS if isinstance(datos.get(c), (int, float, tuple, list))], default=0.0)
    return np.vstack([P, *(P + m * 0.5 * v for v in np.vstack([np.eye(3), -np.eye(3)]))])


class _Escena:
    def __init__(self, ap: dict, lugar):
        from scipy.spatial import cKDTree
        self.ap, self.KD, self.memo = ap, cKDTree, {}
        datos = {o.nombre: o.datos for o in lugar.objetos}
        self.objetos = {n: _del_objeto(datos.get(n, {})) for n in ap.get("movimientos") or {}}

    def _todas(self, k: int) -> list:
        """Las cuerdas del cuadro k y, si ya se necesitó, el árbol de sus puntos."""
        if k not in self.memo:
            if len(self.memo) > 15:
                self.memo.pop(next(iter(self.memo)))
            self.memo[k] = [cuerdas(self.ap, k), None]
        return self.memo[k]

    def _lejos(self, P: np.ndarray, k: int) -> np.ndarray:
        """Lo que cada punto de P queda lejos de las cuerdas del cuadro k."""
        c = self._todas(k)
        if c[1] is None:
            Q = np.vstack([_rala(Q) for Q in c[0].values() if len(Q)] or [np.zeros((0, 3))])
            c[1] = self.KD(Q if len(Q) else np.full((1, 3), 1e6))
        return c[1].query(P)[0]

    def pasa(self, a: int, b: int, seguidos: bool) -> dict[str, tuple[float, np.ndarray]]:
        """Lo que cambia de golpe entre dos cuadros seguidos del video. Si la escena corre de uno al otro (`seguidos`), en
        cámara rápida pasa por los del medio: cuenta lo que cambia en uno solo de esos pasos."""
        if not seguidos or b - a < 2:
            return self.cambia(a, b)
        out = {}
        for k in range(a, b):
            for cosa, (d, P) in self.cambia(k, k + 1).items():
                if cosa not in out or d > out[cosa][0]:
                    out[cosa] = d, P
        return out

    def cambia(self, a: int, b: int) -> dict[str, tuple[float, np.ndarray]]:
        """Lo que cambia más de `MENOR` del cuadro a al b: el nombre de la cosa, cuánto (d) y los puntos que cambian. Una
        cuerda cambia lo que sus puntos quedan lejos de toda la cuerda del otro cuadro: la que solo pasa de un nombre a
        otro, o corre por su propia línea, no cambia."""
        out = {}
        if a == b:
            return out
        A, B = self._todas(a)[0], self._todas(b)[0]
        for nombre in {**A, **B}:
            Q, R = A.get(nombre), B.get(nombre)
            if Q is not None and R is not None and Q.shape == R.shape:
                d = np.linalg.norm(Q - R, axis=1)
                if (np.isfinite(d) == np.isfinite(Q[:, 0])).all() and np.nanmax(d, initial=0.0) <= MENOR:
                    continue
            cambian = []
            for P, k in ((Q, b), (R, a)):
                P = _rala(P) if P is not None else np.zeros((0, 3))
                if len(P):
                    cambian.append((self._lejos(P, k), P))
            if cambian:
                d, P = np.concatenate([d for d, _ in cambian]), np.vstack([P for _, P in cambian])
                if d.max() > MENOR:
                    out[nombre] = float(d.max()), P[d > MENOR]
        for nombre, M in (self.ap.get("movimientos") or {}).items():
            if max(a, b) >= len(M) or np.array_equal(M[a], M[b]):
                continue
            Q, R = (self.objetos[nombre] @ np.asarray(M[k], float)[:3, :3].T + np.asarray(M[k], float)[:3, 3] for k in (a, b))
            d = np.linalg.norm(Q - R, axis=1)
            if d.max() > MENOR:
                out[nombre] = float(d.max()), np.vstack([Q, R])
        for nombre, c in (self.ap.get("deformables") or {}).items():
            Q, R = np.asarray(c["pos"][a], float), np.asarray(c["pos"][b], float)
            d = np.linalg.norm(Q - R, axis=1)
            if d.max() > MENOR:
                out[nombre] = float(d.max()), np.vstack([Q[d > MENOR], R[d > MENOR]])
        return out


def _mide(camara: dict, P: np.ndarray) -> float:
    """Lo que miden en el cuadro los puntos P que se ven, en partes de su alto; 0 si no se ve ninguno."""
    o, m = np.asarray(camara["pos"], float), np.asarray(camara["target"], float)
    f = (m - o) / np.linalg.norm(m - o)
    r = np.cross(f, [0.0, 0.0, 1.0])
    r /= np.linalg.norm(r)
    D = P - o
    z, k = D @ f, 0.5 / math.tan(math.radians(camara["fov"]) / 2)
    D, z = D[z > 1.0], z[z > 1.0]
    x, y = k * (D @ r) / z, k * (D @ np.cross(r, f)) / z
    ve = (np.abs(x) <= 0.5 * camara["aspecto"]) & (np.abs(y) <= 0.5)
    return float(max(np.ptp(x[ve]), np.ptp(y[ve]))) if ve.any() else 0.0


def _corre_desde(segmentos: list, t: float) -> int:
    """Desde qué cuadro viene corriendo la escena, sin saltarse ninguno, en el instante t: el comienzo de su pedazo del motor,
    o el del anterior si termina donde este empieza."""
    van = [s for x, s in segmentos if x <= t]
    while len(van) > 1 and van[-2][2] == van[-1][1]:
        van.pop()
    return int(van[-1][1]) if van else 0


def saltos(hp: PL.Horario, ap: dict, spec, asp: float = 16 / 9, area=None) -> list[Salto]:
    """Lo que cambia de golpe a la vista dentro de cada plano del horario, con la cámara del video."""
    escena, t0, out = _Escena(ap, PL.lugar_de(spec)), hp.planos[0].desde, []
    for p in hp.planos:
        a, b = (int(math.ceil(t * FPS - 1e-6)) for t in (p.desde, p.hasta))
        taus = [max(i / FPS, p.desde + 1e-4) for i in range(a, b)]
        ks = [PL.motor_en(hp.segmentos, t)[0] for t in taus]
        cambios = [escena.pasa(j, k, j >= _corre_desde(hp.segmentos, t)) for j, k, t in zip(ks, ks[1:], taus[1:])]
        cuadros = None
        for i, c in enumerate(cambios):
            cerca = [cambios[j] for j in range(i - VENTANA, i + VENTANA + 1) if j != i and 0 <= j < len(cambios)]
            for cosa, (d, P) in c.items():
                if d < SALTO or d < VECES * max((o[cosa][0] for o in cerca if cosa in o), default=0.0):
                    continue
                cuadros = cuadros or PL.cuadros(p, a, b, FPS, hp, ap, spec, asp, area)
                mide = max(_mide(cuadros[j].camara, P) for j in (i, i + 1))
                if mide >= CHICO:
                    t = (a + i + 1) / FPS
                    out.append(Salto(p.clave, t - t0, t - p.desde, (ks[i], ks[i + 1]), cosa, d, mide))
    return out


def _de_pkl(ruta: str, escena: str) -> dict:
    import pickle
    with open(ruta, "rb") as f:
        e = pickle.load(f)
    return {**e.extra(escena), "X": e.X, "fases": {n: list(v) for n, v in e.fases.items()},
            "fallas": e.fallas, "medidas": e.medidas, "cuadros": len(e.X)}


def del_video(slug: str, ap: dict) -> dict[str, list[Salto]]:
    """Los saltos del video y de sus dos reels (sin el porqué y con él), con la voz estimada: formato → saltos."""
    from . import guion as G
    from . import montaje as MO
    from .spec import cargar
    from .video import FORMATOS
    spec, t0 = cargar(slug), 100.0
    voces = PL.ideas_de(MO.voces_estimadas(G.partes(spec)))
    hp = PL.horario(spec.video.aplicacion.escena, ap, voces, t0 + MO.CORTE, primera=t0 + MO.VOZ_CAPITULO + 0.3)
    out = {"video": saltos(hp, ap, spec)}
    reel = G.reel(spec, por_que=True)
    vertical = FORMATOS["vertical"]
    for nombre, empieza, resto in (("reel", 35.0, 20.0), ("reel con el porqué", 25.0, 5.0)):
        hp = MO._aplicacion_reel(spec, ap, MO.voces_estimadas(reel), {p.clave: p for p in reel}, empieza, resto, 0.001)
        out[nombre] = saltos(hp, ap, spec, vertical["tam"][0] / vertical["tam"][1], vertical["area"])
    return out


def guardada(slug: str) -> dict | None:
    """La escena guardada con los cuadros del video (cuadros/<slug>/practica), como la lee él; None si no está."""
    from . import firme, utileria
    from .video import carpeta_cuadros
    carpeta = carpeta_cuadros(slug) / "practica"
    if not (carpeta / "cuadros.npz").exists():
        return None
    ap = utileria.cargar_aplicacion(carpeta)
    return firme.en_una_curva(ap) if slug in utileria.LUGAR_DE else ap


def main(slug: str, ruta: str | None = None) -> int:
    from .spec import cargar
    ap = _de_pkl(ruta, cargar(slug).video.aplicacion.escena) if ruta else guardada(slug)
    if ap is None:
        print(f"{slug}: no está guardada «En la práctica»")
        return 1
    todos = del_video(slug, ap)
    for nombre, lista in todos.items():
        print(f"{slug}, {nombre}: " + ("nada cambia de golpe" if not lista else f"{len(lista)} saltos"))
        for s in lista:
            print(f"  {s}")
    return int(any(todos.values()))


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
