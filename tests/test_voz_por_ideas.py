"""El paso de las tandas aprobadas de «En la práctica» a las especificaciones (scripts/voz_por_ideas.py):
sobre copias, sin tocar las de verdad. Se borra con él."""
import importlib.util
import shutil

import pytest
import yaml

from nudos import RAIZ, SPECS
from nudos.spec import desde_datos

_mod = importlib.util.spec_from_file_location("voz_por_ideas", RAIZ / "scripts" / "voz_por_ideas.py")
V = importlib.util.module_from_spec(_mod)
_mod.loader.exec_module(V)

TANDA = '''### La primera tanda de los 33 (aprobada el 30 nov)

#### 1. Ballestrinque, en la tienda (`perimetro-de-estacas`)

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con ballestrinques se arma el perímetro.» | 6,6 s |
| hace | «Cada uno sujeta la cuerda a su estaca.» | 5,1 s |
| por qué | «Al tirar, las vueltas aprietan la estaca, y el nudo no se corre.» (por confirmar) | 8,9 s |
| uso | «La cuerda se tensa, y el nudo se queda en su lugar.» | 5,4 s |

### La segunda tanda de los 33 (borrador, espera a Gabriel)

#### 1. Rizo, en la tienda (`colchoneta-enrollada`)

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con un rizo atas la colchoneta enrollada.» | 3,5 s |

### Lo que cuesta
'''


@pytest.fixture
def specs(tmp_path):
    d = tmp_path / "specs"
    shutil.copytree(SPECS, d)
    return d


def test_solo_pasan_las_tandas_aprobadas():
    assert V.tandas(TANDA) == {"perimetro-de-estacas": [
        ("para", "Con ballestrinques se arma el perímetro."), ("hace", "Cada uno sujeta la cuerda a su estaca."),
        ("por-que", "Al tirar, las vueltas aprietan la estaca, y el nudo no se corre."),
        ("uso", "La cuerda se tensa, y el nudo se queda en su lugar.")]}


def test_cambia_la_voz_de_la_aplicacion_y_nada_mas(specs):
    cambios = V.preparar(TANDA, specs)
    (ruta, texto), = cambios.items()
    antes = ruta.read_text(encoding="utf-8")
    assert ruta.name == "ballestrinque.yaml"
    # Fuera de la voz, la especificación es la misma, letra por letra, con sus comentarios.
    i = antes.index("    voz:", antes.index("  aplicacion:\n"))
    assert texto.startswith(antes[:i])
    cola = antes[i:].split("\n")
    fin = next(k for k, l in enumerate(cola[1:], 1) if not l.startswith("      "))
    assert texto.endswith("\n".join(cola[fin:])) and len("\n".join(cola[fin:])) > 100
    # La voz queda por ideas, y la especificación se carga.
    spec = desde_datos(yaml.safe_load(texto))
    assert [i.idea for i in spec.video.aplicacion.ideas] == ["para", "hace", "por-que", "uso"]
    assert spec.video.aplicacion.voz == " ".join(d for _, d in V.tandas(TANDA)["perimetro-de-estacas"])
    # Y no se escribió nada todavía.
    assert ruta.read_text(encoding="utf-8") == antes


def test_lo_que_ya_paso_no_se_vuelve_a_tocar(specs):
    for ruta, texto in V.preparar(TANDA, specs).items():
        ruta.write_text(texto, encoding="utf-8", newline="\n")
    assert V.preparar(TANDA, specs) == {}


@pytest.mark.parametrize("malo,mensaje", [
    (("Cada uno sujeta", "Así sujeta cada uno"), "ballestrinque: usa palabras que Gabriel no diría: así"),
    (("| hace |", "| uso |"), "ballestrinque: .*las ideas van en este orden"),
    (("perimetro-de-estacas", "castillo"), "la escena «castillo» no es de ninguna especificación"),
    (("| uso | «La cuerda se tensa, y el nudo se queda en su lugar.» | 5,4 s |\n", ""), "le falta: uso"),
])
def test_si_algo_falla_no_se_escribe_ninguna(specs, malo, mensaje):
    with pytest.raises(V.VozError, match=mensaje):
        V.preparar(TANDA.replace(*malo, 1), specs)


def test_las_tandas_del_archivo_de_la_tarea_pasan_enteras(specs):
    texto = (RAIZ / "tasks" / "t" / "practica.md").read_text(encoding="utf-8")
    quedan = V.tandas(texto)
    # Las que ya están en las especificaciones no cuentan como cambio, pero se comprueban igual.
    cambios = V.preparar(texto, specs)
    assert len(quedan) >= 11 and len(quedan) % 11 == 0
    for ruta, nuevo in cambios.items():
        ap = yaml.safe_load(nuevo)["video"]["aplicacion"]
        assert quedan[ap["escena"]] == [(x["idea"], x["dice"]) for x in ap["voz"]]
        assert all(len(l) <= V.ANCHO for l in V.bloque(quedan[ap["escena"]]).splitlines())


def test_dos_nudos_con_la_misma_escena_no_pasan():
    with pytest.raises(V.VozError, match="está dos veces"):
        V.tandas(TANDA + TANDA)
