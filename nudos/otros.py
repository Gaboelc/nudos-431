"""Las formas de los «otros errores» que se ven quietos en el video, con la ✗, antes del paso correcto con la ✓.

Van en `specs/otros/<slug>.yaml`, aparte de la especificación: el título, el texto y la voz de cada error siguen en
`error.otros` de `specs/<slug>.yaml`, y aquí solo está la forma, que se une a su error por el título (`formas`).
Escribirlas en la especificación pedía cambiar nudos/spec.py, que entra en el sello del atado de los 36. El formato,
en docs/formato-spec.md, «Las formas de los otros errores».

Una forma no se guarda: se arma al montar el video, y la huella de la imagen de un cuadro quieto (`armado.rutas`) es
la de su cuerda. Por eso cambiar una vuelve a dibujar solo ese error. Unidades: diámetros (8 mm).

El archivo también puede llevar `error`: desde dónde se mira el error principal si se ve quieto (`vista_del_error`).
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
import yaml

from . import SPECS
from .cruces import SecuenciaError, leer_secuencias
from .spec import CLAVE_SOBRE, SpecError, _anfitrion, _encuadre, _paso, _segmentos

CARPETA = SPECS / "otros"
CUERDAS = CARPETA / "cuerdas"
CAMPOS = {"titulo", "paso", "bien", "como", "corta", "trazado", "secuencia", "segmentos", "resaltar", "anfitrion",
          "cola", "metodo", "cuerda", "encuadre", "letreros"}
MANERAS = ("como", "corta", "trazado", "metodo", "cuerda")
MISMO_LUGAR = 0.5            # d
CERCA, SE_JUNTAN = 1.6, 8.0  # d: si terminan a menos de CERCA, las dos colas se juntan en los primeros SE_JUNTAN d
ANTES = 1.2                  # d: `cola`, desde dónde se dobla como la del paso
TERMINADO = "terminado"      # `bien`: se compara con el nudo ya apretado, y no con el paso
USADO = "usado"              # `bien`: con el bien hecho después de usarlo como en el error principal, que va animado


@dataclass(frozen=True)
class Forma:
    """La forma de un otro error, por una de MANERAS."""
    titulo: str
    paso: int                              # el paso bien hecho con el que se compara
    bien: str | None = None                # TERMINADO o USADO, si no se compara con el paso
    como: tuple[str, int] | None = None    # el paso de otro nudo, o uno del mismo
    corta: float | None = None             # d que le quedan a cada chicote después de su último cruce, en el paso o,
                                           # con `bien`, en el nudo apretado
    trazado: object | None = None          # un `spec.Paso`, con sus puntos y su secuencia
    metodo: tuple | None = None            # en un nudo de plantilla: la plantilla, hasta dónde llega y qué va mal
    anfitrion: object | None = None        # el de `trazado`, si no es el del nudo: una tabla en vez del palo
    encuadre: object | None = None         # lo que se ve, si no es el nudo entero
    cuerda: tuple | None = None            # la que calculó el motor (nudos/otros_tirados.py): su nombre y su secuencia
    cola: bool = False                     # con `trazado`: el chicote suelto se dobla como en el paso, y no va derecho
    letreros: tuple[str, str] | None = None    # lo que dicen la tarjeta de la ✗ y la de la ✓, además de su título


@dataclass(frozen=True)
class Quieta:
    """Lo que dibuja el video de un otro error: su cuerda y, si no es la del paso `n`, la del bien hecho."""
    n: int
    puntos: np.ndarray
    resaltado: tuple | None = None
    visible: object | None = None
    bien: str | None = None
    mallas: list | None = None      # lo que se dibuja en lugar del anfitrión
    encuadre: object | None = None  # lo que se ve, si no es el nudo entero
    giro: float = 0.0               # grados que gira la cámara alrededor del nudo, desde donde lo mira el video
    giro_vertical: float | None = None      # y en el reel, si es otro
    usado: object | None = None     # con `bien: usado`, la Quieta del bien hecho después de usarlo (nudos/montaje.py)
    letreros: tuple[str, str] | None = None


def _datos(spec) -> dict:
    """Lo que trae `specs/otros/<slug>.yaml`; vacío si no hay archivo."""
    ruta = CARPETA / f"{spec.slug}.yaml"
    if not ruta.exists():
        return {}
    datos = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    if (not isinstance(datos, dict) or not datos or not set(datos) <= {"formas", "error"}
            or not isinstance(datos.get("formas", []), list)):
        raise SpecError(f"specs/otros/{ruta.name}: lleva «formas», una lista, y, si quiere, «error»")
    return datos


def vista_del_error(spec) -> tuple[object | None, float, float | None]:
    """Lo que se ve y cuánto gira la cámara en el error principal que va quieto (`uso: ninguno`), si no alcanza con el
    encuadre de la ficha: en la vuelta de cornamusa, la diagonal tapaba el cruce que cambia (Gabriel, 23 dic). Al final, el
    giro del reel, o None si es el mismo: en el del tensor ajustable, la estaca tapaba la punta del chicote solo en el malo."""
    d = _datos(spec).get("error")
    falla = lambda msg: SpecError(f"specs/otros/{spec.slug}.yaml: «error»: {msg}")   # noqa: E731
    if d is None:
        return None, 0.0, None
    if not isinstance(d, dict) or not d or not set(d) <= {"encuadre", "giro", "giro_vertical"}:
        raise falla("lleva «encuadre», «giro» o «giro_vertical»")
    for k in {"giro", "giro_vertical"} & set(d):
        if isinstance(d[k], bool) or not isinstance(d[k], (int, float)) or not -180 <= d[k] <= 180:
            raise falla(f"«{k}» son grados, de -180 a 180")
    if spec.error is None or spec.error.uso != "ninguno":
        raise falla("es de un error que se ve quieto (`uso: ninguno`)")
    vertical = d.get("giro_vertical")
    return (None if d.get("encuadre") is None else _encuadre(d["encuadre"], falla), float(d.get("giro", 0.0)),
            None if vertical is None else float(vertical))


def formas(spec) -> dict[str, Forma]:
    """Las formas de los otros errores de un nudo, por su título. Vacío si no tiene archivo. SpecError si algo no
    cuadra con la especificación, que es la que manda."""
    ruta = CARPETA / f"{spec.slug}.yaml"
    if not ruta.exists():
        return {}

    def falla(msg: str) -> SpecError:
        return SpecError(f"specs/otros/{ruta.name}: {msg}")

    titulos = [o.titulo for o in spec.error.otros] if spec.error is not None else []
    out: dict[str, Forma] = {}
    for d in _datos(spec).get("formas", []):
        titulo = d.get("titulo") if isinstance(d, dict) else None
        if titulo not in titulos:
            raise falla(f"«{titulo}» no es el título de un error de «otros» en specs/{spec.slug}.yaml, que tiene: "
                        + (", ".join(f"«{t}»" for t in titulos) or "ninguno"))
        if titulo in out:
            raise falla(f"«{titulo}» está dos veces")
        out[titulo] = _forma(spec, d, lambda msg, t=titulo: falla(f"«{t}»: {msg}"))
    return out


def _forma(spec, d: dict, falla) -> Forma:
    f, dicen = _manera(spec, d, falla), d.get("letreros")
    if dicen is not None and not (isinstance(dicen, list) and len(dicen) == 2 and all(isinstance(x, str) and x for x in dicen)):
        raise falla("«letreros» son dos textos: el de la ✗ y el de la ✓")
    f = replace(f, letreros=None if dicen is None else tuple(dicen))
    return f if d.get("encuadre") is None else replace(f, encuadre=_encuadre(d["encuadre"], falla))


def _manera(spec, d: dict, falla) -> Forma:
    sobran = set(d) - CAMPOS
    if sobran:
        raise falla(f"campos desconocidos: {', '.join(sorted(sobran))}")
    n, como, corta, bien = d.get("paso"), d.get("como"), d.get("corta"), d.get("bien")
    if n not in range(1, len(spec.pasos) + 1):
        raise falla(f"«paso» es el paso bien hecho con el que se compara, de 1 a {len(spec.pasos)}")
    if sum(d.get(k) is not None for k in MANERAS) != 1:
        raise falla(f"lleva una sola de estas: {', '.join(MANERAS)}")
    if bien not in (None, TERMINADO, USADO):
        raise falla(f"«bien» solo puede ser «{TERMINADO}» o «{USADO}»")
    if bien == USADO and (como is None or spec.error.uso == "ninguno"):
        raise falla(f"«{USADO}» va con «como», y en un nudo cuyo error principal va animado")
    if d.get("metodo") is not None:
        return Forma(d["titulo"], n, bien, metodo=_metodo(spec, n, d["metodo"], falla))
    if d.get("cuerda") is not None:
        return Forma(d["titulo"], n, bien, cuerda=_cuerda(d, falla))
    if como is not None:
        if not isinstance(como, dict) or not {"paso"} <= set(como) <= {"nudo", "paso"}:
            raise falla("«como» lleva «paso» y, si es de otro nudo, «nudo»")
        como = (como.get("nudo", spec.slug), como["paso"])
        if como == (spec.slug, n) and bien is None:
            raise falla("«como» es el mismo paso bien hecho: no se vería ningún error")
    if corta is not None and not (isinstance(corta, (int, float)) and corta > 0):
        raise falla("«corta» son los diámetros que le quedan a cada chicote después de su último cruce")
    if d.get("trazado") is None:
        if {"secuencia", "segmentos", "resaltar", "anfitrion", "cola"} & set(d):
            raise falla("«secuencia», «segmentos», «resaltar», «anfitrion» y «cola» van con «trazado»")
        return Forma(d["titulo"], n, bien, como, corta)
    anfitrion = _anfitrion(d.get("anfitrion"), falla)
    if anfitrion is not None and anfitrion.tipo != "tablon":
        raise falla("por ahora, el «anfitrion» de una forma solo puede ser un tablón")
    if d.get("cola") not in (None, "paso"):
        raise falla("«cola» solo puede ser «paso»: el chicote suelto se dobla como en él")
    return Forma(d["titulo"], n, bien, None, None, _trazado(spec, n, d, anfitrion or spec.anfitrion, falla),
                 None, anfitrion, cola="cola" in d)


def _cuerda(d: dict, falla) -> tuple[str, tuple[str, ...] | None]:
    """La cuerda guardada en CUERDAS y, si se busca desde arriba, los cruces con que se ve."""
    if {"segmentos", "resaltar", "anfitrion", "cola"} & set(d):
        raise falla("«segmentos», «resaltar», «anfitrion» y «cola» van con «trazado»")
    if not (CUERDAS / f"{d['cuerda']}.txt").exists():
        raise falla(f"falta la cuerda specs/otros/cuerdas/{d['cuerda']}.txt: la calcula `python -m nudos.otros_tirados`")
    if d.get("secuencia") is None:
        return d["cuerda"], None
    try:
        return d["cuerda"], leer_secuencias({"": str(d["secuencia"])})[""]
    except SecuenciaError as e:
        raise falla(str(e)) from None


def _metodo(spec, n: int, d, falla) -> tuple:
    """La plantilla con otras medidas, u otra plantilla sobre el mismo anfitrión, y hasta dónde llega."""
    from .plantillas import TIPOS
    if spec.plantilla is None:
        raise falla("«metodo» es de un nudo de plantilla")
    from .plantillas_mal import MAL
    if not isinstance(d, dict) or not set(d) <= {"plantilla", "juegos", "mal", "hasta"} or len(set(d) - {"hasta"}) != 1:
        raise falla("«metodo» lleva «plantilla», «mal» o, en el puño de mono, «juegos», y, si quiere, «hasta»")
    if "mal" in d and (spec.plantilla.tipo, d["mal"]) not in MAL:
        raise falla(f"«mal» puede ser: {', '.join(m for t, m in MAL if t == spec.plantilla.tipo) or 'ninguno en este nudo'}")
    if "mal" in d:
        plantilla = spec.plantilla
    elif "juegos" in d:
        from .puno_desigual import PunoDesigual
        j = d["juegos"]
        if spec.plantilla.tipo != "puno-de-mono" or not (isinstance(j, list) and len(j) == 3 and set(j) <= {2, 3, 4}):
            raise falla("«juegos» son las vueltas de cada juego del puño de mono: tres números de 2 a 4")
        plantilla = PunoDesigual(spec.plantilla.vueltas, juegos=tuple(j))
    else:
        medidas = dict(d["plantilla"])
        clase = TIPOS.get(medidas.pop("tipo", None))
        if clase is None or clase.ANFITRION != spec.plantilla.ANFITRION:
            raise falla("la plantilla de «metodo» va sobre el mismo anfitrión que la del nudo")
        plantilla = clase.leer({"tipo": clase.tipo, **medidas}, falla)
    hasta = d.get("hasta", spec.pasos[n - 1].hasta)
    if hasta not in plantilla.hitos():
        raise falla(f"«hasta» puede ser: {', '.join(plantilla.hitos())}")
    return plantilla, hasta, d.get("mal")


def _trazado(spec, n: int, d: dict, anfitrion, falla):
    """El paso n con el trazado del error: los segmentos de la especificación y los suyos, que van encima. Con otro
    anfitrión, los que van sobre él conservan sus [x, ángulo], y todos se corren a la mitad de la tabla, que en la
    ficha va de x = −largo a 0 (`_pose` los devuelve a su sitio)."""
    datos = yaml.safe_load((SPECS / f"{spec.slug}.yaml").read_text(encoding="utf-8"))
    segmentos = {**(datos.get("segmentos") or {}), **(d.get("segmentos") or {})}
    if anfitrion is not None and anfitrion != spec.anfitrion:
        clave = CLAVE_SOBRE[anfitrion.tipo]
        corre = lambda puntos: [[p[0] - anfitrion.largo / 2, *p[1:]] for p in puntos]   # noqa: E731
        segmentos = {k: {clave: corre(next(iter(v.values())))} if isinstance(v, dict) else corre(v)
                     for k, v in segmentos.items()}
    segmentos = _segmentos(segmentos, anfitrion, falla)
    bien = spec.pasos[n - 1]
    paso = {k: d[k] for k in ("trazado", "secuencia", "resaltar") if d.get(k) is not None}
    return _paso(n, {**paso, "titulo": bien.titulo, "texto": bien.texto}, segmentos, spec.cuerdas, {}, falla,
                 anfitrion is not None and anfitrion.tipo == "barril")


def tiene(spec, o) -> bool:
    """Si el otro error `o` tiene su forma."""
    return o.titulo in formas(spec)


def pose(modelo, o, terminado=None) -> Quieta:
    """La cuerda del video con el otro error `o`, armada una sola vez por modelo. `terminado`: la del nudo ya apretado,
    con los nodos de la última pose, que es la que se corta si la forma lleva `corta` y `bien`."""
    hechas = modelo.__dict__.setdefault("_otros_quietos", {})
    if o.titulo not in hechas:
        f = formas(modelo.spec)[o.titulo]
        hechas[o.titulo] = replace(_pose(modelo, f, terminado=terminado), encuadre=f.encuadre, letreros=f.letreros)
    return hechas[o.titulo]


def _otro_modelo(slug: str):
    from .video import construir
    return construir([slug])[slug]


def _pose(modelo, f: Forma, otro_modelo=_otro_modelo, terminado=None) -> Quieta:
    from .video import poses_de
    if f.como is not None:
        slug, n = f.como
        de = modelo if slug == modelo.spec.slug else otro_modelo(slug)
        p = poses_de(de)[n - 1]
        # Si se compara cómo queda al usarlo, lo que hace el paso no se resalta.
        return Quieta(f.paso, np.asarray(p.puntos, float), None if f.bien == USADO else p.resaltado, getattr(p, "visible", None), f.bien)
    if f.cuerda is not None:
        return Quieta(f.paso, construida(modelo.spec, f).puntos, bien=f.bien)
    p = poses_de(modelo)[f.paso - 1]
    if f.corta is not None:
        if f.bien is not None:
            p = poses_de(modelo)[-1]
            if terminado is None or len(terminado) != len(p.puntos):
                raise ValueError(f"{modelo.spec.slug}, «{f.titulo}»: para cortar el nudo apretado hace falta su cuerda del "
                                 "video, con los nodos de la última pose")
        return Quieta(f.paso, cortada(p, f.corta, None if f.bien is None else terminado), None,
                      getattr(p, "visible", None), f.bien)
    r = construida(modelo.spec, f)
    if len(getattr(p, "cuerdas", None) or ()) > 1:
        return Quieta(f.paso, *_trazadas(p, r), f.bien)
    # En la cabeza de turco, la cola del paso 4 sale por encima del nudo (nudos/poses_turco.py).
    X, resaltado = p.con_trazado(r) if hasattr(p, "con_trazado") else _trazada(p, r, f)
    if f.anfitrion is None:
        # En una plantilla, la cuerda sale de la mano tan cerca de lo atado como en el paso bien hecho.
        sale = getattr(p, "visible", None)
        visible = None if sale is None or not resaltado else float(resaltado[1] + sale - p.resaltado[1])
        return Quieta(f.paso, X, resaltado, visible, f.bien)
    # La mitad de la tabla, donde está la del palo (`_trazado`).
    from .anfitrion import Tablon
    from .cuerpos_video import tabla
    corre = f.anfitrion.largo / 2
    return Quieta(f.paso, X + [corre, 0.0, 0.0], resaltado, None, f.bien,
                  tabla("tablon", Tablon(f.anfitrion), f.anfitrion.largo, corre))


def construida(spec, f: Forma):
    """El resultado de construir el trazado o el método de una forma, como cualquier paso. TrazadoError si tiene
    fallas."""
    from .libre import TrazadoError, construir_paso
    if f.cuerda is not None:
        r = _guardada(f)
    elif f.metodo is not None:
        from .plantillas import pasos
        from .puno_desigual import CuerdaDesigual, PunoDesigual
        plantilla, hasta, mal = f.metodo
        g = pasos.geometria(replace(spec, plantilla=plantilla))
        propia = isinstance(plantilla, PunoDesigual)
        # Se resalta lo que agrega el paso; con otra plantilla, lo que lleva hasta ahí.
        previo = spec.pasos[f.paso - 2].hasta if (propia or mal) and f.paso > 1 else None
        if mal:
            from .plantillas_mal import cuerda
            c = cuerda(plantilla, g.solido, mal, (hasta,))
        else:
            c = CuerdaDesigual(plantilla) if propia else g.cuerda()
        r = pasos.construir_paso(f.paso, g, c, hasta, previo)
    else:
        r = construir_paso(f.trazado, f.anfitrion or spec.anfitrion, spec.cuerdas)
    if r.fallas:
        raise TrazadoError(f"{spec.slug}, «{f.titulo}»: " + "; ".join(r.fallas))
    return r


def _guardada(f: Forma):
    """La cuerda de CUERDAS, a paso parejo, medida como la de un paso del motor. La secuencia se compara si la forma la trae:
    los cruces del puño y del anillo no se buscan desde arriba."""
    from scipy.interpolate import CubicSpline
    from .cruces import encontrar_cruces, secuencia_obtenida
    from .libre import H, LIMITES_MOTOR, _resultado
    nombre, secuencia = f.cuerda
    C = np.loadtxt(CUERDAS / f"{nombre}.txt", encoding="utf-8")
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    fina = CubicSpline(s, C)(np.linspace(0.0, s[-1], 20 * len(C)))
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(fina, axis=0), axis=1))])
    u = np.linspace(0.0, s[-1], int(round(s[-1] / H)) + 1)
    X = np.column_stack([np.interp(u, s, fina[:, i]) for i in range(3)])
    h = float(u[1])
    if secuencia is None:
        secuencia = secuencia_obtenida(X, h, encontrar_cruces(X, h))
    return _resultado(f.paso, X, h, secuencia, None, limites=LIMITES_MOTOR)


def _trazada(p, r, f: Forma) -> tuple[np.ndarray, tuple | None]:
    """La cuerda del video con el trazado `r`: el firme sigue como en la pose p, y el chicote lleva la misma cola que en
    ella, para que solo se distinga lo que el error cambia. No lleva la cuerda de p, porque no viene de ningún paso:
    puede ser más larga o más corta. Con una plantilla, la cuerda termina en su chicote."""
    from .animar import pose_con_trazado
    ficha = (len(r.puntos) - 1) * float(r.h)
    cola = 0.0 if f.trazado is None else max(0.0, (len(p.X) - 1) * p.h - p.fin)
    tramos = int(np.ceil((p.o + ficha + cola) / p.h - 1e-9))
    # Lo que falta para un nodo entero va en el firme: si el paso no lleva cola, después de su punta puede no caber nada.
    q = pose_con_trazado(replace(p, X=np.zeros((tramos + 1, 3)), o=tramos * p.h - ficha - cola), r, f.trazado or p.paso)
    X = np.array(q.puntos, float)
    if f.cola:
        # La del paso, corrida, desde ANTES de la punta: después, el trazado ya baja pegado al anfitrión. La altura se junta con
        # la del paso de a poco, porque las dos terminan en la mesa.
        fin = p.tramo_ficha()[1] - round(ANTES / p.h)
        suya = np.asarray(p.puntos, float)[fin + 1:]
        i = len(X) - 1 - len(suya)
        corre, s = X[i] - p.puntos[fin], np.arange(1, len(suya) + 1) * p.h / SE_JUNTAN
        baja = 0.5 + 0.5 * np.cos(np.pi * np.minimum(s, 1.0))
        X[i + 1:] = suya + np.column_stack([np.full(len(s), corre[0]), np.full(len(s), corre[1]), baja * corre[2]])
        # La unión, sin quiebre: el promedio de los vecinos, que se apaga a ANTES de ella.
        v = round(ANTES / p.h)
        peso = (1.0 - np.abs(np.arange(-v, v + 1)) / v)[:, None]
        for _ in range(12):
            medio = X[i - v:i + v + 1]
            medio += peso * (0.25 * X[i - v - 1:i + v] + 0.5 * medio + 0.25 * X[i - v + 1:i + v + 2] - medio)
    return X, q.resaltado


def _trazadas(p, r) -> tuple[np.ndarray, tuple | None, np.ndarray | None]:
    """Como `_trazada`, con varias cuerdas, y hasta dónde se ve un anillo. Cada una conserva la cantidad de nodos que lleva
    en la pose, porque el video las separa por ella: el firme sigue derecho lo que haga falta. El chicote que termina donde
    el del paso bien hecho lleva también su cola: solo se distingue lo que el error cambia. Un anillo sigue derecho por
    sus dos tramos y entra en su pescador doble como el del paso."""
    from .dos_cuerdas import _de_la_cuerda
    from .guia_tramos import hasta_el_pescador, junto_al_pescador, visible_de
    partes, resaltado, visible = [], None, None
    for k, q in enumerate(p.cuerdas):
        sub = _de_la_cuerda(r, k)
        F, N, h, a = np.asarray(sub.puntos, float), len(q.X), float(p.h), int(p.cortes[k])
        anillo = p.visible is not None and int(p.visible[1]) == a
        en = np.arange(len(F)) * float(sub.h)
        fin = q.tramo_ficha()[1]
        if not anillo and np.linalg.norm(F[-1] - q.X[fin]) < MISMO_LUGAR:
            cola = q.X[fin + 1:] + (F[-1] - q.X[fin])
            F, en = np.vstack([F, cola]), np.concatenate([en, en[-1] + h * np.arange(1, len(cola) + 1)])
        L, total = float(en[-1]), (N - 1) * h
        antes = (total - L) / (2 if anillo else 1)
        s = np.arange(N) * h - antes          # desde donde empieza el trazado
        X = np.column_stack([np.interp(s, en, F[:, i]) for i in range(3)])
        for fuera, punta, dentro, d in ((s < 0, 0, 5, -s), (s > L, -1, -6, s - L)):
            u = (F[punta] - F[dentro]) * [1.0, 1.0, 0.0]
            X[fuera] = F[punta] + d[fuera, None] * u / np.linalg.norm(u)
        if anillo:
            visible = visible_de(hasta_el_pescador(X) - 0.5, a, a + N)
            X = junto_al_pescador(X)
        if sub.resaltado is not None and resaltado is None:
            resaltado = tuple(a * h + antes + x for x in sub.resaltado)
        partes.append(X)
    return np.vstack(partes), resaltado, visible


def con_su_cola(p, q) -> np.ndarray:
    """La cuerda de la pose p, un paso con el error, con la cola de q, el mismo paso bien hecho, si las dos terminan en el
    mismo lugar: solo se distingue lo que el error cambia. Acostada derecho después de la punta, la de p puede atravesar
    otra cuerda: en el pescador, la de la azul pasaba por dentro de la vuelta de la crema (23 dic).
    Si terminan cerca, pero no en el mismo lugar, se junta con ella de a poco, sin bajar más que las dos (la mesa): en el
    ballestrinque doble, el error acaba 1,5 d más abajo, y su cola salía derecho mientras la del bien hecho se doblaba."""
    X, fin = np.array(p.puntos, float), q.tramo_ficha()[1]
    corre = X[fin] - q.puntos[fin]
    lejos = np.linalg.norm(corre)
    if q.bolsa is None and len(X) == len(q.puntos) and lejos < CERCA:
        cola = np.array(q.puntos[fin + 1:], float)
        if lejos < MISMO_LUGAR or not len(cola):
            X[fin + 1:] = cola + corre
        else:
            s = np.arange(1, len(cola) + 1) * p.h / SE_JUNTAN
            X[fin + 1:] = cola + (0.5 + 0.5 * np.cos(np.pi * np.minimum(s, 1.0)))[:, None] * corre
            X[fin + 1:, 2] = np.maximum(X[fin + 1:, 2], min(X[fin, 2], cola[:, 2].min()))
    return X


def cortada(p, queda: float, X=None) -> np.ndarray:
    """La cuerda de la pose p, o la de X, que tiene sus mismos nodos, con cada chicote cortado a `queda` d de su último
    cruce. Una sola cuerda pierde los nodos de más. Con varias, cada una conserva los suyos, un poco más juntos, porque el
    video las separa por su cantidad de nodos."""
    from .cruces import encontrar_cruces
    X, h = np.asarray(p.puntos if X is None else X, float), float(p.h)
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
