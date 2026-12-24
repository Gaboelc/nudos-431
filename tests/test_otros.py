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
from nudos.cruces import encontrar_cruces, ocurrencias, secuencia_obtenida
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
    quietas = {t for t, f in formas.items() if f.bien != O.USADO}      # la que se compara con el uso pide el error atado
    for o in spec.error.otros:
        assert MO._modo_de_otro(spec, o, None)[0] == ("quieta" if o.titulo in quietas or o.uso == "ninguno" else "hueco")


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
    ({"bien": "usado"}, "«usado» va con «como»"),
    ({"letreros": ["No abre"]}, "«letreros» son dos textos"),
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
    assert not rutas & {(SPECS.parent / "nudos" / n).resolve() for n in ("otros.py", "otros_tirados.py", "puno_desigual.py", "plantillas_mal.py", "montaje.py")}
    assert not any(O.CARPETA.resolve() in r.parents for r in rutas)
    assert all("otros" not in p.stem for p in SPECS.glob("*.yaml"))


def _secuencia(X, h, validos=None):
    return secuencia_obtenida(X, h, encontrar_cruces(X, h, validos))


@pytest.mark.parametrize("slug, titulo", [("simple", "El chicote muy corto"), ("rizo", "Las puntas muy cortas"),
                                          ("pescador", "Los chicotes muy cortos")])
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


def _apretado_en_el_video(m, p):
    """El nudo apretado de la ficha con los nodos de la pose p, como el del video: el firme y la cola siguen derechos."""
    F, hf, partes = np.asarray(m.apretado.puntos, float), float(m.apretado.h), []
    for q, (a, b) in zip(p.cuerdas, m.apretado.reparto.tramos):
        Y, L = F[a:b + 1], (b - a) * hf
        s = L - (q.tramo_ficha()[1] - np.arange(len(q.X))) * p.h
        X = np.column_stack([np.interp(s, np.arange(len(Y)) * hf, Y[:, i]) for i in range(3)])
        for fuera, punta, dentro, d in ((s < 0, 0, 5, -s), (s > L, -1, -6, s - L)):
            u = Y[punta] - Y[dentro]
            X[fuera] += d[fuera, None] * u / np.linalg.norm(u)
        partes.append(X)
    return np.vstack(partes)


def test_los_chicotes_del_pescador_doble_se_cortan_con_el_nudo_apretado(modelos):
    """Es el nudo del final del video, con cada punta a 0,6 d de su último cruce, y al lado, ese mismo nudo entero (Gabriel,
    23 dic: en el último paso, los chicotes bien hechos también se ven cortos)."""
    m = modelos("pescador-doble")
    o, p = _otro(m.spec, "Los chicotes muy cortos"), poses_atado(m)[-1]
    with pytest.raises(ValueError, match="hace falta su cuerda del video"):
        O.pose(m, o)
    X_f = _apretado_en_el_video(m, p)
    q = O.pose(m, o, X_f)
    assert q.n == len(m.spec.pasos) and q.bien == O.TERMINADO and len(q.puntos) == len(X_f)
    validos = np.ones(len(X_f) - 1, bool)
    validos[p.cortes[1:-1] - 1] = False
    assert _secuencia(q.puntos, p.h, validos) == _secuencia(X_f, p.h, validos)
    pasadas = np.array([s for c in encontrar_cruces(q.puntos, p.h, validos) for s in (c.sa, c.sb)]) / p.h
    for a, b in zip(p.cortes[:-1], p.cortes[1:]):
        en = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(q.puntos[a:b], axis=0), axis=1))]
        ultima = pasadas[(pasadas >= a) & (pasadas < b)].max() - a
        assert en[-1] - np.interp(ultima, np.arange(b - a), en) == pytest.approx(0.6, abs=0.1)
        assert np.allclose(q.puntos[a], X_f[a])
    mal, bien = (_quieto(m, clave, q, X_f) for clave in ("otro-1", "otro-1-bien"))
    assert np.array_equal(mal.X, q.puntos) and np.array_equal(bien.X, X_f) and mal.camara == bien.camara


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


@pytest.mark.parametrize("vista, video, reel", [({}, 0, 0), ({"giro": 180.0}, 180, 180), ({"giro_vertical": 34.0}, 0, 34),
                                                ({"giro": 20.0, "giro_vertical": 0.0}, 20, 0)])
def test_la_camara_gira_en_el_video_y_en_el_reel_por_su_cuenta(vista, video, reel):
    from types import SimpleNamespace as S
    X = np.column_stack([np.linspace(0, 10, 21), np.zeros(21), np.ones(21)])
    m, P = S(spec=S(error=S(encuadre=None), encuadre=None), error=None), {2: S(puntos=X, h=0.5, resaltado=None)}
    toma = lambda X, polar, az, area, d, pts: {"az": az}   # noqa: E731
    for asp, giro in ((16 / 9, video), (9 / 16, reel)):
        for clave in ("error", "error-bien"):
            c, _ = MO._quieto(clave, m, P, X, None, X, X[0], {}, 10, 30, asp, None, 1.0, 0.5, toma, {"error": O.Quieta(2, X, **vista)})
            assert c.camara["az"] == pytest.approx(0.5 + np.radians(giro))


def test_el_tripode_cerrado_se_compara_con_el_que_ya_se_abrio(modelos):
    """Las vueltas demasiado apretadas: en la ✗, el amarre cerrado; en la ✓, el bien hecho al final del uso del error
    principal, con sus palos donde quedaron. Se ven enteros, con la misma cámara, y las tarjetas dicen «No abre» y «Abre»."""
    from nudos import cuerpos_video, guion, lado, palos_en_uso, video
    m = modelos("amarre-tripode")
    s, P = m.spec, {p.n: p for p in poses_atado(m)}
    o, n = _otro(s, "Las vueltas demasiado apretadas"), len(s.pasos)
    X, p = palos_en_uso.bien_hecho(m), palos_en_uso._palos(s.anfitrion)
    a = np.radians(10.0)
    M = np.eye(4)
    M[:3, :3] = [[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]
    M[:3, 3] = np.array([0, p.ys[1], p.zc]) - M[:3, :3] @ (0, p.ys[1], p.zc)
    T = palos_en_uso.apoyado(p, M)
    abierto = {"palo-1": np.array([np.eye(4), T]), "palo-2": np.array([np.eye(4), T @ M]), "palo-3": np.array([np.eye(4), T])}
    usada = X @ T[:3, :3].T + T[:3, 3]
    err = video.Errores([X] * 60, None, [X] * 60, [X, usada], [X, usada], [], None, {}, {}, {"mal": abierto, "bien": abierto})
    assert MO._modo_de_otro(s, o, None) == ("hueco", None) and MO._modo_de_otro(s, o, err) == ("quieta", None)
    tramos = [video.Tramo(k, "mano", [np.asarray(P[k].puntos, float)] * 40, {"mano": (0, 39)}, [], {}) for k in P if k > 1]
    partes = guion.partes(s)
    for formato in ("horizontal", "vertical"):
        mo = MO.montar(m, tramos, formato, MO.voces_estimadas(partes), partes, errores=err)
        mal, bien = mo.quietos["otro-2"], mo.quietos["otro-2-bien"]
        assert np.array_equal(mal.X, P[n].puntos) and mal.mallas is None and mal.resaltado is None
        assert np.array_equal(bien.X, usada) and [x["cuerpo"] for x in bien.mallas] == ["palo-1", "palo-2", "palo-3"]
        assert np.array_equal(mal.camara["pos"], bien.camara["pos"]) and np.array_equal(mal.camara["target"], bien.camara["target"])
        ancho, alto = 1000.0, 1000.0 / bien.camara["aspecto"]
        for malla in (*cuerpos_video.mallas(s), *bien.mallas):
            q = lado.proyectar(bien.camara, np.reshape(malla["pos"], (-1, 3)), (ancho, alto))
            assert q.min() > 0 and q[:, 0].max() < ancho and q[:, 1].max() < alto
        # Las patas quedan abiertas lo que se abrió la del medio, y ningún palo atraviesa la mesa.
        eje = [np.subtract(*np.reshape(x["pos"], (-1, 3))[[-1, -2]]) for x in bien.mallas]
        assert np.degrees(np.arccos(eje[0] @ eje[1] / np.linalg.norm(eje[0]) / np.linalg.norm(eje[1]))) == pytest.approx(10.0, abs=0.01)
        bajo = [min(np.reshape(x["pos"], (-1, 3))[:, 2].min() for x in ms) for ms in (cuerpos_video.mallas(s), bien.mallas)]
        assert bajo[1] > bajo[0] - 0.05
        suyas = [(t.get("si", False), t.get("mono"), t["titulo"]) for t in mo.tarjetas if t["tipo"] == "error"][-2:]
        assert suyas == [(False, "Otro error: no abre", o.titulo), (True, "Abre", "Termina el ballestrinque")]
        # Los demás conservan sus tarjetas de siempre.
        assert [t.get("mono") for t in mo.tarjetas if t["tipo"] == "error"][-4:-2] == ["Otro error", None]


def test_la_tarjeta_correcta_lleva_el_titulo_del_video(monkeypatch):
    """La ✓ de un error, el principal o uno de los otros, dice lo mismo que la tarjeta de ese paso en el video (Gabriel, 24 dic)."""
    from nudos import guion
    for slug in CON_FORMA:
        s = cargar(slug)
        if s.error.variante not in MO.CORRECTO:
            assert MO._correcto(s) == guion.titulo_en_video(s, s.error.paso)
    s = cargar("simple")
    (o,), n = s.error.otros, len(s.pasos)
    voz = MO.voces_estimadas(guion.partes(s))
    monkeypatch.setitem(guion.TITULO_EN_VIDEO, ("simple", n), "El corto")
    monkeypatch.setitem(guion.TITULO_EN_VIDEO, ("simple", s.error.paso), "El corto")
    d = MO._otros_errores(s, None, ["otro-1"], voz, lambda o: O.Quieta(n, np.zeros((2, 3))), 0.0, 0.0)
    assert [t["titulo"] for t in d["tarjetas"]] == [o.titulo, "El corto"]
    assert MO._correcto(s) == "El corto"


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


# Por cada forma trazada, los cruces que dice su texto: los que van al revés que en el paso bien hecho, los de más y los que
# faltan. Los demás son los del paso.
CRUCES_MAL = [
    ("ballestrinque-doble", "Las vueltas del lado equivocado", "", "", "1 2"),  # los de las dos vueltas con el firme
    ("cabeza-de-turco", "Empezar a tejer por encima", "5 6 7 8", "", ""),       # los cuatro del primer tejido, al revés
    ("cabeza-de-turco", "Cruzar la primera pasada", "", "33", ""),              # la segunda pasada, sobre la primera
    ("constrictor", "Apretarlo sobre algo plano", "", "", ""),
    ("eslinga-de-barril", "El anillo muy abajo o muy arriba", "", "", ""),
    ("fugitivo", "El tercer seno por encima", "4 5", "", ""),                   # los dos del tercer seno con el segundo
    ("margarita", "Las puntas muy cortas", "", "", ""),
    ("media-llave-y-dos-cotes", "Los cotes alrededor de las vueltas", "", "10 11 12 13 14 15", "1 2 3"),
    ("nudo-aguja", "Las vueltas montadas", "", "9", ""),                        # la segunda vuelta, sobre la primera
    ("ocho-doble", "Las cuerdas cruzadas", "", "17 18 19 20", ""),              # una cuerda con la otra, y nada más
    ("pescador", "La vuelta solo alrededor de la otra cuerda", "", "", "3 4"),  # los de la vuelta con su propio firme
    ("pescador-doble", "El chicote por una sola vuelta", "", "", "11 12"),      # los del chicote con la otra vuelta
    ("prusik", "Vueltas montadas", "", "25", ""),                               # la segunda vuelta, sobre la primera
    ("rizo", "Las puntas en lados opuestos", "", "", ""),
    ("tensor", "El nudo muy cerca del palo", "", "", ""),
    ("tensor-ajustable", "El remate dentro de la gaza", "", "9 10", "5 6 7 8"),
    ("vuelta-de-cornamusa", "Empezar por el cuerno cercano", "", "", ""),
    ("vuelta-de-cornamusa", "Llenarla de vueltas", "", "11 12 13 14 15 16 17 18 19 20", ""),
]


def _encima(secuencia) -> dict[str, str]:
    """De cada cruce, si su primera pasada va por encima (O) o por debajo (U)."""
    out = {}
    for p in secuencia:
        out.setdefault(p[:-1], p[-1])
    return out


def test_estan_todas_las_formas_trazadas():
    trazadas = {(slug, t) for slug in CON_FORMA for t, f in O.formas(cargar(slug)).items() if f.trazado is not None}
    assert trazadas == {(slug, t) for slug, t, *_ in CRUCES_MAL}


@pytest.mark.parametrize("slug, titulo, al_reves, de_mas, faltan", CRUCES_MAL, ids=[f"{s}: {t}" for s, t, *_ in CRUCES_MAL])
def test_los_cruces_mal_hechos_son_los_que_dice_el_texto(slug, titulo, al_reves, de_mas, faltan):
    spec = cargar(slug)
    f = O.formas(spec)[titulo]
    bien, mal = _encima(spec.pasos[f.paso - 1].secuencia), _encima(f.trazado.secuencia)
    assert {k for k in bien if k in mal and bien[k] != mal[k]} == set(al_reves.split())
    assert set(mal) - set(bien) == set(de_mas.split())
    assert set(bien) - set(mal) == set(faltan.split())
    # Construir comprueba que la cuerda hace esa secuencia, sin pasar ningún límite.
    assert len(O.construida(spec, f).secuencia) == len(f.trazado.secuencia)


# Las que calculó el motor (nudos/otros_tirados.py): los cruces que aparecen y los que se deshacen al tirar, vistos desde arriba.
# Ninguno se invierte, porque la cuerda no se atraviesa. En el puño y en el anillo no se buscan desde arriba.
TIRADAS = [
    ("arnes-de-hombre", "Apretarlo con la gaza suelta", "", ""),
    ("as-de-guia-espanol", "Apretarlo de un solo lado", "", "7 13"),
    ("cabeza-de-turco", "Apretar de una vez", None, None),
    ("mariposa-alpina", "Apretarlo de un solo lado", "", "1 6"),
    ("puno-de-mono", "Apretar tirando solo del firme", None, None),
]


def test_cada_cuerda_tirada_tiene_su_receta_y_su_forma():
    from nudos.otros_tirados import RECETAS
    usadas = {f.cuerda[0]: (slug, t) for slug in CON_FORMA for t, f in O.formas(cargar(slug)).items() if f.cuerda is not None}
    assert set(usadas.values()) == {(slug, t) for slug, t, *_ in TIRADAS}
    assert {n: slug for n, (slug, _) in usadas.items()} == {n: r.slug for n, r in RECETAS.items()}
    assert {p.stem for p in O.CUERDAS.iterdir()} == set(RECETAS)


@pytest.mark.parametrize("slug, titulo, de_mas, faltan", TIRADAS, ids=[s for s, *_ in TIRADAS])
def test_al_tirar_de_la_cuerda_ningun_cruce_se_invierte(slug, titulo, de_mas, faltan):
    spec = cargar(slug)
    f = O.formas(spec)[titulo]
    O.construida(spec, f)               # con sus límites y, si la trae, con su secuencia
    assert (f.cuerda[1] is None) == (de_mas is None)
    if de_mas is None:
        return
    bien, mal = _encima(spec.pasos[f.paso - 1].secuencia), _encima(f.cuerda[1])
    assert all(bien[k] == mal[k] for k in set(bien) & set(mal))
    assert set(mal) - set(bien) == set(de_mas.split()) and set(bien) - set(mal) == set(faltan.split())


def _entre(X, h, secuencia, a: str, b: str) -> float:
    """Los diámetros de cuerda que hay entre la pasada `a` y la `b` de la secuencia."""
    s = [x for x, *_ in ocurrencias(encontrar_cruces(X, h))]
    assert len(s) == len(secuencia)
    return abs(s[secuencia.index(b)] - s[secuencia.index(a)])


def _bien_y_mal(modelos, slug):
    """La cuerda del último paso y la del error que calculó el motor, cada una con su h y su secuencia."""
    m = modelos(slug)
    f = next(f for f in O.formas(m.spec).values() if f.cuerda is not None)
    r, paso = O.construida(m.spec, f), m.spec.pasos[f.paso - 1]
    return (np.asarray(m.pasos[f.paso - 1].puntos), m.pasos[f.paso - 1].h, paso.secuencia), (r.puntos, r.h, f.cuerda[1])


def test_con_la_gaza_suelta_el_arnes_se_la_come(modelos):
    bien, mal = (_entre(*x, "6O", "7O") for x in _bien_y_mal(modelos, "arnes-de-hombre"))
    assert mal < 0.6 * bien


def test_en_el_espanol_la_cuerda_pasa_de_una_gaza_a_la_otra(modelos):
    """La de la izquierda va del cruce 10 al 11, y la de la derecha, que es de la que se tira, del 14 al 15."""
    bien, mal = ([_entre(*x, "10U", "11U"), _entre(*x, "14U", "15U")] for x in _bien_y_mal(modelos, "as-de-guia-espanol"))
    assert bien[0] == pytest.approx(bien[1], rel=0.05)
    assert mal[1] > 1.8 * mal[0] and mal[1] > 1.8 * bien[1]


def test_en_la_mariposa_se_cierra_solo_el_lado_del_que_se_tira(modelos):
    """La vuelta que da el firme del que se tiró, del cruce 4 a él mismo, y la del otro firme, del 5 al 3."""
    bien, mal = _bien_y_mal(modelos, "mariposa-alpina")
    assert _entre(*mal, "4U", "4O") < 0.5 * _entre(*bien, "4U", "4O")
    assert _entre(*mal, "5O", "3U") == pytest.approx(_entre(*bien, "5O", "3U"), rel=0.1)


def test_el_puno_queda_flojo_y_el_anillo_pierde_su_hueco(modelos):
    (X, *_), (Y, *_) = _bien_y_mal(modelos, "puno-de-mono")

    def ancho(P):
        P = P[len(P) // 3:]             # sin el firme
        return np.percentile(np.linalg.norm(P - np.median(P, axis=0), axis=1), 90)
    assert ancho(Y) > 1.2 * ancho(X)
    (X, *_), (Y, *_) = _bien_y_mal(modelos, "cabeza-de-turco")
    assert np.hypot(X[:, 0], X[:, 1]).min() > 3.5 and np.hypot(Y[:, 0], Y[:, 1]).min() < 1.0


def _forma(slug, titulo):
    spec = cargar(slug)
    f = O.formas(spec)[titulo]
    return spec, f, np.asarray(O.construida(spec, f).puntos, float)


def test_el_rizo_con_las_puntas_en_lados_opuestos(modelos):
    """Los cruces son los mismos: cambia por qué lado sale la punta de una de las dos cuerdas."""
    from nudos.dos_cuerdas import _de_la_cuerda
    m = modelos("rizo")
    lados = lambda r: [np.sign(np.asarray(_de_la_cuerda(r, k).puntos)[-1, 1]) for k in (0, 1)]   # noqa: E731
    bien = m.pasos[-1]
    mal = O.construida(m.spec, O.formas(m.spec)["Las puntas en lados opuestos"])
    assert lados(bien)[0] == lados(bien)[1] and lados(mal)[0] != lados(mal)[1]


def test_el_anillo_del_barril_queda_bajo_la_mitad():
    spec, f, X = _forma("eslinga-de-barril", "El anillo muy abajo o muy arriba")
    a, b = (int(x / 0.2) for x in O.construida(spec, f).resaltado)
    anillo = X[a:b, 2]
    assert np.median(anillo) < spec.anfitrion.alto / 2 < np.median(np.asarray(construir(spec).pasos[-1].puntos)[a:b, 2])


def test_el_nudo_del_tensor_queda_junto_al_palo(modelos):
    """El seno por el que sube el chicote, a 1,5 d del palo; en el paso bien hecho, a 4."""
    m = modelos("tensor")
    f = O.formas(m.spec)["El nudo muy cerca del palo"]

    def luz(r):
        """Lo que queda entre el palo y lo más bajo del nudo, antes de que la cuerda baje a rodear el palo."""
        X = np.asarray(r.puntos, float)[:int(r.resaltado[0] / r.h)]
        return X[:, 1].min() - 0.5 - m.spec.anfitrion.radio
    assert luz(O.construida(m.spec, f)) < 1.7 and luz(m.pasos[f.paso - 1]) > 3.5


def test_las_vueltas_del_ballestrinque_doble_van_del_otro_lado(modelos):
    """El firme tira hacia +x: bien hechas, las dos vueltas avanzan hacia él; mal hechas, se alejan."""
    m = modelos("ballestrinque-doble")
    f = O.formas(m.spec)["Las vueltas del lado equivocado"]
    mal, bien = O.construida(m.spec, f), m.pasos[f.paso - 1]
    assert np.asarray(bien.puntos)[0][0] > 12 and np.asarray(mal.puntos)[0][0] > 12
    assert np.asarray(bien.puntos)[-1][0] > 2.5 and np.asarray(mal.puntos)[-1][0] < -2.5


def test_con_cola_el_chicote_suelto_se_dobla_como_en_el_paso(modelos, monkeypatch, tmp_path):
    """En el ballestrinque doble iba derecho y se cortaba con el borde, mientras el del paso se doblaba. Sin quiebre donde
    se unen."""
    m = modelos("ballestrinque-doble")
    f = O.formas(m.spec)["Las vueltas del lado equivocado"]
    p = poses_atado(m)[f.paso - 1]
    X, Y = np.asarray(p.puntos), np.asarray(O.pose(m, _otro(m.spec, f.titulo)).puntos)
    n = int(20 / p.h)          # de la cola, 26 d
    corre = Y[-n:, :2] - X[-n:, :2]
    assert np.ptp(corre, axis=0).max() < 1e-6 and corre[0][0] < -4
    u = np.diff(Y[-n - 40:], axis=0)
    u /= np.linalg.norm(u, axis=1)[:, None]
    assert np.degrees(np.arccos(np.clip((u[1:] * u[:-1]).sum(axis=1), -1, 1))).max() < 13.5     # radio de 0,85 d
    _escribe(monkeypatch, tmp_path, "ballestrinque-doble", titulo=f.titulo, corta=None, trazado=["firme"], cola="derecha")
    with pytest.raises(SpecError, match="«cola» solo puede ser «paso»"):
        O.formas(cargar("ballestrinque-doble"))


def test_empezar_por_el_cuerno_cercano_es_el_del_lado_del_firme():
    spec, f, X = _forma("vuelta-de-cornamusa", "Empezar por el cuerno cercano")
    firme = X[0, 0]
    bajo = X[np.abs(X[:, 1]) < 0.5]
    bien = np.asarray(construir(spec).pasos[1].puntos, float)
    assert firme < 0 and bajo[:, 0].max() < 0 < bien[np.abs(bien[:, 1]) < 0.5][:, 0].min()


# --- Las plantillas mal hechas (nudos/plantillas_mal.py) ---------------------------------------------------------------
def _piezas(slug, titulo):
    """Las parejas de piezas que se cruzan, en la plantilla mal hecha y en la buena."""
    from nudos.plantillas.pasos import geometria
    from nudos.plantillas_mal import cuerda
    spec = cargar(slug)
    plantilla, hasta, mal = O.formas(spec)[titulo].metodo
    g = geometria(spec)
    buena = g.cuerda()
    hasta = buena.alias.get(hasta, hasta)
    c = cuerda(plantilla, g.solido, mal, (hasta,))
    cruces = lambda x: sorted(tuple(d["piezas"]) for d in x._pasos[hasta]["cruces"])   # noqa: E731
    return c, cruces(c), buena, cruces(buena)


def test_al_tirar_de_mas_el_seno_suelta_el_chicote():
    c, mal, _, bien = _piezas("refuerzo-de-cabo", "Tirar de más")
    assert any("curva" in p and "chicote" in p for p in bien)
    assert not any("chicote" in p for p in mal) and "chicote" not in {pz.nombre for pz in c._pasos["tirar"]["piezas"]}


def test_las_vueltas_flojas_son_las_mismas_y_mas_separadas():
    from nudos.plantillas.refuerzo import PASO_VUELTA
    from nudos.plantillas_mal import SEPARADAS
    c, mal, buena, bien = _piezas("refuerzo-de-cabo", "Las vueltas flojas")
    assert mal == bien and len(mal) == 4
    paso = lambda x: float(x._x_vuelta(x.C) - x._x_vuelta(0.0))   # noqa: E731
    assert paso(buena) == pytest.approx(PASO_VUELTA) and paso(c) == pytest.approx(SEPARADAS)


def test_el_extremo_del_adujado_no_pasa_por_las_puntas():
    _, mal, _, bien = _piezas("adujado", "El extremo dentro de la aduja")
    assert mal == [] and all("extremo" in p for p in bien) and bien


def test_un_metodo_mal_hecho_que_no_es_del_nudo_se_dice(monkeypatch, tmp_path):
    _escribe(monkeypatch, tmp_path, "adujado", titulo="El extremo dentro de la aduja", paso=1, corta=None, metodo={"mal": "seno-afuera"})
    with pytest.raises(SpecError, match="«mal» puede ser: extremo-adentro"):
        O.formas(cargar("adujado"))


# --- La cola, el anillo y el encuadre propio ------------------------------------------------------------------------------
@pytest.mark.parametrize("slug, titulo, lleva", [("media-llave-y-dos-cotes", "Los cotes alrededor de las vueltas", True),
                                                 ("eslinga-de-barril", "El anillo muy abajo o muy arriba", False)])
def test_el_chicote_lleva_la_misma_cola_que_en_el_paso(modelos, slug, titulo, lleva):
    """Así solo se distingue lo que el error cambia. Sin cola en el paso, la cuerda termina en la punta de su trazado: el
    resto de un nodo no cabía después de ella, y el video no se armaba (23 dic)."""
    m = modelos(slug)
    f = O.formas(m.spec)[titulo]
    p = poses_atado(m)[f.paso - 1]
    q, r = O.pose(m, _otro(m.spec, titulo)), O.construida(m.spec, f)
    cola = (len(p.X) - 1) * p.h - p.fin
    assert (cola > 1) == lleva
    punta = int(np.argmin(np.linalg.norm(q.puntos - np.asarray(r.puntos)[-1], axis=1)))
    assert np.linalg.norm(q.puntos[punta] - np.asarray(r.puntos)[-1]) < p.h
    assert (len(q.puntos) - 1 - punta) * p.h == pytest.approx(cola, abs=2 * p.h)


def test_el_anillo_del_prusik_entra_en_su_pescador(modelos):
    m = modelos("prusik")
    q, p = O.pose(m, _otro(m.spec, "Vueltas montadas")), poses_atado(m)[2]
    a, b = p.cortes[1], p.cortes[2]
    assert len(q.puntos) == len(p.X) and np.abs(q.puntos[:a, 0]).max() < 1.5      # la gruesa sigue derecha
    # Se ve hasta el pescador, como en el paso, y los dos tramos siguen derechos hasta él.
    assert np.shape(q.visible) == np.shape(p.visible) and q.visible[1] == a and q.visible[2] == b
    paso = np.linalg.norm(np.diff(q.puntos[a:b], axis=0), axis=1)
    assert paso.max() < 1.6 * p.h


def test_el_encuadre_propio_acerca_las_dos_tarjetas(modelos):
    m = modelos("prusik")
    q, p = O.pose(m, _otro(m.spec, "Vueltas montadas")), poses_atado(m)[2]
    e = O.formas(m.spec)["Vueltas montadas"].encuadre
    assert e is not None and q.encuadre == e
    entero = np.vstack([MO._dentro(x, e) for x in (q.puntos, p.puntos)])
    mal, bien = _quieto(m, "otro-1", q, p.puntos), _quieto(m, "otro-1-bien", q, p.puntos)
    assert mal.camara == bien.camara and mal.camara["pts"] == pytest.approx(np.ptp(entero[:, 0]))


def test_el_paso_con_el_error_lleva_la_cola_del_bien_hecho(modelos):
    """Las dos cuerdas terminan en el mismo lugar, así que lo que sigue es la cola del paso bien hecho. Acostada derecho, la
    de la azul del pescador pasaba por dentro de la vuelta de la crema (23 dic)."""
    from dataclasses import replace

    from nudos.animar import pose_error
    modelo = modelos("nudo-aguja")
    p, n = pose_error(modelo)[1], modelo.spec.error.paso
    q = next(x for x in poses_atado(modelo) if x.n == n)
    X, fin = O.con_su_cola(p, q), q.tramo_ficha()[1]
    assert len(X) > fin + 50 and np.array_equal(X[:fin + 1], p.puntos[:fin + 1])      # lo atado, con su error
    assert np.abs(np.diff(X[fin:], axis=0) - np.diff(q.puntos[fin:], axis=0)).max() < 1e-9
    assert np.linalg.norm(X[-1] - q.puntos[-1]) < O.MISMO_LUGAR
    # Si termina cerca, su cola se junta con la del bien hecho, sin quebrarse (el ballestrinque doble, 24 dic).
    alli = p.X - p.puntos[fin] + q.puntos[fin]
    cerca = replace(p, X=alli + 0.7)
    Y = O.con_su_cola(cerca, q)
    assert np.array_equal(Y[:fin + 1], cerca.puntos[:fin + 1]) and np.abs(Y[-1] - q.puntos[-1]).max() < 1e-9
    assert np.abs(np.diff(Y[fin:], axis=0) - np.diff(q.puntos[fin:], axis=0)).max() < 0.2 * q.h
    # Y sin hundirse en la mesa si el error termina más abajo: el nudo aguja, con el motor.
    for z in (-0.3, -1.0):
        baja = O.con_su_cola(replace(p, X=alli + [0.0, 0.5, z]), q)
        assert baja[fin + 1:, 2].min() >= min(baja[fin, 2], q.puntos[fin + 1:, 2].min()) and np.abs(baja[-1] - q.puntos[-1]).max() < 1e-9
        assert np.linalg.norm(np.diff(baja[fin:], axis=0), axis=1).max() < 1.2 * q.h      # sin quebrarse: el prusik
    # Si termina en otro lugar, su cola es la suya.
    lejos = replace(p, X=alli + 1.0)
    assert np.array_equal(O.con_su_cola(lejos, q), lejos.puntos)


def test_el_error_principal_quieto_se_puede_mirar_de_otra_manera(monkeypatch, tmp_path):
    """La cornamusa, del otro lado y de cerca, y el tensor ajustable, de cerca (Gabriel, 23 dic). Sin `error`, como en la ficha."""
    from dataclasses import replace
    cornamusa = cargar("vuelta-de-cornamusa")
    cerca, giro, vertical = O.vista_del_error(cornamusa)
    assert (giro, vertical) == (180.0, None) and np.ptp(cerca.x) < 0.5 * np.ptp(cornamusa.encuadre.x)
    cerca, giro, vertical = O.vista_del_error(cargar("tensor-ajustable"))
    assert (giro, vertical) == (0.0, 34.0) and cerca.x[1] - cerca.x[0] < 0.5 * np.ptp(cargar("tensor-ajustable").encuadre.x)
    simple = cargar("simple")
    assert O.vista_del_error(simple) == (None, 0.0, None)
    monkeypatch.setattr(O, "CARPETA", tmp_path)
    escribe = lambda e: (tmp_path / "simple.yaml").write_text(yaml.safe_dump({"error": e}), encoding="utf-8")   # noqa: E731
    escribe({"giro": 90})
    assert O.vista_del_error(simple) == (None, 90.0, None) and O.formas(simple) == {}
    movido = replace(simple, error=replace(simple.error, uso="tirar-del-firme"))
    with pytest.raises(SpecError, match="se ve quieto"):
        O.vista_del_error(movido)
    for mal, pista in (({"giro": 270}, "de -180 a 180"), ({"giro_vertical": True}, "«giro_vertical» son grados"), ({"polar": 3}, "«encuadre», «giro»"), ({}, "«encuadre», «giro»")):
        escribe(mal)
        with pytest.raises(SpecError, match=pista):
            O.vista_del_error(simple)
