"""La 33: mientras la cola dibuja un nudo, el siguiente se construye y se ata en otro proceso, con poca memoria
(nudos/video.py: `cola`, `adelantar`). Sin el motor ni Blender: lo que importa es el orden y lo que se pide."""
import json
import os
import threading
import time
import types

import pytest

from nudos import RAIZ
from nudos import video as V


def _cola(monkeypatch, tmp_path, slugs=("a", "b", "c"), adelanta=True, falla=()):
    monkeypatch.setenv("NUDOS_VIDEOS", str(tmp_path))
    # La cola pone NUDOS_MOTOR=1 en el entorno del proceso, como la orden `video`: así, al terminar la prueba, vuelve
    # a como estaba. Si no, las pruebas que siguen en el mismo proceso construyen y aprietan con el motor.
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    pasa, candado = [], threading.Lock()

    def anotar(*x):
        with candado:
            pasa.append(x)

    def preparar(slug):
        anotar("preparar", slug)
        return types.SimpleNamespace(spec=types.SimpleNamespace(slug=slug), fallas=[])

    def adelantar(slug, aviso):
        anotar("adelantar", slug)
        time.sleep(0.3)
        anotar("adelantado", slug)
        if not adelanta:
            aviso(f"  {slug}: no se pudo adelantar; se hace cuando le toque (no hubo memoria)")
        return adelanta

    def video(modelo, **k):
        anotar("dibuja", modelo.spec.slug)
        time.sleep(0.15)
        if modelo.spec.slug in falla:
            raise V.VideoError("no se pudo")
        anotar("dibujado", modelo.spec.slug)
        return {}
    monkeypatch.setattr(V, "preparar", preparar)
    monkeypatch.setattr(V, "adelantar", adelantar)
    monkeypatch.setattr(V, "video", video)
    return V.cola(list(slugs)), pasa


def _donde(pasa, *x):
    return pasa.index(x)


def test_mientras_dibuja_un_nudo_adelanta_el_siguiente(monkeypatch, tmp_path):
    malos, pasa = _cola(monkeypatch, tmp_path)
    assert malos == 0
    # El primero se prepara aquí; los demás se adelantan en otro proceso y después salen de lo guardado.
    assert ("adelantar", "a") not in pasa and pasa[0] == ("preparar", "a")
    for antes, slug in (("a", "b"), ("b", "c")):
        assert _donde(pasa, "adelantar", slug) < _donde(pasa, "dibujado", antes)      # mientras dibuja el de antes
        assert _donde(pasa, "adelantado", slug) < _donde(pasa, "preparar", slug) < _donde(pasa, "dibuja", slug)
    assert [x for x in pasa if x[0] == "dibujado"] == [("dibujado", s) for s in "abc"]


def test_si_no_se_pudo_adelantar_lo_hace_la_cola(monkeypatch, tmp_path):
    malos, pasa = _cola(monkeypatch, tmp_path, adelanta=False)
    assert malos == 0 and [x for x in pasa if x[0] == "preparar"] == [("preparar", s) for s in "abc"]
    assert ("dibujado", "c") in pasa


def test_un_nudo_que_falla_no_detiene_la_cola(monkeypatch, tmp_path):
    malos, pasa = _cola(monkeypatch, tmp_path, falla=("b",))
    assert malos == 1 and ("dibujado", "c") in pasa
    assert "b: FALLÓ" in (tmp_path / "cola.txt").read_text(encoding="utf-8")


def test_el_adelanto_va_en_otro_proceso_con_poco(monkeypatch, capsys):
    pedidos, avisos = [], []

    def run(cmd, **k):
        pedidos.append((cmd, k))
        return types.SimpleNamespace(returncode=len(pedidos) - 1, stdout="", stderr="Traceback\n  no hubo memoria\n")
    monkeypatch.setattr(V.subprocess, "run", run)
    monkeypatch.setenv("NUDOS_PROCESOS", "8")            # el de la computadora no cuenta: el adelanto va con uno
    assert V.adelantar("as-de-guia", aviso=avisos.append) is True and avisos == []
    assert V.adelantar("as-de-guia", aviso=avisos.append) is False
    # Lo que escribe el otro proceso no sale a la terminal: se guarda, y si falla se le dice al aviso, en una línea.
    assert avisos == ["  as-de-guia: no se pudo adelantar; se hace cuando le toque (Traceback |   no hubo memoria)"]
    assert capsys.readouterr().out == "" and all(k["capture_output"] for _, k in pedidos)
    cmd, k = pedidos[0]
    assert "_adelantar_aqui('as-de-guia')" in cmd[-1] and k["cwd"] == RAIZ
    assert k["env"]["NUDOS_PROCESOS"] == "1" and k["env"]["NUDOS_MOTOR"] == "1"
    assert k["creationflags"] == (0x4000 if os.name == "nt" else 0)
    assert V.ADELANTE_MEMORIA < 2900                     # lo que dejan Blender y las escenas


def test_el_adelanto_ata_todo_y_espera_memoria_antes_de_cada_parte(monkeypatch):
    pasa = []
    modelo = types.SimpleNamespace(fallas=[])
    monkeypatch.setattr(V, "esperar_memoria", lambda *a: pasa.append("espera"))
    monkeypatch.setattr(V, "construir", lambda slugs: pasa.append(("construir", *slugs)) or {slugs[0]: modelo})
    for parte in ("atar", "errores", "practica"):
        monkeypatch.setattr(V, parte, lambda m, p=parte: pasa.append(p))
    V._adelantar_aqui("as-de-guia")
    assert pasa == ["espera", ("construir", "as-de-guia"), "espera", "atar", "espera", "errores", "espera", "practica"]
    # Un nudo con fallas no se ata: la cola dirá sus fallas cuando le toque.
    pasa.clear()
    modelo.fallas = ["paso 3: …"]
    V._adelantar_aqui("as-de-guia")
    assert pasa == ["espera", ("construir", "as-de-guia")]


def test_esperar_memoria(monkeypatch):
    hay, dormido = iter([100, 2400, 2600, 0]), []
    monkeypatch.setattr(V, "memoria_libre", lambda: next(hay))
    monkeypatch.setattr(V.time, "sleep", dormido.append)
    V.esperar_memoria(2500, 7.0)
    assert dormido == [7.0, 7.0]


@pytest.mark.skipif(os.name != "nt", reason="la memoria se mira con la API de Windows")
def test_la_memoria_libre_es_la_de_la_computadora():
    import ctypes

    class Estado(ctypes.Structure):
        _fields_ = [("largo", ctypes.c_ulong), ("carga", ctypes.c_ulong), *((n, ctypes.c_ulonglong) for n in "abcdefg")]
    e = Estado()
    e.largo = ctypes.sizeof(Estado)
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(e))
    libre = V.memoria_libre()
    assert 0 < libre <= min(e.b, e.d) // 2 ** 20 * 1.2 + 500 and libre < e.a // 2 ** 20


def test_la_cola_no_deja_el_motor_puesto_para_las_pruebas_que_siguen(monkeypatch, tmp_path):
    """La cola pone NUDOS_MOTOR=1 (la orden `video` lo necesita); en estas pruebas, la fixture lo devuelve."""
    monkeypatch.delenv("NUDOS_MOTOR", raising=False)
    with monkeypatch.context() as m:
        _cola(m, tmp_path, slugs=("a",))
        assert os.environ["NUDOS_MOTOR"] == "1"
    assert "NUDOS_MOTOR" not in os.environ


def test_el_adelanto_que_falla_lo_dice_el_avance_sin_romper_su_bloque(monkeypatch, tmp_path, capsys):
    """En una terminal, el aviso del adelanto es un hecho del avance (nudos/avance.py): se borra el bloque, se escribe
    arriba y el bloque se vuelve a dibujar. Un print lo dejaría debajo del bloque, que al redibujarse lo borra."""
    from nudos import avance as AV
    monkeypatch.setattr(AV, "es_terminal", lambda salida: True)
    malos, pasa = _cola(monkeypatch, tmp_path, adelanta=False)
    fuera = capsys.readouterr().out
    assert malos == 0
    for slug in "bc":
        k = fuera.index(f"  {slug}: no se pudo adelantar")
        assert fuera[:k].endswith("\x1b[J") and fuera[k:].split("\n", 1)[1].startswith("[nudo ")
    d = json.loads((tmp_path / "avance.json").read_text(encoding="utf-8"))
    assert d["terminado"] and not d["cortada"] and (d["nudo_n"], d["nudos"]) == (3, 3)
    assert d["ultimo_hecho"].endswith("cola terminada, 0 con fallas")
