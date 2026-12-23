"""Los cuadros y el aspecto del video corto de nudos/prueba_junto.py, sin montar ni dibujar nada."""
from nudos import armado
from nudos import prueba_junto as J


def test_los_trozos_son_lo_ultimo_de_cada_toma_la_primera_vez_que_sale():
    linea = [(k, t) for k, t in enumerate(["lejos"] * 60 + ["cerca"] * 20 + ["lejos"] * 40)]
    r = J.trozos(linea, (("lejos", 1.0), ("cerca", 1.0)))
    assert r == linea[30:60] + linea[60:80]             # la segunda, entera: dura menos de lo pedido


def test_la_prueba_lleva_un_cuadro_de_cada_toma():
    assert J.pocos([(3, "a"), (4, "a"), (9, "b"), (10, "b")]) == [(3, "a"), (9, "b")]


def test_la_escena_dura_diez_segundos():
    assert sum(s for _, s in J.PRACTICA["perimetro-de-estacas"]) == 10.0


def test_la_escena_lleva_todo_lo_elegido_y_los_ajustes_del_video():
    lote = {"motor": "CYCLES", "ajustes": {"muestras": 0, "denoiser": "x"}, "lugares": [{"clave": "tienda", "aspecto": {"sol": 1}}]}
    r = J.con_aspecto(lote, "ballestrinque")
    assert r["ajustes"] == {"denoiser": "x", **armado.AJUSTES_PRACTICA}
    assert r["lugares"][0]["aspecto"] == {"sol": 1, **armado.aspecto_practica("ballestrinque")}


def test_la_foto_del_suelo_se_corre_solo_en_la_escena_que_lo_pide():
    lote = lambda: {"ajustes": {}, "lugares": [{"clave": "tienda", "aspecto": {}, "escenas": {"formas": {"MIRAN": [1]}}}]}  # noqa: E731
    formas = lambda escena: J.con_aspecto(lote(), "ballestrinque", escena)["lugares"][0]["escenas"]["formas"]  # noqa: E731
    assert formas("perimetro-de-estacas") == {"MIRAN": [1], "CORRIDA": [200.0, 600.0, 200.0, 360.0]}
    assert formas("viento-a-la-estaca") == {"MIRAN": [1]}


def test_la_mesa_va_en_el_horizontal_del_video_en_1080():
    f = J.formato()
    assert f["tam"] == (1920, 1080) and f["css"] == (1920, 1080) and f["escala"] == 1.0 and f["muestras"] is None


def test_los_tramos_llevan_todos_los_cuadros_en_orden():
    todos = [(k, "a" if k < 130 else "b") for k in range(250)]
    r = [J.del_tramo(todos, str(k)) for k in range(3)]
    assert [a for a, _ in r] == [0, 100, 200] and sum((c for _, c in r), []) == todos
    assert J.del_tramo(todos, "probar") == (0, [(0, "a"), (130, "b")])


def test_un_tramo_a_medias_sigue_por_los_que_faltan(tmp_path):
    ts = [{"salida": str(tmp_path / f"f{i}.png")} for i in range(3)]
    (tmp_path / "f0.png").touch()
    assert J.faltan({"lugares": [{"cuadros": {"trabajos": ts}}]})["lugares"][0]["cuadros"]["trabajos"] == ts[1:]
