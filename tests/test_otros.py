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
    ({"segmentos": {"a": [[0, 0], [1, 1]]}}, "van con «trazado»"),
    ({"corta": None, "metodo": {"juegos": [3, 3, 4]}}, "nudo de plantilla"),
])
def test_lo_que_no_cuadra_con_la_especificacion_se_dice(monkeypatch, tmp_path, cambios, pista):
    _escribe(monkeypatch, tmp_path, "simple", **cambios)
    with pytest.raises(SpecError, match=pista):
        O.formas(cargar("simple"))


def test_no_entran_en_el_sello_del_atado():
    """Ni el módulo, ni el montaje que lo usa, ni los archivos: cambiar una forma no vence el atado de los 36."""
    rutas = {r.resolve() for r in cache.cierre("nudos.animar").values()}
    assert not rutas & {(SPECS.parent / "nudos" / n).resolve() for n in ("otros.py", "puno_desigual.py", "montaje.py")}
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


def test_sobre_una_tabla_el_constrictor_tiene_los_mismos_cruces(modelos):
    """No es un cruce mal hecho: es el mismo nudo, bien atado, alrededor de algo plano."""
    m = modelos("constrictor")
    f, p = O.formas(m.spec)["Apretarlo sobre algo plano"], poses_atado(m)[-1]
    r = O.construida(m.spec, f)
    assert tuple(f.trazado.secuencia) == tuple(m.spec.pasos[-1].secuencia)
    assert r.medidas["penetracion_tablon"] < 0.05
    q = O.pose(m, _otro(m.spec, f.titulo))
    # La tabla, donde estaba el palo, con el nudo en su mitad y rodeándola por los cuatro lados.
    P = np.vstack([np.reshape(x["pos"], (-1, 3)) for x in q.mallas])
    medio = f.anfitrion.largo / 2
    assert (P[:, 0].min(), P[:, 0].max()) == pytest.approx((-medio, medio))
    nudo = q.puntos[np.abs(q.puntos[:, 0]) < 4]
    assert (nudo.min(0)[1:] < P.min(0)[1:]).all() and (nudo.max(0)[1:] > P.max(0)[1:]).all()
    assert abs(np.median(q.puntos[:, 0])) < 4
    X = p.X
    mal, bien = _quieto(m, "otro-1", q, X), _quieto(m, "otro-1-bien", q, X)
    assert mal.mallas is q.mallas and bien.mallas is None and mal.camara == bien.camara


def test_la_forma_con_sus_mallas_se_dibuja_aparte(monkeypatch):
    """Con la tabla en lugar del palo, y sin cambiar lo que se dibuja en los demás cuadros quietos."""
    from nudos import armado as AR
    pedidos = []
    monkeypatch.setattr(AR, "blender", lambda pend, info, tam, fps, muestras, h, dos, mallas, *a, **k: pedidos.append(
        ([r for r, *_ in pend], mallas)))
    q = lambda mallas: {"quieto": MO.Quieto(np.zeros((2, 3)), {}, "estudio", mallas=mallas), "escala": 1.0, "foco": 1.0}   # noqa: E731
    quietos = {"error": q(None), "otro-1": q(["tabla"]), "otro-1-bien": q(None)}
    for k, v in quietos.items():
        v["ruta"] = k
    modelo = SimpleNamespace(spec=SimpleNamespace(plantilla=None, slug="constrictor"))
    AR._dibujar_lo_que_falta(modelo, SimpleNamespace(formato="horizontal", planos=[], cuadros=[], h=0.2), ["palo"], [], quietos,
                             {"estudio": {}}, set(quietos), None, {})
    assert sorted(pedidos) == [(["error", "otro-1-bien"], ["palo"]), (["otro-1"], ["tabla"])]


def test_con_una_sola_vuelta_la_braza_se_queda_en_el_paso_4(modelos):
    m = modelos("vuelta-de-braza")
    q, P = O.pose(m, _otro(m.spec, "Pocas vueltas")), poses_atado(m)
    assert q.n == 5 and np.array_equal(q.puntos, P[3].puntos)
    # Con una sola vuelta, tres cruces; con las tres, siete.
    assert [len(m.spec.pasos[i].secuencia) // 2 for i in (3, 4)] == [3, 7]


def test_el_ballestrinque_del_diagonal_rodea_un_solo_palo(modelos):
    from nudos.anfitrion import Cruz
    m = modelos("amarre-diagonal")
    r, bien = O.construida(m.spec, O.formas(m.spec)["Empezar con un ballestrinque en un solo palo"]), m.pasos[0]
    cruz = Cruz(m.spec.anfitrion)

    def vueltas(r, palo):
        X = np.asarray(r.puntos)[:int(r.resaltado[1] / r.h) + 1]
        return abs(np.ptp(np.unwrap(palo(X)[1]))) / (2 * np.pi)
    # Los dos cruces del ballestrinque; dos vueltas al palo de abajo y ninguna al de arriba.
    assert len(r.secuencia) // 2 == 2
    assert vueltas(r, cruz.abajo) > 1.8 and vueltas(r, cruz.arriba) < 0.5
    assert min(vueltas(bien, cruz.abajo), vueltas(bien, cruz.arriba)) > 0.6
    # Del palo de arriba queda lejos.
    X = np.asarray(r.puntos)[:int(r.resaltado[1] / r.h) + 1]
    assert cruz.arriba(X)[2].min() > cruz.rb + 1


def test_el_tercer_juego_del_puno_lleva_una_vuelta_de_mas(modelos):
    from nudos.puno_desigual import CuerdaDesigual, PunoDesigual
    m = modelos("puno-de-mono")
    q, p = O.pose(m, _otro(m.spec, "Contar mal las vueltas")), poses_atado(m)[4]
    c = CuerdaDesigual(PunoDesigual(3, juegos=(3, 3, 4)))
    entre = {}
    for _, (a, b, *_), _ in c.paso("juego-3")["cruces"]:
        entre[a[0] + b[0]] = entre.get(a[0] + b[0], 0) + 1
    # Cada vuelta cruza dos veces cada una de las de otro juego: solo el tercero (C) tiene cuatro.
    assert entre == {"AB": 18, "AC": 24, "BC": 24}
    assert len(m.pasos[4].secuencia) // 2 == 54
    # La cuerda sale de la mano igual de cerca que en el paso bien hecho, y lleva una vuelta más.
    assert q.visible - q.resaltado[1] == pytest.approx(p.visible - p.resaltado[1])
    assert 1.4 < np.ptp(q.resaltado) / np.ptp(p.resaltado) < 1.6


def test_con_tres_vueltas_en_cada_juego_es_el_puno_de_la_plantilla():
    from nudos.plantillas.puno import Cuerda, PunoDeMono
    from nudos.puno_desigual import CuerdaDesigual, PunoDesigual
    hitos = ("vuelta-2-2", "vuelta-3-3")
    mia, suya = CuerdaDesigual(PunoDesigual(3), solo=hitos), Cuerda(PunoDeMono(3), solo=hitos)
    for h in hitos:
        assert np.allclose(mia.paso(h)["P"], suya.paso(h)["P"]) and mia.secuencias[h] == suya.secuencias[h]
