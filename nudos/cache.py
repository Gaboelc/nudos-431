"""El caché de los modelos: lo que da construir(spec), guardado en disco para no volver a
construir lo que no cambió.

Cada modelo se guarda con la huella de todo lo que cambia el resultado:

- los datos de la especificación (Spec.huella, de desde_datos): todo lo que trae el YAML, también
  el texto de la ficha y la voz, pero no sus comentarios ni sus espacios;
- el código de cada módulo de nudos en el cierre de importaciones de nudos.construir (cierre()),
  sacado del código mismo, con lo que se importa dentro de las funciones. Con él entra
  nudos/fisica/ entero, también sin el motor;
- los archivos de datos que lee ese código (DATOS: config/cuerdas.yaml);
- las versiones de Python y de los paquetes de fuera que importa el cierre (numpy, scipy, ipctk y
  PyYAML), y la plataforma;
- el valor de las variables NUDOS_* que nombra ese código, salvo las que no cambian el resultado
  (NO_CAMBIAN: NUDOS_PROCESOS y las del caché). Hoy, NUDOS_MOTOR y NUDOS_TALLAR.

construir() es determinista, así que un acierto da exactamente el modelo que daría construir otra
vez. La huella no depende de la carpeta del repositorio: los worktrees con el mismo código
comparten lo guardado. Si un archivo del cierre o de sus datos cambió después de que arrancó el
proceso, lo que está en memoria puede ser de antes, y ese proceso ya no lee ni guarda nada.

Los modelos van fuera de A: (Google Drive la respalda), en NUDOS_MODELOS o, por omisión,
%LOCALAPPDATA%\\nudos\\modelos, y ocupan como mucho TOPE: los que llevan más tiempo sin usarse se
borran primero. Con NUDOS_SIN_CACHE=1, construir() no lo lee ni lo escribe.

El mismo cierre da la huella del código del atado guardado del video y de su error atado
(video.codigo_atar).
"""
from __future__ import annotations

import ast
import functools
import hashlib
import importlib.metadata
import os
import pickle
import re
import sys
import threading
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

from . import INICIO, RAIZ

# Los archivos de datos que lee cada módulo, al importarse o al construir. tests/test_cache.py
# comprueba que construir no abre otros.
DATOS = {"nudos.fisica.materiales": ("config/cuerdas.yaml",)}
# Las variables NUDOS_* que nombra el código pero que no cambian el resultado: los procesos dan lo
# mismo byte a byte (test_procesos.py), y las del caché solo dicen dónde se guarda y si se usa.
NO_CAMBIAN = frozenset({"NUDOS_PROCESOS", "NUDOS_MODELOS", "NUDOS_SIN_CACHE"})
TOPE = 2 * 1024 ** 3        # bytes que puede ocupar el caché
MARGEN = 2 * 10 ** 9        # ns: un archivo guardado poco antes de arrancar cuenta como cambiado
PODA = 60.0                 # s: cada cuánto, como mucho, un proceso mira si el caché pasa del tope

_VARIABLE = re.compile(r"NUDOS_[A-Z0-9_]+")
_candado = threading.Lock()
_memo: dict[str, tuple] = {}
_ultima_poda = None


# --------------------------------------------------------------------------
# El cierre de importaciones y la huella del código
# --------------------------------------------------------------------------
@dataclass
class _Cierre:
    archivos: dict[str, Path]       # módulo → archivo, en orden
    contenidos: dict[str, bytes]    # módulo → su código, tal como se leyó
    externos: set[str]              # los paquetes de fuera que importa, sin la biblioteca estándar
    raiz: Path

    def datos(self) -> list[Path]:
        return [self.raiz / d for m in self.archivos for d in DATOS.get(m, ())]


def _archivo(nombre: str, raiz: Path) -> Path | None:
    ruta = raiz.joinpath(*nombre.split("."))
    if (ruta / "__init__.py").is_file():
        return ruta / "__init__.py"
    if ruta.with_suffix(".py").is_file():
        return ruta.with_suffix(".py")
    return None   # un nombre de dentro de un módulo, como RAIZ en «from . import RAIZ»


@functools.lru_cache(maxsize=512)
def _analizar(contenido: bytes) -> tuple[tuple, tuple, frozenset]:
    """Lo que importa un archivo, también dentro de las funciones («import a.b» y «from . import
    c»), y las variables NUDOS_* que nombra. Por su contenido: el mismo archivo no se lee dos
    veces."""
    modulos, desde, nombres = [], [], set()
    for nodo in ast.walk(ast.parse(contenido)):
        if isinstance(nodo, ast.Import):
            modulos += [a.name for a in nodo.names]
        elif isinstance(nodo, ast.ImportFrom):
            desde.append((nodo.level, nodo.module or "", tuple(a.name for a in nodo.names)))
        elif (isinstance(nodo, ast.Constant) and isinstance(nodo.value, str)
              and _VARIABLE.fullmatch(nodo.value)):
            nombres.add(nodo.value)
    return tuple(modulos), tuple(desde), frozenset(nombres)


def _importa(nombre: str, ruta: Path, contenido: bytes) -> list[str]:
    """Los módulos que nombran las importaciones del archivo, con las relativas resueltas.
    «from a import b» da a y a.b, que puede ser un módulo."""
    modulos, desde, _ = _analizar(contenido)
    partes = nombre.split(".")
    paquete = partes if ruta.name == "__init__.py" else partes[:-1]
    out = list(modulos)
    for nivel, modulo, nombres in desde:
        base = paquete[:len(paquete) - nivel + 1] if nivel else []
        d = ".".join(base + ([modulo] if modulo else []))
        out += [d] + [f"{d}.{n}" for n in nombres]
    return out


def _recorrer(modulo: str, raiz: Path) -> _Cierre:
    archivos, contenidos, externos, pendientes = {}, {}, set(), [modulo]
    while pendientes:
        nombre = pendientes.pop()
        if nombre in archivos:
            continue
        if nombre.split(".")[0] != "nudos":
            externos.add(nombre.split(".")[0])
            continue
        ruta = _archivo(nombre, raiz)
        if ruta is None:
            continue
        archivos[nombre] = ruta
        contenidos[nombre] = ruta.read_bytes()
        partes = nombre.split(".")
        pendientes += [".".join(partes[:i]) for i in range(1, len(partes))]   # sus paquetes
        pendientes += _importa(nombre, ruta, contenidos[nombre])
    return _Cierre(dict(sorted(archivos.items())), contenidos,
                   externos - set(sys.stdlib_module_names), raiz)


def cierre(modulo: str, raiz: Path = RAIZ) -> dict[str, Path]:
    """Los módulos de nudos que `modulo` importa directa o indirectamente, él incluido, con sus
    archivos: también los paquetes que los contienen y lo que se importa dentro de las
    funciones, aunque solo se use con el motor."""
    return _recorrer(modulo, raiz).archivos


def _variables(c: _Cierre) -> set[str]:
    return set().union(*(_analizar(b)[2] for b in c.contenidos.values())) - NO_CAMBIAN


def variables(modulo: str, raiz: Path = RAIZ) -> set[str]:
    """Las variables de entorno NUDOS_* que nombra el código del cierre, salvo NO_CAMBIAN."""
    return _variables(_recorrer(modulo, raiz))


def _plataforma() -> list[str]:
    out = [f"python {sys.version}", f"plataforma {sys.platform}"]
    if hasattr(sys, "getwindowsversion"):
        v = sys.getwindowsversion()
        out.append(f"windows {v.major}.{v.minor}.{v.build}")
    out.append(f"procesador {os.environ.get('PROCESSOR_IDENTIFIER', '')}")
    return out


@functools.lru_cache(maxsize=None)
def _distribuciones() -> dict:
    return importlib.metadata.packages_distributions()


def _versiones(externos: set[str]) -> list[str]:
    out = []
    for nombre in sorted(externos):
        for d in sorted(set(_distribuciones().get(nombre, ()))) or ["?"]:
            try:
                v = importlib.metadata.version(d)
            except importlib.metadata.PackageNotFoundError:
                v = "?"
            out.append(f"{nombre} {d} {v}")
    return out


def _digerir(c: _Cierre) -> str:
    h = hashlib.sha256()
    archivos = [(r, c.contenidos[m]) for m, r in c.archivos.items()]
    archivos += [(r, r.read_bytes()) for r in c.datos()]
    for r, b in archivos:
        h.update(f"{r.relative_to(c.raiz).as_posix()}\n{len(b)}\n".encode())
        h.update(b)
    for linea in _plataforma() + _versiones(c.externos):
        h.update(f"{linea}\n".encode())
    return h.hexdigest()


def huella_archivos(modulo: str, raiz: Path = RAIZ) -> str:
    """La huella del código y los datos del cierre de `modulo` en `raiz`, de las versiones de
    Python y de los paquetes que importa, y de la plataforma. Cada archivo entra con su ruta
    relativa a `raiz`, así que dos copias iguales del repositorio dan la misma."""
    return _digerir(_recorrer(modulo, raiz))


def _estado(ruta: Path) -> tuple[int, int] | None:
    try:
        st = ruta.stat()
    except OSError:
        return None
    return st.st_mtime_ns, st.st_size


def _calcular(modulo: str) -> tuple:
    """La huella de los archivos del cierre, el estado de cada uno y las variables. Sin huella si
    alguno cambió después de que arrancó el proceso, o mientras se calculaba."""
    c = _recorrer(modulo, RAIZ)
    antes = {r: _estado(r) for r in list(c.archivos.values()) + c.datos()}
    if any(e is None or e[0] >= INICIO - MARGEN for e in antes.values()):
        return None, antes, ()
    huella = _digerir(c)
    if {r: _estado(r) for r in antes} != antes:
        return None, antes, ()
    return huella, antes, tuple(sorted(_variables(c)))


def huella_codigo(modulo: str) -> str | None:
    """La huella de lo que hace `modulo` en este proceso: la del código y los datos de su cierre
    (huella_archivos) y el valor de ahora de las variables de entorno que nombra. None si algún
    archivo del cierre o de sus datos cambió después de que arrancó el proceso: lo que está en
    memoria puede ser de antes."""
    with _candado:
        if modulo not in _memo:
            _memo[modulo] = _calcular(modulo)
        huella, estados, nombres = _memo[modulo]
    if huella is None or any(_estado(r) != e for r, e in estados.items()):
        return None
    entorno = "".join(f"{n}={os.environ.get(n)!r}\n" for n in nombres)
    return hashlib.sha256(f"{huella}\n{entorno}".encode()).hexdigest()


# --------------------------------------------------------------------------
# Los modelos guardados
# --------------------------------------------------------------------------
def carpeta() -> Path:
    """Donde se guardan los modelos: NUDOS_MODELOS o %LOCALAPPDATA%\\nudos\\modelos."""
    base = os.environ.get("NUDOS_MODELOS") or str(Path(os.environ.get("LOCALAPPDATA", Path.home()))
                                                  / "nudos" / "modelos")
    return Path(base)


def clave(spec) -> str | None:
    """La huella del modelo de `spec`, o None si no usa el caché: con NUDOS_SIN_CACHE, si la
    especificación no salió tal cual de desde_datos (dataclasses.replace() pierde la huella) o
    si el código cambió después de que arrancó el proceso."""
    huella = getattr(spec, "huella", None)
    if os.environ.get("NUDOS_SIN_CACHE", "").strip() not in ("", "0") or huella is None:
        return None
    codigo = huella_codigo("nudos.construir")
    if codigo is None:
        return None
    return hashlib.sha256(f"{huella}\n{codigo}".encode()).hexdigest()


def _ruta(spec, k: str) -> Path:
    return carpeta() / f"{spec.slug}-{k[:32]}.pickle"


def leer(spec, k: str):
    """El modelo guardado con la huella `k`, con `spec` en vez de su copia, o None."""
    ruta = _ruta(spec, k)
    try:
        datos = ruta.read_bytes()
    except OSError:
        return None
    try:
        guardada, modelo = pickle.loads(datos)
    except Exception:   # dañado: se construye otra vez y se reemplaza
        return None
    if guardada != k:
        return None
    modelo.spec = spec
    try:
        os.utime(ruta)   # el último uso, para la poda
    except OSError:
        pass
    return modelo


def guardar(spec, k: str, modelo) -> None:
    """Guarda el modelo con la huella `k`, si sigue siendo la de ahora: si el código o el entorno
    cambiaron mientras se construía, no se guarda. Sin lugar o sin permiso, tampoco: el modelo
    sirve igual."""
    if clave(spec) != k:
        return
    ruta = _ruta(spec, k)
    tmp = ruta.with_name(f".{ruta.stem}.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp")
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_bytes(pickle.dumps((k, modelo), pickle.HIGHEST_PROTOCOL))
        for _ in range(20):
            try:
                os.replace(tmp, ruta)
                break
            except PermissionError:   # otro proceso lo está leyendo o escribiendo
                time.sleep(0.1)
    except OSError:
        pass
    finally:
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass
    _podar_a_veces(ruta.parent)


def _podar_a_veces(destino: Path) -> None:
    global _ultima_poda
    with _candado:
        if _ultima_poda is not None and time.monotonic() - _ultima_poda < PODA:
            return
        _ultima_poda = time.monotonic()
    podar(destino)


def podar(destino: Path, tope: int = TOPE) -> list[Path]:
    """Borra los archivos a medio escribir de hace más de un día y, si los modelos guardados pasan
    de `tope`, los que llevan más tiempo sin usarse, hasta quedar en el 80 %. Da lo borrado."""
    ahora, viejos, modelos = time.time(), [], []
    try:
        entradas = list(os.scandir(destino))
    except OSError:
        return []
    for e in entradas:
        try:
            st = e.stat()
        except OSError:
            continue
        if e.name.endswith(".tmp") and ahora - st.st_mtime > 86400:
            viejos.append(Path(e.path))
        elif e.name.endswith(".pickle"):
            modelos.append((st.st_mtime, st.st_size, Path(e.path)))
    total = sum(tam for _, tam, _ in modelos)
    if total > tope:
        for _, tam, ruta in sorted(modelos):
            if total <= 0.8 * tope:
                break
            viejos.append(ruta)
            total -= tam
    borrados = []
    for ruta in viejos:
        try:
            ruta.unlink()
            borrados.append(ruta)
        except OSError:
            pass   # otro proceso lo tiene abierto
    return borrados
