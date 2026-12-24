"""Los otros errores animados (nudos/otros_en_uso.py), sin correr el motor: sus formas, sus manos, sus topes y lo guardado."""
import json
import math
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import cache, en_su_poste, tira_del_chicote
from nudos import otros_en_uso as O
from nudos.cruces import encontrar_cruces
from nudos.fisica.usar import Usado
from nudos.spec import cargar


def _uso(**medidas):
    return Usado([np.zeros((4, 3))] * 3, [], None, {"todo": (0, 2)}, [], medidas)


@pytest.mark.parametrize("slug, clave", [("tensor", "otro-2"), ("fugitivo", "otro-1"), ("eslinga-de-barril", "otro-2"), ("amarre-redondo", "otro-2"),
                                         ("ballestrinque-doble", None), ("rizo", None)])
def test_cada_uso_es_de_un_otro_error_de_la_especificacion(slug, clave):
    assert O.clave(cargar(slug)) == clave


def test_no_entra_en_la_huella_del_atado():
    assert "nudos.otros_en_uso" not in cache.cierre("nudos.animar")


def test_los_senos_cambiados_son_el_mismo_nudo_con_los_extremos_al_reves():
    from nudos.construir import construir
    s = cargar("fugitivo")
    r = construir(s).pasos[-1]
    X, h = np.asarray(r.puntos, float), r.h
    Y = O.senos_cambiados(X, s.anfitrion)
    assert len(Y) == len(X)
    assert len(encontrar_cruces(Y, h)) == len(encontrar_cruces(X, h))
    tramos = np.linalg.norm(np.diff(Y, axis=0), axis=1)
    assert tramos.max() < 1.2 * h
    toca = en_su_poste.en_el_poste(Y, O.solido(s.anfitrion))
    assert (len(Y) - 1 - toca[-1]) * h == pytest.approx(O.CORTO, abs=2 * h)      # el chicote, corto
    assert np.linalg.norm(Y[0] - Y[toca[0]]) > 2 * O.CORTO                        # y el firme, largo


@pytest.mark.parametrize("corrida", [0.0, O.CORRIDA])
def test_la_eslinga_corrida_pasa_a_esa_distancia_del_centro(corrida):
    s = cargar("eslinga-de-barril")
    X = O.eslinga_corrida(s, corrida)
    bajo = X[X[:, 2] < 1.2]
    assert np.hypot(bajo[:, 0], bajo[:, 1]).min() == pytest.approx(corrida, abs=0.15)
    assert len(encontrar_cruces(X, 0.2)) >= 4


def test_la_mano_del_tensor_se_abre_y_la_otra_no(monkeypatch):
    vistas = []

    def usar(X, manos, poste, maximo):
        vistas.append(manos)
        for t in (0.5, 2.9, 3.1):
            for m in manos:
                m.rapidez(t, 0.0)
        return _uso(termina="tiempo")
    monkeypatch.setattr(O.U, "usar", usar)
    s = cargar("tensor")
    X = np.column_stack([np.linspace(0, 40, 200), np.zeros(200), np.full(200, 0.5)])
    detenida = O.U.DETENIDA
    O.tensor(X, s.anfitrion), O.tensor(X, s.anfitrion, math.inf)
    (firme, chicote), (_, sostenido) = vistas
    assert chicote.fuerza < 1e-3 < firme.fuerza and sostenido.fuerza == 2 * en_su_poste.FUERZA
    assert O.U.DETENIDA == detenida


@pytest.mark.parametrize("mal, bien, falla", [(8.3, 0.6, None), (2.0, 0.6, "no se afloja"), (8.3, 3.0, "sostenido, el firme cede")])
def test_los_topes_del_tensor(monkeypatch, mal, bien, falla):
    monkeypatch.setattr(O, "tensor", lambda X, a, suelta=O.SUELTA: _uso(cede=bien if suelta == math.inf else mal))
    fallas = O.uso_del_tensor(None, None).fallas
    assert fallas == [] if falla is None else falla in fallas[0]


@pytest.mark.parametrize("termina, falla", [("detenida", None), ("tiempo", "no aguantó el tirón del firme")])
def test_los_topes_del_fugitivo(monkeypatch, termina, falla):
    donde = []
    monkeypatch.setattr(O, "senos_cambiados", lambda X, a: X)
    monkeypatch.setattr(O, "fugitivo_cambiado", lambda X, a: (donde.append(X[0, 0]), _uso())[1])
    monkeypatch.setattr(O.E, "tirar", lambda X, a: _uso(termina=termina))
    fallas = O.uso_del_fugitivo(np.zeros((4, 3)), None).fallas
    assert donde == [O.A_LA_IZQUIERDA]
    assert fallas == [] if falla is None else falla in fallas[0]


@pytest.mark.parametrize("mal, bien, falla", [((31.1, None), (0.4, None), None), ((12.0, None), (0.4, None), "no se inclina"),
                                              ((39.0, 3.3), (0.4, None), "se sale"), ((31.1, None), (5.0, None), "no sube derecho")])
def test_los_topes_de_la_eslinga(monkeypatch, mal, bien, falla):
    X = np.column_stack([np.arange(10.0), np.zeros(10), np.zeros(10)])
    monkeypatch.setattr(O, "eslinga_corrida", lambda s, d: X + (0, 0, d))
    medir = lambda g, sale: _uso(inclina=g, inclina_max=g, sale=sale)   # noqa: E731
    monkeypatch.setattr(O, "levantar", lambda X, a: medir(*(mal if X[0, 2] else bien)))
    fallas = O.uso_de_la_eslinga(np.zeros((12, 3)), None, None).fallas
    assert fallas == [] if falla is None else falla in fallas[0]


def _giro(grados: float) -> np.ndarray:
    """La matriz del palo de atrás del redondo que levanta la punta izquierda, alrededor del amarre."""
    from nudos.palos_en_uso import _palos
    p, a = _palos(cargar("amarre-redondo").anfitrion), math.radians(grados)
    M = np.eye(4)
    M[:3, :3] = [[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]
    M[:3, 3] = np.array([0, p.ys[1], p.zc]) - M[:3, :3] @ (0, p.ys[1], p.zc)
    return M


def test_los_palos_largos_se_juntan_en_lo_que_miden_los_de_la_ficha():
    a = cargar("amarre-redondo").anfitrion
    uno, otro = O.palos_largos(a)
    assert uno["b"][0] - uno["a"][0] == otro["b"][0] - otro["a"][0] == O.PALO
    assert (uno["a"][0], otro["b"][0]) == (-a.largo / 2, a.largo / 2)       # el amarre, en el medio de la parte en que se juntan
    assert otro["a"][0] < -O.EMPUJA_A < -a.largo / 2                       # la mano empuja donde el palo va solo


def test_los_palos_largos_giran_sin_atravesar_la_mesa():
    from nudos.cuerpos_video import esquinas
    s = cargar("amarre-redondo")
    M = np.array([_giro(g) for g in np.linspace(0, 16, 9)])
    mov = O.sobre_la_mesa(s.anfitrion, M)
    assert np.allclose(mov["palo-largo-1"][0], np.eye(4)) and np.allclose(mov["palo-largo-2"][0], np.eye(4))    # empieza acostado
    bajo = {n: [esquinas(s, m, n)[:, 2].min() for m in Ms] for n, Ms in mov.items()}
    suelo = min(b[0] for b in bajo.values())
    for z in bajo.values():
        assert min(z) > suelo - 0.05 and max(z) < suelo + 0.05            # cada palo descansa en una punta, siempre
    giro = [math.degrees(math.acos(np.clip(np.trace(np.linalg.inv(a)[:3, :3] @ b[:3, :3]) / 2 - 0.5, -1, 1)))
            for a, b in zip(mov["palo-largo-1"], mov["palo-largo-2"])]
    assert np.allclose(giro, np.linspace(0, 16, 9), atol=0.01)            # y entre los dos queda el giro del motor


def test_lo_atado_se_guarda_y_vuelve_igual(monkeypatch, tmp_path):
    monkeypatch.setenv("NUDOS_CUADROS", str(tmp_path))
    X = np.random.default_rng(0).normal(size=(5, 3))
    monkeypatch.setattr(tira_del_chicote, "apretado", lambda m: X)
    veces = []

    def uso(X, spec):
        veces.append(1)
        return Usado([X, X + 1], [], None, {"levantar": (0, 1)}, [], {"inclina": 31.1}, movimientos={"balde": np.tile(np.eye(4), (2, 1, 1))})
    monkeypatch.setitem(O.USOS, "tensor", (O.USOS["tensor"][0], uso))
    m = SimpleNamespace(spec=cargar("tensor"))
    assert O.atado(m, solo_guardado=True) is None
    O.atado(m)
    u = O.atado(m, solo_guardado=True)
    assert len(veces) == 1 and np.allclose(u.X[1], X + 1, atol=1e-6) and u.movimientos["balde"].shape == (2, 4, 4) and u.fases == {"levantar": (0, 1)}
    assert json.loads((tmp_path / "tensor" / "otros.json").read_text(encoding="utf-8"))["clave"] == "otro-2"
    assert O.atado(SimpleNamespace(spec=cargar("rizo"))) is None


def test_con_fallas_no_se_guarda(monkeypatch, tmp_path):
    from nudos.video import VideoError
    monkeypatch.setenv("NUDOS_CUADROS", str(tmp_path))
    monkeypatch.setattr(tira_del_chicote, "apretado", lambda m: np.zeros((5, 3)))
    malo = _uso()
    malo.fallas.append("la falla no se ve")
    monkeypatch.setitem(O.USOS, "tensor", (O.USOS["tensor"][0], lambda X, spec: malo))
    with pytest.raises(VideoError, match="no se ve"):
        O.atado(SimpleNamespace(spec=cargar("tensor")))
    assert not (tmp_path / "tensor").exists()


# --------------------------------------------------------------------------
# En el video
# --------------------------------------------------------------------------
LOS_TRES = ["eslinga-de-barril", "fugitivo", "tensor"]
REDONDO = "amarre-redondo"              # su error principal también va animado


def _guardado(monkeypatch, slug, X, fases=None) -> Usado:
    """Lo que `atado` daría para ese nudo, sin el motor: la cuerda X, que sube, y en la eslinga, el balde con ella."""
    sube = np.linspace(0, 6, 240)
    M = np.tile(np.eye(4), (240, 1, 1))
    M[:, 2, 3] = sube
    u = Usado([X + (0, 0, z) for z in sube], [], None, fases or {"todo": (0, 239)}, [], {"termina": "tiempo"},
              movimientos={"balde": M} if slug == "eslinga-de-barril" else {})
    monkeypatch.setattr(O, "atado", lambda modelo, rehacer=False, solo_guardado=False: u if O.clave(modelo.spec) else None)
    return u


def test_solo_esos_tres_nudos_traen_otro_error_sin_el_principal(monkeypatch):
    """El error con imagen de los tres se ve quieto. Los demás siguen como estaban: sin errores animados o con los suyos."""
    from nudos import SPECS, video
    _guardado(monkeypatch, "tensor", np.zeros((4, 3)))
    specs = [cargar(p.stem) for p in sorted(SPECS.glob("*.yaml"))]
    assert [s.slug for s in specs if O.clave(s)] == [REDONDO, *LOS_TRES]
    quietos = [s for s in specs if s.error is not None and s.error.uso == "ninguno"]
    assert [s.slug for s in quietos if video.errores(SimpleNamespace(spec=s)) is not None] == LOS_TRES


def test_lo_animado_va_en_otras_y_las_piezas_del_error_van_vacias(monkeypatch):
    from nudos import montaje, video
    X = np.random.default_rng(1).normal(size=(6, 3))
    for slug in LOS_TRES:
        u, s = _guardado(monkeypatch, slug, X), cargar(slug)
        e, que = video.errores(SimpleNamespace(spec=s)), O.clave(s)
        assert not (e.error or e.terminar or e.mal or e.bien) and list(e.otras) == [que] and len(e.otras[que]) == len(u.X)
        assert (e.movimientos.get(que) or {}) == u.movimientos
        o = s.error.otros[int(que[-1]) - 1]
        assert montaje._modo_de_otro(s, o, e) == ("falla", que) and montaje._modo_de_otro(s, o, None) == ("hueco", None)


def test_el_del_redondo_se_suma_a_su_error_principal(monkeypatch, tmp_path):
    """El principal, desde lo guardado y con su huella; el otro, con la suya y con sus palos."""
    from nudos import cuerpos_video, montaje, video
    s = cargar(REDONDO)
    X, M = np.zeros((4, 3)), np.array([np.eye(4)] * 3)
    mov = O.sobre_la_mesa(s.anfitrion, [_giro(g) for g in (0, 5, 10)])
    u = Usado([X, X + 1, X + 2], [], None, {"quieto": (0, 1), "empujar": (1, 2)}, [], {"gira": 10.0}, movimientos=mov)
    monkeypatch.setattr(O, "atado", lambda modelo, rehacer=False, solo_guardado=False: u)
    monkeypatch.setattr(video, "carpeta_cuadros", lambda slug: tmp_path)
    monkeypatch.setattr(video, "huella_errores", lambda modelo: ("la-del-principal", None))
    np.savez(tmp_path / "errores.npz", error0=X, terminar0=X, mal0=X, bien0=X, **{"mal-mov-palo-2": M})
    (tmp_path / "errores.json").write_text(json.dumps({
        "huella": "la-del-principal", "cuadros": {"error": 1, "terminar": 1, "mal": 1, "bien": 1}, "movimientos": {"mal": ["palo-2"]},
        "utileria": [], "solido": None}), encoding="utf-8")
    e = video.errores(SimpleNamespace(spec=s))
    assert len(e.mal) == len(e.bien) == 1 and list(e.otras) == ["otro-2"] and np.allclose(e.otras["otro-2"][-1], X + 2)
    assert set(e.movimientos) == {"mal", "otro-2"} and e.medidas["otro-2"] == {"gira": 10.0}
    nombres = lambda pieza: [m["cuerpo"] for m in montaje._con_que_se_usa(s, e, pieza)["utileria"]]   # noqa: E731
    assert nombres("mal") == ["palo-1", "palo-2"] and nombres("otro-2") == ["palo-largo-1", "palo-largo-2"]
    # Los palos se ven enteros, de punta a punta.
    region = montaje._region_del_uso(s, e, ("otro-2",))
    assert np.ptp(region[:, 0]) > 2 * O.PALO - s.anfitrion.largo - 1.5
    assert montaje._modo_de_otro(s, s.error.otros[1], e) == ("falla", "otro-2")
    assert montaje._modo_de_otro(s, s.error.otros[0], e)[0] == "quieta"
    assert [m["cuerpo"] for m in cuerpos_video.mallas(s)] == ["palo-1", "palo-2"]


@pytest.mark.parametrize("formato", ["horizontal", "vertical"])
def test_los_palos_largos_se_ven_enteros_y_su_error_principal_no_cambia(monkeypatch, formato):
    """La toma es más de costado que la del error principal, para que se note que giran, y no corta ninguna punta."""
    from nudos import cuerpos_video, guion, lado, video
    from nudos import montaje as MO
    from nudos.animar import poses_atado
    from nudos.construir import construir
    s = cargar(REDONDO)
    modelo = construir(s)
    P = {p.n: p for p in poses_atado(modelo)}
    X = np.asarray(P[max(P)].puntos, float)
    tramos = [video.Tramo(n, "mano", [np.asarray(P[n].puntos, float)] * 40, {"mano": (0, 39)}, [], {}) for n in P if n > 1]
    corre = np.tile(np.eye(4), (120, 1, 1))
    corre[:, 0, 3] = np.linspace(0, 6, 120)
    quieto = np.tile(np.eye(4), (120, 1, 1))

    def principal():
        return video.Errores([X] * 120, None, [X] * 120, [X] * 120, [X] * 120, [], None, {}, {},
                             {"mal": {"palo-2": corre}, "bien": {"palo-2": quieto}})
    con, sin = principal(), principal()
    con.movimientos["otro-2"] = O.sobre_la_mesa(s.anfitrion, [_giro(g) for g in np.r_[np.zeros(18), np.linspace(0, 14, 138)]])
    con.otras["otro-2"] = [X @ T[:3, :3].T + T[:3, 3] for T in con.movimientos["otro-2"]["palo-largo-1"]]
    partes = guion.partes(s)
    a, b = (MO.montar(modelo, tramos, formato, MO.voces_estimadas(partes), partes, errores=e) for e in (con, sin))
    antes = lambda mo: [(p.clave, p.desde, p.hasta) for p in mo.planos if p.capitulo == "errores" and "otro-2" not in p.clave]   # noqa: E731
    assert antes(a) == antes(b) and [k for k, *_ in antes(a)] == ["error", "mal", "correcto", "bien", "otro-1", "otro-1-bien"]
    for clave, desde, hasta in antes(a):
        for x, y in zip(a.cuadros[desde:hasta:5], b.cuadros[desde:hasta:5], strict=True):
            assert np.array_equal(x.X, y.X) and np.array_equal(x.camara["pos"], y.camara["pos"])
    plano, = [p for p in a.planos if p.clave == "otro-2"]
    ancho, alto = 1000.0, 1000.0 / a.cuadros[plano.desde].camara["aspecto"]
    for c in (*a.cuadros[plano.desde:plano.hasta:10], a.cuadros[plano.hasta - 1]):
        assert set(c.cuerpos) == {"palo-largo-1", "palo-largo-2"}
        q = np.vstack([lado.proyectar(c.camara, cuerpos_video.esquinas(s, M, n), (ancho, alto)) for n, M in c.cuerpos.items()])
        assert q.min() > 0 and q[:, 0].max() < ancho and q[:, 1].max() < alto
    mira = lambda c: math.acos((np.subtract(c["pos"], c["target"]) / np.linalg.norm(np.subtract(c["pos"], c["target"])))[2])   # noqa: E731
    mal, = [p for p in a.planos if p.clave == "mal"]
    assert mira(a.cuadros[plano.desde].camara) == pytest.approx(MO.POLAR_TABLA, abs=0.1)
    assert mira(a.cuadros[mal.desde].camara) == pytest.approx(video.POLAR, abs=0.1)


def test_el_tensor_se_ve_desde_poco_antes_de_soltar(monkeypatch):
    """La mano sostiene 3 s, y la voz dice «porque la cuerda se afloja» cuando ya se ve."""
    from nudos import montaje, video
    u = _guardado(monkeypatch, "tensor", np.zeros((4, 3)), {"cargar": (0, 180), "soltar": (180, 239)})
    e = video.errores(SimpleNamespace(spec=cargar("tensor")))
    assert np.allclose(e.otras["otro-2"][0], u.X[180 - video.ANTES_DE_SOLTAR]) and np.allclose(e.otras["otro-2"][-1], u.X[-1])
    assert video.ANTES_DE_SOLTAR / 60 / montaje.VEL_FALLA == pytest.approx(montaje.ANTES_DE_MOVER)


@pytest.mark.parametrize("slug", LOS_TRES)
def test_el_error_principal_sigue_quieto_en_el_video_y_en_el_reel(monkeypatch, slug):
    """Con el otro error animado, los planos y los cuadros del error con imagen son los mismos, el aviso de «Pendiente» se va,
    y el reel, que no dice los otros errores, no cambia en nada."""
    from nudos import guion, video
    from nudos import montaje as MO
    from nudos.animar import poses_atado
    from nudos.construir import construir
    s = cargar(slug)
    modelo = construir(s)
    P = {p.n: p for p in poses_atado(modelo)}
    tramos = [video.Tramo(n, "mano", [np.asarray(P[n].puntos, float)] * 40, {"mano": (0, 39)}, [], {}) for n in P if n > 1]
    _guardado(monkeypatch, slug, np.asarray(P[max(P)].puntos, float))
    err, que = video.errores(modelo), O.clave(s)
    partes, reel = guion.partes(s), guion.reel(s, por_que=True)
    con, sin = (MO.montar(modelo, tramos, "horizontal", MO.voces_estimadas(partes), partes, errores=e) for e in (err, None))
    corto, igual = (MO.montar_reel(modelo, tramos, "vertical", MO.voces_estimadas(reel), errores=e) for e in (err, None))

    def suyos(mo, claves):
        return [(p.clave, p.tipo, p.desde, p.hasta, p.pendiente) for p in mo.planos if p.capitulo == "errores" and p.clave in claves]

    def mismos(a, b, desde, hasta):
        for x, y in zip(a.cuadros[desde:hasta], b.cuadros[desde:hasta], strict=True):
            assert np.array_equal(x.X, y.X) and np.array_equal(x.camara["pos"], y.camara["pos"]) and x.zoom == y.zoom and not x.cuerpos
    planos = suyos(con, ("error", "error-bien"))
    assert planos == suyos(sin, ("error", "error-bien")) and [p[:2] for p in planos] == [("error", "quieto"), ("error-bien", "quieto")]
    mismos(con, sin, planos[0][2], planos[1][3])
    assert suyos(corto, ("error", "error-bien", "correcto")) == suyos(igual, ("error", "error-bien", "correcto")) != []
    assert corto.tarjetas == igual.tarjetas
    mismos(corto, igual, 0, None)
    # Y el otro error, animado, en el lugar de su aviso.
    aviso = MO.PENDIENTE["errores"]
    assert [aviso in [t.get("texto") for t in mo.tarjetas] for mo in (con, sin)] == [False, True]
    plano, = [p for p in con.planos if p.clave == que]
    cuadros = con.cuadros[plano.desde:plano.hasta]
    assert plano.tipo == "anima" and not plano.pendiente and plano.cuerpos == (slug == "eslinga-de-barril")
    assert np.allclose(cuadros[-1].X, err.otras[que][-1]) and not np.allclose(cuadros[0].X, cuadros[-1].X)
    assert all(set(c.cuerpos or {}) == ({"balde"} if plano.cuerpos else set()) for c in cuadros)
