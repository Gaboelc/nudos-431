"""El error de la liberación rápida con la cuerda suelta en la U de su paso 4 (nudos/suelta_en_u.py). El error atado entero se
mide en la sesión: aquí, la guía y que solo entra en ese nudo."""
from types import SimpleNamespace

import numpy as np

from nudos import animar, video
from nudos import suelta_en_u as U
from nudos.spec import cargar

N, AIRE, FIN = 6, 100, 120


def _guiar(A, B, solido=None, recoger=None, **kw):
    """Una guía de mentira: los nodos 2 a 4 van sueltos hasta `recoger` y desde ahí su resorte entra poco a poco; al
    recogerse, van a x = 9. La mano lleva el nodo 5, en x = 2f + 3."""
    guia = []
    for f in range(FIN):
        G, k = np.zeros((N, 3)), np.full(N, animar.RESORTE)
        k[2:5] = 0.0
        G[5, 0] = 2.0 * f + 3.0
        if recoger is not None and f >= recoger[0]:
            G[2:5, 0] = 9.0
            k[2:5] = animar.RESORTE * float(animar._suave(min(1.0, (f - recoger[0]) / (animar.RECOGER_ENTRA * animar.FPS))))
        guia.append(SimpleNamespace(G=G, k=k))
    return SimpleNamespace(guia=guia, fases={"aire": (0, AIRE), "enhebrar": (AIRE, FIN)}, recoger=recoger)


def test_por_el_aire_la_cuerda_suelta_va_por_donde_fue_en_el_paso():
    X = [np.full((N, 3), float(i)) for i in range(201)]          # el aire del paso bien hecho dura el doble
    tr = U.con_la_u(_guiar, X, (0, 200))(None, None)
    f0 = AIRE - round(animar.RECOGER_ENTRA * animar.FPS)
    assert tr.recoger[0] == f0 and np.allclose(tr.recoger[1], 2.0 * f0)
    antes = _guiar(None, None)
    for f in range(U.DESDE):                                     # el arranque es el de siempre
        assert np.array_equal(tr.guia[f].G, antes.guia[f].G) and np.array_equal(tr.guia[f].k, antes.guia[f].k), f
    for f in (U.DESDE, 50, f0):
        # La suelta, por la del paso en su mismo momento, y los 3 d que la mano va más allá, repartidos cerca de ella.
        corrida = tr.guia[f].G[2:5, 0] - 2.0 * f
        assert corrida[0] == 0.0 < corrida[1] < corrida[2] == 3.0, f
    assert all((g.k[2:5] == animar.RESORTE).all() for g in tr.guia[U.DESDE + U.ENTRA:])       # y no la suelta: no se enrolla
    x = [float(g.G[2, 0]) for g in tr.guia[f0:]]
    assert max(abs(np.diff(x)[:AIRE - f0])) < 10 and x[AIRE - f0] == 9.0   # pasa a recogerse sin un salto
    assert all((g.G[:2] == 0).all() and g.G[5, 0] == 2.0 * f + 3.0 for f, g in enumerate(tr.guia))     # lo que ya iba guiado no cambia


def test_solo_entra_en_la_liberacion_y_deja_todo_como_estaba(monkeypatch):
    spec, antes = cargar("nudo-de-liberacion-rapida"), animar._tramo_largo_enhebrar
    paso = SimpleNamespace(n=4, modo="punta", X=[np.zeros((N, 3))] * 5, fases={"aire": (0, 4)})
    apretar = SimpleNamespace(n=4, modo="apretar")
    monkeypatch.setattr(video, "atar", lambda m: ([SimpleNamespace(n=3, modo="punta"), paso, apretar], "huella"))
    with U.atando(SimpleNamespace(spec=spec)):
        assert animar._tramo_largo_enhebrar is not antes
    assert animar._tramo_largo_enhebrar is antes
    with U.atando(SimpleNamespace(spec=cargar("ballestrinque"))):
        assert animar._tramo_largo_enhebrar is antes
