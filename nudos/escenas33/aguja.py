"""«En la práctica» del nudo aguja: la driza atada al destorcedor de la bandera (`destorcedor-de-la-bandera`).

En el asta (`lugares.asta`), con la bandera del lugar. Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos,** con el destorcedor en la mano, abajo, donde la bandera empieza a subir, y apartado del asta (`APARTA`): junto
   a ella, el chicote la atravesaría al recogerlo. La driza sale del nudo derecha a la roldana, da la vuelta y su otra
   punta cuelga. La cámara es la de la toma, que va donde va el nudo (`datos["sigue"]`). Lo que sigue del chicote está en la
   mano, y cae al terminar el paso 5.
2. **Apretar:** se tira del firme por la roldana, y el destorcedor queda en línea con él.
3. **Izar:** la bandera, ya enganchada en sus dos destorcedores, sube. Aparece en el corte: antes no está. Empieza donde la
   mano todavía alcanza la otra punta de la driza: nunca toca el suelo (Gabriel, 21 dic).
4. **Viento:** la bandera gira y los destorcedores giran con ella; la driza no se tuerce: solo el seno que pasa por el ojo sigue
   un poco a su alambre. La bandera, con el nudo, se mece desde la roldana, y la driza vibra, con el motor.

La driza es una sola cuerda y no se estira. La pieza: el pedazo del nudo en `X`, del firme al chicote; de la otra punta al
firme, en `cuerdas["driza"]`; y del chicote a la cola de la bandera, en `cuerdas["cola"]`.
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from .cornamusa import Punta, junto_a_la_bandera, movidos, ralo
from .pieza import Escena33
from .redondo import GIRAN, IZA, LEJOS, SE_IZAN, Driza, _u, vaiven
from .roldana import Camino

ESCENA = "destorcedor-de-la-bandera"
Z = np.array([0.0, 0.0, 1.0])
APARTA = np.array([-33.0, 6.0])     # d: de su lugar a donde se ata, en planta
H_COLA = 0.25           # d: los nodos de lo que va junto a la bandera, con la copia del ocho
H_DRIZA = 0.5           # d: y los de la driza, del firme a la otra punta
CAE = 90                # cuadros antes del final del paso 5 en que la mano suelta lo que sigue del chicote
DA_LA_VUELTA = 1.6      # d: el radio con que lo que sigue del chicote dobla hacia abajo
EMPAREJA = 8.0          # cuadros: con lo que se suaviza el giro del destorcedor hacia el firme
VIENTO_S = 16.0         # s
TENSION = 12.0          # N: con lo que la bandera tira de la driza
TENSION_LADO = 8.0      # N: y con lo que tira del tramo que baja junto a ella
H_VIENTO = 2.0          # d: los nodos de los dos en el motor
SE_MECE = 0.35          # la parte de lo que se correría la punta del asta que se corre la bandera, con el nudo
LIBRE = 14.0            # d: de cada nudo a donde empieza a vibrar ese tramo, y a donde ya bajó derecho del chicote
GAZA = 7.0              # d: del ojo del destorcedor hacia arriba, lo que el seno del nudo sigue al alambre que gira
GAZA_ABAJO = 45.0       # d: y del ojo de abajo, en el tramo que baja junto a la bandera
GIRO, GIRO_S = 24.0, 6.4    # grados y s: lo que el viento cambia de lado, y cada cuánto vuelve
TOMAS = ("aguja", "aguja-cerca")


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def campo():
    """El viento de la escena: hacia donde vuela la bandera (−x), con tres ráfagas, y cambia de lado para que la bandera
    gire."""
    from ..fisica.viento import Campo, Racha
    from .viento import Gira
    base = Campo(np.array([-1.0, 0.0, 0.0]), media=4.0, desde=0.0, subir=1.5,
                 rachas=(Racha(3.0, 2.5, 3.0), Racha(7.5, 2.5, 4.0), Racha(12.0, 2.0, 3.0)))
    aire = Gira(base, lambda t: math.radians(GIRO) * math.sin(2 * math.pi * t / GIRO_S))
    aire.w, aire.media = base.w, base.media         # los usa `redondo.vaiven`
    return aire


def hacia_la_roldana(ojo, afuera) -> np.ndarray:
    """La rotación de la ficha con su firme (−x) hacia `afuera` y su cara (+z) hacia +y, como en el lugar."""
    x = _u(np.asarray(ojo, float) - afuera)
    z = _u(np.array([0.0, 1.0, 0.0]) - x[1] * x)
    return np.column_stack([x, np.cross(z, x), z])


def giros(Xs: list, D: float) -> np.ndarray:
    """Lo que gira la ficha alrededor del alambre del ojo en cada cuadro para que su firme siga derecho hacia la roldana,
    a D d del ojo por −x."""
    from scipy.ndimage import gaussian_filter1d
    out = []
    for x in Xs:
        p, t = x[0, :2], _u(x[0, :2] - x[15, :2])
        b = float(p @ t)
        w = p + (-b + math.sqrt(max(b * b - float(p @ p) + D * D, 0.0))) * t
        out.append(-math.atan2(-w[1], -w[0]))
    return gaussian_filter1d(np.array(out), EMPAREJA, mode="nearest")


def gira_z(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def lo_que_sigue(p, t, lado, i0: int, largo: float) -> np.ndarray:
    """Lo que sigue del chicote, que termina en p hacia t: da la vuelta y cuelga con la forma que tiene en su lugar, `lado` (de
    la cola a la punta del chicote, que da la vuelta desde su nodo i0), hasta `largo` d."""
    from ..lugares import _tramo
    abajo = lado[:i0 + 1][::-1] + (np.asarray(p, float) - lado[-1])
    A, q, t = P.arco(p, t, [0.0, -1.0, 0.0], DA_LA_VUELTA)         # primero hacia atrás: así siempre dobla para el mismo lado
    B, q, _ = P.arco(q, t, -Z, DA_LA_VUELTA)
    A = P.unir(A, B)
    for _ in range(4):
        C = P.unir(A, _tramo(q, -Z, abajo[0], -Z, 0.0, 60, mano=4.0))
        abajo = abajo + (P.largo(C) + P.largo(abajo) - largo) * Z
    return P.unir(C, abajo)


def sopla(quieta: Camino, tramos: dict, segundos: float) -> tuple:
    """La driza quieta en el viento: lo que se mueve cada uno de sus `tramos` (de dónde a dónde de ella, y su tensión), con
    el motor, y las fallas y medidas."""
    from .viento import al_viento
    out, fallas, medidas = {}, [], {}
    for nombre, (a, b, tension) in tramos.items():
        C = quieta(np.linspace(a, b, int(math.ceil((b - a) / H_VIENTO)) + 1))
        v = al_viento(ralo(C, H_VIENTO), campo(), segundos, tension=tension)
        out[nombre] = np.asarray(movidos(C, v))
        fallas += [f"viento, {nombre}: {x}" for x in v.fallas]
        medidas[nombre] = v.medidas
    return out, fallas, medidas


def armar(Xs: list, fases: dict, fallas: list, d: dict, des: dict, bandera: dict, tomas: dict, h: float, soplar=sopla,
          aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en la ficha, del firme al chicote, con sus fases y fallas), las partes de la
    driza del lugar `d` (`lugares.partes_de_la_driza`), los datos del destorcedor de arriba y de la bandera, y las `tomas`
    del horizontal. Los nodos del nudo, cada h."""
    from ..lugares import OJO_DESTORCEDOR
    Xs = [np.asarray(x, float) for x in Xs]
    driza, punta = Driza(d), Punta(d["cuelga"], d["ocho"])
    lado, afuera = junto_a_la_bandera(driza, d), np.asarray(d["afuera"], float)
    BAJA = driza.baja(bandera)
    L_nudo, n_x = P.largo(Xs[-1]), len(Xs[-1])
    sigue = P.unir(d["vuelta"], driza.por[int(np.argmin(np.linalg.norm(driza.por - np.asarray(d["vuelta"], float)[-1], axis=1))):])

    # La driza en su lugar, con la bandera s d más abajo: de la cola a la otra punta.
    def en_su_lugar(s: float) -> np.ndarray:
        if s <= 0.0:
            return P.unir(lado, driza.sube, d["vuelta"], d["baja"], d["cornamusa"], d["cuelga"], d["ocho"])
        L = lado - s * Z
        sube = P.unir(L, np.linspace(L[-1], driza.sube[0], max(int(s / 2.0), 1) + 1), driza.sube, sigue)
        return punta.con_ocho(sube, largo)
    largo = P.largo(en_su_lugar(0.0))
    s_c = driza.junta                           # de la cola a la punta del chicote de la ficha
    s_f = s_c + L_nudo                          # y a la de su firme
    q_c = np.linspace(s_c, 0.0, int(math.ceil(s_c / H_COLA)) + 1)
    q_x = np.linspace(s_f, s_c, n_x)
    s_n = largo - P.largo(P.unir(d["cornamusa"], d["cuelga"], d["ocho"]))       # donde empieza la vuelta de cornamusa
    q_d = np.r_[np.linspace(largo, s_n, int(math.ceil((largo - s_n) / H_COLA)) + 1)[:-1],
                np.linspace(s_n, s_f, int(math.ceil((s_n - s_f) / H_DRIZA)) + 1)]

    # Dónde se ata: a la distancia de la roldana a que está el nudo al empezar a izar, apartado del asta.
    abajo = Camino(en_su_lugar(BAJA))
    ojo_l = np.asarray(des["base"], float) + OJO_DESTORCEDOR[2] * (np.asarray(des["R"], float) @ Z)     # el eje del alambre
    i_af = int(np.argmin(np.linalg.norm(abajo.G - afuera, axis=1)))
    D = float(abajo.w[i_af]) - s_f + float(np.linalg.norm(Xs[-1][0, :2]))
    u = np.r_[ojo_l[:2] + APARTA - afuera[:2], 0.0]
    ojo = afuera + u - math.sqrt(D * D - float(u @ u)) * Z
    R0 = hacia_la_roldana(ojo, afuera)
    gira = giros(Xs, D)
    en_ficha = np.array([0.0, 0.0, OJO_DESTORCEDOR[2]])
    Ms = [P.matriz(R0 @ gira_z(a), ojo - R0 @ en_ficha) for a in gira]
    # Dónde el tramo que baja junto a la bandera termina de dar la vuelta, viniendo del chicote.
    w_l = Camino(lado).w
    i0 = int(np.searchsorted(w_l, s_c - LIBRE))
    lado_c = P.unir(lado[:int(np.searchsorted(w_l, s_c))], Camino(lado)(s_c))

    X, D_, C_ = [], [], []
    n_atado, k5 = len(Xs) - 1, fases["paso 5"][1]
    for k, x in enumerate(Xs):
        W = P.en_el_mundo(Ms[k], x)
        t = _u(W[0] - W[15])
        recto = P.curva(W[0], t, afuera, _u(afuera - W[0]), mano=6.0, n=300)
        arriba = Camino(punta.con_ocho(P.unir(recto, sigue), largo - s_f))
        X.append(W)
        D_.append(arriba(q_d - s_f))
        if k < k5 - CAE:
            C_.append(np.vstack([W[-1], np.full((len(q_c) - 1, 3), np.nan)]))
            continue
        c = Camino(lo_que_sigue(W[-1], _u(W[-1] - W[-6]), lado_c, i0, s_c))(s_c - q_c)
        c[1:][(s_c - q_c)[1:] > s_c * min((k - k5 + CAE) / CAE, 1.0) ** 2] = np.nan
        C_.append(c)
    out = {n: fases[n] for n in (*(f"paso {j}" for j in range(1, 6)), "apretar")}

    # Izar: la bandera aparece en el corte, en el cuadro que sigue.
    n_i, n_v = _q(IZA), _q(VIENTO_S)
    izado = [BAJA * (1.0 - float(P.suave(f / n_i))) for f in range(n_i + 1)]
    for s in izado:
        C = Camino(en_su_lugar(s))
        X.append(C(q_x)), D_.append(C(q_d)), C_.append(C(q_c))
    i_izar = n_atado + 1
    out["izar"] = (i_izar, i_izar + n_i)

    # El viento: la bandera gira y se mece desde la roldana, con el nudo, y la driza vibra.
    corre, giro = vaiven(campo(), n_v + 1)
    corre = np.column_stack([SE_MECE * corre, np.zeros(len(corre))])
    s_af = float(C.w[int(np.argmin(np.linalg.norm(C.G - afuera, axis=1)))])
    s_ad = float(C.w[int(np.argmin(np.linalg.norm(C.G - np.asarray(d["adentro"], float), axis=1)))])
    s_top = float(P.largo(lado))                # de ahí a la roldana, la driza va derecha
    s_ojo = float(P.largo(P.unir(d["cola"], d["ocho-abajo"], d["envuelve"])))
    vibra, malas, med = soplar(C, {"driza": (s_ad, s_n, TENSION), "lado": (s_ojo + LIBRE, s_c - LIBRE, TENSION_LADO)}, VIENTO_S)
    eje = np.asarray(bandera["arriba"], float)
    ojo_z = float(ojo_l[2])

    def pesos(q, Q) -> tuple[np.ndarray, np.ndarray]:
        """De cada nodo (a q d de la cola, en Q), cuánto se mece con la bandera y cuánto gira con los destorcedores."""
        mece = np.interp(q, [0.0, s_top - 2.0, s_top, s_top + 2.0, s_af], [1.0, 1.0, 1.0 - 0.5 / (s_af - s_top), 1.0 - 2.0 / (
            s_af - s_top), 0.0])
        g = np.where(q > s_c, 1.0 - P.suave((Q[:, 2] - ojo_z) / GAZA), 1.0 - P.suave((q - s_ojo) / GAZA_ABAJO))
        return mece, np.where(q > s_top, 0.0, g)
    partes = [(q, C(q)) for q in (q_x, q_d, q_c)]
    pesan = [pesos(q, Q) for q, Q in partes]
    for f in range(1, n_v + 1):
        hechas = []
        for (q, Q), (mece, g) in zip(partes, pesan):
            a = giro[f] * g
            c, s = np.cos(a)[:, None], np.sin(a)[:, None]
            r = Q - eje
            N = Q + mece[:, None] * corre[f]
            N[:, :2] += (c - 1.0) * r[:, :2] + s * np.column_stack([-r[:, 1], r[:, 0]])
            for m, (de, a_) in zip((vibra["driza"], vibra["lado"]), ((s_ad, s_n), (s_ojo + LIBRE, s_c - LIBRE))):
                m = m[min(f, len(m) - 1)]
                w = np.linspace(de, a_, len(m))
                N += np.column_stack([np.interp(q, w, m[:, j], left=0.0, right=0.0) for j in range(3)])
            hechas.append(N)
        X.append(hechas[0]), D_.append(hechas[1]), C_.append(hechas[2])
    out["viento"] = (out["izar"][1], len(X) - 1)
    F = len(X)

    # Los destorcedores, la bandera y sus ojales. Mientras se ata, solo está el destorcedor de arriba, en la mano.
    M_l = np.linalg.inv(P.matriz(np.asarray(des["R"], float), np.asarray(des["base"], float)))
    movimientos = {}
    for nombre in SE_IZAN:
        N = np.repeat(np.eye(4)[None], F, axis=0)
        N[:i_izar, 2, 3] = LEJOS
        if nombre == "destorcedor":
            N[:i_izar] = [M @ M_l for M in Ms]
        N[i_izar:i_izar + n_i + 1, 2, 3] = -np.asarray(izado)
        b = i_izar + n_i + 1
        c, s = np.cos(giro[1:]), np.sin(giro[1:])
        N[b:, 0, 0], N[b:, 0, 1], N[b:, 1, 0], N[b:, 1, 1] = c, -s, s, c
        N[b:, :3, 3] = eje - np.einsum("kij,j->ki", N[b:, :3, :3], eje) + corre[1:]
        movimientos[nombre] = N

    cuerdas = {"driza": {"desde": 0, "pos": D_}, "cola": {"desde": 0, "pos": C_}}
    quiebres, peor = [], {}
    for a, b, atado in ((0, i_izar, i_izar), (i_izar, F, 0)):
        f_, p_ = P.quiebres(X[a:b], {n: {"desde": 0, "pos": c["pos"][a:b]} for n, c in cuerdas.items()}, b - a,
                            [("driza", False), ("X", False), ("cola", False)], atado=atado)
        quiebres += [f"{x} (contado desde el {a})" for x in f_]
        peor |= {n: (v, k + a) for n, (v, k) in p_.items()}
    # En los pasos, los quiebres del nudo son los del atado del video; los de lo que agrega la escena, no.
    f_, p_ = P.quiebres([np.vstack([x[:20]]) for x in X[:i_izar]], {"driza": {"desde": 0, "pos": D_[:i_izar]}}, i_izar,
                        [("driza", False), ("X", False)])
    quiebres += [f"al atar, {x}" for x in f_]
    peor |= {f"{n}, al atar": v for n, v in p_.items()}
    van = np.repeat((ojo - ojo_l)[None], F, axis=0)
    van[i_izar:] = 0.0
    sigue_ = {t: np.array([[*(np.asarray(tomas[t]["pos"], float) + v), *(np.asarray(tomas[t]["target"], float) + v)] for v in van])
              for t in TOMAS}
    mas_baja = float(bandera["abajo"][2]) - BAJA - float(bandera["largo"])
    otra = np.linalg.norm(np.concatenate([np.asarray(X[:i_izar])[:, ::5].reshape(-1, 3)])[:, :2] - [0.0, 2.7], axis=1)
    medidas = {"cuadros": F, "segundos": round((F - 1) / P.FPS, 2), "cuadros_atado": n_atado + 1,
               "se_ata_a": [round(float(v), 1) for v in ojo], "bandera_sube": round(BAJA, 1),
               "bandera_lo_mas_bajo": round(mas_baja, 1), "chicote_al_asta": round(float(otra.min()) - 3.0, 1),
               "destorcedor_gira_al_apretar": round(math.degrees(float(np.ptp(gira))), 1),
               "bandera_gira": [round(math.degrees(float(v)), 1) for v in (giro.min(), giro.max())],
               "se_mece": round(float(np.linalg.norm(corre, axis=1).max()), 2), "viento": med,
               "quiebre": max((v for n, (v, _) in peor.items() if not n.endswith(P.EN_EL_ATADO)), default=0.0),
               "quiebres": peor}
    return Escena33(X, out, list(fallas) + malas + quiebres, medidas, cuerdas=cuerdas, movimientos=movimientos,
                    datos={"sigue": sigue_})


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del nudo aguja con los tramos del atado del video (`video.atar`)."""
    from .. import lugares as L
    from .. import planos as PL
    l = L.lugar("asta")
    p = next(q for nombre, slug, q in l.nudos if nombre == "driza")
    d = L.partes_de_la_driza("vuelta-de-cornamusa", p, l, aviso)
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    return armar(Xs, fases, fallas, d, l.objeto("destorcedor").datos, l.objeto("bandera").datos, PL.tomas(l, None, 16 / 9), h,
                 aviso=aviso)
