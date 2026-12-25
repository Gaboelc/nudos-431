"""Ningún nombre global sin definir en `nudos/`: Python solo lo nota al pasar por esa línea, y así cayó la previa de la vuelta
de braza (25 dic, `dibujada` en `armado.rutas`)."""
import builtins
import symtable

import pytest

from nudos import RAIZ

DEL_MODULO = {"__file__", "__name__", "__doc__", "__package__", "__spec__", "__path__",
              "__conditional_annotations__"}         # la agrega el propio symtable desde Python 3.14


def sin_definir(codigo: str, nombre: str = "x.py") -> set[tuple[str, str]]:
    """Los nombres que se leen como globales y que el módulo no define, con la función que los lee."""
    raiz = symtable.symtable(codigo, nombre, "exec")
    tablas, todas = [raiz], []
    while tablas:
        t = tablas.pop()
        todas.append(t)
        tablas += t.get_children()
    definidos = {s.get_name() for s in raiz.get_symbols() if s.is_assigned() or s.is_imported() or s.is_namespace()}
    definidos |= {s.get_name() for t in todas for s in t.get_symbols()
                  if s.is_declared_global() and (s.is_assigned() or s.is_imported())}
    definidos |= set(dir(builtins)) | DEL_MODULO
    return {(t.get_name(), s.get_name()) for t in todas for s in t.get_symbols()
            if s.is_referenced() and (s.is_global() or t is raiz) and s.get_name() not in definidos}


def test_encuentra_el_que_falta_y_no_los_demas():
    assert sin_definir("def f():\n    from os import path\n    return path, falta\n") == {("f", "falta")}
    assert sin_definir("import os\nX = 1\ndef f(a):\n    global Y\n    Y = [os, X, a, len]\n    return lambda: (a, Y, __file__)\n") == set()


@pytest.mark.parametrize("ruta", sorted((RAIZ / "nudos").rglob("*.py")), ids=lambda r: r.relative_to(RAIZ).as_posix())
def test_ningun_nombre_sin_definir(ruta):
    assert sin_definir(ruta.read_text(encoding="utf-8"), ruta.name) == set()
