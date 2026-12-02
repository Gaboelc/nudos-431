"""La cuerda de la portada (nudos/portada.py), sin Blender: el recorrido de un dibujo de una línea,
los cruces con su arriba y su abajo, el rizo de unión y la malla de tres cabos. Los dibujos son
sintéticos; los distintivos del kit de marca, si el kit está, en la última."""
import numpy as np
import pytest
from PIL import Image, ImageDraw

from nudos import portada as pt


def dibujo(trazos, tam=(400, 400), ancho=14):
    """Un dibujo de línea sobre transparente, como los íconos del kit."""
    im = Image.new("L", tam, 0)
    d = ImageDraw.Draw(im)
    r = ancho / 2
    for t in trazos:
        # Discos a lo largo del camino: un trazo grueso sin huecos.
        P = pt.remuestrear(np.array(t, float), 1.0)
        for x, y in P:
            d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return pt.adelgazar(np.asarray(im) > 128)


def elipse(cx, cy, rx, ry, n=200, t0=0.0):
    t = np.linspace(t0, t0 + 2 * np.pi, n)
    return [(cx + rx * np.cos(u), cy + ry * np.sin(u)) for u in t]


def test_un_ocho_es_un_solo_trazo_cerrado_que_sigue_derecho_en_el_cruce():
    # Un ocho: una línea cerrada que se cruza a sí misma en el medio.
    t = np.linspace(0, 2 * np.pi, 400)
    ocho = list(zip(200 + 120 * np.sin(t), 200 + 150 * np.sin(t) * np.cos(t)))
    tzs = pt.trazos_del_dibujo(dibujo([ocho]))
    assert len(tzs) == 1
    largo = np.sum(np.linalg.norm(np.diff(tzs[0].puntos, axis=0), axis=1))
    assert largo > 0.85 * np.sum(np.linalg.norm(np.diff(np.array(ocho), axis=0), axis=1))


def test_una_linea_que_termina_contra_otra_va_metida():
    # Una T: el palo termina contra la barra.
    esq = dibujo([[(60, 100), (340, 100)], [(200, 100), (200, 330)]])
    tzs = pt.trazos_del_dibujo(esq)
    assert len(tzs) == 2
    palo = min(tzs, key=lambda tz: np.ptp(tz.puntos[:, 0]))
    assert any(palo.metidas)


def tramo_plano(P, color="#ffd300"):
    P = np.column_stack([P, np.full(len(P), pt.GROSOR / 2)])
    return pt.Tramo(color, P, (False, False), np.zeros(len(P), bool), np.zeros(len(P), bool))


def test_en_un_cruce_la_cuerda_de_despues_pasa_por_encima_sin_tocar():
    d = pt.GROSOR
    a = tramo_plano(np.column_stack([np.linspace(0, 40, 400), np.full(400, 20.0)]))
    b = tramo_plano(np.column_stack([np.full(400, 20.0), np.linspace(0, 40, 400)]), "#04bc99")
    abajo, arriba = pt.alturas([a, b], d)
    i = np.argmin(np.hypot(arriba.P[:, 0] - 20, arriba.P[:, 1] - 20))
    j = np.argmin(np.hypot(abajo.P[:, 0] - 20, abajo.P[:, 1] - 20))
    assert abajo.P[j, 2] == pytest.approx(d / 2)
    assert arriba.P[i, 2] >= abajo.P[j, 2] + d * 0.99    # sin meterse en la de abajo
    assert arriba.P[0, 2] == pytest.approx(d / 2)        # y vuelve a la mesa


def test_una_union_pasa_por_debajo_aunque_vaya_despues():
    d = pt.GROSOR
    a = tramo_plano(np.column_stack([np.linspace(0, 40, 400), np.full(400, 20.0)]))
    b = tramo_plano(np.column_stack([np.full(400, 20.0), np.linspace(0, 40, 400)]), "#04bc99")
    b.debajo[:] = True
    encima, union = pt.alturas([a, b], d)
    assert encima.P[:, 2].max() > d
    assert union.P[:, 2].max() == pytest.approx(d / 2)


def test_la_misma_cuerda_no_se_cruza_consigo_por_ser_vecina():
    d = pt.GROSOR
    t = np.linspace(0, np.pi, 300)
    curva = tramo_plano(np.column_stack([20 + 10 * np.cos(t), 20 + 10 * np.sin(t)]))
    (sola,) = pt.alturas([curva], d)
    assert sola.P[:, 2].max() == pytest.approx(d / 2)


def test_el_rizo_une_dos_cuerdas_que_salen_cada_una_por_su_lado():
    izq, der = pt.rizo()
    d = pt.GROSOR
    assert izq[0, 0] < -2 * d and der[0, 0] > 2 * d          # las firmes, a cada lado
    assert np.ptp(np.r_[izq[:, 0], der[:, 0]]) < 11 * d      # chico: con sus chicotes cortos
    assert min(izq[:, 2].min(), der[:, 2].min()) >= d / 2 - 1e-6   # apoyado en la mesa


def test_la_cuerda_torcida_es_una_malla_sana_con_sus_tres_cabos_y_sus_hebras():
    d = pt.GROSOR
    P = np.column_stack([np.linspace(0, 20, 200), np.zeros(200), np.full(200, d / 2)])
    V, F = pt.cuerda_torcida(P, d, (False, False))
    assert F.min() >= 0 and F.max() < len(V)
    # Los tres cabos llenan el grosor de la cuerda, sin salirse.
    r = np.hypot(V[:, 1], V[:, 2] - d / 2)
    assert r.max() == pytest.approx(d / 2, rel=0.15)
    con_puntas, _ = pt.cuerda_torcida(P, d, (True, True))
    assert len(con_puntas) > len(V)     # las hebras sueltas de las dos puntas


def test_el_recorte_no_deshilacha_lo_que_sale_del_cuadro():
    t = tramo_plano(np.column_stack([np.linspace(0, 100, 500), np.full(500, 50.0)]))
    t.puntas = (True, True)
    (r,) = pt.recortar([t], (40, 40, 20, 20), 3)
    assert r.puntas == (False, False)
    assert r.P[:, 0].min() > 35 and r.P[:, 0].max() < 65


@pytest.fixture(scope="module")
def kit():
    if not (pt.KIT / "Stickers" / pt.ICONOS["manada"]).exists():
        pytest.skip("Sin el kit de marca (NUDOS_KIT_MARCA)")
    return pt.KIT


def test_los_cuatro_distintivos_se_recorren_casi_enteros(kit):
    for n in pt.ORDEN:
        alfa = np.asarray(Image.open(kit / "Stickers" / pt.ICONOS[n]).convert("RGBA").getchannel("A")) > 128
        esq = pt.adelgazar(alfa)
        tzs = pt.distintivo(n, kit)
        largo = sum(np.sum(np.linalg.norm(np.diff(tz.puntos, axis=0), axis=1)) for tz in tzs)
        assert largo > 0.9 * esq.sum(), n


def test_los_tramos_van_en_los_colores_de_las_secciones_y_atados_con_rizos(kit):
    trs = pt.tramos(kit)
    assert {t.color for t in trs} == set(pt.COLORES.values())
    principales = [t for t in trs if t.fijo.any()]
    assert len(principales) == 4
    assert sum(t.fijo[0] for t in principales) == 3     # tres empiezan en un rizo
    assert sum(t.fijo[-1] for t in principales) == 3    # y tres terminan en uno


def test_dentro_de_los_distintivos_ninguna_punta_se_deshilacha(kit):
    # Gabriel, 2 dic: una punta abierta en medio de la Tropa parecía cuerda reventada. Solo se
    # deshilachan las colas de los rizos y la punta del final.
    trs = pt.tramos(kit)
    assert not any(any(t.puntas) for t in trs if not t.fijo.any())
    assert sum(t.puntas[0] + t.puntas[1] for t in trs) == 3 * 2 + 1


# --------------------------------------------------------------------------
# La luz del lugar (Gabriel, 2 dic: «Me gusta más como se ve en el boceto»)
# --------------------------------------------------------------------------
def render_de_prueba(ppp=300):
    """Una cuerda amarilla con cabos claros y oscuros y su sombra negra translúcida, como sale de
    Blender: 20 × 10 mm."""
    mm = ppp / 25.4
    w, h = round(20 * mm), round(10 * mm)
    rgba = np.zeros((h, w, 4), np.float32)
    y0, y1 = round(4 * mm), round(6 * mm)
    rayas = (np.arange(w) // max(1, round(0.4 * mm))) % 2
    rgba[y0:y1, :, :3] = np.where(rayas[None, :, None] == 1, [1.0, 0.85, 0.1], [0.55, 0.42, 0.02])
    rgba[y0:y1, :, 3] = 1
    rgba[y1:y1 + round(1 * mm), :, 3] = 0.5     # la sombra de Blender, negra
    return rgba


def test_la_luz_del_lugar_baja_el_contraste_y_tine_de_azul():
    rgba = render_de_prueba()
    out = pt.luz_del_lugar(rgba)
    cuerda = rgba[..., 3] == 1
    # Menos contraste entre los cabos claros y oscuros.
    assert np.std(out[cuerda][:, 1]) < 0.85 * np.std(rgba[cuerda][:, 1])
    # Y más azul que antes, sin dejar de ser amarilla.
    antes, ahora = rgba[cuerda][:, :3].mean(0), out[cuerda][:, :3].mean(0)
    assert ahora[2] > antes[2] and ahora[0] > ahora[2] and ahora[1] > ahora[2]


def test_la_sombra_es_azul_oscura_y_no_negra():
    rgba = render_de_prueba()
    out = pt.luz_del_lugar(rgba)
    sombra = (rgba[..., 3] == 0.5)
    assert out[sombra][:, 3].mean() > 0.2
    assert np.allclose(out[sombra][:, :3].mean(0), np.array(pt.NAVY) / 255, atol=0.02)


def test_la_luz_del_lugar_da_lo_mismo_a_otros_ppp():
    a = pt.luz_del_lugar(render_de_prueba(300), 300)
    b = pt.luz_del_lugar(render_de_prueba(150), 150)
    ca = a[render_de_prueba(300)[..., 3] == 1][:, :3].mean(0)
    cb = b[render_de_prueba(150)[..., 3] == 1][:, :3].mean(0)
    assert np.allclose(ca, cb, atol=0.02)


def test_tenir_escribe_el_png_final_a_300_ppp(tmp_path):
    render = tmp_path / "render.png"
    Image.fromarray((render_de_prueba() * 255).astype(np.uint8), "RGBA").save(render)
    final = pt.tenir(render, tmp_path / "final.png")
    with Image.open(final) as im:
        assert im.mode == "RGBA" and round(im.info["dpi"][0]) == 300
        assert im.size == Image.open(render).size
