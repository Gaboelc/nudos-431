"""El viento en la lona: lo que suena en los planos con viento de «En la práctica».

Gabriel lo eligió a ciegas, entre cinco, el 30 de noviembre: «Me gustó el 4 bajo, que sea sutil, pero el
sonido del crujir de las cuerdas no, muy alto y continuo». Son grabaciones del paquete GDC 2026 de Sonniss
movidas por el motor, con lo que se ve en cada cuadro:

- **los árboles:** el viento en los árboles de un parque (Epic Stock Media), sin lo de debajo de 380 Hz, que
  es ruido de carros. Se le aplanan sus propias subidas y lleva las del motor: la velocidad del aire sobre la
  lona, a la izquierda y a la derecha del cuadro;
- **la lona:** el roce de una camiseta que se mueve (InMotionAudio), en granos muy cortos, según la rapidez
  con que se mueve la lona por su normal.

Su licencia deja usarlas en los videos, pero no redistribuirlas: los WAV viven en recursos/, fuera de git, con
su huella en config/recursos.yaml, y no pasan por ningún modelo. Aquí solo se cortan, se filtran y se mezclan,
con numpy y scipy. Sin ellos, el video se arma sin esta capa y lo dice.

- `tramos(mo)`: los ratos con viento de un video, con el cuadro del motor y la cámara de cada cuadro.
- `pista(n, tramos, voz)`: la capa entera, a NIVEL donde no habla la voz y con el nivel de cada plano. La pone
  `mezcla.pista`, al lado del ambiente y con sus mismas rampas.
- `sopla(ap, cuadros)`: si esos cuadros de la escena son los del viento. Ahí la cuerda no suena (CALLA).

`NUDOS_RAFAGAS=no` la apaga, para comparar.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np

SR = 48000
FPS_MOTOR = 60.0
ARBOLES = "sonidos/viento_en_los_arboles.wav"
TELAS = ("sonidos/camiseta_24.wav", "sonidos/camiseta_29.wav")

NIVEL = -30.0               # LUFS en el máster donde no habla la voz: el de la página que oyó Gabriel
PICO = -16.5                # dBTP de la capa: un golpe de ráfaga no sobresale de ahí
ENTRA, SALE = 0.35, 0.8     # s: entra con el corte a la lona y sale al final
NO_CUENTA = 1.2             # s del comienzo que no cuentan para el nivel: la ráfaga todavía no llega
JUNTO = 0.05                # s: dos planos más cerca que esto son el mismo rato

# Lo que la cuerda deja de sonar en el viento. Lo que Gabriel oyó «muy alto y continuo» son las dos cosas: el crujido,
# de picos a −10 dBFS en el plano del nudo, y el roce, que suena el 85 % del rato. En los demás planos siguen.
CALLA = ("crujido", "roce")

# Cuánto baja cada plano (dB): el aire de los árboles y la lona. El del nudo, para que el viento no pelee con lo
# que se mira; de lejos, un poco. Los de la página. El de la prueba del reel es el del nudo.
PLANO = {"lona": (0.0, 0.0), "nudo-en-el-viento": (-3.0, -6.0), "prueba": (-3.0, -6.0), "lejos": (-1.0, -4.0)}
OTRO = (0.0, 0.0)
RAMPA = 0.12                # s: lo que tarda en pasar de un nivel al otro en un corte
LONA = -8.0                 # dB: la lona, debajo de los árboles

# Los árboles
DESDE = 21.5                # s de la grabación: el pedazo más parejo, que es el que oyó Gabriel
TRAMO = 40.0                # s que se toman de ahí
PREVIO = 0.5                # s de más, para que los filtros ya estén asentados
CARROS, AGUDO = 380.0, 8000.0    # Hz: de ahí para abajo y para arriba, nada
PAREJO = 0.8                # s: la ventana con que se le aplanan sus subidas
AIRE = 6.0                  # m/s: el aire con que suena a su nivel
POTENCIA = 2.3              # y cuánto sube con él
LADO = (0.05, 0.95)         # lo que menos y lo que más pesa un lado del cuadro
SUAVE_AIRE = 2.0            # cuadros del motor que se alisa el aire

# La lona
GRANO, PASO = 0.09, 3       # s de un grano, y en cuántos se pisan al cortar la grabación
SILENCIO = -48.0            # dBFS: un grano más bajo que esto no suena
BANDA = (240.0, 5200.0)     # Hz
RAPIDEZ = 45.0              # d/s: la lona que se mueve así suena a su nivel
TOPE, SUBE = 1.6, 1.5       # lo más que sube y con qué exponente
CADA = (0.010, 0.022)       # s entre un grano y el siguiente
ANCHO = 0.7                 # hasta dónde se abren, de 0 a 1
SEMILLA = 4311


def puesto() -> bool:
    """Si el video lleva esta capa (`NUDOS_RAFAGAS=no` la apaga)."""
    return os.environ.get("NUDOS_RAFAGAS", "").strip().lower() not in ("no", "0")


# --------------------------------------------------------------------------
# Los ratos con viento
# --------------------------------------------------------------------------
@dataclass
class Tramo:
    """Un rato seguido con viento, [desde, hasta) en s del video: por cuadro del video, el de la escena que
    muestra y su cámara (`foley._camaras`); sus planos, (desde, hasta, clave) en s desde el comienzo del rato; y
    la escena del motor."""
    desde: float
    hasta: float
    cuadros: list
    camaras: list
    planos: list
    fps: float
    ap: dict = field(repr=False)


def sopla(ap: dict | None, cuadros) -> bool:
    """Si entre esos cuadros de la escena está el viento."""
    fase = ((ap or {}).get("fases") or {}).get("viento")
    return fase is not None and any(k is not None and fase[0] < k <= fase[1] for k in cuadros)


def tramos(mo) -> list[Tramo]:
    """Los ratos con viento de un video: los planos seguidos de «En la práctica» en que sopla, sin los
    pendientes, que muestran otra cosa."""
    from .foley import _camaras
    ap = getattr(mo, "practica", None)
    if not ap or not (ap.get("deformables") or {}).get("toldo"):
        return []
    out: list[Tramo] = []
    for p in mo.planos:
        cs = mo.cuadros[p.desde:p.hasta]
        if p.tipo != "practica" or p.pendiente or not sopla(ap, [c.practica for c in cs]):
            continue
        a, b = p.desde / mo.fps, p.hasta / mo.fps
        if out and a - out[-1].hasta <= JUNTO:
            tr = out[-1]
        else:
            tr = Tramo(a, b, [], [], [], mo.fps, ap)
            out.append(tr)
        tr.hasta = b
        tr.planos.append((a - tr.desde, b - tr.desde, p.clave))
        tr.cuadros += [c.practica for c in cs]
        tr.camaras += _camaras(cs)
    return out


# --------------------------------------------------------------------------
# Lo que dice el motor
# --------------------------------------------------------------------------
def campo():
    """El viento del toldo, que es la escena con viento que hay."""
    from .toldo import viento
    return viento()


def rapidez(P: np.ndarray, idx: np.ndarray) -> np.ndarray:
    """La rapidez eficaz de una tela por su normal, en cada cuadro del motor (d/s)."""
    from scipy.ndimage import gaussian_filter1d
    v = np.gradient(P, axis=0) * FPS_MOTOR
    out = np.zeros(len(P))
    for k, X in enumerate(P):
        n = np.cross(X[idx[:, 1]] - X[idx[:, 0]], X[idx[:, 2]] - X[idx[:, 0]])
        N = np.column_stack([np.bincount(idx.ravel(), np.repeat(n[:, j], 3), minlength=len(X)) for j in range(3)])
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        out[k] = np.sqrt(np.mean(np.einsum("ij,ij->i", v[k], N) ** 2))
    return gaussian_filter1d(out, 1.0)


def senales(tr: Tramo) -> tuple[np.ndarray, np.ndarray]:
    """A FPS_MOTOR por segundo: la velocidad del aire sobre la lona a la izquierda y a la derecha del cuadro
    (F, 2), en m/s, y la rapidez de la lona (F,), en d/s; quieta si el video muestra un cuadro quieto."""
    from scipy.ndimage import gaussian_filter1d

    from .foley import _proyectar
    a, b = tr.ap["fases"]["viento"]
    tela = tr.ap["deformables"]["toldo"]
    P = np.asarray(tela["pos"][a:b + 1], float)
    v = rapidez(P, np.asarray(tela["idx"], int).reshape(-1, 3))
    F = int(np.ceil((tr.hasta - tr.desde) * FPS_MOTOR)) + 1
    t = np.arange(F) / FPS_MOTOR
    ks = np.interp(t, np.arange(len(tr.cuadros)) / tr.fps, np.clip(np.array(tr.cuadros, float) - a, 0, b - a))
    viento, aire, i = campo(), np.zeros((F, 2)), np.minimum((t * tr.fps).astype(int), len(tr.camaras) - 1)
    for j, k in enumerate(np.round(ks).astype(int)):
        U = np.linalg.norm(viento.velocidad(P[k], k / FPS_MOTOR), axis=1)
        cam = tr.camaras[i[j]]
        x = np.zeros(len(U)) if cam is None else np.clip(_proyectar(P[k], cam)[:, 0], -1.2, 1.2)
        w = np.clip((x + 1) / 2, *LADO)
        aire[j] = (U * (1 - w)).sum() / (1 - w).sum(), (U * w).sum() / w.sum()
    vivo = np.clip(np.gradient(ks), 0.0, 1.0) if F > 1 else np.zeros(F)
    return gaussian_filter1d(aire, SUAVE_AIRE, axis=0), np.interp(ks, np.arange(len(v)), v) * vivo


# --------------------------------------------------------------------------
# Las grabaciones
# --------------------------------------------------------------------------
def _filtro(x, tipo: str, f, orden: int = 2) -> np.ndarray:
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(orden, f, btype=tipo, fs=SR, output="sos"), x, axis=0)


@lru_cache(maxsize=1)
def _arboles(ruta: str, marca: int) -> np.ndarray:
    from .ambiente import leer
    x = leer(Path(ruta), DESDE - PREVIO, TRAMO + PREVIO)
    return _filtro(_filtro(x, "high", CARROS, 4), "low", AGUDO)[int(PREVIO * SR):]


@lru_cache(maxsize=1)
def _granos(rutas: tuple) -> tuple[np.ndarray, ...]:
    """Los granos de las dos grabaciones de tela, cada uno con la energía de los demás y suave en las puntas."""
    from .ambiente import leer
    L, out = int(GRANO * SR), []
    for ruta, _ in rutas:
        x = _filtro(leer(Path(ruta), 0.0, 60.0).mean(axis=1), "band", BANDA)
        for i in range(0, len(x) - L, L // PASO):
            y = x[i:i + L]
            e = np.sqrt(np.mean(y ** 2))
            if e > 10 ** (SILENCIO / 20):
                out.append(y / e * np.hanning(L))
    return tuple(out)


def _rutas() -> tuple[tuple[str, int], tuple]:
    """El WAV de los árboles y los de la tela, con su marca de tiempo. Falla con `RecursoError` si falta alguno
    o no es el del registro."""
    from .recursos import recurso
    arboles, *telas = (recurso(c) for c in (ARBOLES, *TELAS))
    return (str(arboles), arboles.stat().st_mtime_ns), tuple((str(r), r.stat().st_mtime_ns) for r in telas)


def arboles(aire: np.ndarray) -> np.ndarray:
    """El viento en los árboles con las ráfagas `aire` (n, 2), en m/s por muestra y por lado: (n, 2)."""
    from scipy.ndimage import uniform_filter1d

    from .ambiente import repetir
    (ruta, marca), _ = _rutas()
    x = repetir(_arboles(ruta, marca), len(aire))
    r = np.sqrt(uniform_filter1d((x ** 2).mean(axis=1), int(PAREJO * SR)))
    return x / (r[:, None] + 1e-6) * (aire / AIRE) ** POTENCIA


def lona(v: np.ndarray, n: int) -> np.ndarray:
    """El roce de la lona, que se mueve a `v` (d/s, a FPS_MOTOR por segundo): (n, 2)."""
    from .mezcla import panear
    _, rutas = _rutas()
    granos = _granos(rutas)
    rng = np.random.default_rng([SEMILLA, 14])
    out = np.zeros((n + SR, 2))
    t = 0.0
    while t < n / SR:
        i, k = min(int(t * FPS_MOTOR), len(v) - 1), int(t * SR)
        g = granos[rng.integers(len(granos))]
        g = g * min(v[i] / RAPIDEZ, TOPE) ** SUBE * rng.lognormal(0, 0.25)
        out[k:k + len(g)] += panear(g, rng.uniform(-ANCHO, ANCHO))
        t += rng.uniform(*CADA)
    return out[:n]


# --------------------------------------------------------------------------
# La capa
# --------------------------------------------------------------------------
def por_plano(n: int, planos, cuanto: int) -> np.ndarray:
    """La ganancia, muestra por muestra, de los planos de un rato: lo que baja cada uno (PLANO; `cuanto`, 0 el
    aire y 1 la lona), con una rampa en cada corte."""
    hop = 0.005
    t = np.arange(int(np.ceil(n / SR / hop)) + 1) * hop
    g = np.zeros(len(t))
    for a, b, clave in planos:
        g[(t >= a) & (t <= b)] = PLANO.get(clave, OTRO)[cuanto]
    k = np.hanning(int(round(2 * RAMPA / hop)) + 2)[1:-1]
    g = np.convolve(np.pad(g, len(k), mode="edge"), k / k.sum(), "same")[len(k):-len(k)]
    return 10 ** (np.interp(np.arange(n) / SR / hop, np.arange(len(g)), g) / 20)[:, None]


def _a(y: np.ndarray, nivel: float) -> np.ndarray:
    from . import sonoridad as so
    actual = so.lufs(y, SR)
    return y * 10 ** ((nivel - actual) / 20) if np.isfinite(actual) else y


def cama(tr: Tramo) -> np.ndarray:
    """La capa de un rato, (n, 2), sin su nivel: los árboles y, LONA dB debajo, la lona."""
    n = int(round((tr.hasta - tr.desde) * SR))
    aire, v = senales(tr)
    t = np.arange(n) / SR
    u = np.column_stack([np.interp(t, np.arange(len(aire)) / FPS_MOTOR, aire[:, c]) for c in range(2)])
    out = _a(arboles(u), -23.0) * por_plano(n, tr.planos, 0)
    out += _a(lona(v, n), -23.0 + LONA) * por_plano(n, tr.planos, 1)
    return out * (np.clip(t / ENTRA, 0, 1) * np.clip((n / SR - t) / SALE, 0, 1))[:, None]


def pista(n: int, tramos, voz: np.ndarray) -> np.ndarray | None:
    """La capa del video entero, (n, 2): cada rato a NIVEL donde no habla la voz, y más baja mientras habla, con
    las rampas del ambiente. None si no hay ratos. Falla con `RecursoError` si falta una grabación."""
    from . import sonoridad as so
    from .ambiente import bajo_la_voz
    from .mezcla import frases, habla
    if not tramos:
        return None
    voz = np.asarray(voz, np.float64)
    baja = bajo_la_voz(voz, n)[:, None]
    calla = np.ones(n, bool)
    if np.abs(voz).max(initial=0.0) > 0:
        for i0, i1 in frases(habla(voz, SR)):
            calla[int(i0 * 0.01 * SR):int(i1 * 0.01 * SR)] = False
    out = np.zeros((n, 2))
    for tr in tramos:
        i = max(0, int(round(tr.desde * SR)))
        y = cama(tr)[:n - i]
        j = i + len(y)
        # El nivel, donde no habla la voz y el viento ya entró; si no hay casi nada, en todo el rato.
        cuenta = calla[i:j] & (np.arange(len(y)) >= NO_CUENTA * SR) & (np.arange(len(y)) < len(y) - SALE * SR)
        d = baja[i:j]
        if cuenta.sum() < SR:
            cuenta, d = np.ones(len(y), bool), np.ones((len(y), 1))
        for _ in range(2):
            nivel = so.lufs((y * d)[cuenta], SR)
            y = so.limitar_pico(y * 10 ** ((NIVEL - nivel) / 20), SR, PICO) if np.isfinite(nivel) else y
        out[i:j] += y * baja[i:j]
    return out
