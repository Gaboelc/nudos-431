"""Las fallas en el poste con más de una mano: el constrictor, que se afloja al moverlo (nudos/aprieta_y_mueve.py), y la
liberación rápida, que se suelta del chicote (nudos/tira_del_chicote.py). Las corridas enteras van con
`python -m nudos prueba-falla`."""
import math
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import aprieta_y_mueve as M
from nudos import dos_manos as D
from nudos import en_su_poste as E
from nudos import tira_del_chicote as C
from nudos.anfitrion import solido
from nudos.fisica import usar as U
from nudos.fisica.usar import FPS, Usado
from nudos.spec import cargar

DT = 1 / 120


def _firme(largo=20.0, clase=D.ManoATurnos, **mas):
    """La mano del firme: 5 d hacia la derecha y después hacia quien ata."""
    P = np.array([[0.0, -10, 0.5], [5, -10, 0.5], [5, -10 - largo, 0.5]])
    return D.del_firme(E.ManoEnfrente(np.arange(3), P[1] - P[0], U.VEL_MANO, E.FUERZA, 5 + largo, puntos=P), clase, **mas)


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


def test_la_mano_del_firme_mueve_la_cuerda_desde_donde_quedo():
    """La meta vuelve a la cuerda, que está ADELANTE d más cerca, y desde ahí, sin brincos: cede hacia el palo, va 8 d a cada
    lado dos veces y vuelve a quedar enfrente del nudo. Sin eso, el resorte tiraba con más de 200 N."""
    m = _firme(clase=M.ManoQueMueve)
    (r,) = _corre([m], [lambda t: 99.0 if t >= M.SUELTA else 12.0], M.dura())
    X = np.array([x for _, x, _ in r])
    T = np.array([t for t, _, _ in r])
    quieta, mueve = X[(T > 2.5) & (T < M.SUELTA)], X[T >= M.SUELTA]
    assert np.allclose(mueve[0] - quieta[-1], (0, U.ADELANTE, 0), atol=1e-6)
    assert np.linalg.norm(np.diff(mueve, axis=0), axis=1).max() <= M.VEL_MUEVE * DT * 1.01
    # Nunca queda más lejos del nudo, a 25 d, que cuando la cuerda estaba tirante.
    nudo = quieta[-1] + (0, 25.0, 0)
    assert np.linalg.norm(mueve - nudo, axis=1).max() <= np.linalg.norm(mueve[0] - nudo) + 1e-6
    assert np.allclose(quieta, (5, -17, 0.5), atol=0.1)
    # Sigue el camino por su dirección, y en las curvas se corre un poco.
    assert mueve[:, 0].max() == pytest.approx(5 + M.LADO, abs=0.4) and mueve[:, 0].min() == pytest.approx(5 - M.LADO, abs=0.4)
    cambios = np.flatnonzero(np.diff(np.sign(np.round(mueve[:, 0] - 5))))
    assert len(cambios) >= 2 * M.VECES - 1
    assert np.allclose(X[-1], (5, -17 + U.ADELANTE + M.CEDE, 0.5), atol=0.4)
    assert T[-1] - T[np.linalg.norm(X - X[-1], axis=1) > 0.05][-1] > 0.5 * M.REPOSO     # lo que reposa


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


def _vueltas(poste, separa=0.0, n=2.0):
    a = np.linspace(0, 2 * math.pi * n, int(60 * n))
    r = poste.rb + separa
    return np.column_stack([0.2 * a, -r * np.cos(a), poste.zc + r * np.sin(a)])


@pytest.mark.parametrize("bien, mal, cual", [(0.02, 0.3, None), (0.02, 0.05, "mal"), (0.2, 0.3, "bien")])
def test_el_constrictor_se_afloja_solo_con_el_error(monkeypatch, bien, mal, cual):
    """Con el error se tiene que ver que las vueltas se separan; bien hecho, no más de la mitad de eso."""
    anf = cargar("constrictor").anfitrion
    poste, k = solido(anf), round(M.SUELTA * FPS)

    def tirar(x, _):
        Xs = [_vueltas(poste)] * k + [_vueltas(poste, x)] * 60
        return _uso(Xs, afloja=M.afloja(Xs, poste))
    monkeypatch.setattr(M, "tirar_y_mover", tirar)
    ub, um = M.bien_y_mal(bien, mal, anf)
    assert um.medidas["afloja"] == pytest.approx(mal, abs=1e-3)
    assert (bool(ub.fallas), bool(um.fallas)) == (cual == "bien", cual == "mal"), (ub.fallas, um.fallas)


def test_el_uso_del_chicote_termina_cuando_el_nudo_se_deshace():
    derecha = np.column_stack([np.linspace(0, 20, 101), np.zeros(101), np.full(101, 0.5)])
    a = np.linspace(0, 2 * math.pi, 101)
    lazo = np.column_stack([4 * np.sin(a) + a, 4 * np.cos(a), np.full(101, 0.5)])
    assert C.deshecho([lazo] * 10, 0.2) is None and C.deshecho([derecha] * 10, 0.2) == 0
    u = C._se_deshace(_uso([lazo] * 100 + [derecha] * 200), derecha)
    assert u.medidas["deshecho"] == pytest.approx(100 / FPS, abs=C.CADA / FPS) and not u.fallas
    assert len(u.X) == len(u.manos) == round((u.medidas["deshecho"] + E.DESPUES) * FPS) + 1
    assert C._se_deshace(_uso([lazo] * 100), lazo).fallas                    # si no se deshace, lo dice
    assert not C._se_deshace(_uso([lazo] * 100, libre=1.2), lazo).fallas     # y si ya salió del poste, no hace falta


def test_la_falla_de_la_liberacion_rapida(monkeypatch):
    """El bien hecho, del firme y del chicote; con el error, solo del firme; y el otro error, solo del chicote."""
    from nudos import animar
    spec, dicho = cargar("nudo-de-liberacion-rapida"), []
    monkeypatch.setattr(animar, "poses_atado", lambda m: [SimpleNamespace(X="bien")])
    monkeypatch.setattr(C, "aguanta_y_se_suelta", lambda X, anf, saca: dicho.append(("dos", X, saca)) or _uso([0]))
    monkeypatch.setattr(C, "solo_del_chicote", lambda X, anf, saca: dicho.append(("chicote", X, saca)) or _uso([0]))
    monkeypatch.setattr(E, "tirar", lambda X, anf: dicho.append(("firme", X)) or _uso([0]))
    _, um = C.falla(spec, None, terminado="mal")
    assert um.fallas and "no salió del poste" in um.fallas[0]
    assert list(C.otros(spec, None)) == ["otro-1"]
    assert dicho == [("dos", "bien", 36.0), ("firme", "mal"), ("chicote", "bien", 36.0)]


def test_cada_nudo_lleva_su_modulo_y_su_huella():
    """El error guardado del ballestrinque y el de la braza no se vencen por los módulos nuevos."""
    from nudos import cache, firme_acostado, video
    casos = {"ballestrinque": (E, []), "vuelta-de-braza": (firme_acostado, ["firme_acostado"]),
             "constrictor": (M, ["dos_manos", "aprieta_y_mueve"]),
             "nudo-de-liberacion-rapida": (C, ["dos_manos", "tira_del_chicote"])}
    for slug, (modulo, archivos) in casos.items():
        assert video.falla_en_el_poste(cargar(slug)) == (modulo, tuple(f"nudos/{a}.py" for a in ["en_su_poste", *archivos])), slug
    assert video.falla_en_el_poste(cargar("as-de-guia")) is None
    assert video.falla_en_el_poste(cargar("simple")) is None
    # Ninguno entra al código del atado: agregarlos no vence los 36.
    assert not {f"nudos.{m}" for m in ("dos_manos", *video.EN_EL_POSTE)} & set(cache.cierre("nudos.animar"))


def test_el_otro_error_sale_con_su_falla():
    from nudos import montaje as MO
    spec = cargar("nudo-de-liberacion-rapida")
    (o,) = spec.error.otros
    assert MO._modo_de_otro(spec, o, None) == ("hueco", None)
    assert MO._modo_de_otro(spec, o, SimpleNamespace(otras={"otro-1": [0]})) == ("falla", "otro-1")
