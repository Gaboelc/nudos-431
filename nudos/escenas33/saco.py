"""«En la práctica» del constrictor: la boca del saco de arroz, en la cocina (`saco-de-arroz`).

Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos y el apretado,** en la boca fruncida del saco: el atado del video puesto con la matriz de la copia del
   lugar (`lugares.cocina`: el poste de la ficha a lo largo de la boca, hacia arriba). El firme cuelga del nudo
   (`colgada`) sobre el saco, sin entrar en él (`sobre_el_saco`); el chicote, que mueve la mano, va como en el atado
   y cae igual al soltarlo, en `ESPERA`. `puesto.caer` no sirve aquí: el firme sale hacia arriba, por la boca, y un
   tramo que apunta justo hacia arriba no tiene para qué lado caer (sus vecinos se doblaban para lados distintos).
2. **Levantar** (la pieza 3, `levantar`): una mano toma la tela por encima del nudo y sube el saco `SUBE` d en `SUBIR`
   s, corriéndolo `LADO` d hacia quien ata; el saco cuelga de la mano y se mece un poco; lo tiene `ARRIBA` s y lo
   vuelve a dejar donde estaba, en `BAJAR` s. El nudo y sus puntas van con él. Vuelve al suelo porque las tomas que
   siguen («saco-cerca», la boca de cerca, y «saco-lejos») miran donde está el saco en el lugar: arriba, la de cerca
   quedaba dentro de él. Así la escena termina en la copia del lugar.

La pieza: la cuerda entera en `X` (los mismos nodos en todos los cuadros) y el saco en `movimientos["saco"]`.
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from .levantar import levantar
from .pieza import Escena33

ESCENA = "saco-de-arroz"
ESPERA = 0.4            # s: quieto entre el apretado y levantar (el plano espera 0,4 s)
SUBIR = 1.5             # s
ARRIBA = 1.0            # s: colgado de la mano
BAJAR = 1.5             # s
ASIENTA = 0.3           # s: en el suelo, lo que le queda de mecerse se apaga
SUBE = 30.0             # d: del suelo a la altura de la rodilla de quien lo levanta
TARDA = 1.2             # d: lo que el saco le gana a la cámara que sube con él: así se ve que se despega del pasto
LADO = 8.0              # d: hacia quien ata (el −y de la ficha)
AGARRE = 55.0           # d: donde la mano toma la tela, desde el fondo del saco (arriba del nudo, en lo que sobra)
MASA = 18.0             # d: el centro de masa del saco lleno, desde su fondo
SOBRE = 0.55            # d: el eje de la cuerda sobre la tela
CAE_LADO = 0.25         # lo que la punta que cuelga se aparta del nudo, de lado, por cada d de su largo
ALISAR = 60             # pasadas con que la punta apoyada salva las esquinas del perfil del saco
DA_VUELTA = 2.0         # d: el radio con que la punta que cuelga se da vuelta hacia abajo


# La tela del cuello en el dibujo: fruncida pero blanda, se abomba entre las vueltas y ellas la hunden. En la escena el
# cuello es el cilindro del poste de la ficha (1,5 d), donde se apoya la cuerda: la tela nunca queda más adentro que ese
# saco, tampoco donde la cuerda del atado, que no conoce el saco, le entra.
CUELLO = ((33.0, 11.0), (37.5, 7.5), (41.0, 3.9), (43.0, 2.7), (45.0, 2.3), (46.7, 2.25), (48.5, 2.3), (50.0, 2.5),
          (51.5, 3.0), (54.0, 4.6), (56.5, 5.2))     # (altura, radio), d: la tela suelta
CUELLO_Z = (37.5, 54.0, 0.15)       # d: de dónde a dónde, y cada cuánto un anillo
CUELLO_LADOS = 144                  # múltiplo de los 72 del resto del saco
SUBE_LA_TELA = 1.2                  # d que sube la tela por cada d que se aparta, de lado, de la cuerda que la hunde
CUERDA_R = 0.49                     # d: un pelo menos que la cuerda, para que no quede una raya de luz entre las dos
SUAVE_TELA = 3                      # cuadros dibujados, a cada lado, en que la tela se acomoda a la cuerda (0,1 s)
SEGUIDOS = 20                       # cuadros de la escena: dos dibujados más lejos que esto no van seguidos


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def radio_del_saco(perfil, z) -> np.ndarray:
    """El radio del saco a la altura z (desde su fondo), por su perfil (radio, altura); 0 fuera de él."""
    r, h = np.asarray(perfil, float).T
    orden = np.argsort(h, kind="stable")
    z = np.asarray(z, float)
    R = np.interp(z, h[orden], r[orden], left=0.0, right=0.0)
    return np.where((z >= h.min()) & (z <= h.max()), R, 0.0)


def sobre_el_saco(W, saco: dict, peso) -> np.ndarray:
    """La cuerda W con sus nodos que quedarían dentro del saco (por su perfil) llevados hacia afuera, hasta su tela,
    en la parte `peso` (0 a 1, por nodo): así las puntas se apoyan en él sin entrar."""
    W = np.array(W, float)
    en = np.asarray(saco["en"], float)
    d = W[:, :2] - en[:2]
    r = np.linalg.norm(d, axis=1)
    R = radio_del_saco(saco["perfil"], W[:, 2] - en[2]) + SOBRE
    dentro = (r < R) & (R > SOBRE)
    hacia = d / np.maximum(r, 1e-9)[:, None]
    hacia[r < 1e-9] = [1.0, 0.0]
    mueve = np.where(dentro, (R - r) * np.asarray(peso, float), 0.0)
    W[:, :2] += hacia * mueve[:, None]
    return W


def tela_del_cuello(W, saco: dict) -> dict:
    """La tela del cuello con la cuerda W encima (con el saco en su lugar): las alturas de sus anillos (`z`, desde el
    fondo), su radio suelta (`libre`) y hasta dónde la deja llegar la cuerda en cada lado (`tope`, anillos × lados)."""
    from scipy.interpolate import PchipInterpolator
    z = np.arange(CUELLO_Z[0], CUELLO_Z[1] + 1e-6, CUELLO_Z[2])
    th = np.linspace(0.0, 2 * np.pi, CUELLO_LADOS, endpoint=False)
    Q = P.remuestrear(np.asarray(W, float), 0.1) - np.asarray(saco["en"], float)
    Q = Q[(Q[:, 2] > z[0] - 3.0) & (Q[:, 2] < z[-1] + 3.0)]
    tope = np.full((len(z), len(th)), np.inf)
    r, a = np.hypot(Q[:, 0], Q[:, 1]), np.arctan2(Q[:, 1], Q[:, 0])
    Q, r, a = Q[r < 8.0], r[r < 8.0], a[r < 8.0]
    for i, zi in enumerate(z):
        cerca = np.abs(Q[:, 2] - zi) < 3.0
        if not cerca.any():
            continue
        lado = r[cerca] * np.angle(np.exp(1j * (th[:, None] - a[cerca])))
        s = np.hypot(lado, zi - Q[cerca, 2])
        baja = np.sqrt(np.maximum(CUERDA_R ** 2 - s ** 2, 0.0))
        tope[i] = (r[cerca] - baja + SUBE_LA_TELA * np.maximum(s - CUERDA_R, 0.0)).min(axis=1)
    alto, radio = np.asarray(CUELLO, float).T
    return {"z": z, "libre": PchipInterpolator(alto, radio)(z), "tope": np.maximum(tope, radio_del_saco(saco["perfil"], z)[:, None])}


def tela_suave(topes: list, cuadros: list[int]) -> list:
    """Los topes de la tela en los `cuadros` que se dibujan, sin saltos de uno a otro: en cada uno, el promedio de sus
    vecinos del menor tope de los de cada uno. Todos esos menores cuentan al cuadro mismo, así que la tela nunca pasa de
    su tope: no entra en la cuerda. Los cuadros sueltos no se mezclan."""
    n, w = len(topes), SUAVE_TELA
    corte = [0] + [i for i in range(1, n) if abs(cuadros[i] - cuadros[i - 1]) > SEGUIDOS] + [n]
    out = []
    for a, b in zip(corte, corte[1:]):
        menor = [np.min(topes[max(i - w, a):min(i + w + 1, b)], axis=0) for i in range(a, b)]
        out += [np.mean(menor[max(i - w, 0):i + w + 1], axis=0) for i in range(b - a)]
    return out


def colgada(p0, t0, largo: float, h: float, saco: dict) -> np.ndarray:
    """Una punta de `largo` d que sale del nudo en p0 con la dirección t0 y cuelga: da la vuelta en un arco de radio
    `DA_VUELTA` hasta ir hacia abajo y un poco hacia afuera del saco, y baja derecha, apoyada en él. Sus nodos, cada h,
    desde p0. (`puesto.curva` no da la vuelta entera: con t0 hacia arriba y la llegada hacia abajo dejaba una punta.)"""
    p0 = np.asarray(p0, float)
    t0 = np.asarray(t0, float) / np.linalg.norm(t0)
    # Cae hacia afuera del saco, más hacia donde ya iba: una punta que sale justo hacia arriba no tiene otro lado.
    fuera = p0 - np.asarray(saco["en"], float)
    fuera[2] = 0.0
    fuera = fuera / max(float(np.linalg.norm(fuera)), 1e-9)
    lado = fuera + np.array([t0[0], t0[1], 0.0])
    lado = lado / max(float(np.linalg.norm(lado)), 1e-9)
    t1 = np.array([0.0, 0.0, -1.0]) + CAE_LADO * lado
    t1 /= np.linalg.norm(t1)
    ang = math.acos(float(np.clip(t0 @ t1, -1.0, 1.0)))
    gira = t1 - (t1 @ t0) * t0                      # hacia donde da la vuelta, en el plano de t0 y t1
    if np.linalg.norm(gira) < 1e-6:
        gira = lado - (lado @ t0) * t0
    gira /= np.linalg.norm(gira)
    s = np.arange(0.0, largo + h / 2, h / 4)
    phi = np.minimum(s, DA_VUELTA * ang) / DA_VUELTA
    arco = p0 + DA_VUELTA * (np.sin(phi)[:, None] * t0 + (1 - np.cos(phi))[:, None] * gira)
    recto = np.maximum(s - DA_VUELTA * ang, 0.0)
    C = arco + recto[:, None] * t1
    C = sobre_el_saco(C, saco, 1.0)
    # El perfil del saco tiene esquinas (la boca, el hombro): la cuerda apoyada las salva en vez de copiarlas. Se
    # suaviza y se vuelve a sacar del saco, con su principio quieto (sigue en el nudo con su dirección).
    for _ in range(ALISAR):
        C[3:-1] = 0.5 * C[3:-1] + 0.25 * (C[2:-2] + C[4:])
        C = sobre_el_saco(C, saco, 1.0)
    C[:, 2] = P.tierra(C[:, 2])
    return P.remuestrear(C, h, n=int(round(largo / h)) + 1)


def armar(Xs: list, fases: dict, fallas: list, M, saco: dict, centro_ficha, aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en el marco de la ficha, con sus fases y fallas), la matriz de la copia
    del lugar `M`, el saco (sus datos) y el centro del nudo en la ficha."""
    M = np.asarray(M, float)
    Xf = np.asarray(Xs[-1], float)
    i0, i1 = P.cortes(Xf)
    h = float(np.median(np.linalg.norm(np.diff(Xf, axis=0), axis=1)))

    def firme_colgado(W):
        T = colgada(W[i0], P.salida(W, i0, -1), i0 * h, h, saco)[::-1]
        return np.vstack([T[-1 - i0:-1], W[i0:]])

    def chicote_colgado(W):
        n_c = len(W) - 1 - i1
        T = colgada(W[i1], P.salida(W, i1, 1), n_c * h, h, saco)
        return np.vstack([W[:i1], T[:n_c + 1]])

    X = [firme_colgado(P.en_el_mundo(M, np.asarray(Q, float))) for Q in Xs]
    n_atado = len(X)
    fases = dict(fases)
    espera = _q(ESPERA)
    # Al soltar el chicote, cae: de como lo dejó el apretado a colgado, en `espera`.
    A = X[-1]
    B = chicote_colgado(A)
    for k in range(1, espera + 1):
        # Las dos formas tienen los mismos nodos, cada h desde el nudo: se mezclan nodo a nodo.
        w = P.suave(k / espera)
        X.append(np.vstack([A[:i1], (1 - w) * A[i1:] + w * B[i1:]]))
    final = X[-1]
    en = np.asarray(saco["en"], float)
    agarre = en + [0.0, 0.0, AGARRE]
    lado = -LADO * _hacia_quien_ata(M)
    sube, med = levantar(agarre, AGARRE - MASA, SUBE, lado, SUBIR, ARRIBA)
    # Para bajar, la mano sigue desde donde quedó y el saco, meciéndose como iba (con −lado, su eje es el contrario).
    corre = np.eye(4)
    corre[:3, 3] = sube[-1][:3, :3] @ agarre + sube[-1][:3, 3] - agarre
    th, om = med.pop("mece")
    baja, med_b = levantar(agarre + corre[:3, 3], AGARRE - MASA, -SUBE, -lado, BAJAR, mece=(-th, -om))
    mats = sube + [Mk @ corre for Mk in baja]
    # Ya en el suelo, lo poco que se mecía se apaga: la última matriz va a la identidad.
    fin = mats[-1]
    for k in range(1, _q(ASIENTA) + 1):
        w = P.suave(k / _q(ASIENTA))
        Mk = np.eye(4)
        Mk[:3, 3] = (1 - w) * fin[:3, 3]
        Mk[:3, :3] = _hacia_identidad(fin[:3, :3], w)
        mats.append(Mk)
    med_b.pop("mece")
    med = {**med, "baja": med_b["sube"], "inclina_al_bajar": med_b["inclina"],
           "queda": round(float(np.abs(mats[-1] - np.eye(4)).max()), 6)}
    movs = [np.eye(4)] * (n_atado + espera) + mats
    X += [P.en_el_mundo(Mk, final) for Mk in mats]
    fases["levantar"] = (n_atado - 1, len(X) - 1)
    F = len(X)
    con_quiebre, peor = P.quiebres(X, {}, F, [("X", False)], atado=n_atado - 1)
    medidas = {"cuadros": F, "segundos": round((F - 1) / P.FPS, 2), "cuadros_atado": n_atado, "levantar": med,
               "quiebre": max((a for nombre, (a, _) in peor.items() if not nombre.endswith(P.EN_EL_ATADO)),
                              default=0.0),
               "quiebres": peor, "dentro_del_saco": round(_dentro(final, saco), 3)}
    return Escena33(X, fases, list(fallas) + con_quiebre, medidas, movimientos={"saco": np.asarray(movs)},
                    datos={"saco": saco})


def siguiendo(movs, en, camara: dict, tarda: float = 0.0) -> np.ndarray:
    """La cámara (posición y mira) de una toma de `planos.tomas` que sube con el saco, en cada cuadro: va con lo que se corre
    la boca, sin girar con ella. Con `tarda`, arranca después, y el saco le gana hasta `tarda` d; al bajar, lo espera."""
    nudo = np.asarray(en, float) + [0.0, 0.0, 46.0]
    movs = np.asarray(movs, float)
    t = movs[:, :3, :3] @ nudo + movs[:, :3, 3] - nudo
    r = np.linalg.norm(t, axis=1, keepdims=True)
    if tarda:
        t = t * (1 - tarda * -np.expm1(-r / tarda) / np.maximum(r, 1e-9))
    return np.hstack([np.asarray(camara["pos"], float) + t, np.asarray(camara["target"], float) + t])


def _hacia_identidad(R, w: float) -> np.ndarray:
    """La rotación R llevada la parte w de su ángulo hacia la identidad."""
    from scipy.spatial.transform import Rotation
    v = Rotation.from_matrix(R).as_rotvec()
    return Rotation.from_rotvec((1 - w) * v).as_matrix()


def _hacia_quien_ata(M) -> np.ndarray:
    """La dirección horizontal hacia quien ata: el −y de la ficha, en el mundo."""
    v = -np.asarray(M, float)[:3, 1]
    v[2] = 0.0
    return v / max(float(np.linalg.norm(v)), 1e-12)


def _dentro(W, saco: dict) -> float:
    """Lo más que un nodo de la cuerda W queda dentro de la tela del saco (sin contar el grosor de la cuerda)."""
    en = np.asarray(saco["en"], float)
    r = np.linalg.norm(W[:, :2] - en[:2], axis=1)
    R = radio_del_saco(saco["perfil"], W[:, 2] - en[2])
    return float(np.max(np.where(R > 0, R - r, -np.inf), initial=0.0))


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del constrictor con los tramos del atado del video (`video.atar`)."""
    from .. import lugares as L, planos as PL
    l = L.lugar("cocina")
    p = next(q for nombre, slug, q in l.nudos if slug == "constrictor")
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    e = armar(Xs, fases, fallas, p["matriz"], l.objeto("saco").datos, p["centro"], aviso=aviso)
    tomas = PL.tomas(l, None, 16 / 9)
    e.datos["sigue"] = {t: siguiendo(e.movimientos["saco"], e.datos["saco"]["en"], tomas[t], tarda)
                        for t, tarda in (("saco-sube-cerca", TARDA), ("saco-nudo", 0.0))}
    return e
