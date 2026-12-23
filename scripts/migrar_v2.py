"""Migra las especificaciones de specs/ al formato v2, que no tiene filtro 2 (Gabriel, 30 de noviembre
de 2026: «Mejor eliminemos del todo el filtro 2 del proyecto»).

Uso, desde la raíz: python scripts/migrar_v2.py

En cada especificación:
- sale el registro del filtro 2, con el rol y el código de quien lo hizo (queda en la historia de git);
- el estado `novato-ok`, que ya no existe, pasa a `cuerda-ok`, y un nudo en `cuerda-ok` con su visor en
  el sitio (publicados.txt) pasa a `publicado`. Menos los de PENDIENTES;
- el comentario de los filtros dice solo el filtro 1.

Cambia el texto y no lo vuelve a escribir desde YAML, para no perder los comentarios. Correrlo otra vez
no cambia nada.
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
# Al migrar, la cabeza de turco ganaba un paso, el anillo, y le faltaba repetir el filtro 1. Lo pasó el
# mismo 30 de noviembre, y su especificación pasó a `publicado` aparte.
# La eslinga de barril y el prusik están publicados con su versión anterior: esperan volver a publicarse con su
# ficha corregida (23 dic).
PENDIENTES = ("cabeza-de-turco", "eslinga-de-barril", "prusik")
COMENTARIO = "# El filtro 1: Gabriel ata cada paso con cuerda real, con la ficha impresa.\n"
_COMENTARIOS = (
    "# Los filtros humanos. El filtro 2 está en pausa desde el 9 de noviembre de 2026.\n",
    "# Los dos filtros humanos (ver la definición de terminado del plan). Del probador del\n"
    "# filtro 2 se registran solo el rol y un código; la tabla de códigos vive fuera del repositorio.\n",
)
_FILTRO_2 = re.compile(r"^  - filtro: 2\n(?:    \S.*\n)+", re.M)


def migrar(texto: str, slug: str, publicados) -> str:
    """El texto de la especificación de `slug`, en el formato v2."""
    for viejo in _COMENTARIOS:
        texto = texto.replace(viejo, COMENTARIO)
    texto = _FILTRO_2.sub("", texto)
    texto = re.sub(r"^estado: novato-ok$", "estado: cuerda-ok", texto, flags=re.M)
    if slug in publicados and slug not in PENDIENTES:
        texto = re.sub(r"^estado: cuerda-ok$", "estado: publicado", texto, flags=re.M)
    return texto


def main() -> int:
    publicados = {linea.split("#", 1)[0].strip()
                  for linea in (RAIZ / "publicados.txt").read_text(encoding="utf-8").splitlines()} - {""}
    for ruta in sorted((RAIZ / "specs").glob("*.yaml")):
        antes = ruta.read_text(encoding="utf-8")
        despues = migrar(antes, ruta.stem, publicados)
        if despues != antes:
            ruta.write_text(despues, encoding="utf-8", newline="\n")
            print(f"{ruta.name}: migrada")
    return 0


if __name__ == "__main__":
    sys.exit(main())
