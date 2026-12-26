"""El guion del video (T22a): el formato v1.14 (`voz` y `video` en la especificación), «En la
práctica» por ideas (v1.16), lo que falta y el estilo, los tiempos estimados, los capítulos para YouTube, el reel y la hoja de revisión."""
import copy
import html
from dataclasses import replace

import pytest
import yaml

from nudos import SPECS
from nudos import guion as G
from nudos.spec import IDEAS, SpecError, cargar, desde_datos

PILOTOS = ("as-de-guia", "amarre-cuadrado", "eslinga-de-andamio")


def _datos(slug: str) -> dict:
    return yaml.safe_load((SPECS / f"{slug}.yaml").read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# El formato
# --------------------------------------------------------------------------
def test_la_especificacion_lleva_la_voz_de_cada_paso_y_el_video():
    spec = cargar("as-de-guia")
    assert all(p.voz and p.voz != " ".join(p.texto.split()) for p in spec.pasos)
    assert spec.error.voz and spec.video.apertura and spec.video.cierre and spec.video.seguridad
    revisa = spec.video.verificacion
    assert [r.lado for r in revisa].count("detras") == 1 and all(r.etiqueta for r in revisa)
    assert spec.video.aplicacion.escena in G.ESCENAS


def test_la_voz_va_en_una_sola_linea():
    for slug in PILOTOS:
        spec = cargar(slug)
        assert all("\n" not in p.voz and "  " not in p.voz for p in spec.pasos)


def test_un_campo_desconocido_en_el_video_falla():
    datos = _datos("as-de-guia")
    datos["video"]["musica"] = "fogata"
    with pytest.raises(SpecError, match="video: campos desconocidos: musica"):
        desde_datos(datos)
    datos = _datos("as-de-guia")
    datos["video"]["verificacion"][0]["camara"] = "cerca"
    with pytest.raises(SpecError, match="verificacion 1: campos desconocidos: camara"):
        desde_datos(datos)


def test_mira_nombra_algo_del_nudo():
    datos = _datos("as-de-guia")
    datos["video"]["verificacion"][0]["mira"] = "no-existe"
    with pytest.raises(SpecError, match="el segmento «no-existe» no existe"):
        desde_datos(datos)
    datos["video"]["verificacion"][0]["mira"] = "gaza[40]"
    with pytest.raises(SpecError, match="no tiene el punto 40"):
        desde_datos(datos)
    # En un nudo de plantilla, un hito.
    datos = _datos("amarre-cuadrado")
    datos["video"]["verificacion"][0]["mira"] = "gaza"
    with pytest.raises(SpecError, match="es un hito de la plantilla"):
        desde_datos(datos)


def test_el_lado_es_delante_o_detras():
    datos = _datos("as-de-guia")
    datos["video"]["verificacion"][0]["lado"] = "arriba"
    with pytest.raises(SpecError, match="«lado» es uno de: delante, detras"):
        desde_datos(datos)


def test_las_medidas_de_la_plantilla_van_tambien_en_la_voz():
    datos = _datos("amarre-cuadrado")
    datos["pasos"][2]["voz"] = "Da más vueltas hasta tener {vueltas}."
    datos["video"]["cierre"] = "Con {ahorcados} ahorcados queda firme."
    spec = desde_datos(datos)
    assert spec.pasos[2].voz == "Da más vueltas hasta tener tres."
    assert spec.video.cierre == "Con tres ahorcados queda firme."


def test_sin_video_todo_sigue_igual():
    # Los campos del guion son opcionales: sin ellos, la especificación carga igual.
    datos = _datos("ballestrinque")
    datos.pop("video", None)
    for p in datos["pasos"]:
        p.pop("voz", None)
    for e in (datos["error"], *datos["error"].get("otros", ())):
        e.pop("voz", None)
        e.pop("falla", None)
    spec = desde_datos(datos)
    from nudos.spec import Video
    assert spec.video == Video() and all(p.voz is None for p in spec.pasos)
    assert spec.error.voz is None and spec.error.falla is None


def test_la_voz_no_cambia_el_modelo(modelo_as_de_guia):
    # `voz` y `video` no entran al modelo.json: con ellos o sin ellos, el mismo.
    from nudos.construir import datos_json
    from nudos.spec import Video
    spec = modelo_as_de_guia.spec
    sin = replace(spec, video=Video(), pasos=tuple(replace(p, voz=None) for p in spec.pasos),
                  error=replace(spec.error, voz=None))
    assert datos_json(replace(modelo_as_de_guia, spec=sin)) == datos_json(modelo_as_de_guia)


# --------------------------------------------------------------------------
# «En la práctica» por ideas (formato v1.16)
# --------------------------------------------------------------------------
def _con_ideas(*ideas, slug: str = "as-de-guia") -> dict:
    datos = _datos(slug)
    datos["video"]["aplicacion"]["voz"] = [{"idea": i, "dice": d} for i, d in ideas]
    return datos


CUATRO = (("para", "Sirve para tender un toldo."), ("hace", "La gaza rodea el árbol."),
          ("por-que", "La gaza pequeña aprieta el chicote."), ("uso", "Sopla el viento. Y no se corre."))


def test_los_pilotos_llevan_su_voz_por_ideas():
    for slug in PILOTOS:
        ap = cargar(slug).video.aplicacion
        assert [i.idea for i in ap.ideas] == [i for i in IDEAS if i in {x.idea for x in ap.ideas}], slug
        assert ap.voz == " ".join(i.dice for i in ap.ideas) and "  " not in ap.voz
        claves = [p.clave for p in G.partes(cargar(slug)) if p.capitulo == "aplicacion"]
        assert claves == [f"aplicacion-{i.idea}" for i in ap.ideas]


def test_un_texto_solo_sigue_valiendo():
    datos = _datos("as-de-guia")
    datos["video"]["aplicacion"]["voz"] = "Con el as de guía   se tiende un toldo.\nNo se corre."
    spec = desde_datos(datos)
    assert spec.video.aplicacion.ideas == () and spec.video.aplicacion.voz == (
        "Con el as de guía se tiende un toldo. No se corre.")
    assert [p.clave for p in G.partes(spec) if p.capitulo == "aplicacion"] == ["aplicacion"]
    assert G.idea(spec, "para") is None and G.problemas(spec) == []
    assert next(p.voz for p in G.reel(spec) if p.clave == "aplicacion") == "Con el as de guía se tiende un toldo."


def test_las_ideas_van_en_su_orden_sin_repetir_y_completas():
    assert desde_datos(_con_ideas(*CUATRO)).video.aplicacion.voz.startswith("Sirve para tender un toldo. La gaza")
    for malas, mensaje in (
            ([CUATRO[1], CUATRO[0]], "voz 2: las ideas van en este orden"),
            ([CUATRO[0], CUATRO[0]], "voz 2: las ideas van en este orden"),
            ([("adorno", "Qué bonito nudo.")], "voz 1: «idea» es una de: para, hace"),
            ([("para", "")], "voz 1:"), ([], "«voz» es un texto o la lista de sus ideas")):
        with pytest.raises(SpecError, match=mensaje):
            desde_datos(_con_ideas(*malas))
    datos = _con_ideas(*CUATRO)
    datos["video"]["aplicacion"]["voz"][2]["plano"] = "cerca"
    with pytest.raises(SpecError, match="voz 3: cada idea es un mapa con «idea» y «dice»"):
        desde_datos(datos)
    datos["video"]["aplicacion"]["voz"] = ["Sirve para todo."]
    with pytest.raises(SpecError, match="voz 1: cada idea es un mapa"):
        desde_datos(datos)


def test_el_guion_dice_que_idea_falta_y_que_para_es_una_sola_oracion():
    spec = desde_datos(_con_ideas(CUATRO[0], CUATRO[3]))
    assert "a la voz de «En la práctica» le falta: hace, por-que" in G.problemas(spec)
    spec = desde_datos(_con_ideas(("para", "Sirve para un toldo. Y para una lona."), *CUATRO[1:]))
    assert any("«para» es una sola oración" in p for p in G.problemas(spec))
    assert G.problemas(desde_datos(_con_ideas(*CUATRO))) == []


def test_el_estilo_se_revisa_tambien_en_cada_idea():
    spec = desde_datos(_con_ideas(*CUATRO[:3], ("uso", "El nudo aguanta como un ancla.")))
    assert any("«como un ancla»" in p for p in G.problemas(spec))


def test_las_ideas_de_una_plantilla_llevan_sus_medidas():
    datos = _con_ideas(("para", "Con {vueltas} vueltas se arma la mesa."), *CUATRO[1:], slug="amarre-cuadrado")
    ap = desde_datos(datos).video.aplicacion
    assert "{" not in ap.voz and ap.ideas[0].dice == ap.voz.split(" La gaza")[0]


def test_el_reel_lleva_el_porque_solo_si_hace_falta():
    # Lo que decide, con lo que dura sin él y con él.
    assert G.lleva_por_que(44.9, 55.0) and not G.lleva_por_que(45.0, 55.0) and not G.lleva_por_que(44.0, 60.1)
    spec = cargar("as-de-guia")
    claves = lambda rl: [p.clave for p in rl if p.capitulo == "aplicacion"]   # noqa: E731
    assert claves(G.reel(spec, por_que=True)) == ["aplicacion", "aplicacion-por-que"]
    assert claves(G.reel(spec, por_que=False)) == ["aplicacion"] == claves(G.reel(spec))
    # La primera frase es «para», la misma locución que la del video.
    partes = {p.clave: p.voz for p in G.partes(spec)}
    rl = {p.clave: p.voz for p in G.reel(spec, por_que=True)}
    assert rl["aplicacion"] == partes["aplicacion-para"] and rl["aplicacion-por-que"] == partes["aplicacion-por-que"]
    # Un nudo de pocos pasos, con un gancho corto, no llega a 45 s: ahí lo lleva.
    corto = replace(spec, pasos=spec.pasos[:3])
    assert claves(G.reel(corto)) == ["aplicacion", "aplicacion-por-que"]
    assert G.REEL[0] <= sum(p.dura for p in G.reel_con_tiempos(corto)) <= G.REEL[1]


def test_si_ni_con_el_porque_llega_a_45_s_el_reel_alarga_el_uso():
    spec = cargar("as-de-guia")
    corto = replace(spec, pasos=spec.pasos[:1])
    rl, natural = G.reel_con_tiempos(corto), G.medir(G.reel(corto, por_que=True))
    assert sum(p.dura for p in natural) < G.REEL[0] - 1
    assert sum(p.dura for p in rl) == pytest.approx(G.REEL[0])
    # Solo la última parte de la aplicación, la que muestra el uso.
    cambian = [p.clave for p, q in zip(rl, natural) if p.margen != q.margen]
    assert cambian == ["aplicacion-por-que"]
    # El que llega no cambia.
    assert [p.margen for p in G.reel_con_tiempos(spec)] == [p.margen for p in G.reel(spec)]


# --------------------------------------------------------------------------
# Lo que falta y el estilo
# --------------------------------------------------------------------------
def test_los_tres_pilotos_tienen_el_guion_completo():
    for slug in PILOTOS:
        assert G.problemas(cargar(slug)) == [], slug


def test_los_nudos_con_guion_lo_tienen_completo():
    # Los guiones de los 36 se escriben por tandas, antes de T19: el nudo que tiene «video» lo
    # tiene completo, con la voz y la falla de cada uno de sus otros errores y una escena suya.
    escenas: dict[str, list[str]] = {}
    for ruta in sorted(SPECS.glob("*.yaml")):
        if "video" not in _datos(ruta.stem):
            continue
        spec = cargar(ruta.stem)
        assert G.problemas(spec) == [], ruta.stem
        assert all(o.voz and (o.falla or o.uso == "ninguno") for o in spec.error.otros), ruta.stem
        escenas.setdefault(spec.video.aplicacion.escena, []).append(ruta.stem)
    assert set(PILOTOS) <= {s for nudos in escenas.values() for s in nudos}
    assert all(len(nudos) == 1 for nudos in escenas.values()), escenas


def test_un_paso_sin_voz_es_un_problema_y_se_estima_con_la_ficha():
    datos = _datos("as-de-guia")
    del datos["pasos"][2]["voz"]
    spec = desde_datos(datos)
    assert "falta la «voz» de los pasos 3" in G.problemas(spec)
    parte = next(p for p in G.partes(spec) if p.clave == "paso-3")
    assert parte.falta and parte.voz.startswith("Paso 3 de 7. Acerca el chicote.")
    with pytest.raises(G.GuionError, match="pasos 3"):
        G.revisado(spec)


def test_el_estilo_se_revisa_en_todo_lo_que_dice():
    datos = _datos("as-de-guia")
    datos["pasos"][3]["voz"] = "Mete el chicote así, como un conejo… y listo."
    datos["video"]["verificacion"][1]["etiqueta"] = "Una etiqueta que no cabe junto a la marca"
    problemas = G.problemas(desde_datos(datos))
    texto = " ".join(problemas)
    assert "suspensivos" in texto and "así" in texto and "«como un conejo" in texto
    assert "etiquetas de más de 32 letras" in texto


def test_cada_error_lleva_su_falla():
    # Lo que pasa cuando el nudo se usa con el error, animado en el video (Gabriel, 28 nov).
    for slug in PILOTOS:
        e = cargar(slug).error
        assert e.falla and all(o.falla or o.uso == "ninguno" for o in e.otros), slug
    datos = _datos("eslinga-de-andamio")
    del datos["error"]["falla"]
    del datos["error"]["otros"][0]["falla"]
    problemas = G.problemas(desde_datos(datos))
    assert any("falta la «falla» del error" in p for p in problemas)
    assert any("falta la «falla» de: Una sola eslinga" in p for p in problemas)
    # La falla va en la hoja, junto al error.
    parte = next(p for p in G.partes(cargar("as-de-guia")) if p.clave == "error")
    assert "lo que pasa" in G._tarjeta(parte.tarjeta) and "se deshace" in parte.tarjeta["falla"]


@pytest.mark.parametrize("slug, termina", [("amarre-diagonal", "Después, el amarre bien hecho, quieto."),
                                           ("amarre-tripode", "en el amarre bien hecho no resbala con el mismo empujón.")])
def test_la_falla_no_sale_en_la_voz_ni_en_la_ficha(slug, termina):
    """Es para el video y la hoja del guion: cambiarla, como en estos dos (24 dic), no pide grabar ni imprimir otra vez."""
    from types import SimpleNamespace

    from nudos.ficha import html_ficha
    ahora = cargar(slug)
    otra = replace(ahora, error=replace(ahora.error, falla="Otra cosa."))
    voz = lambda s: [[p.voz for p in x] for x in (G.partes(s), G.reel(s), G.reel(s, por_que=True))]   # noqa: E731
    ficha = lambda s: html_ficha(SimpleNamespace(spec=s, slug=s.slug, pasos=s.pasos, apretado=None))   # noqa: E731
    assert ahora.error.falla.endswith(termina)
    assert voz(ahora) == voz(otra) and ficha(ahora) == ficha(otra) and "Otra cosa" not in ficha(otra)


def test_la_seguridad_de_la_ficha_tiene_que_ir_en_el_video():
    datos = _datos("as-de-guia")
    del datos["video"]["seguridad"]
    assert any("«video.seguridad»" in p for p in G.problemas(desde_datos(datos)))


def test_los_terminos_de_seccion_no_van_en_la_voz():
    from nudos.ficha import terminos_encontrados
    termino = next(t for t in ("patrulla", "Consejo de Wak") if terminos_encontrados(t))
    datos = _datos("as-de-guia")
    datos["video"]["apertura"] = f"Con tu {termino}, el as de guía sirve para todo."
    assert any("términos de sección" in p for p in G.problemas(desde_datos(datos)))


def test_la_escena_tiene_que_existir():
    datos = _datos("as-de-guia")
    datos["video"]["aplicacion"]["escena"] = "castillo"
    assert any("la escena «castillo» no existe" in p for p in G.problemas(desde_datos(datos)))


# --------------------------------------------------------------------------
# Los tiempos
# --------------------------------------------------------------------------
def test_los_capitulos_son_los_de_la_musica():
    from nudos import musica as M
    assert G.CAPITULOS == M.CAPITULOS and set(G.NOMBRES) == set(G.CAPITULOS) == set(G.ESCENA)


def test_la_voz_estimada_crece_con_lo_que_dice():
    corto = G.estimar("Tira fuerte.")
    largo = G.estimar("Paso 4. Mete el chicote por la gaza pequeña: entra por debajo y sale por encima.")
    assert 1.5 < corto < largo < 8.0
    # Medida en la voz de Gabriel: esta locución dura 6,24 s; el error medio del modelo es de 0,46 s.
    assert abs(largo - 6.24) < 1.2


def test_la_linea_de_tiempo_va_en_orden_y_respeta_los_minimos():
    spec = cargar("as-de-guia")
    lista, total = G.con_tiempos(spec)
    assert [p.capitulo for p in lista] == sorted((p.capitulo for p in lista), key=G.CAPITULOS.index)
    assert all(a.fin <= b.inicio for a, b in zip(lista, lista[1:]))
    caps = dict((c, (a, b)) for c, a, b in G.capitulos(lista, total))
    assert caps["materiales"][1] - caps["materiales"][0] >= G.MINIMO["materiales"]
    assert caps["cierre"][1] == total and total - lista[-1].fin == pytest.approx(G.PANTALLA_FINAL)
    # El video completo dura más que la voz sola, y no más de unos 4 min.
    assert sum(p.segundos for p in lista) < total < 240


def test_los_capitulos_de_youtube_duran_10_s_o_mas():
    for slug in PILOTOS:
        spec = cargar(slug)
        lista, total = G.con_tiempos(spec)
        yt = G.youtube(spec, G.capitulos(lista, total))
        assert yt[0] == (0.0, spec.nombre) and len(yt) >= 3
        inicios = [a for a, _ in yt] + [total]
        assert all(b - a >= G.MIN_YOUTUBE for a, b in zip(inicios, inicios[1:])), slug
        assert len({t for _, t in yt}) == len(yt)


def test_un_capitulo_corto_se_junta_con_el_de_antes():
    spec = cargar("as-de-guia")
    caps = [("apertura", 0.0, 8.0), ("materiales", 8.0, 12.0), ("pasos", 12.0, 70.0), ("seguridad", 70.0, 75.0),
            ("cierre", 75.0, 90.0)]
    assert G.youtube(spec, caps) == [(0.0, "As de guía"), (12.0, "Paso a paso"), (75.0, "Lo que sigue")]


def test_el_reel_dura_de_45_a_60_s_y_dice_cada_paso():
    for slug in PILOTOS:
        spec = cargar(slug)
        rl = G.reel_con_tiempos(spec)
        assert G.REEL[0] <= sum(p.dura for p in rl) <= G.REEL[1], slug
        assert [p.clave for p in rl][:1] == ["gancho"] and rl[-1].capitulo == "cierre"
        assert sum(p.capitulo == "pasos" for p in rl) == len(spec.pasos)
    rl = G.reel(cargar("as-de-guia"))
    assert rl[0].voz == "El as de guía hace una gaza fija en la punta de la cuerda."
    assert rl[-1].voz == "Ya sabes hacer el as de guía."
    assert any(p.voz == "El error más común: la gaza pequeña al revés." for p in rl)


def test_el_reel_cambia_el_gancho_y_el_cierre():
    datos = _datos("as-de-guia")
    datos["video"]["reel"] = {"gancho": "Una gaza que no se cierra.", "cierre": "Guárdalo para el campamento."}
    rl = G.reel(desde_datos(datos))
    assert rl[0].voz == "Una gaza que no se cierra." and rl[-1].voz == "Guárdalo para el campamento."


def test_el_reel_dice_la_frase_de_la_aplicacion_que_nombra_el_nudo():
    """Gabriel, «Sí, solo el reel» (3 dic): en el tensor ajustable la primera idea habla del nudo de liberación rápida, y el
    reel toma «hace», la primera que nombra el nudo. El video largo no cambia, ni el reel de los tres pilotos, ya hecho."""
    spec = cargar("tensor-ajustable")
    dice = next(p.voz for p in G.reel(spec) if p.clave == "aplicacion")
    assert dice == G._frase(G.idea(spec, "hace")) and "tensor ajustable" in dice
    assert [p.voz for p in G.partes(spec) if p.capitulo == "aplicacion"][:2] == [G.idea(spec, "para"), G.idea(spec, "hace")]
    for slug in ("as-de-guia", "eslinga-de-andamio", "amarre-cuadrado"):
        s = cargar(slug)
        assert next(p.voz for p in G.reel(s) if p.clave == "aplicacion") == G._frase(s.video.aplicacion.voz), slug
    # Sin importar mayúsculas ni tildes; y si ninguna idea lo nombra, la primera frase, como antes.
    datos = _datos("as-de-guia")
    ideas = datos["video"]["aplicacion"]["voz"]
    ideas[2]["dice"] = "El as de guía no se cierra."                                  # si dos lo nombran, la primera
    assert G.frase_aplicacion_reel(desde_datos(datos)) == "En el campamento, el as de guía sirve para tender un toldo."
    ideas[2]["dice"] = "Al tensarla, la gaza pequeña se cierra sobre el chicote."
    ideas[0]["dice"] = "En el campamento, este nudo sirve para tender un toldo."
    ideas[1]["dice"] = "La gaza del AS DE GUIA rodea el árbol. El firme cruza hasta el otro."
    assert G.frase_aplicacion_reel(desde_datos(datos)) == "La gaza del AS DE GUIA rodea el árbol."
    ideas[1]["dice"] = "La gaza rodea el árbol. El as de guía no se corre."         # en otra frase: el reel no lo diría
    assert G.frase_aplicacion_reel(desde_datos(datos)) == "En el campamento, este nudo sirve para tender un toldo."
    ideas[1]["dice"] = "La gaza de un as de guíaxx rodea el árbol."                  # dentro de otra palabra no cuenta
    assert G.frase_aplicacion_reel(desde_datos(datos)) == "En el campamento, este nudo sirve para tender un toldo."


def test_el_reel_de_los_33_cierra_mandando_al_video_completo():
    """Gabriel, «La 1, la revisión» (4 dic): en el reel, «Ya sabes hacer el <nudo>.» se cambia por la pregunta que el largo
    contesta al empezar (en los amarres, la de la prueba), dicha y en la tarjeta del cierre. El largo no cambia, ni el reel
    de los tres pilotos, ya hecho. Con lo que estima el guion, ninguno pasa de 60 s; el montaje, con las voces y el atado de
    verdad, puede pasar (Gabriel, 23 dic: «Más largos»)."""
    otros = sorted(f.stem for f in SPECS.glob("*.yaml") if f.stem not in PILOTOS)
    assert len(otros) == 33
    amarres = []
    for slug in otros:
        spec = cargar(slug)
        rl = G.reel(spec)
        ll = G.LLAMADO_AMARRE if spec.familia == "Amarres" else G.LLAMADO
        amarres += [slug] if ll is G.LLAMADO_AMARRE else []
        assert (rl[-1].clave, rl[-1].voz, rl[-1].tarjeta["llamado"]) == ("cierre", ll["voz"], ll["pantalla"]), slug
        assert [p.voz for p in G.partes(spec) if p.clave == "cierre"] == [spec.video.cierre], slug
        assert sum(p.dura for p in G.reel_con_tiempos(spec)) <= G.REEL[1], slug
    assert amarres == ["amarre-diagonal", "amarre-redondo", "amarre-tripode"]
    assert G.LLAMADO == {"voz": "¿Cómo sabes si te quedó bien? Te lo enseño en el video completo.",
                         "pantalla": ["¿QUEDÓ BIEN?", "Video completo ↓"]}
    assert G.LLAMADO_AMARRE == {"voz": "¿Cómo sabes si aguanta? La prueba está en el video completo.",
                                "pantalla": ["¿AGUANTA?", "Video completo ↓"]}
    for slug in PILOTOS:
        spec = cargar(slug)
        rl = G.reel(spec)
        assert rl[-1].voz == G._frase(spec.video.cierre) and "llamado" not in rl[-1].tarjeta, slug
    # Un cierre propio del reel (`video.reel.cierre`) va sin el llamado.
    datos = _datos("ocho")
    datos["video"]["reel"] = {"cierre": "Guárdalo para el campamento."}
    rl = G.reel(desde_datos(datos))
    assert rl[-1].voz == "Guárdalo para el campamento." and "llamado" not in rl[-1].tarjeta


def test_las_medidas_reemplazan_lo_estimado():
    spec = cargar("as-de-guia")
    lista = G.partes(spec)
    G.medir(lista, [3.0] + [None] * (len(lista) - 1))
    assert lista[0].segundos == 3.0 and lista[0].medida and not lista[1].medida
    assert lista[1].segundos == pytest.approx(G.estimar(lista[1].voz))


# --------------------------------------------------------------------------
# La hoja
# --------------------------------------------------------------------------
def test_la_hoja_tiene_cada_parte_y_los_capitulos(tmp_path, monkeypatch):
    monkeypatch.setattr(G, "BUILD", tmp_path)
    monkeypatch.setattr(G, "_medidas_en_cache", lambda textos: [None] * len(textos))
    ruta = G.hoja("as-de-guia")
    pagina = ruta.read_text(encoding="utf-8")
    spec = cargar("as-de-guia")
    for p in G.partes(spec):
        assert html.escape(p.voz) in pagina
    for nombre in G.NOMBRES.values():
        assert html.escape(nombre) in pagina
    assert "Capítulos para YouTube" in pagina and "0:00 As de guía" in pagina
    assert "El guion está completo" in pagina
    # Sin servidor: las fuentes van dentro.
    assert "data:font/woff2;base64," in pagina and "http://" not in pagina
    import json
    datos = json.loads((ruta.parent / "guion.json").read_text(encoding="utf-8"))
    assert datos["problemas"] == [] and len(datos["partes"]) == len(G.partes(spec))


def test_con_oir_cada_parte_suena_y_su_duracion_es_la_medida(tmp_path, monkeypatch):
    # Con la voz falsa y los instrumentos sintéticos: sin la tarjeta ni los modelos.
    from nudos import musica as M
    from nudos import voz as V
    # El guion del as de guía con frases cortas, para que la narración dure poco.
    datos = _datos("as-de-guia")
    for p in datos["pasos"]:
        p["voz"] = "Tira."
    datos["error"]["voz"] = "Al revés no sale."
    v = datos["video"]
    v.update(apertura="Hola.", materiales="Una cuerda.", seguridad="Revísalo.", cierre="Listo.")
    v["verificacion"] = v["verificacion"][:1]
    v["aplicacion"]["voz"] = "Un toldo."
    spec = desde_datos(datos)
    monkeypatch.setattr("nudos.spec.cargar", lambda slug: spec)
    monkeypatch.setattr(G, "BUILD", tmp_path)
    monkeypatch.setattr(G, "_medidas_en_cache", lambda textos: [None] * len(textos))
    monkeypatch.setenv("NUDOS_VOZ", str(tmp_path / "voz"))
    ruta = G.hoja("as-de-guia", oir=True, aviso=lambda *a: None, voz=V.Voz("prueba", proveedor="falso"),
                  instrumentos=M.Sintetico(), alineador=False, revisar=None)
    pagina = ruta.read_text(encoding="utf-8")
    partes = G.partes(spec)
    assert all((ruta.parent / f"{p.clave}.m4a").stat().st_size > 1000 for p in partes)
    assert (ruta.parent / "narracion.m4a").exists() and 'src="narracion.m4a"' in pagina
    import json
    datos = json.loads((ruta.parent / "guion.json").read_text(encoding="utf-8"))
    assert all(p["medida"] for p in datos["partes"])


def test_la_hoja_dice_lo_que_falta(tmp_path, monkeypatch):
    datos = _datos("eslinga-de-andamio")
    datos = copy.deepcopy(datos)
    del datos["video"]["cierre"]
    spec = desde_datos(datos)
    monkeypatch.setattr(G, "BUILD", tmp_path)
    monkeypatch.setattr(G, "_medidas_en_cache", lambda textos: [None] * len(textos))
    monkeypatch.setattr("nudos.spec.cargar", lambda slug: spec)
    pagina = G.hoja("eslinga-de-andamio").read_text(encoding="utf-8")
    assert "Le falta para el video" in pagina and "falta «video.cierre»" in pagina


def test_la_tarjeta_del_tripode_dice_menos_que_su_ficha_y_nada_mas_cambia(modelo_amarre_tripode):
    """Gabriel, 24 dic: el paso 7 del trípode dice solo «Termina el ballestrinque» en el video y en el reel, con su voz; la
    ficha, el visor y la voz del video siguen explicando cómo abrir las patas."""
    import inspect
    from nudos import exportar, ficha, montaje
    from nudos import SPECS
    largo, corto = "Termina el ballestrinque y abre las patas", "Termina el ballestrinque"
    s = modelo_amarre_tripode.spec
    assert s.pasos[6].titulo == largo and f">{largo}<" in ficha.html_ficha(modelo_amarre_tripode)
    assert "titulo_en_video" not in inspect.getsource(ficha) + inspect.getsource(exportar)
    video, rl = ({p.clave: p for p in f(s)} for f in (G.partes, G.reel))
    assert video["paso-7"].tarjeta["titulo"] == rl["paso-7"].tarjeta["titulo"] == corto and rl["paso-7"].voz == corto + "."
    assert video["paso-7"].voz == s.pasos[6].voz and "abre la del medio" in s.pasos[6].voz
    # Las dos tarjetas de paso del montaje, la del video y la del reel, salen de ahí.
    assert inspect.getsource(montaje).count('"total": total, "titulo": G.titulo_en_video(spec, p.n)') == 2
    otros = [(t.slug, p.n) for t in map(cargar, sorted(SPECS.glob("*.yaml"))) for p in t.pasos if G.titulo_en_video(t, p.n) != p.titulo]
    # Los de los dos pescadores nombran la cuerda (test_el_video_dice_la_negra_y_la_ficha_la_azul).
    assert set(otros) == set(G.TITULO_EN_VIDEO) and [x for x in otros if "pescador" not in x[0]] == [("amarre-tripode", 7)]


@pytest.mark.parametrize("slug", ["pescador", "pescador-doble"])
def test_el_video_dice_la_negra_y_la_ficha_la_azul(slug):
    """Gabriel, 26 dic: «Sí, la negra». La cuerda azul de la ficha es negra en el video, y lo único azul que se ve ahí es la
    punta de la crema. Nada que se dice o se lee en el video o en el reel la llama azul; la ficha sigue igual."""
    from nudos import montaje
    s = cargar(slug)
    dichos = [t for p in G.partes(s) + G.reel(s)
              for t in (p.voz, *(p.tarjeta.get(k) for k in ("titulo", "etiqueta", "texto"))) if t]
    dichos += [montaje._correcto(s), *(G.titulo_en_video(s, p.n) for p in s.pasos), *(o.voz for o in s.error.otros)]
    assert not [t for t in dichos if "azul" in t.lower()]
    assert sum("la negra" in t for t in dichos) >= 7
    ficha = [t for p in s.pasos for t in (p.titulo, p.texto)]
    assert any("la azul" in t for t in ficha) and not any("negra" in t for t in ficha)
