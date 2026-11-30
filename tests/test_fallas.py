"""Las fallas con cuerpos que se mueven (T21e, nudos/fallas.py): la tabla de la eslinga y el palo del
amarre. Las corridas enteras son largas: van con `python -m nudos prueba-falla`."""
import math
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import fallas as F
from nudos.anfitrion import Cruz
from nudos.fisica.cuerpos import Movido, giro
from nudos.fisica.usar import Usado
from nudos.spec import cargar


@pytest.fixture(scope="module")
def eslinga():
    return cargar("eslinga-de-andamio")


@pytest.fixture(scope="module")
def amarre():
    return cargar("amarre-cuadrado")


def _en(pivote, w):
    """La matriz de un giro w alrededor de un punto."""
    M = np.eye(4)
    M[:3, :3] = giro(np.asarray(w, float))
    M[:3, 3] = np.asarray(pivote, float) - M[:3, :3] @ np.asarray(pivote, float)
    return M


def test_la_tabla_pesa_lo_suyo_y_se_apoya_en_sus_esquinas(eslinga):
    """La tabla entera (1 m de pino de 9,6 × 2,4 cm) pesa 1,15 kg y descansa a la altura de la ficha."""
    c = F.tabla(eslinga.anfitrion)
    assert c.peso == pytest.approx(1.15 * 9.81, rel=0.01)
    assert c.suelo == pytest.approx(c.tab.zc - c.tab.grueso / 2) and len(c.apoyos) == 8
    assert sorted(set(c.apoyos[:, 2])) == pytest.approx([c.suelo, c.suelo + c.tab.grueso])
    assert c.apoyos[:, 0].min() == -F.LARGO_TABLA and c.apoyos[:, 0].max() == 0.0
    assert c.solido.V[:, 0].min() < -F.LARGO_TABLA + 1 and abs(c.solido.V[:, 0].max()) < 1


def test_la_postura_de_la_tabla():
    """Cuánto sube la punta, cuánto se inclina y cuánto gira alrededor de su largo, por separado."""
    assert F.postura(np.eye(4)) == pytest.approx((0.0, 0.0, 0.0))
    a = math.radians(5)
    sube, inclina, gira = F.postura(_en((-F.LARGO_TABLA, 0, 1.0), (0, -a, 0)))
    assert inclina == pytest.approx(5.0) and gira == pytest.approx(0.0, abs=1e-9)
    assert sube == pytest.approx(F.LARGO_TABLA * math.sin(a), rel=0.02)
    for g in (12.0, -40.0, 120.0):
        _, i, gira = F.postura(_en((0, 0, 2.5), (math.radians(g), 0, 0)))
        assert gira == pytest.approx(g) and i == pytest.approx(0.0, abs=1e-9)
    assert F.postura(_en((0, 0, 2.5), (0, 0, 0.3)))[1:] == pytest.approx((0.0, 0.0), abs=1e-9)


def test_las_manos_toman_los_dos_extremos():
    """Una mano por extremo, a la misma distancia del medio de la tabla, hacia arriba y hacia adentro; lo
    que sobra de la cuerda queda más allá de la mano."""
    y = np.concatenate([np.linspace(-30, 0, 61), np.linspace(0.5, 22, 44)])
    X = np.column_stack([np.zeros_like(y), y, np.zeros_like(y)])
    a, b = F.manos_de_la_tabla(X, 100.0)
    assert len(a.nodos) == len(b.nodos) == F.TOMA
    assert X[a.nodos, 1].min() == pytest.approx(-F.A_LOS_LADOS) and X[b.nodos, 1].max() == pytest.approx(F.A_LOS_LADOS)
    assert a.direccion[2] > 0.95 and a.direccion[1] > 0 > b.direccion[1]
    assert all(np.allclose(m.direccion, [0, 0, 1]) for m in F.manos_de_la_tabla(X, 100.0, 0.0))


def test_cuando_paran_las_manos_de_la_tabla(eslinga, monkeypatch):
    """Con la tabla arriba y derecha, o volteada, o la cuerda afuera, las manos frenan y se mira un momento
    más; con la tabla arriba pero girando, siguen."""
    a = np.linspace(-math.pi, math.pi, 161)
    X = np.column_stack([np.zeros(161), 20 * np.sin(a), 2.5 - 10 * np.cos(a)])      # una vuelta a la tabla
    afuera = X + [0.0, 0.0, 60.0]

    def corre(camino, zafa=None, **kw):
        def mover(x0, cuerpos, cuadros, frenar, parar, **_):
            m = Movido([x0], [[np.eye(4)]], [[]])
            c, frena = SimpleNamespace(matriz=np.eye(4)), False
            for i in range(1, cuadros + 1):
                c.matriz = c.matriz if frena else camino(i)
                # La cuerda va con la tabla, hasta que se zafa.
                x = (afuera if zafa is not None and i >= zafa else x0) @ c.matriz[:3, :3].T + c.matriz[:3, 3]
                m.X.append(x)
                m.matrices[0].append(c.matriz)
                frena = frena or frenar(i, x, [c])
                if parar(i, x, [c]):
                    break
            return m
        monkeypatch.setattr(F, "mover", mover)
        monkeypatch.setattr(F, "comprobar", lambda *a, **k: [])
        return F.subir_la_tabla(X, eslinga.anfitrion, **kw)

    def sube(i, g=0.0):
        return _en((-F.LARGO_TABLA, 0, 1.0), (0, -math.radians(0.03 * i), 0)) @ _en((0, 0, 2.5), (math.radians(g), 0, 0))

    u = corre(sube)
    assert u.medidas["termina"] == "arriba" and F.SUBE <= u.medidas["sube"] < F.SUBE + 1
    assert len(u.movimientos["tablon"]) == len(u.X) == u.fases["arriba"][1] + 1
    u = corre(lambda i: sube(i, 0.5 * i))
    assert u.medidas["termina"] == "volteada" and u.medidas["gira_max"] >= F.VOLTEA
    u = corre(lambda i: sube(i, 0.5 * i), zafa=100)
    assert u.medidas["termina"] == "suelta" and u.fases["suelta"] == (100, len(u.X) - 1)
    assert len(u.X) == 100 + round(1.6 * 60) + 1
    # Con una sola eslinga, el giro no cuenta: las manos paran donde la tabla llega.
    u = corre(lambda i: sube(i, 20.0), sube=30.0, derecha=F.VOLTEA)
    assert u.medidas["termina"] == "arriba" and 30.0 <= u.medidas["sube"] < 31.0


def _usado(**medidas):
    return Usado([], [], None, {}, [], medidas)


def test_la_falla_de_la_eslinga_tiene_que_verse(monkeypatch):
    """Bien hecha, la tabla sube derecha; con el error, gira o se suelta. Si no, es una falla de la pieza."""
    casos = {"b": dict(termina="arriba", gira_max=4.5), "m": dict(termina="volteada", gira_max=150.0),
             "s": dict(termina="suelta", gira_max=3.0), "x": dict(termina="arriba", gira_max=4.5),
             "g": dict(termina="arriba", gira_max=20.0), "p": dict(termina="arriba", gira_max=8.5)}
    monkeypatch.setattr(F, "subir_la_tabla", lambda X, anf: _usado(**casos[X]))
    for bien, mal, fallas in (("b", "m", 0), ("b", "s", 0), ("b", "x", 1), ("g", "m", 1), ("p", "m", 1), ("m", "m", 1)):
        ub, um = F.falla_de_la_eslinga(bien, mal, None)
        assert len(ub.fallas) + len(um.fallas) == fallas, (bien, mal)


def test_la_falla_del_amarre_tiene_que_verse(monkeypatch):
    casos = {"b": dict(gira_max=1.2, corre_max=0.1), "m": dict(gira_max=19.0, corre_max=1.4),
             "poco": dict(gira_max=8.0, corre_max=1.4), "quieto": dict(gira_max=19.0, corre_max=0.1)}
    tensiones = []
    monkeypatch.setattr(F, "empujar", lambda X, anf, tension=0.0: tensiones.append(tension) or _usado(**casos[X]))
    for bien, mal, fallas in (("b", "m", 0), ("b", "poco", 1), ("b", "quieto", 1), ("m", "m", 1)):
        ub, um = F.falla_del_amarre(bien, mal, None)
        assert len(ub.fallas) + len(um.fallas) == fallas, (bien, mal)
    assert tensiones[:2] == [F.TENSION_AMARRE, 0.0]       # el bien hecho va tenso; el flojo, no


def test_el_amarre_apretado_va_tenso(amarre):
    """Lo atado, más corto que como está, con su tensión; lo que está lejos de la madera o del cruce, igual."""
    from nudos.fisica.materiales import CUERDA_8MM
    cruz = Cruz(amarre.anfitrion)
    x = np.arange(-20.0, 20.01, 0.2)
    junto = np.column_stack([x, np.full(len(x), cruz.radio + 0.5), np.full(len(x), cruz.zt)])
    lejos = junto + [0.0, 6.0, 30.0]
    L = F.tensos(junto, cruz, 100.0)
    cerca = np.abs(x[:-1] + 0.1) < 11.0
    assert np.allclose(L[cerca], 0.2 / (1 + 100.0 / CUERDA_8MM.EA)) and np.allclose(L[np.abs(x[:-1]) > 13], 0.2)
    assert np.allclose(F.tensos(lejos, cruz, 100.0), 0.2) and np.allclose(F.tensos(junto, cruz, 0.0), 0.2)


def test_el_empujon_se_mide_desde_que_empieza():
    """Lo que la cuerda se acomoda antes de empujar no cuenta; lo que vuelve al soltar, sí."""
    n, k = 157, int(round(F.EMPUJA[0] * 60))

    def matrices(giros, corre):
        Ms = np.repeat(np.eye(4)[None], n, axis=0)
        g = np.radians(giros)
        Ms[:, 0, 0] = Ms[:, 1, 1] = np.cos(g)
        Ms[:, 1, 0], Ms[:, 0, 1] = np.sin(g), -np.sin(g)
        Ms[:, 1, 3] = corre
        return list(Ms)
    g, c = np.full(n, -0.8), np.full(n, -0.17)      # se acomodó antes de empujar, y de ahí
    g[:k], c[:k] = np.linspace(0, -0.8, k), np.linspace(0, -0.17, k)
    g[k:] = -0.8 + 2.5 * np.sin(np.linspace(0, math.pi, n - k))       # gira 2,5° y vuelve
    c[k:] = -0.17 + 0.02 * np.sin(np.linspace(0, math.pi, n - k))
    m = F.medidas_del_empuje(matrices(g, c))
    assert m == {"gira_max": 2.5, "corre_max": 0.02, "gira": 0.0, "corre": 0.0}
    assert m["gira_max"] < F.BIEN_GIRA and m["corre_max"] < F.BIEN_CORRE


def test_el_palo_de_arriba_gira_y_corre(amarre):
    """El palo pesa lo suyo, y solo gira alrededor del eje vertical y se corre a lo largo del de abajo. La
    malla llega hasta donde llega la cuerda."""
    cruz = Cruz(amarre.anfitrion)
    c = F.palo_de_arriba(cruz)
    assert c.n == 2 and c.peso == pytest.approx(F.MADERA * math.pi * 2.5 ** 2 * 40 * F.D ** 3 * 9.81)
    assert np.allclose(c.corre, [[0, 1, 0]]) and np.allclose(c.gira, [[0, 0, 1]])
    assert np.abs(c.solido.V[:, 0]).max() == pytest.approx(F.MALLA_PALO / 2)
    assert np.allclose(c.de((20.0, 0, cruz.zt), np.array([0.5, 0.0])), [[20.0, 0.5, cruz.zt]])


def test_empujar_un_palo_sin_amarre(amarre, monkeypatch):
    """Sin nada que lo sostenga, la mano lleva la punta del palo hasta su recorrido, y lo suelta: las
    medidas y las fases salen de las matrices."""
    monkeypatch.setattr(F, "EMPUJA", (0.05, 0.4))
    X = np.column_stack([np.linspace(60, 70, 41), np.zeros(41), np.full(41, 30.0)])
    u = F.empujar(X, amarre.anfitrion, maximo=0.5)
    assert u.fallas == []
    assert len(u.X) == 31 and len(u.movimientos["palo-arriba"]) == 31
    assert u.fases == {"quieto": (0, 3), "empujar": (3, 24), "soltar": (24, 30)}
    M = u.movimientos["palo-arriba"][-1]
    punta = M[:3, :3] @ [18.0, 0, 8.5] + M[:3, 3]
    assert 0.5 < punta[1] < F.RECORRIDO_EMPUJE + 4.0 and punta[2] == pytest.approx(8.5)
    assert u.medidas["gira_max"] > 1.0


def test_que_se_usa_en_cada_falla(amarre, eslinga, monkeypatch):
    """La falla toma lo que se ve de la cuerda; y la de una sola eslinga va con el nudo bien hecho."""
    X = np.column_stack([np.arange(101) * 0.2, np.zeros(101), np.zeros(101)])
    pose = SimpleNamespace(X=X, h=0.2, visible=None)
    monkeypatch.setattr("nudos.animar.poses_atado", lambda modelo: [pose])
    visto = {}
    monkeypatch.setitem(F.USOS, "empujar", lambda b, m, anf: visto.update(bien=b, mal=m, anf=anf))
    F.falla(amarre, SimpleNamespace(apretado=None), X, visible=10.0)
    assert len(visto["bien"]) == 101 and len(visto["mal"]) == 51 and visto["anf"] is amarre.anfitrion
    # El amarre bien hecho es el apretado de la ficha.
    assert np.allclose(F.bien_hecho(amarre, SimpleNamespace(apretado=SimpleNamespace(puntos=X[:7]))), X[:7])
    monkeypatch.setattr(F, "levantar_de_una_punta", lambda X, anf: len(X))
    assert F.otros(eslinga, None) == {"sola": 101}
    assert F.otros(amarre, None) == {}


def test_los_cuerpos_para_dibujar(amarre, eslinga):
    palos = F.cuerpos_de(amarre)
    assert [c["nombre"] for c in palos] == ["palo-abajo", "palo-arriba"]
    t, = F.cuerpos_de(eslinga)
    assert t["nombre"] == "tablon" and t["centro"][0] + t["medio"][0] == 0.0
    assert t["centro"][2] - t["medio"][2] == pytest.approx(F.tabla(eslinga.anfitrion).suelo)


def test_animar_no_importa_las_fallas():
    """Agregar o cambiar una falla no vuelve a atar los pilotos ni a construir los nudos."""
    from nudos import cache
    for modulo in ("nudos.animar", "nudos.construir"):
        assert not {"nudos.fallas", "nudos.fisica.cuerpos", "nudos.fisica.acoplado"} & set(cache.cierre(modulo))


# --- Lo que guardan el video y la prueba ------------------------------------------------------------
def _cuadros(n, nodos=6):
    return [np.column_stack([np.arange(nodos) * 0.2, np.full(nodos, float(i)), np.zeros(nodos)]) for i in range(n)]


def _con_palo(n):
    M = np.repeat(np.eye(4)[None], n, axis=0)
    M[:, 1, 3] = np.arange(n)
    return Usado(_cuadros(n), [], None, {"empujar": (0, n - 1)}, [], {"gira_max": 1.0}, [], {"palo-arriba": M})


def test_el_video_guarda_la_falla_con_cuerpos(amarre, monkeypatch, tmp_path):
    """El error de una plantilla se guarda con lo que se ve de la cuerda en cada cuadro y con la matriz de
    cada cuerpo, y vuelve igual de lo guardado sin atar otra vez."""
    from nudos import animar, video
    from nudos.animar import Animado
    tramo = lambda n, k: Animado(n, "mano", _cuadros(k), {}, {}, {}, [], {}, visible=[0.5 + 0.1 * i for i in range(k)])   # noqa: E731
    pose = SimpleNamespace(puntos=np.zeros((2, 3)), resaltado=(0.0, 1.0))
    veces = []
    monkeypatch.setattr(video, "carpeta_cuadros", lambda slug: tmp_path / slug)
    monkeypatch.setattr(video, "USOS_DEL_MOTOR", ("empujar",))
    monkeypatch.setattr(animar, "pose_error", lambda m: (None, pose))
    monkeypatch.setattr(animar, "poses_atado", lambda m: [pose])
    monkeypatch.setattr(animar, "pasos_con_error", lambda s: [])
    monkeypatch.setattr(animar, "animar_error", lambda s, m: veces.append(1) or tramo(3, 4))
    monkeypatch.setattr(animar, "terminar_con_error", lambda s, m, p: [tramo(4, 3), tramo(5, 3)])
    visto = {}
    monkeypatch.setattr(F, "falla", lambda s, m, t, v: visto.update(t=t, v=v) or (_con_palo(5), _con_palo(7)))
    monkeypatch.setattr(F, "otros", lambda s, m: {"sola": _con_palo(2)})
    modelo = SimpleNamespace(spec=amarre)
    for _ in range(2):
        e = video.errores(modelo, aviso=lambda *a: None)
        assert (len(e.error), len(e.terminar), len(e.bien), len(e.mal)) == (4, 5, 5, 7)
        assert e.visible["error"] == pytest.approx([0.5, 0.6, 0.7, 0.8])
        assert e.visible["terminar"] == pytest.approx([0.5, 0.6, 0.7, 0.6, 0.7])
        assert np.allclose(e.movimientos["mal"]["palo-arriba"][:, 1, 3], np.arange(7))
        assert len(e.otras["sola"]) == 2 and len(e.movimientos["sola"]["palo-arriba"]) == 2
    assert len(veces) == 1 and visto["v"] == pytest.approx(0.7) and np.allclose(visto["t"], _cuadros(3)[-1])


def test_la_prueba_guarda_la_variante_y_sus_fallas(amarre, monkeypatch, tmp_path):
    """Las piezas del error de una plantilla: el error desde la última pose igual, el terminado con él y
    las dos fallas, con lo que se ve y la matriz del palo, y vuelven de lo guardado."""
    from nudos import animar, prueba_falla as PF
    from nudos.animar import Animado
    n0 = animar.primer_paso_de(amarre, "floja")
    P = [SimpleNamespace(n=p.n, resaltado=(0.0, float(p.n))) for p in amarre.pasos]
    monkeypatch.setattr(animar, "poses_de_variante", lambda m: P)
    monkeypatch.setattr(animar, "_atar_plantilla", lambda s, ps: [
        Animado(p.n, "mano", _cuadros(3), {}, {}, {}, [], {}, visible=[1.0, 1.1, 1.2]) for p in ps[1:]])
    monkeypatch.setattr(F, "falla", lambda s, m, t, v: (_con_palo(5), _con_palo(7)))
    ps = PF._piezas_del_error(SimpleNamespace(spec=amarre), aviso=lambda *a: None)
    assert list(ps) == ["error", "terminar", "falla-bien", "falla-mal"]
    e = amarre.error.paso
    assert len(ps["error"]["X"]) == 2 * (e - n0 + 1) + 1 and ps["error"]["resaltado"] == [0.0, float(e)]
    assert len(ps["terminar"]["X"]) == 2 * (len(P) - e) + 1
    for p in ps.values():
        assert "visible" not in p or len(p["visible"]) == len(p["X"])
    PF.guardar("amarre-cuadrado", ps, tmp_path)
    q = PF.cargar("amarre-cuadrado", tmp_path)
    assert list(q) == list(ps)
    assert np.allclose(q["falla-mal"]["movimientos"]["palo-arriba"][:, 1, 3], np.arange(7))
    assert q["terminar"]["visible"] == ps["terminar"]["visible"]
