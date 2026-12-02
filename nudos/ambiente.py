"""El ambiente de «En la práctica»: un bosque con grillos y pájaros, muy bajo, debajo de la música y de
la voz.

Gabriel lo eligió a ciegas, entre cinco, el 30 de noviembre: «Para el ruido ambiente me gustó 5 pero
que sea sutil». Es una grabación del paquete GDC 2026 de Sonniss (344 Audio, Connecticut). Su licencia
deja usarla en los videos, pero no redistribuirla: el WAV vive en recursos/, fuera de git, con su
huella en config/recursos.yaml, y no pasa por ningún modelo. Aquí solo se corta, se filtra y se
mezcla, con numpy y scipy. Sin el archivo, el video se arma sin ambiente y lo dice.

- `cama(segundos)`: la grabación como la oyó Gabriel (el mismo pedazo, sin lo de debajo de 250 Hz, donde
  podría haber ruido de carros, y con los grillos 14 dB más bajos), repetida si hace falta.
- `pista(n, tramos, voz)`: la cama en los tramos de «En la práctica», a NIVEL, y más baja mientras habla
  la voz. La pone `mezcla.pista`.

`NUDOS_AMBIENTE=no` lo apaga, para comparar.
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import numpy as np

SR = 48000
CLAVE = "sonidos/bosque_grillos_pajaros.wav"
NIVEL = -30.0      # LUFS en el máster (el video va a -14 y la música, entre frases, cerca de -16,5)
BAJA = 6.0         # dB menos mientras habla la voz
ENTRA, SALE = 0.35, 0.8      # s: entra con el corte al campamento y sale al final de la escena
DESDE, TRAMO = 0.0, 26.0     # s: el pedazo de la grabación, el más parejo, que es el que oyó Gabriel
CRUCE = 2.0        # s que se cruzan dos repeticiones, si la escena dura más
GRAVES = 250.0     # Hz: de ahí para abajo, nada
GRILLOS, MENOS = 5500.0, 0.8     # de 5,5 kHz para arriba queda el 20 % (14 dB menos): los grillos taladran
JUNTOS = 0.05      # s: dos planos más cerca que esto son el mismo tramo
RAMPA = 0.20       # s: las rampas al bajar y subir bajo la voz (también las del viento, nudos/rafagas.py). La
                   # música las tiene más lentas desde el 2 dic (`mezcla.RAMPA`, 0,6); aquí, con 0,6, el ambiente
                   # bajaría solo 4,4 dB de los 6 al empezar cada frase (medido en el as de guía): se queda en 0,2


def puesto() -> bool:
    """Si el video lleva el ambiente (`NUDOS_AMBIENTE=no` lo apaga)."""
    return os.environ.get("NUDOS_AMBIENTE", "").strip().lower() not in ("no", "0")


def leer(ruta: Path, desde: float = DESDE, dura: float = TRAMO + 1.0) -> np.ndarray:
    """Un pedazo del WAV (`dura` s desde `desde`) en estéreo, de -1 a 1 y a SR."""
    import warnings
    from math import gcd

    from scipy.io import wavfile
    from scipy.signal import resample_poly
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")       # los trozos del WAV con metadatos
        sr, x = wavfile.read(ruta)
    escala = np.iinfo(x.dtype).max + 1.0 if x.dtype.kind == "i" else 1.0    # el de 24 bits viene en 32
    x = x.astype(np.float64) / escala
    x = np.column_stack([x, x]) if x.ndim == 1 else x[:, :2]
    i, n = int(desde * sr), int((desde + dura) * sr)
    x = x[i:n]
    k = gcd(SR, sr)
    return resample_poly(x, SR // k, sr // k, axis=0) if sr != SR else x


def filtrar(x: np.ndarray) -> np.ndarray:
    """Sin los graves y con los grillos más bajos, sin correr la fase."""
    from scipy.signal import butter, sosfiltfilt
    agudo = sosfiltfilt(butter(2, GRILLOS, "highpass", fs=SR, output="sos"), x, axis=0)
    return sosfiltfilt(butter(4, GRAVES, "highpass", fs=SR, output="sos"), x - MENOS * agudo, axis=0)


@lru_cache(maxsize=1)
def _pedazo(ruta: str, marca: int) -> np.ndarray:
    return filtrar(leer(Path(ruta))[:int(TRAMO * SR)])


def repetir(x: np.ndarray, n: int) -> np.ndarray:
    """x repetido hasta n muestras: cada vuelta se cruza CRUCE s con la siguiente, con potencia constante."""
    k = min(int(CRUCE * SR), len(x) // 2)
    if n <= len(x):
        return x[:n].copy()
    out = np.zeros((n, x.shape[1]))
    t = (np.arange(k) + 0.5) / k * np.pi / 2
    i = 0
    while i < n:
        y = x.copy()
        if i:
            y[:k] *= np.sin(t)[:, None]
        y[-k:] *= np.cos(t)[:, None]
        L = min(len(y), n - i)
        out[i:i + L] += y[:L]
        i += len(x) - k
    return out


def cama(segundos: float) -> np.ndarray:
    """El ambiente de `segundos`, en estéreo a SR. Falla con `RecursoError` si el WAV no está o no es el
    del registro."""
    from .recursos import recurso
    ruta = recurso(CLAVE)
    return repetir(_pedazo(str(ruta), ruta.stat().st_mtime_ns), int(round(segundos * SR)))


def juntar(tramos) -> list[tuple[float, float]]:
    """Los tramos (s) en orden, con los que se tocan en uno solo."""
    out: list[tuple[float, float]] = []
    for a, b in sorted((float(a), float(b)) for a, b in tramos if b > a):
        if out and a - out[-1][1] <= JUNTOS:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def bajo_la_voz(voz: np.ndarray, n: int) -> np.ndarray:
    """La ganancia, muestra por muestra: BAJA dB menos en cada frase, desde ANTES antes hasta SOSTEN
    después, con rampas de RAMPA s."""
    from .mezcla import ANTES, SOSTEN, frases, habla
    hop = 0.01
    g = np.zeros(int(np.ceil(n / SR / hop)) + 1)
    if np.abs(voz).max(initial=0.0) > 0:
        for i0, i1 in frases(habla(voz, SR, hop)):
            g[max(0, i0 - int(round(ANTES / hop))):i1 + int(round(SOSTEN / hop))] = 1.0
    k = np.hanning(int(round(2 * RAMPA / hop)) + 2)[1:-1]
    g = np.convolve(g, k / k.sum(), "same")
    return 10 ** (-BAJA * np.interp(np.arange(n) / SR / hop, np.arange(len(g)), g) / 20)


def pista(n: int, tramos, voz: np.ndarray) -> np.ndarray | None:
    """El ambiente del video entero, (n, 2), a NIVEL en cada tramo (en s) de «En la práctica». None si no
    hay tramos."""
    from . import sonoridad as so
    tramos = juntar(tramos)
    if not tramos:
        return None
    out = np.zeros((n, 2))
    for a, b in tramos:
        i, j = max(0, int(round(a * SR))), min(n, int(round(b * SR)))
        if j <= i:
            continue
        x = cama((j - i) / SR)[:j - i]
        nivel = so.lufs(x, SR)
        if np.isfinite(nivel):
            x = x * 10 ** ((NIVEL - nivel) / 20)
        t = (np.arange(len(x)) + 0.5) / SR
        x *= (np.clip(t / ENTRA, 0, 1) * np.clip((len(x) / SR - t) / SALE, 0, 1))[:, None]
        out[i:i + len(x)] += x
    return out * bajo_la_voz(np.asarray(voz, np.float64), n)[:, None]
