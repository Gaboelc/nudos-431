"""Los cuadros guardados de `prueba-atar`, que arman la previa (nudos/prueba_atar.py)."""
import json

import numpy as np
import pytest

from nudos import animar as an
from nudos import prueba_atar as pa


@pytest.fixture(scope="module")
def espanol():
    from nudos.prueba_blender import construir_pilotos
    return construir_pilotos(["as-de-guia-espanol"])["as-de-guia-espanol"]


_RONDA: list = []       # el final de la ficha, que tarda unos segundos: una sola vez


def _apretado(m, elige: str, fallas=()):
    """El apretado del español, de mentira: tres cuadros del último paso a uno de los dos finales de verdad."""
    f = m.pasos[-1]
    if not _RONDA:
        _RONDA.append(an._rondas_como_ficha(m.spec, f)[-1])
    finales = {"motor": np.asarray(m.apretado.puntos, float), "ficha": _RONDA[0]}
    A, Z = np.asarray(f.puntos, float), finales[elige]
    return an.Animado(f.n + 1, "apretar", [A, (A + Z) / 2, Z], {}, {}, {"apretar": (1, 2)}, list(fallas), {}, finales=finales, elige=elige)


def test_lo_resaltado_va_a_lo_largo_de_la_cuerda_del_video(tmp_path):
    # Con lo resaltado de la ficha, sin el firme que el video lleva de más, la previa pintaba otro pedazo: en el as de
    # guía español 4, 82 d más atrás, fuera del cuadro.
    from nudos.prueba_blender import construir_pilotos
    m = construir_pilotos(["as-de-guia-espanol"])["as-de-guia-espanol"]
    PV = {p.n: p for p in an.poses_video(m)}
    cuadros = [pa.Cuadro(PV[n].puntos, n, "pausa", PV[n].resaltado) for n in (1, 4)]
    pa.guardar("as-de-guia-espanol", cuadros, [], tmp_path)
    uno, cuatro = pa.cargar_cuadros("as-de-guia-espanol", m, tmp_path)
    assert uno.resaltado is None
    assert np.allclose(cuatro.resaltado, PV[4].resaltado)
    ficha = m.pasos[3].resaltado
    assert cuatro.resaltado[0] - ficha[0] > 80.0


def test_el_apretado_va_despues_del_ultimo_paso_y_se_guarda(espanol, tmp_path):
    m, a = espanol, _apretado(espanol, "ficha")
    cuadros = pa.linea_de_tiempo(m, [a])
    pausa = round(pa.PAUSA * pa.FPS)
    assert [c.fase for c in cuadros[pausa:]] == ["apretar"] * 2 + ["pausa"] * pausa
    # Termina quieto en el nudo apretado, que no es un paso y no resalta nada.
    assert np.allclose(cuadros[-1].X, a.X[-1]) and cuadros[-1].paso == 8 and cuadros[-1].resaltado is None
    pa.guardar("as-de-guia-espanol", cuadros, [a], tmp_path)
    otra = pa.cargar_cuadros("as-de-guia-espanol", m, tmp_path)
    assert len(otra) == len(cuadros) and otra[-1].resaltado is None and np.allclose(otra[-1].X, a.X[-1], atol=1e-4)
    # Y tiene su cámara, también en la pausa del final.
    pa.poner_camaras(otra, pa.tomas(m.spec, m, otra, 16 / 9))
    assert all(c.camara is not None for c in otra)


def test_avisa_si_termina_con_el_final_menos_apretado(espanol):
    # El del motor deja 151 d de cuerda dentro del español, y el de la ficha, 126: el programa elegía el del motor.
    mal, bien = pa.revisar_apretado(espanol, _apretado(espanol, "motor")), pa.revisar_apretado(espanol, _apretado(espanol, "ficha"))
    assert mal["dentro"] == bien["dentro"] and mal["dentro"]["motor"] > mal["dentro"]["ficha"] + 20.0
    assert "«motor»" in mal["aviso"] and "aviso" not in bien
    assert any("AVISO" in x for x in pa.decir_apretado(mal)) and not any("AVISO" in x for x in pa.decir_apretado(bien))
    # Es un aviso, no una falla.
    assert mal["fallas"] == 0
    assert "no se aprieta" in pa.decir_apretado(pa.revisar_apretado(espanol, None))[0]


def test_no_avisa_si_el_final_de_la_ficha_se_eligio_mirandolo(espanol, monkeypatch):
    # Como el arnés de hombre: Gabriel eligió el de la ficha, que deja un poco más de cuerda que el del motor.
    a = _apretado(espanol, "ficha")
    a.finales = {"motor": a.finales["ficha"], "ficha": a.finales["motor"]}
    assert "aviso" not in pa.revisar_apretado(espanol, a)
    monkeypatch.setattr(an, "APRETAR_POR_RONDAS", {})
    assert "«ficha»" in pa.revisar_apretado(espanol, a)["aviso"]


def test_la_imagen_lleva_el_paso_y_los_finales_que_se_compararon(espanol, tmp_path):
    from PIL import Image

    from nudos.hoja import ANCHO
    ruta = pa.imagen_finales(espanol, _apretado(espanol, "ficha"), tmp_path / "finales.png")
    im = np.asarray(Image.open(ruta).convert("L"), float)
    assert im.shape[1] == 3 * ANCHO
    # Los tres dibujos son distintos.
    paso, motor, ficha = (im[40:, k * ANCHO:(k + 1) * ANCHO] for k in range(3))
    assert np.abs(paso - motor).mean() > 1.0 and np.abs(motor - ficha).mean() > 1.0
    assert pa.imagen_finales(espanol, None, tmp_path / "nada.png") is None


@pytest.mark.parametrize("apretado, veces", [(True, 1), (False, 0)])
def test_prueba_atar_aprieta_el_nudo_y_suma_sus_fallas(espanol, tmp_path, monkeypatch, capsys, apretado, veces):
    pedidos = []
    monkeypatch.setattr("nudos.prueba_blender.construir_pilotos", lambda slugs: {"as-de-guia-espanol": espanol})
    monkeypatch.setattr(an, "animar", lambda spec, m: [])
    monkeypatch.setattr(an, "animar_apretado", lambda spec, m: pedidos.append(1) or _apretado(m, "motor", ["Apretado: una falla"]))
    informe = pa.prueba(("as-de-guia-espanol",), tmp_path, video=False, previa=False, apretado=apretado)
    dicho = capsys.readouterr().out
    assert len(pedidos) == veces
    assert informe["as-de-guia-espanol"]["fallas"] == ["Apretado: una falla"] * veces
    assert (tmp_path / "as-de-guia-espanol-finales.png").exists() == apretado and ("AVISO" in dicho) == apretado
    guardado = json.loads((tmp_path / "informe.json").read_text(encoding="utf-8"))
    assert ("apretado" in guardado["as-de-guia-espanol"]) == apretado
