"""El anillo de la pañoleta (`nudos/escenas33/panoleta.py`): la cabeza de turco ya hecha, que sube por las dos puntas."""
import json

import numpy as np
import pytest

from nudos import lugares as L, planos as PL
from nudos.construir import construir
from nudos.escenas33 import ESCENAS, aplicacion, dibujo as DI, panoleta as N, previa as EP
from nudos.spec import cargar


@pytest.fixture(scope="module")
def modelo():
    return construir(cargar("cabeza-de-turco"))


@pytest.fixture(scope="module")
def escena(modelo):
    return aplicacion(modelo.spec, modelo, None, lambda *a: None)          # sin ningún atado


def test_el_anillo_es_el_de_la_ficha_con_su_cordon_de_4_mm(modelo, escena):
    m = escena.datos["panoleta"]["medidas"]
    assert 2 * m["hueco"] * 0.8 == pytest.approx(2.8, abs=0.05)            # cm: lo que aprobó Gabriel
    X, P = np.asarray(escena.X[0]), np.asarray(modelo.pasos[-1].puntos)
    assert np.linalg.norm(np.diff(X, axis=0), axis=1).sum() == pytest.approx(N.ESCALA * np.linalg.norm(np.diff(P, axis=0), axis=1).sum())
    assert escena.datos["grosores"] == {"X": N.ESCALA} and escena.h == pytest.approx(N.ESCALA * modelo.pasos[-1].h)
    # Girado, no en espejo: el volumen con signo de cuatro puntos no cambia de lado.
    i = np.linspace(0, len(P) - 1, 7).astype(int)
    for a, b, c, d in (i[:4], i[2:6], i[3:]):
        assert np.sign(np.linalg.det(np.diff(X[[a, b, c, d]], axis=0))) == np.sign(np.linalg.det(np.diff(P[[a, b, c, d]], axis=0)))


def test_sube_de_un_tiron_y_ahi_se_queda(escena):
    z = np.array([np.asarray(x)[:, 2].mean() for x in escena.X])
    a, b = escena.fases["subir"]
    assert np.diff(z).min() >= 0 and z[-1] - z[0] == pytest.approx(N.ARRIBA - N.ABAJO)
    assert np.ptp(z[:a + 1]) == 0 and np.ptp(z[b:]) < 1e-9
    v = np.diff(z)
    assert abs(np.diff(v)).max() < 0.02                                    # arranca y llega despacio
    centro = np.asarray(escena.X[-1]).mean(axis=0)
    foco = np.asarray(L.lugar("tienda").focos["cabeza-de-turco"])
    assert np.linalg.norm(centro - foco) < 1.6                             # el foco del nudo en la tienda, apartado del palo
    for x in escena.X[::20]:
        assert np.asarray(x) - np.asarray(x).mean(axis=0) == pytest.approx(np.asarray(escena.X[0]) - np.asarray(escena.X[0]).mean(axis=0))


def test_la_tela_no_se_mete_en_nada(escena):
    T, d = N.tela_de(escena), escena.datos["panoleta"]
    assert not escena.fallas and escena.medidas["aire"] >= 0 and escena.medidas["al_palo"] >= 0.1
    Q = N.gancho(d["eje"], d["palo"])
    for k in (0, 60, 80, len(escena.X) - 1):
        V = T.V(k)
        assert np.isfinite(V).all() and V.reshape(-1, 3)[T.F].shape == (len(T.F), 3, 3)
        assert V[..., 0].min() > d["palo"]["a"][0] + d["palo"]["r"]
        abajo = V[..., 2] < N.GANCHO_ALTO - N.ALAMBRE                      # cada mitad, de su lado
        assert (V[..., 1] * T.lado[:, None])[abajo].min() > 0
        alambre = np.vstack([a + (b - a) * np.linspace(0, 1, 9)[:, None] for a, b in zip(Q[:-1], Q[1:])])
        assert min(np.linalg.norm(V.reshape(-1, 3) - q, axis=1).min() for q in alambre) > N.ALAMBRE
        assert np.linalg.norm(V[:, 0] - V[:, -1], axis=1).max() < 1.05 * N.ORILLA                # la vuelta se cierra


def test_el_anillo_aprieta_la_tela_donde_esta_y_se_abre_donde_paso(escena):
    T, hueco = N.tela_de(escena), escena.datos["panoleta"]["medidas"]["hueco"]

    def ancho(k, z):
        V = T.V(k)
        i = np.flatnonzero(np.abs(T.z - z) < 0.3)
        return float(np.ptp(V[i][..., 1]))
    fin = len(escena.X) - 1
    assert ancho(0, N.ABAJO) == pytest.approx(2 * hueco, abs=0.25) and ancho(fin, N.ARRIBA) == pytest.approx(2 * hueco, abs=0.25)
    assert ancho(fin, N.ABAJO) > 1.3 * ancho(0, N.ABAJO) and ancho(0, N.ARRIBA) > 1.3 * ancho(fin, N.ARRIBA)
    # Ningún punto de la tela salta.
    V = np.stack([T.V(k) for k in range(*escena.fases["subir"])])
    assert np.linalg.norm(np.diff(V, axis=0), axis=-1).max() < 0.25


def test_si_la_tela_no_llena_el_hueco_el_anillo_queda_flojo(modelo, monkeypatch):
    p, palo = modelo.pasos[-1], L.lugar("tienda").objeto("palo-adelante").datos
    monkeypatch.setattr(N, "GRUESA", [(s, 0.6 * r) for s, r in N.GRUESA])
    assert any("flojo" in f for f in N.armar(p.puntos, p.h, palo).fallas)


def test_la_escena_tiene_las_fases_que_piden_sus_planos(escena):
    assert N.ESCENA in ESCENAS and EP.LINEAS[N.ESCENA]["lugar"] == PL.LUGAR[N.ESCENA] == "tienda"
    pide = {m.de for p in PL.PLANOS[N.ESCENA] for m in p.motor}
    assert pide <= set(escena.fases) and {f for f, _, _ in EP.LINEAS[N.ESCENA]["fases"]} == set(escena.fases)
    cuadros = [k for k, _ in EP.linea(escena, N.ESCENA)][::40]
    assert all(np.asarray(o["matriz"]).shape == (len(cuadros), 4, 4) for o in EP.objetos_previa(N.ESCENA, escena, cuadros))


def test_el_dibujo_pone_la_panoleta_y_quita_la_linterna(escena, tmp_path):
    l = DI.lugar_sin_su_nudo(N.ESCENA, "cabeza-de-turco")
    nombres = {o.nombre: o for o in l.objetos}
    assert "linterna" not in nombres and not any(n[0] == "presilla" for n in l.nudos)
    assert nombres["panoleta"].tipo in L.TIPOS and nombres["gancho-panoleta"].tipo in L.TIPOS
    assert {o.nombre for o in L.lugar("tienda").objetos} >= {"linterna"} and "panoleta" not in {o.nombre for o in L.lugar("tienda").objetos}
    json.dumps([o.datos for o in l.objetos if "panoleta" in o.nombre])
    fin = len(escena.X) - 1
    telas = DI.telas_de(escena, N.ESCENA, [0, 10, 70, fin], tmp_path)
    assert telas[0] == telas[1] and len({t["panoleta"] for t in telas}) == 3
    z = np.load(telas[2]["panoleta"])
    assert z["V"] == pytest.approx(N.tela_de(escena).V(70).reshape(-1, 3)) and len(z["uv"]) == len(z["V"]) and z["F"].max() < len(z["V"])
    # Lo que se ve es de la tela: la uv no sale del triángulo de la pañoleta.
    ancho, alto, _ = N.prenda()
    u, v = z["uv"].T
    assert (v >= 0).all() and (v <= alto * (1 - np.abs(u - ancho / 2) / (ancho / 2)) + 1e-9).all()


def test_blender_sabe_dibujar_la_panoleta():
    from pathlib import Path
    codigo = (Path(L.__file__).parents[1] / "render" / "blender" / "lugares.py").read_text(encoding="utf-8")
    assert '"panoleta-enrollada": panoleta_enrollada' in codigo and '"panoleta-enrollada": lambda o, tela' in codigo
    compile(codigo, "lugares.py", "exec")
