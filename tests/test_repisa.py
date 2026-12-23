"""La repisa de la eslinga de andamio (T21e, nudos/repisa.py): los dos as de guía en una pose fija, la
cuerda de partida, el ancla que carga y la escena. No corre la escena entera (4 min): corre unos
cuadros y arma lo demás con cuadros quietos."""
import copy

import numpy as np
import pytest

from nudos import repisa as R
from nudos.anfitrion import Tablon
from nudos.construir import construir
from nudos.cruces import encontrar_cruces
from nudos.fisica.atar import comprobar
from nudos.libre import TrazadoError
from nudos.spec import cargar
from nudos.utileria import lugar


@pytest.fixture(scope="module")
def eslinga(modelo_eslinga_de_andamio):
    """La eslinga terminada, con la cola del video (25 d más allá de la tabla), y el as de guía, apretado con el motor como
    en la escena (`repisa_colgante`): el de la ficha va más junto (`apretar.AJUSTES_FICHA`)."""
    m = modelo_eslinga_de_andamio
    r = m.pasos[-1]
    X, h = np.asarray(r.puntos, float), float(r.h)
    n = int(round(17.0 / h))
    d = X[-1] - X[-2]
    d[2] = 0.0
    cola = X[-1] + np.outer(np.arange(1, n + 1) * h, d / np.linalg.norm(d))
    X = R._remuestrear(np.vstack([X, cola]), h)
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("NUDOS_MOTOR", "1")
        g = construir(cargar("as-de-guia"))
    A = np.asarray((g.apretado or g.pasos[-1]).puntos, float)
    c = R.cuerpo(A, h)
    an = m.spec.anfitrion
    tab = Tablon(an)
    tab.zc += R.ALTO
    return {"X": X, "h": h, "A": A, "c": c, "tab": tab, "col": R.partida(X, h, c, Tablon(an))}


@pytest.fixture(scope="module")
def cocina():
    """La cocina con la tabla a 60 d del palo, como la pide la repisa."""
    l = copy.deepcopy(lugar("cocina"))
    z = float(l.objeto("palo-repisa").datos["a"][2]) - 60.0
    baja = z - l.objeto("tabla-repisa").datos["centro"][2]
    l.objeto("tabla-repisa").datos["centro"][2] = z
    for nombre, _ in R.COSAS:
        l.objeto(nombre).datos["en"][2] += baja
    return l


def _giros(P) -> np.ndarray:
    t = np.diff(P, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    return np.degrees(np.arccos(np.clip(np.einsum("ij,ij->i", t[1:], t[:-1]), -1, 1)))


def test_el_as_de_guia_va_con_giros_y_conserva_sus_cruces(eslinga):
    """Los dos as de guía son el apretado con un giro (nunca un espejo): en su plano, cada uno con su
    gaza tiene los cruces del apretado, con los mismos encima y debajo."""
    c, h = eslinga["c"], eslinga["h"]
    assert np.linalg.det(R.ABAJO) == pytest.approx(1.0)
    assert np.linalg.det(R.ARRIBA_) == pytest.approx(1.0)
    gaza = R.vuelta_al_palo(c, 3.02)
    P = R._remuestrear(np.vstack([c.baja, gaza[1:-1], c.sube]), h)
    A = R._remuestrear(eslinga["A"], h)

    def cruces(X):
        out = []
        for k in encontrar_cruces(X, h):
            z = [np.interp(s, np.arange(len(X)) * h, X[:, 2]) for s in (k.sa, k.sb)]
            out.append((round(k.seno > 0), z[0] > z[1]))
        return sorted(out)

    assert len(cruces(A)) >= 6
    assert cruces(P) == cruces(A)


def test_la_cuerda_de_partida(eslinga):
    """La partida es una cuerda sin codos ni atravesada, con los lados subidos hasta el as de guía y con
    los nodos del ancla en las dos puntas."""
    col, tab, h = eslinga["col"], eslinga["tab"], eslinga["h"]
    assert comprobar([col.x0], tab) == []
    L = np.linalg.norm(np.diff(col.x0, axis=0), axis=1)
    assert L.min() > 0.97 * h and L.max() < 1.05 * h
    assert _giros(col.x0).max() < 25.0
    n = R.NODOS_ANCLA
    assert list(col.ancla) == [*range(n), *range(len(col.x0) - n, len(col.x0))]
    # El firme entra por delante (−y) y el chicote por detrás, los dos a la altura del as de guía.
    assert col.x0[n - 1, 1] < -2.0 and col.x0[-n, 1] > 2.0
    assert col.x0[n - 1, 2] == pytest.approx(col.en[2], abs=0.5)
    # Alrededor de la tabla da las mismas vueltas que la ficha, que sale acostada sobre la mesa.
    assert abs(R.abraza_tabla(col.x0, tab)) > 0.8


def test_la_parte_fija_se_junta_y_abraza_el_palo(eslinga):
    """La parte fija sigue a la del motor sin saltos ni codos, su gaza de arriba rodea el palo sin
    tocarlo de más y el chicote no llega a él. Si no cabe, lo dice."""
    col, tab, h, c = eslinga["col"], eslinga["tab"], eslinga["h"], eslinga["c"]
    uno, dos = R.parte_fija(c, col.en, tab.zc + 60.0, 2.5)
    P = np.vstack([uno, col.x0, dos])
    L = np.linalg.norm(np.diff(P, axis=0), axis=1)
    assert L.min() > 0.9 * h and L.max() < 1.1 * h
    assert _giros(P).max() < 25.0
    d = np.hypot(uno[:, 1] - col.en[1], uno[:, 2] - (tab.zc + 60.0))
    assert d.min() >= 3.0 and d.min() < 3.1
    gaza = d < 3.2
    a = np.degrees(np.ptp(np.unwrap(np.arctan2(uno[gaza, 2] - tab.zc - 60.0, uno[gaza, 1]))))
    assert a > 150.0                       # por encima del palo, de un lado al otro
    with pytest.raises(TrazadoError, match="no caben"):
        R.parte_fija(c, col.en, tab.zc + 40.0, 2.5)


def test_el_ancla_es_una_energia(eslinga):
    """El gradiente y el Hessiano del ancla son los de su energía, y la fuerza con que la cuerda tira de
    ella es la de sus resortes."""
    from nudos.fisica.asentar import material_de
    from nudos.fisica.varilla import Varilla
    col = eslinga["col"]
    x = col.x0[:12].copy()
    nodos = np.array([0, 1, 2, 11])
    L = np.linalg.norm(np.diff(x, axis=0), axis=1)
    var = Varilla(L, material_de(1.0), curvatura=Varilla.curvatura_de(x))
    base = x[nodos] - [0.0, 0.0, 0.01]
    s = R._ConAncla([var], None, nodos, base, 200.0, 0.1, 2.0, 0.004, 0.7, 3.0, 1 / 120)
    rng = np.random.default_rng(1)
    y = (x + rng.normal(scale=1e-3, size=x.shape)).ravel()
    E, g, H = s.elastica(y, 2)
    v = rng.normal(size=y.shape)
    e = 1e-6
    assert (s.elastica(y + e * v, 0) - s.elastica(y - e * v, 0)) / (2 * e) == pytest.approx(float(g @ v), rel=1e-5)
    gm, gp = s.elastica(y - e * v, 1)[1], s.elastica(y + e * v, 1)[1]
    assert np.allclose((gp - gm) / (2 * e), H @ v, rtol=1e-3, atol=1e-2 * np.abs(H @ v).max())
    r = s.altura(y)
    z = y.reshape(-1, 3)[nodos, 2] - base[:, 2]
    assert s.fuerza(y) == pytest.approx(200.0 * float(np.sum(r - z)))
    # El ancla está en equilibrio: su inercia y su freno, la carga y lo que tira la cuerda.
    assert s.A * (r - s.r0) == pytest.approx(3.0 - s.fuerza(y))


def test_unos_cuadros_cargados(eslinga):
    """Con la carga, el ancla sube despacio, la cuerda la empieza a aguantar y nada se atraviesa; seguir
    desde donde quedó da lo mismo que correrlo de una vez."""
    col, tab = eslinga["col"], eslinga["tab"]
    carga = lambda t: 5.0 * R._rampa(t, 0.0, 0.2)   # noqa: E731
    T, _ = R.cargar(col.x0, col.ancla, carga, 8, tab)
    assert len(T.X) == len(T.r) == len(T.F) == 9
    assert comprobar(T.X, tab, medio=T.medio) == []
    assert 0.0 < T.r[-1] < 1.0 and T.F[-1] > 0.05
    assert np.abs(np.diff(T.r)).max() * 60 < 8.5        # el freno: 8 d/s con el peso de la tabla
    # Los nodos del ancla van con ella.
    d = T.X[-1][col.ancla] - (col.x0[col.ancla] + [0, 0, T.r[-1]])
    assert np.abs(d).max() < 0.05
    uno, e = R.cargar(col.x0, col.ancla, carga, 4, tab)
    dos, _ = R.cargar(uno.X[-1], col.ancla, lambda t: carga(t + 4 / 60), 4, tab, **e)
    assert np.allclose(dos.X[-1], T.X[-1], atol=1e-3)


def test_la_carga_entra_con_cada_cosa():
    """La carga de cada eslinga es la mitad de la tabla y de lo que ya se apoyó, y entra cuando la cosa
    se apoya."""
    fases, n = R.tiempos()
    assert R.carga_en(fases, 0.0) == pytest.approx(R.PESO_TABLA / 2)
    total = R.PESO_TABLA + sum(p for _, p in R.COSAS)
    assert R.carga_en(fases, n / 60) == pytest.approx(total / 2)
    nombres = [nm for nm, _ in R.COSAS]
    assert list(fases) == ["colgada", *nombres, "quieta"]
    for nm in nombres:
        a, b = fases[nm]
        assert b - a == round(R.COSA * 60)                                  # 1,5 s
        assert R.carga_en(fases, b / 60) == pytest.approx(R.carga_en(fases, (a + 1) / 60))
        assert R.carga_en(fases, b / 60 + R.ENTRA) > R.carga_en(fases, b / 60) + 0.5
    for u, v in zip(nombres, nombres[1:]):
        assert fases[v][0] - fases[u][1] == round(R.ENTRE * 60)              # 0,4 s entre una y otra


def _armada(eslinga, cocina):
    """La escena armada con una tirada de prueba: la cuerda quieta, y el ancla que sube un poco con cada
    cosa."""
    fases, n = R.tiempos()
    r = np.array([sum(0.3 * R._rampa(k / 60, fases[nm][1] / 60, R.ENTRA) for nm, _ in R.COSAS) for k in range(n)])
    X = []
    col = eslinga["col"]
    for v in r:
        x = col.x0.copy()
        x[col.ancla, 2] += v
        X.append(x)
    E = R.Tirada(X, list(r), [5.0] * n, {})
    return R.armar(col, eslinga["tab"], R.Tirada([col.x0], [0.0], [5.0], {}), E, [], cocina)


def test_la_escena_armada(eslinga, cocina):
    """La escena: las dos eslingas sin espejos, una media vuelta de la otra; la tabla y las cosas, en su
    lugar al final y sin atravesar nada; y la parte fija quieta en el mundo mientras la tabla baja."""
    M = _armada(eslinga, cocina)
    assert [f for f in M.fallas if "se atraviesan" in f] == []
    n = M.cuadros
    assert len(M.X) == n and [j["nombre"] for j in M.juntas] == ["eslinga-derecha", "eslinga-izquierda"]
    for j in M.juntas:
        assert np.allclose(np.linalg.det(j["matriz"][:, :3, :3]), 1.0)
        assert list(j["atado"]) == list(range(n))
    d = cocina.objeto("tabla-repisa").datos
    cx, medio = d["centro"][0], d["largo"] / 2
    assert M.juntas[0]["matriz"][-1][0, 3] == pytest.approx(cx + medio)
    assert M.juntas[1]["matriz"][-1][0, 3] == pytest.approx(cx - medio)
    # La eslinga derecha, como en la ficha: la punta de la tabla hacia +x y el firme por delante (−y).
    assert np.allclose(M.juntas[0]["matriz"][-1][:3, :3], np.eye(3))
    for nombre, Q in M.movimientos.items():
        assert np.allclose(Q[-1], np.eye(4)), nombre
        assert np.allclose(np.linalg.det(Q[:, :3, :3]), 1.0)
    assert M.movimientos["tabla-repisa"][0][2, 3] == pytest.approx(0.9)      # baja lo que sube el ancla
    # En el mundo, la cuerda de arriba no se mueve.
    J = M.juntas[0]["matriz"]
    punta = np.array([J[k][:3, :3] @ M.X[k][0] + J[k][:3, 3] for k in range(n)])
    assert np.ptp(punta, axis=0).max() < 1e-9
    # Cada cosa empieza fuera del cuadro, muy arriba, y termina apoyada en la tabla.
    for nombre, _ in R.COSAS:
        assert M.movimientos[nombre][0][2, 3] > 100.0


def test_los_choques_se_ven(eslinga, cocina):
    """Si una taza baja derecho, atraviesa el palo, y se dice."""
    M = _armada(eslinga, cocina)
    mov = dict(M.movimientos)
    Q = mov["taza-2"].copy()
    Q[:, 1, 3] = 0.0
    mov["taza-2"] = Q
    assert any("taza-2 y palo-repisa" in f for f in R.choques(mov, cocina, M.X, M.juntas))


def test_la_eslinga_usa_la_escena():
    """La escena de la especificación es la de este módulo, y el video la busca aquí."""
    spec = cargar("eslinga-de-andamio")
    assert spec.video.aplicacion.escena in R.PRACTICAS
