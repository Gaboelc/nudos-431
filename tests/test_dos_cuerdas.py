"""Los nudos de dos cuerdas en el video (nudos/dos_cuerdas.py, tasks/t/dos-cuerdas.md, fase 1): las
poses con cada cuerda por separado, la revisión por cuerda y el dibujo con dos grosores y dos
colores. Sin el motor ni Blender: los modelos salen del caché."""
import json

import numpy as np
import pytest

from nudos.construir import construir
from nudos.dos_cuerdas import comprobar_cuerdas, cruces_al_reves, es_de_varias, poses_cuerdas
from nudos.dos_cuerdas_dibujo import (cuerdas_del_cuadro, escena_cuerdas, lote, partir, piezas, preparar_mallas,
                                      reparto_video, resaltado_de)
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


@pytest.mark.parametrize("slug", DOS)
def test_ninguna_pose_trae_un_salto_ni_una_cuerda_estirada(poses, slug):
    """El rizo de la atada del 15 dic: en la pose del paso 1, la cola de la derecha empezaba 0,83 d sobre la punta
    (`_cola_encima`), en un tramo de 4,5 h, y el motor la soltaba estirando la derecha 1,4 % en el paso 2. Hoy lo
    más largo es un tramo de 1,2 h, en el pescador doble 5 (`_colas_quietas`)."""
    for p in poses[slug]:
        for nombre, q in zip(p.nombres, p.cuerdas):
            tramos = np.linalg.norm(np.diff(q.X, axis=0), axis=1) / q.h
            assert tramos.max() < 1.5, (p.n, nombre, int(np.argmax(tramos)), round(float(tramos.max()), 2))
            assert tramos.mean() < 1.005, (p.n, nombre)


def test_la_cola_que_pasa_encima_sale_de_la_punta_y_no_toca_la_otra(poses):
    """En el paso 1 del rizo, la cola de la derecha pasa encima de la izquierda (`_cola_encima`): sale de la
    punta de su ficha a su altura, sube y pasa sobre la izquierda sin tocarla (la suma de los radios)."""
    p = poses["rizo"][0]
    q, otra = p.cuerdas[1], p.cuerdas[0]
    a, b = q.tramo_ficha()
    assert np.linalg.norm(q.X[b + 1] - q.ficha[-1]) < 1.05 * q.h
    cola = q.X[b + 1:]
    assert cola[:, 2].max() > q.ficha[-1, 2] + 0.9          # pasa por encima
    d = np.linalg.norm(cola[:, None, :] - otra.X[None, :, :], axis=2)
    assert d.min() >= 0.98 * 0.5 * sum(p.grosores), round(float(d.min()), 3)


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


def test_la_cola_del_pescador_doble_va_en_u_junto_al_nudo(poses):
    """La cola larga del pescador doble va en U junto al nudo (`dos_cuerdas._cola_u_entre`), dentro del nudo
    terminado más COLA_U_MARGEN, visto desde arriba, y no pasa a menos de COLA_JUNTO de la otra cuerda. Solo
    antes del primer paso de cada cuerda; después, la cola sigue derecha.
    Acostada derecha, la de la crema salía 27 d del nudo en las pausas 1 a 4, y la punta viajaba 225 d en el
    paso 5 (69 d en U)."""
    from nudos.animar import COLA_JUNTO, COLA_U_MARGEN
    P = poses["pescador-doble"]
    fin = np.vstack([q.ficha[:, :2] for q in P[-1].cuerdas])
    lo, hi = fin.min(axis=0) - COLA_U_MARGEN, fin.max(axis=0) + COLA_U_MARGEN
    for p, k in [(P[0], 0)] + [(P[i], 1) for i in range(4)]:   # la azul en la pausa 1, la crema en las 1 a 4
        q = p.cuerdas[k]
        C = q.X[np.arange(len(q.X)) * q.h > q.fin + 1e-9]
        assert np.all((C[:, :2] >= lo - 1e-6) & (C[:, :2] <= hi + 1e-6)), (p.n, q.cola)
        otra = p.cuerdas[1 - k].X
        d = np.linalg.norm(C[:, None, :2] - otra[None, :, :2], axis=2).min()
        assert d >= COLA_JUNTO - 1e-6, (p.n, k, d)
    # La azul en la pausa 2, ya atada en el paso 2, sigue derecha.
    q = P[1].cuerdas[0]
    C = q.X[np.arange(len(q.X)) * q.h > q.fin + 1e-9]
    assert C[:, 0].max() > hi[0]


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
    así que el medio de la gaza es siempre el mismo pedazo de cordino, y no hay cola que acostar."""
    P = poses["prusik"]
    k = P[0].nombres.index("cordino")
    medios = [p.cuerdas[k].o + 0.5 * p.cuerdas[k].largo for p in P]
    assert max(medios) - min(medios) < 0.5
    # Y ahí está el medio de la gaza: lejos de los dos firmes, y entre las dos mitades del nudo.
    assert all(abs(q.X[int(round(s / q.h)), 1]) < 0.3 for s, q in zip(medios, (p.cuerdas[k] for p in P)))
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
    y la cola acostada. Los estados llegan con los tramos derechos, como los da `animar_apretado` (el prusik)."""
    from nudos.animar import _apretado_en_la_pose
    from nudos.dos_cuerdas import con_tramos_derechos
    final, P = modelos[slug].pasos[-1], poses[slug][-1]
    F = con_tramos_derechos(modelos[slug].spec, np.asarray(final.puntos, float), final.reparto.tramos)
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


def test_la_cuerda_quieta_es_un_tubo_que_empuja_afuera():
    """La otra cuerda como anfitrión de la guía (`CuerdaQuieta`): un tubo a lo largo de la quieta, de
    radio la suma de los dos radios. `penetracion` es lo más que algo entra en él, y `empujar` saca solo
    lo que se le pide, hasta su borde."""
    from types import SimpleNamespace

    from nudos.dos_cuerdas import CuerdaQuieta
    h = 0.2
    x = np.arange(0.0, 10.0 + 1e-9, h)
    quieta = np.column_stack([x, np.zeros_like(x), np.full_like(x, 0.5)])
    otra = quieta + np.array([0.0, 5.0, 0.0])
    B = SimpleNamespace(cuerdas=[SimpleNamespace(X=quieta), SimpleNamespace(X=otra)], grosores=[1.0, 0.6], h=h)
    tubo = CuerdaQuieta(B, 1)                          # se mueve la 1: el tubo es la 0, de radio 0,8
    assert tubo.penetracion([[5.0, 0.3, 0.5]]) == pytest.approx(0.5, abs=1e-6)
    assert tubo.penetracion([[5.0, 2.0, 0.5], [5.0, 0.0, 1.4]]) == 0.0
    X = np.array([[5.0, 0.3, 0.5], [5.0, 0.2, 0.5], [5.0, 3.0, 0.5]])
    tubo.empujar(X, np.array([True, False, True]))
    assert X[0] == pytest.approx([5.0, 0.8, 0.5], abs=1e-6)
    assert X[1] == pytest.approx([5.0, 0.2, 0.5]) and X[2] == pytest.approx([5.0, 3.0, 0.5])


def test_lo_metido_entre_cuerdas_cuenta_solo_lo_guiado():
    """`_metido`: lo más que una cuerda entra en otra en la guía, entre nodos con resorte; lo suelto (k 0)
    lo lleva el motor y no cuenta."""
    from types import SimpleNamespace

    from nudos.dos_cuerdas import _metido
    G = np.array([[0, 0, 0], [1, 0, 0], [2, 0, 0], [0, 0.4, 0], [1, 5, 0], [2, 5, 0]], float)
    cortes, grosores = np.array([0, 3, 6]), [1.0, 1.0]
    assert _metido([SimpleNamespace(G=G, k=np.ones(6))], cortes, grosores) == pytest.approx(0.6)
    k = np.ones(6)
    k[3] = 0.0
    assert _metido([SimpleNamespace(G=G, k=k)], cortes, grosores) == 0.0


def _paso(P, n):
    i = [p.n for p in P].index(n)
    return P[i - 1], P[i]


def test_el_lazo_que_se_mete_en_la_otra_cuerda_la_toma_de_anfitrion(poses):
    """En el paso 2 del pescador, el lazo de la crema se mete 0,9 d en la azul y deja la vuelta alrededor
    de ella en la pierna suelta: al tirar, la crema se le subía encima. Con la azul de anfitrión, la punta
    va por el aire y enhebra. En el paso 5 del pescador doble, el lazo apenas toca la otra cuerda
    (0,3 d) y se queda: ese nudo ya ata entero."""
    from nudos.dos_cuerdas import LAZO_METE, CuerdaQuieta, _cuerda_que_mueve, _tramo_que_mueve
    A, B = _paso(poses["pescador"], 2)
    tr, tira, quieta = _tramo_que_mueve(A, B, _cuerda_que_mueve(A, B))
    assert isinstance(quieta, CuerdaQuieta)
    assert tr.modo == "punta" and "aire" in tr.fases and tira
    A, B = _paso(poses["pescador-doble"], 5)
    tr, tira, quieta = _tramo_que_mueve(A, B, _cuerda_que_mueve(A, B))
    assert tr.modo == "lazo" and quieta is None and LAZO_METE == 0.5


def test_los_cruces_de_lo_suelto_no_se_siguen():
    """`_seguir_entre` con `sueltos`: un cruce en que la cuerda que se mueve va suelta (k 0 en su guía)
    no se sigue ni se levanta: su lugar en la guía es el de B, no uno real. En el paso 5 del rizo hacía
    un par de cruces con el encima distinto."""
    from nudos.dos_cuerdas import _seguir_entre
    h = 0.5
    x = np.arange(-5.0, 5.0 + 1e-9, h)
    quieta = np.column_stack([x, np.zeros_like(x), np.full_like(x, 0.5)])
    mueve = np.column_stack([np.zeros_like(x), x, np.full_like(x, 1.5)])
    G = np.vstack([quieta, mueve])
    cortes = np.array([0, len(x), 2 * len(x)])
    Gs = [G, G, G]
    assert all(len(c) == 1 for c in _seguir_entre(Gs, h, cortes, G, G, 1))
    sueltos = np.zeros(len(G), bool)
    sueltos[len(x):] = True
    assert all(len(c) == 0 for c in _seguir_entre(Gs, h, cortes, G, G, 1, [sueltos] * 3))


def test_lo_suelto_se_recoge_desde_que_va_mas_bajo():
    """`_recoge`: al tirar, el cuadro en que lo suelto de la cuerda que se mueve va más bajo antes de
    que el motor lo suba más, y esa cuerda del motor en él (solo sus nodos)."""
    from types import SimpleNamespace

    from nudos.dos_cuerdas import _recoge
    n, F = 4, 6
    cortes = np.array([0, 3, 3 + n])
    k = np.array([5.0, 0.0, 0.0, 5.0])
    tr = SimpleNamespace(fases={"tirar": (1, 5)}, guia=[SimpleNamespace(k=k) for _ in range(F)])
    alto = [0.0, 1.0, 0.4, 0.8, 3.0, 0.5]       # lo suelto baja en el 2 y sube hasta el 4
    X = []
    for z in alto:
        Y = np.zeros((3 + n, 3))
        Y[3 + 1:3 + 3, 2] = z
        X.append(Y)
    f, Xf = _recoge(tr, SimpleNamespace(X=X), cortes, 1)
    assert f == 2 and Xf.shape == (n, 3) and Xf[1, 2] == 0.4
    tr.guia = [SimpleNamespace(k=np.full(n, 5.0)) for _ in range(F)]
    assert _recoge(tr, SimpleNamespace(X=X), cortes, 1) is None


def test_la_mano_que_se_mete_en_la_otra_cuerda_la_toma_de_anfitrion(poses):
    """En el paso 5 del rizo, la mano acomodaba la derecha nodo a nodo de lado contra la izquierda: con
    la izquierda de anfitrión, la punta enhebra. El paso 2, que no se mete, sigue con la mano."""
    from nudos.dos_cuerdas import CuerdaQuieta, _cuerda_que_mueve, _tramo_que_mueve
    A, B = _paso(poses["rizo"], 5)
    tr, _, quieta = _tramo_que_mueve(A, B, _cuerda_que_mueve(A, B))
    assert isinstance(quieta, CuerdaQuieta) and tr.modo == "punta"
    A, B = _paso(poses["rizo"], 2)
    tr, _, quieta = _tramo_que_mueve(A, B, _cuerda_que_mueve(A, B))
    assert quieta is None and tr.modo == "mano"


@pytest.mark.parametrize("anfitrion", [True, False])
def test_las_medidas_dicen_si_se_recogio_lo_suelto(poses, monkeypatch, anfitrion):
    """`medidas["recoger"]` de `animar_cuerdas`: con la otra cuerda de anfitrión, si el primer intento no
    llega a la pose, desde qué cuadro se guió lo suelto y si se quedó con ese intento; sin anfitrión,
    None. Con un motor de mentira, que no llega la primera vez y llega la segunda."""
    from types import SimpleNamespace

    import nudos.animar as animar
    import nudos.dos_cuerdas as dc
    import nudos.fisica.atar as atar
    A, B = _paso(poses["rizo"], 5)
    m = dc._cuerda_que_mueve(A, B)
    a, b = B.cortes[m], B.cortes[m + 1]
    k = np.full(b - a, 5.0)
    k[: (b - a) // 2] = 0.0
    tr = SimpleNamespace(modo="punta", fases={"tirar": (1, 3), "asentar": (4, 4)}, x0=A.cuerdas[m].X,
                         guia=[SimpleNamespace(k=k) for _ in range(5)])
    tr5 = SimpleNamespace(**{**vars(tr), "modo": "punta"})
    intentos = []

    def seguir(x0, guia, solido, cortes=None, grosores=None, desde=None):
        if desde is not None:
            return desde
        intentos.append(len(intentos))
        lejos = 1.0 if len(intentos) == 1 else 0.0
        return SimpleNamespace(X=[B.X + np.array([0.0, lejos, 0.0]) for _ in range(5)], esperas=0, newton=0,
                               medio=None)

    monkeypatch.setattr(dc, "_tramo_que_mueve",
                        lambda A, B, m, vuelta=False: (tr, False, dc.CuerdaQuieta(B, m) if anfitrion else None))
    monkeypatch.setattr(dc, "guia_cuerdas", lambda A, B, tr, m, sin_sueltos=False, corre=False: list(range(5)))
    monkeypatch.setattr(animar, "_tramo_largo_enhebrar", lambda *a, **kw: tr5)
    monkeypatch.setattr(atar, "seguir", seguir)
    monkeypatch.setattr(atar, "comprobar", lambda *a, **kw: [])
    r = dc.animar_cuerdas(A, B)
    if anfitrion:
        assert r.medidas["recoger"] == {"desde": 1, "sirvio": True} and len(intentos) == 2
        assert r.medidas["distancia_final"] == 0.0
    else:
        assert r.medidas["recoger"] is None and len(intentos) == 1
    # Ninguna cuerda queda estirada: ni el reintento de la punta que alcanza ni el de la quieta que corre.
    assert r.medidas["alcanza"] is None and r.medidas["corre"] is None


@pytest.mark.parametrize("sirve", [True, False])
def test_la_quieta_estirada_se_ata_otra_vez_dejandola_correr(poses, monkeypatch, sirve):
    """`animar_cuerdas`: si la cuerda quieta queda estirada más del ±0,5 %, se ata otra vez con la guía que la deja
    correr (`guia_cuerdas` con `corre`), y se queda con ese intento si la estira menos. `medidas["corre"]` dice
    cuánto corrió su punta, si sirvió y los números de los dos intentos, también del que se descarta (en el paso 2
    del pescador, `corre` no sirvió y no se sabía por qué). Con un motor de mentira que estira la quieta 1 % la
    primera vez y, la segunda, nada o 2 %."""
    from types import SimpleNamespace

    import nudos.dos_cuerdas as dc
    import nudos.fisica.atar as atar
    A, B = _paso(poses["pescador"], 2)
    m = dc._cuerda_que_mueve(A, B)
    j = 1 - m
    a, b = B.cortes[j], B.cortes[j + 1]
    n = B.cortes[m + 1] - B.cortes[m]
    tr = SimpleNamespace(modo="punta", fases={"asentar": (4, 4)}, x0=A.cuerdas[m].X,
                         guia=[SimpleNamespace(k=np.ones(n)) for _ in range(5)])
    pedidos = []

    def guia_cuerdas(A, B, tr, m, sin_sueltos=False, corre=False):
        pedidos.append(corre)
        G = B.X.copy()
        if corre:
            G[a] += np.array([0.4, 0.0, 0.0])
        return [SimpleNamespace(G=G) for _ in range(5)]

    def seguir(x0, guia, solido, cortes=None, grosores=None, desde=None):
        if desde is not None:
            return desde
        X = B.X.copy()
        if not pedidos[-1]:
            X[a:b] = X[a] + (X[a:b] - X[a]) * 1.01
        elif not sirve:
            X[a:b] = X[a] + (X[a:b] - X[a]) * 1.02
        return SimpleNamespace(X=[B.X] + [X for _ in range(4)], esperas=0, newton=0, medio=None)

    monkeypatch.setattr(dc, "_tramo_que_mueve", lambda A, B, m, vuelta=False: (tr, False, None))
    monkeypatch.setattr(dc, "guia_cuerdas", guia_cuerdas)
    monkeypatch.setattr(atar, "seguir", seguir)
    monkeypatch.setattr(atar, "comprobar", lambda *a, **kw: [])
    r = dc.animar_cuerdas(A, B)
    assert pedidos == [False, True]
    corre = r.medidas["corre"]
    assert corre["cuanto"] == 0.4 and corre["sirvio"] is sirve and r.medidas["alcanza"] is None
    antes, intento = corre["antes"], corre["intento"]
    assert antes["largo"][j][1] == pytest.approx(1.01, abs=2e-3) and antes["peor_cuadro"][j] == 1
    assert intento["largo"][j][1] == pytest.approx(1.0 if sirve else 1.02, abs=2e-3)
    assert antes["fallas"] >= 1 and antes["distancia"] > 0.0
    if sirve:
        assert intento["fallas"] == 0 and intento["distancia"] == 0.0
    else:
        assert intento["fallas"] >= antes["fallas"] and intento["distancia"] > antes["distancia"]
    assert all(0.995 <= v <= 1.005 for v in r.medidas["largo"][j]) == sirve


def test_con_corre_la_quieta_sube_mas_despacio():
    """`_suavizar_subidas`: sin saltos de más de SALTO_ALTURAS por cuadro y, con `corre`, la quieta a lo más
    SALTO_CORRE: empieza a subir antes y nunca queda por debajo de lo pedido. La que se mueve, igual con o sin
    `corre`. En el paso 2 del pescador, la azul subía 2,3 d en 12 cuadros y el motor la estiraba al correr."""
    from nudos.dos_cuerdas import SALTO_ALTURAS, SALTO_CORRE, _suavizar_subidas
    F, N = 120, 6
    sube = np.zeros((F, N))
    sube[70:80, :] = 2.48                           # un cruce que pide 2,48 d de golpe en los cuadros 70 a 79
    quieta = np.array([True, True, True, False, False, False])
    hoy, corre = _suavizar_subidas(sube, quieta, False), _suavizar_subidas(sube, quieta, True)
    for out, s_q in ((hoy, SALTO_ALTURAS), (corre, SALTO_CORRE)):
        assert np.all(out >= sube - 1e-12)
        assert np.abs(np.diff(out[:, quieta], axis=0)).max() <= s_q + 1e-12
        assert np.abs(np.diff(out[:, ~quieta], axis=0)).max() <= SALTO_ALTURAS + 1e-12
    assert np.array_equal(corre[:, ~quieta], hoy[:, ~quieta])
    empieza = [int(np.argmax(out[:, 0] > 0)) for out in (hoy, corre)]
    assert empieza == [70 - int(2.48 // SALTO_ALTURAS), 70 - int(2.48 // SALTO_CORRE)]


def test_la_quieta_que_se_levanta_conserva_su_largo():
    """`_corre`: la cuerda quieta levantada por la guía queda con el largo que tiene sin levantar, y lo pone la
    punta más cercana a la subida, que corre por su camino; la otra punta y lo de más allá de la subida quedan."""
    from nudos.dos_cuerdas import _corre
    h, N = 0.2, 101
    Q0 = np.column_stack([np.arange(N) * h, np.zeros(N), np.full(N, 0.5)])

    def largo(Q):
        return float(np.sum(np.linalg.norm(np.diff(Q, axis=0), axis=1)))
    for centro, corre, queda in ((4.0, 0, -1), (16.0, -1, 0)):     # la subida, cerca del firme o de la otra punta
        Q = Q0.copy()
        Q[:, 2] += 2.0 * np.exp(-((Q0[:, 0] - centro) / 1.0) ** 2)
        R = _corre(Q0, Q)
        assert largo(Q) > largo(Q0) + 0.5
        assert largo(R) == pytest.approx(largo(Q0), rel=0.005)     # el ±0,5 % del motor; lo curvo acorta un poco
        assert np.allclose(R[queda], Q[queda])
        assert np.linalg.norm(R[corre] - Q0[corre]) == pytest.approx(largo(Q) - largo(Q0), rel=0.05)
        lejos = np.abs(Q0[:, 0] - centro) > 4.0
        lado = (Q0[:, 0] > centro) if corre == 0 else (Q0[:, 0] < centro)
        assert np.allclose(R[lejos & lado], Q[lejos & lado], atol=1e-9)
    # Sin subida, igual.
    assert np.array_equal(_corre(Q0, Q0), Q0)


def test_la_punta_del_aire_va_a_lo_que_le_alcanza_la_cuerda():
    """`_que_alcance`: mientras va por el aire, la punta guiada no se aleja del último nodo guiado de la pierna más
    que ALCANZA de la cuerda suelta entre los dos; fuera del aire, y si alcanza, la guía no cambia."""
    from dataclasses import dataclass

    from nudos.dos_cuerdas import ALCANZA, _que_alcance
    from nudos.fisica.atar import CuadroGuia
    h, N = 0.2, 40
    k = np.zeros(N)
    k[:10], k[35:] = 5.0, 5.0                      # guiados 0..9 y 35..39; sueltos 10..34 (25 tramos: 5 d)

    def cuadro(lejos):
        G = np.column_stack([np.arange(N) * h, np.zeros(N), np.full(N, 0.5)])
        G[35:, 0] = 1.8 + 26 * h + lejos + np.arange(5) * h   # la punta, `lejos` más allá de la cuerda recta
        return CuadroGuia(G=G, k=k.copy(), manos=np.array([39]), largos=np.full(N - 1, h), curvatura=None)
    guia = [cuadro(-1.0), cuadro(3.0), cuadro(1.0), cuadro(3.0)]

    @dataclass
    class T:
        guia: list
        fases: dict
    nuevo = _que_alcance(T(guia, {"aire": (0, 2), "enhebrar": (3, 3)}), h)
    for f, c in enumerate(nuevo.guia):
        d = float(np.linalg.norm(c.G[35] - c.G[9]))
        if f in (1, 2):
            assert d == pytest.approx(ALCANZA * 26 * h)
            assert np.allclose(c.G[36:] - c.G[35], guia[f].G[36:] - guia[f].G[35])   # la punta, entera
            assert np.array_equal(c.G[:35], guia[f].G[:35])
        else:
            assert c is guia[f]                     # alcanza (0) o no va por el aire (3)
    assert guia[1].G[35, 0] == pytest.approx(1.8 + 26 * h + 3.0)    # el tramo de antes no cambia
    assert _que_alcance(T([cuadro(-1.0)], {"aire": (0, 0)}), h) is None
    assert _que_alcance(T(guia, {"enhebrar": (0, 3)}), h) is None


def test_la_toma_de_un_paso_encuadra_solo_la_cuerda_que_se_mueve(poses):
    """`video._poses_de_la_toma`: la pose de antes encuadra la cuerda que se mueve en el paso. En el pescador
    doble, en los pasos 2 y 5 la de antes llevaba la otra, y los nodos de la toma iban de una cuerda a la otra:
    entraban el depósito y la cola de las dos, y la cámara quedaba a 192 y 159 d (Gabriel, 17 dic)."""
    from nudos.video import _nudo_del_video, _poses_de_la_toma, _sigma_primer_cruce
    P = {p.n: p for p in poses["pescador-doble"]}
    for n in sorted(P)[1:]:
        pa, pb = _poses_de_la_toma(P, n)
        k = pb.mueve
        if k is None:
            continue
        a, b = pb.cortes[k], pb.cortes[k + 1]
        sB = _sigma_primer_cruce(pb)
        for p in (pa, pb):
            i0, i1 = _nudo_del_video(p, sB)
            assert a <= i0 <= i1 < b, (n, i0, i1, a, b)
        assert np.array_equal(pa.X, P[n - 1].X)
    assert P[1].mueve != P[2].mueve and P[4].mueve != P[5].mueve


# --------------------------------------------------------------------------
# La gaza del prusik (Gabriel, 17 dic: «Sí, así»)
# --------------------------------------------------------------------------
# El 22 dic, Gabriel vio que ese prusik se desataba: el corregido se ata pasando los tramos por dentro de la gaza, y no
# moviendo solo la gaza (specs/prusik.yaml). `guia_gaza` no lo sabe hacer: el video del prusik espera otro movimiento.
MOVIMIENTO_VIEJO = pytest.mark.skip(reason="el prusik corregido se ata moviendo los tramos: falta su movimiento (22 dic)")


def test_solo_el_cordino_del_prusik_es_una_gaza(poses):
    from nudos.dos_cuerdas import es_gaza
    gazas = {(slug, p.n) for slug, P in poses.items() for p in P[1:] if p.mueve is not None and es_gaza(p, p.mueve)}
    assert gazas == {("prusik", 2), ("prusik", 3), ("prusik", 4)}


@MOVIMIENTO_VIEJO
@pytest.mark.parametrize("n", [2, 3, 4])
def test_la_mano_lleva_la_gaza_por_encima_detras_y_debajo_de_la_gruesa(poses, n):
    """La mano pasa por encima de la gruesa, baja detrás de ella, vuelve por debajo y llega a la pose B; lo
    guiado del cordino no entra en la gruesa ni se estira, y el último cuadro de la guía es la pose B."""
    from nudos.dos_cuerdas import guia_gaza
    P = {p.n: p for p in poses["prusik"]}
    A, B = P[n - 1], P[n]
    m = B.mueve
    g = 1 - m
    guia, fases, med = guia_gaza(A, B, m)
    a, b = int(B.cortes[m]), int(B.cortes[m + 1])
    ga, gb = int(B.cortes[g]), int(B.cortes[g + 1])
    H = B.X[ga:gb]
    eje = H[np.argmin(np.abs(H[:, 1]))]
    mano = np.array(med["mano"])
    arriba = int(np.argmax(mano[:, 2]))
    assert mano[arriba, 2] > eje[2] + 0.5 * B.grosores[g] + 1.0
    detras = int(np.argmax(mano[:, 0]))
    assert detras > arriba and mano[detras, 0] > eje[0] + 2.0
    # Después, por debajo de la gruesa: a su altura o más abajo, del otro lado.
    debajo = [f for f in range(detras, len(mano)) if abs(mano[f, 0] - eje[0]) < 0.3]
    assert debajo and all(mano[f, 2] <= eje[2] + 0.05 for f in debajo)
    medio = (b - a) // 2 - 1
    assert np.linalg.norm(mano[-1] - 0.5 * (B.X[a + medio] + B.X[a + medio + 1])) < 1e-6
    radios = 0.5 * (B.grosores[m] + B.grosores[g])
    from scipy.spatial import cKDTree
    for c in guia[: fases["enhebrar"][1] + 1]:
        G, k = np.asarray(c.G, float), np.asarray(c.k, float)
        gu = a + np.flatnonzero(k[a:b] > 0)
        d, _ = cKDTree(G[ga:gb]).query(G[gu])
        assert d.min() > radios - 0.2
        s = (k[a:b - 1] > 0) & (k[a + 1:b] > 0)
        L = np.linalg.norm(np.diff(G[a:b], axis=0), axis=1)[s] / B.h
        assert np.all(np.abs(L - 1) < 0.08)
    assert np.allclose(np.asarray(guia[-1].G, float), B.X, atol=1e-6)


@MOVIMIENTO_VIEJO
@pytest.mark.parametrize("n", [2, 3, 4])
def test_las_vueltas_se_aflojan_mientras_corre_la_cuerda(poses, n):
    """Mientras la cuerda corre por las vueltas que ya están (y hasta que la mano llega), lo guiado del cordino no
    queda apretado contra la gruesa (GAZA_HOLGURA) y los tramos se abren para dejar pasar la mano (GAZA_ABRE). Con
    las vueltas apretadas, el motor paraba la mano del firme y el cordino se estiraba un 2,5 % (17 dic)."""
    from scipy.spatial import cKDTree

    from nudos.dos_cuerdas import GAZA_SUELTA_T, guia_gaza
    from nudos.fisica.atar import FPS
    P = {p.n: p for p in poses["prusik"]}
    A, B = P[n - 1], P[n]
    m = B.mueve
    g = 1 - m
    guia, fases, med = guia_gaza(A, B, m)
    a, b = int(B.cortes[m]), int(B.cortes[m + 1])
    ga, gb = int(B.cortes[g]), int(B.cortes[g + 1])
    medio = (b - a) // 2 - 1
    radios = 0.5 * (B.grosores[m] + B.grosores[g])
    for f in range(int(round(GAZA_SUELTA_T * FPS)), fases["enhebrar"][1] + 1):
        G, k = np.asarray(guia[f].G, float), np.asarray(guia[f].k, float)
        gu = np.flatnonzero(k[a:b] > 0)
        gu = gu[(gu != medio) & (gu != medio + 1)]
        d, _ = cKDTree(G[ga:gb]).query(G[a + gu])
        assert d.min() > radios + 0.05, f
        assert np.linalg.norm(G[a + gu] - med["mano"][f], axis=1).min() > B.grosores[m], f


@MOVIMIENTO_VIEJO
@pytest.mark.parametrize("n", [3, 4])
def test_las_vueltas_viejas_se_corren_hacia_afuera_antes_de_la_mano(poses, n):
    """Pasos 3 y 4 del prusik (Gabriel, 21 dic: «Junto a los tramos»; la ficha nueva): antes de que la mano dé la vuelta
    nueva, con la mano quieta, las vueltas viejas se corren hacia afuera por la gruesa. Al comienzo, lo guiado del
    cordino cruza la gruesa donde la cruza en A; al terminar de correrse, donde la cruza en B, salvo la vuelta nueva,
    que es la primera desde el medio (junto a los tramos)."""
    import types

    from nudos.dos_cuerdas import _cruces_de_hebra, guia_gaza
    P = {p.n: p for p in poses["prusik"]}
    A, B = P[n - 1], P[n]
    m = B.mueve
    guia, fases, med = guia_gaza(A, B, m)
    f0, f1 = med["corre"]
    assert f0 == 0 and fases["aire"][0] == 0 and f1 < fases["aire"][1]
    mano = np.array(med["mano"])
    assert np.allclose(mano[: f1 + 1], mano[0])
    a = int(B.cortes[m])
    medio = (int(B.cortes[m + 1]) - a) // 2 - 1

    def donde(X, arriba, desde=0):
        """El y de donde la hebra cruza la gruesa, (y, encima), desde el medio, saltando los `desde` primeros."""
        p = types.SimpleNamespace(X=X, h=B.h, cortes=B.cortes)
        idx = np.arange(medio, -1, -1) if arriba else np.arange(medio + 1, int(B.cortes[m + 1]) - a)
        return [(round(float(X[a + idx[int(round(u / B.h))], 1]), 1), e)
                for u, e in _cruces_de_hebra(p, m, medio, arriba)[desde:]]
    for arriba in (True, False):
        antes, despues = donde(np.asarray(guia[f0].G, float), arriba), donde(np.asarray(guia[f1].G, float), arriba)
        assert [e for _, e in antes] == [e for _, e in donde(A.X, arriba)]
        assert [e for _, e in despues] == [e for _, e in donde(B.X, arriba, 2)]
        assert np.allclose([y for y, _ in antes], [y for y, _ in donde(A.X, arriba)], atol=0.6)
        assert np.allclose([y for y, _ in despues], [y for y, _ in donde(B.X, arriba, 2)], atol=0.6)


def test_en_el_paso_6_del_pescador_doble_la_mano_no_da_vuelta_la_punta(modelos):
    """Paso 6 del pescador doble (Gabriel, 19 dic: «Sí, los tres»): por el aire, la mano lleva la punta derecho a la
    entrada y gira de lado, parejo, lo que lleva (sus últimos 2 d), acostado, de hacia donde miraba a la dirección de
    la entrada (`animar._aire_derecho`): no la da vuelta, y la cuerda que la sigue se afloja en una U abierta en la mesa.
    Con el camino de siempre la daba vuelta por arriba (en el cuadro 24 apuntaba hacia arriba, z 0,85) y la cuerda,
    tirante, le llegaba de lado: un gancho."""
    import nudos.dos_cuerdas as dc
    P = dc.poses_cuerdas(modelos["pescador-doble"])
    A, B = P[4], P[5]
    assert B.cuerdas[0].gira and B.cuerdas[1].gira and not any(c.gira for c in A.cuerdas)
    # Donde hay gancho (Gabriel, 19 dic: «Sí, donde hay gancho»); el pescador simple no da vuelta la punta y queda igual.
    # La vuelta de escota 3 y el rizo 3 y 5 volvieron al gancho chico (20 dic: «Sí, los tres»; ver la prueba de abajo).
    assert dc.GIRA == {("pescador-doble", 3), ("pescador-doble", 4), ("pescador-doble", 6), ("vuelta-de-escota", 2)}
    m = dc._cuerda_que_mueve(A, B)
    tr, _, quieta = dc._tramo_que_mueve(A, B, m, False)
    guia = dc.guia_cuerdas(A, B, tr, m, sin_sueltos=quieta is not None)
    b = int(B.cortes[m + 1])
    mira = []
    for f in range(tr.fases["aire"][1] - 10):
        G = np.asarray(guia[f].G, float)
        d = G[b - 1] - G[b - 11]
        mira.append(d / np.linalg.norm(d))
    mira = np.array(mira)
    assert np.abs(mira[:, 2]).max() < 0.5                    # acostado (en A ya va a 0,31; antes llegaba a 0,85)
    assert (mira @ mira[0]).min() > 0.5                                     # no la da vuelta
    assert np.degrees(np.arccos(np.clip((mira[1:] * mira[:-1]).sum(1), -1, 1))).max() < 5.0   # parejo


@MOVIMIENTO_VIEJO
@pytest.mark.parametrize("n", [2, 3, 4])
def test_la_guia_de_la_gaza_no_atraviesa_nada(poses, n):
    """Los pasos 2 a 4 del prusik: entre dos cuadros seguidos de la guía, ningún tramo guiado del cordino ni de la
    gruesa pasa a través de otro (`atraviesa.en_la_guia`, sin filtro de ángulo). El motor no deja atravesar: con la
    guía del 19 dic y la ficha de antes, el gorro atravesaba la vuelta vieja en los cuadros 154 y 155 del paso 3,
    quedaba enganchado de ella y el paso terminaba con 10 fallas y 8 cruces de más (21 dic). Con la ficha nueva y
    las vueltas viejas que se corren antes, nada (21 dic)."""
    from nudos.atraviesa import en_la_guia
    from nudos.dos_cuerdas import guia_gaza
    P = {p.n: p for p in poses["prusik"]}
    A, B = P[n - 1], P[n]
    guia, _, _ = guia_gaza(A, B, B.mueve)
    ev = en_la_guia(guia, B.cortes)
    assert [(f, a.i, a.j) for f, a in ev] == []


def test_la_toma_del_anillo_no_llega_al_final_del_otro_tramo(poses):
    """`video._nudo_del_video` en un anillo (el cordino del prusik): la toma va de ANTES_DEL_NUDO antes del primer
    cruce hasta lo mismo desde el otro firme, en espejo, y no hasta el final del otro tramo, que queda a 25 d del
    nudo (17 dic). En los demás nudos, hasta la punta de la ficha, como antes."""
    from nudos.video import _es_anillo, _nudo_del_video, _sigma_primer_cruce
    for slug, P in poses.items():
        for p in P[1:]:
            a, b = p.tramo_ficha()
            i0, i1 = _nudo_del_video(p, _sigma_primer_cruce(p))
            if slug == "prusik":
                assert _es_anillo(p)
                assert i1 == a + b - i0 and i1 < b
                assert p.X[i0:i1 + 1, 0].min() > -15.0       # los tramos, desde 6 d antes del primer cruce
            else:
                assert not _es_anillo(p) and i1 == b


def _azimut(c) -> float:
    d = np.asarray(c["pos"], float) - np.asarray(c["target"], float)
    return float(np.degrees(np.arctan2(d[0], -d[1])))


def test_el_video_mira_al_prusik_como_su_ficha(modelos, poses):
    """La cámara del video gira alrededor del nudo lo que la ficha gira el nudo (`giro`; Gabriel, 21 dic: «Sí,
    girarla»): la gruesa queda atravesada y los tramos vienen hacia quien mira. La cuerda no se toca. En vertical
    puede elegir otro lado, como en los demás nudos, a 90° o menos del de la ficha."""
    from nudos import prueba_atar
    from nudos.video import AZ, Cuadro, az_de_la_ficha, tomas
    m, P = modelos["prusik"], poses["prusik"]
    assert m.spec.giro == 90 and np.isclose(az_de_la_ficha(m.spec), AZ - np.pi / 2)
    sim = [Cuadro(p.X.copy(), p.n, "aire" if p.n > 1 else "pausa", None) for p in P]
    ts, _ = tomas(m, sim, "horizontal")
    for n, (c0, c1) in ts.items():
        assert np.isclose(np.mean([_azimut(c0), _azimut(c1)]), np.degrees(AZ) - 90.0), n
        # En la imagen: la gruesa, más ancha que alta, y el tramo baja desde el nudo.
        gruesa, cordino = P[n - 1].X[:P[n - 1].cortes[1]], P[n - 1].X[P[n - 1].cortes[1]:]
        M = prueba_atar._mirar(np.asarray(c1["pos"]), np.asarray(c1["target"]))
        ver = lambda X, M=M: ((X - M[:3, 3]) @ M[:3, :3])                    # x a la derecha, y hacia arriba
        medio = np.abs(gruesa[:, 1]) < 25.0
        assert np.ptp(ver(gruesa[medio])[:, 0]) > 2.0 * np.ptp(ver(gruesa[medio])[:, 1]), n
        lejos, cerca = (ver(cordino[np.argmin(np.abs(cordino[:, 0] - x))][None])[0] for x in (-20.0, -8.0))
        assert lejos[1] < cerca[1] - 5.0, n
    assert np.linalg.norm(np.subtract(ts[4][1]["pos"], ts[4][1]["target"])) < 80.0      # con la de antes, 111 d
    _, vertical = tomas(m, sim, "vertical")
    assert abs(vertical - az_de_la_ficha(m.spec)) < np.pi / 2 + 1e-9
    cuadros = [prueba_atar.Cuadro(c.X, c.paso, c.fase, None) for c in sim if c.paso > 1]
    for c0, c1 in prueba_atar.tomas(m.spec, m, cuadros, 16 / 9).values():
        assert np.isclose(np.mean([_azimut(c0), _azimut(c1)]), np.degrees(AZ) - 90.0)
    assert all(np.array_equal(c.X, p.X) for c, p in zip(sim, P))


def test_ninguna_punta_del_prusik_sale_en_el_cuadro(modelos, poses):
    """La gruesa sigue derecho por los dos lados (TENDIDA) y los tramos, hasta sus 45 d: en la previa del 21 dic se veía
    una punta de cada una, como si fueran chicotes. Ninguna punta entra en las tomas, ni en horizontal ni en vertical, y
    lo que se agrega va en la mesa, derecho, sin mover el resto."""
    from nudos import prueba_atar
    from nudos.dos_cuerdas import TENDIDA
    from nudos.video import Cuadro, tomas
    m, P = modelos["prusik"], poses["prusik"]
    for p in P:
        gruesa = p.cuerdas[0]
        assert np.isclose(gruesa.o, TENDIDA / 2, atol=0.2) and gruesa.cola == 0.0, p.n
        fuera = gruesa.X[np.abs(gruesa.X[:, 1]) > 41.0]
        assert np.ptp(fuera[:, 0]) < 0.1 and np.ptp(fuera[:, 2]) < 0.1, p.n
        assert gruesa.X[0, 1] < -69.0 and gruesa.X[-1, 1] > 69.0, p.n
    sim = [Cuadro(P[k].X, P[i].n, "aire", None) for i in range(1, len(P)) for k in (i - 1, i)]
    for formato in ("horizontal", "vertical"):
        for n, par in tomas(m, sim, formato)[0].items():
            for c in par:
                M = prueba_atar._mirar(np.asarray(c["pos"]), np.asarray(c["target"]))
                th = np.tan(np.radians(c["fov"]) / 2)
                for q in P[n - 1].cuerdas:
                    v = (q.X[[0, -1]] - M[:3, 3]) @ M[:3, :3]
                    fuera = (np.abs(v[:, 0]) > -v[:, 2] * th * c["aspecto"]) | (np.abs(v[:, 1]) > -v[:, 2] * th)
                    assert np.all(fuera | (v[:, 2] >= 0)), (formato, n)


def test_los_dos_tramos_del_prusik_van_derechos_y_miden_lo_mismo(modelos, poses):
    """Con el motor, los tramos del paso 4 iban en ondas (la gestora, 22 dic). `tramos_derechos` los deja derechos desde
    el firme hasta donde entran al nudo, sin cambiar el largo de ningún pedazo ni la forma del nudo, también en el
    apretado."""
    from nudos import animar
    from nudos.dos_cuerdas import con_tramos_derechos, tramos_derechos
    final = modelos["prusik"].pasos[-1]
    a, b = final.reparto.tramos[1]
    F = np.asarray(final.puntos, float)[a:b + 1]
    X = F.copy()
    lejos = np.clip((-9.0 - X[:, 0]) / 3.0, 0.0, 1.0)
    X[:, 1] += 0.08 * lejos * np.sin(X[:, 0] * 2 * np.pi / 5.0)              # las ondas del motor
    Y = tramos_derechos(X)
    pedazos = [np.linalg.norm(np.diff(q, axis=0), axis=1) for q in (X, Y)]
    assert np.allclose(*pedazos, atol=1e-9)
    nudo = X[:, 0] > -8.0
    assert np.allclose(Y[nudo], X[nudo], atol=0.07)            # entran derechos hasta debajo de la gaza
    rumbo = lambda q: np.degrees(np.abs(np.arctan(np.diff(q[:, 1]) / np.diff(q[:, 0]))))
    for q, ondas in ((X, True), (Y, False), *((p.cuerdas[1].X, False) for p in poses["prusik"])):
        for lado in (q, q[::-1]):
            tramo = lado[:int(np.argmax(np.abs(lado[:, 0]) < 12.0))]            # en el paso 1 van hacia el otro lado
            assert (rumbo(tramo).max() > 4.0) == ondas and (ondas or rumbo(tramo).max() < 0.5)
    rondas = animar._rondas_como_ficha(modelos["prusik"].spec, final)
    ultima = con_tramos_derechos(modelos["prusik"].spec, rondas[-1], final.reparto.tramos)
    assert np.allclose(ultima[:a], rondas[-1][:a], atol=0.1)                # la gruesa ya va derecha fuera del nudo
    # Sin cuerdas de dos firmes, nada cambia.
    rizo = modelos["rizo"].pasos[-1]
    assert con_tramos_derechos(modelos["rizo"].spec, rizo.puntos, rizo.reparto.tramos) is rizo.puntos


def test_la_gruesa_del_prusik_va_derecha_fuera_del_nudo(modelos, poses):
    """En la previa del 22 dic, la gruesa iba en ondas de 0,4 d a cada lado en los pasos 1 a 3, y la voz la da por
    tendida. En las poses del video va derecha de cada punta al nudo (en el paso 1, a donde pasa sobre el anillo); dentro
    del nudo queda como en la ficha, cada pedazo mide lo mismo, y no se corre de golpe a lo largo entre pasos."""
    from scipy.spatial import cKDTree

    from nudos.dos_cuerdas import CRUZA_ENTRA, CRUZA_TOCA, cruza_derecha
    antes = None
    for r, p in zip(modelos["prusik"].pasos, poses["prusik"]):
        (a, b), (c, d) = r.reparto.tramos
        F, C = (np.asarray(r.puntos, float)[i:j + 1] for i, j in ((a, b), (c, d)))
        toca = 0.5 * sum(p.grosores) + CRUZA_TOCA
        Y = cruza_derecha(F, C, toca)
        assert np.allclose(*(np.linalg.norm(np.diff(q, axis=0), axis=1) for q in (F, Y)), atol=1e-9), p.n
        nudo = np.flatnonzero(cKDTree(C).query(F)[0] < toca)
        assert np.allclose(Y[nudo[0]:nudo[-1] + 1], F[nudo[0]:nudo[-1] + 1], atol=1e-9), p.n
        G = p.cuerdas[0].X
        y0, y1 = F[nudo[0], 1], F[nudo[-1], 1]
        lejos = (G[:, 1] < y0 - CRUZA_ENTRA) | (G[:, 1] > y1 + CRUZA_ENTRA)
        assert np.abs(G[lejos, 0]).max() < 0.02, p.n
        rumbo = np.degrees(np.abs(np.arctan2(np.diff(G[:, 0]), np.diff(G[:, 1]))))
        medio = 0.5 * (G[1:, 1] + G[:-1, 1])
        assert rumbo[(medio < y0 - 0.2) | (medio > y1 + 0.2)].max() < 12.0, p.n      # antes, hasta 18
        if antes is not None:
            assert np.abs(G[:, 1] - antes[:, 1]).max() < 0.5, p.n
        antes = G


def test_el_prusik_se_aprieta_como_su_ficha_y_la_cuerda_sale_mitad_por_cada_tramo(modelos):
    """El motor tomaba el segundo firme del cordino por un chicote: lo tiraba de la punta de la última vuelta y lo
    separaba del otro (21 dic). Con las rondas de su ficha, como el pescador, los tramos salen del medio, y lo que el
    nudo suelta sale por los dos: el medio de la gaza queda en su lugar."""
    from nudos import animar
    m = modelos["prusik"]
    assert animar.aprieta_como_ficha(m.spec)
    final = m.pasos[-1]
    a, b = final.reparto.tramos[1]
    F = np.asarray(final.puntos)[a:b + 1]
    Y = animar._rondas_como_ficha(m.spec, final)[-1][a:b + 1]
    assert len(Y) == len(F)
    assert abs(np.linalg.norm(np.diff(Y, axis=0), axis=1).sum() / ((b - a) * final.h) - 1) < 5e-3
    sale = F[[0, -1], 0] - Y[[0, -1], 0]
    assert sale.min() > 2.0 and abs(sale[0] - sale[1]) < 0.5, sale
    medio = len(F) // 2
    assert np.linalg.norm(Y[medio] - F[medio]) < 1.5
    tramos = Y[(Y[:, 0] < -9.0) & (Y[:, 0] > -40.0)]
    assert np.abs(tramos[:, 1]).max() < 1.0            # los dos siguen juntos, en el medio


def test_sin_giro_la_camara_del_video_es_la_de_siempre(modelos, poses):
    """Los demás nudos no llevan `giro`: la cámara sale de la vista «3d» exacta, sin redondeos."""
    from nudos import SPECS
    from nudos.spec import cargar
    from nudos.video import AZ, Cuadro, az_de_la_ficha, tomas
    for ruta in SPECS.glob("*.yaml"):
        s = cargar(ruta)
        assert (az_de_la_ficha(s) == AZ) == (s.slug != "prusik"), s.slug
    sim = [Cuadro(p.X, p.n, "aire" if p.n > 1 else "pausa", None) for p in poses["vuelta-de-escota"]]
    ts, az = tomas(modelos["vuelta-de-escota"], sim, "horizontal")
    assert az == AZ and all(np.isclose(np.mean([_azimut(c) for c in v]), np.degrees(AZ)) for v in ts.values())


@MOVIMIENTO_VIEJO
@pytest.mark.parametrize("n", [2, 3, 4])
def test_la_cuerda_de_la_gaza_no_corre_mas_rapido_que_la_mano_del_firme(poses, n):
    """La cuerda corre por su camino a GAZA_CORRE como mucho: la mano que sostiene el primer firme avanzaba unos
    0,2 d por cuadro, y con la guía a 0,24 o 0,34 se quedaba hasta 6 d atrás (17 dic)."""
    from nudos.dos_cuerdas import GAZA_CORRE, guia_gaza
    P = {p.n: p for p in poses["prusik"]}
    _, _, med = guia_gaza(P[n - 1], P[n], P[n].mueve)
    assert np.max(np.abs(np.diff(np.array(med["hebras"]), axis=0))) <= GAZA_CORRE + 0.005



def _rollo_cuerda(puntos, n: int) -> np.ndarray:
    """La cuerda de n nodos por la poligonal `puntos`, a pasos iguales por su largo."""
    P = np.asarray(puntos, float)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    u = np.linspace(0.0, s[-1], n)
    return np.column_stack([np.interp(u, s, P[:, k]) for k in range(3)])


def test_el_rollo_parado_ve_la_cuerda_suelta_que_se_para_sobre_la_mano():
    """`dos_cuerdas.rollo_parado` (Gabriel, 20 dic: «Buscar la causa»): en la vuelta de escota y el rizo con el giro, la
    cuerda suelta se paraba en un rollo detrás de la mano, y el ángulo de la punta no lo veía. Colgando de la mano no sube
    más de lo que subió ella: acostada en la mesa, nada; con un rollo de radio 2 d parado detrás de la mano, lo que pasa
    de la mano."""
    import nudos.dos_cuerdas as dc
    h, n = 0.2, 201                                      # 40 d de cuerda
    quieta = np.column_stack([np.linspace(-20, 20, 151), np.full(151, -20.0), np.full(151, 0.5)])
    cortes = np.array([0, 151, 151 + n])
    def cuadro(puntos, otra=quieta):
        return np.vstack([otra, _rollo_cuerda(puntos, n)])
    # Primer cuadro del aire: acostada en la mesa, derecha.
    X0 = cuadro([[0, 0, 0.5], [40, 0, 0.5]])
    # La mano trajo la punta a 30 d y la levanta a 1,5 d: lo que sobra, acostado en una U en la mesa.
    u = [[0, 0, 0.5], [20, 0, 0.5], [24, 3, 0.5], [20, 6, 0.5], [16, 6, 0.5], [26, 6, 0.5], [28, 6, 1.5], [30, 6, 1.5]]
    X1 = cuadro(u)
    assert dc.rollo_parado([X0, X1], cortes, 1, h, range(2))[0] < 0.1
    # Lo mismo, pero lo que sobra se para en un rollo de radio 2 d a los 12 d: sube 4,5 d, 3 más que la mano.
    t = np.linspace(0, 2 * np.pi, 60)
    aro = np.column_stack([12 + 2 * np.sin(t), np.zeros_like(t), 0.5 + 2 * (1 - np.cos(t))])
    r = [[0, 0, 0.5], *aro.tolist(), [24, 0, 0.5], [28, 0, 1.5], [30, 0, 1.5]]
    X2 = cuadro(r)
    sube, f = dc.rollo_parado([X0, X1, X2], cortes, 1, h, range(3))
    assert f == 2 and sube == pytest.approx(3.0, abs=0.1) and sube > dc.ROLLO_PARADO
    # La mano que subió antes a 4 d (cuadro 1) lo deja en 0,5 d: colgando de ahí, la cuerda pudo quedar arriba.
    X1b = cuadro([p[:2] + [4.0 if p[0] > 26 else p[2]] for p in u])
    sube_b = dc.rollo_parado([X0, X1b, X2], cortes, 1, h, range(3))[0]
    assert sube_b == pytest.approx(0.5, abs=0.1) and sube_b < dc.ROLLO_PARADO
    # Lo que va junto a la otra cuerda no cuenta: si la vuelta se envuelve en ella (como en un nudo, la otra pasa por
    # dentro, a 1 d), no es un rollo.
    envuelta = _rollo_cuerda(aro + [0.0, 1.0, 0.0], 151)
    assert dc.rollo_parado([cuadro([[0, 0, 0.5], [40, 0, 0.5]], envuelta), cuadro(r, envuelta)], cortes, 1, h,
                           range(2))[0] < 0.1
    # Sin cuadros, nada.
    assert dc.rollo_parado([X0], cortes, 1, h, []) == (0.0, -1)


def test_el_rollo_parado_en_una_gaza_mira_la_mano_del_medio():
    """En el prusik la mano lleva el medio del cordino. Con la punta, que es el otro firme, quieto en la mesa, contaba
    como rollo lo que subía la mano (21 dic). Lo que cuenta es lo suelto junto a la mano que se para sobre ella."""
    import nudos.dos_cuerdas as dc
    h, n = 0.2, 202
    quieta = np.column_stack([np.linspace(-20, 20, 151), np.full(151, -20.0), np.full(151, 0.5)])
    cortes = np.array([0, 151, 151 + n])
    cuadro = lambda puntos: np.vstack([quieta, _rollo_cuerda(puntos, n)])
    X0 = cuadro([[0, 0, 0.5], [40, 0, 0.5]])
    # La mano sube el medio a 4 d y la gaza cuelga de ella: nada, aunque los firmes sigan en la mesa.
    X1 = cuadro([[0, 0, 0.5], [16, 0, 0.5], [19, 0, 4.0], [21, 0, 4.0], [24, 0, 0.5], [40, 0, 0.5]])
    assert dc.rollo_parado([X0, X1], cortes, 1, h, range(2))[0] > dc.ROLLO_PARADO          # como se medía antes
    assert dc.rollo_parado([X0, X1], cortes, 1, h, range(2), gaza=8.0)[0] < 0.3
    # Con la mano en la mesa (a 20 d por la cuerda), un aro de radio 2 d parado de los 4 a los 16,6 d sí: sube 4 d.
    t = np.linspace(0, 2 * np.pi, 60)
    aro = np.column_stack([4 + 2 * np.sin(t), np.zeros_like(t), 0.5 + 2 * (1 - np.cos(t))])
    X2 = cuadro([[0, 0, 0.5], *aro.tolist(), [40 - 4 * np.pi, 0, 0.5]])
    sube, f = dc.rollo_parado([X0, X2], cortes, 1, h, range(2), gaza=17.0)
    assert f == 1 and sube == pytest.approx(4.0, abs=0.1) and sube > dc.ROLLO_PARADO
    # Lo que está más lejos de la mano que lo suelto no cuenta: ahí la cuerda va guiada.
    assert dc.rollo_parado([X0, X2], cortes, 1, h, range(2), gaza=3.0)[0] < 0.1


@pytest.mark.parametrize("slug, n", [("prusik", 3), ("pescador", 3)])
def test_un_rollo_parado_es_una_falla_al_atar(poses, monkeypatch, slug, n):
    """`animar_cuerdas` marca la cuerda suelta que se para a más de ROLLO_PARADO sobre la mano (la gestora, 21 dic). Con un
    motor de mentira, que deja las cuerdas en la pose: sin rollo no dice nada, y con un pedazo de lo suelto levantado, sí."""
    import nudos.dos_cuerdas as dc
    import nudos.fisica.atar as fa
    from types import SimpleNamespace
    P = {p.n: p for p in poses[slug]}
    A, B = P[n - 1], P[n]
    a, b = int(B.cortes[B.mueve]), int(B.cortes[B.mueve + 1])
    # La cuerda suelta junto a la mano: en el prusik, al lado del medio; en el pescador, antes de la punta.
    suelta = a + (b - a) // 2 + 12 if slug == "prusik" else b - 60
    alza = 0.0

    def seguir(x0, guia, solido, **kw):
        X = [B.X.copy() for _ in range(60)]
        X[40][suelta:suelta + 8, 2] += alza
        return SimpleNamespace(X=X, esperas=0, newton=0, medio={}, anadido={})
    monkeypatch.setattr(fa, "seguir", seguir)
    monkeypatch.setattr(dc, "guia_cuerdas", lambda A, B, *a, **kw: [
        SimpleNamespace(G=B.X, k=np.ones(len(B.X)))] * 400)      # la de verdad tarda, y aquí no se sigue
    dicen = lambda r: [f for f in r.fallas if "se para" in f]
    r = dc.animar_cuerdas(A, B)
    assert r.medidas["rollo_parado"][0] < dc.ROLLO_PARADO and dicen(r) == []
    alza = 12.0
    r = dc.animar_cuerdas(A, B)
    assert r.medidas["rollo_parado"][1] == 40
    assert len(dicen(r)) == 1 and dicen(r)[0].startswith(f"Paso {n}: la cuerda suelta se para") and "cuadro 40" in dicen(r)[0]


@MOVIMIENTO_VIEJO
@pytest.mark.parametrize("n", [2, 3, 4])
def test_a_la_gaza_no_le_sobra_cuerda_entre_la_mano_y_las_vueltas(poses, n):
    """La cuerda entra solo lo que la mano tira de ella (21 dic): le sobraban hasta 7 d de los 8 a 10 que van sueltos, y
    con el motor la gaza se quebraba en zigzag, se enroscaba y subía en dos rizos. Lo que sobra es el largo suelto menos
    lo más corto que va de la mano a lo guiado alrededor de la gruesa."""
    from nudos.dos_cuerdas import _lo_mas_corto, guia_gaza
    P = {p.n: p for p in poses["prusik"]}
    A, B = P[n - 1], P[n]
    m = B.mueve
    guia, fases, med = guia_gaza(A, B, m)
    a, ga, gb = int(B.cortes[m]), int(B.cortes[1 - m]), int(B.cortes[2 - m])
    R = 0.5 * sum(B.grosores)
    cerca = lambda t, t0: t0 + (t - t0 + np.pi) % (2 * np.pi) - np.pi
    for hb in med["hebras_datos"]:
        idx, j = np.asarray(hb["idx"]), int(np.flatnonzero(np.asarray(hb["sel"]))[0])
        tH = tP = 0.0
        for f, c in enumerate(guia[:fases["enhebrar"][1] + 1]):
            G = np.asarray(c.G, float)
            H, Q, g = G[a + idx[0]], G[a + idx[j]], G[ga:gb]
            i = int(np.argmin(np.abs(g[:, 1] - 0.5 * (H[1] + Q[1]))))
            eje = (g[i, 0], g[i, 2])
            tH, tP = (cerca(np.arctan2(q[2] - eje[1], -(q[0] - eje[0])), t) for q, t in ((H, tH), (Q, tP)))
            sobra = float(hb["u"][j]) - _lo_mas_corto(Q, H, eje, R, tH - tP)
            assert -0.1 < sobra < 2.6, (f, sobra)


def test_lo_mas_corto_alrededor_de_la_gruesa():
    """Derecho si no la toca; con media vuelta, tangente, pegado a ella y tangente; y a lo largo de ella, en hélice."""
    from nudos.dos_cuerdas import _lo_mas_corto
    eje = (0.0, 0.0)
    assert _lo_mas_corto([-3, 0, 0], [-1, 0, 5], eje, 1.0, np.radians(80)) == pytest.approx(np.hypot(2, 5), abs=0.15)
    # De un lado al otro por encima, los dos a 2 radios: dos tangentes de √3 y un tercio de vuelta.
    lejos = 2 * np.sqrt(3) + np.pi / 3
    assert _lo_mas_corto([-2, 0, 0], [2, 0, 0], eje, 1.0, np.pi) == pytest.approx(lejos)
    assert _lo_mas_corto([-2, 0, 0], [2, 4, 0], eje, 1.0, np.pi) == pytest.approx(np.hypot(lejos, 4.0))
    # Con una vuelta entera más, 2π más de arco.
    assert _lo_mas_corto([-2, 0, 0], [2, 0, 0], eje, 1.0, 3 * np.pi) == pytest.approx(lejos + 2 * np.pi)


def test_la_escota_3_y_el_rizo_3_y_5_vuelven_al_gancho_chico_y_la_escota_2_sigue_con_el_giro(poses):
    """Gabriel, 20 dic: «Sí, los tres». Con el giro, en la vuelta de escota 3 y el rizo 3 y 5 la cuerda suelta se paraba
    en un rollo detrás de la mano (`rollo_parado`): vuelven al camino de siempre, con su gancho chico. La escota 2 sigue con
    el giro: su vuelta queda acostada en la mesa, como la gota del pescador doble."""
    import nudos.dos_cuerdas as dc
    for slug, n in (("vuelta-de-escota", 3), ("rizo", 3), ("rizo", 5)):
        assert (slug, n) not in dc.GIRA
    assert ("vuelta-de-escota", 2) in dc.GIRA
    P = {p.n: p for p in poses["vuelta-de-escota"]}
    assert all(c.gira for c in P[2].cuerdas) and not any(c.gira for c in P[3].cuerdas)
    P = {p.n: p for p in poses["rizo"]}
    assert not any(c.gira for p in P.values() for c in p.cuerdas)
