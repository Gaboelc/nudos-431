"""El video y el reel de cada nudo se montan enteros, con las voces estimadas y sin Blender ni el motor: lo que falle aquí
fallaría el día del 4K. El refuerzo de cabo termina en el paso 6, y su montaje buscaba la pose del 7 (`KeyError: 7`, 23 dic)."""
import json

import numpy as np
import pytest

from nudos import guion as G
from nudos import montaje as M
from nudos import video as V

from conftest import modelados

SIN_ATADO = {"cabeza-de-turco"}     # espera a T8
CADA = 10                           # de los cuadros del motor, uno de cada tantos: lo que tarda es cuántos son


@pytest.fixture(autouse=True)
def _poses_una_vez(monkeypatch):
    """Las poses de cada nudo, armadas una sola vez: entre el video y el reel se piden seis, y en el refuerzo de cabo
    cada una tarda unos 16 s."""
    from nudos import animar
    armar, hechas = animar.poses_atado, {}

    def poses_atado(modelo):
        if id(modelo) not in hechas:
            hechas[id(modelo)] = armar(modelo)
        return list(hechas[id(modelo)])
    monkeypatch.setattr(animar, "poses_atado", poses_atado)


def _tramos_atados(slug: str) -> list:
    """Los tramos que guardó `video.atar`, con uno de cada CADA cuadros y el último."""
    d = V.carpeta_cuadros(slug)
    if not (d / "atado.json").exists() or not (d / "atado.npz").exists():
        pytest.skip(f"no hay atado guardado de {slug} en {d}")
    out = []
    with np.load(d / "atado.npz") as z:
        for k, t in enumerate(json.loads((d / "atado.json").read_text(encoding="utf-8"))["tramos"]):
            ks = sorted({*range(0, t["cuadros"], CADA), t["cuadros"] - 1})
            vis = z[f"t{k}v"] if t.get("visible") else None
            fases = {f: (a // CADA, min(b // CADA, len(ks) - 1)) for f, (a, b) in t["fases"].items()}
            out.append(V.Tramo(t["n"], t["modo"], [z[f"t{k}c{i}"].astype(float) for i in ks], fases, [], {},
                               None if vis is None else [vis[i].tolist() if vis.ndim == 1 else vis[i] for i in ks]))
    return out


def _montajes(modelo, tramos) -> list:
    partes, reel = G.partes(modelo.spec), G.reel(modelo.spec, por_que=True)
    return [M.montar(modelo, tramos, "horizontal", M.voces_estimadas(partes), partes),
            M.montar_reel(modelo, tramos, "vertical", M.voces_estimadas(reel))]


@pytest.mark.parametrize("slug", [s for s in modelados() if s not in SIN_ATADO])
def test_el_video_y_el_reel_de_cada_nudo_atado_se_montan(slug, modelos):
    modelo = modelos[slug]
    tramos = _tramos_atados(slug)
    pasos = [p.n for p in G.pasos_del_video(modelo.spec)]
    # El atado llega hasta el último paso que cuenta la voz, y no más allá.
    assert max(t.n for t in tramos if t.modo != "apretar") == pasos[-1]
    for mo in _montajes(modelo, tramos):
        assert [(t["n"], t["total"]) for t in mo.tarjetas if t["tipo"] == "paso"] == [(n, len(pasos)) for n in pasos]
        assert [d.clave for d in mo.dichos if d.clave.startswith("paso-")] == [f"paso-{n}" for n in pasos]
        assert all(np.isfinite(c.camara["pos"]).all() for c in mo.cuadros[::60])


def test_solo_el_refuerzo_de_cabo_deja_un_paso_para_la_ficha(modelos):
    for slug in modelados():
        spec = modelos[slug].spec
        fuera = [p.hasta for p in spec.pasos if p not in G.pasos_del_video(spec)]
        assert fuera == (["cortar"] if slug == "refuerzo-de-cabo" else []), slug


def test_el_video_del_refuerzo_de_cabo_termina_en_el_paso_6(modelos):
    """Ni la voz ni la tarjeta del 7 («Corta las puntas»), las demás dicen «de 6», y el nudo terminado es la pose del 6
    (Gabriel, 9 dic: «Sí, en el 6»). Con las poses de la especificación, sin nada guardado."""
    from nudos.animar import poses_atado
    modelo = modelos["refuerzo-de-cabo"]
    PP = poses_atado(modelo)
    tramos = [V.Tramo(B.n, "mano", [A.puntos, A.puntos, B.puntos], {}, [], {}, [A.visible, A.visible, B.visible])
              for A, B in zip(PP[:-1], PP[1:])]
    for partes in (G.partes(modelo.spec), G.reel(modelo.spec)):
        assert [p.tarjeta["total"] for p in partes if p.capitulo == "pasos"] == [6] * 6
        assert not any("al ras" in p.voz or "Corta las" in p.voz for p in partes)
    for mo in _montajes(modelo, tramos):
        assert [(t["n"], t["total"]) for t in mo.tarjetas if t["tipo"] == "paso"] == [(n, 6) for n in range(1, 7)]
        assert np.allclose(mo.cuadros[-1].X, PP[-1].puntos)


def test_un_paso_se_acerca_solo_en_parte(modelos, monkeypatch):
    # Gabriel, 23 dic («Más cerca»): donde la toma entera dejaba la punta fuera, el paso empieza o termina a medio camino entre la
    # de antes y la de cerca. Solo cambia ese paso, y solo en el formato que se nombra.
    for clave in V.ENCUADRE_PARTE:
        assert clave[:2] in V.ENCUADRE_CERCA, clave
    m = modelos["tensor"]
    sim = V.simulacion(m, _tramos_atados("tensor"))[0]
    lejos = lambda c: float(np.linalg.norm(np.subtract(c["pos"], c["target"])))

    def tomas(cerca, parte, formato):
        monkeypatch.setattr(V, "ENCUADRE_CERCA", cerca)
        monkeypatch.setattr(V, "ENCUADRE_PARTE", parte)
        return {n: tuple(map(lejos, c)) for n, c in V.tomas(m, sim, formato)[0].items()}

    cerca, parte = V.ENCUADRE_CERCA, {("tensor", 5): (0.0, 0.5), ("tensor", 5, "vertical"): (0.0, 0.0)}
    for formato, u in (("horizontal", 0.5), ("vertical", 0.0)):
        antes = tomas(cerca - {("tensor", 5)}, {}, formato)
        entera, a_medias = tomas(cerca, {}, formato), tomas(cerca, parte, formato)
        assert entera[5][1] < 0.8 * antes[5][1]
        assert a_medias[5][0] == pytest.approx(antes[5][0])
        assert a_medias[5][1] == pytest.approx(antes[5][1]) if u == 0 else entera[5][1] < a_medias[5][1] < antes[5][1]
        assert {n: c for n, c in a_medias.items() if n != 5} == {n: c for n, c in entera.items() if n != 5}
