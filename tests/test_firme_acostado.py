"""La falla de la vuelta de braza, con el firme acostado en el palo (nudos/firme_acostado.py). La corrida entera es
larga: va con `python -m nudos prueba-falla`."""
import math
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import en_su_poste as E
from nudos import firme_acostado as F
from nudos.anfitrion import solido
from nudos.fisica.usar import FPS, Usado
from nudos.spec import cargar


def _acostada(poste, n=2.0):
    """12 d de firme a lo largo del palo, tocándolo, y n vueltas."""
    a = np.linspace(0, 2 * math.pi * n, int(60 * n))
    X = np.column_stack([0.2 * a, -poste.rb * np.cos(a), poste.zc + poste.rb * np.sin(a)])
    return np.vstack([np.column_stack([np.arange(-12, 0, 0.2), np.full(60, X[0, 1]), np.full(60, poste.zc)]), X])


def test_solo_la_braza_lleva_el_firme_acostado():
    assert F.va_acostado(cargar("vuelta-de-braza"))
    balle = cargar("ballestrinque")
    assert E.va_en_un_poste(balle) and not F.va_acostado(balle)
    braza = cargar("vuelta-de-braza")
    assert not F.va_acostado(replace(braza, error=replace(braza.error, uso=None)))


def test_la_mano_va_enfrente_de_donde_el_firme_rodea_el_palo():
    """El firme toca el palo desde su punta, y todavía no lo rodea: la mano lo levanta y se pone enfrente de donde
    dobla. Si lo rodea desde que lo toca, es el camino de los demás."""
    poste = solido(cargar("ballestrinque").anfitrion)
    X = _acostada(poste)
    k = F.donde_rodea(X, poste)
    assert E.en_el_poste(X, poste)[0] == 0 and 50 <= k <= 60
    P = F.camino(X, poste)
    assert P[-1][0] == pytest.approx(X[k, 0]) and P[-2][1] == pytest.approx(-poste.rb - 0.2 * k, abs=0.1)
    suelto = np.vstack([np.column_stack([np.zeros(20), np.linspace(-9, -poste.rb - 0.3, 20), np.full(20, poste.zc)]), X[60:]])
    assert F.donde_rodea(suelto, poste) == E.en_el_poste(suelto, poste)[0]


def _uso(cuadros, termina, **medidas):
    n = len(cuadros)
    return Usado(cuadros, [None] * n, None, {"tirar": (0, n - 1)}, [],
                 {"termina": termina, "cuadros": n, "segundos": round((n - 1) / FPS, 2), **medidas})


def test_se_ve_hasta_que_la_cuerda_deja_de_abrazar_el_palo():
    """Con el error, medio segundo después de que da menos de media vuelta, y no hasta que la cola sale; bien hecho,
    hasta que ya solo se acomoda. Con alguna falla no se corta nada."""
    poste = solido(cargar("ballestrinque").anfitrion)
    con, sin = _acostada(poste, 1.0), _acostada(poste, 0.3)
    mal = _uso([con] * 100 + [sin] * 400, "tiempo", libre=8.3)
    bien = _uso([con + (0, 0, min(i, 120) * 0.1) for i in range(400)], "detenida")
    ub, um = F.recorta(bien, mal, poste)
    assert len(um.X) == len(um.manos) == 100 + round(E.DESPUES * FPS) + 1 and um.medidas["libre"] == 8.3
    # Sube 0,1 d por cuadro hasta el 120: en media ventana se mueve menos de 0,5 d desde el 145.
    assert len(ub.X) == 147 and ub.fases == {"tirar": (0, 146)} and ub.medidas["corrida"] == bien.medidas["segundos"]
    con_falla = replace(mal, fallas=["algo"])
    assert F.recorta(bien, con_falla, poste) == (bien, con_falla)


def test_la_corrida_usa_su_camino_y_deja_todo_como_estaba(monkeypatch):
    antes, visto = (E.camino, E.MAXIMO), []
    monkeypatch.setattr(E, "falla", lambda *a: visto.append((E.camino, E.MAXIMO)) or ("bien", "mal"))
    monkeypatch.setattr(F, "recorta", lambda b, m, poste: (b, m, poste.zc))
    spec = cargar("vuelta-de-braza")
    assert F.falla(spec, None) == ("bien", "mal", solido(spec.anfitrion).zc)
    assert visto == [(F.camino, F.MAXIMO)] and (E.camino, E.MAXIMO) == antes


def test_la_huella_lleva_el_modulo_solo_en_la_braza(monkeypatch):
    """El error guardado del ballestrinque no se vence por este archivo."""
    from nudos import animar, video
    visto = []
    monkeypatch.setattr(animar, "poses_atado", lambda m: [])
    monkeypatch.setattr(video, "pose_error_guardada", lambda m: (np.zeros((2, 3)), None))
    monkeypatch.setattr(video, "codigo_atar", lambda: "atar")
    monkeypatch.setattr(video, "_codigo", lambda *rutas: visto.append(rutas) or "codigo")
    for slug in ("ballestrinque", "vuelta-de-braza"):
        video.huella_errores(SimpleNamespace(spec=cargar(slug)))
    assert visto == [("nudos/en_su_poste.py",), ("nudos/en_su_poste.py", "nudos/firme_acostado.py")]


def test_la_braza_se_termina_con_el_error(monkeypatch):
    """Los pasos 4 y 5 con el medio cote del error, un poco corrido (con el de la ficha, las vueltas no caben junto a él).
    Solo el cruce del error va al revés; las demás etiquetas conservan su encima o debajo."""
    from nudos.animar import pasos_con_error
    monkeypatch.setenv("NUDOS_MOTOR", "1")       # como la ata el video
    spec = cargar("vuelta-de-braza")
    pasos = pasos_con_error(spec)
    assert [r.n for r in pasos] == [4, 5]
    for r, p in zip(pasos, spec.pasos[3:]):
        assert r.fallas == []
        # La construida va renumerada: se compara cruce por cruce a lo largo de la cuerda.
        al_reves = [b[:-1] for b, m in zip(p.secuencia, r.secuencia, strict=True) if b[-1] != m[-1]]
        assert al_reves == ["1", "1"], (p.secuencia, r.secuencia)
        # Sin lo resaltado, el motor no sabe desde dónde se mueve la cuerda en ese paso, y deshace el medio cote.
        assert r.resaltado is not None and r.resaltado[0] > 0.5 * len(r.puntos) * r.h, r.resaltado


def test_la_cola_del_error_pasa_por_encima_del_palo():
    """La pose del error se armaba con la cola acostada en línea recta, por dentro del palo. Va como la del paso bien
    hecho, desde donde sale su chicote, y en los demás nudos no se cambia nada."""
    from nudos import animar as A
    from nudos.construir import construir
    spec = cargar("vuelta-de-braza")
    m, poste, antes = construir(spec), solido(spec.anfitrion), A.pose_error
    bien = next(p for p in A.poses_video(m) if p.n == spec.error.paso)
    assert poste.penetracion(antes(m)[1].X) > 1
    with F.atando(spec):
        _, E3 = A.pose_error(m)
        assert A.pose_error is not antes
    assert A.pose_error is antes
    assert poste.penetracion(E3.X) < 0.05
    k = int((E3.o + E3.largo) / E3.h)
    assert np.array_equal(E3.X[:k], antes(m)[1].X[:k])                       # lo atado no cambia
    lejos = k + round(F.EMPALMA / E3.h) + 1
    assert np.allclose(E3.X[lejos:], bien.X[lejos:])                          # ni el resto de la cola
    pasos = np.linalg.norm(np.diff(E3.X, axis=0), axis=1)[k - 1:]
    assert pasos.max() < 1.01 * E3.h and pasos.min() > 0.99 * np.linalg.norm(np.diff(bien.X, axis=0), axis=1).min()
    with F.atando(cargar("ballestrinque")):
        assert A.pose_error is antes
