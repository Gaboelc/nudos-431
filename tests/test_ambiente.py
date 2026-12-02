"""El ambiente de «En la práctica» (nudos/ambiente.py) y cómo lo pone la mezcla. La grabación no está en git:
aquí va un ruido con el mismo formato (96 kHz, 24 bits)."""
import hashlib
import struct
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import ambiente as AM
from nudos import armado
from nudos import mezcla as MZ
from nudos import recursos
from nudos import sonoridad as so

SR = AM.SR


def callar(*_):
    pass


def wav24(x: np.ndarray, sr: int) -> bytes:
    """Un WAV de 24 bits, como los de Sonniss."""
    x = np.atleast_2d(np.asarray(x).T).T
    v = np.clip(np.round(x * (2 ** 23 - 1)), -2 ** 23, 2 ** 23 - 1).astype("<i4")
    datos = np.frombuffer(v.tobytes(), np.uint8).reshape(-1, 4)[:, :3].tobytes()
    canales = x.shape[1]
    fmt = struct.pack("<HHIIHH", 1, canales, sr, sr * canales * 3, canales * 3, 24)
    cuerpo = b"WAVE" + b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(datos)) + datos
    return b"RIFF" + struct.pack("<I", len(cuerpo)) + cuerpo


@pytest.fixture(autouse=True)
def grabacion(tmp_path, monkeypatch):
    """Un «bosque» de 30 s: ruido, con su huella en el registro, en una carpeta de recursos propia."""
    monkeypatch.delenv("NUDOS_AMBIENTE", raising=False)
    monkeypatch.setenv("NUDOS_RECURSOS", str(tmp_path / "recursos"))
    r = np.random.default_rng(5)
    x = 0.02 * r.standard_normal((30 * 96000, 2))
    datos = wav24(x, 96000)
    ruta = tmp_path / "recursos" / AM.CLAVE
    ruta.parent.mkdir(parents=True)
    ruta.write_bytes(datos)
    registro = {AM.CLAVE: {"url": "https://ejemplo", "licencia": "de prueba", "bytes": len(datos),
                           "sha256": hashlib.sha256(datos).hexdigest()}}
    monkeypatch.setattr(recursos, "registro", lambda: registro)
    AM._pedazo.cache_clear()
    yield ruta
    AM._pedazo.cache_clear()


def habla_en(n: int, *tramos) -> np.ndarray:
    """Una «voz» que suena en esos tramos (s)."""
    t = np.arange(n) / SR
    voz = np.zeros(n)
    for a, b in tramos:
        s = slice(int(a * SR), int(b * SR))
        voz[s] = 0.2 * np.sin(2 * np.pi * 300 * t[s])
    return voz


def nivel(x, a, b):
    return so.lufs(x[int(a * SR):int(b * SR)], SR)


# --------------------------------------------------------------------------
# La grabación
# --------------------------------------------------------------------------
def test_lee_el_wav_de_24_bits_a_48_khz(grabacion):
    x = AM.leer(grabacion)
    assert x.shape[1] == 2 and abs(len(x) / SR - (AM.TRAMO + 1.0)) < 0.01
    assert 0.012 < x.std() < 0.02          # la mitad de la banda se queda en el cambio de 96 a 48 kHz


def test_lee_un_wav_mono_y_a_48_khz(tmp_path):
    ruta = tmp_path / "m.wav"
    ruta.write_bytes(wav24(0.1 * np.sin(2 * np.pi * 1000 * np.arange(SR) / SR), SR))
    x = AM.leer(ruta)
    assert x.shape == (SR, 2) and np.array_equal(x[:, 0], x[:, 1])
    assert abs(np.abs(x).max() - 0.1) < 1e-3


@pytest.mark.parametrize("hz, db", [(60, -40.0), (1500, 0.0), (12000, -14.0)])
def test_quita_los_graves_y_baja_los_grillos(hz, db):
    t = np.arange(2 * SR) / SR
    x = np.column_stack([np.sin(2 * np.pi * hz * t)] * 2)
    y = AM.filtrar(x)[SR // 2:-SR // 2]
    da = 20 * np.log10(np.sqrt((y ** 2).mean()) / np.sqrt(0.5))
    assert da < db if db <= -40 else abs(da - db) < 1.5


def test_se_repite_sin_brincos():
    r = np.random.default_rng(3)
    x = r.standard_normal((4 * SR, 2)) * 0.1
    y = AM.repetir(x, 11 * SR)
    assert y.shape == (11 * SR, 2)
    e = [np.sqrt((y[i:i + SR // 4] ** 2).mean()) for i in range(0, len(y) - SR // 2, SR // 4)]
    assert 20 * np.log10(max(e) / min(e)) < 2.0
    assert np.array_equal(AM.repetir(x, SR), x[:SR])


# --------------------------------------------------------------------------
# El nivel, las rampas y la voz
# --------------------------------------------------------------------------
def test_va_a_su_nivel_solo_en_su_tramo():
    n = 20 * SR
    y = AM.pista(n, [(5.0, 15.0)], np.zeros(n))
    assert y.shape == (n, 2)
    assert abs(nivel(y, 6.0, 14.0) - AM.NIVEL) < 0.7
    assert not y[:5 * SR].any() and not y[15 * SR:].any()
    # Entra con el corte y sale al final, sin golpe.
    assert np.abs(y[5 * SR:5 * SR + 200]).max() < 0.02 * np.abs(y).max()
    assert np.abs(y[15 * SR - 200:15 * SR]).max() < 0.02 * np.abs(y).max()


def test_baja_mientras_habla_la_voz():
    n = 20 * SR
    y = AM.pista(n, [(0.0, 20.0)], habla_en(n, (6.0, 10.0)))
    assert abs(nivel(y, 2.0, 5.0) - nivel(y, 6.5, 9.5) - AM.BAJA) < 0.7
    assert abs(nivel(y, 2.0, 5.0) - nivel(y, 12.0, 17.0)) < 0.7


def test_cuando_entra_la_voz_ya_bajo_del_todo():
    """Las rampas del ambiente (y del viento) son las de antes, de 0,2 s: con las de la música, de 0,6, al
    empezar cada frase bajaría solo 4,4 dB de los 6."""
    n = 20 * SR
    g_db = 20 * np.log10(AM.bajo_la_voz(habla_en(n, (6.0, 10.0)), n))
    assert AM.RAMPA < MZ.RAMPA
    assert g_db[int(6.0 * SR):int(9.9 * SR)].max() <= -(AM.BAJA - 0.1)
    assert g_db[int(5.0 * SR)] > -0.1 and g_db[int(11.0 * SR)] > -0.1


def test_una_escena_larga_lleva_la_grabacion_repetida():
    n = 70 * SR
    y = AM.pista(n, [(0.0, 70.0)], np.zeros(n))
    niveles = [nivel(y, a, a + 5.0) for a in range(2, 62, 5)]
    assert max(niveles) - min(niveles) < 1.5


def test_los_planos_seguidos_son_un_solo_tramo():
    assert AM.juntar([(5.0, 8.0), (8.0, 12.0), (1.0, 2.0), (3.0, 3.0)]) == [(1.0, 2.0), (5.0, 12.0)]
    assert AM.pista(SR, [], np.zeros(SR)) is None


def test_el_mismo_ambiente_dos_veces():
    n, v = 12 * SR, habla_en(12 * SR, (3.0, 5.0))
    assert np.array_equal(AM.pista(n, [(1.0, 11.0)], v), AM.pista(n, [(1.0, 11.0)], v))


# --------------------------------------------------------------------------
# En la mezcla
# --------------------------------------------------------------------------
def mezcla(**k):
    n = 20 * SR
    t = np.arange(n) / SR
    mus = SimpleNamespace(mezcla=np.column_stack([0.1 * np.sin(2 * np.pi * f * t) for f in (440, 550)]))
    return MZ.pista(20.0, musica=mus, aviso=k.pop("aviso", callar), **k)


def test_la_mezcla_lo_lleva_a_su_nivel_en_el_master():
    sin, con = mezcla(), mezcla(ambiente=[(5.0, 15.0)])
    assert sin.ambiente == "" and "ambiente" not in sin.buses
    assert con.ambiente == "puesto"
    amb = con.buses["ambiente"].astype(float) * 10 ** (con.ganancia / 20)
    assert abs(nivel(amb, 6.0, 14.0) - AM.NIVEL) < 1.0
    assert abs(con.lufs - MZ.OBJETIVO) < 0.15 and con.pico <= MZ.TECHO + 0.05
    # Se oye en la pista, y no solo en su bus: lo que cambia con él es él.
    d = con.audio[6 * SR:14 * SR].astype(float) - sin.audio[6 * SR:14 * SR]
    assert abs(so.lufs(d, SR) - AM.NIVEL) < 1.5
    # Fuera de la escena, la pista es la misma.
    assert np.abs(con.audio[:4 * SR] - sin.audio[:4 * SR]).max() < 0.02


def test_sin_el_archivo_el_video_se_arma_y_lo_dice(grabacion):
    grabacion.unlink()
    dicho = []
    p = mezcla(ambiente=[(5.0, 15.0)], aviso=lambda *a: dicho.append(" ".join(map(str, a))))
    assert p.ambiente.startswith("falta") and "ambiente" not in p.buses
    assert any("sin el ambiente" in d for d in dicho)
    assert np.array_equal(p.audio, mezcla().audio)


def test_un_archivo_que_no_es_el_del_registro_no_se_usa(grabacion):
    grabacion.write_bytes(grabacion.read_bytes()[:-3000])
    AM._pedazo.cache_clear()
    assert mezcla(ambiente=[(5.0, 15.0)]).ambiente.startswith("falta")


def test_se_apaga(monkeypatch):
    monkeypatch.setenv("NUDOS_AMBIENTE", "no")
    p = mezcla(ambiente=[(5.0, 15.0)])
    assert p.ambiente == "apagado" and np.array_equal(p.audio, mezcla().audio)


def test_solo_lo_llevan_los_planos_de_en_la_practica():
    planos = [SimpleNamespace(tipo=t, desde=a, hasta=b) for t, a, b in
              (("pasos", 0, 300), ("practica", 300, 450), ("practica", 450, 600), ("quieto", 600, 900))]
    tramos = armado.tramos_de_practica(SimpleNamespace(planos=planos, fps=30))
    assert AM.juntar(tramos) == [(10.0, 20.0)]


def test_la_pista_del_video_le_da_los_tramos_a_la_mezcla(monkeypatch):
    visto = {}
    monkeypatch.setattr(MZ, "pista", lambda dur, **k: visto.update(k))
    mo = SimpleNamespace(planos=[SimpleNamespace(tipo="quieto", desde=0, hasta=30), SimpleNamespace(tipo="practica", desde=30, hasta=32)],
                         cuadros=[None] * 32, fps=30, h=0.2, capitulos=[], dichos=[], duracion=32 / 30, golpe=None, eventos=[])
    armado.pista(SimpleNamespace(spec=SimpleNamespace(slug="x")), SimpleNamespace(**{**vars(mo), "planos": mo.planos[1:]}), [])
    assert visto["ambiente"] == [(30 / 30, 32 / 30)]


def test_el_registro_de_verdad_lo_tiene_con_su_licencia():
    """La entrada de config/recursos.yaml, y que el archivo no pueda entrar a git."""
    import subprocess

    import yaml
    d = yaml.safe_load(recursos.REGISTRO.read_text(encoding="utf-8"))[AM.CLAVE]
    assert d["bytes"] == 30287980 and len(d["sha256"]) == 64 and "Sonniss" in d["licencia"]
    r = subprocess.run(["git", "check-ignore", "-q", f"recursos/{AM.CLAVE}"], cwd=recursos.RAIZ)
    assert r.returncode == 0
