"""Las poses del video (`animar.poses_atado`), calculadas una sola vez por corrida.

Tardan de 0 a 150 s según el nudo, y una previa las pide unas 25 veces (24 dic). Se guardan solo en la memoria del proceso, con
una clave de lo que las cambia: el modelo entero, con su especificación; las constantes de los módulos con que se calculan, y las
variables NUDOS_*. Cada llamada recibe su copia, como antes: lo que haga con ella no llega a la guardada."""
from __future__ import annotations

import copy
import functools
import hashlib
import importlib
import os
import pickle
from collections import OrderedDict

CUANTAS = 4               # los modelos que se guardan: el del nudo y los de sus otros usos
_HECHAS: OrderedDict = OrderedDict()


@functools.cache
def _modulos() -> list[str]:
    """Los módulos con que se calculan las poses: el cierre de `nudos.animar`, lo que entra en el sello del atado."""
    from . import cache
    return sorted(cache.cierre("nudos.animar"))


def _clave(modelo) -> tuple | None:
    """Lo que cambia las poses, o None si algo no se puede leer: entonces se calculan siempre."""
    from . import animar
    h = hashlib.sha256()
    try:
        # Lo que empieza con «_» lo cuelga el montaje para sí (`_otros_quietos`), y `animar` no lo lee.
        h.update(pickle.dumps(sorted((k, v) for k, v in vars(modelo).items() if not k.startswith("_"))))
    except Exception:           # noqa: BLE001  un modelo de mentira, con funciones adentro
        return None
    for nombre in _modulos():
        for k, v in sorted(vars(importlib.import_module(nombre)).items()):
            if k.isupper():
                try:
                    h.update(pickle.dumps((nombre, k, v)))
                except Exception:       # noqa: BLE001
                    h.update(f"{nombre}.{k} {id(v)}".encode())
    h.update(repr(sorted((k, v) for k, v in os.environ.items() if k.startswith("NUDOS_"))).encode())
    return h.hexdigest(), animar.poses_atado


def _copia(poses: list) -> list:
    """Las poses, copiadas. El paso de cada una sigue siendo el de su trazado, el mismo objeto, como sale de `animar`."""
    suyos = [q.paso for p in poses for q in (p, *getattr(p, "cuerdas", ())) if getattr(q, "paso", None) is not None]
    return copy.deepcopy(poses, {id(x): x for x in suyos})


def poses_atado(modelo) -> list:
    """`animar.poses_atado`, calculadas una vez."""
    from . import animar
    clave = _clave(modelo)
    if clave is None:
        return animar.poses_atado(modelo)
    if clave not in _HECHAS:
        _HECHAS[clave] = animar.poses_atado(modelo)
        while len(_HECHAS) > CUANTAS:
            _HECHAS.popitem(last=False)
    _HECHAS.move_to_end(clave)
    return _copia(_HECHAS[clave])
