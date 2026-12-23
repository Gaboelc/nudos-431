"""El prusik apretado, con las vueltas lado a lado: la forma del nudo terminado, en la ficha (Gabriel, 22 dic: «B, juntas») y en
el video (22 dic: «Perfecto!»). Es geometría, sin relajar ni motor: el anillo da tres vueltas a cada lado de la gruesa, los dos
tramos salen juntos del medio y la gaza queda corta y derecha por encima de ellos.

Lo usan `apretar.apretado_delante` y `apretado_detras`, para la ficha, y `vueltas_juntas`, que lleva la pose del último paso hasta
aquí. Va aparte porque lo que importa este módulo entra en la huella de los 36 modelos (`cache.cierre`): si importara el código
del video, cada cambio en él los construiría todos otra vez.

Todo va en las coordenadas del modelo: la gruesa a lo largo de y, y quien ata, del lado de x < 0."""
from __future__ import annotations

import math

import numpy as np

VUELTAS = 3        # a cada lado
ENTRE_VUELTAS = 1.05   # d: de una vuelta a la siguiente, por el eje: casi se tocan
DEL_MEDIO = 0.515  # d: del medio a cada tramo
PRIMERA = 0.57     # d: del medio a donde la vuelta de cada tramo pasa por encima. El tramo se arrima al otro, y las demás vueltas
APARTE = 0.06      # se apartan esto (d), para no rozarlo donde baja a la mesa
AIRE = 0.04        # d: lo que queda entre el cordino y lo que toca
BAJA_TRAMO = 33.0  # °: los tramos siguen la gruesa hasta aquí después de pasar por encima, y de ahí bajan derechos a la mesa
DOBLA = 1.2        # d: en lo que se acuestan en ella
BAJADA = 9.0       # d: a cada lado de las vueltas juntas, en lo que la gruesa vuelve a la mesa
TENSA = 400        # pasadas para tensar la gaza
DURA = 0.7         # d: lo dura que es la gaza al doblarse: con más, sus esquinas son más redondas
SUELTA = 236.0     # °: la gaza va pegada a la gruesa hasta aquí, y de ahí pasa por encima de las vueltas
SIN_ESQUINAS = 0.3 # d: a cada lado, el promedio que quita las esquinas
LEJOS, CAE_EN = 5.0, 12.0   # d: por detrás, desde dónde las cuerdas bajan a la mesa, y en cuánto

# El ángulo de una hebra alrededor de la gruesa: desde el medio de la gaza (180°, hacia quien ata) pasa por debajo de la gruesa a los
# 270°, por encima a los 450°, y así tres vueltas: la última vez que pasa por encima es donde sale el tramo.
ARRIBA = 90.0 + 360.0 * VUELTAS


# --------------------------------------------------------------------------
# Las curvas
# --------------------------------------------------------------------------
def _suave(x):
    x = np.clip(x, 0.0, 1.0)
    return x ** 3 * (x * (6 * x - 15) + 10)


def _lomo(y, centro: float, ancho: float):
    """De 1 en `centro` a 0 a `ancho` de él, suave."""
    return np.cos(0.5 * np.pi * np.clip((np.abs(y) - centro) / ancho, -1.0, 1.0)) ** 2


def _largo(Q) -> float:
    return float(np.sum(np.linalg.norm(np.diff(Q, axis=0), axis=1)))


def _parejo(P, n: int) -> np.ndarray:
    """n puntos a pasos iguales por el largo de la polilínea P."""
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    s = np.linspace(0.0, l[-1], n)
    return np.column_stack([np.interp(s, l, P[:, i]) for i in range(3)])


def sin_esquinas(Q) -> np.ndarray:
    """La hebra Q, de a 0,1 d, con el promedio en SIN_ESQUINAS a cada lado: el medio de la gaza sigue en su espejo."""
    Q = _parejo(Q, max(8, int(round(_largo(Q) / 0.1)) + 1))
    r = int(round(SIN_ESQUINAS / 0.1))
    S = np.vstack([Q[1:r + 1][::-1] * [1, -1, 1], Q, 2 * Q[-1] - Q[-r - 1:-1][::-1]])
    K = np.ones(2 * r + 1) / (2 * r + 1)
    return np.column_stack([np.convolve(S[:, i], K, mode="valid") for i in range(3)])


# --------------------------------------------------------------------------
# El nudo apretado
# --------------------------------------------------------------------------
def _altura(y, pasa, sube, baja: float) -> np.ndarray:
    """La altura del eje de la gruesa en cada y, que pasa sobre el cordino en los `pasa` (y de cada cruce) y sube `sube` en cada
    uno. Entre los dos del medio no baja; a cada lado de los demás, vuelve a la mesa en `baja` d."""
    y, z = np.asarray(y, float), np.zeros(np.shape(y))
    for q, s in zip(pasa, sube):
        z = np.maximum(z, s * _lomo(y, q, baja))
    for signo in (-1, 1):
        de = [(abs(q), s) for q, s in zip(pasa, sube) if q * signo > 0]
        cerca, s = min(de)
        z = np.maximum(z, np.where((y * signo >= 0) & (np.abs(y) <= cerca), s, 0.0))
    return z


def eje_de(pasa, rg: float, rc: float):
    """La altura del eje de la gruesa, `eje(y)`, que pasa sobre el cordino en los `pasa` de cada lado."""
    sube = 2 * (rc + AIRE)
    return lambda y: rg + _altura(y, [*pasa, *(-float(q) for q in pasa)], [sube] * (2 * len(pasa)), BAJADA)


def _tensar(C, otras, topes, mesa: float) -> np.ndarray:
    """La curva C tirante entre sus dos puntas, que no se mueven ni giran, sin acercarse a cada una de las `otras` más que su
    tope, ni bajar de `mesa`. Se dobla redonda, no en esquina (DURA)."""
    from scipy.spatial import cKDTree
    n, quietos = len(C), 3
    arboles = [(cKDTree(P), P, t) for P, t in zip(otras, topes)]
    libre = np.zeros(n, bool)
    libre[quietos:-quietos] = True
    D2 = np.diff(np.eye(n), 2, axis=0)
    D1 = np.diff(np.eye(n), 1, axis=0)
    for k in range(TENSA):
        if k % 20 == 0:                                      # los pasos parejos, sin mover las puntas
            C[quietos - 1:n - quietos + 1] = _parejo(C[quietos - 1:n - quietos + 1], n - 2 * quietos + 2)
        paso = _largo(C) / (n - 1)
        if k % 20 == 0:
            K = D1.T @ D1 + (DURA / paso) ** 2 * D2.T @ D2
            A = np.eye(n) + 0.5 * K
            inv = np.linalg.inv(A[np.ix_(libre, libre)])
            de_puntas = A[np.ix_(libre, ~libre)]
        D = C.copy()
        D[libre] = inv @ (C[libre] - de_puntas @ C[~libre])
        for arbol, P, t in arboles:
            d, i = arbol.query(D)
            mete = np.flatnonzero((d < t) & libre)
            D[mete] += ((t - d[mete]) / np.maximum(d[mete], 1e-9))[:, None] * (D[mete] - P[i[mete]])
        D[libre, 2] = np.maximum(D[libre, 2], mesa)
        C = D
    return C


def apretado(rg: float, rc: float) -> tuple[np.ndarray, np.ndarray]:
    """El prusik con las vueltas lado a lado sobre la mesa: una hebra (y > 0) del medio de la gaza al pescador doble, y el y de
    donde pasa por debajo de la gruesa en cada vuelta. La otra hebra es su espejo. rg y rc, los radios de la gruesa y del
    cordino. Las vueltas son una hélice; los tramos salen derechos de encima de la gruesa y bajan a la mesa, y la gaza va tirante
    por encima de ellos."""
    R, mesa = rg + rc + AIRE, rc + AIRE
    donde = lambda f: (PRIMERA + ENTRE_VUELTAS * (ARRIBA - np.asarray(f, float)) / 360.0
                       + APARTE * _suave((ARRIBA - np.asarray(f, float)) / 240.0))
    pasa = [float(donde(270.0 + 360.0 * k)) for k in range(VUELTAS)]
    eje = eje_de(pasa, rg, rc)
    f = np.arange(SUELTA, ARRIBA + BAJA_TRAMO + 0.5, 1.0)
    y = np.where(f <= ARRIBA, donde(f), PRIMERA + (DEL_MEDIO - PRIMERA) * _suave((f - ARRIBA) / BAJA_TRAMO))
    a = np.radians(f)
    V = np.column_stack([R * np.cos(a), y, eje(y) + R * np.sin(a)])
    # El tramo: derecho desde donde deja la gruesa, y se acuesta en la mesa sin esquina.
    x = np.arange(0.05, 60.0, 0.05)
    b = math.radians(BAJA_TRAMO)
    z = V[-1, 2] - x * math.tan(b)
    z = mesa + 0.5 * (z - mesa + np.sqrt((z - mesa) ** 2 + (DOBLA * math.tan(b)) ** 2))
    T = np.column_stack([V[-1, 0] - x, np.full(len(x), DEL_MEDIO), z])
    # La gaza: de donde deja la gruesa a su espejo, por encima de las vueltas y de los dos tramos.
    espejo = np.array([1.0, -1.0, 1.0])
    f0 = np.arange(SUELTA - 60.0, SUELTA, 2.0)
    pega = np.column_stack([R * np.cos(np.radians(f0)), donde(f0), eje(donde(f0)) + R * np.sin(np.radians(f0))])
    Rg = R + 2 * rc + 0.5
    arco, y0, r0 = np.radians(np.linspace(168.0, 140.0, 12)), np.linspace(donde(168.0), 1.8, 12), np.linspace(R, Rg, 12)
    sale = np.column_stack([r0 * np.cos(arco), y0, eje(y0) + r0 * np.sin(arco)])
    media = np.vstack([V[0], pega[::-1], sale])
    C = np.vstack([media, (media * espejo)[::-1]])
    g = np.linspace(-12.0, 12.0, 481)
    gruesa = np.column_stack([np.zeros(len(g)), g, eje(g)])
    cordino = np.vstack([V, T[:200]])
    # Lo primero de la hélice es lo que sigue de la gaza: a menos de media vuelta de su punta no cuenta.
    cordino = cordino[np.r_[f, np.full(200, 9e9)] > SUELTA + 200.0]
    C = _tensar(_parejo(C, 121), [np.vstack([cordino, cordino * espejo]), gruesa], [2 * rc + AIRE, R], mesa)
    media = C[len(C) // 2:]
    media = media if media[-1, 1] > 0 else C[:len(C) // 2 + 1][::-1]
    return np.vstack([media, V[1:], T]), np.array(pasa)


def cuerdas(rg: float, rc: float, gruesa: tuple[float, float], lejos: float) -> tuple[np.ndarray, np.ndarray]:
    """El nudo entero sobre la mesa: la gruesa, de un y al otro (`gruesa`), y el anillo, desde la punta del tramo de y > 0 hasta la
    del otro. Los dos tramos llegan a `lejos` d de la gruesa."""
    H, pasa = apretado(rg, rc)
    H = sin_esquinas(H)
    H[0, 1] = 0.0
    H = H[H[:, 0] > -lejos]
    y = np.linspace(*gruesa, max(2, int(abs(gruesa[1] - gruesa[0]) / 0.05)))
    return np.column_stack([np.zeros(len(y)), y, eje_de(pasa, rg, rc)(y)]), np.vstack([H[::-1], H[1:] * [1, -1, 1]])


def volteadas(X, radio, gruesa) -> np.ndarray:
    """Las cuerdas X (los puntos de la gruesa, donde `gruesa`) vistas por detrás: volteadas como una página, con el nudo apoyado en
    la mesa. Lo que queda lejos de él, de LEJOS d en adelante, baja otra vez a ella."""
    Y = np.asarray(X, float) * [-1.0, 1.0, 1.0]
    Y[:, 2] = (X[:, 2] + radio).max() - X[:, 2]
    w = _suave((np.where(gruesa, np.abs(Y[:, 1]), Y[:, 0]) - LEJOS) / CAE_EN)
    Y[:, 2] += w * (radio - Y[:, 2])
    return Y
