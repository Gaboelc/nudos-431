"""El video completo (T22b): la cámara continua, el tiempo que marca la voz, los subtítulos, los
capítulos y el armado de cada cuadro. Sin Blender ni la voz: con cuadros y voces de mentira."""
import math
from dataclasses import dataclass, field

import numpy as np
import pytest
from PIL import Image, ImageStat

from nudos import camara as K
from nudos import montaje as MO

FPS = 60


# --------------------------------------------------------------------------
# La cámara
# --------------------------------------------------------------------------
def test_el_resorte_sigue_a_una_meta_que_corre_con_su_retraso():
    t = np.arange(240) / FPS
    meta = 3.0 * t
    x = K.seguir(meta, FPS)
    # Ya asentado, va RETRASO s detrás de la meta (3 d/s × 0,25 s), con lo que se pierde al
    # integrar cuadro por cuadro.
    assert (meta[-1] - x[-1]) / 3.0 == pytest.approx(K.RETRASO, rel=0.06)


def test_el_resorte_arranca_con_la_velocidad_de_la_meta():
    t = np.arange(120) / FPS
    x = K.seguir(2.0 * t, FPS)
    # Arranca como si ya viniera siguiéndola: a su velocidad y sin tirón.
    v = np.diff(x) * FPS
    assert v.min() > 1.9 and v.max() < 2.1


def test_el_filtro_no_frena_la_camara_en_los_bordes():
    t = np.arange(300) / FPS
    y = K.suavizar(1.5 * t, FPS)
    v = np.diff(y) * FPS
    assert v.min() > 1.4


def _metas_con_pausa(n=600, pausa=(200, 420)):
    """Un paso que se mueve (el blanco sigue a la mano), una pausa larga y otro paso: la cámara
    nunca debe quedarse quieta."""
    i = np.arange(n)
    a, b_ = pausa
    x = np.where(i < a, 3.0 * i / FPS, np.where(i < b_, 3.0 * a / FPS, 3.0 * (a + i - b_) / FPS))
    b = np.column_stack([x, np.zeros(n), np.zeros(n)])
    m = K.Metas(b, np.full(n, 40.0), np.full(n, 0.7), np.zeros(n), 30.0, 16 / 9)
    quieto = np.zeros(n, bool)
    quieto[a:b_] = True
    return m, quieto


def test_en_las_pausas_la_camara_sigue_girando_y_no_se_para():
    m, quieto = _metas_con_pausa()
    K.deriva(m, quieto, FPS)
    r = K.ruta(m, FPS)
    assert K.paradas(r.posiciones(), FPS) == 0
    assert K.rapidez(r.posiciones(), FPS)[250:400].min() > 0.2      # 0,6°/s a 40 d son 0,42 d/s


def test_sin_deriva_la_camara_se_para_en_la_pausa():
    m, _ = _metas_con_pausa()
    r = K.ruta(m, FPS)
    assert K.paradas(r.posiciones(), FPS) >= 1


def test_el_alejamiento_de_una_pausa_larga_tiene_tope():
    m, quieto = _metas_con_pausa(n=900, pausa=(100, 800))      # una pausa de casi 12 s
    d0 = m.distancia.copy()
    K.deriva(m, quieto, FPS)
    assert (m.distancia / d0).max() == pytest.approx(math.exp(K.ALEJA_MAX), rel=1e-6)
    # Antes de ALEJA_DESDE s de pausa, y fuera de la pausa, no se aleja.
    assert np.all(m.distancia[:100 + int(K.ALEJA_DESDE * FPS)] == d0[:100 + int(K.ALEJA_DESDE * FPS)])
    assert np.all(m.distancia[800:] == d0[800:])


def test_la_revision_no_se_aleja():
    m, quieto = _metas_con_pausa(n=900, pausa=(100, 800))
    d0 = m.distancia.copy()
    K.deriva(m, quieto, FPS, aleja=False)
    assert np.all(m.distancia == d0)
    assert m.az[799] - m.az[100] == pytest.approx(K.DERIVA * 699 / FPS, rel=1e-6)


def test_un_cambio_de_toma_no_es_un_escalon():
    n = 240
    b = np.zeros((n, 3))
    b[120:, 0] = 10.0       # la meta salta 10 d
    r = K.ruta(K.Metas(b, np.full(n, 40.0), np.full(n, 0.7), np.zeros(n), 30.0, 16 / 9), FPS)
    a = np.linalg.norm(np.diff(r.blanco, 2, axis=0), axis=1) * FPS * FPS
    assert a.max() < 250.0
    assert r.blanco[-1, 0] == pytest.approx(10.0, abs=0.05)


def test_el_acercamiento_a_un_cruce_vuelve_a_su_distancia():
    n = 300
    m = K.Metas(np.zeros((n, 3)), np.full(n, 40.0), np.full(n, 0.7), np.zeros(n), 30.0, 16 / 9)
    K.acercar(m, 1.0, FPS, punto=(4.0, 0.0, 1.0))
    assert m.distancia.min() == pytest.approx(40.0 * (1 - 0.15), rel=1e-3)
    assert m.distancia[0] == 40.0 and m.distancia[-1] == 40.0


# --------------------------------------------------------------------------
# El tiempo que marca la voz
# --------------------------------------------------------------------------
@dataclass
class _Paso:
    n: int
    titulo: str = "Un paso"


@dataclass
class _Spec:
    pasos: tuple
    plantilla: object = None


@dataclass
class _Modelo:
    spec: _Spec


@dataclass
class _Tramo:
    n: int
    X: list
    modo: str = "punta"
    fases: dict = field(default_factory=dict)
    visible: object = None


@dataclass
class _Pose:
    n: int
    puntos: np.ndarray
    resaltado: tuple = (0.0, 1.0)
    visible: object = None


@dataclass
class _Voz:
    segundos: float
    palabras: list = field(default_factory=list)
    audio: object = None


def _nudo(segundos_motor=(3.0, 1.0), voces=(2.0, 2.0, 2.0), apretado=0.5):
    """Tres pasos: el 1 quieto y el 2 y el 3 con su movimiento del motor; el 3, con el apretado."""
    N = 5
    pasos = tuple(_Paso(n) for n in range(1, 4))
    tramos = [_Tramo(n, [np.full((N, 3), float(k)) for k in range(int(s * FPS) + 1)])
              for n, s in zip((2, 3), segundos_motor)]
    tramos.append(_Tramo(4, [np.full((N, 3), 9.0) for _ in range(int(apretado * FPS) + 1)], modo="apretar"))
    P = {n: _Pose(n, np.full((N, 3), float(n))) for n in range(1, 4)}
    vs = {f"paso-{n}": _Voz(v) for n, v in zip(range(1, 4), voces)}
    return _Modelo(_Spec(pasos)), tramos, P, vs


def test_el_movimiento_empieza_despues_de_la_voz_y_se_estira_para_terminar_despues_de_ella():
    modelo, tramos, P, vs = _nudo(segundos_motor=(3.0, 1.0), voces=(2.0, 2.0, 2.0))
    pasos = MO.horario_pasos(modelo, tramos, P, vs, 10.0)
    p1, p2, p3 = pasos
    assert p1.cuadros is None and p1.voz == 10.0
    assert p1.fin == pytest.approx(10.0 + 2.0 + MO.PAUSA_PASO)
    # El paso 2: 3 s del motor para una voz de 2 s: (2 + 0,8 − 0,3) / 3 = 0,833.
    assert p2.m0 == pytest.approx(p2.voz + MO.MOVER_TRAS)
    assert p2.s == pytest.approx((2.0 + MO.TERMINAR_TRAS - MO.MOVER_TRAS) / 3.0)
    assert p2.m1 == pytest.approx(p2.voz + 2.0 + MO.TERMINAR_TRAS)
    assert p3.voz == pytest.approx(p2.fin)
    # El paso 3: 1 s del motor más el apretado; con una voz de 2 s se estira hasta el tope.
    assert p3.s == pytest.approx(MO.ESTIRAR[1])
    assert p3.inicio_apretado == int(1.0 * FPS) + 1
    assert p3.fin == pytest.approx(max(p3.m1, p3.voz + 2.0) + MO.PAUSA_ULTIMO)


def test_si_el_movimiento_no_cabe_el_paso_dura_mas():
    modelo, tramos, P, vs = _nudo(segundos_motor=(10.0, 1.0), voces=(2.0, 1.5, 2.0))
    p2 = MO.horario_pasos(modelo, tramos, P, vs, 0.0)[1]
    assert p2.s == MO.ESTIRAR[0]
    assert p2.m1 - p2.m0 == pytest.approx(10.0 * MO.ESTIRAR[0])
    assert p2.fin == pytest.approx(p2.m1 + MO.PAUSA_PASO)


def test_lo_que_se_ve_en_cada_momento_del_paso_a_paso():
    modelo, tramos, P, vs = _nudo()
    pasos = MO.horario_pasos(modelo, tramos, P, vs, 0.0)
    p2 = pasos[1]
    # Antes de moverse, la pose del paso anterior; a mitad, los cuadros del motor; al final, la suya.
    X, *_ = MO._estado_pasos(pasos, P, p2.voz + 0.1, 0.2)
    assert X[0, 0] == 1.0
    X, _, fase, n, *_ = MO._estado_pasos(pasos, P, (p2.m0 + p2.m1) / 2, 0.2)
    assert 0.0 < X[0, 0] < 3 * FPS and n == 2
    X, _, fase, n, *_ = MO._estado_pasos(pasos, P, p2.m1 + 0.05, 0.2)
    assert X[0, 0] == 2.0 and fase == "pausa"
    # Después del último paso, el nudo apretado.
    X, _, _, n, *_ = MO._estado_pasos(pasos, P, pasos[-1].fin - 0.1, 0.2)
    assert X[0, 0] == 9.0 and n == 4


def test_los_capitulos_caen_en_el_pulso_sin_correr_la_voz():
    pulso = 0.6
    assert MO._pulso(10.1, pulso, 0.0) == pytest.approx(9.6 + 0.6)
    # El pulso más cercano cae antes de que termine la voz anterior: el siguiente.
    t = MO._pulso(10.1, pulso, 10.05)
    assert t == pytest.approx(10.2) and t >= 10.05


# --------------------------------------------------------------------------
# Las frases, los subtítulos y los capítulos para YouTube
# --------------------------------------------------------------------------
def _dicho(texto: str, t: float, por_palabra: float = 0.32):
    from nudos.voz import Palabra
    ps, x = [], 0.1
    for w in texto.split():
        ps.append(Palabra(w, w, x, x + por_palabra))
        x += por_palabra + (0.35 if w.endswith((".", ",")) else 0.05)
    return MO.Dicho(t, "x", "seguridad", _Voz(x + 0.2, ps))


def test_la_seguridad_va_frase_por_frase_con_el_tiempo_de_la_voz():
    d = _dicho("Un aviso importante: esto es solo para que lo sepas. Revísalo cada vez antes de usarlo.", 5.0)
    fs = MO.frases_dichas(d)
    assert [f["texto"] for f in fs] == ["Un aviso importante: esto es solo para que lo sepas.",
                                        "Revísalo cada vez antes de usarlo."]
    assert fs[0]["desde"] < fs[0]["hasta"] <= fs[1]["desde"] + 1e-9


@pytest.mark.parametrize("slug", ["margarita", "ocho", *MO.SEGURIDAD_HECHA])
def test_la_seguridad_no_se_queda_sin_texto_y_los_que_ya_tienen_su_4k_no_cambian(slug, modelos):
    from test_montaje_de_todos import _tramos_atados
    from nudos import guion as G
    from nudos.armado import PILOTOS_HECHOS
    assert set(PILOTOS_HECHOS) < set(MO.SEGURIDAD_HECHA)
    m = modelos[slug]
    partes = G.partes(m.spec)
    mo = MO.montar(m, _tramos_atados(slug), "horizontal", MO.voces_estimadas(partes), partes)
    (t,), (d,) = [x for x in mo.tarjetas if x["tipo"] == "seguridad"], [x for x in mo.dichos if x.clave == "seguridad"]
    antes = MO.frases_dichas(d)
    if slug in MO.SEGURIDAD_HECHA:
        assert t["frases"] == antes and antes[-1]["hasta"] == pytest.approx(MO.palabras_de(d)[-1][2] + 0.4, abs=1e-3)
    else:
        assert t["frases"][:-1] == antes[:-1] and t["frases"][-1] == {**antes[-1], "hasta": t["hasta"]} != antes[-1]


@pytest.mark.parametrize("slug", ["arnes-de-hombre", "as-de-guia", "as-de-guia-espanol", "ballestrinque-doble", "eslinga-de-andamio",
                                  "mariposa-alpina", "ocho-doble", "pescador-doble"])
def test_cada_tarjeta_de_seguridad_empieza_en_mayuscula_y_termina_en_punto(slug, modelos):
    """25 dic: la frase se parte en el punto y coma, y la tarjeta que sigue empezaba en minúscula («esa práctica se hace…»), y la
    de antes quedaba sin punto. Cambia solo lo escrito: ni las demás letras, ni los tiempos, ni la voz con sus subtítulos. Los que
    ya tienen su 4K quedan igual."""
    texto = " ".join(modelos[slug].spec.video.seguridad.split())
    d = _dicho(texto, 3.0)
    antes, ahora = MO.frases_dichas(d), MO.frases_dichas(d, 60.0)
    assert any(f["texto"][0].islower() for f in antes) and any(f["texto"][-1] != "." for f in antes)
    assert all(f["texto"][0].isupper() and f["texto"][-1] == "." and f["texto"][-2].isalpha() for f in ahora)
    igual = [[(f["texto"].lower().rstrip("."), f["desde"]) for f in fs] for fs in (antes, ahora)]
    assert igual[0] == igual[1]
    assert " ".join(" ".join(x) for _, _, x in MO.subtitulos([d])).split() == texto.split()


def test_los_subtitulos_caben_en_dos_lineas_y_duran_lo_que_deben():
    textos = ["Primero, decide qué tan grande quieres la gaza, y deja bastante cuerda libre. Esa punta suelta "
              "es el chicote; el tramo largo, el que sube, es el firme.",
              "Paso número dos de siete. Con el firme, forma una gaza pequeña, con el lado del chicote por encima."]
    dichos = [_dicho(textos[0], 1.0), _dicho(textos[1], 14.0)]
    subs = MO.subtitulos(dichos)
    assert subs
    for a, b, lineas in subs:
        assert 1 <= len(lineas) <= 2
        assert all(len(x) <= MO.LARGO_LINEA for x in lineas)
        assert MO.DURA_SUBTITULO[0] - 0.5 <= b - a <= MO.DURA_SUBTITULO[1] + 1e-9
    assert all(b0 <= a1 for (_, b0, _), (a1, _, _) in zip(subs, subs[1:]))
    texto = " ".join(" ".join(x) for _, _, x in subs)
    assert texto.split() == " ".join(textos).split()
    srt = MO.srt(dichos)
    assert srt.startswith("1\n00:00:01,") and "-->" in srt


def test_en_dos_lineas_corta_por_el_espacio_mas_parejo():
    assert MO._en_lineas("corto") == ["corto"]
    a, b = MO._en_lineas("Con el firme, forma una gaza pequeña, con el lado del chicote")
    assert len(a) <= 42 and len(b) <= 42 and abs(len(a) - len(b)) <= 12
    assert MO._en_lineas("x" * 50) is None


# --------------------------------------------------------------------------
# El armado de cada cuadro
# --------------------------------------------------------------------------
def test_un_cuadro_quieto_se_acerca_desde_el_centro():
    from nudos.armado import recorte
    tam = (96, 54)
    escala = 1.2
    im = Image.new("RGB", (round(tam[0] * escala), round(tam[1] * escala)), (0, 0, 0))
    # Una cruz blanca en el centro del render.
    cx, cy = im.width // 2, im.height // 2
    for x in range(cx - 1, cx + 2):
        for y in range(cy - 1, cy + 2):
            im.putpixel((x, y), (255, 255, 255))
    for zoom in (1.0, 1.1, 1.2):
        out = recorte(im, zoom, escala, tam)
        assert out.size == tam
        a = np.asarray(out.convert("L"), float)
        y, x = np.unravel_index(np.argmax(a), a.shape)
        assert abs(x - tam[0] / 2) <= 1.5 and abs(y - tam[1] / 2) <= 1.5


def test_el_vidrio_desenfoca_solo_bajo_su_forma():
    from nudos.armado import vidrio
    rng = np.random.default_rng(1)
    im = Image.fromarray(rng.integers(0, 255, (120, 200, 3), dtype=np.uint8))
    antes = im.copy()
    mascara = Image.new("L", (60, 40), 255)
    out = vidrio(im.copy(), mascara, (100, 50), radio=6.0)
    dentro = (110, 60, 150, 80)
    fuera = (0, 0, 40, 40)
    assert ImageStat.Stat(out.crop(dentro)).stddev[0] < 0.5 * ImageStat.Stat(antes.crop(dentro)).stddev[0]
    assert np.array_equal(np.asarray(out.crop(fuera)), np.asarray(antes.crop(fuera)))


def test_la_camara_equivalente_de_un_cuadro_quieto_se_acerca():
    c = {"pos": np.array([0.0, -40.0, 30.0]), "target": np.zeros(3), "fov": 30.0, "aspecto": 16 / 9}
    e = MO.equivalente(c, 1.25)
    assert np.linalg.norm(e["pos"]) == pytest.approx(50.0 / 1.25)
    assert MO.equivalente(c, 1.0) is c


def test_un_cuadro_quieto_abierto_ve_lo_mismo_que_la_toma_acercada():
    c = {"pos": np.array([0.0, -40.0, 30.0]), "target": np.zeros(3), "fov": 30.0, "aspecto": 16 / 9}
    ancho = MO._ancho(c, 1.08)
    p = np.array([3.0, 2.0, 0.5])
    # Lo que la toma ve en un punto, el render abierto lo ve más cerca del centro: acercado 1,08 en la
    # composición, cae en el mismo lugar.
    a = MO._proyectar(c, p, (1920, 1080))
    b = MO._proyectar(ancho, p, (1920, 1080), zoom=1.08)
    assert a == pytest.approx(b, abs=0.01)


def test_un_cambio_de_toma_al_empezar_no_tira_la_camara_lejos():
    # La revisión empieza en la cámara del final del paso a paso y, a los 0,1 s, va a la primera cosa.
    n = 240
    b = np.zeros((n, 3))
    b[6:, 0] = 8.0
    d = np.full(n, 40.0)
    d[6:] = 20.0
    r = K.ruta(K.Metas(b, d, np.full(n, 0.7), np.zeros(n), 30.0, 16 / 9), FPS)
    assert abs(r.blanco[0, 0]) < 1.5 and 30.0 < r.distancia[0] < 45.0
    a = np.linalg.norm(np.diff(r.posiciones(), 2, axis=0), axis=1) * FPS * FPS
    assert a.max() < 400.0


def test_mientras_el_nudo_se_voltea_la_camara_se_aleja_lo_justo():
    # Un punto en el eje de la cámara, a 10 d del blanco: con holgura 0,5, la cámara va a 20 d o más,
    # donde el punto queda justo a la mitad de su distancia.
    d = MO.distancia_libre(np.array([[0.0, 0.0, 10.0]]), np.zeros(3), 0.0, 0.0, 0.5)
    assert d == pytest.approx(20.0)
    # Un punto a un lado, lejos del eje, nunca le queda cerca: no pide alejarse.
    assert MO.distancia_libre(np.array([[30.0, 0.0, 0.0]]), np.zeros(3), 0.0, 0.0, 0.5) == 0.0
    # Con cualquier cuerda y desde cualquier ángulo, desde esa distancia hacia afuera ningún punto
    # queda a menos de la mitad.
    rng = np.random.default_rng(431)
    X = rng.normal(0.0, 6.0, (300, 3))
    polar, az = 0.42, 1.1
    d = MO.distancia_libre(X, np.zeros(3), polar, az, 0.5)
    for k in (1.0, 1.3, 2.0):
        cam = k * d * K.direccion(polar, az)
        assert np.linalg.norm(X - cam, axis=1).min() >= 0.5 * k * d - 1e-9
    assert np.linalg.norm(X - 0.9 * d * K.direccion(polar, az), axis=1).min() < 0.5 * 0.9 * d


def test_en_el_cierre_el_nudo_no_se_mueve_del_cuadro_mientras_la_camara_gira_y_se_aleja():
    # El blanco, por encima del nudo: el nudo queda abajo en el cuadro, lejos del nombre.
    p = np.array([2.0, -1.0, 0.8])
    n = 300
    metas = K.Metas(np.tile(p + [0.0, 0.0, 6.0], (n, 1)), np.full(n, 40.0), np.full(n, 1.1), np.full(n, 0.3),
                    30.0, 16 / 9)
    K.girar_alrededor(metas, p, 0.18)
    K.retroceder(metas, p, 0.05, FPS)

    def camara(j):
        u = K.direccion(metas.polar[j], metas.az[j])
        return {"pos": metas.blanco[j] + metas.distancia[j] * u, "target": metas.blanco[j], "fov": 30.0,
                "aspecto": 16 / 9}

    donde = [MO._proyectar(camara(j), p, (1920, 1080)) for j in (0, n // 2, n - 1)]
    assert donde[0][1] > 600
    for d in donde[1:]:
        assert d == pytest.approx(donde[0], abs=0.5)
    # La cámara sí gira y se aleja del nudo.
    assert metas.az[-1] - metas.az[0] == pytest.approx(0.18)
    lejos = [np.linalg.norm(camara(j)["pos"] - p) for j in (0, n - 1)]
    assert lejos[1] / lejos[0] == pytest.approx(math.exp(0.05 * (n - 1) / FPS), rel=1e-6)


# --------------------------------------------------------------------------
# El cierre del reel (la eslinga de andamio, Gabriel 30 nov)
# --------------------------------------------------------------------------
def _eslinga_en_su_tabla():
    """Lo que ocupa la eslinga terminada en la ficha: tres pasadas a lo ancho de la tabla, cerca de su punta (x = 0),
    con el firme y el chicote a los lados. La tabla sigue hacia −x."""
    y = np.linspace(-13.6, 16.2, 40)
    return np.vstack([np.column_stack([np.full_like(y, x), y, np.where(np.abs(y) < 6, 4.5, 0.5)]) for x in (-9.2, -6.0, -3.5)])


def _toma_vertical(nudo):
    from nudos.video import toma
    return lambda az, area: toma(MO._con_minimo(nudo, 5.0), MO.POLAR_APERTURA, az, 9 / 16, area, 30.0)


def test_el_cierre_del_reel_mira_la_eslinga_por_la_punta_de_la_tabla():
    """Desde el otro lado la tapaba la tabla, que sale 21 d hacia la cámara, y la dirección del visor."""
    from nudos.spec import cargar
    spec, nudo = cargar("eslinga-de-andamio"), _eslinga_en_su_tabla()
    toma = _toma_vertical(nudo)
    for az0 in np.radians([-64.0, -120.0, -86.0, 94.0, 60.0, 130.0]):
        c = MO._toma_cierre_vertical(spec, toma, az0, nudo)
        assert not MO._tabla_delante(spec, c, nudo) and c["pos"][0] > 0.0
        if math.sin(az0) > 0:                  # ya la veía por la punta: queda la de siempre
            assert np.allclose(c["pos"], MO._toma_mas_cerca(lambda az: toma(az, MO.AREA_CIERRE_VERTICAL), az0)["pos"])
            continue
        x = np.array([MO._proyectar(c, p, (1080, 1920)) for p in nudo]) / [1080, 1920]
        # Entera en el cuadro, debajo de la dirección (que con el nombre en dos renglones llega al 51,4 %) y encima
        # de los subtítulos (65 %); y del tamaño de antes.
        assert x[:, 0].min() > 0.08 and x[:, 0].max() < 0.92 and 0.52 < x[:, 1].min() and x[:, 1].max() < 0.645
        assert np.ptp(x[:, 0]) > 0.7


def test_la_tabla_queda_delante_solo_desde_el_lado_en_que_sigue():
    from types import SimpleNamespace as S
    nudo = _eslinga_en_su_tabla()
    tabla = S(anfitrion=S(tipo="tablon", largo=30.0))
    desde = lambda x: {"pos": np.array([x, 5.0, 40.0])}   # noqa: E731
    assert MO._tabla_delante(tabla, desde(-100.0), nudo) and not MO._tabla_delante(tabla, desde(100.0), nudo)
    # Con el nudo más cerca de la otra punta, al revés.
    otra = nudo - [20.0, 0.0, 0.0]
    assert MO._tabla_delante(tabla, desde(100.0), otra) and not MO._tabla_delante(tabla, desde(-100.0), otra)
    # Sin anfitrión, o con los palos del amarre, nunca.
    for a in (None, S(tipo="cruz", largo=30.0), S(tipo="poste", largo=30.0)):
        assert not any(MO._tabla_delante(S(anfitrion=a), desde(x), nudo) for x in (-100.0, 100.0))


@pytest.mark.parametrize("slug", ["as-de-guia", "amarre-cuadrado", "ballestrinque", "ocho"])
def test_el_cierre_del_reel_de_los_demas_no_cambia(slug):
    from nudos.spec import cargar
    nudo = _eslinga_en_su_tabla()
    toma = _toma_vertical(nudo)
    for az0 in (-1.1, 0.3, 2.0):
        c = MO._toma_cierre_vertical(cargar(slug), toma, az0, nudo)
        assert np.array_equal(c["pos"], MO._toma_mas_cerca(lambda az: toma(az, MO.AREA_CIERRE_VERTICAL), az0)["pos"])


# --------------------------------------------------------------------------
# Los amarres (Gabriel, 30 nov): el contraluz, el título de la apertura del reel y la tarjeta «Correcto»
# --------------------------------------------------------------------------
AMARRES = ("amarre-cuadrado", "amarre-diagonal", "amarre-redondo", "amarre-tripode")
SOBRE_UN_PALO = ("ballestrinque", "ballestrinque-doble", "constrictor", "fugitivo", "media-llave-y-dos-cotes",
                 "nudo-de-liberacion-rapida", "presilla-de-alondra", "tensor", "vuelta-de-braza")
LOS_DEMAS = ("as-de-guia", "eslinga-de-andamio", "ballestrinque", "adujado", "puno-de-mono", "refuerzo-de-cabo")


def _sol_de(az_base: float) -> float:
    """El azimut del sol en el video: atrás a la izquierda de la primera cámara de la apertura, como lo pone
    `aspecto.ajustes_aspecto` con el HDRI."""
    from nudos import aspecto
    az = az_base - MO.GIRO_APERTURA / 2
    phi = math.radians(aspecto.SOL_CAMPAMENTO)
    d = math.cos(phi) * np.array([math.sin(az), -math.cos(az)]) + math.sin(phi) * np.array([math.cos(az), math.sin(az)])
    return math.atan2(d[0], -d[1])


def _de_lado(camara: dict, sol: float) -> float:
    """Cuánto se aparta el sol de la cámara, en grados: 0, de frente al nudo; 180, a contraluz."""
    return abs(math.degrees(math.remainder(sol - K.angulos(camara)[2], 2 * math.pi)))


@pytest.mark.parametrize("slug", AMARRES + SOBRE_UN_PALO + tuple(s for s in LOS_DEMAS if s not in SOBRE_UN_PALO))
@pytest.mark.parametrize("az_base", [-1.97, -0.56, 0.0, 2.4])
def test_la_seguridad_de_un_amarre_va_del_lado_del_sol(slug, az_base):
    from types import SimpleNamespace as S

    from nudos.spec import cargar
    nudo = _eslinga_en_su_tabla()
    toma = lambda X, polar, az, area, semi=6.0, pts=None: _toma_vertical(nudo)(az, area) | {"az": az}   # noqa: E731
    for clave in ("seguridad", "aplicacion"):
        q, _ = MO._quieto(clave, S(spec=cargar(slug)), {}, nudo, None, nudo, np.zeros(3), {}, 60, FPS, 16 / 9, (0.1, 0.1, 0.9, 0.9),
                          30.0, az_base, toma)
        lado = _de_lado(q.camara, _sol_de(az_base))
        if slug in AMARRES and clave == "seguridad":
            assert lado == pytest.approx(37.0, abs=0.5)
        elif slug in SOBRE_UN_PALO and clave == "seguridad":
            giro, polar = MO.SOL_PALO[slug]
            assert lado == pytest.approx(abs(giro), abs=0.5) and lado <= 45.5
            assert K.angulos(q.camara)[1] == pytest.approx(polar)
            # A la misma distancia que con la altura de siempre: el nudo no se achica por mirarlo desde más arriba.
            c0 = toma(None, MO.POLAR_APERTURA, _sol_de(az_base) + math.radians(giro), (0.1, 0.1, 0.9, 0.9))
            assert K.angulos(q.camara)[0] == pytest.approx(2.1 * K.angulos(c0)[0], rel=1e-6)
        else:                                     # los demás, como siempre
            assert K.angulos(q.camara)[2] == pytest.approx(math.remainder(az_base + (0.9 if clave == "seguridad" else -0.6), 2 * math.pi))


@pytest.mark.parametrize("az_base", [-1.97, -0.56, 0.0, 2.4])
def test_el_cierre_de_un_amarre_va_del_lado_del_sol(az_base):
    from nudos.spec import cargar
    sol, az0 = _sol_de(az_base), az_base + MO.GIRO_APERTURA
    # La más cercana, por su azimut: aquí, la que cae más a contraluz.
    cerca = lambda az: {"pos": np.array([math.sin(az), -math.cos(az), 0.5]) * (100.0 - 40.0 * math.cos(az - sol - math.pi)),   # noqa: E731
                        "target": np.zeros(3)}
    de_siempre = MO._toma_mas_cerca(cerca, az0)
    assert _de_lado(de_siempre, sol) > 130
    for slug in AMARRES:
        c = MO._toma_mas_cerca(cerca, az0, sol=MO._sol(cargar(slug), az_base - MO.GIRO_APERTURA / 2))
        # Casi de frente, y girando mientras se aleja, también.
        assert _de_lado(c, sol) < 49 and _de_lado(c, sol - MO.GIRO_CIERRE) < 55
        # De las que lo tienen casi de frente, la más cercana.
        assert np.linalg.norm(c["pos"]) == pytest.approx(min(np.linalg.norm(cerca(az0 + k * math.pi / 8)["pos"]) for k in range(16)
                                                             if _de_lado(cerca(az0 + k * math.pi / 8), sol) < 48.25))
        # El azimut del sol vale con cualquier vuelta de más.
        for v in (-1, 1):
            otra = MO._toma_mas_cerca(cerca, az0, sol=MO._sol(cargar(slug), az_base - MO.GIRO_APERTURA / 2) + 2 * math.pi * v)
            assert np.allclose(otra["pos"], c["pos"])
        # Y es una de las tomas de siempre, a 22,5° una de otra.
        k = (K.angulos(c)[2] - az0) / (math.pi / 8)
        assert abs(math.remainder(k, 1.0)) < 1e-6 or abs(math.remainder(k - 2 * math.pi / (math.pi / 8), 1.0)) < 1e-6
    for slug in LOS_DEMAS:
        assert MO._sol(cargar(slug), az_base - MO.GIRO_APERTURA / 2) is None
        assert np.array_equal(MO._toma_mas_cerca(cerca, az0, sol=None)["pos"], de_siempre["pos"])
    # Siempre hay una, esté donde esté el sol: se busca en toda la vuelta.
    for s in np.linspace(-math.pi, math.pi, 41):
        assert _de_lado(MO._toma_mas_cerca(cerca, az0, sol=s), s) < 49


def test_el_sol_del_montaje_es_el_del_aspecto():
    from nudos.spec import cargar
    for az_base in (-2.0, 0.0, 1.3):
        sol = MO._sol(cargar("amarre-cuadrado"), az_base - MO.GIRO_APERTURA / 2)
        assert math.remainder(sol - _sol_de(az_base), 2 * math.pi) == pytest.approx(0.0, abs=1e-9)


def test_el_cuidado_al_sol_es_de_todos_los_nudos_sobre_un_palo_y_de_nadie_mas():
    from pathlib import Path

    from nudos.spec import cargar
    specs = [cargar(p.stem) for p in sorted((Path(__file__).parents[1] / "specs").glob("*.yaml"))]
    assert {s.slug for s in specs if s.anfitrion is not None and s.anfitrion.tipo == "poste"} == set(SOBRE_UN_PALO) == set(MO.SOL_PALO)


def test_solo_los_amarres_son_amarres():
    from nudos.spec import cargar
    assert all(MO._amarre(cargar(s)) for s in AMARRES) and not any(MO._amarre(cargar(s)) for s in LOS_DEMAS)


def test_en_la_apertura_del_reel_el_amarre_queda_debajo_de_su_nombre():
    """Su nombre va en dos renglones: la tarjeta va del 12 al 28,6 % del alto, y los subtítulos empiezan en el 65 %."""
    from nudos.video import FORMATOS, toma
    # Un amarre: alto y casi tan largo como ancho.
    t = np.linspace(0, 2 * math.pi, 60)
    X = np.vstack([np.column_stack([9 * np.cos(t), 9 * np.sin(t), z + 0 * t]) for z in (0.5, 6.0, 12.0)])
    top = {}
    for nombre, area in (("antes", FORMATOS["vertical"]["area"]), ("ahora", MO.AREA_APERTURA_AMARRE)):
        c = toma(MO._con_minimo(X, 5.0), MO.POLAR_APERTURA, 0.4, 9 / 16, area, 30.0)
        y = np.array([MO._proyectar(c, p, (1080, 1920)) for p in X])[:, 1] / 1920
        top[nombre] = (y.min(), y.max(), np.ptp(y))
    assert top["ahora"][0] > 0.295 and top["ahora"][1] < 0.645
    assert top["antes"][0] < top["ahora"][0] - 0.02 and top["ahora"][2] > 0.8 * top["antes"][2]


def test_la_apertura_del_reel_de_un_amarre_lleva_su_area_y_la_de_los_demas_la_del_formato():
    import inspect
    codigo = inspect.getsource(MO.montar_reel)
    assert "AREA_APERTURA_AMARRE if _amarre(spec) else area" in " ".join(codigo.split())
    assert "AREA_APERTURA_AMARRE" not in inspect.getsource(MO.montar)
    # Y en el video, el cierre mira dónde está el sol: en un amarre, para el lado; en los demás, para desempatar (2 dic).
    video = inspect.getsource(MO.montar)
    assert "az_base + GIRO_APERTURA, sol=_sol(spec, az_base - GIRO_APERTURA / 2)," in video
    assert "luz=_sol_campamento(az_base - GIRO_APERTURA / 2))" in video
    # Y, como en el reel, nunca con la tabla de la eslinga delante del nudo.
    assert "sirve=lambda c: not _tabla_delante(spec, c, nudo_f)" in video
    # Y en el reel, que empieza la apertura 0,2 antes: el sol va con su primera cámara.
    assert "az_base - 0.2, 0.35, n, fov, asp, fps, reel=True)" in codigo
    assert ("az_base - 0.2, nudo_f, _sol(spec, az_base - 0.2), None if spec.slug in SEGURIDAD_HECHA else "
            "_sol_campamento(az_base - 0.2))") in " ".join(codigo.split())


def test_solo_el_refuerzo_y_los_dos_de_cerca_se_abren_desde_otro_lado():
    """El refuerzo de cabo (Gabriel, 23 dic: «Sí, del otro lado») y los dos que van de cerca. Los demás se abren como siempre, y
    el sol de estos se queda donde estaba: en la primera cámara de la apertura de siempre."""
    from nudos.spec import cargar
    toma = lambda az: {"pos": 40.0 * K.direccion(1.2, az), "target": np.zeros(3), "fov": 30.0}     # noqa: E731
    assert set(MO.APERTURA_LADO) == {"refuerzo-de-cabo", *MO.SOLO_EL_NUDO}
    grados = lambda camaras: [math.degrees(K.angulos(c)[2]) for c in camaras]     # noqa: E731
    for reel, medio in ((False, 13.0), (True, 4.0)):
        siempre, sol = MO._apertura(cargar("pescador"), toma, -0.7, 0.3, 900, 30.0, 16 / 9, FPS, reel)
        g = grados(siempre)
        assert sol is None and min(g) == pytest.approx(math.degrees(-0.7), abs=1) and max(g) == pytest.approx(math.degrees(-0.4), abs=1)
        otras, sol = MO._apertura(cargar("refuerzo-de-cabo"), toma, -0.7, 0.3, 900, 30.0, 16 / 9, FPS, reel)
        assert np.array_equal(sol["pos"], siempre[0]["pos"]) and max(abs(x - medio) for x in grados(otras)) < math.degrees(0.05) + 0.5


def test_solo_el_puno_y_la_mariposa_encuadran_el_nudo_sin_el_firme():
    """La apertura y el cierre (25 dic; Gabriel, 23 dic: «Más cerca»). En los demás, lo que se encuadra y su centro son los mismos
    de antes, y el cierre se busca como siempre."""
    from types import SimpleNamespace

    from nudos import SPECS
    t = np.linspace(0, 2 * math.pi, 40)
    # Un firme de 100 d, una vuelta que lo cruza y una punta de 8 d.
    X = np.vstack([np.column_stack([np.linspace(100, 0, 201), np.zeros(201), np.full(201, 0.5)]),
                   np.column_stack([-3 * np.sin(t), 3 * np.cos(t) - 3, np.full(40, 1.0)]),
                   np.column_stack([np.full(17, 2.0), np.linspace(-4, 4, 17), np.full(17, 1.5)])])
    h = float(np.linalg.norm(np.diff(X, axis=0), axis=1).mean())
    nudo, centro = X[5:], np.array([1.0, 2.0, 0.8])
    assert MO.SOLO_EL_NUDO == {"puno-de-mono", "mariposa-alpina"} == set(MO.CIERRE_LADO)
    assert set(MO.SEGURIDAD_LADO) == {"mariposa-alpina"}
    for slug in [p.stem for p in SPECS.glob("*.yaml")]:
        solo, c = MO._solo_el_nudo(SimpleNamespace(slug=slug), X, h, nudo, centro)
        if slug not in MO.SOLO_EL_NUDO:
            assert solo is nudo and c is centro, slug
        else:
            assert np.array_equal(solo[-1], X[-1]) and len(solo) < 0.5 * len(X) and np.ptp(solo[:, 0]) < 12
            assert np.allclose(c, (solo.min(axis=0) + solo.max(axis=0)) / 2)


def _amarre_con_sus_palos():
    """El amarre cuadrado terminado, como queda en el video (la cuerda, de −5,8 a 10,3 y de −13,5 a 6,3), y las puntas de
    sus dos palos, de 40 d: el de abajo a lo largo de y, y el de arriba a lo largo de x."""
    t = np.linspace(0, 2 * math.pi, 24)
    # Por encima, las vueltas van de lado a lado del palo de arriba; por debajo, del de abajo; y en medio, los ahorcados.
    cuerda = np.vstack([np.column_stack([rx * np.cos(t), ry * np.sin(t), z + 0 * t])
                        for z, rx, ry in ((0.5, 1.5, 5.5), (6.0, 5.8, 5.8), (11.5, 5.5, 1.5))]
                       + [[[-5.8, 1.0, 5.6], [10.3, -1.8, 6.1], [10.3, -13.5, 1.5], [1.7, 6.3, 8.4]]])
    palos = np.array([(2.5 * math.cos(a), y, 3.5 + 2.5 * math.sin(a)) for a in t for y in (-20, 20)]
                     + [(x, 2.5 * math.cos(a), 8.5 + 2.5 * math.sin(a)) for a in t for x in (-20, 20)])
    return cuerda, palos


def test_en_el_cierre_del_reel_el_amarre_va_al_sol_entre_la_direccion_y_el_subtitulo():
    """Gabriel, 30 nov: «Sí, corrígelo». La dirección del visor llega al 51,4 % del alto (con el nombre en dos
    renglones) y los subtítulos empiezan en el 65,1 %: el amarre, con sus palos, cabe entero entre los dos (1 dic).
    Cuando empieza el subtítulo, 1,4 s después del corte, ya se alejó un 5 %."""
    from nudos.spec import cargar
    spec, (cuerda, palos) = cargar("amarre-cuadrado"), _amarre_con_sus_palos()
    toma = _toma_vertical(cuerda)
    az_base = math.radians(-84.0)                  # el del amarre cuadrado
    sol = MO._sol(spec, az_base - 0.2)
    c = MO._toma_cierre_vertical(spec, toma, az_base - 0.2, cuerda, sol)
    assert _de_lado(c, sol) < 48.3
    x = np.array([MO._proyectar(c, p, (1080, 1920)) for p in np.vstack([cuerda, palos])]) / [1080, 1920]
    assert x[:, 1].min() > 0.516 and x[:, 1].max() < 0.653 and x[:, 0].min() > 0.05 and x[:, 0].max() < 0.95
    # Con la de siempre, la dirección le tapaba la parte de arriba, y quedaba a contraluz.
    antes = MO._toma_cierre_vertical(spec, toma, az_base - 0.2, cuerda)
    y = np.array([MO._proyectar(antes, p, (1080, 1920)) for p in np.vstack([cuerda, palos])])[:, 1] / 1920
    assert y.min() < 0.50
    # Es la más cercana de las que tienen el sol casi de frente y los palos debajo de la dirección.
    azs = [az_base - 0.2 + k * math.pi / 8 for k in range(16)]
    al_sol = [toma(az, MO.AREA_CIERRE_CRUZ) for az in azs if abs(math.degrees(math.remainder(sol - az, 2 * math.pi))) < 48.25]
    fuera = [q for q in al_sol if min(MO._proyectar(q, p, (1, 1))[1] for p in palos) <= 0.516]
    assert 0 < len(fuera) < len(al_sol) and all(not MO._palos_bajo_la_direccion(spec, q) for q in fuera)
    assert K.angulos(c)[0] == pytest.approx(min(K.angulos(q)[0] for q in al_sol if MO._palos_bajo_la_direccion(spec, q)))


@pytest.mark.parametrize("slug", AMARRES)
def test_el_cierre_de_los_palos_juntos_no_cambia_con_el_de_los_cruzados(slug):
    from nudos.spec import cargar
    areas, toma = [], _toma_vertical(_amarre_con_sus_palos()[0])
    MO._toma_cierre_vertical(cargar(slug), lambda az, area: areas.append(area) or toma(az, area), 0.3, None, 0.4)
    assert set(areas) == {MO.AREA_CIERRE_AMARRE if slug in ("amarre-redondo", "amarre-tripode") else MO.AREA_CIERRE_CRUZ}


def test_el_cierre_del_reel_de_la_eslinga_no_cambia_con_el_del_amarre():
    from nudos.spec import cargar
    spec, nudo = cargar("eslinga-de-andamio"), _eslinga_en_su_tabla()
    toma = _toma_vertical(nudo)
    assert MO._sol(spec, 0.4) is None
    for az0 in (-1.1, 1.6):
        assert np.array_equal(MO._toma_cierre_vertical(spec, toma, az0, nudo, MO._sol(spec, az0))["pos"],
                              MO._toma_cierre_vertical(spec, toma, az0, nudo)["pos"])


@pytest.mark.parametrize("slug", AMARRES)
def test_la_tarjeta_correcto_del_amarre_flojo_dice_que_hacer(slug):
    from nudos.spec import cargar
    spec = cargar(slug)
    assert MO._correcto(spec) == "Mantén la cuerda tensa" and spec.pasos[spec.error.paso - 1].titulo != MO._correcto(spec)


@pytest.mark.parametrize("slug", LOS_DEMAS)
def test_la_tarjeta_correcto_de_los_demas_es_el_titulo_de_su_paso(slug):
    from nudos.spec import cargar
    spec = cargar(slug)
    if spec.error is not None and spec.error.paso:
        assert MO._correcto(spec) == spec.pasos[spec.error.paso - 1].titulo


def test_toda_tarjeta_correcto_del_error_pasa_por_ahi():
    import inspect
    codigo = inspect.getsource(MO)
    assert codigo.count('"titulo": _correcto(spec)}') == 4 and "spec.pasos[spec.error.paso - 1].titulo}" not in codigo


# --------------------------------------------------------------------------
# Las cámaras que no se eligen solas y la ✓ de las vueltas (Gabriel, 1 dic)
# --------------------------------------------------------------------------
def _todas() -> list[str]:
    from nudos import SPECS
    return sorted(p.stem for p in SPECS.glob("*.yaml"))


def test_solo_el_amarre_cuadrado_y_la_cabeza_de_turco_llevan_tomas_elegidas():
    from nudos.spec import cargar
    assert {s: MO._elegidas(cargar(s)) for s in _todas() if MO._elegidas(cargar(s))} == {
        "amarre-cuadrado": {4: {"sin_giro": True}, 5: {"llega": (-135, 64), "desde": 0.5}},
        "cabeza-de-turco": {6: {"llega": (0, pytest.approx(55)), "hasta": 0.65}}}
    pasos = cargar("amarre-cuadrado").pasos
    assert [pasos[n - 1].titulo for n in (4, 5)] == ["Da el primer ahorcado", "Completa los tres ahorcados"]


# El giro que menos tapa la cuerda en cada paso, en el amarre cuadrado (en grados, desde la vista 3d).
_MENOS_TAPA = {2: -90, 3: -90, 4: -30, 5: -90, 6: -150, 7: -150}


@pytest.fixture
def tomas_amarre(monkeypatch):
    """`video.tomas` con el amarre cuadrado y una cuerda de mentira: en cada paso, el giro de _MENOS_TAPA es el que menos tapa."""
    from types import SimpleNamespace

    from nudos import animar, prueba_atar
    from nudos import video as V
    from nudos.spec import cargar
    t = np.linspace(0, 2 * math.pi, 80)
    P = {n: SimpleNamespace(n=n, resaltado=None, visible=None,
                            puntos=np.column_stack([6 * np.cos(t), 6 * np.sin(t), 4 + n + 3 * np.sin(3 * t)])) for n in range(1, 8)}
    monkeypatch.setattr(animar, "poses_atado", lambda m: list(P.values()))
    monkeypatch.setattr(animar, "de_plantilla", lambda spec, n: (n, None))
    monkeypatch.setattr(prueba_atar, "_tapado", lambda c, nueva, n: abs(math.remainder(
        K.angulos(c)[2] - V.AZ - math.radians(_MENOS_TAPA[n]), 2 * math.pi)))
    modelo = SimpleNamespace(spec=cargar("amarre-cuadrado"), pasos=[SimpleNamespace(h=0.2)])
    sim = [V.Cuadro(P[n].puntos, n, "recta", None) for n in range(2, 8) for _ in range(12)]
    return (lambda formato, elegidas: V.tomas(modelo, sim, formato, continuo=MO.GIRO_ENTRE_PASOS, elegidas=elegidas)[0]), modelo


def _mira(c):
    """El giro desde la vista 3d y el ángulo desde la vertical de una cámara, en grados."""
    from nudos.video import AZ
    _, polar, az = K.angulos(c)
    return round(math.degrees(math.remainder(az - AZ, 2 * math.pi))), round(math.degrees(polar))


@pytest.mark.parametrize("formato", ["previa", "previa-vertical", "horizontal", "vertical"])
def test_la_camara_no_gira_en_el_paso_4_y_baja_al_final_del_5(tomas_amarre, formato):
    tomas, modelo = tomas_amarre
    solas, ts = tomas(formato, None), tomas(formato, MO._elegidas(modelo.spec))
    assert [_mira(solas[n][0]) for n in (3, 4, 5, 6)] == [(-94, 39), (-34, 39), (-94, 39), (-154, 39)]
    # El 4, con el ángulo del 3 y del 5: entre ellos la cámara no da la vuelta y regresa.
    assert [_mira(c) for n in (3, 4) for c in ts[n]] == [(-94, 39), (-86, 39)] * 2
    # El 5 empieza igual y termina bajo, y el 6 sale de ahí: entre los dos no se mueve.
    assert [_mira(c) for c in ts[5]] == [(-94, 39), (-135, 64)]
    assert ts[6][0] is ts[5][1] and np.array_equal(ts[6][1]["pos"], solas[6][1]["pos"])
    # Todo lo demás, como se elige solo.
    for n in (2, 3, 7):
        assert all(np.array_equal(a["pos"], b["pos"]) and np.array_equal(a["target"], b["target"]) for a, b in zip(ts[n], solas[n]))


def _metas_de_un_paso(slug):
    """El ángulo desde la vertical de las metas de un paso 5 que se mueve de 1 a 11 s, y sus dos tomas."""
    from types import SimpleNamespace

    from nudos import video as V
    from nudos.spec import cargar
    t = np.linspace(0, 2 * math.pi, 80)
    X = np.column_stack([6 * np.cos(t), 6 * np.sin(t), 4 + np.sin(3 * t)])
    P = {n: SimpleNamespace(n=n, resaltado=None, visible=None, puntos=X) for n in (4, 5)}
    ts = {5: (V.toma(X, 0.68, -1.6, 16 / 9), V.toma(X, 1.1, -2.6, 16 / 9))}
    paso = MO._Paso(5, 0.0, 10.0, 13.0, cuadros=[(X, None, "recta", None, False)] * 101, m0=1.0, m1=11.0, s=6.0)
    lista = [V.Cuadro(X, 5, "recta", None) for _ in range(390)]
    m = MO.metas_pasos(SimpleNamespace(spec=cargar(slug)), [paso], P, ts, lista, 30, 0.0, 0.2)
    return m.polar, ts[5]


def test_la_camara_baja_en_la_segunda_mitad_del_paso():
    polar, tomas_ = _metas_de_un_paso("amarre-cuadrado")
    sin_elegir, _ = _metas_de_un_paso("amarre-diagonal")
    a, b = (K.angulos(c)[1] for c in tomas_)
    # Hasta la mitad del movimiento (a los 6 s), como al empezar; al terminar ya está abajo, y ahí se queda.
    assert np.allclose(polar[:180], a) and a < polar[225] < polar[290] < b
    assert polar[329] == pytest.approx(b, abs=0.01) and np.allclose(polar[331:], b)
    # Sin nada elegido, va bajando en todo el paso.
    assert sin_elegir[120] > a + 0.05 and np.allclose(sin_elegir[331:], b)


def test_solo_las_vueltas_del_amarre_cuadrado_llevan_la_marca_por_encima():
    from nudos.spec import cargar
    assert [(s, r.mira) for s in _todas() for r in cargar(s).video.verificacion if MO._marca_arriba(cargar(s), r.mira)] == [
        ("amarre-cuadrado", "vueltas")]


@pytest.mark.parametrize("slug,punto,espera", [("simple", 1.0, True), ("simple", 29.0, False), ("as-de-guia", 1.0, False)])
def test_la_primera_marca_espera_a_que_se_vaya_la_tarjeta_del_capitulo(slug, punto, espera, monkeypatch):
    """25 dic: la primera ✓ salía hasta 1,4 s encima del letrero verde. Espera solo si caería ahí, y no en los que Gabriel ya
    aprobó. Los cuadros son los mismos: cambia la tarjeta."""
    from types import SimpleNamespace

    from nudos import video as V
    from nudos.spec import cargar
    h = 0.1
    X = np.column_stack([np.arange(301) * h - 15.0, np.zeros(301), np.full(301, 0.5)])      # de un lado al otro del cuadro
    cam = V.toma(X, 0.42, 0.0, 16 / 9)

    def revisar(despues):
        monkeypatch.setattr(MO, "CAPITULO", despues)
        r = {"revisa": SimpleNamespace(mira=None), "voz": 0.8, "fin": 3.0, "volteo": None, "lado": "delante",
             "region": (0.0, 30.0), "punto": punto, "tarjeta": {"desde": 0.55, "hasta": 3.9}}
        lista, _ = MO._cuadros_revision(SimpleNamespace(spec=cargar(slug)), [r], X, None, X, h, {"a": 0, "b": 150}, 30,
                                        cam, 16 / 9, (0.03, 0.03, 0.97, 0.97), 30.0, 7, 1920, 1080, [])
        return lista, r["tarjeta"]

    lista, d = revisar(1.9)
    antes, d0 = revisar(0.0)
    assert d0["desde"] == 0.55 and MO._sobre_el_letrero(d0["x"], d0["y"], 1920) == (punto < 15)
    assert d["desde"] == (1.9 if espera else 0.55) and d["hasta"] == 3.9
    assert (d["x"], d["y"]) == tuple(d["ruta"][0][1:]) and abs(d["ruta"][0][0] - d["desde"]) < 0.05
    assert all(np.array_equal(c.foco, a.foco) and np.array_equal(c.camara["pos"], a.camara["pos"]) for c, a in zip(lista, antes))
    # El punto es el que se le pide, no el medio del tramo.
    assert np.allclose(lista[60].foco, X[int(round(punto / h))] + [0, 0, 0.5])


@pytest.mark.parametrize("mira", ["vueltas", "ahorcados"])
def test_la_marca_de_las_vueltas_va_en_la_ultima_por_encima_del_palo(mira):
    from types import SimpleNamespace

    from nudos import video as V
    from nudos.spec import cargar
    # Tres vueltas alrededor de un palo a lo largo de x, cada una más lejos; la cuerda empieza y termina por debajo.
    f = np.linspace(-math.pi, 5 * math.pi, 600)
    X = np.column_stack([-3.0 - f / (2 * math.pi), 3 * np.sin(f), 8.5 + 3 * np.cos(f)])
    h = 0.1
    r = {"revisa": SimpleNamespace(mira=mira), "voz": 1.0, "fin": 2.0, "volteo": None, "lado": "delante",
         "region": (0.0, 599 * h), "tarjeta": {"desde": 0.75, "hasta": 2.9}}
    cam = V.toma(X, 0.68, -0.3, 16 / 9)
    lista, _ = MO._cuadros_revision(SimpleNamespace(spec=cargar("amarre-cuadrado")), [r], X, None, X, h, {"a": 0, "b": 90}, 30,
                                    cam, 16 / 9, V.FORMATOS["previa"]["area"], 30.0, 7, 1920, 1080, [])
    i = int(np.argmin(np.linalg.norm(X - [-5.0, 0.0, 11.5], axis=1)))      # la de arriba de la tercera
    p = X[{"vueltas": i, "ahorcados": 300}[mira]] + [0, 0, 0.5]
    for t, x, y in r["tarjeta"]["ruta"]:
        c = lista[round(t * 30)]
        assert (x, y) == pytest.approx(MO._proyectar(c.camara, p, (1920, 1080)), abs=12.0)
        assert np.linalg.norm(c.foco - p) < 0.15
    # En una sola pasada, la de en medio de lo de arriba.
    assert MO._ultima_por_encima(np.array([0.0, 1.0, 2.0, 2.1, 2.0, 1.0])) == 3


# --------------------------------------------------------------------------
# El error con imagen (T22b, segunda parte)
# --------------------------------------------------------------------------
_VOZ_ERROR = ("El error más común está en el segundo paso: la gaza al revés. Con la gaza al revés, el "
              "nudo no traba, y al tirar del firme se deshace. Si te pasa, deshaz la gaza y vuelve a formarla.")


def _locucion(texto: str):
    """Una locución de verdad (`voz.Locucion`), con un audio que marca cada palabra con su número."""
    from nudos.voz import SR, Locucion, Palabra
    ps, x = [], 0.3
    for w in texto.split():
        ps.append(Palabra(w, w, round(x, 4), round(x + 0.25, 4)))
        x += 0.25 + (0.6 if w.endswith(".") else 0.08)
    audio = np.zeros(int((x + 0.3) * SR), np.float32)
    for k, p in enumerate(ps, 1):
        audio[int(p.inicio * SR):int(p.fin * SR)] = k
    return Locucion(texto, audio, ps, "alineados", "h")


def test_la_voz_se_parte_en_frases_en_medio_de_sus_silencios():
    from nudos.voz import SR
    L = _locucion(_VOZ_ERROR)
    fs = MO.frases(L)
    assert [f.texto.split()[-1] for f in fs] == ["revés.", "deshace.", "formarla."]
    assert sum(len(f.audio) for f in fs) == len(L.audio)
    assert [p.texto for f in fs for p in f.palabras] == [p.texto for p in L.palabras]
    # Cada palabra sigue sonando donde dice su tiempo, ahora desde el comienzo de su frase.
    k = 0
    for f in fs:
        for p in f.palabras:
            k += 1
            assert f.audio[int((p.inicio + p.fin) / 2 * SR)] == k
    # Una frase sola queda tal cual, y una voz estimada (sin audio) también se parte.
    assert MO.frases(_locucion("Una sola frase."))[0].texto == "Una sola frase."
    est = MO.frases(MO.Estimada(L.texto, L.segundos, L.palabras))
    assert [round(f.segundos, 3) for f in est] == [round(len(f.audio) / SR, 3) for f in fs]


@dataclass
class _Error:
    paso: int = 2
    titulo: str = "La gaza al revés"
    variante: str | None = None
    encuadre: object = None
    otros: tuple = ()


@dataclass
class _SpecError:
    pasos: tuple
    error: _Error = field(default_factory=_Error)
    encuadre: object = None
    slug: str = "nudo-de-prueba"


@dataclass
class _Errores:
    error: list
    terminar: list
    mal: list
    bien: list
    resaltado: tuple = (0.0, 1.0)
    utileria: list = field(default_factory=list)
    solido: object = None


def _piezas(N=5, error=4.2, terminar=100.0, mal=6.0, bien=3.3, correcto=5.0):
    lista = lambda s, v: [np.full((N, 3), v) for _ in range(int(round(s * FPS)) + 1)]
    err = _Errores(lista(error, 1.0), lista(terminar, 2.0), lista(mal, 3.0), lista(bien, 4.0))
    tramos = [_Tramo(2, lista(correcto, 5.0))]
    return _SpecError(tuple(_Paso(n) for n in range(1, 4))), err, tramos


def test_el_error_va_al_tiempo_de_sus_tres_frases():
    spec, err, tramos = _piezas()
    L = _locucion(_VOZ_ERROR)
    hz = MO._horario_errores(spec, err, tramos, L, 100.0)
    (t1, f1), (t2, f2), (t3, f3) = hz["frases"]
    # El error se ata con la primera frase, y la cámara rápida empieza cuando ella termina.
    assert hz["tA"] < t1 + MO._fin_palabras(f1) and hz["dA"] == pytest.approx(4.2)
    assert hz["tB"] >= max(hz["tA"] + hz["dA"], t1 + MO._fin_palabras(f1))
    # Lo que sigue a la última coma de la segunda («y al tirar del firme se deshace») cae con el uso.
    assert t2 + MO._ultima_clausula(f2) == pytest.approx(hz["tC"])
    assert hz["dB"] >= MO.TERMINAR_RAPIDO - 1e-9
    # La tercera va después del corte, con la vuelta atrás y el paso correcto; ninguna se pisa.
    corte = dict(hz["planos"])["correcto"]
    assert corte >= hz["tC"] + 6.0 / MO.VEL_FALLA and t3 > corte
    assert t2 >= t1 + MO._fin_palabras(f1) and t3 >= t2 + MO._fin_palabras(f2)
    assert hz["tE"] == pytest.approx(hz["tD0"] + 4.2 / MO.VEL_VUELTA)
    assert MO.VEL_CORRECTO[0] <= hz["sE"] <= MO.VEL_CORRECTO[1]
    # La ✗ se va antes del corte y la ✓ llega al terminar el paso correcto y dura hasta el final.
    x, ok = hz["tarjetas"]
    assert not x.get("si") and x["hasta"] < corte
    assert ok["si"] and ok["desde"] == pytest.approx(hz["tE"] + hz["dE"] - 0.2, abs=1e-3)
    assert ok["hasta"] < hz["fin"] and dict(hz["planos"])["bien"] >= hz["tE"] + hz["dE"]
    assert [c for c, _ in hz["planos"]] == ["error", "mal", "correcto", "bien"]


def test_la_camara_rapida_frena_en_las_puntas_y_no_retrocede():
    xs = np.linspace(0.0, 1.0, 401)
    g = np.array([MO._rapida(x) for x in xs])
    assert g[0] == 0.0 and g[-1] == pytest.approx(1.0)
    d = np.diff(g) / np.diff(xs)
    assert np.all(d > 0)
    assert d[0] == pytest.approx(1 - MO.LENTO_PUNTAS, abs=0.01) and d.max() == pytest.approx(1 + MO.LENTO_PUNTAS, abs=0.01)


def test_entre_dos_cuadros_de_una_pieza_la_cuerda_va_en_linea_recta():
    frames = [np.zeros((3, 3)), np.ones((3, 3)), np.full((3, 3), 3.0)]
    assert MO._en(frames, 0.5)[0, 0] == pytest.approx(0.5)
    assert MO._en(frames, 1.5)[0, 0] == pytest.approx(2.0)
    assert MO._en(frames, -2.0)[0, 0] == 0.0 and MO._en(frames, 9.0)[0, 0] == 3.0


def test_la_clausula_despues_de_una_coma():
    L = _locucion("La gaza rodea el árbol, y aunque el viento tire del cabo, no se cierra.")
    ps = L.palabras
    assert MO._clausula(L, 1) == ps[5].inicio and MO._clausula(L, 2) == ps[12].inicio
    assert MO._clausula(L, 3) == ps[0].inicio


# --------------------------------------------------------------------------
# Los números de las vueltas de la eslinga (Gabriel, 2 dic)
# --------------------------------------------------------------------------
def _tres_pasadas(corre: float = 0.0):
    """Tres vueltas a una tabla de 12 de ancho (y de -6 a 6) y 4 de alto, a lo largo de y, como las de la eslinga: en x = -11
    (corrida `corre`), -8 y -5. Cada una sube, pasa por arriba (z = 4,5) y baja. El firme llega por delante a la 1 y el chicote sale por detrás de
    la 3, justo donde iría su número si no mirara la cuerda. Da la cuerda y, de cada vuelta, sus nodos de arriba."""
    pts, arriba = [np.column_stack([np.full(40, -11.0 + corre), np.linspace(-26.0, -6.6, 40), np.full(40, 0.5)])], {}
    for k, x in enumerate((-11.0 + corre, -8.0, -5.0), 1):
        sube = np.column_stack([np.full(20, x), np.full(20, -6.5), np.linspace(0.5, 4.5, 20)])
        top = np.column_stack([np.full(60, x), np.linspace(-6.0, 6.0, 60), np.full(60, 4.5)])
        baja = np.column_stack([np.full(20, x), np.full(20, 6.5), np.linspace(4.5, 0.5, 20)])
        i0 = sum(len(q) for q in pts) + 20
        pts += [sube, top, baja]
        arriba[str(k)] = (i0, i0 + 59)
    pts.append(np.column_stack([np.full(40, -5.0), np.linspace(6.6, 26.0, 40), np.linspace(0.6, 6.0, 40)]))
    return np.vstack(pts), arriba


def _dicho_con(clave, t, palabras):
    from types import SimpleNamespace
    voz = SimpleNamespace(palabras=[SimpleNamespace(texto=w, inicio=0.2 * i, fin=0.2 * i + 0.18) for i, w in enumerate(palabras)], segundos=0.2 * len(palabras))
    return MO.Dicho(t, clave, "pasos", voz)


def _numeros_de_prueba(monkeypatch, palabras, slug="eslinga-de-andamio", lejos=False, corre_tramo=0):
    """Los números de las tres vueltas: con la cámara cerca, como el paso a paso, o `lejos`, con la cuerda entera. Con
    `corre_tramo`, en el paso 2 el tramo de la 1 son esos nodos más allá (como de vuelta-1 a vuelta-1b)."""
    from types import SimpleNamespace

    from nudos import video as V
    h = 0.1
    X0, arriba = _tres_pasadas()
    k_de = {"vuelta-1": "1", "vuelta-1b": "1", "arriba-2": "2", "seno-mesa": "2", "anillo": "2", "vuelta-3": "3", "vuelta-3d": "3"}
    monkeypatch.setattr(MO, "_region_en_paso", lambda modelo, P, n, nombre: tuple(
        (x + (corre_tramo if nombre == "vuelta-1b" else 0)) * h for x in arriba[k_de[nombre]]))
    cam = V.toma(X0 if lejos else np.vstack([X0[i0:i1 + 1] for i0, i1 in arriba.values()]), 0.75, 0.35, 16 / 9)
    lista = []
    for j in range(150):
        # El paso 1, quieto; el 2 corre la vuelta 1 hacia la 2 (de 0 a 1,5) y se queda; el 3, quieto.
        n = 1 if j < 40 else 2 if j < 100 else 3
        corre = 0.0 if j < 50 else min(1.5, 1.5 * (j - 50) / 30)
        lista.append(V.Cuadro(_tres_pasadas(corre)[0], n, "pasar", None, camara=cam))
    modelo = SimpleNamespace(spec=SimpleNamespace(slug=slug), pasos=[SimpleNamespace(h=h)])
    a, fps = 300, 30
    dichos = [_dicho_con("paso-1", a / fps + 0.2, palabras)]
    return MO._numeros(modelo, {}, lista, a, fps, (1920, 1080), dichos), lista, a, fps


def test_los_numeros_salen_cuando_la_voz_los_nombra_y_siguen_hasta_el_final():
    """«...pase tres veces por arriba: la uno, la dos y la tres»: el «tres» de antes no cuenta."""
    import pytest as _pt
    mp = _pt.MonkeyPatch()
    try:
        palabras = ["Da", "vueltas", "hasta", "que", "pase", "tres", "veces", "por", "arriba:", "la", "uno,", "la", "dos", "y", "la", "tres,"]
        t, lista, a, fps = _numeros_de_prueba(mp, palabras)
    finally:
        mp.undo()
    assert [d["numero"] for d in t] == ["1", "2", "3"] and all(d["tipo"] == "vuelta" for d in t)
    voz = a / fps + 0.2
    assert [d["desde"] for d in t] == [round(voz + 0.2 * i, 3) for i in (10, 12, 15)]
    fin = (a + len(lista) - 1) / fps
    assert all(d["hasta"] == pytest.approx(fin, abs=1e-3) and d["ruta"][-1][0] == pytest.approx(fin, abs=1e-3) for d in t)
    # Cada uno empieza un poco antes de salir (para el promedio) y no antes.
    assert all(d["ruta"][0][0] >= d["desde"] - MO.SUAVE_NUMERO - 1e-6 for d in t)


def test_sin_la_voz_salen_uno_tras_otro_al_empezar_el_paso_a_paso(monkeypatch):
    """En el reel, la voz del paso es su título: «Da dos vueltas y media». Ese «dos» no es la vuelta 2."""
    t, lista, a, fps = _numeros_de_prueba(monkeypatch, ["Da", "dos", "vueltas", "y", "media."])
    assert [d["desde"] for d in t] == [round(a / fps + MO.NUMERO_TRAS + 0.3 * i, 3) for i in range(3)]


def test_solo_la_eslinga_de_andamio_lleva_numeros(monkeypatch):
    from nudos.spec import cargar
    assert set(MO.NUMEROS) == {"eslinga-de-andamio"}
    assert _numeros_de_prueba(monkeypatch, ["la", "uno"], slug="as-de-guia")[0] == []
    # Los segmentos de cada paso existen en la eslinga: si alguno cambia de nombre, se nota.
    spec = cargar("eslinga-de-andamio")
    for n, m in MO.NUMEROS["eslinga-de-andamio"].items():
        assert set(m.values()) <= {u for u, _ in MO._partes_del_trazado(spec.slug, n)}, (n, m)


@pytest.mark.parametrize("lejos", [False, True])
def test_los_numeros_no_tapan_la_cuerda_ni_se_tapan_entre_ellos_y_siguen_a_su_vuelta(monkeypatch, lejos):
    """De cerca, cada uno, junto a su vuelta; de lejos, donde las vueltas quedan casi a un círculo de distancia, al menos sin tapar
    la cuerda ni a los otros."""
    t, lista, a, fps = _numeros_de_prueba(monkeypatch, ["la", "uno", "la", "dos", "la", "tres"], lejos=lejos)
    por_t = {d["numero"]: {round(r[0], 4): (r[1], r[2]) for r in d["ruta"]} for d in t}
    vistos = 0
    for j, c in enumerate(lista):
        tau = round((a + j) / fps, 4)
        centros = {k: np.array(v[tau]) for k, v in por_t.items() if tau in v and tau >= next(d["desde"] for d in t if d["numero"] == k)}
        if len(centros) < 3:
            continue
        vistos += 1
        uv, px = MO._en_el_cuadro(c.camara, np.asarray(c.X, float), (1920, 1080))
        _, arriba = _tres_pasadas(0.0)
        for k, p in centros.items():
            # Ni encima de la cuerda (con su grosor) …
            assert (np.linalg.norm(uv - p, axis=1) - 0.5 * px).min() > MO.RADIO_NUMERO - 1.0, (j, k)
            # … y más cerca de su vuelta que de las otras.
            d = {q: np.linalg.norm(uv[i0:i1 + 1] - p, axis=1).min() for q, (i0, i1) in arriba.items()}
            assert lejos or min(d, key=d.get) == k, (j, k, d)
        for k1 in centros:
            for k2 in centros:
                if k1 < k2:
                    assert np.linalg.norm(centros[k1] - centros[k2]) >= 2 * MO.RADIO_NUMERO - 1.0, (j, k1, k2)
    assert vistos > 60
    if lejos:
        return
    # El 1 sigue a su vuelta, que el paso 2 corre: se mueve en el cuadro; el 3, cuya vuelta no se mueve, casi no.
    r1, r3 = (np.array([[x, y] for _, x, y in d["ruta"]]) for d in (t[0], t[2]))
    assert np.ptp(r1[:, 0]) > 10 and np.ptp(r3[:, 0]) < np.ptp(r1[:, 0]) / 2


def test_entre_un_paso_y_otro_el_numero_pasa_de_un_tramo_al_otro_con_el_movimiento(monkeypatch):
    """De vuelta-1 a vuelta-1b el tramo de la 1 cambia: el número no salta al empezar el paso, se corre mientras la cuerda se mueve."""
    t, lista, a, fps = _numeros_de_prueba(monkeypatch, ["la", "uno", "la", "dos", "la", "tres"], corre_tramo=-20)
    r1 = np.array([[x, y] for _, x, y in t[0]["ruta"]])
    pasos = np.linalg.norm(np.diff(r1, axis=0), axis=1)
    assert np.linalg.norm(r1[-1] - r1[0]) > 30 and pasos.max() < np.linalg.norm(r1[-1] - r1[0]) / 15



def test_la_tarjeta_del_cierre_del_reel_lleva_el_llamado_menos_en_los_pilotos():
    """Gabriel, 4 dic: «¿QUEDÓ BIEN? / Video completo ↓» va en la tarjeta del cierre del reel de los 33, desde donde empieza
    la escena hasta el final. La de los pilotos queda como era, clave por clave."""
    import inspect

    from nudos import guion as G
    from nudos import tarjetas as T
    from nudos.spec import cargar
    assert inspect.getsource(MO.montar_reel).count("_tarjeta_cierre_reel(spec, rl[\"cierre\"], t0, golpe, t)") == 1
    for slug, llamado in (("ocho", G.LLAMADO["pantalla"]), ("amarre-redondo", G.LLAMADO_AMARRE["pantalla"]),
                          ("as-de-guia", None)):
        spec = cargar(slug)
        d = MO._tarjeta_cierre_reel(spec, G.reel(spec)[-1], 40.0, 40.3, 46.81234)
        antes = {"tipo": "cierre", "desde": 40.0, "golpe": 40.3, "final": 41.9, "hasta": 46.812, "nombre": spec.nombre,
                 "url": f"gaboelc.github.io/nudos-431/{slug}/", "grupo": T.GRUPO}
        assert list(d.items()) == list(antes.items()) + ([("llamado", llamado)] if llamado else []), slug


def test_el_video_y_el_reel_ponen_los_numeros_y_la_tarjeta_los_dibuja():
    import inspect
    import re

    from nudos import RAIZ
    assert inspect.getsource(MO.montar).count("_numeros(") == 1 and inspect.getsource(MO.montar_reel).count("_numeros(") == 1
    js = (RAIZ / "render/tarjetas/tarjetas.js").read_text(encoding="utf-8")
    css = (RAIZ / "render/tarjetas/tarjetas.css").read_text(encoding="utf-8")
    assert "TIPOS.vuelta = {" in js and ".t-vuelta {" in css
    # La ruta da el centro del círculo.
    assert "el.style.left = `${(x - RADIO_NUMERO).toFixed(1)}px`;" in js and "el.style.top = `${(y - RADIO_NUMERO).toFixed(1)}px`;" in js
    # El mismo radio en los dos lados: montaje.py elige el lugar del círculo y tarjetas.js lo dibuja.
    assert float(re.search(r"const RADIO_NUMERO = ([\d.]+);", js).group(1)) == MO.RADIO_NUMERO
    assert re.search(r"\.t-vuelta \{ width: (\d+)px; height: (\d+)px;", css).groups() == (str(int(2 * MO.RADIO_NUMERO)),) * 2


# --------------------------------------------------------------------------
# El final del video (Gabriel, 2 dic, «La C»): la mesa, como en el as de guía
# --------------------------------------------------------------------------
def _cierre_de_prueba(X, fps=30, segundos=9.7, az0=-1.6):
    """Un cierre como el del video: desde una toma del nudo, abajo en el cuadro, la cámara gira y se aleja alrededor de
    él. Da sus cámaras."""
    from nudos.video import toma
    p = X.mean(axis=0)
    c0 = toma(MO._con_minimo(X, 6.0), MO.POLAR_APERTURA - 0.08, az0, 16 / 9, MO.AREA_CIERRE, 30.0)
    b, dd, po, az = MO._componentes(c0)
    n = int(segundos * fps)
    metas = K.Metas(np.tile(b, (n, 1)), np.full(n, dd), np.full(n, po), np.full(n, az), 30.0, 16 / 9)
    K.girar_alrededor(metas, p, MO.GIRO_CIERRE)
    K.retroceder(metas, p, MO.TASA_CIERRE, fps)
    return K.ruta(metas, fps).camaras()


def _sin_anfitrion():
    from types import SimpleNamespace
    return SimpleNamespace(anfitrion=None)


def _un_nudo_en_la_mesa():
    """Un nudo chico con sus dos puntas largas sobre la mesa, que llegan a −22 y a 18."""
    t = np.linspace(0, 2 * math.pi, 40)
    return np.vstack([np.column_stack([3 * np.cos(t), 2 * np.sin(t), 1.5 + 0.5 * np.sin(2 * t)]),
                      np.column_stack([np.linspace(-22, -3, 30), np.full(30, -1.0), np.full(30, 0.5)]),
                      np.column_stack([np.linspace(3, 18, 30), np.full(30, 1.5), np.full(30, 0.5)])])


@pytest.mark.parametrize("fps", [30, 60])
def test_el_final_deja_la_mesa_centrada_como_en_el_as_de_guia(fps):
    X = _un_nudo_en_la_mesa()
    cierre = _cierre_de_prueba(X, fps)
    mesa = MO._mesa_del_final(_sin_anfitrion(), X)
    n = int(MO.PANTALLA_FINAL * fps)
    cams = MO._camaras_del_final(cierre, mesa, X[:40], n, fps)     # lo más alto, el nudo: queda debajo de la dirección
    assert cams is not None and len(cams) == n
    assert MO._caja_en(cams[-1], X[:40])[1] > MO.FIN_NOMBRE_CIERRE
    # En el último cuadro, la mesa entera en AREA_FINAL: del tamaño que cabe y centrada en ella.
    x0, y0, x1, y1 = MO._caja_en(cams[-1], mesa)
    a0, b0, a1, b1 = MO.AREA_FINAL
    assert x0 > a0 - 0.005 and y0 > b0 - 0.005 and x1 < a1 + 0.005 and y1 < b1 + 0.005
    assert ((x0 + x1) / 2, (y0 + y1) / 2) == pytest.approx(((a0 + a1) / 2, (b0 + b1) / 2), abs=0.01)
    assert max((x1 - x0) / (a1 - a0), (y1 - y0) / (b1 - b0)) == pytest.approx(1.0, abs=0.02)
    # Llega en MUEVE_FINAL s; desde ahí se aleja parejo, TASA_FINAL por segundo, con el centro de la mesa quieto en el cuadro.
    p = np.array([*mesa[:, :2].mean(axis=0), 0.0])
    j0 = int(MO.MUEVE_FINAL * fps)
    d = [math.log(np.linalg.norm(np.asarray(c["pos"]) - p)) for c in cams[j0:]]
    assert np.diff(d) * fps == pytest.approx(np.full(len(d) - 1, MO.TASA_FINAL), abs=1e-6)
    donde = np.array([MO._proyectar(c, p, (1, 1)) for c in cams[j0:]])
    assert np.ptp(donde, axis=0).max() < 1e-6
    # Lo más alto no llega debajo de la dirección en ningún cuadro, tampoco al llegar, que es lo más cerca.
    assert min(MO._caja_en(c, X[:40])[1] for c in cams[j0:]) > MO.FIN_NOMBRE_CIERRE
    # Antes de llegar, sí se mueve hacia allá: a la mitad, la mesa todavía no está en su lugar.
    assert np.abs(MO._caja_en(cams[j0 // 2], mesa) - MO._caja_en(cams[j0], mesa)).max() > 0.05


@pytest.mark.parametrize("fps,az0", [(30, -1.6), (60, -1.6), (30, 3.1)])
def test_el_final_sale_con_la_velocidad_del_cierre_y_nunca_se_para(fps, az0):
    """Con az0 = 3,1, el cierre pasa por ±180° de acimut."""
    X = _un_nudo_en_la_mesa()
    cierre = _cierre_de_prueba(X, fps, az0=az0)
    cams = MO._camaras_del_final(cierre, MO._mesa_del_final(_sin_anfitrion(), X), X, int(MO.PANTALLA_FINAL * fps), fps)
    P = np.array([c["pos"] for c in cierre] + [c["pos"] for c in cams], float)
    v = np.diff(P, axis=0) * fps
    j = len(cierre) - 1                     # del último del cierre al primero del final
    assert np.linalg.norm(v[j] - v[j - 1]) < 0.02 * np.linalg.norm(v[j - 1])
    assert K.paradas(P, fps) == 0
    # Sin tirones: la aceleración no salta de un cuadro al otro, y lo más que acelera no pasa mucho de lo de un movimiento
    # suave de punta a punta en MUEVE_FINAL s (5,8 veces el camino entre el tiempo al cuadrado).
    a = np.linalg.norm(np.diff(v[j - 1:], axis=0), axis=1) * fps
    camino = np.linalg.norm(P[j + int(MO.MUEVE_FINAL * fps)] - P[j])
    assert a.max() < 10 * camino / MO.MUEVE_FINAL ** 2
    assert np.abs(np.diff(a)).max() < 0.1 * a.max()
    # Sigue girando para el mismo lado que el cierre y deja de girar al llegar: nunca se devuelve.
    az = np.unwrap([K.angulos(c)[2] for c in cierre + cams])
    assert (np.diff(az) > -1e-9).all() and az[-1] - az[len(cierre) - 1] > 0.01


def test_el_final_no_da_la_vuelta_si_el_cierre_termina_pasando_por_180_grados():
    """El acimut salta de π a −π entre los dos últimos cuadros del cierre: el final sigue girando lo mismo, sin dar la vuelta."""
    from nudos.video import toma
    X = _un_nudo_en_la_mesa()
    mesa = MO._mesa_del_final(_sin_anfitrion(), X)
    cierre = [toma(mesa, 1.0, math.pi + d, 16 / 9, (0.1, 0.4, 0.9, 0.9), 30.0) for d in (-0.001, 0.001)]
    assert K.angulos(cierre[0])[2] > 3.1 and K.angulos(cierre[1])[2] < -3.1
    cams = MO._camaras_del_final(cierre, mesa, X[:40], 300, 30)
    az = np.unwrap([K.angulos(c)[2] for c in cierre + cams])
    assert az[-1] - az[1] == pytest.approx(0.002 * 30 * MO.MUEVE_FINAL, rel=0.05)


def test_el_final_achica_la_mesa_si_lo_mas_alto_quedaria_debajo_de_la_direccion():
    """El amarre (Gabriel, 2 dic): el palo del fondo no se mete debajo de la dirección. Con la misma base y el mismo
    centro de lado a lado, lo más grande que lo deja justo debajo."""
    cuerda, palos = _amarre_con_sus_palos()
    X = np.vstack([cuerda, palos])
    c = _cierre_de_prueba(cuerda)[-1]
    _, _, po, az = MO._componentes(c)
    mesa = MO._mesa_del_final(_sin_anfitrion(), X)
    entera = MO._toma_final(po, az, c, mesa, mesa.mean(axis=0, keepdims=True))      # nada llega arriba: no se achica
    chica = MO._toma_final(po, az, c, mesa, X)
    e0, e1 = MO._caja_en(entera, mesa), MO._caja_en(chica, mesa)
    assert MO._caja_en(entera, X)[1] < MO.FIN_NOMBRE_CIERRE - 0.05      # sin achicarla, los palos llegarían arriba
    assert MO._caja_en(chica, X)[1] == pytest.approx(MO.FIN_NOMBRE_CIERRE, abs=0.003)
    assert e1[3] == pytest.approx(e0[3], abs=0.01) and (e1[0] + e1[2]) / 2 == pytest.approx((e0[0] + e0[2]) / 2, abs=0.01)
    assert e1[2] - e1[0] < 0.9 * (e0[2] - e0[0])
    # En el final, desde que llega la cámara, que es cuando está más cerca, hasta el último cuadro: en la primera muestra
    # (2 dic), medido solo en el último, el palo tocaba la dirección a los 6 s.
    cierre = _cierre_de_prueba(cuerda)
    cams = MO._camaras_del_final(cierre, mesa, X, 300, 30)
    arriba = [MO._caja_en(q, X)[1] for q in cams[int(MO.MUEVE_FINAL * 30) - 1:]]
    assert min(arriba) == pytest.approx(MO.FIN_NOMBRE_CIERRE, abs=0.003) and arriba[0] == min(arriba)


def test_el_final_que_ya_deja_la_mesa_asi_sigue_quieto():
    """El as de guía (Gabriel, 2 dic: «me gusta como está centrada la tabla y el nudo del as de guía»): su final quieto, que
    abre el render en la composición, ya la deja así, y se queda como está."""
    from nudos.video import toma
    X = _un_nudo_en_la_mesa()
    mesa = MO._mesa_del_final(_sin_anfitrion(), X)
    fps, n = 30, 300
    Z = math.exp(MO.TASA_FINAL * n / fps)
    _, _, po, az = MO._componentes(_cierre_de_prueba(X)[-1])
    # El último cuadro del cierre, quieto, que abierto Z veces deja la mesa en AREA_FINAL.
    ultima = MO._ancho(toma(mesa, po, az, 16 / 9, MO.AREA_FINAL, 30.0), 1 / Z)
    assert MO._camaras_del_final([ultima, ultima], mesa, X, n, fps) is None
    # Corrida un poco hacia arriba, ya no: se mueve.
    corrida = {**ultima, "target": np.asarray(ultima["target"]) + [0.0, 0.0, 6.0],
               "pos": np.asarray(ultima["pos"]) + [0.0, 0.0, 6.0]}
    assert MO._camaras_del_final([corrida, corrida], mesa, X, n, fps) is not None


def test_la_cruz_llega_hasta_las_puntas_de_sus_palos_y_los_demas_hasta_su_caja():
    from nudos.anfitrion import solido
    from nudos.spec import cargar
    s = cargar("amarre-cuadrado")
    P = MO._anfitrion_puntos(s)
    m, r = s.anfitrion.largo / 2, s.anfitrion.radio
    # Las puntas: x e y llegan a ±largo/2, pero nunca las dos a la vez (en las esquinas de la caja no hay palo).
    assert np.abs(P[:, 0]).max() == pytest.approx(m) and np.abs(P[:, 1]).max() == pytest.approx(m)
    assert (np.minimum(np.abs(P[:, 0]), np.abs(P[:, 1])) <= r + 1e-9).all()
    assert P[:, 2].max() == pytest.approx(solido(s.anfitrion).datos()["z_arriba"] + r)
    # La mesa del final cubre los palos enteros, con su margen, como la del video (`aspecto.escenario_video`): los del
    # diagonal, de 44 d, la sacan de su mínimo de 30.
    d = cargar("amarre-diagonal")
    mesa = MO._mesa_del_final(d, np.zeros((5, 3)))
    assert np.abs(mesa[:, :2]).min(axis=0) == pytest.approx([d.anfitrion.largo / 2 + 10.0] * 2)
    e = MO._anfitrion_puntos(cargar("eslinga-de-andamio"))      # la tabla: de −30 a 0, 12 de ancho y 3 de grueso en z = 2,5
    assert e.min(axis=0) == pytest.approx([-30.0, -6.0, 0.0]) and e.max(axis=0) == pytest.approx([0.0, 6.0, 4.0])
    assert len(MO._anfitrion_puntos(cargar("as-de-guia"))) == 0


# --------------------------------------------------------------------------
# El empate de las tomas del cierre (Gabriel, 2 dic: «Sí, arréglalo»)
# --------------------------------------------------------------------------
def _tomas_a(distancias: dict, az0: float):
    """Una toma por acimut, a la distancia de su número desde az0 (de −4 a 4; las demás, a 100)."""
    def toma_en(az):
        d = distancias.get(round((az - az0) / (math.pi / 8)), 100.0)
        return {"pos": d * K.direccion(1.0, az), "target": np.zeros(3), "fov": 30.0, "aspecto": 16 / 9}
    return toma_en


def _az(c):
    return K.angulos(c)[2]


def test_dos_tomas_que_empatan_eligen_la_del_sol_mas_de_frente():
    az0 = 0.3
    empate = _tomas_a({-4: 84.2, 4: 84.1}, az0)
    izq, der = az0 - math.pi / 2, az0 + math.pi / 2
    # Sin la luz, como siempre: la más cercana, aunque sea por 0,1 %.
    assert _az(MO._toma_mas_cerca(empate, az0)) == pytest.approx(der)
    # Con la luz, de las que empatan, la que tiene el sol más de frente: de un lado o del otro.
    assert _az(MO._toma_mas_cerca(empate, az0, luz=izq - 0.5)) == pytest.approx(izq)
    assert _az(MO._toma_mas_cerca(empate, az0, luz=der + 0.5)) == pytest.approx(der)
    # Si no empatan, la más cercana, venga de donde venga el sol: a un 1 % ya no es un empate.
    for k in (1 + 2 * MO.EMPATE_TOMA, 1.01):
        lejos = _tomas_a({-4: 84.1 * k, 4: 84.1}, az0)
        assert _az(MO._toma_mas_cerca(lejos, az0, luz=izq)) == pytest.approx(der)


def test_en_el_cierre_del_as_de_guia_la_previa_y_el_4k_eligen_el_mismo_lado():
    """Las de punta del as de guía empataban (84,1 y 84,2), y una diferencia de 0,01° en el paso a paso elegía la otra en el
    4K: ahora los dos eligen la del sol más de frente, que es la de la previa que aprobó Gabriel (−95°)."""
    from nudos.spec import cargar as cargar_spec
    for az_base_g, d in ((-22.44, {-4: 84.1, 4: 84.2}), (-22.45, {-4: 84.2, 4: 84.1})):
        az_base = math.radians(az_base_g)
        az0 = az_base + MO.GIRO_APERTURA
        c = MO._toma_mas_cerca(_tomas_a(d, az0), az0, luz=MO._sol_campamento(az_base - MO.GIRO_APERTURA / 2))
        assert math.degrees(_az(c)) == pytest.approx(math.degrees(az0) - 90.0, abs=1e-6)
        assert math.degrees(az0) - 90.0 == pytest.approx(-95.25, abs=0.1)
    # En la eslinga empatan igual (93,6 y 93,6), pero desde el lado del sol la tabla tapa el nudo: gana la del lado de su
    # punta, la de la previa.
    spec = cargar_spec("eslinga-de-andamio")
    nudo = _eslinga_en_su_tabla()
    for d in ({-4: 93.6, 4: 93.62}, {-4: 93.62, 4: 93.6}):
        az_base = math.radians(-22.44)
        az0 = az_base + MO.GIRO_APERTURA
        c = MO._toma_mas_cerca(_tomas_a(d, az0), az0, sirve=lambda c: not MO._tabla_delante(spec, c, nudo),
                               luz=MO._sol_campamento(az_base - MO.GIRO_APERTURA / 2))
        assert math.degrees(_az(c)) == pytest.approx(math.degrees(az0) + 90.0, abs=1e-6) and c["pos"][0] > 0
    # El sol de los amarres es el mismo.
    from nudos.spec import cargar
    assert MO._sol(cargar("amarre-cuadrado"), 0.4) == MO._sol_campamento(0.4) and MO._sol(cargar("as-de-guia"), 0.4) is None


@pytest.mark.parametrize("slug", ["vuelta-de-escota", "pescador", "pescador-doble", "rizo", "prusik"])
def test_lo_que_mira_la_revision_en_un_nudo_de_dos_cuerdas(slug):
    """La previa del pescador doble del 15 dic: «'PoseCuerdas' object has no attribute 'en_video'». En un nudo de dos
    cuerdas, lo que mira cada cosa de la revisión cae en una sola cuerda (un punto no se sale de ella con su margen) y
    en el tramo de su ficha, en el σ de X de la última pose. Sin el motor: el modelo sale del caché."""
    from nudos.construir import construir
    from nudos.dos_cuerdas import poses_cuerdas
    from nudos.spec import cargar
    modelo = construir(cargar(slug))
    P = {p.n: p for p in poses_cuerdas(modelo)}
    pose = P[max(P)]
    miras = [r.mira for r in modelo.spec.video.verificacion if r.mira is not None]
    assert miras
    for mira in miras:
        s0, s1 = MO.region_mira(modelo, P, mira)
        assert s0 < s1, mira
        k = int(np.searchsorted(pose.cortes, s0 / pose.h, side="right")) - 1
        assert pose.cortes[k] * pose.h - 1e-9 <= s0 and s1 <= (pose.cortes[k + 1] - 1) * pose.h + 1e-9, mira
        q = pose.cuerdas[k]
        # Un segmento, entero en la ficha; un punto, su centro: su margen puede seguir a la cola, como con una cuerda.
        if mira.endswith("]"):
            X = pose.X[[int(round((s0 + s1) / 2 / pose.h))]]
        else:
            X = pose.X[int(math.ceil(s0 / pose.h - 1e-9)):int(s1 / pose.h + 1e-9) + 1]
        assert len(X), mira
        lejos = np.linalg.norm(X[:, None, :] - q.ficha[None, :, :], axis=2).min(axis=1).max()
        assert lejos < q.h_ficha, (mira, lejos)


@pytest.mark.parametrize("slug", ["vuelta-de-escota", "pescador", "pescador-doble", "rizo", "prusik"])
def test_el_quieto_del_error_en_un_nudo_de_dos_cuerdas(slug):
    """La previa del pescador doble del 15 dic: «el cuadro tiene 799 nodos y sus cuerdas suman 998». Sin error atado,
    el cuadro quieto del error dibujaba la ficha del error, con las dos cuerdas seguidas y sin depósito ni cola. Ahora
    es la pose del video del paso del error con la ficha del error (`dos_cuerdas_dibujo.pose_error_cuerdas`): los
    nodos del video, cada cuerda con su largo y el tramo de su ficha sobre la del error. Sin el motor."""
    from nudos.construir import construir
    from nudos.dos_cuerdas import _de_la_cuerda, poses_cuerdas
    from nudos.spec import cargar
    modelo = construir(cargar(slug))
    P = {p.n: p for p in poses_cuerdas(modelo)}
    B = P[modelo.spec.error.paso]
    q, _ = MO._quieto("error", modelo, P, None, None, None, None, {}, 10, 30, 16 / 9, None, None, 0.0,
                      lambda *a: {"toma": True})
    assert q.X.shape == B.X.shape and q.escena == "estudio"
    cambia = 0
    for k, (a, b) in enumerate(zip(B.cortes[:-1], B.cortes[1:])):
        Y = q.X[a:b]
        tramos = np.linalg.norm(np.diff(Y, axis=0), axis=1) / B.h
        assert tramos.max() < 1.5 and abs(tramos.mean() - 1) < 0.005, (k, tramos.max(), tramos.mean())
        E = _de_la_cuerda(modelo.error, k)
        # La azul del pescador espera en una curva que empieza antes de la punta de su ficha (`COLA_EN_CURVA`).
        F = E.puntos[:int(B.cuerdas[k].largo / E.h) + 1]
        if B.visible is not None and B.cortes[k] == B.visible[1]:
            # Los tramos de un anillo se abren al llegar a su pescador doble (`guia_tramos.junto_al_pescador`).
            from nudos.guia_tramos import ABRE, lugar_del_pescador
            arriba, *_ = lugar_del_pescador(q.X, q.visible)
            F = F[F[:, 0] > arriba[0] + ABRE + 0.5]
        lejos = np.linalg.norm(F[:, None, :] - Y[None, :, :], axis=2).min(axis=1).max()
        assert lejos < 1.5 * B.cuerdas[k].h_ficha, (k, lejos)        # toda la ficha del error está en la cuerda
        cambia += not np.array_equal(Y, B.cuerdas[k].X)
    assert cambia >= 1
    if modelo.error.resaltado is not None:
        s0, s1 = q.resaltado
        k = int(np.searchsorted(B.cortes, s0 / B.h, side="right")) - 1
        assert B.cortes[k] * B.h <= s0 < s1 <= (B.cortes[k + 1] - 1) * B.h + 1e-9


# De cada clase: una cuerda, dos cuerdas y una plantilla.
@pytest.mark.parametrize("slug", ["nudo-aguja", "pescador", "adujado"])
def test_un_error_se_ve_quieto_en_el_video_y_en_el_reel(slug):
    """Gabriel, 23 dic: «A, quieto», en el constrictor. Con `uso: ninguno`, el paso con el error y la ✗ y, con lo que hay
    que hacer, el mismo paso bien hecho y la ✓, con la misma cámara y sin el aviso de que falta la animación. Sirve para
    cualquier nudo: con varias cuerdas y en una plantilla también."""
    from nudos import guion
    from nudos import video as V
    from nudos.animar import poses_atado
    from nudos.construir import construir
    from nudos.spec import cargar
    spec = cargar(slug)
    modelo = construir(spec)
    assert spec.error.uso == "ninguno" and modelo.fallas == [] and V.errores(modelo) is None
    n = spec.error.paso
    P = {p.n: p for p in poses_atado(modelo)}
    tramos = [V.Tramo(m, "mano", [np.asarray(P[m].puntos, float)] * 40, {"mano": (0, 39)}, [], {}) for m in P if m > 1]
    partes, reel = guion.partes(spec), guion.reel(spec, por_que=True)
    video = MO.montar(modelo, tramos, "horizontal", MO.voces_estimadas(partes), partes)
    corto = MO.montar_reel(modelo, tramos, "vertical", MO.voces_estimadas(reel))
    for mo in (video, corto):
        suyos = [p for p in mo.planos if p.capitulo == "errores"]
        mal, bien = suyos[:2]
        assert [(p.tipo, p.clave) for p in (mal, bien)] == [("quieto", "error"), ("quieto", "error-bien")]
        assert mal.hasta == bien.desde and not (mal.pendiente or bien.pendiente), mo.formato
        assert MO.PENDIENTE["errores"] not in [x.get("texto") for x in mo.tarjetas], mo.formato
        x, ok = [x for x in mo.tarjetas if x["tipo"] == "error"][:2]           # las demás son de los otros errores
        assert not x.get("si") and x["titulo"] == spec.error.titulo and ok["si"] and ok["titulo"] == spec.pasos[n - 1].titulo
        assert x["hasta"] < ok["desde"]
        qx, qok = mo.quietos["error"], mo.quietos["error-bien"]
        assert all(np.allclose(qx.camara[c], qok.camara[c]) for c in ("pos", "target", "fov"))
        assert np.array_equal(qok.X, P[n].puntos)
        assert qx.X.shape != qok.X.shape or np.abs(qx.X - qok.X).max() > 0.5, "el error no se ve"
    # En el video, la ✓ llega con lo que hay que hacer, y la ✗ no tapa la tarjeta del capítulo.
    ultima = [d for d in video.dichos if d.clave == "error"][-1]
    corte = next(p.desde for p in video.planos if p.clave == "error-bien") / video.fps
    assert corte < ultima.t < corte + 0.3
    t0 = next(c[1] for c in video.capitulos if c[0] == "errores")
    x = next(x for x in video.tarjetas if x["tipo"] == "error")
    assert x["desde"] >= t0 + MO.DESPUES_CAPITULO - 1e-3
