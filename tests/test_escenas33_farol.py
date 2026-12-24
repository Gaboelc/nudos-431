"""El farol del comedor (nudos/escenas33/farol.py): el ocho doble en el cordel de la cumbrera, el mosquetón que se engancha y el
farol que cuelga y se mece. Sin el motor: con el nudo ya apretado de su atado (`tests/datos/ocho-doble-apretado.npz`)."""
import math
from pathlib import Path

import numpy as np
import pytest

from nudos import lugares as L, planos as PL
from nudos.escenas33 import ESCENAS, farol as F, puesto as P

DATOS = Path(__file__).parent / "datos"
Z = np.array([0.0, 0.0, 1.0])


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
                   float(comedor.objeto("taza-1").datos["en"][2]), PL.tomas(comedor, None, 16 / 9))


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


def test_mientras_la_voz_nombra_el_nudo_se_ve_entero(farol, cordel):
    """El porqué nombra el firme, el chicote y la gaza: del mosquetón al chicote, dentro de «farol-cerca», en los dos formatos."""
    k = farol.fases["apretar"][1]
    pos, mira = np.split(farol.datos["sigue"]["farol-cerca"][k], 2)
    X = farol.X[k]
    X = X[(X[:, 2] < cordel.z0 + 1.0)]
    f = (mira - pos) / np.linalg.norm(mira - pos)
    der = np.cross(f, Z) / np.linalg.norm(np.cross(f, Z))
    q = X - pos
    alto = (q @ np.cross(der, f)) / (q @ f) / math.tan(math.radians(PL.FOV) / 2)
    assert -0.95 < alto.min() and alto.max() < 0.95
