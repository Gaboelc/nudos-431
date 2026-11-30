"""T21e: el error, la falla y la aplicación con el motor.

- El formato v1.15: `uso` en el error y en cada uno de `otros`, y `cambio` en los de `otros`.
- La pose del error con la cuerda del video (`pose_error`) y los pasos del nudo terminado con el
  error (`pasos_con_error`), con el as de guía y la eslinga de andamio.
- El uso de un nudo (`nudos/fisica/usar.py`): la mano que tira a una velocidad y con una fuerza
  máxima, que se detiene si la cuerda no la sigue; el lazo donde va el poste; y que todo se comprueba
  como al atar.
"""
import math
import types

import numpy as np
import pytest
import yaml

from nudos import SPECS
from nudos.animar import comprobar_poses, pasos_con_error, pose_error, poses_video
from nudos.cruces import encontrar_cruces, secuencia_obtenida
from nudos.fisica.usar import (Mano, PosteParado, abraza, centro_de_lazo, tirar_del_firme, usar)
from nudos.libre import TrazadoError
from nudos.spec import CAMBIOS, USOS, SpecError, cargar


def _spec_con(tmp_path, cambios: dict, slug="as-de-guia"):
    datos = yaml.safe_load((SPECS / f"{slug}.yaml").read_text(encoding="utf-8"))
    for k, v in cambios.items():
        destino = datos
        partes = k.split(".")
        for p in partes[:-1]:
            destino = destino[int(p)] if p.isdigit() else destino[p]
        destino[partes[-1]] = v
    ruta = tmp_path / f"{slug}.yaml"
    ruta.write_text(yaml.safe_dump(datos, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return ruta


# --------------------------------------------------------------------------
# El formato v1.15
# --------------------------------------------------------------------------
def test_el_as_de_guia_dice_como_se_usa():
    assert cargar("as-de-guia").error.uso == "tirar-del-firme"


def test_uso_y_cambio_son_de_su_lista(tmp_path):
    with pytest.raises(SpecError, match="«uso» es uno de"):
        cargar(_spec_con(tmp_path, {"error.uso": "tirar-fuerte"}))
    e = cargar(_spec_con(tmp_path, {"error.otros.0.uso": "subir-la-tabla", "error.otros.0.cambio": "sola"},
                         slug="eslinga-de-andamio")).error
    assert (e.otros[0].uso, e.otros[0].cambio) == ("subir-la-tabla", "sola")
    with pytest.raises(SpecError, match="«cambio» es uno de"):
        cargar(_spec_con(tmp_path, {"error.otros.0.cambio": "rota"}, slug="eslinga-de-andamio"))
    assert "tirar-del-firme" in USOS and "floja" in CAMBIOS


# --------------------------------------------------------------------------
# El formato: error.terminado (v1.16), «ninguno» y la variante de otro error (v1.16)
# --------------------------------------------------------------------------
def test_el_terminado_con_el_error_se_lee():
    """`error.terminado` es un paso más: su trazado, su secuencia y lo resaltado, con el título del paso."""
    s = cargar("eslinga-de-andamio")
    (p,) = s.error.terminado
    assert p.n == 4 and p.titulo == s.pasos[3].titulo
    assert p.resaltar is not None and len(p.secuencia) == 10
    assert cargar("as-de-guia").error.terminado == ()


def test_el_terminado_con_el_error_dice_que_le_falta(tmp_path):
    paso = {"paso": 4, "trazado": ["firme-b", "vuelta-1b"], "secuencia": ""}
    for terminado, dice in (([], "lleva los pasos que siguen al del error: 4"),
                            ([paso, paso], "lleva los pasos que siguen al del error: 4"),
                            ([{**paso, "titulo": "Otro"}], "campos desconocidos: titulo"),
                            ([{**paso, "trazado": ["no-existe"]}], "no existe"), ("4", "es una lista")):
        with pytest.raises(SpecError, match=dice):
            cargar(_spec_con(tmp_path, {"error.terminado": terminado}, slug="eslinga-de-andamio"))
    with pytest.raises(SpecError, match="lo da la variante"):
        cargar(_spec_con(tmp_path, {"error.terminado": [paso]}, slug="amarre-cuadrado"))


def test_un_error_puede_no_llevar_falla(tmp_path):
    """Con `uso: ninguno` (v1.16), el error se ve y se marca, y el guion no reclama la falla."""
    from nudos.guion import problemas
    sin = _spec_con(tmp_path, {"error.falla": None, "error.uso": None, "error.otros.0.falla": None, "error.otros.0.uso": None},
                    slug="eslinga-de-andamio")
    assert len([p for p in problemas(cargar(sin)) if "falla" in p]) == 2
    con = _spec_con(tmp_path, {"error.falla": None, "error.uso": "ninguno", "error.otros.0.falla": None,
                               "error.otros.0.uso": "ninguno"}, slug="eslinga-de-andamio")
    assert [p for p in problemas(cargar(con)) if "falla" in p] == []


def test_la_variante_de_otro_error_es_de_la_plantilla(tmp_path):
    s = cargar(_spec_con(tmp_path, {"error.otros.0.variante": "ahorcados-por-fuera"}, slug="amarre-cuadrado"))
    assert s.error.otros[0].variante == "ahorcados-por-fuera"
    with pytest.raises(SpecError, match="«variante» es uno de"):
        cargar(_spec_con(tmp_path, {"error.otros.0.variante": "torcida"}, slug="amarre-cuadrado"))
    with pytest.raises(SpecError, match="nudo de plantilla"):
        cargar(_spec_con(tmp_path, {"error.otros.0.variante": "floja"}, slug="eslinga-de-andamio"))


# --------------------------------------------------------------------------
# El error con la cuerda del video
# --------------------------------------------------------------------------
def test_la_pose_del_error_lleva_la_cuerda_del_video(modelo_as_de_guia):
    m = modelo_as_de_guia
    A, B = pose_error(m)
    PV = {p.n: p for p in poses_video(m)}
    assert A.n == 1 and B.n == 2
    assert A is not None and np.array_equal(A.X, PV[1].X)
    # La misma cuerda que el paso que reemplaza: los mismos nodos, el mismo depósito y la misma bolsa.
    assert len(B.X) == len(PV[2].X) and B.o == PV[2].o and B.bolsa_ficha == PV[2].bolsa_ficha
    assert comprobar_poses([A, B]) == []
    # El tramo de la ficha tiene la secuencia del error: el cruce 1 al revés.
    a, b = B.tramo_ficha()
    xs = B.X[a:b + 1]
    assert list(secuencia_obtenida(xs, B.h, encontrar_cruces(xs, B.h))) == list(m.error.esperada)
    assert list(m.error.esperada) != list(m.pasos[1].esperada)


def test_el_as_de_guia_se_termina_con_el_error():
    """Los pasos 3 a 7 con el cruce 1 al revés: cada etiqueta conserva su encima o debajo."""
    spec = cargar("as-de-guia")
    pasos = pasos_con_error(spec)
    assert [r.n for r in pasos] == [3, 4, 5, 6, 7]
    for r, p in zip(pasos, spec.pasos[2:]):
        assert r.fallas == []
        uno = [t for t in r.secuencia if t[:-1] == "1"]
        assert uno and all(t[-1] != c[-1] for t, c in zip(uno, [t for t in p.secuencia if t[:-1] == "1"]))


def test_la_eslinga_terminada_con_el_error_necesita_su_trazado(tmp_path):
    with pytest.raises(TrazadoError, match="necesita su trazado"):
        pasos_con_error(cargar(_spec_con(tmp_path, {"error.terminado": None}, slug="eslinga-de-andamio")))


# --------------------------------------------------------------------------
# El uso
# --------------------------------------------------------------------------
def _recta(largo: float, h: float = 0.2):
    n = int(round(largo / h)) + 1
    return np.column_stack([np.arange(n) * h, np.zeros(n), np.full(n, 0.55)])


def test_la_mano_arranca_y_frena_suave():
    m = Mano([0], [1, 0, 0], velocidad=10.0, fuerza=20.0, recorrido=20.0)
    assert m.rapidez(0.2, 0.0) == 0.0                      # quieta al empezar
    assert 0 < m.rapidez(0.5, 0.0) < 10.0                  # arrancando
    assert m.rapidez(2.0, 5.0) == pytest.approx(10.0)
    assert m.rapidez(3.0, 19.0) < m.rapidez(3.0, 15.0)     # frena antes del final
    assert m.rapidez(3.0, 20.0) == 0.0


def test_la_cuerda_suelta_sigue_a_la_mano():
    """Nada la retiene: la mano llega al final de su recorrido, y la cuerda la sigue sin fallas."""
    X = _recta(12.0)
    mano = Mano(np.arange(3), [-1, 0, 0], velocidad=8.0, fuerza=20.0, recorrido=6.0)
    u = usar(X, [mano], maximo=3.0)
    assert u.fallas == []
    assert u.medidas["termina"] == "recorrido" and u.medidas["avance"][0] == pytest.approx(6.0, abs=1e-6)
    assert np.linalg.norm(u.X[-1][-1] - X[-1]) > 5.0        # la cuerda entera se corrió


def test_la_mano_se_detiene_si_la_cuerda_no_la_sigue():
    """Dos manos tiran de las puntas de una cuerda recta hacia afuera: con la fuerza que tienen, la
    cuerda casi no se estira y las dos se detienen."""
    X = _recta(10.0)
    N = len(X)
    manos = [Mano(np.arange(3), [-1, 0, 0], fuerza=20.0, recorrido=10.0),
             Mano(np.arange(N - 3, N), [1, 0, 0], fuerza=20.0, recorrido=10.0)]
    u = usar(X, manos, maximo=4.0)
    assert u.fallas == []
    assert u.medidas["termina"] == "detenida"
    assert max(u.medidas["avance"]) < 0.1 and u.medidas["fuerza_max"][0] == pytest.approx(20.0, rel=0.05)
    assert u.medidas["largo"][1] < 1.005


def _lazo(radio: float = 6.0):
    """Una cuerda que baja por x = −1, da una vuelta alrededor de (0, −6) y sale hacia arriba a la
    izquierda cruzando lo que bajó: un lazo con un cruce."""
    a = np.radians(np.linspace(100.0, 450.0, 36))
    vuelta = np.column_stack([radio * np.cos(a), -radio + radio * np.sin(a)])
    P = np.vstack([[[-1.0, 20.0], [-1.0, 12.0], [-1.0, 4.0]], vuelta, [[-3.0, 3.0], [-6.0, 6.0]]])
    from nudos.libre import catmull_rom, elevar, remuestrear
    D, ctrl = catmull_rom(P)
    X2, hh, _ = remuestrear(D, ctrl)
    cruces = encontrar_cruces(X2, hh)
    assert len(cruces) == 1
    return elevar(X2, hh, cruces, [True]), hh


def test_el_poste_va_dentro_del_lazo():
    X, h = _lazo()
    c, dist = centro_de_lazo(X, h)
    assert np.linalg.norm(c - np.array([0.0, -6.0])) < 1.5 and dist > 4.0
    assert abraza(X, h, PosteParado(float(c[0]), float(c[1]), 2.0))
    assert not abraza(X, h, PosteParado(20.0, 20.0, 2.0))
    manos, poste = tirar_del_firme(X, h)
    assert poste.radio == pytest.approx(3.0) and manos[0].direccion[1] > 0.99   # el firme sube por y
