"""El caché de los modelos (nudos/cache.py): un acierto da el mismo modelo byte a byte, y la
huella cambia con todo lo que cambia el resultado y con nada más."""
import json
import os
import pickle
import shutil
import subprocess
import sys
import textwrap
import time
from dataclasses import replace

import numpy as np
import pytest
import yaml

import nudos.construir as C
from nudos import RAIZ, cache
from nudos.construir import construir, datos_json
from nudos.spec import cargar, desde_datos, huella_datos


@pytest.fixture
def carpeta(tmp_path, monkeypatch):
    """El caché en una carpeta de la prueba y encendido: las pruebas que parchan lo tienen
    apagado (tests/conftest.py)."""
    monkeypatch.setenv("NUDOS_MODELOS", str(tmp_path / "modelos"))
    monkeypatch.delenv("NUDOS_SIN_CACHE", raising=False)
    return tmp_path / "modelos"


def _texto(modelo) -> bytes:
    """Como queda en modelo.json."""
    return json.dumps(datos_json(modelo), ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _copia(tmp_path):
    """Una copia del código y de config/, para cambiarla sin tocar el repositorio."""
    copia = tmp_path / "repo"
    shutil.copytree(RAIZ / "nudos", copia / "nudos", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(RAIZ / "config", copia / "config")
    return copia


# --- El cierre y la huella del código ----------------------------------------

def test_el_cierre_de_construir_sale_de_sus_importaciones():
    c = cache.cierre("nudos.construir")
    # También lo que se importa dentro de las funciones (la plantilla, el anfitrión, el motor).
    assert {"nudos", "nudos.construir", "nudos.cache", "nudos.spec", "nudos.libre", "nudos.anfitrion",
            "nudos.apretar", "nudos.errores", "nudos.cruces", "nudos.procesos", "nudos.plantillas",
            "nudos.plantillas.pasos", "nudos.plantillas.amarre", "nudos.fisica", "nudos.fisica.asentar",
            "nudos.fisica.contacto", "nudos.fisica.varilla", "nudos.fisica.materiales"} <= set(c)
    assert not {"nudos.voz", "nudos.video", "nudos.animar", "nudos.imprimir", "nudos.musica",
                "nudos.montaje", "nudos.armado", "nudos.fisica.usar"} & set(c)
    assert all(ruta.is_file() for ruta in c.values())


def test_el_cierre_del_atado_tiene_lo_que_le_faltaba_a_la_lista():
    # La lista a mano de antes (CODIGO_ATAR) no tenía la varilla, las manos, los materiales, los
    # sólidos ni libre.py. La del error atado (CODIGO_ERRORES, T22b) le sumaba el uso del motor.
    c = cache.cierre("nudos.animar")
    assert {"nudos.animar", "nudos.fisica.atar", "nudos.fisica.integrador", "nudos.fisica.contacto",
            "nudos.fisica.asentar", "nudos.apretar", "nudos.fisica.varilla", "nudos.fisica.manos",
            "nudos.fisica.materiales", "nudos.fisica.solidos", "nudos.libre", "nudos.fisica.usar"} <= set(c)
    assert not {"nudos.video", "nudos.voz"} & set(c)


def test_la_huella_del_atado_sale_del_cierre(monkeypatch):
    from nudos import video
    assert video.codigo_atar() == cache.huella_codigo("nudos.animar")
    # Si el código cambió después de empezar la orden, el atado no se guarda con una huella
    # que no es la del código que lo hizo.
    monkeypatch.setattr(cache, "huella_codigo", lambda modulo: None)
    with pytest.raises(video.VideoError, match="vuelve a correrla"):
        video.codigo_atar()


def test_la_huella_del_error_atado_sale_del_mismo_cierre(monkeypatch, tmp_path, modelo_as_de_guia):
    # El error atado y usado del video (T22b) se guarda con la huella de codigo_atar(), como el atado:
    # si el código cambió después de empezar la orden, ni lo lee ni lo guarda.
    from types import SimpleNamespace

    from nudos import animar, video
    monkeypatch.setattr(animar, "pose_error", lambda modelo: (None, SimpleNamespace(puntos=np.zeros((2, 3)))))
    monkeypatch.setattr(animar, "poses_atado", lambda modelo: [])
    monkeypatch.setattr(video, "carpeta_cuadros", lambda slug: tmp_path / slug)
    assert video.errores(modelo_as_de_guia, solo_guardado=True) is None   # nada guardado
    monkeypatch.setattr(cache, "huella_codigo", lambda modulo: None)
    with pytest.raises(video.VideoError, match="vuelve a correrla"):
        video.errores(modelo_as_de_guia, solo_guardado=True)


def test_las_variables_de_entorno_que_cambian_el_modelo():
    # NUDOS_TALLAR=0 aprieta los amarres con el motor como antes del tallado (T15e).
    # NUDOS_PROCESOS también está en el código, pero da lo mismo byte a byte (test_procesos.py).
    assert cache.variables("nudos.construir") == {"NUDOS_MOTOR", "NUDOS_TALLAR"}


def test_un_cambio_en_el_cierre_cambia_la_huella_y_uno_de_fuera_no(tmp_path):
    copia = _copia(tmp_path)
    antes = cache.huella_archivos("nudos.construir", copia)
    assert antes == cache.huella_archivos("nudos.construir")   # en otra carpeta, la misma

    def con_cambio(rel):
        ruta = copia / rel
        original = ruta.read_bytes()
        ruta.write_bytes(original + b"\n# un cambio\n")
        try:
            return cache.huella_archivos("nudos.construir", copia)
        finally:
            ruta.write_bytes(original)

    assert con_cambio("nudos/voz.py") == antes
    assert con_cambio("nudos/video.py") == antes
    assert con_cambio("config/musica.yaml") == antes
    for rel in ("nudos/construir.py", "nudos/libre.py", "nudos/spec.py", "nudos/plantillas/amarre.py",
                "nudos/fisica/varilla.py", "nudos/fisica/manos.py", "config/cuerdas.yaml"):
        assert con_cambio(rel) != antes, rel


def test_una_importacion_nueva_entra_al_cierre(tmp_path):
    copia = _copia(tmp_path)
    libre = copia / "nudos" / "libre.py"
    libre.write_bytes(libre.read_bytes() + b"\n\ndef _nueva():\n    from .voz import VOZ\n    return VOZ\n")
    assert "nudos.voz" in cache.cierre("nudos.construir", copia)


def test_si_el_codigo_cambio_despues_de_arrancar_no_usa_el_cache(monkeypatch):
    # Lo que está en memoria puede ser de antes del cambio: construir() ni lee ni guarda.
    monkeypatch.delenv("NUDOS_SIN_CACHE", raising=False)
    monkeypatch.setattr(cache, "_memo", {})
    monkeypatch.setattr(cache, "INICIO", 0)   # como si todo hubiera cambiado después de arrancar
    assert cache.huella_codigo("nudos.construir") is None
    assert cache.clave(cargar("simple")) is None


# --- La huella de la especificación y la del modelo ---------------------------

def test_la_huella_de_los_datos():
    assert huella_datos({"a": 1, "b": [1.5, "x"]}) == huella_datos({"a": 1, "b": [1.5, "x"]})
    distintos = [{"a": 1}, {"a": 1.0}, {"a": True}, {"a": "1"}, {"a": None}, {"a": [1]}, {"a": (1,)},
                 {"b": 1}, {"a": 1, "b": 2}, {"b": 2, "a": 1}, {"a": "1", "b": ""}, {"a": "", "b": "1"}]
    assert len({huella_datos(d) for d in distintos}) == len(distintos)
    assert huella_datos({"a": np.zeros(3)}) is None   # no sale de un YAML: sin caché


def test_la_huella_de_la_especificacion():
    spec = cargar("simple")
    datos = yaml.safe_load((RAIZ / "specs" / "simple.yaml").read_text(encoding="utf-8"))
    assert spec.huella is not None and desde_datos(datos).huella == spec.huella
    datos["pasos"][0]["texto"] += " Otra frase."
    assert desde_datos(datos).huella != spec.huella
    # replace() no sabe si cambió algo que importa: la especificación nueva no usa el caché.
    assert replace(spec, nombre="Otro").huella is None


def test_la_clave_cambia_con_la_especificacion_el_motor_y_el_tallado(monkeypatch):
    monkeypatch.delenv("NUDOS_SIN_CACHE", raising=False)
    monkeypatch.delenv("NUDOS_MOTOR", raising=False)
    monkeypatch.delenv("NUDOS_TALLAR", raising=False)
    spec = cargar("simple")
    clave = cache.clave(spec)
    assert clave is not None and cache.clave(cargar("simple")) == clave
    datos = yaml.safe_load((RAIZ / "specs" / "simple.yaml").read_text(encoding="utf-8"))
    datos["nombre"] = "Otro nombre"
    assert cache.clave(desde_datos(datos)) not in (None, clave)
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    con_motor = cache.clave(spec)
    assert con_motor not in (None, clave)
    monkeypatch.setenv("NUDOS_TALLAR", "0")
    assert cache.clave(spec) not in (None, clave, con_motor)
    monkeypatch.delenv("NUDOS_TALLAR")
    monkeypatch.setenv("NUDOS_PROCESOS", "3")
    assert cache.clave(spec) == con_motor
    monkeypatch.setenv("NUDOS_SIN_CACHE", "1")
    assert cache.clave(spec) is None


# --- Construir con el caché ----------------------------------------------------

def test_un_acierto_da_el_mismo_modelo_byte_a_byte(carpeta, modelo_as_de_guia, monkeypatch):
    # Vuelve igual el modelo.json, byte a byte, y también qué resultado es el mismo objeto que
    # otro (si no se pudo apretar, el apretado es el último paso). Que un acierto sea igual a
    # construir otra vez lo comprueban `referencia` y `comparar` con los 36 nudos.
    monkeypatch.delenv("NUDOS_MOTOR", raising=False)
    spec = cargar("as-de-guia")
    clave = cache.clave(spec)
    cache.guardar(spec, clave, modelo_as_de_guia)
    assert [p.name for p in carpeta.iterdir()] == [f"as-de-guia-{clave[:32]}.pickle"]
    monkeypatch.setattr(C, "_construir", lambda s: pytest.fail("construyó en vez de leer el caché"))
    otra = cargar("as-de-guia")
    guardado = construir(otra)
    assert guardado.spec is otra
    assert _texto(guardado) == _texto(modelo_as_de_guia)
    assert ((guardado.apretado is guardado.pasos[-1])
            == (modelo_as_de_guia.apretado is modelo_as_de_guia.pasos[-1]))


def test_no_guarda_si_la_huella_cambio_mientras_construia(carpeta, modelo_as_de_guia, monkeypatch):
    # Si NUDOS_MOTOR o el código cambiaron mientras se construía, el modelo no es el de esa huella.
    monkeypatch.delenv("NUDOS_MOTOR", raising=False)
    spec = cargar("as-de-guia")
    clave = cache.clave(spec)
    monkeypatch.setenv("NUDOS_MOTOR", "1")
    cache.guardar(spec, clave, modelo_as_de_guia)
    assert not carpeta.exists()


def test_un_archivo_danado_o_de_otra_huella_no_sirve(carpeta, modelo_as_de_guia, monkeypatch):
    monkeypatch.delenv("NUDOS_MOTOR", raising=False)
    spec = cargar("as-de-guia")
    clave = cache.clave(spec)
    ruta = carpeta / f"as-de-guia-{clave[:32]}.pickle"
    carpeta.mkdir(parents=True)
    ruta.write_bytes(b"no es un modelo")
    assert cache.leer(spec, clave) is None
    ruta.write_bytes(pickle.dumps(("otra huella", modelo_as_de_guia)))
    assert cache.leer(spec, clave) is None
    cache.guardar(spec, clave, modelo_as_de_guia)   # lo reemplaza
    assert _texto(cache.leer(spec, clave)) == _texto(modelo_as_de_guia)


def test_la_poda_borra_lo_que_lleva_mas_tiempo_sin_usarse(tmp_path):
    ahora = time.time()
    for i in range(5):
        ruta = tmp_path / f"nudo-{i}.pickle"
        ruta.write_bytes(b"x" * 100)
        os.utime(ruta, (ahora - 500 + 100 * i,) * 2)
    tmp = tmp_path / ".nudo-9.123.abc.tmp"
    tmp.write_bytes(b"x")
    os.utime(tmp, (ahora - 2 * 86400,) * 2)
    assert cache.podar(tmp_path, tope=1000) == [tmp]   # bajo el tope, solo lo viejo a medias
    borrados = cache.podar(tmp_path, tope=350)       # 500 bytes: hasta el 80 % del tope
    assert sorted(p.name for p in borrados) == ["nudo-0.pickle", "nudo-1.pickle", "nudo-2.pickle"]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["nudo-3.pickle", "nudo-4.pickle"]


def test_construir_no_lee_mas_que_lo_que_entra_en_la_huella():
    """En un proceso nuevo, para ver también lo que se lee al importar: del repositorio,
    construir solo abre el código del cierre, la especificación y los archivos de DATOS."""
    programa = textwrap.dedent("""
        import importlib, json, os, sys
        abiertos = set()
        def oir(evento, args):
            if evento == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
                abiertos.add(os.path.abspath(os.fsdecode(args[0])))
        sys.addaudithook(oir)
        from nudos import cache
        from nudos.construir import construir
        from nudos.spec import cargar
        for m in cache.cierre("nudos.construir"):
            importlib.import_module(m)
        construir(cargar("simple"))
        print(json.dumps({"abiertos": sorted(abiertos),
                          "modulos": sorted(m for m in sys.modules if m.split(".")[0] == "nudos")}))
    """)
    env = dict(os.environ, NUDOS_PROCESOS="1", NUDOS_SIN_CACHE="1", PYTHONUTF8="1")
    env.pop("NUDOS_MOTOR", None)
    salida = subprocess.run([sys.executable, "-c", programa], cwd=RAIZ, env=env, capture_output=True,
                            text=True, encoding="utf-8", check=True).stdout
    vistos = json.loads(salida.splitlines()[-1])
    c = cache.cierre("nudos.construir")
    assert set(vistos["modulos"]) <= set(c)   # lo importado de verdad está en el cierre

    def norma(p):
        return os.path.normcase(os.path.abspath(p))

    esperados = {norma(p) for p in c.values()} | {norma(RAIZ / "specs" / "simple.yaml")}
    esperados |= {norma(RAIZ / d) for m in c for d in cache.DATOS.get(m, ())}
    # En la carpeta de A:, el venv y los datos de la instalación también están en la raíz.
    fuera = tuple(norma(p) + os.sep for p in {sys.prefix, sys.base_prefix})
    raiz = norma(RAIZ) + os.sep
    otros = [p for p in map(norma, vistos["abiertos"])
             if p.startswith(raiz) and not p.startswith(fuera) and p not in esperados
             and "__pycache__" not in p and ".egg-info" not in p and ".dist-info" not in p]
    assert otros == []


def test_una_prueba_que_parcha_no_usa_el_cache(monkeypatch):
    # Con una función parchada, construir daría otro modelo con la misma huella.
    assert os.environ.get("NUDOS_SIN_CACHE") == "1"
