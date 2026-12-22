"""La tierra de «En la práctica» (nudos/escenas.py y render/blender/utileria.py) y sus muestras. Sin Blender: con un bpy de
mentira, y haciendo en 32 bits las cuentas de la tarjeta."""
import math
from types import SimpleNamespace
from unittest.mock import MagicMock

import numpy as np
import pytest

from nudos import armado as A, aspecto, cache, escenas as E, planos as PL, utileria as U, video as V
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


def _lugar(clave: str):
    """El lugar de unas tomas de planos.py: el de la utilería (los pilotos) o uno de los de T19 (nudos/lugares.py)."""
    if clave in U.LUGARES:
        return U.lugar(clave)
    from nudos import lugares
    return lugares.lugar(clave)


@pytest.fixture(scope="module")
def suelos():
    """El suelo de cada lugar, con un relieve de mentira. Los de T19 traen sus tablas de nudos/escenas.py en el lote, y
    render/blender/lugares.py las pone antes de armarlos (`escenas_del_lote`): aquí también."""
    from nudos import lugares
    from nudos import pasto as P
    r = np.random.default_rng(1).uniform(0, 1, (64, 64)).astype(np.float32)
    out = {}
    with pytest.MonkeyPatch.context() as mp:
        for clave in PL.TOMAS:
            l = _lugar(clave)
            for modulo, tablas in lugares.escenas_de(l).items():
                for tabla, valor in tablas.items():
                    mp.setitem(getattr({"formas": E, "donde": P}[modulo], tabla), clave, valor)
            out[clave] = E.suelo(clave, [o.para_blender() for o in l.objetos], r)
            out[clave]["finos"] = E.FINOS[clave]
    return out


def _en_planta(d):
    """El suelo visto desde arriba, hasta donde puede estar una cámara y 900 d más."""
    V_ = d["V"] * [1.0, 1.0, 0.0]
    return V_, d["F"][(np.hypot(*V_[d["F"][:, 0], :2].T) < 2700.0)]


# --------------------------------------------------------------------------
# La forma
# --------------------------------------------------------------------------
@pytest.mark.parametrize("clave", sorted(PL.TOMAS))
def test_el_suelo_no_tiene_huecos_ni_se_encima(suelos, clave):
    """Mirando arriba, cada lado de adentro en dos caras, al revés en cada una (sin costuras por donde se vea el cielo), y la
    foto del detalle en su lugar."""
    d = suelos[clave]
    Vt, F = d["V"], d["F"]
    P = Vt[F][..., :2]
    a, b = P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]
    assert (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).min() > 0
    lados = np.vstack([np.column_stack([F[:, k], F[:, (k + 1) % 4]]) for k in range(4)])
    n = len(Vt)
    ida, vuelta = lados[:, 0].astype(np.int64) * n + lados[:, 1], lados[:, 1].astype(np.int64) * n + lados[:, 0]
    assert len(np.unique(ida)) == len(ida)
    # Los que no tienen del otro lado a nadie son los del borde de afuera, que tapa el fondo.
    solos = lados[~np.isin(ida, vuelta)]
    r = np.hypot(*Vt[solos.ravel(), :2].T) - E.atras(clave, *Vt[solos.ravel(), :2].T)
    assert r.min() >= E.JUNTA - 1e-6 and E.JUNTA_ATRAS > 25.0
    assert np.array_equal(d["uv"], Vt[:, :2] / 250.0)
    assert len(Vt) < 450_000


@pytest.mark.parametrize("clave", sorted(PL.TOMAS))
def test_los_pedazos_chicos_llegan_hasta_donde_se_ve_de_cerca(suelos, clave):
    x = np.unique(suelos[clave]["V"][:, 0])
    assert np.diff(x[np.abs(x) <= 340.0]).max() < 4.0 and np.diff(x[np.abs(x) <= 750.0]).max() <= 10.0 + 1e-6
    assert np.diff(x).max() <= 25.0 + 1e-6
    fx, _, paso = suelos[clave]["finos"]
    assert np.diff(x[(x >= fx[0]) & (x <= fx[1])]).max() <= paso + 1e-3


def test_la_tierra_se_arma_con_el_suelo_y_el_fondo(ut, monkeypatch):
    hechas, objetos = [], {}
    monkeypatch.setattr(ut, "malla", lambda nombre, *a, **k: hechas.append((nombre, *a)) or MagicMock())
    monkeypatch.setattr(ut, "objeto", lambda nombre, m, mats=(): objetos.setdefault(nombre, SimpleNamespace(mats=mats)))
    monkeypatch.setattr(ut, "principled", lambda n: (MagicMock(), MagicMock(), MagicMock()))
    for n, f in (("irradiancia", lambda i: np.ones(3)), ("textura", MagicMock()), ("media_lineal", lambda i: np.ones(3)),
                 ("calibrar", lambda *a: np.ones(3) * 0.5), ("coords", lambda *a: (MagicMock(), MagicMock())), ("cielo", MagicMock()),
                 ("suave", MagicMock()), ("ruido_n", MagicMock()), ("vector", MagicMock()), ("salida_de", MagicMock()),
                 ("rojo", MagicMock()), ("normales", MagicMock()), ("relieve", MagicMock()), ("mezclar", MagicMock()), ("atributo", MagicMock()),
                 ("multiplicar", MagicMock()), ("doble", MagicMock()), ("foto_del_suelo", lambda *a: (MagicMock(), MagicMock())),
                 ("escribir", MagicMock()), ("alto_del_suelo", lambda: np.full((8, 8), 0.5, np.float32))):
        monkeypatch.setattr(ut, n, f)
    l = U.lugar("comedor")
    lugar = {"clave": "comedor", "sol": (1.0, 0.0), "objetos": [o.para_blender() for o in l.objetos]}
    ob = ut.tierra(MagicMock(), {}, lugar, "x")
    assert [h[0] for h in hechas] == ["tierra", "fondo"] and ob is objetos["tierra"]
    d = E.suelo("comedor", lugar["objetos"], np.full((8, 8), 0.5, np.float32))
    assert np.array_equal(hechas[0][1], d["V"]) and np.array_equal(hechas[0][2], d["F"])
    assert np.array_equal(hechas[1][1], E.fondo("comedor")[0])
    # Ni el suelo ni el fondo dan sombra, y el fondo tampoco luz: la luz sigue siendo la del cielo.
    assert ob.visible_shadow is False
    assert not any(getattr(objetos["fondo"], k) for k in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission"))
    assert objetos["tierra"].mats == objetos["fondo"].mats
    # Lo que crece toma la misma calibración.
    assert ut.S.mat["factor del suelo"] == (2.0, 2.0, 2.0)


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


def _caras(Vt, F):
    """Las caras de la tierra en planta, con su caja: se arman una vez por suelo y no en cada punto de la pantalla."""
    Q = Vt[F][..., :2]
    return Q, Q.min(1), Q.max(1)


def corrimiento(caras, pos, mira, fov, px):
    """Cuánto se corre en la pantalla, por las cuentas en 32 bits, el punto de la tierra que se ve en `px`: los vértices de su
    triángulo llevados a la pantalla, el recorte contra el plano cercano y la interpolación con perspectiva."""
    M, P = _vista(pos, mira, fov)
    p = _en_la_tierra(M, P, px)
    if p is None or np.linalg.norm(p - np.asarray(pos)[:2]) > 900.0:
        return None
    Q, menor, mayor = caras
    i = np.flatnonzero((menor <= p).all(1) & (p <= mayor).all(1))[0]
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


def salto(caras, camaras, fov=34.0) -> float:
    """Lo que salta de un cuadro a otro la foto en un plano de diez cuadros (px de la previa): el peor punto de la pantalla."""
    (p0, m0), (p1, m1) = camaras
    u = np.linspace(0, 1, 10)[:, None]
    P, M = np.array(p0) + u * (np.array(p1) - p0), np.array(m0) + u * (np.array(m1) - m0)
    peor = 0.0
    for px in PIXELES:
        d = [corrimiento(caras, p, m, fov, px) for p, m in zip(P, M)]
        if any(x is None for x in d):
            continue
        peor = max(peor, float(np.linalg.norm(np.std(d, axis=0))))
    return peor


def un_cuadrado():
    L = 400000.0
    return np.array([(-L, -L, 0.0), (L, -L, 0.0), (L, L, 0.0), (-L, L, 0.0)]), np.array([(0, 1, 2, 3)])


@pytest.mark.parametrize("camaras", [POR_QUE, PATA])
def test_la_foto_no_salta(suelos, camaras):
    """Con los vértices a 400 000 d saltaba de 0,1 a 0,5 px entre dos cuadros (medido en la previa); con los del tazón, menos de
    TOPE."""
    assert salto(_caras(*un_cuadrado()), camaras) > 0.1
    assert salto(_caras(*_en_planta(suelos["cocina"])), camaras) < TOPE


@pytest.mark.parametrize("clave", sorted(PL.TOMAS))
@pytest.mark.parametrize("asp", [16 / 9, 9 / 16])
def test_no_salta_en_ninguna_toma(suelos, clave, asp):
    """En todas las tomas de «En la práctica», del video y del reel, con la cámara moviéndose como en un plano casi quieto. Una
    escena nueva con la cámara en otro lugar pasa por aquí."""
    caras = _caras(*_en_planta(suelos[clave]))
    for nombre, c in PL.tomas(_lugar(clave), None, asp, None).items():
        p, m = np.asarray(c["pos"]), np.asarray(c["target"])
        lado = np.cross(m - p, [0.0, 0.0, 1.0])
        lado *= 0.01 * np.linalg.norm(m - p) / np.linalg.norm(lado)
        assert salto(caras, [(p, m), (p + lado, m)], c["fov"]) < TOPE, nombre


# --------------------------------------------------------------------------
# Las muestras, y qué cuadros se dibujan otra vez
# --------------------------------------------------------------------------
def _mo(formato):
    return SimpleNamespace(formato=formato, practica={"huella": "h"})


def test_la_practica_va_a_64_en_las_previas_y_a_32_en_lo_que_se_publica(monkeypatch):
    """Gabriel, 1 dic: las previas de «En la práctica», a 64; el 4K y el reel, a las del motor del video. (En los 33, el 4K y
    el reel van a 24, con AJUSTES_PRACTICA: test_armado.)"""
    assert aspecto.motor_y_muestras(aspecto.MOTOR_VIDEO)[1] == 32
    assert {f: A._muestras_practica(f) for f in V.FORMATOS} == {"horizontal": 32, "vertical": 32, "previa": 64, "previa-vertical": 64}
    antes = {f: A._base_practica(_mo(f), "as-de-guia") for f in V.FORMATOS}
    assert len(set(antes.values())) == len(antes)
    # Las del formato son de los demás capítulos: no están en la huella de estos cuadros.
    for f in V.FORMATOS:
        monkeypatch.setitem(V.FORMATOS, f, {**V.FORMATOS[f], "muestras": 3})
    assert {f: A._base_practica(_mo(f), "as-de-guia") for f in V.FORMATOS} == antes
    # Las suyas, sí: un cuadro de la previa dibujado a 32 no se confunde con uno a 64, y el 4K no se entera.
    monkeypatch.setattr(A, "MUESTRAS_PREVIA", 32)
    ahora = {f: A._base_practica(_mo(f), "as-de-guia") for f in V.FORMATOS}
    assert {f for f in V.FORMATOS if ahora[f] != antes[f]} == {"previa", "previa-vertical"}
    monkeypatch.setattr(aspecto, "MOTOR_VIDEO", "BLENDER_EEVEE:16")
    assert {f for f in V.FORMATOS if A._base_practica(_mo(f), "as-de-guia") != ahora[f]} == {"horizontal", "vertical"}


def test_los_demas_capitulos_siguen_con_las_suyas():
    """En las previas, a 16, y en el 4K, a las del motor. Y nada de lo de «En la práctica» está en la huella de sus cuadros ni
    en la del motor: cambiar las escenas no dibuja ningún otro capítulo ni ata nada."""
    assert {f: V.FORMATOS[f]["muestras"] for f in V.FORMATOS} == {"horizontal": None, "vertical": None, "previa": 16, "previa-vertical": 16}
    escenas = {"render/blender/utileria.py", "nudos/escenas.py"}
    assert escenas <= set(A.CODIGO_PRACTICA)
    for lista in (V.CODIGO_RENDER, V.CODIGO_FALLAS, V.CODIGO_PRACTICA, V.CODIGO_TOLDO):
        assert not (escenas | {"nudos/armado.py", "nudos/recursos.py"}) & set(lista)
    for modulo_ in ("nudos.animar", "nudos.construir", "nudos.girado"):
        assert not {"nudos.escenas", "nudos.recursos", "nudos.armado"} & set(cache.cierre(modulo_))
