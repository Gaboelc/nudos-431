"""La cuerda del video con las dos puntas cortadas. En el refuerzo de cabo, el paso 7 corta el cordel al ras de las vueltas y
el atado termina en el 6 (`animar.CORTA`): el video no lo corta a la vista, sino que después de un corte de toma muestra las
puntas ya cortadas, de ahí al cierre (Gabriel, 23 dic: «Puntas cortadas»). Es la cuerda del final del 6, recortada: las
vueltas no se mueven. La pose del 7 de la ficha no sirve: ahí las vueltas están hasta 0,5 d más allá.

`cuerda_cortada` es la de las escenas y la de `montaje.py`. Va aparte de `animar.py`, que está en la huella de los atados."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .animar import PoseVideo, _sin_corte, cuerda_visible

ENCIMA = 0.7           # d: lo que queda encima de un punto está al menos esto más lejos del eje del cabo
CUBRE = 0.6            # d: y a menos de esto de él, en el desarrollo del cabo
LEJOS = 3.0            # d: a lo largo de la cuerda, lo menos que separa a la vuelta del punto que tapa
BAJO_LA_VUELTA = 1.4   # d: desde el borde de la vuelta, donde se busca su eje


@dataclass
class PoseCortada(PoseVideo):
    """La pose del paso que corta las puntas. `quitado`: lo que se le quitó al comienzo de la cuerda, en d; la σ de una pose
    de antes es esa menos `quitado` en esta."""
    quitado: float = 0.0
    polar: float | None = None     # desde qué altura se mira (rad, desde la vertical); sin ella, la de los demás pasos


def corta(modelo) -> bool:
    """Si el último paso del nudo corta las puntas (`animar.CORTA`)."""
    return len(_sin_corte(modelo)) < len(modelo.pasos)


def donde_se_corta(X, h: float, cabo) -> tuple[int, int]:
    """El primer nodo y el último que quedan: desde cada punta de la cuerda X, el que tiene justo encima el eje de la primera
    vuelta que la tapa. `cabo` es el sólido (`anfitrion.solido`)."""
    X = np.asarray(X, float)
    x, a, r = cabo.cilindricas(X)
    todos = np.arange(len(X))

    def lejos(k: int) -> np.ndarray:
        """Del nodo k a cada uno, en el desarrollo del cabo: infinito si no le pasa por encima."""
        da = (a - a[k] + np.pi) % (2 * np.pi) - np.pi
        encima = (r > r[k] + ENCIMA) & (np.abs(todos - k) * h > LEJOS)
        return np.where(encima, np.hypot(x - x[k], da * cabo.rb), np.inf)

    def desde(orden) -> int:
        borde = next((i for i, k in enumerate(orden) if lejos(k).min() < CUBRE), None)
        if borde is None:
            raise ValueError("ninguna vuelta tapa la punta: no hay dónde cortarla")
        return int(min(orden[borde:borde + int(BAJO_LA_VUELTA / h)], key=lambda k: lejos(k).min()))

    return desde(todos), desde(todos[::-1])


def cuerda_cortada(modelo, pose=None) -> PoseCortada:
    """La pose del último paso, con las dos puntas cortadas: la cuerda de `pose` (la del paso de antes, de
    `animar.poses_atado`; sin ella, se arma), sin lo que asoma de las vueltas."""
    from .anfitrion import solido
    if not corta(modelo):
        raise ValueError(f"{modelo.spec.slug}: su último paso no corta las puntas")
    if pose is None:
        from .animar import poses_atado
        pose = poses_atado(modelo)[-1]
    X = cuerda_visible(pose.puntos, pose.h, pose.visible)[0]
    i, j = donde_se_corta(X, pose.h, solido(modelo.spec.anfitrion))
    X = X[i:j + 1].copy()
    return PoseCortada(modelo.pasos[-1].n, X, pose.h, 0.0, (len(X) - 1) * pose.h, 0.0, X, pose.h, None, None,
                       quitado=i * pose.h)


def con_el_corte(modelo, P: dict) -> dict:
    """Las poses del video por su paso, con la del que corta las puntas. En los demás nudos, las mismas."""
    if modelo.spec.en_anillo:
        from .anillo_en_video import cortada
        return {**P, modelo.pasos[-1].n: cortada(modelo)}
    if not corta(modelo):
        return P
    n = modelo.pasos[-1].n
    return {**P, n: cuerda_cortada(modelo, P[n - 1])}
