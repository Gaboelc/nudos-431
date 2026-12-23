"""Los videos de `prueba-atar` dibujados con EEVEE y la escena armada una sola vez.

El dibujo de antes (`prueba_atar.renderizar_cuadros` con render/blender/escena.py) usa Cycles y rehace la escena entera
en cada cuadro: de 2 a 4,6 s por cuadro. Este va por el camino del video final: la misma escena (la cuerda con su trenza,
la mesa, el fondo y la luz de `aspecto.lote_video`), el mismo guion de Blender (render/blender/video_ajustes.py) y las
mismas mallas (`video._preparar_malla`, o `dos_cuerdas_dibujo.preparar_mallas` con varias cuerdas), que se preparan en
otros procesos mientras Blender dibuja (`armado._Grupo`). En cada cuadro cambian solo la malla de cada cuerda y la cámara.

Una previa se mira para ver los cruces. Por eso va con los colores de la ficha (la cuerda azul o crema y el resaltado
ámbar) sobre una mesa gris clara: con los del video, la cuerda negra se confunde consigo misma donde se cruza y el
resaltado, con la madera. Y va sin desenfoque de movimiento, sin profundidad de campo y sin trazado de rayos.

Cada cuadro se guarda en cuanto está, en `<video>-cuadros/`, con la huella de lo que muestra. Si la orden se corta, la
siguiente sigue desde ahí; cuando el video está entero, esa carpeta se borra. Cuadros iguales (las pausas) se dibujan una
vez. Si matan la orden, se cierran con ella Blender y los procesos de las mallas: si no, Blender esperaría 15 min la
malla que sigue, con la tarjeta tomada y ya fuera del candado.

`NUDOS_PREVIA=cycles` vuelve al dibujo de antes.
"""
from __future__ import annotations

import ctypes
import functools
import json
import multiprocessing
import os
import statistics
import struct
import subprocess
import tempfile
import threading
import time
from pathlib import Path

import numpy as np
from PIL import Image

from . import armado as A
from .procesos import _Contexto

PROCESOS = 3               # los que preparan las mallas: la computadora se comparte
AVANCE = 5.0               # s entre dos líneas de avance
MESA = {"madera_claro": (238, 239, 240), "madera_oscuro": (226, 227, 228), "barniz": 0.0, "papel": (236, 236, 236),
        "exposicion": 0.5}
MESA_SEMI = 80.0           # d: media mesa, como poco, para que el canto quede fuera del cuadro
RESALTADO = "ambar"
AJUSTES = {"sin_trazado": True, "sin_temblor": True,
           "rayos_sombra": 4}  # sin el grano de la sombra; no tarda más
LENTO = 5.0                # veces la mediana: un cuadro que tarda más se avisa
LENTO_MINIMO = 3.0         # s: menos que esto no se avisa (el primero de cada render animado arranca más despacio)
MIRA = 0.5                 # s entre dos miradas al cuadro en curso


def pedida() -> bool:
    """Si los videos de `prueba-atar` van por aquí: sí, salvo con NUDOS_PREVIA=cycles."""
    valor = os.environ.get("NUDOS_PREVIA", "").strip().lower()
    if valor not in ("", "eevee", "cycles"):
        raise ValueError(f"NUDOS_PREVIA tiene que ser «eevee» o «cycles», no «{valor}».")
    return valor != "cycles"


@functools.cache
def _trabajo():
    """Un «job object» de Windows que cierra sus procesos cuando se cierra este, también si lo matan. Queda abierto
    hasta entonces."""
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateJobObjectW.restype = ctypes.c_void_p
    k.CreateJobObjectW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p]
    k.SetInformationJobObject.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_uint32]
    k.AssignProcessToJobObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    j = k.CreateJobObjectW(None, None)
    # JOBOBJECT_EXTENDED_LIMIT_INFORMATION (la 9), de 144 bytes en 64 bits: LimitFlags va en el 16.
    datos = ctypes.create_string_buffer(144)
    struct.pack_into("<I", datos, 16, 0x2000)      # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    if not j or not k.SetInformationJobObject(j, 9, datos, len(datos)):
        raise ctypes.WinError(ctypes.get_last_error())
    return k, j


def cerrar_con_este(proc) -> None:
    """Que el programa `proc` se cierre si se cierra este proceso. Solo en Windows."""
    if os.name != "nt" or not hasattr(proc, "_handle"):
        return
    k, j = _trabajo()
    if not k.AssignProcessToJobObject(j, int(proc._handle)) and proc.poll() is None:
        raise ctypes.WinError(ctypes.get_last_error())


def _iniciar(*a) -> None:
    """Un proceso de las mallas: lo de siempre, y se cierra si matan al que lo abrió (si no, se queda esperando)."""
    from .video import _iniciar_mallas
    padre = multiprocessing.parent_process()
    if padre is not None:
        threading.Thread(target=lambda: (padre.join(), os._exit(1)), daemon=True).start()
    _iniciar_mallas(*a)


class Grupo(A._Grupo):
    """El de `armado`, con su avance, que además avisa mientras un cuadro tarda más de LENTO veces la mediana."""

    def __init__(self, *a):
        super().__init__(*a)
        self.tiempos: list[float] = []
        self.ultimo = None          # cuándo terminó el cuadro anterior; None antes del primero, que espera a Blender
        self.avisado, self.dicho = -1, 0.0
        self.fin = threading.Event()

    def contar(self) -> None:
        ahora = time.time()
        with self.candado:
            self.listos += 1
            n = self.listos
            if self.ultimo is not None:
                self.tiempos.append(ahora - self.ultimo)
            self.ultimo = ahora
        if n < self.total and ahora - self.dicho < AVANCE:
            return
        self.dicho = ahora
        if not self.tiempos:        # el primero lleva lo que tarda Blender en abrir y armar la escena: no dice cuánto falta
            self.aviso(f"  {self.nombre}: cuadro {n} de {self.total}, a los {ahora - self.t0:.0f} s (con abrir Blender)")
            return
        seg = statistics.fmean(self.tiempos)
        falta = round(seg * (self.total - n))
        self.aviso(f"  {self.nombre}: cuadro {n} de {self.total} ({100 * n / self.total:.0f} %), {seg:.2f} s cada uno, "
                   f"faltan {falta // 60} min {falta % 60:02d} s")

    def mirar(self, ahora: float) -> None:
        """Avisa una vez por cuadro, sin esperar a que termine: uno trabado no termina nunca."""
        if len(self.tiempos) < 10 or self.listos >= self.total or self.avisado == self.listos:
            return
        mediana, va = statistics.median(self.tiempos), ahora - self.ultimo
        if va > max(LENTO * mediana, LENTO_MINIMO):
            self.avisado = self.listos
            self.aviso(f"  AVISO: {self.nombre}: el cuadro {self.listos + 1} de {self.total} lleva {va:.0f} s, "
                       f"{va / max(mediana, 1e-3):.0f} veces la mediana ({mediana:.2f} s)")

    def dibujar(self, *a, **k) -> None:
        def vigila():
            while not self.fin.wait(MIRA):
                self.mirar(time.time())
        hilo = threading.Thread(target=vigila, daemon=True)
        hilo.start()
        try:
            super().dibujar(*a, **k)
        finally:
            self.fin.set()
            hilo.join()


def informacion(cuadros: list, mallas: list[dict], reparto: dict | None) -> dict:
    """La escena del paso a paso del video final, con la mesa y las cuerdas claras de la previa."""
    from .aspecto import AJUSTES_CUERDA, ESCENA_VIDEO, escenario_video, lote_video
    from .video import _az_de
    az = _az_de(cuadros)
    esc = escenario_video([c.X for c in cuadros], mallas, az)
    # El fondo de papel encierra todas las cámaras, como en `armado.info_escena`: desde fuera, es negro.
    f, semi = esc["fondo"], esc["mesa"]["semi"]
    esc["mesa"]["semi"] = [max(s, MESA_SEMI) for s in semi]
    f["radio"] += float(np.hypot(*esc["mesa"]["semi"]) - np.hypot(*semi))
    pos = np.array([np.asarray(c.camara["pos"], float) for c in cuadros])
    lejos = float(np.hypot(pos[:, 0] - f["centro"][0], pos[:, 1] - f["centro"][1]).max())
    f["radio"] = float(max(f["radio"], lejos + 20.0 - f["curva"]))
    f["alto"] = float(max(f["alto"], pos[:, 2].max() + 40.0))
    lote = lote_video(ESCENA_VIDEO, az)
    lote["ajustes"].update(AJUSTES)
    lote["aspecto"].update({**AJUSTES_CUERDA["azul"], **MESA})
    info = {**lote, **esc, "estilo": "azul", "resaltado": RESALTADO}
    # Con varias cuerdas, cada una con el color de su ficha, que es también el nombre de su estilo (nudos/trenza.py).
    return info if reparto is None else {**info, "cuerdas": {**reparto, "estilos": list(reparto["colores"])}}


def _trenza(tam) -> tuple[int, int] | None:
    """La malla de la cuerda: la de la previa del video en un cuadro chico, y la de siempre en uno más grande."""
    return A.TRENZA["previa"] if tam[0] * tam[1] <= A.CUADRO_CHICO else None


def rutas(cuadros: list, h: float, mallas, dos: bool, info: dict, carpeta: Path, tam, muestras: int) -> list[Path]:
    """El archivo de cada cuadro, con la huella de lo que muestra y del código que lo dibuja."""
    from . import blender
    from .video import CODIGO_RENDER, GPU_VIDEO, PUNTA, _clave, _codigo, _huella
    base = _huella(mallas, info, list(tam), muestras, _trenza(tam), blender.APLASTAR, PUNTA, GPU_VIDEO,
                   _codigo(*CODIGO_RENDER, A.GUION_AJUSTES))
    return [carpeta / f"r-{_clave(c, h, dos, 'atar', base)}.png" for c in cuadros]


def _dibujar(faltan: list, info: dict, tam, muestras: int, fps: int, h: float, dos: bool, mallas, nombre: str,
             aviso) -> Grupo:
    """Dibuja con un Blender los que `faltan`, (ruta, cuadro), mientras otros procesos preparan las mallas."""
    from concurrent.futures import ProcessPoolExecutor

    from . import blender as B
    from .dos_cuerdas_dibujo import lote as lote_cuerdas, piezas, preparar_mallas
    from .prueba_atar import _tramos
    from .video import ADELANTE, GPU_VIDEO, _datos_camara, _preparar_malla, _procesos, visto
    reparto, trenza = info.get("cuerdas"), _trenza(tam)
    estilos = ([{"estilo": info["estilo"], "resaltado": info["resaltado"]}] if reparto is None
               else lote_cuerdas(reparto, info["resaltado"]))
    with tempfile.TemporaryDirectory(prefix="nudos-previa-") as tmp:
        tmp = Path(tmp)
        esc = tmp / "escena.json"
        esc.write_text(json.dumps({"mallas": mallas, **{k: info[k] for k in ("mesa", "fondo", "luz")}}), encoding="utf-8")
        with ProcessPoolExecutor(min(PROCESOS, _procesos()), mp_context=_Contexto(), initializer=_iniciar,
                                 initargs=(str(esc), B.APLASTAR)) as pool:
            def abrir(parte, cual, grupo):
                trabajos = [{"cuerdas": [{"malla": str(tmp / f"{cual}-{k:05d}-{j}.npz")} for j in range(len(estilos))],
                             "camara": _datos_camara(c.camara), "salida": str(A._escribe(ruta))}
                            for k, (ruta, c) in enumerate(parte)]
                lote = tmp / f"{cual}.json"
                lote.write_text(json.dumps({
                    "ancho": tam[0], "alto": tam[1], "fps": fps, "motor": info["motor"],
                    "ajustes": {**info["ajustes"], "muestras": muestras}, "aspecto": info["aspecto"], "escena": str(esc),
                    "cuerdas": estilos, "desenfoque": False, "trabajos": trabajos}), encoding="utf-8")

                def soltar(k):
                    for m in trabajos[k]["cuerdas"]:
                        Path(m["malla"]).unlink(missing_ok=True)

                def dar(b):
                    for k, (_, c) in enumerate(parte):
                        if not b.lugar(k, ADELANTE):
                            return
                        X, s = visto(c, h)
                        salen = [m["malla"] for m in trabajos[k]["cuerdas"]]
                        if reparto is None:
                            f = pool.submit(_preparar_malla, np.asarray(X, np.float32),
                                            _tramos(len(X), h, c.resaltado, dos), salen[0], h, None, info["estilo"],
                                            None if c.visible is None else s, None, trenza)
                        else:
                            f = pool.submit(preparar_mallas, piezas(X, h, c.resaltado, dos, reparto), salen, h, None, trenza)
                        f.add_done_callback(grupo.al_terminar())
                b = A._Blender(A.guion(info), lote, [r for r, _ in parte], soltar, GPU_VIDEO)
                try:
                    cerrar_con_este(b.proc)
                except OSError:
                    b.proc.kill()
                    raise
                return b, dar
            grupo = Grupo(aviso, nombre, len(faltan))
            grupo.dibujar(faltan, abrir)
            return grupo


def _codificar(rr: list[Path], tam, fps: int, salida: Path) -> None:
    """El mp4, con los ajustes de siempre de `prueba-atar`. Se escribe con otro nombre: uno a medias no parece entero."""
    tmp = salida.with_suffix(".tmp.mp4")
    orden = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{tam[0]}x{tam[1]}",
             "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-movflags", "+faststart",
             str(tmp)]
    proc = subprocess.Popen(orden, stdin=subprocess.PIPE)
    try:
        for r in rr:
            with Image.open(r) as im:
                proc.stdin.write(im.convert("RGB").tobytes())
        proc.stdin.close()
    except OSError:
        pass          # ffmpeg se cayó: lo dice su código
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg no pudo codificar {salida.name}")
    os.replace(tmp, salida)


def renderizar_cuadros(cuadros: list, h: float, mallas: list[dict], dos_remates: bool, salida: Path, tam, muestras: int,
                       fps: int, reparto: dict | None = None, aviso=None) -> dict:
    """Lo mismo que `prueba_atar.renderizar_cuadros`, con EEVEE. Devuelve los tiempos."""
    aviso = aviso or (lambda t: print(t, flush=True))
    salida = Path(salida)
    carpeta = salida.with_name(salida.stem + "-cuadros")
    carpeta.mkdir(parents=True, exist_ok=True)
    info = informacion(cuadros, mallas, reparto)
    rr = rutas(cuadros, h, mallas, dos_remates, info, carpeta, tam, muestras)
    distintos = dict(zip(rr, cuadros))
    faltan = [(r, c) for r, c in distintos.items() if not (r.exists() and r.stat().st_size > 0)]
    aviso(f"  {salida.stem}: {len(cuadros)} cuadros, {len(distintos)} distintos, faltan {len(faltan)}")
    t0, grupo = time.time(), None
    if faltan:
        grupo = _dibujar(faltan, info, tam, muestras, fps, h, dos_remates, mallas, salida.stem, aviso)
    t_blender = time.time() - t0
    _codificar(rr, tam, fps, salida)
    for r in carpeta.glob("r-*.png"):
        r.unlink()
    try:
        carpeta.rmdir()
    except OSError:
        pass          # quedó algo que no es de aquí
    out = {"cuadros": len(cuadros), "dibujados": len(faltan), "segundos_blender": round(t_blender, 1),
           "por_cuadro": round(t_blender / max(1, len(faltan)), 2)}
    if grupo is not None and grupo.tiempos:
        out["mediana"] = round(statistics.median(grupo.tiempos), 2)
    return out
