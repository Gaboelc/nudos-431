"""El glosario del libro (T11): toda palabra del vocabulario controlado que aparece en alguna
ficha tiene su entrada, y el índice pone cada ficha en su página."""
import pytest

from nudos.estado import leer_edicion
from nudos.ficha import terminos_encontrados
from nudos.libro import (FAMILIAS, PAGINAS_INICIO, clave_alfabetica, indice_alfabetico,
                         leer_glosario, leer_vocabulario, nudos_del_libro, paginas,
                         terminos_en, texto_de_ficha)


@pytest.fixture(scope="module")
def vocabulario():
    return leer_vocabulario()


@pytest.fixture(scope="module")
def glosario():
    return leer_glosario()


@pytest.fixture(scope="module")
def libro():
    return nudos_del_libro()


def test_cada_palabra_de_cuerda_de_las_fichas_esta_en_el_glosario(vocabulario, glosario, libro):
    definidos = {e.termino for e in glosario}
    faltan: dict[str, list[str]] = {}
    for s in libro:
        for termino in terminos_en(texto_de_ficha(s), vocabulario) - definidos:
            faltan.setdefault(termino, []).append(s.slug)
    assert not faltan, ("Términos del vocabulario que usan las fichas y el glosario no explica: "
                        + "; ".join(f"{t} ({', '.join(slugs)})" for t, slugs in sorted(faltan.items())))


def test_cada_entrada_es_un_termino_del_vocabulario_y_no_se_repite(vocabulario, glosario):
    terminos = [e.termino for e in glosario]
    assert len(terminos) == len(set(terminos))
    assert set(terminos) <= set(vocabulario)


def test_el_glosario_explica_los_nombres_de_las_imagenes(glosario):
    # render/escena.js escribe «Firme» y «Chicote» junto a la cuerda (nudos/imprimir.py, nombres).
    assert {"Firme", "Chicote"} <= {e.etiqueta for e in glosario}


def test_el_glosario_es_propio_y_sin_terminos_de_seccion(glosario):
    texto = " ".join(f"{e.termino} {e.definicion}" for e in glosario)
    assert terminos_encontrados(texto) == []


@pytest.mark.parametrize("texto, esperado", [
    ("Pasa el chicote por la gaza.", {"chicote", "gaza"}),
    ("Da dos COTES al firme", {"cote", "firme"}),
    ("La gazapera no es una gaza", {"gaza"}),          # palabra completa
    ("Los ahorcados aprietan las vueltas", {"ahorcado", "vuelta"}),
    ("Una mosquetón y un mosqueton", {"mosquetón"}),    # sin importar las tildes
])
def test_la_busqueda_de_terminos(vocabulario, texto, esperado):
    assert terminos_en(texto, vocabulario) == esperado


def test_la_prueba_detecta_un_termino_nuevo_sin_entrada(vocabulario, glosario, libro):
    """Si una ficha empieza a usar una palabra del vocabulario que el glosario no tiene, la
    prueba de arriba la encuentra."""
    from dataclasses import replace
    s = replace(libro[0], usos="Sirve para asegurar la driza ya falcaceada.")
    definidos = {e.termino for e in glosario}
    assert terminos_en(texto_de_ficha(s), vocabulario) - definidos == {"falcaceado"}


# --------------------------------------------------------------------------
# El índice
# --------------------------------------------------------------------------
def test_el_libro_tiene_los_nudos_de_la_edicion_ordenados_por_familia(libro):
    assert sorted(s.slug for s in libro) == sorted(s for t in leer_edicion().values() for s in t)
    orden = [FAMILIAS.index(s.familia) for s in libro]
    assert orden == sorted(orden)


def test_cada_ficha_empieza_en_una_pagina_izquierda(libro):
    pags = paginas(libro)
    assert len(PAGINAS_INICIO) % 2 == 1
    assert all(p % 2 == 0 for p in pags.values())
    assert sorted(pags.values()) == list(range(len(PAGINAS_INICIO) + 1,
                                               len(PAGINAS_INICIO) + 1 + 2 * len(libro), 2))


def test_el_orden_alfabetico_es_el_del_espanol():
    nombres = ["Ñandú", "Nudo aguja", "Ocho", "Árbol", "as de guía", "Nylon"]
    assert sorted(nombres, key=clave_alfabetica) == ["Árbol", "as de guía", "Nudo aguja", "Nylon",
                                                     "Ñandú", "Ocho"]


def test_el_indice_alfabetico_lleva_los_otros_nombres(libro):
    html = indice_alfabetico(libro, paginas(libro))
    escota = next(s for s in libro if s.slug == "vuelta-de-escota")
    assert escota.otros_nombres
    for otro in escota.otros_nombres:
        assert f"{otro[:1].upper() + otro[1:]}</span>, mira Vuelta de escota" in html


# Las definiciones que nombran un nudo de la edición a propósito, como ejemplo.
NUDOS_NOMBRADOS = {("cordino", "Prusik"), ("remate", "Simple")}


def test_ninguna_definicion_usa_el_nombre_de_un_nudo_como_palabra_comun(glosario, libro):
    # «Rizo», «ocho», «margarita» o «tensor» son nombres de nudos: una definición que los usa
    # como palabra común confunde (Gabriel, 2 dic: «coca» decía «un rizo»; ahora, «un lazo»).
    import re
    from nudos.libro import normal
    nombres = {n for s in libro for n in (s.nombre, *s.otros_nombres)}
    usados = {(e.termino, n) for e in glosario for n in nombres
              if re.search(rf"(?<!\w){re.escape(normal(n))}(?!\w)", normal(e.definicion))}
    assert usados <= NUDOS_NOMBRADOS, f"Definiciones con el nombre de un nudo: {sorted(usados - NUDOS_NOMBRADOS)}"
