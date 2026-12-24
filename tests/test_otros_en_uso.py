"""Los otros errores animados (nudos/otros_en_uso.py), sin correr el motor: sus formas, sus manos, sus topes y lo guardado."""
import json
import math
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import cache, en_su_poste, tira_del_chicote
from nudos import otros_en_uso as O
from nudos.cruces import encontrar_cruces
from nudos.fisica.usar import Usado
from nudos.spec import cargar


def _uso(**medidas):
    return Usado([np.zeros((4, 3))] * 3, [], None, {"todo": (0, 2)}, [], medidas)


@pytest.mark.parametrize("slug, clave", [("tensor", "otro-2"), ("fugitivo", "otro-1"), ("eslinga-de-barril", "otro-2"),
                                         ("ballestrinque-doble", None), ("rizo", None)])
def test_cada_uso_es_de_un_otro_error_de_la_especificacion(slug, clave):
    assert O.clave(cargar(slug)) == clave


def test_no_entra_en_la_huella_del_atado():
    assert "nudos.otros_en_uso" not in cache.cierre("nudos.animar")


def test_los_senos_cambiados_son_el_mismo_nudo_con_los_extremos_al_reves():
    from nudos.construir import construir
    s = cargar("fugitivo")
    r = construir(s).pasos[-1]
    X, h = np.asarray(r.puntos, float), r.h
    Y = O.senos_cambiados(X, s.anfitrion)
    assert len(Y) == len(X)
    assert len(encontrar_cruces(Y, h)) == len(encontrar_cruces(X, h))
    tramos = np.linalg.norm(np.diff(Y, axis=0), axis=1)
    assert tramos.max() < 1.2 * h
    toca = en_su_poste.en_el_poste(Y, O.solido(s.anfitrion))
    assert (len(Y) - 1 - toca[-1]) * h == pytest.approx(O.CORTO, abs=2 * h)      # el chicote, corto
    assert np.linalg.norm(Y[0] - Y[toca[0]]) > 2 * O.CORTO                        # y el firme, largo


@pytest.mark.parametrize("corrida", [0.0, O.CORRIDA])
def test_la_eslinga_corrida_pasa_a_esa_distancia_del_centro(corrida):
    s = cargar("eslinga-de-barril")
    X = O.eslinga_corrida(s, corrida)
    bajo = X[X[:, 2] < 1.2]
    assert np.hypot(bajo[:, 0], bajo[:, 1]).min() == pytest.approx(corrida, abs=0.15)
    assert len(encontrar_cruces(X, 0.2)) >= 4


def test_la_mano_del_tensor_se_abre_y_la_otra_no(monkeypatch):
    vistas = []

    def usar(X, manos, poste, maximo):
        vistas.append(manos)
        for t in (0.5, 2.9, 3.1):
            for m in manos:
                m.rapidez(t, 0.0)
        return _uso(termina="tiempo")
    monkeypatch.setattr(O.U, "usar", usar)
    s = cargar("tensor")
    X = np.column_stack([np.linspace(0, 40, 200), np.zeros(200), np.full(200, 0.5)])
    detenida = O.U.DETENIDA
    O.tensor(X, s.anfitrion), O.tensor(X, s.anfitrion, math.inf)
    (firme, chicote), (_, sostenido) = vistas
    assert chicote.fuerza < 1e-3 < firme.fuerza and sostenido.fuerza == 2 * en_su_poste.FUERZA
    assert O.U.DETENIDA == detenida


@pytest.mark.parametrize("mal, bien, falla", [(8.3, 0.6, None), (2.0, 0.6, "no se afloja"), (8.3, 3.0, "sostenido, el firme cede")])
def test_los_topes_del_tensor(monkeypatch, mal, bien, falla):
    monkeypatch.setattr(O, "tensor", lambda X, a, suelta=O.SUELTA: _uso(cede=bien if suelta == math.inf else mal))
    fallas = O.uso_del_tensor(None, None).fallas
    assert fallas == [] if falla is None else falla in fallas[0]


@pytest.mark.parametrize("termina, falla", [("detenida", None), ("tiempo", "no aguantó el tirón del firme")])
def test_los_topes_del_fugitivo(monkeypatch, termina, falla):
    donde = []
    monkeypatch.setattr(O, "senos_cambiados", lambda X, a: X)
    monkeypatch.setattr(O, "fugitivo_cambiado", lambda X, a: (donde.append(X[0, 0]), _uso())[1])
    monkeypatch.setattr(O.E, "tirar", lambda X, a: _uso(termina=termina))
    fallas = O.uso_del_fugitivo(np.zeros((4, 3)), None).fallas
    assert donde == [O.A_LA_IZQUIERDA]
    assert fallas == [] if falla is None else falla in fallas[0]


@pytest.mark.parametrize("mal, bien, falla", [((31.1, None), (0.4, None), None), ((12.0, None), (0.4, None), "no se inclina"),
                                              ((39.0, 3.3), (0.4, None), "se sale"), ((31.1, None), (5.0, None), "no sube derecho")])
def test_los_topes_de_la_eslinga(monkeypatch, mal, bien, falla):
    X = np.column_stack([np.arange(10.0), np.zeros(10), np.zeros(10)])
    monkeypatch.setattr(O, "eslinga_corrida", lambda s, d: X + (0, 0, d))
    medir = lambda g, sale: _uso(inclina=g, inclina_max=g, sale=sale)   # noqa: E731
    monkeypatch.setattr(O, "levantar", lambda X, a: medir(*(mal if X[0, 2] else bien)))
    fallas = O.uso_de_la_eslinga(np.zeros((12, 3)), None, None).fallas
    assert fallas == [] if falla is None else falla in fallas[0]


def test_lo_atado_se_guarda_y_vuelve_igual(monkeypatch, tmp_path):
    monkeypatch.setenv("NUDOS_CUADROS", str(tmp_path))
    X = np.random.default_rng(0).normal(size=(5, 3))
    monkeypatch.setattr(tira_del_chicote, "apretado", lambda m: X)
    veces = []

    def uso(X, spec):
        veces.append(1)
        return Usado([X, X + 1], [], None, {"levantar": (0, 1)}, [], {"inclina": 31.1}, movimientos={"balde": np.tile(np.eye(4), (2, 1, 1))})
    monkeypatch.setitem(O.USOS, "tensor", (O.USOS["tensor"][0], uso))
    m = SimpleNamespace(spec=cargar("tensor"))
    assert O.atado(m, solo_guardado=True) is None
    O.atado(m)
    u = O.atado(m, solo_guardado=True)
    assert len(veces) == 1 and np.allclose(u.X[1], X + 1, atol=1e-6) and u.movimientos["balde"].shape == (2, 4, 4) and u.fases == {"levantar": (0, 1)}
    assert json.loads((tmp_path / "tensor" / "otros.json").read_text(encoding="utf-8"))["clave"] == "otro-2"
    assert O.atado(SimpleNamespace(spec=cargar("rizo"))) is None


def test_con_fallas_no_se_guarda(monkeypatch, tmp_path):
    from nudos.video import VideoError
    monkeypatch.setenv("NUDOS_CUADROS", str(tmp_path))
    monkeypatch.setattr(tira_del_chicote, "apretado", lambda m: np.zeros((5, 3)))
    malo = _uso()
    malo.fallas.append("la falla no se ve")
    monkeypatch.setitem(O.USOS, "tensor", (O.USOS["tensor"][0], lambda X, spec: malo))
    with pytest.raises(VideoError, match="no se ve"):
        O.atado(SimpleNamespace(spec=cargar("tensor")))
    assert not (tmp_path / "tensor").exists()
