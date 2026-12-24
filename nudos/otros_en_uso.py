"""Los «otros errores» que van animados y no salen de la falla del error principal (Gabriel, 23 dic: «Quietos, menos los 7»). En los tres primeros,
el principal se ve quieto; en el redondo, también va animado.

Cada uno se ata con el motor, se usa como dice su `falla` y se compara con el nudo bien hecho, usado igual:

- **El tensor, «Soltar el chicote»**: el firme tira con la carga y una mano sostiene el chicote; a los SUELTA s se abre. La cuerda corre y el firme
  cede. Bien hecho, la mano no se abre.
- **El fugitivo, «Los senos cambiados»**: es el mismo nudo con el firme y el chicote al revés. Primero se tira del chicote, y aguanta; después del
  firme, y se deshace. Bien hecho, aguanta el tirón del firme.
- **La eslinga de barril, «La cuerda fuera del centro de la base»**: la cuerda y sus dos asas, corridas CORRIDA d hacia un lado. Dos manos levantan el
  balde y se inclina. Por el centro sube derecho. Con 2,0 d se inclinaba 39° y se salía a los 3,3 s, y el texto solo dice que se inclina.
- **El amarre redondo, «Un solo amarre para alargar un palo»**: el amarre bien hecho, uno solo, en dos palos largos. Una mano levanta la punta de uno,
  y giran como una tijera. Con los palos de la ficha, de 30 d, giran 6,8° y no llegan a GIRA; con los largos, 13,9°. Este no se compara con el
  bien hecho: serían dos amarres, y el motor de los palos mueve una sola cuerda (la gestora, 24 dic).

El ballestrinque doble va quieto: en el motor, con las vueltas del lado equivocado aguanta más que el bien hecho (24 dic). Quien los pide
es `video.errores`. Este archivo no lo importa `animar`, así que no cambia la huella del atado.

Unidades: diámetros (8 mm), newtons y segundos.
"""
from __future__ import annotations

import json
import math

import numpy as np

from . import en_su_poste as E
from . import palos_en_uso
from .anfitrion import solido
from .dos_manos import NUNCA, ManoATurnos, del_chicote
from .fisica import usar as U
from .fisica.usar import FPS, TOMA_FIRME, Mano, Usado

SUELTA, DURA = 3.0, 8.0             # s: cuándo se abre la mano que sostiene el chicote del tensor, y lo que dura su uso
CEDE, NO_CEDE = 5.0, 1.0            # d: lo menos que cede el firme desde ahí, con el chicote suelto, y lo más, sostenido
QUIETA = 1e-6                       # d/s: la mano que sostiene. No puede ser cero: `ManoATurnos` se abre al final de su recorrido
CORTO = 8.0                         # d: lo que queda del chicote del fugitivo desde el poste, con los senos cambiados
SE_VE_SUELTO = 0.3                  # s: lo que se ve la cuerda después de que ya no hay nudo
A_LA_IZQUIERDA = -5.0               # d: dónde va ese nudo en el poste. Al deshacerse, la cuerda corre a la derecha, y desde el lugar de la ficha
                                    # se apoyaba 3 d más allá de la punta que se dibuja
CORRIDA = 1.5                       # d: lo que la cuerda pasa del centro de la base: 1,2 cm en la lata de 10 cm de la ficha
PESO, FUERZA_BALDE = 20.0, 20.0     # N: el balde, y lo más que tira cada mano
SUBE, LEVANTA = 3.0, 5.0            # d y s: cuándo se detienen las manos y lo que dura. Ya se inclinó; más arriba, la cámara tiene que alejarse
SE_INCLINA, DERECHO = 20.0, 2.0     # grados: lo menos que se inclina con la cuerda corrida, y lo más con ella por el centro
PALO, EMPUJA_A = 57.0, 38.0         # d: lo que miden los palos que se alargan y, desde el amarre, dónde empuja la mano
GIRA = 10.0                         # grados: lo menos que giran uno contra el otro


def _aparte(X) -> tuple[np.ndarray, np.ndarray]:
    return np.asarray(X, float), np.array([0.0, 0.0, E.ALZA])


def _poste_alzado(anfitrion, largo: float = E.LARGO):
    """El poste de `en_su_poste.tirar`: alzado, para que la mesa no apriete la cuerda, y más largo."""
    p = solido(anfitrion)
    p.zc += E.ALZA
    p.desde, p.hasta = p.desde - largo, p.hasta + largo
    return p


def _recta(p, d, largo: float = 60.0) -> np.ndarray:
    d = np.asarray(d, float) * (1.0, 1.0, 0.0)
    return np.array([p, p + largo * d / np.linalg.norm(d)])


# --------------------------------------------------------------------------
# El tensor
# --------------------------------------------------------------------------
def tensor(X, anfitrion, suelta: float = SUELTA) -> Usado:
    """El tensor apretado X con la carga en el firme. Una mano sostiene el chicote y se abre a los `suelta` s (math.inf: nunca)."""
    X, alza = _aparte(X)
    n, k = len(X), TOMA_FIRME
    al_firme, al_chicote = X[0] - X[15], X[-1] - X[-15]
    firme = ManoATurnos(np.arange(k), al_firme, U.VEL_MANO, E.FUERZA, 40.0, puntos=_recta(X[:k].mean(axis=0) + alza, al_firme))
    chicote = ManoATurnos(np.arange(n - k, n), al_chicote, QUIETA, 2 * E.FUERZA, math.inf,
                          puntos=_recta(X[-k:].mean(axis=0) + alza, al_chicote), suelta=suelta)
    antes, U.DETENIDA = U.DETENIDA, NUNCA       # sostenido, el firme se detiene: el uso sigue
    try:
        with E._sigue_y_con_poco_aire():
            u = U.usar(X + alza, [firme, chicote], _poste_alzado(anfitrion, 6.0), maximo=DURA)
    finally:
        U.DETENIDA = antes
    Xs = [x - alza for x in u.X]
    q = min(round(SUELTA * FPS), len(Xs) - 1)
    cede = float(np.linalg.norm(Xs[-1][1] - Xs[q][1]))
    return Usado(Xs, [[m - alza for m in ms] for ms in u.manos], None, {"cargar": (0, q), "soltar": (q, len(Xs) - 1)}, list(u.fallas),
                 {**u.medidas, "cede": round(cede, 1)})


def uso_del_tensor(X, anfitrion) -> Usado:
    mal, bien = tensor(X, anfitrion), tensor(X, anfitrion, math.inf)
    if mal.medidas["cede"] < CEDE:
        mal.fallas.append(f"con el chicote suelto, el firme no se afloja ({mal.medidas}): la falla no se ve")
    if bien.medidas["cede"] > NO_CEDE or bien.fallas:
        mal.fallas.append(f"con el chicote sostenido, el firme cede ({bien.medidas}, {bien.fallas})")
    mal.medidas["bien"] = bien.medidas
    return mal


# --------------------------------------------------------------------------
# El fugitivo
# --------------------------------------------------------------------------
def senos_cambiados(X, anfitrion) -> np.ndarray:
    """El fugitivo X con el segundo seno del chicote y el tercero del firme: el mismo nudo con sus dos extremos al revés. El chicote
    queda de CORTO d desde el poste, y lo que se le quita alarga el firme, derecho. Son los mismos nodos."""
    Y = np.asarray(X, float)[::-1]
    h = float(np.linalg.norm(np.diff(Y, axis=0), axis=1).mean())
    fin = min(len(Y), int(E.en_el_poste(Y, solido(anfitrion))[-1]) + int(CORTO / h))
    d = (Y[0] - Y[5]) * (1.0, 1.0, 0.0)
    nuevos = Y[0] + d / np.linalg.norm(d) * h * np.arange(len(Y) - fin, 0, -1)[:, None]
    return np.vstack([nuevos, Y[:fin]])


def fugitivo_cambiado(X, anfitrion) -> Usado:
    """Con los senos cambiados: se tira del chicote, con el firme en su lugar, y aguanta; después del firme, y se deshace."""
    from . import tira_del_chicote as T
    X, alza = _aparte(X)
    k, al_firme = TOMA_FIRME, X[0] - X[8]
    fijo = ManoATurnos(np.arange(k), al_firme, QUIETA, E.FUERZA, math.inf, puntos=_recta(X[:k].mean(axis=0) + alza, al_firme))
    with E._sigue_y_con_poco_aire():
        uno = U.usar(X + alza, [del_chicote(X + alza, T.afuera(X + alza)), fijo], _poste_alzado(anfitrion), maximo=E.MAXIMO)
    Xs = [x - alza for x in uno.X]
    fallas = list(uno.fallas)
    if uno.medidas["termina"] != "detenida":
        fallas.append(f"con los senos cambiados, el chicote no aguanta el tirón ({uno.medidas})")
    dos = E.tirar(Xs[-1], anfitrion)
    s = T.suelto(dos.X, float(np.linalg.norm(np.diff(X, axis=0), axis=1).mean()))
    if s is None:
        fallas.append(f"con los senos cambiados, el firme no deshace el nudo ({dos.medidas}): la falla no se ve")
    else:
        dos = T._hasta(dos, s + round(SE_VE_SUELTO * FPS), anfitrion, deshecho=round(s / FPS, 2))
    a = len(Xs) - 1
    return Usado(Xs + dos.X[1:], [[m - alza for m in ms] for ms in uno.manos] + dos.manos[1:], None, {"chicote": (0, a), "firme": (a, a + len(dos.X) - 1)},
                 fallas + dos.fallas, {"chicote": uno.medidas, "firme": dos.medidas})


def uso_del_fugitivo(X, anfitrion) -> Usado:
    mal, bien = fugitivo_cambiado(senos_cambiados(X, anfitrion) + (A_LA_IZQUIERDA, 0.0, 0.0), anfitrion), E.tirar(X, anfitrion)
    if bien.medidas["termina"] != "detenida" or bien.fallas:
        mal.fallas.append(f"bien hecho, el nudo no aguantó el tirón del firme ({bien.medidas}, {bien.fallas})")
    mal.medidas["bien"] = bien.medidas
    return mal


# --------------------------------------------------------------------------
# La eslinga de barril
# --------------------------------------------------------------------------
def eslinga_corrida(spec, corrida: float = CORRIDA) -> np.ndarray:
    """El último paso con la cuerda a `corrida` d del centro de la base (0: por el centro). Las asas se corren con ella: a cada lado, asin(corrida /
    radio) hacia atrás y a la izquierda. El anillo se reparte entre las dos."""
    import yaml

    from . import SPECS, otros
    from .libre import construir_paso
    b, paso = spec.anfitrion, spec.pasos[-1]
    gira = math.degrees(math.asin(corrida / b.radio))
    lugares, corridos = [-85, -35, 95, 160, 275, 325], [-85 - gira, -35 - gira, 95 + gira, 160 + gira, 275 - gira, 325 - gira]   # las asas: 305° y 125°
    f = lambda t: float(np.interp(t, lugares, corridos))   # noqa: E731

    def tapa(q):
        t = math.degrees(math.atan2(q[0], -q[1]))
        t = math.radians(f(t if t > lugares[0] else t + 360))
        return [round(math.hypot(*q) * math.sin(t), 3), round(-math.hypot(*q) * math.cos(t), 3)]
    datos = yaml.safe_load((SPECS / f"{spec.slug}.yaml").read_text(encoding="utf-8"))
    seg = {}
    for nombre, v in datos["segmentos"].items():
        if isinstance(v, dict):
            seg[nombre] = {"barril": [[round(f(t), 2), z] for t, z in v["barril"]]} if "barril" in v else {"tapa": [tapa(q) for q in v["tapa"]]}
    mitad = np.array(datos["segmentos"]["bajo"][-1], float)
    lado = np.array([-mitad[1], mitad[0]]) / np.linalg.norm(mitad) * corrida
    seg["bajo"] = [[round(float(c), 3) for c in lado + s * mitad] for s in (-1, 0, 1)]
    crudo = datos["pasos"][-1]
    d = {"trazado": crudo["trazado"], "secuencia": crudo["secuencia"], "segmentos": seg}
    r = construir_paso(otros._trazado(spec, paso.n, d, b, lambda m: ValueError(f"{spec.slug}: {m}")), b)
    return np.asarray(r.puntos, float)


def levantar(X, anfitrion) -> Usado:
    """Las dos puntas de la eslinga levantan el balde, suelto y con su peso: el uso de D:/nudos/no-atan/barril/levanta.py, sin su empujón."""
    from .barril import Ligero
    from .fallas import ADENTRO, _usado
    from .fisica.cuerpos import ARRANCA, Cuerpo, comprobar, inercia_cilindro, mover
    from .fisica.integrador import GRAVEDAD
    from .spec import BASE_BARRIL
    X, n = np.asarray(X, float), len(X)
    b = Ligero(anfitrion)
    malla, = b.mallas_motor(ADENTRO)
    zc = BASE_BARRIL + b.alto / 2
    a = np.radians(np.arange(0, 360, 30.0))
    pie = np.column_stack([b.fondo * np.cos(a), b.fondo * np.sin(a), np.full(len(a), BASE_BARRIL)])
    c = Cuerpo(malla, PESO, inercia_cilindro(PESO * 0.008 / GRAVEDAD, b.radio, b.alto, 2), (0.0, 0.0, zc), apoyos=pie, suelo=BASE_BARRIL)
    manos = [Mano(k, (0.0, 0.0, 1.0), 10.0, FUERZA_BALDE, 60.0) for k in (np.arange(TOMA_FIRME), np.arange(n - TOMA_FIRME, n))]
    sube = lambda M: float((M @ (0.0, 0.0, zc, 1.0))[2] - zc)   # noqa: E731
    m = mover(X, [c], round(LEVANTA * FPS), manos=manos, mesa=0.0, fuerza=2 * FUERZA_BALDE, arranca=ARRANCA,
              frenar=lambda i, x, cs: sube(cs[0].matriz) >= SUBE)
    M = m.matrices[0]
    inclina = [math.degrees(math.acos(np.clip(k[2, 2], -1, 1))) for k in M]
    sale = next((i for i, (x, k) in enumerate(zip(m.X, M)) if ((x - k[:3, 3]) @ k[:3, :3])[:, 2].min() >= BASE_BARRIL), None)
    medidas = {"sube": round(sube(M[-1]), 2), "inclina": round(inclina[-1], 1), "inclina_max": round(max(inclina), 1),
               "sale": None if sale is None else round(sale / FPS, 2)}
    return _usado(m, c, "balde", {"levantar": (0, len(m.X) - 1)}, medidas, comprobar(m, [c], mesa=0.0))


def uso_de_la_eslinga(X, anfitrion, spec) -> Usado:
    """La cuerda corrida, con los nodos de la del video, X."""
    from .fisica.calidad import largo
    mal, bien = (eslinga_corrida(spec, d) for d in (CORRIDA, 0.0))
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(mal, axis=0), axis=1))]
    q = np.linspace(0.0, largo(mal), len(X))
    mal = np.column_stack([np.interp(q, s, mal[:, i]) for i in range(3)])
    um, ub = levantar(mal, anfitrion), levantar(bien, anfitrion)
    if um.medidas["inclina"] < SE_INCLINA or um.medidas["sale"] is not None:
        um.fallas.append(f"con la cuerda fuera del centro, el balde no se inclina o se sale ({um.medidas})")
    if ub.medidas["inclina_max"] > DERECHO or ub.medidas["sale"] is not None or ub.fallas:
        um.fallas.append(f"con la cuerda por el centro, el balde no sube derecho ({ub.medidas}, {ub.fallas})")
    um.medidas["bien"] = ub.medidas
    return um


# --------------------------------------------------------------------------
# El amarre redondo: un solo amarre para alargar un palo
# --------------------------------------------------------------------------
def palos_largos(anfitrion) -> list[dict]:
    """Los dos palos que se alargan, para dibujarlos, como `palos_en_uso.cuerpos_de`. Se juntan en lo que miden los de la ficha, con el amarre en el medio, y
    sobresalen uno para cada lado. Así `palos_en_uso.apoyado` vale también para ellos."""
    p = palos_en_uso._palos(anfitrion)
    desde = (-p.largo / 2, p.largo / 2 - PALO)
    return [{"nombre": f"palo-largo-{i}", "a": [x, y, p.zc], "b": [x + PALO, y, p.zc], "r": p.radio, "entero": True}
            for i, (x, y) in enumerate(zip(desde, p.ys), 1)]


def sobre_la_mesa(anfitrion, M) -> dict:
    """Los dos palos largos cuando el de atrás giró M, sin que ninguno atraviese la mesa: quedan apoyados en las puntas de la parte en que se juntan."""
    p = palos_en_uso._palos(anfitrion)
    T = np.array([palos_en_uso.apoyado(p, m) for m in M])
    return {"palo-largo-1": T, "palo-largo-2": T @ M}


def uso_del_redondo(X, anfitrion) -> Usado:
    """El amarre X, el bien hecho, con sus vueltas tensas: una mano levanta la punta del palo de atrás. El motor lo mueve sin mesa, como al trípode."""
    from . import fallas as F
    from .fisica.contacto import EPS_ROCE, cilindro
    from .fisica.cuerpos import ARRANCA, Cuerpo, Empuje, comprobar, inercia_cilindro, mover
    from .fisica.integrador import GRAVEDAD
    X, p = np.asarray(X, float), palos_en_uso._palos(anfitrion)
    y, atras = p.ys[1], palos_largos(anfitrion)[1]
    mano = Empuje((-EMPUJA_A, y, p.zc), (0.0, 0.0, 1.0), F.VEL_EMPUJE, F.FUERZA_EMPUJE, recorrido=16.0, desde=F.EMPUJA[0])
    peso = F._peso(math.pi * p.radio ** 2 * PALO)
    malla = lambda i, largo: cilindro((0.0, p.ys[i], p.zc), (1, 0, 0), p.radio - F.ADENTRO, largo, lados=64, anillos=41)   # noqa: E731
    c = Cuerpo(malla(1, F.MALLA_PALO), peso, inercia_cilindro(peso * F.D / GRAVEDAD, p.radio, PALO, 0), np.mean([atras["a"], atras["b"]], axis=0),
               corre=[(1.0, 0.0, 0.0), (0.0, 0.0, 1.0)], gira=[(0.0, 1.0, 0.0)], empujes=[mano], freno=0.05)
    quieto = [malla(0, p.largo)]
    with palos_en_uso.con_su_forma():
        m = mover(X, [c], round(F.TOTAL_EMPUJE * FPS), manos=palos_en_uso.puntas(X), quietos=quieto, mesa=None, fuerza=F.FUERZA_CONTACTO,
                  eps_roce=EPS_ROCE, largos=palos_en_uso.tensos(X, p, F.TENSION_AMARRE), arranca=ARRANCA)
    M, k = np.asarray(m.matrices[0], float), round(F.EMPUJA[0] * FPS)
    gira = np.degrees(np.unwrap(np.arctan2(M[k:, 2, 0], M[k:, 0, 0])))
    medidas = {"gira": round(float(abs(gira[-1] - gira[0])), 1), "gira_max": round(float(np.abs(gira - gira[0]).max()), 1)}
    u = F._usado(m, c, "palo-largo-2", {"quieto": (0, k), "empujar": (k, len(m.X) - 1)}, medidas, comprobar(m, [c], quieto))
    if u.medidas["gira_max"] < GIRA:
        u.fallas.append(f"con un solo amarre, los palos no giran ({u.medidas}): la falla no se ve")
    mov = sobre_la_mesa(anfitrion, M)
    X = [x @ T[:3, :3].T + T[:3, 3] for x, T in zip(np.asarray(u.X, float), mov["palo-largo-1"])]
    return Usado(X, [], None, u.fases, u.fallas, u.medidas, movimientos=mov)


# --------------------------------------------------------------------------
# Lo que pide el video
# --------------------------------------------------------------------------
USOS = {"tensor": ("Soltar el chicote", lambda X, s: uso_del_tensor(X, s.anfitrion)),
        "fugitivo": ("Los senos cambiados", lambda X, s: uso_del_fugitivo(X, s.anfitrion)),
        "eslinga-de-barril": ("La cuerda fuera del centro de la base", lambda X, s: uso_de_la_eslinga(X, s.anfitrion, s)),
        "amarre-redondo": ("Un solo amarre para alargar un palo", lambda X, s: uso_del_redondo(X, s.anfitrion))}
CODIGO = ("nudos/otros_en_uso.py", "nudos/en_su_poste.py", "nudos/dos_manos.py", "nudos/tira_del_chicote.py", "nudos/otros.py")


def clave(spec) -> str | None:
    """El id del otro error que se anima aquí, por su lugar en la especificación (`otro-1`…), como en `Errores.otras`."""
    titulo = USOS[spec.slug][0] if spec.slug in USOS else None
    return next((f"otro-{i}" for i, o in enumerate(spec.error.otros if spec.error else (), 1) if o.titulo == titulo), None)


def atado(modelo, rehacer: bool = False, solo_guardado: bool = False) -> Usado | None:
    """El otro error animado del nudo, desde lo guardado (`otros.npz`, junto a su atado) si la huella coincide: la del nudo apretado, la
    especificación y el código. None si el nudo no lleva uno o, con `solo_guardado`, si no está atado. Toma de 5 a 10 min."""
    from .tira_del_chicote import apretado
    from .video import CODIGO_FALLAS, VideoError, _codigo, _huella, carpeta_cuadros, codigo_atar
    spec = modelo.spec
    if clave(spec) is None:
        return None
    # El redondo sale del mismo amarre que su error principal, y lleva el código de los palos en su huella.
    palos = palos_en_uso.va_aqui(spec)
    X = palos_en_uso.bien_hecho(modelo) if palos else apretado(modelo)
    huella = _huella(X, str(spec.error), codigo_atar(), _codigo(*CODIGO, *CODIGO_FALLAS, *(("nudos/palos_en_uso.py",) if palos else ())))
    npz, ficha = (carpeta_cuadros(spec.slug) / f"otros.{x}" for x in ("npz", "json"))
    if not rehacer and npz.exists() and ficha.exists():
        info = json.loads(ficha.read_text(encoding="utf-8"))
        if info["huella"] == huella:
            with np.load(npz) as z:
                return Usado(list(z["X"].astype(float)), [], None, {k: tuple(v) for k, v in info["fases"].items()}, [], info["medidas"],
                             movimientos={k[4:]: z[k].astype(float) for k in z.files if k.startswith("mov-")})
    if solo_guardado:
        return None
    u = USOS[spec.slug][1](X, spec)
    if u.fallas:
        raise VideoError(f"{spec.slug}: el otro error tiene fallas con el motor:\n  " + "\n  ".join(u.fallas))
    npz.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(npz, X=np.asarray(u.X, np.float32), **{f"mov-{k}": np.asarray(M, np.float32) for k, M in u.movimientos.items()})
    ficha.write_text(json.dumps({"huella": huella, "clave": clave(spec), "fases": u.fases, "medidas": u.medidas}, indent=1, ensure_ascii=False,
                                default=str), encoding="utf-8")
    return atado(modelo)
