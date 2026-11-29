"""La página de prueba de los amarres tallados, sin el navegador: el HTML y las copias en gris."""
import pytest
from PIL import Image

from nudos.prueba_tallado import IMAGENES, imagenes, impresion, pagina


def _carpeta(base, nombre, color, slug="amarre-cuadrado"):
    d = base / nombre
    d.mkdir(parents=True)
    for n, _ in imagenes(slug):
        Image.new("RGB", (8, 9), color).save(d / f"{n}.png")
    return d


def _fotos(tmp_path):
    fotos = []
    for i in range(4):
        f = tmp_path / f"f{i}.jpg"
        Image.new("RGB", (6, 8), (10, 200, 10)).save(f)
        fotos.append(f)
    return fotos


def test_pagina_sin_navegador(tmp_path):
    hoy, tal = _carpeta(tmp_path, "hoy", (200, 30, 30)), _carpeta(tmp_path, "tal", (30, 30, 200))
    color, gris = pagina(hoy, tal, tmp_path / "out", _fotos(tmp_path), pdf=False)
    h = color.read_text(encoding="utf-8")
    assert "Amarre cuadrado, tallado" in h
    assert "Hoy" in h and "Tallado" in h and h.count("<img") == 12
    assert "tal/paso-5.png" in h and "hoy/terminado-reverso.png" in h
    g = gris.read_text(encoding="utf-8")
    assert "gris/amarre-cuadrado-tallado-paso-5.png" in g
    with Image.open(tmp_path / "out" / "gris" / "amarre-cuadrado-tallado-paso-5.png") as im:
        assert im.mode == "L"


def test_una_hoja_por_amarre_desde_referencias(tmp_path):
    """Con varios amarres, cada carpeta es una referencia (<carpeta>/<slug>/impresion/): una hoja
    por amarre, las fotos solo en la del cuadrado y, en el diagonal, sus pasos 4 y 6."""
    slugs = ("amarre-cuadrado", "amarre-diagonal")
    for s in slugs:
        _carpeta(tmp_path / "antes" / s, "impresion", (200, 30, 30), s)
        _carpeta(tmp_path / "despues" / s, "impresion", (30, 30, 200), s)
    assert impresion(tmp_path / "antes", "amarre-diagonal") == tmp_path / "antes" / "amarre-diagonal" / "impresion"
    assert [n for n, _ in IMAGENES][2:] == ["paso-3", "paso-5"]
    color, _ = pagina(tmp_path / "antes", tmp_path / "despues", tmp_path / "out", _fotos(tmp_path),
                      pdf=False, slugs=slugs)
    h = color.read_text(encoding="utf-8")
    assert h.count('<section class="hoja">') == 2 and h.count("Amarre real") == 4
    assert "Amarre diagonal, tallado" in h and "sin lazos sueltos" in h
    assert "despues/amarre-diagonal/impresion/paso-6.png" in h
    assert "amarre-diagonal/impresion/paso-5.png" not in h
    assert h.count("<img") == 4 + 2 * 8


def test_otra_comparacion_con_sus_pasos(tmp_path):
    """Con `pasos`, `nuevo` y `pregunta`, la misma página compara otro cambio de un amarre, como
    la de los ahorcados apilados sobre el firme (28 nov): sus pasos 4 y 5 y el terminado."""
    hoy, nuevo = _carpeta(tmp_path, "hoy", (200, 30, 30)), _carpeta(tmp_path, "nuevo", (30, 30, 200))
    for d in (hoy, nuevo):
        Image.new("RGB", (8, 9), (0, 0, 0)).save(d / "paso-4.png")
    color, _ = pagina(hoy, nuevo, tmp_path / "out", _fotos(tmp_path), pdf=False, pasos=(4, 5),
                      nuevo="Apilados", pregunta="¿Van uno encima del otro?")
    h = color.read_text(encoding="utf-8")
    assert "Amarre cuadrado, apilados" in h and "<h2>Apilados</h2>" in h and "«Apilados»" in h
    assert "¿Van uno encima del otro?" in h and "tan apretado" not in h
    assert "nuevo/paso-4.png" in h and "nuevo/paso-5.png" in h and "paso-3.png" not in h
    assert h.count("<img") == 4 + 2 * 4


def test_falta_una_imagen(tmp_path):
    hoy = _carpeta(tmp_path, "hoy", (1, 2, 3))
    (hoy / "paso-3.png").unlink()
    with pytest.raises(FileNotFoundError):
        pagina(hoy, None, tmp_path / "out", [], pdf=False)
