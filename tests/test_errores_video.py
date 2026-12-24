"""Los errores con cuerpos en el video (T22b): la tabla de la eslinga y el palo del amarre, el error de una
plantilla y los otros errores. Con cuadros y voces de mentira: sin motor, sin Blender y sin construir nudos."""
import ast
import json
import math
from dataclasses import dataclass, field, replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from nudos import armado as AR
from nudos import cuerpos_video as CV
from nudos import fallas as F
from nudos import montaje as MO
from nudos import video as V
from nudos.spec import cargar

FPS = 60
ESLINGA, AMARRE = "eslinga-de-andamio", "amarre-cuadrado"


def _giro(eje, grados, c=(0.0, 0.0, 0.0)) -> np.ndarray:
    u, a = np.asarray(eje, float), math.radians(grados)
    W = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]])
    M = np.eye(4)
    M[:3, :3] = np.eye(3) + math.sin(a) * W + (1 - math.cos(a)) * W @ W
    M[:3, 3] = np.asarray(c, float) - M[:3, :3] @ np.asarray(c, float)
    return M


# --------------------------------------------------------------------------
# Las mallas de los cuerpos
# --------------------------------------------------------------------------
def _arreglos(m):
    return (np.asarray(m["pos"]).reshape(-1, 3), np.asarray(m["nor"]).reshape(-1, 3), np.asarray(m["idx"]).reshape(-1, 3))


@pytest.mark.parametrize("slug,nombres", [(AMARRE, ["palo-abajo", "palo-arriba"]), (ESLINGA, ["tablon", "tablon"])])
def test_las_mallas_son_las_del_anfitrion_y_miran_hacia_afuera(slug, nombres):
    ms = CV.mallas(cargar(slug))
    assert [m["cuerpo"] for m in ms] == [m["nombre"] for m in ms] == nombres
    for m in ms:
        P, N, T = _arreglos(m)
        assert np.allclose(np.linalg.norm(N, axis=1), 1.0)
        cara = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        # Cada triángulo da vuelta como su normal (si no, EEVEE lo dibuja por el otro lado).
        assert (np.einsum("ij,ij->i", cara, N[T].mean(axis=1)) > 0).all(), m["nombre"]
        # Y la malla entera está alrededor de lo que encierra: las normales salen de su centro.
        c = (P.max(axis=0) + P.min(axis=0)) / 2
        assert (np.einsum("ij,ij->i", P[T].mean(axis=1) - c, cara) > 0).all()
        assert {"rol", "color", "rugosidad", "metal"} <= set(m) and m["rol"] in ("madera", "testa")


def test_el_balde_que_se_mueve_es_el_de_la_ficha():
    """El de la eslinga de barril (nudos/otros_en_uso.py): el perfil y los colores con que lo dibuja render/escena.js, para que
    no cambie al cortar a su plano. Se comparó con el que exporta la escena: los mismos vértices y las mismas normales."""
    from nudos import RAIZ
    from nudos.anfitrion import solido
    spec = cargar("eslinga-de-barril")
    ms, d = CV.mallas(spec), solido(spec.anfitrion).datos()
    escena = (RAIZ / "render" / "escena.js").read_text(encoding="utf-8")
    assert [(m["cuerpo"], m["rol"]) for m in ms] == [("balde", "plastico")] * 2
    assert f"[[cuerpo, 0x{ms[0]['color'][1:]}], [tapa, 0x{ms[1]['color'][1:]}]]" in escena
    del_corte = 0
    for m, (z0, z1) in zip(ms, ((d["base"], d["tapa"]), (d["tapa"], d["base"] + d["alto"]))):
        P, N, T = _arreglos(m)
        assert (P[:, 2].min(), P[:, 2].max()) == pytest.approx((z0, z1), abs=0.02)
        Q = np.column_stack([np.hypot(P[:, 0], P[:, 1]), P[:, 2]])
        del_corte += sum(np.linalg.norm(Q[:, None] - np.array(d["perfil"])[None], axis=2).min(axis=1) > 1e-6)
        assert np.allclose(np.linalg.norm(N, axis=1), 1.0)
        cara = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        assert (np.einsum("ij,ij->i", cara, N[T].mean(axis=1)) > 0).all()        # miran hacia afuera, y ninguna sin área
    assert del_corte == 2 * 96          # los puntos del perfil, y el anillo donde se cortan el cuerpo y la tapa
    # Se encuadra entero, también donde un palo se encuadra en parte.
    M = _giro((0, 1, 0), 30, (0, 0, 6))
    assert np.allclose(CV.esquinas(spec, M, "balde", None, CV.PARTE_PALO), CV.esquinas(spec, M, "balde"))
    assert np.ptp(CV.esquinas(spec, None, "balde"), axis=0) == pytest.approx([2 * d["radio"]] * 2 + [d["alto"]])


def _mallas_de_antes(m: dict) -> set:
    """Los triángulos de un cuerpo como se armaban antes: los dos de cada gajo de su faja, desde el mismo
    vértice, y las tapas. Cada uno empieza por su vértice menor, sin cambiar hacia dónde mira."""
    n = len(m["pos"]) // 3
    if m["rol"] == "testa":
        return None
    lados = n // 2 if n % 4 == 0 else (n - 2) // 4
    F = []
    for i in range(lados):
        j = (i + 1) % lados
        F += [(i, j, lados + j), (i, lados + j, lados + i)]
        if n % 4:
            F += [(2 * lados + j, 2 * lados + i, 4 * lados), (3 * lados + i, 3 * lados + j, 4 * lados + 1)]
    return {_desde_el_menor(t) for t in F}


def _desde_el_menor(t) -> tuple:
    k = int(np.argmin(t))
    return tuple(int(v) for v in (*t[k:], *t[:k]))


@pytest.mark.parametrize("slug", [ESLINGA, AMARRE])
def test_la_forma_de_los_cuerpos_es_la_misma_de_antes(slug):
    """Cambió solo por qué vértice empieza cada triángulo: los vértices, las normales y las caras, no."""
    for m in CV.mallas(cargar(slug)):
        antes = _mallas_de_antes(m)
        if antes is None:
            continue
        caras = [tuple(t) for t in np.reshape(m["idx"], (-1, 3))]
        assert {_desde_el_menor(t) for t in caras} == antes and len(caras) == len(antes)
        # Y cada cara mira hacia donde sus normales.
        P, N = np.reshape(m["pos"], (-1, 3)), np.reshape(m["nor"], (-1, 3))
        a, b, c = (P[[t[k] for t in caras]] for k in range(3))
        n = np.cross(b - a, c - a)
        assert (np.einsum("ij,ij->i", n, N[[t[0] for t in caras]] + N[[t[1] for t in caras]]) > 0).all()


@pytest.mark.parametrize("slug,limite", [(ESLINGA, 600_000), (AMARRE, 600_000)])
def test_los_puntos_de_un_cuerpo_alcanzan_y_no_sobran(slug, limite):
    """Los de la tabla de 1 m eran 41 millones: 92 s por cuadro. Siguen cubriendo la superficie cada PASO."""
    from scipy.spatial import cKDTree

    from nudos.blender import PASO_ANFITRION, SOLIDOS, _muestras_solidos
    ms = [m for m in CV.mallas(cargar(slug)) if m["rol"] in SOLIDOS]
    r = np.random.default_rng(4)
    for m, (P, N) in zip(ms, _muestras_solidos(ms), strict=True):
        assert len(P) < limite and np.allclose(np.linalg.norm(N, axis=1), 1.0)
        V, F = np.reshape(m["pos"], (-1, 3)), np.reshape(m["idx"], (-1, 3))
        # Puntos al azar de la superficie, en sus caras: cada uno tiene una muestra al lado.
        area = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1)
        k = r.choice(len(F), 4000, p=area / area.sum())
        u, v = r.random(4000), r.random(4000)
        u, v = np.where(u + v > 1, 1 - u, u), np.where(u + v > 1, 1 - v, v)
        Q = V[F[k, 0]] + u[:, None] * (V[F[k, 1]] - V[F[k, 0]]) + v[:, None] * (V[F[k, 2]] - V[F[k, 0]])
        assert cKDTree(P).query(Q)[0].max() < PASO_ANFITRION


def test_los_palos_y_la_tabla_miden_lo_que_mide_la_falla():
    cruz, abajo_arriba = F.cuerpos_de(cargar(AMARRE)), CV.mallas(cargar(AMARRE))
    for c, m in zip(cruz, abajo_arriba):
        P, _, _ = _arreglos(m)
        eje = np.asarray(c["b"], float) - c["a"]
        assert np.allclose((P.max(axis=0) - P.min(axis=0)).max(), np.linalg.norm(eje))
        assert np.allclose((P.max(axis=0) + P.min(axis=0)) / 2, (np.asarray(c["a"], float) + c["b"]) / 2, atol=1e-9)
    (c,), (costado, testas) = F.cuerpos_de(cargar(ESLINGA)), CV.mallas(cargar(ESLINGA))
    P, _, _ = _arreglos(costado)
    assert np.allclose(P.min(axis=0), np.subtract(c["centro"], c["medio"])) and P[:, 0].max() == pytest.approx(0.0)
    assert np.allclose(P.max(axis=0), np.add(c["centro"], c["medio"])) and P[:, 0].min() == pytest.approx(-F.LARGO_TABLA)
    # Las testas, más oscuras, en las dos puntas. Y los cantos, redondos como los de la ficha.
    Pt, Nt, _ = _arreglos(testas)
    assert testas["rol"] == "testa" and set(np.round(Pt[:, 0], 6)) == {0.0, -F.LARGO_TABLA}
    assert (np.sign(Nt[:, 0]) == np.where(Pt[:, 0] < -1, -1, 1)).all()
    from nudos.anfitrion import CANTO, Tablon
    tab = Tablon(cargar(ESLINGA).anfitrion)
    fuera = np.hypot(np.maximum(np.abs(P[:, 1]) - tab.ay, 0), np.maximum(np.abs(P[:, 2] - tab.zc) - tab.az, 0))
    assert np.allclose(fuera, CANTO)


def test_entre_dos_cuadros_del_motor_el_cuerpo_va_en_linea_recta():
    M = np.array([_giro((0, 0, 1), 0.0), _giro((0, 0, 1), 0.5), _giro((0, 0, 1), 1.0)])
    a, b = CV.matrices({"palo-arriba": M}, 0.5)["palo-arriba"], CV.matrices({"palo-arriba": M}, 1.5)["palo-arriba"]
    assert np.allclose(a, _giro((0, 0, 1), 0.25), atol=1e-4) and np.allclose(b, _giro((0, 0, 1), 0.75), atol=1e-4)
    # Antes y después, quieto; y sin movimientos, nada.
    assert np.allclose(CV.matrices({"p": M}, -3.0)["p"], M[0]) and np.allclose(CV.matrices({"p": M}, 99.0)["p"], M[-1])
    assert CV.matrices({"p": M[:1]}, 5.0)["p"].shape == (4, 4)
    assert CV.matrices(None, 1.0) is None and CV.matrices({}, 1.0) is None


def test_la_cuerda_se_aplasta_contra_el_cuerpo_donde_esta_en_el_cuadro(tmp_path):
    ms = CV.mallas(cargar(AMARRE))
    M = _giro((0, 0, 1), 20.0)
    from nudos.blender import _muestras_solidos
    quietos = _muestras_solidos(ms)
    nombres = [m["cuerpo"] for m in ms]
    movidos = CV.solidos_movidos(quietos, nombres, {"palo-arriba": M})
    assert movidos[0][0] is quietos[0][0]                         # el de abajo, quieto
    assert np.allclose(movidos[1][0], quietos[1][0] @ M[:3, :3].T) and np.allclose(movidos[1][1], quietos[1][1] @ M[:3, :3].T)
    assert CV.solidos_movidos(quietos, nombres, None) is quietos
    # Quien prepara las mallas sabe de qué cuerpo es cada sólido, en el mismo orden.
    esc = tmp_path / "escena.json"
    esc.write_text(json.dumps({"mallas": [{**ms[0], "rol": "otra"}, *ms]}), encoding="utf-8")
    antes = V._MALLAS, V._SOLIDOS, V._CUERPOS
    try:
        V._iniciar_mallas(str(esc), True)
        assert V._CUERPOS == nombres and len(V._SOLIDOS) == 2
    finally:
        V._MALLAS, V._SOLIDOS, V._CUERPOS = antes


def test_lo_que_ocupa_un_cuerpo():
    spec = cargar(ESLINGA)
    P = CV.esquinas(spec)
    assert len(P) == 8 and P[:, 0].min() == pytest.approx(-125.0) and P[:, 0].max() == pytest.approx(0.0)
    cerca = CV.esquinas(spec, cerca=CV.CERCA_PUNTA)
    assert cerca[:, 0].min() == pytest.approx(-CV.CERCA_PUNTA) and cerca[:, 0].max() == pytest.approx(0.0)
    # Levantada 28° desde su otra punta, la de la eslinga sube unos 59 d.
    sube = CV.esquinas(spec, _giro((0, 1, 0), -28.0, (-125.0, 0.0, 0.0)))
    assert sube[:, 2].max() == pytest.approx(125.0 * math.sin(math.radians(28)) + 5.0, abs=2.0)
    medio, entero = (CV.esquinas(cargar(AMARRE), None, "palo-arriba", None, p) for p in (0.5, 1.0))
    assert np.allclose(np.ptp(medio[:, 0]), np.ptp(entero[:, 0]) / 2) and np.allclose(medio[:, 1:], entero[:, 1:])
    a = CV.esquinas(cargar(AMARRE), _giro((0, 0, 1), 18.0), "palo-arriba")
    assert np.ptp(a[:, 1]) > 10.0 and np.ptp(CV.esquinas(cargar(AMARRE), None, "palo-arriba")[:, 1]) < 6.0


def test_en_el_marco_del_cuerpo_la_cuerda_que_va_con_el_no_se_desliza():
    X = np.random.default_rng(1).normal(size=(20, 3)) * 5
    cam = {"pos": np.array([10.0, -40.0, 30.0]), "target": np.zeros(3), "fov": 30.0}
    for g in (0.0, 40.0, 160.0):
        M = _giro((1, 0, 0), g, (0, 0, 2.5))
        Y, c = CV.en_su_marco(X @ M[:3, :3].T + M[:3, 3], cam, {"tablon": M})
        assert np.allclose(Y, X)
        # Se ve igual que sin cambiar de marco: las distancias a la cámara son las mismas.
        assert np.allclose(np.linalg.norm(Y - c["pos"], axis=1), np.linalg.norm(X @ M[:3, :3].T + M[:3, 3] - cam["pos"], axis=1))


# --------------------------------------------------------------------------
# El horario del error
# --------------------------------------------------------------------------
@dataclass
class _Tramo:
    n: int
    modo: str
    X: list
    visible: list | None = None


def _cuerda(n: int = 30, z: float = 0.0):
    return np.column_stack([np.linspace(-8, 8, n), np.zeros(n), np.full(n, z)])


def _lista(segundos: float, z: float = 0.0) -> list:
    return [_cuerda(z=z) for _ in range(int(round(segundos * FPS)) + 1)]


@dataclass
class _Err:
    error: list
    terminar: list
    mal: list
    bien: list
    resaltado: tuple | None = (0.0, 1.0)
    utileria: list = field(default_factory=list)
    solido: object = None
    visible: dict = field(default_factory=dict)
    movimientos: dict = field(default_factory=dict)
    otras: dict = field(default_factory=dict)


def _eslinga(error=8.3, terminar=5.5, mal=5.0, bien=4.5, sola=8.0) -> _Err:
    e = _Err(_lista(error, 1.0), _lista(terminar, 2.0), _lista(mal, 3.0), _lista(bien, 4.0), otras={"sola": _lista(sola, 5.0)})
    vol = lambda X, g: np.array([_giro((1, 0, 0), g * k / len(X), (0, 0, 2.5)) for k in range(len(X))])   # noqa: E731
    sube = lambda X, g: np.array([_giro((0, 1, 0), -g * k / len(X), (-125, 0, 0)) for k in range(len(X))])   # noqa: E731
    e.movimientos = {"mal": {"tablon": vol(e.mal, 160.0)}, "bien": {"tablon": sube(e.bien, 4.0)},
                     "sola": {"tablon": sube(e.otras["sola"], 28.0)}}
    return e


def _amarre(error=20.0, terminar=10.0, uso=2.6) -> _Err:
    e = _Err(_lista(error, 1.0), _lista(terminar, 2.0), _lista(uso, 3.0), _lista(uso, 4.0))
    gira = lambda X, g: np.array([_giro((0, 0, 1), g * k / len(X)) for k in range(len(X))])   # noqa: E731
    e.movimientos = {"mal": {"palo-arriba": gira(e.mal, 18.0)}, "bien": {"palo-arriba": gira(e.bien, 1.0)}}
    e.visible = {"error": np.linspace(1.0, 3.0, len(e.error)).tolist(), "terminar": np.linspace(3.0, 5.0, len(e.terminar)).tolist()}
    return e


def _tramos(spec, seg=5.0, visible=False) -> list:
    out = [_Tramo(p.n, "mano", _lista(seg, 10.0 + p.n)) for p in spec.pasos if p.n > 1]
    out.append(_Tramo(len(spec.pasos), "apretar", _lista(2.0, 30.0)))
    for t in out:
        if visible:
            t.visible = np.linspace(1.0, 2.0, len(t.X)).tolist()
    return out


def _voz(texto: str):
    return MO.estimada(texto)


def test_con_dos_frases_el_uso_empieza_con_lo_que_dice_que_pasa():
    """La eslinga: «…la uno y la tres: no las abraza, y la tabla gira y se zafa.» es una sola frase.
    Se corta en los dos puntos: el error se nombra mientras se ata, y lo que pasa espera a que se vea."""
    spec, err = cargar(ESLINGA), _eslinga()
    L = _voz(spec.error.voz)
    hz = MO._horario_errores(spec, err, _tramos(spec), L, 100.0)
    (t1, f1), (t2, f2), (t3, f3) = hz["frases"]
    assert f1.texto.endswith("la uno y la tres:") and f2.texto == "no las abraza, y la tabla gira y se zafa." and f3.texto.startswith("Pásalo")
    assert t1 == pytest.approx(100.0 + MO.VOZ_CAPITULO) and t2 + MO._ultima_clausula(f2) == pytest.approx(hz["tC"] + MO.ANTES_DE_MOVER)
    # El atado se acelera para durar lo que dura nombrarlo, hasta VEL_ERROR, y el terminado va corto.
    assert 1.0 < hz["vA"] <= MO.VEL_ERROR and hz["dA"] == pytest.approx((len(err.error) - 1) / FPS / hz["vA"])
    assert hz["tB"] >= hz["tA"] + hz["dA"] and hz["tB"] + hz["dB"] == pytest.approx(hz["tC"])
    assert hz["dB"] < MO.TERMINAR_RAPIDO + 1.0 and t2 >= t1 + MO._fin_palabras(f1)
    # La última, con el paso correcto: después de la falla, y no encima de ella.
    planos = dict(hz["planos"])
    assert t3 > planos["correcto"] and planos["bien"] > t3 + MO._fin_palabras(f3)
    assert planos["correcto"] >= hz["tC"] + hz["reloj"]["mal"].dura + MO.PAUSA_FALLA - 1e-6
    # Vuelve atrás, como en el as de guía.
    assert hz["tE"] > hz["tD0"] and not hz["rehecho"]
    # Con un atado corto no se acelera.
    corto = MO._horario_errores(spec, _eslinga(error=2.0), _tramos(spec), L, 100.0)
    assert corto["vA"] == 1.0 and [f.texto for _, f in corto["frases"]] == [f1.texto, f2.texto, f3.texto]


def test_la_cuarta_frase_espera_al_uso_bien_hecho():
    """La liberación rápida bien hecha aguanta y se suelta con el chicote: hay que decirlo cuando se ve (24 dic). Todo lo
    demás queda igual que sin ella, y el plano dura lo que dura decirla."""
    from pathlib import Path
    spec, err = cargar(ESLINGA), _eslinga()
    tres, cuatro = "Ese es el error. Nada lo sujeta, y se suelta. Hazlo bien.", " Bien hecho, aguanta, y se suelta cuando tiras del chicote."
    a, b = (MO._horario_errores(spec, err, _tramos(spec), _voz(t), 100.0) for t in (tres, tres + cuatro))
    assert [t for t, _ in b["frases"][:3]] == [t for t, _ in a["frases"]] and b["planos"] == a["planos"]
    assert all(a[k] == b[k] for k in ("tA", "tB", "tC", "tD0", "tE", "sE", "dE", "tF")) and b["tarjetas"][0] == a["tarjetas"][0]
    t4, f4 = b["frases"][3]
    assert f4.texto == cuatro.strip() and t4 == pytest.approx(dict(b["planos"])["bien"] + 0.2)
    assert b["ultima_voz"] == pytest.approx(t4 + MO._fin_palabras(f4)) and b["fin"] == a["fin"] > b["ultima_voz"]
    corto = MO._horario_errores(spec, _eslinga(bien=1.0), _tramos(spec), _voz(tres + cuatro), 100.0)
    assert corto["fin"] == pytest.approx(corto["ultima_voz"] + 0.3)
    # Ningún otro error con movimiento tiene una cuarta frase: su horario no cambia.
    for y in sorted((Path(MO.__file__).parents[1] / "specs").glob("*.yaml")):
        e = cargar(y.stem).error
        if e is not None and e.uso != "ninguno" and y.stem != "nudo-de-liberacion-rapida":
            assert len(MO.frases(_voz(e.voz or e.texto))) <= 3, y.stem


def test_un_error_de_dos_frases_se_corta_donde_dice_lo_que_pasa():
    corta = lambda texto: [f.texto for f in MO._en_tres(MO.frases(_voz(texto)))]   # noqa: E731
    assert corta("El error es ese: se suelta, y cae. Hazlo bien.") == ["El error es ese:", "se suelta, y cae.", "Hazlo bien."]
    assert corta("Si lo dejas flojo, se corre, y cae. Hazlo bien.") == ["Si lo dejas flojo, se corre,", "y cae.", "Hazlo bien."]
    # Sin dónde cortar, o con una frase o tres, tal cual.
    assert corta("El error es ese. Hazlo bien.") == ["El error es ese.", "Hazlo bien."]
    assert corta("Uno: dos.") == ["Uno: dos."] and corta("Uno: a. Dos. Tres.") == ["Uno: a.", "Dos.", "Tres."]
    # Cada pedazo conserva su tiempo: entre los dos suman la frase entera.
    L = MO.frases(_voz("El error es ese: se suelta, y cae. Hazlo bien."))[0]
    a, b = MO._en_tres([L, L])[:2]
    assert a.segundos + b.segundos == pytest.approx(L.segundos) and b.palabras[0].inicio > 0


def test_el_amarre_flojo_se_ata_en_una_sola_camara_rapida_y_se_rehace():
    spec, err = cargar(AMARRE), _amarre()
    tramos = _tramos(spec, visible=True)
    hz = MO._horario_errores(spec, err, tramos, _voz(spec.error.voz), 100.0)
    # Todo el amarre flojo, en ATAR_PLANTILLA s, y la ✗ al terminarlo, no antes.
    assert hz["dA"] + hz["dB"] == pytest.approx(MO.ATAR_PLANTILLA) and hz["tB"] == pytest.approx(hz["tA"] + hz["dA"])
    x, ok = hz["tarjetas"]
    assert hz["tA"] + MO.ATAR_PLANTILLA - 0.41 <= x["desde"] < hz["tC"] and x["titulo"] == spec.error.titulo
    # «y el palo gira y se corre» cae con el empujón, que va a velocidad real: dura poco.
    (t1, _), (t2, f2), (t3, f3) = hz["frases"]
    assert t2 + MO._ultima_clausula(f2) == pytest.approx(hz["tC"] + MO.ANTES_DE_MOVER) and hz["vU"] == 1.0
    # No hay vuelta atrás: se corta al bien hecho, que se rehace desde las vueltas hasta el apretado.
    planos = dict(hz["planos"])
    assert hz["rehecho"] and hz["tE"] == hz["tD0"] and planos["mal"] == pytest.approx(hz["tC"])
    assert planos["correcto"] >= hz["tC"] + 2.6 + MO.PAUSA_FALLA - 1e-6 and t3 > planos["correcto"]
    assert MO.REHACER[0] <= hz["dE"] <= MO.REHACER[1]
    assert [(x_.n, x_.modo) for x_, _ in hz["correcto"]] == [(n, "mano") for n in range(3, 8)] + [(7, "apretar")]
    # Los pasos en que se tira fuerte (completar las vueltas y los ahorcados) van más despacio.
    assert [w for _, w in hz["correcto"]] == [MO.PESO_SERIE, 1.0, MO.PESO_SERIE, 1.0, 1.0, 1.0]
    # Los otros tres terminan en su último paso, del que parte su uso: no se aprietan, para que el chicote no brinque.
    for slug, desde in (("amarre-diagonal", 2), ("amarre-redondo", 3), ("amarre-tripode", 3)):
        assert [(x_.n, x_.modo) for x_, _ in MO._rehacer(cargar(slug), tramos)] == [(n, "mano") for n in range(desde, 8)], slug
    fines = MO._tiempo_rehacer(hz["correcto"])
    assert fines[-1] == pytest.approx(1.0) and np.all(np.diff(fines) > 0)
    assert ok["si"] and ok["desde"] == pytest.approx(hz["tE"] + hz["dE"] - 0.2, abs=1e-3) and ok["hasta"] < hz["fin"]
    # El amarre flojo no está en un solo paso: su tarjeta «Correcto» dice qué hacer (Gabriel, 30 nov).
    assert ok["titulo"] == "Mantén la cuerda tensa"


def _con_espera(err, pieza: str, nombre: str, espera: int) -> None:
    """La misma pieza con `espera` cuadros quietos al comienzo: las manos recogen la cuerda floja."""
    X, M = MO._piezas_de(err, pieza), err.movimientos[pieza][nombre]
    X[:] = [X[0]] * espera + list(X)
    err.movimientos[pieza][nombre] = np.concatenate([np.repeat(M[:1], espera, axis=0), M])


def _cuando_se_mueve(spec, matrices, nombre: str) -> int:
    P0 = CV.esquinas(spec, matrices[0], nombre)
    return next(i for i, M in enumerate(matrices)
                if np.linalg.norm(CV.esquinas(spec, M, nombre) - P0, axis=1).max() > MO.MUEVE_CUERPO)


def test_el_uso_se_ve_desde_un_poco_antes_de_que_algo_se_mueva():
    """En la eslinga con el error, las manos recogen cuerda 3 s antes de que la tabla se mueva: sin esto, la
    voz dice que se voltea y en la imagen no pasa nada."""
    spec = cargar(ESLINGA)
    L = _voz(spec.error.voz)
    sin, con = _eslinga(), _eslinga()
    for pieza, n in (("mal", 180), ("bien", 60), ("sola", 120)):
        _con_espera(con, pieza, "tablon", n)
    a, b = (MO._horario_errores(spec, e, _tramos(spec), L, 100.0) for e in (sin, con))
    for p in ("mal", "bien"):
        k = _cuando_se_mueve(spec, con.movimientos[p]["tablon"], "tablon")
        assert b["reloj"][p].q(0.0) == pytest.approx(max(0.0, k - MO.ANTES_DE_MOVER * FPS * b["vU"])) and b["reloj"][p].q(0.0) > 0
        assert b["reloj"][p].dura == pytest.approx((len(MO._piezas_de(con, p)) - 1 - b["reloj"][p].q(0.0)) / FPS / b["vU"])
    # La espera no alarga el video: solo se ve el último poco de ella.
    assert b["fin"] - a["fin"] <= 2 * MO.ANTES_DE_MOVER + 1e-6
    # Y la cláusula empieza cuando la tabla se mueve.
    t1, f1 = b["frases"][1]
    i, j = _rango(b, "mal")
    C = _cuadros(ESLINGA, con, b, "mal", i, j)
    mueve = _cuando_se_mueve(spec, [c.cuerpos["tablon"] for c in C], "tablon")
    assert (i + mueve) / FPS == pytest.approx(t1 + MO._ultima_clausula(f1), abs=0.06)
    # El otro error, igual.
    o, _ = _otros(spec, con)
    hz = o["horarios"]["otro-1"]
    k = _cuando_se_mueve(spec, con.movimientos["sola"]["tablon"], "tablon")
    assert hz["reloj"].q(0.0) == pytest.approx(k - MO.ANTES_DE_MOVER * FPS * MO.VEL_FALLA) and hz["reloj"].q(0.0) > 0
    # Y tampoco se alarga: dura lo que se ve.
    sin_espera, _ = _otros(spec, sin)
    assert o["fin"] - sin_espera["fin"] <= MO.ANTES_DE_MOVER + 1e-6


def _que_se_zafa(sube=180, gira=125, espera=65, cae=10, canto=94) -> _Err:
    """La eslinga con el error como la da el motor: las manos recogen cuerda, la tabla sube y gira 90°, espera
    arriba, cae en 0,17 s y queda de canto sobre la mesa."""
    e = _eslinga()
    n0 = 170
    total = n0 + sube + espera + cae + canto
    alto = np.interp(np.arange(total), [0, n0, n0 + sube, n0 + sube + espera, n0 + sube + espera + cae], [0, 0, 7.2, 7.0, 0.0])
    giro = np.interp(np.arange(total), [0, n0 + sube - gira, n0 + sube], [0, 0, 90.0])
    e.mal = [_cuerda(z=3.0) for _ in range(total)]
    e.movimientos["mal"] = {"tablon": np.array([_giro((0, 1, 0), -a, (-125, 0, 1.0)) @ _giro((1, 0, 0), g, (0, 0, 2.5))
                                                for a, g in zip(alto, giro)])}
    # De canto, la tabla (12 × 3) se apoya con su borde en la mesa: sube lo que le falta.
    for k, M in enumerate(e.movimientos["mal"]["tablon"]):
        falta = 1.0 - CV.esquinas(cargar(ESLINGA), M, "tablon", CV.CERCA_PUNTA)[:, 2].min()
        if falta > 0:
            M[2, 3] += falta
    return e


def test_el_corte_cae_cuando_la_tabla_toca_la_mesa():
    """Gabriel, 30 nov: la falla de la eslinga termina cuando la tabla que se zafa toca la mesa, y no con ella
    parada de canto."""
    spec, err = cargar(ESLINGA), _que_se_zafa()
    gira, cae, toca = MO._caida(spec, err.movimientos["mal"])
    assert 340 <= gira <= 352 and 412 <= cae <= 417 and cae + 4 <= toca <= 426
    z = lambda k: CV.esquinas(spec, err.movimientos["mal"]["tablon"][k], "tablon", CV.CERCA_PUNTA)[:, 2].min()   # noqa: E731
    assert z(toca) <= z(0) + 0.3 < z(toca - 1) and z(cae) > z(0) + CAE_MIN
    hz = MO._horario_errores(spec, err, _tramos(spec), _voz(spec.error.voz), 100.0)
    planos, r = dict(hz["planos"]), hz["reloj"]["mal"]
    assert r.cae and r.q(r.dura) == toca and not hz["reloj"]["bien"].cae
    # El plano termina ahí, sin pausa.
    assert hz["tC"] + r.dura < planos["correcto"] <= hz["tC"] + r.dura + 2 / 30 + 1e-9
    # La cláusula termina cuando toca: «gira» cae con el giro y «se zafa», con la cuerda que sale.
    t2, f2 = hz["frases"][1]
    assert f2.texto == "no las abraza, y la tabla gira y se zafa." and t2 + MO._fin_palabras(f2) == pytest.approx(hz["tC"] + r.dura - MO.ANTES_DE_TOCAR)
    en = lambda q: hz["tC"] + float(np.interp(q, r.ks, r.ts))   # noqa: E731
    palabra = {p.texto.strip(",."): t2 + p.inicio for p in f2.palabras}
    assert en(170 + 180 - 125) < palabra["gira"] < en(cae) and palabra["zafa"] > en(gira)
    assert palabra["zafa"] < en(cae) < t2 + f2.palabras[-1].fin              # la cuerda sale mientras se dice «zafa»
    # Sin cámara lenta (Gabriel, 30 nov: «No, a velocidad real»): desde poco antes de que salga hasta que toca, a
    # su velocidad. Y la espera de antes dura menos que de verdad.
    assert en(toca) - en(cae - MO.ANTES_DE_CAER) == pytest.approx((toca - cae + MO.ANTES_DE_CAER) / FPS)
    assert (np.diff(r.ks) / np.diff(r.ts) / FPS).min() >= 1.0 - 1e-9 and r.suelta == pytest.approx(en(cae - MO.ANTES_DE_CAER) - hz["tC"])
    assert MO._se_suelta(r, 10.0) == pytest.approx(10.0 + r.suelta)
    assert MO._se_suelta(hz["reloj"]["bien"], 10.0) is None and MO._se_suelta(None, 10.0) is None
    # Y el plano de otro error que cayera también lo diría.
    err.otras["sola"], err.movimientos["sola"] = err.mal, err.movimientos["mal"]
    o, _ = _otros(spec, err)
    (p,) = [x for x in o["planos"] if x[2].get("clave") == "otro-1"]
    assert p[2]["suelta"] == pytest.approx(o["horarios"]["otro-1"]["tM"] + o["horarios"]["otro-1"]["reloj"].suelta)
    assert en(cae - 30) - en(gira) < (cae - 30 - gira) / FPS
    # Sin saltos: el reloj siempre avanza, y de un cuadro al otro la velocidad no cambia de golpe (con la cuerda
    # a 10 d/s, sería un brinco).
    v = np.diff(r.ks) / np.diff(r.ts) / FPS
    assert (v > 0).all() and np.abs(np.diff(v)).max() < 0.2


CAE_MIN = 3.0


def test_el_ultimo_cuadro_de_la_falla_es_el_del_golpe(monkeypatch):
    """A 30 y a 60, empiece donde empiece: antes, el último cuadro era el anterior al golpe, con la tabla todavía
    en el aire. Y no se queda en el golpe: tres cuadros a 60, como mucho (0,05 s)."""
    spec, err = cargar(ESLINGA), _que_se_zafa()
    _, _, toca = MO._caida(spec, err.movimientos["mal"])
    z = lambda M: CV.esquinas(spec, M, "tablon", CV.CERCA_PUNTA)[:, 2].min()   # noqa: E731
    assert z(err.movimientos["mal"]["tablon"][toca]) <= z(err.movimientos["mal"]["tablon"][0]) + 0.3
    # El reloj de cada uso no depende de cuándo empieza: se arma una vez.
    relojes = {p: MO._reloj_del_uso(spec, err, p, MO.VEL_FALLA) for p in ("mal", "bien")}
    monkeypatch.setattr(MO, "_reloj_del_uso", lambda s, e, p, vU, f=60.0: relojes[p])
    tramos, voz = _tramos(spec), _voz(spec.error.voz)
    for t0 in (100.0, 100.007, 100.013, 100.021, 100.029, 63.4567):
        hz = MO._horario_errores(spec, err, tramos, voz, t0)
        planos = dict(hz["planos"])
        for fps in (30, 60):
            a, b = int(round(planos["mal"] * fps)), int(round(planos["correcto"] * fps))     # como los pone el montaje
            q = [relojes["mal"].q(max(0.0, (a + j) / fps - hz["tC"])) for j in range(b - a)]
            assert q[-1] == toca, (t0, fps)
            assert 1 <= sum(x == toca for x in q) <= max(1, fps // 20), (t0, fps)


def test_la_tabla_que_se_zafa_se_apoya_en_la_mesa():
    """T21e: en el motor las esquinas descansan a 0,99 d de la mesa, con lugar para la cuerda por debajo; al caer
    sin ella, la tabla flotaba. Baja desde que la cuerda ya no la abraza hasta el golpe, y nada más."""
    from nudos import fallas as F
    spec, err = cargar(ESLINGA), _que_se_zafa()
    M = err.movimientos["mal"]["tablon"]
    antes = M.copy()
    _, cae, toca = MO._caida(spec, err.movimientos["mal"])
    tab = F.tabla(spec.anfitrion).tab
    # La cuerda da una vuelta a la tabla, en su marco, hasta `sale`; desde ahí, ninguna.
    sale = cae + 5
    a = np.linspace(0, 2 * np.pi, 40)
    vuelta_ = np.column_stack([np.zeros(40), 8 * np.cos(a), tab.zc + 8 * np.sin(a)])
    X = [vuelta_ @ m[:3, :3].T + m[:3, 3] if k < sale else vuelta_[:2] @ m[:3, :3].T + m[:3, 3] for k, m in enumerate(M)]
    assert abs(F.abraza(X[sale - 1], M[sale - 1], tab)) > 0.9 and abs(F.abraza(X[sale], M[sale], tab)) < F.ZAFADA
    V = CV.al_zafarse(spec, X, M, cae, toca)
    baja = M[:, 2, 3] - V[:, 2, 3]
    assert np.allclose(baja[:sale + 1], 0.0) and np.allclose(baja[toca:], 0.99)
    assert np.allclose(baja[sale:toca + 1], 0.99 * np.arange(toca - sale + 1) / (toca - sale))
    R = np.array(V)
    R[:, 2, 3] = M[:, 2, 3]
    assert np.array_equal(R, M) and np.array_equal(M, antes)             # solo su altura, y la pieza no cambia
    # Quieta, se apoya en la mesa (z = 0), sin entrar en ella más de 0,05 d.
    assert abs(CV.esquinas(spec, V[-1], "tablon")[:, 2].min()) < 0.05
    # Si la cuerda no la suelta, no baja.
    assert np.array_equal(CV.al_zafarse(spec, [vuelta_ @ m[:3, :3].T + m[:3, 3] for m in M], M, cae, toca), M)


def test_en_el_video_la_tabla_que_cae_termina_en_la_mesa_y_el_uso_bien_hecho_no_cambia():
    spec, err = cargar(ESLINGA), _que_se_zafa()
    hz = MO._horario_errores(spec, err, _tramos(spec), _voz(spec.error.voz), 100.0)
    a, b = _rango(hz, "mal")
    L = _cuadros(ESLINGA, err, hz, "mal", a, b)
    z = [CV.esquinas(spec, c.cuerpos["tablon"], "tablon", CV.CERCA_PUNTA)[:, 2].min() for c in (L[0], L[-1])]
    assert z[0] == pytest.approx(1.0, abs=0.05) and abs(z[1]) < 0.1
    # La cuerda se oye donde la puso el motor: el foley no cambia.
    _, _, toca = MO._caida(spec, err.movimientos["mal"])
    assert np.allclose(L[-1].para_oir["tablon"], err.movimientos["mal"]["tablon"][toca])
    assert np.allclose(L[0].para_oir["tablon"], L[0].cuerpos["tablon"])
    a, b = _rango(hz, "bien")
    c = _cuadros(ESLINGA, err, hz, "bien", a, b)[-1]
    assert np.allclose(c.cuerpos["tablon"], err.movimientos["bien"]["tablon"][-1]) and c.en_el_motor is None
    assert c.para_oir is c.cuerpos


def test_ninguna_falla_lleva_camara_lenta():
    """Gabriel, 30 nov: «No, a velocidad real»."""
    for spec, e, piezas in ((cargar(ESLINGA), _que_se_zafa(), ("mal", "bien", "sola")), (cargar(AMARRE), _amarre(), ("mal", "bien"))):
        for p in piezas:
            r = MO._reloj_del_uso(spec, e, p, MO._vel_uso(spec, e, (p,) if p == "sola" else ("mal", "bien")))
            assert (np.diff(r.ks) / np.diff(r.ts) / FPS).min() >= 1.0 - 1e-9, (spec.slug, p)
    assert min(MO.VEL_FALLA, MO.VEL_ESPERA, MO.VEL_VUELTA, MO.VEL_ERROR, MO.REEL_VEL_ERROR, *MO.VEL_CORRECTO) >= 1.0


def test_un_uso_largo_va_mas_rapido_y_los_pilotos_como_siempre():
    """Gabriel ya aprobó los errores de los tres pilotos: van exactamente a lo de antes de esta regla. Un uso que se ve
    más rato se acelera, hasta el doble, y el bien hecho va igual que el del error."""
    ambos, eslinga, amarre = ("mal", "bien"), cargar(ESLINGA), cargar(AMARRE)
    def cuerda(mal, bien):
        return MO._vel_uso(cargar("as-de-guia"), SimpleNamespace(mal=range(mal), bien=range(bien), movimientos={}), ambos)
    assert cuerda(445, 198) == 1.5                                    # el as de guía, con los cuadros que tiene
    assert MO._vel_uso(amarre, _amarre(), ambos) == 1.0               # poco rato: a velocidad real
    e = _que_se_zafa(sube=223)
    assert len(e.mal) == 562 and MO._vel_uso(eslinga, e, ambos) == MO._vel_uso(eslinga, e, ("sola",)) == 1.5
    # Lo que se recorta no cuenta: con 10 s más de espera, la eslinga va igual.
    _con_espera(e, "mal", "tablon", 600)
    assert MO._vel_uso(eslinga, e, ambos) == 1.5
    balle = cuerda(741, 235)
    assert 1.9 < balle < 2.0 and 740 / FPS / balle == pytest.approx(MO.USO_LARGO)
    assert cuerda(2000, 235) == MO.VEL_FALLA_MAX == 2.0


def test_la_cuerda_que_se_suelta_va_fuera_de_la_cuenta_y_dicho(monkeypatch):
    """El brinco de la cuerda al salir de la punta es de verdad: no cuenta en su plano, pero la calidad lo dice."""
    from types import SimpleNamespace
    fps, n, k = 60, 60, 44
    X = [_cuerda(z=3.0) + [0.0, 0.0, 0.01 * i] for i in range(n)]
    for i in range(k + 3, n):
        X[i] = X[i] + [0.0, 0.0, 0.4]                       # un salto de 0,4 d: 1440 d/s²
    cs = [SimpleNamespace(X=x, fase="usar", visible=None, camara={"pos": [0, 0, i * 0.1], "target": [0, 0, 0]}, zoom=1.0)
          for i, x in enumerate(X)]

    def montaje(suelta):
        pasos, uso = MO.Plano("paso", "estudio", "pasos", 0, n), MO.Plano("errores", "estudio", "anima", n, 2 * n, suelta=suelta)
        return SimpleNamespace(planos=[pasos, uso], cuadros=[*cs[:1] * n, *cs], fps=fps, duracion=2.0, capitulos=[], h=0.2)
    monkeypatch.setattr(MO, "camara_por_plano", lambda m: {})
    monkeypatch.setattr(MO, "voces_disponibles", lambda p: {})
    modelo = SimpleNamespace(spec=cargar(ESLINGA))
    for suelta, brincos, fuera in ((n + k, 0, 1), (None, 1, None)):
        monkeypatch.setattr(MO, "montar", lambda *a, **kw: montaje(suelta))
        (e,) = MO.calidad(modelo, [])["errores"].values()
        assert e["brincos"] == brincos
        assert (e.get("fuera") or {}).get("brincos") == fuera
        if fuera:
            f = e["fuera"]
            assert f["cuadros"] == n - k and f["desde"] == pytest.approx((n + k) / fps, abs=0.01)
            assert f["aceleracion"]["max"] > 1000 and "cuerda que sale" in f["razon"] and "Gabriel" in f["razon"]


def test_lo_que_no_cae_va_parejo_hasta_el_final():
    spec = cargar(ESLINGA)
    e = _eslinga()
    for p in ("bien", "sola"):
        assert MO._caida(spec, e.movimientos[p]) is None
    amarre = _amarre()
    for p in ("mal", "bien"):
        assert MO._caida(cargar(AMARRE), amarre.movimientos[p]) is None
    assert MO._caida(spec, None) is None
    r = MO._reloj_del_uso(cargar(AMARRE), amarre, "mal", 1.0)
    assert not r.cae and r.q(0.0) == 0.0 and r.dura == pytest.approx((len(amarre.mal) - 1) / FPS) and r.q(99.0) == len(amarre.mal) - 1
    assert r.q(1.0) == pytest.approx(60.0)


def test_el_bien_hecho_que_no_se_mueve_se_ve_desde_el_mismo_empujon():
    spec, e = cargar(AMARRE), _amarre()
    e.movimientos["bien"]["palo-arriba"] = np.repeat(np.eye(4)[None], len(e.bien), axis=0)
    for p in ("mal", "bien"):
        _con_espera(e, p, "palo-arriba", 90)
    hz = MO._horario_errores(spec, e, _tramos(spec, visible=True), _voz(spec.error.voz), 100.0)
    assert hz["reloj"]["bien"].q(0.0) == hz["reloj"]["mal"].q(0.0) > 0
    # Sin cuerpos, entero: el as de guía no cambia.
    assert MO._desde_que_se_mueve(cargar("as-de-guia"), _Err([], [], _lista(6), _lista(3)), "mal", 1.5) == 0.0


def test_el_as_de_guia_sigue_como_lo_aprobo_gabriel():
    spec = cargar("as-de-guia")
    err = _Err(_lista(4.2), _lista(20.0), _lista(6.0), _lista(3.3), solido={"x": 0.0, "y": 0.0, "radio": 2.0, "alto": 6.0})
    hz = MO._horario_errores(spec, err, _tramos(spec), _voz(spec.error.voz), 100.0)
    assert hz["vA"] == 1.0 and hz["vU"] == MO.VEL_FALLA and not hz["rehecho"] and hz["dB"] >= MO.TERMINAR_RAPIDO - 1e-9
    assert hz["dA"] == pytest.approx(4.2) and hz["tE"] - hz["tD0"] == pytest.approx(4.2 / MO.VEL_VUELTA)
    assert MO._con_que_se_usa(spec, err, "mal") == {"utileria": []} and MO._con_que_se_usa(spec, err, "error") == {"utileria": None}


def test_el_reel_del_amarre_cabe_y_no_vuelve_atras():
    spec, err = cargar(AMARRE), _amarre()
    L = _voz("El error más común: el amarre flojo.")
    hz = MO._horario_errores_reel(spec, err, _tramos(spec, visible=True), L, 50.0)
    assert hz["rehecho"] and hz["tE"] == hz["tD0"] and hz["fin"] - 50.0 < 8.0
    assert hz["tB"] == pytest.approx(hz["tA"] + hz["dA"]) and hz["tarjetas"][0]["desde"] >= hz["tB"] + hz["dB"] - 0.41
    assert hz["voz"] + MO._fin_palabras(L) <= dict(hz["planos"])["correcto"]
    # La eslinga, como el as de guía.
    e = MO._horario_errores_reel(cargar(ESLINGA), _eslinga(), _tramos(cargar(ESLINGA)), L, 50.0)
    assert not e["rehecho"] and e["tE"] > e["tD0"] and e["vA"] == MO.REEL_VEL_ERROR
    assert [x["titulo"] for x in hz["tarjetas"]] == [spec.error.titulo, "Mantén la cuerda tensa"]
    eslinga = cargar(ESLINGA)
    assert e["tarjetas"][1]["titulo"] == eslinga.pasos[eslinga.error.paso - 1].titulo


# --------------------------------------------------------------------------
# Los otros errores
# --------------------------------------------------------------------------
def test_cada_otro_error_se_muestra_como_le_toca():
    eslinga, amarre = cargar(ESLINGA), cargar(AMARRE)
    sola = eslinga.error.otros[0]
    assert MO._modo_de_otro(eslinga, sola, _eslinga()) == ("falla", "sola")
    # Sin los cuadros del motor, su hueco.
    assert MO._modo_de_otro(eslinga, sola, None) == MO._modo_de_otro(eslinga, sola, _amarre()) == ("hueco", None)
    # La variante que no lleva falla se ve quieta, con motor o sin él.
    fuera = amarre.error.otros[0]
    assert fuera.uso == "ninguno" and MO._modo_de_otro(amarre, fuera, None) == ("quieta", None)
    assert MO._modo_de_otro(amarre, fuera, _amarre()) == ("quieta", None)
    assert MO._modo_de_otro(amarre, replace(fuera, variante=None), None) == ("hueco", None)
    # Y uno que dice que no lleva falla, sin una variante que mostrar, también.
    assert MO._modo_de_otro(eslinga, replace(sola, uso="ninguno"), _eslinga()) == ("hueco", None)


def _otros(spec, err, tt=200.0, variante=None):
    claves = [f"otro-{i}" for i in range(1, len(spec.error.otros) + 1)]
    voces = {c: _voz(o.voz) for c, o in zip(claves, spec.error.otros)}
    return MO._otros_errores(spec, err, claves, voces, variante or (lambda v: SimpleNamespace(n=5)), tt, tt - 1.0), voces


def test_la_tabla_se_inclina_cuando_lo_dice_la_voz():
    spec, err = cargar(ESLINGA), _eslinga()
    o, _ = _otros(spec, err)
    (desde, tipo, kw), = o["planos"]
    assert (desde, tipo, kw["clave"], kw["cuerpos"]) == (200.0, "anima", "otro-1", True)
    assert [m["cuerpo"] for m in kw["utileria"]] == ["tablon", "tablon"]
    hz = o["horarios"]["otro-1"]
    (t1, _, f1), (t2, _, f2) = o["dichos"]
    # Empieza a moverse con «la tabla se inclina» (después de los dos puntos), y lo que hay que hacer va después.
    assert hz["tM"] == pytest.approx(t1 + MO._despues_de_dos_puntos(f1) - MO.ANTES_DE_MOVER) and hz["pieza"] == "sola"
    assert f1.texto.split(": ")[1].startswith("la tabla se inclina") and f2.texto.startswith("Ata una")
    mueve = (len(err.otras["sola"]) - 1) / FPS / MO.VEL_FALLA
    assert t2 >= hz["tM"] + mueve - 1e-6 and t2 >= t1 + MO._fin_palabras(f1)
    assert o["fin"] >= t2 + MO._fin_palabras(f2) and o["ultima_voz"] == pytest.approx(t2 + MO._fin_palabras(f2))
    (x,) = o["tarjetas"]
    assert x["mono"] == "Otro error" and not x.get("si") and x["hasta"] < o["fin"]


def test_la_variante_quieta_lleva_la_x_y_despues_el_paso_correcto():
    spec = cargar(AMARRE)
    pedidas = []
    o, _ = _otros(spec, _amarre(), variante=lambda o: pedidas.append(o.variante) or SimpleNamespace(n=5))
    assert pedidas == ["ahorcados-por-fuera"] and o["poses"]["otro-1"].n == 5
    assert [(t, kw["clave"]) for _, t, kw in o["planos"]] == [("quieto", "otro-1"), ("quieto", "otro-1-bien")]
    x, ok = o["tarjetas"]
    corte = o["planos"][1][0]
    # La ✗ mientras se cuenta y la ✓, con el título del paso, desde que se dice qué hacer.
    assert not x.get("si") and x["hasta"] < corte < ok["desde"] and ok["si"] and ok["titulo"] == spec.pasos[4].titulo
    ultima = o["dichos"][-1]
    assert ultima[2].texto.startswith("Pásalos") and corte < ultima[0] < corte + 0.3
    assert all(t + MO._fin_palabras(L) < corte for t, _, L in o["dichos"][:-1])
    assert o["fin"] - corte >= MO.CALLA_QUIETA and all("pendiente" not in kw for _, _, kw in o["planos"])


def test_los_que_el_motor_no_tiene_van_con_su_hueco_y_ninguno_pisa_al_otro():
    spec = cargar(ESLINGA)
    spec = replace(spec, error=replace(spec.error, otros=tuple(spec.error.otros) * 3))
    o, voces = _otros(spec, None)
    n = len(spec.error.otros)
    assert n == 3
    assert [kw["clave"] for _, _, kw in o["planos"]] == [f"hueco-otro-{i}" for i in range(1, n + 1)]
    assert all(t == "quieto" and kw["pendiente"] for _, t, kw in o["planos"])
    assert [x["tipo"] for x in o["tarjetas"]] == ["error", "pendiente"] * n
    fin = 200.0
    for (desde, _, _), (t, _, L) in zip(o["planos"], o["dichos"]):
        assert desde == pytest.approx(fin) and t > desde
        fin = t + L.segundos + 0.9 + MO.ENTRE_TARJETAS
    assert o["fin"] == pytest.approx(fin) and o["ultima_voz"] < fin


# --------------------------------------------------------------------------
# Los cuadros
# --------------------------------------------------------------------------
def _cuadros(slug, err, hz, clave, a, b, visible=True):
    spec = cargar(slug)
    modelo = SimpleNamespace(spec=spec)
    P = {spec.error.paso: SimpleNamespace(resaltado=(2.0, 3.0))}

    def toma(v, polar, az, semi=6.0, nudo=None):
        return V.toma(np.asarray(v, float), polar, az, 16 / 9, V.FORMATOS["horizontal"]["area"], 30.0)

    return MO._cuadros_errores(clave, a, b, FPS, hz, err, modelo, P, 0.3, toma)


def _rango(hz, clave) -> tuple[int, int]:
    planos = hz["planos"]
    k = [c for c, _ in planos].index(clave)
    hasta = planos[k + 1][1] if k + 1 < len(planos) else hz["fin"]
    return int(round(planos[k][1] * FPS)), int(round(hasta * FPS))


def test_en_la_falla_cada_cuadro_lleva_donde_esta_el_cuerpo():
    spec, err = cargar(ESLINGA), _eslinga()
    hz = MO._horario_errores(spec, err, _tramos(spec), _voz(spec.error.voz), 100.0)
    for clave, desde in (("mal", "tC"), ("bien", "tF")):
        a, b = _rango(hz, clave)
        L = _cuadros(ESLINGA, err, hz, clave, a, b)
        M = err.movimientos[clave]["tablon"]
        assert len(L) == b - a and all(set(c.cuerpos) == {"tablon"} for c in L)
        # La cuerda y la tabla, en el mismo instante del motor.
        for j in (0, 40, len(L) - 1):
            q = min(hz["reloj"][clave].q(0.0) + max(0.0, (a + j) / FPS - hz[desde]) * FPS * hz["vU"], len(M) - 1)
            assert np.allclose(L[j].cuerpos["tablon"], CV.matrices({"t": M}, q)["t"], atol=1e-9)
        assert np.allclose(L[-1].cuerpos["tablon"], M[-1])            # y termina quieta
        assert all(c.fase == "usar" and c.camara is not None for c in L)
    # Atarlo, terminarlo y corregirlo no mueven ningún cuerpo.
    for clave in ("error", "correcto"):
        a, b = _rango(hz, clave)
        assert all(c.cuerpos is None for c in _cuadros(ESLINGA, err, hz, clave, a, b))


def test_la_falla_de_la_tabla_se_mira_mas_de_lado_y_se_ve_entera_la_punta():
    spec, err = cargar(ESLINGA), _eslinga()
    hz = MO._horario_errores(spec, err, _tramos(spec), _voz(spec.error.voz), 100.0)
    tomas = {}
    for clave in ("mal", "bien"):
        a, b = _rango(hz, clave)
        tomas[clave] = _cuadros(ESLINGA, err, hz, clave, a, b)
    # La misma toma en las dos, para compararlas.
    assert np.allclose(tomas["mal"][0].camara["pos"], tomas["bien"][0].camara["pos"], atol=0.3)
    from nudos import camara as K
    assert K.angulos(tomas["mal"][0].camara)[1] == pytest.approx(MO.POLAR_TABLA, abs=0.05)
    for clave, L in tomas.items():
        for c in (L[0], L[len(L) // 2], L[-1]):
            P = CV.esquinas(spec, c.cuerpos["tablon"], "tablon", CV.CERCA_PUNTA)
            x = np.array([MO._proyectar(c.camara, p, (1920, 1080)) for p in P])
            assert (x[:, 0] > -60).all() and (x[:, 0] < 1980).all() and (x[:, 1] > -40).all() and (x[:, 1] < 1120).all()


def test_el_flojo_va_en_una_sola_camara_rapida_con_lo_que_se_ve_de_la_cuerda():
    spec, err = cargar(AMARRE), _amarre()
    hz = MO._horario_errores(spec, err, _tramos(spec, visible=True), _voz(spec.error.voz), 100.0)
    a, b = _rango(hz, "error")
    L = _cuadros(AMARRE, err, hz, "error", a, b)
    assert all(c.fase == "terminar" and c.cuerpos is None for c in L)      # sin foley: es una cámara rápida
    # La cuerda visible crece del comienzo del error al final del terminado, sin saltos ni retroceder.
    v = np.array([c.visible for c in L])
    assert v[0] == pytest.approx(1.0, abs=0.02) and v[-1] == pytest.approx(5.0) and np.all(np.diff(v) >= -1e-9)
    assert np.diff(v).max() < 0.06
    # Primero los cuadros del error, después los del terminado.
    z = np.array([c.X[0, 2] for c in L])
    assert z[0] == 1.0 and z[-1] == 2.0 and np.all(np.diff(z) >= 0)
    # El palo se mueve en la falla; en la mesa, la cuerda se ve entera.
    a, b = _rango(hz, "mal")
    M = _cuadros(AMARRE, err, hz, "mal", a, b)
    assert all(set(c.cuerpos) == {"palo-arriba"} and c.visible is None for c in M)
    g = [math.degrees(math.atan2(c.cuerpos["palo-arriba"][1, 0], c.cuerpos["palo-arriba"][0, 0])) for c in M]
    assert g[0] == pytest.approx(0.0, abs=0.2) and max(g) > 17.0 and np.all(np.diff(g) >= -1e-9)


def test_en_el_empujon_se_ven_enteros_los_dos_palos():
    spec, err = cargar(AMARRE), _amarre()
    hz = MO._horario_errores(spec, err, _tramos(spec, visible=True), _voz(spec.error.voz), 100.0)
    for clave in ("mal", "bien"):
        a, b = _rango(hz, clave)
        L = _cuadros(AMARRE, err, hz, clave, a, b)
        for c in (L[0], L[len(L) // 2], L[-1]):
            P = np.vstack([CV.esquinas(spec, c.cuerpos["palo-arriba"], "palo-arriba"), CV.esquinas(spec, None, "palo-abajo")])
            x = np.array([MO._proyectar(c.camara, p, (1920, 1080)) for p in P])
            assert (x[:, 0] > 0).all() and (x[:, 0] < 1920).all() and (x[:, 1] > 0).all() and (x[:, 1] < 1080).all()
            # Y se ven grandes: los dos palos ocupan más de la mitad del alto o del ancho.
            assert np.ptp(x[:, 0]) > 0.5 * 1920 or np.ptp(x[:, 1]) > 0.5 * 1080


def test_al_rehacerlo_pasan_todos_los_tramos_en_orden():
    spec, err = cargar(AMARRE), _amarre()
    hz = MO._horario_errores(spec, err, _tramos(spec, visible=True), _voz(spec.error.voz), 100.0)
    a, b = _rango(hz, "correcto")
    L = _cuadros(AMARRE, err, hz, "correcto", a, b)
    z = np.array([c.X[0, 2] for c in L])
    assert list(dict.fromkeys(z)) == [13.0, 14.0, 15.0, 16.0, 17.0, 30.0] and np.all(np.diff(z) >= 0)
    # Las vueltas y los ahorcados se llevan la mayor parte del tiempo.
    series = np.isin(z[: int(hz["dE"] * FPS)], (13.0, 15.0)).mean()
    assert series > 0.55
    assert all(c.visible is not None and c.resaltado is None for c in L)


def test_otro_error_con_su_falla_encuadra_la_tabla_entera():
    spec, err = cargar(ESLINGA), _eslinga()
    o, _ = _otros(spec, err)
    hz = o["horarios"]["otro-1"]
    a, b = int(200 * FPS), int(round(o["fin"] * FPS))
    L = _cuadros(ESLINGA, err, hz, "otro-1", a, b)
    M = err.movimientos["sola"]["tablon"]
    assert np.allclose(L[0].cuerpos["tablon"], M[0]) and np.allclose(L[-1].cuerpos["tablon"], M[-1])
    quietos = [j for j, c in enumerate(L) if np.allclose(c.cuerpos["tablon"], M[0])]
    assert quietos[-1] == pytest.approx((hz["tM"] - 200.0) * FPS, abs=2)      # no se mueve antes de que lo diga
    for c in (L[0], L[-1]):
        x = np.array([MO._proyectar(c.camara, p, (1920, 1080)) for p in CV.esquinas(spec, c.cuerpos["tablon"])])
        assert (x[:, 0] > -40).all() and (x[:, 0] < 1960).all() and (x[:, 1] > -40).all() and (x[:, 1] < 1120).all()


def test_el_que_se_ve_quieto_lleva_la_misma_toma_que_el_bien_hecho():
    spec = cargar(AMARRE)
    otra = SimpleNamespace(n=5, puntos=_cuerda(z=1.0), resaltado=(0.0, 2.0))
    bien = SimpleNamespace(n=5, puntos=_cuerda(z=2.0), resaltado=(1.0, 3.0), visible=4.0)
    modelo = SimpleNamespace(spec=spec, error=None)
    toma = lambda X, polar, az, area, semi, pts: V.toma(np.asarray(pts, float), polar, az, 16 / 9, (0.1, 0.1, 0.9, 0.9), 30.0)   # noqa: E731
    args = (modelo, {5: bien}, _cuerda(), None, _cuerda(), np.zeros(3), {}, 60, FPS, 16 / 9, None, 30.0, 0.2, toma)
    q, _ = MO._quieto("otro-1", *args, {"otro-1": otra})
    ok, _ = MO._quieto("otro-1-bien", *args, {"otro-1": otra})
    assert np.allclose(q.X, otra.puntos) and q.resaltado == otra.resaltado and np.allclose(ok.X, bien.puntos)
    assert np.allclose(q.camara["pos"], ok.camara["pos"]) and ok.visible == 4.0 and q.visible is None


# --------------------------------------------------------------------------
# El armado
# --------------------------------------------------------------------------
def test_en_una_falla_con_cuerpos_no_se_dibuja_el_anfitrion():
    anf, cuerpos = [{"rol": "madera", "nombre": "anfitrion"}], CV.mallas(cargar(ESLINGA))
    poste = [{"rol": "madera", "nombre": "poste"}]
    plano = lambda **kw: MO.Plano("errores", "estudio", "anima", 0, 10, **kw)   # noqa: E731
    assert AR.mallas_de(anf, plano()) == anf
    assert AR.mallas_de(anf, plano(utileria=poste)) == anf + poste
    assert AR.mallas_de(anf, plano(utileria=cuerpos, cuerpos=True)) == cuerpos
    # Con los cuerpos, otra huella: no comparten render con el mismo cuadro y el anfitrión.
    assert AR._nombres(plano(utileria=cuerpos, cuerpos=True)) != AR._nombres(plano())


def test_dos_cuadros_con_el_cuerpo_en_otro_lugar_no_comparten_render():
    c = V.Cuadro(_cuerda(), 1, "usar", None)
    assert AR._base_cuadro("b", c) == "b"
    g = lambda a: AR._base_cuadro("b", replace(c, cuerpos={"palo-arriba": _giro((0, 0, 1), a)}))   # noqa: E731
    assert len({"b", g(0.0), g(1.0), g(2.0)}) == 4 and g(1.0) == g(1.0)


LUZ = {"centro": [-5.1, 1.8], "escala": 25.8, "az": -0.39, "extension": 17.8}       # la del estudio, en la eslinga


def _lo_que_llega(luz: dict, P, N):
    """Cuánta luz llega a cada punto de normal N con las tres del estudio (`aspecto.luces_estudio`, sin sombras),
    sobre la que da en su centro."""
    def total(P, N):
        E = np.zeros(len(P))
        s, az = luz["escala"], luz["az"]
        for phi, elev, dist, irr, tx, ty in LUCES:
            phi, elev = np.radians(phi), np.radians(elev)
            d = np.array([np.sin(az + phi) * np.cos(elev), -np.cos(az + phi) * np.cos(elev), np.sin(elev)])
            pos, u = np.array([*luz["centro"], 1.0]) + d * dist * s, np.cross(-d, [0.0, 0.0, 1.0])
            u /= np.linalg.norm(u)
            v = np.cross(u, -d)
            for a in (-0.4, -0.2, 0.0, 0.2, 0.4):
                for b in (-0.4, -0.2, 0.0, 0.2, 0.4):
                    w = pos + a * tx * s * u + b * ty * s * v - P
                    r = np.linalg.norm(w, axis=1)
                    E += irr * (dist * s) ** 2 * np.maximum(w @ d, 0) * np.maximum((w * N).sum(1), 0) / r ** 4 / 25
        return E
    arriba = np.array([[0.0, 0.0, 1.0]])
    return total(np.asarray(P, float), np.asarray(N, float)) / total(np.array([[*luz["centro"], 1.0]]), arriba)[0]


# phi, elevación, distancia, irradiancia y los dos lados de cada una, en escalas.
LUCES = ((-118, 40, 4.2, 3.4, 2.6, 1.6), (165, 24, 3.2, 2.2, 0.6, 0.6), (65, 28, 3.8, 0.55, 2.4, 2.4))


def test_las_luces_de_esta_prueba_son_las_del_estudio():
    codigo = (AR.Path(AR.__file__).parents[1] / "render/blender/aspecto.py").read_text(encoding="utf-8")
    codigo = codigo[codigo.index("def luces_estudio("):codigo.index("def mundo_campamento(")]
    for phi, elev, dist, irr, tx, ty in LUCES:
        for trozo in (f"direccion(az, math.radians({phi}), math.radians({elev})), {dist} * s, {irr} * k,", f"{tx} * s, {ty} * s,"):
            assert trozo in codigo, trozo


def _otro_con_tabla():
    """Un plano de otro error con la tabla de 1 m, y sus cuadros: como en el motor, la punta sube 64 d y la otra,
    apoyada, se corre 16 hacia ella."""
    cuadros = []
    for u in np.linspace(0.0, 1.0, 20):
        a = np.radians(30.8 * u)
        M = np.eye(4)
        M[:3, :3] = [[np.cos(a), 0.0, -np.sin(a)], [0.0, 1.0, 0.0], [np.sin(a), 0.0, np.cos(a)]]
        M[:3, 3] = np.array([-125.0 + 16.0 * u, 0.0, 4.0]) - M[:3, :3] @ [-125.0, 0.0, 4.0]
        cuadros.append(V.Cuadro(_cuerda(), 1, "usar", None, cuerpos={"tablon": M}))
    plano = MO.Plano("errores", "estudio", "anima", 0, len(cuadros), utileria=CV.mallas(cargar(ESLINGA)), cuerpos=True, clave="otro-1")
    return plano, cuadros


def test_la_luz_de_una_sola_eslinga_alcanza_la_tabla_entera():
    """Gabriel, 30 nov: la mancha no llegaba a la tabla de 1 m. Es la misma luz, del mismo lado, abierta."""
    plano, cuadros = _otro_con_tabla()
    luz = AR._luz(cargar(ESLINGA), {"estudio": {"luz": LUZ}}, plano, cuadros)
    assert {k: luz[k] for k in ("centro", "az", "extension")} == {k: LUZ[k] for k in ("centro", "az", "extension")}
    assert luz["escala"] > LUZ["escala"]
    largo = np.column_stack([np.linspace(0.0, -125.0, 11), np.zeros(11), np.full(11, 4.0), np.ones(11)])
    antes, ahora = [], []
    for c in cuadros:
        M = c.cuerpos["tablon"]
        P, N = (largo @ M.T)[:, :3], np.tile(M[:3, 2], (11, 1))
        antes.append(_lo_que_llega(LUZ, P, N))
        ahora.append(_lo_que_llega(luz, P, N))
    assert np.min(antes) < 0.3 and np.min(ahora) > 0.65
    # Donde la luz ya llegaba bien, cambia poco: no se quema ni se apaga.
    assert np.max(ahora) < 1.25 and np.abs(np.array(ahora) - antes)[:, :3].max() < 0.4


def test_los_demas_planos_llevan_la_luz_de_su_escena():
    plano, cuadros = _otro_con_tabla()
    spec, escenas = cargar(ESLINGA), {"estudio": {"luz": LUZ}}
    for clave in ("mal", "bien", "error", "correcto", "otro-1", ""):
        assert AR._luz(spec, escenas, replace(plano, clave=clave, cuerpos=False), cuadros) is None
    # Si ya la alcanza, también.
    assert AR._luz(spec, {"estudio": {"luz": {**LUZ, "escala": 90.0}}}, plano, cuadros) is None
    # No toca la de la escena.
    AR._luz(spec, escenas, plano, cuadros)
    assert escenas == {"estudio": {"luz": LUZ}} and LUZ["escala"] == 25.8


def test_la_falla_y_el_bien_hecho_llevan_la_misma_luz_que_una_sola_eslinga():
    """Gabriel, 1 dic: «Sí, la misma luz» y «La C», las tres a 70, aunque lo que se mueve no llegue igual de lejos."""
    plano, cuadros = _otro_con_tabla()
    spec, escenas = cargar(ESLINGA), {"estudio": {"luz": LUZ}}
    otra = AR._luz(spec, escenas, plano, cuadros)
    assert otra == {**LUZ, "escala": 70.0}
    for clave in ("mal", "bien"):
        assert AR._luz(spec, escenas, replace(plano, clave=clave), cuadros) == otra
        assert AR._luz(spec, escenas, replace(plano, clave=clave), cuadros[-1:]) == otra
    # La de la escena no se abre si ya alcanza, aunque sea más chica que 70.
    assert AR._luz(spec, {"estudio": {"luz": {**LUZ, "escala": 50.0}}}, plano, cuadros) is None


def test_el_fondo_no_salta_en_el_corte_a_una_sola_eslinga():
    """Los puntos de la mesa que se ven arriba, a la izquierda, en el centro y a la derecha: en el último cuadro de
    «Bien» y en el primero de «Una sola eslinga», que se ve de más lejos (1 dic, del montaje de la previa)."""
    bien, sola = (np.column_stack([np.array(p, float), np.zeros(3)]) for p in (
        [(-50, 116), (19, 89), (88, 62)], [(-130, 258), (16, 197), (163, 136)]))
    arriba = np.tile([0.0, 0.0, 1.0], (3, 1))

    def queda(luz):
        """Lo que queda de la luz de un cuadro en el otro: la menor de las tres."""
        return (_lo_que_llega(luz, sola, arriba) / _lo_que_llega(luz, bien, arriba)).min()
    plano, cuadros = _otro_con_tabla()
    assert queda(AR._luz(cargar(ESLINGA), {"estudio": {"luz": LUZ}}, plano, cuadros)) > 0.5
    assert queda({**LUZ, "escala": 41.45}) < 0.05      # con la de antes, abierta lo justo, saltaba


def test_si_lo_que_se_mueve_no_cabe_la_luz_se_abre_mas():
    plano, cuadros = _otro_con_tabla()
    M = np.eye(4)
    M[0, 3] = -150.0
    lejos = [replace(c, cuerpos={"tablon": M @ c.cuerpos["tablon"]}) for c in cuadros]
    luz = AR._luz(cargar(ESLINGA), {"estudio": {"luz": LUZ}}, plano, lejos)
    P = np.vstack([CV.esquinas(cargar(ESLINGA), c.cuerpos["tablon"], "tablon") for c in lejos])
    assert luz["escala"] > 80
    assert np.hypot(*(P[:, :2] - LUZ["centro"]).T).max() == pytest.approx(luz["escala"] * AR.ALCANCE_LUZ, abs=0.02)


def test_la_luz_de_un_amarre_no_cambia():
    """Sus palos, de 40 d, ya quedan dentro de la mancha, también cuando giran."""
    escenas = {"estudio": {"luz": {"centro": [-0.5, -0.2], "escala": 17.93, "az": -1.8, "extension": 12.0}}}
    cuadros = [V.Cuadro(_cuerda(), 1, "usar", None, cuerpos={"palo-arriba": _giro((0, 0, 1), a)}) for a in (0.0, 0.3, 0.6)]
    plano = MO.Plano("errores", "estudio", "anima", 0, 3, cuerpos=True, clave="mal")
    assert AR._luz(cargar("amarre-cuadrado"), escenas, plano, cuadros) is None


def _montaje_de_dos(monkeypatch):
    """Un plano sin cuerpos que se mueven y «otro-1», seguidos, y un plano quieto al final que tampoco es de cuerpos."""
    plano, cuadros = _otro_con_tabla()
    n = len(cuadros)
    for c in cuadros:
        c.escena, c.camara = "estudio", V.toma(_cuerda(), 0.7, 0.0, 16 / 9)
    planos = [replace(plano, clave="correcto", cuerpos=False), replace(plano, desde=n, hasta=2 * n),
              MO.Plano("pasos", "estudio", "pasos", 2 * n, 3 * n)]
    sueltos = [replace(c, cuerpos=None) for c in cuadros]
    mo = SimpleNamespace(formato="previa", planos=planos, cuadros=[*cuadros, *cuadros, *sueltos], quietos={}, h=0.2)
    info = {"estudio": {"luz": LUZ, "base": "b"}}
    monkeypatch.setattr(AR, "info_escena", lambda *a: dict(info["estudio"]))
    monkeypatch.setattr("nudos.aspecto.focos", lambda lista, fps: [1.0] * len(lista))
    return SimpleNamespace(spec=cargar(ESLINGA)), mo, info, n


def test_la_luz_abierta_cambia_la_clave_de_su_plano_y_de_ninguno_mas(monkeypatch):
    modelo, mo, _, n = _montaje_de_dos(monkeypatch)
    con, _, escenas = AR.rutas(modelo, mo, [], AR.Path("x"))
    # La de los demás es la de siempre: la base de su plano, sin nada de la luz.
    for k in (0, 2):
        i = mo.planos[k].desde
        c, lista = mo.cuadros[i], mo.cuadros[i:i + n]
        base = AR._base_cuadro(AR._base_plano(escenas, mo.planos[k]), c)
        assert con[i].stem == "r-" + V._clave(c, mo.h, False, "previa", base, 1.0, V.velocidad_vista(lista, 0, 30, mo.h))
    monkeypatch.setattr(AR, "_luz", lambda *a: None)
    sin, _, _ = AR.rutas(modelo, mo, [], AR.Path("x"))
    assert con[:n] == sin[:n] and con[2 * n:] == sin[2 * n:]
    assert not set(con[n:2 * n]) & set(sin[n:2 * n])
    # Sin la luz, los dos planos, que aquí son iguales, comparten sus renders; con ella, no.
    assert sin[:n] == sin[n:2 * n] and not set(con[:n]) & set(con[n:2 * n])
    # Y otra escala es otra clave.
    monkeypatch.undo()
    modelo, mo, _, n = _montaje_de_dos(monkeypatch)
    monkeypatch.setattr(AR, "LUZ_ABIERTA", 60.0)
    assert not set(AR.rutas(modelo, mo, [], AR.Path("x"))[0][n:2 * n]) & set(con[n:2 * n])


def test_cada_plano_se_dibuja_con_su_luz(monkeypatch):
    modelo, mo, info, n = _montaje_de_dos(monkeypatch)
    rr, quietos, escenas = AR.rutas(modelo, mo, [], AR.Path("x"))
    dados = []
    monkeypatch.setattr(AR, "cuantos_blender", lambda *a: 1)
    monkeypatch.setattr(AR, "blender", lambda pend, i, *a, **k: dados.append(([p[0] for p in pend], i["luz"])))
    monkeypatch.setattr(AR, "_dibujar_practica", lambda *a: None)
    modelo.spec = replace(modelo.spec)
    AR._dibujar_lo_que_falta(modelo, mo, [], rr, quietos, escenas, set(rr), lambda *_: None, {"error": None})
    assert [luz["escala"] for _, luz in dados][0] == LUZ["escala"] == dados[2][1]["escala"]
    assert dados[1][1] == AR._luz(modelo.spec, escenas, mo.planos[1], mo.cuadros[n:2 * n]) and dados[1][1]["escala"] > 40
    assert [set(r) for r, _ in dados] == [set(rr[:n]), set(rr[n:2 * n]), set(rr[2 * n:])]
    assert escenas["estudio"]["luz"] == LUZ
    # Dos planos seguidos con la misma luz siguen yendo en un solo lote.
    monkeypatch.setattr(AR, "_luz", lambda *a: None)
    dados.clear()
    AR._dibujar_lo_que_falta(modelo, mo, [], rr, quietos, escenas, set(rr), lambda *_: None, {"error": None})
    assert len(dados) == 2


def test_el_cuadro_que_se_manda_a_blender_lleva_sus_cuerpos(monkeypatch, tmp_path):
    """Lo que recibe Blender y quien prepara las mallas: la matriz de cada cuerpo en cada cuadro."""
    import io
    from concurrent.futures import Future

    from nudos import blender as B
    M = _giro((0, 0, 1), 7.0)
    dado = []

    class Grupo:
        def __init__(self, *a, **k):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def submit(self, f, *a):
            dado.append(a)
            fut = Future()
            fut.set_result(None)
            return fut

    lotes = []

    class Proceso:
        def __init__(self, orden, **k):
            lote = json.loads(Path(orden[orden.index("--lote") + 1]).read_text(encoding="utf-8"))
            lotes.append((lote, json.loads(Path(lote["escena"]).read_text(encoding="utf-8"))))
            for t in lote["trabajos"]:
                Path(t["salida"]).write_bytes(b"png")
            self.stdout = io.StringIO("".join(f"listo: {k} en 0.1 s\n" for k in range(len(lote["trabajos"]))))

        def poll(self):
            return None

        def wait(self):
            return 0

        def kill(self):
            pass

    monkeypatch.setattr("concurrent.futures.ProcessPoolExecutor", Grupo)
    monkeypatch.setattr(AR.subprocess, "Popen", Proceso)
    monkeypatch.setattr(B, "ejecutable", lambda: "blender")
    cam = V.toma(_cuerda(), 0.7, 0.0, 16 / 9)
    cuadros = [V.Cuadro(_cuerda(), 1, "usar", None, camara=cam, cuerpos={"palo-arriba": M}),
               V.Cuadro(_cuerda(), 1, "pausa", None, camara=cam)]
    pend = [(tmp_path / f"{k}.png", c, cuadros, k, 40.0) for k, c in enumerate(cuadros)]
    info = {"mesa": {}, "fondo": {}, "luz": {}, "ajustes": {}, "motor": "BLENDER_EEVEE", "aspecto": {}, "estilo": "real",
            "resaltado": "real-ambar"}
    ms = CV.mallas(cargar(AMARRE))
    AR.blender(pend, info, (64, 36), FPS, 8, 0.5, True, ms, lambda *a: None, "prueba")
    (lote, escena), = lotes
    assert [m.get("cuerpo") for m in escena["mallas"]] == ["palo-abajo", "palo-arriba"]
    uno, dos = lote["trabajos"]
    assert np.allclose(uno["cuerpos"]["palo-arriba"], M) and dos["cuerpos"] == {}
    assert np.allclose(dado[0][-1]["palo-arriba"], M) and dado[1][-1] is None
    assert (tmp_path / "0.png").exists()


def test_el_guion_de_blender_mueve_cada_cuerpo_por_su_nombre():
    """render/blender/video.py no se puede correr sin Blender: que pida el nombre que le pone
    `aspecto.anfitrion` y mueva los objetos con la matriz del cuadro, antes de dibujarlo."""
    raiz = Path(AR.__file__).resolve().parent.parent / "render" / "blender"
    video, aspecto = ((raiz / f).read_text(encoding="utf-8") for f in ("video.py", "aspecto.py"))
    ast.parse(video), ast.parse(aspecto)
    assert 'ob["cuerpo"] = m["cuerpo"]' in aspecto and "cuerpos.setdefault(ob[\"cuerpo\"], []).append(ob)" in video
    mueve, dibuja = video.index("ob.matrix_world = Matrix(M)"), video.index('seg.dibujar(escena, lote["trabajos"], poner)')
    assert video.index("def poner(t):") < video.index('t.get("cuerpos")') < mueve < dibuja and "from mathutils import Matrix" in video


def test_el_motor_arma_los_usos_que_el_video_ya_sabe_mostrar():
    assert set(V.USOS_DEL_MOTOR) == {"tirar-del-firme", *F.USOS}
    for slug in ("as-de-guia", ESLINGA, AMARRE):
        assert cargar(slug).error.uso in V.USOS_DEL_MOTOR


def test_lo_que_se_oye_de_una_falla_es_la_cuerda_contra_su_cuerpo():
    ms = CV.mallas(cargar(AMARRE))
    p = MO.Plano("errores", "estudio", "anima", 0, 10, utileria=ms, cuerpos=True)
    c = V.Cuadro(_cuerda(), 1, "usar", None, cuerpos={"palo-arriba": np.eye(4)})
    assert [m["cuerpo"] for m in AR._para_oir([], p, c)] == ["palo-arriba"]
    # En el marco del cuerpo, y donde lo puso el motor aunque se vea en otro lugar.
    M = np.eye(4)
    M[2, 3] = 5.0
    v = AR._Visto(_cuerda(), "usar", {"pos": [0.0, 0.0, 9.0], "target": [0.0, 0.0, 0.0]})
    assert np.allclose(AR._oida(v, replace(c, en_el_motor={"palo-arriba": M}))[0], _cuerda() - [0.0, 0.0, 5.0])
    assert np.allclose(AR._oida(v, c)[0], _cuerda()) and AR._oida(v, replace(c, cuerpos=None))[0] is v.X
    quieto = MO.Plano("errores", "estudio", "anima", 0, 10)
    assert AR._para_oir([{"rol": "madera"}], quieto, replace(c, cuerpos=None)) == [{"rol": "madera"}]




# --------------------------------------------------------------------------
# La pose del error, guardada (la mejora 32)
# --------------------------------------------------------------------------
@pytest.fixture
def pose_contada(tmp_path, monkeypatch):
    """`pose_error` de verdad, contando cuántas veces se arma, con los cuadros en una carpeta aparte y el caché encendido
    (conftest lo apaga en las pruebas que parchan)."""
    from nudos import animar as AN
    monkeypatch.setenv("NUDOS_CUADROS", str(tmp_path))
    monkeypatch.delenv("NUDOS_SIN_CACHE", raising=False)
    de_verdad, veces = AN.pose_error, []

    def contada(modelo):
        veces.append(modelo.spec.slug)
        return de_verdad(modelo)
    monkeypatch.setattr(AN, "pose_error", contada)
    return veces, de_verdad


def test_la_pose_del_error_se_guarda_y_no_se_arma_otra_vez(pose_contada, modelo_as_de_guia, tmp_path):
    veces, de_verdad = pose_contada
    _, E = de_verdad(modelo_as_de_guia)
    a = V.pose_error_guardada(modelo_as_de_guia)
    assert veces == ["as-de-guia"] and (tmp_path / "as-de-guia" / "pose-error.npz").exists()
    b = V.pose_error_guardada(modelo_as_de_guia)
    assert veces == ["as-de-guia"]
    # Los mismos bytes que pose_error: la huella del error no cambia.
    for puntos, resaltado in (a, b):
        assert np.ascontiguousarray(puntos, np.float64).tobytes() == np.ascontiguousarray(E.puntos, np.float64).tobytes()
        assert resaltado == (None if E.resaltado is None else json.loads(json.dumps(list(E.resaltado), default=str)))


def test_la_huella_del_error_es_la_de_antes(pose_contada, modelo_as_de_guia):
    from nudos.animar import poses_atado
    _, de_verdad = pose_contada
    m = modelo_as_de_guia
    _, E = de_verdad(m)
    antes = V._huella(*[p.puntos for p in poses_atado(m)], E.puntos, str(m.spec.error), V.codigo_atar())
    if m.spec.error.uso in F.USOS:
        antes = V._huella(antes, V._codigo(*V.CODIGO_FALLAS))
    for _ in range(2):          # armada y guardada
        assert V.huella_errores(m)[0] == antes


def test_con_otro_codigo_del_atado_se_arma_otra_vez(pose_contada, modelo_as_de_guia, monkeypatch):
    veces, _ = pose_contada
    V.pose_error_guardada(modelo_as_de_guia)
    monkeypatch.setattr(V, "codigo_atar", lambda: "otro")
    V.pose_error_guardada(modelo_as_de_guia)
    V.pose_error_guardada(modelo_as_de_guia)
    assert len(veces) == 2


def test_un_archivo_danado_se_arma_otra_vez(pose_contada, modelo_as_de_guia, tmp_path):
    veces, _ = pose_contada
    ruta = tmp_path / "as-de-guia" / "pose-error.npz"
    ruta.parent.mkdir(parents=True)
    ruta.write_bytes(b"a medias")
    a = V.pose_error_guardada(modelo_as_de_guia)
    assert len(veces) == 1 and a is not None
    V.pose_error_guardada(modelo_as_de_guia)
    assert len(veces) == 1


def test_sin_el_cache_ni_lee_ni_escribe(pose_contada, modelo_as_de_guia, tmp_path, monkeypatch):
    veces, _ = pose_contada
    monkeypatch.setenv("NUDOS_SIN_CACHE", "1")
    V.pose_error_guardada(modelo_as_de_guia)
    V.pose_error_guardada(modelo_as_de_guia)
    assert len(veces) == 2 and not (tmp_path / "as-de-guia" / "pose-error.npz").exists()


def test_si_el_error_no_se_traza_no_se_guarda_nada(pose_contada, modelo_as_de_guia, tmp_path, monkeypatch):
    from nudos import animar as AN
    from nudos.libre import TrazadoError

    def no(modelo):
        raise TrazadoError("no se traza")
    monkeypatch.setattr(AN, "pose_error", no)
    assert V.pose_error_guardada(modelo_as_de_guia) is None
    assert V.huella_errores(modelo_as_de_guia) is None
    assert not (tmp_path / "as-de-guia" / "pose-error.npz").exists()


def test_errores_toma_lo_guardado_sin_armar_la_pose(pose_contada, modelo_as_de_guia, tmp_path):
    """Un error guardado con la huella de antes se lee sin armar la pose otra vez."""
    veces, _ = pose_contada
    huella, resaltado = V.huella_errores(modelo_as_de_guia)
    d = tmp_path / "as-de-guia"
    X = np.zeros((4, 3), np.float32)
    np.savez_compressed(d / "errores.npz", **{f"{n}0": X for n in ("error", "terminar", "mal", "bien")})
    (d / "errores.json").write_text(json.dumps({"huella": huella, "cuadros": {n: 1 for n in ("error", "terminar", "mal", "bien")},
                                                "resaltado": resaltado, "utileria": [], "solido": None}), encoding="utf-8")
    e = V.errores(modelo_as_de_guia, solo_guardado=True)
    assert e is not None and len(e.error) == 1 and veces == ["as-de-guia"]
