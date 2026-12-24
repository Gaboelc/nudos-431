"""«En la práctica» del ballestrinque doble: el balde que cuelga del poste de la repisa (`balde-en-el-poste`).

Lo que se ve (los planos aprobados el 8 dic, `tasks/t/planos-33.md`):
1. **Los pasos,** en el poste 1 de la repisa, a `ALTO`: el atado del lugar, con el eje de la ficha hacia abajo y su cara
   hacia la cámara. El firme de la ficha termina a 13 d del nudo: aquí sigue suelto, junto al poste, hasta la tierra.
2. **Apretar:** una mano, fuera del cuadro, tira del firme hacia abajo, hacia donde va a colgar el balde.
3. **El balde colgado** (después de un corte): el firme va del nudo al asa, con una media llave y dos cotes. El balde es
   más ancho que lo que el nudo se aparta del poste, así que cuelga arrimado a él y la cuerda baja un poco inclinada.

4. **Llenar** («llenar»): el balde se llena en `LLENA` s y el motor dice cuánto cede el nudo (`llenar`). La carga la
   sostiene el nudo que quedó apretado en 2, con su tensión; en `datos["agua"]`, cuánto va lleno, de 0 a 1.

La pieza: la cuerda del nudo en `X`, el firme en `cuerdas` («firme», del nudo hacia abajo) y, en `movimientos`, el balde
y su asa sobre su lugar.
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "balde-en-el-poste"
ALTO = 100.0            # d: el nudo sobre la tierra, donde miran las tomas; con más, el lazo del paso 2 llega a la repisa
FONDO = 6.0             # d: el fondo del balde colgado, sobre la tierra
GIRA = -25.0            # grados: la pieza, alrededor del poste. El firme sale a 34° del frente de la cámara: así el balde cuelga casi
                        # delante, la inclinación de la cuerda no se nota y el cruce de adelante sigue a la vista (22 dic)
ARRIMADO = 0.1          # d: lo que queda entre el borde del balde y el poste
JUNTA = 4.0             # d: dónde deja la cuerda del motor y sigue la recta a la media llave del asa
BAJA = 3.0              # d: lo más que puede bajar el balde al llenarse: la voz dice que el nudo se queda en su lugar
SE_DETIENE = 0.1        # d: y lo más en el último segundo, con el balde ya lleno
DOBLA = 5.0             # d: el radio con que el firme se aparta del poste
SUELTO = 20.0           # d: lo que queda del firme acostado en la tierra mientras se ata
RADIO_ASA = 0.5         # d: el poste de la ficha en el alambre del asa: el menor que la cuerda rodea sin quebrarse
CUELGA = 16.8           # d: el chicote de esa media llave, desde el último cote: su punta queda sobre el borde del balde
CAE = 5.0               # d: en cuánta cuerda cae
QUIETO = 1.0            # s: el balde colgado, sin llenarse
VACIO, LLENO = 8.0, 111.0       # N: lo que pesa el balde vacío (0,8 kg) y lleno
LLENA, SOSTIENE = 5.0, 3.0      # s: lo que tarda en llenarse, y lo que se sigue mirando después
ASIENTA = 1.5           # s: el balde vacío recién colgado, antes de lo que se ve: el firme toma su forma
LATERAL = 300.0         # N/d: con qué el balde, que descansa en el poste, no se corre de lado
# Los dos valores del motor que son solo de esta escena (el atado y la gestora, 22 dic). No tocan `EPS_ROCE` ni el roce del
# material (0,27, medido con la cuerda y el palo de Gabriel).
# - La tensión de haberlo apretado: entre esos nodos de la pieza (`lugar.json` de `ballestrinque-doble-lugar-e`), la cuerda
#   en reposo mide 0,997 de lo dibujado, unos 60 N. El motor toma como reposo el largo que recibe y la borraba: sin ella,
#   el nudo apretado llega flojo a la carga y resbala.
# - El umbral del roce: con menos movimiento que ese en un paso, el roce es quieto. Con el del motor (1e-3), una cuerda que
#   debería quedarse quieta se arrastra a 0,2 a 0,4 d/s sin acabar. No es más roce, es el mismo, más fino.
TENSO = (50, 665, 0.997)
EPS_ROCE = 2.5e-4       # d por paso
H = 0.2                 # d: entre nodo y nodo del firme
Z = np.array([0.0, 0.0, 1.0])


def matriz(eje, zc: float, alto: float = ALTO, gira: float | None = None) -> np.ndarray:
    """La del nudo en el poste parado en `eje` (en planta): el eje de la ficha hacia abajo, y su cara hacia +y, girada
    `gira` grados alrededor del poste (`GIRA`)."""
    g = math.radians(GIRA if gira is None else gira)
    G = np.array([[math.cos(g), -math.sin(g), 0.0], [math.sin(g), math.cos(g), 0.0], Z])
    R = G @ np.column_stack([-Z, [-1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
    return P.matriz(R, np.array([eje[0], eje[1], alto]) - zc * R[:, 2])


def firme_suelto(p, t, hacia) -> np.ndarray:
    """El firme desde el nudo (p, con su dirección t) hacia `hacia`, hasta la tierra, y acostado en ella."""
    A, q, d = P.arco(p, t, hacia, DOBLA)
    acostada = np.array([0.0, 1.0, 0.0])
    ang = math.acos(float(np.clip(d @ acostada, -1.0, 1.0)))
    # Lo que baja al doblar hasta quedar acostada: `DOBLA` · (1 − cos) del ángulo con la tierra.
    baja = DOBLA * (1.0 - math.cos(math.pi - ang if ang > math.pi / 2 else ang))
    s = max((q[2] - 0.5 - baja) / -d[2], 0.0)
    B, r, _ = P.arco(q + s * d, d, acostada, DOBLA)
    return P.unir(A, np.vstack([q, q + s * d]), B, np.vstack([r, r + SUELTO * acostada]))


def _asa(centro, oreja, arriba, radio: float):
    """El marco del asa: la matriz que lleva (oreja, hacia lo alto del asa, la normal) a su lugar."""
    o, u = np.asarray(oreja, float), np.asarray(arriba, float)
    return P.matriz(np.column_stack([o, u, np.cross(o, u)]), np.asarray(centro, float))


def _llave():
    """La media llave con sus dos cotes de la ficha, en el marco del asa: (oreja, hacia donde tira la cuerda, la normal)."""
    from .puntas import FIRME, LLAVE, _desde, terminado
    Y0, zc = terminado(LLAVE, RADIO_ASA)
    en_asa = float(Y0[Y0[:, 1] > 0.0][:, 0].mean())      # las vueltas, en lo más alto del asa: a un lado, el alambre baja
    return _desde(Y0, -(RADIO_ASA + FIRME)) - [en_asa, 0.0, zc]


def _sale(Y0) -> int:
    """Desde qué nodo de la media llave del asa va suelto su chicote: el último que toca el resto del nudo."""
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Y0, axis=0), axis=1))]
    return max(i for i in range(len(Y0)) if (np.linalg.norm(Y0[:int(np.searchsorted(s, s[i] - 4.0))] - Y0[i], axis=1) < 1.6).any())


def caida(p, t, largo: float = CUELGA, dobla: float = CAE) -> np.ndarray:
    """Una punta de `largo` d que sale de p con la dirección t y cae por su peso: cada vez más hacia abajo, sin un tramo tieso
    ni una esquina. Antes seguía derecha y doblaba 90° con un radio de 2 d: con luz se veía falsa (Gabriel, 24 dic: «Sí, en
    curva»)."""
    p, t = np.asarray(p, float), _unitario(t)
    s = np.arange(0.0, largo, H)
    lado = _unitario(t - (t @ Z) * Z)
    a = math.acos(float(np.clip(-t @ Z, -1.0, 1.0))) * np.exp(-(s / dobla) ** 1.5)
    return p + np.vstack([np.zeros(3), np.cumsum((np.sin(a)[:, None] * lado - np.cos(a)[:, None] * Z) * H, axis=0)])


def ancho_de(balde: dict) -> float:
    return max(q[0] for q in balde["perfil"])


def linea(p, eje, r: float, balde: dict) -> tuple[float, float]:
    """Dónde empieza la recta del firme que sostiene el balde arrimado al poste, con el fondo a `FONDO`: a cuánto del eje del
    poste y a qué altura. La cuerda no sale del medio de su media llave, así que no es justo el medio entre las orejas."""
    quiere, z = r + ancho_de(balde) + ARRIMADO, float(_llave()[0, 2])
    orejas = FONDO + float(balde["z_oreja"])
    aparta, alto = quiere, orejas
    for _ in range(20):
        a = math.atan2(aparta - r - 0.5, float(p[2]) - alto)
        aparta, alto = quiere + z * math.cos(a), orejas + z * math.sin(a)
    return aparta, alto


def colgado(x, nf: int, eje, r: float, balde: dict, asa: dict) -> dict:
    """El balde colgado en un cuadro del motor: `x`, la cuerda del medio de las orejas al chicote, con el nudo desde el nodo
    `nf`. Da el firme, del nudo al chicote de su media llave en el asa, y las matrices del balde y del asa sobre su lugar."""
    x, eje = np.asarray(x, float), np.asarray(eje, float)[:2]
    en, z_oreja = np.asarray(balde["en"], float), float(balde["z_oreja"])
    asa_p = np.asarray(asa["puntos"], float)
    R_asa = float(np.linalg.norm(asa_p[0] - asa_p[-1])) / 2
    u = np.array([*(x[0, :2] - eje), 0.0])
    u /= np.linalg.norm(u)
    oreja = np.cross(u, Z)                               # las orejas, a los lados: el asa gira hacia el poste
    Y0 = _llave()
    lejos = np.linalg.norm(x[:nf] - x[0], axis=1)
    hasta = R_asa + RADIO_ASA - float(asa["r"]) + abs(float(Y0[0, 1])) + JUNTA
    q = int(np.argmax(lejos > hasta))                    # de aquí para abajo, la recta que llega a la media llave
    d = _unitario(x[q] - x[0])
    R = np.column_stack([oreja, -d, np.cross(oreja, -d)])
    E = x[0] - R[:, 0] * Y0[0, 0] - R[:, 2] * Y0[0, 2]
    T = E + (R_asa + RADIO_ASA - float(asa["r"])) * d    # la cuerda toca el alambre por debajo, de donde tira
    Y = Y0 @ R.T + T
    j = _sale(Y0)
    firme = P.unir(x[nf:q - 1:-1], np.vstack([x[q], Y[0]]), Y[:j + 1], caida(Y[j], P.salida(Y, j, +1)))
    # Las matrices: de cómo están en su lugar a cómo cuelgan.
    o0 = np.asarray(balde["oreja"], float)
    E0 = en + z_oreja * Z
    alto0 = asa_p[len(asa_p) // 2] - E0
    M_asa = _asa(E, oreja, d, R_asa) @ np.linalg.inv(_asa(E0, o0, alto0 / np.linalg.norm(alto0), R_asa))
    M_balde = _asa(E, oreja, Z, R_asa) @ np.linalg.inv(_asa(E0, o0, Z, R_asa))
    return {"firme": firme, "balde": M_balde, "asa": M_asa, "hacia": -d,
            "inclina": math.degrees(math.acos(float(np.clip(d[2], -1.0, 1.0))))}


def _unitario(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def tendido(fin, eje, aparta: float, alto: float) -> tuple[np.ndarray, int]:
    """La cuerda con que empieza el motor: del medio entre las orejas del balde, derecha, al nudo `fin`; y cuántos nodos
    van antes de los del nudo."""
    fin, eje = np.asarray(fin, float), np.asarray(eje, float)[:2]
    h = float(np.median(np.linalg.norm(np.diff(fin, axis=0), axis=1)))
    p, t = fin[0], P.salida(fin, 0, -1)
    u = (p[:2] - eje) / np.linalg.norm(p[:2] - eje)
    E, d = np.array([*(eje + aparta * u), alto]), -Z
    for _ in range(60):
        q = P.arco(p, t, d, DOBLA)[1]
        d = _unitario(E - q)
    F = P.remuestrear(P.unir(P.arco(p, t, d, DOBLA)[0], np.vstack([q, E])), h)
    return np.vstack([F[:0:-1], fin]), len(F) - 1


def llenar(fin, eje, r: float, aparta: float, alto: float, tenso=TENSO, eps: float = EPS_ROCE, llena: float = LLENA,
           sostiene: float = SOSTIENE, aviso=None) -> dict:
    """El balde que se llena, con el motor. `fin`: el nudo apretado, en el mundo, con el firme en su primer nodo; `eje` y
    `r`: el poste. El balde es un peso en el extremo del firme, que pasa por el medio entre las orejas del asa: a `aparta` d
    del eje del poste, donde lo deja su ancho, y a `alto` d de la tierra. Solo sube y baja.

    Da los cuadros, desde que el balde vacío ya está quieto (`X`, del balde al chicote; los primeros `firme` nodos son los
    que no trae el nudo), y lo que pesa el balde en cada uno (`peso`)."""
    from ..fisica.asentar import material_de
    from ..fisica.atar import SUBPASOS, Cuadros, _mesa_y_anfitrion, _subpaso, comprobar
    from ..fisica.contacto import rigidez_barrera
    from ..fisica.integrador import GRAVEDAD
    from ..fisica.usar import RAYLEIGH, TOL_USO, VISC_USO, PosteParado, _ConManos
    from ..fisica.varilla import Varilla
    fin, eje = np.asarray(fin, float), np.asarray(eje, float)[:2]
    x, nf = tendido(fin, eje, aparta, alto)
    n, h = len(x), float(np.median(np.linalg.norm(np.diff(fin, axis=0), axis=1)))
    solido = PosteParado(float(eje[0]), float(eje[1]), r, 175.0)
    if solido.penetracion(x) > 0.1:
        raise ValueError(f"el firme empieza {solido.penetracion(x):.2f} d dentro del poste")
    mat, dt = material_de(1.0), 1.0 / (P.FPS * SUBPASOS)
    largos = np.linalg.norm(np.diff(x, axis=0), axis=1)
    if tenso is not None:
        largos[nf + tenso[0]:nf + tenso[1]] *= tenso[2]
    malla, kappa = _mesa_y_anfitrion(x, solido), rigidez_barrera(max(1.0, LLENO * h))
    memoria, v = Varilla.curvatura_de(x), np.zeros_like(x)
    n_a, n_l, n_s = (int(round(q * P.FPS)) for q in (ASIENTA, llena, sostiene))
    out, peso, donde = Cuadros(X=[x.copy()]), [0.0], x[0, :2].copy()
    for i in range(1, n_a + n_l + n_s + 1):
        # El peso llega de a poco: el vacío, en lo que no se ve; después, el agua.
        W = VACIO * float(P.suave(2.0 * i / n_a)) + (LLENO - VACIO) * float(P.suave((i - n_a) / n_l))
        memoria = memoria * math.exp(-1.0 / (P.FPS * 0.5))
        var = Varilla(largos, mat, curvatura=memoria)

        def armar_(_, W=W, var=var):
            baja = W / LATERAL                              # hacia abajo el resorte se satura: tira con W y nada más
            S = _ConManos([var], malla, [(np.array([0]), np.array([[*donde, -1000.0]]), -Z, LATERAL, baja)], fijos=(),
                          kappa=kappa, roce=True, eps_roce=eps, tol_fuerza=TOL_USO)
            S.masa = S.masa.copy()
            S.masa[0] += W / (GRAVEDAD / mat.diametro_m)
            return S
        for j in range(1, SUBPASOS + 1):
            x, v = _subpaso(armar_, x, x, malla, x, x.copy(), v, dt, out, i, ultimo=j == SUBPASOS, visc=VISC_USO,
                            rayleigh=RAYLEIGH)
        out.X.append(x.copy())
        peso.append(W)
        if aviso is not None and i % 30 == 0:
            aviso(f"  {i / P.FPS - ASIENTA:5.2f} s: {W:5.1f} N, el balde baja {out.X[min(i, n_a)][0, 2] - x[0, 2]:5.2f} d, a "
                  f"{(out.X[-7][0, 2] - x[0, 2]) * 10 if i > 6 else 0:5.2f} d/s")
    fallas = comprobar(out.X, solido, medio=out.medio)
    return {"X": out.X[n_a:], "peso": np.array(peso[n_a:]), "firme": nf, "llena": (0, n_l), "fallas": fallas,
            "antes": out.X[:n_a], "newton": out.newton}


def cruces(x, eje, r: float, alto: float = ALTO, lejos: float = 12.0) -> str:
    """Los cruces de la cuerda `x` alrededor del poste, en el orden de la cuerda y vistos desde el eje del palo: O por
    encima, U por debajo. La superficie del palo se desenrolla, y se buscan los tramos que se cortan en ella."""
    x = np.asarray(x, float)
    dx, dy = (x[:, :2] - np.asarray(eje, float)[:2]).T
    rad, rt = np.hypot(dx, dy), r + 0.5
    A = np.column_stack([alto - x[:, 2], np.unwrap(np.arctan2(dy, -dx)) * rt])
    n, ok, e, m = len(x), (rad < lejos) & (rad > rt - 1.0), [], 0
    vecinos = np.arange(n - 1)[None] > np.arange(n - 1)[:, None] + 3
    for q in range(-5, 6):
        C = A + [0.0, q * 2 * math.pi * rt]
        i, j = np.nonzero(vecinos & ok[:-1][:, None] & ok[:-1][None]
                          & (np.abs(A[:-1][:, None] - C[:-1][None]).max(-1) < 0.6))
        u, v, w = A[i + 1] - A[i], C[j + 1] - C[j], C[j] - A[i]
        D = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
        D = np.where(np.abs(D) > 1e-12, D, np.inf)
        t, z = (w[:, 0] * v[:, 1] - w[:, 1] * v[:, 0]) / D, (w[:, 0] * u[:, 1] - w[:, 1] * u[:, 0]) / D
        si = (t >= 0) & (t < 1) & (z >= 0) & (z < 1) & np.isfinite(D)
        for a, b in zip(i[si], j[si]):
            e += [(a, m, "O" if rad[a] > rad[b] else "U"), (b, m, "U" if rad[a] > rad[b] else "O")]
            m += 1
    num = {}
    return " ".join(f"{num.setdefault(k, len(num) + 1)}{q}" for _, k, q in sorted(e))


def no_aguanta(cuadros: list, nf: int, eje, r: float) -> list[str]:
    """Las fallas del nudo con el balde: si pierde un cruce, si el balde baja más de `BAJA` o si no se detiene."""
    de = cruces(cuadros[0][nf:], eje, r)
    fallas = []
    for k in [*range(10, len(cuadros) - 1, 10), len(cuadros) - 1]:
        a = cruces(cuadros[k][nf:], eje, r)
        if a != de:
            fallas.append(f"al llenar, el nudo pierde sus cruces en el cuadro {k}: de «{de}» a «{a}»")
            break
    z = np.array([x[0, 2] for x in cuadros])
    if z[0] - z[-1] > BAJA:
        fallas.append(f"al llenarse, el balde baja {z[0] - z[-1]:.1f} d; como mucho, {BAJA}")
    if len(z) > P.FPS and z[-P.FPS - 1] - z[-1] > SE_DETIENE:
        fallas.append(f"el nudo no se detiene: en el último segundo el balde baja {z[-P.FPS - 1] - z[-1]:.2f} d")
    return fallas


def armar(Xs, fases: dict, fallas: list, poste: dict, zc: float, balde: dict, asa: dict, llena=llenar,
          aviso=None) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en la ficha, con sus fases y fallas), el poste, el balde y su asa del
    lugar (sus datos). `llena` da los cuadros del motor (`llenar`)."""
    eje, r = np.asarray(poste["en"], float)[:2], float(poste["r"])
    M = matriz(eje, zc)
    X = [P.en_el_mundo(M, x) for x in Xs]
    n_atado = len(X)
    a, b = fases["apretar"]
    fin = X[-1]
    m = llena(fin, eje, r, *linea(fin[0], eje, r, balde), aviso=aviso)
    nf, cuadros = m["firme"], [np.asarray(x, float) for x in m["X"]]
    cuelga = [colgado(x, nf, eje, r, balde, asa) for x in cuadros]
    hacia_balde = cuelga[0]["hacia"]
    firmes, hecho = [], {}
    for k, W in enumerate(X):
        w = float(P.suave((k - a) / max(b - a, 1)))
        clave = (tuple(np.round(W[0], 6)), round(w, 6))
        if clave not in hecho:
            hacia = (1 - w) * -Z + w * hacia_balde
            hecho[clave] = P.remuestrear(firme_suelto(W[0], P.salida(W, 0, -1), _unitario(hacia)), H)
        firmes.append(hecho[clave])
    # El balde vacío, quieto; y después, el que se llena.
    n_q = int(round(QUIETO * P.FPS))
    orden = [0] * n_q + list(range(len(cuadros)))
    atados = [P.remuestrear(c["firme"], H) for c in cuelga]
    X += [cuadros[k][nf:] for k in orden]
    firmes += [atados[k] for k in orden]
    F, n = len(X), max(len(f) for f in firmes)
    pos = np.full((F, n, 3), np.nan)
    for k, f in enumerate(firmes):
        pos[k, :len(f)] = f
    fases = {**fases, "colgado": (n_atado, n_atado + n_q - 1), "llenar": (n_atado + n_q, F - 1)}
    mov = {}
    for nombre in ("balde", "asa"):
        Ms = np.repeat(np.eye(4)[None], F, axis=0)
        Ms[n_atado:] = [cuelga[k][nombre] for k in orden]
        mov["balde" if nombre == "balde" else "balde-asa"] = Ms
    peso = np.asarray(m["peso"], float)
    agua = np.zeros(F)
    agua[n_atado:] = np.clip((peso[orden] - VACIO) / (LLENO - VACIO), 0.0, 1.0)
    cuerdas = {"firme": {"desde": 0, "pos": pos}}
    con_quiebre, peor = P.quiebres(X, cuerdas, F, [("firme", True), ("X", False)], atado=n_atado)
    z = np.array([x[0, 2] for x in cuadros])
    medidas = {"cuadros": F, "segundos": round(F / P.FPS, 2), "cuadros_atado": n_atado,
               "inclina": [round(cuelga[k]["inclina"], 1) for k in (0, -1)], "baja": round(float(z[0] - z[-1]), 2),
               "baja_nudo": round(float((cuadros[0][nf:, 2] - cuadros[-1][nf:, 2]).mean()), 2),
               "al_final": round(float(z[-61] - z[-1]), 3) if len(z) > 61 else None, "quiebres": peor}
    fallas = (list(fallas) + [f"al llenar: {f}" for f in m["fallas"]] + no_aguanta(cuadros, nf, eje, r)
              + con_quiebre)
    return Escena33(X, fases, fallas, medidas, cuerdas, mov, datos={"agua": agua, "poste": poste, "balde": balde,
                                                                    "asa": asa})


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del balde con los tramos del atado de su lugar (`video.atar`)."""
    from .. import lugares as L
    from ..anfitrion import Poste
    l = L.lugar("cocina")
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), float(modelo.pasos[-1].h))
    return armar(Xs, fases, fallas, l.objeto("poste-repisa-1").datos, Poste(spec.anfitrion).zc,
                 l.objeto("balde").datos, l.objeto("balde-asa").datos, aviso=aviso)
