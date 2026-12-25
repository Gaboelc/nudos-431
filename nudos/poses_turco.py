"""Las poses de los pasos 1 a 5 de la cabeza de turco en el video, y la de su error.

`animar.poses_video` no las arma por dos motivos, y no se toca porque su código está en la huella de lo atado:

- El último paso es un anillo, que no se ata: lo hace nudos/parar_anillo.py. Aquí va el nudo sin él, con el firme de más que el
  anillo pide.
- En el paso 4, el chicote termina acostado en la mesa y pegado a la pasada por la que cruza enseguida. La cola que todavía falta
  no cabe acostada ni en una bolsa, y encima tendría que subir ahí mismo, en un codo. Aquí los últimos SUELTA d del chicote suben
  un poco, hacia donde los pone el paso 5, y la cola sale por encima del nudo y se acuesta hacia la derecha del cuadro. Los cruces
  del paso son los de la ficha: el último queda antes.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize
from scipy.spatial import cKDTree

from . import animar as an
from .parar_anillo import LLEVA

PASO = 4
SUELTA = 1.2         # d: lo último del chicote de la ficha, que sube; el último cruce queda a 2,9 d de la punta
RUMBO = -15.0        # grados, desde la derecha: hacia dónde sigue la cola en la mesa, de lado para la cámara
CURVA = 3.0          # d: el radio con que llega a ese rumbo, vista desde arriba
ALTO, HASTA = 2.4, 9.0   # d: por dónde se empieza a buscar: por encima del nudo hasta esto de la punta
AIRE = 0.98          # d: entre el eje de la cola y el de lo que tiene debajo
CERCA = 2.5          # d: lo de antes de la cola a lo largo de la cuerda, que no choca con ella
DOBLA = 0.9          # 1/d: desde cuánto se dobla como en un codo; lo que más dobla la ficha es 0,92 (10,6 grados por nodo)
# Lo que pesa cada cosa al buscar la forma, contra lo que se dobla la cuerda: su peso, lo que se aparta de la ficha, lo que se
# dobla de más, lo que se estira y lo que entra en la mesa o en el nudo.
PESO, ATA, CODO, ESTIRA, CHOCA = 0.15, 20.0, 2e3, 2e4, 6e4


def _planta(F, h: float, largo: float) -> np.ndarray:
    """La cola vista desde arriba: sale como la punta de la ficha, dobla hasta RUMBO y sigue derecha."""
    t = F[-1] - F[-2]
    sale = math.atan2(t[1], t[0])
    gira = (math.radians(RUMBO) - sale + math.pi) % (2 * math.pi) - math.pi
    s = (np.arange(8 * math.ceil(largo / h)) + 1) * h / 8
    a = sale + math.copysign(1.0, gira) * np.minimum(s / CURVA, abs(gira))
    return (F[-1, :2] + np.cumsum(np.column_stack([np.cos(a), np.sin(a)]) * h / 8, axis=0))[7::8]


def _con_cola(F, h: float, largo: float) -> np.ndarray:
    """La ficha F con `largo` d más de cuerda: la forma que menos se dobla, con su peso, sin entrar en el nudo ni en la mesa. Solo
    se mueven los últimos SUELTA d de la ficha."""
    a = len(F) - int(round(SUELTA / h))
    P = _planta(F, h, largo)
    s = (np.arange(len(P)) + 1) * h
    piso = float(F[-1, 2])
    alto = an._suave5(np.clip(s / 1.6, 0.0, 1.0)) * an._suave5(np.clip((HASTA - s) / 2.0, 0.0, 1.0))
    Y0 = np.vstack([F[a:], np.column_stack([P, piso + (ALTO - piso) * alto])])
    nudo = cKDTree(F[:a - int(round(CERCA / h))])

    def energia(x):
        Y = x.reshape(-1, 3)
        T = np.vstack([F[a - 2:a], Y])
        G = np.zeros_like(T)
        k = np.diff(T, axis=0, n=2) / h ** 2
        dobla = np.linalg.norm(k, axis=1)
        pasa = np.maximum(dobla - DOBLA, 0.0)
        e = 0.5 * h * ((dobla ** 2).sum() + CODO * (pasa ** 2).sum())
        k *= (1.0 + CODO * pasa / np.maximum(dobla, 1e-9))[:, None]
        G[:-2] += k / h
        G[1:-1] -= 2 * k / h
        G[2:] += k / h
        v = np.diff(T, axis=0)
        l = np.linalg.norm(v, axis=1)
        e += 0.5 * ESTIRA * h * ((l / h - 1.0) ** 2).sum()
        c = (ESTIRA * (l / h - 1.0) / l)[:, None] * v
        G[1:] += c
        G[:-1] -= c
        G = G[2:]
        d, j = nudo.query(Y)
        entra = np.maximum(AIRE - d, 0.0)
        hunde = np.maximum(piso - Y[:, 2], 0.0)
        e += 0.5 * CHOCA * h * ((entra ** 2).sum() + (hunde ** 2).sum()) + PESO * h * Y[:, 2].sum()
        G -= (CHOCA * h * entra / np.maximum(d, 1e-9))[:, None] * (Y - nudo.data[j])
        G[:, 2] += h * (PESO - CHOCA * hunde)
        aparta = Y[:len(F) - a] - F[a:]
        e += 0.5 * ATA * h * (aparta ** 2).sum()
        G[:len(F) - a] += ATA * h * aparta
        return e, G.ravel()

    x = minimize(energia, Y0.ravel(), jac=True, method="L-BFGS-B",
                 options={"maxiter": 8000, "maxfun": 16000, "maxcor": 30, "ftol": 1e-13, "gtol": 1e-7}).x
    return np.vstack([F[:a], x.reshape(-1, 3)])


def _cuerda(F, hf: float, o: float, N: int, h: float) -> np.ndarray:
    """La cuerda del video de N nodos cada `h`: `o` d de firme de más, la ficha F y, con lo que queda, la cola."""
    C = _con_cola(F, hf, (N - 1) * h - o - (len(F) - 1) * hf + hf)
    sig = np.arange(N) * h
    dep = sig < o - 1e-9
    X = np.empty((N, 3))
    X[dep] = an._deposito(F, hf, o, N, h)
    X[~dep] = CubicSpline(np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))], C)(sig[~dep] - o)
    return X


@dataclass
class PoseConCola(an.PoseVideo):
    """La pose del paso 4, con la cola encima del nudo. Quieta, la cola no se resalta, porque lo que cruza no es del paso;
    mientras la mano la mete, sí (`resaltado_al_moverse`)."""
    resaltado_al_moverse: tuple | None = None

    def con_trazado(self, r) -> tuple[np.ndarray, tuple]:
        """La cuerda con otro trazado, el de un error de este paso, con la misma cola y lo que se resalta (`otros._trazada`)."""
        F, hf = np.asarray(r.puntos, float), float(r.h)
        sigue = (len(F) - 1) * hf + self.cola
        N = int(math.ceil((self.o + sigue) / self.h - 1e-9)) + 1
        o = (N - 1) * self.h - sigue           # lo que falta para un nodo entero va en el firme
        return _cuerda(F, hf, o, N, self.h), (o + r.resaltado[0], o + sigue - self.cola)


def _pose_4(r, antes: an.PoseVideo, despues: an.PoseVideo) -> PoseConCola:
    """La pose del paso 4, con la cuerda de las otras."""
    F, hf = np.asarray(r.puntos, float), float(r.h)
    N, h, o = len(despues.X), despues.h, despues.o
    largo, total = (len(F) - 1) * hf, (N - 1) * h
    modo, r1, enhebra = an._modo_de(antes.ficha, F, hf, r.resaltado)
    desde = o + r.resaltado[0]
    return PoseConCola(r.n, _cuerda(F, hf, o, N, h), h, o, largo, total - o - largo, F, hf, (desde, o + largo), r.esperada,
                       modo, r1, enhebra=enhebra, resaltado_al_moverse=(desde, total))


def poses(modelo) -> list[an.PoseVideo]:
    """Las poses de los pasos 1 a 5, con largo fijo. La última es la forma con que empieza `parar_anillo.parar`."""
    en = [i for i, r in enumerate(modelo.pasos[:-1]) if r.n != PASO]
    sin = replace(modelo, spec=replace(modelo.spec, pasos=[modelo.spec.pasos[i] for i in en]),
                  pasos=[modelo.pasos[i] for i in en])
    P = an.poses_video(sin, deposito=LLEVA)
    cuatro = _pose_4(modelo.pasos[PASO - 1], P[-2], P[-1])
    # Al 5 se llega desde el 4, y no desde el 3.
    P[-1].modo, P[-1].r1, P[-1].enhebra = an._modo_de(cuatro.ficha, P[-1].ficha, P[-1].h_ficha,
                                                     modelo.pasos[PASO].resaltado)
    return [*P[:-1], cuatro, P[-1]]


def pose_error(modelo) -> tuple[an.PoseVideo, an.PoseVideo]:
    """La pose de la que parte el error y la del error, como `animar.pose_error`."""
    P = poses(modelo)
    n = modelo.spec.error.paso
    return P[n - 2], an.pose_con_ficha(P[n - 1], modelo.error, previa=P[n - 2].ficha)
