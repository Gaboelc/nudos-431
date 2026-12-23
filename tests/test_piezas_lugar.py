"""Las piezas del lugar (nudos/piezas_lugar.py): cada receta le da al motor lo mismo que recibió cuando se ató la
pieza que usan las escenas.

El motor no corre: `atar.seguir` se cambia por uno que anota lo que recibe y devuelve los cuadros guardados. Lo que
recibió entonces está en D:/nudos/respaldo/atado-33-recetas/<slug>.pkl (1 GB; `ARCHIVO`): las pausas, la guía de cada intento, el
sólido, los parámetros y los cuadros con que siguió. En git queda el resumen (tests/dorados/piezas-lugar.json). Sin D:,
esas pruebas se saltan. Las pausas (`poses_lugar`) necesitan el motor y tardan de 1 a 5 min: se compararon el 22 dic,
iguales, y aquí se leen."""
import dataclasses
import json
import pickle
import types
from pathlib import Path

import numpy as np
import pytest
import yaml

from nudos import animar as an, piezas_lugar as pl
from nudos.fisica import atar as motor
from nudos.spec import desde_datos

RECETAS = Path("D:/nudos/respaldo/atado-33-recetas")
# Si una receta cambia, lo que recibió el motor se guarda con otro nombre: el archivo viejo lo sigue leyendo la prueba
# de las otras ramas hasta que la nueva entre a `main` (22 dic: cambiarlo en su lugar hizo fallar la suite de otra).
ARCHIVO = {"media-llave-y-dos-cotes": "media-llave-y-dos-cotes-arbol-u"}
CUADROS = Path("D:/nudos/cuadros")
RESUMEN = json.loads((Path(__file__).parent / "dorados" / "piezas-lugar.json").read_text(encoding="utf-8"))
CAMPOS = ("G", "k", "manos", "largos", "curvatura", "viscosidad", "suelto")


class _Basta(BaseException):
    """Ya se anotaron todos los intentos."""


def _solido(s) -> dict:
    if hasattr(s, "desde"):
        return {"tipo": type(s).__name__, **{k: float(v) for k, v in vars(s).items() if isinstance(v, (int, float))}}
    return {"tipo": "Aro", "mallas": [(np.asarray(m.V), np.asarray(m.F)) for m in s.mallas_motor(0.0)]}


def _igual_solido(a, b):
    if "mallas" not in b:
        return a == b
    planas = [[np.asarray(v) for m in s["mallas"] for v in (m.values() if isinstance(m, dict) else m)] for s in (a, b)]
    return len(planas[0]) == len(planas[1]) and all(np.array_equal(u, v) for u, v in zip(*planas))


def _anotado(monkeypatch, slug, guardado, n) -> list:
    """Lo que recibe el motor en cada intento del paso n."""
    P, sigue, visto = guardado["poses"], guardado["pasos"][n]["cuadros"], []

    def seguir(x0, guia, solido=None, *a, **k):
        if k.get("desde") is None:
            visto.append((np.array(x0, float), list(guia), _solido(solido), a,
                          {q: v for q, v in k.items() if q not in ("registro", "desde")}))
        i = len(visto) - 1
        if i >= len(sigue):
            raise _Basta
        X = [np.array(x0, float)] * len(guia) if sigue[i] is None else list(sigue[i][:len(guia)])
        X += [np.asarray(g.G, float) for g in guia[len(X):]]
        return types.SimpleNamespace(X=X, esperas=0, newton=0, medio={}, estado=None)
    monkeypatch.setattr(motor, "seguir", seguir)
    try:
        pl.atar_paso(slug, guardado["spec"], P[n - 1], P[n])
    except _Basta:
        pass
    return visto


@pytest.fixture(scope="module")
def guardados():
    """Los de un nudo a la vez: son hasta 500 MB."""
    en_memoria = {}

    def lee(slug):
        archivo = RECETAS / f"{ARCHIVO.get(slug, slug)}.pkl"
        if not archivo.exists():
            pytest.skip(f"sin {RECETAS}")
        if slug not in en_memoria:
            en_memoria.clear()
            en_memoria[slug] = pickle.loads(archivo.read_bytes())
        return en_memoria[slug]
    return lee


@pytest.mark.parametrize("slug, n", [(s, int(n)) for s, pasos in RESUMEN.items() for n in pasos])
def test_la_receta_le_da_al_motor_lo_mismo(monkeypatch, guardados, slug, n):
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    guardado = guardados(slug)
    visto, antes, resumen = _anotado(monkeypatch, slug, guardado, n), guardado["pasos"][n]["motor"], RESUMEN[slug][str(n)]
    assert len(visto) == len(antes) == len(resumen)
    for (x0, guia, solido, args, mas), a, r in zip(visto, antes, resumen):
        assert len(guia) == a["n"] == r["cuadros"]
        # El palo (con sus puntas) o el aro, los parámetros y el largo de la cuerda: con otros saldría otra pieza.
        assert _igual_solido(solido, a["solido"])
        assert {k: v for k, v in solido.items() if k != "mallas"}.items() >= {
            k: v for k, v in r["solido"].items() if k != "tipo"}.items()
        assert (list(args), mas) == (a["args"], a["mas"]) and mas == r["parametros"]
        assert np.linalg.norm(np.diff(x0, axis=0), axis=1).sum() == pytest.approx(r["largo"], abs=2e-3)
        assert np.abs(x0 - a["x0"]).max() < 1e-4
        assert [(g.cambio, g.recoge, g.largo_fijo) for g in guia] == a["sueltos"]
        for c in CAMPOS:
            for g, v in zip(guia, a["guia"][c]):
                u = getattr(g, c)
                assert (u is None) == (v is None)
                if u is not None:
                    assert np.shape(u) == v.shape
                    assert v.size == 0 or np.abs(np.asarray(u, float) - v).max() < 1e-4
        m = len(guia)
        assert np.abs(np.array([guia[i].G[-1] for i in (0, m // 3, 2 * m // 3, m - 1)]) - r["punta"]).max() < 0.02


def _pieza(nombre) -> dict:
    if not (CUADROS / nombre / "atado.json").exists():
        pytest.skip(f"sin {CUADROS / nombre}")
    tramos = json.loads((CUADROS / nombre / "atado.json").read_text(encoding="utf-8"))["tramos"]
    with np.load(CUADROS / nombre / "atado.npz") as z:
        return {t["n"]: [z[f"t{k}c{i}"] for i in range(t["cuadros"])] for k, t in enumerate(tramos)}


def _mismos_cuadros(X, Y):
    assert len(X) == len(Y)
    assert max(float(np.abs(np.asarray(x, np.float32) - y).max()) for x, y in zip(X, Y)) < 1e-5


def test_el_redondeado_de_la_cola_da_la_pieza_de_la_escena():
    antes, escena = _pieza("ballestrinque-doble-lugar-c"), _pieza("ballestrinque-doble-lugar-d")
    hecho = pl.redondear_codo(antes)
    assert hecho.keys() == escena.keys()
    for n in escena:
        _mismos_cuadros(hecho[n], escena[n])


def test_el_apretado_corto_da_la_pieza_de_la_escena():
    antes, escena = _pieza("nudo-de-liberacion-rapida-lugar-b"), _pieza("nudo-de-liberacion-rapida-lugar-d")
    n = max(escena)
    _mismos_cuadros(pl.apretado_corto(antes[n]), escena[n])


def test_el_apretado_por_vueltas_da_la_pieza_de_la_escena():
    """El ballestrinque doble: desde el final del paso 6, sin fallas, con el firme quieto y sin que sobre cuerda."""
    pieza = _pieza("ballestrinque-doble-lugar-e")
    antes = pieza[6][-1].astype(float)
    X = pl.apretar_vueltas(antes)
    assert max(float(np.abs(x - y).max()) for x, y in zip(X, pieza[7], strict=True)) < 1e-3
    assert motor.comprobar(X, an._solido_libre(desde_datos(pl.datos_lugar("ballestrinque-doble")[0], "lugar"), 6)) == []
    a, b = pl.VUELTAS
    assert np.abs(X[-1][:a] - antes[:a]).max() < 0.02
    otra = pl._tensada(X[-1], 5.0, a, b)              # tensarla otra vez ya no recoge nada
    assert np.linalg.norm(otra[b:] - X[-1][b:], axis=1).max() < 0.15


def test_el_redondeado_guarda_los_largos_y_no_toca_el_nudo():
    """Con una cola en ángulo, sin nada de D:."""
    s = np.arange(800) * 0.2
    x = np.column_stack([np.minimum(s, 140.0), np.maximum(s - 140.0, 0.0), np.zeros(800)])
    pasos = {n: [x] * 120 for n in (4, 5, 6, 7)}
    Y = pl.redondear_codo(pasos)
    assert all(a is b for n in (4, 7) for a, b in zip(Y[n], pasos[n]))
    assert np.array_equal(Y[5][0], x) and np.array_equal(Y[6][-1], x)
    for y in (Y[5][-1], Y[6][0]):
        assert np.array_equal(y[:pl.CODO_DESDE], x[:pl.CODO_DESDE])
        assert np.allclose(np.linalg.norm(np.diff(y, axis=0), axis=1), 0.2)
        t = np.diff(y, axis=0) / 0.2
        assert (t[1:] * t[:-1]).sum(1).min() > 0.99         # sin la esquina de 90°


def test_la_especificacion_del_lugar_solo_cambia_el_poste():
    datos, nota = pl.datos_lugar("media-llave-y-dos-cotes")
    ficha, _ = pl.datos_lugar("constrictor")
    assert datos["anfitrion"]["radio"] == 12.5 and "+20.00 d" in nota
    assert ficha == yaml.safe_load((pl.SPECS / "constrictor.yaml").read_text(encoding="utf-8"))


def test_el_apretado_de_la_tienda_va_firme_y_con_la_mano_a_su_velocidad():
    """Con los resortes flojos, la cuerda que baja del tronco hacía un gancho mientras los cotes subían (23 dic)."""
    receta = pl.RECETAS["media-llave-y-dos-cotes"]
    assert receta.tira == 15.0 and all(r.tira is None for s, r in pl.RECETAS.items() if s != "media-llave-y-dos-cotes")
    # Una cuerda con una esquina, donde la guía suelta el resorte, que corre 30 d.
    h, x = 0.2, np.arange(0, 40, 0.2)
    X = np.column_stack([np.minimum(x, 20.0), np.maximum(x - 20.0, 0.0), np.full(len(x), 0.5)])
    estados = [X + [0.0, d, 0.0] for d in np.linspace(0, 30, 7)]
    A = an.PoseVideo(5, X, h, 0.0, (len(X) - 1) * h, 0.0, X, h, None, None)
    B = dataclasses.replace(A, X=estados[-1], apretar=estados)

    def medido():
        t = an._tramo_apretar(A, B)
        G, k = np.stack([g.G for g in t.guia]), np.stack([g.k for g in t.guia])
        return np.linalg.norm(np.diff(G, axis=0), axis=2).max() * motor.FPS, k[:t.fases["apretar"][1]].min()
    flojo = medido()
    with pl._aprieta_firme(receta.tira):
        firme = medido()
    assert flojo[0] <= 10.0 + 1e-6 < firme[0] <= 15.0 + 1e-6
    assert flojo[1] < an.RESORTE and firme[1] == an.RESORTE
    assert medido() == flojo


def test_una_receta_no_deja_nada_cambiado():
    antes = dict(vars(an)), dict(vars(motor))
    for slug, receta in pl.RECETAS.items():
        for n in range(2, 7):
            with receta.paso(n):
                pass
            assert (dict(vars(an)), dict(vars(motor))) == antes, (slug, n)


def test_lo_que_ata_las_fichas_no_importa_las_recetas():
    """La huella del atado de los 36 sale de lo que importa `nudos.animar`: con las recetas ahí, cambiar una los
    mandaría a atar de nuevo."""
    from nudos import cache
    for modulo in ("nudos.animar", "nudos.video"):
        archivos = {Path(a).name for a in cache._recorrer(modulo, cache.RAIZ).archivos.values()}
        assert "animar.py" in archivos and "piezas_lugar.py" not in archivos


def test_no_escribe_encima_de_una_pieza(tmp_path):
    (tmp_path / "atado.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="ya tiene un atado"):
        pl.atar_lugar("constrictor", tmp_path)
