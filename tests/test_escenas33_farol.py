"""El farol del comedor (nudos/escenas33/farol.py): el ocho doble en el cordel de la cumbrera, el mosquetón que se engancha y el
farol que cuelga y se mece. Sin el motor: con el nudo ya apretado de su atado (`tests/datos/ocho-doble-apretado.npz`)."""
import math
from pathlib import Path

import numpy as np
import pytest

from nudos import lugares as L, planos as PL
from nudos.escenas33 import ESCENAS, farol as F, puesto as P

DATOS = Path(__file__).parent / "datos"


@pytest.fixture(scope="module")
def comedor():
    return L.lugar("comedor")


@pytest.fixture(scope="module")
def cordel(comedor):
    X = np.load(DATOS / "ocho-doble-apretado.npz")["X"].astype(float)
    p, lona = next(q for _, slug, q in comedor.nudos if slug == "ocho-doble"), comedor.lona["cumbrera"]
    C = next(c for c in comedor.cuerdas if c.nombre == "cumbrera").puntos
    return F.Cordel([X] * 31, p["gaza"], p["giro"], C, p["x"], lona["z"] + lona["r"] - 0.55)


@pytest.fixture(scope="module")
def farol(comedor, cordel):
    return F.armar([None] * 31, {f"paso {k}": (2 * k - 2, 2 * k) for k in range(1, 5)}, [], cordel,
                   comedor.objeto("mosqueton").datos, comedor.objeto("farol").datos,
                   float(comedor.objeto("taza-1").datos["en"][2]))


def test_esta_en_ESCENAS_con_las_fases_que_piden_sus_planos(farol):
    assert F.ESCENA in ESCENAS
    planos = list(PL.PLANOS[F.ESCENA]) + [p for r in PL.REEL[F.ESCENA] for p in r]
    for m in (m for p in planos for m in p.motor):
        assert PL.fase({"fases": farol.fases}, m.de) is not None, m.de
    a = [farol.fases[f] for f in ("paso 4", "enganchar", "apretar", "colgar")]
    assert a[0][1] == a[1][0] and a[1][1] + 1 == a[2][0] and a[2][1] == a[3][0] and a[3][1] == len(farol.X) - 1


def test_no_tiene_fallas_y_todo_queda_apoyado(farol):
    assert farol.fallas == []
    assert max(abs(v) for par in farol.medidas["juntas"].values() for v in par) < 0.02


def test_el_cordel_no_se_estira_y_baja_derecho_de_la_cumbrera(farol, cordel):
    for k in (0, farol.fases["apretar"][0], len(farol.X) - 1):
        paso = np.linalg.norm(np.diff(farol.X[k], axis=0), axis=1)
        assert len(farol.X[k]) == len(farol.X[0]) and paso.max() < F.H + 1e-6 and paso.mean() > F.H - 0.002
    X = farol.X[-1]
    baja = X[(X[:, 2] > cordel.z0 + F.ENDEREZA + 1.0) & (X[:, 2] < cordel.pivote[2] - 3.0)]
    recta = np.linalg.norm(baja[-1] - baja[0])
    assert P.largo(baja) == pytest.approx(recta, abs=0.02) and abs(baja[0, 1] - baja[-1, 1]) < 5.0
    assert np.linalg.norm(X[0] - cordel.pivote) < 5.0                       # la otra punta, en la cumbrera


def test_al_colgar_la_gaza_no_cambia_de_tamano(farol):
    c0, c1 = farol.fases["colgar"]
    X = np.asarray(farol.X[c0:c1 + 1:15])
    gaza = np.flatnonzero(X[0][:, 2] < 175.0)[::12]
    D = np.linalg.norm(X[:, gaza, None] - X[:, None, gaza], axis=-1)
    assert np.abs(D - D[0]).max() < 0.15


def test_el_farol_sale_de_la_mesa_y_queda_colgado_quieto_con_el_asa_sobre_la_barra(farol, comedor):
    M, d = farol.movimientos["farol"], comedor.objeto("farol").datos
    pie = np.array([*d["asa"][:2], d["pie"]])
    mesa = float(comedor.objeto("taza-1").datos["en"][2])
    assert P.en_el_mundo(M[0], pie[None])[0, 2] == pytest.approx(mesa)
    assert np.abs(M[-1][:3, :3] - np.eye(3)).max() < 1e-6
    # En el lugar, el alambre del asa está debajo de la barra del mosquetón: colgado, se apoya encima.
    assert M[-1][:3, 3] == pytest.approx([0.0, 0.0, 2 * (L.MOSQ_R + L.FAROL_ALAMBRE)], abs=0.25)
    assert np.abs(farol.movimientos["mosqueton"][-1] - np.eye(4)).max() < 0.25          # en lo más bajo de la gaza de este atado


def test_el_vaiven_empieza_donde_lo_suelta_la_mano_tarda_lo_de_un_pendulo_y_se_acaba():
    A, B = F.mecer(100.0)
    assert A[0] * 100.0 == pytest.approx(F.SUELTA) and np.abs(B[0]).max() < 1e-9
    assert np.abs(A[-60:]).max() < 1e-3 and np.abs(A[1] - A[0]).max() < 1e-3
    cruza = np.flatnonzero(np.diff(np.sign(A[:300, 0])))
    medio = (cruza[2] - cruza[0]) / P.FPS
    assert medio == pytest.approx(2 * math.pi * math.sqrt((100.0 + F.CENTRO) / F.G), rel=0.12)


def test_gira_lleva_la_vertical_hacia_donde_se_corre():
    M = F.gira((0.02, -0.01), (3.0, 4.0, 200.0))
    q = P.en_el_mundo(M, np.array([[3.0, 4.0, 100.0], [3.0, 4.0, 200.0]]))
    assert q[1] == pytest.approx([3.0, 4.0, 200.0]) and q[0, :2] - [3.0, 4.0] == pytest.approx([2.0, -1.0], abs=0.01)


FORMATOS = [(16 / 9, None), (9 / 16, (0.05, 0.22, 0.95, 0.62))]


def _en_el_cuadro(lugar, toma: str, Q, asp: float, area) -> np.ndarray:
    """Dónde cae cada punto en una toma: de 0 a 1, de izquierda a derecha y de arriba a abajo."""
    from nudos.lado import proyectar
    return proyectar(PL.tomas(lugar, None, asp, area)[toma], np.asarray(Q, float), (1.0, 1.0))


@pytest.mark.parametrize("asp, area", FORMATOS)
@pytest.mark.parametrize("toma, fase", [("farol", "paso 4"), ("farol-cerca", "apretar")])
def test_mientras_la_voz_nombra_el_nudo_se_ve_entero(farol, cordel, comedor, toma, fase, asp, area):
    """El porqué nombra el firme, el chicote y la gaza: del mosquetón al chicote, dentro de sus tomas, en los dos formatos. Las
    tomas de `planos.py` ya miran el nudo del atado: la escena no las corre."""
    assert "sigue" not in farol.datos
    X = farol.X[farol.fases[fase][1]]
    q = _en_el_cuadro(comedor, toma, X[X[:, 2] < cordel.z0 + 1.0], asp, area)
    assert 0.025 < q.min() and q.max() < 0.975


def test_de_lejos_en_el_vertical_el_arbol_no_tapa_la_mesa(comedor, farol):
    """El árbol C queda fuera del cuadro; la mesa y el farol, adentro (Gabriel, 24 dic)."""
    asp, area = FORMATOS[1]
    d = comedor.objeto("arbol-c").datos
    a, z = (x.ravel() for x in np.meshgrid(np.linspace(0.0, 2 * math.pi, 25), np.linspace(0.0, 230.0, 47)))
    tronco = np.column_stack([d["en"][0] + d["r"] * np.cos(a), d["en"][1] + d["r"] * np.sin(a), z])
    q = _en_el_cuadro(comedor, "comedor-mesa", tronco, asp, area)
    assert not ((q > 0) & (q < 1)).all(axis=1).any()
    q = _en_el_cuadro(comedor, "comedor-mesa", [farol.datos["farol"]["asa"], [0.0, 0.0, 78.0]], asp, area)
    assert ((q > 0.05) & (q < 0.95)).all()


@pytest.fixture(scope="module")
def lona(comedor):
    """Los triángulos del toldo puesto del lugar."""
    from nudos.utileria import toldo
    z = comedor.lona
    X, caras, _ = toldo(z["esquinas"], z["lado"], z["n"], z["cumbrera"], z["ancho"])
    F = np.asarray(caras)
    return X[np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])]


def _tapados(ojo, Q, T) -> np.ndarray:
    """Cuáles de los puntos Q quedan detrás de los triángulos T, vistos desde `ojo`."""
    a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    w, out = ojo - a, []
    g = np.cross(w, e1)
    for d in np.asarray(Q, float) - ojo:
        h = np.cross(d, e2)
        det = (e1 * h).sum(1)
        det = np.where(np.abs(det) < 1e-12, np.nan, det)
        u, v, t = (w * h).sum(1) / det, (g @ d) / det, (e2 * g).sum(1) / det
        out.append(((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < 1)).any())
    return np.array(out)


@pytest.mark.parametrize("asp, area", FORMATOS)
def test_el_toldo_no_tapa_el_nudo_ni_el_farol(farol, comedor, lona, asp, area):
    """Los tapaba al colgarlo y de lejos: la previa en líneas no dibuja el toldo (24 dic). También mientras la cámara se aleja."""
    X = farol.X[-1]
    X = X[np.isfinite(X).all(axis=1)]
    asa = np.asarray(farol.datos["farol"]["asa"], float)
    Q = np.vstack([X[(X[:, 2] > 144.0) & (X[:, 2] < 172.0)][::20], asa - np.outer(np.linspace(4.0, 34.0, 6), [0.0, 0.0, 1.0])])
    t = PL.tomas(comedor, None, asp, area)
    de, a = (np.asarray(t[n]["pos"], float) for n in ("farol", "comedor-mesa"))
    ojos = [np.asarray(t["mesa-farol"]["pos"], float), a, *([de + (a - de) * s for s in np.linspace(0.0, 1.0, 7)] if area is None else [])]
    for ojo in ojos:
        assert not _tapados(ojo, Q, lona).any(), ojo.round()
