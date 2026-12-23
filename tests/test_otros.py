"""Las formas de los «otros errores» que se ven quietos en el video (nudos/otros.py y specs/otros/)."""
from types import SimpleNamespace

import numpy as np
import pytest
import yaml

from nudos import SPECS, cache
from nudos import montaje as MO
from nudos import otros as O
from nudos.animar import poses_atado
from nudos.construir import construir
from nudos.cruces import encontrar_cruces, secuencia_obtenida
from nudos.spec import SpecError, cargar

CON_FORMA = sorted(p.stem for p in O.CARPETA.glob("*.yaml"))


@pytest.fixture(scope="module")
def modelos():
    """Los modelos de los nudos con forma, construidos una vez y solo si se piden."""
    hechos = {}

    def de(slug):
        if slug not in hechos:
            hechos[slug] = construir(cargar(slug))
            assert hechos[slug].fallas == []
        return hechos[slug]
    return de


def _otro(spec, titulo):
    return next(o for o in spec.error.otros if o.titulo == titulo)


@pytest.mark.parametrize("slug", CON_FORMA)
def test_cada_archivo_es_de_un_nudo_y_de_sus_errores(slug):
    """La especificación manda: el archivo solo trae la forma, y la une al error por su título."""
    spec = cargar(slug)
    formas = O.formas(spec)
    assert formas and set(formas) <= {o.titulo for o in spec.error.otros}
    for o in spec.error.otros:
        assert MO._modo_de_otro(spec, o, None)[0] == ("quieta" if o.titulo in formas or o.uso == "ninguno" else "hueco")


def _escribe(monkeypatch, tmp_path, slug, **cambios):
    monkeypatch.setattr(O, "CARPETA", tmp_path)
    forma = {"titulo": "El chicote muy corto", "paso": 3, "corta": 0.6} | cambios
    (tmp_path / f"{slug}.yaml").write_text(yaml.safe_dump({"formas": [{k: v for k, v in forma.items() if v is not None}]}), encoding="utf-8")


@pytest.mark.parametrize("cambios, pista", [
    ({"titulo": "El chicote corto"}, "no es el título de un error.*«El chicote muy corto»"),
    ({"voz": "Otra voz"}, "campos desconocidos: voz"),
    ({"paso": 9}, "de 1 a 3"),
    ({"corta": None}, "una sola de estas"),
    ({"como": {"paso": 2}}, "una sola de estas"),
    ({"corta": None, "como": {"paso": 3}}, "no se vería ningún error"),
    ({"bien": "paso"}, "«terminado»"),
])
def test_lo_que_no_cuadra_con_la_especificacion_se_dice(monkeypatch, tmp_path, cambios, pista):
    _escribe(monkeypatch, tmp_path, "simple", **cambios)
    with pytest.raises(SpecError, match=pista):
        O.formas(cargar("simple"))


def test_no_entran_en_el_sello_del_atado():
    """Ni el módulo, ni el montaje que lo usa, ni los archivos: cambiar una forma no vence el atado de los 36."""
    rutas = {r.resolve() for r in cache.cierre("nudos.animar").values()}
    assert not rutas & {(SPECS.parent / "nudos" / n).resolve() for n in ("otros.py", "montaje.py")}
    assert not any(O.CARPETA.resolve() in r.parents for r in rutas)
    assert all("otros" not in p.stem for p in SPECS.glob("*.yaml"))


def _secuencia(X, h, validos=None):
    return secuencia_obtenida(X, h, encontrar_cruces(X, h, validos))


@pytest.mark.parametrize("slug, titulo", [("simple", "El chicote muy corto"), ("rizo", "Las puntas muy cortas"),
                                          ("pescador", "Los chicotes muy cortos"), ("pescador-doble", "Los chicotes muy cortos")])
def test_las_puntas_cortas_son_el_mismo_nudo(modelos, slug, titulo):
    """No hay ningún cruce mal hecho: es el nudo bien hecho, con cada punta a 0,6 d de su último cruce."""
    m = modelos(slug)
    q, p = O.pose(m, _otro(m.spec, titulo)), poses_atado(m)[-1]
    cortes = np.asarray(getattr(p, "cortes", [0, len(p.X)]))
    validos = np.ones(len(p.X) - 1, bool)
    validos[cortes[1:-1] - 1] = False
    bien = [c for c in encontrar_cruces(p.X, p.h, validos)]
    if len(cortes) == 2:
        assert len(q.puntos) < len(p.X) and np.array_equal(q.puntos, p.X[:len(q.puntos)])
        validos = None
    else:
        assert len(q.puntos) == len(p.X)      # el video separa las cuerdas por sus nodos
    assert _secuencia(q.puntos, p.h, validos) == secuencia_obtenida(p.X, p.h, bien)
    for a, b in zip(cortes[:-1], cortes[1:]):
        b = min(b, len(q.puntos))
        assert np.linalg.norm(q.puntos[b - 1] - p.X[a:cortes[-1]][-1]) > 0 and np.allclose(q.puntos[a], p.X[a])


def test_la_presilla_con_las_vueltas_iguales_es_un_ballestrinque(modelos):
    m, b = modelos("presilla-de-alondra"), modelos("ballestrinque")
    q = O._pose(m, O.formas(m.spec)["Las dos vueltas en el mismo sentido"], lambda slug: modelos(slug))
    assert q.n == 5 and np.array_equal(q.puntos, poses_atado(b)[-1].X)
    assert m.pasos[-1].secuencia != b.pasos[-1].secuencia


def test_el_seno_del_adujado_todavia_no_pasa_por_la_punta(modelos):
    m = modelos("adujado")
    q, P = O.pose(m, _otro(m.spec, "El seno sin pasar por la punta")), poses_atado(m)
    assert q.n == 6 and np.array_equal(q.puntos, P[4].puntos) and not np.array_equal(q.puntos, P[5].puntos)


def test_los_cotes_flojos_se_comparan_con_el_nudo_apretado(modelos):
    m = modelos("silla-de-bombero")
    q = O.pose(m, _otro(m.spec, "Los cotes flojos"))
    assert q.n == 7 and q.bien == O.TERMINADO and np.array_equal(q.puntos, poses_atado(m)[-1].puntos)
    X_f = np.asarray(q.puntos) + 1.0
    mal, bien = (_quieto(m, clave, q, X_f) for clave in ("otro-1", "otro-1-bien"))
    assert np.array_equal(mal.X, q.puntos) and np.array_equal(bien.X, X_f)
    assert mal.camara == bien.camara


def _quieto(m, clave, q, X_f):
    P = {p.n: p for p in poses_atado(m)}
    vistos = []
    toma = lambda X, polar, az, area, d, pts: vistos.append(pts) or {"pts": round(float(np.ptp(pts[:, 0])), 6)}   # noqa: E731
    c, _ = MO._quieto(clave, m, P, X_f, None, X_f, X_f[0], {}, 10, 30, 1.0, None, 1.0, 0.0, toma, {"otro-1": q})
    return c


def test_se_encuadra_el_nudo_entero(modelos):
    """El encuadre del error es el del principal: en el rizo dejaba fuera la otra punta."""
    m = modelos("rizo")
    q = O.pose(m, _otro(m.spec, "Las puntas muy cortas"))
    p = poses_atado(m)[-1]
    entero = np.vstack([MO._dentro(x, m.spec.encuadre) for x in (q.puntos, p.puntos)])
    assert _quieto(m, "otro-1", q, p.X).camara["pts"] == pytest.approx(np.ptp(entero[:, 0]))
    assert np.ptp(MO._dentro(q.puntos, m.spec.error.encuadre)[:, 0]) < np.ptp(entero[:, 0]) - 3


def test_su_forma_va_antes_que_el_hueco_y_despues_de_la_falla():
    """Si algún día el motor anima ese error, manda su falla."""
    spec = cargar("simple")
    (o,) = spec.error.otros
    assert MO._modo_de_otro(spec, o, None) == ("quieta", None)
    animado = SimpleNamespace(otras={"tirar-del-firme": object()})
    from dataclasses import replace
    assert MO._modo_de_otro(spec, replace(o, uso="tirar-del-firme"), animado) == ("falla", "tirar-del-firme")
