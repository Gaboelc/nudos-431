"""Los videos de `prueba-atar` con EEVEE (nudos/previa_rapida.py), con un Blender de mentira."""
import ctypes
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from nudos import armado as A
from nudos import blender as B
from nudos import previa_rapida as R
from nudos import prueba_atar as pa
from nudos import video as V
from nudos.procesos import _EnLinea

H = 0.2
TAM = (64, 36)
LARGO = 60
POPEN = subprocess.Popen
REPARTO = {"cortes": [0, LARGO, 2 * LARGO], "grosores": [1.0, 0.6], "colores": ["azul", "crema"],
           "estilos": ["real", "real-claro"]}


class Pool(_EnLinea):
    """Las mallas, en este proceso."""

    def __init__(self, *_, initializer=None, initargs=(), **__):
        initializer(*initargs)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


class Blenders:
    """En lugar de Popen: el que abre Blender lee su lote, comprueba que estén las mallas y escribe cada cuadro."""

    def __init__(self, cae_en=None):
        self.lotes, self.mallas, self.cae_en = [], [], cae_en

    def __call__(self, orden, **k):
        if orden[0] != "blender":
            return POPEN(orden, **k)
        lote = json.loads(Path(orden[-1]).read_text(encoding="utf-8"))
        self.lotes.append((orden, lote))
        return Falso(self, lote)


def se_lee(ruta) -> bool:
    """Como `seguidos.se_lee`: en Windows, un archivo recién renombrado puede no dejarse abrir por un momento."""
    try:
        with open(ruta, "rb"):
            return True
    except (FileNotFoundError, PermissionError):
        return False


class Falso:
    pid = 0

    def __init__(self, todos, lote):
        self.todos, self.lote, self.codigo = todos, lote, None
        self.stdout = self.lineas()

    def lineas(self):
        import time
        for k, t in enumerate(self.lote["trabajos"]):
            if k == self.todos.cae_en:
                self.codigo = 1
                return
            for m in t["cuerdas"]:
                while not se_lee(m["malla"]):
                    if self.codigo is not None:
                        return
                    time.sleep(0.002)
            self.todos.mallas.append([np.load(m["malla"])["vertices"] for m in t["cuerdas"]])
            Image.new("RGB", (self.lote["ancho"], self.lote["alto"]), (k * 20 % 256, 90, 30)).save(t["salida"])
            yield f"listo: {k} en 0.10 s\n"
        self.codigo = 0

    def poll(self):
        return self.codigo

    def wait(self):
        self.codigo = 1 if self.codigo is None else self.codigo
        return self.codigo

    def kill(self):
        self.codigo = 1


@pytest.fixture
def blenders(monkeypatch):
    monkeypatch.setattr("concurrent.futures.ProcessPoolExecutor", Pool)
    monkeypatch.setattr("nudos.blender.ejecutable", lambda: "blender")
    monkeypatch.delenv("NUDOS_PREVIA", raising=False)

    def poner(cae_en=None):
        b = Blenders(cae_en)
        monkeypatch.setattr(subprocess, "Popen", b)
        return b
    return poner


def cuadros(n: int, cuerdas: int = 1, quietos: int = 0, visible=None) -> list:
    """n cuadros con la cámara que se mueve, y al final `quietos` iguales al último."""
    x = np.arange(LARGO) * H
    out = []
    for i in range(n):
        X = np.vstack([np.column_stack([x, 3.0 * j + 0.05 * i * np.sin(x / 2), 0 * x + 0.5]) for j in range(cuerdas)])
        c = pa.Cuadro(X, 2, "enhebrar", (3.0, 6.0), visible=visible)
        c.camara = pa.toma(X, pa.POLAR, pa.AZ + 0.01 * i, TAM[0] / TAM[1])
        out.append(c)
    return out + [out[-1]] * quietos


def dibuja(cc, salida, reparto=None, dichos=None, mallas=()):
    aviso = (lambda t: None) if dichos is None else dichos.append
    return R.renderizar_cuadros(cc, H, list(mallas), False, salida, TAM, 8, 15, reparto, aviso)


def cuantos_cuadros(video: Path) -> int:
    r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0",
                        str(video)], capture_output=True, text=True)
    return int(r.stdout.strip().strip(","))


con_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="sin ffmpeg")


@con_ffmpeg
def test_una_escena_para_todos_y_los_cuadros_iguales_una_vez(blenders, tmp_path):
    b, dichos = blenders(), []
    out = dibuja(cuadros(12, quietos=5), tmp_path / "x-previa.mp4", dichos=dichos)
    (orden, lote), = b.lotes              # un solo Blender, con una sola escena
    assert out["cuadros"] == 17 and out["dibujados"] == len(lote["trabajos"]) == 12
    assert Path(orden[orden.index("--python") + 1]).name == "video_ajustes.py"
    assert lote["motor"] == "BLENDER_EEVEE" and lote["ajustes"]["muestras"] == 8 and lote["ajustes"]["sin_trazado"]
    assert lote["desenfoque"] is False and all("foco" not in t for t in lote["trabajos"])
    assert len({json.dumps(t["camara"]) for t in lote["trabajos"]}) == 12       # la cámara se mueve
    assert cuantos_cuadros(tmp_path / "x-previa.mp4") == 17
    assert [p.name for p in tmp_path.iterdir()] == ["x-previa.mp4"]             # los cuadros sueltos se borran
    # El avance: cuadro, total y lo que falta.
    assert any("cuadro 1 de 12" in t and "faltan" not in t for t in dichos)     # el primero no dice cuánto falta
    assert "cuadro 12 de 12 (100 %)" in dichos[-1] and "faltan 0 min 00 s" in dichos[-1]


@con_ffmpeg
def test_varias_cuerdas_una_malla_por_cuerda_con_su_grosor_y_su_color(blenders, tmp_path):
    b = blenders()
    dibuja(cuadros(3, cuerdas=2), tmp_path / "x.mp4", REPARTO)
    (_, lote), = b.lotes
    assert [c["estilo"] for c in lote["cuerdas"]] == ["azul", "crema"]       # los de la ficha
    assert all(len(t["cuerdas"]) == 2 for t in lote["trabajos"])
    gruesa, fina = (np.ptp(V_[:, 2]) for V_ in b.mallas[0])
    assert 0.9 < gruesa < 1.2 and 0.5 < fina < 0.75


@con_ffmpeg
def test_el_resaltado_y_los_remates_llegan_a_la_malla(blenders, tmp_path, monkeypatch):
    vistos = []
    de_verdad = V._preparar_malla
    monkeypatch.setattr(V, "_preparar_malla", lambda X, tramos, *a: vistos.append((len(X), tramos)) or de_verdad(X, tramos, *a))
    blenders()
    dibuja(cuadros(1) + cuadros(1, visible=5.0), tmp_path / "x.mp4")
    assert vistos[0] == (LARGO, pa._tramos(LARGO, H, (3.0, 6.0), False))
    assert vistos[1][0] < LARGO           # en una plantilla, solo hasta donde sale de la mano


@con_ffmpeg
def test_un_corte_no_pierde_los_cuadros_hechos(blenders, tmp_path):
    cc, salida = cuadros(9), tmp_path / "x.mp4"
    b = blenders(cae_en=0)
    with pytest.raises(B.BlenderError):
        dibuja(cc, salida)
    assert not salida.exists() and len(b.lotes) == 1
    # Se cae siempre en el cuarto: la primera vez hace 4, y la segunda, otros 4 de los que faltaban.
    blenders(cae_en=4)
    with pytest.raises(B.BlenderError):
        dibuja(cc, salida)
    hechos = list((tmp_path / "x-cuadros").glob("r-*.png"))
    assert len(hechos) == 8 and not any(".tmp" in p.name for p in hechos)
    b = blenders()
    assert dibuja(cc, salida)["dibujados"] == 1 and len(b.lotes[0][1]["trabajos"]) == 1
    assert cuantos_cuadros(salida) == 9 and not (tmp_path / "x-cuadros").exists()


def test_la_huella_cambia_con_lo_que_se_ve(tmp_path):
    cc = cuadros(2)
    info = R.informacion(cc, [], None)
    def r(c=cc, info=info, tam=TAM, muestras=8):
        return R.rutas(c, H, [], False, info, tmp_path, tam, muestras)
    assert len(set(r())) == 2 and r() == r()
    assert not set(r()) & (set(r(tam=(128, 72))) | set(r(muestras=16)) | set(r(info={**info, "cuerdas": REPARTO})))
    otro = cuadros(2)
    otro[0].resaltado = None
    assert r(otro)[0] != r()[0] and r(otro)[1] == r()[1]


def test_el_fondo_encierra_la_camara():
    cc = cuadros(2)
    lejos = {**cc[1].camara, "pos": np.array([400.0, 0.0, 500.0])}
    cc[1].camara = lejos
    f = R.informacion(cc, [], None)["fondo"]
    assert f["radio"] + f["curva"] > 400.0 + 10.0 and f["alto"] > 500.0


def test_avisa_de_un_cuadro_que_tarda_mas_de_cinco_medianas_sin_esperar_a_que_termine():
    dichos = []
    g = R.Grupo(dichos.append, "x", 100)
    g.tiempos, g.listos, g.ultimo = [1.0] * 20, 21, 1000.0
    g.mirar(1004.9)
    assert not dichos
    g.mirar(1005.5)
    g.mirar(1900.0)
    assert len(dichos) == 1 and "AVISO" in dichos[0] and "cuadro 22 de 100" in dichos[0]
    # Con cuadros muy rápidos, el piso de LENTO_MINIMO.
    g.tiempos, g.listos = [0.2] * 20, 22
    g.mirar(1000.0 + R.LENTO_MINIMO - 0.5)
    assert len(dichos) == 1


@pytest.mark.parametrize("valor, rapida", [(None, True), ("eevee", True), ("cycles", False)])
def test_prueba_atar_va_por_aqui_y_el_dibujo_de_antes_queda_con_una_opcion(monkeypatch, tmp_path, valor, rapida):
    if valor is None:
        monkeypatch.delenv("NUDOS_PREVIA", raising=False)
    else:
        monkeypatch.setenv("NUDOS_PREVIA", valor)

    class Cycles(Exception):
        pass

    def cycles(*_):
        raise Cycles
    monkeypatch.setattr(R, "renderizar_cuadros", lambda *a: a)
    monkeypatch.setattr(B, "renderizar", cycles)
    args = (cuadros(1), H, [], False, tmp_path / "x.mp4", TAM, 8, 15, None)
    if rapida:
        assert pa.renderizar_cuadros(*args) == args
    else:
        with pytest.raises(Cycles):
            pa.renderizar_cuadros(*args)


def test_una_opcion_que_no_existe_se_dice(monkeypatch):
    monkeypatch.setenv("NUDOS_PREVIA", "ciclos")
    with pytest.raises(ValueError, match="NUDOS_PREVIA"):
        R.pedida()
    assert A.GUION_AJUSTES.endswith("video_ajustes.py")


MATADA = """
import os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from nudos import previa_rapida as R
from nudos.procesos import _Contexto
if __name__ == "__main__":
    b = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], stdout=subprocess.DEVNULL)
    R.cerrar_con_este(b)
    pool = ProcessPoolExecutor(1, mp_context=_Contexto(), initializer=R._iniciar, initargs=(sys.argv[1], False))
    print(b.pid, pool.submit(os.getpid).result(), flush=True)
    os._exit(3)
"""


@pytest.mark.skipif(os.name != "nt", reason="el «job object» es de Windows")
def test_si_matan_la_orden_se_cierran_blender_y_los_de_las_mallas(tmp_path):
    k = ctypes.WinDLL("kernel32")
    k.OpenProcess.restype = ctypes.c_void_p
    k.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    k.CloseHandle.argtypes = [ctypes.c_void_p]
    (tmp_path / "escena.json").write_text('{"mallas": []}', encoding="utf-8")
    (tmp_path / "matada.py").write_text(MATADA, encoding="utf-8")
    raiz = str(Path(R.__file__).parents[1])
    with open(tmp_path / "sale.txt", "w+", encoding="utf-8") as f:
        assert POPEN([sys.executable, str(tmp_path / "matada.py"), str(tmp_path / "escena.json")], stdout=f,
                     env={**os.environ, "PYTHONPATH": raiz}).wait(60) == 3
        f.seek(0)
        pids = [int(n) for n in f.read().split()]
    assert len(pids) == 2
    for pid in pids:
        h = k.OpenProcess(0x00100000, False, pid)     # SYNCHRONIZE; None si ya no existe
        if h:
            espera = k.WaitForSingleObject(h, 10_000)
            k.CloseHandle(h)
            assert espera == 0, f"el proceso {pid} quedó abierto"
