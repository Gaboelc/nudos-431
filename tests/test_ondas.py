"""Las ondas de una cuerda atada (`prueba_atar.fallas_de_ondas`), sin motor."""
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import armado as A
from nudos import video as V
from nudos.prueba_atar import ONDA_ACOMODA, ONDA_CUANTOS, fallas_de_ondas, ondas

H = 0.2


def _cuerda(alto, largo=60.0, paso=4.0, ancho=8.0):
    """Una cuerda derecha con ondas de `alto` d en los 2·`ancho` d del medio, un ciclo cada `paso` d, con los nodos cada H."""
    x = np.linspace(0, largo, 6000)
    y = alto * np.sin(2 * np.pi * x / paso) * np.exp(-((x - largo / 2) / ancho) ** 4)
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
    t = np.arange(0, largo, H)
    return np.column_stack([np.interp(t, s, x), np.interp(t, s, y), np.full(len(t), 0.5)])


def _paso(altos):
    return [_cuerda(a) for a in altos]


def test_una_cuerda_que_se_arruga_y_vuelve_a_quedar_lisa_es_una_falla():
    falla, = fallas_de_ondas(_paso(0.5 * np.sin(np.linspace(0, np.pi, 61))))
    assert "se ondula" in falla


def test_no_es_falla_lo_que_no_se_arruga_ni_lo_que_dura_poco():
    assert fallas_de_ondas(_paso(np.zeros(61))) == []
    assert fallas_de_ondas(_paso([0.0] * 30 + [0.5] * 6 + [0.0] * 30)) == []


@pytest.mark.parametrize("empieza", range(20, 24))
def test_una_onda_de_un_cuarto_de_segundo_cuenta_empiece_donde_empiece(empieza):
    X = _paso([0.0] * empieza + [0.5] * 15 + [0.0] * 30)
    assert fallas_de_ondas(X) and not fallas_de_ondas(X[:empieza + 14] + X[empieza + 15:])


def test_no_es_falla_lo_ondulado_que_ya_esta_en_la_pose():
    assert fallas_de_ondas(_paso(np.linspace(0, 0.5, 61))) == []


def test_no_cuenta_lo_que_todavia_lleva_la_mano():
    X = _paso(0.5 * np.sin(np.linspace(0, np.pi, 61)))
    assert fallas_de_ondas(X, visible=[15.0] * 61) == []


PUNO_VIEJO = "2dd776ea7d73f7c1"      # la huella de la pieza que se arrugaba


def _puno_viejo() -> Path | None:
    """La pieza que se arrugaba: en su carpeta o, desde que la buena la ocupa, en el respaldo. Se reconoce por su
    huella, para no tomar la buena por ella si algún día se borra el respaldo."""
    for c in ("D:/nudos/respaldo/cuadros-puno-de-mono-vieja", "D:/nudos/cuadros/puno-de-mono"):
        info = Path(c) / "atado.json"
        if info.exists() and json.loads(info.read_text(encoding="utf-8")).get("huella") == PUNO_VIEJO:
            return Path(c)
    return None


@pytest.mark.parametrize("cual, mal", [("antes", True), ("ahora", False)])
def test_el_puno_de_mono_antes_y_ahora(cual, mal):
    carpeta = _puno_viejo() if cual == "antes" else Path("D:/nudos/cuadros/puno-de-mono-22dic-c")
    if carpeta is None or not (carpeta / "atado.npz").exists():
        pytest.skip(f"la pieza guardada del puño de mono ({cual}) no está en esta computadora")
    ruta = carpeta / "atado.npz"
    with np.load(ruta) as z:
        X = [z[f"t2c{i}"].astype(float) for i in range(457)]
        assert bool(fallas_de_ondas(X, z["t2v"])) == mal


# --------------------------------------------------------------------------
# En la orden `video`: la previa avisa y el 4K se detiene
# --------------------------------------------------------------------------
class Sigue(Exception):
    """El video pasó de la revisión: iba a atar el error, lo que viene antes de dibujar."""


def _hacer(monkeypatch, alto=0.5, **k):
    """`armado.hacer` con un nudo de dos pasos y el apretado, y con ondas de `alto` d en el paso 3."""
    def sigue(*_, **__):
        raise Sigue
    onda = _paso(alto * np.sin(np.linspace(0, np.pi, 61)))
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    monkeypatch.setattr(V, "atar", lambda m: ([V.Tramo(2, "punta", _paso(np.zeros(61)), {}, [], {}),
                                               V.Tramo(3, "punta", onda, {}, [], {})], None))
    monkeypatch.setattr(V, "errores", sigue)
    avisos = []
    A.hacer(SimpleNamespace(spec=SimpleNamespace(slug="x"), fallas=[]), aviso=avisos.append, **k)


def test_el_4k_se_detiene_antes_de_dibujar_y_dice_donde(monkeypatch):
    with pytest.raises(V.VideoError, match=r"(?s)--con-ondas.*x, paso 3: la cuerda se ondula.*entre los cuadros \d+ y \d+"):
        _hacer(monkeypatch)


@pytest.mark.parametrize("k", [{"previa": True}, {"con_ondas": True}, {"alto": 0.0}])
def test_la_previa_la_opcion_y_un_nudo_liso_siguen(monkeypatch, k):
    with pytest.raises(Sigue):
        _hacer(monkeypatch, **k)


def test_el_apretado_se_nombra_y_lo_que_lleva_la_mano_no_cuenta():
    X = _paso(0.5 * np.sin(np.linspace(0, np.pi, 61)))
    o, = V.ondas_del_atado("x", [V.Tramo(4, "apretar", X, {}, [], {}), V.Tramo(3, "mano", X, {}, [], {}, [15.0] * 61)])
    assert o.startswith("x, el apretado: ")


def test_donde_la_mano_solo_acomoda_bastan_menos_dobleces():
    """El rizo 4 (24 dic): 6 dobleces durante 1,05 s, y la revisión pedía 8. Al enhebrar, esos los hace el propio nudo."""
    X = [_cuerda(a, ancho=4.5) for a in 0.5 * np.sin(np.linspace(0, np.pi, 61))]
    assert ONDA_ACOMODA <= max(n for _, _, n in ondas(X[30], H)) < ONDA_CUANTOS
    for modo, marca in (("mano", True), ("barrido", True), ("punta", False), ("apretar", False)):
        assert bool(V.ondas_del_atado("x", [V.Tramo(4, modo, X, {}, [], {})])) == marca, modo


def test_la_cola_repite_las_ondas_al_final(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    monkeypatch.setattr(V, "carpeta_videos", lambda slug=None: tmp_path)
    monkeypatch.setattr(V, "preparar", lambda slug: slug)
    monkeypatch.setattr(V, "adelantar", lambda slug, aviso: True)
    monkeypatch.setattr(V, "video", lambda slug, **k: {"ondas": ["a, paso 3: se ondula"] if slug == "a" else []})
    assert V.cola(["a", "b"], previa=True) == 0
    fin = capsys.readouterr().out.rstrip().splitlines()[-2:]
    assert fin[0].startswith("OJO") and fin[1] == "  a, paso 3: se ondula"
    assert "OJO" in (tmp_path / "cola.txt").read_text(encoding="utf-8")
    V.cola(["b"], previa=True)
    assert "OJO" not in capsys.readouterr().out
