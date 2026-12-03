"""El color del video (nudos/color.py): el cubo, que va solo en la imagen y no en las tarjetas, que se apaga
y que no toca la huella de ningún cuadro."""
import hashlib

import numpy as np
import pytest
from PIL import Image

from nudos import armado, cache, color, video


@pytest.fixture(autouse=True)
def limpio(monkeypatch):
    monkeypatch.delenv("NUDOS_COLOR", raising=False)
    armado._ULTIMO = video._ULTIMO = (None, None)
    yield
    armado._ULTIMO = video._ULTIMO = (None, None)
    for f in (color.leer, color._filtro, color._sello):
        f.cache_clear()


def imagen(semilla: int = 1, tam=(96, 54)) -> Image.Image:
    r = np.random.default_rng(semilla)
    chico = Image.fromarray(r.integers(0, 256, (6, 8, 3)).astype(np.uint8))
    return chico.resize(tam, Image.Resampling.BICUBIC)


def un_color(rgb) -> tuple:
    return color.revelar(Image.new("RGB", (4, 4), rgb)).getpixel((1, 1))


# --------------------------------------------------------------------------
# El cubo
# --------------------------------------------------------------------------
def test_el_cubo_esta_entero_y_sus_grises_suben():
    t = color.leer()
    assert t.shape == (33, 33, 33, 3)
    assert t.min() >= 0.0 and t.max() <= 1.0
    grises = t[np.arange(33), np.arange(33), np.arange(33)]
    assert (np.diff(grises.mean(axis=1)) >= -1e-4).all()
    assert np.abs(grises.max(axis=1) - grises.min(axis=1)).max() < 0.04      # ningún gris se tiñe de verdad


def test_los_colores_que_eligio_gabriel():
    """Unos colores con lo que da el cubo que vio: si alguien cambia el cubo, se nota aquí."""
    for entra, sale in (((0, 0, 0), (25, 20, 20)), ((118, 118, 118), (110, 110, 110)), ((255, 255, 255), (254, 252, 252))):
        assert np.abs(np.subtract(un_color(entra), sale)).max() <= 4, (entra, un_color(entra))


def test_el_rojo_va_en_el_primer_canal():
    """El orden de los ejes del .cube (el rojo cambia más rápido) es el de Pillow."""
    r, g, b = un_color((200, 60, 40))
    assert r > g + 60 and r > b + 60
    r, g, b = un_color((40, 60, 200))
    assert b > r + 60 and b > g + 40


def test_el_cubo_no_lleva_la_marca_de_nadie():
    cabeza = color.CUBO.read_text(encoding="ascii")[:400].lower()
    assert not any(m in cabeza or m in color.CUBO.name for m in ("kodak", "portra", "endura", "fuji"))


def test_un_cubo_que_falta_o_roto_lo_dice(tmp_path):
    with pytest.raises(color.ColorError, match="falta"):
        color.leer(tmp_path / "no.cube")
    roto = tmp_path / "roto.cube"
    roto.write_text("LUT_3D_SIZE 3\n0.1 0.2 0.3\n", encoding="ascii")
    with pytest.raises(color.ColorError, match="entero"):
        color.leer(roto)


# --------------------------------------------------------------------------
# Se apaga
# --------------------------------------------------------------------------
@pytest.mark.parametrize("valor", ["no", "NO", "0"])
def test_se_apaga(monkeypatch, valor):
    im = imagen()
    con, h = np.asarray(color.revelar(im)), color.huella()
    monkeypatch.setenv("NUDOS_COLOR", valor)
    assert not color.puesto() and color.huella() != h
    assert np.array_equal(np.asarray(color.revelar(im)), np.asarray(im))
    assert not np.array_equal(con, np.asarray(im))


def test_la_huella_es_la_del_archivo():
    assert color.huella() == hashlib.sha256(color.CUBO.read_bytes()).hexdigest()[:16]


# --------------------------------------------------------------------------
# En la composición
# --------------------------------------------------------------------------
TAM = (96, 54)


def componer(tmp_path, ruta, tarjeta=None, mascara=None) -> np.ndarray:
    crudo = tmp_path / "c.rgb"
    armado._componer((str(ruta), 1.0, None, 7, tarjeta, mascara, 4.0, TAM, str(crudo)))
    return np.frombuffer(crudo.read_bytes(), np.uint8).reshape(TAM[1], TAM[0], 3)


def test_el_cuadro_lleva_el_color_antes_de_la_vineta_y_el_grano(tmp_path, monkeypatch):
    from nudos.aspecto import posproceso_video
    ruta = tmp_path / "r.png"
    imagen().save(ruta)
    con = componer(tmp_path, ruta)
    assert np.array_equal(con, np.asarray(posproceso_video(color.revelar(imagen()), 7)))
    # Con el mismo render y el color apagado, el que se guardó en memoria no se vuelve a usar.
    monkeypatch.setenv("NUDOS_COLOR", "no")
    sin = componer(tmp_path, ruta)
    assert np.array_equal(sin, np.asarray(posproceso_video(imagen(), 7)))
    assert not np.array_equal(con, sin)


def test_las_tarjetas_no_llevan_el_color(tmp_path, monkeypatch):
    ruta, tarjeta = tmp_path / "r.png", tmp_path / "t.png"
    imagen().save(ruta)
    Image.new("RGBA", (30, 20), (209, 48, 44, 255)).save(tarjeta)       # opaca, del color de la ✗
    caja = (slice(10, 30), slice(40, 70))
    con = componer(tmp_path, ruta, (str(tarjeta), (40, 10)))
    monkeypatch.setenv("NUDOS_COLOR", "no")
    sin = componer(tmp_path, ruta, (str(tarjeta), (40, 10)))
    assert (con[caja] == (209, 48, 44)).all() and (sin[caja] == (209, 48, 44)).all()
    assert not np.array_equal(con, sin)


def test_el_vidrio_desenfoca_la_imagen_con_el_color(tmp_path):
    """El vidrio de la tarjeta deja ver el fondo: tiene que ser el mismo fondo que hay alrededor."""
    from nudos.aspecto import posproceso_video
    ruta, masc = tmp_path / "r.png", tmp_path / "v.png"
    imagen().save(ruta)
    Image.new("L", (40, 30), 255).save(masc)
    im = componer(tmp_path, ruta, mascara=(str(masc), (30, 12)))
    fondo = posproceso_video(color.revelar(imagen()), 7)
    assert np.array_equal(im, np.asarray(armado.vidrio(fondo, Image.open(masc), (30, 12), 4.0)))


def test_el_paso_a_paso_solo_tambien_lo_lleva(tmp_path, monkeypatch):
    from nudos.aspecto import posproceso_video
    ruta, crudo = tmp_path / "r.png", tmp_path / "c.rgb"
    imagen().save(ruta)
    args = (str(ruta), None, 0.0, 3, str(crudo))
    video._componer(args)
    con = np.frombuffer(crudo.read_bytes(), np.uint8)
    assert np.array_equal(con, np.asarray(posproceso_video(color.revelar(imagen()), 3)).ravel())
    monkeypatch.setenv("NUDOS_COLOR", "no")
    video._componer(args)
    assert not np.array_equal(con, np.frombuffer(crudo.read_bytes(), np.uint8))


# --------------------------------------------------------------------------
# Las huellas
# --------------------------------------------------------------------------
def test_la_firma_del_video_de_pasos_cambia_con_el_color(monkeypatch):
    con = video.firma_imagen([], [], {}, "previa")
    monkeypatch.setenv("NUDOS_COLOR", "no")
    assert video.firma_imagen([], [], {}, "previa") != con


def test_la_huella_de_un_tramo_lleva_el_color(tmp_path, monkeypatch):
    """Un tramo ya compuesto no sirve si cambia el color: su archivo lleva otro nombre."""
    from types import SimpleNamespace
    nombres = {}

    class Alto(Exception):
        pass

    def corta(modelo, mo, mallas, rr, *a):
        raise Alto
    monkeypatch.setattr(armado, "_carpetas", lambda s, f: (tmp_path, tmp_path / "t", tmp_path / "v"))
    monkeypatch.setattr("nudos.tarjetas.dibujar_video", lambda *a, **k: {})
    monkeypatch.setattr("nudos.tarjetas.guardadas", lambda *a: {0: None})
    monkeypatch.setattr("nudos.tarjetas.huella_video", lambda *a, **k: "x")
    monkeypatch.setattr(armado, "rutas", lambda *a: ([tmp_path / "r.png"], {}, {}))
    monkeypatch.setattr(armado, "_dibujar_lo_que_falta", corta)
    mo = SimpleNamespace(formato="previa", cuadros=[SimpleNamespace(zoom=1.0, quieto=None)], duracion=1.0, tarjetas=[],
                         planos=[])
    modelo = SimpleNamespace(spec=SimpleNamespace(slug="x"))
    for clave in ("si", "no"):
        monkeypatch.setenv("NUDOS_COLOR", clave)
        vistos: list = []
        original = video._huella
        monkeypatch.setattr(video, "_huella", lambda *p: vistos.append(p) or original(*p))
        with pytest.raises(Alto):
            armado.armar(modelo, mo, tmp_path / "s.mp4", [], aviso=lambda *_: None)
        monkeypatch.setattr(video, "_huella", original)
        nombres[clave] = original(*vistos[0])
    assert nombres["si"] != nombres["no"]


def test_el_color_y_el_ambiente_no_estan_en_la_huella_de_ningun_cuadro():
    """Cambiarlos no vuelve a dibujar ni a atar nada."""
    for lista in (video.CODIGO_RENDER, video.CODIGO_PRACTICA, armado.CODIGO_PRACTICA):
        assert not any(n in r for r in lista for n in ("color", "ambiente", "armado", "mezcla"))
    for modulo in ("nudos.animar", "nudos.construir"):
        assert not any(str(m).endswith(("color", "color.py", "ambiente", "ambiente.py")) for m in cache.cierre(modulo))
