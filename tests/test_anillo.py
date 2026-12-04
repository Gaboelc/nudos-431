"""El último paso que enrolla el nudo en un anillo (nudos/anillo.py), con la cabeza de turco."""
import copy
import json
from dataclasses import replace

import numpy as np
import pytest
import yaml
from PIL import Image

from nudos import SPECS, anillo as A
from nudos.anfitrion import _cruces
from nudos.construir import construir, cruces_que_saltan, datos_json
from nudos.cruces import ocurrencias
from nudos.diagnostico import diagnostico
from nudos.exportar import datos_escena, datos_visor
from nudos.ficha import PASOS_IZQUIERDA, POR_DETRAS_ANILLO, faltantes, html_ficha
from nudos.hoja import ANCHO, del_anillo, hoja
from nudos.imprimir import dibujar, imagenes
from nudos.libre import LIMITES, Resultado, TrazadoError, construir_paso
from nudos.revision import revision
from nudos.spec import SpecError, cargar, desde_datos

SLUG = "cabeza-de-turco"


@pytest.fixture(scope="module")
def spec():
    return cargar(SLUG)


@pytest.fixture(scope="module")
def plano(spec):
    """El paso 5, el nudo plano que se enrolla."""
    return construir_paso(spec.pasos[4])


@pytest.fixture(scope="module")
def r(spec):
    """El paso 6, el anillo."""
    return construir_paso(spec.pasos[5])


@pytest.fixture(scope="module")
def modelo(modelo_cabeza_de_turco):
    return modelo_cabeza_de_turco


def datos(**cambios):
    d = yaml.safe_load((SPECS / f"{SLUG}.yaml").read_text(encoding="utf-8"))
    d.update(copy.deepcopy(cambios))
    return d


def con_paso(k, **cambios):
    d = datos()
    d["pasos"][k].update(cambios)
    return d


# --- La especificación ----------------------------------------------------
def test_el_anillo_lleva_los_puntos_y_la_secuencia_del_paso_anterior(spec):
    antes, ultimo = spec.pasos[4], spec.pasos[5]
    assert len(spec.pasos) == 6 and spec.en_anillo
    assert ultimo.anillo == 4.0 and antes.anillo is None
    assert np.array_equal(ultimo.puntos, antes.puntos) and ultimo.secuencia == antes.secuencia
    assert ultimo.resaltar is None and ultimo.n == 6 and ultimo.titulo == "Dale forma de anillo"
    assert ultimo.voz and ultimo.voz != antes.voz


@pytest.mark.parametrize("cambio, pista", [
    (lambda d: d["pasos"][5].update(trazado=["firme"]), "el paso del anillo no lleva «trazado»"),
    (lambda d: d["pasos"][5].update(secuencia=""), "el paso del anillo no lleva «secuencia»"),
    (lambda d: d["pasos"][5].update(resaltar={"desde": "firme[0]", "hasta": "fin"}), "no lleva «resaltar»"),
    (lambda d: d["pasos"][5].update(color="azul"), "paso 6: campos desconocidos: color"),
    (lambda d: d["pasos"][5].update(anillo=4), "«anillo» lleva su radio"),
    (lambda d: d["pasos"][5].update(anillo={"radio": 1}), "al menos 1.5"),
    (lambda d: d["pasos"][5].update(anillo={"radio": True}), "«anillo» lleva su radio"),
    (lambda d: d["pasos"][5].update(anillo={"radio": 4, "altura": 1}), "«anillo» lleva su radio"),
    (lambda d: d["pasos"][5].pop("voz") and d["pasos"][5].pop("texto"), "paso 6: falta «texto»"),
    (lambda d: d["pasos"].insert(5, copy.deepcopy(d["pasos"][5])), "paso 6: el anillo es el último paso"),
    (lambda d: d.update(pasos=d["pasos"][5:], error=None), "paso 1: el anillo es el último paso"),
    (lambda d: d.update(dos_firmes=True), "no lleva «anfitrion», «cuerdas» ni «dos_firmes»"),
    (lambda d: d.update(anfitrion={"tipo": "estaca", "radio": 1, "alto": 4}), "no lleva «anfitrion»"),
    (lambda d: d.update(terminado=None), "un anillo no se aprieta"),
    (lambda d: d.update(terminado={"apretar": True}), "un anillo no se aprieta"),
    (lambda d: d.update(terminado={"apretar": "no"}), "«apretar» es true o false"),
    (lambda d: d.update(terminado={"apretar": False, "encuadre": {"x": [-8, 8], "y": [-8, 8]}}), "se encuadra entero"),
    (lambda d: d["error"].update(paso=6), "el anillo no puede llevar el error"),
])
def test_un_anillo_mal_escrito_se_detecta(cambio, pista):
    d = datos()
    cambio(d)
    with pytest.raises(SpecError, match=pista):
        desde_datos(d)


def test_un_nudo_de_plantilla_no_lleva_anillo():
    d = yaml.safe_load((SPECS / "amarre-cuadrado.yaml").read_text(encoding="utf-8"))
    d["pasos"][-1]["anillo"] = {"radio": 4}
    with pytest.raises(SpecError, match="campos desconocidos: anillo"):
        desde_datos(d)


def test_la_plantilla_y_el_tubo_ya_no_existen():
    """La versión sobre el tubo se borró con el anillo (Gabriel, 23 nov de 2026, la sexta decisión)."""
    from nudos.plantillas import TIPOS
    from nudos.spec import TIPOS_ANFITRION
    assert "tubo" not in TIPOS_ANFITRION and SLUG not in TIPOS
    with pytest.raises(SpecError, match="«tipo» es uno de"):
        desde_datos(datos(anfitrion={"tipo": "tubo", "radio": 4, "largo": 24}))
    d = datos(plantilla={"tipo": SLUG, "cabos": 3, "senos": 4, "pasadas": 2})
    with pytest.raises(SpecError, match="«tipo» es uno de"):
        desde_datos(d)


def test_los_cruces_de_un_mapa_largo_son_los_de_comparar_todos_con_todos():
    """cruces_del_mapa, que usa el refuerzo de cabo, busca con un árbol lo mismo que cruces_2d."""
    from nudos.cruces import cruces_2d, cruces_del_mapa
    t = np.linspace(0, 60, 1500)
    Q = np.column_stack([3 * np.cos(4 * t / 3), t])
    h, periodo = 0.2, 2 * np.pi
    lento = cruces_2d(Q, np.ones(len(Q) - 1, bool), h, periodo=periodo)
    rapido = cruces_del_mapa(Q, h, periodo)
    assert len(rapido) == len(lento) > 20
    assert np.allclose(sorted((a, b) for a, b, _, _ in rapido), sorted((a, b) for a, b, _, _ in lento))


def test_la_revision_dice_lo_que_hace_la_cuerda(spec):
    """«Pasa por encima de un par y por debajo del siguiente»: con el nudo doble, la secuencia va de a dos."""
    lados = "".join(t[-1] for t in spec.pasos[4].secuencia)
    assert lados == "UUOO" * 16
    assert any("por encima de un par y por debajo del siguiente" in v for v in spec.verificacion)
    assert any("cuatro senos en cada borde" in v for v in spec.verificacion)
    voces = [r.voz for r in spec.video.verificacion]
    assert any("por encima de un par" in v for v in voces) and any("cuatro en cada borde" in v for v in voces)
    assert not any("por fuera y cuatro por dentro" in t for t in (*spec.verificacion, *voces))
    por_que = next(i.dice for i in spec.video.aplicacion.ideas if i.idea == "por-que")
    assert "La cuerda va tejida, por encima de un par y por debajo del siguiente, y todo el nudo va doble." in por_que
    # Con una sola pasada (el paso 3) sí va de a una: ahí, la voz y el texto dicen «por debajo y por encima».
    assert "una vez por encima" not in " ".join((*spec.verificacion, *voces, spec.video.aplicacion.voz))


def test_el_error_con_imagen_y_los_otros_siguen_como_estaban(spec):
    assert spec.error.paso == 2 and spec.error.invierte == ("3", "4")
    assert [o.titulo for o in spec.error.otros] == ["Empezar a tejer por encima", "Cruzar la primera pasada",
                                                    "Apretar de una vez"]


# --- La cuerda --------------------------------------------------------------
def test_los_32_cruces_en_su_orden_y_con_sus_etiquetas(r, plano):
    assert r.fallas == [] and r.secuencia == r.esperada == plano.secuencia
    assert len(r.cruces) == 32 and set(r.cruces) == set(plano.cruces)


def test_cumple_los_limites_y_va_lisa(r):
    m = r.medidas
    assert m["separacion_min"] >= LIMITES["separacion_min"]
    assert m["estiramiento_max"] <= 0.005
    # Sin rigidez, la cuerda se dobla con radio 1,2 en cada cruce (Gabriel: «ondula mucho», 30 nov).
    assert m["curvatura_min"] > 1.7


def test_las_dos_pasadas_van_juntas(r):
    X, h = r.puntos, r.h
    t = np.gradient(X, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    lado = []
    for i in range(len(X)):
        j = np.nonzero((np.linalg.norm(X - X[i], axis=1) < 2.5) & (np.abs(np.arange(len(X)) - i) > 8 / h))[0]
        j = j[np.abs(t[j] @ t[i]) > 0.8]
        if len(j):
            lado.append(float(np.linalg.norm(X[j] - X[i], axis=1).min()))
    # En la cuerda sin alisar van a 1,25, y en uno de cada diez puntos, a más de 1,43.
    assert np.median(lado) < 1.02 and np.percentile(lado, 90) < 1.05


def _sobre_el_anillo(r):
    cruces, alturas = _cruces(r.puntos, r.h, np.ones(len(r.puntos), bool), r.anillo)
    return cruces, alturas


def test_el_centro_sube_y_lo_de_encima_va_por_fuera(r, plano):
    X = r.puntos
    z, th, lejos = r.anillo.cilindricas(X)
    # Los extremos, que en el plano salen por fuera, quedan abajo, y los senos de adentro, arriba.
    alto = float(z.max() - z.min())
    assert z[0] < z.min() + 0.3 * alto and z[-1] < z.min() + 0.5 * alto
    x, y = np.array([plano.cruces[e] for e in r.cruces]).T
    adentro = np.hypot(x, y) < 4.0
    alturas_cruce = np.array([r.anillo.en_el_anillo(*r.cruces[e])[0] for e in r.cruces])
    assert alturas_cruce[adentro].min() > alturas_cruce[~adentro].max()
    # Encima es lo más lejos del eje.
    cruces, alturas = _sobre_el_anillo(r)
    primera = {}
    for t in r.esperada:
        primera.setdefault(t[:-1], t[-1] == "O")
    for c, (za, zb), e in zip(cruces, alturas, primera):
        assert (za > zb) == primera[e]
        assert abs(za - zb) > 0.9


def test_el_anillo_se_apoya_en_la_mesa_alrededor_del_centro(r):
    X = r.puntos
    assert X[:, 2].min() == pytest.approx(0.5)
    assert np.hypot(X[:, 0], X[:, 1]).min() > 4.0 - 0.1      # el hueco


def test_los_extremos_se_cortan_a_un_diametro_y_medio_de_su_ultimo_cruce(r):
    cruces, _ = _sobre_el_anillo(r)
    pasadas = [s for s, _, _ in ocurrencias(cruces)]
    assert pasadas[0] == pytest.approx(A.CORTE, abs=0.1)
    assert (len(r.puntos) - 1) * r.h - pasadas[-1] == pytest.approx(A.CORTE, abs=0.1)


def test_cada_cruce_guarda_su_lugar_en_el_plano_del_paso_anterior(r, plano):
    assert max(float(np.hypot(*np.subtract(r.cruces[e], plano.cruces[e]))) for e in r.cruces) < 1.0
    assert cruces_que_saltan([plano, r]) == []
    # Y lo contrario: de ese lugar sale su altura y su ángulo.
    z, th = r.anillo.en_el_anillo(*r.anillo.lugar(3.0, 1.0))
    assert (z, th) == (pytest.approx(3.0), pytest.approx(1.0))


def test_los_cruces_que_saltan_se_notan_tambien_en_el_anillo(r, plano):
    corrido = replace(r, cruces={**r.cruces, "1": (r.cruces["1"][0] + 3.0, r.cruces["1"][1])})
    assert len(cruces_que_saltan([plano, corrido])) == 1


def test_el_nudo_en_espejo_falla_aunque_la_secuencia_sea_la_misma(spec, monkeypatch):
    """Los senos de adentro abajo, con lo de encima por fuera y cada cosa en su ángulo."""
    monkeypatch.setattr(A, "ALTURA", -A.ALTURA)
    e = construir_paso(spec.pasos[5])
    assert e.secuencia == e.esperada
    assert any("32 de 32 cruces del anillo giran al contrario" in f and "en espejo" in f for f in e.fallas)


def test_el_giro_de_un_cruce_depende_de_que_tramo_va_encima():
    X = np.array([[-1.0, 0, 0], [0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0.0, 0], [0, -1, 0]])
    from nudos.cruces import Cruce
    c = [Cruce(1.0, 5.0, (0, 0), 1.0)]
    arriba = A.giros(X, 1.0, c, [(1, 0)], lambda p: (0, 0, 1))
    assert arriba == [-1] and A.giros(X, 1.0, c, [(0, 1)], lambda p: (0, 0, 1)) == [1]
    assert A.giros(X, 1.0, c, [(1, 0)], lambda p: (0, 0, -1)) == [1]      # visto por detrás


@pytest.mark.parametrize("corrido, pista", [((20.0, 0.0), "no rodea el centro"), ((2.7, 0.0), "no rodea el centro")])
def test_un_nudo_que_no_rodea_el_centro_no_se_enrolla(spec, corrido, pista):
    p = spec.pasos[5]
    with pytest.raises(TrazadoError, match=pista):
        construir_paso(replace(p, puntos=p.puntos + corrido))


def test_el_trazado_tiene_que_dar_la_secuencia(spec):
    with pytest.raises(TrazadoError, match="no tiene los cruces de su secuencia"):
        construir_paso(replace(spec.pasos[5], secuencia=spec.pasos[2].secuencia))


def test_sale_igual_cada_vez(spec, r):
    assert np.array_equal(construir_paso(spec.pasos[5]).puntos, r.puntos)


def test_con_otro_radio_tambien_cumple(spec):
    otro = construir_paso(replace(spec.pasos[5], anillo=4.5))
    assert otro.fallas == [] and np.hypot(*otro.puntos[:, :2].T).min() > 4.4


def test_con_el_motor_el_anillo_es_el_mismo(spec, r, monkeypatch):
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    assert np.array_equal(construir_paso(spec.pasos[5]).puntos, r.puntos)


def test_la_rigidez_es_la_de_una_cuerda_con_los_extremos_libres():
    """La matriz de bandas es I + RIGIDEZ·D2ᵀD2 + TENSION·D1ᵀD1."""
    n = 9
    D1, D2 = np.diff(np.eye(n), axis=0), np.diff(np.eye(n), 2, axis=0)
    M = np.eye(n) + A.RIGIDEZ * D2.T @ D2 + A.TENSION * D1.T @ D1
    B = A._rigidez(n)
    for k in range(3):
        assert np.allclose(np.diag(M, k), B[2 - k][k:])


def test_las_pasadas_vecinas_salen_del_plano():
    s = np.arange(0, 40.01, 0.2)
    ida = np.column_stack([s, 0 * s])
    vuelta = np.column_stack([40 - s, 0 * s + 1.2])
    P = np.vstack([ida, vuelta])
    u = np.arange(len(P)) * 0.2
    i, j = A._vecinas(u, P, 0.2)
    assert len(i) > 100 and np.allclose(np.abs(P[i, 1] - P[j, 1]), 1.2)
    assert (np.abs(u[i] - u[j]) > A.LEJOS).all() and len(set(i.tolist())) == len(i)
    # Una cuerda que solo cruza a la otra no es su vecina.
    cruza = np.column_stack([0 * s + 20, s - 20])
    i, _ = A._vecinas(np.arange(2 * len(s)) * 0.2 + 0.0, np.vstack([ida, cruza]), 0.2)
    assert len(i) == 0


# --- El terminado -----------------------------------------------------------
def test_por_detras_es_el_mismo_girado_media_vuelta(r):
    g = A.girado(r)
    assert np.allclose(g.puntos[:, :2], -r.puntos[:, :2]) and np.array_equal(g.puntos[:, 2], r.puntos[:, 2])
    assert g.secuencia == r.secuencia and g.medidas == r.medidas
    assert all(g.cruces[e] == (-x, -y) for e, (x, y) in r.cruces.items())
    assert np.allclose(A.girado(g).puntos, r.puntos)


def test_los_extremos_que_tapa_otro_tramo_no_estan_a_la_vista(r):
    polar, az = 0.68, -0.32
    # Por delante el chicote va por fuera y se ve, y el firme, por dentro, lo tapa la cuerda.
    assert A.extremos_a_la_vista(r, polar, az) == (False, True)
    assert A.extremos_a_la_vista(A.girado(r), polar, az) == (True, False)


# --- El modelo ---------------------------------------------------------------
def test_el_modelo_no_lleva_reverso_ni_apretado(modelo):
    assert modelo.fallas == [] and len(modelo.pasos) == 6
    assert modelo.reverso is None and modelo.apretado is None and modelo.reverso_apretado is None
    assert modelo.error is not None


def test_el_modelo_json_dice_cual_paso_es_el_anillo(modelo):
    d = json.loads(json.dumps(datos_json(modelo)))
    assert [("anillo" in p) for p in d["pasos"]] == [False] * 5 + [True]
    assert d["pasos"][5]["anillo"]["radio"] == 4.0 and set(d["pasos"][5]["anillo"]) == {"radio", "r0", "z0"}
    assert "anillo" not in d["error"]
    assert d["reverso"] is d["apretado"] is d["reverso_apretado"] is None


def test_un_nudo_plano_con_apretar_false_se_voltea_y_no_se_aprieta():
    d = yaml.safe_load((SPECS / "simple.yaml").read_text(encoding="utf-8"))
    d["terminado"] = {**(d.get("terminado") or {}), "apretar": False}
    m = construir(desde_datos(d))
    assert m.fallas == [] and m.reverso is not None
    assert m.apretado is None and m.reverso_apretado is None
    nombres = [i.nombre for i in imagenes(m)]
    assert "terminado-frente" in nombres and "terminado-reverso" in nombres


# --- La escena y las imágenes ------------------------------------------------
def test_solo_el_anillo_va_parado(modelo):
    d = datos_visor(modelo)
    assert [p.get("parado") for p in d["pasos"]] == [None] * 5 + [True]
    assert d["pasos"][5]["hl"] is None and "dos_remates" not in d
    assert "parado" not in json.dumps(datos_escena(modelo, None, modelo.pasos[:5]))


def test_las_imagenes_del_anillo(modelo):
    por_nombre = {i.nombre: i for i in imagenes(modelo)}
    assert list(por_nombre) == [f"paso-{k}" for k in range(1, 7)] + ["error-correcto", "error", "terminado-frente",
                                                                     "terminado-reverso"]
    assert por_nombre["paso-5"].nombres == ("firme", "chicote")
    assert por_nombre["paso-6"].nombres == por_nombre["terminado-frente"].nombres == ("chicote",)
    assert por_nombre["terminado-reverso"].nombres == ("firme",)
    assert {por_nombre[n].vista for n in ("paso-6", "terminado-frente", "terminado-reverso")} == {"3d"}
    frente, atras = (por_nombre[f"terminado-{n}"].escena for n in ("frente", "reverso"))
    assert frente["encuadre"] is atras["encuadre"] is None
    a, b = (np.reshape(e["pasos"][0]["p"], (-1, 3)) for e in (frente, atras))
    assert np.allclose(a * [-1, -1, 1], b, atol=2e-3) and np.array_equal(
        a, np.reshape(por_nombre["paso-6"].escena["pasos"][5]["p"], (-1, 3)))


def test_el_anillo_se_encuadra_entero_y_no_mueve_el_encuadre_de_los_demas(modelo, con_chrome, tmp_path):
    """El paso 6 cabe entero en su imagen, y el paso 5 sale igual, píxel por píxel, con el anillo en la
    escena y sin él."""
    lista = {i.nombre: i for i in imagenes(modelo)}
    solo = replace(lista["paso-5"], nombre="sin-anillo",
                   escena=datos_escena(modelo, modelo.spec.encuadre, modelo.pasos[:5]))
    dibujar([lista["paso-5"], solo, lista["paso-6"]], tmp_path, render="threejs")
    con, sin, seis = (np.asarray(Image.open(tmp_path / f"{n}.png").convert("RGB"), int)
                      for n in ("paso-5", "sin-anillo", "paso-6"))
    assert np.array_equal(con, sin)
    cuerda = (seis[:, :, 2] - seis[:, :, 0]) > 60
    filas, columnas = np.nonzero(cuerda)
    alto, ancho = cuerda.shape
    assert columnas.min() > 5 and columnas.max() < ancho - 5 and filas.min() > 5 and filas.max() < alto - 5
    assert (columnas.max() - columnas.min()) > 0.6 * ancho      # y ocupa la imagen
    # Centrado de arriba abajo: el encuadre cuenta su alto, no el de una cuerda sobre otra.
    assert abs(int(filas.min()) - (alto - 1 - int(filas.max()))) < 0.1 * alto


def test_en_el_visor_cada_paso_lleva_su_encuadre_al_cambiar(modelo, con_chrome):
    """Al pasar del anillo a un paso sobre la mesa y volver, la cámara es la misma que entrando directo."""
    from nudos.imprimir import _servidor, chrome, trabajo
    img = {i.nombre: i for i in imagenes(modelo)}["paso-6"]
    with _servidor() as base, chrome() as nav:
        p = nav.new_page(viewport={"width": 500, "height": 560})
        p.goto(base + "index.html", wait_until="load")
        p.wait_for_function("window.impresionLista === true", timeout=30000)
        p.evaluate("t => window.dibujar(t)", trabajo(img))
        puntos = [img.escena["pasos"][5]["p"][k:k + 3] for k in (0, 300, 900)]
        # proyectar() recibe un Vector3: se arma copiando uno de las anclas.
        ver = """ps => { const a = Object.values(window.escenaActual.anclas())[0].punto;
                 return ps.map(([x, y, z]) => window.escenaActual.proyectar(a.clone().set(x, y, z))); }"""
        directo = p.evaluate(ver, puntos)
        assert all(q["visible"] for q in directo)
        # Los dos extremos del anillo, cortados, llevan remate; el firme de los demás pasos no.
        tramos = "() => window.exportar().cuerdas[0].tramos[0]"
        assert p.evaluate(tramos)[0] == 0 and p.evaluate(tramos)[2] == 2
        p.evaluate("() => window.escenaActual.mostrarPaso(5)")
        assert p.evaluate(tramos)[2] != 2
        en_la_mesa = p.evaluate(ver, puntos)
        p.evaluate("() => window.escenaActual.mostrarPaso(6)")
        vuelta = p.evaluate(ver, puntos)
        p.close()
    assert np.allclose([[q["x"], q["y"]] for q in directo], [[q["x"], q["y"]] for q in vuelta], atol=0.5)
    assert not np.allclose([[q["x"], q["y"]] for q in directo], [[q["x"], q["y"]] for q in en_la_mesa], atol=5)


# --- La ficha, la hoja, el diagnóstico y el video ---------------------------
def test_la_ficha_dice_que_por_detras_se_gira_el_anillo(modelo):
    assert faltantes(modelo) == []
    doc = html_ficha(modelo)
    assert POR_DETRAS_ANILLO in doc and "giras el anillo media vuelta" in doc
    assert "página de un libro" not in doc
    assert len(modelo.spec.pasos) == PASOS_IZQUIERDA       # los 6 van en la página izquierda


def test_la_hoja_encuadra_el_anillo_aparte(modelo):
    d = datos_json(modelo)
    sin = hoja({**d, "pasos": d["pasos"][:5]}, "55")
    con = hoja(d, "55")
    # Los pasos 1 a 4 salen igual con el anillo que sin él: no entra a su encuadre ni a su altura.
    alto = sin.height // 2
    assert np.array_equal(np.asarray(sin)[:alto], np.asarray(con)[:alto])
    seis = np.asarray(hoja({**d, "pasos": [d["pasos"][5]]}, "55"), int)[:, :ANCHO]
    azul = (seis[:, :, 2] - seis[:, :, 0]) > 40
    _, columnas = np.nonzero(azul)
    assert columnas.min() > 2 and columnas.max() < ANCHO - 3 and np.ptp(columnas) > 0.7 * ANCHO


def test_la_hoja_lleva_el_anillo_por_detras_y_desenrollado(modelo):
    d = datos_json(modelo)
    im = del_anillo(d, "55")
    assert im.width > 1.5 * ANCHO
    girado = {**d["pasos"][5], "puntos": A.girado(modelo.pasos[5]).puntos.round(4).tolist()}
    detras = np.asarray(hoja({**d, "pasos": [girado]}, "55"))[:, :ANCHO]
    # Sin los primeros renglones, donde va el título.
    assert np.array_equal(np.asarray(im.crop((0, 0, ANCHO, detras.shape[0])))[30:], detras[30:])
    plano = np.asarray(im.crop((ANCHO, 0, im.width, im.height)), int)
    etiquetas = (plano[:, :, 0] > 140) & (plano[:, :, 1] < 40) & (plano[:, :, 2] < 40)
    assert etiquetas.sum() > 32 * 5        # una por cruce, en rojo
    assert del_anillo({**d, "pasos": d["pasos"][:5]}, "55") is None


def test_el_anillo_desenrollado_pone_los_senos_de_adentro_arriba(modelo):
    """En el mapa, los cruces de adentro (1, 2, 6 y 7) van más arriba que los de afuera (3, 4, 5 y 8)."""
    r = modelo.pasos[5]
    z = {e: r.anillo.en_el_anillo(*xy)[0] for e, xy in r.cruces.items()}
    assert min(z[e] for e in "1267") > max(z[e] for e in "3458")


def test_la_revision_muestra_el_anillo_por_los_dos_lados(modelo, tmp_path):
    ruta = revision(modelo, destino=tmp_path, entradas=tmp_path)
    doc = ruta.read_text(encoding="utf-8")
    assert "Paso 6: Dale forma de anillo" in doc and "paso-6-detras.png" in doc
    assert "girado media vuelta" in doc and "paso-5-detras.png" not in doc
    assert (ruta.parent / "paso-6-detras.png").is_file() and (ruta.parent / "paso-6-55.png").is_file()


def test_el_diagnostico_no_le_busca_trazado_al_anillo(spec):
    lineas = diagnostico(spec, [6])
    assert any(x.startswith("Paso 6: el anillo, 32 cruces") for x in lineas)
    assert not any("trazado      radio" in x for x in lineas)


def test_el_video_dice_que_todavia_no_sabe_hacer_el_anillo(modelo):
    from nudos.animar import animar, poses_atado
    for hacer in (poses_atado, lambda m: animar(m.spec, m)):
        with pytest.raises(TrazadoError, match="cabeza-de-turco: el último paso es un anillo"):
            hacer(modelo)


def test_un_nudo_sin_anillo_no_cambia(modelo):
    """Ningún resultado lleva «anillo» si el nudo no termina en uno."""
    assert Resultado.__dataclass_fields__["anillo"].default is None
    assert all(x.anillo is None for x in modelo.pasos[:5]) and modelo.error.anillo is None
    assert not cargar("as-de-guia").en_anillo and not cargar("amarre-cuadrado").en_anillo
    assert cargar("as-de-guia").terminado.apretar
