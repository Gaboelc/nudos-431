"""Los cuadros guardados de `prueba-atar`, que arman la previa (nudos/prueba_atar.py)."""
import numpy as np

from nudos import animar as an
from nudos import prueba_atar as pa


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
