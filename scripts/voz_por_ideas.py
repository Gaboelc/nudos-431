"""Pasa las tandas aprobadas de «En la práctica» a las especificaciones (formato v1.16).

Los textos de los 33 nudos se escriben y se revisan en tasks/t/practica.md, por tandas, sin tocar las
especificaciones: cada una que cambia vuelve a construir su modelo. Esto las pasa todas juntas, una sola
vez, al integrar:

    python scripts/voz_por_ideas.py               # qué cambiaría, sin escribir nada
    python scripts/voz_por_ideas.py --escribir

Solo lee las tandas que dicen «aprobada» en su título. De cada nudo cambia `video.aplicacion.voz` y nada
más, y antes de escribir comprueba el guion entero con las ideas puestas (`guion.problemas`). Si algo falla
en un nudo, no escribe ninguno. Un nudo que ya está al día no se toca. Cuando las tres tandas hayan pasado,
este archivo se borra.
"""
from __future__ import annotations

import re
import sys
import textwrap
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))          # en un worktree, sin esto importaría el nudos de la carpeta principal

import yaml  # noqa: E402

ANCHO = 100


class VozError(ValueError):
    """Una tanda no se puede pasar a las especificaciones."""


def tandas(texto: str) -> dict[str, list[tuple[str, str]]]:
    """Las ideas de cada nudo de las tandas aprobadas, por la escena de su título: en orden, cada una con
    lo que dice."""
    out: dict[str, list[tuple[str, str]]] = {}
    for tanda in re.split(r"^(?=### )", texto, flags=re.M):
        if not re.match(r"### La \w+ tanda de los 33 \(aprobada\b", tanda):
            continue
        for nudo in re.split(r"^(?=#### )", tanda, flags=re.M)[1:]:
            escena = re.match(r"#### \d+\. .+?\(`([a-z-]+)`\)", nudo)
            filas = re.findall(r"^\| (para|hace|por qué|arma|uso|cierre) \| «(.+?)»(?: \(por confirmar\))? \|", nudo, re.M)
            if escena is None or not filas:
                raise VozError(f"no se entiende: {nudo.splitlines()[0]}")
            if escena.group(1) in out:
                raise VozError(f"la escena «{escena.group(1)}» está dos veces")
            out[escena.group(1)] = [(i.replace("por qué", "por-que"), dice) for i, dice in filas]
    return out


def bloque(ideas: list[tuple[str, str]]) -> str:
    """Las ideas como van en la especificación."""
    out = ["    voz:"]
    for idea, dice in ideas:
        out += [f"      - idea: {idea}", "        dice: >-"]
        out += textwrap.wrap(dice, ANCHO, initial_indent=" " * 10, subsequent_indent=" " * 10,
                             break_long_words=False, break_on_hyphens=False)
    return "\n".join(out) + "\n"


def cambiar(texto: str, ideas: list[tuple[str, str]]) -> str:
    """La especificación con esas ideas en `video.aplicacion.voz`; lo demás, letra por letra."""
    m = re.search(r"^  aplicacion:\n(?:    (?!voz:).*\n)*(    voz:.*\n(?:      .*\n)*)", texto, re.M)
    if m is None:
        raise VozError("no tiene «video.aplicacion.voz»")
    return texto[:m.start(1)] + bloque(ideas) + texto[m.end(1):]


def comprobar(antes: str, despues: str, ideas: list[tuple[str, str]]) -> list[str]:
    """Lo que está mal en la especificación cambiada: el guion, o que haya cambiado otra cosa."""
    from nudos import guion as G
    from nudos.spec import SpecError, desde_datos
    a, d = yaml.safe_load(antes), yaml.safe_load(despues)
    voz = d["video"]["aplicacion"].pop("voz")
    a["video"]["aplicacion"].pop("voz")
    if a != d:
        return ["cambió algo más que la voz"]
    if voz != [{"idea": i, "dice": x} for i, x in ideas]:
        return ["la voz no quedó como en la tanda"]
    try:
        return G.problemas(desde_datos(yaml.safe_load(despues)))
    except SpecError as e:
        return [str(e)]


def preparar(texto: str, specs: Path) -> dict[Path, str]:
    """Lo que habría que escribir: cada especificación que cambia, con su texto nuevo. VozError, con todo lo
    que está mal, si algún nudo no pasa o alguna escena no tiene especificación."""
    quedan = tandas(texto)
    out, malos = {}, []
    for ruta in sorted(specs.glob("*.yaml")):
        antes = ruta.read_text(encoding="utf-8")
        datos = yaml.safe_load(antes)
        escena = ((datos.get("video") or {}).get("aplicacion") or {}).get("escena")
        ideas = quedan.pop(escena, None)
        if ideas is None:
            continue
        despues = cambiar(antes, ideas)
        malos += [f"{ruta.stem}: {m}" for m in comprobar(antes, despues, ideas)]
        if datos["video"]["aplicacion"]["voz"] != [{"idea": i, "dice": x} for i, x in ideas]:
            out[ruta] = despues
    malos += [f"la escena «{e}» no es de ninguna especificación" for e in quedan]
    if malos:
        raise VozError("\n".join(malos))
    return out


def main(args: list[str]) -> int:
    cambios = preparar((RAIZ / "tasks" / "t" / "practica.md").read_text(encoding="utf-8"), RAIZ / "specs")
    for ruta, texto in cambios.items():
        if "--escribir" in args:
            ruta.write_text(texto, encoding="utf-8", newline="\n")
        print(("escrita: " if "--escribir" in args else "cambiaría: ") + ruta.name)
    print(f"{len(cambios)} especificaciones" + ("" if "--escribir" in args or not cambios else " (con --escribir, se escriben)"))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except VozError as e:
        print(e, file=sys.stderr)
        sys.exit(1)
