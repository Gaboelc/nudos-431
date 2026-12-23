"""Estado de producción: el estado declarado no dice más que los hechos, y la tabla de los
36 nudos de la edición 1."""
import datetime as dt

import pytest
import yaml

from nudos import SPECS
from nudos.__main__ import main
from nudos.estado import SIN_ESPECIFICACION, faltan_para, leer_edicion, nudo, nudos, ultimo_filtro
from nudos.exportar import leer_publicados
from nudos.spec import ESTADOS, SpecError, cargar, desde_datos

DIA = dt.date(2026, 11, 7)


def as_de_guia(**cambios):
    """El as de guía con otros campos, sin escribir ningún archivo."""
    with open(SPECS / "as-de-guia.yaml", encoding="utf-8") as f:
        datos = yaml.safe_load(f)
    datos.update(cambios)
    return desde_datos({k: v for k, v in datos.items() if v is not None})


def filtro(resultado="aprobado", fecha=DIA):
    return {"filtro": 1, "fecha": fecha, "resultado": resultado}


# --- La edición ------------------------------------------------------------

def test_la_edicion_tiene_36_nudos_sin_repetir():
    slugs = [s for tanda in leer_edicion().values() for s in tanda]
    assert len(slugs) == 36   # 35 hasta que el pescador pasó a dos fichas (13 nov)
    assert len(set(slugs)) == 36


def test_cada_especificacion_y_cada_nudo_publicado_estan_en_la_edicion():
    slugs = {s for tanda in leer_edicion().values() for s in tanda}
    assert {p.stem for p in SPECS.glob("*.yaml")} <= slugs
    assert set(leer_publicados()) <= slugs


# --- El campo ----------------------------------------------------------------

def test_sin_estado_es_borrador():
    assert as_de_guia(estado=None).estado == "borrador"


@pytest.mark.parametrize("estado", ["listo", "novato-ok"])   # novato-ok era el del filtro 2, hasta la v1.17
def test_el_estado_es_uno_de_los_cuatro(estado):
    assert ESTADOS == ("borrador", "modelado", "cuerda-ok", "publicado")
    with pytest.raises(SpecError, match="borrador, modelado, cuerda-ok o publicado"):
        as_de_guia(estado=estado)


# --- Lo que dicen los hechos ------------------------------------------------

def test_los_estados_declarados_coinciden_con_los_hechos():
    problemas = [f"{n.slug}: {p}" for n in nudos() for p in n.problemas]
    assert problemas == []


def test_los_nudos_del_piloto_estan_donde_se_espera():
    estados = {n.slug: n.declarado for n in nudos()}
    for slug in ("as-de-guia", "ballestrinque", "vuelta-de-escota", "amarre-cuadrado"):
        assert estados[slug] == "publicado"
    # Los 36 tienen el filtro 1 y su visor en el sitio. El de la cabeza de turco es el del anillo (30 nov).
    # La eslinga de barril pasó el suyo otra vez el 22 dic, con el paso 4 corregido, y el prusik corregido, también: falta
    # que los lleve el sitio.
    assert {s: e for s, e in estados.items() if e != "publicado"} == {"eslinga-de-barril": "cuerda-ok", "prusik": "cuerda-ok"}
    assert [(f.fecha, f.ficha) for f in cargar("cabeza-de-turco").filtros] == [
        (dt.date(2026, 11, 23), "e1a2f47"), (dt.date(2026, 11, 30), "519c634")]
    sin_spec = [s for s in estados if not (SPECS / f"{s}.yaml").is_file()]
    # Desde la tanda 5 (23 nov), los 36 nudos de la edición 1 tienen especificación.
    assert all(estados[s] == SIN_ESPECIFICACION for s in sin_spec)


def test_publicado_sin_el_filtro_1_es_un_problema():
    spec = as_de_guia(filtros=[filtro()])
    assert faltan_para(spec, "cuerda-ok", ["as-de-guia"]) == []
    # Con el filtro 1 y su página en el sitio, el nudo está terminado: no hay filtro 2 (30 nov).
    assert faltan_para(spec, "publicado", ["as-de-guia"]) == []
    assert faltan_para(as_de_guia(filtros=None), "publicado", ["as-de-guia"]) == ["falta el filtro 1"]


def test_publicado_fuera_de_publicados_txt_es_un_problema():
    assert faltan_para(as_de_guia(), "publicado", []) == ["no está en publicados.txt"]
    assert faltan_para(as_de_guia(), "cuerda-ok", []) == []


def test_modelado_necesita_el_texto_de_la_ficha():
    spec = as_de_guia(usos=None, precauciones=None, error=None)
    assert faltan_para(spec, "modelado", []) == [
        "le falta a la ficha: usos, precauciones, error"]
    assert faltan_para(spec, "borrador", []) == []


def test_vale_el_ultimo_filtro():
    tarde = DIA + dt.timedelta(days=1)
    no_paso = as_de_guia(filtros=[filtro(), filtro("no aprobado", tarde)])
    assert ultimo_filtro(no_paso, 1).resultado == "no aprobado"
    assert "no pasó" in faltan_para(no_paso, "cuerda-ok", [])[0]
    paso = as_de_guia(filtros=[filtro("no aprobado"), filtro(fecha=tarde)])
    assert faltan_para(paso, "cuerda-ok", []) == []


def test_el_estado_declarado_de_mas_sale_como_problema(monkeypatch):
    monkeypatch.setattr("nudos.estado.cargar", lambda slug: as_de_guia(filtros=None))
    n = nudo("as-de-guia", "Piloto", ["as-de-guia"])
    assert n.alcanzado == "modelado"
    assert n.problemas == ("dice «publicado», pero falta el filtro 1",)


def test_lo_que_bloquea_es_lo_que_falta_para_el_estado_siguiente(monkeypatch):
    por_slug = {n.slug: n for n in nudos()}
    assert por_slug["as-de-guia"].bloquea == por_slug["ballestrinque"].bloquea == ()
    monkeypatch.setattr("nudos.estado.cargar", lambda slug: as_de_guia(estado="modelado", filtros=None))
    assert nudo("as-de-guia", "Piloto", ["as-de-guia"]).bloquea == ("falta el filtro 1",)
    monkeypatch.setattr("nudos.estado.cargar", lambda slug: as_de_guia(estado="cuerda-ok"))
    assert nudo("as-de-guia", "Piloto", []).bloquea == ("no está en publicados.txt",)
    for n in por_slug.values():
        if n.declarado == SIN_ESPECIFICACION:
            assert n.bloquea == ()   # la tabla ya dice «sin especificación»


def test_un_borrador_completo_espera_la_revision_de_gabriel(monkeypatch):
    monkeypatch.setattr("nudos.estado.cargar", lambda slug: as_de_guia(estado=None))
    assert nudo("as-de-guia", "Piloto", []).bloquea == ("falta que Gabriel revise el borrador",)


# --- Construye sin fallas ------------------------------------------------------

@pytest.mark.parametrize("slug", sorted(p.stem for p in SPECS.glob("*.yaml")))
def test_los_nudos_modelados_construyen_sin_fallas(slug, modelos):
    spec = cargar(slug)
    if ESTADOS.index(spec.estado) < ESTADOS.index("modelado"):
        pytest.skip(f"{slug} es un borrador")
    # Los modelos de conftest.py: cada nudo se construye una sola vez en toda la corrida.
    assert modelos[slug].fallas == []


@pytest.mark.parametrize("slug", sorted(p.stem for p in SPECS.glob("*.yaml")))
def test_el_guion_no_cambia_el_modelo(slug, modelos):
    # La voz, la falla y el bloque «video» (formato v1.14) no entran al modelo.json: con ellos o
    # sin ellos sale el mismo, así que escribir el guion de un nudo no cambia su ficha.
    from dataclasses import replace

    from nudos.construir import datos_json
    from nudos.spec import Video
    spec = cargar(slug)
    if ESTADOS.index(spec.estado) < ESTADOS.index("modelado"):
        pytest.skip(f"{slug} es un borrador")
    modelo = modelos[slug]
    error = modelo.spec.error
    if error is not None:
        error = replace(error, voz=None, falla=None,
                        otros=tuple(replace(o, voz=None, falla=None) for o in error.otros))
    sin = replace(modelo.spec, video=Video(), error=error,
                  pasos=tuple(replace(p, voz=None) for p in modelo.spec.pasos))
    assert datos_json(replace(modelo, spec=sin)) == datos_json(modelo)


# --- La orden -----------------------------------------------------------------

def test_la_orden_muestra_los_36_nudos(capsys):
    assert main(["estado"]) == 0
    salida = capsys.readouterr().out
    lista = nudos()
    cuenta = {e: sum(n.declarado == e for n in lista) for e in (*reversed(ESTADOS), SIN_ESPECIFICACION)}
    assert salida.startswith("Edición 1: 36 nudos. "
                             + ", ".join(f"{c} {e}" for e, c in cuenta.items() if c) + ".")
    assert "Tanda 5: anfitriones especiales" in salida
    assert "robador" not in salida and "filtro 2" not in salida
