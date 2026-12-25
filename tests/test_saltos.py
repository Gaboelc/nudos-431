"""Nada de lo que se ve en «En la práctica» cambia de golpe dentro de un plano (nudos/saltos.py): con escenas inventadas, lo
que cuenta como un salto y lo que no; y con las escenas guardadas, que no haya ninguno nuevo."""
from __future__ import annotations

import numpy as np
import pytest

from nudos import planos as PL
from nudos import saltos as S
from nudos.spec import cargar
from test_planos import CON_PLANOS

SLUG, ESCENA, TOMA = "puno-de-mono", "rama-alta", "lanzar"      # un lugar de verdad; la escena y los planos, inventados
N, M = 60, 120                                                 # los cuadros de «antes» y los de «después»
LEJOS = np.array([0.0, 0.0, -3000.0])


@pytest.fixture(scope="module")
def spec():
    return cargar(SLUG)


@pytest.fixture(scope="module")
def mira(spec) -> np.ndarray:
    return np.asarray(PL.tomas(PL.lugar_de(spec), None, 16 / 9)[TOMA]["target"], float)


def _cuerda(en) -> np.ndarray:
    """Una cuerda derecha de 20 d, con su medio en `en`."""
    return np.asarray(en, float) + np.linspace(-10.0, 10.0, 81)[:, None] * [0.0, 0.0, 1.0]


def _ap(X, **mas) -> dict:
    return {"escena": ESCENA, "X": np.asarray(X), "fases": {"antes": [0, N - 1], "despues": [N, N + M - 1]}, "fallas": [],
            "medidas": {}, "cuadros": N + M, **mas}


def _saltos(ap: dict, spec, espera: float = 0.0, vel: float = 1.0, de: str = "despues") -> list[S.Salto]:
    """Los saltos de dos planos: el primero muestra «antes» y el segundo, después del corte, «después»."""
    planos = (PL.Plano("uno", (), (PL.Motor("antes", 1.0, espera=0.0),), ((0.0, TOMA),), minimo=1.0),
              PL.Plano("dos", (), (PL.Motor(de, vel, a="despues", espera=espera),), ((0.0, TOMA),), minimo=3.0))
    return S.saltos(PL.horario(ESCENA, ap, {}, 100.0, planos=planos), ap, spec)


def test_lo_que_cambia_al_terminar_la_espera_salta_y_si_cae_en_el_corte_no(spec, mira):
    """El caso de la bandera (24 dic): la espera muestra el último cuadro de la fase de antes."""
    ap = _ap([_cuerda(LEJOS)] * N + [_cuerda(mira)] * M)
    (s,) = _saltos(ap, spec, espera=0.3)
    assert (s.plano, s.cosa, s.cuadros[0]) == ("dos", "X", N - 1) and s.del_plano == pytest.approx(0.3, abs=0.03)
    assert "«X»" in str(s)
    assert _saltos(ap, spec, espera=0.0) == []


@pytest.mark.parametrize("vel", [1.0, 4.0])
def test_lo_que_se_mueve_aunque_vaya_rapido_no_salta(spec, mira, vel):
    lado = np.linspace(-60.0, 60.0, M)[:, None] * [0.0, 1.0, 0.0]
    ap = _ap([_cuerda(mira + lado[0])] * N + [_cuerda(mira + d) for d in lado])
    assert vel * np.abs(np.diff(lado[:, 1])).max() > (S.SALTO if vel > 1 else 1.0)
    assert _saltos(ap, spec, vel=vel) == []


def test_lo_que_queda_fuera_del_cuadro_no_cuenta(spec, mira):
    ap = _ap([_cuerda(LEJOS)] * N + [_cuerda(mira + [0.0, 0.0, 2000.0])] * M)
    assert _saltos(ap, spec, espera=0.3) == []


def test_un_objeto_y_una_tela_que_aparecen_a_media_fase_saltan(spec, mira):
    """La olla del trípode, y una tela que llega de lejos."""
    cosa = PL.lugar_de(spec).objetos[0]
    llega = np.repeat(np.eye(4)[None], N + M, axis=0)
    llega[:, :3, 3] = mira - S._del_objeto(cosa.datos).mean(axis=0)
    llega[:N + 60, 2, 3] = LEJOS[2]
    tela = np.tile(_cuerda(mira), (N + M, 1, 1))
    tela[:N + 90] += LEJOS
    ap = _ap([_cuerda(LEJOS)] * (N + M), movimientos={cosa.nombre: llega}, deformables={"tela": {"pos": tela}})
    assert [(s.cosa, s.cuadros) for s in _saltos(ap, spec)] == [(cosa.nombre, (N + 59, N + 60)), ("tela", (N + 89, N + 90))]


def test_la_cuerda_que_solo_pasa_de_un_nombre_a_otro_no_salta(spec, mira):
    """En el corte del atado a la escena, lo que era `X` sigue en `cuerdas`, en el mismo lugar."""
    X = np.asarray([_cuerda(mira)] * N + [_cuerda(LEJOS)] * M)
    ap = _ap(X, cuerdas={"firme": {"desde": N, "pos": np.asarray([_cuerda(mira)] * M)}})
    assert _saltos(ap, spec, espera=0.3) == []
    assert _saltos(_ap(X), spec, espera=0.3) != []


# --------------------------------------------------------------------------
# Las escenas guardadas
# --------------------------------------------------------------------------
# Lo que ya se vio el 24 dic y se queda, o espera a Gabriel, o casi no se nota: escena → sus cosas. Cuando se arregle uno, se
# quita de aquí. Uno nuevo no se anota: se arregla (casi siempre, con `espera=0.0` en el `Motor` que empieza después del corte).
YA_VISTOS = {
    "ballestrinque": {"nudo-3", "nudo-4", "nudo-5"},            # la cola aparece hecha en cada estaca: se queda (Gabriel, 24 dic)
    # Entre «izar» y «viento» pasa de la mano a la cornamusa: se queda («Reel del amarre redondo», Gabriel, 24 dic: «Sí, los
    # cuatro»), y también en el video, donde es el mismo salto y solo se corre unos 10 px en el borde de abajo (gestora, 25 dic).
    "amarre-redondo": {"driza"},
    "amarre-cuadrado": {"pata-2+travesano-largo-1", "pata-3+travesano-largo-2", "pata-4+travesano-largo-2",
                        "pata-1+travesano-corto-1", "pata-3+travesano-corto-1", "pata-2+travesano-corto-2",
                        "pata-4+travesano-corto-2"},            # las otras juntas de la mesa, de lejos y en cámara rápida
}


@pytest.mark.parametrize("slug", CON_PLANOS)
def test_nada_cambia_de_golpe_a_la_vista_en_las_escenas_guardadas(slug):
    ap = S.guardada(slug)
    if ap is None:
        pytest.skip(f"no está guardada «En la práctica» de {slug}")
    nuevos = [f"{nombre}: {s}" for nombre, lista in S.del_video(slug, ap).items() for s in lista
              if s.cosa not in YA_VISTOS.get(slug, ())]
    assert not nuevos, "\n".join(nuevos)
