"""El video y el reel de cada nudo se montan enteros, con las voces estimadas y sin Blender ni el motor: lo que falle aquí
fallaría el día del 4K. El atado del refuerzo de cabo termina en el paso 6, y el montaje buscaba la pose del 7 (23 dic)."""
import json
import math

import numpy as np
import pytest

from nudos import armado as A
from nudos import guion as G
from nudos import montaje as M
from nudos import video as V
from nudos.armado import MESA_ESTUDIO, PILOTOS_HECHOS
from nudos.aspecto import borde_en_la_mesa
from nudos.cortado import corta
from nudos.prueba_atar import mallas_anfitrion

from conftest import modelados

CADA = 10                           # de los cuadros del motor, uno de cada tantos: lo que tarda es cuántos son


@pytest.fixture(autouse=True)
def _poses_una_vez(monkeypatch):
    """Las poses de cada nudo, armadas una sola vez: entre el video y el reel se piden seis, y en el refuerzo de cabo
    cada una tarda unos 16 s."""
    from nudos import animar
    armar, hechas = animar.poses_atado, {}

    def poses_atado(modelo):
        if id(modelo) not in hechas:
            hechas[id(modelo)] = armar(modelo)
        return list(hechas[id(modelo)])
    monkeypatch.setattr(animar, "poses_atado", poses_atado)


def _tramos_atados(slug: str, cada: int = CADA) -> list:
    """Los tramos que guardó `video.atar`, con uno de cada `cada` cuadros y el último."""
    d = V.carpeta_cuadros(slug)
    if not (d / "atado.json").exists() or not (d / "atado.npz").exists():
        pytest.skip(f"no hay atado guardado de {slug} en {d}")
    out = []
    with np.load(d / "atado.npz") as z:
        for k, t in enumerate(json.loads((d / "atado.json").read_text(encoding="utf-8"))["tramos"]):
            ks = sorted({*range(0, t["cuadros"], cada), t["cuadros"] - 1})
            vis = z[f"t{k}v"] if t.get("visible") else None
            fases = {f: (a // cada, min(b // cada, len(ks) - 1)) for f, (a, b) in t["fases"].items()}
            out.append(V.Tramo(t["n"], t["modo"], [z[f"t{k}c{i}"].astype(float) for i in ks], fases, [], {},
                               None if vis is None else [vis[i].tolist() if vis.ndim == 1 else vis[i] for i in ks]))
    return out


def _sin_atar(modelo) -> list:
    """El tramo que `video.atar` agrega a lo guardado: el del paso que levanta el anillo, que no se ata."""
    from nudos.anillo_en_video import tramo
    return [tramo(modelo)] if modelo.spec.en_anillo else []


def _montajes(modelo, tramos) -> list:
    partes, reel = G.partes(modelo.spec), G.reel(modelo.spec, por_que=True)
    return [M.montar(modelo, tramos, "horizontal", M.voces_estimadas(partes), partes),
            M.montar_reel(modelo, tramos, "vertical", M.voces_estimadas(reel))]


def _donde_se_ve_el_canto(modelo, mo) -> list:
    """Las pausas (el capítulo y el paso) en que el canto de la mesa del estudio entra en el cuadro."""
    mesa = A.info_escena(modelo, mo, "estudio", mallas_anfitrion(modelo))["mesa"]
    ancho, alto = V.FORMATOS[mo.formato]["css"]
    ve = set()
    for c in [c for c in mo.cuadros if c.escena == "estudio" and c.fase == "pausa"][::6]:
        if (np.abs(borde_en_la_mesa(c.camara, ancho / alto) - mesa["centro"]) > np.subtract(mesa["semi"], mesa["bisel"])).any():
            ve.add((mo.formato, c.capitulo, c.paso))
    return sorted(ve, key=str)


def _mas_alla_del_limite(modelo, mo) -> dict:
    """Los planos en que Blender deja de dibujar algo que se ve, por estar más allá del límite de la cámara (`video._lejos`), y a
    cuánto está: la cuerda, el palo o la tabla, y la mesa, por la que se tira un rayo desde cada punto de una rejilla del cuadro."""
    from nudos.video import _mirar
    x, y = (q.ravel() for q in np.meshgrid(np.linspace(-1, 1, 9), np.linspace(-1, 1, 41)))
    mallas = mallas_anfitrion(modelo)
    mesas = {e: A.info_escena(modelo, mo, e, mallas)["mesa"] for e in ("estudio", "campamento")}
    anfitrion, fuera = M._anfitrion_puntos(modelo.spec), {}
    for p in mo.planos:
        if p.escena not in mesas:
            continue
        mesa = mesas[p.escena]
        for c in mo.cuadros[p.desde:p.hasta:6] + mo.cuadros[p.hasta - 1:p.hasta]:
            pos = np.asarray(c.camara["pos"], float)
            ejes = _mirar(pos, np.asarray(c.camara["target"], float))[:3, :3]
            th = math.tan(math.radians(c.camara["fov"]) / 2)
            rayos = np.column_stack([x * th * c.camara["aspecto"], y * th, -np.ones(len(x))]) @ ejes.T
            rayos = rayos[rayos[:, 2] < -1e-6]
            hondo = -pos[2] / rayos[:, 2]           # los rayos avanzan 1 d de fondo por unidad
            en = (np.abs((pos + hondo[:, None] * rayos)[:, :2] - mesa["centro"]) <= mesa["semi"]).all(axis=1)
            cosas = np.vstack([np.asarray(c.X, float)[::10], np.reshape(anfitrion, (-1, 3))])
            peor = max(hondo[en].max(initial=0.0), ((pos - cosas) @ ejes[:, 2]).max())
            if peor > V._datos_camara(c.camara)["lejos"]:
                fuera[p.capitulo] = max(fuera.get(p.capitulo, 0), round(float(peor)))
    return fuera


# Las ✓ que van en el chicote, fuera del nudo.
EN_EL_CHICOTE = {"El chicote queda suelto", "Sobra el ancho de tu mano"}
# Lo que nombra la voz y su etiqueta no puede tapar, en d a lo largo de la cuerda: el chicote enrollado del diagonal (28 dic).
SIN_TAPAR = {"amarre-diagonal": {"La vuelta de braza, apretada": (0, 19)}}


def _revisa_las_marcas(modelo, mo) -> None:
    """25 dic: al apretar, la cuerda corre por el nudo, y la ✓ se iba con ella al firme o a la punta, con el nudo fuera del cuadro.
    Las de `MARCA_APRETADA`, en el nudo que está atado hoy, caen en él (o en el chicote), sin otra vuelta encima y con el nudo en
    el cuadro. Y la primera ✓ no sale encima de la tarjeta de capítulo."""
    from scipy.spatial import cKDTree
    slug, (W, H) = modelo.spec.slug, V.FORMATOS[mo.formato]["css"]
    marcas = [t for t in mo.tarjetas if t["tipo"] == "revisa"]
    assert tuple(t["etiqueta"] for t in marcas if "izquierda" in t) == M.ETIQUETA_IZQUIERDA.get(slug, ()), "una etiqueta cambió"
    suyas = M.MARCA_APRETADA.get(slug, {})
    assert set(suyas) <= {t["etiqueta"] for t in marcas}, "una etiqueta cambió en la especificación"
    if not marcas:
        return
    if slug not in M.MARCA_SIN_ESPERA:
        espera = next(a for c, a, _ in mo.capitulos if c == "verificacion") + M.CAPITULO
        assert not [q for q in marcas[0]["ruta"] if q[0] < espera - 0.05 and M._sobre_el_letrero(q[1], q[2], W)]
    if not suyas:
        return
    from nudos.animar import poses_atado
    h = poses_atado(modelo)[-1].h
    for t in marcas:
        if t["etiqueta"] not in suyas:
            continue
        a, b, s = suyas[t["etiqueta"]][:3]
        c = mo.cuadros[round((t["desde"] + t["hasta"]) / 2 * mo.fps)]
        X, k = np.asarray(c.X, float), int(round(s / h))
        assert b <= len(X) * h, t["etiqueta"]
        # Enfoca su punto o el que pide su toma: el trípode, el de la previa aprobada, para que sus cuadros no cambien de nombre.
        toma = suyas[t["etiqueta"]][3] if len(suyas[t["etiqueta"]]) > 3 else {}
        assert c.foco == pytest.approx(X[int(round(toma.get("foco", s) / h))] + np.array([0.0, 0.0, 0.5])), t["etiqueta"]
        # El nudo: de donde la cuerda se toca por primera vez con otra parte suya a la última.
        i, j = np.array(list(cKDTree(X).query_pairs(1.3))).T
        lejos = np.abs(i - j) * h > 4.0
        nudo = min(i[lejos].min(), j[lejos].min()), max(i[lejos].max(), j[lejos].max())
        if t["etiqueta"] in EN_EL_CHICOTE:
            assert (len(X) - k) * h < 10, t["etiqueta"]
        else:
            assert nudo[0] - 2.5 / h <= k <= nudo[1] + 2.5 / h, t["etiqueta"]
        # Nada de la cuerda tapa el punto.
        pos = np.asarray(c.camara["pos"], float)
        u = (pos - X[k]) / np.linalg.norm(pos - X[k])
        otras = X[np.abs(np.arange(len(X)) - k) * h > 2.0]
        assert cKDTree(otras).query(X[k] + np.arange(0.5, 14.0, 0.05)[:, None] * u)[0].min() > 0.45, t["etiqueta"]
        # La etiqueta (letra de 36 px, a 54 del punto) cabe entera cuando la cámara ya llegó: cada letra, media de alto a lo sumo.
        x = t["ruta"][len(t["ruta"]) // 2][1]
        x = W - x if "izquierda" in t else x
        assert x > 36 and x + 54 + 52 + 18 * len(t["etiqueta"]) < W, t["etiqueta"]
        if t["etiqueta"] in SIN_TAPAR.get(slug, {}):
            de, hasta = (int(d / h) for d in SIN_TAPAR[slug][t["etiqueta"]])
            dx, dy = (np.array([M._proyectar(c.camara, p, (W, H)) for p in X[de:hasta + 1]])
                      - M._proyectar(c.camara, X[k], (W, H))).T
            dx = -dx if "izquierda" in t else dx
            assert not ((dx > 54) & (dx < 54 + 52 + 18 * len(t["etiqueta"])) & (np.abs(dy) < 42)).any(), t["etiqueta"]
        # Y lo que encuadra está en el cuadro.
        xy = np.array([M._proyectar(c.camara, p, (W, H)) for p in X[int(a / h):int(b / h) + 1:5]])
        assert ((xy > 0) & (xy < (W, H))).all(axis=1).mean() > 0.97, t["etiqueta"]


def test_la_luz_del_repaso_de_la_braza_viene_de_frente(modelos):
    """25 dic: con la luz de siempre, el enrollado queda a la sombra del palo. Se gira solo en ese capítulo, que empieza con un
    corte de toma, ya en la primera ✓; en los demás capítulos y nudos, la luz es la de su escena."""
    from types import SimpleNamespace
    escenas = {"estudio": {"luz": {"az": 0.5, "escala": 20.0, "centro": [0.0, 0.0]}}}
    for slug in ("vuelta-de-braza", "ballestrinque"):
        for tipo in ("pasos", "revisa", "corte"):
            luz = A._luz(modelos[slug].spec, escenas, SimpleNamespace(tipo=tipo, escena="estudio", cuerpos=False), [])
            if (slug, tipo) == ("vuelta-de-braza", "revisa"):
                assert luz == {**escenas["estudio"]["luz"], "az": pytest.approx(0.5 + math.radians(70))}
            else:
                assert luz is None
    mo = _montajes(modelos["vuelta-de-braza"], _tramos_atados("vuelta-de-braza"))[0]
    a = next(p.desde for p in mo.planos if p.tipo == "revisa")
    salto = np.linalg.norm(np.subtract(mo.cuadros[a].camara["pos"], mo.cuadros[a - 1].camara["pos"]))
    assert salto > 5.0 and np.linalg.norm(np.subtract(mo.cuadros[a + 1].camara["pos"], mo.cuadros[a].camara["pos"])) < 0.5


def test_el_limite_de_la_camara_crece_solo_cuando_esta_lejos():
    """25 dic: hasta 375 d de lo que mira, el límite es el de siempre y el cuadro conserva su nombre, para que los hechos sirvan. Más
    lejos, crece y entra en el nombre: si no, se reutilizaría el que salió cortado."""
    h = 0.5
    X = np.column_stack([np.arange(40) * h, np.zeros(40), np.full(40, 0.5)])

    def nombre(d):
        cam = {"pos": np.array([0.0, -d, 0.0]), "target": np.zeros(3), "fov": 30.0, "aspecto": 1.0, "centro": [0.0, 0.0], "extension": 9.0}
        assert V._datos_camara(cam)["lejos"] == (500.0 if d <= 375 else pytest.approx(2 * d))
        return V._clave(V.Cuadro(X, 1, "pausa", None, camara=cam), h, False, "previa", "base"), cam

    for d in (40.0, 374.9, 375.0, 375.1, 520.0):
        clave, cam = nombre(d)
        # El nombre de antes, escrito aquí.
        antes = V._huella(np.round(X, 5), V.tramos_de(V.Cuadro(X, 1, "pausa", None, camara=cam), len(X), h, False),
                          np.round(V._datos_camara(cam)["matriz"], 6).tolist(), cam["centro"], 9.0, "previa", "base", 0.0, None)
        assert (clave == antes) == (d <= 375), d
    # El límite no está en el código que lleva la huella de todos los cuadros.
    assert "nudos/video.py" not in V.CODIGO_RENDER


@pytest.mark.parametrize("slug", modelados())
def test_el_video_y_el_reel_de_cada_nudo_atado_se_montan(slug, modelos):
    modelo = modelos[slug]
    tramos = _tramos_atados(slug) + _sin_atar(modelo)
    pasos = [p.n for p in modelo.spec.pasos]
    # El atado llega hasta el último paso, o hasta el de antes si ese corta las puntas.
    assert max(t.n for t in tramos if t.modo != "apretar") == pasos[-1] - corta(modelo)
    for mo in _montajes(modelo, tramos):
        assert [(t["n"], t["total"]) for t in mo.tarjetas if t["tipo"] == "paso"] == [(n, len(pasos)) for n in pasos]
        assert [d.clave for d in mo.dichos if d.clave.startswith("paso-")] == [f"paso-{n}" for n in pasos]
        assert all(np.isfinite(c.camara["pos"]).all() for c in mo.cuadros[::60])
        if slug not in PILOTOS_HECHOS:
            assert _donde_se_ve_el_canto(modelo, mo) == []
        assert _mas_alla_del_limite(modelo, mo) == {}, mo.formato
        if mo.formato == "horizontal":
            _revisa_las_marcas(modelo, mo)


def _letreros_del_cierre(tarjeta) -> list:
    """Dónde quedan el nombre, el grupo, la dirección y el logo en el cierre del reel (px de CSS), medidos en Edge."""
    from nudos import tarjetas as T
    from nudos.imprimir import chrome
    with chrome() as navegador:
        pagina = navegador.new_page(viewport={"width": 1080, "height": 1920})
        pagina.set_content(T.pagina_video([tarjeta], "vertical"), wait_until="load")
        pagina.evaluate("() => window.listo")
        return pagina.evaluate("""(t) => {
            window.cuadro(t);
            const c = document.querySelector('.t-cierre'), r = document.createRange(), caja = q => [q.left, q.top, q.right, q.bottom];
            const renglones = ['.grande', '.grupo'].flatMap(s => { r.selectNodeContents(c.querySelector(s)); return [...r.getClientRects()]; });
            return [...renglones, ...['.url', '.escudo-grupo'].map(s => c.querySelector(s).getBoundingClientRect())].map(caja); }""",
                               (tarjeta["final"] + tarjeta["hasta"]) / 2)


@pytest.mark.parametrize("slug", [s for s in modelados() if s not in M.SEGURIDAD_HECHA])
def test_los_cuadros_quietos_enfocan_algo_que_se_ve(slug, modelos):
    """25 dic: el adujado enfocaba la punta de la cuerda que falta por atar, que no se ve: un «Correcto» salía negro, y otro, borroso."""
    from nudos import lado
    from nudos.aspecto import _profundidad
    modelo = modelos[slug]
    for mo in _montajes(modelo, _tramos_atados(slug) + _sin_atar(modelo)):
        for clave, q in mo.quietos.items():
            X = V.visto(q, mo.h)[0]
            z = np.array([_profundidad(q.camara, p) for p in X])
            xy = lado.proyectar(q.camara, X, (1.0, 1.0))
            z = z[(z > 0) & (xy > 0).all(axis=1) & (xy < 1).all(axis=1)]
            foco = A._foco_quieto(modelo.spec, q, mo.h)
            assert min(z) - 3 < foco < max(z) + 3, (mo.formato, clave)
            # Con algo resaltado a la vista, el foco cae ahí, o en la punta si está a esa distancia: en el prusik iba en el borde de
            # abajo, y en el reel del rizo, en la punta, y lo que explica el error salía blando.
            if q.foco is None and q.resaltado:
                a, b = (int(round(s / mo.h)) for s in q.resaltado)
                r = [_profundidad(q.camara, p) for p, (x, y) in zip(X[a:b + 1], xy[a:b + 1]) if 0 < x < 1 and 0 < y < 1]
                assert not r or min(r) - 1.01 <= foco <= max(r) + 1.01, (mo.formato, clave)


@pytest.mark.parametrize("slug", modelados())
def test_la_previa_del_reel_mira_desde_el_mismo_lado_que_el_4k(slug, modelos):
    """25 dic: el vertical gira el nudo hasta 90° y su previa no giraba, así que Gabriel aprobaba un reel que no era. En los 36,
    los dos miran igual al empezar y al terminar cada paso, el apretado, la apertura, el cierre y lo demás del reel."""
    from nudos import camara as K
    modelo = modelos[slug]
    tramos, voces = _tramos_atados(slug) + _sin_atar(modelo), M.voces_estimadas(G.reel(modelo.spec, por_que=True))

    def lados(formato):
        mo, d = M.montar_reel(modelo, tramos, formato, voces), {}
        for k, p in enumerate(mo.planos):
            cs = mo.cuadros[p.desde:p.hasta]
            for n in sorted({c.paso for c in cs}):
                suyos = [c.camara for c in cs if c.paso == n]
                d[k, p.tipo, p.clave, n] = [K.angulos(suyos[i]) for i in (0, -1)]
        return d
    previa, final = lados("previa-vertical"), lados("vertical")
    assert previa.keys() == final.keys()
    for k, dos in previa.items():
        for (_, polar, az), (_, polar4, az4) in zip(dos, final[k]):
            assert abs(math.remainder(az - az4, 2 * math.pi)) < math.radians(2), k
            assert abs(polar - polar4) < math.radians(2), k


# La cámara del reel (desde dónde y a qué mira) al terminar el último paso y al empezar y terminar el cierre, en los que ya tienen su
# 4K aprobado: con otra, sus cuadros se llamarían distinto y habría que dibujarlos otra vez. Sacada el 25 dic, antes del cambio.
HECHAS = {
    "as-de-guia": ((-60.86, -62.32, 102.2, -3.58, 1.15, -3.52), (-131.74, -1.79, 56.35, 3.21, 5.87, 3.8),
                   (-170.16, -21.15, 73.39, -36.65, -0.04, 20.84)),
    "eslinga-de-andamio": ((-79.55, -74.88, 132.17, -4.78, 5.93, -3.98), (104.48, 7.41, 50.78, -10.59, 0.84, 5.97),
                           (139.25, 24.12, 67.16, 25.41, 6.08, 22.36)),
    "amarre-cuadrado": ((-22.36, 73.03, 97.12, 2.3, -2.1, -0.66), (23.13, 280.37, 127.93, 1.3, -13.98, 13.18),
                        (-7.93, 372.07, 168.59, -0.21, 77.02, 53.84)),
    "ballestrinque": ((-54.04, -14.88, 67.73, -1.36, 1.38, -0.43), (-98.21, 8.06, 44.05, 3.8, 0.61, 4.29),
                      (-138.65, -3.08, 61.66, -36.41, -0.3, 21.89))}


@pytest.mark.parametrize("slug", HECHAS)
def test_los_reels_ya_aprobados_en_4k_no_cambian_de_camara(slug, monkeypatch):
    from nudos.construir import construir
    from nudos.spec import cargar
    assert set(HECHAS) == set(M.SEGURIDAD_HECHA) and not set(HECHAS) & set(M.CIERRE_BAJO)
    monkeypatch.setenv("NUDOS_MOTOR", "1")       # como la orden `video`
    modelo, tramos = construir(cargar(slug)), _tramos_atados(slug, cada=1)
    voces = M.voces_estimadas(G.reel(modelo.spec, por_que=True))
    cs = M.montar_reel(modelo, tramos + _sin_atar(modelo), "vertical", voces).cuadros
    cierre = [c for c in cs if c.capitulo == "cierre"]
    for c, va in zip(([c for c in cs if c.capitulo == "pasos"][-1], cierre[0], cierre[-1]), HECHAS[slug], strict=True):
        assert np.allclose(np.r_[c.camara["pos"], c.camara["target"]], va, atol=0.006), slug


SUBTITULOS = 1250      # px: donde empiezan (`.t-subtitulos` en tarjetas.css)


@pytest.mark.parametrize("slug", modelados())
def test_en_el_cierre_del_reel_ningun_letrero_tapa_el_nudo(slug, modelos, con_chrome):
    """25 dic: con el nombre en dos renglones, la dirección tapaba casi todo el nudo de la media llave. En los 36, el nudo (de
    cada cuerda, del primer cruce al último, con el grueso de la cuerda) queda entre la dirección y los subtítulos en todo el cierre."""
    modelo = modelos[slug]
    mo = _montajes(modelo, _tramos_atados(slug) + _sin_atar(modelo))[1]
    cuadros = [c for p in mo.planos if p.capitulo == "cierre" for c in mo.cuadros[p.desde:p.hasta]]
    X = V.entre_cruces(cuadros[0].X, mo.h)
    letreros = _letreros_del_cierre(next(t for t in mo.tarjetas if t["tipo"] == "cierre"))
    assert len(letreros) in (4, 5)
    for c in cuadros[::15] + cuadros[-1:]:
        uv, px = M._en_el_cuadro(c.camara, X, (1080, 1920))
        for x0, y0, x1, y1 in letreros:
            d = np.hypot(np.clip(np.maximum(x0 - uv[:, 0], uv[:, 0] - x1), 0, None), np.clip(np.maximum(y0 - uv[:, 1], uv[:, 1] - y1), 0, None))
            assert (d >= px / 2).all(), (slug, round(float(y1)))
        # El trípode, aprobado el 1 dic, los roza 4 px al empezar.
        assert (uv[:, 1] + px / 2).max() <= SUBTITULOS + 5, slug


def _canto_a_la_vista(mesa, camara, asp: float) -> bool:
    """Si en el cuadro asoma alguno de los cantos de la mesa que miran hacia la cámara."""
    from nudos.lado import proyectar
    pos, (cx, cy), (sx, sy) = np.asarray(camara["pos"], float), mesa["centro"], mesa["semi"]
    mira = np.asarray(camara["target"], float) - pos
    for n, lado in ((np.array([x, y, 0.0]), np.array([-y, x, 0.0])) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))):
        medio, largo = np.array([cx, cy, 0.0]) + n * [sx, sy, 0], np.abs(lado) @ [sx, sy, 0]
        P = medio + np.linspace(-largo, largo, 400)[:, None] * lado
        P = P[(P - pos) @ mira > 0]
        if (pos - medio) @ n > 0 and len(P) and ((q := proyectar(camara, P, (1, 1))) == np.clip(q, 0, 1)).all(axis=1).any():
            return True
    return False


@pytest.mark.parametrize("slug", sorted(M.SOLO_EL_NUDO))
def test_la_apertura_y_el_cierre_del_puno_y_la_mariposa_van_de_cerca(slug, modelos, monkeypatch):
    """25 dic (Gabriel, 23 dic: «Más cerca»): el nudo ocupa más del triple que con todo el firme, entero y con su punta; en
    la apertura no asoma el canto de la mesa, y la cuerda no pasa por detrás del título ni del nombre del cierre. Lo demás del
    campamento, menos la seguridad de la mariposa, y el sol, quedan como estaban."""
    from nudos.cruces import encontrar_cruces
    from nudos.lado import proyectar
    modelo = modelos[slug]
    tramos = _tramos_atados(slug)
    ahora = _montajes(modelo, tramos)
    otra_seguridad = slug in M.SEGURIDAD_LADO
    for tabla in ("SOLO_EL_NUDO", "APERTURA_LADO", "CIERRE_LADO", "SEGURIDAD_LADO"):
        monkeypatch.setattr(M, tabla, {})
    for mo, antes in zip(ahora, _montajes(modelo, tramos)):
        mesa = A.info_escena(modelo, mo, "campamento", mallas_anfitrion(modelo))["mesa"]
        video, asp = mo.formato == "horizontal", mo.cuadros[0].camara["aspecto"]
        X = mo.cuadros[-1].X
        s = [x for c in encontrar_cruces(X, mo.h) for x in (c.sa, c.sb)]
        nudo = slice(int(min(s) / mo.h), int(max(s) / mo.h) + 1)
        for p, q in zip(mo.planos, antes.planos):
            assert (p.tipo, p.desde, p.hasta) == (q.tipo, q.desde, q.hasta)
            for i in range(p.desde, p.hasta, 30):
                c, d = mo.cuadros[i].camara, antes.cuadros[i].camara
                if p.clave == "seguridad" and otra_seguridad:
                    # 28 dic, la mariposa: de cerca, entero, encima de su tarjeta (hasta el 61 % del alto) y sin el canto.
                    c, d = (M.equivalente(m.cuadros[i].camara, m.cuadros[i].zoom) for m in (mo, antes))
                    xy, de_antes = proyectar(c, X, (1, 1)), proyectar(d, X, (1, 1))
                    assert np.ptp(xy[nudo, 1]) > 3 * np.ptp(de_antes[nudo, 1])
                    cerca = xy[nudo.start:]
                    assert (cerca > 0.02).all() and (cerca < 0.98).all() and cerca[:, 1].max() < 0.55
                    assert not _canto_a_la_vista(mesa, c, asp), i
                    continue
                if p.tipo not in ("orbita", "cierre", "final"):
                    assert np.array_equal(c["pos"], d["pos"]) and np.array_equal(c["target"], d["target"]), p
                    continue
                if p.tipo == "final":
                    continue
                xy, de_antes = proyectar(c, X, (1, 1)), proyectar(d, X, (1, 1))
                assert np.prod(np.ptp(xy[nudo], axis=0)) > 3 * np.prod(np.ptp(de_antes[nudo], axis=0))
                cerca = xy[nudo.start:]
                assert (cerca > 0.02).all() and (cerca < 0.98).all()
                if p.tipo == "orbita":
                    assert not _canto_a_la_vista(mesa, c, asp), i
                    assert cerca[:, 1].max() < 0.64 if video else cerca[:, 1].min() > 0.25      # el título
                elif video:
                    ve = X[(X - c["pos"]) @ np.subtract(c["target"], c["pos"]) > 0]
                    x, y = proyectar(c, ve, (1, 1)).T
                    assert not ((x > 0.03) & (x < 0.76) & (y > 0.29) & (y < 0.57)).any()        # el nombre del cierre
                    assert not ((x > 0.21) & (x < 0.66) & (y > 0.29) & (y < 0.735)).any()       # y su dirección
                else:
                    assert cerca[:, 1].min() > 0.46
        primera = next(c for c in antes.cuadros if c.capitulo == "apertura").camara
        assert math.remainder(A._az(mo.sol_de) - A._az(primera), 2 * math.pi) == pytest.approx(0.0, abs=1e-6)


def test_solo_el_refuerzo_de_cabo_corta_las_puntas(modelos):
    assert [s for s in modelados() if corta(modelos[s])] == ["refuerzo-de-cabo"]


def _tapada(modelo, X, h: float, k: int, camara) -> bool:
    """Si, visto desde la cámara, el cabo u otra vuelta tapan casi toda la punta k (0 o −1) de la cuerda X."""
    from scipy.spatial import cKDTree

    from nudos.anfitrion import solido
    cabo, camara, lejos = solido(modelo.spec.anfitrion), np.asarray(camara, float), np.arange(len(X)) * h
    vueltas = cKDTree(X[np.abs(lejos - lejos[k]) > 2.0])
    u = (X[k] - camara) / np.linalg.norm(X[k] - camara)
    de_lado = np.cross(u, [0, 0, 1.0]) / np.linalg.norm(np.cross(u, [0, 0, 1.0]))
    tapados, giros = 0, np.linspace(0, 2 * np.pi, 13)[:-1]
    for a in giros:
        p = X[k] + 0.4 * (np.cos(a) * de_lado + np.sin(a) * np.cross(de_lado, u))
        L = p - u * np.arange(0.5, 14.0, 0.05)[:, None]           # de la punta hacia la cámara
        x, _, r = cabo.cilindricas(L)
        tapados += ((r < cabo.rb - 0.5) & (x < 0)).any() or vueltas.query(L)[0].min() < 0.5
    return tapados >= len(giros) - 2


def test_el_refuerzo_de_cabo_termina_con_las_puntas_cortadas(modelos):
    """Gabriel, 23 dic: «Puntas cortadas». Después del 6, un corte de toma, y el 7 va quieto, con su voz y su tarjeta; del 7
    al cierre, y en la apertura, la cuerda es la del final del 6 sin lo que asoma, y las vueltas no se mueven. Con las poses de
    la especificación, sin nada guardado."""
    from nudos.anfitrion import solido
    from nudos.animar import poses_atado
    from nudos.cortado import cuerda_cortada
    modelo = modelos["refuerzo-de-cabo"]
    PP = poses_atado(modelo)
    assert [p.n for p in PP] == [1, 2, 3, 4, 5, 6]
    Y, h = PP[-1].puntos, PP[-1].h
    corte = cuerda_cortada(modelo, PP[-1])
    i = int(round(corte.quitado / h))
    j = i + len(corte.puntos)
    assert corte.n == 7 and np.array_equal(corte.puntos, Y[i:j])
    assert 20 < i * h < 24 and 12 < (len(Y) - j) * h < 16            # el extremo corto y el chicote
    # Cada punta queda debajo de una vuelta: otra cuerda le pasa justo por fuera, a un grueso.
    x, a, r = solido(modelo.spec.anfitrion).cilindricas(corte.puntos)
    for k in (0, len(x) - 1):
        da = np.abs((a - a[k] + np.pi) % (2 * np.pi) - np.pi)
        encima = (np.hypot(x - x[k], 3.5 * da) < 0.3) & (r > r[k] + 0.7)
        assert encima.any(), k

    for partes in (G.partes(modelo.spec), G.reel(modelo.spec)):
        assert [p.tarjeta["total"] for p in partes if p.capitulo == "pasos"] == [7] * 7
    tramos = [V.Tramo(B.n, "mano", [A.puntos, A.puntos, B.puntos], {}, [], {}, [A.visible, A.visible, B.visible])
              for A, B in zip(PP[:-1], PP[1:])]
    for mo in _montajes(modelo, tramos):
        q = next(p for p in mo.planos if p.tipo == "corte")
        antes = next(p for p in mo.planos if p.tipo == "pasos")
        siete = next(t for t in mo.tarjetas if t["tipo"] == "paso" and t["n"] == 7)
        voz = next(d for d in mo.dichos if d.clave == "paso-7")
        assert antes.hasta == q.desde and abs(q.desde / mo.fps - siete["desde"]) <= 0.5 / mo.fps + 1e-9
        assert q.desde / mo.fps < voz.t and voz.fin < q.hasta / mo.fps
        assert np.array_equal(mo.cuadros[q.desde - 1].X, Y)
        for c in mo.cuadros[q.desde:q.hasta]:
            assert c.paso == 7 and np.array_equal(c.X, corte.puntos)
        # Es otra toma, más cerca, y la cámara no da más saltos.
        lejos = [np.linalg.norm(np.subtract(c.camara["pos"], c.camara["target"])) for c in mo.cuadros[q.desde - 1:q.hasta]]
        assert lejos[1] < 0.9 * lejos[0] and np.abs(np.diff(lejos[1:])).max() < 0.1
        # Gabriel, 23 dic («Sí, del otro lado»): en la apertura no se ve ninguna de las dos puntas cortadas.
        for c in [c for c in mo.cuadros if c.capitulo == "apertura"][::10]:
            assert all(_tapada(modelo, corte.puntos, h, k, c.camara["pos"]) for k in (0, -1)), mo.formato
        # Y el sol se queda donde estaba, el de la apertura de antes, que sí dejaba ver una: el cierre no cambia.
        assert not all(_tapada(modelo, corte.puntos, h, k, mo.sol_de["pos"]) for k in (0, -1)), mo.formato
        for c in mo.cuadros:
            if c.capitulo in ("apertura", "verificacion", "seguridad", "cierre"):
                assert np.array_equal(c.X, corte.puntos), c.capitulo
        # Un cordel recién cortado no lleva cinta; con las puntas enteras, sí.
        for c in (*mo.cuadros, *mo.quietos.values()):
            assert c.cinta == (len(c.X) != len(corte.puntos))
        assert {m for _, _, m in V.tramos_de(mo.cuadros[q.desde], len(corte.puntos), h, True)} == {0}
        assert {m for _, _, m in V.tramos_de(mo.cuadros[q.desde - 1], len(Y), h, True)} == {0, 1, 2}
        # El cierre mira el cabo atravesado: de punta se veían los dos cortes.
        cierre = mo.cuadros[next(p.desde for p in mo.planos if p.tipo == "cierre")].camara
        assert abs(cierre["pos"][1] - cierre["target"][1]) > 1.4 * abs(cierre["pos"][0] - cierre["target"][0])
    # «Vueltas apretadas» mira lo mismo que antes, sin lo que se cortó.
    P = {**{p.n: p for p in PP}, 7: corte}
    a, b = M.region_mira(modelo, P, "seno-vueltas")
    c, d = M._en_el_terminado(P, corte.puntos, None, (a, b))
    assert a < corte.quitado and c == 0.0 and d == pytest.approx(b - corte.quitado)
    assert np.array_equal(corte.puntos[int(round(d / h))], Y[int(round(b / h))])


def test_un_paso_se_acerca_solo_en_parte(modelos, monkeypatch):
    # Gabriel, 23 dic («Más cerca»): donde la toma entera dejaba la punta fuera, el paso empieza o termina a medio camino entre la
    # de antes y la de cerca. Solo cambia ese paso, y solo en el formato que se nombra.
    for clave in V.ENCUADRE_PARTE:
        assert clave[:2] in V.ENCUADRE_CERCA, clave
    assert set(V.ENCUADRE_ALTO) <= V.ENCUADRE_CERCA
    m = modelos["tensor"]
    sim = V.simulacion(m, _tramos_atados("tensor"))[0]
    lejos = lambda c: float(np.linalg.norm(np.subtract(c["pos"], c["target"])))

    def tomas(cerca, parte, formato):
        monkeypatch.setattr(V, "ENCUADRE_CERCA", cerca)
        monkeypatch.setattr(V, "ENCUADRE_PARTE", parte)
        return {n: tuple(map(lejos, c)) for n, c in V.tomas(m, sim, formato)[0].items()}

    cerca, parte = V.ENCUADRE_CERCA, {("tensor", 5): (0.0, 0.5), ("tensor", 5, "vertical"): (0.0, 0.0)}
    for formato, u in (("horizontal", 0.5), ("vertical", 0.0)):
        antes = tomas(cerca - {("tensor", 5)}, {}, formato)
        entera, a_medias = tomas(cerca, {}, formato), tomas(cerca, parte, formato)
        assert entera[5][1] < 0.8 * antes[5][1]
        assert a_medias[5][0] == pytest.approx(antes[5][0])
        assert a_medias[5][1] == pytest.approx(antes[5][1]) if u == 0 else entera[5][1] < a_medias[5][1] < antes[5][1]
        assert {n: c for n, c in a_medias.items() if n != 5} == {n: c for n, c in entera.items() if n != 5}
        # Contando con que la cuerda sube más, la toma cercana de ese paso queda más lejos, y las demás no cambian.
        with monkeypatch.context() as otro:
            otro.setattr(V, "ENCUADRE_ALTO", {("tensor", 5): 30.0})
            alta = tomas(cerca, {}, formato)
        assert alta[5][1] > entera[5][1] and all(alta[n] == entera[n] for n in alta if n != 5)


def _donde(t: dict, caja, css) -> list[float]:
    """La caja de la tarjeta de un paso donde la dejó `lado.poner`."""
    from nudos.lado import al_otro
    x0, y0, x1, y1 = al_otro(caja, t["lado"], css)
    y0, y1 = (css[1] - y1, css[1] - y0) if t.get("arriba") else (y0, y1)
    return [x0, y0 + t.get("baja", 0), x1, y1 + t.get("baja", 0)]


# Las pausas que se alejan más de un 30 %, y hasta cuánto (Gabriel, 24 dic, con la lámina: «Sí, los cuatro»).
MAS_LEJOS = {("nudo-aguja", 1, "horizontal"): 1.42, ("nudo-aguja", 1, "vertical"): 1.53, ("nudo-aguja", 2, "vertical"): 1.43}


@pytest.mark.parametrize("slug,formato", sorted({(s, f) for s, _, f in V.ENCUADRE_PUNTA}))
def test_en_las_pausas_se_ve_la_punta(slug, formato, monkeypatch, tmp_path, con_chrome):
    """Gabriel, 24 dic: «Sí, en todos». En la pausa de cada paso de `ENCUADRE_PUNTA`, la punta queda a 40 px o más del borde y lo
    atado no se sale; la tarjeta del paso no tapa ni una ni lo otro (la gestora, 24 dic); la cámara no se aleja más de un 30 %, salvo
    en las de `MAS_LEJOS`, y las demás tomas quedan igual."""
    from nudos import lado
    from nudos.construir import construir
    from nudos.prueba_atar import mallas_anfitrion
    from nudos.spec import cargar
    from nudos.video import FORMATOS
    # Con todos los cuadros: con uno de cada diez, la cámara llega a la pausa cuando todavía va en camino.
    tramos, pasos = _tramos_atados(slug, cada=1), {n for s, n, f in V.ENCUADRE_PUNTA if (s, f) == (slug, formato)}
    monkeypatch.setenv("NUDOS_MOTOR", "1")       # como la orden `video`: sin las poses del motor, la cámara es otra
    m = construir(cargar(slug))
    tramos += _sin_atar(m)
    P, h = {p.n: p for p in V.poses_de(m)}, m.pasos[-1].h
    sim, css = V.simulacion(m, tramos)[0], FORMATOS[formato]["css"]
    hoy = V.tomas(m, sim, formato)[0]
    reel = formato == "vertical"
    partes = G.reel(m.spec, por_que=True) if reel else G.partes(m.spec)
    voces = M.voces_estimadas(partes)

    def montaje():
        return M.montar_reel(m, tramos, formato, voces) if reel else M.montar(m, tramos, formato, voces, partes)
    mo = montaje()
    lado.poner(m, mo, mallas_anfitrion(m), tmp_path / "cajas.json")
    cajas = json.loads((tmp_path / "cajas.json").read_text(encoding="utf-8"))[formato]["cajas"]["justa"]
    tarjetas = [(t["desde"], t["hasta"], _donde(t, caja, css)) for t, caja in
                zip([t for t in mo.tarjetas if t["tipo"] == "paso"], cajas)]
    pausas = [(i / mo.fps, c) for i, c in enumerate(mo.cuadros)
              if c.capitulo == "pasos" and c.paso in pasos and c.fase == "pausa"]
    assert {c.paso for _, c in pausas} == pasos
    atado = lambda c: V.entre_cruces(c.X, h) if (slug, c.paso, formato) in V.ENCUADRE_AL_NUDO else V.lo_atado(      # noqa: E731
        P, c.paso, c.X, m.spec.plantilla is not None)
    for s, c in pausas:
        # La cuerda que se dibuja, con su grueso y con el firme de más, no roza la tarjeta.
        X = V.dibujada(c, h)[0]
        d = float(np.linalg.norm(np.subtract(c.camara["pos"], c.camara["target"])))
        radio = 0.5 * css[1] / 2 / (d * math.tan(math.radians(c.camara["fov"]) / 2))
        xy = lado.proyectar(c.camara, X, css)
        for caja in (caja for desde, hasta, caja in tarjetas if desde <= s < hasta):
            assert lado.al_aire(xy, np.full(len(X), radio), caja) > 0, (c.paso, round(s, 1), caja)
        for X, borde in ((V.puntas_vistas(c.X, h, P.get(c.paso, P[max(P)]), c.paso not in P), 40), (atado(c), 0)):
            q = lado.proyectar(c.camara, X, css)
            assert (q > borde).all() and (np.array(css) - q > borde).all(), (c.paso, borde, q.min(axis=0), q.max(axis=0))
    monkeypatch.setattr(V, "ENCUADRE_PUNTA", {})
    antes = V.tomas(m, sim, formato)[0]
    lejos = lambda c: float(np.linalg.norm(np.subtract(c["pos"], c["target"])))         # noqa: E731
    for n in hoy:
        for i, k in enumerate((n - 1, n)):
            assert np.allclose(hoy[n][i]["pos"], antes[n][i]["pos"]) == (k not in pasos), (n, i)
            assert lejos(hoy[n][i]) / lejos(antes[n][i]) > 0.99, (n, i)
    # Lo que se aleja se mide en la pausa del montaje, que es lo que se ve: la cámara de la toma solo entra en parte.
    for c, d in zip(mo.cuadros, montaje().cuadros, strict=True):
        if c.capitulo == "pasos" and c.paso in pasos and c.fase == "pausa":
            tope = MAS_LEJOS.get((slug, c.paso, formato), 1.31)
            assert (d.paso, d.fase) == (c.paso, c.fase) and lejos(c.camara) / lejos(d.camara) < tope, c.paso


def test_la_regla_de_la_punta_no_toca_los_pilotos():
    """El as de guía y el amarre cuadrado ya están dibujados en 4K, y la eslinga de andamio se pregunta aparte."""
    assert not {s for s, _, _ in V.ENCUADRE_PUNTA} & {"as-de-guia", "amarre-cuadrado", "eslinga-de-andamio"}


@pytest.mark.parametrize("slug", sorted(V.FIRME_GANCHO))
def test_el_comienzo_del_firme_no_se_enrosca(slug, monkeypatch):
    """En el constrictor 5, el comienzo del firme se doblaba en U 1,5 s, suelto en la mesa (24 dic). Se arregla solo el dibujo de
    ese paso: sin saltar, sin estirarse y sin hundirse; lo demás de la cuerda, las cámaras y la mesa quedan igual."""
    from nudos.aspecto import escenario_video
    from nudos.construir import construir
    from nudos.spec import cargar
    paso, tramos = V.FIRME_GANCHO[slug], _tramos_atados(slug, cada=1)
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    modelo = construir(cargar(slug))
    ahora = _montajes(modelo, tramos)
    monkeypatch.setattr(V, "FIRME_GANCHO", {})
    for mo, antes in zip(ahora, _montajes(modelo, tramos)):
        h, m = mo.h, int(round(V.GANCHO_LARGO / mo.h))
        cs = [c for c in mo.cuadros if c.capitulo == "pasos" and c.paso == paso and c.escena == "estudio"]
        otros = [c for c in antes.cuadros if c.capitulo == "pasos" and c.paso == paso and c.escena == "estudio"]
        giros = [M._giro_del_comienzo(c.X, h) for c in cs]
        assert max(M._giro_del_comienzo(c.X, h) for c in otros) > 150 and max(giros) < giros[0] + 35
        for c, d, o in zip(cs, cs[1:], otros[1:]):
            assert np.linalg.norm(d.X[:m] - c.X[:m], axis=1).max() < 0.05 + np.linalg.norm(o.X[m:2 * m] - c.X[m:2 * m], axis=1).max() * 2
            if not np.array_equal(d.X, o.X):
                assert np.linalg.norm(np.diff(d.X[:m + 1], axis=0), axis=1) == pytest.approx(h) and d.X[:m, 2].min() > 0.49
        assert len(mo.cuadros) == len(antes.cuadros)
        for c, d in zip(mo.cuadros, antes.cuadros):
            assert np.array_equal(c.X[m:], d.X[m:]) and (c.camara is None or np.allclose(c.camara["pos"], d.camara["pos"]))
            assert (c.capitulo, c.paso) == ("pasos", paso) or np.array_equal(c.X, d.X)
        # Y en ese paso, solo cambia el rato del gancho: de un cuadro sano a otro.
        cambia = [i for i, (c, o) in enumerate(zip(cs, otros)) if not np.array_equal(c.X, o.X)]
        dobla = [M._giro_del_comienzo(c.X, h) - giros[0] > 5 for c in otros]
        assert cambia == list(range(cambia[0], cambia[-1] + 1)) and all(dobla[i] for i in cambia) and len(cambia) < len(cs) / 2
        mesa, mesa_antes = (escenario_video([c.X for c in x.cuadros if c.escena == "estudio" and c.practica is None], [], 0.0)["mesa"]
                            for x in (mo, antes))
        assert np.allclose(mesa["centro"], mesa_antes["centro"]) and np.allclose(mesa["semi"], mesa_antes["semi"])


# Los pasos del reel cuya toma muestra la cuerda entera: ahí el comienzo se sigue viendo, junto al borde, como antes (24 dic).
CUERDA_ENTERA = {("margarita", "vertical"): {1, 2}, ("arnes-de-hombre", "vertical"): {1, 2, 6}}


@pytest.mark.parametrize("slug", sorted(V.FIRME_SIGUE))
def test_el_comienzo_del_firme_no_se_ve_en_la_mesa(slug, monkeypatch):
    """La gestora, 23 dic: en el ocho doble 4 se veía dónde empieza el firme, en medio de la mesa. Se alarga solo el dibujo, y no
    se sale de la mesa, que no cambia, ni toca el resto de la cuerda ni el palo. El que sale alto baja sin esquina."""
    from scipy.spatial import cKDTree

    from nudos.aspecto import escenario_video
    from nudos.construir import construir
    from nudos.lado import poner, proyectar
    from nudos.prueba_atar import mallas_anfitrion
    from nudos.spec import cargar
    from nudos.video import FIRME_EMPALME, FORMATOS, dibujada, firme_de_mas
    tramos = _tramos_atados(slug)
    monkeypatch.setenv("NUDOS_MOTOR", "1")       # como la orden `video`: sin las poses del motor, la cámara es otra
    modelo = construir(cargar(slug))
    mallas = mallas_anfitrion(modelo)
    palo = [np.reshape(m["pos"], (-1, 3)) for m in mallas if m["rol"] != "mesa"]
    palo = cKDTree(np.vstack(palo)) if palo else None
    assert len(modelo.spec.cuerdas) < 2          # con varias cuerdas, cada una se dibuja aparte (`dos_cuerdas_dibujo.piezas`)
    for mo in _montajes(modelo, tramos):
        poner(modelo, mo, mallas, aviso=lambda *a: None)      # con las cámaras del video: corridas para hacerle lugar a la tarjeta
        ancho, alto = FORMATOS[mo.formato]["css"]
        mesa_ = [c for c in mo.cuadros if c.escena == "estudio" and c.practica is None]
        centro, semi = np.array(escenario_video([c.X for c in mesa_], [], 0.0)["mesa"]["centro"]), MESA_ESTUDIO
        for i, c in enumerate((*mesa_, *(q for q in mo.quietos.values() if q.escena == "estudio"))):
            Y, k = dibujada(c, mo.h)[0], firme_de_mas(c, mo.h)
            (x, y), = proyectar(c.camara, Y[:1], (ancho, alto))
            entera = getattr(c, "capitulo", "") == "pasos" and c.paso in CUERDA_ENTERA.get((slug, mo.formato), ())
            assert entera or not (0 < x < ancho and 0 < y < alto), (c.capitulo, c.paso, x, y) if hasattr(c, "paso") else (x, y)
            assert (np.abs(Y[0, :2] - centro) < semi - 1.5).all() and Y[0, 2] == pytest.approx(0.5) and Y[:k, 2].min() >= 0.5
            if k and i % 10 == 0:
                resto = Y[k + int(6 / mo.h):]
                assert cKDTree(resto).query(Y[:k])[0].min() > 1
                assert palo is None or palo.query(Y[:k])[0].min() > 1
                T = np.diff(Y[:k + 2 * int(round(FIRME_EMPALME / mo.h)):5], axis=0)
                T /= np.linalg.norm(T, axis=1)[:, None]
                assert np.arccos(np.clip((T[1:] * T[:-1]).sum(axis=1), -1, 1)).max() < 5 * mo.h / 1.5      # radio de más de 1,5 d
        assert max(firme_de_mas(c, mo.h) for c in mesa_[::10]) * mo.h > 15
        assert all(c.firme is None for c in mo.cuadros if c.escena != "estudio")


def test_en_los_demas_nudos_el_firme_se_dibuja_como_se_ato(modelos):
    for mo in _montajes(modelos["tensor"], _tramos_atados("tensor")):
        assert all(c.firme is None for c in (*mo.cuadros, *mo.quietos.values()))
