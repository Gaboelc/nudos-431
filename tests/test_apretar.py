"""El nudo terminado apretado (T7c): la misma secuencia de cruces que el último paso, los
mismos límites, y los pasos de los nudos publicados sin cambios."""
import hashlib
import json
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import SPECS, animar as an, apretar as ap, imprimir
from nudos.anfitrion import PENETRACION_MAX
from nudos.construir import _resultado_json
from nudos.cruces import encontrar_cruces, numerada, ocurrencias
from nudos.exportar import _puntos
from nudos.imprimir import imagenes
from nudos.libre import LIMITES, construir_paso
from nudos.spec import cargar, desde_datos

MODELOS = ("modelo_as_de_guia", "modelo_ballestrinque", "modelo_vuelta_de_escota")


def cumple(r):
    assert r.secuencia == r.esperada
    assert r.medidas["separacion_min"] >= LIMITES["separacion_min"]
    assert r.medidas["curvatura_min"] >= LIMITES["curvatura_min"]
    assert r.medidas["estiramiento_max"] <= LIMITES["estiramiento_max"]
    assert r.medidas.get("penetracion_poste", 0.0) <= PENETRACION_MAX
    assert r.fallas == []


@pytest.mark.parametrize("nombre", MODELOS)
def test_el_apretado_tiene_la_secuencia_del_ultimo_paso_y_cumple_los_limites(nombre, request):
    m = request.getfixturevalue(nombre)
    assert m.fallas == []
    cumple(m.apretado)
    assert m.apretado.secuencia == m.pasos[-1].secuencia
    assert m.apretado.resaltado is None


@pytest.mark.parametrize("nombre", ["modelo_as_de_guia", "modelo_vuelta_de_escota"])
def test_por_detras_el_apretado_tiene_la_secuencia_invertida(nombre, request):
    m = request.getfixturevalue(nombre)
    cumple(m.reverso_apretado)
    al_reves = numerada(ap.invertida(m.pasos[-1].secuencia))
    assert m.reverso_apretado.secuencia == al_reves == m.reverso.secuencia


def _remate_y_vueltas(r):
    """El remate del tensor ajustable (la vuelta que cierra el último cruce) y las dos vueltas de adentro de la gaza."""
    X = np.asarray(r.puntos)
    pasa = [s for s, _, _ in ocurrencias(encontrar_cruces(X, r.h))]
    s = np.arange(len(X)) * r.h
    return X[(s > pasa[12] + 0.5) & (s < pasa[15] - 0.5)], X[(s > pasa[7] - 1.2) & (s < pasa[10] + 0.8)]


def test_el_remate_del_tensor_ajustable_queda_pegado_a_las_vueltas(modelo_tensor_ajustable):
    # Gabriel, 22 dic, después de atarlo: «el nudo que se hace con el chicote al final queda completamente pegado a la
    # vueltas no separado». Quedaba a unos 6 d de ellas (de eje a eje).
    m = modelo_tensor_ajustable
    for r in (m.apretado, m.reverso_apretado):
        cumple(r)
        remate, vueltas = _remate_y_vueltas(r)
        assert np.linalg.norm(remate[:, None] - vueltas[None], axis=2).min() < 1.15
        # Por fuera de ellas: más lejos de la estaca, que está en el origen.
        assert np.abs(remate[:, 0]).mean() > np.abs(vueltas[:, 0]).max()
    assert m.apretado.secuencia == m.pasos[-1].secuencia


def test_con_el_motor_el_tensor_ajustable_tambien_lleva_la_mano(modelo_tensor_ajustable, monkeypatch):
    # El apretado del motor no corre el remate: ahí también van las rondas de la ficha.
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    m = modelo_tensor_ajustable
    assert ap._con_motor(m.spec, m.spec.pasos[-1], m.pasos[-1], m.spec.pasos[-1].secuencia) is None


def test_sobre_el_poste_no_hay_reverso_apretado(modelo_ballestrinque):
    # Se mira el mismo nudo desde el otro lado, como hoy.
    assert modelo_ballestrinque.reverso is None
    assert modelo_ballestrinque.reverso_apretado is None
    assert modelo_ballestrinque.apretado.medidas["penetracion_poste"] <= PENETRACION_MAX


def test_el_as_de_guia_se_aprieta_de_verdad(modelo_as_de_guia):
    m = modelo_as_de_guia
    hoy = m.pasos[-1].medidas["largo"]
    assert m.apretado.medidas["largo"] <= hoy - 5
    assert m.reverso_apretado.medidas["largo"] <= m.reverso.medidas["largo"] - 5


def test_la_ficha_del_as_de_guia_queda_mas_junta(modelo_as_de_guia):
    # Gabriel, 23 dic: «Más junta». Del primer cruce al último, con la gaza, hay 59,6 d de cuerda por delante y 59,9 por
    # detrás; antes, 65,4 y 64,5. Los mismos cruces y los límites de siempre se prueban arriba, con los demás.
    m = modelo_as_de_guia
    for r in (m.apretado, m.reverso_apretado):
        pasa = [s for s, _, _ in ocurrencias(encontrar_cruces(np.asarray(r.puntos), r.h))]
        assert max(pasa) - min(pasa) < 61.0


def test_el_video_del_as_de_guia_se_sigue_apretando_con_el_motor(modelo_as_de_guia, monkeypatch):
    # Gabriel, 22 dic: «A, el de hoy». Su fila vale solo para la ficha impresa.
    from nudos.fisica import asentar
    m = modelo_as_de_guia
    assert m.spec.slug not in ap.AJUSTES and not an.aprieta_como_ficha(m.spec)

    def rondas(*a, **k):
        raise AssertionError("fue por las rondas de la ficha")
    monkeypatch.setattr(ap, "apretar", rondas)
    # El motor, sin correrlo: contesta que no aprieta nada, y el apretado es el último paso.
    llamadas = []
    monkeypatch.setattr(asentar, "apretar", lambda *a, **k: llamadas.append(a) or SimpleNamespace(aceptado=0))
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    assert ap.apretado_delante(m.spec, m.pasos[-1]) is m.pasos[-1]
    assert ap.apretado_detras(m.spec, m.reverso) is m.reverso
    assert len(llamadas) == 2


def test_los_demas_nudos_se_aprietan_igual_que_antes(simple):
    # La holgura y la corrección de la curva propias son solo del as de guía.
    assert set(ap.AJUSTES_FICHA) == {"as-de-guia"} and not set(ap.AJUSTES_FICHA) & set(ap.AJUSTES)
    for slug in sorted(p.stem for p in SPECS.glob("*.yaml")):
        if slug not in ap.AJUSTES_FICHA:
            fila = ap._ajuste_ficha(cargar(slug))
            assert fila == ap.AJUSTES.get(slug, {}) and not {"holgura", "curva"} & set(fila), slug
    # Y sin ellas van las de siempre: 1,12 y 0,35.
    sec = SIMPLE.pasos[0].secuencia
    sin, con = (ap.apretar(simple, sec, rondas=2, ajuste=a) for a in ({}, {"holgura": 1.12, "curva": 0.35}))
    assert np.array_equal(sin.puntos, con.puntos)
    otra = ap.apretar(simple, sec, rondas=2, ajuste=ap.AJUSTES_FICHA["as-de-guia"])
    assert not np.array_equal(otra.puntos, sin.puntos)


def test_la_gruesa_conserva_su_forma(modelo_vuelta_de_escota):
    """Con cuerdas de distinto grosor solo se acorta la más delgada: lo que la gruesa tiene
    en el nudo queda sujeto."""
    r = modelo_vuelta_de_escota.pasos[-1]
    partes = ap._partes(r.puntos, r.h, r.reparto, encontrar_cruces(r.puntos, r.h, r.reparto.seguido))
    (a0, b0), (a1, b1) = r.reparto.tramos
    assert not (partes[a0:b0 + 1] == ap.NUDO).any()
    assert (partes[a1:b1 + 1] == ap.NUDO).sum() > 100
    # La gruesa conserva su largo, salvo lo que cuesta volver a muestrearla; la delgada se acorta. En la ficha, además,
    # una mano cierra su gaza (AJUSTES, tests/test_apretar_dos_cuerdas.py).
    paso = modelo_vuelta_de_escota.spec.pasos[-1]
    a = ap.apretar(r, paso.secuencia, paso.pasadas)

    def largo(r, k):
        a, b = r.reparto.tramos[k]
        return float(np.linalg.norm(np.diff(r.puntos[a:b + 1], axis=0), axis=1).sum())
    assert largo(a, 0) == pytest.approx(largo(r, 0), abs=0.3)
    assert largo(a, 1) < largo(r, 1) - 4


@pytest.mark.parametrize("nombre", ["modelo_as_de_guia", "modelo_ballestrinque"])
def test_construir_dos_veces_da_el_mismo_apretado(nombre, request):
    m = request.getfixturevalue(nombre)
    delante, detras = ap.apretado(m.spec, m.pasos[-1], m.reverso)
    assert delante is not m.pasos[-1]
    assert np.array_equal(delante.puntos, m.apretado.puntos) and delante.h == m.apretado.h
    if detras is not None:
        assert np.array_equal(detras.puntos, m.reverso_apretado.puntos)


def test_el_amarre_no_se_aprieta(modelo_amarre_cuadrado, monkeypatch):
    """Su plantilla ya traza la cuerda tensa: el terminado sigue siendo el último paso y su
    volteo rígido, como antes de T7c, aunque las fichas lleven el apretado."""
    m = modelo_amarre_cuadrado
    assert m.apretado is None and m.reverso_apretado is None
    con = [i for i in imagenes(m) if i.nombre.startswith("terminado")]
    monkeypatch.setattr(imprimir, "TERMINADO_APRETADO", False)
    assert [i for i in imagenes(m) if i.nombre.startswith("terminado")] == con


def test_las_fichas_llevan_el_apretado(modelo_as_de_guia, monkeypatch):
    """Gabriel lo eligió en papel (11 nov 2026). Sin TERMINADO_APRETADO, el terminado es el
    último paso, como antes de T7c."""
    m = modelo_as_de_guia
    assert imprimir.TERMINADO_APRETADO is True

    def terminado():
        frente, atras = imagenes(m)[-2:]
        assert [frente.nombre, atras.nombre] == ["terminado-frente", "terminado-reverso"]
        return frente.escena["pasos"][0]["p"], atras.escena["pasos"][0]["p"]

    assert terminado() == (_puntos(m.apretado.puntos), _puntos(m.reverso_apretado.puntos))
    monkeypatch.setattr(imprimir, "TERMINADO_APRETADO", False)
    assert terminado() == (_puntos(m.pasos[-1].puntos), _puntos(m.reverso.puntos))


# --- La guarda, con un nudo pequeño ---------------------------------------
# Un nudo simple: un trébol abierto, con sus tres cruces alternados.
SIMPLE = desde_datos({
    "slug": "simple", "nombre": "Simple", "familia": "De tope",
    "segmentos": {"s": [[1.1, -12.8], [2.3, -5.9], [3.0, -1.4], [0.3, 3.3], [-4.0, 4.9],
                        [-6.5, 2.8], [-4.9, -0.7], [0.0, -2.4], [4.9, -0.7], [6.5, 2.8],
                        [4.0, 4.9], [-0.3, 3.3], [-3.0, -1.4], [-2.3, -5.9], [-1.1, -12.8]]},
    "pasos": [{"titulo": "T", "texto": "X.", "trazado": ["s"], "secuencia": "1O 2U 3O 1U 2O 3U"}],
})


@pytest.fixture(scope="module")
def simple():
    r = construir_paso(SIMPLE.pasos[0])
    assert r.fallas == []
    return r


def cruces_que_cambian_en(ronda):
    """Busca los cruces como siempre, pero en esa ronda el primero queda al revés."""
    llamadas = []

    def buscar(X, h, u):
        llamadas.append(1)
        cruces = encontrar_cruces(X, h)
        s = np.arange(len(X)) * h
        alturas = [(np.interp(c.sa, s, X[:, 2]), np.interp(c.sb, s, X[:, 2])) for c in cruces]
        # La primera llamada es la del último paso, antes de las rondas.
        if len(llamadas) == ronda + 1:
            alturas[0] = alturas[0][::-1]
        return cruces, alturas
    return buscar


def test_no_se_usa_una_ronda_que_cambia_un_cruce(simple):
    sec = SIMPLE.pasos[0].secuencia
    dos = ap.apretar(simple, sec, rondas=2)
    tres = ap.apretar(simple, sec, rondas=3)
    assert tres.medidas["largo"] < dos.medidas["largo"] < simple.medidas["largo"]
    # Si la tercera cambia un cruce, el apretado es la segunda.
    registro = []
    con_falla = ap.apretar(simple, sec, rondas=3, buscar=cruces_que_cambian_en(3), registro=registro)
    assert [cumple for *_, cumple in registro] == [True, True, False]
    assert np.array_equal(con_falla.puntos, dos.puntos)


def test_si_ninguna_ronda_cumple_queda_el_ultimo_paso(simple):
    nunca = lambda X: ({}, ["falla a propósito"])
    assert ap.apretar(simple, SIMPLE.pasos[0].secuencia, rondas=2, medir=nunca) is simple


def test_se_queda_con_la_ronda_mas_apretada_aunque_otra_falle_despues(simple):
    """No se para en la primera ronda que falla: la curvatura sube y baja entre rondas."""
    sec = SIMPLE.pasos[0].secuencia
    registro = []
    a = ap.apretar(simple, sec, rondas=3, buscar=cruces_que_cambian_en(2), registro=registro)
    assert [cumple for *_, cumple in registro] == [True, False, True]
    assert np.array_equal(a.puntos, ap.apretar(simple, sec, rondas=3).puntos)


# --- Los nudos publicados -------------------------------------------------
# La huella de los pasos y el error de cada nudo publicado, como en modelo.json, sin el título
# ni el texto. Sacada de b3ff5ee, el commit de la referencia de T7b: sus filtros 1 valen
# mientras la geometría y los cruces de los pasos no cambien. Si una de estas cambia a
# propósito, hay que repetir el filtro 1 de ese nudo.
HUELLAS = {
    "modelo_as_de_guia": "9b81be60982f4a5dee00f701a02b21ef4e024c54479c957ef58ba84fb1db4f36",
    "modelo_ballestrinque": "d062f96093e0247a4ef140bb9eb9438330700a8756dc6fc75c1f310e72664fc3",
    "modelo_vuelta_de_escota": "218211b0debab83824a633bb9e5fec051685247b493126bd7c96d854ea1731c3",
    # El amarre cuadrado cambió a propósito el 24 de noviembre de 2026 (los ahorcados apilados),
    # el 28 (el tallado de T15e), otra vez el 28, por T22b (los ahorcados por encima del firme
    # y apilados sobre el tallado), y el 29: el firme deja el palo de abajo con una curva más
    # abierta (amarre.SEPARA_TREPA), sin cambiar ningún cruce. Gabriel aprobó ese cambio el mismo
    # día sin volver a atarlo; el último filtro 1 es el del 28, de los pasos 4 a 7 y del terminado.
    # El 30 cambió solo el error (los ahorcados flojos): los siete pasos son los mismos, y Gabriel
    # aprobó las cinco fichas viendo el antes y el ahora, sin volver a atar («Sí a las tres»).
    # Ese día, al ver la previa, los ahorcados pasaron a ir uno encima del otro por los cuatro lados
    # («Sí, prográmalo»): cambian los pasos 3 a 7 y el error; los cruces y los pasos 1 y 2, no. El
    # filtro 1 de los pasos 4 a 7 y el terminado se repitió ese día: «Sí, pasa».
    "modelo_amarre_cuadrado": "af128dbdc7cfffa96194d456973bf259cf9c04ca05041d799cf1927e4c770725",
}


@pytest.mark.parametrize("nombre", HUELLAS)
def test_los_pasos_y_el_error_de_los_nudos_publicados_no_cambian(nombre, request):
    m = request.getfixturevalue(nombre)
    datos = {"pasos": [_resultado_json(r) for r in m.pasos], "error": _resultado_json(m.error)}
    texto = json.dumps(datos, ensure_ascii=False, separators=(",", ":"))
    assert hashlib.sha256(texto.encode("utf-8")).hexdigest() == HUELLAS[nombre]
