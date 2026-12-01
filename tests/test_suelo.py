"""La tierra de «En la práctica» en pedazos (render/blender/utileria.py) y sus muestras. Sin Blender: con un bpy de mentira, y
haciendo en 32 bits las cuentas de la tarjeta."""
import math
from types import SimpleNamespace
from unittest.mock import MagicMock

import numpy as np
import pytest

from nudos import armado as A, aspecto, planos as PL, utileria as U, video as V
from test_armado import modulo

W, H = V.FORMATOS["previa"]["tam"]
# La cámara de la pata explicada en la previa del 30 de noviembre, donde Gabriel vio moverse el suelo: en el primero y en el
# último de diez cuadros seguidos.
POR_QUE = [((-121.7913, 60.5488, 22.3372), (-69.0, 47.0, 2.5)), ((-121.8125, 60.4659, 22.3372), (-69.0, 47.0, 2.5))]
PATA = [((-116.6165, 82.7634, 35.3452), (-69.0, 47.0, 2.0)), ((-115.8705, 82.5466, 35.0593), (-69.0, 47.0, 2.0))]
TOPE = 0.02              # px de la previa: lo más que puede saltar la foto de un cuadro a otro


@pytest.fixture
def ut(monkeypatch):
    return modulo("utileria", monkeypatch)


# --------------------------------------------------------------------------
# La forma
# --------------------------------------------------------------------------
def test_los_pedazos_son_el_mismo_plano(ut):
    """Chatos, mirando arriba, sin huecos ni encimarse, hasta el mismo horizonte; y la foto, en su lugar."""
    Vt, F, uv = ut.en_pedazos()
    L = 400000.0
    assert not Vt[:, 2].any() and np.abs(Vt).max() == L and {tuple(v) for v in Vt[:, :2]} >= {(-L, -L), (L, -L), (L, L), (-L, L)}
    P = Vt[F][..., :2]
    a, b = P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]
    area = 0.5 * (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])
    assert area.min() > 0 and math.isclose(area.sum(), (2 * L) ** 2, rel_tol=1e-12)
    # Cada lado de adentro, en dos pedazos, al revés en cada uno: sin costuras por donde se vea el cielo.
    lados = {}
    for f in F:
        for p, q in zip(f, np.roll(f, -1)):
            assert (p, q) not in lados
            lados[p, q] = 1
    solos = [(p, q) for p, q in lados if (q, p) not in lados]
    assert all(np.abs(Vt[p, k]) == L and Vt[p, k] == Vt[q, k] for p, q in solos for k in [int(Vt[p, 1] == Vt[q, 1])])
    assert np.array_equal(uv, Vt[:, :2] / 250.0)
    assert len(Vt) < 15000


def test_los_pedazos_chicos_llegan_hasta_donde_se_ve_de_cerca(ut):
    x = np.unique(ut.en_pedazos()[0][:, 0])
    cerca = x[np.abs(x) <= 1000.0]
    assert np.allclose(np.diff(cerca), 25.0) and cerca[0] == -1000.0 and cerca[-1] == 1000.0
    # De ahí en adelante crecen, y ninguno es más grande que lo que lo separa del centro.
    f = x[x >= 1000.0]
    assert np.all(np.diff(f) <= 0.61 * f[:-1]) and np.array_equal(x, -x[::-1])


def test_la_tierra_se_arma_con_los_pedazos(ut, monkeypatch):
    hechas = []
    monkeypatch.setattr(ut, "malla", lambda nombre, *a, **k: hechas.append((nombre, *a)) or MagicMock())
    monkeypatch.setattr(ut, "principled", lambda n: (MagicMock(), MagicMock(), MagicMock()))
    for n, f in (("irradiancia", lambda i: np.ones(3)), ("textura", MagicMock()), ("media_lineal", lambda i: np.ones(3)),
                 ("calibrar", lambda *a: np.ones(3)), ("coords", lambda *a: (MagicMock(), MagicMock())), ("brillo", MagicMock()),
                 ("suave", MagicMock()), ("ruido_n", MagicMock()), ("vector", MagicMock()), ("salida_de", MagicMock()),
                 ("rojo", MagicMock()), ("normales", MagicMock()), ("relieve", MagicMock()), ("mezclar", MagicMock()),
                 ("multiplicar", MagicMock()), ("doble", MagicMock())):
        monkeypatch.setattr(ut, n, f)
    ut.bpy.data.images = [SimpleNamespace(filepath="cielo.hdr", size=(2, 1))]
    ob = ut.tierra(MagicMock(), {}, (1.0, 0.0), "x")
    (nombre, Vt, F, uv), = hechas
    E = ut.en_pedazos()
    assert nombre == "tierra" and np.array_equal(Vt, E[0]) and np.array_equal(F, E[1]) and np.array_equal(uv, E[2])
    assert ob.visible_shadow is False


# --------------------------------------------------------------------------
# Las cuentas de la tarjeta, en 32 bits
# --------------------------------------------------------------------------
f32 = np.float32


def _vista(pos, mira, fov, near=1.0, far=150000.0):
    pos, mira = np.asarray(pos, float), np.asarray(mira, float)
    f = (mira - pos) / np.linalg.norm(mira - pos)
    der = np.cross(f, [0.0, 0.0, 1.0])
    der /= np.linalg.norm(der)
    R = np.array([der, np.cross(der, f), -f])
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = R, -R @ pos
    c = 1 / math.tan(math.radians(fov) / 2)
    P = np.array([[c * H / W, 0, 0, 0], [0, c, 0, 0], [0, 0, -(far + near) / (far - near), -2 * far * near / (far - near)], [0, 0, -1, 0]])
    return M, P


def _en_pantalla(M, P, p):
    q = P @ M @ np.array([p[0], p[1], 0.0, 1.0])
    return np.array([(q[0] / q[3] + 1) * W / 2, (1 - q[1] / q[3]) * H / 2])


def _en_la_tierra(M, P, px):
    """El punto exacto de la tierra que se ve en un píxel, o None si ahí no se ve."""
    r = np.linalg.inv(P) @ [2 * px[0] / W - 1, 1 - 2 * px[1] / H, 1.0, 1.0]
    d, o = M[:3, :3].T @ (r[:3] / r[3]), -M[:3, :3].T @ M[:3, 3]
    return None if d[2] >= 0 else (o - d * o[2] / d[2])[:2]


def corrimiento(Vt, F, pos, mira, fov, px):
    """Cuánto se corre en la pantalla, por las cuentas en 32 bits, el punto de la tierra que se ve en `px`: los vértices de su
    triángulo llevados a la pantalla, el recorte contra el plano cercano y la interpolación con perspectiva."""
    M, P = _vista(pos, mira, fov)
    p = _en_la_tierra(M, P, px)
    if p is None or np.linalg.norm(p - np.asarray(pos)[:2]) > 900.0:
        return None
    Q = Vt[F][..., :2]
    i = np.flatnonzero((Q.min(1) <= p).all(1) & (p <= Q.max(1)).all(1))[0]
    t = Q[i][[0, 1, 2]] if (Q[i][2] - Q[i][0])[1] * (p - Q[i][0])[0] >= (Q[i][2] - Q[i][0])[0] * (p - Q[i][0])[1] else Q[i][[0, 2, 3]]
    v = np.column_stack([t, np.zeros(3), np.ones(3)]).astype(f32)
    c = ((P.astype(f32) @ (M.astype(f32) @ v.T).astype(f32)).astype(f32)).T
    ps, at = [], []
    for k in range(3):
        a, b, da, db = c[k], c[(k + 1) % 3], f32(c[k][2] + c[k][3]), f32(c[(k + 1) % 3][2] + c[(k + 1) % 3][3])
        if da >= 0:
            ps.append(a), at.append(v[k, :2])
        if (da >= 0) != (db >= 0):
            u = f32(da / f32(da - db))
            ps.append((a + u * (b - a)).astype(f32)), at.append((v[k, :2] + u * (v[(k + 1) % 3, :2] - v[k, :2])).astype(f32))
    x, y = f32(2 * px[0] / W - 1), f32(1 - 2 * px[1] / H)
    mejor = None
    for k in range(1, len(ps) - 1):
        T = (ps[0], ps[k], ps[k + 1])
        n = [(f32(q[0] / q[3]), f32(q[1] / q[3])) for q in T]
        det = f32((n[1][0] - n[0][0]) * (n[2][1] - n[0][1]) - (n[2][0] - n[0][0]) * (n[1][1] - n[0][1]))
        if det == 0:
            continue
        l1 = f32(f32((x - n[0][0]) * (n[2][1] - n[0][1]) - (n[2][0] - n[0][0]) * (y - n[0][1])) / det)
        l2 = f32(f32((n[1][0] - n[0][0]) * (y - n[0][1]) - (x - n[0][0]) * (n[1][1] - n[0][1])) / det)
        l0 = f32(1 - l1 - l2)
        w = [f32(l / q[3]) for l, q in zip((l0, l1, l2), T)]
        s = sum(w, f32(0))
        g = sum((wi * a for wi, a in zip(w, (at[0], at[k], at[k + 1]))), np.zeros(2, f32)) / s
        if mejor is None or min(l0, l1, l2) > mejor[0]:
            mejor = (min(l0, l1, l2), g.astype(float))
    return _en_pantalla(M, P, mejor[1]) - np.asarray(px, float)


PIXELES = [(480, 500), (200, 420), (700, 350), (100, 250), (860, 500), (480, 300)]


def salto(Vt, F, camaras, fov=34.0) -> float:
    """Lo que salta de un cuadro a otro la foto en un plano de diez cuadros (px de la previa): el peor punto de la pantalla."""
    (p0, m0), (p1, m1) = camaras
    u = np.linspace(0, 1, 10)[:, None]
    P, M = np.array(p0) + u * (np.array(p1) - p0), np.array(m0) + u * (np.array(m1) - m0)
    peor = 0.0
    for px in PIXELES:
        d = [corrimiento(Vt, F, p, m, fov, px) for p, m in zip(P, M)]
        if any(x is None for x in d):
            continue
        peor = max(peor, float(np.linalg.norm(np.std(d, axis=0))))
    return peor


def un_cuadrado():
    L = 400000.0
    return np.array([(-L, -L, 0.0), (L, -L, 0.0), (L, L, 0.0), (-L, L, 0.0)]), np.array([(0, 1, 2, 3)])


@pytest.mark.parametrize("camaras", [POR_QUE, PATA])
def test_la_foto_no_salta(ut, camaras):
    """Con los vértices a 400 000 d saltaba de 0,1 a 0,5 px entre dos cuadros (medido en la previa); en pedazos, menos de TOPE."""
    Vt, F, _ = ut.en_pedazos()
    assert salto(*un_cuadrado(), camaras) > 0.1
    assert salto(Vt, F, camaras) < TOPE


@pytest.mark.parametrize("clave", sorted(PL.TOMAS))
@pytest.mark.parametrize("asp", [16 / 9, 9 / 16])
def test_no_salta_en_ninguna_toma(ut, clave, asp):
    """En todas las tomas de «En la práctica», del video y del reel, con la cámara moviéndose como en un plano casi quieto. Una
    escena nueva con la cámara en otro lugar pasa por aquí."""
    Vt, F, _ = ut.en_pedazos()
    for nombre, c in PL.tomas(U.lugar(clave), None, asp, None).items():
        p, m = np.asarray(c["pos"]), np.asarray(c["target"])
        lado = np.cross(m - p, [0.0, 0.0, 1.0])
        lado *= 0.01 * np.linalg.norm(m - p) / np.linalg.norm(lado)
        assert salto(Vt, F, [(p, m), (p + lado, m)], c["fov"]) < TOPE, nombre


# --------------------------------------------------------------------------
# Las muestras, y qué cuadros se dibujan otra vez
# --------------------------------------------------------------------------
def _mo(formato):
    return SimpleNamespace(formato=formato, practica={"huella": "h"})


def test_la_practica_va_con_las_muestras_del_4k_en_todos_los_formatos(monkeypatch):
    assert A._muestras_practica() == 32 == aspecto.motor_y_muestras(aspecto.MOTOR_VIDEO)[1]
    antes = {f: A._base_practica(_mo(f)) for f in V.FORMATOS}
    assert len(set(antes.values())) == len(antes)
    # Las del formato son de los demás capítulos: no están en la huella de estos cuadros.
    for f in V.FORMATOS:
        monkeypatch.setitem(V.FORMATOS, f, {**V.FORMATOS[f], "muestras": 3})
    assert {f: A._base_practica(_mo(f)) for f in V.FORMATOS} == antes
    # Las del motor del video, sí.
    monkeypatch.setattr(aspecto, "MOTOR_VIDEO", "BLENDER_EEVEE:64")
    assert A._muestras_practica() == 64 and all(A._base_practica(_mo(f)) != antes[f] for f in V.FORMATOS)


def test_los_demas_capitulos_siguen_con_las_suyas():
    """En las previas, a 16, y en el 4K, a las del motor; y la tierra no está en la huella de sus cuadros."""
    assert {f: V.FORMATOS[f]["muestras"] for f in V.FORMATOS} == {"horizontal": None, "vertical": None, "previa": 16, "previa-vertical": 16}
    assert "render/blender/utileria.py" in A.CODIGO_PRACTICA and "render/blender/utileria.py" not in V.CODIGO_RENDER
    for lista in (V.CODIGO_FALLAS, V.CODIGO_PRACTICA, V.CODIGO_TOLDO):
        assert "render/blender/utileria.py" not in lista and "nudos/armado.py" not in lista
