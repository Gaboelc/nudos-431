"""El pasto que se mece (nudos/mece.py), la prueba del 22 dic: sin Blender y sin motor."""
import math
from pathlib import Path

import numpy as np
import pytest

from nudos import RAIZ, prueba_pasto as PP, escenas as E, mece as M, pasto as P, toldo as T
from nudos.fisica.viento import Campo

CAMPO = {"direccion": [-1.0, 0.0, 0.0], "media": T.MEDIA, "desde": T.DESDE, "subir": T.SUBIR, "semilla": T.SEMILLA,
         "intensidad": list(T.INTENSIDAD), "rachas": [{"t": r.t, "dura": r.dura, "sube": r.sube} for r in T.RACHAS]}
FOCO = (-150.0, -260.0)


def _mece(fuerza=0.1, **k) -> M.Mece:
    return M.de_lote({"campo": CAMPO, "fuerza": fuerza, "foco": FOCO, **k})


@pytest.fixture(scope="module")
def cesped():
    """Un pedazo de césped alrededor del foco: por nivel, sus vértices, sus caras y su color."""
    rng = np.random.default_rng(1)
    partes = []
    for nivel in range(3):
        x, y = P.disco(60, 40.0, rng)
        partes.append((nivel, x + FOCO[0], y + FOCO[1], rng.uniform(0.6, 1.0, 60), rng.uniform(0, 1, 60), np.zeros(60, bool)))
    return list(E.briznas("asta", partes, lambda x, y: -0.5 + 0.01 * (x - FOCO[0])))


def _mover(m, V, d, t):
    raiz = d["raiz"].astype(float)
    return M.doblar(V, raiz, m.doblez(raiz[:, 0], raiz[:, 1], t), d["cede"] * M.vaiven(d["fase"], t))


def _puntas(nivel, V):
    nv = 2 * (len(E.NIVELES[nivel][4]) - 1) + 1
    return np.asarray(V, float).reshape(-1, nv, 3)


def test_la_raiz_no_se_mueve_y_la_brizna_no_se_estira(cesped):
    m = _mece(0.2)
    for nivel, V, _, _ in cesped:
        d = M.briznas(nivel, V)
        for t in (2.0, 3.2, 5.6):
            A, B = _puntas(nivel, V), _puntas(nivel, _mover(m, V, d, t))
            assert np.abs(B[:, :2] - A[:, :2]).max() < 1e-6
            la, lb = (np.linalg.norm(X[:, 2:3] - X[:, :1], axis=2).sum(1) + np.linalg.norm(X[:, -1] - X[:, -3], axis=1) for X in (A, B))
            # Una brizna curva se estira un poco al girar más en la punta: 2 mm en la que más, con la fuerza mayor.
            assert np.abs(lb / la - 1).max() < 0.06 and np.abs(lb / la - 1).mean() < 0.015


def test_la_punta_se_mueve_poco_y_hacia_donde_sopla(cesped):
    nivel, V, _, _ = cesped[0]
    d = M.briznas(nivel, V)
    corre = {f: _puntas(nivel, _mover(_mece(f), V, d, 5.6))[:, -1] - _puntas(nivel, V)[:, -1] for f in (0.1, 0.2)}
    for f, c in corre.items():
        assert 0.02 < np.median(np.linalg.norm(c, axis=1)) < 1.5 * f * E.LARGO[1]
        assert np.median(c[:, 0]) < 0 and abs(np.median(c[:, 1])) < 0.4 * abs(np.median(c[:, 0]))
    r = np.linalg.norm(corre[0.2], axis=1) / np.linalg.norm(corre[0.1], axis=1)
    assert 1.6 < np.median(r) < 2.3


def test_las_vecinas_se_mueven_parecido_y_no_hay_brincos():
    m = _mece(0.2)
    t = np.arange(1.9, 6.9, 1 / 60)
    D = np.array([m.doblez([FOCO[0], FOCO[0] + 6.0], [FOCO[1], FOCO[1]], x) for x in t])
    assert np.abs(D[:, 0] - D[:, 1]).max() < 0.35 * m.fuerza           # a 5 cm
    assert np.abs(np.diff(D, axis=0)).max() < 0.06 * m.fuerza           # de un cuadro al otro
    assert D[:, 0, 0].min() < -0.5 * m.fuerza < D[:, 0, 0].max()         # la ráfaga pasa


def test_la_rafaga_avanza_por_el_suelo():
    # Sin turbulencia: el pico llega después a donde el viento va que de donde viene.
    c = {**CAMPO, "modos": 0}
    m = M.de_lote({"campo": c, "fuerza": 0.1, "foco": FOCO, "cerca": 1e4, "lejos": 2e4})
    t = np.arange(4.0, 7.0, 1 / 60)
    pico = [t[np.argmax([np.linalg.norm(m.doblez(x, 0.0, s)) for s in t])] for x in (150.0, -150.0)]
    assert pico[1] - pico[0] == pytest.approx(300 * 0.008 / (0.8 * T.MEDIA), abs=0.05)


def test_lo_lejano_y_sin_fuerza_quieto():
    assert np.abs(_mece(0.2).doblez(FOCO[0] + 301.0, FOCO[1], 5.6)).max() == 0
    assert np.abs(_mece(0.0).doblez(*FOCO, 5.6)).max() == 0


def test_junto_a_la_cuerda_no_se_mueve(cesped):
    nivel, V, _, _ = cesped[0]
    A = _puntas(nivel, V)
    eje = np.array([FOCO[0], FOCO[1], 0.0]) + np.linspace(-1, 1, 400)[:, None] * [30.0, 0.0, 0.0] + [0.0, 0.0, 1.0]
    d = M.briznas(nivel, V, [(eje, 0.55)])
    cede = d["cede"].reshape(len(A), -1)[:, -1]
    cerca = np.abs(A[:, :, 1] - FOCO[1]).min(1) < 0.6
    dentro = cerca & (np.abs(A[:, 0, 0] - FOCO[0]) < 25) & (A[:, :, 2].max(1) > 1.0) & (A[:, :, 2].min(1) < 1.0)
    assert dentro.sum() > 3 and cede[dentro].max() < 0.02
    lejos = np.abs(A[:, :, 1] - FOCO[1]).min(1) > 7
    assert (cede[lejos] > 0.2).all()


def test_el_mapa_es_el_doblez_y_no_guarda_estado():
    m = _mece(0.1)
    A = m.mapa(3.3)
    m.mapa(5.0)
    assert np.array_equal(A, m.mapa(3.3))
    i, j = 20, 41
    x, y = (FOCO[k] + ((n + 0.5) / M.LADO * 2 - 1) * m.lejos for k, n in ((0, j), (1, i)))
    assert A[i, j] == pytest.approx(m.doblez(x, y, 3.3)[0], abs=1e-6)


def test_las_celdas_salen_iguales_con_los_numeros_de_mas(cesped):
    """render/blender/mece.py pega la raíz, lo que cede y la fase al color de cada brizna: la malla no puede cambiar."""
    for nivel, V, F, tono in cesped:
        d = M.briznas(nivel, V)
        junto = np.column_stack([tono, d["raiz"], d["cede"], d["fase"]]).astype(np.float32)
        a, b = list(E.en_celdas(V, F, tono)), list(E.en_celdas(V, F, junto))
        assert len(a) == len(b)
        for (v, f, t), (v2, f2, t2) in zip(a, b):
            assert np.array_equal(v, v2) and np.array_equal(f, f2) and np.array_equal(t, t2[:, :3])
            # Cada vértice, cerca de su raíz.
            assert np.linalg.norm(v - t2[:, 3:6], axis=1).max() < 1.5 * E.LARGO[1]


def test_parejo_lo_corto_se_inclina_casi_como_lo_largo(cesped):
    nivel, V, _, _ = cesped[0]
    A = _puntas(nivel, V)
    largo = np.linalg.norm(np.diff(A, axis=1), axis=2).sum(1)
    corta, larga = largo < np.quantile(largo, 0.1), largo > np.quantile(largo, 0.9)
    de = {k: np.median(x[larga]) / np.median(x[corta]) for k, x in (
        (c, M.briznas(nivel, V, cede=c)["cede"].reshape(len(A), -1)[:, -1]) for c in (M.CEDE, M.PAREJO))}
    assert de[M.CEDE] > 1.6 and 1.0 <= de[M.PAREJO] < 1.3
    # Las matas, igual: la punta de una de 3 d se inclina casi como la de una de 12, y nada pasa de lo que dice PAREJO.
    puntos = {"pos": np.array([[500.0 * i, 0, 0] for i in range(200)]), "tam": np.ones(200), "cual": np.arange(200) % 2}
    altos = np.array([3.0, 12.0])[puntos["cual"]]
    for tanda in (0, 7):
        cede = M.matas(puntos, [(3.0, 1.0), (12.0, 1.0)], None, M.PAREJO, tanda)
        punta = M.cede_en_mata(altos, cede, None)
        assert np.mean(punta[altos > 5]) / np.mean(punta[altos < 5]) == pytest.approx(1 / 0.8, rel=0.1)
        assert punta.max() < M.PAREJO[1] * (1 + M.SUELTA) and M.cede_en_mata(0.0, cede, None).max() == 0
    assert not np.array_equal(M.matas(puntos, [(3, 1), (12, 1)], None, M.PAREJO, 0), M.matas(puntos, [(3, 1), (12, 1)], None, M.PAREJO, 7))
    # Sin pedirlo, las matas salen como antes: los mismos números, de la misma semilla.
    assert np.allclose(M.matas(puntos, [(3, 1), (12, 1)]), np.random.default_rng((M.SEMILLA, 32)).uniform(1 - M.SUELTA, 1 + M.SUELTA, 200))


def test_una_mata_se_mece_debajo_de_la_cuerda_si_no_llega_a_ella():
    eje = np.column_stack([np.linspace(-30, 30, 600), np.zeros(600), np.full(600, 9.0)])        # una cuerda acostada a 9 d
    pos = np.array([[0, 0, 0], [0, 0, 0], [0, 4.0, 0], [0, 40.0, 0], [28.0, 0, 0]], float)
    medidas = [(3.0, 2.0), (12.0, 5.0)]
    puntos = {"pos": pos, "tam": np.ones(5), "cual": np.array([0, 1, 1, 1, 0])}
    libre = M.matas(puntos, medidas, None, M.PAREJO)
    f = M.matas(puntos, medidas, [(eje, 0.55)], M.PAREJO) / libre
    assert f == pytest.approx([1, 0, 0, 1, 1])          # la baja, entera; la alta que llega, quieta; la alta de lejos, entera
    # Y ninguna llega a la cuerda al mecerse: lo que se corre la punta en la peor ráfaga cabe en su hueco.
    y = np.linspace(5.0, 14.0, 60)
    puntos = {"pos": np.column_stack([np.zeros(60), y, np.zeros(60)]), "tam": np.ones(60), "cual": np.ones(60, int)}
    cede = M.matas(puntos, medidas, [(eje, 0.55)], M.PAREJO)
    corre = 12.0 * np.sin(cede * 12.0 / M.ALTO_MATA * math.radians(14.9) * (1 + M.VAIVEN))
    assert (corre <= np.maximum(y - 5.0 - 0.55, 0) + 1e-9).all() and corre.max() > 1.5


def test_el_viento_del_lote_es_el_de_la_escena():
    m = _mece()
    c = Campo(np.array([-1.0, 0.0, 0.0]), media=T.MEDIA, desde=T.DESDE, subir=T.SUBIR, semilla=T.SEMILLA, intensidad=T.INTENSIDAD,
              rachas=tuple(type(r)(r.t, r.dura, r.sube) for r in T.RACHAS))
    X = np.array([[10.0, 20.0, 125.0]])
    assert np.allclose(m.campo.velocidad(X, 4.0), c.velocidad(X, 4.0))
    assert m.tope == pytest.approx((T.MEDIA + 3.4) * math.log(1.06 / 0.06) / math.log(1.96 / 0.06))


# --------------------------------------------------------------------------
# La medida del parpadeo (nudos/prueba_pasto.py), con una tierra de mentira
# --------------------------------------------------------------------------
def _tierra_de_mentira(cams, W, H, corre=lambda k: 0.0, ruido=0.0):
    """Los cuadros de una foto suave en z = 0, vista por cada cámara; `corre`: cuánto se mueve la foto (d) en cada cuadro."""
    from nudos import prueba_pasto as Q
    rng = np.random.default_rng(5)
    v, u = np.mgrid[0:H, 0:W] + 0.5
    Is, Gs = [], []
    for k, c in enumerate(cams):
        G = Q._tierra(c, W, H)
        g = np.linalg.inv(G) @ np.stack([u.ravel(), v.ravel(), np.ones(u.size)])
        x, y = g[0] / g[2] + corre(k), g[1] / g[2]
        I = 120 + 30 * np.sin(x / 1.7) * np.cos(y / 2.3) + 20 * np.sin(0.4 * x + 0.3 * y)
        Is.append((I + ruido * rng.normal(size=I.size)).reshape(H, W))
        Gs.append(G)
    return Is, Gs


@pytest.fixture(scope="module")
def cams():
    """Tres cuadros seguidos de una cámara que gira despacio y mira al suelo."""
    out = []
    for a in np.radians([0.0, 0.05, 0.1]):
        out.append({"pos": [60 * math.sin(a), -60 * math.cos(a), 45.0], "mira": [0.0, 0.0, 0.0], "fov": 34.0})
    return out


def test_la_medida_no_cuenta_la_camara_y_da_el_ruido(cams):
    from nudos import prueba_pasto as Q
    W, H = 288, 168
    medio = np.zeros((H, W), bool)
    medio[24:-24, 24:-24] = True
    quieta = Q._nivel(Q._resto(*_tierra_de_mentira(cams, W, H), 1), medio)
    assert quieta < 0.05
    # Un ruido parejo de desviación s da cerca de s: algo menos, porque llevar los vecinos al cuadro los suaviza.
    con = Q._nivel(Q._resto(*_tierra_de_mentira(cams, W, H, ruido=2.0), 1), medio)
    assert 1.6 < con < 2.1


def test_con_la_referencia_se_separa_lo_que_se_mueve(cams):
    from nudos import prueba_pasto as Q
    W, H = 288, 168
    medio = np.zeros((H, W), bool)
    medio[24:-24, 24:-24] = True
    corre = lambda k: 0.25 * (k == 1)                     # noqa: E731  (un cuarto de d de ida y vuelta: 2 mm)
    ruidosa = Q._resto(*_tierra_de_mentira(cams, W, H, corre, 1.0), 1)
    limpia = Q._resto(*_tierra_de_mentira(cams, W, H, corre), 1)
    assert Q._nivel(limpia, medio) > 1.5                  # el movimiento solo ya cuenta
    assert 0.8 < Q._nivel(ruidosa - limpia, medio) < 1.05   # y quitado, queda el ruido


def test_las_zonas_de_la_toma_no_se_pisan():
    from nudos import prueba_pasto as Q
    if not Q.LOTE.exists():
        pytest.skip("falta el lote del asta (D:/nudos)")
    L = Q.lugar()
    z, _ = Q._zonas(L, Q.camaras(L)[0], 480, 270)
    assert not (z["mece"] & z["atras"]).any() and not (z["mece"] & z["quieto"]).any()
    assert z["mece"].mean() > 0.4 and z["quieto"].mean() > 0.01 and z["atras"].any()


def test_el_vigilante_corta_solo_lo_suyo_y_mide_el_pico():
    import subprocess
    import sys

    from nudos import prueba_pasto as Q
    gasta = "x = bytearray(300 * 2 ** 20); import time; time.sleep({})"
    # El python del venv es un lanzador que abre otro proceso: aquí va el de verdad, como Blender, que es uno solo.
    python = getattr(sys, "_base_executable", sys.executable)
    otro = subprocess.Popen([python, "-c", gasta.format(20)])
    try:
        normal = Q.vigilar(subprocess.Popen([python, "-c", gasta.format(1)]), corta=0.0, cada=0.1, cede_a="")
        assert not normal["cortada"] and 0.29 < normal["ram_pico"] < 0.5 and normal["comprometida_pico"] > 0.29
        assert 0.1 < normal["libre_minima"] <= normal["libre_al_empezar"] < 1000      # en GB
        p = subprocess.Popen([python, "-c", gasta.format(20)])
        assert "GB libres" in Q.vigilar(p, corta=1e6, cada=0.1, cede_a="")["cortada"] and p.poll() is not None
        # Y le cede la tarjeta al programa que se le diga, si se abre.
        p = subprocess.Popen([python, "-c", gasta.format(20)])
        assert "se abrió" in Q.vigilar(p, corta=0.0, cada=0.1, cede_a=Path(python).name)["cortada"] and p.poll() is not None
        assert otro.poll() is None
    finally:
        otro.kill()


def test_el_comando_del_4k_sigue_donde_quedo(tmp_path, monkeypatch, capsys):
    import json

    from nudos import prueba_pasto as Q
    for _, orden, corrida, ventanas, _ in Q.DECIDEN:
        assert set(ventanas) <= set(Q.VENTANAS_CAMARA if orden[0] == "camara" else Q.VENTANAS)
    monkeypatch.setattr(Q, "SALIDA", tmp_path)
    monkeypatch.setattr(Q, "_estorba", lambda *a: "")
    monkeypatch.setattr("nudos.previa_rapida.cerrar_con_este", lambda p: None)      # si no, se cerraría lo que abra pytest
    corridas, corta = [], [75, 1]

    def hijo(orden, registro, mira=None):
        if "parpadeo" in orden:
            c = orden[orden.index("parpadeo") + 1]
            peor = 1.9 if "camara" in c else 0.8
            (tmp_path / f"parpadeo-{c}.json").write_text(json.dumps({"cuarto": {"mece/parpadeo": {"peor": peor}}}), encoding="utf-8")
            return 0, ""
        assert orden[1:6] == ["-m", "videoscout", "con", "gpu", "--sin-esperar"] and orden[orden.index("--muestras") + 1] == "256"
        que = orden[orden.index("nudos.prueba_pasto") + 1:]
        destino = tmp_path / "cuadros" / f"{'camara-' if que[0] == 'camara' else ''}{que[1]}-4k-256"
        destino.mkdir(parents=True, exist_ok=True)
        ks = [k for x in que[que.index("--cuadros") + 1].split(",") for k in range(*map(int, x.split(":")))]
        corridas.append(len([k for k in ks if not (destino / f"{k:04d}.png").exists()]))
        for k in ks[:5] if corta else ks:
            (destino / f"{k:04d}.png").touch()
        return (corta.pop(0), "cortada: quedaban 3,9 GB libres") if corta else (0, "")
    monkeypatch.setattr(Q, "_hijo", hijo)
    assert Q.deciden(calma=0.0) == 0
    dijo = capsys.readouterr().out
    assert corridas == [27, 22, 22, 18, 27, 18]          # la primera se corta por la memoria, falla una vez y sigue con lo que falta
    assert "Me detuve: cortada: quedaban 3,9 GB" in dijo and "Falló (1)" in dijo
    assert "parpadea 1,90 como mucho. PASA" in dijo and "parpadea 0,80 como mucho. Cumple: el límite es 1,7." in dijo
    corridas.clear()
    assert Q.deciden(calma=0.0) == 0 and not corridas    # lo dibujado no se repite


def test_la_distancia_sin_scipy_es_la_de_siempre():
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(3)
    eje = np.cumsum(rng.normal(0, 0.2, (500, 3)), 0)
    Q = rng.uniform(-12, 12, (4000, 3))
    d, _ = cKDTree(eje).query(Q)
    assert np.allclose(M.cerca_de(Q, eje, 5.0), np.minimum(d, 5.0))


def test_blender_puede_importarlo():
    """El Python de Blender no trae yaml ni scipy."""
    import subprocess
    import sys
    r = subprocess.run([sys.executable, "-c", "import sys; sys.modules['yaml'] = sys.modules['scipy'] = None; from nudos import mece"],
                       capture_output=True, text=True, cwd=RAIZ)
    assert r.returncode == 0, r.stderr


def test_filas_hdr_lee_solo_el_pedazo(tmp_path):
    """Un .hdr hecho a mano, con tramos repetidos y sueltos: el pedazo sale igual que la imagen, contada desde abajo."""
    alto, ancho = 6, 40
    rng = np.random.default_rng(5)
    c = rng.integers(0, 256, (alto, 4, ancho), dtype=np.uint8)
    c[:, :, 10:30] = c[:, :, 10:11]                                    # un tramo repetido
    c[:, 3] = np.where(c[:, 3] % 5 == 0, 0, 120 + c[:, 3] % 16)
    b = b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n" + f"-Y {alto} +X {ancho}\n".encode()
    for fila in c:
        b += bytes([2, 2, 0, ancho])
        for canal in fila:
            b += bytes([10]) + canal[:10].tobytes() + bytes([128 + 20, canal[10]]) + bytes([10]) + canal[30:].tobytes()
    (tmp_path / "x.hdr").write_bytes(b)
    e = c[:, 3].astype(int)
    v = (c[:, :3] * np.where(e > 0, 2.0 ** (e - 136), 0.0)[:, None]).transpose(0, 2, 1)[::-1]
    out = PP.filas_hdr(tmp_path / "x.hdr", 1, 4)
    assert out.shape == (3, ancho, 4) and np.allclose(out[..., :3], v[1:4], rtol=1e-6) and (out[..., 3] == 1).all()


def test_lo_que_se_ve_del_suelo_cabe_en_el_pedazo_de_la_foto():
    """Ninguna esquina de la toma llega al borde de arriba del pedazo sacado (`SE_VE`)."""
    if not PP.LOTE.exists():
        pytest.skip("falta el lote del asta")
    L = PP.lugar()
    for c in PP.camaras(L)[::50]:
        G = np.linalg.inv(PP._tierra(c, 1920, 1080))
        for u, v in ((0, 0), (1920, 0)):
            x = G @ [u, v, 1.0]
            assert -math.degrees(math.atan2(212.5, np.hypot(*(x[:2] / x[2])))) < PP.SE_VE[1] - 1.0


@pytest.mark.parametrize("puntas", [False, True])
def test_una_cuerda_ligera_es_la_misma_con_menos_puntos(tmp_path, monkeypatch, puntas):
    monkeypatch.setattr(PP, "SALIDA", tmp_path / "sale")
    n, lados = 41, 16
    t = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    V = np.array([[z * 0.1, 0.5 * math.cos(a), 0.5 * math.sin(a)] for z in range(n) for a in t])
    # Como las cuerdas de verdad: la cara k sale del punto k y va primero al anillo de al lado.
    F = np.array([(i * lados + j, (i + 1) * lados + j, (i + 1) * lados + (j + 1) % lados, i * lados + (j + 1) % lados)
                  for i in range(n - 1) for j in range(lados)])
    if puntas:                      # dos anillos más por punta, al final del archivo, enganchados al primero y al último
        def anillo(a, b):
            return [(b * lados + j, a * lados + j, a * lados + (j + 1) % lados, b * lados + (j + 1) % lados) for j in range(lados)]
        V = np.concatenate([V] + [V[a * lados:(a + 1) * lados] * [1, r, r] for a in (0, n - 1) for r in (0.7, 0.3)])
        F = np.concatenate([F, anillo(0, n), anillo(n, n + 1), anillo(n - 1, n + 2), anillo(n + 2, n + 3)])
    np.savez(tmp_path / "c.npz", vertices=V, caras=F, uv=np.zeros((len(F), 4, 2)), material=np.zeros(len(F)), fibra_a=V, fibra_b=V)
    with np.load(PP.ligera(str(tmp_path / "c.npz"))) as z:
        v, f = z["vertices"], z["caras"]
        assert len(z["uv"]) == len(z["material"]) == len(f) and len(z["fibra_a"]) == len(v) == f.max() + 1
    assert len(f) < len(F) / 15
    # Cada cara va de un anillo al siguiente y de un lado al de al lado, y mira para el mismo lado que antes.
    q = v[f]
    assert np.allclose(np.ptp(q[..., 0], 1), 0.8) and (np.linalg.norm(q[:, 3] - q[:, 0], axis=1) < 0.5).all()
    assert np.allclose([v[:, 0].min(), v[:, 0].max()], [0, 4.0])            # de punta a punta
    afuera = lambda q: (np.cross(q[:, 1] - q[:, 0], q[:, 3] - q[:, 0]) * (q.mean(1) * [0, 1, 1])).sum(1)   # noqa: E731
    assert (np.sign(afuera(q)) == np.sign(afuera(V[F])[0])).all()


def test_una_toma_cortada_sigue_donde_iba(tmp_path):
    import copy
    import json

    def lote(ancho=1920):
        return {"motor": "eevee", "ajustes": {}, "ancho": ancho, "alto": 1080, "salida": "x", "lugares": [
            {"clave": "asta", "mece": {"fuerza": 0.2, "mapas": "a.npz"},
             "cuadros": {"toldo": None, "trabajos": [{"k": k, "salida": str(tmp_path / f"{k}.png")} for k in range(4)]}}]}
    ruta = tmp_path / "lote.json"
    assert len(PP.pendientes(ruta, lote())) == 4
    ruta.write_text(json.dumps(lote()), encoding="utf-8")
    for k in (0, 1):
        (tmp_path / f"{k}.png").write_bytes(b"x")
    assert [j["k"] for j in PP.pendientes(ruta, lote())] == [2, 3]
    # Si cambió algo de la escena o del dibujo, se repiten todos.
    otro = copy.deepcopy(lote())
    otro["lugares"][0]["mece"]["fuerza"] = 0.4
    assert len(PP.pendientes(ruta, otro)) == len(PP.pendientes(ruta, lote(3840))) == 4
