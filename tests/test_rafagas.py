"""El viento en la lona (nudos/rafagas.py), cómo lo pone la mezcla y que en esos planos no suene la cuerda. Las
grabaciones no están en git: aquí van ruidos con su formato (96 kHz, 24 bits). Sin motor, sin la tarjeta y sin
los bancos de la música."""
import hashlib
from functools import lru_cache
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.signal import butter, sosfilt

from nudos import ambiente as AM
from nudos import armado
from nudos import cache
from nudos import foley as FO
from nudos import mezcla as MZ
from nudos import montaje as MO
from nudos import planos as PL
from nudos import rafagas as RF
from nudos import recursos
from nudos import sonoridad as so
from nudos import utileria as U
from nudos import video
from nudos.spec import cargar
from test_ambiente import callar, habla_en, nivel, wav24

SR = RF.SR
A0, DURA = 120, 15.0                     # la fase «viento» empieza en el cuadro 120 de la escena y dura 15 s


def ruido(segundos: float, semilla: int, banda=(200.0, 9000.0)) -> np.ndarray:
    x = np.random.default_rng(semilla).standard_normal((int(segundos * 96000), 2))
    return 0.04 * sosfilt(butter(2, banda, btype="band", fs=96000, output="sos"), x, axis=0)


@pytest.fixture(scope="module")
def ruidos(tmp_path_factory):
    """Los árboles y las dos camisetas (ruido) y el ambiente, con su huella: la carpeta de recursos y el registro.
    Los árboles de prueba son cortos: del pedazo que se usa quedan 20 s."""
    raiz, registro = tmp_path_factory.mktemp("recursos"), {}
    for clave, x in {RF.ARBOLES: ruido(21.0, 1, (300, 7000)), RF.TELAS[0]: ruido(2.3, 2), RF.TELAS[1]: ruido(1.5, 3),
                     AM.CLAVE: ruido(27.5, 4)}.items():
        datos = wav24(x, 96000)
        ruta = raiz / clave
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_bytes(datos)
        registro[clave] = {"url": "https://ejemplo", "licencia": "de prueba", "bytes": len(datos),
                           "sha256": hashlib.sha256(datos).hexdigest()}
    mp = pytest.MonkeyPatch()
    mp.setattr(RF, "DESDE", 1.0)
    mp.setattr(RF, "TRAMO", 20.0)
    for f in (RF._arboles, RF._granos, AM._pedazo):
        f.cache_clear()
    yield raiz, registro
    mp.undo()
    for f in (RF._arboles, RF._granos, AM._pedazo):
        f.cache_clear()


@pytest.fixture(autouse=True)
def grabaciones(ruidos, monkeypatch):
    raiz, registro = ruidos
    monkeypatch.delenv("NUDOS_RAFAGAS", raising=False)
    monkeypatch.delenv("NUDOS_AMBIENTE", raising=False)
    monkeypatch.setenv("NUDOS_RECURSOS", str(raiz))
    monkeypatch.setattr(recursos, "registro", lambda: registro)
    return raiz


@pytest.fixture
def copia(ruidos, tmp_path, monkeypatch):
    """Una copia de las grabaciones para dañarla."""
    import shutil
    raiz = tmp_path / "copia"
    shutil.copytree(ruidos[0], raiz)
    monkeypatch.setenv("NUDOS_RECURSOS", str(raiz))
    return raiz


class Aire:
    """Un viento de prueba: la velocidad, en m/s, según el instante y el lugar."""

    def __init__(self, f):
        self.f = f

    def velocidad(self, X, t):
        return np.column_stack([np.broadcast_to(self.f(X, t), len(X)), np.zeros((len(X), 2))])


@lru_cache(maxsize=1)
def escena(dura: float = DURA) -> dict:
    """Una escena con viento: una lona de 6 × 6, a 2 m de la cámara, que se mueve a lo alto."""
    fin = A0 + int(round(dura * 60))
    t = (np.arange(fin + 1) - A0) / 60
    g = np.linspace(-20, 20, 6)
    x, y = (v.ravel() for v in np.meshgrid(g, g))
    # Empieza de a poco: con un salto, la rapidez del primer cuadro sería la del salto.
    z = 3.0 * np.clip(t / 0.5, 0, 1)[:, None] * np.sin(2 * np.pi * 2.0 * t[:, None] + 0.15 * x)
    pos = np.stack([np.broadcast_to(x, z.shape), np.broadcast_to(y, z.shape), z + 200.0], axis=2)
    i = np.arange(25).reshape(5, 5)
    v = np.arange(36).reshape(6, 6)
    idx = np.concatenate([np.stack([v[:-1, :-1], v[1:, :-1], v[:-1, 1:]], -1).reshape(-1, 3),
                          np.stack([v[1:, :-1], v[1:, 1:], v[:-1, 1:]], -1).reshape(-1, 3)])
    assert i.size == 25
    return {"fases": {"tensar el toldo": [0, A0], "viento": [A0, fin]}, "X": [np.zeros((4, 3))] * (fin + 1),
            "deformables": {"toldo": {"pos": pos, "idx": idx}}, "movimientos": None}


CAM = {"pos": [0.0, -200.0, 200.0], "target": [0.0, 0.0, 200.0], "fov": 34.0, "aspecto": 16 / 9}
PLANOS = (("lona", 3.3), ("nudo-en-el-viento", 5.6), ("lejos", 5.7))


def montaje(ap, fps: int = 30, planos=PLANOS, desde: float = 2.0, camara=CAM):
    """Los planos con viento de una escena, en un video que empieza con `desde` s de otra cosa."""
    quieto = SimpleNamespace(practica=None, camara=CAM, X=np.zeros((4, 3)), fase="", visible=None, zoom=1.0)
    cuadros = [quieto] * int(round(desde * fps))
    ps = [MO.Plano("pasos", "estudio", "pasos", 0, len(cuadros))]
    t = 0.0
    for clave, dura in planos:
        a = len(cuadros)
        n = int(round(dura * fps))
        ks = np.minimum(A0 + np.round((t + np.arange(n) / fps) * 60).astype(int), ap["fases"]["viento"][1])
        cuadros += [SimpleNamespace(practica=int(k), camara=camara, X=np.zeros((4, 3)), fase="", visible=None, zoom=1.0) for k in ks]
        ps.append(MO.Plano("aplicacion", "comedor", "practica", a, a + n, None, real=[(a, a + n)], clave=clave))
        t += dura
    return SimpleNamespace(planos=ps, cuadros=cuadros, fps=fps, h=0.2, practica=ap, capitulos=[], dichos=[],
                           duracion=len(cuadros) / fps, golpe=None, eventos=[])


@pytest.fixture
def viento(monkeypatch):
    """Pone un viento de prueba; por omisión, 6 m/s parejos."""
    def poner(f=lambda X, t: 6.0):
        monkeypatch.setattr(RF, "campo", lambda: Aire(f))
    poner()
    return poner


# --------------------------------------------------------------------------
# Los ratos con viento
# --------------------------------------------------------------------------
def test_los_planos_seguidos_con_viento_son_un_solo_rato(viento):
    tr = RF.tramos(montaje(escena()))
    assert len(tr) == 1
    assert tr[0].desde == pytest.approx(2.0) and tr[0].hasta == pytest.approx(2.0 + 14.6, abs=0.05)
    assert [c for *_, c in tr[0].planos] == ["lona", "nudo-en-el-viento", "lejos"]
    a, b, _ = tr[0].planos[1]
    assert a == pytest.approx(3.3, abs=0.05) and b == pytest.approx(8.9, abs=0.05)
    assert len(tr[0].cuadros) == len(tr[0].camaras) == 438 and tr[0].cuadros[0] == A0


def test_los_que_no_van_seguidos_son_dos_ratos(viento):
    mo = montaje(escena(), planos=(("prueba", 3.0), ("por-que", 2.0), ("lejos", 4.0)))
    # En el reel con «por-que», entre los dos hay otra cosa, y el viento empieza de nuevo.
    medio = mo.planos[2]
    for c in mo.cuadros[medio.desde:medio.hasta]:
        c.practica = 50
    mo.planos[3].desde, desde = mo.planos[3].desde, mo.planos[3].desde
    tr = RF.tramos(mo)
    assert len(tr) == 2 and [x.planos[0][2] for x in tr] == ["prueba", "lejos"]
    assert tr[1].desde == pytest.approx(desde / 30)


def test_un_plano_pendiente_o_sin_viento_no_lleva_nada(viento):
    ap = escena()
    mo = montaje(ap)
    mo.planos[1].pendiente = "Pendiente: el viento"
    assert [c for x in RF.tramos(mo) for *_, c in x.planos] == ["nudo-en-el-viento", "lejos"]
    assert RF.tramos(SimpleNamespace(practica=None, planos=mo.planos)) == []
    assert RF.tramos(SimpleNamespace(planos=mo.planos)) == []
    sin = {k: v for k, v in ap.items() if k != "deformables"}
    assert RF.tramos(montaje(sin | {"fases": ap["fases"]})) == []
    otra = {**ap, "fases": {"ollas": [0, 50]}}
    mo.practica = otra
    assert RF.tramos(mo) == []


def test_sopla_es_dentro_de_la_fase_y_no_en_su_primer_cuadro():
    ap = escena()
    assert not RF.sopla(ap, [0, A0]) and RF.sopla(ap, [A0, A0 + 1]) and RF.sopla(ap, [A0 + 900])
    assert not RF.sopla(ap, [None]) and not RF.sopla(None, [5]) and not RF.sopla({}, [5])


# --------------------------------------------------------------------------
# Lo que dice el motor
# --------------------------------------------------------------------------
def test_la_rapidez_de_la_lona_es_la_de_su_normal():
    ap = escena()
    P, idx = np.asarray(ap["deformables"]["toldo"]["pos"], float), ap["deformables"]["toldo"]["idx"]
    # Un vaivén de 3 d a 2 Hz: su rapidez eficaz es 3·2π·2/√2 d/s, casi toda por la normal.
    v = RF.rapidez(P, idx)
    assert np.median(v[A0 + 60:A0 + 600]) == pytest.approx(3 * 2 * np.pi * 2 / np.sqrt(2), rel=0.12)
    assert v[:A0 - 5].max() < 1.0
    # Se corre en su plano (al lado), no por su normal: no roza.
    Q = P[:1] + np.arange(200)[:, None, None] * np.array([[[0.05, 0.02, 0.0]]])
    assert RF.rapidez(Q, idx).max() < 0.2


def test_el_aire_va_a_la_izquierda_o_a_la_derecha_de_lo_que_se_ve(viento):
    viento(lambda X, t: np.where(X[:, 0] > 0, 12.0, 4.0))
    # De cerca, la lona llena el cuadro.
    tr = RF.tramos(montaje(escena(), camara={**CAM, "pos": [0.0, -55.0, 200.0]}))[0]
    aire, v = RF.senales(tr)
    assert len(aire) == len(v) and abs(len(v) - 14.6 * 60) <= 2
    assert (aire[60:, 1] > aire[60:, 0] + 2).all() and aire[60:, 0].min() >= 4.0 and aire[60:, 1].max() <= 12.0


def test_un_cuadro_quieto_no_roza(viento):
    mo = montaje(escena())
    # La lona se mueve hasta el segundo 4 del plano de lejos, y después se ve un cuadro quieto.
    ult = next(i for i, c in enumerate(mo.cuadros) if c.practica == A0 + 600)
    for c in mo.cuadros[ult:]:
        c.practica = A0 + 600
    tr = RF.tramos(mo)[0]
    _, v = RF.senales(tr)
    assert v[:500].mean() > 10 and v[605:].max() < 1.0


# --------------------------------------------------------------------------
# El sonido
# --------------------------------------------------------------------------
def test_los_arboles_llevan_las_rafagas_del_motor():
    n = 12 * SR
    t = np.arange(n) / SR
    u = np.where((t > 5) & (t < 8), 12.0, 6.0)
    y = RF.arboles(np.column_stack([u, u]))
    sube = nivel(y, 5.5, 7.5) - nivel(y, 1.0, 4.5)
    assert sube == pytest.approx(20 * np.log10(2) * RF.POTENCIA, abs=1.5)
    assert nivel(y, 8.5, 11.5) - nivel(y, 1.0, 4.5) == pytest.approx(0.0, abs=1.5)


def test_si_el_rato_es_mas_largo_que_la_grabacion_se_repite_sin_brincos():
    y = RF.arboles(np.full((44 * SR, 2), 6.0))
    niveles = [nivel(y, a, a + 2.0) for a in range(1, 42, 2)]
    assert max(niveles) - min(niveles) < 1.5


def test_las_rafagas_de_un_lado_suenan_de_ese_lado():
    u = np.full((6 * SR, 2), 6.0)
    u[:, 1] = 9.0
    y = RF.arboles(u)[SR:-SR]
    d = 10 * np.log10((y[:, 1] ** 2).mean() / (y[:, 0] ** 2).mean())
    assert d == pytest.approx(20 * np.log10(1.5) * RF.POTENCIA, abs=1.0)


def test_los_arboles_no_llevan_ni_los_carros_ni_lo_muy_agudo():
    x = RF.arboles(np.full((8 * SR, 2), 6.0))
    f = np.fft.rfftfreq(len(x), 1 / SR)
    S = np.abs(np.fft.rfft(x.mean(axis=1))) ** 2
    en = lambda a, b: S[(f > a) & (f < b)].mean()   # noqa: E731
    assert 10 * np.log10(en(100, 190) / en(600, 2000)) < -25
    assert 10 * np.log10(en(15000, 18000) / en(600, 2000)) < -15


def test_la_lona_suena_segun_lo_que_se_mueve_y_calla_si_esta_quieta():
    n = 8 * SR
    v = np.zeros(8 * 60)
    v[3 * 60:5 * 60] = RF.RAPIDEZ
    y = RF.lona(v, n)
    assert nivel(y, 3.2, 4.8) > nivel(y, 0.2, 2.8) + 30 and nivel(y, 5.5, 7.5) < -60
    # Es un roce: suave, sin golpes ni timbres.
    f = np.fft.rfftfreq(SR, 1 / SR)
    S = np.abs(np.fft.rfft(y[int(3.4 * SR):int(4.4 * SR)].mean(axis=1) * np.hanning(SR))) ** 2
    assert (np.sort(S)[::-1][:5].sum() / S.sum()) < 0.05
    assert RF.lona(np.zeros(60), SR).max() == 0.0


# --------------------------------------------------------------------------
# La capa
# --------------------------------------------------------------------------
def test_va_a_su_nivel_donde_no_habla_la_voz_y_solo_en_su_rato(viento):
    mo = montaje(escena())
    n = int(20 * SR)
    y = RF.pista(n, RF.tramos(mo), np.zeros(n))
    assert y.shape == (n, 2)
    assert nivel(y, 3.5, 16.0) == pytest.approx(RF.NIVEL, abs=0.7)
    assert so.pico_real(y, SR) <= RF.PICO + 1.5
    assert not y[:int(2.0 * SR)].any() and not y[int(16.7 * SR):].any()
    # Entra con el corte y sale al final, sin golpe.
    fin = int(round(16.6 * SR))
    assert np.abs(y[int(2.0 * SR):int(2.0 * SR) + 200]).max() < 0.03 * np.abs(y).max()
    assert np.abs(y[fin - 200:fin]).max() < 0.03 * np.abs(y).max()
    rms = lambda a, b: 20 * np.log10(np.sqrt((y[int(a * SR):int(b * SR)] ** 2).mean()))   # noqa: E731
    assert rms(16.45, 16.55) < rms(14.0, 15.5) - 10 and rms(15.95, 16.1) > rms(14.0, 15.5) - 6


def test_baja_mientras_habla_la_voz(viento):
    mo = montaje(escena())
    n = int(20 * SR)
    y = RF.pista(n, RF.tramos(mo), habla_en(n, (8.0, 11.0)))
    sin = RF.pista(n, RF.tramos(mo), np.zeros(n))
    assert nivel(y, 8.5, 10.5) - nivel(sin, 8.5, 10.5) == pytest.approx(
        nivel(y, 4.0, 7.0) - nivel(sin, 4.0, 7.0) - AM.BAJA, abs=0.8)
    # El nivel se mide donde no habla la voz.
    t = np.arange(n) / SR
    calla = ((t > 3.3) & (t < 7.8) | (t > 11.6) & (t < 15.8))
    assert so.lufs(y[calla], SR) == pytest.approx(RF.NIVEL, abs=0.8)


def test_aunque_la_voz_hable_todo_el_rato_va_a_su_nivel(viento):
    mo = montaje(escena())
    n = int(20 * SR)
    y = RF.pista(n, RF.tramos(mo), habla_en(n, (1.0, 19.0)))
    assert nivel(y, 4.0, 15.0) == pytest.approx(RF.NIVEL - AM.BAJA, abs=0.8)


def test_el_plano_del_nudo_y_el_de_lejos_bajan(viento):
    planos = [(0.0, 3.0, "lona"), (3.0, 6.0, "nudo-en-el-viento"), (6.0, 9.0, "lejos")]
    n = 9 * SR
    for cuanto in (0, 1):
        g = RF.por_plano(n, planos, cuanto)[:, 0]
        en = lambda s: 20 * np.log10(g[int(s * SR)])   # noqa: E731
        assert [en(1.5), en(4.5), en(7.5)] == pytest.approx([x[cuanto] for x in (RF.PLANO["lona"], RF.PLANO["nudo-en-el-viento"], RF.PLANO["lejos"])], abs=0.05)
        # En el corte pasa de uno al otro sin brinco, en unos 0,12 s.
        assert np.abs(np.diff(g)).max() < 1e-4
        assert abs(en(3.0) - sum(x[cuanto] for x in (RF.PLANO["lona"], RF.PLANO["nudo-en-el-viento"])) / 2) < 0.7
    # El plano que no está en la lista va entero, y el de la prueba del reel es el del nudo.
    assert RF.por_plano(SR, [(0.0, 1.0, "otro")], 1).min() == pytest.approx(1.0)
    assert RF.PLANO["prueba"] == RF.PLANO["nudo-en-el-viento"]


def test_es_la_misma_dos_veces_y_no_depende_de_los_cuadros_por_segundo(viento):
    ap = escena()
    n = int(20 * SR)
    uno = RF.pista(n, RF.tramos(montaje(ap)), np.zeros(n))
    assert np.array_equal(uno, RF.pista(n, RF.tramos(montaje(ap)), np.zeros(n)))
    # El video de 30 y el de 60 cuadros por segundo suenan lo mismo (la lona, por cuadro del motor).
    sesenta = RF.pista(n, RF.tramos(montaje(ap, fps=60)), np.zeros(n))
    assert nivel(sesenta, 4.0, 15.0) == pytest.approx(nivel(uno, 4.0, 15.0), abs=0.2)


def test_lo_que_no_es_viento_no_lleva_capa(viento):
    assert RF.pista(SR, [], np.zeros(SR)) is None


# --------------------------------------------------------------------------
# En la mezcla
# --------------------------------------------------------------------------
def mezcla(**k):
    n = 20 * SR
    t = np.arange(n) / SR
    mus = SimpleNamespace(mezcla=np.column_stack([0.1 * np.sin(2 * np.pi * f * t) for f in (440, 550)]))
    return MZ.pista(20.0, musica=mus, aviso=k.pop("aviso", callar), **k)


def test_la_mezcla_la_lleva_a_su_nivel_en_el_master(viento):
    tr = RF.tramos(montaje(escena()))
    sin, con = mezcla(), mezcla(viento=tr)
    assert sin.viento == "" and "viento" not in sin.buses
    assert con.viento == "puesto" and con.ambiente == ""
    w = con.buses["viento"].astype(float) * 10 ** (con.ganancia / 20)
    assert nivel(w, 4.0, 15.0) == pytest.approx(RF.NIVEL, abs=0.6)
    assert abs(con.lufs - MZ.OBJETIVO) < 0.2 and con.pico <= MZ.TECHO + 0.05
    # Se oye en la pista, y no solo en su bus: lo que cambia con ella es ella.
    d = con.audio[4 * SR:15 * SR].astype(float) - sin.audio[4 * SR:15 * SR]
    assert so.lufs(d, SR) == pytest.approx(RF.NIVEL, abs=1.5)
    assert np.abs(con.audio[:SR] - sin.audio[:SR]).max() < 0.02


def test_va_junto_con_el_ambiente_y_cada_uno_a_su_nivel(viento):
    tr = RF.tramos(montaje(escena()))
    p, solo = mezcla(viento=tr, ambiente=[(2.0, 16.6)]), mezcla(ambiente=[(2.0, 16.6)])
    assert (p.ambiente, p.viento) == ("puesto", "puesto")
    g = 10 ** (p.ganancia / 20)
    assert nivel(p.buses["viento"].astype(float) * g, 4.0, 15.0) == pytest.approx(RF.NIVEL, abs=0.7)
    # El ambiente no cambia por el viento.
    assert np.allclose(p.buses["ambiente"], solo.buses["ambiente"])
    assert nivel(p.buses["ambiente"].astype(float) * g, 4.0, 15.0) == pytest.approx(AM.NIVEL, abs=1.0)


def test_sin_un_archivo_el_video_se_arma_sin_la_capa_y_lo_dice(copia, viento):
    (copia / RF.TELAS[1]).unlink()
    dicho = []
    tr = RF.tramos(montaje(escena()))
    p = mezcla(viento=tr, aviso=lambda *a: dicho.append(" ".join(map(str, a))))
    assert p.viento.startswith("falta") and "viento" not in p.buses
    assert any("sin el viento en la lona" in d for d in dicho)
    assert np.array_equal(p.audio, mezcla().audio)


def test_un_archivo_que_no_es_el_del_registro_no_se_usa(copia, viento):
    r = copia / RF.ARBOLES
    r.write_bytes(r.read_bytes()[:-3000])
    assert mezcla(viento=RF.tramos(montaje(escena()))).viento.startswith("falta")


def test_se_apaga_y_el_ambiente_no(monkeypatch, viento):
    monkeypatch.setenv("NUDOS_RAFAGAS", "no")
    tr = RF.tramos(montaje(escena()))
    p = mezcla(viento=tr)
    assert p.viento == "apagado" and np.array_equal(p.audio, mezcla().audio)
    assert mezcla(viento=tr, ambiente=[(2.0, 16.6)]).ambiente == "puesto"


# --------------------------------------------------------------------------
# La cuerda, en el viento, no suena
# --------------------------------------------------------------------------
def _pista(monkeypatch, mo, tipos=("roce", "crujido", "tac")):
    """Lo que `armado.pista` le da a la mezcla: los sonidos y los demás argumentos. El motor da uno de cada tipo en cada
    plano en que suena, con los cuadros que le tocan."""
    visto, llamadas = {}, []

    def motor(cuadros, *a, **k):
        llamadas.append(len(cuadros))
        return [FO.Sonido(0.1 * i, np.full(100, 0.1 * (i + 1)), 0.0, 0.1, "foley", t) for i, t in enumerate(tipos)]

    monkeypatch.setattr(MZ, "pista", lambda dur, **k: visto.update(k))
    monkeypatch.setattr(FO, "de_la_camara", lambda *a, **k: [FO.Sonido(0.0, np.zeros(10), 0.0, 0.1, "efectos", "soplido")])
    monkeypatch.setattr(FO, "del_motor", motor)
    monkeypatch.setattr(U, "lugar", lambda c: SimpleNamespace(objetos=[]))
    armado.pista(SimpleNamespace(spec=SimpleNamespace(slug="as-de-guia")), mo, [])
    return visto, llamadas


def test_en_los_planos_con_viento_no_suena_la_cuerda(viento, monkeypatch):
    visto, llamadas = _pista(monkeypatch, montaje(escena()))
    assert len(llamadas) == 4                                        # el paso a paso (pasos) y los tres con viento
    # Lo del paso a paso suena entero; en los tres planos con viento, ni el roce ni el crujido.
    assert [s.tipo for s in visto["sonidos"] if s.bus == "foley"] == ["roce", "crujido", "tac", "tac", "tac", "tac"]
    assert [s.tipo for s in visto["sonidos"] if s.bus == "efectos"] == ["soplido"] * 4      # los soplidos de la cámara siguen
    assert [round(s.t, 2) for s in visto["sonidos"] if s.tipo == "tac"][1:] == pytest.approx([2.0 + 0.2, 5.3 + 0.2, 10.9 + 0.2], abs=0.05)


def test_lo_demas_de_en_la_practica_suena_como_antes(viento, monkeypatch):
    """Los planos que no son los del viento: los mismos sonidos, en el mismo orden y con el mismo tiempo."""
    ap = escena()
    # Antes del viento, la cumbrera que se tensa a velocidad real (0 a A0), en el mismo capítulo.
    mo = montaje(ap, desde=2.0)
    n = 60
    cs = [SimpleNamespace(practica=int(k), camara=CAM, X=np.zeros((4, 3)), fase="", visible=None, zoom=1.0)
          for k in np.linspace(0, A0, n)]
    a = len(mo.cuadros)
    mo.cuadros += cs
    mo.planos.append(MO.Plano("aplicacion", "comedor", "practica", a, a + n, None, real=[(a, a + n)], clave="tensar"))
    visto, _ = _pista(monkeypatch, mo)
    ult = [s for s in visto["sonidos"] if s.t >= a / 30 - 0.01]
    assert [(s.tipo, round(s.t - a / 30, 3)) for s in ult] == [("soplido", 0.0), ("roce", 0.0), ("crujido", 0.1), ("tac", 0.2)]


def test_un_plano_con_un_tramo_que_no_es_viento_conserva_los_suyos(viento, monkeypatch):
    """El del reel: el tramo que no es del viento (`Horario.real`) es otro, y ahí la cuerda sigue sonando."""
    mo = montaje(escena(), planos=(("prueba", 3.0),))
    p = mo.planos[1]
    q = (p.desde + p.hasta) // 2
    for c in mo.cuadros[p.desde:q]:
        c.practica = 60
    p.real = [(p.desde, q), (q, p.hasta)]
    visto, _ = _pista(monkeypatch, mo)
    de = [s.tipo for s in visto["sonidos"] if s.t >= p.desde / 30 - 0.01 and s.bus == "foley"]
    assert de == ["roce", "crujido", "tac", "tac"]


def test_la_pista_del_video_le_da_los_ratos_a_la_mezcla(viento, monkeypatch):
    visto, _ = _pista(monkeypatch, montaje(escena()))
    assert [(round(x.desde, 2), round(x.hasta, 2)) for x in visto["viento"]] == [(2.0, 16.6)]


def test_una_escena_sin_viento_no_cambia_nada(viento, monkeypatch):
    mo = montaje(escena())
    mo.practica = {**escena(), "fases": {"cargar": [0, 1020]}}
    visto, _ = _pista(monkeypatch, mo)
    assert visto["viento"] == []
    assert [s.tipo for s in visto["sonidos"] if s.bus == "foley"] == ["roce", "crujido", "tac"] * 4


# --------------------------------------------------------------------------
# Las claves de los planos, el registro y las huellas
# --------------------------------------------------------------------------
def test_el_plano_lleva_su_clave_y_los_niveles_son_de_planos_que_existen():
    assert MO.Plano("a", "b", "practica", 0, 1).clave == ""
    claves = {p.clave for ps in (*PL.PLANOS.values(), *(x for r in PL.REEL.values() for x in r)) for p in ps}
    assert set(RF.PLANO) <= claves
    # Los tres del video y los del reel que sopla están en la lista.
    sopla = {p.clave for p in PL.PLANOS["toldo"] for m in p.motor if m.de == "viento"}
    assert sopla == {"lona"} and {"nudo-en-el-viento", "lejos"} <= set(RF.PLANO)


@pytest.mark.parametrize("formato, esperado", [("previa", ["lona", "nudo-en-el-viento", "lejos"])])
def test_el_montaje_da_la_clave_de_cada_plano_de_en_la_practica(formato, esperado):
    """El plano del video lleva la clave de su plano de nudos/planos.py: de ahí salen los niveles."""
    from nudos import guion as G
    spec = cargar("as-de-guia")
    ap = {"fases": {"rodear el tronco": [90, 573], "paso 2": [573, 815], "paso 7": [1871, 2046], "peinar": [2046, 2184],
                    "tensar la cumbrera": [2184, 2428], "colocar el toldo": [2638, 3268], "tensar el toldo": [3268, 3508],
                    "viento": [3508, 4408]}, "X": [np.zeros((4, 3))] * 4409}
    hp = PL.horario("toldo", ap, PL.ideas_de(MO.voces_estimadas(G.partes(spec))), 10.0)
    planos = [MO.Plano("aplicacion", "comedor", "practica", int(round(e.desde * 30)), int(round(e.hasta * 30)), e.pendiente,
                       clave=e.clave) for e in hp.planos]
    assert [p.clave for p in planos if p.clave in RF.PLANO] == esperado


def test_el_registro_de_verdad_las_tiene_con_su_licencia():
    """Las entradas de config/recursos.yaml, y que los archivos no puedan entrar a git."""
    import subprocess

    import yaml
    d = yaml.safe_load(recursos.REGISTRO.read_text(encoding="utf-8"))
    for clave in (RF.ARBOLES, *RF.TELAS):
        e = d[clave]
        assert len(e["sha256"]) == 64 and e["bytes"] > 500000 and "Sonniss" in e["licencia"] and "no se redistribuye" in e["licencia"]
        r = subprocess.run(["git", "check-ignore", "-q", f"recursos/{clave}"], cwd=recursos.RAIZ)
        assert r.returncode == 0


def test_cambiar_el_viento_no_vuelve_a_dibujar_ni_a_atar_nada():
    for lista in (video.CODIGO_RENDER, video.CODIGO_PRACTICA, video.CODIGO_TOLDO, video.CODIGO_FALLAS, armado.CODIGO_PRACTICA):
        assert not any(n in r for r in lista for n in ("rafagas", "mezcla", "ambiente", "armado", "montaje"))
    for modulo in ("nudos.animar", "nudos.construir"):
        assert not any(str(m).endswith(("rafagas", "rafagas.py")) for m in cache.cierre(modulo))
