"""El firme de «En la práctica» del as de guía, en una sola curva (nudos/firme.py). La pieza es de mentira, corta y con
la forma de la del toldo: la cuerda cuelga en una bolsa entre el nodo 0, quieto en el aire, y la mano, y por adentro va
al tronco. Sin motor, sin Blender y sin lo guardado."""
import ast
import hashlib
import pickle
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import armado, cache, firme
from nudos import planos as PL
from nudos import utileria as U
from nudos import video as V
from nudos.fisica.calidad import medir
from nudos.spec import cargar

B = np.array([414.875, 0.0, 237.0])      # el árbol B
PASO, NODOS = 0.2, 620
FASES = {"colgar": [0, 12], "rodear el tronco": [12, 120], "paso 2": [120, 150], "tensar la cumbrera": [150, 270],
         "quitar el apoyo": [270, 290], "colocar el toldo": [290, 300]}
ULTIMO = 270                             # el último cuadro que cambia: desde el siguiente, la cumbrera es la del motor


def _suave(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _a_lo_largo(P, s):
    d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return np.column_stack([np.interp(s, d, P[:, j]) for j in range(3)])


def _cuerda(largo: float, x0: float, baja: float) -> np.ndarray:
    """La cuerda del motor: `largo` d cuelgan del nodo 0, en x0, a la mano, donde la cuerda ya baja `baja`°."""
    a = np.radians(baja)
    # Por adentro: en los 3 d antes de la mano dobla hasta quedar a nivel, sigue derecho y rodea el tronco.
    s = np.arange(0.0, 3.0, 0.02)
    sube = np.cumsum(np.column_stack([-np.cos(a * (1 - s / 3)), 0 * s, np.sin(a * (1 - s / 3))]) * 0.02, axis=0)
    mano = np.array([firme.BORDE, 0.0, 237.0 - sube[-1, 2]])
    recto = mano + sube[-1] + np.array([[0, 0, 0], [-21.0, 0, 0]])
    g = np.arange(0.0, 2 * np.pi, 0.02)
    vuelta = recto[-1] + np.column_stack([-10 * np.sin(g), 10 * (np.cos(g) - 1), 0 * g])
    dentro = np.vstack([mano, mano + sube, recto[1:], vuelta[1:]])
    # La bolsa: una curva que sale de la mano bajando y llega al nodo 0 subiendo, tan honda como para medir `largo`.
    t = np.linspace(0, 1, 400)[:, None]
    lo, hi = 0.0, 400.0
    for _ in range(60):
        h = (lo + hi) / 2
        P1, P2 = mano + 9.0 * np.array([np.cos(a), 0, -np.sin(a)]), np.array([x0 - 5.0, 0.0, 237.0 - h])
        bolsa = ((1 - t) ** 3 * mano + 3 * (1 - t) ** 2 * t * P1 + 3 * (1 - t) * t ** 2 * P2
                 + t ** 3 * np.array([x0, 0.0, 237.0]))
        lo, hi = (h, hi) if np.linalg.norm(np.diff(bolsa, axis=0), axis=1).sum() < largo else (lo, h)
    i = np.arange(NODOS) * PASO
    return np.where((i < largo)[:, None], _a_lo_largo(bolsa, largo - i), _a_lo_largo(dentro, i - largo))


def _pieza(tiembla: float = 0.0, mano: float = 0.0) -> dict:
    """La pieza, como la da `utileria.cargar_aplicacion`. Con `tiembla`, los nodos que cuelgan junto a la mano saltan
    esos d de un cuadro a otro, como los del motor al pasar por el borde del apoyo; con `mano`, la mano sube y baja
    esos d, 8 veces por segundo."""
    rng = np.random.default_rng(431)
    X = []
    for k in range(FASES["colocar el toldo"][1] + 1):
        u = _suave((k - 12) / 108)
        x0 = firme.BORDE + 65.0 + 9.5 * _suave((k - 150) / 75) + 0.3 * _suave((k - 200) / 90)
        x = _cuerda(100.0 - 25.0 * u, x0, 20.0 - 15.0 * u) + [0.0, 0.0, mano * np.sin(0.9 * k)]
        if tiembla and k <= ULTIMO:
            cerca = (x[:, 0] > firme.BORDE) & (x[:, 0] < firme.BORDE + 0.5)
            x[cerca, 2] += tiembla * rng.uniform(-1, 1, cerca.sum())
        X.append(x.astype(np.float32).astype(float))      # como se guarda y se lee
    q = np.linspace(0, 1, 165)[:, None] ** 1.3
    pos = [X[k][0] + q * (B - X[k][0]) - 0.1 * np.array([0, 0, 1.0]) * q * (1 - q) for k in range(ULTIMO + 1, len(X))]
    return {"X": X, "fases": FASES, "cuadros": len(X), "escena": "toldo", "prusiks": {"a": 300, "b": 130},
            "cuerdas": {"cumbrera": {"desde": ULTIMO + 1, "pos": np.asarray(pos, np.float32)},
                        "lado-poste": {"desde": 290, "pos": np.zeros((11, 4, 3), np.float32)}}}


@pytest.fixture(scope="module")
def ap():
    return _pieza()


@pytest.fixture(scope="module")
def curva(ap):
    return firme.en_una_curva(ap)


def _entra(x) -> int:
    """El primer nodo que ya pasó por la mano."""
    return int(np.flatnonzero(np.asarray(x)[:, 0] <= firme.BORDE)[0])


def _cumbrera(p, k) -> np.ndarray:
    c = p["cuerdas"]["cumbrera"]
    return np.asarray(c["pos"][k - c["desde"]], float)


def _firme(p, k) -> np.ndarray:
    """Todo el firme, de la mano al árbol B: lo que cuelga de la cuerda y la cumbrera que le sigue."""
    x = np.asarray(p["X"][k], float)
    return np.vstack([x[:_entra(x)][::-1], _cumbrera(p, k)[1:]])


def _largo(P) -> float:
    return float(np.linalg.norm(np.diff(np.asarray(P, float), axis=0), axis=1).sum())


def _giros(P) -> np.ndarray:
    """Lo que gira la cuerda en cada nodo, en grados."""
    d = np.diff(np.asarray(P, float), axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    return np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1)))


# --------------------------------------------------------------------------
# La curva
# --------------------------------------------------------------------------
def test_el_nudo_no_cambia(ap, curva):
    for k in range(ULTIMO + 1):
        e = _entra(ap["X"][k])
        assert np.array_equal(curva["X"][k][e:], ap["X"][k][e:]), k
        assert len(curva["X"][k]) == len(ap["X"][k])


def test_lo_que_el_motor_ya_mueve_entero_no_cambia(ap, curva):
    assert len(curva["X"]) == len(ap["X"])
    assert all(curva["X"][k] is ap["X"][k] for k in range(ULTIMO + 1, len(ap["X"])))
    c, d = ap["cuerdas"]["cumbrera"], curva["cuerdas"]["cumbrera"]
    assert np.array_equal(d["pos"][ULTIMO + 1 - d["desde"]:], c["pos"]) and d["pos"].dtype == c["pos"].dtype
    assert curva["cuerdas"]["lado-poste"] is ap["cuerdas"]["lado-poste"]
    # Y el último que cambia ya es el del motor, con su cumbrera: en el paso no se nota nada.
    assert np.abs(curva["X"][ULTIMO] - ap["X"][ULTIMO]).max() < 1e-9
    assert np.abs(_cumbrera(curva, ULTIMO) - _cumbrera(curva, ULTIMO + 1)).max() < 0.01


def test_el_firme_cuelga_en_una_sola_curva_de_la_mano_al_arbol(curva):
    for k in range(0, ULTIMO - firme.FIN, 5):
        P = _firme(curva, k)
        sube = np.diff(P[:, 2]) > 0
        assert not sube[0] and sube[-1] and np.count_nonzero(np.diff(sube.astype(int))) == 1, k
        assert (np.diff(P[:, 0]) > 0).all() and P[:, 2].min() > 30.0, k


def test_va_del_nodo_0_al_arbol_en_los_mismos_puntos(curva):
    assert curva["cuerdas"]["cumbrera"]["desde"] == 0
    for k in range(ULTIMO + 1):
        P = _cumbrera(curva, k)
        assert P.shape == (165, 3)
        assert np.abs(P[0] - curva["X"][k][0]).max() < 1e-4 and np.abs(P[-1] - B).max() < 1e-4


def test_la_cuerda_mide_lo_mismo(ap, curva):
    for k in range(0, ULTIMO + 1, 3):
        x = ap["X"][k]
        # Al final, mientras pasa a ser la del motor, un poquito menos.
        final = k >= ULTIMO - firme.FIN
        assert _largo(curva["X"][k]) == pytest.approx(_largo(x), abs=0.2 if final else 0.01), k
        d = np.linalg.norm(np.diff(curva["X"][k], axis=0), axis=1)
        assert PASO * (0.9 if final else 0.99) < d.min() and d.max() < PASO * 1.01, k
        # La cumbrera, lo que medía dibujada aparte: del nodo 0 al árbol, con su comba.
        hoy = np.linalg.norm(B - x[0]) + 2.44 * U.comba_cumbrera(ap, k) ** 2 / np.linalg.norm(B - x[0])
        assert _largo(_cumbrera(curva, k)) == pytest.approx(hoy, abs=2.0), k


def test_empieza_donde_la_mano_la_sostiene_aunque_la_mano_se_mueva():
    c = firme.en_una_curva(_pieza(mano=0.04))
    for k in range(20, ULTIMO - firme.FIN):
        x = c["X"][k]
        e = _entra(x)
        d = np.linalg.norm(np.diff(x[e - 3:e + 3], axis=0), axis=1)
        assert PASO * 0.99 < d.min() and d.max() < PASO * 1.01, k


def test_no_hace_esquina_en_la_mano_ni_en_el_nodo_0(ap, curva):
    for k in range(0, ULTIMO - firme.FIN, 3):
        x = curva["X"][k]
        e = _entra(x)
        # De la mano hacia afuera dobla con un radio de 20 d o más, y en la mano, no más que la del motor.
        assert _giros(x[:e]).max() < np.degrees(PASO / 20), k
        assert _giros(x[e - 3:e + 4]).max() < _giros(ap["X"][k][e - 3:e + 4]).max() + 0.6, k
        c = _cumbrera(curva, k)
        assert _giros([x[2], x[0], c[np.argmax(np.linalg.norm(c - x[0], axis=1) > 0.4)]])[0] < 1.0, k


def test_la_que_se_dibuja_llega_al_tensor_sin_esquina(curva):
    largo = 100.0
    t = SimpleNamespace(centro=B, largo=largo, punta=B - [largo, 0, 0])
    for k in (0, 60, 130, 200, ULTIMO):
        P, punta, b = U.Cumbrera(None, curva, t).en(k)
        assert _giros(P)[2:-2].max() < 1.0 and 0 < b < len(P), k
        assert np.linalg.norm(punta - B) == pytest.approx(largo)
        # La copia del tensor, que va derecho a `centro`, sigue a la cuerda.
        assert np.degrees(np.arccos(np.clip(U._unitario(P[-1] - P[-3]) @ U._unitario(B - punta), -1, 1))) < 12.0, k


@pytest.mark.parametrize("tiembla", (0.0, 0.01))
def test_no_hay_brincos(ap, curva, tiembla):
    p = _pieza(tiembla) if tiembla else ap
    c = firme.en_una_curva(p) if tiembla else curva
    assert medir(p["X"], 60)["brincos"] == 0
    for cuadros in (c["X"], c["cuerdas"]["cumbrera"]["pos"]):
        m = medir(cuadros, 60)
        assert (m["brincos"], m["picos"], m["temblores"]) == (0, 0, 0), m["aceleracion"]


def test_no_toca_la_pieza_leida(ap):
    otra = _pieza()
    for a, b in zip(ap["X"], otra["X"]):
        assert np.array_equal(a, b)
    assert ap["cuerdas"]["cumbrera"]["desde"] == ULTIMO + 1 and set(ap) == set(otra)


def test_las_demas_piezas_quedan_como_estan(ap):
    mesa = {"X": [np.zeros((4, 3))], "juntas": [{}], "fases": {}}
    for p in (mesa, {"cuadros": 1}, {**ap, "cuerdas": {}}):
        assert firme.en_una_curva(p) is p


# --------------------------------------------------------------------------
# Dónde entra
# --------------------------------------------------------------------------
def test_video_la_pone_al_leer_la_pieza(tmp_path, monkeypatch, ap):
    monkeypatch.setenv("NUDOS_CUADROS", str(tmp_path))
    poses = [SimpleNamespace(puntos=np.ones((3, 3)))]
    monkeypatch.setattr("nudos.animar.poses_atado", lambda modelo: poses)
    monkeypatch.setattr(V, "codigo_practica", lambda escena=None: "codigo")
    monkeypatch.setattr(U, "cargar_aplicacion", lambda carpeta: dict(ap))
    d = tmp_path / "as-de-guia" / "practica"
    d.mkdir(parents=True)
    (d / "cuadros.npz").write_bytes(b"")
    huella = V._huella(poses[0].puntos, "toldo", "codigo")
    (d / "huella.txt").write_text(huella, encoding="utf-8")
    p = V.practica(SimpleNamespace(spec=cargar("as-de-guia")), solo_guardado=True)
    assert p["cuerdas"]["cumbrera"]["desde"] == 0 and p["huella"] == huella


def test_las_de_los_33_salen_como_las_guardo_el_motor(tmp_path, monkeypatch, ap):
    """Su cumbrera está puesta desde el primer cuadro: no hay curva que hacer, y con ella la escena del simple no se leía."""
    from nudos import saltos
    pieza = {**ap, "cuerdas": {"cumbrera": {**ap["cuerdas"]["cumbrera"], "desde": 0}}}
    monkeypatch.setenv("NUDOS_CUADROS", str(tmp_path))
    monkeypatch.setattr("nudos.animar.poses_atado", lambda modelo: [SimpleNamespace(puntos=np.ones((3, 3)))])
    monkeypatch.setattr(V, "codigo_practica", lambda escena=None: "codigo")
    monkeypatch.setattr(U, "cargar_aplicacion", lambda carpeta: dict(pieza))
    spec, d = cargar("simple"), tmp_path / "simple" / "practica"
    d.mkdir(parents=True)
    (d / "cuadros.npz").write_bytes(b"")
    (d / "huella.txt").write_text(V._huella(np.ones((3, 3)), spec.video.aplicacion.escena, "codigo", np.zeros((0, 3))), encoding="utf-8")
    p = V.practica(SimpleNamespace(spec=spec, apretado=None), solo_guardado=True)
    assert p["X"] is pieza["X"] and p["cuerdas"] is pieza["cuerdas"]
    assert saltos.guardada("simple")["X"] is pieza["X"]


def test_no_esta_en_ninguna_huella():
    for codigo in (V.CODIGO_PRACTICA, V.CODIGO_TOLDO, V.CODIGO_RENDER, armado.CODIGO_PRACTICA):
        assert "nudos/firme.py" not in codigo
    assert "nudos.firme" not in cache.cierre("nudos.animar")


def test_el_foley_oye_la_cuerda_del_motor(ap, curva):
    cam = {"pos": np.zeros(3), "target": np.ones(3), "fov": 34.0, "aspecto": 16 / 9}
    for k in (0, 60, 200, ULTIMO, ULTIMO + 5):
        assert np.array_equal(PL.cuerda_de(curva, k), ap["X"][k])
        assert np.array_equal(PL.para_oir(curva, k, cam)[0], ap["X"][k])


def test_la_pieza_pesa_casi_lo_mismo(ap, curva):
    """Va entera a cada proceso que arma las mallas, y la computadora ya se quedó sin memoria con el 4K. (La de verdad
    pesa un 8 % más: aquí cuelga casi toda la cuerda.)"""
    assert len(pickle.dumps(curva, 5)) < 1.6 * len(pickle.dumps(ap, 5))


def _cuadros(p, spec):
    e = PL.EnTiempo("x", 0.0, 4.0, [(0.0, "nudo"), (1.5, "cumbrera")])
    motor = [(0.0, ("tensar la cumbrera", 180, 270, 1.0, False)), (2.0, ("colocar el toldo", 290, 300, 1.0, False))]
    hp = PL.Horario([e], motor, [], 4.0, 0.0)
    return PL.cuadros(e, 0, 90, 30, hp, p, spec, 16 / 9)


def test_solo_cambian_de_clave_los_cuadros_de_la_curva(ap, curva):
    spec = cargar("as-de-guia")
    antes, ahora = _cuadros(ap, spec), _cuadros(curva, spec)
    cambian = [c.practica <= ULTIMO for c in ahora]
    assert any(cambian) and not all(cambian)
    assert [armado._clave_practica(a, "b") != armado._clave_practica(c, "b") for a, c in zip(antes, ahora)] == cambian
    for a, c in zip(antes, ahora):
        assert (a.practica, a.fase) == (c.practica, c.fase) and np.array_equal(a.X, c.X)
        # La cámara es la misma: el punto que mira se corre a lo largo de su línea, y la imagen no cambia.
        assert np.array_equal(a.camara["pos"], c.camara["pos"]) and a.camara["fov"] == c.camara["fov"]
        da, dc = (np.asarray(x["target"], float) - np.asarray(x["pos"], float) for x in (a.camara, c.camara))
        assert np.abs(U._unitario(da) - U._unitario(dc)).max() < 1e-12
        assert abs(np.linalg.norm(dc) - np.linalg.norm(da)) < 0.02


def test_cada_version_da_otra_clave(ap, curva, monkeypatch):
    cam = {"pos": np.array([10.0, -40.0, 250.0]), "target": np.array([-280.0, 0.0, 234.0]), "fov": 34.0}
    claves = []
    for v in range(1, 8):
        monkeypatch.setattr(firme, "VERSION", v)
        c = firme.marcar(curva, 0, cam)
        claves.append(armado._clave_practica(SimpleNamespace(practica=0, camara=c), "b"))
    assert len(set(claves)) == len(claves)
    assert firme.marcar(curva, ULTIMO + 1, cam) is cam and firme.marcar(ap, 0, cam) is cam


def test_si_cambia_la_curva_cambia_su_version():
    """Los cuadros de la curva llevan VERSION en su clave y no el código de nudos/firme.py: si esto falla, sube VERSION
    en uno y pon aquí la pareja nueva. Si no, el video toma del caché los cuadros de la curva de antes."""
    arbol = ast.parse(Path(firme.__file__).read_text(encoding="utf-8"))
    for n in ast.walk(arbol):                             # los comentarios y las cadenas de ayuda no cuentan
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(n) is not None:
            n.body = n.body[1:]
    assert (firme.VERSION, hashlib.sha256(ast.unparse(arbol).encode()).hexdigest()[:12]) == (1, "e1ce3acfcb3f")
