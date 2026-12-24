"""El dibujo de las escenas de los 33 (nudos/escenas33/dibujo.py y nudos/practica33.py): el grosor de cada cuerda y el toldo del
comedor que se mueve. Sin motor ni Blender."""
from __future__ import annotations

import json
from collections import Counter
from unittest import mock

import numpy as np
import pytest

from nudos import lugares as L, planos as PL, practica33 as D33, prueba_falla as PF, utileria as U
from nudos.blender import guardar_trenza, malla_trenza
from nudos.escenas33 import dibujo as D
from nudos.escenas33.pieza import Escena33
from nudos.trenza import ESTILOS

F = 6
CALMA, VIENTO = 2, 4        # el toldo está en el suelo en los dos primeros cuadros, y el viento lo mueve en los dos últimos


def _linea(a, b, n: int) -> np.ndarray:
    return np.linspace(np.asarray(a, float), np.asarray(b, float), n)


def _escena(datos=None, cuerdas=None) -> Escena33:
    x = np.linspace(0.0, 10.0, 51)
    X = [np.column_stack([x, np.sin(x + 0.1 * k), np.full(51, 20.0)]) for k in range(F)]
    return Escena33(X, {"paso 1": (0, 3), "viento": (3, F - 1)}, [], {}, cuerdas or {}, {}, datos or {}, None, 0.2)


def _numeros(ruta) -> dict:
    with np.load(ruta) as z:
        return {n: z[n] for n in z.files}


def _radio(ruta) -> float:
    V = _numeros(ruta)["vertices"].reshape(-1, D.MALLA["lados"], 3)[20:-20]
    return float(np.linalg.norm(V - V.mean(axis=1, keepdims=True), axis=2).mean())


# --------------------------------------------------------------------------
# El grosor
# --------------------------------------------------------------------------
def test_sin_grosor_ni_lona_cada_cuerda_se_dibuja_como_antes(tmp_path):
    """La malla, número por número, es la de antes del 24 dic, hecha aquí con su fórmula."""
    otra = np.stack([_linea([0, 5, 5], [30, 5, 8], 90)] * F)
    e = _escena({"estilos": {"otra": "crema"}}, {"otra": {"desde": 0, "pos": otra}})
    cs = D.cuadros_de(e, 1, tmp_path, "real", {}, (("X", -1),))
    assert [(c["nombre"], c["estilo"]) for c in cs] == [("cuerda-00001", "real"), ("otra-00001", "crema")]
    for c, (_, P, antes), cintas in zip(cs, e.piezas(1), ((False, True), (False, False))):
        X = U.remuestrear(P, 0.2)
        s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))] - antes
        guardar_trenza(malla_trenza(X, radio=0.5, grosor=1.0, tramos=D.tramos_con_cinta(len(X), 0.2, cintas), s=s, sub=3, lados=64,
                                    mosaico=ESTILOS[c["estilo"]].mosaico), tmp_path / "antes.npz")
        antes_, ahora = _numeros(tmp_path / "antes.npz"), _numeros(c["malla"])
        assert set(antes_) == set(ahora) and all(np.array_equal(antes_[n], ahora[n]) for n in antes_)


def test_cada_cuerda_lleva_su_grosor(tmp_path):
    """El cordino del prusik, de 5 mm, y la cuerda del toldo, de 12: también después de guardar la escena."""
    lejos = {n: {"desde": 0, "pos": np.stack([_linea([0, y, 5], [30, y, 5], 90)] * F)}
             for n, y in (("cordino", 5), ("gruesa", 10), ("comun", 15))}
    e = _escena({"estilos": dict.fromkeys(lejos, "real-claro"), "grosores": {"cordino": U.CORDINO, "gruesa": 1.5}}, lejos)
    PF.guardar("practica", {"aplicacion": e.pieza("cuerda-del-toldo")}, destino=tmp_path)
    v = D33.escena_de(PF.cargar("practica", tmp_path)["aplicacion"])
    r = {c["nombre"][:-6]: _radio(c["malla"]) for c in D.cuadros_de(v, 0, tmp_path, "real", {})}
    assert r["gruesa"] / r["comun"] == pytest.approx(1.5, abs=0.02) and r["cordino"] / r["comun"] == pytest.approx(2 / 3, abs=0.02)
    assert r["comun"] == pytest.approx(0.5, abs=0.03)


def test_el_grosor_de_la_cuerda_del_nudo_va_con_cualquiera_de_sus_dos_nombres(tmp_path):
    """El grupo 2 la llama «X», como en la pieza, y el grupo 1, «cuerda», como en `piezas`."""
    r = [_radio(D.cuadros_de(_escena({"grosores": {n: 1.5}}), 0, tmp_path, "real", {})[0]["malla"]) for n in ("X", "cuerda")]
    assert r[0] == r[1] == pytest.approx(0.75, abs=0.04)


# --------------------------------------------------------------------------
# El toldo que se mueve
# --------------------------------------------------------------------------
def _lona(baja: float, corre: float, n: int = 21) -> dict:
    """Una lona de n × n con sus ojales donde van, entre las esquinas del comedor: `baja` y `corre` (hacia +y) d."""
    l = L.lugar("comedor").lona
    b = U.OJAL_BORDE / l["lado"]
    s = np.r_[0.0, b, np.linspace(b, 1 - b, n - 2)[1:-1], 1 - b, 1.0]
    u, v = (q.ravel() for q in np.meshgrid(s, s))
    E = np.asarray(l["esquinas"], float)
    P = ((1 - u) * (1 - v))[:, None] * E[0] + (u * (1 - v))[:, None] * E[1] + (u * v)[:, None] * E[2] + ((1 - u) * v)[:, None] * E[3]
    m, f = n // 2, n - 2
    centros = [(1, 1), (f, 1), (f, f), (1, f), (m, 1), (f, m), (m, f), (1, m)]
    ojales = [[j * n + i, j * n + i - 1, (j - 1) * n + i, j * n + i + 1, (j + 1) * n + i] for i, j in centros]
    q = np.array([[j * n + i, j * n + i + 1, (j + 1) * n + i + 1] for j in range(n - 1) for i in range(n - 1)])
    return {"pos": P + [0.0, corre, -baja], "idx": q, "uv": np.column_stack([u, v]), "ojales": ojales}


@pytest.fixture(scope="module")
def tensor():
    return U._tensor_comedor(L.lugar("comedor"))


def _con_toldo(tensor, escena="cuerda-del-toldo", sin=()) -> Escena33:
    """Una escena con el toldo: en el suelo, puesto y, con el viento, más abajo y corrido. Las cuerdas, como las del as de guía."""
    como = [(200.0, 0.0), (200.0, 0.0), (8.0, 0.0), (8.0, 0.0), (20.0, 3.0), (30.0, 5.0)]
    t = _lona(0.0, 0.0)
    pos = [_lona(*c)["pos"] for c in como]
    anclas = U.anclas_comedor(L.lugar("comedor"))
    s = np.linspace(0.0, 1.0, 165)
    C, A, lados = [], [], {"lado-poste": [], "lado-arbol": []}
    for k, (baja, corre) in enumerate(como):
        baja = baja if k >= CALMA else 0.0
        P = _linea([-196.0, 0.0, 237.0], tensor.centro, 165)
        C.append(P + (4 * s * (1 - s))[:, None] * [0.0, corre, -baja])
        A.append(_linea([-196.0, 0.0, 237.0], [-360.0, 0.0, 237.0], 900))
        for n, j, a in (("lado-poste", 1, anclas[0]), ("lado-arbol", 3, anclas[1])):
            lados[n].append(_linea(pos[k][t["ojales"][j][0]], a, 22))
    cuerdas = {"cumbrera": {"desde": 0, "pos": np.stack(C)}, "nudo-a": {"desde": 0, "pos": np.stack(A)},
               **{n: {"desde": CALMA, "pos": np.stack(P[CALMA:])} for n, P in lados.items()}}
    e = _escena({"estilos": dict.fromkeys(cuerdas, "real"), "grosores": {"lado-arbol": 1.5}},
                {n: c for n, c in cuerdas.items() if n not in sin})
    e.deformables = {"toldo": {**t, "pos": pos}}
    return e


def _lugar(carpeta) -> dict:
    """El comedor ya preparado, con lo que importa aquí: sus cuerdas quietas, los ojales y un par de objetos."""
    carpeta.mkdir(parents=True, exist_ok=True)
    l, t = L.lugar("comedor"), _lona(20.0, 0.0)
    ojales = [U.ojal_de(t["pos"], i) for i in t["ojales"]]
    ancla = U.anclas_comedor(l)[1]
    union = (ojales[3][0] + ancla) / 2
    vuelta = U.vuelta(l.objeto("arbol-c").datos["en"], l.objeto("arbol-c").datos["r"], ancla[2], tuple(ancla[:2]))
    quietas = {"cumbrera": (l.cuerdas[0].puntos, 1.0, "real"), "viento-poste": (_linea(ojales[1][0], [0, -425, 94], 60), 1.0, "real-claro"),
               "prusik-0-0": (_linea([-292, 0, 237], [-262, 0, 237], 60), 1.0, "real-claro"),
               "farol": (_linea([0.0, 0.0, 236.0], [0.0, 0.0, 143.0], 300), 1.0, "real"),
               "escota-gruesa": (_linea(ojales[3][0], union, 200), 1.5, "real-claro"),
               "escota-cordel": (np.vstack([_linea(union, ancla, 200), vuelta[1:]]), 1.0, "real"),
               "algodon": (L.cuerda_de_algodon(*ojales[7], l.objeto("estaca").datos)[::-1], 1.5, "real-claro")}
    return {"clave": "comedor", "aspecto": {}, "cuadros": {"toldo": None},
            "cuerdas": [U.malla_cuerda(n, P, carpeta, g, est) for n, (P, g, est) in quietas.items()],
            "objetos": [{"nombre": n, "tipo": "palo"} for n in ("mosqueton", "farol", "algodon-refuerzo", "toldo")]
            + [{"nombre": f"ojal-{i}", "tipo": "ojal", "pos": p.tolist(), "nor": n.tolist()} for i, (p, n) in enumerate(ojales)]}


def _cuadros(e, escena, carpeta, ks=range(F)) -> tuple[dict, dict, list[dict]]:
    """Lo que se le da a Blender, como lo arma el video."""
    datos = _lugar(carpeta / "mallas")
    fijo = {"toldo": D.sin_el_toldo_quieto(datos, e, carpeta / "mallas")}
    D33.iniciar({**e.pieza(escena), "deformables": e.deformables}, escena, fijo)
    with mock.patch.dict(D.CHICOTES, clear=True):               # las de mentira no tienen las cuerdas de la de verdad
        ts = D33.tanda(list(ks), str(carpeta / "tanda"))
    json.dumps([datos, ts])
    return datos, fijo["toldo"], ts


@pytest.fixture(scope="module")
def dibujada(tensor, tmp_path_factory):
    e = _con_toldo(tensor)
    return (e, *_cuadros(e, "cuerda-del-toldo", tmp_path_factory.mktemp("toldo")))


def _puntos(t: dict, nombre: str, lados: int = 64) -> np.ndarray:
    c, = [c for c in t["cuerdas"] if c["nombre"].startswith(f"{nombre}-")]
    return D.eje(c["malla"], lados)


def test_el_lugar_queda_sin_lo_que_se_mueve_con_la_lona(dibujada):
    e, datos, quieto, _ = dibujada
    assert datos["cuerdas"] == [] and [o["nombre"] for o in datos["objetos"]] == ["mosqueton", "farol", "algodon-refuerzo"]
    t = datos["cuadros"]["toldo"]
    assert t["lado"] == 375.0 and t["ojal_borde"] == U.OJAL_BORDE
    assert _numeros(t["malla"])["vertices"].shape == e.deformables["toldo"]["pos"][0].shape
    assert set(quieto["cuelgan"]) == set(D.CUELGAN)


def test_el_eje_de_una_malla_es_el_de_su_cuerda(tmp_path):
    """Sin las tapas: van al final, y con ellas la línea volvía de una punta a la otra."""
    P = U.remuestrear(np.column_stack([np.linspace(0, 40, 300), 5 * np.sin(np.linspace(0, 6, 300)), np.zeros(300)]), 0.2)
    Q = D.eje(U.malla_cuerda("algo", P, tmp_path)["malla"])
    assert np.allclose(Q[[0, -1]], P[[0, -1]], atol=0.02) and np.linalg.norm(np.diff(Q, axis=0), axis=1).max() < 0.1


def test_ninguna_cuerda_va_dos_veces(dibujada):
    """La escena trae cuerdas que también tiene el lugar: cada una se dibuja una vez, y la del árbol C es la vuelta de escota."""
    _, _, _, ts = dibujada
    puesto = Counter(["cuerda", "nudo-a", "cumbrera", "lado-poste", "farol", "escota-gruesa", "escota-cordel", "algodon",
                      *(f"prusik-{j}-{i}" for j in (0, 2) for i in range(3))])
    for t in ts[CALMA:]:
        assert Counter(c["nombre"][:-6] for c in t["cuerdas"]) == puesto
    assert next(c["estilo"] for c in ts[-1]["cuerdas"] if c["nombre"].startswith("lado-poste")) == "real-claro"


def test_la_lona_y_los_ojales_son_los_de_cada_cuadro(dibujada):
    e, _, _, ts = dibujada
    tela = e.deformables["toldo"]
    for k, t in enumerate(ts):
        P = np.load(t["toldo"])
        dentro = [i for i in range(len(P)) if 9 < i % 21 < 12 and 9 < i // 21 < 12]        # el medio: las orillas las endereza `lona_en`
        assert np.allclose(P[dentro], tela["pos"][k][dentro], atol=1e-3)
        assert np.allclose([o["pos"] for o in t["ojales"]], [tela["pos"][k][i[0]] for i in tela["ojales"]], atol=1e-6)
    assert ts[2]["toldo"] == ts[3]["toldo"] and ts[4]["toldo"] != ts[5]["toldo"]            # quieta, no se vuelve a armar


def test_la_cumbrera_sigue_hasta_el_tensor_del_arbol_b(dibujada, tensor):
    """Es una sola cuerda, de la del as de guía al chicote del tensor, sin saltos, y las vueltas al tronco no se mueven."""
    e, _, _, ts = dibujada
    for k, t in enumerate(ts):
        P = _puntos(t, "cumbrera")
        assert np.linalg.norm(P[0] - e.cuerdas["nudo-a"]["pos"][k][0]) < 0.3
        assert np.linalg.norm(np.diff(P, axis=0), axis=1).max() < 1.0
        assert np.linalg.norm(P[-1] - tensor.cuerda()[-1]) < 0.3


def test_lo_que_cuelga_sigue_a_su_ojal(dibujada):
    """La vuelta de escota sale del ojal 3 y no mueve su vuelta al árbol; el algodón pasa por el 7, con su refuerzo en la punta; y los
    prusiks llegan a sus esquinas (Gabriel, 21 dic)."""
    _, _, quieto, ts = dibujada
    for t in ts[CALMA:]:
        ojal = [np.array(o["pos"]) for o in t["ojales"]]
        assert np.linalg.norm(_puntos(t, "escota-gruesa")[0] - ojal[3]) < 0.3
        assert np.linalg.norm(_puntos(t, "escota-gruesa")[-1] - _puntos(t, "escota-cordel")[0]) < 0.3
        assert np.linalg.norm(_puntos(t, "escota-cordel")[-1] - quieto["cuelgan"]["escota-cordel"]["P"][-1]) < 0.1
        assert np.linalg.norm(_puntos(t, "lado-poste")[0] - ojal[1]) < 0.3
        A = _puntos(t, "algodon")
        assert np.linalg.norm(A - ojal[7], axis=1).min() < 0.3
        M = np.array(t["movimientos"]["algodon-refuerzo"])
        assert np.allclose(quieto["cuelgan"]["algodon"]["P"][0] + M[:3, 3], A[0], atol=0.3)
        for j in (0, 2):
            assert np.linalg.norm(_puntos(t, f"prusik-{j}-0", 24) - ojal[j], axis=1).min() < 1.5


def test_el_farol_cuelga_de_la_cumbrera_y_no_llega_a_la_mesa(dibujada):
    e, _, quieto, ts = dibujada
    for k, t in enumerate(ts):
        P, M = _puntos(t, "farol"), np.array(t["movimientos"]["farol"])
        C = e.cuerdas["cumbrera"]["pos"][k]
        assert np.abs(P[0] - D._en_x(C, 0.0))[1:].max() < 1.0
        assert t["movimientos"]["mosqueton"] == t["movimientos"]["farol"] and np.allclose(M[:3, :3], np.eye(3))
        assert np.allclose(P[-1], quieto["cuelgan"]["farol"]["P"][-1] + M[:3, 3], atol=0.3)
        # 18 cm más corto que el del lugar (Gabriel, 24 dic), y el nudo es el mismo.
        Q = quieto["cuelgan"]["farol"]["P"]
        assert P[:, 2].max() - P[:, 2].min() == pytest.approx(Q[:, 2].max() - Q[:, 2].min() - 22.5, abs=1.0)
        assert np.allclose(Q[Q[:, 2] < Q[:, 2].min() + 27.0][-1] + M[:3, 3], P[-1], atol=0.3)


def test_en_la_rafaga_mas_fuerte_el_farol_no_toca_la_mesa():
    """Con el viento de verdad, el que usan todas las escenas del comedor: el del as de guía."""
    from pathlib import Path
    from nudos.practica import cuerda_en
    carpeta = Path("D:/nudos/cuadros/as-de-guia")
    if not carpeta.is_dir():
        pytest.skip("faltan los cuadros guardados del as de guía")
    ap = PF.cargar("practica", carpeta)["aplicacion"]
    l = L.lugar("comedor")
    q = l.objeto("tablero-1").datos
    a, b = (int(k) for k in ap["fases"]["viento"])
    baja = D._en_x(l.cuerdas[0].puntos, 0.0)[2] - min(D._en_x(np.asarray(cuerda_en(ap, "cumbrera", k), float), 0.0)[2]
                                                     for k in range(a, b + 1))
    libre = l.objeto("farol").datos["pie"] - baja - (q["a"][2] + q["r"])
    assert libre < 0.0 < 3.0 < libre + D.CORDEL_CORTO           # con el del lugar se mete; con el corto quedan más de 2 cm


def test_con_el_toldo_en_el_suelo_no_cuelga_nada_de_el(dibujada):
    _, _, _, ts = dibujada
    for t in ts[:CALMA]:
        assert not [c for c in t["cuerdas"] if c["nombre"].startswith(("escota", "algodon", "lado"))]
        assert t["movimientos"]["algodon-refuerzo"][2][3] == D.ESCONDIDO


@pytest.mark.parametrize("escena", ["esquina-en-la-cumbrera", "anillo-del-prusik"])
def test_la_escena_del_prusik_lleva_solo_los_suyos(tensor, tmp_path, escena):
    e = _con_toldo(tensor)
    _, _, (t,) = _cuadros(e, escena, tmp_path, [VIENTO])
    assert not [c for c in t["cuerdas"] if c["nombre"].startswith("prusik")]


def test_la_lona_sin_su_cumbrera_se_avisa(tensor, tmp_path):
    with pytest.raises(ValueError, match="cumbrera"):
        _cuadros(_con_toldo(tensor, sin=("cumbrera",)), "cuerda-del-toldo", tmp_path, [VIENTO])


def test_la_lona_se_guarda_con_la_escena_y_llega_al_video_y_a_la_previa(tensor, tmp_path, monkeypatch):
    e = _con_toldo(tensor)
    PF.guardar("practica", {"aplicacion": {**e.pieza("ojal-del-toldo"), "deformables": e.deformables}}, destino=tmp_path)
    ap = PF.cargar("practica", tmp_path)["aplicacion"]
    assert D.con_lona(D33.escena_de(ap)) and not D.con_lona(_escena())
    monkeypatch.setattr(L, "preparar", lambda l, d, aviso=print: _lugar(d))
    monkeypatch.delitem(D.CHICOTES, "ojal-del-toldo")
    l = L.lugar("comedor")
    toma = next(iter(PL.tomas(l, None, 16 / 9)))
    c = PL.tomas(l, None, 16 / 9)[toma]
    datos, fijo, _ = D33.preparar(ap, "ojal-del-toldo", "simple", [(VIENTO, c)], tmp_path / "video", 16 / 9)
    assert datos["cuadros"]["toldo"]["malla"] and "trabajos" not in datos["cuadros"] and set(fijo) == {"toldo"}
    ruta = D.lote(D33.escena_de(ap), "ojal-del-toldo", "simple", tmp_path / "previa", [(CALMA, toma), (VIENTO, toma)],
                  96, 54, 1, lambda *_: None)
    lugar, = json.loads(ruta.read_text(encoding="utf-8"))["lugares"]
    assert lugar["cuadros"]["toldo"]["malla"] and all(t["toldo"] and len(t["ojales"]) == 8 for t in lugar["cuadros"]["trabajos"])


def test_sin_lona_el_lugar_no_se_toca(tmp_path):
    datos = _lugar(tmp_path)
    antes = json.dumps(datos)
    assert D.sin_el_toldo_quieto(datos, _escena(), tmp_path) is None and json.dumps(datos) == antes
