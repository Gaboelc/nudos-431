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


def test_cuantos_blender(monkeypatch):
    monkeypatch.delenv("NUDOS_BLENDERS", raising=False)
    libre = {"mb": 11000}
    monkeypatch.setattr(A, "_memoria_libre", lambda: libre["mb"])
    k4, previa, reel = (V.FORMATOS[f]["tam"] for f in ("horizontal", "previa", "vertical"))
    # En 4K, dos en «En la práctica» y uno en lo demás; en lo chico, dos.
    assert [A.cuantos_blender(p, t, 500) for p in (True, False) for t in (k4, previa, reel)] == [2, 2, 2, 1, 2, 2]
    # Con pocos cuadros, uno.
    assert A.cuantos_blender(True, k4, A.MINIMO_DOS - 1) == 1 and A.cuantos_blender(True, k4, A.MINIMO_DOS) == 2
    # Y si no cabe en la tarjeta, también.
    libre["mb"] = 2 * A.MEMORIA[0] - 1
    assert A.cuantos_blender(True, k4, 500) == 1 and A.cuantos_blender(True, previa, 500) == 2
    libre["mb"] = 2 * A.MEMORIA[1] - 1
    assert A.cuantos_blender(True, previa, 500) == 1
    monkeypatch.setenv("NUDOS_BLENDERS", "1")
    libre["mb"] = 11000
    assert A.cuantos_blender(True, k4, 500) == 1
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
    monkeypatch.setattr(A, "blender", lambda pend, info, tam, *a: dados.append((len(pend), tam, a[7:])))
    monkeypatch.setattr(A, "_dibujar_practica", lambda *a: None)
    monkeypatch.setattr("nudos.aspecto.focos", lambda lista, fps: [1.0] * len(lista))
    c = V.Cuadro(np.zeros((4, 3)), 1, "pausa", None, camara={})
    q = SimpleNamespace(escena="estudio", X=c.X, resaltado=None, camara={}, visible=None)
    plano = SimpleNamespace(tipo="pasos", escena="estudio", capitulo="pasos", desde=0, hasta=3, utileria=None, cuerpos=False)
    mo = SimpleNamespace(formato="previa", planos=[plano], cuadros=[c] * 3, h=0.2)
    rr = [Path(f"{i}.tif") for i in range(3)]
    A._dibujar_lo_que_falta(SimpleNamespace(spec=SimpleNamespace(slug="x", plantilla=None)), mo, [], rr,
                            {"q": {"ruta": Path("q.tif"), "escala": 1.1, "quieto": q, "foco": 1.0}}, {"estudio": {}},
                            {*rr, Path("q.tif")}, lambda *_: None, {"error": None})
    assert pedidos == [(False, (960, 540), 3)] and [d[0] for d in dados] == [1, 3]
    assert len(dados[0][2]) == 0 and dados[1][2] == (2,)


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

    def armar(formato="previa"):
        mo = SimpleNamespace(formato=formato, cuadros=[SimpleNamespace(zoom=1.0, quieto=None)] * n, duracion=n / 30, tarjetas=[])
        return A.armar(modelo, mo, tmp_path / "sale" / "x.mp4", [], aviso=lambda *_: None)
    return SimpleNamespace(armar=armar, pasa=pasa, rr=rr, n=n, base=tmp_path, dibujar=dibujar)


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
    for campo in ("color_range", "color_space", "color_transfer", "color_primaries", "pix_fmt", "r_frame_rate", "time_base"):
        pide = lambda f: subprocess.run(["ffprobe", "-v", "error", "-show_entries", f"stream={campo}", str(f)],   # noqa: E731
                                        capture_output=True, text=True).stdout
        assert pide(x) == pide(tmp_path / "antes.mp4"), campo
    # Ya armado: no se vuelve a codificar ni a dibujar nada.
    antes = x.stat().st_mtime_ns
    inf = video.armar()
    assert x.stat().st_mtime_ns == antes and inf["tramos_hechos"] == inf["tramos"] == 4 and video.pasa.count("tarjetas") == 2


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
def test_en_4k_con_tramos_hechos_las_tarjetas_van_antes(video):
    """Sus cuadros ya se borraron: sin las tarjetas no se sabe cuáles sirven, y se volverían a dibujar."""
    (video.base / "c" / "v").mkdir(parents=True)
    (video.base / "c" / "v" / "t0000-otro.mkv").write_bytes(b"x")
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


def test_las_tarjetas_guardadas(tmp_path):
    from nudos import tarjetas as T
    assert T.guardadas("h", tmp_path) is None
    (tmp_path / "indice.json").write_text(json.dumps({"huella": "h", "cuadros": {"0": None, "7": [1, 2, None]}}))
    assert T.guardadas("h", tmp_path) == {0: None, 7: [1, 2, None]} and T.guardadas("otra", tmp_path) is None
    (tmp_path / "indice.json").write_text("{")
    assert T.guardadas("h", tmp_path) is None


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
