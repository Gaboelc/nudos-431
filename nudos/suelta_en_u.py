"""El error que se ata por el mismo camino que su paso bien hecho, con la cuerda suelta doblada en la misma U.

Mientras la mano trae la punta por el aire, la cuerda que todavía no pasó va suelta, y el motor la deja doblarse como
quiera. En la liberación rápida, el error (el seno por encima del firme) sale de la misma pose que el paso 4 y su mano
empieza por casi el mismo camino (a 0,1 d), pero la cuerda recta, empujada de frente, se enrollaba como un resorte: 7 vueltas
de más, durante unos 14 s, contra la U sola del paso 4 (26 dic). Aquí la cuerda suelta sigue la del paso bien hecho ya atado
mientras la punta va por el aire (`con_la_u`), y de ahí se recoge guiada, como en `animar.RECOGER_AIRE`.

Va aparte de animar.py porque ese archivo entra al sello del atado de los 36, y de tira_del_chicote.py porque ese entra a
la huella de los otros errores animados (nudos/otros_en_uso.py).
"""
from __future__ import annotations

from contextlib import contextmanager

import numpy as np

NUDOS = ("nudo-de-liberacion-rapida",)
# Hasta DESDE, la cuerda va suelta como siempre: la mano apenas levanta la punta y todavía no se enrolla (empieza a los
# 0,7 s). De esos cuadros sale el borde de la mesa del estudio (`aspecto.escenario_video`), que va en el nombre de todos los
# del paso a paso: con otro arranque se corría 0,0004 d y había que dibujar otra vez el video entero.
DESDE = 20              # cuadros
ENTRA = 18              # cuadros: lo que tarda en entrar el resorte de la guía
CERCA = 0.4             # de lo suelto: desde aquí hasta la mano se reparte lo que ella va corrida (`con_la_u`)


def _en(X, q: float) -> np.ndarray:
    """La cuerda en el cuadro q de X, que puede caer entre dos."""
    i = min(int(q), len(X) - 1)
    j = min(i + 1, len(X) - 1)
    return np.asarray(X[i], float) + (q - i) * (np.asarray(X[j], float) - np.asarray(X[i], float))


def con_la_u(guiar, X, aire: tuple[int, int]):
    """`guiar` (`animar._tramo_largo_enhebrar`) con la cuerda suelta por donde fue en X, los cuadros del paso bien hecho,
    mientras la punta va por el aire (en X, los de `aire`). Donde la mano va por otro lado que la del paso (hasta 3,5 d),
    la diferencia se reparte del doblez de la U a la mano: sin eso quedaba una onda junto a la punta, y repartida por todo lo
    suelto, otra junto al palo. Al final pasa a recogerse (`recoger`), en lo
    que tarda su resorte en entrar; desde que la toma, la guía no la suelta."""
    from .animar import FPS, RECOGER_ENTRA, RESORTE, _suave

    def guia(A, B, solido=None, recoger=None, **kw):
        n = guiar(A, B, solido, **kw).fases["aire"][1]
        suya = lambda f: _en(X, aire[0] + (aire[1] - aire[0]) * f / n)   # noqa: E731
        f0 = max(0, n - round(RECOGER_ENTRA * FPS))
        tr = guiar(A, B, solido, recoger=(f0, suya(f0)), **kw)
        suelta = np.flatnonzero(np.asarray(tr.guia[0].k) <= 0.0)
        mano = suelta[-1] + 1                                   # el primer nodo de lo que lleva la mano
        parte = _suave(np.clip(((suelta - suelta[0] + 1) / len(suelta) - CERCA) / (1 - CERCA), 0.0, 1.0))[:, None]
        for f in range(DESDE, n):
            g, S = tr.guia[f], suya(f)
            w = (g.k[suelta] / RESORTE)[:, None]
            g.G[suelta] = (1 - w) * (S[suelta] + parte * (g.G[mano] - S[mano])) + w * g.G[suelta]
            g.k[suelta] = RESORTE * float(_suave(min(1.0, (f - DESDE) / ENTRA)))
        return tr
    return guia


@contextmanager
def atando(modelo):
    """Mientras se ata el error de un nudo de este módulo, la guía de `animar.animar_error` lleva la U de su paso."""
    if modelo.spec.slug not in NUDOS:
        yield
        return
    from . import animar
    from .video import atar
    paso = next(t for t in atar(modelo)[0] if t.n == modelo.spec.error.paso and t.modo == "punta")
    antes = animar._tramo_largo_enhebrar
    animar._tramo_largo_enhebrar = con_la_u(antes, paso.X, paso.fases["aire"])
    try:
        yield
    finally:
        animar._tramo_largo_enhebrar = antes
