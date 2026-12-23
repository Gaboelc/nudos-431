"""La cuenta del relleno (nudos/luz_practica.py) y la medida de su prueba (nudos/prueba_luz.py), sin Blender; y, con él, desde dónde
se mueven los objetos (render/blender/luz_practica.py)."""
import json
import subprocess

import numpy as np
import pytest

from nudos import RAIZ, blender, luz_practica as L, prueba_luz as P


def foto():
    """Mitad a la sombra y mitad al sol, con hojas claras y oscuras en las dos."""
    im = np.full((80, 160), 0.006)
    im[:, 80:] = 0.12
    im[::4, ::4] *= 0.6
    return im


def test_el_relleno_abre_la_sombra_y_deja_el_sol():
    g = L.ganancia(foto(), 0.7)
    assert np.allclose(g[:, :70], 1.7, atol=0.01) and np.allclose(g[:, 90:], 1.0, atol=0.01)
    assert (L.ganancia(foto(), 0.0) == 1.0).all()


def test_el_relleno_guarda_el_contraste_de_las_hojas_y_no_deja_halo():
    im = foto()
    out = im * L.ganancia(im, 1.6)
    assert abs(out[40, 40] / out[41, 41] - 0.6) < 0.02
    assert out[41, 77] / out[41, 41] > 0.9 and abs(out[41, 82] / out[41, 141] - 1) < 0.1


def test_cerca_del_sol_no_hay_relleno():
    im = np.full((90, 180), 0.01)
    im[60, 30] = 500.0
    p = L.lejos_del_sol(im)
    assert p.shape == im.shape and p[60, 30] == 0 and p[62, 33] == 0 and p[60, 120] == 1
    assert p[60, 29] == 0 and 0 < p[60, 46] < 1


def test_media_en_el_borde():
    x = np.arange(20.0).reshape(4, 5)
    m = L.media(x, 1)
    assert m[0, 0] == x[:2, :2].mean() and m[2, 2] == x[1:4, 1:4].mean()


def test_la_medida():
    im = np.full((100, 100, 3), 200, np.uint8)
    im[:38] = 10
    q = P.medida(im)
    assert q["negro"] == 38.0 and q["contraste"] > 50 and q["piso"] == 10


def test_el_parpadeo_no_cuenta_el_movimiento_parejo():
    x = np.tile(np.arange(100.0) / 2, (40, 1))
    parejo = P.parpadeo([x + i for i in range(6)])
    salta = P.parpadeo([x + 3 * (i == 3) for i in range(6)])
    assert parejo == {"media": 0.0, "peor": 0.0, "todo": 0.0}
    assert salta["peor"] == 3.0 and salta["todo"] == 3.0


def test_los_siete_son_los_lugares_que_faltaban():
    from nudos import lugares
    assert set(P.SIETE) == set(lugares.LUGARES) - {"comedor", "asta"}
    for clave, (_, de_cerca) in P.SIETE.items():
        assert de_cerca in {t.nombre for t in lugares.lugar(clave).tomas[1:]}


# La taza en la mesa, armada con el `armar` de verdad y sin nada más: ni tierra, ni pasto, ni luz.
_LA_TAZA = """
import json, sys
sys.path.insert(0, sys.argv[-1])
import bpy, luz_practica as lp
U = lp.U
U.asp.mundo_campamento = lambda *_: None
for x in ("tierra", "matas", "cesped", "relleno", "plantas", "hojas"):
    setattr(U, x, lambda *_: None)
U.armar(bpy.context.scene, {"hdri": ""}, {"clave": "mesa", "recursos": "", "cuerdas": [],
        "objetos": [{"nombre": "taza-1", "tipo": "taza", "en": [44.0, -24.0, 93.75], "r": 5.0}]}, "")
bases = {ob.name: base for ob, base in U.S.objetos["taza-1"]}
bpy.context.view_layer.update()
print("BASES " + json.dumps({n: [[list(f) for f in b], [list(f) for f in bpy.data.objects[n].matrix_world]] for n, b in bases.items()}))
"""


def test_blender_mueve_el_asa_con_su_taza(tmp_path):
    """El asa se pone con `location`, y `utileria.armar` la guardaba sin moverla: al bajar la taza a la mesa, el asa quedaba en el
    suelo (la mesa del amarre diagonal, 23 dic)."""
    try:
        exe = blender.ejecutable()
    except blender.BlenderError as e:
        pytest.skip(str(e))
    guion = tmp_path / "taza.py"
    guion.write_text(_LA_TAZA, encoding="utf-8")
    r = subprocess.run([exe, "--background", "--factory-startup", "--python-exit-code", "1", "--python", str(guion), "--",
                        str(RAIZ / "render" / "blender")], capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    bases = json.loads(next(x for x in r.stdout.splitlines() if x.startswith("BASES "))[6:])
    assert set(bases) == {"taza-1", "taza-1-asa"}
    for guardada, de_verdad in bases.values():
        assert np.allclose(guardada, de_verdad, atol=1e-4)
    assert np.allclose(np.array(bases["taza-1-asa"][0])[:3, 3], [50.6, -24.0, 93.75 + 2.1 * 5.0 * 0.55], atol=1e-3)
