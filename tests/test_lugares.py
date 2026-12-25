"""Los lugares de T19 (nudos/lugares.py): el comedor y la cocina de los pilotos con lo de las escenas de los demás
nudos, sin tocar lo de los pilotos; la tienda; las copias de los nudos en su lugar y, con Blender, los lugares armados."""
import functools
import math
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import armado, blender, recursos, video
from nudos import lugares as L
from nudos import utileria as U


@pytest.fixture(scope="module")
def lugares():
    return {c: L.lugar(c) for c in L.CLAVES}


# --------------------------------------------------------------------------
# Nudos de mentira, con la forma de los de las fichas, para no construirlos con el motor
# --------------------------------------------------------------------------
def _linea(a, b, n):
    return np.linspace(np.asarray(a, float), np.asarray(b, float), n)


def _arco(c, r, a0, a1, n, z):
    t = np.linspace(math.radians(a0), math.radians(a1), n)
    return np.column_stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t), np.full(n, z)])


def _ocho_doble():
    """El firme llega de lejos, el nudo se junta en el origen, la gaza baja hacia -y y el chicote sale junto al firme."""
    t = np.linspace(0, 6 * math.pi, 120)
    nudo = np.column_stack([1.2 * np.cos(t), 1.2 * np.sin(t), 1.0 + 0.05 * t])
    X = np.vstack([_linea((10, 18, 1), (1.2, 2.0, 1), 80), nudo, _linea((-1, -1, 1.5), (-2, -10, 1.5), 40),
                   _arco((0, -10), 2.0, 180, 360, 30, 1.5), _linea((2, -10, 1.5), (2, -1, 1.5), 40),
                   _linea((1, 0.5, 2), (-4, 8, 2), 40)])
    return X, 0.25


def _escota():
    """La gruesa (cuerda 0) llega de -x y hace el seno; la delgada (cuerda 1) sube de abajo a la derecha y lo rodea."""
    G = np.vstack([_linea((-30, 0, 0.75), (3, 0, 0.75), 130), _arco((4.5, 2.4), 2.4, -90, 90, 30, 0.75),
                   _linea((3, 4.8, 0.75), (-7, 4.8, 0.75), 40)])
    D = np.vstack([_linea((15, -23, 0.5), (7, -2, 0.5), 90), _arco((1.0, 2.4), 4.0, -30, 330, 80, 0.5),
                   _linea((4.5, 0.4, 0.5), (3.5, 8, 0.5), 20)])
    return np.vstack([G, D]), 0.25, np.r_[np.zeros(len(G), int), np.ones(len(D), int)]


def _refuerzo():
    """El cordel en vueltas alrededor del cabo de la ficha (a lo largo de x, con el eje en z = 4 y r 3)."""
    t = np.linspace(0, 16 * math.pi, 200)
    return np.column_stack([-9 + 8 * t / t[-1], -3.5 * np.sin(t), 4 + 3.5 * np.cos(t)]), 0.25


def _constrictor():
    """Vueltas alrededor del poste de la ficha (a lo largo de x, con el eje en z = 2,5) y el firme, largo, hacia afuera."""
    t = np.linspace(0, 4 * math.pi, 120)
    vueltas = np.column_stack([-1.5 + 3 * t / t[-1], -2.0 * np.sin(t), 2.5 + 2.0 * np.cos(t)])
    return np.vstack([_linea((16, -12.5, 0.5), (-1.5, -2.0, 2.5), 60), vueltas, _linea((1.5, 0, 4.5), (6, 1, 5), 20)]), 0.25


def _tensor():
    """La estaca de la ficha del tensor ajustable, parada en el origen: el firme llega por +x, rodea la estaca a 2 d de la
    mesa y la punta vuelve junto al firme."""
    return np.vstack([_linea((20, 0, 2), (2.5, 0, 2), 60), _arco((0, 0), 2.5, 0, 360, 40, 2.0)[1:],
                      _linea((2.5, 0.8, 2.2), (8, 0.8, 2.5), 20)]), 0.25


def _pescador():
    """Las dos cuerdas del pescador: cada una llega de lejos por su lado (-x y +x) y hace su nudo junto al origen."""
    t = np.linspace(0, 4 * math.pi, 60)
    A = np.vstack([_linea((-20, 0, 0), (0, 0, 0), 60), np.column_stack([3 * t / t[-1], np.sin(t), 0.5 - 0.5 * np.cos(t)])[1:],
                   _linea((3.2, 0.3, 0.3), (6, 0.3, 0.3), 12)])
    B = A * [-1, -1, 1] + [0, 0.4, 0]
    return np.vstack([A, B]), 0.25, np.r_[np.zeros(len(A), int), np.ones(len(B), int)]


def _ballestrinque():
    """Dos vueltas en el poste de la ficha (a lo largo de x, con el eje en zc); las puntas salen por -y y por +y."""
    from nudos.anfitrion import Poste
    from nudos.spec import cargar
    zc = Poste(cargar("ballestrinque").anfitrion).zc
    t = np.linspace(0, 3 * math.pi, 90)
    vueltas = np.column_stack([-2 + 4 * t / t[-1], -2.0 * np.cos(t), zc - 2.0 * np.sin(t)])
    return np.vstack([_linea((-2, -15, zc), (-2, -2, zc), 40)[:-1], vueltas, _linea((2, 2, zc), (2, 15, zc), 40)[1:]]), 0.25


def _presilla():
    """La presilla de alondra en el poste de la ficha (a lo largo de x, con el eje en zc): las dos patas salen por -y."""
    from nudos.anfitrion import Poste
    from nudos.spec import cargar
    zc = Poste(cargar("presilla-de-alondra").anfitrion).zc
    a = np.linspace(math.pi, 3 * math.pi, 120)
    vuelta = np.column_stack([np.linspace(1.0, -2.9, 120), 2.0 * np.cos(a), zc + 2.0 * np.sin(a)])
    return np.vstack([_linea((1, -12, zc), (1, -2, zc), 40)[:-1], vuelta, _linea((-2.9, -2, zc), (-2.9, -10, zc), 40)[1:]]), 0.25


def _gaza(c, r, z=1.0):
    """Una gaza plana que sale del nudo (en el origen), rodea el punto c a r d y vuelve."""
    c = np.asarray(c, float)
    u = c / np.linalg.norm(c)
    v = np.array([-u[1], u[0]])
    a = math.degrees(math.atan2(v[1], v[0]))
    return np.vstack([_linea([*(2.5 * u + 1.2 * v), z], [*(c + r * v), z], 30)[:-1], _arco(c, r, a, a - 180, 60, z)[:-1],
                      _linea([*(c - r * v), z], [*(2.5 * u - 1.2 * v), z], 30)])


def _con_dos_gazas(g1, g2, z=1.0):
    """Un nudo plano en el origen con dos gazas (cada una, su centro y su radio) y las dos puntas hacia -y: la forma del
    as de guía español y de la silla de bombero de las fichas."""
    t = np.linspace(0, 4 * math.pi, 100)
    nudo = np.column_stack([np.cos(t), np.sin(t), np.full(100, z)])
    G1, G2 = _gaza(*g1, z), _gaza(*g2, z)
    return np.vstack([_linea((-1, -26, z), (-1, -1.2, z), 70), nudo, _linea(nudo[-1], G1[0], 8)[1:-1], G1,
                      _linea(G1[-1], G2[0], 12)[1:-1], G2, _linea(G2[-1], (1, -1.2, z), 8)[1:-1],
                      _linea((1, -1.2, z), (1, -26, z), 70)]), 0.25


def _espanol():
    return _con_dos_gazas(((10, 8), 4.0), ((-10, 9), 4.0))


def _silla():
    """La gaza grande hacia -x de la ficha, que en el tronco queda del lado de la punta delgada: así se ve que va a la
    gruesa por su largo y no por cercanía."""
    return _con_dos_gazas(((-12, 4), 5.5), ((8, 6), 2.8))


def _en_su_poste(slug):
    from nudos.anfitrion import Poste
    from nudos.spec import cargar
    return Poste(cargar(slug).anfitrion).zc


def _braza():
    """La vuelta de braza en el poste de la ficha (a lo largo de x, con el eje en zc): el firme llega por encima, a lo
    largo del poste, da dos vueltas y el chicote sigue."""
    zc = _en_su_poste("vuelta-de-braza")
    t = np.linspace(0, 4 * math.pi, 140)
    vueltas = np.column_stack([-3 + 6 * t / t[-1], 5.0 * np.sin(t), zc + 5.0 * np.cos(t)])
    return np.vstack([_linea((-22, 0, zc + 5), (-3, 0, zc + 5), 60)[:-1], vueltas,
                      _linea((3, 0, zc + 5), (12, 0, zc + 5), 30)[1:]]), 0.25


def _fugitivo():
    """El fugitivo en el poste de la ficha (a lo largo de x, con el eje en zc): dos vueltas, y las dos puntas por -y."""
    zc = _en_su_poste("fugitivo")
    t = np.linspace(0, 4 * math.pi, 140)
    vueltas = np.column_stack([-1.5 + 3 * t / t[-1], -5.0 * np.cos(t), zc - 5.0 * np.sin(t)])
    return np.vstack([_linea((-1.5, -24, zc), (-1.5, -5, zc), 60)[:-1], vueltas,
                      _linea((1.5, -5, zc), (1.5, -14, zc), 30)[1:]]), 0.25


def _arnes():
    """El arnés de hombre acostado en la mesa: la cuerda llega por +x, hace su lazo en el origen y sigue hacia -y."""
    t = np.linspace(0, 2 * math.pi, 80)
    lazo = np.column_stack([2.0 * np.cos(t), 2.0 * np.sin(t), np.full(80, 1.0)])
    return np.vstack([_linea((20, 0, 0.5), (2, 0, 1.0), 60)[:-1], lazo, _linea((2, 0, 1.0), (-4, -12, 0.5), 40)[1:]]), 0.25


_LONA_REAL = L.lona_sobre_la_pila
_LONAS = {}


def _amarre_redondo():
    """Los dos palos de la ficha del amarre redondo, a lo largo de x: vueltas alrededor de los dos, en x de -9 a 9."""
    from nudos.anfitrion import Palos
    from nudos.spec import cargar
    pa = Palos(cargar("amarre-redondo").anfitrion)
    s = np.linspace(0.0, 1.0, 400)
    a = 2 * math.pi * 8 * s
    X = np.column_stack([-9 + 18 * s, (pa.ys[1] + pa.rb + 0.6) * np.cos(a), pa.zc + (pa.rb + 0.6) * np.sin(a)])
    return X, 0.2


def _amarre_tripode():
    """Los tres palos de la ficha del amarre trípode, a lo largo de x: seis vueltas alrededor de los tres, en x de -3,5 a
    3,5, con los puntos a 0,2 d como el apretado."""
    from nudos.anfitrion import Palos
    from nudos.spec import cargar
    pa = Palos(cargar("amarre-tripode").anfitrion)
    s = np.linspace(0.0, 1.0, 1400)
    a = 2 * math.pi * 6 * s
    X = np.column_stack([-3.5 + 7 * s, (pa.ys[2] + pa.rb + 0.6) * np.cos(a), pa.zc + (pa.rb + 0.6) * np.sin(a)])
    return X, float(np.linalg.norm(np.diff(X, axis=0), axis=1).mean())


def _aguja():
    """El destorcedor de la ficha, parado en el origen, como el apretado: la cuerda rodea el ojo y sube por los dos lados
    hasta el nudo, a 15 d; de ahí el firme sigue hacia -x hasta 40 d, y el chicote, hasta 24."""
    vueltas = np.column_stack([np.linspace(-17, -12, 50), 1.5 * np.cos(np.linspace(0, 6 * math.pi, 50)),
                               1.8 + 1.5 * np.sin(np.linspace(0, 6 * math.pi, 50))])
    firme = _linea((-40, 3.6, 2.45), (-17, 0.58, 3.05), 90)    # recortado, termina donde dice L.AGUJA_SALE
    return np.vstack([firme, _linea(firme[-1], vueltas[0], 6)[1:], vueltas[1:], _linea(vueltas[-1], (0, 2.5, 0.5), 50)[1:],
                      _arco((0, 0), 2.5, 90, -90, 30, 0.5)[1:], _linea((0, -2.5, 0.5), (-24.3, -1.2, 1.3), 70)[1:]]), 0.25


def _ocho():
    """El ocho de la ficha, como el apretado: el nudo cerca de x = 4, el firme sale hacia +x (hasta 28 d) y el chicote
    hacia -x (hasta -16)."""
    t = np.linspace(0.0, 4 * math.pi, 60)
    nudo = np.column_stack([7.0 - 5.6 * t / (4 * math.pi), 0.5 + 1.4 * np.sin(t), 1.5 + 1.4 * np.cos(t)])
    firme = _linea((28.7, 0.6, 1.5), (7.0, 0.6, 1.55), 90)
    return np.vstack([firme, _linea(firme[-1], nudo[0], 5)[1:], nudo[1:], _linea(nudo[-1], (-16.0, 0.0, 0.5), 70)[1:]]), 0.25


def _cornamusa():
    """La cornamusa de la ficha, a lo largo de x en la mesa: el firme llega por -x y el chicote sale hacia -y."""
    vueltas = _arco((0, 0), 4.0, 210, -200, 40, 0.6)
    return np.vstack([_linea((-18, -3.8, 0.5), vueltas[0], 40), vueltas[1:],
                      _linea(vueltas[-1], (-5.9, -7.8, 0.7), 20)[1:]]), 0.25


def _lona_una_vez(pila_, esquina, **kw):
    """La lona de la pila, que tarda unos segundos, una sola vez por archivo."""
    clave = (tuple(pila_["centro"]), tuple(pila_["medidas"]), tuple(esquina), tuple(sorted(kw.items())))
    if clave not in _LONAS:
        _LONAS[clave] = _LONA_REAL(pila_, esquina, **kw)
    return _LONAS[clave]


def _mariposa():
    """La mariposa alpina de la ficha, como el apretado: el firme llega de abajo a la derecha (+x, -y) y el otro tramo
    sale abajo a la izquierda, a unos 110° uno del otro; en medio, el nudo, y la gaza sube 15 d (+y)."""
    c = np.array([0.5, 0.6, 1.4])
    t = np.linspace(0.0, 2 * math.pi, 40)
    nudo = c + np.column_stack([1.6 * np.cos(t), 1.6 * np.sin(t), 0.4 * np.sin(2 * t)])
    f = np.linspace(-math.pi / 2, 1.5 * math.pi, 80)
    gaza = c + np.column_stack([2.2 * np.cos(f), 8.0 + 7.4 * np.sin(f), np.zeros_like(f)])
    gaza[:, 1] = np.maximum(gaza[:, 1], c[1] + 1.0)
    firme = _linea((31.2, -19.2, 0.5), c + [3.0, -2.2, 0.0], 120)
    sale = _linea(c + [-3.0, -2.0, 0.0], (-16.0, -11.0, 0.5), 90)
    X = np.vstack([firme, _linea(firme[-1], nudo[0], 6)[1:], nudo[1:], _linea(nudo[-1], gaza[0], 6)[1:], gaza[1:],
                   _linea(gaza[-1], nudo[0], 6)[1:], nudo[1:], _linea(nudo[-1], sale[0], 6)[1:], sale[1:]])
    return X, 0.25


def _margarita():
    """La margarita de la ficha, a lo largo de x en la mesa, como el apretado: el firme llega por +x (y = 1,3), da la
    vuelta en un seno en x = -6,2, vuelve hasta otro en x = 6,3 y sale por -x (hasta -34)."""
    a = _linea((22.0, 1.3, 0.5), (-5.0, 1.25, 0.5), 110)
    s1 = np.column_stack([-5.0 - 1.2 * np.sin(np.linspace(0, math.pi, 20)), 0.625 + 0.625 * np.cos(np.linspace(0, math.pi, 20)),
                          np.full(20, 0.9)])
    b = _linea((-5.0, 0.0, 1.0), (5.0, 0.0, 1.0), 50)
    s2 = np.column_stack([5.0 + 1.3 * np.sin(np.linspace(0, math.pi, 20)), -0.625 + 0.625 * np.cos(np.linspace(0, math.pi, 20)),
                          np.full(20, 0.9)])
    c = _linea((5.0, -1.25, 0.5), (-34.2, -1.2, 0.9), 190)
    return np.vstack([a, s1[1:], b[1:], s2[1:], c[1:]]), 0.25


def _puno():
    """El puño de mono de la ficha, como el apretado: el firme llega de (17, -17) y entra en la bola, de 6 d de radio
    alrededor de (0, 0, 7,1); la punta termina adentro."""
    c = np.array([0.0, 0.0, 7.1])
    t = np.linspace(0.0, 1.0, 1300)
    th, fi = 30 * math.pi * t, math.pi * t
    bola = c + 6.0 * np.column_stack([np.sin(fi) * np.cos(th), np.sin(fi) * np.sin(th), np.cos(fi)])
    firme = _linea((16.9, -17.4, 0.5), bola[0] + [0.0, 0.0, 0.0], 100)
    return np.vstack([firme, bola[1:], _linea(bola[-1], c + [0.3, 0.8, 0.4], 30)[1:]]), 0.25


@functools.lru_cache(maxsize=None)
def _de_la_ficha(slug):
    """El último paso de la ficha, sin el motor: tiene la forma del apretado (la eslinga de barril, el as de guía y la media llave)."""
    from nudos.construir import construir
    from nudos.spec import cargar
    r = construir(cargar(slug)).pasos[-1]
    return np.asarray(r.puntos, float), float(r.h)


def _apretado(slug, cuerdas=False, **kw):
    if slug in ("vuelta-de-escota", "pescador"):
        X, h, cu = (_escota if slug == "vuelta-de-escota" else _pescador)()
        return (X, h, cu) if cuerdas else (X, h)
    X, h = {"ocho-doble": _ocho_doble, "refuerzo-de-cabo": _refuerzo, "constrictor": _constrictor,
            "tensor-ajustable": _tensor, "ballestrinque": _ballestrinque, "presilla-de-alondra": _presilla,
            "as-de-guia-espanol": _espanol, "silla-de-bombero": _silla, "vuelta-de-braza": _braza,
            "fugitivo": _fugitivo, "arnes-de-hombre": _arnes, "amarre-redondo": _amarre_redondo,
            "amarre-tripode": _amarre_tripode,
            "nudo-aguja": _aguja, "ocho": _ocho, "vuelta-de-cornamusa": _cornamusa,
            "media-llave-y-dos-cotes": lambda: _de_la_ficha("media-llave-y-dos-cotes"),
            "mariposa-alpina": _mariposa, "margarita": _margarita,
            "puno-de-mono": _puno, "eslinga-de-barril": lambda: _de_la_ficha("eslinga-de-barril"),
            "as-de-guia": lambda: _de_la_ficha("as-de-guia")}.get(
        slug, lambda: (np.column_stack([np.arange(30) * 0.2, np.zeros(30), np.zeros(30)]), 0.2))()
    return (X, h, np.zeros(len(X), int)) if cuerdas else (X, h)


# Una eslinga de la repisa sin el motor, en el marco de su ficha: rodea la tabla y sube hasta su palo.
_ESLINGA = U.remuestrear(np.array([[-6.0, y, z] for y, z in ((0.0, 65.5), (-7.0, 20.0), (-6.6, 0.0), (6.6, 0.0), (7.0, 20.0),
                                                            (0.0, 65.5))]), 0.2)


@pytest.fixture
def preparado(tmp_path, monkeypatch):
    """`lugares.preparar` sin el motor, sin Blender y sin escribir mallas: las cuerdas y las copias que arma, por nombre."""
    cuerdas, copias = {}, {}

    def malla_cuerda(nombre, P, carpeta, grosor=1.0, estilo="real-claro", remates=2, **kw):
        cuerdas[nombre] = SimpleNamespace(P=np.asarray(P, float), grosor=grosor, estilo=estilo, remates=remates)
        return {"nombre": nombre, "malla": "", "estilo": estilo}

    def copia(nombre, X, h, carpeta, estilo, M, remates=True):
        copias[nombre] = SimpleNamespace(X=np.asarray(X, float), M=np.asarray(M, float), remates=remates)
        return {"nombre": nombre, "tipo": "copias", "malla": "", "estilo": estilo,
                "matrices": np.asarray(M, float).reshape(-1, 4, 4).tolist()}

    monkeypatch.setattr(U, "apretado", _apretado)
    monkeypatch.setattr(U, "aspecto_de", lambda l: {})
    monkeypatch.setattr(U, "malla_cuerda", malla_cuerda)
    monkeypatch.setattr(U, "_tensor_comedor", lambda l, aviso=print: SimpleNamespace(
        cuerda=lambda: np.array([[300.0, 0.0, 236.0], [310.0, 0.0, 236.0]])))
    monkeypatch.setattr(L, "_copia", copia)
    monkeypatch.setattr(L, "_cordel", lambda nombre, P, carpeta, grosor, estilo, h=0.25: malla_cuerda(
        nombre, P, carpeta, grosor, estilo))
    monkeypatch.setattr(L, "lona_sobre_la_pila", _lona_una_vez)
    monkeypatch.setattr(L, "eslinga_cargada", lambda **kw: (_ESLINGA, 0.2))
    monkeypatch.setattr(recursos, "registro", lambda: {})

    def preparar(clave):
        l = L.lugar(clave) if isinstance(clave, str) else clave
        clave = l.clave
        return l, L.preparar(l, tmp_path / clave, aviso=lambda *_: None), cuerdas, copias
    return preparar


def _rigida(M, escala=1.0):
    R = np.asarray(M, float)[:3, :3] / escala
    assert np.allclose(R @ R.T, np.eye(3), atol=1e-9)
    assert np.linalg.det(R) == pytest.approx(1.0)


def _distancia_a_segmento(p, a, b):
    p, a, b = (np.asarray(v, float) for v in (p, a, b))
    t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0.0, 1.0)
    return float(np.linalg.norm(p - a - t * (b - a)))


def _entre_segmentos(a, b, c, d, n=400):
    P = np.linspace(np.asarray(a, float), np.asarray(b, float), n)
    return min(_distancia_a_segmento(p, c, d) for p in P)


def _caja_en_planta(o):
    """Las cuatro esquinas de la caja de un modelo en planta, ya girado y en su lugar."""
    (x0, x1), (y0, y1), _ = L.CAJAS[o.datos["modelo"]]
    g = math.radians(o.datos["giro"])
    R = np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]])
    return np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]) @ R.T + o.datos["en"][:2]


def _fuera_de_la_caja(p, E):
    """Lo que hay de p a la caja E (sus esquinas en orden): 0 si cae adentro."""
    p = np.asarray(p, float)[:2]
    lados = [(E[k], E[(k + 1) % 4]) for k in range(4)]
    adentro = all((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0 for a, b in lados)
    return 0.0 if adentro else min(_distancia_a_segmento(p, a, b) for a, b in lados)


# --------------------------------------------------------------------------
# Lo de los pilotos no cambia
# --------------------------------------------------------------------------
def test_los_lugares_de_t19_salen_de_los_de_los_pilotos(lugares):
    for clave, l in lugares.items():
        if clave not in U.LUGARES:       # la tienda es nueva: no tiene piloto
            continue
        piloto = U.lugar(clave)
        nombres = [o.nombre for o in l.objetos]
        # Lo del piloto, en su orden y al principio: así cada palo conserva su escaneado (render/blender/utileria.py).
        assert nombres[:len(piloto.objetos)] == [o.nombre for o in piloto.objetos]
        assert len(nombres) > len(piloto.objetos) and len(nombres) == len(set(nombres))
        assert all(o.tipo in L.TIPOS for o in l.objetos)
        assert all(len(f) == 3 for f in l.focos.values()) and set(piloto.focos) < set(l.focos)
        assert l.tomas and all(t.nombre.startswith("lugares-") for t in l.tomas)
    # Armar los de T19 no les agrega nada a los de los pilotos.
    assert [o.nombre for o in U.lugar("comedor").objetos] == ["arbol-a", "arbol-b", "arbol-c", "poste"]
    assert not U.lugar("cocina").copias[1:]


def test_lugares_no_entra_en_la_huella_de_los_pilotos():
    for codigo in (armado.CODIGO_PRACTICA, video.CODIGO_PRACTICA, video.CODIGO_TOLDO):
        assert "nudos/lugares.py" not in codigo and "render/blender/lugares.py" not in codigo
    assert U.LUGARES["comedor"] is U.comedor and U.LUGARES["cocina"] is U.cocina


# --------------------------------------------------------------------------
# El comedor
# --------------------------------------------------------------------------
def test_la_mesa_del_comedor_va_bajo_el_toldo_con_sus_amarres(lugares):
    l = lugares["comedor"]
    _, slug, _, matrices = l.copias[-1]
    assert slug == "amarre-cuadrado" and len(matrices) == 8
    for M in matrices:
        _rigida(M)
    patas = [l.objeto(f"pata-{k}").datos for k in range(1, 5)]
    assert [p["a"][:2] for p in patas] == [[-56.0, -38.0], [56.0, -38.0], [-56.0, 38.0], [56.0, 38.0]]
    # Más chica y baja que la de la cocina, y entera bajo la cumbrera.
    assert max(p["b"][2] for p in patas) < U.lugar("cocina").objeto("pata-1").datos["b"][2]
    zc = l.lona["cumbrera"]["z"]
    for o in l.objetos:
        if o.tipo == "palo" and o.nombre != "estaca":
            assert max(o.datos["a"][2], o.datos["b"][2]) < zc - 100
    tablero = l.objeto("tablero-1").datos
    for k in (1, 2, 3):
        assert l.objeto(f"taza-{k}").datos["en"][2] == pytest.approx(tablero["a"][2] + tablero["r"])


def test_el_farol_cuelga_del_mosqueton_sobre_la_mesa(lugares):
    l = lugares["comedor"]
    m, f = l.objeto("mosqueton"), l.objeto("farol")
    P = np.asarray(m.datos["puntos"])
    asa = np.asarray(f.datos["asa"])
    abajo = P[np.argmin(P[:, 2])]
    # El asa toca la barra por dentro, por debajo de ella, y va de través al mosquetón.
    assert np.linalg.norm(asa - abajo) == pytest.approx(L.MOSQ_R + L.FAROL_ALAMBRE, abs=1e-6)
    assert (f.datos["giro"] - m.datos["giro"]) % 180 == pytest.approx(90.0)
    # El mosquetón mide 10 × 6 cm por fuera.
    assert np.ptp(P[:, 2]) + 2 * L.MOSQ_R == pytest.approx(L.MOSQ_ALTO)
    assert np.ptp(P[:, 0]) + 2 * L.MOSQ_R == pytest.approx(L.MOSQ_ANCHO)
    # Sobre el medio de la mesa, a más de 10 cm del tablero, y el ocho doble cerca de 1,2 m.
    tablero = l.objeto("tablero-1").datos
    assert f.datos["pie"] - (tablero["a"][2] + tablero["r"]) > 12.5
    assert np.hypot(asa[0], asa[1]) < 1e-9
    assert abs(l.focos["ocho-doble"][2] - 1.2 * U.M) < 0.15 * U.M
    for o in (m, f):
        assert o.choque.metal and len(o.choque.solido().F) > 0


def test_el_ocho_doble_cuelga_el_mosqueton_de_su_gaza(preparado):
    l, datos, cuerdas, _ = preparado("comedor")
    c = cuerdas["farol"]
    p = next(d for n, s, d in l.nudos if s == "ocho-doble")
    gaza = np.asarray(p["gaza"])
    # La gaza de la copia pasa justo debajo de la barra de arriba del mosquetón.
    assert np.linalg.norm(c.P - gaza, axis=1).min() < 1e-6
    tope = np.asarray(l.objeto("mosqueton").datos["puntos"][0])
    assert np.linalg.norm(tope - gaza) == pytest.approx(0.5 + L.MOSQ_R)
    # El cordel empieza con vuelta y media a la cumbrera, que nunca sube a la lona, y baja hasta el nudo.
    C = next(x for x in l.cuerdas if x.nombre == "cumbrera").puntos
    cerca = np.abs(C[:, 0]) < 50
    z0 = np.interp(0.0, C[cerca, 0][np.argsort(C[cerca, 0])], C[cerca, 2][np.argsort(C[cerca, 0])])
    vuelta = c.P[:40]
    assert np.allclose(np.hypot(vuelta[:, 1], vuelta[:, 2] - z0), L.VUELTA_CORDEL, atol=0.02)
    assert c.P[:, 2].max() <= l.lona["cumbrera"]["z"] + l.lona["cumbrera"]["r"] - 0.5
    assert c.grosor == 1.0 and c.remates == 2


def test_la_vuelta_de_escota_une_la_gruesa_y_el_cordel(preparado):
    l, datos, cuerdas, _ = preparado("comedor")
    assert "viento-arbol" not in {m["nombre"] for m in datos["cuerdas"]}
    assert "viento-poste" in {m["nombre"] for m in datos["cuerdas"]}
    g, d = cuerdas["escota-gruesa"], cuerdas["escota-cordel"]
    assert (g.grosor, d.grosor) == (1.5, 1.0)
    ojal3 = next(o for o in datos["objetos"] if o["nombre"] == "ojal-3")
    assert np.allclose(g.P[0], ojal3["pos"])
    # El cordel termina con su vuelta al árbol C, pegado a su corteza.
    o = l.objeto("arbol-c").datos
    fin = d.P[-60:]
    ex, ey = U.Tronco(o).eje(fin[:, 2])
    assert np.all(np.abs(np.hypot(fin[:, 0] - ex, fin[:, 1] - ey) - o["r"]) < 3.0)
    # Las dos se juntan en la unión, a medio camino, y nada cuelga hasta la tierra.
    union = np.asarray(l.focos["vuelta-de-escota"])
    for c in (g, d):
        assert np.linalg.norm(c.P - union, axis=1).min() < L.ESCOTA_ENTRA + 1
        assert c.P[:, 2].min() > 60


def test_la_cuerda_de_algodon_pasa_por_el_ojal_con_el_refuerzo_en_la_punta(preparado):
    l, datos, cuerdas, copias = preparado("comedor")
    c = cuerdas["algodon"]
    assert c.grosor == L.ALGODON and c.remates == 1
    G = np.asarray(next(o for o in datos["objetos"] if o["nombre"] == f"ojal-{L.OJAL_ALGODON}")["pos"])
    # Pasa por adentro del ojal (16 mm), empieza en la punta, colgada bajo el ojal, y termina en la estaca.
    assert np.linalg.norm(c.P - G, axis=1).min() < (U.OJAL_R - U.OJAL_TUBO) - L.ALGODON / 2
    punta = c.P[0]
    assert punta[2] < G[2] - 10
    e = l.objeto("estaca").datos
    assert _distancia_a_segmento(c.P[-1], e["a"], e["b"]) < e["r"] + L.ALGODON
    # Los últimos 8 d van derechos hacia abajo, y la copia del refuerzo, a la escala de su cabo, en la punta.
    s_ = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(c.P, axis=0), axis=1))])
    assert np.allclose(c.P[s_ < 7.9, :2], punta[:2], atol=1e-6)
    r = copias["algodon-refuerzo"]
    s = L.ALGODON / 2 / 3.0
    _rigida(r.M, s)
    assert np.allclose(r.M[:3, :3] @ [0, 0, 4.0] + r.M[:3, 3], punta)
    assert np.allclose(r.M[:3, :3] @ [1, 0, 0] / s, [0, 0, -1], atol=1e-6)
    # El foco y la toma de cerca van a la punta del toldo relajado, no a la del toldo de las esquinas.
    assert np.allclose(l.focos["refuerzo-de-cabo"], punta)
    t = next(t for t in l.tomas if t.nombre == "lugares-comedor-algodon")
    assert np.allclose(t.cerca["mira"], (G + punta) / 2)


# --------------------------------------------------------------------------
# La cocina
# --------------------------------------------------------------------------
def test_las_diagonales_se_cruzan_como_los_palos_de_la_ficha(lugares):
    from nudos.anfitrion import Cruz
    from nudos.spec import cargar
    l = lugares["cocina"]
    cruz = Cruz(cargar("amarre-diagonal").anfitrion)
    d1, d2 = (l.objeto(f"diagonal-{k}").datos for k in (1, 2))
    u1, u2 = (U._unitario(np.subtract(d["b"], d["a"])) for d in (d1, d2))
    assert abs(u1 @ u2) < 1e-9 and d1["r"] == d2["r"] == cruz.radio
    # Una sobre la otra, a 2 r entre los ejes, y la primera toca las patas 1 y 3 por dentro.
    n = np.cross(u1, u2)
    assert abs(np.subtract(d2["a"], d1["a"]) @ n) / np.linalg.norm(n) == pytest.approx(cruz.zt - cruz.zb)
    pata = l.objeto("pata-1").datos
    assert d1["a"][0] - pata["a"][0] == pytest.approx(pata["r"] + cruz.radio)
    # La copia lleva los palos de la ficha a las diagonales, sin espejo.
    M = np.asarray(next(p for n, s, p in l.nudos if s == "amarre-diagonal")["matriz"])
    _rigida(M)
    for x in (-10.0, 10.0):
        abajo = M[:3, :3] @ [0, x, cruz.zb] + M[:3, 3]
        arriba = M[:3, :3] @ [x, 0, cruz.zt] + M[:3, 3]
        assert _distancia_a_segmento(abajo, d1["a"], d1["b"]) < 1e-9
        assert _distancia_a_segmento(arriba, d2["a"], d2["b"]) < 1e-9
    # Sin tocar los travesaños ni el tablero.
    for o in l.objetos:
        if o.tipo == "palo" and o.nombre.startswith(("travesano", "tablero")):
            for d in (d1, d2):
                assert _entre_segmentos(d["a"], d["b"], o.datos["a"], o.datos["b"]) > d["r"] + o.datos["r"]


def test_las_diagonales_llegan_hasta_la_pata_sin_entrar_en_la_cuerda_de_sus_amarres(lugares):
    """Gabriel, 25 dic: «en el amarre cuadrado noté que un palo no llega al extremo de la mesa». La cuerda, la del último paso de la ficha."""
    l = lugares["cocina"]
    X, _ = _de_la_ficha("amarre-cuadrado")
    juntas = [np.asarray(M) for M in next(c for c in l.copias if c[1] == "amarre-cuadrado")[3]]
    for k, pata in ((1, "pata-3"), (2, "pata-1")):
        d, p = l.objeto(f"diagonal-{k}").datos, l.objeto(pata).datos
        punta, otra = np.asarray(d["b"]), np.asarray(d["a"])
        eje = U._unitario(punta - otra)
        assert abs(punta[1] - p["a"][1]) < d["r"]                    # de lado, la punta queda detrás de la pata, no en el aire
        for M in juntas:
            C = X @ M[:3, :3].T + M[:3, 3] - punta
            pasa = C @ eje                                         # negativo: a lo largo del palo; positivo: más allá de su punta
            costado = np.linalg.norm(C - pasa[:, None] * eje, axis=1) - d["r"]
            assert np.hypot(np.maximum(costado, 0), np.maximum(pasa, 0)).min() > 0.5, (k, M[:3, 3])


def test_el_balde_y_el_saco_van_en_la_tierra_sin_tocar_nada(lugares):
    from nudos.anfitrion import Poste
    from nudos.spec import cargar
    l = lugares["cocina"]
    b, asa, s = l.objeto("balde"), l.objeto("balde-asa"), l.objeto("saco")
    for o, r in ((b, 18.2), (s, 12.6)):
        x, y, z = o.datos["en"]
        assert z <= 0
        for n in ("poste-repisa-1", "poste-repisa-2"):
            p = l.objeto(n).datos
            assert math.hypot(x - p["en"][0], y - p["en"][1]) > r + p["r"]
    assert math.dist(b.datos["en"][:2], s.datos["en"][:2]) > 18.2 + 12.6
    # El asa cae por fuera del balde, sin entrar en él.
    o = np.asarray(b.datos["en"])
    for q in np.asarray(asa.datos["puntos"]):
        z = q[2] - o[2]
        if z < 32.8:
            assert math.hypot(q[0] - o[0], q[1] - o[1]) > L._radio_balde(z) + L.ASA_R
    assert asa.choque.metal and b.choque.tipo == "revolucion"
    # La boca del saco es del radio del poste de la ficha del constrictor: ahí va su copia.
    assert s.choque.datos["radio"] == Poste(cargar("constrictor").anfitrion).radio
    assert len(s.choque.solido().F) > 0


def test_el_constrictor_rodea_la_boca_del_saco_mirando_al_sol(lugares):
    from nudos.anfitrion import Poste
    from nudos.spec import cargar
    l = lugares["cocina"]
    p = next(d for n, s, d in l.nudos if s == "constrictor")
    M = np.asarray(p["matriz"])
    _rigida(M)
    zc = Poste(cargar("constrictor").anfitrion).zc
    boca = np.asarray(l.focos["constrictor"])
    for x in (-3.0, 0.0, 3.0):
        assert np.allclose(M[:3, :3] @ [x, 0, zc] + M[:3, 3], boca + [0, 0, x])
    sol = U.sol_en_planta(l)
    assert np.allclose((M[:3, :3] @ [0, -1, 0])[:2], sol)


def test_los_modelos_se_apoyan_donde_van_sin_tocar_nada(lugares):
    comedor, cocina = lugares["comedor"], lugares["cocina"]
    termo, tabla, bidon = comedor.objeto("termo"), cocina.objeto("tabla-de-picar"), cocina.objeto("bidon")
    assert comedor.objeto("farol").datos["modelo"] == L.LANTERN
    for o in (termo, tabla, bidon):
        assert o.choque is None
    for clave in L.CAJAS:
        assert clave in recursos.registro()
    # El termo y la tabla, en el tablero de su mesa y adentro de él, lejos de lo que ya está encima (las asas de las
    # ollas salen hasta un tercio de su radio).
    for l, o, encima in ((comedor, termo, ("taza-1", "taza-2", "taza-3")),
                         (cocina, tabla, ("olla-1", "olla-2", "olla-4", "taza-1"))):
        tablas = [x.datos for x in l.objetos if x.nombre.startswith("tablero-")]
        assert o.datos["en"][2] == pytest.approx(tablas[0]["a"][2] + tablas[0]["r"])
        E = _caja_en_planta(o)
        assert E[:, 0].min() > min(t["a"][0] for t in tablas) and E[:, 0].max() < max(t["a"][0] for t in tablas)
        assert E[:, 1].min() > tablas[0]["a"][1] and E[:, 1].max() < tablas[0]["b"][1]
        for n in encima:
            x = l.objeto(n).datos
            assert _fuera_de_la_caja(x["en"], E) > (x["r"] * 1.35 if x["r"] > 5 else x["r"] + 5.0)
    # El bidón, en la tierra junto al balde, sin tocarlo, ni al saco ni a los postes de la repisa.
    assert bidon.datos["en"][2] <= 0
    E = _caja_en_planta(bidon)
    for n in ("balde", "saco", "poste-repisa-1", "poste-repisa-2"):
        x = cocina.objeto(n).datos
        r = {"balde": 18.2, "saco": 12.6 * 1.1}.get(n) or x["r"]
        assert _fuera_de_la_caja(x["en"], E) > r


def test_las_copias_de_la_cocina_se_ponen_al_prepararla(preparado):
    l, datos, _, copias = preparado("cocina")
    assert {"diagonal", "constrictor", "repisa"} <= set(copias)
    # El firme largo del constrictor se recorta; las vueltas, no.
    X, _ = _constrictor()
    c = copias["constrictor"].X
    assert len(c) < len(X) and np.linalg.norm(c - [0, 0, 2.5], axis=1).max() < 9.0 + 0.3
    assert np.allclose(copias["diagonal"].M, next(p for n, s, p in l.nudos if s == "amarre-diagonal")["matriz"])
    nombres = {o["nombre"] for o in datos["objetos"]}
    assert {"balde", "balde-asa", "saco", "diagonal-1", "diagonal-2", "tabla-de-picar", "bidon"} <= nombres
    # Las dos eslingas de la repisa, cada una en su punta de la tabla y sin espejo.
    assert [m[0, 3] > 0 for m in copias["repisa"].M] == [True, False]
    for m in copias["repisa"].M:
        _rigida(m)


def _tubo(a, b, r) -> np.ndarray:
    """Puntos cada 1 d en la superficie de un palo de a a b (r puede ir de un radio a otro)."""
    a, b, r = np.asarray(a, float), np.asarray(b, float), np.ravel(r)
    u = U._unitario(b - a)
    p = U._unitario(np.cross(u, [1.0, 0.0, 0.0] if abs(u[0]) < 0.9 else [0.0, 1.0, 0.0]))
    q, t, th = np.cross(u, p), np.linspace(0, 1, int(np.linalg.norm(b - a)) + 2), np.linspace(0, 2 * np.pi, 24)
    R = np.interp(t, [0, 1], [r[0], r[-1]])[:, None, None]
    return ((a + t[:, None] * (b - a))[:, None] + R * (np.cos(th)[:, None] * p + np.sin(th)[:, None] * q)).reshape(-1, 3)


def _superficie(o) -> np.ndarray | None:
    """Puntos de un objeto del lugar, para ver qué toca. None si no se le conoce la forma."""
    d = o.datos
    if {"a", "b", "r"} <= set(d):
        return _tubo(d["a"], d["b"], d["r"])
    if o.tipo in ("poste", "arbol"):
        return _tubo([*d["en"][:2], 0.0], [*d["en"][:2], d.get("alto", 300.0)], d["r"])
    if o.tipo == "tabla":
        m = np.array([d["largo"], d["ancho"], d["grueso"]]) / 2
        g = np.stack(np.meshgrid(*[np.linspace(-x, x, int(2 * x) + 2) for x in m], indexing="ij"), -1).reshape(-1, 3)
        return np.asarray(d["centro"]) + g[(np.abs(g) >= m - 1e-9).any(axis=1)]
    if o.tipo in ("balde", "saco"):
        return np.asarray(d["en"], float) + np.vstack([_tubo([0, 0, z0], [0, 0, z1 + 1e-6], [r0, r1])
                                                       for (r0, z0), (r1, z1) in zip(np.array(d["perfil"])[:-1, :2],
                                                                                     np.array(d["perfil"])[1:, :2]) if z1 > z0])
    if o.tipo == "olla-colgada":                    # con las orejas de donde sale su asa
        return _tubo(d["en"], np.asarray(d["en"], float) + [0.0, 0.0, 13.0], 1.5 * d["r"])
    if o.tipo == "cadena":
        return np.vstack([np.asarray(e, float).reshape(-1, 3) for e in d["eslabones"]])
    if "puntos" in d:
        return np.asarray(d["puntos"], float).reshape(-1, 3)
    if len(d.get("en", ())) == 3:
        return _tubo(d["en"], np.asarray(d["en"], float) + [0.0, 0.0, d.get("alto", 1.0)], d.get("r", 1.0))
    return next((np.asarray([d[k]], float) for k in ("centro", "base", "raiz", "pos") if np.size(d.get(k, ())) == 3), None)


def _sueltas(l, cuerdas: dict, copias: dict, cerca: float = 1.6) -> tuple[list[str], list[str]]:
    """Los objetos que no llegan a la tierra pasando por lo que tocan, y los que no se pudieron mirar porque no se les conoce
    la forma. Las copias de estas pruebas son inventadas: sostienen, pero no se juzgan."""
    from scipy.spatial import cKDTree
    P = {o.nombre: _superficie(o) for o in l.objetos}
    sin_forma = sorted(n for n, q in P.items() if q is None)
    P = {n: q for n, q in P.items() if q is not None}
    P.update({f"cuerda {n}": c.P for n, c in cuerdas.items()})
    P.update({f"copia {n} {k}": c.X @ m[:3, :3].T + m[:3, 3] for n, c in copias.items()
              for k, m in enumerate(c.M.reshape(-1, 4, 4))})
    arboles = {n: cKDTree(q) for n, q in P.items()}
    nuevas = sostenidas = {n for n, q in P.items() if q[:, 2].min() < 0.8}
    while nuevas:
        nuevas = {n for n in set(P) - sostenidas
                  if any(arboles[n].count_neighbors(arboles[m], cerca) for m in nuevas)}
        sostenidas = sostenidas | nuevas
    return sorted({o.nombre for o in l.objetos} & set(P) - sostenidas), sin_forma


@pytest.mark.parametrize("escena, sin_forma", [
    ("balde-en-el-poste", []), ("diagonales-de-la-mesa", []), ("saco-de-arroz", []),
    ("tripode-del-fogon", ["lena-fogon", "pila"]), ("cumbrera-tensa", ["farol"]), ("esquina-en-la-cumbrera", ["farol"])])
def test_nada_del_lugar_flota_en_la_escena(preparado, escena, sin_forma):
    """La tabla de la repisa, con su olla y sus dos tazas, flotaba: sus eslingas solo las traía el motor de la eslinga de
    andamio (24 dic). No mira la leña y la pila del fogón ni el farol del comedor (`sin_forma`): se midieron a mano. La leña
    apoya su punta de afuera en la tierra y la de adentro sube a las brasas; el farol cuelga de su asa, que toca el mosquetón;
    y entre los pedazos de la pila queda aire, hasta 2,5 d."""
    from nudos.escenas33 import dibujo as D
    l, _, cuerdas, copias = preparado(D.lugar_sin_su_nudo(escena, ""))
    assert _sueltas(l, cuerdas, copias) == ([], sin_forma)
    if l.clave == "cocina":
        assert _sueltas(l, cuerdas, {n: c for n, c in copias.items() if n != "repisa"})[0] == [
            "olla-3", "tabla-repisa", "taza-2", "taza-3"]


# --------------------------------------------------------------------------
# La tienda
# --------------------------------------------------------------------------
VIENTOS = {**{f"viento-alero-{k}": (f"anilla-alero-{k}", f"estaca-{k}") for k in (1, 3, 4, 5, 6)},
           "viento-palo-adelante": ("anilla-palo-adelante", "estaca-adelante")}


def test_la_pared_de_la_tienda_no_asoma_por_el_techo():
    """El techo dobla en la costura del alero, de donde cuelga la pared, y ahí lleva una fila de la malla: sin ella el techo
    cortaba la esquina por dentro y la pared asomaba como una raya (23 dic)."""
    m = L.malla_tienda()
    techo, pared = m["V"][:45 * 26].reshape(45, 26, 3), m["V"][45 * 26:45 * 33].reshape(45, 7, 3)
    lejos = np.linalg.norm(techo - pared[:, :1], axis=2)
    assert lejos.min(axis=1).max() < 1e-9
    # Y la uv de esa fila va con ella: el dibujo de la lona no se estira.
    fila, uv = int(lejos[0].argmin()), m["uv"][:45 * 26].reshape(45, 26, 2)
    largo = np.linalg.norm(techo[:, fila] - techo[:, 0], axis=1)
    assert uv[:, fila, 1] == pytest.approx(largo, abs=1e-6)


def test_la_lona_de_la_tienda_con_su_piso_y_la_puerta_recogida():
    m = L.malla_tienda()
    V, F = m["V"], m["F"]
    assert F.min() == 0 and F.max() == len(V) - 1 and len(m["uv"]) == len(V) and len(m["material"]) == len(F)
    assert V[:, 2].min() == pytest.approx(0.0) and V[:, 2].max() == pytest.approx(L.TIENDA_H)
    assert np.abs(V[:, 0]).max() == pytest.approx(L.TIENDA_L / 2)
    # El techo sale de las paredes hasta el alero, donde se cosen las cintas.
    assert np.abs(V[:, 1]).max() == pytest.approx(np.abs(L.alero(0.0, 1)[0, 1]))
    # El piso, cosido abajo y de pared a pared.
    piso = V[F[m["material"] == 1]].reshape(-1, 3)
    assert np.allclose(piso[:, 2], 0.4) and np.abs(piso[:, 1]).max() == pytest.approx(L.TIENDA_A / 2)
    # Nada de lona en la boca de la puerta.
    c = V[F].mean(axis=1)
    adelante = np.abs(c[:, 0] - L.TIENDA_L / 2) < 1e-6
    assert adelante.sum() > 100
    assert not np.any(adelante & (np.abs(c[:, 1]) < L._boca(c[:, 2]) - 0.5) & (c[:, 2] < L.PUERTA[1] - 1))
    # Las dos hojas, enrolladas afuera, a los lados de la boca, con dos amarras cada una.
    for R in m["rollos"]:
        assert (R[:, 0] > L.TIENDA_L / 2).all()
        assert np.abs(np.abs(R[:, 1]) - L._boca(R[:, 2]) - 0.8 * L.ROLLO_R).max() < 1e-9
    assert len(m["amarras"]) == 2 * len(L.AMARRAS)


def test_la_tienda_sus_palos_sus_anillas_y_sus_estacas(lugares):
    l = lugares["tienda"]
    nombres = [o.nombre for o in l.objetos]
    assert len(nombres) == len(set(nombres)) and all(o.tipo in L.TIPOS for o in l.objetos)
    assert set(l.focos) == {"ballestrinque", "cabeza-de-turco", "rizo", "pescador", "media-llave-y-dos-cotes",
                            "nudo-de-liberacion-rapida", "tensor-ajustable", "presilla-de-alondra"}
    assert all(len(f) == 3 for f in l.focos.values())
    assert len(l.tomas) == 8 and all(t.nombre.startswith("lugares-tienda") for t in l.tomas)
    # Los dos palos, parados adentro, salen por encima de la cumbrera.
    for n in ("palo-adelante", "palo-atras"):
        a, b = (np.asarray(l.objeto(n).datos[k], float) for k in "ab")
        assert np.allclose(a[:2], b[:2]) and a[2] == 0 and b[2] > L.TIENDA_H
        assert abs(a[0]) + L.PALO_TIENDA_R < L.TIENDA_L / 2
    # Ocho anillas, cada una en la punta de su cinta, acostadas como ella; las de los aleros, cosidas en su borde.
    anillas = {o.nombre: o.datos for o in l.objetos if o.tipo == "anilla"}
    assert len(anillas) == 8
    for nombre, d in anillas.items():
        c, w, n = (np.asarray(d[k], float) for k in ("centro", "tira", "normal"))
        D = np.asarray(d["cinta"]["desde"], float)
        assert np.linalg.norm(c - D - (L.CINTA[1] + L.ANILLA_R) * w) < 1e-9
        assert abs(n @ w) < 1e-9 and n[2] > 0.5 and np.linalg.norm(n) == pytest.approx(1.0)
        if "alero" in nombre:
            assert np.allclose(D, L.alero(D[0], np.sign(D[1]))[0])
    # Las estacas: clavadas, inclinadas a lo más ESTACA_INCLINA; las de los vientos, hacia afuera de su anilla.
    estacas = {o.nombre: o.datos for o in l.objetos if o.tipo == "estaca"}
    assert len(estacas) == 7 + 8
    for e in estacas.values():
        a, b, pie = (np.asarray(e[k], float) for k in ("a", "b", "pie"))
        eje = (b - a) / np.linalg.norm(b - a)
        assert pie[2] == 0 and a[2] < 0 < b[2] and _distancia_a_segmento(pie, a, b) < 1e-9
        assert math.degrees(math.acos(eje[2])) <= L.ESTACA_INCLINA + 1e-9
    for an, es in VIENTOS.values():
        e = estacas[es]
        lejos = np.asarray(e["pie"]) - np.asarray(anillas[an]["centro"])
        assert lejos[:2] @ np.subtract(e["b"], e["a"])[:2] > 0
        assert np.linalg.norm(lejos[:2]) > 0.9 * L.VIENTO_ESTACA
    # Las del perímetro, paradas a 2,5 m de la tienda.
    for k in range(1, 9):
        e = estacas[f"perimetro-{k}"]
        x, y, _ = e["pie"]
        assert e["a"][:2] == e["b"][:2]
        assert max(abs(x) - L.TIENDA_L / 2, abs(y) - L.TIENDA_A / 2) == pytest.approx(L.PERIMETRO)


def test_el_viento_pasa_por_su_anilla_sin_entrar_en_el_alambre(lugares):
    """Atado con el nudo de liberación rápida (Gabriel, 21 dic)."""
    from nudos.escenas33 import puesto as P
    from nudos.escenas33.puntas import en_la_anilla
    d = lugares["tienda"].objeto("anilla-alero-1").datos
    c, w, n = (np.asarray(d[k], float) for k in ("centro", "tira", "normal"))
    S = P.remuestrear(en_la_anilla(d), 0.1)
    th = np.linspace(0, 2 * math.pi, 400)
    alambre = c + L.ANILLA_R * (np.cos(th)[:, None] * w + np.sin(th)[:, None] * np.cross(n, w))
    # La cuerda, de 1 d, rodea el alambre sin entrar en él...
    assert np.linalg.norm(S[:, None] - alambre[None], axis=-1).min() >= L.ANILLA_ALAMBRE + 0.5 - 0.01
    # ...pasando por adentro de la anilla, y sus dos puntas quedan del lado del viento.
    en_el_plano = np.abs((S - c) @ n) < 0.3
    assert np.any(en_el_plano & (np.linalg.norm(S - c, axis=1) < L.ANILLA_R - L.ANILLA_ALAMBRE))
    assert ((S[[0, -1]] - c) @ w > L.ANILLA_R).all()
    assert np.linalg.norm(np.diff(S, axis=0), axis=1).max() < 0.5


def test_los_vientos_de_la_tienda_se_ponen_al_prepararla(preparado):
    l, datos, cuerdas, _ = preparado("tienda")
    vientos = {n for n in cuerdas if n.startswith("viento-")}
    assert vientos == set(VIENTOS) | {"viento-palo-atras", "viento-alero-2-a", "viento-alero-2-b"}
    for n in vientos:
        assert cuerdas[n].estilo == L.TIENDA_ESTILO and cuerdas[n].remates == 2
        assert np.linalg.norm(np.diff(cuerdas[n].P, axis=0), axis=1).max() < 3.0
    # Cada uno sale de su anilla y termina en la copia del tensor, con la gaza alrededor de su estaca.
    for v, (an, es) in VIENTOS.items():
        P = cuerdas[v].P
        e = l.objeto(es).datos
        assert np.linalg.norm(P[0] - l.objeto(an).datos["centro"]) < 25.0
        assert np.linalg.norm(P[-1][:2] - np.asarray(e["pie"])[:2]) < 25       # el chicote del tensor, línea arriba
        assert e["r"] + 0.4 < min(_distancia_a_segmento(p, e["a"], e["b"]) for p in P) < e["r"] + 2.0
        # Entre los dos nudos va derecho (Gabriel, 21 dic): antes se arqueaba de lado 8 d, y 19 el de adelante.
        medio = P[(np.linalg.norm(P - l.objeto(an).datos["centro"], axis=1) > 25.0)
                  & (np.linalg.norm(P - np.asarray(e["pie"], float), axis=1) > 45.0)]
        assert len(medio) > 20
        assert max(_distancia_a_segmento(p, medio[0], medio[-1]) for p in medio) < 2.0
    # El roto: sus dos partes se juntan en la copia del pescador, entre la anilla y la estaca.
    K = np.asarray(l.focos["pescador"])
    a_, b_ = cuerdas["viento-alero-2-a"].P, cuerdas["viento-alero-2-b"].P
    an, es = l.objeto("anilla-alero-2").datos, l.objeto("estaca-2").datos
    assert np.linalg.norm(a_[-1] - K) < 8 and np.linalg.norm(b_[0] - K) < 8
    assert np.linalg.norm(a_[0] - an["centro"]) < 25.0
    assert np.linalg.norm(b_[-1][:2] - np.asarray(es["pie"])[:2]) < 25
    assert _distancia_a_segmento(K, an["centro"], es["pie"]) < 6      # el tensor va al pie de la estaca
    # El de atrás del palo le da una vuelta al árbol a 1 m.
    o = l.objeto("arbol").datos
    cx, cy = (float(v) for v in U.Tronco(o).eje(L.ARBOL_NUDO))
    fin = cuerdas["viento-palo-atras"].P[-40:]
    assert np.abs(fin[:, 2] - L.ARBOL_NUDO).max() < 6
    assert 0.5 * o["r"] < np.hypot(fin[:, 0] - cx, fin[:, 1] - cy).max() < 1.5 * o["r"] + 2
    # La lona va a su archivo, para Blender.
    t = next(o for o in datos["objetos"] if o["tipo"] == "tienda")
    assert set(np.load(t["malla"]).files) >= {"vertices", "caras", "uv", "material", "rollos", "rollo_r", "amarras"}


def test_la_linterna_cuelga_bajo_el_cordon_apoyada_en_el_palo(lugares):
    l = lugares["tienda"]
    o = l.objeto("linterna")
    d = o.datos
    assert d["modelo"] == L.LINTERNA and L.LINTERNA in recursos.registro() and o.choque is None
    R = L._giro_de_modelo(d["giro"], d["inclina"])
    assert np.allclose(R @ R.T, np.eye(3)) and np.linalg.det(R) == pytest.approx(1.0)
    en = np.asarray(d["en"])
    # Su masa queda bajo donde la toma el cordón, que pasa por debajo de la barra del asa, con el foco hacia abajo.
    masa = R @ L.LINTERNA_MASA + en
    ax, az, zb = L.LINTERNA_BARRA
    arriba = R @ [0.0, L.LINTERNA_CUELGA, zb + az] + en
    assert np.allclose(masa[:2], arriba[:2], atol=1e-9) and masa[2] < arriba[2]
    assert (R @ [0.0, -1.0, 0.0])[2] < 0
    W = L.cordon_bajo_la_barra(d)
    centro = R @ [0.0, L.LINTERNA_CUELGA, zb] + en
    assert np.linalg.norm(W - centro, axis=1).min() == pytest.approx(az + 0.5)
    assert W[len(W) // 2, 2] < centro[2] - az
    # Cuelga CORDON_CAE bajo la presilla y se apoya en el palo de la entrada, sin entrar en él.
    assert centro[2] == pytest.approx(L.PRESILLA_ALTO - L.CORDON_CAE)
    palo = l.objeto("palo-adelante").datos
    caja = np.array([[x, y, z] for x in L.LINTERNA_CAJA[0] for y in L.LINTERNA_CAJA[1] for z in L.LINTERNA_CAJA[2]])
    assert (caja @ R.T + en)[:, 0].min() - (palo["a"][0] + palo["r"]) == pytest.approx(0.3)


def test_la_presilla_de_alondra_cuelga_la_linterna_del_palo(preparado):
    l, _, cuerdas, _ = preparado("tienda")
    c = cuerdas["presilla"]
    assert c.remates == 0 and c.estilo == L.CORDON_ESTILO
    P = c.P
    # Un anillo cerrado, sin saltos, que rodea el palo a la altura de la presilla sin entrar en él.
    assert np.linalg.norm(P[0] - P[-1]) < 1e-9 and np.linalg.norm(np.diff(P, axis=0), axis=1).max() < 1.0
    palo = l.objeto("palo-adelante").datos
    lejos = np.hypot(P[:, 0] - palo["a"][0], P[:, 1] - palo["a"][1])
    assert lejos.min() >= palo["r"] + 0.5 - 1e-6
    assert np.abs(P[lejos < palo["r"] + 1.0, 2] - L.PRESILLA_ALTO).max() < 6
    # Y pasa por debajo de la barra del asa de la linterna.
    for w in L.cordon_bajo_la_barra(l.objeto("linterna").datos):
        assert np.linalg.norm(P - w, axis=1).min() < 1e-9
    assert np.linalg.norm(np.asarray(l.focos["presilla-de-alondra"])[:2] - palo["a"][:2]) < 3


def test_el_perimetro_lleva_el_ballestrinque_en_cada_estaca(preparado):
    from nudos.anfitrion import Poste
    from nudos.spec import cargar
    l, _, cuerdas, copias = preparado("tienda")
    zc = Poste(cargar("ballestrinque").anfitrion).zc
    cp = copias["perimetro-nudos"]
    assert cp.M.shape == (7, 4, 4) and not cp.remates       # los dos de la estaca 1 van en sus cuerdas
    X, _ = _ballestrinque()
    pie = lambda k: np.asarray(l.objeto(f"perimetro-{(k - 1) % 8 + 1}").datos["pie"], float)   # noqa: E731
    cos = lambda u, v: u[:2] @ v[:2] / np.linalg.norm(u[:2]) / np.linalg.norm(v[:2])          # noqa: E731
    for k, M in enumerate(cp.M, 2):
        _rigida(M)
        # El poste de la ficha (su x) es la estaca, parada, con el nudo a 40 cm.
        assert np.allclose(M[:3, 0], [0, 0, 1])
        assert np.allclose(M @ [0, 0, zc, 1], [*pie(k)[:2], L.PERIMETRO_ALTO, 1])
        # Sus dos puntas salen hacia las estacas de al lado.
        Y = X @ M[:3, :3].T + M[:3, 3]
        sale, vecinos = (Y[0] - Y[6], Y[-1] - Y[-7]), (pie(k - 1) - pie(k), pie(k + 1) - pie(k))
        assert max(min(cos(sale[0], vecinos[0]), cos(sale[1], vecinos[1])),
                   min(cos(sale[0], vecinos[1]), cos(sale[1], vecinos[0]))) > 0.6
    # La cuerda va de copia en copia, colgando un poco. La primera, de la estaca 2 a su principio, en la 1.
    for k in range(1, 9):
        c = cuerdas[f"perimetro-{k}"]
        assert c.remates == (k in (1, 8)) and c.estilo == L.PERIMETRO_ESTILO
        Q = c.P[::-1] if k == 1 else c.P
        assert np.linalg.norm(Q[0][:2] - pie(k)[:2]) < 20 and np.linalg.norm(Q[-1][:2] - pie(k + 1)[:2]) < 20
        assert c.P[len(c.P) // 3, 2] < L.PERIMETRO_ALTO
    # En la estaca 1, dos ballestrinques, uno sobre el otro, sin tocarse, y sus chicotes cuelgan (Gabriel, 21 dic).
    dos = []
    for k in (1, 8):
        Q = cuerdas[f"perimetro-{k}"].P
        Q = Q[np.linalg.norm(Q[:, :2] - pie(1)[:2], axis=1) < 25.0]
        assert np.hypot(*(Q[:, :2] - pie(1)[:2]).T).min() > L.ESTACA_R + 0.4
        assert Q[-1, 2] < L.PERIMETRO_ALTO - 1.0
        dos.append(Q)
    assert np.linalg.norm(dos[0][:, None] - dos[1][None], axis=2).min() > 1.0


def test_la_tienda_trae_sus_escenas_sin_tocar_las_tablas(lugares):
    import json
    from nudos import escenas as E, pasto as P
    l = lugares["tienda"]
    e = L.escenas_de(l)
    json.dumps(e)
    assert set(e["formas"]) == {"MIRAN", "FINOS", "ARBUSTOS"} and set(e["donde"]) == {"TAPADO"}
    assert len(e["formas"]["MIRAN"]) == len(l.tomas)
    for t, m in zip(l.tomas, e["formas"]["MIRAN"]):
        assert m[:3] == pytest.approx(U.camara_de(l, t)["pos"]) and 0 < m[4] < 90
    # Lo que tapa la tienda: su planta, en contra de las agujas del reloj, como las de nudos/pasto.py.
    (Q,) = e["donde"]["TAPADO"]
    assert sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1])) / 2 == pytest.approx(L.TIENDA_L * L.TIENDA_A)
    # Las tablas de los pilotos no cambian: se llenan en Blender, desde el lote.
    assert all("tienda" not in T for T in (E.MIRAN, E.FINOS, E.ARBUSTOS, P.TAPADO))
    assert L.escenas_de(lugares["comedor"]) == {} == L.escenas_de(lugares["cocina"])


# --------------------------------------------------------------------------
# La leña
# --------------------------------------------------------------------------
LENA_CUERDAS = ("espanol", "braza", "arnes", "silla", "fugitivo")


def _eje(o):
    """El eje de un tronco, del atado o de la rama (desde la corteza del árbol), y su radio en cada punta."""
    d = o.datos
    a, b = np.asarray(d["a"], float), np.asarray(d["b"], float)
    if o.tipo == "rama":
        a = a + d["sale"] * (b - a) / np.linalg.norm(b - a)
    r = d["r"] if np.ndim(d["r"]) else [d["r"], d["r"]]
    return a, b, float(r[0]), float(r[1])


def _sobre_el_eje(P, o):
    """De cada punto de P: dónde cae a lo largo del eje de `o` (de 0 a 1; afuera, las testas son planas), lo que lo separa
    del eje menos el radio ahí y el ángulo alrededor del eje."""
    a, b, r0, r1 = _eje(o)
    w = b - a
    t = (P - a) @ w / (w @ w)
    q = P - a - t[:, None] * w
    e = w / np.linalg.norm(w)
    h = np.cross([0.0, 0.0, 1.0], e)
    h /= np.linalg.norm(h)
    return t, np.linalg.norm(q, axis=1) - (r0 + (r1 - r0) * t), np.arctan2(q @ np.cross(e, h), q @ h)


def _vueltas_en(P, o, s, ancho=2.5):
    """Cuánto rodea la cuerda P el tronco `o` (en vueltas) a `s` d de su punta `a`, pegada a la corteza."""
    t, fuera, ang = _sobre_el_eje(P, o)
    a, b, _, _ = _eje(o)
    cerca = (np.abs(t * np.linalg.norm(b - a) - s) < ancho) & (np.abs(fuera - 0.5) < 0.3)
    return np.abs(np.diff(np.unwrap(ang[cerca]))).sum() / (2 * math.pi) if cerca.sum() > 2 else 0.0


def test_la_lena_sus_objetos_en_la_tierra_sin_tocarse(lugares):
    from nudos.anfitrion import Poste
    from nudos.spec import cargar
    l = lugares["lena"]
    assert all(o.tipo in L.TIPOS for o in l.objetos) and len({o.nombre for o in l.objetos}) == len(l.objetos)
    assert {n for n, _, _ in l.nudos} == set(LENA_CUERDAS)
    assert {s for _, s, _ in l.nudos} <= set(l.focos) and all(len(f) == 3 for f in l.focos.values())
    assert len(l.tomas) == 9 and all(t.nombre.startswith("lugares-lena") for t in l.tomas)
    # El poste del fugitivo y el atado de la vuelta de braza son los postes de sus fichas.
    assert l.objeto("poste").datos["r"] == pytest.approx(Poste(cargar("fugitivo").anfitrion).radio)
    assert l.objeto("atado").datos["r"] == pytest.approx(Poste(cargar("vuelta-de-braza").anfitrion).radio)
    # Los troncos y el atado, acostados en la tierra (alzados, a lo más, lo que mide la cuerda que pasa por debajo).
    for o in l.objetos:
        if o.tipo in ("tronco", "atado"):
            a, b, r0, r1 = _eje(o)
            assert 0.0 <= a[2] - r0 <= 1.2 * L.ALZA + 1e-9 and 0.0 <= b[2] - r1 <= 1.2 * L.ALZA + 1e-9
    # La rama sale del tronco del árbol a 3 m; las cuerdas la cruzan arriba del tronco de 10 cm y del atado.
    rama = l.objeto("rama").datos
    assert rama["a"][2] == pytest.approx(L.RAMA_ALTO) and rama["b"][2] > rama["a"][2]
    for nombre, s in (("tronco-10", L.CUELGA["espanol"]), ("atado", L.CUELGA["braza"])):
        C = L.en_la_rama(rama, s)[0]
        a, b, _, _ = _eje(l.objeto(nombre))
        assert np.linalg.norm((a + b)[:2] / 2 - C[:2]) < 1e-6
    # Nada se encima en planta: los troncos, el atado, la pila con su lona, el poste y el árbol.
    planta = [(o.nombre, *_eje(o)[:2], max(_eje(o)[2:])) for o in l.objetos if o.tipo in ("tronco", "atado")]
    planta += [(o.nombre, np.r_[o.datos["en"], 0.0], np.r_[o.datos["en"], 1.0], o.datos["r"])
               for o in l.objetos if o.tipo in ("poste", "arbol")]
    en_planta = lambda a, b: np.linspace(a * [1, 1, 0], b * [1, 1, 0], 60)                   # noqa: E731
    for i, (n1, a1, b1, r1) in enumerate(planta):
        for n2, a2, b2, r2 in planta[i + 1:]:
            lejos = np.linalg.norm(en_planta(a1, b1)[:, None] - en_planta(a2, b2)[None], axis=2).min()
            assert lejos > r1 + r2 + 10, (n1, n2)
    (cx, cy), (Lp, Ap, _) = L.PILA_CENTRO, L.PILA
    for n, a, b, r in planta:
        for q in np.linspace(a, b, 20):
            assert max(abs(q[0] - cx) - Lp / 2 - 35, abs(q[1] - cy) - Ap / 2 - 60) > r, n
    # El tocón, a su tamaño en la tierra, sin choque: su caja (lo que queda sobre la tierra) cabe en lo que aparta del
    # pasto, y eso no toca nada de lo de arriba ni la pila con su lona.
    tocon = l.objeto("tocon")
    assert tocon.datos["modelo"] == L.TOCON and tocon.datos["en"] == [*L.TOCON_EN, 0.0] and tocon.choque is None
    assert tocon.datos["aparta"] == L.TOCON_APARTA and L.TOCON in recursos.registro()
    (x0, x1), (y0, y1), _ = L.CAJAS[L.TOCON]
    assert max(-x0, x1, -y0, y1) < L.TOCON_APARTA
    c = np.array([*L.TOCON_EN, 0.0])
    for n, a, b, r in planta:
        assert np.linalg.norm(en_planta(a, b) - c, axis=1).min() > L.TOCON_APARTA + r + 30, n
    assert max(abs(c[0] - cx) - Lp / 2, abs(c[1] - cy) - Ap / 2) > L.TOCON_APARTA + L.LONA_CAE + 30
    # El hacha, clavada arriba del tocón: su origen, en el mango, sobre la cara de arriba; el mango sube hacia afuera
    # (inclinada más de 90° alrededor de su x) y gira con el tocón.
    hacha = l.objeto("hacha").datos
    assert hacha["modelo"] == L.HACHA and L.HACHA in recursos.registro() and l.objeto("hacha").choque is None
    assert hacha["en"] == pytest.approx(L.en_el_tocon(L.HACHA_EN)) and hacha["en"][2] > L.CAJAS[L.TOCON][2]
    assert 90.0 < hacha["inclina"] < 135.0 and hacha["giro"] == pytest.approx(L.TOCON_GIRO + L.HACHA_GIRO)
    for q in (L.HACHA_EN, L.HACHA_CLAVA):
        assert x0 < q[0] < x1 and y0 < q[1] < y1
    assert L.CAJAS[L.TOCON][2] - 6.0 < L.HACHA_CLAVA[2] <= L.CAJAS[L.TOCON][2]
    assert L.en_el_tocon((0.0, 0.0, 0.0)) == pytest.approx([*L.TOCON_EN, 0.0])


def test_la_pila_de_lena_y_su_lona_con_su_peso():
    pila = L.pila("pila", L.PILA_CENTRO, L.PILA).datos
    Lp, Ap, H = pila["medidas"]
    (cx, cy) = pila["centro"]
    m = L.malla_pila(pila)
    V, F = m["V"], m["F"]
    assert F.max() < len(V) and len(m["uv"]) == len(V) and len(m["material"]) == len(F)
    assert set(np.unique(m["material"])) == {0, 1, 2}
    # Llena el alto, sin salir de su caja: así ningún pedazo atraviesa la lona.
    assert H - 1.0 < V[:, 2].max() <= H and V[:, 2].min() >= 0.0
    assert np.abs(V[:, 0] - cx).max() <= Lp / 2 + 1e-6 and np.abs(V[:, 1] - cy).max() <= Ap / 2 + 1e-6
    # En las dos puntas de cada hilera, la corteza mira hacia afuera: lo que mira hacia x, cerca de cada punta de la
    # pila, es casi todo corteza y no madera partida.
    C = V[F].mean(axis=1)
    N = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]])
    area = np.linalg.norm(N, axis=1) / 2
    hacia_x = np.abs(N[:, 0]) > 0.8 * np.maximum(np.linalg.norm(N, axis=1), 1e-12)
    for lado in (-1, 1):
        cerca = hacia_x & (lado * (C[:, 0] - cx) > Lp / 2 - 4.0)
        corteza, partida = (area[cerca & (m["material"] == k)].sum() for k in (0, 1))
        assert corteza > 4 * partida, lado
    esquina = [cx + Lp / 2 + L.ESQUINA_SALE[0], cy + Ap / 2 + L.ESQUINA_SALE[1], L.ESQUINA_SALE[2]]
    lona = _lona_una_vez(pila, esquina)
    P = lona["V"]
    nx, ny = 41, 31
    G = P.reshape(nx, ny, 3)
    W, D = L.LONA_PILA
    # Casi no se estira, no entra en la pila ni en la tierra, y la cuarta esquina llega a donde la tira el fugitivo.
    du = np.linalg.norm(np.diff(G, axis=0), axis=2) / (W / (nx - 1))
    dv = np.linalg.norm(np.diff(G, axis=1), axis=2) / (D / (ny - 1))
    assert max(du.max(), dv.max()) < 1.15 and np.median(np.r_[du.ravel(), dv.ravel()]) < 1.03
    dentro = (np.abs(P[:, 0] - cx) < Lp / 2) & (np.abs(P[:, 1] - cy) < Ap / 2) & (P[:, 2] < H)
    assert not dentro.any() and P[:, 2].min() >= 0.4
    assert np.allclose(G[-1, -1], esquina)
    # Las tres piedras van arriba de la pila, cerca de sus esquinas, y la lona pasa por debajo de ellas.
    for piedra in lona["piedras"]:
        assert abs(abs(piedra[0] - cx) - (Lp / 2 - L.PIEDRA_ADENTRO)) < 4 and abs(abs(piedra[1] - cy) - (Ap / 2 - L.PIEDRA_ADENTRO)) < 4
        assert np.linalg.norm(P - piedra, axis=1).min() < 1e-6
    # Lo de los costados cuelga: por los largos sobresale 56 d, y por los cortos, 31.
    assert G[:, 0, 2].max() < H - 40 and G[0, :, 2].max() < H - 15


def test_las_cuerdas_de_la_lena_no_entran_en_nada(preparado):
    l, datos, cuerdas, _ = preparado("lena")
    assert {c["nombre"] for c in datos["cuerdas"]} == set(LENA_CUERDAS)
    for nombre in LENA_CUERDAS:
        c = cuerdas[nombre]
        P = c.P
        assert c.estilo == L.LENA_ESTILO and np.linalg.norm(np.diff(P, axis=0), axis=1).max() < 5.0, nombre
        assert P[:, 2].min() >= 0.5 - 1e-6, nombre
        for o in l.objetos:
            if o.tipo in ("tronco", "atado", "rama"):
                t, fuera, _ = _sobre_el_eje(P, o)
                adentro = (t >= 0) & (t <= 1)
                assert fuera[adentro].min(initial=9.0) >= 0.5 - 0.02, (nombre, o.nombre)
            elif o.tipo == "poste":
                lejos = np.hypot(P[:, 0] - o.datos["en"][0], P[:, 1] - o.datos["en"][1])
                assert lejos[P[:, 2] < o.datos["alto"]].min(initial=9.0) >= o.datos["r"] + 0.5 - 0.02, nombre
        (cx, cy), (Lp, Ap, H) = L.PILA_CENTRO, L.PILA
        assert not ((np.abs(P[:, 0] - cx) < Lp / 2) & (np.abs(P[:, 1] - cy) < Ap / 2) & (P[:, 2] < H)).any(), nombre
        # Ni en el tocón con sus raíces.
        lejos = np.hypot(P[:, 0] - L.TOCON_EN[0], P[:, 1] - L.TOCON_EN[1])
        assert lejos[P[:, 2] < L.CAJAS[L.TOCON][2] + 5.0].min(initial=1e9) > L.TOCON_APARTA + 20.0, nombre
    # La pila y su lona, guardadas para Blender, con las piedras.
    ob = {o["nombre"]: o for o in datos["objetos"]}
    for nombre in ("pila", "lona-pila"):
        with np.load(ob[nombre]["malla"]) as z:
            assert {"vertices", "caras", "uv"} <= set(z.files)
    piedras = ob["lona-pila"]["piedras"]
    assert [p["cual"] for p in piedras] == [c for c, _, _ in L.PIEDRAS_LONA] and len(set(p["cual"] for p in piedras)) == 3
    assert all(p["en"][2] == pytest.approx(L.PILA[2] + 0.6) and 0 < p["escala"] < 0.2 for p in piedras)


def test_las_dos_cuerdas_pasan_por_encima_de_la_rama(preparado):
    l, _, cuerdas, _ = preparado("lena")
    rama = l.objeto("rama").datos
    for nombre, cuelga in (("espanol", L.CUELGA["espanol"]), ("braza", L.CUELGA["braza"])):
        P = cuerdas[nombre].P
        C, r, _ = L.en_la_rama(rama, cuelga)
        # Arriba, encima de la rama, pegada a ella.
        k = int(np.argmax(P[:, 2]))
        assert np.linalg.norm(P[k] - C) == pytest.approx(r + 0.5, abs=0.05) and P[k, 2] > C[2]
        # El otro lado baja en diagonal y llega a la tierra lejos de lo que está atado; la punta queda en la tierra.
        fin = P[0]
        assert fin[2] == pytest.approx(0.5) and np.linalg.norm(fin[:2] - C[:2]) > L.TIRA_LEJOS
        baja = P[: k][P[: k, 2] > 30.0]
        assert np.linalg.norm(baja[:, :2] - C[:2], axis=1).max() > 0.6 * L.TIRA_LEJOS


def test_el_espanol_y_la_silla_rodean_su_tronco_con_las_gazas(preparado, monkeypatch):
    gazas = []
    real = L.gaza_en_tronco

    def gaza(d, s, p_sale, t_sale, p_entra, t_entra):
        gazas.append((d["r"], s, np.asarray(p_sale, float)))
        return real(d, s, p_sale, t_sale, p_entra, t_entra)
    monkeypatch.setattr(L, "gaza_en_tronco", gaza)
    l, _, cuerdas, _ = preparado("lena")
    for nombre, tronco in (("espanol", "tronco-10"), ("silla", "tronco-disparejo")):
        o = l.objeto(tronco)
        a, b, _, _ = _eje(o)
        largo = float(np.linalg.norm(b - a))
        P = cuerdas[nombre].P
        for s in (12.0, largo - 12.0):
            assert _vueltas_en(P, o, s) > 0.9, (nombre, s)
        # El nudo, arriba del medio del tronco y pegado a él.
        t, fuera, ang = _sobre_el_eje(P, o)
        medio = np.abs(t - 0.5) < 0.06
        assert fuera[medio].min() == pytest.approx(0.5, abs=0.05)
        foco = np.asarray(l.focos[{"espanol": "as-de-guia-espanol", "silla": "silla-de-bombero"}[nombre]])
        assert np.linalg.norm(foco[:2] - ((a + b) / 2)[:2]) < 6 and foco[2] > ((a + b) / 2)[2]
    # La silla: la gaza grande va en la punta gruesa, aunque en la ficha quede del lado de la delgada.
    X, _ = _silla()
    c = L.nucleo(X)
    partes = [(i0, i1) for i0, i1, tipo in L.partes_de(X, c, L.NUDO_R) if tipo == "gaza"]
    largos = [np.linalg.norm(np.diff(X[i0:i1 + 1], axis=0), axis=1).sum() for i0, i1 in partes]
    assert len(partes) == 2 and largos[0] > largos[1]
    silla = [g for g in gazas if np.ndim(g[0]) and g[0][0] != g[0][1]]
    assert [s for _, s, _ in silla] == [12.0, pytest.approx(largo - 12.0)]
    # Los dos chicotes bajan por el costado del tronco y siguen por la tierra hacia donde se tira.
    P = cuerdas["silla"].P
    tira = np.asarray(L.SILLA_TIRA[0])
    for punta in (P[0], P[-1]):
        assert punta[2] == pytest.approx(0.5) and (punta[:2] - ((a + b) / 2)[:2]) @ tira[:2] > L.SILLA_TIRA[1]


def test_la_vuelta_de_braza_va_en_el_atado_y_el_fugitivo_en_el_poste(preparado):
    l, _, cuerdas, _ = preparado("lena")
    atado = l.objeto("atado")
    a, b, _, _ = _eje(atado)
    P = cuerdas["braza"].P
    assert _vueltas_en(P, atado, float(np.linalg.norm(b - a)) / 2 + 5.0, 6.0) > 1.5
    # El fugitivo: sus vueltas en el poste, a su alto; el firme llega a la cuarta esquina de la lona y el chicote cuelga.
    po = l.objeto("poste").datos
    P = cuerdas["fugitivo"].P
    lejos = np.hypot(P[:, 0] - po["en"][0], P[:, 1] - po["en"][1])
    pegada = lejos < po["r"] + 0.7
    assert pegada.sum() > 50 and np.abs(P[pegada, 2] - L.FUGITIVO_ALTO).max() < 6
    esquina = [p for n, _, p in l.nudos if n == "fugitivo"][0]["esquina"]
    assert np.allclose(P[0], esquina)
    assert np.allclose(l.objeto("lona-pila").datos["esquina"], esquina)
    assert P[-1, 2] < L.FUGITIVO_ALTO - 12


def test_los_arneses_de_hombre_en_la_cuerda_del_tronco(preparado):
    l, _, cuerdas, _ = preparado("lena")
    tr = l.objeto("tronco-15")
    P = cuerdas["arnes"].P
    # La cuerda sale de la vuelta en el tronco, cerca de su punta, y corre por la tierra.
    assert _vueltas_en(P, tr, L.ARNES_VUELTA + 1.3, 3.0) > 1.8
    a, b, _, _ = _eje(tr)
    w = -(b - a) * [1, 1, 0] / np.linalg.norm((b - a) * [1, 1, 0])
    afuera = (P[:, :2] - a[:2]) @ w[:2] > 25.0
    assert P[afuera, 2].max() < 3.0
    # Pasa por las tres copias, cada una en su lugar, y la primera es el foco de su escena.
    for k, dist in enumerate(L.ARNESES):
        donde = a * [1, 1, 0] + dist * w
        assert np.linalg.norm(P[:, :2] - donde[:2], axis=1).min() < 3.0
    assert np.linalg.norm(np.asarray(l.focos["arnes-de-hombre"])[:2] - (a + L.ARNESES[0] * w)[:2]) < 3.0


def test_la_lena_trae_sus_escenas_sin_tocar_las_tablas(lugares):
    import json
    from nudos import escenas as E, pasto as P
    l = lugares["lena"]
    e = L.escenas_de(l)
    json.dumps(e)
    assert set(e["formas"]) == {"MIRAN", "FINOS", "ARBUSTOS"} and set(e["donde"]) == {"TAPADO", "PALOS"}
    assert len(e["formas"]["MIRAN"]) == len(l.tomas)
    (Q,) = e["donde"]["TAPADO"]
    (_, _), (Lp, Ap, _) = L.PILA_CENTRO, L.PILA
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1])) / 2
    assert area == pytest.approx((Lp + 2 * L.LONA_CAE) * (Ap + 2 * L.LONA_CAE))
    palos = {tuple(np.round(a, 6)) for a, _, _ in e["donde"]["PALOS"]}
    assert len(palos) == 4
    assert all("lena" not in T for T in (E.MIRAN, E.FINOS, E.ARBUSTOS, P.TAPADO, P.PALOS))


# --------------------------------------------------------------------------
# El asta
# --------------------------------------------------------------------------
def test_el_asta_sus_dos_palos_y_sus_amarres_redondos(lugares):
    from nudos.anfitrion import Palos
    from nudos.spec import cargar
    l = lugares["asta"]
    assert all(o.tipo in L.TIPOS for o in l.objetos) and len({o.nombre for o in l.objetos}) == len(l.objetos)
    assert {s for _, s, _ in l.nudos} == {"amarre-redondo", "vuelta-de-cornamusa", "tensor-ajustable"}
    assert {"amarre-redondo", "nudo-aguja", "ocho", "vuelta-de-cornamusa"} <= set(l.focos)
    assert len(l.tomas) == 12 and all(t.nombre.startswith("lugares-asta") for t in l.tomas)
    pa = Palos(cargar("amarre-redondo").anfitrion)
    ab, ar = (l.objeto(n).datos for n in ("asta-abajo", "asta-arriba"))
    # Los palos de la ficha (4 cm), parados uno junto al otro con el hueco de la ficha, de 3 m, traslapados 60 cm.
    for d, y in ((ab, pa.ys[0]), (ar, pa.ys[1])):
        assert d["r"] == pa.radio and d["a"][:2] == pytest.approx([0.0, y]) and d["b"][:2] == pytest.approx([0.0, y])
        assert d["b"][2] - d["a"][2] == pytest.approx(L.ASTA_LARGO)
    assert ab["a"][2] == -L.ASTA_ENTIERRA and ab["b"][2] - ar["a"][2] == pytest.approx(L.ASTA_TRASLAPE)
    assert ar["b"][2] == pytest.approx(5 * U.M)
    # Cada amarre lleva los palos de la ficha a los del asta, dentro del traslape.
    (_, _, p), = [n for n in l.nudos if n[1] == "amarre-redondo"]
    assert len(p["matriz"]) == 2
    for M in p["matriz"]:
        _rigida(M)
        M = np.asarray(M)
        for i, d in ((0, ab), (1, ar)):
            for x in (-10.0, 10.0):
                q = M[:3, :3] @ [x, pa.ys[i], pa.zc] + M[:3, 3]
                assert q[:2] == pytest.approx(d["a"][:2], abs=1e-9)
                assert ar["a"][2] + 3.0 < q[2] < ab["b"][2] - 3.0


def test_la_roldana_cuelga_del_cancamo_en_lo_alto(lugares):
    l = lugares["asta"]
    r, _, y1 = L.ejes_del_asta()
    ar, can, rol = (l.objeto(n).datos for n in ("asta-arriba", "cancamo", "roldana"))
    # El cáncamo entra en el palo de arriba cerca de su punta, y su ojo queda afuera, en el plano de la espiga.
    assert np.hypot(can["raiz"][0], can["raiz"][1] - y1) < r and can["raiz"][2] == ar["b"][2] - L.CANCAMO_BAJA
    c, n = np.asarray(can["ojo"]), np.asarray(can["normal"])
    assert np.hypot(c[0], c[1] - y1) - can["R"] - can["r"] > r and abs(n @ can["hacia"]) < 1e-9 and abs(n[2]) < 1e-9
    # El grillete, enlazado con el ojo: en el plano perpendicular, con su alambre apoyado en el de abajo del ojo.
    g = rol["grillete"]
    assert abs(np.dot(g["normal"], n)) < 1e-9 and g["centro"][:2] == pytest.approx(c[:2])
    assert g["centro"][2] + g["R"] == pytest.approx(c[2] - can["R"] + can["r"] + g["r"])
    # La roldana, colgada debajo, gira alrededor de la normal del ojo; su caja no toca el palo.
    S = np.asarray(rol["centro"])
    assert S[:2] == pytest.approx(c[:2]) and S[2] < g["centro"][2] - g["R"] and rol["eje"] == pytest.approx(list(n))
    assert np.hypot(S[0], S[1] - y1) - (rol["radio"] + rol["sale"]) > r


def test_la_driza_sube_por_la_roldana_y_cuelga_con_el_ocho(preparado):
    l, datos, cuerdas, copias = preparado("asta")
    r, y0, y1 = L.ejes_del_asta()
    P = cuerdas["driza"].P
    assert cuerdas["driza"].estilo == L.DRIZA_ESTILO and np.linalg.norm(np.diff(P, axis=0), axis=1).max() < 3.0
    assert P[:, 2].min() > 0.5
    # Ni en los palos, ni en los amarres: entre ellos, por fuera, a LASHING_LIBRE del eje del asta.
    for nombre, y in (("asta-abajo", y0), ("asta-arriba", y1)):
        d = l.objeto(nombre).datos
        m = (P[:, 2] > d["a"][2]) & (P[:, 2] < d["b"][2])
        assert np.hypot(P[m, 0], P[m, 1] - y).min() >= r + 0.5 - 0.02, nombre
    za = l.objeto("asta-arriba").datos["a"][2]
    m = (P[:, 2] > za + min(L.AMARRES_ASTA) - 11) & (P[:, 2] < za + max(L.AMARRES_ASTA) + 11)
    assert m.any() and P[m, 0].max() <= -L.LASHING_LIBRE + 1e-6
    # Lo más alto de la driza es la garganta de la roldana, por arriba de su centro y en su plano.
    rol = l.objeto("roldana").datos
    S, n = np.asarray(rol["centro"]), np.asarray(rol["eje"])
    k = int(np.argmax(P[:, 2]))
    assert P[k, 2] == pytest.approx(S[2] + rol["radio"] + L.DRIZA_R, abs=0.02) and np.abs(P[k, :2] - S[:2]).max() < 0.2
    cerca = np.linalg.norm(P - S, axis=1) < rol["radio"] + 2.0
    assert np.abs((P[cerca] - S) @ n).max() < 0.05
    assert np.linalg.norm(P[cerca] - S, axis=1).min() >= rol["radio"] + L.DRIZA_R - 1e-6
    # Nada de la driza pasa por arriba del centro de la roldana, salvo la vuelta por su garganta: el firme del nudo
    # aguja, recortado, llega por abajo (el de la ficha seguía 25 d y subía más que la roldana).
    arriba = P[:, 2] > S[2] + 0.01
    assert np.linalg.norm(P[arriba] - S, axis=1).max() < rol["radio"] + L.DRIZA_R + 0.05
    # Una cuerda con dos puntas (Gabriel, 9 dic): empieza en la cola corta que cuelga del destorcedor de abajo, tras su
    # ocho, y termina en el ocho de la punta, que cuelga de la cornamusa. Pasa por dentro de los dos ojos (Gabriel,
    # 6 dic: «el nudo de aguja debería pasar por el aro»).
    des, db = l.objeto("destorcedor").datos, l.objeto("destorcedor-abajo").datos
    cor = l.objeto("cornamusa").datos
    centro = np.asarray(cor["base"]) + np.asarray(cor["R"]) @ [0.0, 0.0, cor["zc"]]
    O = L.ocho_de_la_punta(cor)
    assert np.linalg.norm(P[-1] - O) < L.OCHO_RECORTA + 3.0 and 30.0 < centro[2] - O[2] < 55.0
    assert np.hypot(P[-40:, 0], P[-40:, 1] - y0).min() > r + 1.0
    j = int(np.flatnonzero(np.linalg.norm(P - centro, axis=1) < cor["largo"] / 2)[-1])
    # De la cornamusa ya no vuelve a subir a la bandera: la punta cuelga junto al palo.
    assert P[j:, 2].max() < centro[2] + 10.0 and np.hypot(P[j:, 0], P[j:, 1] - y0).max() < 12.0
    ojo_b = np.asarray(db["ojo"]["centro"])
    assert L.COLA_BANDERA - 3.0 < ojo_b[2] - P[0, 2] < L.COLA_BANDERA + 5.0
    assert (P[0] - ojo_b) @ np.asarray(db["ojo"]["normal"]) > db["ojo"]["alambre"] + 2.0
    # Entre los dos destorcedores, la driza baja derecha junto a la orilla de la bandera.
    b = l.objeto("bandera").datos
    m = ((P[:, 2] > b["abajo"][2]) & (P[:, 2] < b["arriba"][2])
         & (np.abs(P[:, 1] - (b["arriba"][1] - L.JUNTO_A_LA_BANDERA)) < 0.1))
    assert np.ptp(P[m, 2]) > b["arriba"][2] - b["abajo"][2] - 2.0 and np.abs(P[m, 0] - b["arriba"][0]).max() < 1.5
    for d in (des, db):
        o = d["ojo"]
        c, n = np.asarray(o["centro"]), np.asarray(o["normal"])
        sd = (P - c) @ n
        q = np.flatnonzero(np.sign(sd[:-1]) != np.sign(sd[1:]))
        X = P[q] + (P[q + 1] - P[q]) * (sd[q] / (sd[q] - sd[q + 1]))[:, None]
        assert np.linalg.norm(X - c, axis=1).min() <= o["radio"] - o["alambre"] - L.DRIZA_R + 1e-6
    # El ocho del destorcedor de abajo queda del otro lado del ojo: no deja salir la driza.
    o = db["ojo"]
    assert (L.ocho_en(db) - np.asarray(o["centro"])) @ np.asarray(o["normal"]) > o["alambre"] + 2.0
    assert np.linalg.norm(P - L.ocho_en(db), axis=1).min() < 1.5
    # La bandera, entre los dos destorcedores, no toca la driza ni el asta.
    V = L.malla_bandera(l.objeto("bandera").datos)["V"]
    assert min(float(np.linalg.norm(P - v, axis=1).min()) for v in V[::3]) > 2.0
    assert abs(np.linalg.norm(P - S, axis=1).argmin() - k) < 30
    # Las copias de la driza van en su cuerda; la única aparte es la de los dos amarres redondos, con sus remates.
    assert set(copias) == {"amarres"} and copias["amarres"].M.shape == (2, 4, 4) and copias["amarres"].remates


def test_la_bandera_de_costa_rica_cuelga_de_sus_dos_destorcedores(lugares):
    l = lugares["asta"]
    b, des, db = (l.objeto(n).datos for n in ("bandera", "destorcedor", "destorcedor-abajo"))
    oa, ob = (l.objeto(n) for n in ("ojal-bandera-arriba", "ojal-bandera-abajo"))
    assert b["alto"] / b["largo"] == pytest.approx(3 / 5)
    # Cuelga de sus dos ojales, los del toldo, uno sobre el otro en la orilla del asta, a BANDERA_OJAL de las orillas
    # (Gabriel, 6 dic: «se amarra de 2 puntos uno arriba y otro abajo»; 7 dic: «2 aros como los del toldo»).
    assert oa.tipo == ob.tipo == "ojal" and oa.choque.tipo == "toro" and oa.choque.datos["R"] == U.OJAL_R
    assert b["arriba"] == pytest.approx(oa.datos["pos"]) and b["abajo"] == pytest.approx(ob.datos["pos"])
    assert np.subtract(b["arriba"], b["abajo"]) == pytest.approx([0.0, 0.0, b["alto"] - 2 * b["borde"]])
    assert np.asarray(db["baja"]) == pytest.approx([0.0, 0.0, 1.0]) and np.asarray(des["baja"]) == pytest.approx([0.0, 0.0, -1.0])
    m = L.malla_bandera(b)
    V, mat = m["V"], m["material"]
    nu, nv = L.BANDERA_REJILLA
    G = V.reshape(nu, nv, 3)
    N = L._normales_rejilla(V, nu, nv).reshape(nu, nv, 3)
    s, v = L.rejilla_bandera(b["largo"], b["alto"], b["borde"], (nu, nv))
    assert s[1] == v[1] == b["borde"] and v[-2] == pytest.approx(b["alto"] - b["borde"])
    adentro = U.OJAL_R - U.OJAL_TUBO
    for o, (i, j), d in ((oa, (1, 1), des), (ob, (1, -2), db)):
        p, n = np.asarray(o.datos["pos"]), np.asarray(o.datos["nor"])
        assert G[i, j] == pytest.approx(p)
        # La tela, plana alrededor del ojal y en la orilla del asta, con su normal: el ojal la toma por los dos lados.
        cerca = np.concatenate([(G[:3, :3] if j == 1 else G[:3, -3:]).reshape(-1, 3), G[:2].reshape(-1, 3)])
        assert np.abs((cerca - p) @ n).max() < 0.02 and abs(N[i, j] @ n) > 0.999
        # La argolla del destorcedor pasa por adentro del ojal, atravesada a la tela, y no toca el latón; del otro lado
        # cruza la tela por fuera de su orilla (no la atraviesa).
        a = d["anillo"]
        t = np.linspace(0.0, 2 * np.pi, 3601)
        e1 = np.asarray(d["baja"])
        e2 = np.cross(np.asarray(a["normal"]), e1)
        C = np.asarray(a["centro"]) + a["R"] * (np.cos(t)[:, None] * e1 + np.sin(t)[:, None] * e2)
        assert abs(np.asarray(a["normal"]) @ n) < 1e-9 and abs(np.asarray(a["normal"]) @ e1) < 1e-9
        sd = (C - p) @ n
        q = np.flatnonzero(np.sign(sd[:-1]) != np.sign(sd[1:]))
        X = C[q]
        dist = np.linalg.norm(X - p, axis=1)
        assert len(X) == 2 and dist.min() + a["r"] < adentro and dist.max() - a["r"] > U.OJAL_R + U.OJAL_TUBO
        cerca_ = np.abs(sd) < U.OJAL_TUBO + a["r"]
        assert np.linalg.norm(C[cerca_] - p, axis=1).min() < adentro - a["r"] + 1e-6
        afuera = X[np.argmax(dist)]
        assert (afuera - p) @ (-e1) > b["borde"] + a["r"] + 0.2
    # De arriba abajo: azul, blanco, rojo (el doble), blanco y azul.
    col = mat.reshape(nu - 1, nv - 1)[0]
    corridas = [int(c) for k, c in enumerate(col) if k == 0 or c != col[k - 1]]
    assert corridas == [0, 1, 2, 1, 0] and np.bincount(col).tolist() == [8, 8, 8]
    # De tela: no se estira más de un 5 %, vuela hacia -x con el viento y cae con su peso, y ondea.
    assert (np.linalg.norm(np.diff(G, axis=0), axis=2) < 1.05 * np.diff(s)[:, None]).all()
    assert (np.linalg.norm(np.diff(G, axis=1), axis=2) < 1.05 * np.diff(v)[None, :]).all()
    punta = G[-1]
    assert punta[:, 0].mean() < b["arriba"][0] - 0.6 * b["largo"]
    assert punta[:, 2].mean() < (b["arriba"][2] + b["abajo"][2]) / 2
    assert np.ptp(V[:, 1]) > 5.0
    # La orilla del asta, derecha y plana entre sus dos ojales: nunca hacia el asta ni contra ella.
    r, _, y1 = L.ejes_del_asta()
    assert V[:, 0].max() <= b["arriba"][0] + b["borde"] + 1e-6 and np.hypot(V[:, 0], V[:, 1] - y1).min() > r + 3.0


def test_los_tres_vientos_del_asta(preparado):
    l, datos, cuerdas, _ = preparado("asta")
    r, _, y1 = L.ejes_del_asta()
    driza = cuerdas["driza"].P
    todos = [cuerdas[f"viento-{k}"].P for k in (1, 2, 3)]
    for k, ((alto, g), P) in enumerate(zip(L.VIENTOS_ASTA, todos), 1):
        e = l.objeto(f"estaca-{k}").datos
        u = np.array([math.cos(math.radians(g)), math.sin(math.radians(g))])
        assert e["pie"][:2] == pytest.approx(L.VIENTO_ASTA_LEJOS * u)
        assert cuerdas[f"viento-{k}"].estilo == L.VIENTO_ASTA_ESTILO and P[:, 2].min() > 0.5
        assert np.linalg.norm(np.diff(P, axis=0), axis=1).max() < 5.0
        # Empieza en el palo de arriba, a su altura, y termina en su estaca: el firme del tensor llega desde el asta.
        # Su chicote cuelga junto al palo.
        assert abs(np.hypot(P[0, 0], P[0, 1] - y1) - r) < 6.0 and alto - 30.0 < P[0, 2] < alto
        assert np.any((np.hypot(P[:, 0], P[:, 1] - y1) < r + 0.7) & (np.abs(P[:, 2] - alto) < 4.0))
        assert np.linalg.norm(P[-1, :2] - np.asarray(e["pie"][:2])) < 18.0 and P[-1, 2] < 22.0
        assert np.hypot(P[:, 0], P[:, 1] - y1).min() >= r + 0.5 - 0.02
        assert np.linalg.norm(P[::3, None] - driza[None, ::3], axis=2).min() > 1.0
        for Q in todos[k:]:
            assert np.linalg.norm(P[::3, None] - Q[None, ::3], axis=2).min() > 1.0


def test_los_vientos_del_asta_van_derechos_entre_sus_dos_nudos(preparado):
    """Colgaban arqueados 41 d: sus dos nudos no miraban a la línea (Gabriel, 21 dic)."""
    from nudos.escenas33.puesto import quiebre, remuestrear
    l, _, cuerdas, _ = preparado("asta")
    for k in (1, 2, 3):
        P = remuestrear(cuerdas[f"viento-{k}"].P, 0.3)
        e = l.objeto(f"estaca-{k}").datos
        pie = np.asarray(e["pie"], float)
        i = int(np.argmax(np.linalg.norm(P[:, :2], axis=1) > 25.0))
        j = int(np.argmax(np.linalg.norm(P - pie, axis=1) < 45.0))
        a, b = P[i], P[j]
        u = (b - a) / np.linalg.norm(b - a)
        d = P[i:j] - a
        assert np.linalg.norm(d - (d @ u)[:, None] * u, axis=1).max() < L.VIENTO_COMBA + 0.5
        assert quiebre(P[i - 20:j])[0] < 10.0                        # sin codo al salir de los cotes
        assert min(_distancia_a_segmento(p, e["a"], e["b"]) for p in P[j:]) > e["r"] + 0.4


def test_el_tensor_de_la_ficha_no_usa_el_motor(monkeypatch):
    import os
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    X = L.tensor_de_la_ficha()
    assert os.environ["NUDOS_MOTOR"] == "1" and X[0, 0] > X[-1, 0]
    monkeypatch.delenv("NUDOS_MOTOR")
    assert np.allclose(L.tensor_de_la_ficha(), X)


def test_el_asta_trae_sus_escenas_sin_tocar_las_tablas(lugares):
    import json
    from nudos import escenas as E, pasto as P
    l = lugares["asta"]
    e = L.escenas_de(l)
    json.dumps(e)
    assert set(e["formas"]) == {"MIRAN", "FINOS", "ARBUSTOS"} and e["donde"] == {"TAPADO": []}
    assert len(e["formas"]["MIRAN"]) == len(l.tomas)
    (x0, x1), (y0, y1), _ = e["formas"]["FINOS"]
    for t in ("lugares-asta-cornamusa", "lugares-asta-tensor"):
        m = U.camara_de(l, next(x for x in l.tomas if x.nombre == t))["mira"]
        assert x0 < m[0] < x1 and y0 < m[1] < y1, t
    assert all("asta" not in T for T in (E.MIRAN, E.FINOS, E.ARBUSTOS, P.TAPADO, P.PALOS))


# --------------------------------------------------------------------------
# Los árboles
# --------------------------------------------------------------------------
def _en_la_cuerda(P, q) -> float:
    return float(np.linalg.norm(np.asarray(P, float) - np.asarray(q, float), axis=1).min())


def test_los_arboles_sus_tendederos_y_su_rama(lugares):
    l = lugares["arboles"]
    assert all(o.tipo in L.TIPOS for o in l.objetos) and len({o.nombre for o in l.objetos}) == len(l.objetos)
    assert {s for _, s, _ in l.nudos} == {"mariposa-alpina", "margarita", "puno-de-mono"}
    assert set(l.focos) == {"mariposa-alpina", "margarita", "puno-de-mono"}
    assert len(l.tomas) == 9 and all(t.nombre.startswith("lugares-arboles") for t in l.tomas)
    # Tres eucaliptos de 30 cm: A y B a 4 m, y C a 4 m de B (T22c).
    a, b, c = (np.asarray(l.objeto(n).datos["en"]) for n in ("arbol-a", "arbol-b", "arbol-c"))
    assert all(l.objeto(n).datos["r"] == L.ARBOLES_R for n in ("arbol-a", "arbol-b", "arbol-c"))
    assert np.linalg.norm(b - a) == pytest.approx(500.0) and np.linalg.norm(c - b) == pytest.approx(500.0, abs=0.5)
    # La rama alta a 3,5 m en el árbol A, hacia afuera de los tendederos: gruesa en la corteza, cada vez más delgada,
    # recta hasta donde choca (por ahí pasa la cuerda) y con la punta curva hacia arriba.
    r = l.objeto("rama").datos
    assert r["a"][2] == pytest.approx(3.5 * U.M) and r["r"][0] == pytest.approx(L.RAMA_ALTA[2][0])
    assert r["b"][0] < r["a"][0] - 200
    P = np.asarray(r["perfil"])
    assert (np.diff(P[:, 1]) < 0).all() and P[0, 1] > 1.5 * L.en_la_rama(r, L.PUNO_EN)[1] > 3 * P[-1, 1]
    punta = np.asarray(r["punta"])
    assert np.allclose(punta[0], r["b"]) and np.linalg.norm(np.diff(punta, axis=0), axis=1).max() < 2.5
    sube = np.diff(punta[:, 2]) / np.linalg.norm(np.diff(punta, axis=0), axis=1)
    assert sube[-1] > sube[0] + 0.3
    perfil = np.asarray(l.objeto("rama").choque.datos["perfil"])
    assert perfil[-1, 1] == pytest.approx(r["sale"] + L.RAMA_ALTA[1])
    assert all(abs(s_ - L.PUNO_EN) > 30 for s_, *_ in r["nudos"])     # los nudos, lejos de la cuerda
    tipos = [o.tipo for o in l.objetos]
    assert tipos.count("gancho") == 3 and tipos.count("ropa") == 5 and tipos.count("prensa") == 9
    assert {"bolsa", "taza-colgada", "farol", "copa"} <= set(tipos) and [c.nombre for c in l.cuerdas] == ["bolsa-cordel"]


def test_el_tendedero_de_argollas_con_sus_mariposas_y_ganchos(preparado):
    l, datos, cuerdas, copias = preparado("arboles")
    P = cuerdas["argollas"].P
    assert cuerdas["argollas"].estilo == L.TENDEDERO_ESTILO and np.linalg.norm(np.diff(P, axis=0), axis=1).max() < 3.0
    a, b = (l.objeto(n).datos for n in ("arbol-a", "arbol-b"))
    # De una vuelta en A a otra en B, a 1,7 m.
    for o, Q in ((a, P[:40]), (b, P[-40:])):
        assert np.hypot(Q[:, 0] - o["en"][0], Q[:, 1] - o["en"][1]).max() < o["r"] + 6.0
        assert np.abs(Q[:, 2] - L.ARGOLLAS_ALTO).max() < 2.0
    (_, _, p), = [n for n in l.nudos if n[1] == "mariposa-alpina"]
    rc, ra = L.GANCHO
    A0, B0 = L.ancla_en(a, L.ARGOLLAS_ALTO, b["en"]), L.ancla_en(b, L.ARGOLLAS_ALTO, a["en"])
    w = L.U._unitario((B0 - A0) * [1.0, 1.0, 0.0])
    h = np.cross([0.0, 0.0, 1.0], w)
    for k, q in enumerate(p["argollas"], 1):
        G = np.asarray(q["gaza"])
        # Lo más bajo de la gaza de la copia es G, donde se apoya el gancho, y el gancho pasa por la gaza: arriba de G,
        # la gaza queda a los dos lados del alambre.
        cerca = np.linalg.norm(P - G, axis=1) < 16.0
        assert _en_la_cuerda(P, G) < 0.05 and P[cerca, 2].min() == pytest.approx(G[2], abs=0.05)
        g = np.asarray(l.objeto(f"gancho-{k}").datos["puntos"])
        alambre = G + (L.DRIZA_R + ra) * np.array([0.0, 0.0, 1.0])
        assert _en_la_cuerda(g, alambre) < 0.1
        lados = P[cerca & (np.abs(P[:, 2] - alambre[2]) < 0.4) & (np.abs((P - G) @ h) < 1.5)]
        sw = (lados - G) @ w
        assert (sw < -(L.DRIZA_R + ra)).any() and (sw > L.DRIZA_R + ra).any()
        # La gaza, abajo; el nudo, arriba de ella, en el tendedero.
        assert np.asarray(q["centro"])[2] > G[2] + 10.0
        W = np.asarray(g[np.argmin(g[:, 2])])
        assert W[2] < G[2] - 3 * rc
        if q["que"] == "farol":
            f = l.objeto("farol").datos
            assert f["asa"] == pytest.approx((W + (ra + L.FAROL_ALAMBRE) * np.array([0, 0, 1])).tolist(), abs=0.1)
            assert abs(np.dot(L._horizontal(f["giro"]), h)) < 1e-6
        elif q["que"] == "taza":
            M = np.asarray(l.objeto("taza").datos["matriz"])
            _rigida(M)
            Rr, t = M[:3, :3], M[:3, 3]
            R_, tubo, sale, alto = L.TAZA_ASA
            H = 2.1 * L.TAZA_R
            asa = Rr @ [L.TAZA_R + sale, 0.0, alto * H] + t
            assert abs(np.dot(Rr @ [0.0, 1.0, 0.0], h)) == pytest.approx(1.0)
            assert np.linalg.norm(asa - W) == pytest.approx(R_ - tubo - ra, abs=0.6)
            assert (Rr @ [0.0, 0.0, 0.42 * H] + t)[2] < W[2] - 4.0
        else:
            cordel = cuerdas["bolsa-cordel"].P
            assert _en_la_cuerda(cordel, W + (ra + L.BOLSA_CORDEL[0]) * np.array([0, 0, 1])) < 0.6
            assert l.objeto("bolsa").datos["en"][2] < W[2] - 30.0
    assert not copias and P[:, 2].min() > 150.0


def test_el_tendedero_largo_con_la_margarita_y_la_ropa(preparado):
    l, datos, cuerdas, _ = preparado("arboles")
    P = cuerdas["largo"].P
    b, c = (l.objeto(n).datos for n in ("arbol-b", "arbol-c"))
    # Atado a cada árbol con una media llave y dos cotes (Gabriel, 21 dic): el chicote cuelga y las vueltas van en su corteza.
    for o, Q in ((b, P), (c, P[::-1])):
        T = U.Tronco(o)
        lejos = np.array([np.hypot(*(p[:2] - T.eje(p[2]))) for p in Q])
        ang = np.unwrap([math.atan2(*(p[:2] - T.eje(p[2]))[::-1]) for p in Q[lejos < o["r"] + 1.0]])
        assert abs(ang[-1] - ang[0]) > 2.5 * math.pi and lejos.min() > 0.94 * o["r"]
        assert lejos[0] < o["r"] + 30.0 and Q[0, 2] < L.LARGO_ALTO - 10.0
    # Tenso: cuelga LARGO_COMBA en medio, donde va la margarita, que hace que la cuerda vaya y vuelva.
    Mm = np.asarray(l.focos["margarita"])
    de_los_arboles = np.min([np.hypot(P[:, 0] - o["en"][0], P[:, 1] - o["en"][1]) for o in (b, c)], axis=0) < 50.0
    assert P[~de_los_arboles, 2].min() > L.LARGO_ALTO - L.LARGO_COMBA - 3.0
    wl = L.U._unitario((np.asarray(c["en"]) - np.asarray(b["en"])))
    wl = np.array([wl[0], wl[1], 0.0])
    s = (P - Mm) @ wl
    cerca = np.abs(s) < 15.0
    assert np.sum(np.diff(np.sign(np.diff(s[cerca]))) != 0) >= 2
    # La ropa cuelga de sus prensas, debajo de la cuerda, sin entrar en ella ni tocar la tierra ni otra prenda.
    tramos = []
    for o in [o for o in l.objetos if o.tipo == "ropa"]:
        d = o.datos
        m = L.malla_ropa(d)
        V, F = m["V"], m["F"]
        medio, w = np.asarray(d["medio"]), np.asarray(d["w"])
        assert _en_la_cuerda(P, medio) < 0.1
        q = V - medio
        radial = np.linalg.norm(q - (q @ w)[:, None] * w, axis=1)
        sobre = q[:, 2] - (q @ w) * w[2]                  # lo alto de cada punto sobre la cuerda, donde está
        assert radial.min() >= L.DRIZA_R + 0.1 and sobre.max() < 1.0 and V[:, 2].min() > 60.0
        lados = np.linalg.norm(V[F] - np.roll(V[F], 1, axis=1), axis=2)
        assert lados.max() < 1.08 * L.ROPA_REJILLA * math.sqrt(2)
        sv = (V - Mm) @ wl
        tramos.append((sv.min(), sv.max(), d["prenda"]))
        n_ = np.cross([0.0, 0.0, 1.0], w)
        if d["prenda"] == "toalla":
            # Doblada encima de la cuerda: una mitad de cada lado, que el viento ladea juntas, sin cruzarse (la camisa
            # también va doblada, pero su forma no es una rejilla entera).
            nu_, nv_ = (int(round(x / L.ROPA_REJILLA)) + 1 for x in (d["ancho"], 2 * d["alto"]))
            G = V.reshape(nu_, nv_, 3)
            f = int(np.argmin(np.abs(np.linspace(0.0, 2 * d["alto"], nv_) - L.TOALLA_DOBLEZ * 2 * d["alto"])))
            assert ((G[:, f - 1::-1] - G[:, f + 1:2 * f + 1]) @ U._unitario(n_)).min() > 0.5
            # Sin emparejar: la mitad de atrás asoma debajo de la de adelante.
            assert G[:, -1, 2].mean() < G[:, 0, 2].mean() - 10.0
        if d["prenda"] == "camisa":
            # Cosida: la espalda no asoma por delante del frente en ningún lado (el 7 dic asomaba junto al cuello), y
            # la rejilla cae justo en el doblez.
            from scipy.spatial import cKDTree
            nu = U._unitario(n_)
            Y = m["uv"][:, 1]
            assert np.isclose(Y, d["alto"]).any()
            fr, es = Y < d["alto"] - 0.01, Y > d["alto"] + 0.01
            plano = np.c_[V @ w, V[:, 2]]
            dist, k = cKDTree(plano[es]).query(plano[fr])
            junto = dist < 1.0
            assert junto.sum() > 0.8 * fr.sum()
            assert ((V[fr][junto] - V[es][k[junto]]) @ nu).min() > 0.0
            # Con forma de camisa (Gabriel, 7 dic: era casi un rectángulo): en la cuerda van solo los hombros, las
            # mangas cuelgan de ellos y el cuello está abierto en las dos capas.
            u_, baja_ = m["uv"][:, 0] - d["ancho"] / 2, np.abs(Y - d["alto"])
            en_la_cuerda = V[:, 2] > medio[2] - 3.0
            assert (np.abs(u_[en_la_cuerda]) <= L.CAMISA_CUERPO * d["ancho"] + 4.0).all()
            manga, a_lo_largo, _ = L.en_la_manga(u_, baja_, d["ancho"])
            puno = manga & (a_lo_largo > L.CAMISA_MANGA[0] - 2.0)
            assert puno.any() and medio[2] - V[puno, 2].max() > 15.0
            assert not ((np.abs(u_) < 5.0) & (baja_ < 1.0)).any()
        if d["prenda"] == "media":
            # Con forma de media: la caña baja recta, el pie cae ladeado hacia +w desde el talón, y la punta es
            # redonda; nada más grueso que la media.
            caña, pie_, ancho_, grueso_, angulo, _ = L.MEDIA
            uv = m["uv"].reshape(len(F), 4, 2)
            assert len(uv.reshape(-1, 2)) == F.size
            Y = np.zeros(len(V))
            Y[F.ravel()] = uv.reshape(-1, 2)[:, 1]
            ejes = {k: V[np.isclose(Y, k, atol=0.41)].mean(axis=0) for k in (4.0, caña - 8.0, caña + 12.0, caña + pie_ - 2.0)}
            leg = ejes[caña - 8.0] - ejes[4.0]
            foot = ejes[caña + pie_ - 2.0] - ejes[caña + 12.0]
            assert abs(leg @ w) < 0.15 * np.linalg.norm(leg) and leg[2] < 0
            inclina = math.degrees(math.atan2(foot @ w, -foot[2]))
            assert angulo - 10 < inclina < angulo + 10
            assert np.ptp(V[np.isclose(Y, 10.0, atol=0.41)] @ n_) < grueso_ + 0.3
            punta = V[Y > caña + pie_ - 1.0]
            assert np.ptp(punta @ w) < 0.6 * ancho_
        abajo = V[:, 2] < medio[2] - 0.7 * d["alto"]
        arriba = V[:, 2] > medio[2] - 0.35 * d["alto"]       # las mangas de la camisa caen desde los hombros
        if d["prenda"] in ("camisa", "panoleta"):
            assert np.ptp(V[arriba] @ w) > np.ptp(V[abajo] @ w) + 5.0
    tramos.sort()
    _, R_ = L.margarita_en(_margarita()[0])
    assert all(t1[1] < t2[0] for t1, t2 in zip(tramos, tramos[1:]))
    assert all(t[1] < -R_ or t[0] > R_ for t in tramos)
    # Cada prensa, en la cuerda.
    for o in [o for o in l.objetos if o.tipo == "prensa"]:
        assert _en_la_cuerda(P, o.datos["en"]) < 0.1


def test_el_puno_de_mono_cuelga_de_la_rama(preparado):
    l, datos, cuerdas, _ = preparado("arboles")
    P = cuerdas["puno"].P
    assert cuerdas["puno"].estilo == L.PUNO_ESTILO and np.linalg.norm(np.diff(P, axis=0), axis=1).max() < 3.0
    r = l.objeto("rama").datos
    C, rr, u = L.en_la_rama(r, L.PUNO_EN)
    # Pasa por encima de la rama, sin entrar en ella; lo más alto de la cuerda es la rama.
    k = int(np.argmax(P[:, 2]))
    assert P[k, 2] == pytest.approx(C[2] + rr + 0.5, abs=0.3) and np.linalg.norm(P[k, :2] - C[:2]) < 1.0
    a = np.asarray(r["a"])
    t = np.clip((P - a) @ u, r["sale"], None)
    eje = a + t[:, None] * u
    assert (np.linalg.norm(P - eje, axis=1) >= rr - 0.05).all()
    # Empieza en la tierra, del lado de +y, y termina en el puño, que cuelga del otro lado a 1,3 m.
    puno = np.asarray(l.focos["puno-de-mono"])
    assert P[0, 2] < 1.0 and P[0, 1] > C[1] + 50.0
    assert np.linalg.norm(P[-1] - puno) < 10.0 and puno[1] < C[1] and puno[2] == L.PUNO_ALTO
    arbol = l.objeto("arbol-a").datos
    assert np.hypot(P[:, 0] - arbol["en"][0], P[:, 1] - arbol["en"][1]).min() > arbol["r"] + 30.0


def test_las_arrugas_de_la_ropa_lavada():
    # Gabriel, 7 dic: lisa, de lejos, la ropa eran recortes de color. Lomos de hasta unos 3 cm, en toda la tela, los
    # mismos para la misma prenda; la toalla, gruesa, se arruga menos, y la media no (es un tubo).
    u, b = np.meshgrid(np.linspace(-50.0, 50.0, 51), np.linspace(0.0, 84.0, 43), indexing="ij")
    z = {p: L._arrugas(p, u, b, 100.0, 7) for p in ("camisa", "toalla", "media")}
    assert np.array_equal(z["camisa"], L._arrugas("camisa", u, b, 100.0, 7))
    assert not z["media"].any()
    assert 0.3 < z["camisa"].std() and np.abs(z["camisa"]).max() < 4.0
    assert z["toalla"].std() < z["camisa"].std()
    for mitad in (u < 0, u > 0, b < 42, b > 42):
        assert z["camisa"][mitad].std() > 0.15


def test_los_arboles_traen_sus_escenas_sin_tocar_las_tablas(lugares):
    import json
    from nudos import escenas as E, pasto as P
    l = lugares["arboles"]
    e = L.escenas_de(l)
    json.dumps(e)
    assert set(e["formas"]) == {"MIRAN", "FINOS", "ARBUSTOS"} and e["donde"] == {"TAPADO": []}
    assert len(e["formas"]["MIRAN"]) == len(l.tomas)
    (x0, x1), (y0, y1), _ = e["formas"]["FINOS"]
    for t in l.tomas[2:]:
        m = U.camara_de(l, t)["mira"]
        assert x0 < m[0] < x1 and y0 < m[1] < y1, t.nombre
    assert all("arboles" not in T for T in (E.MIRAN, E.FINOS, E.ARBUSTOS, P.TAPADO, P.PALOS))


# --------------------------------------------------------------------------
# El fogón
# --------------------------------------------------------------------------
def _densa(P, paso=0.05):
    """Un eslabón (su polilínea cerrada) con un punto cada `paso`: sus lados rectos solo traen las puntas."""
    P = np.asarray(P, float)
    out = []
    for a, b in zip(P, np.vstack([P[1:], P[:1]])):
        n = max(1, int(np.linalg.norm(b - a) / paso))
        out.append(a + np.linspace(0.0, 1.0, n, endpoint=False)[:, None] * (b - a))
    return np.vstack(out)


def _al_eje(X, p):
    """Lo que hay de cada punto de X al eje de la pata p (dentro de su largo; afuera, lejos)."""
    a, u = np.asarray(p["a"], float), np.asarray(p["u"], float)
    v = np.asarray(X, float) - a
    t = v @ u
    d = np.linalg.norm(v - t[:, None] * u, axis=1)
    return np.where((t > 0) & (t < L.TRIPODE_LARGO), d, np.inf)


def _tripode(l):
    return L.patas_del_tripode(l.nudos[0][2]["frente"])


def test_el_tripode_se_abre_como_dice_la_ficha(lugares):
    l = lugares["fogon"]
    assert all(o.tipo in L.TIPOS for o in l.objetos) and len({o.nombre for o in l.objetos}) == len(l.objetos)
    assert [s for _, s, _ in l.nudos] == ["amarre-tripode"] and set(l.focos) == {"amarre-tripode"}
    assert len(l.tomas) == 7 and all(t.nombre.startswith("lugares-fogon") for t in l.tomas)
    tri = _tripode(l)
    O, F, E1 = (np.asarray(tri[k], float) for k in ("centro", "frente", "lado"))
    assert np.allclose(l.focos["amarre-tripode"], O) and O[2] == pytest.approx(195.0, abs=1.0)    # a 1,55 m
    assert np.allclose(np.cross(Z := np.array([0.0, 0.0, 1.0]), F), E1)
    pa = L._palos_de_la_ficha()
    for k, p in enumerate(tri["patas"]):
        d = l.objeto(f"pata-{k}").datos
        a, b = np.asarray(d["a"]), np.asarray(d["b"])
        assert np.allclose(a, p["a"]) and np.allclose(b, p["b"]) and d["r"] == L.TRIPODE_R
        assert np.linalg.norm(b - a) == pytest.approx(L.TRIPODE_LARGO)
        # Cada pie, afuera de donde va el aro de piedras, entra en la tierra; cada pata se inclina unos 30°.
        pie = np.asarray(p["pie"])
        assert pie[2] == pytest.approx(0.0, abs=1e-9) and np.hypot(*pie[:2]) == pytest.approx(L.TRIPODE_PIES)
        assert np.hypot(*pie[:2]) > L.FOGON_TAPADO + 15.0 and a[2] < -3.0
        u = np.asarray(p["u"])
        assert np.allclose(u, (b - a) / np.linalg.norm(b - a)) and 28.0 < math.degrees(math.acos(u[2])) < 33.0
        # El amarre, cerca de las puntas de arriba.
        assert 15.0 < np.linalg.norm(b - np.asarray(p["Q"])) < 30.0
        # La matriz lleva el palo de la ficha a la pata, sin espejo, con las puntas de la ficha (-x) arriba.
        M = np.asarray(p["M"])
        _rigida(M)
        ejes = [M @ [x, pa.ys[k], pa.zc, 1.0] for x in (-10.0, 0.0, 10.0)]
        assert max(_distancia_a_segmento(q[:3], a, b) for q in ejes) < 1e-9
        assert ejes[0][2] > ejes[2][2] and np.allclose(ejes[1][:3], p["Q"])
    # Las dos de afuera se cruzan bajo el amarre, tocándose sin entrar una en otra; la del medio va hacia el otro lado.
    p0, p1, p2 = tri["patas"]
    assert np.asarray(p1["pie"]) @ F < 0 < min(np.asarray(p0["pie"]) @ F, np.asarray(p2["pie"]) @ F)
    assert np.asarray(p0["Q"]) @ E1 < 0 < np.asarray(p0["pie"]) @ E1
    assert np.asarray(p2["Q"]) @ E1 > 0 > np.asarray(p2["pie"]) @ E1
    m, entre = L.cruce_de_las_patas(tri)
    assert entre >= 2 * L.TRIPODE_R and 5.0 < O[2] - m[2] < 20.0
    for i, j in ((0, 1), (0, 2), (1, 2)):
        A, B = tri["patas"][i], tri["patas"][j]
        assert _entre_segmentos(A["a"], A["b"], B["a"], B["b"], 2000) >= 2 * L.TRIPODE_R


def test_la_olla_cuelga_de_la_cadena_bajo_el_amarre(lugares):
    l = lugares["fogon"]
    tri = _tripode(l)
    c = L.cadena_del_tripode(tri)
    largo, ancho, a = L.CADENA
    lazo, colgada = c["lazo"], c["cadena"]
    assert len(l.objeto("cadena").datos["eslabones"]) == len(lazo) + len(colgada) and len(lazo) % 2 == 0
    # El lazo rodea las tres patas a su altura, bajo el cruce de las dos de afuera.
    m, _ = L.cruce_de_las_patas(tri)
    P = np.vstack([c["linea_lazo"], c["linea_lazo"][:1]])
    assert np.ptp(P[:, 2]) < 1e-9 and 0.0 < m[2] - P[0, 2] < 3.0
    for p in tri["patas"]:
        q = L._en_la_pata(p, P[0, 2])
        vuelta = np.diff(np.unwrap(np.arctan2(P[:, 1] - q[1], P[:, 0] - q[0]))).sum()
        assert abs(vuelta) == pytest.approx(2 * math.pi, abs=1e-6)
    # Ningún eslabón entra en una pata; los que cuelgan se enganchan tocándose, cada uno de canto al anterior; los del
    # lazo se tocan con sus vecinos sin meterse más de lo que no se ve, y nunca con los demás.
    todos = [_densa(e) for e in lazo + colgada]
    for p in tri["patas"]:
        assert min(_al_eje(e, p).min() for e in todos) > L.TRIPODE_R + a
    dl, dc = todos[:len(lazo)], todos[len(lazo):]
    def entre(A, B):
        return float(np.linalg.norm(A[:, None] - B[None], axis=-1).min())
    for k in range(len(dc) - 1):
        assert entre(dc[k], dc[k + 1]) == pytest.approx(2 * a, abs=0.03)
        assert abs(np.cross(*(colgada[k][[7, 0]] - colgada[k].mean(0))) @ np.cross(
            *(colgada[k + 1][[7, 0]] - colgada[k + 1].mean(0)))) < 1e-6
    n = len(dl)
    for k in range(n):
        assert entre(dl[k], dl[(k + 1) % n]) > 0.28
        assert entre(dl[k], dl[(k + 2) % n]) > 2 * a
    # En lo derecho del lazo, los eslabones van acostados y parados, como los que cuelgan; inclinados en las vueltas
    # cerradas alrededor de las patas (todos inclinados, uno para cada lado, se veían como un resorte).
    normal = [np.linalg.svd(e - e.mean(0))[2][2] for e in lazo]
    derechos = [abs(x[2]) > 0.999 or abs(x[2]) < 0.02 for x in normal]
    assert sum(derechos) >= 6 and not all(derechos)
    assert min(entre(e, dc[0]) for e in dl) == pytest.approx(2 * a, abs=0.03)
    assert min(entre(e, d) for e in dl for d in dc[1:3]) > 2 * a
    # El gancho pasa por el último eslabón; el asa, por el gancho, y la olla cuelga del asa, con su fondo a unos 55 cm.
    g = _densa(c["gancho"]["puntos"])
    asa = np.asarray(c["asa"])
    assert entre(g, dc[-1]) == pytest.approx(a + L.GANCHO[1], abs=0.03)
    assert entre(g, _densa(asa)) == pytest.approx(L.GANCHO[1] + L.ASA_R, abs=0.03)
    fondo = c["fondo"]
    assert fondo[2] == pytest.approx(L.OLLA_FONDO, abs=largo / 2)       # la cadena va de eslabones enteros
    assert np.linalg.norm((asa[np.argmax(asa[:, 2])] - fondo)[:2]) < 0.5      # la punta del arco, sobre el fondo
    (bx, bz), rv, sube = L.OLLA_ASA
    for s_ in (-1, 1):
        barra = fondo + s_ * bx * c["asas"] + [0.0, 0.0, bz]
        assert np.linalg.norm(asa - barra, axis=1).min() == pytest.approx(rv, abs=1e-6)
    o = l.objeto("olla").datos
    assert np.allclose(o["en"], fondo) and o["r"] == L.OLLA_R_COLGADA
    assert o["giro"] == pytest.approx(math.degrees(math.atan2(c["asas"][1], c["asas"][0])))
    # La olla, entre las patas y sobre las llamas.
    for p in tri["patas"]:
        assert _al_eje(asa, p).min() > 20.0
    assert fondo[2] > l.objeto("fuego").datos["alto"] + 8.0      # las llamas, más altas, no llegan a la olla


def test_la_copia_del_tripode_en_las_patas_abiertas(preparado, monkeypatch):
    monkeypatch.setattr(L, "TRIPODE_RELAJA", 1500)
    l, datos, cuerdas, copias = preparado("fogon")
    c = copias["tripode"]
    assert np.allclose(c.M, np.eye(4)) and c.remates
    X0, h = _amarre_tripode()
    Y = c.X
    assert len(Y) == len(X0)
    tri = _tripode(l)
    pa = L._palos_de_la_ficha()
    # Sus puntas no se mueven de donde las dejan las patas; ningún tramo se estira mucho ni la cuerda entra en una pata.
    seg = np.linalg.norm(np.diff(Y, axis=0), axis=1) / h
    assert 0.8 < seg.min() and seg.max() < 1.4
    for p in tri["patas"]:
        assert _al_eje(Y, p).min() > pa.rb - 0.05
        assert _al_eje(Y, p)[np.isfinite(_al_eje(Y, p))].min() < pa.rb + 1.5     # y rodea a las tres
    assert np.linalg.norm(Y.mean(axis=0) - np.asarray(tri["centro"])) < 8.0
    # No toca la cadena.
    cad = np.vstack([_densa(e) for e in L.cadena_del_tripode(tri)["lazo"]])
    assert np.linalg.norm(Y[:, None] - cad[None], axis=-1).min() > 0.5 + L.CADENA[2]


def test_el_fuego_y_lo_de_alrededor(lugares):
    l = lugares["fogon"]
    tri = _tripode(l)
    # El aro de piedras, centrado en el fuego.
    aro = l.objeto("aro").datos
    assert aro["modelo"] == L.ARO_FOGON and aro["en"][2] == 0.0
    centro = L._giro_de_modelo(aro["giro"], 0.0) @ np.r_[L.ARO_CENTRO, 0.0] + np.asarray(aro["en"])
    assert np.linalg.norm(centro) == pytest.approx(0.0, abs=1e-9)
    # La leña en estrella: la punta de afuera en la tierra, la de adentro sobre las brasas, todo dentro del aro.
    n, hasta, (r0, r1), desde = L.FUEGO
    pedazos = l.objeto("lena-fogon").datos["pedazos"]
    assert len(pedazos) == n
    for p in pedazos:
        a, b = np.asarray(p["a"]), np.asarray(p["b"])
        assert r0 <= p["r"] <= r1 and a[2] == pytest.approx(p["r"]) and b[2] > a[2]
        assert np.hypot(*b[:2]) < np.hypot(*a[:2]) < L.ARO_ADENTRO - p["r"]
    f = l.objeto("fuego").datos
    assert len(f["brasas"]) == L.BRASAS[0] and max(math.hypot(x, y) for x, y, *_ in f["brasas"]) <= L.BRASAS[1]
    assert all(0.0 < b[-1] <= 1.0 for b in f["brasas"])
    # Los troncos para sentarse, a 2 m, lejos de las patas, del balde y de la pila.
    troncos = [o for o in l.objetos if o.tipo == "tronco"]
    assert len(troncos) == 3
    medio = lambda d: (np.asarray(d["a"]) + np.asarray(d["b"])) / 2           # noqa: E731
    for t in troncos:
        assert np.hypot(*medio(t.datos)[:2]) == pytest.approx(L.FOGON_TRONCOS_A)
        for p in tri["patas"]:
            assert _distancia_a_segmento(np.r_[np.asarray(p["pie"])[:2], 0.0], t.datos["a"], t.datos["b"]) > 60.0
        for otro in ("balde", "tapa"):
            en = np.asarray(l.objeto(otro).datos["en"])
            assert _distancia_a_segmento(en + [0, 0, t.datos["r"][0]], t.datos["a"], t.datos["b"]) > t.datos["r"][0] + 15
        assert _fuera_de_la_caja(medio(t.datos), _caja_pila(l.objeto("pila"))) > t.datos["r"][0] + 20
    # El balde, con agua; la tapa, en la tierra, y la piedra que traba la pata de delante por fuera.
    b = l.objeto("balde").datos
    assert 0 < b["agua"] < b["z_oreja"] and l.objeto("tapa").datos["en"][2] == 0.0
    pie = np.asarray(tri["patas"][0]["pie"])
    piedra = np.asarray(l.objeto("piedra-pata").datos["en"])
    assert np.linalg.norm(piedra - pie) == pytest.approx(L.PIEDRA_PATA[2])
    assert np.hypot(*piedra[:2]) > np.hypot(*pie[:2])


def test_el_fuego_simulado_y_lo_calculado(lugares, tmp_path, monkeypatch):
    """Lo que necesita render/blender/fuego.py, en metros, y dónde queda lo calculado (Gabriel, 7 dic: «Simulación de
    fuego»): sin calcularlo, con un OpenVDB de mentira."""
    l = lugares["fogon"]
    d = L.datos_del_fuego(l, 48)
    m = 1 / 125.0
    (x0, x1), (y0, y1), (z0, z1) = d["dominio"]
    adentro = lambda p: x0 < p[0] < x1 and y0 < p[1] < y1 and z0 <= p[2] < z1      # noqa: E731
    # Arden las puntas de adentro de la leña y el lecho de brasas, en el dominio.
    pedazos = l.objeto("lena-fogon").datos["pedazos"]
    assert len(d["puntas"]) == len(pedazos)
    for (a, b, r), p in zip(d["puntas"], pedazos):
        assert np.asarray(a) == pytest.approx(np.asarray(p["b"]) * m)
        assert np.linalg.norm(np.subtract(b, a)) == pytest.approx(L.FUEGO_QUEMA * m)
        assert adentro(a) and adentro(b) and 0 < r < p["r"] * m
    (bx, by, _), br, _ = d["brasas"]
    assert [bx, by] == pytest.approx(np.asarray(l.objeto("fuego").datos["centro"][:2]) * m)
    assert br == pytest.approx(L.FUEGO_LECHO[0] * m)
    # La olla, que el humo rodea, en el dominio, sobre lo que llega la llama; y el dominio, centrado en el fuego.
    o = l.objeto("olla").datos
    en, orr, oh = d["olla"]
    assert np.asarray(en) == pytest.approx(np.asarray(o["en"]) * m) and orr == pytest.approx(o["r"] * m)
    assert adentro(en) and adentro(np.add(en, [0.0, 0.0, oh]))
    assert en[2] > l.objeto("fuego").datos["alto"] * m
    assert (x0 + x1) / 2 == pytest.approx(bx) and (y0 + y1) / 2 == pytest.approx(by) and z0 == 0.0
    assert d["resolucion"] == 48 and d["gas"] == L.FUEGO_SIM["gas"]
    # La huella cambia con la resolución y con los datos, no con nada más.
    h = L.huella_fuego(d)
    assert h == L.huella_fuego(L.datos_del_fuego(l, 48)) and h != L.huella_fuego(L.datos_del_fuego(l, 160))
    assert h != L.huella_fuego({**d, "cuadros": d["cuadros"] + 1}) and len(h) == 16
    # Lo calculado: el de mayor resolución que haya; ninguno, si no hay; y si está, no se vuelve a calcular.
    monkeypatch.setenv("NUDOS_FUEGO", str(tmp_path))
    assert L.carpeta_fuego() == tmp_path and L.fuego_guardado(l) is None
    o_ = {"tipo": "fuego"}
    L._guardar_fuego(o_, l, aviso=lambda *_: None)
    assert "vdb" not in o_
    for res in (48, 160):
        ruta = tmp_path / f"{L.huella_fuego(L.datos_del_fuego(l, res))}-r{res}" / "fuego.vdb"
        ruta.parent.mkdir()
        ruta.write_bytes(b"vdb")
        assert L.fuego_guardado(l) == (ruta, res)
    avisos = []
    L._guardar_fuego(o_, l, aviso=avisos.append)
    assert o_["vdb"] == str(ruta) and o_["vdb_en"] == pytest.approx([125.0 * x0, 125.0 * y0, 0.0]) and not avisos
    monkeypatch.setattr(blender, "ejecutable", lambda: pytest.fail("no se vuelve a calcular"))
    assert L.hornear_fuego(160, aviso=avisos.append) == ruta and "ya estaba" in avisos[0]


def test_la_pila_suelta_del_fogon(lugares):
    from scipy.spatial import Delaunay
    o = lugares["fogon"].objeto("pila").datos
    assert o["suelta"]
    m = L.malla_pila(o)
    V, F, az = m["V"], m["F"], m["azar"]
    assert F.max() < len(V) and len(m["uv"]) == len(V) and len(m["material"]) == len(F) and len(az) == len(V)
    assert set(np.unique(m["material"])) == {0, 1, 2}
    # En la tierra y en su caja (las testas, sesgadas, salen un poco).
    (cx, cy), (Lp, Ap, H) = o["centro"], o["medidas"]
    assert -0.5 < V[:, 2].min() < 0.5 and H - 15.0 < V[:, 2].max() < H + 3.0
    assert np.abs(V[:, 0] - cx).max() <= Lp / 2 + 1.0 and np.abs(V[:, 1] - cy).max() <= Ap / 2 + 1.5
    # Pedazos distintos, cada uno cerrado hacia afuera, y que no se meten unos en otros.
    piezas = np.unique(az)
    assert len(piezas) >= 12
    N = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]])
    C = V[F].mean(axis=1)
    caras = az[F[:, 0]]
    secciones = set()
    for a in piezas:
        sel = (caras == a) & (m["material"] != 2)
        d = (C[sel] - V[F[sel].ravel()].mean(axis=0)) * [1.0, 0.0, 1.0]
        assert ((N[sel] * d).sum(axis=1) > 0).mean() > 0.97
        P = V[az == a]
        secciones.add((round(float(np.ptp(P[:, 0])), 1), round(float(np.ptp(P[:, 2])), 1)))
        for b in piezas[piezas > a]:
            Q = V[az == b]
            if np.linalg.norm(P.mean(axis=0) - Q.mean(axis=0)) < 40.0:
                assert (Delaunay(Q).find_simplex(P) >= 0).mean() < 0.02
    assert len(secciones) == len(piezas)
    # Lo partido no es plano: sus fibras lo ondulan a lo largo.
    partida = m["material"] == 1
    n = N[partida] / np.linalg.norm(N[partida], axis=1, keepdims=True)
    assert np.degrees(np.arccos(np.clip(np.abs(n[:-1] * n[1:]).sum(axis=1), -1.0, 1.0))).mean() > 3.0


def _caja_pila(o):
    (cx, cy), (L_, A, _) = o.datos["centro"], o.datos["medidas"]
    return np.array([[cx - L_ / 2, cy - A / 2], [cx + L_ / 2, cy - A / 2], [cx + L_ / 2, cy + A / 2],
                     [cx - L_ / 2, cy + A / 2]])


def test_el_fogon_trae_sus_escenas_sin_tocar_las_tablas(lugares):
    import json
    from nudos import escenas as E, pasto as P
    l = lugares["fogon"]
    e = L.escenas_de(l)
    json.dumps(e)
    assert set(e["formas"]) == {"MIRAN", "FINOS", "ARBUSTOS"} and set(e["donde"]) == {"TAPADO", "PALOS"}
    assert len(e["formas"]["MIRAN"]) == len(l.tomas) and len(e["donde"]["PALOS"]) == 3
    aro, pila_ = e["donde"]["TAPADO"]
    assert min(math.hypot(*q) for q in aro) > L.FOGON_TAPADO * math.cos(math.pi / 16) - 1e-6
    assert np.allclose(pila_, _caja_pila(l.objeto("pila")))
    (x0, x1), (y0, y1), _ = e["formas"]["FINOS"]
    for t in l.tomas[1:]:
        m = U.camara_de(l, t)["mira"]
        assert x0 < m[0] < x1 and y0 < m[1] < y1, t.nombre
    assert all("fogon" not in T for T in (E.MIRAN, E.FINOS, E.ARBUSTOS, P.TAPADO, P.PALOS))


# --------------------------------------------------------------------------
# El almacén: el adujado
# --------------------------------------------------------------------------
def test_el_perchero_del_almacen_sus_amarres_y_sus_ganchos(lugares):
    from nudos.anfitrion import Cruz
    from nudos.spec import cargar
    l = lugares["almacen"]
    cruz = Cruz(cargar("amarre-cuadrado").anfitrion)
    r, sep = cruz.radio, cruz.zt - cruz.zb
    # Los dos palos clavados, parados, y la viga a 1,8 m delante de ellos, como un travesaño de la mesa.
    for k, s in enumerate((-1, 1)):
        p = l.objeto(f"perchero-{k + 1}").datos
        assert p["a"] == [s * L.PERCHERO_X, 0.0, 0.0] and p["b"][:2] == [s * L.PERCHERO_X, 0.0] and p["r"] == r
        assert p["b"][2] >= L.PERCHERO_ALTO + 20.0 - 1e-9
    v = l.objeto("viga").datos
    assert v["a"][1:] == v["b"][1:] == [-sep, L.PERCHERO_ALTO] and v["r"] == r
    assert v["a"][0] < -L.PERCHERO_X - 20 and v["b"][0] > L.PERCHERO_X + 20
    # Un amarre cuadrado en cada junta: solo giros, con el palo de la ficha en el palo y el otro en la viga.
    (nombre, slug, estilo, matrices), = l.copias
    assert slug == "amarre-cuadrado" and len(matrices) == 2
    for M, s in zip(matrices, (-1, 1)):
        _rigida(M)
        M = np.asarray(M)
        abajo = M[:3, :3] @ [0.0, 1.0, 0.0]          # el palo de abajo de la ficha va a lo largo de su y
        assert np.allclose(np.abs(abajo), [0, 0, 1]) and np.allclose(M[:3, :3] @ [0.0, 0.0, cruz.zb] + M[:3, 3],
                                                                       [s * L.PERCHERO_X, 0.0, L.PERCHERO_ALTO])
    # Los siete ganchos en S pasan por encima de la viga, sin entrar en ella, y no se tocan.
    ganchos = [l.objeto(f"gancho-{k + 1}").datos for k in range(len(L.GANCHOS_X))]
    assert len(L.GANCHOS_X) == len(L.ADUJAS) == 7
    for g, x in zip(ganchos, L.GANCHOS_X):
        P = np.asarray(g["puntos"])
        al_eje = np.hypot(P[:, 1] + sep, P[:, 2] - L.PERCHERO_ALTO)
        assert al_eje.min() >= r + g["r"] - 1e-6
        assert P[:, 2].max() == pytest.approx(L.PERCHERO_ALTO + r + g["r"], abs=0.01)
        assert np.allclose(P[:, 0], x)
    assert min(np.diff(L.GANCHOS_X)) > 2 * L.GANCHO_VIGA + 20
    # Debajo de los ganchos no hay nada: por ahí cae la aduja de la escena.
    for o in l.objetos:
        if o.tipo in ("modelo", "balde", "saco"):
            assert abs(o.datos["en"][0]) > max(L.GANCHOS_X) + 40, o.nombre
    assert l.focos["adujado"] == [float(v) for v in l.nudos[0][2]["ganchos"][L.ADUJA_FOCO]]


def test_el_toldo_del_almacen_en_sus_cuatro_palos(lugares):
    l = lugares["almacen"]
    d = l.objeto("toldo").datos
    m = L.malla_toldo(d)
    V, F = m["V"], m["F"]
    assert F.shape[1] == 4 and F.max() < len(V) and m["uv"].min() >= 0.0
    # Cada palo atraviesa la lona en su punta y sale lo que los de la tienda.
    palos = [l.objeto(f"palo-toldo-{k + 1}").datos for k in range(4)]
    for p in palos:
        x, y, z = p["b"]
        alto = L.TOLDO_ALTO[0] if y < 0 else L.TOLDO_ALTO[1]
        assert z == pytest.approx(alto + L.ESPIGA) and float(L.alto_del_toldo(d, x, y)) == pytest.approx(alto)
    assert np.allclose(V[:, 2], L.alto_del_toldo(d, V[:, 0], V[:, 1]))
    # Más alta adelante, para que el agua caiga atrás, y colgada en medio: lo más bajo, en el centro.
    assert V[V[:, 1] < -100, 2].mean() > V[V[:, 1] > 90, 2].mean()
    (x0, x1), (y0, y1) = L.TOLDO_LONA
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    assert sum(L.TOLDO_ALTO) / 2 - float(L.alto_del_toldo(d, cx, cy)) == pytest.approx(2 * L.TOLDO_COMBA)
    assert V[:, 2].min() == pytest.approx(float(L.alto_del_toldo(d, cx, y1)), abs=1.0)
    # Por encima de todo el perchero, con aire.
    debajo = (np.abs(V[:, 0]) < L.PERCHERO_X + 30) & (np.abs(V[:, 1]) < 10)
    assert V[debajo, 2].min() > l.objeto("perchero-1").datos["b"][2] + 3.0


def test_la_caja_del_almacen_con_el_farol_y_el_hacha(lugares):
    l = lugares["almacen"]
    caja, farol, hacha = (l.objeto(n).datos for n in ("caja", "farol", "hacha"))
    # La caja, en la tierra con sus pies, bajo el toldo, y lejos de los palos, del bidón y de donde cae la aduja.
    assert caja["modelo"] == L.CAJA and caja["en"][2] == L.CAJA_PIE
    E = _caja_en_planta(l.objeto("caja"))
    (x0, x1), (y0, y1) = L.TOLDO_LONA
    assert (E[:, 0] > x0).all() and (E[:, 0] < x1).all() and (E[:, 1] > y0).all() and (E[:, 1] < y1).all()
    for o in l.objetos:
        if o.tipo == "palo":
            assert _fuera_de_la_caja(o.datos["a"], E) > o.datos["r"] + 5.0, o.nombre
    B = _caja_en_planta(l.objeto("bidon"))
    assert min(_fuera_de_la_caja(p, E) for p in B) > 10.0 and min(_fuera_de_la_caja(p, B) for p in E) > 10.0
    assert np.abs(E[:, 0]).min() > max(L.GANCHOS_X) + 40
    # En su tapa, en el marco de la caja: el farol parado y el hacha acostada de plano, sin tocarse ni pasar de la
    # orilla, y lejos de la grapa del pestillo.
    o, Rc = np.asarray(caja["en"]), L._giro_de_modelo(caja["giro"], 0.0)
    ax, ay = L.CAJA_TAPA_MEDIA
    (gx0, gx1), (gy0, gy1) = L.CAJA_GRAPA

    def en_la_tapa(P):
        Q = (np.asarray(P) - o) @ Rc
        assert (np.abs(Q[:, 0]) < ax - 1.0).all() and (np.abs(Q[:, 1]) < ay - 1.0).all()
        assert ((Q[:, 0] < gx0 - 2.0) | (Q[:, 0] > gx1 + 2.0) | (Q[:, 1] > gy1 + 2.0)).all()
        return Q

    assert farol["modelo"] == L.LANTERN and farol["en"][2] == pytest.approx(L.CAJA_PIE + L.CAJA_TAPA)
    (fx0, fx1), (fy0, fy1), _ = L.CAJAS[L.LANTERN]
    Rf = L._giro_de_modelo(farol["giro"], 0.0)
    F = en_la_tapa([Rf @ [x, y, 0.0] + farol["en"] for x in (fx0, fx1) for y in (fy0, fy1)])
    assert hacha["modelo"] == L.HACHA and hacha["vuelca"] == 90.0
    Rh = L._giro_de_modelo(hacha["giro"], hacha["inclina"], hacha["vuelca"])
    assert np.allclose(Rh @ [1.0, 0.0, 0.0], [0.0, 0.0, -1.0])     # la cara de la hoja, abajo
    H = np.array([Rh @ [x, y, z] + hacha["en"] for x in L.HACHA_CAJA[0] for y in L.HACHA_CAJA[1]
                  for z in L.HACHA_CAJA[2]])
    assert H[:, 2].min() == pytest.approx(L.CAJA_PIE + L.CAJA_TAPA)
    Hq = en_la_tapa(H)
    assert F[:, 0].max() + 5.0 < Hq[:, 0].min()


def _densa(P, n=10):
    """La línea P con n puntos por tramo: para medir distancias a ella sin el error de sus vértices."""
    P = np.asarray(P, float)
    t = np.linspace(0.0, 1.0, n, endpoint=False)[:, None]
    return np.concatenate([a + (b - a) * t for a, b in zip(P[:-1], P[1:])] + [P[-1:]])


def _cruces_en_la_mesa(Y, h):
    """Los cruces de la aduja Y sobre la mesa: dónde va cada pasada a lo largo de la cuerda y si la primera va encima."""
    from nudos.plantillas.adujado import buscar_en_la_mesa
    c, a = buscar_en_la_mesa(Y, h)
    return np.array([(cr.sa, cr.sb, za > zb) for cr, (za, zb) in zip(c, a)], float)


def test_la_aduja_del_almacen_en_manojo():
    from scipy.spatial import cKDTree
    X0, h = L.aduja_de_la_ficha()
    X = L.aduja_en_manojo(X0)
    # La misma cuerda de la ficha, sin cortar ni saltos.
    assert X.shape == X0.shape and np.linalg.norm(np.diff(X, axis=0), axis=1).max() < 2 * h
    # Más angosta: los senos van juntos, cuerda contra cuerda, y no abiertos.
    assert np.ptp(X[:, 1]) < 0.8 * np.ptp(X0[:, 1]) and np.ptp(X[:, 0]) < 0.9 * np.ptp(X0[:, 0])
    # El seno que abraza la aduja (lo último de la cuerda) no sale por los costados, junto a las vueltas: en la ficha
    # sale más de dos cuerdas, como una oreja.
    final = np.arange(len(X)) >= int(0.85 * len(X))

    def sale(Y):
        cerca = (Y[:, 0] > 1.0) & (Y[:, 0] < 5.0)
        return np.abs(Y[cerca & final, 1]).max() - np.abs(Y[cerca & ~final, 1]).max()
    assert sale(X0) > 2.0 and sale(X) < 0.2
    # Ninguna cuerda entra en otra.
    pares = cKDTree(X).query_pairs(0.9, output_type="ndarray")
    assert not len(pares[np.abs(pares[:, 0] - pares[:, 1]) > 30])
    # Los mismos cruces que la ficha, cada uno con lo mismo encima y debajo.
    c0, c1 = _cruces_en_la_mesa(X0, h), _cruces_en_la_mesa(X, h)
    assert len(c0) == len(c1)
    d = np.abs(c0[:, None, 0] - c1[None, :, 0]) + np.abs(c0[:, None, 1] - c1[None, :, 1])
    k = d.argmin(axis=1)
    assert len(set(k.tolist())) == len(c0) and d[np.arange(len(c0)), k].max() < 10.0
    assert np.array_equal(c0[:, 2], c1[k, 2])


def test_las_adujas_cuelgan_de_sus_ganchos(preparado):
    from scipy.spatial import cKDTree
    l, datos, _, copias = preparado("almacen")
    X, h = L.aduja_de_la_ficha()
    p = l.nudos[0][2]
    r_alambre = L.GANCHO[1]
    viga = l.objeto("viga").datos
    # De nylon de colores, de cabuya y de mecate, unas más gruesas que otras; la del medio, la de la escena.
    assert list(zip(p["estilos"], p["gruesos"])) == list(L.ADUJAS)
    assert {"cabuya", "mecate"} <= set(p["estilos"]) and len(set(p["gruesos"])) > 2
    assert (p["estilos"][L.ADUJA_FOCO], p["gruesos"][L.ADUJA_FOCO]) == ("real", 1.0)
    puestas = []
    for k, (W, rc, estilo, grueso) in enumerate(zip(p["ganchos"], p["radios"], p["estilos"], p["gruesos"])):
        c = copias[f"aduja-{k + 1}"]
        o = next(o for o in datos["objetos"] if o["nombre"] == f"aduja-{k + 1}")
        assert o["estilo"] == estilo
        M = c.M.reshape(4, 4)
        _rigida(M, grueso)
        P = c.X @ M[:3, :3].T + M[:3, 3]
        W = np.asarray(W)
        # El gancho de una cuerda más gruesa que la de la ficha es más grande, en proporción.
        assert rc == pytest.approx(L.GANCHO_VIGA * max(1.0, grueso))
        # Se apoya en el alambre, sin entrar en él: los senos, juntos en lo más bajo de la curva de abajo.
        alambre = _densa(l.objeto(f"gancho-{k + 1}").datos["puntos"])
        assert cKDTree(alambre).query(P)[0].min() == pytest.approx(r_alambre + 0.5 * grueso, abs=0.03)
        assert P[:, 2].max() < W[2] + 0.5 * rc
        # Cuelga derecha, con su centro debajo del gancho, y no toca la viga.
        assert np.hypot(*(P.mean(axis=0)[:2] - W[:2])) < 1.5 * grueso
        assert np.hypot(P[:, 1] - viga["a"][1], P[:, 2] - viga["a"][2]).min() > viga["r"] + 0.5 * grueso
        # La misma cuerda que la ficha, sin cortar, y que no se atraviesa a sí misma.
        assert len(c.X) == len(X)
        pares = cKDTree(c.X).query_pairs(0.9, output_type="ndarray")
        assert not len(pares[np.abs(pares[:, 0] - pares[:, 1]) > 30])
        puestas.append(P)
    # Ninguna toca a la de al lado.
    for A, B in zip(puestas, puestas[1:]):
        assert A[:, 0].max() + 1.0 < B[:, 0].min()


def test_el_almacen_trae_sus_escenas_sin_tocar_las_tablas(lugares):
    import json
    from nudos import escenas as E, pasto as P
    l = lugares["almacen"]
    e = L.escenas_de(l)
    json.dumps(e)
    assert set(e["formas"]) == {"MIRAN", "FINOS", "ARBUSTOS"} and set(e["donde"]) == {"TAPADO"}
    assert len(e["formas"]["MIRAN"]) == len(l.tomas)
    (x0, x1), (y0, y1), _ = e["formas"]["FINOS"]
    for t in l.tomas[1:]:
        m = U.camara_de(l, t)["mira"]
        assert x0 < m[0] < x1 and y0 < m[1] < y1, t.nombre
    # El sol da en el frente del perchero, donde cuelgan las adujas.
    assert U.sol_en_planta(l)[1] < -0.3
    assert all("almacen" not in T for T in (E.MIRAN, E.FINOS, E.ARBUSTOS, P.TAPADO, P.PALOS))


# --------------------------------------------------------------------------
# El arroyo
# --------------------------------------------------------------------------
def test_el_cauce_del_arroyo(monkeypatch):
    from nudos import pasto as P
    x, y = np.meshgrid(np.linspace(-1000.0, 1000.0, 401), np.linspace(-1000.0, 1000.0, 401))
    z = L.hondo_del_cauce(x, y)
    assert z.max() <= 0.0
    # En el puente: 40 cm de hondo en el medio (con lo disparejo del lecho). A lo largo, el cauce va de una orilla a la
    # otra donde dice el ancho de cada una.
    assert float(L.medio_del_cauce(0.0)[0]) == 0.0
    assert -float(L.hondo_del_cauce(0.0, 0.0)) == pytest.approx(L.CAUCE[1], abs=L.CAUCE_DISPAREJO[0])
    ys = np.linspace(-200.0, 200.0, 4001)
    for x0 in (-400.0, -200.0, 0.0, 200.0, 400.0):
        h = L.hondo_del_cauce(np.full_like(ys, x0), ys)
        yc = float(L.medio_del_cauce(x0)[0])
        cauce, agua = ys[h < -0.01], ys[h < L.AGUA_Z]
        for borde, lado in ((cauce.max(), 1), (cauce.min(), -1)):
            assert abs(borde - yc) == pytest.approx(float(L.ancho_del_cauce(x0, lado)), rel=L.CAUCE_DISPAREJO[1] + 0.01)
        # Unos 60 a 95 cm de agua, en el medio del cauce.
        assert 75.0 < agua.max() - agua.min() < 120.0 and agua.min() > cauce.min() and agua.max() < cauce.max()
        # Las orillas, suaves sobre el agua: unos 20 a 30°, con un escalón más empinado junto al agua.
        g = np.degrees(np.arctan(np.abs(np.gradient(h, ys))))
        sobre = (h > L.AGUA_Z) & (h < -0.5)
        assert g[sobre].mean() < 30.0 and g[sobre].max() < 50.0
    # Serpentea, cada orilla con su ancho y distinto a lo largo, y se acaba lejos del centro.
    xs = np.linspace(-600.0, 600.0, 1201)
    assert np.ptp(L.medio_del_cauce(xs)[0]) > 120.0
    for lado in (-1, 1):
        w = L.ancho_del_cauce(xs, lado)
        assert np.ptp(w) / w.mean() > 0.3
    assert np.abs(L.ancho_del_cauce(xs, 1) - L.ancho_del_cauce(xs, -1)).max() > 20.0
    assert np.all(z[np.hypot(x, y) > L.CAUCE_FIN[1]] == 0.0)
    # El balde, en la tierra plana: la orilla no le pasa por debajo de la boca.
    f = np.linspace(0.0, 2 * np.pi, 144, endpoint=False)
    r = max(p[0] for p in L.BALDE) + 5.0
    assert np.all(L.hondo_del_cauce(L.BALDE_ARROYO[0] + r * np.cos(f), L.BALDE_ARROYO[1] + r * np.sin(f)) == 0.0)
    # Lo que tapa el cauce: polígonos convexos en contra del reloj (como los pide nudos/pasto.py), que cubren el agua y
    # la orilla de tierra, todo lo que baja más de 2 d; más afuera, el pasto llega al borde.
    T = L.tapado_del_cauce()
    for Q in T:
        e = np.roll(np.asarray(Q), -1, axis=0) - np.asarray(Q)
        assert np.all(e[:, 0] * np.roll(e, -1, axis=0)[:, 1] - e[:, 1] * np.roll(e, -1, axis=0)[:, 0] > 0)
    monkeypatch.setitem(P.TAPADO, "arroyo", T)
    assert P.tapado("arroyo", x[z < -2.0], y[z < -2.0], 0.0).all()
    afuera = (L._en_el_cauce(x, y)[0] > 1.02) & (np.hypot(x, y) < L.CAUCE_FIN[0])    # donde el cauce no se acaba todavía
    assert not P.tapado("arroyo", x[afuera], y[afuera], 0.0).any()


def test_las_piedras_del_arroyo():
    p = L.piedras_del_arroyo()
    assert p == L.piedras_del_arroyo() and len(p) == sum(g[0] for g in L.PIEDRAS_ARROYO)
    X = np.array([q[1:5] for q in p])
    r = 125.0 * X[:, 3]
    # Ninguna encima de otra, ni junto al balde, ni en los durmientes; y hundidas en lo que hay debajo.
    d = np.hypot(X[:, None, 0] - X[None, :, 0], X[:, None, 1] - X[None, :, 1]) - r[:, None] - r[None, :]
    assert (d + np.eye(len(X)) * 99).min() > 0.0
    assert np.all(np.hypot(X[:, 0] - L.BALDE_ARROYO[0], X[:, 1] - L.BALDE_ARROYO[1]) > L.PIEDRAS_LEJOS[1] + r)
    cerca = np.abs(X[:, 0]) < L.LARGUERO[0] + L.LARGUERO[2] + L.DURMIENTE[1] / 2
    assert not np.any(cerca & (np.abs(X[:, 1]) > L.DURMIENTE[2] - 35.0))
    h = L.hondo_del_cauce(X[:, 0], X[:, 1])
    assert np.all(X[:, 2] < h)
    # Unas en el agua (bajo AGUA_Z), otras en la orilla y otras en el pasto.
    assert (h < L.AGUA_Z).sum() >= 16 and ((h > L.AGUA_Z) & (h < -1.0)).sum() >= 4 and (h == 0.0).sum() >= 3


def test_la_sardina():
    largo = 8.0
    p = L.malla_pez(largo, 0.3, 0.05)
    V, F = p["V"], p["F"]
    assert F.shape[1] == 3 and F.min() == 0 and F.max() == len(V) - 1
    assert all(p[k].shape == (len(V),) for k in ("lomo", "aleta", "ojo", "mancha"))
    area = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) / 2
    assert area.min() > 1e-5
    # La trompa en el origen y la cola hacia −x, con la horquilla; alta y aplastada de lado.
    assert V[:, 0].max() == 0.0 and -1.05 * largo < V[:, 0].min() < -0.95 * largo
    cuerpo = p["aleta"] == 0
    assert 1.9 * L.PEZ[1] * largo < np.ptp(V[cuerpo, 2]) < 2.05 * L.PEZ[1] * largo
    cola = (p["aleta"] == 1) & (V[:, 0] < -0.9 * largo)
    assert np.abs(V[cola, 2]).max() > 0.8 * L.PEZ[1] * largo and np.ptp(V[:, 1]) < 0.25 * largo
    # El ojo a cada lado de la cabeza, y la mancha de la cola atrás.
    ojo = p["ojo"] > 0.3
    assert np.any(ojo & (V[:, 1] > 0)) and np.any(ojo & (V[:, 1] < 0)) and np.all(V[ojo, 0] > -0.15 * largo)
    assert np.all(-V[p["mancha"] > 0.5, 0] / largo > 0.2)


def test_el_cardumen():
    p = L.peces_del_arroyo()
    assert p == L.peces_del_arroyo() and len(p) == L.PECES[0]
    X = np.array(p)
    # Juntas en el agua de la toma, cerca de la superficie y lejos del lecho, contra la corriente (hacia −x) y casi
    # parejas; de 6,4 a 8,4 cm, no más grandes que una sardina.
    assert np.all((X[:, 0] >= L.PECES[1][0]) & (X[:, 0] <= L.PECES[1][1])) and np.ptp(X[:, 1]) < 60.0
    assert np.all((X[:, 4] >= 8.0) & (X[:, 4] <= 10.5))
    fondo = L.hondo_del_cauce(X[:, 0], X[:, 1])
    alto = L.PEZ[1] * X[:, 4]
    lejos, h0, h1 = L.PECES_ALTO
    assert np.all(X[:, 2] - alto >= fondo + lejos - 1e-9)
    assert np.all((X[:, 2] + alto <= L.AGUA_Z - h0 + 1e-9) & (X[:, 2] + alto >= L.AGUA_Z - h1 - 1e-9))
    rumbo = (X[:, 3] - 180.0 + 180.0) % 360.0 - 180.0
    assert np.all(np.abs(rumbo) < 40.0) and np.ptp(rumbo) < 30.0
    # Tres van de lado, con el costado de la orilla de adelante hacia arriba.
    ladeo = X[:, 7]
    assert (ladeo > 0).sum() == L.PECES_LADEO[0] and np.all((ladeo == 0) | (ladeo >= L.PECES_LADEO[1][0]))
    # Lejos de las piedras y una de otra.
    for _, x, y, _, e, _ in L.piedras_del_arroyo():
        assert np.all(np.hypot(X[:, 0] - x, X[:, 1] - y) > 125.0 * e + X[:, 4] - 1e-9)
    d = np.hypot(X[:, None, 0] - X[None, :, 0], X[:, None, 1] - X[None, :, 1]) + np.eye(len(X)) * 99
    assert d.min() > 1.3 * L.PECES[2][0]
    m = L.malla_peces()
    assert m["F"].max() == len(m["V"]) - 1 and len(m["V"]) == len(p) * len(L.malla_pez()["V"])
    # Todo bajo el agua, con lo hondo del agua donde nada cada una (el turbio del agua, en Blender).
    assert m["V"][:, 2].max() < L.AGUA_Z - 1.0
    n = len(L.malla_pez()["V"])
    for i, q in enumerate(p):
        s = slice(i * n, (i + 1) * n)
        assert np.allclose(m["hondo"][s], L.AGUA_Z - L.hondo_del_cauce(q[0], q[1]))
        # Del vientre al lomo, inclinado lo que va de lado: el lomo, lejos de la orilla de adelante (+y, con el rumbo
        # contra la corriente), y el costado de esa orilla hacia arriba.
        V, cuerpo = m["V"][s], (m["aleta"][s] == 0) & (np.arange(n) > 0)     # sin la punta de la trompa
        eje = V[cuerpo & (m["lomo"][s] > 0.95)].mean(0) - V[cuerpo & (m["lomo"][s] < -0.95)].mean(0)
        assert math.degrees(math.acos(eje[2] / np.linalg.norm(eje))) == pytest.approx(q[7], abs=1.0)
        g = math.radians(q[3])
        assert q[7] == 0 or eje[:2] @ [math.sin(g), -math.cos(g)] > 0


@pytest.mark.parametrize("toma, px", [("lugares-arroyo-agua", 80.0), ("lugares-arroyo-peces", 150.0)])
def test_el_cardumen_se_ve_en_las_tomas_del_agua(lugares, toma, px):
    """Desde las tomas del agua y de los peces se ve cada sardina entera: dentro del cuadro (16:9, el fov es el
    vertical), sin la tierra de la orilla en medio (más baja, la orilla de adelante las tapaba) y de buen tamaño."""
    t = next(t for t in lugares["arroyo"].tomas if t.nombre == toma)
    pos, mira = np.array(t.camara["pos"], float), np.array(t.camara["mira"], float)
    f = (mira - pos) / np.linalg.norm(mira - pos)
    r = np.cross(f, [0.0, 0.0, 1.0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    k = math.tan(math.radians(t.fov / 2))
    for x, y, z, rumbo, largo, *_ in L.peces_del_arroyo():
        g = math.radians(rumbo)
        for s in (-0.5, 0.5):
            p = np.array([x + s * largo * math.cos(g), y + s * largo * math.sin(g), z]) - pos
            d = p @ f
            assert abs(p @ r) / d < 0.9 * k * 16 / 9 and abs(p @ u) / d < 0.9 * k
            R = pos[None] + np.linspace(0.0, 0.98, 300)[:, None] * p[None]
            assert np.all(R[:, 2] > L.hondo_del_cauce(R[:, 0], R[:, 1]) + 0.5)
        # Su largo en píxeles, en 1080.
        assert largo / d / k * 540 > px


def test_las_plantas_del_arroyo(lugares):
    p = L.plantas_del_arroyo()
    assert p == L.plantas_del_arroyo()
    cuantas = {c: n for c, n, *_ in L.PLANTAS_ORILLA}
    assert {c: sum(q[0] == c for q in p) for c in cuantas} == cuantas
    radio = {c: r for c, *_, r in L.PLANTAS_ORILLA}
    X = np.array([q[1:6] for q in p])
    r = np.array([radio[q[0]] for q in p]) * X[:, 4]
    # En las orillas, sobre el agua y con su pie en la tierra; en las dos, también sobre el borde del pasto de adelante.
    yc = L.medio_del_cauce(X[:, 0])[0]
    lado = np.where(X[:, 1] > yc, 1, -1)
    assert np.all(X[:, 2] == L.hondo_del_cauce(X[:, 0], X[:, 1]) - 1.0) and np.all(X[:, 2] > L.AGUA_Z + 1.0)
    assert (lado > 0).sum() >= 15 and ((lado < 0) & (X[:, 0] > L.PLANTAS_VISTA[1])).sum() >= 8
    assert ((X[:, 2] > -1.5) & (lado < 0)).sum() >= 3
    # Lejos del puente y del balde, fuera de lo que miran las tomas de cerca, y no nacen en una piedra ni en otra planta.
    assert np.all(np.abs(X[:, 0]) >= L.PLANTAS_LEJOS[0]) and np.all(np.abs(X[:, 0]) <= L.PLANTAS_LEJOS[2])
    b = L.BALDE_ARROYO
    assert np.all(np.hypot(X[:, 0] - b[0], X[:, 1] - b[1]) >= L.PLANTAS_LEJOS[1] + r)
    assert not np.any((lado < 0) & (X[:, 0] >= L.PLANTAS_VISTA[0]) & (X[:, 0] <= L.PLANTAS_VISTA[1]))
    for _, x, y, _, e, _ in L.piedras_del_arroyo():
        assert np.all(np.hypot(X[:, 0] - x, X[:, 1] - y) >= 125.0 * e + 4.0)
    d = np.hypot(X[:, None, 0] - X[None, :, 0], X[:, None, 1] - X[None, :, 1]) + np.eye(len(X)) * 999
    assert np.all(d >= 0.45 * (r[:, None] + r[None, :]))
    # Van en el lugar, con el cardumen; la toma de las plantas mira las de enfrente.
    l = lugares["arroyo"]
    assert len(l.objeto("plantas").datos["plantas"]) == len(p) and l.objeto("peces").tipo == "peces"
    t = next(t for t in l.tomas if t.nombre == "lugares-arroyo-plantas")
    m = t.camara["mira"]
    assert any(math.hypot(q[1] - m[0], q[2] - m[1]) < 40.0 for q in p)


def test_el_agua_del_arroyo():
    m = L.malla_agua()
    V, F, uv = m["V"], m["F"], m["uv"]
    assert F.shape[1] == 4 and F.max() < len(V) and np.allclose(V[:, 2], L.AGUA_Z)
    # Más ancha que el agua: en sus orillas, la barranca está más alta y la tapa.
    yc = L.medio_del_cauce(V[:, 0])[0]
    lado = np.where(V[:, 1] >= yc, 1, -1)
    orilla = np.abs(V[:, 1] - yc) >= 0.89 * np.where(lado > 0, L.ancho_del_cauce(V[:, 0], 1), L.ancho_del_cauce(V[:, 0], -1))
    assert np.all(L.hondo_del_cauce(V[orilla, 0], V[orilla, 1]) > L.AGUA_Z + 5.0)
    # Su uv, en d: a lo largo del cauce desde el puente, y a lo ancho desde el medio.
    largo = uv.reshape(-1, 25, 2)[:, 0, 0]
    assert np.all(np.diff(largo) > 3.9) and float(np.interp(0.0, V.reshape(-1, 25, 3)[:, 0, 0], largo)) == 0.0
    assert np.allclose(uv[:, 1], V[:, 1] - yc)
    # Lo hondo del agua, para lo turbio: unos 20 cm en el medio y nada bajo la orilla.
    hondo = m["hondo"].reshape(-1, 25)
    assert np.all(hondo >= 0.0) and np.all(hondo[orilla.reshape(-1, 25)] == 0.0)
    cerca = np.abs(V.reshape(-1, 25, 3)[:, 12, 0]) < L.CAUCE_FIN[0]
    assert np.all((hondo[cerca, 12] > 18.0) & (hondo[cerca, 12] < 32.0))
    # Lo que ve del cielo, para su reflejo: bajo el puente, casi nada desde arriba; en el agua de las sardinas, todo
    # desde arriba, y de lado la orilla del fondo le tapa más junto a ella que en el medio.
    bajo, alto = m["cielo_bajo"], m["cielo_alto"]
    assert np.all((bajo >= 0.0) & (bajo <= 1.0) & (alto >= 0.0) & (alto <= 1.0))
    agua = m["hondo"] > 0.0
    u = (V[:, 1] - yc) / np.where(lado > 0, L.ancho_del_cauce(V[:, 0], 1), L.ancho_del_cauce(V[:, 0], -1))
    puente = agua & (np.abs(V[:, 0]) < 40.0) & (np.abs(u) < 0.3)
    assert puente.sum() > 50 and alto[puente].mean() < 0.3
    peces = agua & (V[:, 0] > L.PECES[1][0]) & (V[:, 0] < L.PECES[1][1])
    assert alto[peces & (np.abs(u) < 0.3)].min() > 0.9
    assert bajo[peces & (u > 0.3)].mean() < bajo[peces & (np.abs(u) < 0.1)].mean() - 0.2


def test_las_piedras_de_la_orilla_del_fondo(lugares):
    """Unas piedras sueltas más en la orilla del fondo, frente a la toma del agua, aparte de las del arroyo: no cambian
    dónde nadan las sardinas ni dónde nacen las plantas."""
    p = L.piedras_del_fondo()
    cuantas, (x0, x1), (v0, v1), (e0, e1), _ = L.PIEDRAS_FONDO
    assert p == L.piedras_del_fondo() and len(p) == cuantas
    assert len(L.piedras_del_arroyo()) == sum(g[0] for g in L.PIEDRAS_ARROYO)
    X = np.array([q[1:5] for q in p])
    u = (X[:, 1] - L.medio_del_cauce(X[:, 0])[0]) / L.ancho_del_cauce(X[:, 0], 1)
    assert np.all((X[:, 0] >= x0) & (X[:, 0] <= x1) & (u >= v0) & (u <= v1) & (X[:, 3] >= e0) & (X[:, 3] <= e1))
    r = 125.0 * X[:, 3]
    otras = [(q[1], q[2], 125.0 * q[4]) for q in L.piedras_del_arroyo()] + [(x, y, rr) for (x, y, *_), rr in zip(X, r)]
    radio = {c: rr for c, *_, rr in L.PLANTAS_ORILLA}
    for (x, y, *_), rr in zip(X, r):
        assert all(math.hypot(x - a, y - b) >= rr + c + 4.0 for a, b, c in otras if (a, b) != (x, y))
        assert all(math.hypot(x - q[1], y - q[2]) >= rr + 0.5 * radio[q[0]] * q[5] for q in L.plantas_del_arroyo())
        assert all(math.hypot(x - q[0], y - q[1]) >= rr + q[4] for q in L.peces_del_arroyo())
    # Se ven en la toma del agua, y van en el lugar.
    t = next(t for t in lugares["arroyo"].tomas if t.nombre == "lugares-arroyo-agua")
    pos, mira = np.array(t.camara["pos"], float), np.array(t.camara["mira"], float)
    f = (mira - pos) / np.linalg.norm(mira - pos)
    der = np.cross(f, [0.0, 0.0, 1.0])
    der /= np.linalg.norm(der)
    arriba, k = np.cross(der, f), math.tan(math.radians(t.fov / 2))
    for q in X[:, :3] - pos:
        assert abs(q @ der) / (q @ f) < k * 16 / 9 and abs(q @ arriba) / (q @ f) < k
    l = lugares["arroyo"]
    assert [l.objeto(f"piedra-fondo-{k + 1}").datos["en"] for k in range(cuantas)] == [list(q[1:4]) for q in p]


def test_el_puente_del_arroyo(lugares):
    from nudos.anfitrion import Cruz
    from nudos.spec import cargar
    l = lugares["arroyo"]
    rd, ld, yd = L.DURMIENTE
    rl, ll, xl = L.LARGUERO
    # Un durmiente en cada orilla, en la tierra plana, y los dos largueros encima, de una orilla a la otra.
    for k, s in enumerate((-1, 1)):
        d = l.objeto(f"durmiente-{k + 1}").datos
        assert d["a"][1:] == d["b"][1:] == [s * yd, rd]
        X_, Y_ = np.meshgrid(np.linspace(d["a"][0], d["b"][0], 40), s * yd + np.linspace(-rd, rd, 7))
        assert np.all(L.hondo_del_cauce(X_, Y_) == 0.0)
        p = l.objeto(f"larguero-{k + 1}").datos
        assert p["a"][0] == p["b"][0] == s * xl and p["a"][2] == p["b"][2] == 2 * rd + rl and p["r"] == rl
        assert p["a"][1] < -yd - 20.0 and p["b"][1] > yd + 20.0
    # El piso: palitos de través sobre los dos largueros, con su hueco, de un durmiente al otro.
    piso = L.palitos_del_piso()
    palitos = [l.objeto(f"piso-{k + 1:02d}").datos for k in range(len(piso))]
    assert len(piso) > 40 and not any(o.nombre == f"piso-{len(piso) + 1:02d}" for o in l.objetos)
    for d, q in zip(palitos, piso):
        assert d["a"][1:] == d["b"][1:] == [q["y"], 2 * rd + 2 * rl + q["r"]]
        assert d["a"][0] < -xl - rl - 3.0 and d["b"][0] > xl + rl + 3.0
    huecos = [q["y"] - q["r"] - p["y"] - p["r"] for p, q in zip(piso, piso[1:])]
    assert min(huecos) >= L.PISO[1][0] - 1e-9 and max(huecos) <= L.PISO[1][1] + 1e-9
    assert -L.PISO[3] <= piso[0]["y"] - piso[0]["r"] and piso[-1]["y"] + piso[-1]["r"] <= L.PISO[3]
    assert piso[0]["y"] < -yd and piso[-1]["y"] > yd
    # La baranda: cuatro palos clavados en las orillas, afuera del piso, y el pasamanos de cada lado por dentro de sus
    # palos, atado a cada uno con la copia del amarre cuadrado.
    cruz = Cruz(cargar("amarre-cuadrado").anfitrion)
    alto = L.BARANDA[0]
    (_, slug, _, matrices), = l.copias
    assert slug == "amarre-cuadrado" and len(matrices) == 4 + 2     # las dos últimas, las del palo del balde
    palos = []
    for k, s in enumerate((-1, 1)):
        pas = l.objeto(f"pasamanos-{k + 1}").datos
        assert pas["a"][2] == pas["b"][2] == alto and pas["r"] == cruz.radio and pas["a"][0] == pas["b"][0]
        for j in (1, 2):
            b = l.objeto(f"baranda-{k + 1}-{j}").datos
            palos.append(b)
            assert b["a"][2] == 0.0 and b["a"][:2] == b["b"][:2] and b["b"][2] > alto + 10.0 and b["r"] == cruz.radio
            assert abs(b["a"][0]) - cruz.radio > xl + rl and abs(b["a"][1]) - cruz.radio > piso[-1]["y"] + piso[-1]["r"]
            assert abs(b["a"][1]) - cruz.radio > yd + rd and float(L.hondo_del_cauce(*b["a"][:2])) == 0.0
            assert abs(b["a"][0]) - abs(pas["a"][0]) == pytest.approx(cruz.zt - cruz.zb)
            assert pas["a"][1] < b["a"][1] < pas["b"][1]
    for M in matrices[:4]:
        _rigida(M)
        M = np.asarray(M)
        assert np.allclose(np.abs(M[:3, :3] @ [0.0, 1.0, 0.0]), [0, 0, 1])     # el palo de la ficha, parado
        assert np.allclose(np.abs(M[:3, :3] @ [1.0, 0.0, 0.0]), [0, 1, 0])     # el otro, a lo largo del pasamanos
        eje = M[:3, :3] @ [0.0, 0.0, cruz.zb] + M[:3, 3]
        assert eje[2] == pytest.approx(alto) and sum(np.allclose(eje[:2], b["a"][:2]) for b in palos) == 1
        pas = M[:3, :3] @ [0.0, 0.0, cruz.zt] + M[:3, 3]
        assert any(pas[0] == pytest.approx(l.objeto(f"pasamanos-{k}").datos["a"][0]) for k in (1, 2))


def test_el_palo_del_balde_va_atado_a_los_dos_pasamanos(lugares):
    """Gabriel (23 dic): «Sí, ponlo»: el palo de donde cuelga la cuerda, para que el balde suba derecho."""
    from scipy.spatial import cKDTree
    from nudos.anfitrion import Cruz
    from nudos.spec import cargar
    l = lugares["arroyo"]
    cruz = Cruz(cargar("amarre-cuadrado").anfitrion)
    d = l.objeto("palo-balde").datos
    a, b = np.asarray(d["a"]), np.asarray(d["b"])
    u = (b - a) / np.linalg.norm(b - a)
    # Apoyado en los dos pasamanos, y su punta pasa del balde: la cuerda que cuelga por delante queda encima de su centro.
    assert a[2] == b[2] == pytest.approx(L.BARANDA[0] + 2 * cruz.radio) and d["r"] == cruz.radio
    c = np.array(L.BALDE_ARROYO)
    assert a[0] < c[0] - 5.0 and b[0] > l.objeto("pasamanos-2").datos["a"][0] + 10.0
    assert (a + (c[0] - a[0]) / u[0] * u)[1] - d["r"] - 0.55 == pytest.approx(c[1])
    # Un amarre cuadrado en cada pasamanos, sin espejo; ninguno toca otro ni entra en la madera.
    X, _ = _apretado("amarre-cuadrado")
    Ms = np.asarray(l.copias[0][3])
    C = [X @ M[:3, :3].T + M[:3, 3] for M in Ms]
    for k, s in ((4, -1), (5, 1)):
        _rigida(Ms[k])
        cruce = Ms[k][:3, :3] @ [0.0, 0.0, cruz.zb] + Ms[k][:3, 3]
        assert cruce[0] == pytest.approx(l.objeto("pasamanos-1" if s < 0 else "pasamanos-2").datos["a"][0])
        assert np.linalg.norm(np.cross(cruce + [0, 0, 2 * cruz.radio] - a, u)) < 1e-6
        assert min(cKDTree(C[j]).query(C[k])[0].min() for j in range(6) if j != k) > 0.93
        assert np.linalg.norm(np.cross(C[k] - a, u), axis=1).min() > d["r"] + 0.3
    # Las dos ramitas nacen en el palo, una a cada lado de la cuerda, y se abren hacia la punta.
    for k, s in ((1, -1), (2, 1)):
        r = l.objeto(f"ramita-{k}").datos
        p, q = np.asarray(r["a"]), np.asarray(r["b"])
        assert np.linalg.norm(np.cross(p - a, u)) < 1e-9 and q[2] > a[2] + d["r"] + 2.5
        assert 1.0 < s * (p[0] - c[0]) - r["r"] + 0.5 < 2.0 and s * (q[0] - p[0]) > 0.5


def test_el_amarre_del_piso_del_puente():
    from scipy.spatial import cKDTree
    piso = L.palitos_del_piso()
    rd, ld, yd = L.DURMIENTE
    rl, _, xl = L.LARGUERO
    rc = L.PISO_CORDEL[0] / 2
    zb = 2 * rd + rl
    huecos = [(p["y"] + p["r"] + q["y"] - q["r"]) / 2 for p, q in zip(piso, piso[1:])]
    en_durmiente = [h for h in huecos if min(abs(h - yd), abs(h + yd)) <= L.PISO_CORDEL[2]]
    assert 0 < len(en_durmiente) < 6
    for s in (-1, 1):
        X = L.amarre_de_piso(s, piso)
        # No entra en los palitos, ni en el larguero, ni en los durmientes, ni en sí mismo.
        for p in piso:
            k = (X[:, 0] > p["x"][0]) & (X[:, 0] < p["x"][1])
            assert np.hypot(X[k, 1] - p["y"], X[k, 2] - p["z"]).min() >= p["r"] + rc - 1e-6
        assert np.hypot(X[:, 0] - s * xl, X[:, 2] - zb).min() >= rl + rc - 1e-6
        for t in (-1, 1):
            k = np.abs(X[:, 0]) < ld / 2
            assert np.hypot(X[k, 1] - t * yd, X[k, 2] - rd).min() >= rd + rc - 1e-6
        pares = cKDTree(X).query_pairs(2 * rc - 0.02, output_type="ndarray")
        assert not len(pares[np.abs(pares[:, 0] - pares[:, 1]) > 12])
        # Pasa por encima de cada palito, sobre el larguero; y entre uno y el siguiente rodea el larguero por debajo,
        # salvo donde se apoya en un durmiente.
        for p in piso:
            k = (np.abs(X[:, 1] - p["y"]) < 0.3) & (np.abs(X[:, 0] - s * xl) < rl)
            assert (X[k, 2] > p["z"] + p["r"]).any()
        debajo = X[X[:, 2] < zb - rl, 1]
        rodea = [h for h in huecos if (np.abs(debajo - h) < 1.5).any()]
        assert sorted(rodea + en_durmiente) == huecos
        # Empieza y termina con dos vueltas al larguero, afuera del piso.
        assert X[0, 1] < piso[0]["y"] - 3.0 and X[-1, 1] > piso[-1]["y"] + 3.0


def _al_eje_del_balde(X, c):
    return np.hypot(X[:, 0] - c[0], X[:, 1] - c[1])


def test_la_eslinga_de_barril_en_el_balde():
    from scipy.spatial import cKDTree
    X, _ = _de_la_ficha("eslinga-de-barril")
    c = np.array(L.BALDE_ARROYO)
    giro = 30.0
    E = L.eslinga_en_el_balde(X, c, giro)
    rho = _al_eje_del_balde(E, c)
    # Pasa por debajo del centro del fondo del balde, sobre la tierra, y no entra en él ni en sí misma.
    assert E[:, 2].min() == pytest.approx(0.5, abs=0.05) and rho[E[:, 2] < L.BALDE_SOBRE].min() < 1.0
    assert np.allclose(L.fuera_del_balde(E, c, 0.45), E)
    pares = cKDTree(E).query_pairs(0.95, output_type="ndarray")
    assert not len(pares[np.abs(pares[:, 0] - pares[:, 1]) > 30])
    # El anillo, por encima de la mitad del balde y debajo de las orejas del asa; las dos puntas, en el costado
    # o por encima del anillo, a una cuerda de él: desde el 22 dic suben por fuera.
    arriba = E[:, 2] > L.BALDE_SOBRE + L.BALDE[5][1] / 2
    assert E[:, 2].max() < L.BALDE_SOBRE + L.BALDE_OREJA - 1.0 and arriba.sum() > len(E) / 2
    for q in (E[0], E[-1]):
        assert q[2] > L.BALDE_SOBRE + L.BALDE_OREJA - 3.0
        assert 0.2 < float(_al_eje_del_balde(q[None], c)[0]) - L._radio_balde(q[2] - L.BALDE_SOBRE) < 1.6
    # Cada punto sigue en su ángulo (girado), y donde una vuelta pasa encima de otra en la ficha, sigue encima.
    th = np.degrees(np.arctan2(X[:, 1], X[:, 0]))
    the = np.degrees(np.arctan2(E[:, 1] - c[1], E[:, 0] - c[0])) - giro
    dif = lambda a, b: np.abs((a - b + 180.0) % 360.0 - 180.0)    # noqa: E731
    i0 = min(range(len(X) - len(E) + 1), key=lambda i: dif(the[:20], th[i:i + 20]).sum())
    lado = E[:, 2] > L.BALDE_SOBRE + 2.0
    assert dif(the[lado], th[i0:i0 + len(E)][lado]).max() < 3.0
    rb = np.hypot(X[i0:i0 + len(E), 0], X[i0:i0 + len(E), 1])
    cruces = cKDTree(E).query_pairs(1.3, output_type="ndarray")
    cruces = cruces[(np.abs(cruces[:, 0] - cruces[:, 1]) > 30) & lado[cruces[:, 0]] & lado[cruces[:, 1]]]
    claros = cruces[np.abs(rb[cruces[:, 0]] - rb[cruces[:, 1]]) > 0.3]
    assert len(claros) > 10
    assert np.all(np.sign(rb[claros[:, 0]] - rb[claros[:, 1]]) == np.sign(rho[claros[:, 0]] - rho[claros[:, 1]]))


def test_la_eslinga_no_se_quiebra_al_pasar_al_balde():
    # Una cuerda que sube de través por el costado del barril, desde abajo de donde se estira hasta encima de la banda,
    # llega al balde sin quebrarse: ni donde deja de estirarse ni en el escalón de la banda, que el balde no tiene.
    z = np.linspace(4.0, 9.5, 400)
    z1, sube, w = L.ESLINGA_ALTO
    # Lejos de ahí, como siempre: arriba, a su medida; abajo, estirado parejo.
    assert np.allclose(L.alto_en_el_balde(z[z >= z1 + w]), z[z >= z1 + w] + sube)
    assert np.allclose(np.diff(L.alto_en_el_balde(z[z <= z1 - w]), 2), 0.0)
    assert np.all(np.diff(L.alto_en_el_balde(z)) > 0)
    for r in (6.9, 7.0, 7.2):
        f = np.linspace(0.0, np.pi, 400)
        E = L.eslinga_en_el_balde(np.column_stack([r * np.sin(f), -r * np.cos(f), z]), np.zeros(2), 0.0)
        Q = U.remuestrear(E, 0.25)
        t = np.diff(Q, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        assert np.degrees(np.arccos(np.clip((t[:-1] * t[1:]).sum(1), -1.0, 1.0))).max() < 5.0


def test_la_cuerda_del_balde_sube_al_puente(preparado):
    from scipy.spatial import cKDTree
    l, datos, cuerdas, _ = preparado("arroyo")
    P = U.remuestrear(cuerdas["eslinga"].P, 0.2)
    assert cuerdas["eslinga"].estilo == L.ARROYO_ESTILO
    c = np.array(L.BALDE_ARROYO)
    # Una sola cuerda: no se toca a sí misma, no entra en el balde, ni en su asa, ni en ningún palo.
    pares = cKDTree(P).query_pairs(0.93, output_type="ndarray")
    assert not len(pares[np.abs(pares[:, 0] - pares[:, 1]) > 30])
    assert np.abs(L.fuera_del_balde(P, c, 0.45) - P).max() < 1e-9
    asa = np.asarray(l.objeto("balde-asa").datos["puntos"])
    assert cKDTree(asa).query(P)[0].min() > L.ASA_R + 0.5
    for o in l.objetos:
        if o.tipo in ("palo", "tronco"):
            a, b = np.asarray(o.datos["a"], float), np.asarray(o.datos["b"], float)
            t = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0.0, 1.0)
            d = np.linalg.norm(P - a - t[:, None] * (b - a), axis=1)
            assert d.min() >= float(np.max(o.datos["r"])) + 0.45, o.nombre
    # Rodea el balde por debajo del centro del fondo, y las dos piernas suben por encima de la boca, de lados opuestos.
    rho = _al_eje_del_balde(P, c)
    assert rho[P[:, 2] < L.BALDE_SOBRE].min() < 1.0
    boca = P[(P[:, 2] > L.BALDE_SOBRE + L.BALDE[5][1] + 0.5) & (rho < L.BALDE[5][0] + 1.5) & (rho > 12.0)]
    lados = np.arctan2(boca[:, 1] - c[1], boca[:, 0] - c[0])
    assert np.ptp(np.cos(lados)) > 0.5 or np.ptp(np.sin(lados)) > 1.5
    # Sube derecho, pasa por encima del palo atravesado, entre sus dos ramitas, y termina acostada en el piso del puente.
    palo, alto = l.objeto("palo-balde").datos, P[P[:, 2].argmax()]
    assert alto[2] == pytest.approx(palo["a"][2] + palo["r"] + 0.55, abs=0.1) and alto[0] == pytest.approx(c[0], abs=0.3)
    fin = P[0] if P[0, 2] < P[-1, 2] else P[-1]
    piso = L.palitos_del_piso()
    assert abs(fin[0]) < L.LARGUERO[2] + L.LARGUERO[0] and abs(fin[1]) < L.PISO[3]
    assert fin[2] == pytest.approx(float(L.sobre_el_piso([fin[0]], [fin[1]], piso)[0]), abs=0.6)


def test_el_arroyo_trae_sus_escenas_sin_tocar_las_tablas(lugares):
    import json
    from nudos import escenas as E, pasto as P
    l = lugares["arroyo"]
    e = L.escenas_de(l)
    json.dumps(e)
    assert set(e["formas"]) == {"MIRAN", "FINOS", "ARBUSTOS"} and set(e["donde"]) == {"TAPADO", "PALOS"}
    assert len(e["formas"]["MIRAN"]) == len(l.tomas)
    (x0, x1), (y0, y1), _ = e["formas"]["FINOS"]
    for t in l.tomas[1:]:
        m = U.camara_de(l, t)["mira"]
        assert x0 < m[0] < x1 and y0 < m[1] < y1, t.nombre
    # Los durmientes, en PALOS; el cauce, el puente y el balde, en TAPADO.
    assert len(e["donde"]["PALOS"]) == 2
    tapado = e["donde"]["TAPADO"]
    assert len(tapado) == len(L.tapado_del_cauce()) + 2
    b = l.objeto("balde").datos["en"]
    assert max(math.hypot(q[0] - b[0], q[1] - b[1]) for q in tapado[-1]) > max(p[0] for p in L.BALDE)
    # La tierra baja con el cauce en Blender, que lo sabe por el lote.
    assert any(o.tipo == "agua-arroyo" for o in l.objetos)
    assert all("arroyo" not in T for T in (E.MIRAN, E.FINOS, E.ARBUSTOS, P.TAPADO, P.PALOS))


def _lo_mas_alto_de_la_pared(clave, c) -> float:
    """Lo más alto de la pared del tazón que entra en el cuadro de la cámara `c`, en grados sobre el horizonte, visto
    desde donde se tomó la foto (`CAPTURA`, como lo proyecta render/blender/utileria.py); -90 si no se ve. El fov es el
    vertical. La curva de abajo de la pared no cuenta: queda bajo la franja."""
    import re
    from nudos import escenas as E
    captura = float(re.search(r"^CAPTURA = ([\d.]+)", U.RENDER_UTILERIA.read_text(encoding="utf-8"), re.M).group(1))
    p, m = (np.asarray(c[k], float) for k in ("pos", "mira"))
    f = (m - p) / np.linalg.norm(m - p)
    r = np.cross(f, [0.0, 0.0, 1.0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    tv = math.tan(math.radians(c["fov"]) / 2)
    alto = -90.0
    for sx in np.linspace(-1, 1, 33):
        for sy in np.linspace(-1, 1, 33):
            d = f + sx * tv * 16 / 9 * r + sy * tv * u
            a = d[0] ** 2 + d[1] ** 2
            if a < 1e-9:
                continue
            R = E.R1
            for _ in range(3):                         # la pared va más atrás de algún lado (escenas.ATRAS)
                b, cc = 2 * (p[0] * d[0] + p[1] * d[1]), p[0] ** 2 + p[1] ** 2 - R ** 2
                q = p + (-b + math.sqrt(b * b - 4 * a * cc)) / (2 * a) * d
                R = E.R1 + float(E.atras(clave, q[0], q[1]))
            if q[2] > E.R1 - E.R0:
                alto = max(alto, math.degrees(math.atan2(q[2] - captura, math.hypot(q[0], q[1]))))
    return alto


def test_ninguna_toma_ve_la_pared_del_tazon_mas_arriba_de_la_foto(lugares):
    """La pared del tazón lleva la foto solo hasta escenas.FRANJA; más arriba muestra el pasto de abajo de la foto, como
    un techo (se vio en el asta de lejos y en la roldana, el 6 dic)."""
    from nudos import escenas as E
    for clave, l in lugares.items():
        for t in l.tomas:
            assert _lo_mas_alto_de_la_pared(clave, U.camara_de(l, t)) < E.FRANJA[1] - 2.0, t.nombre


def test_sobre_el_lomo_y_por_la_corteza():
    # Una copia acostada sobre un tronco parejo no se inclina; sobre uno disparejo sigue su lomo.
    parejo = L.tronco("t", (0.0, 0.0), 6.0, 100.0, 0.0, 1).datos
    M = L._plano(0.0, [0, 0, 0], [0, 0, 13])
    assert np.allclose(L.sobre_el_lomo(M, parejo, [0, 0, 13]), M)
    disparejo = L.tronco("t", (0.0, 0.0), (8.0, 4.0), 100.0, 0.0, 1).datos
    N = L.sobre_el_lomo(M, disparejo, [0, 0, 13])
    _rigida(N)
    lomo = np.subtract(disparejo["b"], disparejo["a"]) + [0.0, 0.0, -4.0]
    assert N[:3, 0] @ lomo / np.linalg.norm(lomo) == pytest.approx(1.0)
    assert np.allclose(N @ [0, 0, 0, 1], [0, 0, 13, 1])
    # Por la corteza: de arriba al costado, sin acercarse al eje más que el radio pedido.
    eje, w = np.zeros(3), np.array([1.0, 0.0, 0.0])
    A = L.por_la_corteza(eje, w, 6.5, [3.0, 0.0, 7.0], [0.0, 1.0, 0.0])
    assert np.allclose(A[0], [3.0, 0.0, 7.0]) and np.allclose(A[-1], [3.0, 6.5, 0.0])
    assert np.hypot(A[:, 1], A[:, 2]).min() >= 6.5 - 1e-9


# --------------------------------------------------------------------------
# Las piezas
# --------------------------------------------------------------------------
def test_el_giro_nunca_es_un_espejo():
    rng = np.random.default_rng(3)
    for _ in range(20):
        q = rng.normal(size=4)
        q /= np.linalg.norm(q)
        w, x, y, z = q
        R0 = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                       [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                       [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
        A = rng.normal(size=(3, 3))
        assert np.allclose(L.giro_que_lleva(A, A @ R0.T), R0, atol=1e-9)
        # Aunque lo que se pide sea un espejo, sale un giro.
        assert np.linalg.det(L.giro_que_lleva(A, -A)) == pytest.approx(1.0)


def test_una_copia_lleva_una_matriz_o_varias(tmp_path, monkeypatch):
    from nudos import blender as B
    monkeypatch.setattr(B, "guardar_trenza", lambda m, ruta: None)
    X, h = _ocho_doble()
    M = np.eye(4)
    for dada, cuantas in ((M, 1), (M.tolist(), 1), ([M, 2 * M], 2), (np.stack([M, M, M]), 3)):
        o = L._copia("c", X, h, tmp_path, "real", dada)
        assert np.asarray(o["matrices"]).shape == (cuantas, 4, 4)


def test_el_nucleo_y_el_recorte_de_una_copia():
    X, _ = _ocho_doble()
    c = L.nucleo(X)
    assert np.linalg.norm(c[:2]) < 1.0
    i = L.entra(X, c, L.OCHO_ENTRA)
    assert 0 < i < 80 and np.linalg.norm(X[i] - c) < L.OCHO_ENTRA <= np.linalg.norm(X[i - 1] - c)
    Y = L.recortar(X, c, 6.0)
    assert np.linalg.norm(Y - c, axis=1)[[0, -1]].max() < 6.0
    assert len(Y) < len(X)


def test_lo_que_usa_blender_en_los_lugares_esta_en_el_registro():
    """Cada foto y cada modelo de Poly Haven que usan los lugares: en config/recursos.yaml, CC0 y con su huella.
    `utileria.preparar` los verifica antes de llamar a Blender."""
    import re

    from nudos import RAIZ
    fuente = (RAIZ / "render" / "blender" / "lugares.py").read_text(encoding="utf-8")
    fotos = re.findall(r'"(texturas/[^"]*\{\}[^"]*)"', fuente)
    assert len(fotos) == 4           # la manta del saco, la corteza de la leña, y el lecho y la orilla del arroyo
    usa = {f.format(k) for f in fotos for k in ("diff", "nor_gl", "rough")} | {f.format("disp") for f in fotos[2:]}
    assert "river_small_rocks" in fotos[2] and "brown_mud_leaves_01" in fotos[3]
    usa |= {L.LANTERN, L.TERMO, L.BIDON, L.TABLA_DE_PICAR, L.LINTERNA, L.PIEDRAS, L.TOCON, L.HACHA, L.ARO_FOGON, L.CAJA}
    # Las plantas de la orilla del arroyo, con su opacidad, que su glTF no trae (`utileria.material_planta`).
    for c, *_ in L.PLANTAS_ORILLA:
        usa |= {f"modelos/{c}/{c}_2k.gltf", f"modelos/{c}/{c}.bin", f"modelos/{c}/textures/{c}_alpha_2k.png"}
        usa |= {f"modelos/{c}/textures/{c}_{k}_2k.jpg" for k in ("diff", "arm", "nor_gl")}
    reg = recursos.registro()
    assert usa <= set(reg), sorted(usa - set(reg))
    for k in usa:
        assert reg[k]["licencia"] == "CC0" and len(reg[k]["sha256"]) == 64 and reg[k]["bytes"] > 0


@pytest.fixture
def en_blender(monkeypatch):
    """render/blender/lugares.py con un bpy de mentira."""
    import importlib.util
    import sys
    from unittest.mock import MagicMock

    from nudos import RAIZ
    propios = ("aspecto", "escena", "seguidos", "utileria")
    for n in ("bpy", "mathutils"):
        monkeypatch.setitem(sys.modules, n, MagicMock())
    for n in propios:
        monkeypatch.delitem(sys.modules, n, raising=False)
    monkeypatch.setattr(sys, "path", [str(RAIZ / "render" / "blender"), *sys.path])
    s = importlib.util.spec_from_file_location("lugares_de_prueba", RAIZ / "render" / "blender" / "lugares.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    yield m
    for n in propios:
        sys.modules.pop(n, None)


class _Cuentas:
    """Los nodos de matemáticas de un material, hechos con numpy: para saber qué alto da un relieve en cada punto."""
    OPS = {"ADD": np.add, "SUBTRACT": np.subtract, "MULTIPLY": np.multiply, "DIVIDE": np.divide, "MAXIMUM": np.maximum,
           "MINIMUM": np.minimum, "ABSOLUTE": np.abs, "ROUND": np.round, "SQRT": np.sqrt, "EXPONENT": np.exp, "SINE": np.sin, "COSINE": np.cos}

    def math(self, op, a, b=None):
        return self.OPS[op](a) if b is None else self.OPS[op](a, b)


def _dobleces(m, monkeypatch, X, Y, cada, forma, gasta=1.0):
    """El alto de los dobleces en (X, Y), con los ruidos parejos: derechos y con la misma fuerza en todas partes."""
    monkeypatch.setattr(m.U, "vector", lambda nn, *v: v)
    monkeypatch.setattr(m.U, "ruido_n", lambda nn, v, *_: np.full(np.shape(v[0]), 0.5))
    monkeypatch.setattr(m.U, "suave", lambda nn, x, a, b: np.full(np.shape(x), gasta))
    return m.dobleces(_Cuentas(), X, Y, cada, forma)


def test_la_panoleta_torcida_lleva_su_ribete_y_su_cuadro_donde_los_pone_su_escena(en_blender):
    """El ribete, solo en los dos lados cortos y de su ancho, y el cuadro blanco, con los datos que manda `dibujo`: en cada punto
    de la tela, el color que dice `panoleta.que_color`. La del tendedero sigue con el suyo en las tres orillas."""
    from nudos.escenas33 import dibujo as DI, panoleta as PN
    o = next(x for x in DI.la_panoleta() if x.nombre == "panoleta").datos
    X, Y = (q.ravel() for q in np.meshgrid(np.linspace(0.0, o["ancho"], 551), np.linspace(0.0, o["alto"], 203)))
    dentro = Y < PN.alto_en(X - o["ancho"] / 2)
    X, Y = X[dentro], Y[dentro]
    nn, u = _Cuentas(), X - o["ancho"] / 2
    borde = en_blender._borde_panoleta(nn, X, Y, o["ancho"], o["alto"], False)
    blanco = en_blender._en_el_cuadro(nn, u, Y, o["alto"], o["cuadro"])
    es = np.where(borde < o["ribete_ancho"], 1, np.where(blanco > 0, 2, 0))
    lejos = (np.abs(borde - o["ribete_ancho"]) > 1e-6) & (np.abs(blanco) > 1e-6)      # en la raya misma da igual
    assert (es == PN.que_color(np.column_stack([X, Y])))[lejos].all() and set(es) == {0, 1, 2}
    # El cuadro mide lo del escaneo, de esquina a esquina, y la orilla larga de la torcida no lleva ribete.
    assert np.ptp(u[blanco > 0]) == pytest.approx(15.7, abs=0.3) and (es[(Y < 0.1) & (np.abs(u) < 40.0)] == 0).all()
    assert en_blender._borde_panoleta(nn, X, Y, o["ancho"], o["alto"]) == pytest.approx(np.minimum(borde, Y))


def test_la_percha_es_una_barra_con_las_puntas_redondas(en_blender, monkeypatch):
    from nudos.escenas33 import dibujo as DI
    o = next(x for x in DI.la_panoleta() if x.tipo == "percha")
    assert L.TIPOS["percha"] and en_blender.U.CONSTRUYE["percha"] is en_blender.percha
    hechas = []
    monkeypatch.setattr(en_blender.U, "malla", lambda nombre, V, F, uv=None, **_: hechas.append(np.asarray(V)))
    monkeypatch.setattr(en_blender.U, "mat", lambda clave, f: clave)
    monkeypatch.setattr(en_blender.U, "objeto", lambda *_: None)
    en_blender.percha({"nombre": o.nombre, **o.datos}, None)
    P, r, anillos = np.asarray(o.datos["puntos"]), o.datos["r"], hechas[0].reshape(-1, 24, 3)
    C = anillos.mean(axis=1)
    grueso = np.linalg.norm(anillos - C[:, None], axis=2).max(axis=1)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    assert C[0] == pytest.approx(P[0], abs=1e-6) and C[-1] == pytest.approx(P[-1], abs=1e-6)
    medio = (s > r) & (s < s[-1] - r)
    assert grueso[medio] == pytest.approx(r, abs=1e-3)
    for x, g in ((s, grueso), (s[-1] - s, grueso)):                                     # media esfera en cada punta
        q = x < r
        assert q.sum() >= 10 and g[q] == pytest.approx(np.sqrt(np.maximum(r * r - (r - x[q]) ** 2, 0.0)), abs=0.03)


def test_los_dobleces_de_guardada_son_cantos_finos_que_alternan(en_blender, monkeypatch):
    """Los dobleces dibujados (Gabriel, 23 dic: «Solo dibujadas»): un canto cada `cada` d, que a unos d ya no se nota; uno
    hacia un lado y el siguiente hacia el otro; y los de lo alto, de lado contrario al cruzar los de lo ancho."""
    m, (alto, ancho, queda) = en_blender, en_blender.DOBLEZ_LONA
    x = np.arange(0.0, 200.0, 0.05)
    # Por el medio entre dos dobleces de lo alto (y = 25, con uno cada 50): solo los de lo ancho.
    h = _dobleces(m, monkeypatch, x, np.full(len(x), 25.0), (40.0, 50.0), m.DOBLEZ_LONA)
    cantos = [h[np.argmin(np.abs(x - 40.0 * k))] for k in range(1, 5)]
    assert np.allclose(np.sign(cantos), [-1, 1, -1, 1]) and np.allclose(np.abs(cantos), alto, atol=0.1 * alto)
    lejos = np.abs(x / 40.0 - np.round(x / 40.0)) * 40.0 > 5 * ancho
    assert np.abs(h[lejos]).max() < 0.01 * alto
    # Un doblez de lo alto (y = 50), a los dos lados de uno de lo ancho (x = 40).
    a, b = _dobleces(m, monkeypatch, np.array([20.0, 60.0]), np.array([50.0, 50.0]), (40.0, 50.0), m.DOBLEZ_LONA)
    assert a < -0.9 * alto and b > 0.9 * alto
    # Nada sale más que un canto, ni en los cruces.
    X, Y = np.meshgrid(np.arange(0.0, 160.0, 0.25), np.arange(0.0, 150.0, 0.25))
    assert np.abs(_dobleces(m, monkeypatch, X, Y, (40.0, 50.0), m.DOBLEZ_LONA)).max() <= alto
    # Donde se borran: en la lona queda una parte y en la bandera, nada; y los de la bandera no son más altos.
    gastado = np.abs(_dobleces(m, monkeypatch, X, Y, (40.0, 50.0), m.DOBLEZ_LONA, 0.0)).max()
    assert 0.0 < gastado <= queda * alto
    assert not _dobleces(m, monkeypatch, X, Y, (40.0, 50.0), m.DOBLEZ_BANDERA, 0.0).any()
    assert m.DOBLEZ_BANDERA[0] / m.DOBLEZ_BANDERA[1] <= alto / ancho


def test_las_cuatro_telas_llevan_dobleces_y_lo_demas_no(en_blender, monkeypatch, tmp_path):
    """La tienda, la lona de la leña, el toldo chico del almacén y la bandera, cada una en pedazos iguales de unos 36 cm;
    el piso de la tienda y las cintas de las anillas, sin dobleces."""
    m, hechos = en_blender, {}
    monkeypatch.setattr(m.U, "mat", lambda clave, f: f())
    monkeypatch.setattr(m, "material_tienda", lambda nombre, rgb, trasluz=0.2, cada=None: hechos.update({nombre: cada}))
    monkeypatch.setattr(m, "material_bandera", lambda nombre, rgb, borde, alto, cada=None: hechos.update({nombre: cada}))
    monkeypatch.setattr(m, "tubo_de_tela", lambda *_: None)
    monkeypatch.setattr(m, "material_cordon", lambda *_: None)

    for clave, tipo, guardar in (("tienda", "tienda", L._guardar_tienda), ("lena", "lona-pila", L._guardar_lena),
                                 ("almacen", "toldo-quieto", L._guardar_toldo), ("asta", "bandera", L._guardar_asta)):
        o = next(o for o in L.lugar(clave).objetos if o.tipo == tipo)
        datos = {"nombre": o.nombre, "tipo": tipo, **o.datos}
        guardar(datos, tmp_path)
        hechos.clear()
        m.U.CONSTRUYE[tipo]({**datos, "piedras": []}, {})
        with np.load(datos["malla"]) as z:
            ancho = np.ptp(z["uv"], axis=0)
        con = {n: c for n, c in hechos.items() if n != "piso-tienda"}
        assert len(con) == (3 if tipo == "bandera" else 1), clave
        for cada in con.values():
            assert np.allclose(ancho / cada, np.round(ancho / cada)) and min(ancho / cada) > 1.5, (clave, ancho, cada)
            assert all(30.0 <= c <= 60.0 for c in cada), (clave, cada)
        assert hechos.get("piso-tienda") is None
    # La cinta de una anilla no pasa por `cada_doblez`: su material se pide sin `cada`.
    import inspect
    assert "cada_doblez" not in inspect.getsource(m.anilla)


@pytest.fixture
def con_blender():
    try:
        blender.ejecutable()
    except blender.BlenderError as e:
        pytest.skip(str(e))


def test_blender_arma_los_lugares_de_t19(con_blender, tmp_path, monkeypatch):
    from nudos.recursos import RecursoError
    monkeypatch.setattr(L, "pagina", lambda lugares, destino, rapido=False: destino / "prueba.pdf")
    monkeypatch.setattr(U, "apretado", _apretado)
    monkeypatch.setattr(U, "_tensor_comedor", lambda l, aviso=print: SimpleNamespace(
        cuerda=lambda: np.array([[300.0, 0.0, 236.0], [310.0, 0.0, 236.0]])))
    try:
        L.prueba(L.CLAVES, destino=tmp_path, rapido=True, aviso=lambda *_: None)
    except RecursoError as e:
        pytest.skip(str(e))
    for clave in L.CLAVES:
        for t in L.lugar(clave).tomas:
            assert (tmp_path / f"{t.nombre}.png").stat().st_size > 20_000
    # Blender usó los objetos nuevos, y nudos/utileria.py volvió a llamar al suyo.
    log = (tmp_path / "blender.log").read_text(encoding="utf-8")
    assert all(f"tierra y utilería de {clave}" in log for clave in L.CLAVES)
    assert U.RENDER_UTILERIA.name == "utileria.py"


def test_la_colchoneta_enrollada_se_apoya_en_la_tierra_y_no_sale_de_su_radio():
    o = L.colchoneta("colchoneta", (182.5, -75.0), (1.0, 1.0, 0.0), 75.0, 8.7)
    assert o.tipo in L.TIPOS and o.choque is None
    d, w = o.datos, np.asarray(o.datos["eje"])
    y, r = np.asarray(d["perfil"]).T
    hundida = r - 2.0 * np.exp(-(y / 7.0) ** 2)
    for radio, alto in ((r, 8.7), (hundida, 9.8), (hundida + 1.1, 9.8)):
        m = L.malla_colchoneta(d, radio, alto)
        V, F = m["V"], m["F"]
        q = V - [*d["en"], alto]
        a = q @ w
        lejos = np.linalg.norm(q - a[:, None] * w, axis=1)
        # Va acostada: ni un punto afuera de su radio (ahí va la cuerda) ni más allá de sus dos bocas, y se apoya.
        assert np.all(lejos <= np.interp(a, y, radio) + 1e-9) and np.abs(a).max() <= 37.5 + 1e-9
        assert 0.0 <= V[:, 2].min() - (alto - radio.max()) < 0.1
        # Donde la cuerda la hunde, queda pareja: la orilla no levanta la cuerda.
        if np.ptp(radio) > 1:
            medio = np.abs(a) < 0.3
            medio &= lejos > 0.99 * np.interp(a, y, radio)
            assert np.ptp(lejos[medio]) < 0.02
        # Cerrada y con las caras hacia afuera: por la divergencia, lo que encierra es casi todo su cilindro.
        T = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
        volumen = float(np.einsum("ij,ij->i", q[T[:, 0]], np.cross(q[T[:, 1]], q[T[:, 2]])).sum()) / 6
        lleno = float(math.pi * np.trapezoid(radio ** 2, y))
        assert 0.93 * lleno < volumen < lleno
        assert set(np.unique(m["material"])) == {0, 1} and m["uv"].shape == (len(V), 2)
    # Las mismas caras en todos los cuadros: Blender solo mueve los vértices.
    assert np.array_equal(L.malla_colchoneta(d)["F"], m["F"])
    # Las bocas llevan las vueltas del rollo, sin escalón donde la vuelta se cierra (a la mitad de su radio).
    n, m = 161, L.malla_colchoneta(d)
    q = (m["V"] - [*d["en"], 8.7]).reshape(n, -1, 3)
    boca = q[:, :109] @ w
    assert np.ptp(boca[:, 40:90]) > 0.5
    assert np.abs(boca[0, 5:70] - boca[-1, 5:70]).max() < 0.12
