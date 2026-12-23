"""El apretado del prusik en el video: las vueltas se juntan lado a lado y después se tira de los tramos (Gabriel, 22 dic: «Me
gustó el preview pero que al tallar las vueltas queden más juntas»).

La ficha del paso 4 lleva las vueltas a 9 d una de otra, para que se lean los cruces, y el apretado de la ficha apenas las
cierra. Aquí se corren hasta quedar lado a lado, como dicen el paso 4 y la verificación. Es geometría, sin el motor: las
vueltas ya van pegadas a la gruesa en la pose, y solo se corren por ella.

1. «juntar»: las tres vueltas de cada lado se corren hacia los tramos. Lo que sobra sale por ellos.
2. «apretar»: se tira de los tramos, y las vueltas y la gaza se cierran. La gaza queda corta y derecha, por encima de ellos. La
   fase se llama como en los demás nudos: de ahí sale el sonido del tirón (`foley`).

Cada hebra (del medio de la gaza al pescador doble, como en `guia_tramos`) se describe alrededor de la gruesa: su distancia al
eje y su lugar a lo largo de él, por el ángulo que lleva dado. De un estado al otro, cada ángulo va al suyo: así ninguna vuelta
atraviesa la gruesa ni cambia de orden, y los cruces son siempre los mismos. Los nodos se reparten por el largo desde el medio de
la gaza, y la cuerda que sobra sale por los tramos, derecha.

Al juntarlas, cada tramo se alarga unos 30 d y el pescador doble sale del cuadro, mientras la cámara se acerca al nudo. Con la
cámara ya cerca, y sin que se vea, vuelve a JUNTO_APRETADO de la gruesa: el anillo se ve más corto que el de verdad, para que el
pescador doble salga en las demás tomas (Gabriel, 22 dic: «Apruebo»).

Todo va en las coordenadas del modelo, como en `guia_tramos`: la gruesa a lo largo de y, y quien ata, del lado de x < 0."""
from __future__ import annotations

import math

import numpy as np

from .guia_tramos import (ABRE, CAE, EJE, LADO, MONTE, _largo, _lomo, _parejo, _suave, nodos_del_medio,
                          visible_de)
from .libre import TrazadoError

# ---- El nudo apretado ----------------------------------------------------------------------
VUELTAS = 3        # a cada lado
ENTRE_VUELTAS = 1.05   # d: de una vuelta a la siguiente, por el eje: casi se tocan
DEL_MEDIO = 0.515  # d: del medio a cada tramo
PRIMERA = 0.57     # d: del medio a donde la vuelta de cada tramo pasa por encima. El tramo se arrima al otro, y las demás vueltas
APARTE = 0.06      # se apartan esto (d), para no rozarlo donde baja a la mesa
AIRE = 0.04        # d: lo que queda entre el cordino y lo que toca
BAJA_TRAMO = 33.0  # °: los tramos siguen la gruesa hasta aquí después de pasar por encima, y de ahí bajan derechos a la mesa
DOBLA = 1.2        # d: en lo que se acuestan en ella
CEDE = 0.18        # d: lo que se aflojan las vueltas para correrse
BAJADA = 9.0       # d: a cada lado de las vueltas juntas, en lo que la gruesa vuelve a la mesa
TENSA = 400        # pasadas para tensar la gaza
DURA = 0.7         # d: lo dura que es la gaza al doblarse: con más, sus esquinas son más redondas
SUELTA = 236.0     # °: la gaza va pegada a la gruesa hasta aquí, y de ahí pasa por encima de las vueltas
SIN_ESQUINAS = 0.3 # d: a cada lado, el promedio que quita las esquinas

# ---- El ángulo alrededor de la gruesa --------------------------------------------------------
# Desde el medio de la gaza (180°, hacia quien ata), la hebra pasa por debajo de la gruesa a los 270°, por encima a los 450°, y
# así tres vueltas: la última vez que pasa por encima es donde sale el tramo.
DESDE, ARRIBA = 215.0, 90.0 + 360.0 * VUELTAS
ANGULOS = np.linspace(DESDE, ARRIBA, int(ARRIBA - DESDE) // 3 + 1)
GAZA = np.linspace(0.0, 1.0, 161)                    # del medio a donde empieza a dar la vuelta, por su largo
TRAMO = np.linspace(0.0, 9.0, 91)                    # d: del eje de la gruesa hacia quien ata

# ---- El tiempo -------------------------------------------------------------------------------
JUNTAR, TIRAR, RESPIRA, ASIENTA = 3.7, 1.3, 0.1, 0.2       # s: juntarlas, tirar, entre los dos, y quieto al final
GAZA_JUNTAR = 0.72     # cuánto se cierra la gaza al juntar; lo demás, al tirar
VUELTAS_JUNTAR = 0.985 # y cuánto se juntan las vueltas
JUNTO_APRETADO = 17.0  # d: de la gruesa a donde los tramos entran al pescador doble, al terminar. Más lejos que en las pausas
                       # (`guia_tramos.JUNTO`): así los tramos se abren hacia él fuera de la toma de cerca
CERCA = 8.0            # d: lo que se ve de los tramos en ella


def _escalon(t: float, a: float, b: float) -> float:
    """De 0 en a a 1 en b, suave al arrancar y al parar."""
    return float(_suave((t - a) / (b - a)))


def _alrededor(H, eje) -> tuple[np.ndarray, np.ndarray]:
    """El ángulo de cada punto de H alrededor de la gruesa, en grados y sin saltos desde el medio de la gaza, y su distancia al
    eje: `eje(y)` da su x y su z."""
    ex, ez = eje(H[:, 1])
    dx, dz = H[:, 0] - ex, H[:, 2] - ez
    f = np.degrees(np.unwrap(np.arctan2(dz, dx)))
    return f + 360.0 * round((180.0 - f[0]) / 360.0), np.hypot(dx, dz)


def _describe(H, eje) -> dict:
    """Una hebra H (del medio de la gaza hacia su pescador doble, en y > 0) por sus piezas: la gaza, las vueltas (la distancia al
    eje y el y de cada ángulo) y el tramo (su y y su altura a cada distancia de la gruesa)."""
    f, R = _alrededor(H, eje)
    f = np.maximum.accumulate(f)
    i, k = int(np.searchsorted(f, DESDE)), int(np.searchsorted(f, ARRIBA))
    if not 2 < i < k < len(H) - 2:
        raise TrazadoError("una hebra del anillo no da sus tres vueltas alrededor de la gruesa")
    entra = H[i - 1] + (DESDE - f[i - 1]) / (f[i] - f[i - 1]) * (H[i] - H[i - 1])
    T = H[k - 1:]
    lejos = eje(T[:1, 1])[0][0] - T[:, 0]
    lejos = np.maximum.accumulate(lejos)
    return {"gaza": _parejo(np.vstack([H[:i], entra]), len(GAZA)),
            "R": np.interp(ANGULOS, f, R), "y": np.interp(ANGULOS, f, H[:, 1]),
            "ty": np.interp(TRAMO, lejos, T[:, 1]), "tz": np.interp(TRAMO, lejos, T[:, 2])}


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
    sube = R + mesa - rg
    eje = lambda y: rg + _altura(y, [*pasa, *(-q for q in pasa)], [sube] * (2 * VUELTAS), BAJADA)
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


# --------------------------------------------------------------------------
# De la pose del último paso al nudo apretado
# --------------------------------------------------------------------------
class Juntar:
    """Los cuadros del apretado desde la pose B (`dos_cuerdas.PoseCuerdas`) con el anillo m."""

    def __init__(self, B, m: int):
        self.B, self.m, self.g = B, m, 1 - m
        self.h, c = B.h, B.cortes
        self.rg, self.rc = 0.5 * B.grosores[self.g], 0.5 * B.grosores[m]
        self.mesa = self.rc + AIRE
        self.G, self.C = (np.asarray(B.X, float)[c[k]:c[k + 1]] for k in (self.g, m))
        self.nodos0 = float(B.visible[0])
        self.idx = nodos_del_medio(len(self.C))
        orden = np.argsort(self.G[:, 1])
        self.gy, self.gx, self.gz = (self.G[orden, i] for i in (1, 0, 2))
        Z, pasa = apretado(self.rg, self.rc)
        R = self.rg + self.rc + AIRE
        sube = R + self.mesa - self.rg
        fin = lambda y: (np.zeros(np.shape(y)), self.rg + _altura(y, [*pasa, *-pasa], [sube] * (2 * VUELTAS), BAJADA))
        self.Z = _describe(Z, fin)
        self.espejo, self.A = [], []
        for idx in self.idx:
            H = self.C[idx]
            e = float(np.sign(H[-1, 1]))
            self.espejo.append(e)
            H = H * [1, e, 1]
            H = np.vstack([[H[0, 0], 0.0, H[0, 2]], H[:int(self.nodos0)]])
            self.A.append(_describe(H, lambda y, e=e: (np.interp(e * y, self.gy, self.gx), np.interp(e * y, self.gy, self.gz))))
        self.debajo = [int(np.argmin(np.abs(ANGULOS - (270.0 + 360.0 * k)))) for k in range(VUELTAS)]
        self.sobra_x, self.sobra_z = self.gx, self.gz - self._eje_z(self.gy, 0.0, 0.0)

    # ---- La gruesa -------------------------------------------------------------------------
    def _vueltas(self, j: int, qy: float, qr: float, cede: float) -> tuple[np.ndarray, np.ndarray]:
        """La distancia al eje y el y de cada ángulo de la hebra j."""
        A, Z = self.A[j], self.Z
        return (1 - qr) * A["R"] + qr * Z["R"] + CEDE * cede * _suave((ANGULOS - DESDE) / 90.0), (1 - qy) * A["y"] + qy * Z["y"]

    def _eje_z(self, y, qy: float, qr: float, cede: float = 0.0) -> np.ndarray:
        pasa, sube = [], []
        for j, e in enumerate(self.espejo):
            R, yv = self._vueltas(j, qy, qr, cede)
            pasa += [e * yv[i] for i in self.debajo]
            sube += [R[i] + self.mesa - self.rg for i in self.debajo]
        return self.rg + _altura(y, pasa, sube, MONTE + qy * (BAJADA - MONTE))

    def gruesa(self, qy: float, qr: float, cede: float, queda: float) -> tuple[np.ndarray, callable]:
        """Los nodos de la gruesa, repartidos por su largo desde el medio, y su eje: (x, z) en cada y. `queda`: cuánto le queda de
        como iba en la pose."""
        y = np.linspace(self.gy[0], self.gy[-1], 4000)
        x = queda * np.interp(y, self.gy, self.sobra_x)
        z = self._eje_z(y, qy, qr, cede) + queda * np.interp(y, self.gy, self.sobra_z)
        Q = np.column_stack([x, y, z])
        l = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
        i0 = int(np.argmin(np.abs(self.G[:, 1])))
        s = np.interp(self.G[i0, 1], y, l) + (np.arange(len(self.G)) - i0) * self.h * np.sign(self.G[-1, 1] - self.G[0, 1])
        X = np.column_stack([np.interp(s, l, Q[:, i]) for i in range(3)])
        for fuera, i in ((s < 0, 0), (s > l[-1], -1)):                  # más allá, derecho
            X[fuera] = Q[i] + (s[fuera] - (0.0 if i == 0 else l[-1]))[:, None] * [0.0, 1.0, 0.0]
        return X, lambda q: (np.interp(q, y, x), np.interp(q, y, z))

    # ---- Una hebra -------------------------------------------------------------------------
    def hebra(self, j: int, qy: float, qr: float, cede: float, eje) -> tuple[np.ndarray, float]:
        """La hebra j sin su pescador doble: del medio de la gaza al final de TRAMO, y de ahí derecho por la mesa. Y el y con que
        sigue el tramo."""
        A, Z, e = self.A[j], self.Z, self.espejo[j]
        R, yv = self._vueltas(j, qy, qr, cede)
        ex, ez = eje(e * yv)
        a = np.radians(ANGULOS)
        V = np.column_stack([ex + R * np.cos(a), yv, np.maximum(ez + R * np.sin(a), self.mesa)])
        # El tramo, desde donde está ahora lo alto de la gruesa.
        ty, tz = (1 - qy) * A["ty"] + qy * Z["ty"], (1 - qr) * A["tz"] + qr * Z["tz"]
        pega = 1.0 - _suave((TRAMO - 1.4) / 4.0)
        T = np.column_stack([ex[-1] - TRAMO, ty + (V[-1, 1] - ty[0]) * pega, tz + (V[-1, 2] - tz[0]) * pega])
        T[:, 2] = np.maximum(T[:, 2], self.mesa)
        # La gaza, hasta donde empieza a dar la vuelta.
        P = (1 - qr) * A["gaza"] + qr * Z["gaza"]
        P[:, 1] = (1 - qy) * A["gaza"][:, 1] + qy * Z["gaza"][:, 1]
        P += (V[0] - P[-1]) * _suave((GAZA - 0.35) / 0.65)[:, None]
        return P, V, T

    def cuadro(self, qy: float, qr: float, cede: float, queda: float, pescador: float | None) -> tuple[np.ndarray, float, float]:
        """Los nodos de las dos cuerdas; con `pescador` (la x de donde entran los tramos en él) o, si es None, donde lo deja el
        largo que se veía en la pose. Da también cuántos nodos se ven de cada hebra y esa x."""
        X = np.empty_like(np.asarray(self.B.X, float))
        c = self.B.cortes
        X[c[self.g]:c[self.g + 1]], eje = self.gruesa(qy, qr, cede, queda)
        piezas = [self.hebra(j, qy, qr, cede, eje) for j in (0, 1)]
        self._por_encima(piezas)
        ve = []
        for j, (P, V, T) in enumerate(piezas):
            Q = np.vstack([P[:-1], V, T[1:]])
            Q[0, 1] = 0.0
            vueltas = _largo(P) + _largo(V)
            Q = self._sin_esquinas(Q)
            entra = pescador
            if entra is None:
                entra = Q[-1, 0] - ((self.nodos0 - 0.5) * self.h - _largo(Q))
                for _ in range(4):
                    entra -= (self.nodos0 - 0.5) * self.h - self._hasta(Q, entra, vueltas)[1]
            C, largo = self._hasta(Q, entra, vueltas)
            l = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
            s = (np.arange(len(self.idx[j])) + 0.5) * self.h
            H = np.column_stack([np.interp(s, l, C[:, i]) for i in range(3)])
            H[s > l[-1]] = C[-1] + (s[s > l[-1]] - l[-1])[:, None] * [-1.0, 0.0, 0.0]
            X[c[self.m] + self.idx[j]] = H * [1, self.espejo[j], 1]
            ve.append((largo / self.h + 0.5, entra))
        n, x = np.mean(ve, axis=0)
        return X, float(n), float(x)

    def _hasta(self, Q, entra: float, vueltas: float) -> tuple[np.ndarray, float]:
        """La hebra Q seguida por la mesa hasta donde entra en el pescador doble (x = `entra`), abierta hasta él como en las pausas
        (`guia_tramos.junto_al_pescador`), y su largo. `vueltas`: donde empieza el tramo, en d desde el medio de la gaza."""
        fin = Q[-1]
        if entra < fin[0]:
            n = max(2, int((fin[0] - entra) / 0.1))
            x = np.linspace(fin[0], entra, n + 1)[1:]
            z = self.mesa + (fin[2] - self.mesa) * np.exp((x - fin[0]) / 1.5)
            Q = np.vstack([Q, np.column_stack([x, np.full(n, fin[1]), z])])
        w = _suave((entra + ABRE - Q[:, 0]) / ABRE) * (np.arange(len(Q)) * 0.1 > vueltas)
        Q = Q.copy()
        Q[:, 1] += w * (LADO - Q[:, 1])
        Q[:, 2] += w * (EJE - CAE - Q[:, 2])
        return Q, _largo(Q)

    def _por_encima(self, piezas) -> None:
        """Levanta la gaza lo justo para que pase por encima de los tramos sin tocarlos (cambia las piezas)."""
        from scipy.spatial import cKDTree
        arboles = [cKDTree(_parejo(T, 4 * len(T))) for _, _, T in piezas]
        for (P, _, _), arbol in zip(piezas, arboles):
            for _ in range(12):
                falta = 2 * self.rc + AIRE - float(arbol.query(P[P[:, 1] < 2.5])[0].min())
                if falta <= 1e-3:
                    break
                P[:, 2] += 1.3 * falta * _lomo(P[:, 1], 0.6, 2.4)

    @staticmethod
    def _sin_esquinas(Q) -> np.ndarray:
        """Q, de a 0,1 d, con el promedio en SIN_ESQUINAS a cada lado: el medio de la gaza sigue en su espejo."""
        Q = _parejo(Q, max(8, int(round(_largo(Q) / 0.1)) + 1))
        r = int(round(SIN_ESQUINAS / 0.1))
        S = np.vstack([Q[1:r + 1][::-1] * [1, -1, 1], Q, 2 * Q[-1] - Q[-r - 1:-1][::-1]])
        K = np.ones(2 * r + 1) / (2 * r + 1)
        return np.column_stack([np.convolve(S[:, i], K, mode="valid") for i in range(3)])


def de_cerca(X, B) -> np.ndarray:
    """Lo que encuadra la toma del nudo apretado X (los nodos de la pose B): las vueltas, la gaza y el comienzo de los tramos."""
    m = next(k for k, d in enumerate(B.dos_firmes) if d)
    C = np.asarray(X, float)[B.cortes[m]:B.cortes[m + 1]]
    return C[C[:, 0] > -CERCA]


def donde_queda(B, X, region: tuple[float, float]) -> tuple[float, float]:
    """Dónde queda en el nudo apretado X el pedazo `region` (σ, σ) del anillo de la pose B: en las vueltas, al mismo ángulo
    alrededor de la gruesa; en la gaza, a la misma parte de ella, y en los tramos, a lo mismo de donde salen. El de la otra cuerda
    no cambia."""
    m = next(k for k, d in enumerate(B.dos_firmes) if d)
    a, b, h = int(B.cortes[m]), int(B.cortes[m + 1]), B.h
    if not a * h - 1e-9 <= region[0] < b * h:
        return region
    g = slice(int(B.cortes[1 - m]), int(B.cortes[2 - m]))
    llaves = []                                              # de cada hebra, a cuánto del medio está cada ángulo, en B y en X
    for j, idx in enumerate(nodos_del_medio(b - a)):
        u = []
        for Y in (np.asarray(B.X, float), np.asarray(X, float)):
            H, G = Y[a:b][idx], Y[g]
            e = np.sign(H[-1, 1])
            o = np.argsort(e * G[:, 1])
            eje = lambda y, G=G, o=o, e=e: tuple(np.interp(y, e * G[o, 1], G[o, i]) for i in (0, 2))
            H = H * [1, e, 1]
            f = np.maximum.accumulate(_alrededor(H[H[:, 0] > -20.0], eje)[0])
            u.append((np.interp(ANGULOS, f, np.arange(len(f))) + 0.5) * h)
        llaves.append(u)
    medio = 0.5 * (a + b - 1) * h

    def corre(s):
        lado = -1.0 if s < medio else 1.0
        uB, uX = llaves[0 if lado < 0 else 1]
        u = abs(s - medio)
        return medio + lado * (float(np.interp(u, np.r_[0.0, uB], np.r_[0.0, uX])) if u <= uB[-1] else u - uB[-1] + uX[-1])
    s0, s1 = corre(region[0]), corre(region[1])
    return min(s0, s1), max(s0, s1)


def animar_apretado_junto(B, m: int):
    """El apretado de un anillo m que da vueltas a otra cuerda, desde la pose B (`animar.Animado`): los cuadros, hasta dónde se ve
    el anillo en cada uno y las fallas (`fisica.atar.comprobar`: nada a menos de dmin ni atravesado; el largo de cada cuerda, ±0,5 %;
    ningún nodo salta más de SALTO, y los cruces de la pose, los mismos hasta el final)."""
    from .animar import Animado
    from .dos_cuerdas import fallas_al_terminar
    from .fisica.atar import FPS, SALTO, comprobar, saltos
    J = Juntar(B, m)
    a, b = int(B.cortes[m]), int(B.cortes[m + 1])
    n = lambda s: int(round(s * FPS))
    f1, f2 = n(JUNTAR), n(JUNTAR + RESPIRA)
    f3 = f2 + n(TIRAR)
    ultimo = f3 + n(ASIENTA)
    X, visible, entra = [], [], []
    for i in range(ultimo + 1):
        j, t = _escalon(i, 0, f1), _escalon(i, f2, f3)
        qy = VUELTAS_JUNTAR * j + (1 - VUELTAS_JUNTAR) * t
        qr = GAZA_JUNTAR * j + (1 - GAZA_JUNTAR) * t
        cede = _escalon(i, 0, 0.5 * f1) - t
        queda = 1.0 - _escalon(i, 0, 0.7 * f1)
        x, ve, donde = J.cuadro(qy, qr, cede, queda, None)
        w = _escalon(i, f2, ultimo)
        if w > 0:
            x, ve, donde = J.cuadro(qy, qr, cede, queda, -(1 - w) * abs(donde) - w * JUNTO_APRETADO)
        if i == 0:
            de_B = np.asarray(B.X, float) - x
        x = x + de_B * (1.0 - _escalon(i, 0, 24))            # los primeros, desde la pose exacta
        X.append(x)
        visible.append(visible_de(ve if i else float(B.visible[0]), a, b))
        entra.append(donde)
    grosores = list(B.grosores)
    fallas = [f"Apretado: {f}" for f in comprobar(X, None, cortes=B.cortes, grosores=grosores)]
    sal = saltos(X)
    if max(sal) > SALTO:
        fallas.append(f"Apretado: un nodo salta {max(sal):.2f} d de un cuadro al siguiente; el máximo es {SALTO}.")
    fallas += [f.replace(f"Paso {B.n}", "Apretado") for f in fallas_al_terminar(B, X[-1])[0] if "cruces" in f]
    L = np.array([[_largo(x[i:j]) / ((j - i - 1) * B.h) for i, j in zip(B.cortes[:-1], B.cortes[1:])] for x in X])
    for k, nombre in enumerate(B.nombres):
        if L[:, k].min() < 0.995 or L[:, k].max() > 1.005:
            fallas.append(f"Apretado: el largo de la {nombre} va de {L[:, k].min():.4f} a {L[:, k].max():.4f} del nominal; el "
                          "máximo es ±0,5 %.")
    medidas = {"salto_max": round(max(sal), 3), "largo": [(round(float(q.min()), 4), round(float(q.max()), 4)) for q in L.T],
               "pescador_lejos": round(-min(entra), 1)}
    fases = {"juntar": (1, f2), "apretar": (f2 + 1, ultimo)}
    return Animado(B.n + 1, "apretar", X, {}, {}, fases, fallas, medidas, visible)
