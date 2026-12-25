"""Si el atado guardado de un nudo es el de su especificación de hoy: la escena de los 33 parte de él.

`video.atar` no lo vuelve a usar si cambió la especificación o el código, pero una escena se arma también con lo que
hay en `D:/nudos/cuadros`. El tensor ajustable salió así en una previa con el chicote por encima en el cruce 8, cinco
días después de que Gabriel aprobara pasarlo por debajo (21 dic): ninguna medida de la escena lo nota, porque el nudo
no tiene quiebres ni choca con nada.

Al final de cada paso y del apretado se leen los cruces de la cuerda guardada, como los lee `animar` al terminar de
atarlo, y se comparan con los de la especificación (`fallas`). En el apretado, la punta suelta del chicote puede cruzar una
vuelta de más o de menos (`_corre_la_punta`). Aparte, lo que la cuerda se aparta de la pose de hoy
(`distancias`): con los mismos cruces, un paso que Gabriel cambió después se ve ahí.

    python -m nudos.escenas33.al_dia [slug | slug=carpeta]...     (sin nudos, los de las escenas ya hechas)
"""
from __future__ import annotations

import numpy as np

# d: a menos de esto de la cuerda que toca el palo, un nodo va sobre él. Se prueba con cada una: en un nudo muy apretado, con
# 1,2 la segunda vuelta también cuenta como si tocara el palo, y se pierde un cruce (la media llave y dos cotes, 24 dic).
# Al revés, si al apretar la segunda vuelta sube un poco más de ahí, sus cruces quedan fuera con 1,2 y se leen con 1,4 (el
# ballestrinque doble, el mismo día).
EN_EL_PALO = (1.2, 0.8, 0.6, 1.4)
LEJOS = 0.1             # d: más lejos de la pose de hoy que esto, el paso guardado es otro (los de hoy, a 0,00)


class AtadoViejo(ValueError):
    """El atado tiene otros cruces que los de la especificación de hoy."""


def _leidos(X, B, spec) -> list[str]:
    """Los cruces de la cuerda X en la pose B, del tramo de la ficha, como en `animar.animar_largo`."""
    from ..animar import _mapa_pose, _sin_cruces_pegados
    from ..cruces import encontrar_cruces, secuencia_obtenida
    a, b = B.tramo_ficha()
    xs = X[a:b + 1]
    mapa = _mapa_pose(spec, B)
    cruces, alturas = (encontrar_cruces(xs, B.h), None) if mapa is None else mapa[0](xs)
    cruces, alturas = _sin_cruces_pegados(cruces, alturas)
    return list(secuencia_obtenida(xs, B.h, cruces, alturas))


def _leidos_apretado(X, B, spec, en: float = EN_EL_PALO[0]) -> list[str]:
    """Los cruces del apretado. Sobre un poste, el mapa de la pose dice qué nodos van sobre él por su lugar en la ficha,
    y al apretar la cuerda se corre: aquí se ve por su distancia al palo. (La presilla de alondra del 21 dic, bien
    atada, leía «1U 1O» en vez de «1O 1U 2U 2O».)"""
    from ..anfitrion import Poste, _buscar, sobre_superficie
    from ..animar import _sin_cruces_pegados
    from ..cruces import secuencia_obtenida
    a = spec.anfitrion
    poste = None if a is None or a.en_la_mesa else sobre_superficie(a)
    if type(poste) is not Poste:
        return _leidos(X, B, spec)
    i, j = B.tramo_ficha()
    xs = np.asarray(X, float)[i:j + 1]
    x, _, r = poste.cilindricas(xs)
    sobre = (r < poste.rb + en) & (x > poste.desde) & (x < poste.hasta)
    cruces, alturas = _sin_cruces_pegados(*_buscar(xs, B.h, sobre, poste))
    return list(secuencia_obtenida(xs, B.h, cruces, alturas))


def _corre_la_punta(guardada: list[str], hoy: list[str]) -> str | None:
    """El cruce que tiene solo una de las dos lecturas, si con él se diferencian nada más porque la punta del chicote se
    corrió, o None. Desde su último cambio, el chicote va todo por encima (o todo por debajo) y su punta está suelta: al
    apretar puede dejar de cruzar una vuelta, o cruzarla, y el nudo es el mismo. En el fugitivo deja la vuelta de al lado (24
    dic). Un cruce al revés no pasa, tampoco ahí: los dos llevan los mismos cruces y no falta ninguno. Tampoco pasa si era el
    único de la punta: ahí el chicote estaba metido bajo una vuelta (o sobre ella), y sin ese cruce se salió del nudo."""
    corta, larga = sorted((guardada, hoy), key=len)
    if len(larga) != len(corta) + 2:
        return None
    k = len(larga)
    while k > 0 and larga[k - 1][-1] == larga[-1][-1]:
        k -= 1
    for cruce in larga[k:]:
        n, nums = cruce[:-1], {}
        resto = [f"{nums.setdefault(x[:-1], len(nums) + 1)}{x[-1]}" for x in larga if x[:-1] != n]
        if resto == corta and any(x[:-1] != n for x in larga[k:]):
            return n
    return None


def _leidos_cuerdas(X, B) -> dict:
    """Los de cada cuerda de un nudo de varias, como en `dos_cuerdas`."""
    from ..cruces import encontrar_cruces
    from ..dos_cuerdas import _lado, _secuencias
    cruces = [c for c in encontrar_cruces(X, B.h, B.seguido) if _lado(B, c.sa)[2] and _lado(B, c.sb)[2]]
    leidos = _secuencias(X, B.h, cruces, lambda s: _lado(B, s)[0])
    return {nombre: list(leidos.get(k, [])) for k, nombre in enumerate(B.nombres)}


def revisar(modelo, tramos) -> tuple[list[str], dict[str, float]]:
    """Las fallas de los cruces del atado `tramos` contra la especificación de `modelo`, y lo que el final de cada paso
    se aparta de su pose de hoy, en d (inf si la cuerda tiene otra cantidad de nodos)."""
    from ..animar import poses_atado
    spec = modelo.spec
    poses = {p.n: p for p in poses_atado(modelo)}
    fallas, distancias = [], {}
    faltan = set(poses) - {min(poses)} - {t.n for t in tramos}
    if faltan:
        fallas.append(f"al atado le faltan los pasos {sorted(faltan)}")
    for t in tramos:
        B = poses.get(t.n)
        if B is None:
            # El apretado: los cruces del último paso. En una plantilla parte de su pose, y con varias cuerdas los dos
            # nudos se corren y sus cruces no se leen con el σ de la pose.
            B = poses[max(poses)]
            X = np.asarray(t.X[-1], float)
            if spec.plantilla is None and not hasattr(B, "cuerdas") and len(X) == len(B.X):
                hoy, lecturas = list(B.esperada), []
                for en in EN_EL_PALO:
                    lecturas.append(_leidos_apretado(X, B, spec, en))
                    if lecturas[-1] == hoy or _corre_la_punta(lecturas[-1], hoy) is not None:
                        break
                else:
                    guardada = lecturas[0]
                    fallas.append(f"apretado: los cruces guardados son «{' '.join(guardada)}» y los de hoy, "
                                  f"«{' '.join(hoy)}»")
            continue
        X, Y = np.asarray(t.X[-1], float), np.asarray(B.puntos if hasattr(B, "puntos") else B.X, float)
        nombre = f"paso {t.n}"
        if X.shape != Y.shape:
            distancias[nombre] = float("inf")
            fallas.append(f"{nombre}: la cuerda guardada tiene {len(X)} nodos y la de hoy, {len(Y)}")
            continue
        distancias[nombre] = round(float(np.linalg.norm(X - Y, axis=1).max()), 2)
        if spec.plantilla is not None:
            # La pose de una plantilla ya se comprobó con su secuencia al construir el modelo: basta con que sea esa.
            if distancias[nombre] > LEJOS:
                fallas.append(f"{nombre}: el amarre queda a {distancias[nombre]} d del de la especificación de hoy")
        elif hasattr(B, "cuerdas"):
            guardada, hoy = _leidos_cuerdas(X, B), _leidos_cuerdas(Y, B)
            fallas += [f"{nombre}: la {c} pasa por «{' '.join(guardada[c]) or '-'}» y hoy, por "
                       f"«{' '.join(hoy[c]) or '-'}»" for c in hoy if guardada[c] != hoy[c]]
        else:
            guardada, hoy = _leidos(X, B, spec), list(B.esperada)
            if guardada != hoy:
                fallas.append(f"{nombre}: los cruces guardados son «{' '.join(guardada)}» y los de hoy, "
                              f"«{' '.join(hoy)}»")
    return fallas, distancias


def exigir(modelo, tramos, aviso=print) -> None:
    """Detiene la escena (`AtadoViejo`) si el atado tiene otros cruces que la especificación de hoy; si solo se mueve
    distinto, lo avisa."""
    fallas, distancias = revisar(modelo, tramos)
    if fallas:
        raise AtadoViejo(f"{modelo.spec.slug}: el atado guardado no es el de la especificación de hoy; hay que "
                         "volver a atarlo. " + "; ".join(fallas))
    lejos = {n: d for n, d in distancias.items() if d > LEJOS}
    if lejos:
        aviso(f"  {modelo.spec.slug}: los mismos cruces, pero el atado guardado no termina en las poses de hoy: "
              + ", ".join(f"{n} a {d} d" for n, d in lejos.items()))


def guardados(carpeta) -> list:
    """Los tramos guardados en `carpeta` (`video.atar`), sin mirar su huella: para armar una escena con ellos se piden
    antes sus cruces (`exigir`)."""
    import json
    from pathlib import Path

    from ..video import Tramo
    d = Path(carpeta)
    info = json.loads((d / "atado.json").read_text(encoding="utf-8"))
    with np.load(d / "atado.npz") as z:
        return [Tramo(t["n"], t["modo"], [z[f"t{k}c{i}"].astype(float) for i in range(t["cuadros"])],
                      {a: tuple(b) for a, b in t["fases"].items()}, t["fallas"], t["medidas"],
                      z[f"t{k}v"].tolist() if t.get("visible") else None) for k, t in enumerate(info["tramos"])]


def _otro_que_la_ficha(datos: dict, ficha: dict) -> list[str]:
    """En qué se aparta la especificación de una pieza del lugar de la ficha, sin contar lo que cambia por el poste: su
    radio, el encuadre y lo que va sobre la mesa, todo corrido lo mismo hacia afuera (`atar-lugar`). Tampoco cuenta el error
    común, con que la pieza no se ata: al cambiar en la ficha el 23 dic, tres piezas buenas no se podían usar."""
    fallas = [k for k in sorted({*datos, *ficha} - {"anfitrion", "encuadre", "segmentos", "error"}) if datos.get(k) != ficha.get(k)]
    a, b = ({k: v for k, v in (d.get("anfitrion") or {}).items() if k != "radio"} for d in (datos, ficha))
    fallas += ["anfitrion"] if a != b else []
    sa, sb = datos.get("segmentos") or {}, ficha.get("segmentos") or {}
    corridos = set()
    for k in sorted({*sa, *sb}):
        p, q = sa.get(k), sb.get(k)
        if not (isinstance(p, list) and isinstance(q, list)):
            fallas += [f"segmentos.{k}"] if p != q else []
        elif len(p) != len(q) or any(x[0] != y[0] for x, y in zip(p, q)):
            fallas.append(f"segmentos.{k}")
        else:
            corridos |= {round((x[1] - y[1]) * (1 if y[1] > 0 else -1), 6) for x, y in zip(p, q)}
    return fallas + (["segmentos: no todo va corrido lo mismo"] if len(corridos) > 1 else [])


def modelo_del_lugar(carpeta, slug: str):
    """El modelo de una pieza del lugar, con la especificación que guardó en su carpeta al atarse. Si no es la ficha de hoy
    con otro poste, la pieza es vieja (`AtadoViejo`). Sin importar las recetas: con ellas aquí, cambiar una mandaría a
    atar los 36 de nuevo."""
    from pathlib import Path

    import yaml

    from .. import SPECS
    from ..construir import construir
    from ..spec import desde_datos
    datos, ficha = (yaml.safe_load(p.read_text(encoding="utf-8"))
                    for p in (Path(carpeta) / f"{slug}-lugar.yaml", SPECS / f"{slug}.yaml"))
    if otro := _otro_que_la_ficha(datos, ficha):
        raise AtadoViejo(f"{slug}: la pieza de su lugar se ató con otra ficha que la de hoy; hay que volver a atarla. "
                         "Cambió: " + ", ".join(otro))
    return construir(desde_datos(datos, f"{slug} (lugar)"))


def main(nudos: list[str]) -> int:
    import os
    os.environ["NUDOS_MOTOR"] = "1"
    from ..construir import construir
    from ..spec import cargar
    from ..video import RAIZ, carpeta_cuadros
    from . import ESCENAS
    if not nudos:
        nudos = [s for s in sorted(p.stem for p in (RAIZ / "specs").glob("*.yaml")) if (v := cargar(s).video) is not None and v.aplicacion is not None
                 and v.aplicacion.escena in ESCENAS]
    mal = 0
    for nudo in nudos:
        slug, _, carpeta = nudo.partition("=")
        d = carpeta_cuadros(carpeta or slug)
        if not (d / "atado.json").exists():
            print(f"{nudo}: sin atado guardado", flush=True)
            continue
        fallas, distancias = revisar(construir(cargar(slug)), guardados(d))
        mal += bool(fallas)
        lejos = ", ".join(f"{n} a {x} d" for n, x in distancias.items() if x > LEJOS)
        print(f"{nudo}: {'OTROS CRUCES' if fallas else 'los cruces de hoy'}"
              + (f"; se aparta de las poses de hoy en {lejos}" if lejos else "; termina en las poses de hoy"), flush=True)
        for f in fallas:
            print(f"    {f}")
    return 1 if mal else 0


if __name__ == "__main__":
    import sys
    sys.exit(main(sys.argv[1:]))
