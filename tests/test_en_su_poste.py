"""La falla de un nudo que va en un poste (nudos/en_su_poste.py). La corrida entera es larga: va con
`python -m nudos prueba-falla`."""
import math
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import en_su_poste as E
from nudos.anfitrion import solido
from nudos.fisica.usar import Usado
from nudos.spec import cargar


def _enrollada(n, r=2.0, zc=2.5):
    """Una cuerda que da n vueltas a un poste a lo largo de x y sale, derecha, hacia quien mira."""
    a = np.linspace(0, 2 * math.pi * n, max(2, int(60 * n)))
    firme = np.column_stack([np.zeros(20), -r - np.linspace(6, 0.3, 20), np.full(20, zc)])
    return np.vstack([firme, np.column_stack([0.2 * a, -r * np.cos(a), zc + r * np.sin(a)])])


def _con(spec, uso):
    return replace(spec, error=replace(spec.error, uso=uso))


def test_cuando_la_falla_va_en_su_poste():
    """El as de guía sigue con el poste en la gaza (fisica.usar); un nudo que va en un poste usa el suyo."""
    guia, balle = cargar("as-de-guia"), cargar("ballestrinque")
    assert guia.error.uso == "tirar-del-firme" and not E.va_en_un_poste(guia)
    assert E.va_en_un_poste(_con(balle, "tirar-del-firme"))
    assert not E.va_en_un_poste(_con(balle, None)) and not E.va_en_un_poste(cargar("amarre-cuadrado"))
    assert not E.va_en_un_poste(replace(balle, error=None))


def test_las_vueltas_que_da_al_poste():
    poste = solido(cargar("ballestrinque").anfitrion)
    for v in (0.5, 1.0, 2.5):
        assert E.vueltas(_enrollada(v, zc=poste.zc), poste) == pytest.approx(v, abs=0.02)


def _firme_de_lado(n):
    """La de `_enrollada`, con la punta del firme a un lado del nudo, como en la ficha, y no enfrente."""
    X = _enrollada(n)
    k = np.linspace(1, 0, 20)[:, None]
    X[:20] += k * (14.0, 3.0, -2.0)
    return X


@pytest.mark.parametrize("lado", [1.0, -1.0])
def test_la_mano_se_pone_enfrente_del_nudo_y_tira_derecho(lado):
    """Sin giros bruscos, sin estirar el firme antes de llegar y sin que importe de qué lado esté la punta."""
    poste = solido(cargar("ballestrinque").anfitrion)
    X = _firme_de_lado(2.0) * (1.0, lado, 1.0)
    P = E.camino(X, poste)
    d = np.diff(P, axis=0) / np.linalg.norm(np.diff(P, axis=0), axis=1)[:, None]
    toca = E.en_el_poste(X, poste)
    assert np.allclose(P[0], X[:3].mean(axis=0)) and np.allclose(d[-1], (0, -lado, 0)) and np.allclose(P[:, 2], P[0, 2])
    assert P[-1][0] == pytest.approx(X[toca, 0].mean()) and np.einsum("ij,ij->i", d[1:], d[:-1]).min() > math.cos(0.2)
    firme = np.linalg.norm(np.diff(X[:toca[0] + 1], axis=0), axis=1).sum()
    assert np.linalg.norm(P - X[toca[0]], axis=1)[:-2].max() < firme + poste.rb
    mano = E.ManoEnfrente([0], (1, 0, 0), puntos=P)
    for avance, k in ((0.0, 0), (1e3, -1)):
        mano.rapidez(1.0, avance)
        assert np.allclose(mano.direccion, d[k])


def test_un_firme_acostado_en_el_palo_todavia_no_lo_rodea():
    """El de la vuelta de braza toca el palo desde su punta: la mano lo levanta y se pone enfrente de donde dobla.
    En los demás, la cuerda rodea el poste desde que lo toca."""
    poste = solido(cargar("ballestrinque").anfitrion)
    suelto = _firme_de_lado(2.0)
    assert E.donde_rodea(suelto, poste) == E.en_el_poste(suelto, poste)[0]
    a = np.linspace(0, 4 * math.pi, 120)
    X = np.column_stack([0.2 * a, -poste.rb * np.cos(a), poste.zc + poste.rb * np.sin(a)])
    X = np.vstack([np.column_stack([np.arange(-12, 0, 0.2), np.full(60, X[0, 1]), np.full(60, poste.zc)]), X])
    k = E.donde_rodea(X, poste)
    assert E.en_el_poste(X, poste)[0] == 0 and 50 <= k <= 60
    P = E.camino(X, poste)
    assert P[-1][0] == pytest.approx(X[k, 0]) and P[-2][1] == pytest.approx(-poste.rb - 0.2 * k, abs=0.1)


def test_tira_hasta_que_la_cuerda_queda_libre(monkeypatch):
    """Con el poste y el nudo un poco más arriba, para que la mesa no apriete la cuerda, y el poste más largo, para
    que no salga por la punta. Lo que sale va a la altura de la ficha y se corta con la cuerda ya libre."""
    anf = cargar("ballestrinque").anfitrion
    X, visto = _firme_de_lado(2.0), {}
    lejos = X - (0.0, 30.0, 0.0)

    def usar(x, manos, poste, maximo):
        visto.update(X=x, mano=manos[0], poste=poste, maximo=maximo, ajustes=(E.U.DESHECHO, E.U.VISC_USO))
        xs = [x] * 10 + [lejos + (0.0, 0.0, E.ALZA)] * 90
        return Usado(xs, [[y[0]] for y in xs], poste, {"quieto": (0, 5), "usar": (5, 99)}, [], {"termina": "tiempo"}, ["poste"])

    monkeypatch.setattr(E, "usar", usar)
    antes = E.U.DESHECHO, E.U.VISC_USO
    u = E.tirar(X, anf)
    assert visto["ajustes"][0] > E.MAXIMO == visto["maximo"] and visto["ajustes"][1] == E.AIRE < antes[1]
    assert (E.U.DESHECHO, E.U.VISC_USO) == antes      # los demás usos siguen con los suyos
    assert np.allclose(visto["X"] - X, (0, 0, E.ALZA)) and visto["poste"].zc == pytest.approx(solido(anf).zc + E.ALZA)
    assert (visto["poste"].desde, visto["poste"].hasta) == (anf.desde - E.LARGO, anf.hasta + E.LARGO)
    assert list(visto["mano"].nodos) == [0, 1, 2] and visto["mano"].fuerza == E.FUERZA
    n = 10 + int(E.DESPUES * 60) + 1
    assert len(u.X) == len(u.manos) == u.medidas["cuadros"] == n and u.fases == {"quieto": (0, 5), "usar": (5, n - 1)}
    assert np.allclose(u.X[0], X) and np.allclose(u.X[-1], lejos) and np.allclose(u.manos[-1][0], lejos[0])
    assert u.solido is None and u.utileria == [] and u.fallas == [] and u.medidas["libre"] == pytest.approx(10 / 60, abs=0.01)
    # Si se corre hasta la punta del poste de la ficha, no sirve: saldría por ahí y no por desenrollarse.
    assert any("se corre por el poste" in f for f in E.tirar(X + (13.0, 0.0, 0.0), anf).fallas)
    # Si aguanta, no se corta.
    monkeypatch.setattr(E, "usar", lambda x, *a, **k: Usado([x] * 50, [[x[0]]] * 50, None, {"quieto": (0, 49)}, [], {"termina": "detenida"}))
    u = E.tirar(X, anf)
    assert len(u.X) == 50 and u.medidas["libre"] is None and u.medidas["vueltas"] == pytest.approx((2.0, 2.0), abs=0.1)


def test_la_falla_tiene_que_verse(monkeypatch):
    """Bien hecho, el nudo se detiene con sus vueltas; con el error, la cuerda queda libre."""
    casos = {"b": dict(termina="detenida", vueltas=(2.6, 2.4), libre=None), "m": dict(termina="tiempo", vueltas=(2.6, 0.4), libre=5.0),
             "corre": dict(termina="tiempo", vueltas=(2.6, 2.5), libre=None), "pierde": dict(termina="detenida", vueltas=(2.6, 1.6), libre=None),
             "queda": dict(termina="detenida", vueltas=(2.6, 0.4), libre=None)}
    monkeypatch.setattr(E, "tirar", lambda X, anf: Usado([], [], None, {}, [], dict(casos[X])))
    for bien, mal, fallas in (("b", "m", 0), ("b", "queda", 1), ("corre", "m", 1), ("pierde", "m", 1), ("m", "b", 2)):
        ub, um = E.bien_y_mal(bien, mal, None)
        assert len(ub.fallas) + len(um.fallas) == fallas, (bien, mal)


def test_con_que_nudos_se_arma(monkeypatch):
    """Con la última pose del video y con lo atado con el error o, sin atar, con su última pose."""
    monkeypatch.setattr("nudos.animar.poses_atado", lambda m: [None, SimpleNamespace(X="bien")])
    monkeypatch.setattr("nudos.animar.poses_con_error", lambda m, pasos: [None, SimpleNamespace(X="pose")])
    monkeypatch.setattr(E, "bien_y_mal", lambda b, m, anf: (b, m, anf))
    spec = SimpleNamespace(anfitrion="poste")
    assert E.falla(spec, None) == ("bien", "pose", "poste")
    assert E.falla(spec, None, terminado="atado") == ("bien", "atado", "poste")


def test_animar_no_lo_importa():
    """Agregar o cambiar esta falla no vuelve a atar ningún nudo."""
    from nudos import cache
    for modulo in ("nudos.animar", "nudos.construir"):
        assert "nudos.en_su_poste" not in cache.cierre(modulo)


def _cuadros(n):
    return [np.column_stack([np.arange(6) * 0.2, np.full(6, float(i)), np.zeros(6)]) for i in range(n)]


@pytest.mark.parametrize("slug,suyo", [("ballestrinque", True), ("as-de-guia", False)])
def test_el_video_y_la_prueba_lo_usan_en_su_poste(slug, suyo, monkeypatch, tmp_path):
    """`video.errores` y `prueba-falla` tiran del nudo en su poste; el as de guía sigue con el de la gaza. Y
    solo la huella del primero lleva este archivo. El ballestrinque tiene el error en su último paso: no queda nada
    por atar después, y el nudo terminado con el error es el último cuadro del error."""
    from nudos import animar, prueba_falla, video
    from nudos.animar import Animado
    spec = _con(cargar(slug), "tirar-del-firme")
    tramo = Animado(5, "mano", _cuadros(4), {}, {}, {}, [], {})
    pose = SimpleNamespace(puntos=np.zeros((2, 3)), resaltado=(0.0, 1.0), n=5, X=_cuadros(1)[0], tramo_ficha=lambda: (0.0, 1.0))
    visto, codigo = [], []
    uso = lambda quien: lambda s, m, pasos=None, terminado=None: visto.append((quien, terminado[0, 1])) or (   # noqa: E731
        Usado(_cuadros(5), [], None, {}, [], {"termina": "detenida", "avance": [1.0]}),
        Usado(_cuadros(7), [], None, {}, [], {"termina": "deshecho", "avance": [9.0]}))
    monkeypatch.setattr(E, "falla", uso("suyo"))
    monkeypatch.setattr(animar, "falla", uso("gaza"))
    monkeypatch.setattr(animar, "pose_error", lambda m: (pose, pose))
    monkeypatch.setattr(animar, "poses_atado", lambda m: [pose])
    monkeypatch.setattr(animar, "poses_con_error", lambda m, p: [pose, pose])
    monkeypatch.setattr(animar, "pasos_con_error", lambda s: [])
    monkeypatch.setattr(animar, "animar_error", lambda s, m: tramo)
    monkeypatch.setattr(animar, "terminar_con_error", lambda s, m, p: [tramo] if s.error.paso < len(s.pasos) else [])
    monkeypatch.setattr(video, "carpeta_cuadros", lambda s: tmp_path / s)
    monkeypatch.setattr(video, "_codigo", lambda *rutas: codigo.extend(rutas) or "codigo")
    modelo = SimpleNamespace(spec=spec)
    e = video.errores(modelo, aviso=lambda *a: None)
    ps = prueba_falla._piezas_del_error(modelo, aviso=lambda *a: None)
    assert (len(e.bien), len(e.mal)) == (len(ps["falla-bien"]["X"]), len(ps["falla-mal"]["X"])) == (5, 7)
    assert len(e.terminar) == len(ps["terminar"]["X"]) == (1 if suyo else 4) and e.terminar[-1][0, 1] == 3.0
    assert visto == [("suyo" if suyo else "gaza", 3.0)] * 2
    assert set(codigo) == ({"nudos/en_su_poste.py"} if suyo else set())


def test_la_previa_encuadra_el_nudo_como_el_video():
    """La pieza no trae el poste, que es el de la ficha: se encuadra el nudo, y no el firme que se va con la mano."""
    from nudos import prueba_falla
    X = np.vstack([_enrollada(2.0), [(0.0, -40.0, 0.5)]])
    p = prueba_falla._pieza([X, X], {}, [], {})
    pts = prueba_falla._puntos_a_encuadrar(SimpleNamespace(spec=cargar("ballestrinque")), "falla-mal", p)
    assert 2 < len(pts) < len(X) and np.abs(pts[:, 1]).max() < 7.5


def test_la_braza_se_termina_con_el_error(monkeypatch):
    """Los pasos 4 y 5 con el medio cote del error, un poco corrido (con el de la ficha, las vueltas no caben junto a él).
    Solo el cruce del error va al revés; las demás etiquetas conservan su encima o debajo."""
    from nudos.animar import pasos_con_error
    monkeypatch.setenv("NUDOS_MOTOR", "1")       # como la ata el video
    spec = cargar("vuelta-de-braza")
    pasos = pasos_con_error(spec)
    assert E.va_en_un_poste(spec) and [r.n for r in pasos] == [4, 5]
    for r, p in zip(pasos, spec.pasos[3:]):
        assert r.fallas == []
        # La construida va renumerada: se compara cruce por cruce a lo largo de la cuerda.
        al_reves = [b[:-1] for b, m in zip(p.secuencia, r.secuencia, strict=True) if b[-1] != m[-1]]
        assert al_reves == ["1", "1"], (p.secuencia, r.secuencia)
