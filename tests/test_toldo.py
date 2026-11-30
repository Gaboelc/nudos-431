"""El toldo de «En la práctica» del as de guía, con su viento (nudos/toldo.py), y lo que entrega.

La escena entera (casi una hora de motor) la corre `prueba-falla`. Acá van las cuentas, y las fases con
una cuerda recta y una lona de pocas celdas."""
import json
import math

import numpy as np
import pytest

from nudos import practica as P
from nudos import prueba_falla as PF
from nudos import toldo as T
from nudos import video
from nudos.fisica.conjunto import PiezaLona, Union
from nudos.fisica.materiales import CUERDA_8MM
from nudos.fisica.tela import LADO, Lona, malla


def _callado(*a):
    pass


# --------------------------------------------------------------------------
# Las cuentas
# --------------------------------------------------------------------------
def test_el_toldo_va_en_rombo():
    m = malla()
    oj = [o[0] for o in m.ojales()]
    X = T.en_el_toldo(m, doblado=False)
    r = 260.2
    esperado = [(-r, 0.0), (0.0, -r), (r, 0.0), (0.0, r)]     # cumbrera −x, lado −y, cumbrera +x, lado +y
    for k, (x, y) in enumerate(esperado):
        assert X[oj[k], 0] == pytest.approx(x, abs=0.1) and X[oj[k], 1] == pytest.approx(y, abs=0.1)
    D = T.en_el_toldo(m, doblado=True)
    assert D[:, 1].min() >= T.DOBLADO_Y - 1e-6 and D[:, 2].max() < 1.0
    # Doblado por la diagonal de la cumbrera: los ojales de los lados quedan uno sobre el otro, y cada
    # resorte de la lona, con su largo (los que cruzan el doblez no están).
    assert np.allclose(D[oj[1], :2], D[oj[3], :2]) and D[oj[1], 2] > D[oj[3], 2]
    L = Lona(m, pliegue=((0.0, 0.0), (LADO, LADO)))
    e = np.linalg.norm(D[L.pares[:, 1]] - D[L.pares[:, 0]], axis=1)
    assert np.abs(e / L.largos - 1).max() < 0.01


def test_el_viento_de_la_escena():
    v = T.viento()
    # De través a la cumbrera y del árbol A hacia el B, con sus ráfagas en los tres planos.
    assert np.allclose(v.w, [0.5, -math.sqrt(3) / 2, 0.0]) and v.media == 4.2
    t = np.linspace(0, T.VIENTO_DURA, 1501)
    u = np.array([float(v.fondo(x)) for x in t])
    picos = t[1:-1][(u[1:-1] > u[:-2]) & (u[1:-1] >= u[2:]) & (u[1:-1] > 6.0)]
    assert np.allclose(picos, [r.t for r in T.RACHAS], atol=0.1)
    assert 7.0 < u.max() < 7.8 and u[0] == 0.0


def test_la_cuerda_graduada():
    a, b = np.array([1.0, 2.0, 3.0]), np.array([401.0, 2.0, 3.0])
    X = T.graduada(a, b, 0.2, 4.0)
    l = np.linalg.norm(np.diff(X, axis=0), axis=1)
    assert np.allclose(X[0], a) and np.allclose(X[-1], b) and l.sum() == pytest.approx(400.0)
    assert 0.2 < l[0] <= 0.24 and l[-1] <= 4.0 + 1e-9 and np.all(l[1:] / l[:-1] < 1.2 + 1e-9)


def test_las_anclas_de_los_lados():
    # A 75 cm de la tierra en el poste y a 70 en el árbol C (Gabriel, 30 nov): en d de 8 mm, con el punto
    # sobre la corteza del lado de la esquina.
    assert T.POSTE[2] * 0.8 == pytest.approx(75, abs=1) and T.ARBOL_C[2] * 0.8 == pytest.approx(70, abs=1)
    a = T.ancla_del_arbol_c()
    d = a[:2] - T.ARBOL_C[:2]
    assert np.linalg.norm(d) == pytest.approx(T.RADIO_C + 0.6) and a[2] == T.ARBOL_C[2]
    e = np.array([0.0, T.ESQUINA_LADO]) - T.ARBOL_C[:2]
    assert np.allclose(d / np.linalg.norm(d), e / np.linalg.norm(e))
    assert T.CUERDA_12MM.EA == 2.25 * CUERDA_8MM.EA and T.CUERDA_12MM.EI > 5 * CUERDA_8MM.EI


def test_la_utileria_y_el_motor_dicen_lo_mismo():
    """Lo que el motor repite de los lugares de T22c: los árboles, el poste y los prusiks."""
    from nudos import utileria as U
    l = U.lugar("comedor")
    assert U.PRUSIK_DIST == T.PRUSIK_DIST
    A, B, C = (l.objeto(f"arbol-{k}").datos for k in "abc")
    assert tuple(A["en"][:2]) == P.ARBOL_A and A["r"] == P.RADIO_A and tuple(B["en"][:2]) == P.ARBOL_B
    assert B["r"] == P.RADIO_B and np.allclose(T.TRONCO_B, [P.ARBOL_B[0] - P.RADIO_B - 0.5, 0.0, P.CUMBRERA_Z])
    assert np.allclose(C["en"][:2], T.ARBOL_C[:2]) and C["r"] == T.RADIO_C
    p = l.objeto("poste").datos
    assert T.POSTE[1] == pytest.approx(p["en"][1] + p["r"] + 0.6, abs=0.05)


def test_las_manos_llevan_la_lona():
    s = object.__new__(T.Toldo)
    t1, t2 = T.TIEMPOS["levantar"], T.TIEMPOS["levantar"] + T.TIEMPOS["llevar"]
    t3 = t2 + T.TIEMPOS["extender"]
    for k, p0 in ((0, (-260.0, 40.0, 2.0)), (1, (0.0, 300.0, 0.4)), (3, (0.0, 300.0, 0.1))):
        p0 = np.array(p0)
        mano = s._mano(k, p0)
        assert np.allclose(mano(0.0), p0)
        assert np.allclose(mano(t1), [p0[0], p0[1], T.ALTO_LLEVAR])
        assert np.allclose(mano(t2), [p0[0], p0[1] - T.DOBLADO_Y, T.ALTO_LLEVAR])
        fin = mano(t3)
        assert np.allclose(fin, [p0[0], (-1 if k == 1 else 1) * (p0[1] - T.DOBLADO_Y), T.ALTO_LLEVAR])
        assert np.allclose(mano(t3 + 1.0), fin)                # y ahí se queda
        t = np.linspace(0, t3, 400)
        paso = np.linalg.norm(np.diff([mano(x) for x in t], axis=0), axis=1)
        assert paso.max() * 400 / t3 < 700.0                   # sin saltos
    # La mitad del ojal 1 pasa por encima de la cumbrera.
    mano = s._mano(1, np.array([0.0, 300.0, 0.4]))
    assert mano((t2 + t3) / 2)[2] > T.ALTO_LLEVAR + 100.0


def test_alinear():
    rng = np.random.default_rng(0)
    Q = rng.normal(size=(20, 3))
    from nudos.fisica.cuerpos import giro
    R, t = giro(np.array([0.3, -0.2, 0.5])), np.array([1.0, 2.0, -3.0])
    Ra, ta = T.alinear((Q - t) @ R, Q)
    assert np.allclose((Q - t) @ R @ Ra.T + ta, Q) and np.linalg.det(Ra) == pytest.approx(1.0)


# --------------------------------------------------------------------------
# Las fases, con una cuerda recta y una lona de pocas celdas
# --------------------------------------------------------------------------
def _recta(tension=140.0, h=0.5):
    """Una cuerda recta y tensa, como el firme, del nodo 0 hasta cerca del tronco."""
    X = np.column_stack([np.linspace(-196.0, -330.0, int(134 / h) + 1), np.zeros(int(134 / h) + 1),
                         np.full(int(134 / h) + 1, P.CUMBRERA_Z)])
    return X


def _toldo(monkeypatch, celdas=8, tension=140.0):
    monkeypatch.setattr(T, "_primer_cruce", lambda esc, x: 100.0)
    s = T.Toldo(P.Escena(), _recta(), celdas, _callado)
    s.l0 = s.l0 / (1 + tension / T.EA)
    s.cuerda.reposo(s.l0)
    return s


def test_la_cumbrera_sigue_en_la_cuerda(monkeypatch):
    """Al poner la cumbrera, la cuerda fina queda donde estaba, con su largo de reposo, y la de más allá
    del nodo 0 sale de él hacia el árbol B, con su misma tensión: solo baja
    lo que pide su peso."""
    s = _toldo(monkeypatch)
    s.poner_la_cumbrera()
    c = s.c
    assert np.array_equal(c.x[s.fina], s.X[0]) and np.array_equal(s.cuerda.varilla.l[s.g:], s.l0)
    assert np.allclose(c.x[0], T.TRONCO_B) and np.allclose(c.x[s.g], s.X[0][0])
    assert np.allclose(s.cuerda.tension(c.x), 140.0, atol=0.05)
    c.fijos.append(s.g + s.N - 1)
    s.apoyo = False
    c.contactos, c.uniones = [s._contacto()], []
    s._correr("quieta", 0.2)
    assert s.fallas == [] and np.abs(s.X[-1] - s.X[0]).max() < 1.0
    assert s.tension() == pytest.approx(140.0, abs=1.0)
    # Lo que se guarda de la cumbrera va del nodo 0 al árbol B, desde el primer cuadro en que está.
    desde, pos = s.cuerdas["cumbrera"]
    assert desde == 1 and len(pos) == len(s.X) - 1 == 12
    assert np.allclose(pos[-1][0], s.X[-1][0], atol=1e-4) and np.allclose(pos[-1][-1], T.TRONCO_B, atol=1e-4)
    assert s.fases == {"quieta": (0, 12)} and len(s.lonas) == len(s.X)


def test_el_apoyo_baja_y_se_va(monkeypatch):
    """El apoyo baja con la cuerda encima, sin empujarla, y al irse queda solo el tronco."""
    s = _toldo(monkeypatch)
    con = s._contacto()
    arriba = con.solido(1)[:, 2].max()
    con.mover(1, con.solido(1) - [0.0, 0.0, 3.0])
    assert con.solido(1)[:, 2].max() == pytest.approx(arriba - 3.0)
    assert con.V(s.c.x)[:, 2].min() < P.CUMBRERA_Z - 3.0
    s.apoyo = False
    assert len(s._contacto()._solidos) == 1


def test_la_lona_baja_se_tensa_y_sopla(monkeypatch):
    """Las fases de la lona, de prisa y con pocas celdas: los anillos y las cuerdas de los lados toman las
    esquinas, las manos sueltan, nada se atraviesa y cada cuadro tiene todo lo suyo."""
    monkeypatch.setattr(T, "TIEMPOS", {**T.TIEMPOS, "bajar": 0.4, "tensar": 0.3, "quieto": 0.1})
    s = _toldo(monkeypatch)
    s.poner_la_cumbrera()
    s.c.fijos.append(s.g + s.N - 1)
    s.apoyo = False
    s.c.contactos, s.c.uniones = [s._contacto()], []
    s.nodo_prusik = P.nodo_prusik(s.X[-1])
    # La lona ya extendida, 8 d sobre la cumbrera, con las manos en sus esquinas.
    X0 = T.en_el_toldo(s.m, False) + [0.0, 0.0, 8.0]
    s.lona = PiezaLona(Lona(s.m))
    s.sola = T.Conjunto([(s.lona, X0)])
    s.lonas = [X0.astype(np.float32)]
    s.manos = {k: Union(s.ojales[k], -1, k=T.K_MANO, tira=False, ancla=X0[s.ojales[k]].copy(),
                        maximo=T.MANO_PUNTA if k in (0, 2) else T.MANO_LADO) for k in range(4)}
    s.bajar()
    n1 = len(s.X) - 1
    assert n1 == 24 and s.fases["colocar el toldo"] == (0, 24)
    # Los dos prusiks, a 25 cm de su esquina, hacia su árbol.
    x = s.c.x
    assert x[s.anillos[0].j, 0] == pytest.approx(-260.0 - T.PRUSIK_DIST, abs=0.6)
    assert x[s.anillos[2].j, 0] == pytest.approx(260.2 + T.PRUSIK_DIST, abs=2.1)
    s.tensar_el_toldo()
    assert len(s.X) - 1 == n1 + 24 and s.fases["tensar el toldo"] == (24, 48)
    assert not any(m in s.c.uniones for m in s.manos.values())           # las manos soltaron
    assert set(s.lados) == {"lado-poste", "lado-arbol"} and set(s.medidas["tiran"]) >= set(s.lados)
    assert sum(u.fuerza(s.c.x) for _, u in s.lados.values()) > 1.0
    s.soplar(0.1)
    assert s.fases["viento"] == (48, 54) and s.c.aire is not None
    # Nada se atraviesa en ningún cuadro, y la cuerda conserva su largo de reposo.
    assert [f for f in s.fallas if "cuadro" in f] == []
    assert np.array_equal(s.cuerda.varilla.l[s.g:], s.l0)
    # Cada cuadro, con lo suyo: la lona en todos, y las cuerdas desde que el motor las mueve.
    assert len(s.lonas) == len(s.X) == 55 and s.lonas[-1].shape == (len(s.m.P), 3)
    assert {n: d for n, (d, _) in s.cuerdas.items()} == {"cumbrera": 1, "lado-poste": 25, "lado-arbol": 25}
    assert all(d + len(pos) == 55 for d, pos in s.cuerdas.values())
    for nombre, k, ancla in (("lado-poste", 1, T.POSTE), ("lado-arbol", 3, T.ancla_del_arbol_c())):
        P_ = s.cuerdas[nombre][1][-1]
        assert np.linalg.norm(P_[0] - s.lonas[-1][s.ojales[k]]) < 0.3 and np.allclose(P_[-1], ancla, atol=1e-3)

    # Y lo que entrega: las fases y las cuerdas, corridas con lo que había antes.
    antes = [s.X[0] + [0.0, 0.0, 1.0]] * 9 + [s.X[0]]
    p = T.practica(s.esc, antes, {"paso 7": (0, 9)}, ["paso 7: algo"], {"paso 7": {}}, s)
    assert len(p.X) == 9 + 55 and p.fases["paso 7"] == (0, 9) and p.fases["viento"] == (57, 63)
    assert p.deformables["toldo"]["pos"].shape == (64, len(s.m.P), 3)
    assert p.cuerdas["lado-poste"]["desde"] == 9 + 25 and len(p.cuerdas["cumbrera"]["pos"]) == 64 - 10
    assert p.fallas[0] == "paso 7: algo" and "viento" in p.medidas
    assert p.X[0].shape[0] == len(p.X[-1]) == s.N
    assert p.X[-1][p.prusiks["a"], 0] == pytest.approx(-291.2, abs=0.6)
    assert p.cuerdas["cumbrera"]["pos"][-1][p.prusiks["b"], 0] == pytest.approx(291.4, abs=2.1)


def test_peinar_empieza_con_el_nudo_de_la_ficha(modelo_as_de_guia, monkeypatch):
    """La mano que tira del chicote, unos cuadros, con el as de guía de la ficha alrededor del tronco."""
    m = modelo_as_de_guia
    _, poses = P.fichas_arbol(m.spec, m)
    esc = P.Escena()
    esc.ancla = esc.ancla_de(poses[-1])
    X = esc.mundo(poses[-1].X)
    s = T.Toldo(esc, X, celdas=8, aviso=_callado)
    # El nudo empieza en su primer cruce, y la mano sostiene el firme 10 d antes.
    assert s.entra == pytest.approx(100.4, abs=1.0)
    monkeypatch.setattr(T, "PEINAR_TIEMPOS", (0.02, 0.01, 0.02))
    s.peinar()
    assert s.fallas == [] and s.fases == {"peinar": (0, 3)} and len(s.X) == 4
    firme = [u.i for u in s.sostiene]
    assert np.mean(firme) * s.h == pytest.approx(s.entra - T.SOSTIENE, abs=0.3)
    assert np.abs(s.X[-1][firme] - X[firme]).max() < 0.05
    # La mano tira del chicote hacia el árbol A.
    d = (s.X[-1] - X)[-3:].mean(axis=0)
    assert d @ esc.firme < -1e-3 and abs(d @ esc.firme) > 0.5 * np.linalg.norm(d)


# --------------------------------------------------------------------------
# Lo que se guarda
# --------------------------------------------------------------------------
def _practica():
    m = malla(60.0, celdas=6)
    F, N = 12, 7
    X = [np.column_stack([np.arange(N) * 0.2, np.full(N, 0.01 * i), np.full(N, 5.0)]) for i in range(F)]
    # La lona, con un vértice que salta en un cuadro y se queda.
    lonas = np.repeat(np.column_stack([m.P, np.zeros(len(m.P))])[None], F, axis=0).astype(np.float32)
    lonas[6:, 3, 2] += 1.0
    cuerdas = {"cumbrera": {"desde": 4, "pos": np.random.default_rng(0).normal(size=(F - 4, 5, 3)).astype(np.float32)},
               "lado-poste": {"desde": 9, "pos": np.zeros((F - 9, 3, 3), np.float32)}}
    from nudos.fisica.tela import deformable
    return P.Practica(X, {"viento": (0, F - 1)}, [], {"nodos": N}, P.Arbol(apoyo=False),
                      {"toldo": deformable(m, list(lonas))}, 2, np.array([1.0, 0.0, 0.0]), cuerdas, {"a": 5, "b": 1})


def test_lo_que_se_guarda_vuelve_igual(tmp_path):
    p = _practica()
    pieza = PF._pieza(p.X, p.fases, p.fallas, p.medidas, solido=p.solido, extra=p.extra("toldo"))
    PF.guardar("as-de-guia", {"aplicacion": pieza}, destino=tmp_path)
    q = PF.cargar("as-de-guia", tmp_path)["aplicacion"]
    assert np.allclose(q["X"], p.X) and q["prusik"] == 2 and q["prusiks"] == {"a": 5, "b": 1}
    assert q["cuadros"] == 12 and q["nodos"] == 7 and q["escena"] == "toldo" and q["hacia"] == [1.0, 0.0, 0.0]
    assert np.array_equal(q["deformables"]["toldo"]["pos"], p.deformables["toldo"]["pos"])
    assert set(q["cuerdas"]) == {"cumbrera", "lado-poste"}
    for n, c in p.cuerdas.items():
        assert q["cuerdas"][n]["desde"] == c["desde"] and np.array_equal(q["cuerdas"][n]["pos"], c["pos"])
    # Cada cuerda, en un cuadro de la escena: nada mientras el motor no la mueve.
    assert P.cuerda_en(q, "cumbrera", 3) is None and P.cuerda_en(q, "otra", 11) is None
    assert np.allclose(P.cuerda_en(q, "cumbrera", 6), p.cuerdas["cumbrera"]["pos"][2])
    info = json.loads((tmp_path / "as-de-guia" / "cuadros.json").read_text(encoding="utf-8"))
    assert "pos" not in info["aplicacion"]["cuerdas"]["cumbrera"]


def test_la_calidad_mide_la_lona_y_las_demas_cuerdas():
    p = _practica()
    pieza = PF._pieza(p.X, p.fases, p.fallas, p.medidas, solido=p.solido, extra=p.extra("toldo"))
    out = PF._con_calidad({"aplicacion": pieza})["aplicacion"]
    assert out["calidad"]["picos"] == 0
    assert set(out["calidad_otras"]) == {"toldo", "cumbrera", "lado-poste"}
    assert out["calidad_otras"]["toldo"]["picos"] == 1
    assert "calidad_otras" not in PF._con_calidad({"x": PF._pieza(p.X, {}, [], {})})["x"]


def test_la_camara_de_la_previa_mira_el_nudo_en_el_viento():
    p = {"fases": {"colocar el toldo": (100, 700), "tensar el toldo": (700, 940), "viento": (940, 1840)},
         "X": [None] * 1841}
    C = PF._camaras_practica(p, [50, 400, 800, 1000, 940 + 60 * 5, 1700], 30)
    cerca = np.linalg.norm(C[:, :3] - C[:, 3:], axis=1) < 300
    assert list(cerca) == [True, False, False, False, True, False]


def test_las_huellas(monkeypatch):
    """Cambiar el viento no vuelve a atar la mesa ni la repisa, y cambiar la utilería no vuelve a atar el
    toldo; lo que comparten, sí."""
    from nudos import RAIZ
    assert all((RAIZ / p).exists() for p in (*video.CODIGO_TOLDO, *video.CODIGO_PRACTICA))
    for n in ("toldo.py", "fisica/tela.py", "fisica/viento.py", "fisica/conjunto.py", "fisica/acoplado.py"):
        assert f"nudos/{n}" in video.CODIGO_TOLDO and f"nudos/{n}" not in video.CODIGO_PRACTICA
    assert set(video.CODIGO_TOLDO) & set(video.CODIGO_PRACTICA) == {"nudos/practica.py", "nudos/diagnostico.py"}
    monkeypatch.setattr(video, "codigo_atar", lambda: "atar")
    monkeypatch.setattr(video, "_codigo", lambda *rutas: " ".join(sorted(rutas)))
    toldo, mesa = video.codigo_practica("toldo"), video.codigo_practica("mesa-de-campamento")
    assert toldo != mesa and video.codigo_practica("repisa-colgante") == mesa == video.codigo_practica()


def test_el_motor_del_toldo_no_usa_la_utileria():
    """La utilería no está en su huella: en lo que sí está, solo la nombra la mesa (`practica.armar_mesa`)."""
    import inspect

    from nudos import RAIZ
    importa = {p: (RAIZ / p).read_text(encoding="utf-8").count("utileria import") for p in video.CODIGO_TOLDO}
    assert importa.pop("nudos/practica.py") == inspect.getsource(P.armar_mesa).count("utileria import") == 1
    assert set(importa.values()) == {0}
