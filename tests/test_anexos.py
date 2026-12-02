"""Los anexos del libro (T12): cada nudo de las listas de la Wak y de la Tropa está en su anexo,
con quién lo valora, y los términos de una sección no salen de su anexo.

Las listas de abajo se copian a mano de lo que decidió Gabriel (docs/decisiones.md, «La fase 6»,
1 dic de 2026) y de la lectura de las Brújulas que confirmó, para que un error en
config/secciones.yaml no pase sin que se note."""
import html

import pytest

from nudos.anexos import (AnexoError, ajenos, comprobar_terminos, grupos_de_terminos,
                          html_seccion, leer_secciones)
from nudos.ficha import terminos_encontrados, texto_visible
from nudos.libro import html_anexos, nudos_del_libro, paginas, primera_pagina_anexos

U_SURE = ["simple", "ocho", "rizo", "ballestrinque", "vuelta-de-escota", "as-de-guia", "margarita",
          "vuelta-de-braza", "arnes-de-hombre", "pescador", "media-llave-y-dos-cotes", "fugitivo",
          "tensor", "amarre-cuadrado", "amarre-redondo", "amarre-diagonal", "amarre-tripode"]
SENUK = ["cabeza-de-turco"]
TROPA = {   # Brújula: {slug: tipo}
    "Brújula de Bronce": {"rizo": None, "arnes-de-hombre": None, "vuelta-de-escota": None,
                          "media-llave-y-dos-cotes": None, "pescador": None, "margarita": None,
                          "as-de-guia": None},
    "Brújula de Plata": {"vuelta-de-braza": "optativo", "silla-de-bombero": "optativo",
                         "ballestrinque": "basico", "ballestrinque-doble": "optativo"},
    "Brújula de Oro": {"presilla-de-alondra": "optativo", "eslinga-de-barril": "dominar",
                       "eslinga-de-andamio": "dominar", "nudo-aguja": "optativo",
                       "refuerzo-de-cabo": "dominar", "cabeza-de-turco": "optativo"},
    "Brújula de Platino": {"amarre-cuadrado": "basico", "amarre-diagonal": "basico",
                           "amarre-redondo": "basico", "amarre-tripode": "optativo"},
}


@pytest.fixture(scope="module")
def libro():
    return nudos_del_libro()


@pytest.fixture(scope="module")
def secciones(libro):
    return {s.clave: s for s in leer_secciones(slugs={s.slug for s in libro})}


def _de_la_etapa(seccion, nombre):
    etapa = next(e for e in seccion.etapas if e.nombre == nombre)
    return [n for g in etapa.grupos for n in g.nudos]


def test_las_listas_de_la_wak_son_las_de_gabriel(secciones):
    wak = secciones["wak"]
    assert [n.slug for n in _de_la_etapa(wak, "U-suré")] == U_SURE
    assert [n.slug for n in _de_la_etapa(wak, "Sênuk")] == SENUK
    assert "dirigentes" in wak.valoran and "Consejo de Wak" in wak.valoran


def test_las_brujulas_de_la_tropa_son_las_confirmadas(secciones):
    tropa = secciones["tropa"]
    assert [e.nombre for e in tropa.etapas] == list(TROPA)
    for brujula, nudos in TROPA.items():
        assert {n.slug: n.tipo for n in _de_la_etapa(tropa, brujula)} == nudos
    assert "Guía de Patrulla" in tropa.valoran and "dirigente" in tropa.valoran


def test_cada_nudo_de_cada_lista_esta_en_su_anexo_con_su_pagina(libro, secciones):
    pags = paginas(libro)
    por_slug = {s.slug: s for s in libro}
    for sec in secciones.values():
        hoja = html_seccion(sec, por_slug, pags)
        assert html.escape(sec.valoran) in hoja
        for n in sec.nudos():
            assert f'{por_slug[n.slug].nombre}' in hoja
            assert f'<td class="p">{pags[n.slug]}</td>' in hoja


def test_los_simbolos_de_las_brujulas_no_van_en_el_libro(libro, secciones):
    documento = html_anexos(libro, list(secciones.values()))
    assert not any(c in documento for c in "✓★")
    assert "<td class=\"tipo\">+" not in documento


def test_cada_anexo_usa_solo_los_terminos_de_su_seccion(libro, secciones):
    documento = html_anexos(libro, list(secciones.values()))
    hojas = documento.split('<section class="pagina')[1:]
    assert len(hojas) == len(secciones)
    for sec, hoja in zip(secciones.values(), hojas):
        assert comprobar_terminos(sec, hoja) == []
    # Y cada uno usa los suyos: la prueba no pasa por no mirar.
    assert terminos_encontrados(texto_visible(hojas[0]), ["U-suré", "Consejo de Wak"])
    assert terminos_encontrados(texto_visible(hojas[1]), ["Brújula", "patrulla"])


def test_la_prueba_de_terminos_encuentra_uno_de_otra_seccion(secciones):
    assert comprobar_terminos(secciones["wak"], "<p>Lo valora el Guía de Patrulla.</p>") == ["patrulla"]
    assert comprobar_terminos(secciones["tropa"], "<p>Como en la Wak.</p>") == ["Wak"]


def test_los_grupos_de_terminos_salen_del_archivo():
    grupos = grupos_de_terminos()
    assert {"Wak", "Tropa", "Otras secciones"} <= set(grupos)
    assert "U-suré" in grupos["Wak"] and "patrulla" in grupos["Tropa"]
    assert "Brújula" in ajenos("wak", grupos) and "Wak" in ajenos("tropa", grupos)


def test_los_anexos_van_despues_de_las_fichas(libro):
    pags = paginas(libro)
    assert primera_pagina_anexos(libro) == max(pags.values()) + 2


def test_un_nudo_que_no_es_de_la_edicion_no_entra(tmp_path):
    ruta = tmp_path / "secciones.yaml"
    ruta.write_text("wak:\n  titulo: La Wak\n  intro: x\n  valoran: x\n  etapas:\n"
                    "    - nombre: U-suré\n      grupos:\n        - nudos: [{slug: inventado}]\n",
                    encoding="utf-8")
    with pytest.raises(AnexoError, match="inventado"):
        leer_secciones(ruta, slugs={"simple"})


def test_un_texto_con_coma_sin_comillas_no_pasa(tmp_path):
    ruta = tmp_path / "secciones.yaml"
    ruta.write_text("tropa:\n  titulo: La Tropa\n  intro: x\n  valoran: x\n  tipos:\n"
                    "    optativo: {nombre: Optativo, texto: Se suma, si quieres.}\n  etapas: []\n",
                    encoding="utf-8")
    with pytest.raises(AnexoError, match="comillas"):
        leer_secciones(ruta)
