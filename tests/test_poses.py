"""Las poses del video calculadas una sola vez por corrida (nudos/poses.py)."""
from __future__ import annotations

import copy
import dataclasses
import functools
import os

import numpy as np
import pytest

from nudos import RAIZ, animar, cache, poses as PO, video as V


@pytest.fixture(scope="module")
def modelo():
    """Los nudos, construidos antes de parchar nada: con algo parchado no salen del caché (conftest)."""
    return functools.cache(lambda slug: V.construir([slug])[slug])


@pytest.fixture(scope="module")
def pescador(modelo):
    return modelo("pescador")


@pytest.fixture()
def vacio():
    """Empieza sin nada guardado, y cuenta cuántas veces se calculan. Sin monkeypatch, que apaga el caché de los modelos."""
    PO._HECHAS.clear()
    veces, de_verdad = [], animar.poses_atado

    def cuenta(modelo):
        veces.append(modelo.spec.slug)
        return de_verdad(modelo)
    animar.poses_atado = cuenta
    try:
        yield veces, de_verdad
    finally:
        animar.poses_atado = de_verdad
        PO._HECHAS.clear()


def igual(a, b) -> bool:
    """Lo mismo, número por número y byte por byte, por dentro de lo que sea."""
    if isinstance(a, np.ndarray):
        return isinstance(b, np.ndarray) and a.dtype == b.dtype and a.shape == b.shape and a.tobytes() == b.tobytes()
    if isinstance(a, (list, tuple)):
        return type(a) is type(b) and len(a) == len(b) and all(map(igual, a, b))
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(igual(a[k], b[k]) for k in a)
    if hasattr(a, "__dict__") and not callable(a):
        return a is b or (type(a) is type(b) and igual(vars(a), vars(b)))
    return a == b or (a != a and b != b)


LARGAS = pytest.mark.skipif(not os.environ.get("NUDOS_MOTOR_LARGO"), reason="calcula las poses de los nudos lentos: unos 12 minutos")


# Una de cada manera de calcularlas (la plantilla del amarre, dos cuerdas y un nudo libre) y, a pedido, las tres que más tardan.
@pytest.mark.parametrize("slug", ["amarre-cuadrado", "pescador", "vuelta-de-braza", *(pytest.param(s, marks=LARGAS) for s in (
    "pescador-doble", "nudo-de-liberacion-rapida", "vuelta-de-cornamusa"))])
def test_las_poses_guardadas_son_las_mismas(slug, modelo, vacio):
    veces, de_verdad = vacio
    m = modelo(slug)
    sin = de_verdad(m)
    una, dos = PO.poses_atado(m), PO.poses_atado(m)
    assert veces == [slug] and igual(sin, una) and igual(sin, dos)
    # Nadie puede cambiar lo guardado: cada quien tiene su copia, y el paso de la pose es el de su trazado.
    for p, q in zip(una, dos):
        assert not np.shares_memory(p.puntos, q.puntos) and getattr(p, "paso", None) is getattr(q, "paso", None)
    for p in una:
        for q in getattr(p, "cuerdas", (p,)):
            q.X[:] = 0.0
            q.modo = "otro"
    assert igual(sin, PO.poses_atado(m)) and veces == [slug]


def test_se_vuelven_a_calcular_si_cambia_algo_de_lo_que_dependen(pescador, vacio, monkeypatch):
    (veces, _), m = vacio, pescador
    PO.poses_atado(m)
    PO.poses_atado(copy.deepcopy(m))                    # otro objeto con lo mismo
    assert len(veces) == 1
    otro = copy.deepcopy(m)
    otro.pasos[-1].puntos[3, 2] += 1e-9                 # el mismo slug con otro trazado
    PO.poses_atado(otro)
    assert len(veces) == 2
    monkeypatch.setattr(animar, "DEPOSITO_FINAL", animar.DEPOSITO_FINAL + 1.0)
    PO.poses_atado(m)
    assert len(veces) == 3
    monkeypatch.setenv("NUDOS_TALLAR", "de-la-prueba")
    PO.poses_atado(m)
    assert len(veces) == 4
    monkeypatch.setattr(animar, "poses_atado", lambda modelo: ["de mentira"])
    assert PO.poses_atado(m) == ["de mentira"]
    assert len(PO._HECHAS) <= PO.CUANTAS


def test_cambiar_la_especificacion_en_su_lugar_tambien_cuenta(pescador, vacio):
    """Y lo que el montaje le cuelga al modelo para sí (`_otros_quietos`), no: las poses no lo leen."""
    (veces, _), m = vacio, copy.deepcopy(pescador)
    PO.poses_atado(m)
    m._otros_quietos = {"algo": 1}
    PO.poses_atado(m)
    assert len(veces) == 1
    m.spec = dataclasses.replace(m.spec, nombre="Otro")
    PO.poses_atado(m)
    assert len(veces) == 2


def test_un_modelo_que_no_se_puede_leer_se_calcula_siempre(monkeypatch):
    van = []
    PO._HECHAS.clear()
    monkeypatch.setattr(animar, "poses_atado", lambda modelo: van.append(1) or [])
    raro = type("Raro", (), {"spec": lambda: None})()
    raro.f = lambda: None
    PO.poses_atado(raro), PO.poses_atado(raro)
    assert len(van) == 2 and not PO._HECHAS


def test_no_entra_en_ningun_sello_y_no_guarda_nada_en_disco():
    from nudos import armado as A
    assert "nudos.poses" not in cache.cierre("nudos.animar") and "nudos.poses" not in cache.cierre("nudos.construir")
    listas = [getattr(m, n) for m in (V, A) for n in dir(m) if n.startswith("CODIGO_")]
    assert not any("nudos/poses.py" in x for x in [*listas, V.codigo_33()])
    s = (RAIZ / "nudos" / "poses.py").read_text(encoding="utf-8")
    assert "open(" not in s and "write" not in s and "save" not in s


def test_el_video_el_montaje_y_los_otros_usos_no_las_calculan_por_su_cuenta():
    for archivo in ("video", "montaje", "otros"):
        s = (RAIZ / "nudos" / f"{archivo}.py").read_text(encoding="utf-8")
        assert not [x for x in s.split("\n") if x.strip().startswith("from .animar import") and "poses_atado" in x], archivo
    assert "from .poses import poses_atado" in (RAIZ / "nudos" / "video.py").read_text(encoding="utf-8")
