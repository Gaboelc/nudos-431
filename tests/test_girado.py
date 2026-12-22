"""El palo girado de la ficha (nudos/girado.py): la pose, su huella y la imagen del error. La corrida
entera tarda minutos: la hace `python -m nudos girar`."""
import math
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import cache, girado as G, imprimir as I
from nudos.anfitrion import solido
from nudos.exportar import datos_escena
from nudos.fisica.cuerpos import Movido, giro
from nudos.libre import Resultado
from nudos.spec import cargar


def _cuerda(y=0.0, z=8.0):
    x = np.arange(-12.0, 12.01, 0.2)
    return np.column_stack([x, np.full(len(x), y), np.full(len(x), z)])


def _resultado(n, X):
    import inspect
    campos = {k: None for k in inspect.signature(Resultado).parameters}
    campos.update(n=n, puntos=X, h=0.2, resaltado=(2.0, 8.0), cruces={}, secuencia="", esperada="", medidas={}, fallas=[])
    return Resultado(**campos)


def _modelo(slug="amarre-tripode"):
    s = cargar(slug)
    pasos = [_resultado(p.n, _cuerda(0.1 * p.n)) for p in s.pasos]
    return SimpleNamespace(spec=s, pasos=pasos, error=_resultado(s.error.paso, _cuerda(1.0)), apretado=None, reverso=None,
                           reverso_apretado=None, fallas=[])


def _matriz(grados, dy=0.0, centro=(0.0, -6.1, 4.6)):
    c = np.asarray(centro)
    M = np.eye(4)
    M[:3, :3] = giro(np.array([0, 0, math.radians(grados)]))
    M[:3, 3] = c - M[:3, :3] @ c + [0, dy, 0]
    return M


@pytest.fixture
def aparte(monkeypatch, tmp_path):
    monkeypatch.setenv("NUDOS_MODELOS", str(tmp_path))
    return tmp_path


def _guardar(m, X, M):
    G.ruta(m).parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(G.ruta(m), cuerda=X, matriz=M)


def test_sin_la_pose_la_ficha_no_se_saca(aparte, tmp_path):
    """Sin la pose guardada, la imagen del error dice qué orden correr y no se dibuja ninguna: la ficha no
    usa la de los palos en su lugar, ni la de antes."""
    m = _modelo()
    imgs = {i.nombre: i for i in I.imagenes(m)}
    assert "python -m nudos --motor girar amarre-tripode" in imgs["error"].falta
    assert all(not i.falta for n, i in imgs.items() if n != "error")
    for dibuja in (lambda: I.imprimir(m, tmp_path / "x"), lambda: I.dibujar_blender([imgs["error"]], tmp_path / "x"),
                   lambda: I.dibujar([imgs["error"]], tmp_path / "x", render="threejs")):
        with pytest.raises(I.ImpresionError, match="girar amarre-tripode"):
            dibuja()
    assert not (tmp_path / "x").exists()


def test_la_imagen_del_error_lleva_el_palo_girado(aparte):
    """Con la pose, la imagen del error lleva su cuerda y su palo, encuadrada como siempre; la del bien
    hecho y las demás no cambian."""
    m = _modelo()
    sin = {i.nombre: i for i in I.imagenes(m)}
    X = _cuerda(2.5)
    _guardar(m, X, _matriz(-7.5, -1.1))
    con = {i.nombre: i for i in I.imagenes(m)}
    assert not con["error"].falta
    assert [n for n in con if con[n] != sin[n]] == ["error"]
    par, e = con["error-correcto"].escena, con["error"].escena
    assert e["pasos"][0] == par["pasos"][0] and e["encuadra"] == par["pasos"] and con["error"].indice == 2
    p = np.reshape(e["pasos"][1]["p"], (-1, 3))          # la escena lleva uno de cada tantos puntos
    assert len(p) == len(par["pasos"][1]["p"]) // 3 and np.allclose(p, X[::(len(X) - 1) // (len(p) - 1)], atol=1e-3)
    assert e["pasos"][1]["hl"] == par["pasos"][1]["hl"]
    g = e["anfitrion"]["giros"]
    assert g[1:] == [None, None] and g[0] == {"angulo": pytest.approx(-math.radians(7.5), abs=1e-5),
                                              "x": pytest.approx(0.0, abs=1e-6), "y": pytest.approx(-1.1)}
    assert {k: v for k, v in e["anfitrion"].items() if k != "giros"} == par["anfitrion"]
    assert "giros" not in par["anfitrion"] and "encuadra" not in par


def test_una_pose_de_antes_no_vale(aparte, monkeypatch):
    """La pose lleva la huella de la cuerda del error, del giro y del código: si algo cambia, falta."""
    m = _modelo()
    _guardar(m, _cuerda(), _matriz(-7.5))
    assert G.leer(m) is not None
    otra = SimpleNamespace(**{**vars(m), "error": replace(m.error, puntos=m.error.puntos + [0, 0, 1e-9])})
    assert G.leer(otra) is None
    with monkeypatch.context() as k:
        k.setitem(G.GIRADOS, "amarre-tripode", replace(G.GIRADOS["amarre-tripode"], grados=6.0))
        assert G.leer(m) is None
    with monkeypatch.context() as k:
        k.setattr(cache, "huella_codigo", lambda modulo: "otra")
        assert G.leer(m) is None
    with monkeypatch.context() as k:
        k.setattr(cache, "huella_codigo", lambda modulo: None)
        with pytest.raises(G.GiradoError, match="vuelve a correrla"):
            G.leer(m)
        assert "vuelve a correrla" in {i.nombre: i for i in I.imagenes(m)}["error"].falta
    G.ruta(m).write_bytes(b"roto")
    assert G.leer(m) is None


@pytest.mark.parametrize("motor", [False, True])
@pytest.mark.parametrize("slug", sorted(G.GIRADOS))
def test_la_pose_guardada_es_la_del_codigo_de_ahora(monkeypatch, slug, motor):
    """Un cambio de la física o de la especificación deja vieja la pose guardada, y la ficha no sale hasta
    sacarla otra vez. Se compara de qué código salió: no construye nada ni usa el motor."""
    monkeypatch.setenv("NUDOS_MOTOR", "1") if motor else monkeypatch.delenv("NUDOS_MOTOR", raising=False)
    hay = G.al_dia(cargar(slug))
    if hay is None:
        pytest.skip(f"sin poses de {slug} en {G.carpeta()}")
    orden = f"python -m nudos {'--motor ' if motor else ''}girar {slug}"
    assert hay, f"la pose del palo girado quedó vieja con este código: sácala con «{orden}» (unos minutos)"


def test_al_dia_mira_el_codigo_y_la_especificacion(aparte, monkeypatch):
    s = cargar("amarre-tripode")
    monkeypatch.delenv("NUDOS_MOTOR", raising=False)
    assert G.al_dia(s) is None
    G.carpeta().mkdir(parents=True)
    vieja = G.carpeta() / "amarre-tripode-vieja.npz"
    np.savez_compressed(vieja, cuerda=_cuerda(), matriz=_matriz(-7.5))
    assert G.al_dia(s) is False                       # las de antes no dicen de qué código salieron
    np.savez_compressed(vieja, cuerda=_cuerda(), matriz=_matriz(-7.5), origen=G.origen(s))
    assert G.al_dia(s)
    monkeypatch.setenv("NUDOS_CHROME", "otro")        # lo que solo dibuja no la deja vieja
    assert G.al_dia(s)
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    assert G.al_dia(s) is False
    monkeypatch.delenv("NUDOS_MOTOR")
    monkeypatch.setattr(cache, "huella_codigo", lambda modulo: "otra")
    assert G.al_dia(s) is False


def test_los_demas_nudos_no_llevan_nada(aparte):
    for slug in ("amarre-cuadrado", "amarre-redondo", "amarre-diagonal"):
        assert not G.lleva(cargar(slug))
    s = cargar("amarre-tripode")
    assert G.lleva(s) and not G.lleva(replace(s, error=replace(s.error, variante="sin-ahorcados")))
    m = _modelo("amarre-redondo")
    assert all(not i.falta and "encuadra" not in i.escena for i in I.imagenes(m))


def _movido(grados):
    return Movido([_cuerda()] * 2, [[np.eye(4), _matriz(-grados)]], [[], []])


@pytest.mark.parametrize("grados, choca, igual, dice", [
    (7.6, [], True, None), (5.0, [], True, "debía girar 7.5"), (7.6, ["cuadro 1: se atraviesa"], True, "se atraviesa"),
    (7.6, [], False, "secuencia declarada")])
def test_la_pose_se_comprueba_antes_de_guardarla(aparte, monkeypatch, grados, choca, igual, dice):
    """Tiene que girar lo que se pide, sin que nada se atraviese y con la secuencia declarada; si no, no se
    guarda nada."""
    m = _modelo()
    monkeypatch.setattr(G, "simular", lambda X, a, g, r=None: (_movido(grados), None, []))
    monkeypatch.setattr("nudos.fisica.cuerpos.comprobar", lambda *a: list(choca))
    monkeypatch.setattr(G, "secuencia_de", lambda m, X: ("1O 1U", "1O 1U" if igual else "1U 1O"))
    if dice is None:
        assert G.hacer(m, lambda *a: None) == G.ruta(m)
        X, M = G.leer(m)
        assert abs(G.giro(M)) == pytest.approx(grados) and len(X) == len(m.error.puntos)
        assert [p.name for p in G.carpeta().iterdir()] == [G.ruta(m).name]
        return
    with pytest.raises(G.GiradoError, match=dice):
        G.hacer(m, lambda *a: None)
    assert not G.carpeta().exists()


def test_no_gira_lo_que_no_va(aparte):
    with pytest.raises(G.GiradoError, match="no lleva el palo girado"):
        G.hacer(_modelo("amarre-cuadrado"), lambda *a: None)


def test_la_mano_abre_el_palo(aparte):
    """Con una cuerda que no lo sujeta, la mano abre el palo hacia afuera hasta los grados que se piden, y ahí
    para: gira solo alrededor de la vertical y se corre de lado."""
    s = cargar("amarre-tripode")
    X = np.column_stack([np.linspace(20, 24, 21), np.full(21, 30.0), np.full(21, 10.0)])
    m, c, quietos = G.simular(X, s.anfitrion, G.Giro(0, -1.0, grados=0.6))
    M = m.matrices[0][-1]
    assert 0.6 <= abs(G.giro(M)) < 2.0 and G.giro(M) < 0 and len(quietos) == 2
    assert abs(G.giro(m.matrices[0][-2])) < 0.6
    so = solido(s.anfitrion)
    punta = M[:3, :3] @ [13.5, so.ys[0], so.zc] + M[:3, 3]
    assert punta[1] < so.ys[0] - 0.1 and punta[2] == pytest.approx(so.zc)


def test_la_escena_dibuja_el_palo_girado(con_chrome, aparte):
    """En Edge: el palo girado queda donde dice su matriz, los otros dos donde estaban, y el encuadre es el
    de siempre."""
    m = _modelo()
    M = _matriz(-7.5, -1.1)
    _guardar(m, _cuerda(2.5), M)
    imgs = {i.nombre: i for i in I.imagenes(m)}
    ancho, alto = I.px(I.CELDA_MM[0]), I.px(I.CELDA_MM[1])
    with I._servidor() as base, I.chrome() as nav:
        derecho, _ = I._exportar(nav, base, imgs["error-correcto"], ancho, alto)
        torcido, _ = I._exportar(nav, base, imgs["error"], ancho, alto)
    palos = [[np.reshape(x["pos"], (-1, 3)) for x in e["mallas"] if x["rol"] == "madera"] for e in (derecho, torcido)]
    so = solido(m.spec.anfitrion)
    for k, (a, b) in enumerate(zip(*palos)):
        va = a @ M[:3, :3].T + M[:3, 3] if abs(a[:, 1].mean() - so.ys[0]) < 0.5 else a
        assert np.allclose(va, b, atol=1e-3), k
    camara = [{k: v for k, v in e.items() if "cam" in k.lower()} for e in (derecho, torcido)]
    assert camara[0] and camara[0] == camara[1]


def test_no_entra_en_la_huella_de_los_modelos_ni_del_atado():
    for modulo in ("nudos.construir", "nudos.animar"):
        assert not {"nudos.girado", "nudos.imprimir"} & set(cache.cierre(modulo))
    assert "nudos.fisica.cuerpos" in cache.cierre("nudos.girado")


def test_la_escena_de_siempre_no_cambia():
    """Los nudos sin giro no llevan nada nuevo en su escena."""
    m = _modelo("amarre-redondo")
    e = datos_escena(m, m.spec.encuadre, m.pasos)
    assert set(e) == {"slug", "encuadre", "anfitrion", "pasos", "dos_remates"}
