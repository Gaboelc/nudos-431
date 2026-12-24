"""El dibujo de «En la práctica» de los 33 en su video (nudos/practica33.py), sin motor. Solo lo que lleva «blender» en el
nombre abre Blender."""
from __future__ import annotations

import json
import re
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import RAIZ, armado as A, lugares as L, planos as PL, practica33 as D33, prueba_falla as PF, utileria as U, video as V
from nudos.escenas33 import dibujo as D
from nudos.escenas33.pieza import Escena33

N = 6


def _escena() -> Escena33:
    """Una escena de mentira: la cuerda del nudo, que se ve de a poco, una que le sigue en la punta y otra que aparece en el
    cuadro 2, un objeto que baja y datos con matrices y números de numpy."""
    x = np.linspace(0.0, 10.0, 51)
    X = [np.column_stack([x, np.full(51, 0.1 * k), np.full(51, 20.0)]) for k in range(N)]
    sigue = np.stack([np.column_stack([np.linspace(10.0, 40.0, 120), np.full(120, 0.1 * k), np.full(120, 20.0)]) for k in range(N)])
    otra = np.stack([np.column_stack([x, np.full(51, 30.0), np.full(51, 5.0)])] * (N - 2))
    otra[0, :10] = np.nan
    M = np.tile(np.eye(4), (N, 1, 1))
    M[:, 2, 3] = np.linspace(3.0, 0.0, N)
    return Escena33(X, {"paso 1": (np.int64(0), np.int64(3)), "colgar": (3, N - 1)}, [], {"quiebre": np.float64(3.0)},
                    {"sigue": {"desde": 0, "pos": sigue}, "otra": {"desde": 2, "pos": otra}}, {"linterna": M},
                    {"junta": np.arange(6.0).reshape(2, 3), "n": np.int64(4), "sigue": {"toma": np.zeros((N, 6))}}, None, 0.2)


@pytest.fixture()
def guardada(tmp_path):
    e = _escena()
    PF.guardar("practica", {"aplicacion": e.pieza("linterna-en-la-entrada")}, destino=tmp_path)
    return e, PF.cargar("practica", tmp_path)["aplicacion"]


def test_la_escena_guardada_vuelve_igual(guardada):
    """Los números de numpy y las matrices de los datos se guardaban como texto (23 dic)."""
    e, ap = guardada
    assert ap["fases"] == {"paso 1": [0, 3], "colgar": [3, N - 1]} and ap["datos"]["n"] == 4 and ap["medidas"]["quiebre"] == 3.0
    assert ap["datos"]["junta"] == e.datos["junta"].tolist() and np.shape(ap["datos"]["sigue"]["toma"]) == (N, 6)
    v = D33.escena_de(ap)
    assert v.h == 0.2 and np.allclose(v.movimientos["linterna"], e.movimientos["linterna"])
    for k in range(N):
        a, b = e.piezas(k), v.piezas(k)
        assert [n for n, _, _ in a] == [n for n, _, _ in b] == (["cuerda"] if k < 2 else ["cuerda", "otra"])
        for (_, P, s), (_, Q, r) in zip(a, b):
            assert np.allclose(P, Q, atol=1e-5) and s == pytest.approx(r, abs=1e-5)


def test_la_tanda_lleva_las_cuerdas_y_lo_que_se_mueve_de_cada_cuadro(guardada, tmp_path):
    _, ap = guardada
    D33.iniciar(ap, "linterna-en-la-entrada", {4: {"telas": {"saco": "t.npz"}}})
    ts = D33.tanda([1, 4], str(tmp_path / "tanda"))
    assert [t["k"] for t in ts] == [1, 4]
    assert [[c["nombre"] for c in t["cuerdas"]] for t in ts] == [["cuerda-00001"], ["cuerda-00004", "otra-00004"]]
    assert all((tmp_path / "tanda" / f"{c['nombre']}.npz").exists() and c["estilo"] == D.ESTILO["linterna-en-la-entrada"]
               for t in ts for c in t["cuerdas"])
    assert np.allclose(ts[1]["movimientos"]["linterna"], ap["movimientos"]["linterna"][4])
    assert "telas" not in ts[0] and ts[1]["telas"] == {"saco": "t.npz"}
    json.dumps(ts)


def test_el_lugar_va_sin_la_copia_del_nudo(guardada, tmp_path, monkeypatch):
    _, ap = guardada
    vistos = []
    monkeypatch.setattr(L, "preparar", lambda l, d, aviso=print: vistos.append(l) or {"aspecto": {}, "objetos": []})
    cam = {"pos": [100.0, 0.0, 50.0], "target": [0.0, 0.0, 20.0], "fov": 34.0}
    datos, fijo, suyo = D33.preparar(ap, "linterna-en-la-entrada", "presilla-de-alondra", [(3, cam), (1, cam), (3, cam)], tmp_path, 16 / 9)
    assert vistos[0].clave == PL.LUGAR["linterna-en-la-entrada"] and "presilla-de-alondra" not in [n[1] for n in vistos[0].nudos]
    assert datos["cuadros"] == {"toldo": None} and fijo == {} and suyo == [{}] * 3 and "mece" not in datos


class _Aqui:
    """Lo que hace el grupo de procesos, en este mismo."""

    def __init__(self, n, mp_context=None, initializer=None, initargs=()):
        initializer(*initargs)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass

    def submit(self, f, *a):
        from concurrent.futures import Future
        r = Future()
        r.set_result(f(*a))
        return r


def test_el_video_dibuja_la_escena_de_uno_de_los_33(guardada, tmp_path, monkeypatch):
    """De punta a punta, con un Blender de mentira: el guion, el lugar, la luz y la cinta de los 33, y cada cuadro con su cámara."""
    import concurrent.futures as cf
    from nudos.spec import cargar
    _, ap = guardada
    monkeypatch.setattr(V, "carpeta_cuadros", lambda s: tmp_path / s)
    monkeypatch.setattr(L, "preparar", lambda l, d, aviso=print: {"clave": l.clave, "aspecto": {"sol": 1}, "objetos": []})
    monkeypatch.setattr(cf, "ProcessPoolExecutor", _Aqui)
    abiertos = []

    class Blender:
        def __init__(self, guion, lote, rutas, soltar, gpu):
            self.guion, self.lote, self.rutas = guion, json.loads(lote.read_text(encoding="utf-8")), rutas
            abiertos.append(self)

        def lugar(self, *_):
            return True

    class Grupo:
        def __init__(self, *_):
            pass

        def al_terminar(self, hacer):
            return lambda f: hacer(f.result())

        def dibujar(self, pend, abrir, cuantos):
            b, dar = abrir(pend, "a", self)
            dar(b)
            b.trabajos = [t for x in b.lote["lugares"][0]["cuadros"]["trabajos"] for t in json.load(open(x["tanda"], encoding="utf-8"))]
    monkeypatch.setattr(A, "_Blender", Blender)
    monkeypatch.setattr(A, "_Grupo", Grupo)
    cam = lambda k: {"pos": [100.0 + k, 0.0, 50.0], "target": [0.0, 0.0, 20.0], "fov": 34.0}   # noqa: E731
    cs = [SimpleNamespace(practica=k, camara=cam(k)) for k in range(N)]
    mo = SimpleNamespace(formato="horizontal", practica=ap, cuadros=cs, planos=[SimpleNamespace(tipo="practica", desde=0, hasta=N)])
    rr = [tmp_path / f"p-{k}.png" for k in range(N)]
    A._dibujar_practica(SimpleNamespace(spec=cargar("presilla-de-alondra")), mo, rr, set(rr[1:]), lambda *_: None)
    b, = abiertos
    assert b.guion == D33.GUION and b.lote["ajustes"]["sin_temblor"] and b.lote["ajustes"]["muestras"] == 24
    lugar, = b.lote["lugares"]
    assert lugar["clave"] == "tienda" and lugar["aspecto"] == {"sol": 1, **A.aspecto_practica("presilla-de-alondra")}
    assert [t["k"] for t in b.trabajos] == [1, 2, 3, 4, 5] and [t["camara"]["pos"][0] for t in b.trabajos] == [101, 102, 103, 104, 105]
    assert all(t["cuerdas"] and t["movimientos"] for t in b.trabajos)


MIRA_BLENDER = """
import json, sys
sys.path.insert(0, {carpeta!r})
import bpy, viento33, mece
import cuerda_33 as C, luz_practica as LP
cintas, _m = {{}}, C._materiales


def materiales(a, estilo, resaltado, sufijo=""):
    cintas[estilo] = list(a["cinta"])
    return _m(a, estilo, resaltado, sufijo)


def mira(escena, trabajos, poner, nombre=str):
    poner(trabajos[0])
    # Solo los de lo que se dibuja: los originales de las plantas de Poly Haven quedan cargados sin que nada los use.
    usa = {{s.material.name for i in bpy.context.evaluated_depsgraph_get().object_instances if i.object.type == "MESH"
           for s in i.object.material_slots if s.material}}
    brillo = {{m.name: n.inputs["Specular IOR Level"].default_value for m in bpy.data.materials if m.name in usa and m.node_tree
              for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED" and not n.inputs["Specular IOR Level"].is_linked}}
    relleno = [tuple(n.inputs[1].default_value)[0] for n in escena.world.node_tree.nodes
               if n.type == "VECT_MATH" and n.operation == "MULTIPLY_ADD"]
    ee = escena.eevee
    json.dump({{"cintas": cintas, "brillo": brillo, "relleno": relleno, "muestras": ee.taa_render_samples,
               "temblor": ee.use_bokeh_jittered, "trazado": ee.use_raytracing, "aclarada": "cielo-claro" in bpy.data.images}},
              open({sale!r}, "w"))


C._materiales, LP._dibujar = materiales, mira
mece.LG.escenas_del_lote()
mece.U.main()
"""


def lo_que_arma_blender(slug: str, mo, carpeta, monkeypatch) -> dict:
    """El dibujo del video (`armado._dibujar_practica`) hasta que Blender tiene puesto el primer cuadro, sin dibujarlo: con qué
    muestras va, la luz, la cinta de cada cuerda y el brillo de cada material."""
    import concurrent.futures as cf
    import subprocess
    from nudos.spec import cargar
    dice = {}

    class Blender:
        def __init__(self, guion, lote, *_):
            assert guion == D33.GUION
            self.lote = lote

        def lugar(self, *_):
            return True

    class Grupo:
        def __init__(self, *_):
            pass

        def al_terminar(self, hacer):
            return lambda f: hacer(f.result())

        def dibujar(self, pend, abrir, cuantos):
            b, dar = abrir(pend, "a", self)
            dar(b)
            guion, sale = carpeta / "mira.py", carpeta / "dice.json"
            guion.write_text(MIRA_BLENDER.format(carpeta=str(D33.GUION.parent), sale=str(sale)), encoding="utf-8")
            r = subprocess.run(V.orden_blender(guion, b.lote), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                               encoding="utf-8", errors="replace")
            assert r.returncode == 0, r.stdout[-3000:]
            dice.update(json.loads(sale.read_text(encoding="utf-8")))
    monkeypatch.setattr(V, "carpeta_cuadros", lambda s: carpeta / s)
    monkeypatch.setattr(cf, "ProcessPoolExecutor", _Aqui)
    monkeypatch.setattr(A, "_Blender", Blender)
    monkeypatch.setattr(A, "_Grupo", Grupo)
    A._dibujar_practica(SimpleNamespace(spec=cargar(slug)), mo, [carpeta / "p.png"] * len(mo.cuadros), {carpeta / "p.png"}, lambda *_: None)
    return dice


def con_lo_aprobado(d: dict) -> None:
    """Lo que Gabriel aprobó para los 33: la luz C, la cinta blanca y la azul marino, el pasto sin brillo y las 24 muestras."""
    assert d["muestras"] == 24 and not d["temblor"] and d["trazado"]
    assert d["relleno"] and np.allclose(d["relleno"], 1.6) and d["aclarada"]
    assert d["cintas"] and all(c == list(A.CINTA_CLARA_33 if e in A.ESTILOS_CLAROS else A.CINTA_33) for e, c in d["cintas"].items()), d["cintas"]
    pasto = {n: b for n, b in d["brillo"].items() if any(x in n for x in ("cesped", "atlas", "grass", "celandine", "dandelion", "pasto"))}
    assert not any(pasto.values()), pasto
    assert {"cesped", "atlas-Foliage001", "m-celandine_01", "m-dandelion_01", "m-grass_medium_01"} <= set(pasto), pasto


@pytest.mark.parametrize("formato", ("horizontal", "vertical"))
def test_blender_arma_la_escena_del_video_con_lo_que_aprobo_gabriel(guardada, tmp_path, monkeypatch, formato):
    """No solo lo que dice el lote: lo que Blender tiene puesto al dibujar. Un 4K sin esto se repite entero."""
    from nudos import blender
    from nudos.recursos import RecursoError
    _, ap = guardada
    cam = {"pos": [100.0, 0.0, 50.0], "target": [0.0, 0.0, 20.0], "fov": 34.0}
    mo = SimpleNamespace(formato=formato, practica=ap, cuadros=[SimpleNamespace(practica=N - 1, camara=cam)],
                         planos=[SimpleNamespace(tipo="practica", desde=0, hasta=1)])
    try:
        blender.ejecutable()
        d = lo_que_arma_blender("presilla-de-alondra", mo, tmp_path, monkeypatch)
    except (blender.BlenderError, RecursoError) as e:
        pytest.skip(str(e))
    con_lo_aprobado(d)


def test_el_dibujo_de_los_33_entra_en_su_huella_y_no_en_la_de_los_pilotos(monkeypatch):
    assert all((RAIZ / c).exists() for c in D33.CODIGO) and D33.GUION.relative_to(RAIZ).as_posix() in D33.CODIGO
    assert not set(D33.CODIGO) & {*A.CODIGO_PRACTICA, *V.CODIGO_PRACTICA, *V.CODIGO_TOLDO, *V.CODIGO_RENDER}
    assert "nudos/escenas33/dibujo.py" not in V.codigo_33() and "nudos/practica33.py" not in V.codigo_33()
    mo = SimpleNamespace(formato="horizontal", practica={"huella": "h"})
    slugs = (*U.LUGAR_DE, "presilla-de-alondra")
    antes = {s: A._base_practica(mo, s) for s in slugs}
    codigo = V._codigo
    monkeypatch.setattr(V, "_codigo", lambda *r: b"otro" if r == D33.CODIGO else codigo(*r))
    assert [s for s in slugs if A._base_practica(mo, s) != antes[s]] == ["presilla-de-alondra"]


def test_el_pasto_que_se_mece_llega_a_cada_cuadro_y_a_su_huella(monkeypatch, tmp_path):
    """En las escenas con viento, cada cuadro del video lleva su mapa, y el que lo tiene cambia de huella."""
    from nudos import mece33 as M3
    monkeypatch.setattr(L, "preparar", lambda l, d, aviso=print: {"clave": l.clave, "aspecto": {}, "objetos": []})

    def poner(datos, e, escena, carpeta, aspecto, aviso):
        for t in datos["cuadros"]["trabajos"]:
            t["mece"] = t["k"] * 10
        return True
    monkeypatch.setattr(M3, "poner", poner)
    monkeypatch.setattr(D33, "_tela_de", lambda *_: {})
    e = _escena()
    ap = {**e.pieza("asta-de-dos-palos"), "huella": "h"}
    cam = {"pos": [100.0, 0.0, 50.0], "target": [0.0, 0.0, 20.0], "fov": 34.0}
    _, _, suyo = D33.preparar(ap, "asta-de-dos-palos", "amarre-redondo", [(3, cam), (1, cam)], tmp_path, 16 / 9)
    assert suyo == [{"mece": 30}, {"mece": 10}]
    monkeypatch.setattr(M3, "clave", lambda esc, a, k, c, asp: f"{esc}-{k}-{c['mira'][2]}" if k > 2 else None)
    assert [D33.clave_pasto(ap, SimpleNamespace(practica=k, camara=cam), 16 / 9) for k in (1, 3)] == [None, "asta-de-dos-palos-3-20.0"]
    assert D33.clave_pasto({**ap, "escena": "saco-de-arroz"}, SimpleNamespace(practica=3, camara=cam), 16 / 9) is None
    ruta = tmp_path / "t.json"
    A._dar_tanda([("a.png", SimpleNamespace(practica=3, camara=cam))], [{"k": 3, "cuerdas": []}], ruta, {"a.png": {"mece": 30}})
    assert json.loads(ruta.read_text(encoding="utf-8"))[0]["mece"] == 30


def _con_bandera(tmp_path, monkeypatch):
    """La escena de mentira en el asta, con una bandera de cuatro vértices que se mueve desde el cuadro 3."""
    from nudos.telas33 import pieza as TE
    van = []

    def mover(*_, **__):
        van.append(1)
        return {"X": np.stack([np.full((4, 3), 50.0 + k) for k in range(3, N)]), "desde": 3, "medidas": {},
                "movimientos": {"destorcedor": np.stack([np.eye(4) * k for k in range(3, N)])}}
    monkeypatch.setattr(TE, "huella", lambda escena, e: "la-de-la-tela")
    monkeypatch.setattr(TE, "mover", mover)
    monkeypatch.setattr(TE, "revisar", lambda escena, p: ([], {}))
    PF.guardar("practica", {"aplicacion": _escena().pieza("asta-de-dos-palos")}, destino=tmp_path)
    return {**PF.cargar("practica", tmp_path)["aplicacion"], "huella": "h"}, tmp_path / "tela", van


def test_sin_su_tela_guardada_en_la_practica_no_esta_lista(tmp_path, monkeypatch):
    """El 24 dic la bandera, la tienda, la toalla y la lona iban a salir quietas en el video: nadie juntaba su pieza."""
    from nudos.telas33.pieza import TelaMala
    ap, carpeta, van = _con_bandera(tmp_path, monkeypatch)
    with pytest.raises(TelaMala, match=r"^amarre-redondo: falta la tela que mueve el viento \(bandera, en asta-de-dos-palos\)"):
        D33.con_tela(ap, "amarre-redondo", carpeta, mover=False)
    assert not van
    lista = D33.con_tela(ap, "amarre-redondo", carpeta, aviso=lambda *_: None)
    assert lista["tela"] == {"carpeta": str(carpeta), "huella": "la-de-la-tela", "desde": 3} and len(van) == 1
    assert D33.con_tela(ap, "amarre-redondo", carpeta, mover=False)["tela"] == lista["tela"] and len(van) == 1
    sin = {**ap, "escena": "linterna-en-la-entrada"}
    assert D33.con_tela(sin, "presilla-de-alondra", carpeta, mover=False) is sin


def test_la_tela_que_mueve_el_viento_llega_a_cada_cuadro_y_a_su_huella(tmp_path, monkeypatch):
    from nudos import mece33 as M3
    from nudos.telas33.pieza import TelaMala
    ap, carpeta, _ = _con_bandera(tmp_path, monkeypatch)
    ap = D33.con_tela(ap, "amarre-redondo", carpeta, aviso=lambda *_: None)
    monkeypatch.setattr(L, "preparar", lambda l, d, aviso=print: {"clave": l.clave, "aspecto": {}, "objetos": []})
    monkeypatch.setattr(M3, "poner", lambda *_: False)
    monkeypatch.setitem(D.CHICOTES, "asta-de-dos-palos", ())          # la de mentira no trae los amarres de los palos
    cam = {"pos": [100.0, 0.0, 50.0], "target": [0.0, 0.0, 20.0], "fov": 34.0}
    _, fijo, _ = D33.preparar(ap, "asta-de-dos-palos", "amarre-redondo", [(k, cam) for k in (1, 3, 5)], tmp_path / "t", 16 / 9)
    D33.iniciar(ap, "asta-de-dos-palos", fijo)
    ts = json.loads(json.dumps(D33.tanda([1, 3, 5], str(tmp_path / "tanda"))))
    assert "telas_motor" not in ts[0] and set(ts[0]["movimientos"]) == {"linterna"}
    for t in ts[1:]:                                        # lo de la escena se queda, y se suma lo que va con la tela
        assert np.allclose(np.load(t["telas_motor"]["bandera"]), 50.0 + t["k"])
        assert set(t["movimientos"]) == {"linterna", "destorcedor"} and t["movimientos"]["destorcedor"][0][0] == t["k"]
    assert [D33.clave_tela(ap, SimpleNamespace(practica=k)) for k in (2, 3)] == [None, "la-de-la-tela"]
    assert D33.clave_tela({"escena": "saco-de-arroz"}, SimpleNamespace(practica=3)) is None
    with pytest.raises(TelaMala, match="cambió después"):
        D33._tela_de({**ap, "tela": {**ap["tela"], "huella": "otra"}}, "amarre-redondo", [3], tmp_path / "t")


# De cada nudo con una tela que mueve el viento, su escena y su tela (Gabriel, 23 dic: «Las cuatro»). Lo demás que cuelga en esas
# escenas, como la camisa, la pañoleta y las medias, se queda quieto a propósito.
CON_TELA = {"amarre-redondo": ("asta-de-dos-palos", "bandera"), "nudo-aguja": ("destorcedor-de-la-bandera", "bandera"),
            "vuelta-de-cornamusa": ("driza-en-la-cornamusa", "bandera"), "tensor-ajustable": ("viento-a-la-estaca", "tienda"),
            "nudo-de-liberacion-rapida": ("viento-a-la-anilla", "tienda"), "media-llave-y-dos-cotes": ("viento-al-arbol", "tienda"),
            "pescador": ("viento-roto", "tienda"), "mariposa-alpina": ("tendedero-de-argollas", "toalla-1"),
            "fugitivo": ("lona-de-la-lena", "lona-pila")}


def test_las_telas_que_se_mueven_son_las_de_los_nueve_nudos():
    from nudos.telas33.pieza import TELAS
    assert {e: t for e, (t, _) in TELAS.items()} == dict(CON_TELA.values())


@pytest.mark.parametrize("slug", CON_TELA)
def test_la_tela_de_cada_nudo_sigue_conectada_al_video(slug, tmp_path, monkeypatch):
    """Con el nudo de verdad y una tela de mentira: sin ella, la previa y el 4K se niegan con el nombre del nudo y de la tela;
    con ella, llega a cada cuadro en que se mueve, y es la única que se mueve."""
    from nudos import mece33 as M3
    from nudos.escenas33 import tiene
    from nudos.spec import cargar
    from nudos.telas33 import pieza as TE
    escena, tela = CON_TELA[slug]
    spec = cargar(slug)
    assert spec.video.aplicacion.escena == escena and tiene(spec)
    monkeypatch.setattr(V, "carpeta_cuadros", lambda s: tmp_path / s)
    monkeypatch.setattr(V, "codigo_practica", lambda escena=None: "c")
    monkeypatch.setattr("nudos.animar.poses_atado", lambda m: [SimpleNamespace(puntos=np.zeros((2, 3)))])
    monkeypatch.setattr(TE, "huella", lambda escena, e: "la-de-la-tela")
    m = SimpleNamespace(spec=spec, apretado=None)
    (tmp_path / slug / "practica").mkdir(parents=True)
    PF.guardar("practica", {"aplicacion": _escena().pieza(escena)}, destino=tmp_path / slug)
    (tmp_path / slug / "practica" / "huella.txt").write_text(V._huella(np.zeros((2, 3)), escena, "c", np.zeros((0, 3))), encoding="utf-8")
    dichos, falta = [], rf"{slug}: falta la tela que mueve el viento \({tela}, en {escena}\)"
    assert V.practica(m, solo_guardado=True, aviso=dichos.append) is None and re.search(falta, " ".join(dichos))
    with pytest.raises(V.VideoError, match="^" + falta):
        V.practica(m, mover_tela=False, aviso=dichos.append)
    (tmp_path / slug / "tela").mkdir()
    np.savez(tmp_path / slug / "tela" / "tela.npz", X=np.zeros((N - 3, 4, 3)), desde=3, medidas="{}", huella="la-de-la-tela", escena=escena)
    ap = V.practica(m, mover_tela=False)
    monkeypatch.setattr(L, "preparar", lambda l, d, aviso=print: {"clave": l.clave, "aspecto": {}, "objetos": []})
    monkeypatch.setattr(M3, "poner", lambda *_: False)
    monkeypatch.setattr(D, "telas_de", lambda e, escena, ks, carpeta: [{} for _ in ks])
    cam = {"pos": [100.0, 0.0, 50.0], "target": [0.0, 0.0, 20.0], "fov": 34.0}
    _, fijo, _ = D33.preparar(ap, escena, slug, [(k, cam) for k in (1, 3, 5)], tmp_path / "t", 16 / 9)
    assert {k: set(x["telas_motor"]) for k, x in fijo.items()} == {3: {tela}, 5: {tela}}
    ap.pop("tela")
    with pytest.raises(TE.TelaMala, match="^" + falta):
        D33.preparar(ap, escena, slug, [(3, cam)], tmp_path / "t", 16 / 9)


def test_el_video_pide_la_tela_ya_movida():
    """Dentro del candado no se mueve ninguna: tardaría de 3 a 12 min con la tarjeta parada."""
    import inspect
    assert "mover_tela=False" in inspect.getsource(A.hacer)


# --------------------------------------------------------------------------
# La cámara
# --------------------------------------------------------------------------
def _plano(desde: float, *camara):
    return SimpleNamespace(desde=desde, camara=list(camara))


def _cams(tomas, nombre, n):
    return [{"pos": np.array(tomas[nombre]["pos"]) + [0.0, 0.0, 0.01 * i], "target": np.array(tomas[nombre]["target"]), "fov": 34.0}
            for i in range(n)]


def test_la_camara_del_video_va_con_lo_que_sigue_la_toma():
    l, n = L.lugar("cocina"), 30
    T = PL.tomas(l, None, 16 / 9)
    sube = np.linspace(0.0, 12.0, n)[:, None] * [0.0, 0.0, 1.0]
    sigue = np.hstack([np.array(T["saco"]["pos"]) + sube, np.array(T["saco"]["target"]) + sube])
    ap = {"escena": "saco-de-arroz", "X": [], "fases": {}, "fallas": [], "medidas": {}, "datos": {"sigue": {"saco": sigue.tolist()}}}
    taus, ks = 5.0 + np.arange(n) / 30, list(range(n))
    e = _plano(5.0, (5.0, "saco"))
    antes = _cams(T, "saco", n)
    va = D33.mover_camaras(antes, e, [e], ks, taus, ap, T, l)
    for a, b, s in zip(antes, va, sube):
        assert np.allclose(b["pos"] - a["pos"], s) and np.allclose(b["target"] - a["target"], s) and b["fov"] == 34.0
    # Al pasar a una toma que no sigue nada, deja de llevarla, sin un salto.
    e = _plano(5.0, (5.0, "saco"), (5.5, "saco-lejos"))
    va = D33.mover_camaras(antes, e, [e], [n - 1] * n, taus, ap, T, l)
    lleva = np.array([b["pos"][2] - a["pos"][2] for a, b in zip(antes, va)])
    assert lleva[0] == pytest.approx(12.0) and np.all(np.diff(lleva) <= 1e-9) and np.allclose(lleva[15:], 0.0, atol=1e-6)


def test_la_toma_que_entra_corrida_solo_entra_la_primera_vez():
    """El trípode, en el vertical: entra en «llenar» y no en «lejos», que vuelve a la misma toma (Gabriel, 22 dic: «Prueba 2»)."""
    l, n = L.lugar("fogon"), 90
    T = PL.tomas(l, None, 9 / 16)
    ap = {"escena": "tripode-del-fogon", "X": [], "fases": {}, "fallas": [], "medidas": {}, "datos": {"junta": np.zeros((n, 3)).tolist()}}
    taus = np.arange(n) / 30
    llenar, lejos = _plano(0.0, (0.0, "tripode")), _plano(3.0, (3.0, "tripode"), (4.0, "fogon-lejos"))
    antes = _cams(T, "tripode", n)
    corre = lambda e, t: [float(np.linalg.norm(b["pos"] - a["pos"])) for a, b in zip(antes, D33.mover_camaras(antes, e, [llenar, lejos], list(range(n)), t, ap, T, l))]   # noqa: E731
    va = corre(llenar, taus)
    assert va[0] > 100.0 and np.all(np.diff(va) <= 1e-6) and np.allclose(va[60:], 0.0, atol=1e-6)
    assert np.allclose(corre(lejos, taus + 3.0), 0.0, atol=1e-6)


def test_la_camara_de_los_pilotos_no_pasa_por_aqui():
    from nudos.spec import cargar
    assert not set(PL.LUGAR) & {cargar(s).video.aplicacion.escena for s in U.LUGAR_DE}
