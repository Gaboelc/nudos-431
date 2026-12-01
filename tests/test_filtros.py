"""Registro del filtro 1 en la especificación. El filtro 2 se eliminó el 30 de noviembre de 2026 (formato v2)."""
import datetime as dt
import importlib.util

import pytest
import yaml

from nudos import RAIZ, SPECS
from nudos.spec import SpecError, cargar, desde_datos


def con_filtros(filtros):
    with open(SPECS / "as-de-guia.yaml", encoding="utf-8") as f:
        datos = yaml.safe_load(f)
    datos["filtros"] = filtros
    return desde_datos(datos)


FILTRO_1 = {"filtro": 1, "fecha": dt.date(2026, 11, 7), "resultado": "aprobado"}


def test_todos_los_nudos_pasaron_el_filtro_1():
    for ruta in sorted(SPECS.glob("*.yaml")):
        filtros = cargar(ruta).filtros
        assert filtros and {f.filtro for f in filtros} == {1}, ruta.stem
        assert filtros[-1].resultado == "aprobado", ruta.stem


@pytest.mark.parametrize("cambio, pista", [
    # Del probador no se guarda nada: ni su nombre, ni el rol y el código que tenía el filtro 2.
    ({"nombre": "Ana"}, "campos desconocidos: nombre"),
    ({"rol": "dirigente"}, "campos desconocidos: rol"),
    ({"codigo": "P01"}, "campos desconocidos: codigo"),
    ({"fecha": "7 de noviembre"}, "AAAA-MM-DD"),
    ({"resultado": "bien"}, "aprobado o no aprobado"),
    ({"filtro": 2}, "«filtro» es 1"),
    ({"filtro": 3}, "«filtro» es 1"),
    ({"filtro": True}, "«filtro» es 1"),
    ({"ficha": "la de ayer"}, "commit de la ficha"),
])
def test_el_registro_rechaza_lo_que_no_va(cambio, pista):
    with pytest.raises(SpecError, match=pista):
        con_filtros([{**FILTRO_1, **cambio}])


def test_un_filtro_que_no_pasa_tambien_se_registra():
    (f,) = con_filtros([{**FILTRO_1, "resultado": "no aprobado"}]).filtros
    assert f.resultado == "no aprobado"


# --- La migración a la v2 ----------------------------------------------------
@pytest.fixture(scope="module")
def migrar():
    ruta = RAIZ / "scripts" / "migrar_v2.py"
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_file_location("migrar_v2", ruta))
    modulo.__loader__.exec_module(modulo)
    return modulo.migrar


VIEJA = """# Estado de producción.
estado: cuerda-ok

# Los filtros humanos. El filtro 2 está en pausa desde el 9 de noviembre de 2026.
filtros:
  - filtro: 1
    fecha: 2026-11-07
    resultado: aprobado
  - filtro: 2
    fecha: 2026-11-07
    rol: dirigente
    codigo: P01
    resultado: aprobado

encuadre:   # este comentario se queda
  x: [-1, 1]
"""
NUEVA = """# Estado de producción.
estado: publicado

# El filtro 1: Gabriel ata cada paso con cuerda real, con la ficha impresa.
filtros:
  - filtro: 1
    fecha: 2026-11-07
    resultado: aprobado

encuadre:   # este comentario se queda
  x: [-1, 1]
"""


def test_la_migracion_quita_el_filtro_2_y_no_pierde_los_comentarios(migrar):
    assert migrar(VIEJA, "ocho", {"ocho"}) == NUEVA
    assert migrar(NUEVA, "ocho", {"ocho"}) == NUEVA


def test_la_migracion_no_publica_lo_que_no_esta_en_el_sitio_ni_lo_pendiente(migrar):
    sin_publicar = NUEVA.replace("estado: publicado", "estado: cuerda-ok")
    assert migrar(VIEJA, "ocho", set()) == sin_publicar
    assert migrar(VIEJA, "cabeza-de-turco", {"cabeza-de-turco"}) == sin_publicar
    assert migrar(VIEJA.replace("cuerda-ok", "novato-ok"), "ocho", set()) == sin_publicar


def test_las_especificaciones_ya_estan_migradas(migrar):
    from nudos.exportar import leer_publicados
    for ruta in sorted(SPECS.glob("*.yaml")):
        texto = ruta.read_text(encoding="utf-8")
        assert migrar(texto, ruta.stem, leer_publicados()) == texto, ruta.name
        assert "filtro 2" not in texto and "novato" not in texto, ruta.name
