"""Las fallas en el poste con más de una mano: la liberación rápida, que se suelta del chicote (nudos/tira_del_chicote.py).
Las corridas enteras van con `python -m nudos prueba-falla`."""
import math
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import dos_manos as D
from nudos import en_su_poste as E
from nudos import tira_del_chicote as C
from nudos.fisica import usar as U
from nudos.fisica.usar import FPS, Usado
from nudos.spec import cargar

DT = 1 / 120


def _firme(largo=20.0, **mas):
    """La mano del firme: 5 d hacia la derecha y después hacia quien ata."""
    P = np.array([[0.0, -10, 0.5], [5, -10, 0.5], [5, -10 - largo, 0.5]])
    return D.del_firme(E.ManoEnfrente(np.arange(3), P[1] - P[0], U.VEL_MANO, E.FUERZA, 5 + largo, puntos=P), **mas)


def _corre(manos, topes, hasta):
    """Lo que hace `usar` con las manos, sin la cuerda: la meta de cada una avanza hasta su tope, donde la cuerda no la
    deja seguir. Da, de cada mano y cada subpaso, (t, dónde está su meta, su rigidez)."""
    avance, donde = [0.0] * len(manos), [np.array(m.puntos[0], float) for m in manos]
    out = [[] for _ in manos]
    for i in range(1, round(hasta / DT) + 1):
        for a, m in enumerate(manos):
            v = m.rapidez(i * DT, avance[a]) * DT
            v = min(v, max(0.0, topes[a](i * DT) - avance[a]))
            donde[a] = donde[a] + v * m.direccion
            avance[a] += v
            out[a].append((i * DT, donde[a], m.rigidez))
    return out


def test_la_mano_abierta_ni_tira_ni_sostiene():
    m = _firme(suelta=1.0)
    (r,) = _corre([m], [lambda t: 99.0], 2.0)
    antes, despues = [k for t, _, k in r if t < 0.99], [k for t, _, k in r if t > 1.01]
    assert set(antes) == {U.RESORTE_MANO} and max(despues) <= 1.01e-6 * U.RESORTE_MANO
    assert m.fuerza == pytest.approx(E.FUERZA * D.ABIERTA)
    assert np.allclose(r[-1][1], next(x for t, x, _ in r if t > 1.0))      # y no se mueve


def test_la_mano_del_chicote_espera_a_que_el_nudo_aguante():
    """La toma un segundo después de que la del firme se detiene, no mientras va por su camino, y al sacar el seno se abre."""
    firme = _firme()
    X = np.column_stack([np.linspace(0, 10, 51), np.zeros(51), np.full(51, 0.5)])
    chicote = D.del_chicote(X, C.afuera(X), 6.0, espera=firme)
    assert list(chicote.nodos) == [48, 49, 50] and chicote.toma is None
    rf, rc = _corre([firme, chicote], [lambda t: 12.0, lambda t: 99.0], 6.0)
    para = next(t for t, x, _ in rf if np.linalg.norm(x - rf[-1][1]) < 1e-9)
    assert np.allclose(rf[-1][1], (5, -17, 0.5), atol=0.1)                  # 5 d de lado y 7 hacia afuera
    assert chicote.toma == pytest.approx(para + D.AGUANTA, abs=0.1)
    assert all(k <= 1.01e-6 * U.RESORTE_MANO for t, _, k in rc if t < chicote.toma)
    agarra = [k for t, _, k in rc if chicote.toma <= t <= chicote.toma + D.AGARRA]
    assert agarra == sorted(agarra) and agarra[-1] > 0.9 * U.RESORTE_MANO   # se cierra de a poco
    assert np.allclose(rc[-1][1], chicote.puntos[0] + (6.0, 0, 0), atol=1e-3) and rc[-1][2] < 1e-3
    assert not math.isinf(chicote.suelta) and firme.rigidez == U.RESORTE_MANO


def test_con_manos_cambia_solo_las_manos_y_deja_todo_como_estaba(monkeypatch):
    visto = []
    monkeypatch.setattr(U, "usar", lambda X, manos, poste, maximo: visto.append((manos, maximo, U.DETENIDA)) or "uso")
    antes = E.usar, E.MAXIMO, U.DETENIDA
    with pytest.raises(RuntimeError), D.con_manos(lambda X, firme: [firme, "otra"], 7.0):
        assert E.usar("X", ["firme"], "poste", maximo=E.MAXIMO) == "uso"
        raise RuntimeError
    assert visto == [(["firme", "otra"], 7.0, D.NUNCA)] and (E.usar, E.MAXIMO, U.DETENIDA) == antes
    round(D.NUNCA * FPS)                                                     # `usar` lo redondea: no puede ser infinito


def _uso(X, libre=None, **medidas):
    n = len(X)
    return Usado(X, [None] * n, None, {"usar": (0, n - 1)}, [],
                 {"termina": "tiempo", "cuadros": n, "segundos": round((n - 1) / FPS, 2), "libre": libre, **medidas})


def test_el_uso_del_chicote_termina_cuando_el_nudo_se_deshace():
    derecha = np.column_stack([np.linspace(0, 20, 101), np.zeros(101), np.full(101, 0.5)])
    a = np.linspace(0, 2 * math.pi, 101)
    lazo = np.column_stack([4 * np.sin(a) + a, 4 * np.cos(a), np.full(101, 0.5)])
    assert C.deshecho([lazo] * 10, 0.2) is None and C.deshecho([derecha] * 10, 0.2) == 0
    anf = cargar("nudo-de-liberacion-rapida").anfitrion
    u = C._se_deshace(_uso([lazo] * 100 + [derecha] * 200), derecha, anf, "firme")
    assert u.medidas["deshecho"] == pytest.approx(100 / FPS, abs=C.CADA / FPS) and not u.fallas
    assert len(u.X) == len(u.manos) == round((u.medidas["deshecho"] + E.DESPUES) * FPS) + 1
    (f,) = C._se_deshace(_uso([lazo] * 100), lazo, anf, "firme").fallas       # si no se deshace, lo dice
    assert f.startswith("al tirar del firme, el nudo no se deshizo")
    assert not C._se_deshace(_uso([lazo] * 100, libre=1.2), lazo, anf, "firme").fallas     # y si ya salió del poste, no hace falta


def _simple():
    """Una cuerda con un medio nudo, que se cruza tres veces."""
    a = np.linspace(-2.6, 2.6, 201)
    return np.column_stack([a ** 3 - 3 * a, a ** 4 - 4 * a ** 2, np.full(201, 0.5)])


def test_tirando_del_chicote_basta_con_que_no_quede_nudo():
    """Un solo cruce es un rizo, no un nudo; y lo que haga después la cuerda suelta no cuenta."""
    from nudos.cruces import encontrar_cruces
    a = np.linspace(0, 2 * math.pi, 201)
    rizo, nudo = np.column_stack([4 * np.sin(a) + a, 4 * np.cos(a), np.full(201, 0.5)]), _simple()
    h = float(np.linalg.norm(np.diff(nudo, axis=0), axis=1).mean())
    assert [len(encontrar_cruces(x, h)) for x in (nudo, rizo)] == [3, 1]
    assert C.suelto([nudo] * 60 + [rizo] * 30 + [nudo] * 30, h) == 60 and C.suelto([nudo] * 60, h) is None
    anf = cargar("nudo-de-liberacion-rapida").anfitrion
    assert C._se_deshace(_uso([nudo] * 60 + [rizo] * 90), nudo, anf).medidas["deshecho"] == 1.0
    assert "no se deshizo" in C._se_deshace(_uso([nudo] * 60), nudo, anf).fallas[0]


def test_el_tramo_largo_se_apura_sin_saltos():
    """Lo de antes y lo de después queda igual; lo de en medio va más rápido, y cambia de rapidez de a poco."""
    X = [np.full((3, 3), float(i)) for i in range(1201)]            # se mueve un d por cuadro del motor
    u = C.apurado(replace(_uso(X), fases={"usar": (0, 1200), "suelta": (1100, 1200)}), 170, 1110)
    x = np.array([y[0, 0] for y in u.X])
    v = np.diff(x)
    assert np.allclose(x[:171], np.arange(171)) and np.allclose(x[-91:], np.arange(1110, 1201))
    assert len(x) == len(u.manos) == 171 + 180 + 90 == u.medidas["cuadros"] and v.min() >= 1.0 - 1e-9
    assert np.abs(np.diff(v)).max() < 0.1 * v.max() and u.medidas["apurado"] == (2.83, 18.5, round(v.max(), 1))
    assert u.fases["usar"] == (0, len(x) - 1) and x[u.fases["suelta"][0]] == pytest.approx(1100, abs=v.max())
    assert C.apurado(_uso(X), 170, 300).X is not None and len(C.apurado(_uso(X), 170, 300).X) == 1201     # si ya es corto, queda igual


def test_lo_que_la_cuerda_se_corre_por_el_poste_se_mira_en_lo_que_se_ve():
    """La cuerda ya suelta llega a la punta del poste, pero el uso termina antes: eso no es una falla. Si llega antes, sí."""
    anf = cargar("nudo-de-liberacion-rapida").anfitrion
    poste = C.solido(anf)
    def en(x):
        return np.column_stack([np.full(3, x), np.zeros(3), np.full(3, poste.zc + poste.rb)])
    dice = "la cuerda se corre por el poste de 0.0 a 13.5, y el poste va de -14.0 a 14.0"
    def corta(i):
        u = _uso([en(0.0)] * 50 + [en(13.5)] * 50)
        u.fallas += [dice, "otra"]
        return C._hasta(u, i, anf)
    assert corta(40).fallas == ["otra"] and corta(40).medidas["sobre_el_poste"] == (0.0, 0.0)
    assert corta(60).fallas == [dice, "otra"] and corta(60).medidas["sobre_el_poste"] == (0.0, 13.5)


def test_el_otro_error_tira_hacia_afuera_del_poste(monkeypatch):
    """No hacia donde apunta la punta, casi a lo largo del poste: así el nudo flojo se iba entero por él, sin abrirse."""
    X = np.column_stack([np.linspace(0, 10, 51), np.full(51, -12.0), np.full(51, 0.5)])
    assert np.allclose(C.enfrente(X), [(9.8, -12, 0.5), (9.8, -72, 0.5)])
    assert np.allclose(C.enfrente(X * (1, -1, 1))[1], (9.8, 72, 0.5))        # hacia el lado en que ya estaba
    visto = []
    monkeypatch.setattr(U, "usar", lambda X, manos, poste, maximo: visto.append((manos, maximo)) or "uso")
    monkeypatch.setattr(E, "tirar", lambda X, anf: E.usar(X, ["la del firme"], "poste", maximo=E.MAXIMO))
    monkeypatch.setattr(C, "_se_deshace", lambda u, X, anf: u)
    assert C.solo_del_chicote(X, None, 36.0) == "uso"
    (((mano,), maximo),) = visto                                             # una sola mano: el firme va suelto
    assert np.allclose(mano.puntos, C.enfrente(X)) and mano.recorrido == 72.0 and maximo == C.MAXIMO


def test_la_falla_de_la_liberacion_rapida(monkeypatch):
    """El bien hecho, ya apretado, del firme y del chicote; con el error, flojo y solo del firme; y el otro error, flojo y
    solo del chicote."""
    from nudos import animar, video
    spec, dicho = cargar("nudo-de-liberacion-rapida"), []
    derecha = np.column_stack([np.linspace(0, 20, 101), np.zeros(101), np.full(101, 0.5)])
    a = np.linspace(0, 2 * math.pi, 101)
    lazo = np.column_stack([4 * np.sin(a) + a, 4 * np.cos(a), np.full(101, 0.5)])
    tramos = [SimpleNamespace(modo="punta", X=[lazo]), SimpleNamespace(modo="apretar", X=[lazo, derecha])]
    monkeypatch.setattr(video, "atar", lambda m: (tramos, "huella"))
    monkeypatch.setattr(animar, "poses_atado", lambda m: [SimpleNamespace(X="flojo")])
    monkeypatch.setattr(C, "aguanta_y_se_suelta", lambda X, anf, saca: dicho.append(("dos", X, saca)) or _uso([0]))
    monkeypatch.setattr(C, "solo_del_chicote", lambda X, anf, saca: dicho.append(("chicote", X, saca)) or _uso([0]))
    monkeypatch.setattr(E, "tirar", lambda X, anf: dicho.append(("firme", X)) or _uso([lazo] * 30))
    _, um = C.falla(spec, None, terminado=lazo)
    assert um.fallas and "al tirar del firme, el nudo no se deshizo" in um.fallas[0]
    assert list(C.otros(spec, None)) == ["otro-1"]
    assert [d[0] for d in dicho] == ["dos", "firme", "chicote"] and dicho[0][2] == dicho[2][2] == 36.0
    assert np.array_equal(dicho[0][1], derecha) and dicho[1][1] is lazo and dicho[2][1] == "flojo"
    tramos.pop()
    with pytest.raises(ValueError, match="no aprieta"):
        C.apretado(SimpleNamespace(spec=spec))


def test_cada_nudo_lleva_su_modulo_y_su_huella():
    """El error guardado del ballestrinque y el de la braza no se vencen por los módulos nuevos."""
    from nudos import cache, firme_acostado, video
    casos = {"ballestrinque": (E, []), "vuelta-de-braza": (firme_acostado, ["firme_acostado"]),
             "nudo-de-liberacion-rapida": (C, ["dos_manos", "tira_del_chicote", "suelta_en_u"])}
    for slug, (modulo, archivos) in casos.items():
        assert video.falla_en_el_poste(cargar(slug)) == (modulo, tuple(f"nudos/{a}.py" for a in ["en_su_poste", *archivos])), slug
    assert video.falla_en_el_poste(cargar("as-de-guia")) is None
    assert video.falla_en_el_poste(cargar("simple")) is None
    assert video.falla_en_el_poste(cargar("constrictor")) is None            # su error va quieto
    # Ninguno entra al código del atado: agregarlos no vence los 36.
    assert not {f"nudos.{m}" for m in ("dos_manos", "suelta_en_u", *video.EN_EL_POSTE)} & set(cache.cierre("nudos.animar"))


def test_el_otro_error_sale_con_su_falla():
    from nudos import montaje as MO
    spec = cargar("nudo-de-liberacion-rapida")
    (o,) = spec.error.otros
    assert MO._modo_de_otro(spec, o, None) == ("hueco", None)
    assert MO._modo_de_otro(spec, o, SimpleNamespace(otras={"otro-1": [0]})) == ("falla", "otro-1")
