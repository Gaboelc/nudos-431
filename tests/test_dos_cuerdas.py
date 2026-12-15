"""Los nudos de dos cuerdas en el video (nudos/dos_cuerdas.py, tasks/t/dos-cuerdas.md, fase 1): las
poses con cada cuerda por separado, la revisión por cuerda y el dibujo con dos grosores y dos
colores. Sin el motor ni Blender: los modelos salen del caché."""
import json

import numpy as np
import pytest

from nudos.construir import construir
from nudos.dos_cuerdas import (comprobar_cuerdas, cruces_al_reves, cuerdas_del_cuadro, escena_cuerdas, es_de_varias, lote,
                               partir, piezas, poses_cuerdas, preparar_mallas, reparto_video, resaltado_de)
from nudos.spec import cargar

DOS = ("vuelta-de-escota", "pescador", "pescador-doble", "rizo", "prusik")


@pytest.fixture(scope="module")
def modelos():
    return {slug: construir(cargar(slug)) for slug in DOS}


@pytest.fixture(scope="module")
def poses(modelos):
    return {slug: poses_cuerdas(m) for slug, m in modelos.items()}


# --------------------------------------------------------------------------
# Las poses
# --------------------------------------------------------------------------
@pytest.mark.parametrize("slug", DOS)
def test_cada_cuerda_mide_lo_mismo_en_todos_los_pasos(poses, modelos, slug):
    P = poses[slug]
    assert len(P) == len(modelos[slug].pasos)
    nodos = [len(q.X) for q in P[0].cuerdas]
    assert len(nodos) == 2
    for p in P:
        assert [len(q.X) for q in p.cuerdas] == nodos
        assert list(p.cortes) == [0, nodos[0], sum(nodos)]
        assert len(p.X) == sum(nodos)


@pytest.mark.parametrize("slug", DOS)
def test_la_revision_no_encuentra_fallas(poses, modelos, slug):
    assert comprobar_cuerdas(poses[slug], modelos[slug].pasos) == []


def test_no_hay_tramo_falso_entre_las_cuerdas(poses):
    """La vuelta de escota del 10 dic: una sola polilínea, con 18 d entre el chicote de la gruesa y el
    firme de la delgada. Aquí ese segmento no es cuerda, y cada cuerda tiene sus tramos de h."""
    for p in poses["vuelta-de-escota"]:
        corte = int(p.cortes[1])
        assert not p.seguido[corte - 1]
        assert p.seguido.sum() == len(p.X) - 2
        for q in p.cuerdas:
            largos = np.linalg.norm(np.diff(q.X, axis=0), axis=1)
            assert largos.max() < 1.5 * q.h


def test_grosor_color_y_resaltado_de_cada_cuerda(poses):
    P = poses["vuelta-de-escota"]
    assert P[0].nombres == ("gruesa", "delgada")
    assert P[0].grosores == (1.5, 1.0)
    assert P[0].colores == ("azul", "crema")
    # Desde el paso 2 solo se mueve la delgada, y su resaltado cae en ella.
    for p in P[1:]:
        assert p.mueve == 1
        assert p.resaltado[0] >= p.cortes[1] * p.h - 1e-9
        assert p.resaltado[1] <= (p.cortes[2] - 1) * p.h + 1e-9


def test_la_gruesa_descansa_sobre_la_mesa_con_su_grosor(poses):
    """Lo que la pose agrega a la ficha de la gruesa (1,5) no queda a 0,5 d, hundido en la mesa."""
    for p in poses["vuelta-de-escota"]:
        g = p.cuerdas[0]
        assert g.X[:, 2].min() > 0.7


def test_la_cola_no_pasa_bajo_la_otra_cuerda(poses):
    """En el paso 1 del rizo, las puntas quedan frente a frente: la cola de la derecha pasa por encima
    de la izquierda. En el paso 2 del pescador, la cola de la azul se acuesta lejos de la crema."""
    from nudos.cruces import encontrar_cruces
    for slug, n in (("rizo", 1), ("pescador", 2), ("pescador-doble", 3)):
        p = next(q for q in poses[slug] if q.n == n)
        s = np.arange(len(p.X)) * p.h
        for c in encontrar_cruces(p.X, p.h, p.seguido):
            for sx, so in ((c.sa, c.sb), (c.sb, c.sa)):
                k = int(np.searchsorted(p.cortes, int(round(sx / p.h)), side="right") - 1)
                q = p.cuerdas[k]
                sk = sx - p.cortes[k] * p.h
                if sk > q.fin + 1e-6:   # en la cola
                    assert np.interp(sx, s, p.X[:, 2]) > np.interp(so, s, p.X[:, 2])


@pytest.mark.parametrize("slug", DOS)
def test_la_cuerda_que_no_se_mueve_queda_quieta(poses, slug):
    """En cada paso se mueve una cuerda (la del resaltado); la otra cambia lo que su ficha se asienta
    distinto (hasta 1,06 d, donde la otra le pasa por debajo), y su cola no gira: en el paso 2 del
    pescador, la de la azul giraba 13 d. El paso 6 del pescador tira de las dos."""
    for A, B in zip(poses[slug], poses[slug][1:]):
        if B.mueve is None:
            continue
        for j, (qa, qb) in enumerate(zip(A.cuerdas, B.cuerdas)):
            if j != B.mueve:
                assert np.linalg.norm(qa.X - qb.X, axis=1).max() < 1.1, (A.n, B.n, j)


def test_es_de_varias(modelos):
    assert all(es_de_varias(m) for m in modelos.values())
    assert reparto_video(construir(cargar("as-de-guia"))) is None


# --------------------------------------------------------------------------
# La revisión encuentra lo que está mal
# --------------------------------------------------------------------------
def _copia(P):
    import copy
    return copy.deepcopy(P)


def test_revision_otro_largo(poses, modelos):
    P = _copia(poses["rizo"])
    q = P[2].cuerdas[1]
    q.X = q.X[:-3]
    f = comprobar_cuerdas(P, modelos["rizo"].pasos)
    assert any("Paso 3: la derecha tiene" in x for x in f)


def test_revision_cruce_al_reves(poses, modelos):
    """Un cruce entre las dos cuerdas con el encima y el debajo cambiados: lo ve en las dos."""
    from nudos.cruces import encontrar_cruces
    P = _copia(poses["vuelta-de-escota"])
    p = P[1]
    c = encontrar_cruces(p.X, p.h, p.seguido)[0]
    for q, corte in zip(p.cuerdas, p.cortes):
        s = (np.arange(len(q.X)) + corte) * p.h
        for sx in (c.sa, c.sb):
            cerca = np.abs(s - sx) < 1.0
            q.X[cerca, 2] = np.where(q.X[cerca, 2] > 1.0, 0.75, 2.0)
    f = comprobar_cuerdas(P, modelos["vuelta-de-escota"].pasos)
    assert any("Paso 2: la gruesa pasa por los cruces" in x for x in f)
    assert any("Paso 2: la delgada pasa por los cruces" in x for x in f)


def test_revision_cola_bajo_la_otra(poses, modelos):
    """La cola del paso 1 del rizo, acostada sobre la mesa a través de la izquierda."""
    P = _copia(poses["rizo"])
    q = P[0].cuerdas[1]
    a, b = q.tramo_ficha()
    q.X[b + 1:, 2] = 0.5
    f = comprobar_cuerdas(P, modelos["rizo"].pasos)
    assert any("lo agregado a la ficha pasa por debajo" in x for x in f)


@pytest.mark.parametrize("slug", DOS)
def test_ningun_cruce_queda_al_reves_entre_pasos(poses, slug):
    """El atado de los 33 vio en el prusik un cruce al revés de un paso al siguiente, con las dos
    cuerdas en una polilínea: al entrar cordino por su firme, se corría también la gruesa. Con cada
    cuerda por separado no queda ninguno."""
    assert cruces_al_reves(poses[slug]) == []


def test_un_cruce_al_reves_se_ve(poses):
    """El primer cruce del paso 3 de la vuelta de escota, al revés en el paso 4."""
    from nudos.dos_cuerdas import _cruces_por_cuerda
    P = _copia(poses["vuelta-de-escota"])
    arriba, abajo, xy = _cruces_por_cuerda(P[2])[0]
    p = P[3]
    for (k, s), z in ((arriba, 0.5), (abajo, 2.5)):
        q = p.cuerdas[k]
        cerca = np.abs(np.arange(len(q.X)) * p.h - s) < 0.8
        q.X[cerca, 2] = z * p.grosores[k]
    r = cruces_al_reves(P)
    assert [(a, b) for a, b, *_ in r] == [(3, 4)]
    assert r[0][2][0] == arriba[0] and r[0][3][0] == abajo[0]


# --------------------------------------------------------------------------
# El dibujo
# --------------------------------------------------------------------------
def test_partir_y_resaltado():
    X = np.arange(30).reshape(10, 3).astype(float)
    a, b = partir(X, [0, 4, 10])
    assert len(a) == 4 and len(b) == 6 and np.all(b[0] == X[4])
    h = 0.5
    assert resaltado_de((2.5, 4.0), [0, 4, 10], h, 1) == (0.5, 2.0)
    assert resaltado_de((2.5, 4.0), [0, 4, 10], h, 0) is None
    assert resaltado_de(None, [0, 4, 10], h, 0) is None


def test_cuerdas_del_cuadro(poses):
    p = poses["vuelta-de-escota"][3]
    dib = cuerdas_del_cuadro(p.X, p.cortes, p.h, p.grosores, p.colores, p.resaltado)
    assert [c.color for c in dib] == ["azul", "crema"]
    assert [c.radio for c in dib] == [0.75, 0.5]
    assert [c.grosor for c in dib] == [1.5, 1.0]
    assert dib[0].resaltado is None and dib[1].resaltado is not None
    assert np.allclose(dib[1].X, p.cuerdas[1].X)
    una = cuerdas_del_cuadro(p.X, None, p.h, (), (), p.resaltado)
    assert len(una) == 1 and una[0].radio == 0.5


def test_piezas_y_escena(poses, modelos):
    m = modelos["vuelta-de-escota"]
    rep = reparto_video(m)
    assert rep["estilos"] == ["real", "real-claro"]
    p = poses["vuelta-de-escota"][3]
    pz = piezas(p.X, p.h, p.resaltado, False, rep)
    assert [len(x["X"]) for x in pz] == [len(q.X) for q in p.cuerdas]
    # El resaltado (material 1) solo en la delgada.
    assert not any(t[2] == 1 for t in pz[0]["tramos"])
    assert any(t[2] == 1 for t in pz[1]["tramos"])
    # Cada una aplasta a la otra, con su radio.
    assert pz[0]["otras"][0][2] == 0.5 and pz[1]["otras"][0][2] == 0.75
    esc = escena_cuerdas(p.X, p.h, p.resaltado, False, rep)
    assert [c["color"] for c in esc] == ["azul", "crema"]
    assert [c["radio"] for c in esc] == [0.75, 0.5]
    with pytest.raises(ValueError):
        piezas(p.X[:-1], p.h, p.resaltado, False, rep)
    assert [c["estilo"] for c in lote(rep, "real-ambar")] == ["real", "real-claro"]


def test_las_mallas_de_las_dos_cuerdas(poses, modelos, tmp_path):
    """Las mallas del video de un cuadro: dos archivos, la gruesa con su radio."""
    m = modelos["vuelta-de-escota"]
    rep = reparto_video(m)
    p = poses["vuelta-de-escota"][0]
    rutas = [str(tmp_path / f"c-{j}.npz") for j in range(2)]
    preparar_mallas(piezas(p.X, p.h, p.resaltado, False, rep), rutas, p.h)
    from scipy.spatial import cKDTree
    radios = []
    for ruta, q in zip(rutas, p.cuerdas):
        d = np.load(ruta)
        V = d["vertices"] if "vertices" in d.files else d[d.files[0]]
        # La distancia de cada vértice al eje (la cuerda, cada h/20).
        t = np.linspace(0, 1, 20, endpoint=False)[None, :, None]
        eje = (q.X[:-1, None, :] + t * np.diff(q.X, axis=0)[:, None, :]).reshape(-1, 3)
        radios.append(float(np.median(cKDTree(eje).query(V)[0])))
    assert radios[0] / radios[1] == pytest.approx(1.5, abs=0.1)


def test_el_lote_de_blender_lleva_dos_cuerdas(tmp_path, modelos):
    from nudos.armado import _lote
    rep = reparto_video(modelos["pescador"])
    info = {"ajustes": {}, "motor": "CYCLES", "aspecto": {}, "estilo": "real", "resaltado": "real-ambar",
            "cuerdas": rep}
    ruta = _lote(info, (16, 9), 15, None, [], tmp_path / "lote.json", tmp_path / "escena.json")
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    assert [c["estilo"] for c in datos["cuerdas"]] == ["real", "real-claro"]
    del info["cuerdas"]
    datos = json.loads(_lote(info, (16, 9), 15, None, [], tmp_path / "uno.json", tmp_path / "e.json")
                       .read_text(encoding="utf-8"))
    assert datos["cuerdas"] == [{"estilo": "real", "resaltado": "real-ambar"}]


# --------------------------------------------------------------------------
# La guía de las dos cuerdas (fase 2, sin el motor)
# --------------------------------------------------------------------------
@pytest.fixture(scope="module")
def guias_escota(poses):
    """La guía de cada paso de la vuelta de escota (la delgada se mueve, la gruesa queda)."""
    from nudos.animar import _tramo_atado
    from nudos.dos_cuerdas import _cuerda_que_mueve, guia_cuerdas
    P = poses["vuelta-de-escota"]
    out = {}
    for A, B in zip(P, P[1:]):
        m = _cuerda_que_mueve(A, B)
        tr, _ = _tramo_atado(A.cuerdas[m], B.cuerdas[m])
        out[B.n] = (A, B, m, tr, guia_cuerdas(A, B, tr, m))
    return out


def test_juntar_reparte_largos_curvatura_y_manos(guias_escota):
    A, B, m, tr, guia = guias_escota[2]
    N, cortes = len(B.X), B.cortes
    for g in guia[:: max(1, len(guia) // 10)]:
        assert g.G.shape == (N, 3) and len(g.k) == N and len(g.largos) == N - 1
        assert g.curvatura.shape == (N - 2, 3) and g.largo_fijo
        # La gruesa, en la mano por su firme; la delgada, con las manos de su guía, corridas.
        assert cortes[0] in g.manos and np.all(g.manos < N)
    assert set(guia[0].manos[guia[0].manos >= cortes[1]] - cortes[1]) == set(tr.guia[0].manos)


def test_la_guia_parte_de_A_y_llega_a_B(guias_escota):
    for n, (A, B, m, tr, guia) in guias_escota.items():
        a, b = B.cortes[m], B.cortes[m + 1]
        assert np.allclose(guia[0].G[a:b], tr.x0)
        assert float(np.abs(guia[-1].G - B.X).max()) < 1e-9
        # La gruesa va de su pose A a la B, y sobre la mesa se mueve poco (es la que no se mueve):
        # solo sube donde la delgada pasa por debajo de ella.
        q = slice(B.cortes[1 - m], B.cortes[2 - m])
        assert np.allclose(guia[0].G[q], A.X[q])
        assert max(float(np.linalg.norm(g.G[q, :2] - A.X[q, :2], axis=1).max()) for g in guia) < 1.2


def test_los_cruces_entre_las_cuerdas_van_separados(guias_escota):
    """En cada cuadro de la guía, el tramo de encima de un cruce entre la gruesa y la delgada pasa
    sobre el de abajo al menos casi la suma de sus radios: así el motor no tiene que decidir de qué
    lado queda."""
    from nudos.dos_cuerdas import _cruces_entre
    for n, (A, B, m, tr, guia) in guias_escota.items():
        sep = 0.5 * sum(B.grosores)
        h, cortes = B.h, B.cortes
        s = np.arange(len(B.X)) * h
        peor = min((abs(np.interp(sa, s, g.G[:, 2]) - np.interp(sb, s, g.G[:, 2])) - sep
                    for g in guia for sa, sb, _ in _cruces_entre(g.G, h, cortes)), default=0.0)
        assert peor > -0.3, (n, peor)


def test_un_cruce_entre_cuerdas_al_reves_no_se_ata(poses):
    """Si el encima de un cruce entre las cuerdas cambia de A a B, atarlo pide que una atraviese a
    la otra: TrazadoError, antes del motor."""
    from nudos.dos_cuerdas import _referencia_entre, _seguir_entre
    from nudos.libre import TrazadoError
    P = poses["vuelta-de-escota"]
    A = P[-1]
    X = A.X.copy()
    sa, sb, enc = _referencia_entre(X, A.h, A.cortes)[0]
    Y = X.copy()
    s = np.arange(len(X)) * A.h
    i = int(round((sa if enc else sb) / A.h))
    Y[i - 2:i + 3, 2] -= 3.0   # el de encima, abajo
    with pytest.raises(TrazadoError):
        _seguir_entre([X, Y], A.h, A.cortes, X, Y, 1)


def test_el_foco_va_a_la_punta_de_la_cuerda_que_se_mueve(poses):
    """En la pausa, el foco va a la punta de la ficha de la cuerda que se movió (`video._foco_de`),
    y al atar, a su punta (`PoseCuerdas.punta`), no a la de la última cuerda de X."""
    from nudos.video import _foco_de
    P = poses["vuelta-de-escota"]
    B = P[1]                       # se mueve la delgada, la segunda
    a, b = B.tramo_ficha()
    assert B.cortes[1] <= a < b < B.cortes[2]
    assert np.allclose(_foco_de(B), B.X[b]) and B.punta == B.cortes[2] - 1
    R = poses["rizo"]
    C = next(p for p in R if p.mueve == 0)     # en el rizo, la izquierda se mueve en un paso
    a, b = C.tramo_ficha()
    assert 0 <= a < b < C.cortes[1] and C.punta == C.cortes[1] - 1


def test_el_cordino_gana_cuerda_por_sus_dos_firmes(poses):
    """El cordino del prusik termina en dos firmes: lo que gana en cada paso entra mitad por cada uno,
    así que el medio de lo resaltado (la gaza que da las vueltas) es siempre el mismo pedazo de
    cordino, y no hay cola que acostar."""
    P = poses["prusik"]
    k = P[0].nombres.index("cordino")
    medios = [0.5 * sum(p.cuerdas[k].resaltado) for p in P if p.cuerdas[k].resaltado is not None]
    assert max(medios) - min(medios) < 0.5
    for p in P:
        q = p.cuerdas[k]
        resto = (len(q.X) - 1) * q.h - q.largo
        assert q.cola == 0.0 and abs(q.o - resto / 2) < 1e-9
        # El segundo depósito sigue derecho al último tramo de la ficha.
        fuera = q.X[np.arange(len(q.X)) * q.h > q.o + q.largo + 1e-9]
        if len(fuera) > 2:
            d = np.diff(fuera[:, :2], axis=0)
            assert np.allclose(d[:-1, 0] * d[1:, 1] - d[:-1, 1] * d[1:, 0], 0.0, atol=1e-9)


# --------------------------------------------------------------------------
# El apretado del video (sin el motor)
# --------------------------------------------------------------------------
def test_el_apretado_se_revisa_con_las_cuerdas_de_la_ficha(modelos):
    """`animar_apretado` revisa los cuadros con los cortes y los grosores de la ficha: el tramo que va
    del final de una cuerda al comienzo de la otra no es cuerda. Con una cuerda, nada cambia."""
    from nudos.animar import _cuerdas_de_la_ficha
    from nudos.fisica.atar import comprobar
    final = modelos["vuelta-de-escota"].pasos[-1]
    c = _cuerdas_de_la_ficha(final)
    assert list(c["cortes"]) == [0, 269, 594] and list(c["grosores"]) == [1.5, 1.0]
    X = np.asarray(final.puntos, float)
    assert comprobar([X, X], None, **c) == []
    assert _cuerdas_de_la_ficha(construir(cargar("as-de-guia")).pasos[-1]) == {}


def test_el_video_aprieta_con_la_cola_y_no_con_una_bolsa(modelos, monkeypatch, tmp_path):
    """`video.atar` deja pasar al apretado la última pose con depósito o cola (el pescador termina con
    2 d de cola en cada cuerda), que `_apretado_en_la_pose` lleva, y da el VideoError con una bolsa.
    Antes de atar nada: `animar` no corre, y no lee ni escribe los cuadros guardados."""
    import types

    from nudos import animar, video

    class Llego(Exception):
        pass

    def no_atar(*a, **k):
        raise Llego
    monkeypatch.setattr(animar, "apretado_quieto", lambda m: False)
    monkeypatch.setattr(animar, "animar", no_atar)
    monkeypatch.setattr(video, "carpeta_cuadros", lambda slug: tmp_path)
    # Sin la huella del código: con un archivo del cierre guardado menos de cache.MARGEN antes de
    # arrancar (justo después de aplicar commits) daría el VideoError de «el código cambió».
    monkeypatch.setattr(video, "codigo_atar", lambda: "atar")
    with pytest.raises(Llego):
        video.atar(modelos["pescador"])
    P = poses_cuerdas(modelos["pescador"])
    con_bolsa = types.SimpleNamespace(cuerdas=[types.SimpleNamespace(o=0.0, cola=0.0, bolsa=(1.0, 2.0, 3.0))])
    monkeypatch.setattr(animar, "poses_atado", lambda m: [*P[:-1], con_bolsa])
    with pytest.raises(video.VideoError, match="bolsa"):
        video.atar(modelos["pescador"])


# Dos cuerdas derechas de 21 nodos (10 d) en la ficha: la primera con 1 d de depósito detrás del
# firme en la pose, la segunda con 2 d de cola acostada que dobla hacia y.
def _ficha_y_pose():
    import types
    h = 0.5
    t = np.arange(21) * h
    F = np.vstack([np.column_stack([t, np.zeros(21), np.full(21, 0.5)]),
                   np.column_stack([t, np.full(21, 5.0), np.full(21, 0.5)])])
    final = types.SimpleNamespace(n=7, h=h, puntos=F, reparto=types.SimpleNamespace(tramos=[(0, 20), (21, 41)]))
    dep = np.column_stack([[-1.0, -0.5], [0.0, 0.0], [0.5, 0.5]])
    q0 = types.SimpleNamespace(X=np.vstack([dep, F[:21]]), h=h, o=1.0, cola=0.0, bolsa=None)
    ang = np.linspace(0.3, 1.2, 4)
    cola = F[41] + np.column_stack([np.cumsum(np.cos(ang)) * h, np.cumsum(np.sin(ang)) * h, np.zeros(4)])
    q1 = types.SimpleNamespace(X=np.vstack([F[21:], cola]), h=h, o=0.0, cola=2.0, bolsa=None)
    return final, types.SimpleNamespace(cuerdas=[q0, q1])


def test_el_apretado_va_a_la_pose_con_su_deposito_y_su_cola():
    from nudos.animar import COLA_APRETAR, _apretado_en_la_pose
    final, pose = _ficha_y_pose()
    q0, q1 = pose.cuerdas
    F = final.puntos
    # El motor aprieta: el chicote de la segunda se corre 1 d en x, de a poco; el firme de la primera,
    # sostenido, no se mueve.
    estados = [F]
    for k in range(1, 11):
        Y = F.copy()
        Y[21:, 0] += 0.1 * k * np.linspace(0, 1, 21)
        estados.append(Y)
    out = _apretado_en_la_pose(estados, final, pose)
    assert len(out) == len(estados) and all(x.shape == (23 + 25, 3) for x in out)
    assert np.array_equal(out[0], np.vstack([q0.X, q1.X]))
    for Y, X in zip(estados, out):
        assert np.allclose(X[:2], q0.X[:2])                     # el depósito, quieto con el firme
        assert np.allclose(X[2:23], Y[:21]) and np.allclose(X[23:44], Y[21:])   # la ficha, la del motor
    # Al final, la cola sale derecha del chicote, en la dirección de su último tramo, a su largo.
    Y, X = estados[-1], out[-1]
    t = (Y[41, :2] - Y[40, :2]) / np.linalg.norm(Y[41, :2] - Y[40, :2])
    u = np.arange(1, 5) * 0.5
    assert np.allclose(X[44:, :2], Y[41, :2] + u[:, None] * t)
    assert np.allclose(X[44:, 2], 0.5)
    # Al empezar, es la cola acostada de la pose, corrida con el chicote.
    i = 1
    assert 0 < (i / 10) < COLA_APRETAR
    assert not np.allclose(out[i][44:], X[44:])


def test_sin_nada_de_mas_el_apretado_no_cambia():
    import types

    from nudos.animar import _apretado_en_la_pose
    final, pose = _ficha_y_pose()
    sin = types.SimpleNamespace(cuerdas=[types.SimpleNamespace(X=final.puntos[:21], h=0.5, o=0.0, cola=0.0, bolsa=None),
                                         types.SimpleNamespace(X=final.puntos[21:], h=0.5, o=0.0, cola=0.0, bolsa=None)])
    estados = [final.puntos, final.puntos + 0.1]
    assert _apretado_en_la_pose(estados, final, sin) is estados
    pose.cuerdas[1].bolsa = (1.0, 2.0, 0.5)
    with pytest.raises(ValueError):
        _apretado_en_la_pose(estados, final, pose)


@pytest.mark.parametrize("slug", DOS)
def test_la_pose_sale_de_su_ficha_en_el_apretado(poses, modelos, slug):
    """Con el apretado quieto (los dos estados, la ficha del último paso), lo que da
    `_apretado_en_la_pose` es la última pose del video tal cual: el depósito, la ficha en los σ de la pose
    y la cola acostada."""
    from nudos.animar import _apretado_en_la_pose
    final, P = modelos[slug].pasos[-1], poses[slug][-1]
    F = np.asarray(final.puntos, float)
    out = _apretado_en_la_pose([F, F.copy()], final, P)
    assert len(out[-1]) == len(P.X)
    assert np.allclose(out[-1], P.X, atol=1e-9)


def _dos_derechas(n=61, h=0.5, dy=0.05):
    """Dos cuerdas derechas de n nodos en la mesa, casi una encima de la otra en la proyección."""
    t = np.arange(n) * h
    G = np.vstack([np.column_stack([t, np.zeros(n), np.full(n, 0.5)]),
                   np.column_stack([t, np.full(n, dy), np.full(n, 0.5)])])
    return G, np.array([0, n, 2 * n]), n * h


def test_dos_cruces_del_mismo_par_de_tramos_no_se_suben_uno_al_otro():
    """Las dos cuerdas casi paralelas se cruzan dos veces a 0,6 d, la segunda encima en uno y la primera
    en el otro (el paso 3 del rizo, a la mitad). Sin límite, cada subida levantaba el punto de abajo
    de la otra, y la guía llegaba a 15 d."""
    from nudos.dos_cuerdas import _alturas_entre
    G, cortes, L = _dos_derechas()
    cruces = [(10.0, L + 10.0, 0.3, False, 1.0), (10.6, L + 10.6, 0.3, True, 1.0)]
    z = _alturas_entre(G, 0.5, cortes, [1.0, 1.0], cruces, 1.0)
    assert z.max() < 0.5 + 2 * (1.0 + 1.0)


def test_el_sandwich_entre_dos_pasadas_sube_ancho():
    """La primera pasa bajo un tramo de la segunda y, a 0,5 d, sobre otro tramo de ella, a 20 d por su
    largo (el pescador doble 3): es otra pasada, así que la subida sobre ese tramo no se achica."""
    from nudos.dos_cuerdas import _alturas_entre
    G, cortes, L = _dos_derechas()
    cruces = [(10.0, L + 10.0, 0.9, False, 1.0), (10.5, L + 30.0, 0.9, True, 1.0)]
    z = _alturas_entre(G, 0.5, cortes, [1.0, 1.0], cruces, 1.0)
    s = np.arange(len(G)) * 0.5
    assert z[np.argmin(np.abs(s - 12.0))] > 1.0      # a 1,5 d del cruce sigue subida


def test_lo_que_sube_un_cruce_no_salta_ni_baja_de_lo_pedido():
    from nudos.dos_cuerdas import _sin_saltos
    sube = np.zeros((12, 3))
    sube[5, 0] = 3.0            # un cruce nace y muere en un cuadro
    sube[3:9, 1] = 0.2          # uno que ya cambia despacio
    out = _sin_saltos(sube, 0.35)
    assert np.all(out >= sube)
    assert np.abs(np.diff(out, axis=0)).max() <= 0.35 + 1e-12
    assert np.allclose(out[:, 1], sube[:, 1]) and np.allclose(out[:, 2], 0.0)
    assert out[5, 0] == 3.0 and out[4, 0] == pytest.approx(2.65)


def test_la_guia_sube_la_quieta_sin_saltos_y_con_una_mano(guias_escota):
    """Lo que la guía sube la gruesa (la quieta) para que la delgada pase por debajo no salta de un
    cuadro al siguiente, y donde sube del todo la tira un resorte de mano (RESORTE_LEVANTA). La
    delgada, la que se mueve, lleva los resortes de su guía."""
    from nudos.animar import RESORTE
    from nudos.dos_cuerdas import LEVANTA_LLENO, RESORTE_LEVANTA, SALTO_ALTURAS, _quieta
    levantada = False
    for n, (A, B, m, tr, guia) in guias_escota.items():
        a, b = B.cortes[m], B.cortes[m + 1]
        q = np.r_[0:a, b:len(B.X)]
        z = np.array([g.G[q, 2] for g in guia])
        assert np.abs(np.diff(z, axis=0)).max() < SALTO_ALTURAS + 0.15, n
        for g, t in zip(guia, tr.guia):
            assert np.allclose(g.k[a:b], t.k)
        llega = tr.fases["asentar"][0] - 1
        quieta = _quieta(A.cuerdas[1 - m], B.cuerdas[1 - m], len(guia), llega, lambda f: RESORTE)
        for f in range(1, llega):
            arriba = guia[f].G[q, 2] - quieta[f].G[:, 2] >= LEVANTA_LLENO
            if arriba.any():
                levantada = True
                assert np.all(guia[f].k[q][arriba] >= RESORTE_LEVANTA - 1e-9)
            assert np.all(guia[f].k[q] >= RESORTE - 1e-9)
    assert levantada


def test_lo_que_se_mete_una_cuerda_en_otra():
    """`_se_mete` da lo más que la guía mete una cuerda en otra (la suma de los radios menos la
    distancia), no lo que se acerca una cuerda a sí misma."""
    import types

    from nudos.dos_cuerdas import _se_mete
    G, cortes, _ = _dos_derechas(n=21, dy=1.25)
    lejos = types.SimpleNamespace(G=G)
    cerca = types.SimpleNamespace(G=G.copy())
    cerca.G[21:, 1] = 0.4                       # a 0,4 d: se meten 0,85 con grosores 1,5 y 1
    assert _se_mete([lejos], cortes, [1.0, 1.0]) == 0.0
    assert _se_mete([lejos, cerca], cortes, [1.5, 1.0]) == pytest.approx(0.85)
    sola = types.SimpleNamespace(G=np.vstack([G[:21], G[:21] + [0.0, 0.0, 0.3]]))
    assert _se_mete([sola], np.array([0, 42]), [1.0]) == 0.0


def _que_mueve(monkeypatch, modo, mete):
    """`_tramo_que_mueve` con la guía de mentira: la de `animar` da un tramo en `modo`, y la guía de
    las dos cuerdas mete una en la otra `mete` d. Anota qué se llamó."""
    import types

    from nudos import animar, dos_cuerdas
    llamadas = []
    G, cortes, _ = _dos_derechas(n=21, dy=1.0 - mete)

    def tramo(modo_):
        return types.SimpleNamespace(modo=modo_)
    monkeypatch.setattr(animar, "_tramo_atado", lambda a, b, s, v: (llamadas.append("atado"), (tramo(modo), True))[1])
    monkeypatch.setattr(animar, "_tramo_largo_enhebrar",
                        lambda a, b, s, lento: (llamadas.append(("enhebrar", lento)), tramo(modo))[1])
    monkeypatch.setattr(animar, "_tramo_largo_punta",
                        lambda a, b, s, lento: (llamadas.append(("punta", lento)), tramo("punta"))[1])
    monkeypatch.setattr(dos_cuerdas, "guia_cuerdas",
                        lambda A, B, tr, m: (llamadas.append("guía"), [types.SimpleNamespace(G=G)])[1])
    P = types.SimpleNamespace(cuerdas=("a", "b"), cortes=cortes, grosores=(1.0, 1.0))
    return dos_cuerdas._tramo_que_mueve, P, llamadas


def test_el_lazo_que_barre_la_otra_cuerda_va_por_el_aire(monkeypatch):
    """El lazo que mete la otra cuerda más de LAZO_METE va por el aire (`_tramo_largo_punta`), también
    al repetir con el final de tirar más lento; el que no la mete tanto se queda (el pescador doble 2
    y 5, 0,27 y 0,29 d)."""
    from nudos.dos_cuerdas import LAZO_METE
    f, P, llamadas = _que_mueve(monkeypatch, "lazo", 0.9)
    tr, tira = f(P, P, 0)
    assert (tr.modo, tira) == ("punta", True)
    assert llamadas == ["atado", "guía", ("punta", 0.0)]
    llamadas.clear()
    tr, _ = f(P, P, 0, lento=0.4)
    assert tr.modo == "punta" and llamadas == [("enhebrar", 0.4), "guía", ("punta", 0.4)]
    f, P, llamadas = _que_mueve(monkeypatch, "lazo", 0.29)
    assert 0.29 < LAZO_METE
    assert f(P, P, 0)[0].modo == "lazo" and llamadas == ["atado", "guía"]


@pytest.mark.parametrize("modo", ["punta", "mano", "barrido"])
def test_lo_que_no_es_lazo_no_se_mira(monkeypatch, modo):
    """Solo el lazo se cambia: lo demás sale como de `animar._tramo_atado`, sin rehacer la guía."""
    f, P, llamadas = _que_mueve(monkeypatch, modo, 0.9)
    assert f(P, P, 1)[0].modo == modo and llamadas == ["atado"]
