"""El sonido de lo que se apoya en «En la práctica» y su página de escucha: sin motor, sin Blender, sin
la tarjeta y sin los bancos de la música."""
import base64
import json
import re
import shutil

import numpy as np
import pytest

from nudos import apoyo as AP
from nudos import audio as A
from nudos import planos as PL
from nudos import utileria as U

SR = AP.SR


def _db(x) -> float:
    return 20 * np.log10(max(float(np.abs(x).max()), 1e-12))


def _apagado(x, db: float = -60.0) -> float:
    """Cuánto tarda en quedar `db` por debajo de toda su energía (s)."""
    e = np.cumsum(np.asarray(x)[::-1] ** 2)[::-1]
    return int(np.argmax(10 * np.log10(np.maximum(e / e[0], 1e-15)) < db)) / SR


def _centro(x) -> float:
    S = np.abs(np.fft.rfft(x)) ** 2
    return float((S * np.fft.rfftfreq(len(x), 1 / SR)).sum() / S.sum())


# --------------------------------------------------------------------------
# El sonido
# --------------------------------------------------------------------------
@pytest.mark.parametrize("manera", AP.MANERAS)
@pytest.mark.parametrize("tamano", AP.TAMANOS)
def test_cada_sonido_llega_a_su_nivel_y_sale_igual_cada_vez(manera, tamano):
    s = AP.apoyar(manera, tamano, t=2.5, x=0.3)
    nivel = AP.TAMANOS[tamano].nivel + (AP.GOLPE_DB if manera == "golpe" else 0.0)
    assert _db(s.audio) == pytest.approx(nivel, abs=0.1)
    assert (s.t, s.x, s.bus) == (2.5, 0.3, "foley") and np.isfinite(s.audio).all()
    assert np.array_equal(s.audio, AP.apoyar(manera, tamano, t=2.5, x=0.3).audio)
    # Empieza con el golpe (a la vista, cuando llega) y termina en silencio, sin un corte.
    assert np.argmax(np.abs(s.audio)) / SR < 0.03 and abs(s.audio[-1]) < 1e-6


@pytest.mark.parametrize("manera", AP.MANERAS)
def test_lo_mas_grande_es_mas_grave_mas_largo_y_mas_fuerte(manera):
    g, m, t = (AP.apoyar(manera, x).audio for x in ("grande", "mediana", "taza"))
    assert _centro(g) < _centro(m) < _centro(t)
    assert _apagado(g) > _apagado(m) > _apagado(t)
    assert _db(g) > _db(m) > _db(t)


@pytest.mark.parametrize("manera", AP.MANERAS)
@pytest.mark.parametrize("tamano", AP.TAMANOS)
def test_nada_timbra(manera, tamano):
    # Gabriel no quiere campanas ni timbres metálicos: de 1,2 kHz para arriba, todo se apaga en un suspiro.
    agudos = A._filtro(AP.apoyar(manera, tamano).audio, "high", 1200, 4)
    assert _apagado(agudos) < 0.16
    assert _apagado(AP.apoyar(manera, tamano).audio) < AP.DURA - 0.03


def test_los_dos_toques_son_dos_y_los_demas_uno():
    def toques(manera):
        x = np.abs(A._filtro(AP.apoyar(manera, "mediana").audio, "high", 500, 2))
        e = np.convolve(x, np.ones(240) / 240, "same")
        e = e / e.max()
        return [k for k in range(1, len(e) - 1) if e[k] >= e[k - 1] and e[k] > e[k + 1] and e[k] > 0.12
                and e[k] >= e[max(0, k - 960):k + 960].max()]

    assert len(toques("madera")) == 1 and len(toques("peltre")) == 1
    a, b = toques("dos-toques")
    assert AP.SEGUNDO[0] - 0.01 < (b - a) / SR < AP.SEGUNDO[1] + 0.01


def test_el_peltre_se_oye_sobre_la_madera_pero_va_por_debajo():
    def agudos(manera):
        return _db(A._filtro(AP.apoyar(manera, "mediana").audio, "band", [1300, 3000], 4))
    assert agudos("peltre") > agudos("madera") + 1.0
    assert agudos("peltre") < AP.TAMANOS["mediana"].nivel - 6.0


# --------------------------------------------------------------------------
# La escena
# --------------------------------------------------------------------------
@pytest.mark.parametrize("escena", AP.ESCENAS)
def test_cada_cosa_suena_cuando_llega_y_una_tras_otra(escena):
    l = U.lugar("cocina")
    _, toma, arma, _ = AP.ESCENAS[escena]
    cosas = arma(l)
    cam = PL.tomas(l, None, 16 / 9)[toma]
    for k, c in enumerate(cosas):
        # Baja de fuera del cuadro, nunca por debajo de su lugar, y suena cuando le falta muy poco.
        zs = np.array([AP.donde(c, u)[2] for u in np.linspace(0, 1, 200)])
        assert np.all(np.diff(zs) <= 1e-9) and np.allclose(AP.donde(c, 1.0), c.en)
        ini = AP.EMPIEZA + k * (AP.BAJAR + AP.ENTRE)
        assert ini < AP.llega(c, k) <= ini + AP.BAJAR
        assert AP.donde(c, (AP.llega(c, k) - ini) / AP.BAJAR)[2] - c.en[2] <= AP.TOCA + 1e-6
        _, y, _ = AP._proy(cam, [AP.donde(c, 0.0)], AP.TAM)
        assert y[0] < 0, c.nombre
    sons = AP.sonidos(cosas, "madera", cam)
    assert [s.t for s in sons] == sorted(s.t for s in sons) and len({round(s.t, 2) for s in sons}) == len(cosas)
    assert all(-1 <= s.x <= 1 for s in sons) and sons[-1].t < AP.dura_escena(cosas) - 1.0


def test_las_ollas_de_la_mesa_terminan_con_la_grande():
    cosas = AP.escena_mesa(U.lugar("cocina"))
    assert [c.tamano for c in cosas] == ["mediana", "mediana", "taza", "grande"]
    # Ninguna se mete en otra, también la grande, que todavía no está en la utilería.
    for i, a in enumerate(cosas):
        for b in cosas[i + 1:]:
            assert np.hypot(a.en[0] - b.en[0], a.en[1] - b.en[1]) >= a.r + b.r - 1e-6, (a.nombre, b.nombre)


# --------------------------------------------------------------------------
# La página
# --------------------------------------------------------------------------
def test_las_maneras_van_a_ciegas_y_siempre_en_el_mismo_orden():
    orden = AP.orden_a_ciegas()
    assert sorted(orden) == sorted(AP.MANERAS) and orden != list(AP.MANERAS) and orden == AP.orden_a_ciegas()


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="falta ffmpeg")
def test_la_pagina_lleva_todo_adentro_y_no_dice_cual_es_cual(tmp_path, monkeypatch):
    from nudos import musica as M
    monkeypatch.setenv("NUDOS_MUSICA", str(tmp_path / "musica"))
    monkeypatch.setenv("NUDOS_CUADROS", str(tmp_path / "cuadros"))      # sin los amarres del motor
    monkeypatch.setattr(AP, "FPS", 2)
    monkeypatch.setattr(AP, "TAM", (64, 36))
    ruta = AP.prueba_apoyo(tmp_path / "apoyo", instrumentos=M.Sintetico(), voz=False, aviso=lambda *a: None)
    pagina = ruta.read_text(encoding="utf-8")
    assert sorted(p.name for p in ruta.parent.iterdir()) == ["clave.json", "index.html"]
    clave = json.loads((ruta.parent / "clave.json").read_text(encoding="utf-8"))
    assert list(clave.values()) == AP.orden_a_ciegas() and list(clave) == ["1", "2", "3", "4"]
    # Un botón por sonido y tamaño, y la mesa y la repisa con cada uno, dentro del archivo.
    assert pagina.count("<button>") == len(AP.MANERAS) * len(AP.TAMANOS)
    assert pagina.count("<video") == len(AP.MANERAS) * len(AP.ESCENAS)
    audios = re.findall(r'src="data:(audio|video)/mp4;base64,([^"]{200,})"', pagina)
    assert len(audios) == len(AP.MANERAS) * (len(AP.TAMANOS) + len(AP.ESCENAS))
    assert all(base64.b64decode(b)[4:8] == b"ftyp" for _, b in audios)
    texto = re.sub(r"base64,[^\"]+", "", pagina)
    assert "http" not in texto and "{" + "nota}" not in texto
    assert not re.search(r"dos-toques|dos toques|peltre|golpe del cierre|madera\b(?!, en)", texto)
