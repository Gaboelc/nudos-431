"""Las formas de los «otros errores» que se ven quietos en el video, con la ✗, antes del paso correcto con la ✓.

Van en `specs/otros/<slug>.yaml`, aparte de la especificación: el título, el texto y la voz de cada error siguen en
`error.otros` de `specs/<slug>.yaml`, y aquí solo está la forma, que se une a su error por el título (`formas`).
Escribirlas en la especificación pedía cambiar nudos/spec.py, que entra en el sello del atado de los 36. El formato,
en docs/formato-spec.md, «Las formas de los otros errores».

Una forma no se guarda: se arma al montar el video, y la huella de la imagen de un cuadro quieto (`armado.rutas`) es
la de su cuerda. Por eso cambiar una vuelve a dibujar solo ese error. Unidades: diámetros (8 mm).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import yaml

from . import SPECS
from .spec import SpecError, _paso, _segmentos

CARPETA = SPECS / "otros"
CAMPOS = {"titulo", "paso", "bien", "como", "corta", "trazado", "secuencia", "segmentos", "resaltar"}
MANERAS = ("como", "corta", "trazado")
TERMINADO = "terminado"      # `bien`: se compara con el nudo ya apretado, y no con el paso


@dataclass(frozen=True)
class Forma:
    """La forma de un otro error, por una de MANERAS."""
    titulo: str
    paso: int                              # el paso bien hecho con el que se compara
    bien: str | None = None                # TERMINADO, si se compara con el nudo apretado
    como: tuple[str, int] | None = None    # el paso de otro nudo, o uno del mismo
    corta: float | None = None             # d que le quedan a cada chicote después de su último cruce
    trazado: object | None = None          # un `spec.Paso`, con sus puntos y su secuencia


@dataclass(frozen=True)
class Quieta:
    """Lo que dibuja el video de un otro error: su cuerda y, si no es la del paso `n`, la del bien hecho."""
    n: int
    puntos: np.ndarray
    resaltado: tuple | None = None
    visible: object | None = None
    bien: str | None = None


def formas(spec) -> dict[str, Forma]:
    """Las formas de los otros errores de un nudo, por su título. Vacío si no tiene archivo. SpecError si algo no
    cuadra con la especificación, que es la que manda."""
    ruta = CARPETA / f"{spec.slug}.yaml"
    if not ruta.exists():
        return {}

    def falla(msg: str) -> SpecError:
        return SpecError(f"specs/otros/{ruta.name}: {msg}")

    datos = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    if not isinstance(datos, dict) or set(datos) != {"formas"} or not isinstance(datos["formas"], list):
        raise falla("lleva solo «formas», una lista")
    titulos = [o.titulo for o in spec.error.otros] if spec.error is not None else []
    out: dict[str, Forma] = {}
    for d in datos["formas"]:
        titulo = d.get("titulo") if isinstance(d, dict) else None
        if titulo not in titulos:
            raise falla(f"«{titulo}» no es el título de un error de «otros» en specs/{spec.slug}.yaml, que tiene: "
                        + (", ".join(f"«{t}»" for t in titulos) or "ninguno"))
        if titulo in out:
            raise falla(f"«{titulo}» está dos veces")
        out[titulo] = _forma(spec, d, lambda msg, t=titulo: falla(f"«{t}»: {msg}"))
    return out


def _forma(spec, d: dict, falla) -> Forma:
    sobran = set(d) - CAMPOS
    if sobran:
        raise falla(f"campos desconocidos: {', '.join(sorted(sobran))}")
    n, como, corta, bien = d.get("paso"), d.get("como"), d.get("corta"), d.get("bien")
    if n not in range(1, len(spec.pasos) + 1):
        raise falla(f"«paso» es el paso bien hecho con el que se compara, de 1 a {len(spec.pasos)}")
    if sum(d.get(k) is not None for k in MANERAS) != 1:
        raise falla(f"lleva una sola de estas: {', '.join(MANERAS)}")
    if bien not in (None, TERMINADO):
        raise falla(f"«bien» solo puede ser «{TERMINADO}»")
    if como is not None:
        if not isinstance(como, dict) or not {"paso"} <= set(como) <= {"nudo", "paso"}:
            raise falla("«como» lleva «paso» y, si es de otro nudo, «nudo»")
        como = (como.get("nudo", spec.slug), como["paso"])
        if como == (spec.slug, n) and bien is None:
            raise falla("«como» es el mismo paso bien hecho: no se vería ningún error")
    if corta is not None and not (isinstance(corta, (int, float)) and corta > 0):
        raise falla("«corta» son los diámetros que le quedan a cada chicote después de su último cruce")
    return Forma(d["titulo"], n, bien, como, corta, None if d.get("trazado") is None else _trazado(spec, n, d, falla))


def _trazado(spec, n: int, d: dict, falla):
    """El paso n con el trazado del error: los segmentos de la especificación y los suyos, que van encima."""
    datos = yaml.safe_load((SPECS / f"{spec.slug}.yaml").read_text(encoding="utf-8"))
    segmentos = _segmentos({**(datos.get("segmentos") or {}), **(d.get("segmentos") or {})}, spec.anfitrion, falla)
    bien = spec.pasos[n - 1]
    paso = {k: d[k] for k in ("trazado", "secuencia", "resaltar") if d.get(k) is not None}
    return _paso(n, {**paso, "titulo": bien.titulo, "texto": bien.texto}, segmentos, spec.cuerdas, {}, falla,
                 spec.anfitrion is not None and spec.anfitrion.tipo == "barril")


def tiene(spec, o) -> bool:
    """Si el otro error `o` tiene su forma."""
    return o.titulo in formas(spec)


def pose(modelo, o) -> Quieta:
    """La cuerda del video con el otro error `o`, armada una sola vez por modelo."""
    hechas = modelo.__dict__.setdefault("_otros_quietos", {})
    if o.titulo not in hechas:
        hechas[o.titulo] = _pose(modelo, formas(modelo.spec)[o.titulo])
    return hechas[o.titulo]


def _otro_modelo(slug: str):
    from .video import construir
    return construir([slug])[slug]


def _pose(modelo, f: Forma, otro_modelo=_otro_modelo) -> Quieta:
    from .animar import poses_atado
    if f.como is not None:
        slug, n = f.como
        de = modelo if slug == modelo.spec.slug else otro_modelo(slug)
        p = poses_atado(de)[n - 1]
        return Quieta(f.paso, np.asarray(p.puntos, float), p.resaltado, getattr(p, "visible", None), f.bien)
    p = poses_atado(modelo)[f.paso - 1]
    if f.corta is not None:
        return Quieta(f.paso, cortada(p, f.corta), None, getattr(p, "visible", None), f.bien)
    from .animar import pose_con_trazado
    from .libre import TrazadoError, construir_paso
    r = construir_paso(f.trazado, modelo.spec.anfitrion, modelo.spec.cuerdas)
    if r.fallas:
        raise TrazadoError(f"{modelo.spec.slug}, «{f.titulo}»: " + "; ".join(r.fallas))
    q = pose_con_trazado(p, r, f.trazado)
    return Quieta(f.paso, q.puntos, q.resaltado, None, f.bien)


def cortada(p, queda: float) -> np.ndarray:
    """La cuerda de la pose p con cada chicote cortado a `queda` d de su último cruce. Una sola cuerda pierde los
    nodos de más. Con varias, cada una conserva los suyos, un poco más juntos, porque el video las separa por su
    cantidad de nodos."""
    from .cruces import encontrar_cruces
    X, h = np.asarray(p.puntos, float), float(p.h)
    cuerdas = getattr(p, "cuerdas", None) or (p,)
    cortes = np.cumsum([0, *(len(q.X) for q in cuerdas)])
    validos = np.ones(len(X) - 1, bool)
    validos[cortes[1:-1] - 1] = False
    fines = [(a + q.tramo_ficha()[1]) * h for a, q in zip(cortes, cuerdas)]
    pasadas = [s for c in encontrar_cruces(X, h, validos) if all(_en_la_ficha(s, cortes * h, fines) for s in (c.sa, c.sb))
               for s in (c.sa, c.sb)]
    partes = []
    for k, (a, b) in enumerate(zip(cortes[:-1], cortes[1:])):
        suyas = [s for s in pasadas if a * h <= s <= fines[k]]
        hasta = min(max(suyas) / h - a + queda / h, b - a - 1)
        if len(cuerdas) == 1:
            partes.append(X[a:a + int(round(hasta)) + 1])
            continue
        j, u = np.arange(b - a), np.linspace(0.0, hasta, b - a)
        partes.append(np.column_stack([np.interp(u, j, X[a:b, i]) for i in range(3)]))
    return np.vstack(partes)


def _en_la_ficha(s: float, cortes_s, fines) -> bool:
    k = int(np.searchsorted(cortes_s, s, side="right")) - 1
    return k < len(fines) and s <= fines[k]
