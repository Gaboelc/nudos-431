"""Cómo se dibuja el video (nudos/armado.py): las mallas de «En la práctica» que se preparan mientras Blender dibuja.
Sin Blender: uno de mentira que lee su lote, espera sus mallas y escribe cuadros."""
import datetime
import importlib.util
import io
import json
import math
import os
import re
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
from PIL import Image

from nudos import RAIZ, armado as A, avance as AV, utileria as U, video as V
from nudos.aspecto import AJUSTES_MOTOR, MOTOR_VIDEO
from nudos.blender import BlenderError
from test_utileria import _repisa
from test_utileria_viento import DESDE, FIN, VIENTO, _ap, comedor  # noqa: F401 (el fixture)


def modulo(nombre: str, monkeypatch):
    """Un archivo de render/blender con un bpy de mentira."""
    for n in ("bpy", "mathutils"):
        monkeypatch.setitem(sys.modules, n, MagicMock())
    monkeypatch.setattr(sys, "path", [str(RAIZ / "render" / "blender"), *sys.path])
    for n in ("aspecto", "escena", "seguidos", "video"):
        monkeypatch.delitem(sys.modules, n, raising=False)
    s = importlib.util.spec_from_file_location(f"{nombre}_de_prueba", RAIZ / "render" / "blender" / f"{nombre}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    for n in ("aspecto", "escena", "seguidos", "video"):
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
            b.orden = list(orden)
            self.abiertos.append(b)
        return b


class Falso:
    def __init__(self, todos, lote: Path, n: int):
        self.todos, self.n, self.codigo, self.matado, self.pid = todos, n, None, False, 1000 + n
        self.lote = json.loads(lote.read_text(encoding="utf-8"))
        self.trabajos = []
        self.stdout = self._dibuja()

    def _lista(self):
        return self.lote["trabajos"] if "trabajos" in self.lote else self.lote["lugares"][0]["cuadros"]["trabajos"]

    def _esperar(self, ruta):
        while not self.todos.seg.se_lee(ruta):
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
    assert (b.lote["ancho"], b.lote["alto"]) == V.FORMATOS["previa"]["tam"]
    # En la previa, con las suyas: más que las 32 del 4K.
    assert b.lote["motor"] == "BLENDER_EEVEE" and b.lote["ajustes"] == {**AJUSTES_MOTOR["BLENDER_EEVEE"], "muestras": 64}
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


def test_las_mallas_de_la_practica_van_con_pocos_procesos(practica, blenders, monkeypatch):
    """Cada proceso lleva la pieza entera del motor: con todos los núcleos, el 4K del as de guía se quedó sin memoria."""
    monkeypatch.delenv("NUDOS_PROCESOS", raising=False)
    import concurrent.futures as cf
    pedidos, real = [], cf.ProcessPoolExecutor
    monkeypatch.setattr(cf, "ProcessPoolExecutor", lambda n, **k: pedidos.append(n) or real(n, **k))
    modelo, mo, rr = practica(A.TANDA + 2)
    blenders(lambda b, k, t: True)
    A._dibujar_practica(modelo, mo, rr, set(rr), lambda *_: None)
    assert pedidos == [min(A.PROCESOS_PRACTICA, V._procesos())] and A.PROCESOS_PRACTICA <= 2


def test_blender_nunca_lee_una_tanda_a_medias(tmp_path, monkeypatch):
    """La tanda aparece entera: se escribe con otro nombre y se renombra."""
    ruta, escritos = tmp_path / "00000.json", []
    for n in ("write_text", "write_bytes"):
        original = getattr(Path, n)
        monkeypatch.setattr(Path, n, lambda p, *a, _f=original, **k: escritos.append(p) or _f(p, *a, **k))
    c = SimpleNamespace(practica=4, camara={"pos": [1, 2, 3], "target": [0, 0, 0], "fov": 30})
    A._dar_tanda([(tmp_path / "p-1.tif", c), (tmp_path / "p-2.tif", c)], [{"k": 4, "cuerdas": []}], ruta)
    assert escritos and ruta not in escritos and [p.name for p in tmp_path.iterdir()] == ["00000.json"]
    assert [Path(t["salida"]).name for t in json.loads(ruta.read_text(encoding="utf-8"))] == ["p-1.tmp.tif", "p-2.tmp.tif"]


def test_si_una_malla_falla_se_corta_y_dice_por_que(practica, blenders, monkeypatch):
    modelo, mo, rr = practica(20)
    mo.practica["juntas"] = [{**J, "matriz": J["matriz"][:3]} for J in mo.practica["juntas"]]   # el cuadro 3 no está
    todos = blenders()
    with pytest.raises(V.VideoError, match="no se pudo preparar"):
        A._dibujar_practica(modelo, mo, rr, set(rr), lambda *_: None)
    assert all(b.matado for b in todos.abiertos) and not any(r.exists() for r in rr)


def test_cada_proceso_prepara_con_la_aplicacion_y_el_lugar_del_nudo(practica, blenders, monkeypatch):
    from concurrent.futures import Future
    dados = []

    class Grupo:
        def __init__(self, n, mp_context=None, initializer=None, initargs=()):
            dados.append((n, initargs))
            initializer(*initargs)

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def submit(self, f, *a):
            fut = Future()
            fut.set_result(f(*a))
            return fut
    monkeypatch.setattr("concurrent.futures.ProcessPoolExecutor", Grupo)
    monkeypatch.setattr(A, "_AP", None)
    monkeypatch.setattr(A, "_LUGAR", None)
    modelo, mo, rr = practica(5)
    blenders()
    A._dibujar_practica(modelo, mo, rr, set(rr), lambda *_: None)
    assert dados == [(2, (mo.practica, "cocina"))] and A._AP is mo.practica and A._LUGAR.clave == "cocina"


def test_si_no_falta_ninguno_no_se_prepara_nada(practica, blenders, monkeypatch):
    modelo, mo, rr = practica(4)
    todos = blenders()
    monkeypatch.setattr(U, "preparar", lambda *a, **k: pytest.fail("no falta nada"))
    A._dibujar_practica(modelo, mo, rr, set(), lambda *_: None)
    assert not todos.abiertos


# --------------------------------------------------------------------------
# B: varios Blender a la vez
# --------------------------------------------------------------------------
@pytest.fixture
def estudio(tmp_path, monkeypatch):
    """Los pendientes de un plano del estudio, con las mallas de verdad de una cuerda corta."""
    monkeypatch.setenv("NUDOS_PROCESOS", "2")
    x = np.linspace(0, 12, 61)
    cam = V.toma(np.column_stack([x, 0 * x, 0 * x]), 0.7, 0.0, 16 / 9)
    info = {"mesa": {}, "fondo": {}, "luz": {}, "ajustes": {}, "motor": "BLENDER_EEVEE", "aspecto": {}, "estilo": "real",
            "resaltado": "real-ambar"}
    (tmp_path / "sale").mkdir(exist_ok=True)

    def hacer(n: int):
        cuadros = [V.Cuadro(np.column_stack([x, 0.02 * i * np.sin(x / 2), 0 * x]), 1, "pasar", None, camara=cam) for i in range(n)]
        return [(tmp_path / "sale" / f"r-{i:04d}.tif", c, cuadros, i, 40.0 + i) for i, c in enumerate(cuadros)]

    def correr(pend, cuantos, aviso=lambda *_: None):
        A.blender(pend, info, (64, 36), 60, 8, 0.2, True, [], aviso, "prueba", cuantos)
    return hacer, correr


def guarda_mallas(donde: Path):
    """Un Blender de mentira que guarda la malla de cada cuadro, por el nombre del cuadro."""
    donde.mkdir()

    def hace(b, k, t):
        shutil.copy(t["cuerdas"][0]["malla"], donde / (Path(t["salida"]).name[:6] + ".npz"))
        return True
    return hace


def test_dos_blender_dan_los_mismos_cuadros_con_las_mismas_mallas(estudio, blenders, tmp_path):
    hacer, correr = estudio
    n = 2 * A.TANDA + 7
    pend = hacer(n)
    uno = blenders(guarda_mallas(tmp_path / "uno"))
    correr(pend, 1)
    salidas = {t["salida"]: t for t in uno.abiertos[0].trabajos}
    for p in pend:
        assert p[0].exists()
        p[0].unlink()
    dos = blenders(guarda_mallas(tmp_path / "dos"), 0.002)
    correr(pend, 2)
    assert len(uno.abiertos) == 1 and len(dos.abiertos) == 2 and all(p[0].exists() for p in pend)
    # Entre los dos, cada cuadro una vez, con la misma cámara, el mismo foco y la misma malla, bit a bit.
    hechos = [t for b in dos.abiertos for t in b.trabajos]
    assert sorted(t["salida"] for t in hechos) == sorted(salidas)
    for t in hechos:
        u = salidas[t["salida"]]
        assert (t["camara"], t["foco"], t["cuerpos"]) == (u["camara"], u["foco"], u["cuerpos"])
    for f in (tmp_path / "uno").iterdir():
        assert iguales(f, tmp_path / "dos" / f.name)
    # Por tandas: el primero lleva la primera y la tercera.
    nombres = [[int(Path(t["salida"]).name[2:6]) for t in b.trabajos] for b in dos.abiertos]
    assert nombres[0] == [*range(A.TANDA), *range(2 * A.TANDA, n)] and nombres[1] == [*range(A.TANDA, 2 * A.TANDA)]


def test_el_reparto_no_pierde_ni_repite_y_va_al_mismo_paso():
    for n in (1, 15, 16, 17, 100):
        for k in (1, 2, 3):
            partes = A._repartir(list(range(n)), k)
            assert sorted(x for p in partes for x in p) == list(range(n)) and all(partes) and len(partes) <= k
            assert all(p == sorted(p) for p in partes)
            assert max(map(len, partes)) - min(map(len, partes)) <= A.TANDA


@pytest.mark.parametrize("cuantos, cae", [(2, 0), (2, 1), (1, 0)])
def test_si_un_blender_se_cae_lo_que_le_faltaba_se_vuelve_a_dibujar(estudio, blenders, cuantos, cae):
    hacer, correr = estudio
    pend, avisos, quien = hacer(40), [], {}

    def hace(b, k, t):
        # Se cae en su quinto cuadro y deja uno a medias, con el otro nombre.
        if b.n == cae and k == 4:
            Path(t["salida"]).write_bytes(b"a medias")
            return False
        assert t["salida"] not in quien
        quien[t["salida"]] = b.n
        return True
    todos = blenders(hace, 0.002)
    correr(pend, cuantos, avisos.append)
    assert all(p[0].read_bytes() == str(A._escribe(p[0])).encode() for p in pend)
    assert len(todos.abiertos) == cuantos + 1 and len(quien) == 40
    (aviso,) = [a for a in avisos if "se cayó" in a]
    suyos = len(A._repartir(pend, cuantos)[cae])
    assert f"los {suyos - 4} cuadros" in aviso and len(todos.abiertos[-1].trabajos) == suyos - 4
    # El otro siguió con los suyos.
    if cuantos == 2:
        assert len(todos.abiertos[1 - cae].trabajos) == 40 - suyos


def test_si_se_vuelve_a_caer_se_sabe_y_no_queda_un_cuadro_que_parezca_entero(estudio, blenders):
    hacer, correr = estudio
    pend = hacer(40)

    def hace(b, k, t):
        if k == 2 and b.n in (1, 2):
            Path(t["salida"]).write_bytes(b"a medias")
            return False
        return True
    todos = blenders(hace)
    with pytest.raises(BlenderError, match="no pudo dibujar prueba"):
        correr(pend, 2)
    assert len(todos.abiertos) == 3
    hay = {p[0] for p in pend if p[0].exists()}
    assert len(hay) == len(A._repartir(pend, 2)[0]) + 2 + 2
    assert all(r.read_bytes() != b"a medias" for r in hay)


def test_si_no_dibuja_ninguno_no_se_insiste(estudio, blenders):
    hacer, correr = estudio
    todos = blenders(lambda *_: False)
    with pytest.raises(BlenderError):
        correr(hacer(40), 2)
    assert len(todos.abiertos) == 2


def test_las_mallas_del_estudio_tambien_tienen_tope(estudio, blenders, monkeypatch):
    monkeypatch.setattr(V, "ADELANTE", 5)
    hacer, correr = estudio
    hay = []

    def cuenta(b, k, t):
        time.sleep(0.03)
        hay.append(len(list(Path(t["cuerdas"][0]["malla"]).parent.glob("b*.npz"))))
        return True
    blenders(cuenta)
    correr(hacer(40), 1)
    assert len(hay) == 40 and max(hay) <= 5


def test_si_una_malla_falla_se_cortan_los_dos(estudio, blenders):
    hacer, correr = estudio
    pend = hacer(40)
    pend[20] = (*pend[20][:1], V.Cuadro(np.full((61, 3), np.nan), 1, "pasar", (3.0,), camara=pend[0][1].camara), *pend[20][2:])
    todos = blenders(tarda=0.01)
    with pytest.raises(V.VideoError, match="no se pudo preparar"):
        correr(pend, 2)
    assert len(todos.abiertos) == 2 and all(b.matado or b.codigo == 0 for b in todos.abiertos)


def test_la_practica_tambien_va_con_dos(practica, blenders, monkeypatch, tmp_path):
    monkeypatch.setenv("NUDOS_BLENDERS", "2")
    modelo, mo, rr = practica(3 * A.TANDA)
    todos = blenders()
    A._dibujar_practica(modelo, mo, rr, set(rr), lambda *_: None)
    assert [len(b.trabajos) for b in todos.abiertos] == [2 * A.TANDA, A.TANDA] and all(r.exists() for r in rr)
    # Cada uno en su carpeta: la calibración de la tierra escribe un cuadro en la de su lote.
    assert len({b.lote["salida"] for b in todos.abiertos}) == 2


@pytest.mark.parametrize("formato", ("horizontal", "vertical"))
def test_en_el_4k_y_el_reel_la_practica_cambia_de_blender_y_sigue_por_los_que_faltan(practica, blenders, monkeypatch, formato):
    """La memoria de Blender crece mientras dibuja «En la práctica»: cada uno hace CADA_BLENDER cuadros, como mucho, y el
    siguiente se abre cuando ese ya se cerró. Entre todos, los mismos cuadros, en orden, con lo mismo y una sola vez."""
    monkeypatch.setattr(A, "CADA_BLENDER", 10)
    modelo, mo, rr = practica(33)
    mo.formato, hechos, marcas = formato, [], []

    def mira(b, k, t):
        assert all(x.codigo is not None for x in todos.abiertos[:b.n]) and len(todos.abiertos) == b.n + 1
        hechos.append((int(Path(t["salida"]).name[2:6]), t["k"], t["camara"]["pos"][0]))
        return True
    monkeypatch.setattr(A.AV, "marcar", lambda aviso, que, **d: marcas.append(que) or que == "cuadro")
    todos = blenders(mira)
    ya = {rr[0], rr[7], rr[20]}               # estos ya estaban: no se dibujan
    A._dibujar_practica(modelo, mo, rr, set(rr) - ya, lambda *_: None)
    assert hechos == [(i, c.practica, float(i)) for i, c in enumerate(mo.cuadros) if rr[i] not in ya]
    assert [len(b.trabajos) for b in todos.abiertos] == [10, 10, 10]
    lotes = [{k: v for k, v in b.lote.items() if k not in ("salida", "lugares")} for b in todos.abiertos]
    assert lotes[0] == lotes[1] == lotes[2] and len({b.lote["salida"] for b in todos.abiertos}) == 3
    # Para el avance sigue siendo un solo tramo del trabajo.
    assert (marcas.count("seccion"), marcas.count("cuadro"), marcas.count("seccion_lista")) == (1, 30, 1)
    assert not (V.carpeta_cuadros("eslinga-de-andamio") / f"practica-{formato}").exists()


def test_si_se_cae_despues_de_cambiar_de_blender_sigue_por_los_de_su_trozo(practica, blenders, monkeypatch):
    monkeypatch.setattr(A, "CADA_BLENDER", 10)
    modelo, mo, rr = practica(20)
    mo.formato = "horizontal"
    todos = blenders(lambda b, k, t: not (b.n == 1 and k == 4))
    A._dibujar_practica(modelo, mo, rr, set(rr), lambda *_: None)
    assert [len(b.trabajos) for b in todos.abiertos] == [10, 4, 6] and all(r.read_bytes() for r in rr)


def test_en_la_previa_la_practica_tambien_cambia_de_blender(practica, blenders, monkeypatch):
    """Con partes más chicas que las del 4K, uno después de otro, y los mismos cuadros una sola vez."""
    assert A.CADA_BLENDER_PREVIA < A.CADA_BLENDER
    monkeypatch.setattr(A, "CADA_BLENDER_PREVIA", 11)
    modelo, mo, rr = practica(33)
    hechos = []

    def mira(b, k, t):
        assert all(x.codigo is not None for x in todos.abiertos[:b.n])
        hechos.append(int(Path(t["salida"]).name[2:6]))
        return True
    todos = blenders(mira)
    A._dibujar_practica(modelo, mo, rr, set(rr), lambda *_: None)
    assert [len(b.trabajos) for b in todos.abiertos] == [11, 11, 11] and hechos == list(range(33))


def test_los_trozos_van_seguidos_y_parejos():
    for n in (1, 899, 900, 901, 2666):
        T = A._trozos(list(range(n)), 900)
        assert [x for t in T for x in t] == list(range(n)) and len(T) == -(-n // 900)
        assert max(map(len, T)) <= 900 and max(map(len, T)) - min(map(len, T)) <= 1
    assert A._trozos([1, 2, 3], None) == [[1, 2, 3]] and A._trozos([], None) == [[]]


def test_cuantos_blender(monkeypatch):
    monkeypatch.delenv("NUDOS_BLENDERS", raising=False)
    libre = {"mb": 2 * max(A.MEMORIA, A.MEMORIA_GRANDE)}
    monkeypatch.setattr(A, "_memoria_libre", lambda: libre["mb"])
    k4, previa, reel = (V.FORMATOS[f]["tam"] for f in ("horizontal", "previa", "vertical"))
    # Dos en el estudio y la mesa, también en 4K (mejora 34, 3 dic). En «En la práctica», siempre uno, aunque la tarjeta
    # esté libre.
    assert [A.cuantos_blender(p, t, 500) for p in (True, False) for t in (k4, previa, reel)] == [1, 1, 1, 2, 2, 2]
    # Con pocos cuadros, uno.
    assert A.cuantos_blender(False, previa, A.MINIMO_DOS - 1) == 1 and A.cuantos_blender(False, previa, A.MINIMO_DOS) == 2
    assert A.cuantos_blender(False, k4, A.MINIMO_DOS - 1) == 1 and A.cuantos_blender(False, k4, A.MINIMO_DOS) == 2
    # Y si no caben en la tarjeta, también: cada uno pide lo suyo, según el tamaño del cuadro.
    for tam, pide in ((previa, A.MEMORIA), (k4, A.MEMORIA_GRANDE), (reel, A.MEMORIA_GRANDE)):
        libre["mb"] = 2 * pide
        assert A.cuantos_blender(False, tam, 500) == 2
        libre["mb"] -= 1
        assert A.cuantos_blender(False, tam, 500) == 1
    # El 4K pide más que la previa: con lo justo para dos de la previa, en 4K va uno.
    assert A.MEMORIA_GRANDE > A.MEMORIA
    libre["mb"] = 2 * A.MEMORIA
    assert A.cuantos_blender(False, previa, 500) == 2 and A.cuantos_blender(False, k4, 500) == 1
    monkeypatch.setenv("NUDOS_BLENDERS", "1")
    libre["mb"] = 2 * max(A.MEMORIA, A.MEMORIA_GRANDE)
    assert A.cuantos_blender(False, previa, 500) == 1
    monkeypatch.setenv("NUDOS_BLENDERS", "3")
    assert A.cuantos_blender(False, k4, 5) == 3
    for malo in ("0", "dos", "-1"):
        monkeypatch.setenv("NUDOS_BLENDERS", malo)
        with pytest.raises(A.ArmadoError, match="NUDOS_BLENDERS"):
            A.cuantos_blender(True, k4, 500)


def test_la_memoria_libre_de_la_tarjeta(monkeypatch):
    monkeypatch.setattr(A.subprocess, "run", lambda *a, **k: SimpleNamespace(stdout="10950\n"))
    assert A._memoria_libre() == 10950

    def sin(*a, **k):
        raise FileNotFoundError
    for f in (sin, lambda *a, **k: SimpleNamespace(stdout=""), lambda *a, **k: SimpleNamespace(stdout="[N/A]")):
        monkeypatch.setattr(A.subprocess, "run", f)
        assert A._memoria_libre() == 0


def test_cada_escena_pide_los_suyos(monkeypatch):
    """`_dibujar_lo_que_falta`: los cuadros quietos, con uno; los que se mueven, con los que diga `cuantos_blender`."""
    pedidos, dados = [], []
    monkeypatch.setattr(A, "cuantos_blender", lambda *a: pedidos.append(a) or 2)
    monkeypatch.setattr(A, "blender", lambda pend, info, tam, *a, **k: dados.append((len(pend), tam, a[7:])))
    monkeypatch.setattr(A, "_dibujar_practica", lambda *a: None)
    monkeypatch.setattr("nudos.aspecto.focos", lambda lista, fps: [1.0] * len(lista))
    c = V.Cuadro(np.zeros((4, 3)), 1, "pausa", None, camara={})
    q = SimpleNamespace(escena="estudio", X=c.X, resaltado=None, camara={}, visible=None, mallas=None)
    plano = SimpleNamespace(tipo="pasos", escena="estudio", capitulo="pasos", desde=0, hasta=3, utileria=None, cuerpos=False)
    mo = SimpleNamespace(formato="previa", planos=[plano], cuadros=[c] * 3, h=0.2)
    rr = [Path(f"{i}.tif") for i in range(3)]
    A._dibujar_lo_que_falta(SimpleNamespace(spec=SimpleNamespace(slug="x", plantilla=None)), mo, [], rr,
                            {"q": {"ruta": Path("q.tif"), "escala": 1.1, "quieto": q, "foco": 1.0}}, {"estudio": {}},
                            {*rr, Path("q.tif")}, lambda *_: None, {"error": None})
    assert pedidos == [(False, (960, 540), 3)] and [d[0] for d in dados] == [1, 3]
    assert len(dados[0][2]) == 0 and dados[1][2] == (2,)


def _un_dibujo(monkeypatch, estado, tamanos=(("apertura", 3), ("pasos", 9), ("cierre", 4))):
    """Lo que dibuja `_dibujar_lo_que_falta`, en orden, con un lote por capítulo y «En la práctica» antes del cierre."""
    pasa, planos, n = [], [], 0
    monkeypatch.setattr(A, "ESPERA", 0.01)
    monkeypatch.setattr(A, "blender", lambda pend, *a, **k: pasa.append((pend[0][0].stem.split("-")[0], len(pend))))
    monkeypatch.setattr(A, "_dibujar_practica", lambda *a: pasa.append("practica"))
    monkeypatch.setattr("nudos.aspecto.focos", lambda lista, fps: [1.0] * len(lista))
    c, rr = V.Cuadro(np.zeros((4, 3)), 1, "pausa", None, camara={}), []
    for k, (cap, cuantos) in enumerate([*tamanos[:-1], ("practica", 2), *tamanos[-1:]]):
        planos.append(SimpleNamespace(tipo="practica" if cap == "practica" else "pasos", escena="estudio" if k % 2 else "campamento",
                                      capitulo=cap, desde=n, hasta=n + cuantos, utileria=None, cuerpos=False))
        rr, n = rr + [Path(f"{cap}-{i}.tif") for i in range(cuantos)], n + cuantos
    monkeypatch.setattr(A, "_nombres", lambda p: (p.capitulo,))
    monkeypatch.setattr(A, "_cielo", lambda *a: None)
    mo = SimpleNamespace(formato="horizontal", planos=planos, cuadros=[c] * n, h=0.2)
    A._dibujar_lo_que_falta(SimpleNamespace(spec=SimpleNamespace(slug="x", plantilla=None)), mo, [], rr, {},
                            {"estudio": {}, "campamento": {}}, set(rr), lambda *_: None, estado)
    return pasa


def test_en_4k_la_practica_va_antes_que_lo_mas_largo(monkeypatch):
    """La que más memoria pide va sin el x264, que empieza al terminar ella y codifica mientras se dibuja el lote más largo."""
    e = {"error": None, "tarjetas": threading.Event(), "practica": threading.Event()}
    e["tarjetas"].set()
    assert _un_dibujo(monkeypatch, e) == [("apertura", 3), ("cierre", 4), "practica", ("pasos", 9)] and e["practica"].is_set()
    # En la previa, o sin nada de ella por dibujar (`armar` ya la da por hecha), como siempre.
    assert _un_dibujo(monkeypatch, e) == [("apertura", 3), ("pasos", 9), ("cierre", 4), "practica"]


def test_la_practica_espera_a_las_tarjetas_y_se_corta_si_fallan(monkeypatch):
    e = {"error": None, "tarjetas": threading.Event(), "practica": threading.Event()}
    vistas = []
    threading.Timer(0.3, lambda: vistas.append(1) or e["tarjetas"].set()).start()
    pasa = _un_dibujo(monkeypatch, e)
    assert vistas and pasa[2:] == ["practica", ("pasos", 9)]
    e = {"error": None, "tarjetas": threading.Event(), "practica": threading.Event()}
    threading.Timer(0.3, lambda: e.update(error=RuntimeError("sin Edge"))).start()
    assert _un_dibujo(monkeypatch, e) == [("apertura", 3), ("cierre", 4)]


# --------------------------------------------------------------------------
# C: la tarjeta no espera ni a Edge ni a x264
# --------------------------------------------------------------------------
con_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="necesita ffmpeg")


def codigo(archivo: Path) -> str:
    """La huella de lo que hay adentro de un mp4, sin el envase."""
    import subprocess
    return subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(archivo), "-c", "copy", "-f", "md5", "-"],
                          capture_output=True, text=True, check=True).stdout


@pytest.fixture
def video(tmp_path, monkeypatch):
    """Un video de mentira de 64 × 36 con sus cuadros, sus tarjetas y sus tramos de 10 cuadros; `pasa` es lo que fue pasando."""
    pasa = []
    n = 34
    monkeypatch.setitem(V.FORMATOS, "horizontal", {**V.FORMATOS["previa"]})
    for f in ("previa", "horizontal"):
        monkeypatch.setitem(V.FORMATOS, f, {**V.FORMATOS[f], "tam": (64, 36)})
    monkeypatch.setattr(A, "TRAMO", 10 / 30)
    monkeypatch.setattr(A, "ESPERA", 0.01)
    monkeypatch.setenv("NUDOS_PROCESOS", "2")
    monkeypatch.setenv("NUDOS_COLOR", "no")
    rr = [tmp_path / "c" / f"r-{i // 2:03d}.tif" for i in range(n)]     # cada cuadro se usa dos veces
    zoom = [1.0] * n
    monkeypatch.setattr(A, "_carpetas", lambda s, f: (tmp_path / "c", tmp_path / "c" / "t", tmp_path / "c" / "v"))
    monkeypatch.setattr(A, "rutas", lambda *a: (rr, {}, {}))
    monkeypatch.setattr("nudos.tarjetas.huella_video", lambda *a: "h")

    def tarjetas(*a, **k):
        pasa.append("tarjetas")
        (tmp_path / "c" / "t" / "indice.json").write_text(json.dumps({"huella": "h", "cuadros": {str(i): None for i in range(n)}}))
        return {i: None for i in range(n)}
    monkeypatch.setattr("nudos.tarjetas.dibujar_video", tarjetas)

    def dibujar(modelo, mo, mallas, rr_, quietos, escenas, falta, aviso, estado, cada=lambda r: None):
        from PIL import Image
        pasa.append("dibuja")
        azar = np.random.default_rng(5)
        for r in dict.fromkeys(rr_):
            im = Image.fromarray(azar.integers(0, 255, (36, 64, 3), np.uint8))
            if r in falta:
                im.save(A._escribe(r))
                A._escribe(r).replace(r)
                cada(r)
        pasa.append("dibujado")
    monkeypatch.setattr(A, "_dibujar_lo_que_falta", dibujar)
    modelo = SimpleNamespace(spec=SimpleNamespace(slug="x"))

    def armar(formato="previa", aviso=lambda *_: None, planos=()):
        mo = SimpleNamespace(formato=formato, cuadros=[SimpleNamespace(zoom=z, quieto=None) for z in zoom], duracion=n / 30,
                             tarjetas=[], planos=list(planos))
        return A.armar(modelo, mo, tmp_path / "sale" / "x.mp4", [], aviso=aviso)
    return SimpleNamespace(armar=armar, pasa=pasa, rr=rr, n=n, base=tmp_path, dibujar=dibujar, zoom=zoom)


@con_ffmpeg
def test_el_video_es_el_mismo_que_uniendo_los_tramos(video, tmp_path):
    import subprocess
    video.armar()
    tramos = sorted((tmp_path / "c" / "v").glob("t*.mkv"))
    assert len(tramos) == 4 and not (tmp_path / "sale" / "x.tmp.mp4").exists()
    (tmp_path / "lista.txt").write_text("".join(f"file '{r.as_posix()}'\n" for r in tramos), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp_path / "lista.txt"), "-an",
                    "-pix_fmt", "yuv420p", *V._codificar("previa"), *V.COLOR, "-r", "30", "-movflags", "+faststart",
                    str(tmp_path / "antes.mp4")], check=True)
    x = tmp_path / "sale" / "x.mp4"
    assert codigo(x) == codigo(tmp_path / "antes.mp4") and V.cuadros_del_video(x) == video.n
    for campo in ("color_range", "color_space", "pix_fmt", "r_frame_rate", "time_base"):
        pide = lambda f: subprocess.run(["ffprobe", "-v", "error", "-show_entries", f"stream={campo}", str(f)],   # noqa: E731
                                        capture_output=True, text=True).stdout
        assert pide(x) == pide(tmp_path / "antes.mp4"), campo
    # Ya armado: no se vuelve a codificar ni a dibujar nada, y no se abre Edge.
    antes = x.stat().st_mtime_ns
    inf = video.armar()
    assert x.stat().st_mtime_ns == antes and inf["tramos"] == 4 and video.pasa.count("tarjetas") == video.pasa.count("dibuja") == 1


@con_ffmpeg
def test_blender_no_espera_a_las_tarjetas(video, monkeypatch):
    """Sin nada hecho, Blender empieza con Edge todavía dibujando: las tarjetas esperan a un cuadro ya dibujado."""
    empezo, original = threading.Event(), __import__("nudos.tarjetas", fromlist=["x"]).dibujar_video

    def lentas(*a, **k):
        assert empezo.wait(20), "Blender está esperando a las tarjetas"
        return original(*a, **k)
    monkeypatch.setattr("nudos.tarjetas.dibujar_video", lentas)
    monkeypatch.setattr(A, "_dibujar_lo_que_falta", partial(video.dibujar, cada=lambda r: empezo.set()))
    inf = video.armar()
    assert inf["tramos_hechos"] == 0 and (video.base / "sale" / "x.mp4").exists()


@con_ffmpeg
def test_en_4k_con_tramos_hechos_las_tarjetas_van_antes(video, monkeypatch):
    """Sus cuadros ya se borraron: sin las tarjetas no se sabe cuáles sirven, y se volverían a dibujar."""
    (video.base / "c" / "v").mkdir(parents=True)
    (video.base / "c" / "v" / "t0000-otro.mkv").write_bytes(b"x")
    rapidas = __import__("nudos.tarjetas", fromlist=["x"]).dibujar_video
    monkeypatch.setattr("nudos.tarjetas.dibujar_video", lambda *a, **k: time.sleep(0.4) or rapidas(*a, **k))
    video.armar("horizontal")
    assert video.pasa[:2] == ["tarjetas", "dibuja"]


@con_ffmpeg
def test_en_4k_se_borra_lo_mismo_y_al_mismo_tiempo(video, monkeypatch):
    """Los cuadros de un tramo armado se borran mientras se dibujan los demás, y al final, la carpeta entera; en la previa, nada."""
    vistos = []

    def cada(r):
        time.sleep(0.15)
        vistos.append(sum(x.exists() for x in dict.fromkeys(video.rr)))
    monkeypatch.setattr(A, "_dibujar_lo_que_falta", partial(video.dibujar, cada=cada))
    video.armar("horizontal")
    assert max(vistos) < 17 and not (video.base / "c").exists() and (video.base / "sale" / "x.mp4").exists()
    video.armar("previa")
    assert all(r.exists() for r in video.rr) and len(list((video.base / "c" / "v").glob("t*.mkv"))) == 4


@con_ffmpeg
def test_x264_codifica_mientras_se_dibuja(video, monkeypatch):
    """Cuando se dibuja el último cuadro, los primeros tramos ya pasaron por x264."""
    leidos, original = [], A.subprocess.Popen

    class Mira(original):
        def __init__(self, orden, **k):
            if "-nostdin" in orden and orden[-1] == "-":
                leidos.append(Path(orden[orden.index("-i") + 1]).name[:5])
            super().__init__(orden, **k)

    def cada(r):
        if r == video.rr[-1]:
            t0 = time.time()
            while len(leidos) < 2 and time.time() - t0 < 30:
                time.sleep(0.02)
            video.pasa.append(list(leidos))
    monkeypatch.setattr(A.subprocess, "Popen", Mira)
    monkeypatch.setattr(A, "_dibujar_lo_que_falta", partial(video.dibujar, cada=cada))
    video.armar()
    antes = next(x for x in video.pasa if isinstance(x, list))
    assert antes[:2] == ["t0000", "t0001"] and leidos == ["t0000", "t0001", "t0002", "t0003"]


@con_ffmpeg
@pytest.mark.parametrize("formato", ["horizontal", "previa"])
def test_x264_no_esta_abierto_mientras_se_dibuja_la_practica(video, monkeypatch, formato):
    """En el 4K, el del video se abre cuando ella termina, y los tramos se arman en cuanto están, aunque no sea en orden: los
    cuadros del final no se quedan en el disco. En la previa, como siempre. El video, el mismo de los dos modos."""
    abiertos, vistos, original = [], {}, A.subprocess.Popen

    class Mira(original):
        def __init__(self, orden, **k):
            if orden[-1].endswith(".tmp.mp4"):
                abiertos.append(orden)
            super().__init__(orden, **k)

    def alreves(modelo, mo, mallas, rr, quietos, escenas, falta, aviso, estado):
        """Primero el último tramo y «En la práctica» (los cuadros 20 a 29), y después lo demás."""
        def unos(desde, hasta):
            video.dibujar(modelo, mo, mallas, rr, quietos, escenas, falta & set(rr[desde:hasta]), aviso, estado)
        unos(20, video.n)
        t0 = time.time()
        while time.time() - t0 < 20 and not (len(list((video.base / "c" / "v").glob("t*.mkv"))) == 2 and
                                             (abiertos or formato == "horizontal" and not any(r.exists() for r in video.rr[20:]))):
            time.sleep(0.02)
        time.sleep(0.2)
        vistos.update(abiertos=len(abiertos), tramos=sorted(r.name[:5] for r in (video.base / "c" / "v").glob("t*.mkv")),
                      quedan=any(r.exists() for r in video.rr[20:]))
        estado["practica"].set()
        unos(0, 20)
    monkeypatch.setattr(A.subprocess, "Popen", Mira)
    monkeypatch.setattr(A, "_dibujar_lo_que_falta", alreves)
    video.armar(formato, planos=[SimpleNamespace(tipo="practica", desde=20, hasta=30)])
    assert vistos == {"abiertos": int(formato == "previa"), "tramos": ["t0002", "t0003"], "quedan": formato == "previa"}
    x = video.base / "sale" / "x.mp4"
    sello, de_este = json.loads(x.with_suffix(".imagen.json").read_text(encoding="utf-8")), codigo(x)
    assert len(abiertos) == 1 and V.cuadros_del_video(x) == video.n
    # Sin «En la práctica», en el orden de siempre: el mismo video y el mismo sello.
    x.unlink()
    shutil.rmtree(video.base / "c", ignore_errors=True)
    monkeypatch.setattr(A, "_dibujar_lo_que_falta", video.dibujar)
    video.armar(formato)
    otro = json.loads(x.with_suffix(".imagen.json").read_text(encoding="utf-8"))
    assert codigo(x) == de_este and {**otro, "fecha": 0} == {**sello, "fecha": 0}


@con_ffmpeg
def test_si_falla_la_practica_no_se_queda_esperando_el_x264(video, monkeypatch):
    def mal(*a, **k):
        raise ValueError("se cortó")
    antes = set(threading.enumerate())
    monkeypatch.setattr(A, "_dibujar_lo_que_falta", mal)
    with pytest.raises(ValueError):
        video.armar("horizontal", planos=[SimpleNamespace(tipo="practica", desde=20, hasta=30)])
    assert not [h for h in threading.enumerate() if h not in antes and "armar" in h.name]


@con_ffmpeg
def test_si_se_corta_el_dibujo_no_queda_un_video_a_medias(video, monkeypatch):
    abiertos, original = [], A.subprocess.Popen

    class Guarda(original):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            abiertos.append(self)

    class Corte(Exception):
        pass

    def cada(r):
        if r == video.rr[24]:
            raise Corte
    monkeypatch.setattr(A.subprocess, "Popen", Guarda)
    monkeypatch.setattr(A, "_dibujar_lo_que_falta", partial(video.dibujar, cada=cada))
    with pytest.raises(Corte):
        video.armar()
    assert not list((video.base / "sale").glob("*")) if (video.base / "sale").exists() else True
    assert all(p.poll() is not None for p in abiertos if "-nostdin" in p.args or "rawvideo" in p.args and p.args[-1].endswith(".tmp.mp4"))
    # Al volver a correrla, sale entero.
    monkeypatch.setattr(A, "_dibujar_lo_que_falta", video.dibujar)
    video.armar()
    assert V.cuadros_del_video(video.base / "sale" / "x.mp4") == video.n


@con_ffmpeg
def test_sin_el_indice_de_las_tarjetas_no_se_rehace_un_tramo_hecho(video, monkeypatch):
    video.armar()
    tramos = {r: r.stat().st_mtime_ns for r in (video.base / "c" / "v").glob("t*.mkv")}
    (video.base / "c" / "t" / "indice.json").unlink()
    (video.base / "sale" / "x.mp4").unlink()       # con el video hecho, ni se miran los tramos
    inf = video.armar()
    assert inf["tramos_hechos"] == 4 and {r: r.stat().st_mtime_ns for r in (video.base / "c" / "v").glob("t*.mkv")} == tramos


@con_ffmpeg
@pytest.mark.parametrize("formato", ["horizontal", "previa"])
def test_un_video_al_dia_no_se_vuelve_a_dibujar(video, formato):
    """En 4K y en el reel, las tarjetas se borran al terminar, y para llegar a «ya está armado» se volvía a dibujar todo (el
    as de guía en 4K, unas 5 h, el 3 dic). Lo que entra va en el sello, y se mira antes de dibujar."""
    video.armar(formato)
    x = video.base / "sale" / "x.mp4"
    sello, antes = x.with_suffix(".imagen.json").read_text(encoding="utf-8"), x.stat().st_mtime_ns
    if formato == "horizontal":      # lo que dejó una corrida cortada
        (video.base / "c" / "v").mkdir(parents=True)
        (video.base / "c" / "v" / "t0000-otro.mkv").write_bytes(b"x")
    video.pasa.clear()
    inf = video.armar(formato)
    assert video.pasa == [], "se abrió Edge o Blender"
    assert x.stat().st_mtime_ns == antes and x.with_suffix(".imagen.json").read_text(encoding="utf-8") == sello
    assert inf["imagen"] == json.loads(sello)["imagen"] and inf["tramos"] == 4
    # En 4K, la carpeta se borra como al terminar; en la previa, sus cuadros se guardan.
    assert (video.base / "c").exists() == (formato == "previa")


# Cada cosa que entra en el sello, cambiada sola: el video se vuelve a dibujar.
CAMBIOS = {
    "un cuadro": lambda v, mp: v.rr.__setitem__(5, v.rr[5].with_name("r-otro.tif")),
    "un zoom": lambda v, mp: v.zoom.__setitem__(7, 1.5),
    "las tarjetas": lambda v, mp: mp.setattr("nudos.tarjetas.huella_video", lambda *a: "otra"),
    "ARMADO": lambda v, mp: mp.setattr(A, "ARMADO", "otro"),
    "el color": lambda v, mp: mp.setattr("nudos.color.huella", lambda: "otro color"),
    # Con el CSS a la mitad, el vidrio no cambia.
    "el tamaño": lambda v, mp: mp.setitem(V.FORMATOS, "horizontal",
                                          {**V.FORMATOS["horizontal"], "tam": (32, 18), "css": (960, 540)}),
    # Con TRAMO a la mitad, los tramos no cambian.
    "los fps": lambda v, mp: (mp.setitem(V.FORMATOS, "horizontal", {**V.FORMATOS["horizontal"], "fps": 60}),
                              mp.setattr(A, "TRAMO", 10 / 60)),
    "los tramos": lambda v, mp: mp.setattr(A, "TRAMO", 20 / 30),
    "el vidrio": lambda v, mp: mp.setattr(A, "DESENFOQUE_VIDRIO", 11.0),
    "la saturación": lambda v, mp: mp.setattr(A, "SATURA_VIDRIO", 2.0),
    "x264": lambda v, mp: mp.setattr(V, "_codificar", lambda f: ["-c:v", "libx264", "-preset", "fast", "-crf", "20"]),
    "sin el video": lambda v, mp: (v.base / "sale" / "x.mp4").unlink(),
}


@con_ffmpeg
@pytest.mark.parametrize("cambio", list(CAMBIOS))
def test_si_cambia_lo_que_entra_se_vuelve_a_dibujar(video, monkeypatch, cambio):
    video.armar("horizontal")
    video.pasa.clear()
    CAMBIOS[cambio](video, monkeypatch)
    video.armar("horizontal")
    assert "tarjetas" in video.pasa and "dibuja" in video.pasa, f"{cambio}: no se volvió a dibujar"
    assert V.cuadros_del_video(video.base / "sale" / "x.mp4") == video.n


@con_ffmpeg
@pytest.mark.parametrize("igual", [True, False], ids=["la misma imagen", "otra imagen"])
def test_un_sello_de_antes_se_comprueba_solo_con_las_tarjetas(video, igual):
    """Como los de los pilotos (2 y 3 dic), sin lo que entra: no se dan por buenos a ciegas. Edge dibuja las tarjetas y con
    ellas se calcula el sello de la imagen, antes de Blender. Si es el guardado, el sello recibe lo que entra, con su fecha,
    y no se abre Blender (Gabriel, 3 dic: «Sí, que lo haga»); si no, se dibuja como hoy, con las tarjetas antes."""
    video.armar("horizontal")
    x, s = video.base / "sale" / "x.mp4", video.base / "sale" / "x.imagen.json"
    viejo = {**{k: v for k, v in json.loads(s.read_text(encoding="utf-8")).items() if k != "entrada"},
             "fecha": "2026-12-02T20:47:50"}
    if not igual:
        viejo["imagen"] = "0123456789abcdef"
    s.write_text(json.dumps(viejo), encoding="utf-8")
    antes = x.stat().st_mtime_ns
    video.pasa.clear()
    video.armar("horizontal")
    nuevo = json.loads(s.read_text(encoding="utf-8"))
    if igual:
        assert video.pasa == ["tarjetas"], "no se comprobó con las tarjetas, o se abrió Blender"
        assert x.stat().st_mtime_ns == antes and {k: v for k, v in nuevo.items() if k != "entrada"} == viejo
    else:
        assert video.pasa[:2] == ["tarjetas", "dibuja"], "se dio por bueno sin la misma imagen"
        assert x.stat().st_mtime_ns != antes and nuevo["imagen"] != viejo["imagen"] and nuevo["fecha"] != viejo["fecha"]
    assert nuevo["entrada"] and not (video.base / "c").exists()
    # La vez siguiente, ni Edge.
    video.pasa.clear()
    video.armar("horizontal")
    assert video.pasa == []


@con_ffmpeg
def test_con_otra_entrada_y_la_misma_imagen_se_sella_sin_codificar(video):
    """Si cambia cómo se calcula lo que entra y no la imagen: se dibuja como hoy, pero el video no se codifica otra vez, y
    el sello recibe la entrada de ahora, con su fecha. Si no, se dibujaría en cada corrida."""
    video.armar("horizontal")
    x, s = video.base / "sale" / "x.mp4", video.base / "sale" / "x.imagen.json"
    otro = {**json.loads(s.read_text(encoding="utf-8")), "entrada": "de otro código", "fecha": "2026-12-02T20:47:50"}
    s.write_text(json.dumps(otro), encoding="utf-8")
    antes = x.stat().st_mtime_ns
    video.pasa.clear()
    video.armar("horizontal")
    nuevo = json.loads(s.read_text(encoding="utf-8"))
    assert "dibuja" in video.pasa and x.stat().st_mtime_ns == antes
    assert nuevo["entrada"] != otro["entrada"], "el sello se quedó con la entrada de antes: se dibujaría en cada corrida"
    assert {k: v for k, v in nuevo.items() if k != "entrada"} == {k: v for k, v in otro.items() if k != "entrada"}
    video.pasa.clear()
    video.armar("horizontal")
    assert video.pasa == []


def test_x264_va_con_pocos_hilos_en_lo_que_se_publica():
    """En el 4K y en el reel, con HILOS_X264: con los de siempre comprometía 7,6 GB. Las previas siguen como estaban, así que su
    sello no cambia y ninguna se vuelve a codificar."""
    for f in ("horizontal", "vertical"):
        a = V._codificar(f)
        assert a[a.index("-threads") + 1] == str(V.HILOS_X264) == "8"
    for f in ("previa", "previa-vertical"):
        assert V._codificar(f) == ["-c:v", "libx264", "-preset", "medium", "-crf", "20"]


@con_ffmpeg
def test_si_se_corta_x264_deja_de_codificar_y_no_queda_nada(video):
    """Aunque ya estén todos los tramos, y también si el archivo de una corrida anterior quedó a medias."""
    video.armar()
    tramos, sale = sorted((video.base / "c" / "v").glob("t*.mkv")), video.base / "a.tmp.mp4"
    sale.write_bytes(b"a medias")
    assert A._codificar_video(tramos, "previa", (64, 36), 30, sale, lambda: True) is False and not sale.exists()
    assert A._codificar_video(tramos, "previa", (64, 36), 30, sale, lambda: False) is True and sale.exists()
    # Y un tramo que no se puede leer, tampoco.
    tramos[1].write_bytes(b"roto")
    with pytest.raises(A.ArmadoError, match="no pudo leer"):
        A._codificar_video(tramos, "previa", (64, 36), 30, sale, lambda: False)
    assert not sale.exists()


@con_ffmpeg
def test_si_se_corta_no_queda_nadie_armando(video, monkeypatch):
    """Al volver a correrla en el mismo proceso, escribirían los dos el mismo tramo."""
    antes, original = set(threading.enumerate()), A._codificar_tramo
    empezo = threading.Event()

    def lento(*a):
        empezo.set()
        time.sleep(0.5)
        return original(*a)

    def cada(r):
        if r == video.rr[-1]:
            assert empezo.wait(20)
            raise ValueError("se cortó")
    monkeypatch.setattr(A, "_codificar_tramo", lento)
    monkeypatch.setattr(A, "_dibujar_lo_que_falta", partial(video.dibujar, cada=cada))
    with pytest.raises(ValueError):
        video.armar()
    assert not [h for h in threading.enumerate() if h not in antes and "armar" in h.name]


@con_ffmpeg
@pytest.mark.parametrize("que", ["tarjetas", "x264"])
def test_si_falla_edge_o_x264_se_sabe(video, monkeypatch, que):
    if que == "tarjetas":
        def mal(*a, **k):
            raise RuntimeError("sin Edge")
        monkeypatch.setattr("nudos.tarjetas.dibujar_video", mal)
    else:
        monkeypatch.setattr(V, "_codificar", lambda f: ["-c:v", "no-existe"])
    with pytest.raises(A.ArmadoError, match="sin Edge" if que == "tarjetas" else "ffmpeg"):
        video.armar()
    assert not (video.base / "sale" / "x.mp4").exists() and not (video.base / "sale" / "x.tmp.mp4").exists()


# --------------------------------------------------------------------------
# Las etiquetas de color: bt709 en los tres campos, en todo lo que se codifica
# --------------------------------------------------------------------------
BT709 = {"color_range": "tv", "color_space": "bt709", "color_transfer": "bt709", "color_primaries": "bt709"}


def ffmpeg(*a) -> str:
    import subprocess
    return subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", *map(str, a)], capture_output=True, text=True, check=True).stdout


def etiquetas(f: Path) -> dict:
    import subprocess
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=" + ",".join(BT709), "-of", "json",
                        str(f)], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)["streams"][0]


def pixeles(f: Path) -> list:
    return [x for x in ffmpeg("-i", f, "-map", "0:v", "-f", "framemd5", "-").splitlines() if x[:1].isdigit()]


def sin_etiquetas(f: Path, *codec) -> Path:
    """Un video como los que ya estaban hechos: con la matriz y el rango, sin la curva ni los primarios."""
    ffmpeg("-f", "lavfi", "-i", "testsrc=s=64x36:r=30:d=0.5", "-f", "lavfi", "-i", "anoisesrc=d=0.5:r=48000", *codec, "-vf",
           "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", f)
    assert etiquetas(f) == {"color_range": "tv", "color_space": "bt709"}
    return f


@con_ffmpeg
def test_los_intermedios_llevan_las_etiquetas(video):
    video.armar("previa")
    tramos = sorted((video.base / "c" / "v").glob("t*.mkv"))
    assert len(tramos) == 4 and all(etiquetas(t) == BT709 for t in tramos)


@con_ffmpeg
@pytest.mark.parametrize("formato", sorted(V.FORMATOS))
def test_cada_video_lleva_las_etiquetas_tambien_con_intermedios_de_antes(tmp_path, formato):
    """Los que ya estaban en el disco no las traen, y no se rehacen: las pone el codificador. La pista se pega sin perderlas."""
    from nudos import audio
    tramos = [sin_etiquetas(tmp_path / f"t{k}.mkv", "-c:v", "ffv1", "-an") for k in range(2)]
    x = tmp_path / "x.mp4"
    assert A._codificar_video(tramos, formato, (64, 36), 30, x, lambda: False)
    assert etiquetas(x) == BT709 and b"colrnclx" + bytes([0, 1, 0, 1, 0, 1, 0]) in x.read_bytes()
    audio.pegar(x, np.zeros((audio.SR, 2)))
    assert etiquetas(x) == BT709


@con_ffmpeg
def test_la_copia_del_visor_lleva_las_etiquetas(tmp_path):
    """La de ahora y la de T18, también desde un 4K que no las trae."""
    origen = sin_etiquetas(tmp_path / "4k.mp4", "-c:v", "libx264", "-c:a", "aac")
    A.visor(origen, tmp_path / "visor.mp4", 0.0, 0.5, tope=2.0)
    V.visor(origen, tmp_path / "visor-t18.mp4")
    assert etiquetas(tmp_path / "visor.mp4") == etiquetas(tmp_path / "visor-t18.mp4") == BT709


@con_ffmpeg
def test_los_videos_de_pasos_llevan_las_etiquetas(tmp_path, monkeypatch):
    from PIL import Image
    monkeypatch.setenv("NUDOS_PROCESOS", "1")
    monkeypatch.setitem(V.FORMATOS, "previa", {**V.FORMATOS["previa"], "tam": (64, 36)})
    Image.new("RGB", (64, 36), (90, 60, 30)).save(tmp_path / "r.png")
    V.armar([V.Cuadro(np.zeros((4, 3)), 1, "pausa", None)] * 3, [tmp_path / "r.png"] * 3, {}, "previa", tmp_path / "x.mp4")
    assert etiquetas(tmp_path / "x.mp4") == BT709


@con_ffmpeg
def test_las_etiquetas_no_cambian_un_pixel(tmp_path, monkeypatch):
    """Con ellas y sin ellas, los mismos cuadros: en el intermedio y en el video."""
    crudo = tmp_path / "a.rgb"
    crudo.write_bytes(np.random.default_rng(4).integers(0, 255, (9, 36, 64, 3), np.uint8).tobytes())
    entra = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "64x36", "-r", "30", "-i", crudo]
    vf = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
    ffmpeg(*entra, "-vf", vf, "-c:v", "ffv1", tmp_path / "sin.mkv")
    ffmpeg(*entra, "-vf", f"{vf},{V.ETIQUETAS}", "-c:v", "ffv1", tmp_path / "con.mkv")
    assert len(pixeles(tmp_path / "con.mkv")) == 9 and pixeles(tmp_path / "con.mkv") == pixeles(tmp_path / "sin.mkv")
    A._codificar_video([tmp_path / "con.mkv"], "previa", (64, 36), 30, tmp_path / "con.mp4", lambda: False)
    monkeypatch.setattr(V, "ETIQUETAS", "null")
    A._codificar_video([tmp_path / "sin.mkv"], "previa", (64, 36), 30, tmp_path / "sin.mp4", lambda: False)
    assert etiquetas(tmp_path / "sin.mp4") != BT709 and pixeles(tmp_path / "con.mp4") == pixeles(tmp_path / "sin.mp4")


def test_las_etiquetas_no_mueven_el_sello_de_ningun_video():
    """COLOR está en el sello de cada mp4 y en la firma de los de T18: si cambia, se vuelven a codificar los que ya están."""
    assert V.COLOR == ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
    assert A.ARMADO == "1" and V.ARMADO == "2"


def test_las_tarjetas_guardadas(tmp_path):
    from nudos import tarjetas as T
    assert T.guardadas("h", tmp_path) is None
    (tmp_path / "indice.json").write_text(json.dumps({"huella": "h", "cuadros": {"0": None, "7": [1, 2, None]}}))
    assert T.guardadas("h", tmp_path) == {0: None, 7: [1, 2, None]} and T.guardadas("otra", tmp_path) is None
    (tmp_path / "indice.json").write_text("{")
    assert T.guardadas("h", tmp_path) is None


# --------------------------------------------------------------------------
# D, E y F: cómo dibuja Blender (render/blender/seguidos.py)
# --------------------------------------------------------------------------
class Malla:
    """Una malla de Blender de mentira: guarda los números que se le ponen y cuántas veces."""

    def __init__(self, d: dict):
        self.d, self.veces, self.puestas_al_dia = {n: np.array(v) for n, v in d.items()}, 0, 0
        donde = lambda n: SimpleNamespace(foreach_set=lambda que, v: self._poner(n, v))   # noqa: E731
        self.vertices, self.polygons = donde("vertices"), donde("material")
        self.uv_layers = {"UVMap": SimpleNamespace(data=donde("uv"))}
        self.attributes = {n: SimpleNamespace(data=donde(n)) for n in ("fibra_a", "fibra_b", "velocidad")}
        self.al_dia = True

    def _poner(self, n, v):
        assert np.asarray(v).ndim == 1
        self.d[n], self.veces, self.al_dia = np.array(v).reshape(self.d[n].shape), self.veces + 1, False

    def update(self):
        self.al_dia, self.puestas_al_dia = True, self.puestas_al_dia + 1


@pytest.fixture
def cuerdas(seg, monkeypatch, tmp_path):
    """`seg.poner_cuerda` con mallas de mentira; `nuevas` son las que se cambiaron enteras."""
    nuevas = []

    def nueva(nombre, ruta, materiales, con_trenza, previo=None):
        assert con_trenza and materiales == ["m"]
        with np.load(ruta) as z:
            m = Malla({n: z[n] for n in z.files})
        nuevas.append(ruta)
        if previo is None:
            return SimpleNamespace(data=m)
        previo.data = m
        return previo
    monkeypatch.setattr(seg.asp, "poner_cuerda", nueva)
    azar = np.random.default_rng(3)

    def npz(n: int, v: int = 12, **cambia):
        d = dict(vertices=azar.normal(size=(v, 3)).astype(np.float32), caras=np.arange(4 * (v - 3), dtype=np.int32).reshape(-1, 4) % v,
                 uv=azar.random((4 * (v - 3), 2)).astype(np.float32), material=np.zeros(v - 3, np.int32),
                 fibra_a=azar.normal(size=(v, 3)).astype(np.float32), fibra_b=azar.normal(size=(v, 3)).astype(np.float32),
                 velocidad=azar.normal(size=(v, 3)).astype(np.float32))
        d.update(cambia)
        ruta = tmp_path / f"m{n}.npz"
        np.savez(ruta, **{k: x for k, x in d.items() if x is not None})
        return str(ruta), d
    return SimpleNamespace(poner=lambda ruta, previo=None, nombre="c": seg.poner_cuerda(nombre, ruta, ["m"], previo), npz=npz, nuevas=nuevas)


def test_la_malla_que_solo_se_mueve_queda_como_una_nueva(cuerdas):
    """E: con las mismas caras, los números de la malla que ya está son los de la que se habría puesto."""
    r0, d0 = cuerdas.npz(0)
    ob = cuerdas.poner(r0)
    pasos = [dict(), dict(uv=d0["uv"]), dict(material=np.arange(9, dtype=np.int32) % 3), dict(velocidad=d0["velocidad"])]
    for i, cambia in enumerate(pasos, 1):
        r, d = cuerdas.npz(i, caras=d0["caras"], **cambia)
        malla = ob.data
        assert cuerdas.poner(r, ob) is ob and ob.data is malla and malla.al_dia
        assert all(np.array_equal(malla.d[n], d[n]) for n in d)
    assert cuerdas.nuevas == [r0]


def test_la_malla_que_no_cambia_no_se_toca(cuerdas):
    r0, d0 = cuerdas.npz(0)
    ob = cuerdas.poner(r0)
    veces = ob.data.veces
    assert cuerdas.poner(r0, ob) is ob and ob.data.veces == veces
    # La misma malla en otro archivo, tampoco; y si solo cambia la velocidad, solo ella.
    r1, _ = cuerdas.npz(1, **d0)
    cuerdas.poner(r1, ob)
    assert ob.data.veces == veces and ob.data.al_dia and ob.data.puestas_al_dia == 0
    r2, _ = cuerdas.npz(2, **{**d0, "velocidad": d0["velocidad"] + 1})
    cuerdas.poner(r2, ob)
    assert ob.data.veces == veces + 1 and ob.data.al_dia


@pytest.mark.parametrize("que", ["caras", "cantidad", "sin velocidad", "un vértice suelto"])
def test_si_cambian_las_caras_la_malla_se_cambia_entera(cuerdas, que):
    r0, d0 = cuerdas.npz(0)
    ob = cuerdas.poner(r0)
    vieja = ob.data
    r1, d1 = {"caras": lambda: cuerdas.npz(1, caras=d0["caras"][::-1]), "cantidad": lambda: cuerdas.npz(1, v=16),
              "sin velocidad": lambda: cuerdas.npz(1, caras=d0["caras"], velocidad=None),
              "un vértice suelto": lambda: cuerdas.npz(1, v=13, caras=d0["caras"], uv=d0["uv"], material=d0["material"])}[que]()
    assert cuerdas.poner(r1, ob) is ob and ob.data is not vieja and cuerdas.nuevas == [r0, r1]
    # Y la que sigue se compara con esta.
    r2, d2 = cuerdas.npz(2, v=len(d1["vertices"]), caras=d1["caras"], uv=d1["uv"], material=d1["material"],
                         velocidad=d1["velocidad"])
    cuerdas.poner(r2, ob)
    assert cuerdas.nuevas == [r0, r1] and np.array_equal(ob.data.d["vertices"], d2["vertices"])


def test_cada_cuerda_se_compara_con_la_suya(cuerdas):
    r0, d0 = cuerdas.npz(0)
    r1, d1 = cuerdas.npz(1, caras=d0["caras"])
    a, b = cuerdas.poner(r0, None, "a"), cuerdas.poner(r1, None, "b")
    r2, d2 = cuerdas.npz(2, **{**d1, "fibra_a": d0["fibra_a"]})
    cuerdas.poner(r2, a, "a")
    assert np.array_equal(a.data.d["vertices"], d1["vertices"]) and b.data.veces == 0


class Escena:
    """Una escena de Blender de mentira, con un render animado que hace lo de Blender: llama a los que miran el cambio de
    cuadro (más de una vez, y con fracciones si hay desenfoque), escribe el archivo y al terminar vuelve al primero."""

    def __init__(self, seg, se_corta=None):
        self.seg, self.se_corta = seg, se_corta
        self.frame_current, self.frame_subframe, self.frame_start, self.frame_end = seg.asp.CUADRO, 0.0, 1, 250
        self.render = SimpleNamespace(filepath="", image_settings=SimpleNamespace(
            file_format="PNG", color_mode="RGB", color_depth="8", compression=0, tiff_codec="DEFLATE"))
        self.dibujados, self.renders, self.mundo = [], 0, None
        seg.bpy.app.handlers.frame_change_pre, seg.bpy.app.handlers.render_write = [], []
        seg.bpy.ops.render.render = self.dibuja
        self.desde = SimpleNamespace(default_value=seg.asp.CUADRO)
        nodos = [SimpleNamespace(type="MATH", operation="SUBTRACT", inputs=[None, self.desde]),
                 SimpleNamespace(type="MATH", operation="DIVIDE", inputs=[None, SimpleNamespace(default_value=60)])]
        self.entre = nodos[1].inputs[1]
        seg.bpy.data.node_groups = {"mover-por-velocidad": SimpleNamespace(nodes=nodos)}

    def _en(self, cuadro, fraccion=0.0):
        self.frame_current, self.frame_subframe = cuadro, fraccion
        for f in list(self.seg.bpy.app.handlers.frame_change_pre):
            f(self, None)

    def dibuja(self, animation=False, **k):
        assert animation
        self.renders += 1
        antes = self.frame_current
        for c in range(self.frame_start, self.frame_end + 1):
            for f in ((c, 0.0), (c, 0.0), (c - 1, 0.75), (c, 0.0), (c, 0.25), (c + 1, 0.3), (c, 0.0)):
                self._en(*f)
            if self.se_corta == len(self.dibujados):
                break
            self.dibujados.append((self.mundo, self.desde.default_value - c))
            Path(self.render.filepath.replace("####", f"{c:04d}")).write_bytes(str(self.mundo).encode())
            for f in list(self.seg.bpy.app.handlers.render_write):
                f(self, None)
        self._en(antes)


def test_un_render_animado_dibuja_cada_cuadro_con_lo_suyo(seg, tmp_path, monkeypatch, capsys):
    """F: cada cuadro, con su escena, y la cuerda movida desde el cuadro que se dibuja (si no, el desenfoque la correría)."""
    monkeypatch.setattr(seg.asp, "CUADRO", 100)
    monkeypatch.setattr(seg, "POR_RENDER", 5)
    escena, puestos = Escena(seg), []
    trabajos = [{"n": i, "salida": str(tmp_path / f"r{i:02d}.tmp.tif")} for i in range(13)]

    def poner(t):
        # El primero de cada render, con el render todavía sin empezar.
        puestos.append((t["n"], bool(seg.bpy.app.handlers.frame_change_pre)))
        escena.mundo = t["n"]
    seg.dibujar(escena, trabajos, poner, lambda k: f"cuadro {k}")
    assert escena.dibujados == [(i, 0) for i in range(13)] and escena.renders == 3 and escena.entre.default_value == 60
    assert puestos == [(i, i % 5 != 0) for i in range(13)]
    assert [Path(t["salida"]).read_bytes() for t in trabajos] == [str(i).encode() for i in range(13)]
    assert len(list(tmp_path.iterdir())) == 13
    assert [x.split(" en ")[0] for x in capsys.readouterr().out.splitlines()] == [f"listo: cuadro {i}" for i in range(13)]
    assert not seg.bpy.app.handlers.frame_change_pre and not seg.bpy.app.handlers.render_write
    im = escena.render.image_settings
    assert (im.file_format, im.color_mode, im.color_depth, im.tiff_codec) == ("TIFF", "RGB", "8", "NONE")


def test_un_png_se_escribe_como_siempre(seg, tmp_path, monkeypatch):
    monkeypatch.setattr(seg.asp, "CUADRO", 100)
    escena = Escena(seg)
    seg.dibujar(escena, [{"salida": str(tmp_path / "a.tmp.png")}], lambda t: None)
    assert escena.render.image_settings.file_format == "PNG" and (tmp_path / "a.tmp.png").exists()


@pytest.mark.parametrize("donde", [0, 1, 4])
def test_si_un_cuadro_no_se_puede_poner_blender_se_cierra(seg, tmp_path, monkeypatch, donde):
    """Blender se traga la falla de un `handler` y sigue: dibujaría el cuadro anterior con el nombre de este."""
    class Cierra(BaseException):
        pass

    def cierra(codigo):
        assert codigo == 1
        raise Cierra
    monkeypatch.setattr(seg.asp, "CUADRO", 100)
    monkeypatch.setattr(seg.os, "_exit", cierra)
    escena = Escena(seg)

    def poner(t):
        if t["n"] == donde:
            raise RuntimeError("no llegó la malla")
        escena.mundo = t["n"]
    with pytest.raises(RuntimeError if donde == 0 else Cierra):
        seg.dibujar(escena, [{"n": i, "salida": str(tmp_path / f"{i}.tmp.tif")} for i in range(6)], poner)
    assert sorted(f.name for f in tmp_path.glob("[0-9]*")) == [f"{i}.tmp.tif" for i in range(donde)]


def test_si_blender_dibuja_un_cuadro_sin_ponerlo_se_cierra(seg, tmp_path, monkeypatch):
    class Cierra(BaseException):
        pass

    def cierra(codigo):
        raise Cierra
    monkeypatch.setattr(seg.asp, "CUADRO", 100)
    monkeypatch.setattr(seg.os, "_exit", cierra)
    escena = Escena(seg)
    en = escena._en

    def sin_avisar(c, f=0.0):
        # Del tercero, Blender no avisa.
        if c != 102:
            return en(c, f)
        escena.frame_current, escena.frame_subframe = c, f
    escena._en = sin_avisar
    with pytest.raises(Cierra):
        seg.dibujar(escena, [{"n": i, "salida": str(tmp_path / f"{i}.tmp.tif")} for i in range(6)], lambda t: None)
    assert sorted(f.name for f in tmp_path.glob("[0-9]*.tmp.tif")) == ["0.tmp.tif", "1.tmp.tif"]


@pytest.mark.parametrize("se_corta", [0, 3, 5])
def test_si_el_render_se_corta_se_sabe(seg, tmp_path, monkeypatch, se_corta):
    monkeypatch.setattr(seg.asp, "CUADRO", 100)
    escena = Escena(seg, se_corta)
    with pytest.raises(RuntimeError, match="faltaron cuadros"):
        seg.dibujar(escena, [{"salida": str(tmp_path / f"{i}.tmp.tif")} for i in range(6)], lambda t: None)
    assert len(list(tmp_path.glob("[0-9]*.tmp.tif"))) == se_corta


def test_la_practica_pone_cada_cosa_y_solo_esconde_lo_que_cambia(monkeypatch):
    """`utileria.cuadros`: lo que aparece y desaparece entre cuadros, sin volver a esconder lo que ya estaba escondido."""
    ut = modulo("utileria", monkeypatch)
    cambios = []

    class Objeto:
        def __init__(self, nombre):
            self.__dict__.update(nombre=nombre, hide_render=False, matrix_world=None)

        def __setattr__(self, n, v):
            if n == "hide_render":
                cambios.append((self.nombre, v))
            self.__dict__[n] = v
    hechos = {}
    monkeypatch.setattr(ut.seg, "poner_cuerda", lambda nombre, ruta, mats, previo=None: hechos.setdefault(nombre, Objeto(nombre)))
    monkeypatch.setattr(ut.asp, "materiales", lambda *a: ["m"])
    monkeypatch.setattr(ut, "camara", lambda *a: None)
    ut.S = SimpleNamespace(objetos={})
    vistas = []

    def dibujar(escena, trabajos, poner, nombre):
        for n in range(len(trabajos)):
            poner(trabajos[n])
            vistas.append({k for k, o in hechos.items() if not o.hide_render})
            assert nombre(n) == f"cuadro {trabajos[n]['k']}"
    monkeypatch.setattr(ut.seg, "dibujar", dibujar)
    cu = lambda *ns: [{"nombre": n, "malla": "x", "estilo": "real"} for n in ns]   # noqa: E731
    J = {"malla": "x", "matriz": np.eye(4).tolist()}
    trabajos = [{"k": 7, "cuerdas": cu("cuerda", "tensor"), "juntas": [J, None], "camara": {}},
                {"k": 8, "cuerdas": cu("cuerda", "tensor-00008", "viento-00008"), "juntas": [J, J], "camara": {}},
                {"k": 9, "cuerdas": cu("cuerda", "tensor-00009"), "juntas": [None, J], "camara": {}},
                {"k": 9, "cuerdas": cu("cuerda", "tensor-00009"), "juntas": [None, J], "camara": {}},
                {"k": 10, "cuerdas": cu("cuerda", "viento-00010"), "juntas": [J, J], "camara": {}}]
    ut.cuadros(None, {}, {"cuadros": {"toldo": None, "trabajos": trabajos}})
    assert vistas == [{"cuerda", "tensor", "junta-0"}, {"cuerda", "tensor", "viento", "junta-0", "junta-1"},
                      {"cuerda", "tensor", "junta-1"}, {"cuerda", "tensor", "junta-1"}, {"cuerda", "viento", "junta-0", "junta-1"}]
    assert cambios == [("junta-0", True), ("viento", True), ("junta-0", False), ("tensor", True), ("viento", False)] or \
        sorted(cambios, key=str) == sorted([("junta-0", True), ("viento", True), ("junta-0", False), ("tensor", True),
                                            ("viento", False)], key=str)


def test_los_cuadros_van_en_tiff_y_se_componen_igual(tmp_path):
    """D: los mismos píxeles que en un PNG, también compuestos."""
    from PIL import Image
    im = Image.fromarray(np.random.default_rng(2).integers(0, 255, (36, 64, 3), np.uint8))
    im.save(tmp_path / "a.png")
    im.save(tmp_path / "a.tif")
    A._ULTIMO = (None, None)
    crudos = [Path(A._componer((str(tmp_path / f"a.{e}"), 1.0, None, 3, None, None, 4.0, (64, 36), str(tmp_path / e)))).read_bytes()
              for e in ("png", "tif")]
    assert crudos[0] == crudos[1] and A.EXT == ".tif" and A._escribe(Path("x/r-1.tif")) == Path("x/r-1.tmp.tif")


def test_lo_que_blender_dejo_a_medias_se_borra(estudio, blenders, tmp_path):
    """Cada Blender escribe como tmp-<su proceso>-<cuadro>: si se cae, queda uno con ese nombre."""
    hacer, correr = estudio

    def hace(b, k, t):
        if b.n == 0 and k == 3:
            (tmp_path / "sale" / f"tmp-{b.pid}-0103.tif").write_bytes(b"a medias")
            (tmp_path / "sale" / "tmp-99999-0103.tif").write_bytes(b"de otro")
            return False
        return True
    blenders(hace, 0.002)
    correr(hacer(20), 1)
    assert [f.name for f in (tmp_path / "sale").glob("tmp-*")] == ["tmp-99999-0103.tif"]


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


def test_una_tanda_recien_renombrada_se_espera_hasta_que_se_deja_leer(seg, tmp_path, monkeypatch):
    """En Windows, un archivo recién renombrado puede no dejarse abrir por un momento (el antivirus, o el mismo cambio de
    nombre): está, pero todavía no se puede leer."""
    r, veces, abre = tmp_path / "a.json", [], open
    r.write_text("[]", encoding="utf-8")

    def a_la_tercera(ruta, *a, **k):
        veces.append(ruta)
        if len(veces) < 3:
            raise PermissionError(13, "Permission denied", str(ruta))
        return abre(ruta, *a, **k)
    monkeypatch.setattr(seg, "open", a_la_tercera, raising=False)
    seg.esperar(str(r))
    assert len(veces) == 3 and not seg.se_lee(str(tmp_path / "no.json"))


def test_el_guion_de_la_practica_lee_las_tandas():
    texto = (RAIZ / "render" / "blender" / "utileria.py").read_text(encoding="utf-8")
    assert 'seg.Trabajos(c["trabajos"])' in texto
    assert "render/blender/seguidos.py" in V.CODIGO_RENDER and "render/blender/seguidos.py" in A.CODIGO_PRACTICA


# --------------------------------------------------------------------------
# La mejora 28: la combinación de EEVEE y Vulkan (Gabriel: «Sí, prográmala», 1 dic)
# --------------------------------------------------------------------------
def test_el_video_se_abre_con_vulkan(estudio, practica, blenders, monkeypatch):
    hacer, correr = estudio
    todos = blenders()
    correr(hacer(3), 1)
    modelo, mo, rr = practica(4)
    A._dibujar_practica(modelo, mo, rr, set(rr), lambda *_: None)
    # Cada uno con la suya: si «En la práctica» no cupiera con Vulkan, iría con OpenGL y el estudio no.
    monkeypatch.setattr(A, "GPU_PRACTICA", "opengl")
    for r in rr:
        r.unlink()
    A._dibujar_practica(modelo, mo, rr, set(rr), lambda *_: None)
    estudio_, practica_, practica_gl = todos.abiertos
    for b, gpu in ((estudio_, "vulkan"), (practica_, "vulkan"), (practica_gl, "opengl")):
        assert b.orden[1:5] == ["--gpu-backend", gpu, "--background", "--factory-startup"], b.orden
    assert V.GPU_VIDEO == "vulkan"
    assert Path(estudio_.orden[estudio_.orden.index("--python") + 1]) == V.RENDER_VIDEO
    assert Path(practica_.orden[practica_.orden.index("--python") + 1]) == U.RENDER_UTILERIA
    assert V.orden_blender("g.py", "l.json", "opengl")[1:3] == ["--gpu-backend", "opengl"]
    # Los videos de los pasos solos (video.dibujar) abren Blender con la misma orden.
    assert "subprocess.Popen(orden_blender(RENDER_VIDEO, lote)" in Path(V.__file__).read_text(encoding="utf-8")


def test_dos_blender_en_4k_caben_en_la_tarjeta_en_reposo():
    """La mejora 34, medida el 3 dic en la RTX 4070 (12 282 MB, 943 en reposo): con dos Blender, la mesa del amarre en 4K
    usó 10 397 MB más que en reposo, y el estudio, 9 531. En la medida de los tres ajustes (3 dic, 802 en reposo), el estudio
    del amarre llegó a 10 802 con los ajustes de main, y lo más fue 10 954, en la mesa del as de guía con un ajuste cambiado.
    MEMORIA_GRANDE (Gabriel: «Sí, a 5500», 3 dic) cubre todo eso, y con la tarjeta en reposo van dos."""
    assert 2 * A.MEMORIA_GRANDE >= 10954 >= 10802 >= 10397 >= 9531
    assert 2 * A.MEMORIA_GRANDE <= 12282 - 943


def test_dos_blender_en_la_previa_solo_si_cabe_vulkan():
    """Con Vulkan, un Blender de la previa del as de guía ocupó 2 814 MB de la tarjeta (con OpenGL, 1 353), y la escena más
    pesada pedía con OpenGL 2 400: MEMORIA tiene que cubrir eso con Vulkan."""
    assert A.MEMORIA >= 2814 + (2400 - 1353)


def test_las_fichas_se_abren_como_siempre(monkeypatch, tmp_path):
    """Las imágenes de las fichas (Cycles, render/blender/escena.py) no cambian: ni la GPU ni el guion."""
    from nudos import blender
    vistas = []

    def run(orden, **k):
        vistas.append(orden)
        for t in json.loads(Path(orden[orden.index("--lote") + 1]).read_text(encoding="utf-8"))["trabajos"]:
            Path(t["salida"]).write_bytes(b"x")
        return SimpleNamespace(returncode=0, stdout="", stderr="")
    monkeypatch.setattr(blender.subprocess, "run", run)
    monkeypatch.setattr(blender, "ejecutable", lambda: "blender")
    blender.renderizar([{"salida": str(tmp_path / "a.png")}], 10, 10)
    assert vistas == [["blender", "--background", "--factory-startup", "--python-exit-code", "1", "--python",
                       str(blender.ESCENA_BLENDER), "--", "--lote", vistas[0][-1]]]


def _escena_falsa():
    ee = SimpleNamespace(ray_tracing_options=SimpleNamespace())
    return SimpleNamespace(eevee=ee, render=SimpleNamespace(), cycles=SimpleNamespace())


def test_la_combinacion_de_eevee(monkeypatch):
    """Lo que se eligió en la 28: el trazado a la mitad, el denoise sin la parte bilateral, la GI a un cuarto, un rayo de
    sombra y seis pasos. Lo demás, como estaba: las 32 muestras del video, la rugosidad y el enfoque con temblor."""
    asp = modulo("aspecto", monkeypatch)
    e = _escena_falsa()
    motor, muestras = (MOTOR_VIDEO.split(":")[0], int(MOTOR_VIDEO.split(":")[1]))
    assert asp.motor(e, motor, {**AJUSTES_MOTOR[motor], "muestras": muestras}) == "GPU"
    ee, o = e.eevee, e.eevee.ray_tracing_options
    assert (o.resolution_scale, o.use_denoise, o.denoise_bilateral, ee.fast_gi_resolution, ee.shadow_ray_count, ee.shadow_step_count) ==         ("2", True, False, "4", 1, 6)
    assert (ee.taa_render_samples, o.trace_max_roughness, ee.use_raytracing, ee.use_fast_gi, ee.use_bokeh_jittered) == (32, 0.6, True, True, True)
    assert not hasattr(o, "denoise_temporal") and not hasattr(o, "denoise_spatial")      # quedan como vienen: encendidas
    # Sin los ajustes del video, también un rayo.
    asp.motor(e, "BLENDER_EEVEE", {})
    assert ee.shadow_ray_count == 1 and ee.taa_render_samples == 64


def test_la_gpu_y_la_combinacion_cambian_la_clave_de_todos_los_cuadros_del_video(monkeypatch):
    """El 4K de los pilotos no está dibujado: está bien que todo se dibuje otra vez."""
    import nudos.video as VV
    mo = SimpleNamespace(formato="horizontal", practica={"huella": "h"})
    antes = A._base_practica(mo, "as-de-guia")
    monkeypatch.setattr(A, "GPU_PRACTICA", "opengl")
    assert A._base_practica(mo, "as-de-guia") != antes
    monkeypatch.undo()
    # El estudio y la mesa al sol: la GPU va en la base de la escena, y el motor de render/blender/aspecto.py, en su código.
    assert "render/blender/aspecto.py" in V.CODIGO_RENDER and "render/blender/aspecto.py" in A.CODIGO_PRACTICA
    x = np.linspace(0, 12, 61)
    X = np.column_stack([x, 0 * x, 0 * x])
    cam = V.toma(X, 0.7, 0.0, 16 / 9)
    # La mesa al sol (campamento) pasa por el mismo código, pero pide su HDRI de recursos/: aquí, solo el estudio.
    mo = SimpleNamespace(formato="horizontal", cuadros=[V.Cuadro(X, 1, "pasar", None, camara=cam)])
    modelo = SimpleNamespace(spec=SimpleNamespace(slug="ocho", cuerdas=[]))
    antes = {e: A.info_escena(modelo, mo, e, [])["base"] for e in ("estudio",)}
    monkeypatch.setattr(VV, "GPU_VIDEO", "opengl")
    assert all(A.info_escena(modelo, mo, e, [])["base"] != antes[e] for e in antes)
    monkeypatch.undo()
    assert {e: A.info_escena(modelo, mo, e, [])["base"] for e in antes} == antes
    # Y en los videos de los pasos solos (video.dibujar), lo mismo.
    assert Path(VV.__file__).read_text(encoding="utf-8").count("_aspecto_video(modelo, cuadros, mallas), GPU_VIDEO)") == 1


# --------------------------------------------------------------------------
# Los tres ajustes en los 33 (Gabriel: «Sí, los tres», 3 dic)
# --------------------------------------------------------------------------
def test_el_guion_de_los_tres_ajustes_los_pone_sobre_los_de_la_28(monkeypatch):
    """Sin trazado y el enfoque sin temblor los pone render/blender/video_ajustes.py; las 24 muestras, el `aspecto.motor` de
    siempre. Lo demás de la 28 queda igual, y sin los ajustes en el lote dibuja como video.py."""
    aj = modulo("video_ajustes", monkeypatch)
    assert aj.video.asp is aj.asp and aj.asp.motor is aj.motor      # video.main llama a este
    motor, muestras = (MOTOR_VIDEO.split(":")[0], int(MOTOR_VIDEO.split(":")[1]))
    for extra, quedan in (({}, (32, True, True)), ({"sin_trazado": True}, (32, False, True)),
                          ({"sin_temblor": True}, (32, True, False)), (A.TRES_AJUSTES, (24, False, False))):
        e = _escena_falsa()
        assert aj.asp.motor(e, motor, {**AJUSTES_MOTOR[motor], "muestras": muestras, **extra}) == "GPU"
        ee, o = e.eevee, e.eevee.ray_tracing_options
        assert (ee.taa_render_samples, ee.use_raytracing, ee.use_bokeh_jittered) == quedan, extra
        assert (o.resolution_scale, o.use_denoise, o.denoise_bilateral, ee.fast_gi_resolution, ee.shadow_ray_count,
                ee.shadow_step_count, o.trace_max_roughness, ee.use_fast_gi) == ("2", True, False, "4", 1, 6, 0.6, True)


def test_la_mesa_grande_es_de_todos_en_el_estudio_menos_de_los_pilotos():
    """Se veía el canto de la mesa (24 dic): en los 33 llega más lejos, con el fondo por fuera. La de los tres pilotos, y la luz de
    todos, quedan como las arma `aspecto.escenario_video`; en el campamento la mesa no se dibuja."""
    from nudos.aspecto import escenario_video
    X = np.column_stack([np.linspace(0, 12, 61), np.zeros(61), np.zeros(61)])
    cam = V.toma(X, 0.7, 0.0, 16 / 9)

    def info(slug, escena):
        mo = SimpleNamespace(formato="horizontal", cuadros=[V.Cuadro(X, 1, "pasar", None, camara=cam, escena=escena)])
        return A.info_escena(SimpleNamespace(spec=SimpleNamespace(slug=slug, cuerdas=[])), mo, escena, [])
    hoy = escenario_video([X], [], 0.0)
    for escena in ("estudio", "campamento"):
        grande = {**hoy["mesa"], "semi": [A.MESA_ESTUDIO] * 2} if escena == "estudio" else hoy["mesa"]
        for slug in ("ocho", "eslinga-de-barril", *A.PILOTOS_HECHOS):
            i = info(slug, escena)
            assert i["mesa"] == (hoy["mesa"] if slug in A.PILOTOS_HECHOS else grande), (slug, escena)
            assert i["luz"] == hoy["luz"] and i["fondo"]["radio"] >= np.hypot(*i["mesa"]["semi"]) + 25 - 1e-9


def test_los_tres_ajustes_van_en_el_4k_y_el_reel_de_los_33_y_no_en_los_pilotos(monkeypatch):
    """Los tres pilotos ya están hechos y no se rehacen: la base de sus cuadros es la de antes, y así su sello sigue valiendo.
    La de los 33 en 4K y en el reel lleva los ajustes, y en todos los formatos el código de video_ajustes.py, que también pone
    su naranja y su cinta y no está en CODIGO_RENDER: si cambia, cambia solo la suya."""
    from nudos import blender as B
    from nudos.aspecto import lote_video
    from nudos.video import CODIGO_RENDER, CYCLES, FORMATOS, GPU_VIDEO, PUNTA, _codigo, _huella
    assert A.GUION_AJUSTES not in CODIGO_RENDER and A.GUION_AJUSTES not in A.CODIGO_PRACTICA
    x = np.linspace(0, 12, 61)
    X = np.column_stack([x, 0 * x, 0 * x])
    cam = V.toma(X, 0.7, 0.0, 16 / 9)

    def info(slug, formato):
        mo = SimpleNamespace(formato=formato, cuadros=[V.Cuadro(X, 1, "pasar", None, camara=cam)])
        return A.info_escena(SimpleNamespace(spec=SimpleNamespace(slug=slug, cuerdas=[])), mo, "estudio", [])

    def antes(formato, i):
        # La de main antes de los tres ajustes: la de los cuadros del 4K y del reel de los pilotos.
        F, extra = FORMATOS[formato], [("trenza", list(A.TRENZA[formato]))] if formato in A.TRENZA else []
        return _huella([], F["muestras"], F["tam"], _codigo(*CODIGO_RENDER), B.APLASTAR, CYCLES, PUNTA, "tapas", "sigma",
                       {k: v for k, v in i.items() if k != "base"}, "T22b", GPU_VIDEO, *extra)
    bases = {}
    for formato in FORMATOS:
        for slug in ("ocho", *A.PILOTOS_HECHOS):
            i = bases[slug, formato] = info(slug, formato)
            con = formato in ("horizontal", "vertical") and slug == "ocho"
            assert i["ajustes"] == {**lote_video("estudio")["ajustes"], **(A.TRES_AJUSTES if con else {})}, (slug, formato)
            assert A.guion(i) == (RAIZ / A.GUION_AJUSTES if slug == "ocho" else V.RENDER_VIDEO)
            sin = {**i, "ajustes": lote_video("estudio")["ajustes"]}
            assert [i["base"] == antes(formato, x) for x in (i, sin)] == [slug != "ocho"] * 2
    assert bases["ocho", "horizontal"]["ajustes"]["muestras"] == 24 and lote_video("estudio")["ajustes"]["muestras"] == 32
    # Cualquiera de los dos que solo pone video_ajustes.py pide ese guion; las muestras solas, no.
    for aj, con in (({"sin_trazado": True}, True), ({"sin_temblor": True}, True), ({"muestras": 24}, False), ({}, False)):
        assert A.guion({"ajustes": aj}) == (RAIZ / A.GUION_AJUSTES if con else V.RENDER_VIDEO), aj
    # El código de video_ajustes.py va solo en la base de los 33.
    codigo = V._codigo
    monkeypatch.setattr(V, "_codigo", lambda *r: b"otro" if r == (A.GUION_AJUSTES, A.GUION_CUERDA) else codigo(*r))
    for (slug, formato), i in bases.items():
        assert (info(slug, formato)["base"] == i["base"]) == (slug != "ocho")


def test_los_33_se_dibujan_con_el_guion_de_los_tres_ajustes(estudio, blenders):
    """El nombre no dice «blender»: con -k "not blender" (sin abrir Blender) también corre, con los Blender de mentira."""
    hacer, _ = estudio
    todos = blenders()
    info = {"mesa": {}, "fondo": {}, "luz": {}, "motor": "BLENDER_EEVEE", "aspecto": {}, "estilo": "real",
            "resaltado": "real-ambar"}
    for ajustes in ({"muestras": 32, "rayos_sombra": 1}, {"muestras": 32, "rayos_sombra": 1, **A.TRES_AJUSTES}):
        pend = hacer(2)
        A.blender(pend, {**info, "ajustes": ajustes}, (64, 36), 60, None, 0.2, True, [], lambda *_: None, "prueba", 1)
        assert all(p[0].exists() for p in pend)
        for p in pend:
            p[0].unlink()
    piloto, otro = todos.abiertos
    assert Path(piloto.orden[piloto.orden.index("--python") + 1]) == V.RENDER_VIDEO
    assert Path(otro.orden[otro.orden.index("--python") + 1]) == RAIZ / A.GUION_AJUSTES
    assert piloto.lote["ajustes"] == {"muestras": 32, "rayos_sombra": 1, "umbral": V.CYCLES["umbral_adaptativo"]}
    assert otro.lote["ajustes"] == {**piloto.lote["ajustes"], **A.TRES_AJUSTES}


# --------------------------------------------------------------------------
# «En la práctica» de los 33: todos menos el del trazado (Gabriel, 4 dic)
# --------------------------------------------------------------------------
def test_la_practica_con_ajustes_va_sin_temblor_y_a_24_y_con_el_trazado(monkeypatch):
    """render/blender/utileria_ajustes.py corre utileria.py con el `motor` de video_ajustes.py: con los ajustes de «En la
    práctica», el enfoque sin temblor y 24 muestras, y el trazado de rayos sigue prendido (`use_raytracing`). Sin ellos, como
    utileria.py."""
    antes = {n: sys.modules.get(n) for n in ("utileria", "seguidos", "video_ajustes", "luz_practica", "por_partes")}
    for n in antes:
        sys.modules.pop(n, None)
    try:
        ua = modulo("utileria_ajustes", monkeypatch)
    finally:
        for n, m in antes.items():
            sys.modules.pop(n, None) if m is None else sys.modules.__setitem__(n, m)
    assert ua.utileria.asp is ua.video_ajustes.asp and ua.utileria.asp.motor is ua.video_ajustes.motor
    # Y con la luz de relleno puesta en el lugar (la C, 22 dic): sin «relleno» en el aspecto, hace lo de siempre.
    luz, llamadas = ua.luz_practica, []
    assert ua.utileria is luz.U and luz.U.asp.mundo_campamento is luz.mundo
    assert luz.U.franja is luz.franja and luz.U.cielo is luz.cielo
    monkeypatch.setattr(luz, "_mundo", lambda *a: llamadas.append(a))
    monkeypatch.setattr(luz, "_franja", lambda: "la franja")
    monkeypatch.setattr(luz, "_cielo", lambda: "el cielo")
    luz.U.S = SimpleNamespace(lugar={"aspecto": {}})
    luz.mundo("l", {}, "hdri")
    assert (llamadas, luz.franja(), luz.cielo()) == ([("l", {}, "hdri")], "la franja", "el cielo")
    # La escena sube por partes antes del primer cuadro, con la cámara y la cuerda del primero, y una sola vez.
    assert luz.U.seg.dibujar is luz.dibujar
    orden = []
    monkeypatch.setattr(luz, "_dibujar", lambda e, ts, poner, nombre: orden.append(("dibuja", ts)))
    monkeypatch.setattr(luz.por_partes, "por_partes", lambda e, camara: (camara(), orden.append("sube"), 3)[2])
    luz.dibujar("escena", ["a", "b"], lambda t: orden.append(("pone", t)))
    assert orden == [("pone", "a"), "sube", ("dibuja", ["a", "b"])]
    orden.clear()
    luz.dibujar("escena", [], None)
    luz.U.S.lugar["por_partes"] = True          # el guion ya la subió al armarla
    luz.dibujar("escena", ["a"], None)
    assert orden == [("dibuja", []), ("dibuja", ["a"])]
    assert A.AJUSTES_PRACTICA == {"muestras": 24, "sin_temblor": True}               # «Todos menos el del trazado»
    motor, muestras = (MOTOR_VIDEO.split(":")[0], int(MOTOR_VIDEO.split(":")[1]))
    for extra, quedan in (({}, (32, True, True)), (A.AJUSTES_PRACTICA, (24, True, False))):
        e = _escena_falsa()
        ua.utileria.asp.motor(e, motor, {**AJUSTES_MOTOR[motor], "muestras": muestras, **extra})
        assert (e.eevee.taa_render_samples, e.eevee.use_raytracing, e.eevee.use_bokeh_jittered) == quedan, extra
    texto = (RAIZ / A.GUION_UTILERIA_AJUSTES).read_text(encoding="utf-8")
    assert "utileria.main()" in texto


def test_los_ajustes_de_la_practica_van_en_el_4k_y_el_reel_de_los_33_y_no_en_los_pilotos(monkeypatch):
    """Los tres pilotos ya están hechos y no se rehacen: la base de los cuadros de su «En la práctica» es la de antes, bit a
    bit, y así no se vuelven a dibujar. La de los 33 lleva los ajustes (los del 4K y el reel, y los de las previas), la cinta blanca,
    la luz de relleno y su código (CODIGO_PRACTICA_33), que no está en CODIGO_PRACTICA: si cambian, cambia solo la suya."""
    from nudos.video import CODIGO_RENDER, FORMATOS, _codigo, _huella
    for g in A.CODIGO_PRACTICA_33:
        assert (RAIZ / g).exists()
        assert g not in A.CODIGO_PRACTICA and g not in CODIGO_RENDER
    mo = {f: SimpleNamespace(formato=f, practica={"huella": "h"}) for f in FORMATOS}

    def antes(f):
        # La de main antes de los ajustes: la de los cuadros de «En la práctica» de los pilotos.
        return _huella("practica", _codigo(*A.CODIGO_PRACTICA), f, FORMATOS[f]["tam"], A._muestras_practica(f), "h",
                       A.GPU_PRACTICA)
    bases = {}
    for f in FORMATOS:
        for slug in ("ocho", *A.PILOTOS_HECHOS):
            suyos = A.AJUSTES_PRACTICA if f in ("horizontal", "vertical") else A.PREVIA_PRACTICA
            assert A._ajustes_practica(slug, f) == (suyos if slug == "ocho" else {}), (slug, f)
            bases[slug, f] = A._base_practica(mo[f], slug)
            assert (bases[slug, f] == antes(f)) == (slug != "ocho"), (slug, f)
    assert "sin_trazado" not in A._ajustes_practica("ocho", "horizontal")
    # La clave de cada cuadro usa la base de su nudo.
    import inspect
    assert inspect.getsource(A.rutas).count("base = _base_practica(mo, modelo.spec.slug)") == 1
    assert A.aspecto_practica("ocho") == {**A._cuerda("ocho"), "relleno": 1.6, "pasto_brillo": 0.0}
    assert all(A.aspecto_practica(s) == {} for s in A.PILOTOS_HECHOS)
    # Su código va solo en la base de los 33.
    codigo = V._codigo
    monkeypatch.setattr(V, "_codigo", lambda *r: b"otro" if r == A.CODIGO_PRACTICA_33 else codigo(*r))
    for (slug, f), b in bases.items():
        assert (A._base_practica(mo[f], slug) == b) == (slug != "ocho"), (slug, f)
    # Y la luz: con otro relleno, solo los 33.
    monkeypatch.setattr(V, "_codigo", codigo)
    with monkeypatch.context() as m:
        m.setattr(A, "RELLENO_33", 0.7)
        assert [A._base_practica(mo[f], s) == b for (s, f), b in bases.items()] == [s != "ocho" for s, _ in bases]
    # Y los ajustes mismos: con otras muestras, se vuelven a dibujar solo los cuadros de los 33.
    monkeypatch.setattr(V, "_codigo", codigo)
    monkeypatch.setattr(A, "AJUSTES_PRACTICA", {**A.AJUSTES_PRACTICA, "muestras": 20})
    for (slug, f), b in bases.items():
        assert (A._base_practica(mo[f], slug) == b) == (slug != "ocho" or f not in A.FORMATOS_AJUSTES), (slug, f)


def test_la_practica_de_los_33_se_dibuja_con_su_guion_y_sus_ajustes(practica, blenders, monkeypatch):
    """El nombre no dice «blender»: con -k "not blender" (sin abrir Blender) también corre, con los Blender de mentira. En el
    4K, la de un piloto con utileria.py y sus 32 muestras; la de uno de los 33, con utileria_ajustes.py, a 24 y sin temblor."""
    todos = blenders()
    monkeypatch.setitem(U.LUGAR_DE, "ocho", U.LUGAR_DE["eslinga-de-andamio"])
    for slug in ("eslinga-de-andamio", "ocho"):
        modelo, mo, rr = practica(4)
        modelo.spec.slug, mo.formato = slug, "horizontal"
        A._dibujar_practica(modelo, mo, rr, set(rr), lambda *_: None)
        assert all(r.exists() for r in rr)
        for r in rr:
            r.unlink()
    piloto, otro = todos.abiertos
    assert Path(piloto.orden[piloto.orden.index("--python") + 1]) == U.RENDER_UTILERIA
    assert Path(otro.orden[otro.orden.index("--python") + 1]) == RAIZ / A.GUION_UTILERIA_AJUSTES
    motor = MOTOR_VIDEO.split(":")[0]
    assert piloto.lote["ajustes"] == {**AJUSTES_MOTOR[motor], "muestras": 32}
    assert otro.lote["ajustes"] == {**AJUSTES_MOTOR[motor], "muestras": 24, "sin_temblor": True}
    # Y la cinta de la punta: la del lugar en el piloto, y la blanca en el otro.
    assert [b.lote["lugares"][0]["aspecto"] for b in (piloto, otro)] == [{}, A.aspecto_practica("ocho")]
    # La previa de los 33 también lleva la luz, y por eso el mismo guion, pero con sus muestras.
    modelo, mo, rr = practica(4)
    modelo.spec.slug = "ocho"
    A._dibujar_practica(modelo, mo, rr, set(rr), lambda *_: None)
    previa = todos.abiertos[-1]
    assert Path(previa.orden[previa.orden.index("--python") + 1]) == RAIZ / A.GUION_UTILERIA_AJUSTES
    assert previa.lote["ajustes"] == {**AJUSTES_MOTOR[motor], **A.PREVIA_PRACTICA}
    assert previa.lote["lugares"][0]["aspecto"]["relleno"] == A.RELLENO_33
    # Más grande que el video; en lo demás, el tamaño del formato.
    assert (previa.lote["ancho"], previa.lote["alto"]) == (1920, 1080)
    assert [(b.lote["ancho"], b.lote["alto"]) for b in (piloto, otro)] == [(3840, 2160)] * 2


def test_la_previa_de_la_practica_junta_las_mismas_muestras_por_pixel_y_solo_cambia_en_los_33(monkeypatch):
    """Al doble de lado y con un cuarto de las muestras, cada píxel de la previa junta las 64 que eligió Gabriel (1 dic). El 4K,
    el reel y los tres pilotos no cambian: ni el tamaño, ni los ajustes, ni la huella de sus cuadros."""
    from nudos.video import FORMATOS
    assert A.PREVIA_PRACTICA["muestras"] * A.ESCALA_PREVIA ** 2 == A.MUESTRAS_PREVIA
    assert {f: A._tam_practica("ocho", f) for f in FORMATOS} == {
        "horizontal": (3840, 2160), "vertical": (1080, 1920), "previa": (1920, 1080), "previa-vertical": (1080, 1920)}
    for s in A.PILOTOS_HECHOS:
        assert all(A._tam_practica(s, f) == F["tam"] for f, F in FORMATOS.items())
    mo = {f: SimpleNamespace(formato=f, practica={"huella": "h"}) for f in FORMATOS}
    antes = {(s, f): A._base_practica(mo[f], s) for s in ("ocho", *A.PILOTOS_HECHOS) for f in FORMATOS}
    monkeypatch.setattr(A, "PREVIA_PRACTICA", {"muestras": 8, "sin_temblor": True})
    monkeypatch.setattr(A, "ESCALA_PREVIA", 3)
    assert {c for c, b in antes.items() if A._base_practica(mo[c[1]], c[0]) != b} == {("ocho", "previa"), ("ocho", "previa-vertical")}


def test_un_cuadro_dibujado_mas_grande_se_achica_al_componer(tmp_path):
    grande = Image.effect_noise((192, 108), 40).convert("RGB")
    grande.save(tmp_path / "g.tif")
    A._componer((str(tmp_path / "g.tif"), 1.0, None, 0, None, None, 0.0, (96, 54), str(tmp_path / "g.rgb")))
    assert len((tmp_path / "g.rgb").read_bytes()) == 96 * 54 * 3


# --------------------------------------------------------------------------
# La cinta de la punta de los 33 (Gabriel: «C, blanca», 22 dic)
# --------------------------------------------------------------------------
def test_la_cinta_blanca_va_en_los_33_y_no_en_los_pilotos(monkeypatch):
    """En todos los formatos, en el estudio y en «En la práctica». La huella de los pilotos no sabe de ella: con otra cinta
    cambia solo la de los 33. La que se usa por defecto, la de los pilotos, sigue en nudos/aspecto.py."""
    from nudos.aspecto import lote_video
    from nudos.video import FORMATOS
    x = np.linspace(0, 12, 61)
    X = np.column_stack([x, 0 * x, 0 * x])
    cam = V.toma(X, 0.7, 0.0, 16 / 9)

    def bases(slug, formato):
        mo = SimpleNamespace(formato=formato, cuadros=[V.Cuadro(X, 1, "pasar", None, camara=cam)], practica={"huella": "h"})
        i = A.info_escena(SimpleNamespace(spec=SimpleNamespace(slug=slug, cuerdas=[])), mo, "estudio", [])
        roja = lote_video("estudio")["aspecto"]["cinta"]
        assert tuple(i["aspecto"]["cinta"]) == (A.CINTA_33 if slug == "ocho" else roja), (slug, formato)
        return i["base"], A._base_practica(mo, slug)
    slugs = ("ocho", *A.PILOTOS_HECHOS)
    antes = {(s, f): bases(s, f) for s in slugs for f in FORMATOS}
    monkeypatch.setattr(A, "CINTA_33", (1, 2, 3))
    for (s, f), (mesa, practica) in antes.items():
        m, p = bases(s, f)
        assert (m == mesa, p == practica) == ((s != "ocho",) * 2), (s, f)


def test_la_cuerda_crema_de_los_33_lleva_la_cinta_azul_marino(monkeypatch):
    """Gabriel: «C, azul marino» (22 dic). En la mesa, solo si el nudo tiene cuerda crema; en «En la práctica», siempre: el lugar
    tiene cuerdas crema."""
    import nudos.dos_cuerdas_dibujo as D
    from nudos.video import CODIGO_RENDER, FORMATOS
    assert A.GUION_CUERDA not in CODIGO_RENDER and A.GUION_CUERDA not in A.CODIGO_PRACTICA and A.GUION_CUERDA in A.CODIGO_PRACTICA_33
    x = np.linspace(0, 12, 61)
    X = np.column_stack([x, 0 * x, 0 * x])
    cam = V.toma(X, 0.7, 0.0, 16 / 9)
    marino = list(A.CINTA_CLARA_33)

    def info(slug, formato, estilos=None, color="azul"):
        monkeypatch.setattr(D, "reparto_video", lambda *_: None if estilos is None else {"estilos": estilos})
        mo = SimpleNamespace(formato=formato, cuadros=[V.Cuadro(X, 1, "pasar", None, camara=cam)])
        spec = SimpleNamespace(slug=slug, cuerdas=[SimpleNamespace(color=color)])
        return A.info_escena(SimpleNamespace(spec=spec), mo, "estudio", [])
    for f in FORMATOS:
        for i in (info("rizo", f, ["real", "real-claro"]), info("ocho", f, color="crema")):
            assert i["aspecto"]["cintas"] == {"real-claro": marino} and tuple(i["aspecto"]["cinta"]) == A.CINTA_33
        assert "cintas" not in info("ocho", f)["aspecto"]
        for s in A.PILOTOS_HECHOS:
            assert "cintas" not in info(s, f, ["real", "real-claro"])["aspecto"]
    assert A.aspecto_practica("ocho")["cintas"] == {"crema": marino, "real-claro": marino}
    # Con otro azul cambia solo la huella del que tiene cuerda crema.
    antes = [info("rizo", "previa", ["real", "real-claro"])["base"], info("ocho", "previa")["base"]]
    monkeypatch.setattr(A, "CINTA_CLARA_33", (1, 2, 3))
    assert [info("rizo", "previa", ["real", "real-claro"])["base"] == antes[0], info("ocho", "previa")["base"] == antes[1]] == [False, True]


def test_los_33_llevan_su_naranja_y_su_brillo_y_los_pilotos_no(monkeypatch):
    """Gabriel: «La D» y «B, menos brillo» (22 dic). En la mesa y en «En la práctica», en todos los formatos, con el guion que
    importa cuerda_33.py; con otros valores cambia solo la huella de los 33."""
    from nudos.video import FORMATOS, RENDER_VIDEO
    x = np.linspace(0, 12, 61)
    X = np.column_stack([x, 0 * x, 0 * x])
    cam = V.toma(X, 0.7, 0.0, 16 / 9)

    def info(slug, formato):
        mo = SimpleNamespace(formato=formato, cuadros=[V.Cuadro(X, 1, "pasar", None, camara=cam)])
        return A.info_escena(SimpleNamespace(spec=SimpleNamespace(slug=slug, cuerdas=[])), mo, "estudio", [])
    antes = {}
    for f in FORMATOS:
        for s in ("ocho", *A.PILOTOS_HECHOS):
            i = antes[s, f] = info(s, f)
            suyo = {k: i["aspecto"].get(k) for k in A.BRILLO_33}
            assert (i["aspecto"].get("naranja") == A.NARANJA_33, suyo == A.BRILLO_33) == ((s == "ocho",) * 2), (s, f)
            assert A.guion(i) == (RAIZ / A.GUION_AJUSTES if s == "ocho" else RENDER_VIDEO), (s, f)
    practica_ = A.aspecto_practica("ocho")
    assert practica_["naranja"] == A.NARANJA_33 and practica_["especular"] == A.BRILLO_33["especular"]
    for nombre, valor in (("NARANJA_33", {"medio": [1, 2, 3]}), ("BRILLO_33", {"rugosidad": 0.9})):
        with monkeypatch.context() as m:
            m.setattr(A, nombre, valor)
            for (s, f), i in antes.items():
                assert (info(s, f)["base"] == i["base"]) == (s != "ocho"), (nombre, s, f)


def test_el_naranja_de_los_33_es_otro_estilo_y_no_cambia_el_de_siempre(monkeypatch):
    """`cuerda_33.materiales` con el ESTILOS de verdad: el tramo resaltado toma los tres colores y guarda su trenza."""
    import importlib.util
    import sys
    from types import ModuleType
    from nudos import trenza
    asp = ModuleType("aspecto")
    asp.tr = SimpleNamespace(ESTILOS=dict(trenza.ESTILOS))
    asp.materiales = lambda a, estilo, resaltado, sufijo="": asp.tr.ESTILOS[resaltado]
    monkeypatch.setitem(sys.modules, "aspecto", asp)
    monkeypatch.setattr(sys, "path", list(sys.path))
    m = importlib.util.spec_from_file_location("cuerda_33_prueba", RAIZ / A.GUION_CUERDA)
    m.loader.exec_module(importlib.util.module_from_spec(m))
    vivo, siempre = asp.materiales(A._cuerda("ocho"), "real", "real-ambar"), asp.materiales({}, "real", "real-ambar")
    assert siempre == trenza.ESTILOS["real-ambar"]
    assert {k: list(getattr(vivo, k)) for k in A.NARANJA_33} == A.NARANJA_33
    assert (vivo.mosaico, vivo.variacion, vivo.trazador) == (siempre.mosaico, siempre.variacion, siempre.trazador)


def test_los_guiones_de_los_33_importan_su_cuerda():
    """`cuerda_33.py` cambia `aspecto.materiales` al importarlo: sin la línea, el naranja y la cinta de la
    crema saldrían como los de antes y sin aviso."""
    for g in (A.GUION_AJUSTES, "render/blender/luz_practica.py"):
        assert "\nimport cuerda_33 " in (RAIZ / g).read_text(encoding="utf-8"), g


def test_el_balde_que_se_mueve_lleva_su_guion_y_los_palos_no():
    """`aspecto.anfitrion` no le ponía el nombre del cuerpo a lo que no es madera, y video.py no encontraba el balde
    (la previa de la eslinga, 26 dic). Los palos y la tabla siguen con el guion de siempre."""
    from nudos.cuerpos_video import mallas
    from nudos.spec import cargar
    info = {"aspecto": {"naranja": A.NARANJA_33}}
    balde = mallas(cargar("eslinga-de-barril"))
    assert {m["cuerpo"] for m in balde} == {"balde"} and A.guion(info, balde) == RAIZ / A.GUION_CUERPOS
    quieto = [{k: v for k, v in m.items() if k != "cuerpo"} for m in balde]      # el anfitrión de la ficha, que no se mueve
    for otras in ((), quieto, mallas(cargar("eslinga-de-andamio")), mallas(cargar("amarre-redondo"))):
        assert A.guion(info, otras) == RAIZ / A.GUION_AJUSTES
        assert A.guion({}, otras) == V.RENDER_VIDEO


def test_video_cuerpos_le_pone_su_nombre_a_cada_cuerpo(monkeypatch):
    """`video_cuerpos.anfitrion`, con un aspecto.py de mentira que no lo pone, como el de verdad con el plástico."""
    import importlib.util
    import sys
    from types import ModuleType
    asp = ModuleType("aspecto")
    asp.anfitrion = lambda i, m, nuevo, palo=None, textura="anillos": {"i": i, "palo": palo, "textura": textura}
    monkeypatch.setitem(sys.modules, "aspecto", asp)
    monkeypatch.setitem(sys.modules, "video_ajustes", ModuleType("video_ajustes"))
    monkeypatch.setattr(sys, "path", list(sys.path))       # el guion agrega su carpeta
    de = importlib.util.spec_from_file_location("video_cuerpos_de_prueba", RAIZ / A.GUION_CUERPOS)
    de.loader.exec_module(importlib.util.module_from_spec(de))
    assert asp.anfitrion(3, {"rol": "plastico", "cuerpo": "balde"}, True, None, "rollizo") == {
        "i": 3, "palo": None, "textura": "rollizo", "cuerpo": "balde"}
    assert "cuerpo" not in asp.anfitrion(0, {"rol": "plastico"}, True)


def test_cada_cuerda_toma_la_cinta_de_su_estilo(monkeypatch):
    """`cuerda_33.materiales`, con un aspecto.py de mentira: la clara, la suya; la negra y sin «cintas», la del lote."""
    import importlib.util
    import sys
    from types import ModuleType
    asp = ModuleType("aspecto")
    asp.materiales = lambda a, estilo, resaltado, sufijo="": (a.get("cinta"), estilo, resaltado, sufijo)
    monkeypatch.setitem(sys.modules, "aspecto", asp)
    monkeypatch.setattr(sys, "path", list(sys.path))
    m = importlib.util.spec_from_file_location("cuerda_33_prueba", RAIZ / A.GUION_CUERDA)
    m.loader.exec_module(importlib.util.module_from_spec(m))
    a = {"cinta": "blanca", "cintas": {"crema": "marino"}}
    assert asp.materiales(a, "crema", "r", "-1") == ("marino", "crema", "r", "-1")
    assert asp.materiales(a, "real", "r") == ("blanca", "real", "r", "")
    assert asp.materiales({}, "crema", "r")[0] is None and a["cinta"] == "blanca"


def test_el_fondo_no_cuenta_la_camara_del_final_que_se_mueve(monkeypatch):
    """La C (Gabriel, 2 dic): la cámara del final se aleja más que la del cierre. En el campamento el fondo no se dibuja, y
    cuenta como cuando el final era quieto, con la cámara del último cuadro del cierre: la huella de la escena no cambia."""
    import nudos.aspecto as AS
    from nudos import montaje as MO
    monkeypatch.setattr(AS, "lote_video", lambda escena, az: {"motor": "m", "ajustes": {}, "aspecto": {}})
    x = np.linspace(0, 12, 61)
    X = np.column_stack([x, 0 * x, 0 * x])

    def cam(d, fov=30.0):
        return {"pos": np.array([6.0, -d, 0.6 * d]), "target": np.array([6.0, 0.0, 0.0]), "fov": fov, "aspecto": 16 / 9}

    def montaje(final, tipo, otra=None):
        cs = [cam(90.0 + j) for j in range(20)] + final       # el cierre ya agranda el fondo: cuenta cuál es la cámara
        if otra is not None:
            cs[5] = otra
        cuadros = [V.Cuadro(X, 1, "pausa", None, camara=c, escena="campamento") for c in cs]
        planos = [MO.Plano("cierre", "campamento", "cierre", 0, 20), MO.Plano("cierre", "campamento", tipo, 20, 50)]
        return SimpleNamespace(formato="previa", cuadros=cuadros, planos=planos)

    modelo = SimpleNamespace(spec=SimpleNamespace(slug="ocho", cuerdas=[]))
    sigue = [cam(109.0 + 4 * j) for j in range(1, 31)]                 # la C: se aleja hasta 229
    quieto, movido = montaje([cam(109.0, 40.0)] * 30, "quieto"), montaje(sigue, "final")  # hoy: el último del cierre, abierto
    a, b = (A.info_escena(modelo, m, "campamento", []) for m in (quieto, movido))
    assert a["fondo"] == b["fondo"] and a["base"] == b["base"]
    # Contándola, sí cambiaba; y el fondo sigue encerrando las demás cámaras de la escena.
    assert A.info_escena(modelo, montaje(sigue, "quieto"), "campamento", [])["fondo"]["radio"] > a["fondo"]["radio"]
    assert A.info_escena(modelo, montaje(sigue, "final", otra=cam(300.0)), "campamento", [])["fondo"]["radio"] > a["fondo"]["radio"]
    # El refuerzo de cabo se abre desde otro lado (Gabriel, 23 dic) y el sol se queda donde lo ponía la primera cámara de antes.
    otra = montaje([cam(109.0, 40.0)] * 30, "quieto")
    otra.cuadros[0].camara = {**cam(90.0), "pos": np.array([40.0, -83.0, 54.0])}
    assert A.info_escena(modelo, otra, "campamento", [])["base"] != a["base"]
    otra.sol_de = cam(90.0)
    assert A.info_escena(modelo, otra, "campamento", [])["base"] == a["base"]


def test_el_motor_no_cambia_de_huella():
    """Lo que cambia en la 28 no está en el cierre del atado (codigo_atar, 5b988b600b8b2c9c el 1 dic): nada se ata otra vez."""
    from nudos import cache
    cierre = {Path(r).resolve() for r in cache.cierre("nudos.animar").values()}
    for f in ("nudos/aspecto.py", "nudos/armado.py", "nudos/video.py", "nudos/blender.py"):
        assert (RAIZ / f).resolve() not in cierre, f
    assert all("render" not in Path(r).parts for r in cierre)


def _hacer_de_mentira(tmp_path, monkeypatch, duracion: float = 50.0, veces: int = 1, solo=None):
    """`armado.hacer` con la previa y el reel, sin atar, montar ni dibujar: las pistas, lo pegado y los avisos."""
    from nudos import guion as G
    from nudos import mezcla as MZ
    from nudos import montaje as MO
    from nudos import prueba_atar
    # hacer() pone NUDOS_MOTOR=1 en el entorno: así vuelve a como estaba al terminar, y las pruebas que siguen en el
    # mismo proceso no construyen con el motor.
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    monkeypatch.setattr(V, "atar", lambda m: ([], None))
    monkeypatch.setattr(V, "errores", lambda m, aviso=None: None)
    monkeypatch.setattr(V, "practica", lambda m, aviso=None, mover_tela=True: None)
    monkeypatch.setattr(V, "carpeta_videos", lambda slug=None: tmp_path)
    monkeypatch.setattr(G, "revisado", lambda spec: [])
    monkeypatch.setattr(G, "reel", lambda spec, por_que=False: [])
    monkeypatch.setattr(MO, "voces", lambda partes, aviso=None: {})
    mo = SimpleNamespace(capitulos=[("apertura", 0.0, 1.0)], pasos=[], golpe=None, dichos=[], planos=[],
                         duracion=duracion)
    monkeypatch.setattr(MO, "montar", lambda *a, **k: mo)
    monkeypatch.setattr(MO, "montar_reel", lambda *a, **k: mo)
    monkeypatch.setattr(MO, "camara_por_plano", lambda mo: {})
    monkeypatch.setattr(MO, "srt", lambda dichos: "")
    monkeypatch.setattr(MO, "youtube", lambda mo, spec: "")
    monkeypatch.setattr(prueba_atar, "mallas_anfitrion", lambda m: [])
    dibujos, pistas, pegados, avisos = [], [], [], []
    monkeypatch.setattr(A, "armar", lambda modelo, mo, salida, mallas, aviso: (dibujos.append(salida), {"segundos": 1.0})[1])
    monkeypatch.setattr(A, "pista", lambda modelo, mo, mallas, aviso: (pistas.append(1), SimpleNamespace(
        lufs=-14.0, pico=-1.5, ambiente="", viento=""))[1])

    def pegar(salida, p):
        pegados.append(salida)
        Path(salida).write_bytes(b"video")
    monkeypatch.setattr(MZ, "pegar", pegar)
    modelo = SimpleNamespace(spec=SimpleNamespace(slug="as-de-guia"), fallas=[])
    for _ in range(veces):
        A.hacer(modelo, previa=True, solo=solo, aviso=lambda *a: avisos.append(str(a[0]) if a else ""))
    return pistas, pegados, avisos


def test_el_audio_se_vuelve_a_pegar_aunque_la_imagen_ya_este_armada(tmp_path, monkeypatch):
    """`python -m nudos video` (armado.hacer) arma la imagen, que se salta si ya está, y en cada corrida vuelve a hacer la
    pista con el código de hoy (nudos/mezcla.py, foley.py, musica.py, ambiente.py y rafagas.py) y la pega: un cambio de la
    mezcla llega al video sin dibujar nada. No hay firma del audio que lo salte (la de `video_pasos` es de los videos de T18)."""
    pistas, pegados, _ = _hacer_de_mentira(tmp_path, monkeypatch, veces=2)
    assert len(pistas) == len(pegados) == 4 and len(set(pegados)) == 2


def test_la_previa_hace_solo_el_formato_que_se_le_pide(tmp_path, monkeypatch):
    """`--previa --solo vertical` dibujaba también el video entero (27 dic: 15 min de más en el arnés de hombre)."""
    for solo, nombres in ((None, ["as-de-guia-previa.mp4", "as-de-guia-previa-vertical.mp4"]),
                          ("horizontal", ["as-de-guia-previa.mp4"]), ("vertical", ["as-de-guia-previa-vertical.mp4"])):
        _, pegados, _ = _hacer_de_mentira(tmp_path, monkeypatch, solo=solo)
        assert [p.name for p in pegados] == nombres, solo


def test_un_reel_de_mas_de_90_s_se_avisa(tmp_path, monkeypatch):
    """Los reels duran lo que necesita el nudo (Gabriel, 23 dic: «Más largos»), y el más largo de los 33 dura 77 s: con más de
    90, `python -m nudos video` lo avisa y lo hace igual. El video no lleva aviso, dure lo que dure."""
    from nudos import guion as G
    assert G.REEL_LARGO == 90.0
    for duracion, cuantos in ((77.0, 0), (90.0, 0), (96.4, 1)):
        _, pegados, avisos = _hacer_de_mentira(tmp_path, monkeypatch, duracion)
        largos = [a for a in avisos if "reel largo" in a]
        assert len(pegados) == 2 and len(largos) == cuantos, duracion
        assert all("dura 96 s" in a and "más de 90" in a for a in largos)


# --------------------------------------------------------------------------
# E: el avance de la cola (nudos/avance.py)
# --------------------------------------------------------------------------
class Reloj:
    """Un reloj de mentira: empieza el 3 dic de 2026 a las 6:00 y avanza cuando se le dice."""

    def __init__(self):
        self.t = datetime.datetime(2026, 12, 3, 6, 0).timestamp()

    def __call__(self):
        return self.t


def pantalla(texto: str) -> list[str]:
    """Lo que queda en una terminal después de escribirle `texto`: entiende subir n líneas (ESC [ n F) y borrar de ahí
    hasta el final (ESC [ J). Lo demás se escribe tal cual."""
    lineas, y = [""], 0
    for trozo in re.split(r"(\x1b\[\d*F|\x1b\[J|\n)", texto):
        if trozo == "\n":
            y += 1
            if y == len(lineas):
                lineas.append("")
        elif re.fullmatch(r"\x1b\[\d*F", trozo):
            y = max(0, y - int(trozo[2:-1] or 1))
        elif trozo == "\x1b[J":
            del lineas[y + 1:]
            lineas[y] = ""
        else:
            lineas[y] += trozo
    return lineas[:-1] if lineas[-1] == "" else lineas


@pytest.fixture
def avance(tmp_path):
    def hacer(slugs=("amarre-cuadrado", "eslinga-de-andamio"), terminal=True):
        reloj, salida = Reloj(), io.StringIO()
        return AV.Avance(list(slugs), tmp_path, salida=salida, terminal=terminal, reloj=reloj), reloj, salida
    return hacer


def empezar(av, formatos=("horizontal",), i=0):
    av.marcar("nudo", i=i)
    av.marcar("formatos", lista=list(formatos))
    av.marcar("formato", formato=formatos[0])


def cuadros(av, reloj, n, seg):
    for _ in range(n):
        reloj.t += seg
        av.marcar("cuadro")


def test_en_una_terminal_el_avance_se_reescribe_en_su_lugar_y_los_hechos_quedan_arriba(avance):
    av, reloj, salida = avance()
    empezar(av)
    av("  amarre-cuadrado: atando el error con el motor")
    av.marcar("dibujo", cuadros={"estudio": 100}, tramos=4, hechos=1)
    av.marcar("seccion", nombre="amarre-cuadrado, horizontal, estudio (paso a paso)", tipo="estudio", total=100)
    cuadros(av, reloj, 30, 20.0)
    av.marcar("tramo", k=1)
    cuadros(av, reloj, 30, 20.0)
    assert pantalla(salida.getvalue()) == [
        "  amarre-cuadrado: atando el error con el motor",
        "  amarre-cuadrado, 4K: tramo 2 de 4 listo",
        "[nudo 1 de 2] amarre-cuadrado · 4K · estudio (paso a paso)",
        "  cuadros 60 de 100 (60,00 %) · tramo 3 de 4 · 20,0 s por cuadro",
        # A las 6:20, faltan 40 cuadros a 20 s (6:33:20, medida); el nudo que sigue, lo mismo que este (estimada).
        "  este nudo termina hacia las 6:35 · la cola, hacia las 7:05 (estimada)"]
    # Al terminar la cola, el bloque se borra: quedan solo los hechos.
    av.marcar("fin")
    assert pantalla(salida.getvalue()) == ["  amarre-cuadrado: atando el error con el motor",
                                           "  amarre-cuadrado, 4K: tramo 2 de 4 listo"]


def test_en_una_terminal_no_se_redibuja_mas_de_una_vez_por_segundo(avance, monkeypatch):
    monkeypatch.setattr(AV.shutil, "get_terminal_size", lambda *a, **k: os.terminal_size((40, 20)))
    av, reloj, salida = avance()
    empezar(av)
    av.marcar("dibujo", cuadros={"estudio": 1000}, tramos=4, hechos=0)
    av.marcar("seccion", nombre="estudio", tipo="estudio", total=1000)
    antes = salida.getvalue().count("\x1b[J")
    cuadros(av, reloj, 1000, 0.01)       # 10 s
    assert 8 <= salida.getvalue().count("\x1b[J") - antes <= 11
    # Una línea más ancha que la terminal se corta: si no, daría dos y el bloque ya no se borraría entero.
    assert all(len(l) <= 39 for l in pantalla(salida.getvalue()))


def test_fuera_de_una_terminal_salen_pocas_lineas_y_ningun_codigo(avance):
    av, reloj, salida = avance(terminal=False)
    empezar(av)
    av.marcar("dibujo", cuadros={"estudio": 600}, tramos=6, hechos=0)
    av.marcar("seccion", nombre="amarre-cuadrado, horizontal, estudio (paso a paso)", tipo="estudio", total=600)
    for k in range(6):
        cuadros(av, reloj, 100, 2.0)
        av.marcar("tramo", k=k)
    av.marcar("seccion_lista")
    texto = salida.getvalue()
    assert "\x1b" not in texto and "\r" not in texto
    lineas = texto.splitlines()
    avances = [l for l in lineas if l.startswith("[nudo")]
    assert 19 <= len(avances) <= 22, "una por minuto en 20 min"
    assert [l for l in lineas if not l.startswith("[nudo")] == [
        *(f"  amarre-cuadrado, 4K: tramo {k} de 6 listo" for k in range(1, 7)),
        "  amarre-cuadrado, 4K, estudio (paso a paso): 600 cuadros en 20 min (2,0 s por cuadro)"]
    assert avances[-1] == ("[nudo 1 de 2] amarre-cuadrado · 4K · estudio (paso a paso) · cuadros 600 de 600 (100,00 %) · "
                           "tramo 6 de 6 · 2,0 s por cuadro · este nudo termina hacia las 6:20 · la cola, hacia las 6:40 "
                           "(estimada)")


def test_la_hora_de_fin_sale_de_lo_medido_y_lo_que_no_se_midio_se_dice_estimado(avance):
    av, reloj, _ = avance(("amarre-cuadrado",))
    empezar(av, ("horizontal", "vertical"))
    assert av.bloque()[2] == "  todavía no hay con qué calcular cuándo termina"
    av.marcar("dibujo", cuadros={"estudio": 100, "practica": 50}, tramos=5, hechos=0)
    av.marcar("seccion", nombre="estudio", tipo="estudio", total=100)
    cuadros(av, reloj, 50, 2.0)
    # El estudio, a lo medido; «En la práctica», que no arrancó, al mismo paso (estimada); del reel no hay nada: no hay
    # hora del nudo.
    f = av.fines()
    assert f["formato"] == reloj.t + 50 * 2 + 50 * 2 and f["formato_estimada"]
    assert f["nudo"] is None and f["sin_medir"] == ["vertical"]
    assert av.bloque()[2] == "  el 4K termina hacia las 6:05 (estimada) · el reel, todavía sin medir"
    cuadros(av, reloj, 50, 2.0)
    av.marcar("seccion_lista")
    av.marcar("seccion", nombre="En la práctica", tipo="practica", total=50)
    cuadros(av, reloj, 10, 6.0)
    # Ya todo a lo medido: se corrige sola, y ya no es estimada.
    f = av.fines()
    assert f["formato"] == reloj.t + 40 * 6 and not f["formato_estimada"]
    cuadros(av, reloj, 40, 6.0)
    av.marcar("seccion_lista")
    reloj.t += 700           # el video, el audio y el visor: con los 500 s de dibujo, 20 min
    av.marcar("formato_listo")
    av.marcar("formato", formato="vertical")
    av.marcar("dibujo", cuadros={"estudio": 30}, tramos=1, hechos=0)
    av.marcar("seccion", nombre="estudio", tipo="estudio", total=30)
    cuadros(av, reloj, 30, 1.0)
    av.marcar("seccion_lista")
    av.marcar("formato_listo")
    av.marcar("nudo_listo", ok=True)
    av.marcar("fin")
    medidas = json.loads(av.ruta.read_text(encoding="utf-8"))["medidas"]
    assert medidas["cuadro"] == {"horizontal/estudio": [2.0], "horizontal/practica": [6.0], "vertical/estudio": [1.0]}
    assert medidas["formato"] == {"horizontal": [20.0], "vertical": [0.5]} and medidas["nudo"] == {"horizontal+vertical": [20.5]}
    # La corrida siguiente estima desde el principio con lo de esta, y lo dice.
    otro, reloj, _ = avance(("amarre-cuadrado", "eslinga-de-andamio", "as-de-guia"))
    otro.marcar("nudo", i=0)
    otro.marcar("formatos", lista=["horizontal", "vertical"])
    f = otro.fines()
    assert (f["nudo"], f["cola"]) == (reloj.t + 20.5 * 60, reloj.t + 3 * 20.5 * 60) and f["nudo_estimada"] and f["cola_estimada"]
    # Un formato que no dibujó nada (ya estaba armado) no cuenta como medida.
    otro.marcar("formato", formato="horizontal")
    otro.marcar("dibujo", cuadros={}, tramos=25, hechos=25)
    reloj.t += 60
    otro.marcar("formato_listo")
    assert otro.medidas["formato"]["horizontal"] == [20.0]


def test_el_archivo_tiene_lo_mismo_que_la_linea_y_nunca_queda_a_medias(avance, monkeypatch):
    av, reloj, _ = avance()
    empezar(av)
    av.marcar("dibujo", cuadros={"estudio": 80, "practica": 20}, tramos=4, hechos=1)
    av.marcar("seccion", nombre="amarre-cuadrado, horizontal, En la práctica", tipo="practica", total=20)
    cuadros(av, reloj, 10, 3.0)
    av("  un hecho")
    d = json.loads(av.ruta.read_text(encoding="utf-8"))
    assert {k: d[k] for k in ("nudo", "nudo_n", "nudos", "formato", "formato_nombre", "seccion", "cuadros", "tramos",
                              "segundos_por_cuadro", "terminado", "ultimo_hecho")} == {
        "nudo": "amarre-cuadrado", "nudo_n": 1, "nudos": 2, "formato": "horizontal", "formato_nombre": "4K",
        "seccion": "En la práctica", "cuadros": {"hechos": 10, "total": 100, "porcentaje": 10.0}, "tramos": {"hechos": 1, "total": 4},
        "segundos_por_cuadro": 3.0, "terminado": False, "ultimo_hecho": "un hecho"}
    assert d["linea"] == av.linea() and d["actualizado"] == "2026-12-03T06:00:30"
    assert d["fin_formato"] and d["fin_formato_estimada"] and d["fin_nudo"] == d["fin_formato"]
    assert [p.name for p in av.ruta.parent.iterdir()] == ["avance.json"]
    # Si alguien lo tiene abierto justo al reemplazarlo, se queda el de antes, entero, y el video sigue.
    antes = av.ruta.read_text(encoding="utf-8")

    def ocupado(*a):
        raise PermissionError("abierto")
    monkeypatch.setattr(AV.os, "replace", ocupado)
    monkeypatch.setattr(AV.time, "sleep", lambda s: None)
    av("  otro hecho")
    assert av.ruta.read_text(encoding="utf-8") == antes and [p.name for p in av.ruta.parent.iterdir()] == ["avance.json"]


def test_las_horas_se_dicen_como_las_diria_gabriel():
    ahora = datetime.datetime(2026, 12, 3, 6, 0).timestamp()
    en = lambda **k: (datetime.datetime(2026, 12, 3, 6, 0) + datetime.timedelta(**k)).timestamp()   # noqa: E731
    assert AV.hora(en(minutes=41), ahora) == "hacia las 6:40"
    assert AV.hora(en(hours=7, minutes=13), ahora) == "hacia las 13:10"
    assert AV.hora(en(hours=19, minutes=12), ahora) == "mañana hacia la 1:00"
    assert AV.hora(en(days=2, hours=3, minutes=20), ahora) == "el sábado 5 hacia las 9:30"
    assert (AV.numero(15000), AV.decimal(2.14), AV.duracion(3900)) == ("15 000", "2,1", "1 h 5 min")


def test_el_porcentaje_va_con_dos_decimales_en_la_linea_y_en_el_archivo(avance):
    """Gabriel, 3 dic: «con 2 decimales está bien». Hacia abajo: a un cuadro del final no dice 100,00."""
    av, reloj, salida = avance(terminal=False)
    empezar(av)
    av.marcar("dibujo", cuadros={"estudio": 15000}, tramos=25, hechos=16)
    av.marcar("seccion", nombre="En la práctica", tipo="practica", total=15000)
    cuadros(av, reloj, 9840, 0.01)
    av("  un hecho")                      # el archivo se reescribe con cada hecho
    assert "cuadros 9 840 de 15 000 (65,60 %)" in av.bloque()[1] and "(65,60 %)" in av.linea()
    assert json.loads(av.ruta.read_text(encoding="utf-8"))["cuadros"]["porcentaje"] == 65.6
    cuadros(av, reloj, 5159, 0.0)
    assert "(99,99 %)" in av.bloque()[1]
    cuadros(av, reloj, 1, 0.0)
    assert "(100,00 %)" in av.bloque()[1] and av.datos()["cuadros"]["porcentaje"] == 100.0
    assert (AV.porcentaje(1, 3), AV.porcentaje(2, 3), AV.porcentaje(0, 0)) == (33.33, 66.66, 100.0)


@con_ffmpeg
def test_el_armado_le_dice_al_avance_lo_que_falta_por_tipo_y_cada_tramo(video, avance):
    av, reloj, salida = avance(("x",), terminal=False)
    empezar(av, ("previa",))
    # Los cuadros 20 a 33 son de «En la práctica»: r-010 a r-016.
    video.armar("previa", aviso=av, planos=[SimpleNamespace(tipo="practica", desde=20, hasta=34)])
    assert av.dibujo["total"] == {"estudio": 10, "practica": 7} and av.dibujo["tramos_hechos"] == 4
    assert [l for l in salida.getvalue().splitlines() if "tramo" in l and "listo" in l] == [
        f"  x, previa: tramo {k} de 4 listo" for k in range(1, 5)]
    # Ya armado: nada que dibujar.
    video.armar("previa", aviso=av)
    assert av.bloque()[1] == "  nada que dibujar · tramo 4 de 4"


def test_los_cuadros_se_cuentan_en_el_avance_y_se_dibuja_lo_mismo(estudio, blenders, avance):
    hacer, correr = estudio
    pend = hacer(2 * A.TANDA + 7)
    avisos = []
    con_print = blenders()
    correr(pend, 2, avisos.append)
    antes = sorted((t["salida"], json.dumps(t["camara"]), t["foco"]) for b in con_print.abiertos for t in b.trabajos)
    for p in pend:
        p[0].unlink()
    av, reloj, salida = avance(("x",), terminal=False)
    empezar(av, ("previa",))
    con_avance = blenders()
    correr(pend, 2, av)
    assert sorted((t["salida"], json.dumps(t["camara"]), t["foco"]) for b in con_avance.abiertos for t in b.trabajos) == antes
    # Con print, como antes: una línea cada AVISO_CADA cuadros. Con el avance, la sección cuenta y al final se dice.
    assert sum("/23 cuadros (" in a for a in avisos) == 3
    assert [l for l in salida.getvalue().splitlines() if not l.startswith("[")] == [
        "  x, previa, prueba: 23 cuadros en 0 s (0,0 s por cuadro)"]


def test_la_cola_anota_lo_de_siempre_y_deja_el_avance_terminado(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    monkeypatch.setattr(V, "carpeta_videos", lambda slug=None: tmp_path)
    monkeypatch.setattr(V, "preparar", lambda slug: SimpleNamespace(slug=slug))
    monkeypatch.setattr(V, "adelantar", lambda slug, aviso: True)      # la 33: sin el otro proceso

    def video(modelo, previa, solo, aviso, estimadas, con_ondas):
        aviso(f"  {modelo.slug}: un hecho")
        if modelo.slug == "malo":
            raise V.VideoError("se cayó\nBlender")
        return {"horizontal": {"segundos": 1.0}}
    monkeypatch.setattr(V, "video", video)
    assert V.cola(["bueno", "malo"]) == 1
    fuera = capsys.readouterr().out
    assert "\x1b" not in fuera and "  bueno: un hecho" in fuera
    anotado = (tmp_path / "cola.txt").read_text(encoding="utf-8").splitlines()
    assert anotado[1].endswith("cola de 2 nudos: bueno malo") and "bueno: listo en 0 min (horizontal 1.0 s)" in anotado[2]
    assert "malo: FALLÓ en 0 min: se cayó | Blender" in anotado[3] and anotado[4].endswith("cola terminada, 1 con fallas")
    d = json.loads((tmp_path / "avance.json").read_text(encoding="utf-8"))
    assert d["terminado"] and not d["cortada"] and d["linea"] == ""

    def cortado(*a, **k):
        raise KeyboardInterrupt
    monkeypatch.setattr(V, "video", cortado)
    with pytest.raises(KeyboardInterrupt):
        V.cola(["bueno"])
    d = json.loads((tmp_path / "avance.json").read_text(encoding="utf-8"))
    assert d["terminado"] and d["cortada"]


# --------------------------------------------------------------------------
# La malla según el tamaño del cuadro (la mejora 29)
# --------------------------------------------------------------------------
def test_la_previa_lleva_la_malla_chica_y_lo_demas_la_de_siempre():
    from nudos import blender as B
    # Gabriel, 1 dic: «Solo en la previa». La previa vertical, el 4K y el reel, con la de siempre.
    assert A.TRENZA == {"previa": (3, 48)}
    assert set(A.TRENZA) <= set(V.FORMATOS)
    assert (B.TRENZA_SUB, B.TRENZA_LADOS) == (5, 96)


@pytest.mark.parametrize("trenza,sub,lados", [(None, 5, 96), ((3, 48), 3, 48)])
def test_las_mallas_del_estudio_van_con_la_trenza_que_se_pide(estudio, blenders, tmp_path, trenza, sub, lados):
    from nudos import blender as B
    hacer, _ = estudio
    pend = hacer(3)
    blenders(guarda_mallas(tmp_path / "mallas"))
    info = {"mesa": {}, "fondo": {}, "luz": {}, "ajustes": {}, "motor": "BLENDER_EEVEE", "aspecto": {}, "estilo": "real",
            "resaltado": "real-ambar"}
    A.blender(pend, info, (64, 36), 60, 8, 0.2, True, [], lambda *_: None, "prueba", 1, trenza=trenza)
    n = len(pend[0][1].X)
    nd = (n - 1) * sub + 1
    anillos, _ = B.TAPA_TRENZA
    for f in sorted((tmp_path / "mallas").iterdir()):
        with np.load(f) as z:
            assert z["vertices"].shape == (nd * lados + 2 * anillos * lados, 3), f.name


def test_la_huella_de_la_previa_cambia_y_la_del_4k_no():
    from nudos import blender as B
    from nudos.video import CODIGO_RENDER, CYCLES, FORMATOS, GPU_VIDEO, PUNTA, _codigo, _huella
    info = {"estilo": "real", "escena": "estudio", "base": "no cuenta"}
    mallas = [{"rol": "madera", "pos": [0.0, 1.0]}]

    def antes(formato):
        # La de main antes de la 29 (con la GPU de la 28): la de los cuadros del 4K de los pilotos.
        F = FORMATOS[formato]
        return _huella(mallas, F["muestras"], F["tam"], _codigo(*CODIGO_RENDER), B.APLASTAR, CYCLES, PUNTA, "tapas", "sigma",
                       {k: v for k, v in info.items() if k != "base"}, "T22b", GPU_VIDEO)
    for formato in FORMATOS:
        assert (A._base(formato, mallas, info) == antes(formato)) == (formato not in A.TRENZA), formato


@pytest.mark.parametrize("formato,trenza", [("previa", (3, 48)), ("previa-vertical", None), ("horizontal", None),
                                            ("vertical", None)])
def test_los_quietos_y_los_que_se_mueven_piden_la_trenza_de_su_formato(formato, trenza, monkeypatch):
    pedidas = []
    monkeypatch.setattr(A, "blender", lambda *a, **k: pedidas.append(k.get("trenza", "falta")))
    monkeypatch.setattr(A, "_dibujar_practica", lambda *a, **k: None)
    x = np.linspace(0, 12, 61)
    cam = V.toma(np.column_stack([x, 0 * x, 0 * x]), 0.7, 0.0, 16 / 9)
    X = np.column_stack([x, 0 * x, 0 * x])
    cuadros = [V.Cuadro(X, 1, "pasar", None, camara=cam) for _ in range(2)]
    plano = SimpleNamespace(tipo="pasos", desde=0, hasta=2, escena="estudio", utileria=None, cuerpos=False, clave="",
                            capitulo="pasos")
    mo = SimpleNamespace(formato=formato, planos=[plano], cuadros=cuadros, h=0.2)
    quieto = SimpleNamespace(escena="estudio", X=X, resaltado=None, camara=cam, visible=None, mallas=None)
    quietos = {"q": {"ruta": Path("q.tif"), "quieto": quieto, "escala": 1.0, "foco": 1.0}}
    rr = [Path("a.tif"), Path("b.tif")]
    escenas = {"estudio": {"base": "b", "luz": {}}}
    modelo = SimpleNamespace(spec=SimpleNamespace(slug="x", plantilla=None))
    A._dibujar_lo_que_falta(modelo, mo, [], rr, quietos, escenas, {Path("q.tif"), *rr}, lambda *_: None, {})
    assert pedidas == [trenza, trenza]


# --------------------------------------------------------------------------
# El sol de lado en la apertura (Gabriel, 23 dic: «Sí, sol de lado»)
# --------------------------------------------------------------------------
def _con_apertura(slug: str, monkeypatch):
    """La apertura, los pasos y el cierre de un nudo, con los mismos cuadros en la apertura y en el cierre."""
    from dataclasses import replace
    from nudos import montaje as MO
    from nudos.aspecto import VIDEO, ajustes_aspecto
    from nudos.spec import cargar
    X = np.column_stack([np.linspace(0.0, 20.0, 60), np.zeros(60), np.full(60, 0.5)])
    cam, n = V.toma(X, 0.7, 0.0, 16 / 9), 4
    cs = [V.Cuadro(X, 0, "pausa", None, camara=cam) for _ in range(n)]
    for c in cs:
        c.escena = "campamento"
    pasos = [replace(c, escena="estudio") for c in cs]
    planos = [MO.Plano("apertura", "campamento", "orbita", 0, n), MO.Plano("pasos", "estudio", "pasos", n, 2 * n),
              MO.Plano("cierre", "campamento", "cierre", 2 * n, 3 * n)]
    monkeypatch.setattr("nudos.recursos.recurso", lambda nombre: nombre)      # sin la carpeta recursos/ también
    aspecto = ajustes_aspecto(VIDEO["campamento"], 0.4)
    infos = {"campamento": {"luz": {"escala": 1.0}, "aspecto": aspecto, "base": "c"},
             "estudio": {"luz": {"escala": 1.0}, "aspecto": {}, "base": "e"}}
    monkeypatch.setattr(A, "info_escena", lambda m, mo, e, mallas: dict(infos[e]))
    monkeypatch.setattr("nudos.aspecto.focos", lambda lista, fps: [1.0] * len(lista))
    quieto = MO.Quieto(X, cam, "campamento", None, None, None, 1.0)
    mo = SimpleNamespace(formato="previa", planos=planos, cuadros=[*cs, *pasos, *cs], quietos={"seguridad": quieto}, h=0.2)
    return SimpleNamespace(spec=cargar(slug)), mo, infos, n


@pytest.mark.parametrize("az", [0.0, 0.7, -2.9])
def test_el_sol_de_la_apertura_queda_a_55_grados_de_la_camara(az, monkeypatch):
    from nudos import aspecto as AS
    from nudos.spec import cargar
    monkeypatch.setattr("nudos.recursos.recurso", lambda nombre: nombre)
    hoy = AS.ajustes_aspecto(AS.VIDEO["campamento"], az)
    giro = A._cielo(cargar("ballestrinque"), {"campamento": {"aspecto": hoy}}, SimpleNamespace(capitulo="apertura", escena="campamento"))
    monkeypatch.setattr(AS, "SOL_CAMPAMENTO", -55.0)
    lado = AS.ajustes_aspecto(AS.VIDEO["campamento"], az)
    # El mismo cielo que daría el campamento entero con el sol de lado, y ninguna otra diferencia.
    assert abs(np.angle(np.exp(1j * (giro - lado["hdri_giro"])))) < 1e-9
    assert {k for k in hoy if hoy[k] != lado[k]} == {"hdri_giro"}


def test_el_sol_del_refuerzo_va_a_la_izquierda_de_la_mitad_de_su_apertura(monkeypatch):
    # Abre desde el otro lado, y el sol de la escena se cuenta desde la cámara de antes (`Montaje.sol_de`).
    from nudos import aspecto as AS, montaje as MO
    from nudos.spec import cargar
    monkeypatch.setattr("nudos.recursos.recurso", lambda nombre: nombre)
    cam = lambda az: {"pos": [math.sin(az), -math.cos(az), 1.0], "target": [0.0, 0.0, 0.0]}       # noqa: E731
    mo = SimpleNamespace(sol_de=cam(0.3), cuadros=[SimpleNamespace(camara=cam(2.9 + 0.01 * i)) for i in range(20)])
    escenas = {"campamento": {"aspecto": AS.ajustes_aspecto(AS.VIDEO["campamento"], 0.3)}}
    giro = A._cielo(cargar("refuerzo-de-cabo"), escenas, MO.Plano("apertura", "campamento", "orbita", 0, 20), mo)
    monkeypatch.setattr(AS, "SOL_CAMPAMENTO", -55.0)
    lado = AS.ajustes_aspecto(AS.VIDEO["campamento"], 3.0)["hdri_giro"]
    assert abs(np.angle(np.exp(1j * (giro - lado)))) < 1e-9


def test_el_cuadro_quieto_con_el_firme_largo_tiene_su_ruta(monkeypatch):
    """En los nudos de `video.FIRME_SIGUE`, el render del cuadro quieto lleva en su clave el firme que se dibuja de más: sin
    esto, la previa de la vuelta de braza caía antes de su primer cuadro (25 dic)."""
    m, mo, _, _ = _con_apertura("vuelta-de-braza", monkeypatch)
    q = mo.quietos["seguridad"]
    sin = A.rutas(m, mo, [], Path("x"))[1]["seguridad"]["ruta"]
    lejos = np.asarray(q.X, float)[0, :2] - 8.0 * (np.asarray(q.X, float)[1] - np.asarray(q.X, float)[0])[:2] / mo.h
    q.firme = lejos
    con = A.rutas(m, mo, [], Path("x"))[1]["seguridad"]["ruta"]
    q.firme = lejos + (lejos - np.asarray(q.X, float)[0, :2])
    assert len({sin, con, A.rutas(m, mo, [], Path("x"))[1]["seguridad"]["ruta"]}) == 3


def test_el_cierre_el_final_y_la_seguridad_llevan_el_sol_de_lado(monkeypatch):
    """25 dic: a contraluz, la cuerda del cierre y la de «Seguridad» se veían casi negras. El final sigue la toma del cierre, y
    la luz no salta. En los que tienen su 4K hecho y en los amarres, el sol de siempre."""
    from nudos import montaje as MO
    m, mo, infos, n = _con_apertura("ocho", monkeypatch)
    X, q = mo.cuadros[0].X, mo.quietos["seguridad"]
    def cuadro(az, **k):       # noqa: E306
        c = V.Cuadro(X, 0, "pausa", None, camara=V.toma(X, 0.7, az, 16 / 9), **k)
        c.escena = "campamento"
        return c
    mo.cuadros[2 * n:] = [cuadro(2.0 + 0.01 * i) for i in range(2 * n)] + [cuadro(-1.0, quieto="seguridad")] * n
    q.camara = mo.cuadros[-1].camara
    mo.planos += [MO.Plano("cierre", "campamento", "final", 3 * n, 4 * n), MO.Plano("seguridad", "campamento", "quieto", 4 * n, 5 * n, "seguridad")]
    con, quietos, escenas = A.rutas(m, mo, [], Path("x"))
    dados = {}
    monkeypatch.setattr(A, "cuantos_blender", lambda *a: 1)
    monkeypatch.setattr(A, "blender", lambda pend, i, *a, **k: dados.update({p[0]: i["aspecto"].get("hdri_giro") for p in pend}))
    monkeypatch.setattr(A, "_dibujar_practica", lambda *a: None)
    A._dibujar_lo_que_falta(m, mo, [], con, quietos, escenas, set(con), lambda *_: None, {"error": None})
    hoy, az0 = infos["campamento"]["aspecto"]["hdri_giro"], A._az(mo.cuadros[0].camara)
    for i, az in ((2 * n, 2.02), (3 * n, 2.02), (4 * n, -1.0)):
        assert math.remainder(dados[con[i]] - (hoy + math.radians(-70.0) + az0 - az), 2 * math.pi) == pytest.approx(0.0, abs=1e-6), i
    assert dados[con[2 * n]] == dados[con[4 * n - 1]] and escenas["campamento"]["aspecto"]["hdri_giro"] == hoy
    # El final quieto (el del simple) también lleva el del cierre.
    final = MO.Plano("cierre", "campamento", "quieto", 3 * n, 4 * n, clave="final")
    assert A._cielo(m.spec, escenas, final, mo) == A._cielo(m.spec, escenas, mo.planos[2], mo)
    monkeypatch.setattr(A, "_cielo", lambda *a: None)
    sin = A.rutas(m, mo, [], Path("x"))[0]
    assert sin[n:2 * n] == con[n:2 * n] and not set(sin[2 * n:]) & set(con)
    monkeypatch.undo()
    from nudos.spec import cargar
    hechos = {s for s in (r.stem for r in (RAIZ / "specs").glob("*.yaml"))
              if all(A._cielo(cargar(s), escenas, p, mo) is None for p in mo.planos[2:])}
    assert hechos == {*MO.SEGURIDAD_HECHA, "amarre-diagonal", "amarre-redondo", "amarre-tripode", "eslinga-de-andamio"}


def test_en_la_sombra_del_palo_el_sol_va_del_otro_lado(monkeypatch):
    """25 dic: en la media llave, el palo quedaba entre el sol y el nudo, y los cotes salían casi negros. «Seguridad» y el cierre
    llevan el mismo lado; la apertura sigue con el suyo."""
    from nudos import montaje as MO
    from nudos.spec import cargar
    m, mo, infos, n = _con_apertura("media-llave-y-dos-cotes", monkeypatch)
    mo.planos.append(MO.Plano("seguridad", "campamento", "quieto", 2 * n, 3 * n, "seguridad"))
    giros = {s: [A._cielo(cargar(s), infos, p, mo) for p in mo.planos if p.escena == "campamento"] for s in ("ocho", "media-llave-y-dos-cotes")}
    apertura, cierre, seguridad = np.degrees(np.subtract(giros["ocho"], giros["media-llave-y-dos-cotes"]))
    assert apertura == 0 and cierre == seguridad == pytest.approx(-2 * A.SOL_APERTURA)
    assert not MO.SOL_OTRO_LADO & {*MO.SEGURIDAD_HECHA, "amarre-diagonal", "amarre-redondo", "amarre-tripode"}


@pytest.mark.parametrize("slug", ["ballestrinque"])
def test_solo_la_apertura_lleva_el_sol_de_lado(slug, monkeypatch):
    m, mo, infos, n = _con_apertura(slug, monkeypatch)
    con, quietos, escenas = A.rutas(m, mo, [], Path("x"))
    dados = []
    monkeypatch.setattr(A, "cuantos_blender", lambda *a: 1)
    monkeypatch.setattr(A, "blender", lambda pend, i, *a, **k: dados.append(({p[0] for p in pend}, i["aspecto"].get("hdri_giro"))))
    monkeypatch.setattr(A, "_dibujar_practica", lambda *a: None)
    falta = set(con) | {q["ruta"] for q in quietos.values()}
    A._dibujar_lo_que_falta(m, mo, [], con, quietos, escenas, falta, lambda *_: None, {"error": None})
    hoy, lado = infos["campamento"]["aspecto"]["hdri_giro"], A._cielo(m.spec, escenas, mo.planos[0])
    assert dados == [({quietos["seguridad"]["ruta"]}, hoy), (set(con[:n]), lado), (set(con[n:2 * n]), None), (set(con[2 * n:]), hoy)]
    assert escenas["campamento"]["aspecto"]["hdri_giro"] == hoy         # no toca el de la escena
    # Sin él, la apertura y el cierre, que aquí son iguales, comparten sus renders. Lo demás guarda su nombre.
    monkeypatch.setattr(A, "_cielo", lambda *a: None)
    sin, q, _ = A.rutas(m, mo, [], Path("x"))
    assert sin[:n] == sin[2 * n:] == con[2 * n:] and not set(con[:n]) & set(sin)
    assert con[n:] == sin[n:] and q["seguridad"]["ruta"] == quietos["seguridad"]["ruta"]


def test_la_apertura_de_los_pilotos_no_cambia(monkeypatch):
    from nudos.spec import cargar
    slugs = sorted(r.stem for r in (RAIZ / "specs").glob("*.yaml"))
    assert len(slugs) == 36
    p = SimpleNamespace(capitulo="apertura", escena="campamento")
    giros = {s: A._cielo(cargar(s), {"campamento": {"aspecto": {"hdri_giro": 0.0}}}, p) for s in slugs}
    assert {s for s, g in giros.items() if g is None} == set(A.PILOTOS_HECHOS)
    assert {g for g in giros.values() if g is not None} == {math.radians(-70.0)}      # el del ballestrinque, que ya se eligió
    m, mo, _, _ = _con_apertura("as-de-guia", monkeypatch)
    con = A.rutas(m, mo, [], Path("x"))
    monkeypatch.setattr(A, "_cielo", lambda *a: None)
    assert A.rutas(m, mo, [], Path("x"))[:2] == con[:2]
