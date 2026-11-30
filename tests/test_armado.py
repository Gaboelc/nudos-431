"""Cómo se dibuja el video (nudos/armado.py): las mallas de «En la práctica» que se preparan mientras Blender dibuja.
Sin Blender: uno de mentira que lee su lote, espera sus mallas y escribe cuadros."""
import importlib.util
import json
import os
import shutil
import sys
import threading
import time
from functools import partial
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import numpy as np
import pytest

from nudos import RAIZ, armado as A, utileria as U, video as V
from nudos.blender import BlenderError
from test_utileria import _repisa
from test_utileria_viento import DESDE, FIN, VIENTO, _ap, comedor  # noqa: F401 (el fixture)


def modulo(nombre: str, monkeypatch):
    """Un archivo de render/blender con un bpy de mentira."""
    for n in ("bpy", "mathutils"):
        monkeypatch.setitem(sys.modules, n, MagicMock())
    monkeypatch.setattr(sys, "path", [str(RAIZ / "render" / "blender"), *sys.path])
    for n in ("aspecto", "escena", "seguidos"):
        monkeypatch.delitem(sys.modules, n, raising=False)
    s = importlib.util.spec_from_file_location(f"{nombre}_de_prueba", RAIZ / "render" / "blender" / f"{nombre}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    for n in ("aspecto", "escena", "seguidos"):
        monkeypatch.delitem(sys.modules, n, raising=False)
    return m


class Blenders:
    """Los Blender de mentira de una prueba. `hace(b, k, t)` es lo que hace el Blender `b` con su cuadro k (el trabajo
    `t`): False, y se cae ahí."""

    def __init__(self, seg, hace=None, tarda: float = 0.0):
        self.seg, self.hace, self.tarda = seg, hace or (lambda *_: True), tarda
        self.abiertos, self.candado = [], threading.Lock()

    def __call__(self, orden, **kw):
        with self.candado:
            b = Falso(self, Path(orden[orden.index("--lote") + 1]), len(self.abiertos))
            self.abiertos.append(b)
        return b


class Falso:
    def __init__(self, todos, lote: Path, n: int):
        self.todos, self.n, self.codigo, self.matado = todos, n, None, False
        self.lote = json.loads(lote.read_text(encoding="utf-8"))
        self.trabajos = []
        self.stdout = self._dibuja()

    def _lista(self):
        return self.lote["trabajos"] if "trabajos" in self.lote else self.lote["lugares"][0]["cuadros"]["trabajos"]

    def _esperar(self, ruta):
        while not os.path.exists(ruta):
            if self.matado:
                raise RuntimeError("cortado")
            time.sleep(0.005)

    def _dibuja(self):
        self.todos.seg.esperar = self._esperar
        try:
            jobs = self.todos.seg.Trabajos(self._lista())
            for k in range(len(jobs)):
                t = jobs[k]
                for c in t["cuerdas"] + [j for j in t.get("juntas") or [] if j]:
                    self._esperar(c["malla"])
                if self.matado or not self.todos.hace(self, k, t):
                    self.codigo = 1
                    return
                time.sleep(self.todos.tarda)
                Path(t["salida"]).write_bytes(t["salida"].encode())
                self.trabajos.append(t)
                yield f"listo: {k} en 0.1 s\n"
            self.codigo = 0
        except RuntimeError:
            self.codigo = 1

    def poll(self):
        return self.codigo

    def wait(self):
        self.codigo = 1 if self.codigo is None else self.codigo
        return self.codigo

    def kill(self):
        self.matado = True


@pytest.fixture
def seg(monkeypatch):
    return modulo("seguidos", monkeypatch)


@pytest.fixture
def blenders(seg, monkeypatch):
    def poner(hace=None, tarda: float = 0.0):
        b = Blenders(seg, hace, tarda)
        monkeypatch.setattr(A.subprocess, "Popen", b)
        monkeypatch.setattr("nudos.blender.ejecutable", lambda: "blender")
        return b
    return poner


def iguales(a: Path, b: Path) -> bool:
    if a.suffix != ".npz":
        return np.array_equal(np.load(a), np.load(b))
    with np.load(a) as x, np.load(b) as y:
        return set(x.files) == set(y.files) and all(x[n].dtype == y[n].dtype and np.array_equal(x[n], y[n]) for n in x.files)


# --------------------------------------------------------------------------
# A: «En la práctica» se prepara mientras se dibuja
# --------------------------------------------------------------------------
KS = (5, 8, DESDE + 5, VIENTO - 1, VIENTO + 9, FIN)


def test_una_tanda_del_toldo_da_las_mismas_mallas_bit_a_bit(comedor, tmp_path, monkeypatch):  # noqa: F811
    """Cada cuadro sale igual solo, en una tanda o con todos: lo que se prepara en paralelo es lo de siempre."""
    ap = _ap()
    juntos = U.preparar_cuadros(comedor, ap, [(k, "", "") for k in KS], tmp_path / "juntos")
    monkeypatch.setattr(A, "_AP", ap)
    monkeypatch.setattr(A, "_LUGAR", comedor)
    partes = [A._preparar_tanda([k], str(tmp_path / f"{i}")) for i, k in enumerate(KS)]
    for i, (uno, (t,)) in enumerate(zip(juntos["trabajos"], partes)):
        def suyo(x, carpeta):
            return json.loads(json.dumps(x).replace(json.dumps(str(carpeta))[1:-1], "*"))
        assert suyo(uno, tmp_path / "juntos") == suyo(t, tmp_path / f"{i}")
        for c, d in zip(uno["cuerdas"], t["cuerdas"]):
            assert iguales(Path(c["malla"]), Path(d["malla"])), c["nombre"]
        assert iguales(Path(uno["toldo"]), Path(t["toldo"]))
    # La lona, sin cuadros: la misma que con todos.
    sola = U.preparar_cuadros(comedor, ap, [], tmp_path / "sola")
    assert sola["trabajos"] == [] and {**sola["toldo"], "malla": 0} == {**juntos["toldo"], "malla": 0}
    assert iguales(Path(sola["toldo"]["malla"]), Path(juntos["toldo"]["malla"]))


@pytest.fixture
def practica(tmp_path, monkeypatch):
    """Un montaje de la repisa con `n` cuadros de «En la práctica»; repite uno de cada cuatro del motor, y en el medio hay un
    plano que no es de ella."""
    (tmp_path / "motor").mkdir()
    ap = _repisa(tmp_path / "motor")
    monkeypatch.setenv("NUDOS_CUADROS", str(tmp_path / "cuadros"))
    monkeypatch.setenv("NUDOS_PROCESOS", "2")
    monkeypatch.setattr(U, "preparar", lambda l, carpeta, *a, **k: {"clave": l.clave, "aspecto": {}})

    def hacer(n: int):
        ks = [(k - k // 4) % 40 for k in range(n)]
        cuadros = [SimpleNamespace(practica=k, camara={"pos": [float(i), 0, 9], "target": [0, 0, 0], "fov": 30.0})
                   for i, k in enumerate(ks)]
        planos = [SimpleNamespace(tipo="practica", desde=0, hasta=n // 2), SimpleNamespace(tipo="pasos", desde=0, hasta=n),
                  SimpleNamespace(tipo="practica", desde=n // 2, hasta=n)]
        mo = SimpleNamespace(formato="previa", planos=planos, cuadros=cuadros, practica=ap)
        rr = [tmp_path / "sale" / f"p-{i:04d}.tif" for i in range(n)]
        (tmp_path / "sale").mkdir(exist_ok=True)
        modelo = SimpleNamespace(spec=SimpleNamespace(slug="eslinga-de-andamio"))
        return modelo, mo, rr
    return hacer


def test_la_practica_se_prepara_mientras_se_dibuja_y_da_los_mismos_cuadros(practica, blenders, tmp_path, monkeypatch):
    n = 3 * A.TANDA + 5
    modelo, mo, rr = practica(n)
    juntos = U.preparar_cuadros(U.lugar("cocina"), mo.practica, [(c.practica, "", "") for c in mo.cuadros], tmp_path / "juntos")
    vistos = []

    def mira(b, k, t):
        i = int(Path(t["salida"]).name[2:6])
        u = juntos["trabajos"][i]
        assert t["k"] == mo.cuadros[i].practica and t["camara"] == {"pos": [float(i), 0.0, 9.0], "mira": [0.0, 0.0, 0.0], "fov": 30.0}
        assert t["movimientos"] == u["movimientos"] and [j["matriz"] for j in t["juntas"]] == [j["matriz"] for j in u["juntas"]]
        assert all(iguales(Path(a["malla"]), Path(x["malla"])) for a, x in zip(t["juntas"], u["juntas"]))
        assert t["salida"].endswith(".tmp.tif") and not rr[i].exists()
        vistos.append(i)
        return True
    todos = blenders(mira)
    A._dibujar_practica(modelo, mo, rr, set(rr), lambda *_: None)
    assert vistos == list(range(n)) and all(r.read_bytes() for r in rr)
    (b,) = todos.abiertos
    assert (b.lote["ancho"], b.lote["alto"]) == V.FORMATOS["previa"]["tam"] and b.lote["ajustes"]["muestras"] == 16
    # Al terminar no queda nada preparado, ni un cuadro con otro nombre.
    assert not (V.carpeta_cuadros("eslinga-de-andamio") / "practica-previa").exists()
    assert sorted(p.name for p in (tmp_path / "sale").iterdir()) == [r.name for r in rr]


def test_lo_que_se_prepara_sin_dibujar_tiene_tope(practica, blenders, monkeypatch):
    """Con Blender más lento que las mallas, nunca hay más que ADELANTE_PRACTICA cuadros y la tanda en curso."""
    monkeypatch.setattr(A, "TANDA", 4)
    monkeypatch.setattr(A, "ADELANTE_PRACTICA", 8)
    modelo, mo, rr = practica(48)
    base = V.carpeta_cuadros("eslinga-de-andamio") / "practica-previa"
    tandas = []

    def cuenta(b, k, t):
        time.sleep(0.02)
        tandas.append(len([d for d in base.glob("*/[0-9]*") if d.is_dir()]))
        return True
    blenders(cuenta)
    A._dibujar_practica(modelo, mo, rr, set(rr), lambda *_: None)
    assert len(tandas) == 48 and 1 <= max(tandas) <= 3


def test_si_una_malla_falla_se_corta_y_dice_por_que(practica, blenders, monkeypatch):
    modelo, mo, rr = practica(20)
    mo.practica["juntas"] = [{**J, "matriz": J["matriz"][:3]} for J in mo.practica["juntas"]]   # el cuadro 3 no está
    todos = blenders()
    with pytest.raises(V.VideoError, match="no se pudo preparar"):
        A._dibujar_practica(modelo, mo, rr, set(rr), lambda *_: None)
    assert all(b.matado for b in todos.abiertos) and not any(r.exists() for r in rr)


def test_si_no_falta_ninguno_no_se_prepara_nada(practica, blenders, monkeypatch):
    modelo, mo, rr = practica(4)
    todos = blenders()
    monkeypatch.setattr(U, "preparar", lambda *a, **k: pytest.fail("no falta nada"))
    A._dibujar_practica(modelo, mo, rr, set(), lambda *_: None)
    assert not todos.abiertos


def test_los_trabajos_de_un_lote_pueden_venir_en_tandas(seg, tmp_path):
    r = tmp_path / "00001.json"
    T = seg.Trabajos([{"k": 0}, {"tanda": str(r), "cuantos": 2}, {"k": 3}])
    r.write_text(json.dumps([{"k": 1}, {"k": 2}]), encoding="utf-8")
    assert len(T) == 4 and [T[i]["k"] for i in range(4)] == [0, 1, 2, 3]
    # La tanda se lee una vez: Python puede borrarla en cuanto se dibuja.
    assert T[1]["k"] == 1
    r.unlink()
    assert T[2]["k"] == 2
    seg.ESPERA_MALLA = 0.05
    with pytest.raises(RuntimeError, match="no llegó"):
        seg.Trabajos([{"tanda": str(r), "cuantos": 1}])[0]


def test_el_guion_de_la_practica_lee_las_tandas():
    texto = (RAIZ / "render" / "blender" / "utileria.py").read_text(encoding="utf-8")
    assert 'seg.Trabajos(c["trabajos"])' in texto
    assert "render/blender/seguidos.py" in V.CODIGO_RENDER and "render/blender/seguidos.py" in A.CODIGO_PRACTICA
