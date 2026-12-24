"""La previa de una escena de los 33, sola (960 × 540, 30 cuadros por segundo): para revisar el movimiento.

Cada fase va a la velocidad que le dan sus planos y con la toma de su plano (`planos.TOMAS` del lugar), con un corte
entre una y otra, y al final la escena quieta, de cerca y de lejos. Las cuerdas son tubos de un diámetro y los objetos,
cilindros y cajas: la dibuja `prueba_falla.previa_escena`, la de la repisa (render/blender/previa_escena.py). No es el
lugar dibujado: eso viene cuando Gabriel apruebe la primera escena de cada pieza.

Usa la tarjeta: se corre dentro del candado de videos-scout.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

FPS_PREVIA = 30
FPS = 60
QUIETO = 3.0            # s de cada toma con la escena quieta, al final
MADERA, LONA, LINTERNA = (0.57, 0.55, 0.51), (0.55, 0.50, 0.36), (0.20, 0.35, 0.60)

# La de cada escena: (fase o (fase, hasta), velocidad, toma), y las tomas del final, quieta.
LINEAS = {
    "perimetro-de-estacas": {
        "lugar": "tienda",
        "fases": [(("paso 1", "paso 5"), 4.0, "estaca"), ("apretar", 1.0, "estaca-cerca"),
                  ("llevar", 1.0, "perimetro"), ("tensar", 1.0, "perimetro-tenso"),
                  ("las otras estacas", 4.0, "perimetro")],
        # Atada la 4, las demás se ven de lejos: en el video, la cámara se aleja mientras se atan.
        "cortes": {"las otras estacas": ((0.0, "perimetro"), (2.0, "perimetro-lejos"))},
        "final": ["perimetro-lejos"],
    },
    "linterna-en-la-entrada": {
        "lugar": "tienda",
        "fases": [(("paso 1", "paso 5"), 4.0, "palo"), ("apretar", 1.0, "palo-cerca"), ("colgar", 1.0, "linterna")],
        "final": ["palo-cerca", "tienda-lejos"],
    },
    "ojal-del-toldo": {
        "lugar": "comedor",
        "fases": [(("paso 1", "paso 3"), 4.0, "ojal"), ("apretar", 1.0, "ojal-cerca"), ("correr", 1.0, "esquina-poste"),
                  ("atar al poste", 5.0, "poste-nudo"), ("apretar en el poste", 1.0, "poste-nudo"),
                  ("viento", 1.0, "ojal-cerca")],
        "final": ["esquina-alta", "poste-lejos"],
        "final_con": "viento",      # la lona se ve moverse en todo el plano (Gabriel, 21 dic)
    },
}
LINEAS["tendedero-de-argollas"] = {
    "lugar": "arboles",
    "fases": [(("paso 1", "paso 7"), 4.0, "mariposa"), ("apretar", 1.0, "mariposa-cerca"), ("las otras argollas", 4.0, "argollas"),
              ("tensar el tendedero", 2.0, "argollas"), ("colgar", 1.0, "carga"), ("viento", 1.0, "carga")],
    "cortes": {"viento": ((0.0, "carga"), (3.0, "farol-viento"), (6.0, "mariposa-viento"), (9.0, "tendedero-a"),
                          (13.0, "tendedero-b"))},      # los de sus planos
    "final": [],
}
LINEAS["anillo-del-prusik"] = {
    "lugar": "comedor",
    "fases": [(("paso 1", "paso 6"), 4.0, "anillo"), ("apretar", 1.0, "anillo-cerca"), ("viento", 1.0, "esquina-a")],
    "cortes": {"viento": ((0.0, "esquina-a"), (3.0, "anillo-viento"), (7.0, "esquina-a"), (9.0, "toldo-a"))},
    "final": [],
}
LINEAS["cuerda-en-el-gancho"] = {
    "lugar": "almacen",
    "fases": [(("paso 1", "paso 2"), 4.0, "aduja-suelo"), ("colgar", 1.0, "aduja-cerca"), ("sacar el seno", 1.5, "aduja-cerca"),
              ("deshacer", 2.0, "aduja-cerca"), ("caer", 1.0, "aduja-cae"), ("quedar", 1.0, "cuerda-suelo")],
    "cortes": {"deshacer": ((0.0, "aduja-cerca"), (0.9, "aduja-cae")), "caer": ((0.0, "aduja-cae"), (1.1, "cuerda-suelo"))},
    "cortes_vertical": {"caer": ((0.0, "aduja-cae"),)},
    "final": ["cuerda-suelo", "almacen-lejos"],
}
LINEAS["colchoneta-enrollada"] = {
    "lugar": "tienda",
    "fases": [(("paso 1", "paso 5"), 4.0, "colchoneta"), ("apretar", 1.0, "colchoneta-arriba"),
              ("empujar", 1.0, "colchoneta")],
    "final": ["colchoneta-arriba", "colchoneta-lejos"],
}
LINEAS["anillo-de-panoleta"] = {
    "lugar": "tienda",
    "fases": [("quieto", 1.0, "panoleta"), ("subir", 1.0, "panoleta"), ("quedar", 1.0, "panoleta")],
    "final": ["anillo-a", "panoleta", "entrada"],
}
LINEAS["saco-de-arroz"] = {
    "lugar": "cocina",
    "fases": [(("paso 1", "paso 5"), 4.0, "saco"), ("apretar", 1.0, "saco-cerca"),
              ("levantar", 1.0, "saco-sube-cerca")],
    "vertical": {"saco-sube-cerca": ("saco-pie", "saco-nudo")},
    "final": ["saco-cerca", "saco-lejos"],
}
LINEAS["viento-a-la-estaca"] = {
    "lugar": "tienda",
    "fases": [(("paso 1", "paso 4"), 4.0, "tensor"), ("correr", 2.0, "tensor"), ("tensar", 1.0, "tensor-cerca"),
              ("viento", 1.0, "viento-tela")],
    "final": ["tensor-cerca", "tienda-costado"],
}
LINEAS["viento-a-la-anilla"] = {
    "lugar": "tienda",
    "fases": [(("paso 1", "paso 4"), 4.0, "anilla"), ("apretar", 1.0, "anilla-cerca"), ("viento", 1.0, "anilla-tensa"),
              ("soltar", 1.0, "anilla")],
    "final": ["anilla-tensa", "tienda-costado"],
}
LINEAS["viento-al-arbol"] = {
    "lugar": "tienda",
    "fases": [(("paso 1", "paso 5"), 4.0, "arbol"), ("apretar", 1.0, "arbol-cerca"), ("viento", 1.0, "arbol-viento")],
    "cortes": {"viento": ((0.0, "arbol-viento"), (3.0, "arbol-rafaga"), (12.0, "arbol-lejos"))},      # los de sus planos
    "final": [],
}
LINEAS["driza-en-la-roldana"] = {
    "lugar": "asta",
    "fases": [(("paso 1", "paso 3"), 4.0, "ocho"), ("apretar", 1.0, "ocho-cerca"), ("correr", 1.0, "roldana"),
              ("tiron", 0.5, "roldana-cerca")],
    "final": ["roldana", "asta-entera"],
}
LINEAS["tendedero-largo"] = {
    "lugar": "arboles",
    "fases": [(("paso 1", "paso 6"), 4.0, "margarita"), ("apretar", 1.0, "margarita-punta"),
              ("ropa", 1.0, "ropa")],
    "final": ["margarita-tensa", "largo-lejos"],
}
LINEAS["tripode-del-fogon"] = {
    "lugar": "fogon",
    "fases": [(("paso 1", "paso 3"), 4.0, "amarre"), (("paso 4", "paso 5"), 3.0, "amarre-cerca"),
              ("paso 6", 3.0, "amarre-cerca"), ("paso 7", 2.0, "tripode"), ("llenar", 1.0, "tripode")],
    "final": ["amarre", "fogon-lejos"],
    # Mientras el amarre está acostado, estas tomas lo siguen (`datos["junta"]`), desde más arriba: dist, elev, giro.
    "junta": {"amarre": (70.0, 35.0, 0.0), "amarre-cerca": (48.0, 35.0, 15.0)},
}
LINEAS["diagonales-de-la-mesa"] = {
    "lugar": "cocina",
    "fases": [(("paso 1", "paso 4"), 4.0, "diagonal"), (("paso 5", "paso 7"), 3.0, "diagonal-cerca"),
              ("ollas", 1.0, "mesa-diagonal")],
    "final": ["diagonal-cerca", "mesa-lejos"],
}
LINEAS["asta-de-dos-palos"] = {
    "lugar": "asta",
    "fases": [(("paso 1", "paso 3"), 4.0, "amarre"), (("paso 4", "paso 7"), 3.0, "amarre-cerca"),
              ("el otro amarre", 4.0, "amarres"), ("parar el asta", 2.0, "asta-se-para"), ("izar", 2.0, "asta-medio"),
              ("viento", 1.0, "asta-medio")],
    "final": ["amarres-cerca", "amarres", "bandera"],
}
LINEAS["rama-alta"] = {
    "lugar": "arboles",
    "fases": [(("paso 1", "paso 5"), 4.0, "puno"), ("apretar", 3.0, "puno-cerca"), ("lanzar", 1.0, "rama"),
              ("cuelga", 1.0, "puno-colgado")],
    "final": ["puno-colgado", "rama-lejos"],
}
LINEAS["balde-en-el-poste"] = {
    "lugar": "cocina",
    "fases": [(("paso 1", "paso 6"), 4.0, "poste-balde"), ("apretar", 1.0, "poste-balde-cerca"),
              ("llenar", 1.0, "balde-colgado")],
    "final": ["poste-balde-cerca", "balde-lejos"],
}
LINEAS["atado-de-lena"] = {
    "lugar": "lena",
    "fases": [(("paso 1", "paso 5"), 4.0, "braza"), ("apretar", 1.0, "braza-cerca"), ("subir", 1.0, "atado-sube"),
              ("en el aire", 1.0, "braza-arriba"), ("bajar", 1.0, "atado-sube"), ("deshacer", 4.0, "braza-cerca"),
              ("soltar", 1.0, "braza-suelta")],
    "final": ["braza-suelta", "lena-oeste"],
}
MANTA = (0.80, 0.74, 0.62)
ESPUMA = (0.24, 0.36, 0.50)      # la colchoneta
PANOLETA, RIBETE_PANOLETA = (0.69, 0.11, 0.13), (0.13, 0.25, 0.51)
PERCHA, ALAMBRE_GANCHO = (0.62, 0.47, 0.30), (0.30, 0.31, 0.33)
BALDE, ALAMBRE = (0.23, 0.41, 0.63), (0.45, 0.45, 0.47)
BANDERA = (0.15, 0.25, 0.65)
ESQUINA = 25.0          # d: la mitad del pedazo de lona de la previa del ojal, que llega 5 d más allá del ojal


def linea(e, escena: str, vertical: bool = False) -> list[tuple[int, str]]:
    """El cuadro de la escena y la toma de cada cuadro de la previa. En el vertical, las tomas de `vertical` se parten en
    dos: la primera, `planos.AL_PIE` s, y la segunda, lo que queda. Una fase con `cortes` cambia de toma en esos segundos
    de la previa; con `cortes_vertical`, en el vertical en otros."""
    from ..planos import AL_PIE
    L = LINEAS[escena]
    en_dos = L.get("vertical", {}) if vertical else {}
    corta = {**L.get("cortes", {}), **(L.get("cortes_vertical", {}) if vertical else {})}
    out = []
    for fase, vel, toma in L["fases"]:
        de, a = (fase, fase) if isinstance(fase, str) else fase
        f0, f1 = e.fases[de][0], e.fases[a][1]
        n = int(round((f1 - f0) / FPS / vel * FPS_PREVIA))
        una, otra = en_dos.get(toma, (toma, toma))
        cortes = corta.get(fase) or ((0.0, una), (AL_PIE, otra))
        out += [(int(round(f0 + (f1 - f0) * i / max(n, 1))), [t for s, t in cortes if s * FPS_PREVIA <= i][-1])
                for i in range(n)]
    ultimo = len(e.X) - 1
    n = int(round(QUIETO * FPS_PREVIA))
    # Con `final_con` (una fase), las tomas del final muestran lo último de ella, en vez de la escena quieta.
    f0 = e.fases[L["final_con"]][0] if "final_con" in L else ultimo
    for i in range(n * len(L["final"])):
        faltan = (n * len(L["final"]) - 1 - i) * FPS / FPS_PREVIA
        out.append((max(int(round(ultimo - faltan)), f0), L["final"][i // n]))
    return out


def camaras(e, escena: str, lugar, lin: list, tomas: dict, entran: bool = True) -> np.ndarray:
    """La posición y la mira de la cámara en cada (cuadro de la escena, toma) de `lin`: la de la toma (`planos.tomas`) o,
    si la toma sigue algo, la de ese cuadro: la que da la escena (`datos["sigue"]`) o, mientras un amarre se ata
    acostado, la de `LINEAS`. Las que siguen son del horizontal; con las tomas del vertical, se pasan a él. Las que
    entran corridas o se acercan (`planos.entrando`) cuentan desde el primer cuadro de su fase; sin `entran`, no se corren: el
    video las cuenta desde su plano (`practica33.mover_camaras`)."""
    from .. import planos as PL
    camara = np.array([[*tomas[t]["pos"], *tomas[t]["target"]] for _, t in lin], float)
    for i, (k, t) in enumerate(lin):
        toma = PL.TOMAS[lugar.clave][t]
        if entran and ("entra" in toma or "acerca" in toma):
            fase, vel = next((f, v) for f, v, n in LINEAS[escena]["fases"] if n == t)
            f0 = e.fases[fase if isinstance(fase, str) else fase[0]][0]
            camara[i] = PL.entrando(camara[i], toma, (k - f0) / FPS / vel, tomas[t]["aspecto"])
    sigue, siguen = e.datos.get("sigue", {}), LINEAS[escena].get("junta", {})
    if not sigue and not siguen:
        return camara
    base = PL.tomas(lugar, None, 16 / 9)
    if siguen:
        from ..utileria import sol_en_planta
        sol = sol_en_planta(lugar)
        J = np.asarray(e.datos["junta"], float)
    for i, (k, t) in enumerate(lin):
        if t in sigue:
            c = sigue[t][k]
        elif t in siguen and np.linalg.norm(J[k] - J[-1]) > 1.0:
            dist, elev, giro = siguen[t]
            g, el = math.radians(giro), math.radians(elev)
            hz = np.array([sol[0] * math.cos(g) - sol[1] * math.sin(g), sol[0] * math.sin(g) + sol[1] * math.cos(g)])
            mira = J[k] + (np.asarray(base[t]["target"], float) - J[-1])
            c = [*(mira + dist * np.array([hz[0] * math.cos(el), hz[1] * math.cos(el), math.sin(el)])), *mira]
        else:
            continue
        camara[i] = como_la_toma(c, base[t], tomas[t])
        if tomas[t]["aspecto"] < 1.0 and t in e.datos.get("acerca_alto", {}):
            F = np.tile(np.asarray(e.datos["centro"], float), 2)        # en el vertical, lo que se acerca de más
            camara[i] = F + e.datos["acerca_alto"][t][k] * (camara[i] - F)
    return camara


def como_la_toma(c, base: dict, toma: dict) -> np.ndarray:
    """La cámara `c` (posición y mira) que sigue algo desde la toma `base`, del horizontal, llevada a `toma`, la misma en
    el formato que se dibuja: se aleja y corre lo que mira tanto como ella."""
    pos, mira = np.asarray(c, float).reshape(2, 3)
    p0, m0, p1, m1 = (np.asarray(x, float) for x in (base["pos"], base["target"], toma["pos"], toma["target"]))
    d0, d1 = np.linalg.norm(p0 - m0), np.linalg.norm(p1 - m1)
    va = (pos - mira) * d1 / d0
    m = mira + (m1 - m0) * np.linalg.norm(va) / d1
    return np.r_[m + va, m]


def _sin_nan(P) -> np.ndarray:
    """Los puntos de una cuerda con los NaN de la punta (lo que está en la mano) en el último que se ve."""
    P = np.array(P, float)
    ok = np.all(np.isfinite(P), axis=1)
    i = np.flatnonzero(ok)
    P[~ok] = P[i[-1]] if len(i) else 0.0
    return P


def cuerdas_previa(e, cuadros: list[int]) -> list:
    """Las cuerdas de la escena como las toma `previa_escena`: (sus cuadros, el que muestra en cada cuadro de la
    previa, o −1 si todavía no está, y su matriz, la identidad)."""
    F = len(cuadros)
    M = np.repeat(np.eye(4)[None], F, axis=0)
    por_cuadro = [{nombre: P for nombre, P, _ in e.piezas(k)} for k in cuadros]
    out = []
    for nombre in ("cuerda", *e.cuerdas):
        van = [c.get(nombre) for c in por_cuadro]
        hay = [i for i, P in enumerate(van) if P is not None and len(P)]
        if not hay:
            continue
        # Lo que le falta a un cuadro (lo que todavía no se ve de la cuerda, `visible`), en su punta.
        n = max(len(van[i]) for i in hay)
        X = np.asarray([np.vstack([van[i], np.repeat(van[i][-1:], n - len(van[i]), axis=0)]) for i in hay])
        cual = np.full(F, -1)
        cual[hay] = np.arange(len(hay))
        out.append((X, cual, M))
    return out


def objetos_previa(escena: str, e, cuadros: list[int]) -> list[dict]:
    """Lo que la previa dibuja del lugar, en los `cuadros` de la escena: las estacas o el palo de la entrada y la
    linterna, que se mueve, y, para ubicarse, la tienda como una caja."""
    F = len(cuadros)
    quieto = np.repeat(np.eye(4)[None], F, axis=0)
    out = []
    if escena == "linterna-en-la-entrada":
        from .. import lugares as L
        l = L.lugar("tienda")
        p = l.objeto("palo-adelante").datos
        out.append({"tipo": "cilindro", "a": p["a"], "b": p["b"], "r": p["r"], "color": MADERA, "matriz": quieto})
        d = e.datos["linterna"]
        M = np.eye(4)
        M[:3, :3] = L._giro_de_modelo(d["giro"], d["inclina"])
        M[:3, 3] = d["en"]
        (x0, x1), (y0, y1), (z0, z1) = L.LINTERNA_CAJA
        mov = np.asarray(e.movimientos["linterna"])
        out.append({"tipo": "caja", "centro": [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2],
                    "medio": [(x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2], "color": LINTERNA,
                    "matriz": np.asarray([mov[k] @ M for k in cuadros])})
        # La tienda, una caja hasta las anillas del alero (la del viento queda en su cara).
        A = np.array([o.datos["centro"] for o in l.objetos if o.nombre.startswith("anilla-alero")])
        lo, hi = A.min(axis=0), A.max(axis=0)
        alto = float(hi[2]) + 10.0
        out.append({"tipo": "caja", "centro": [*((lo[:2] + hi[:2]) / 2).tolist(), alto / 2],
                    "medio": [*((hi[:2] - lo[:2]) / 2 - 0.5).tolist(), alto / 2], "color": LONA, "matriz": quieto})
    if escena == "ojal-del-toldo":
        from .. import lugares as L
        from .ojal import hacia
        l = L.lugar("comedor")
        p = l.objeto("poste").datos
        out.append({"tipo": "cilindro", "a": [p["en"][0], p["en"][1], 0.0], "b": [p["en"][0], p["en"][1], p["alto"]],
                    "r": p["r"], "color": MADERA, "matriz": quieto})
        # La lona, un pedazo de la esquina que sigue al ojal: en su marco (a lo ancho, hacia el poste y su normal).
        ancla = np.asarray(e.datos["ancla"], float)
        mats = []
        for k in cuadros:
            c, n = np.asarray(e.datos["ojal"]["c"][k], float), np.asarray(e.datos["ojal"]["n"][k], float)
            u = hacia(c, n, ancla)
            M = np.eye(4)
            M[:3, :3] = np.column_stack([np.cross(u, n), u, n])
            M[:3, 3] = c - (ESQUINA - 5.0) * u - 0.2 * n
            mats.append(M)
        out.append({"tipo": "caja", "centro": [0.0, 0.0, 0.0], "medio": [ESQUINA, ESQUINA, 0.15], "color": LONA,
                    "matriz": np.asarray(mats)})
    if escena == "balde-en-el-poste":
        # Los postes y la tabla de la repisa; el balde, en rodajas de su perfil, y su asa, que se mueven. El agua no se ve.
        from .. import lugares as L
        l = L.lugar("cocina")
        for nombre in ("poste-repisa-1", "poste-repisa-2"):
            q = l.objeto(nombre).datos
            x, y = (float(v) for v in q["en"][:2])
            out.append({"tipo": "cilindro", "a": [x, y, 0.0], "b": [x, y, float(q["alto"])], "r": float(q["r"]),
                        "color": MADERA, "matriz": quieto})
        q, t = l.objeto("palo-repisa").datos, l.objeto("tabla-repisa").datos
        out.append({"tipo": "cilindro", "a": q["a"], "b": q["b"], "r": q["r"], "color": MADERA, "matriz": quieto})
        out.append({"tipo": "caja", "centro": t["centro"], "medio": [t["largo"] / 2, t["ancho"] / 2, t["grueso"] / 2],
                    "color": MADERA, "matriz": quieto})
        mov = {k: np.asarray(e.movimientos[k])[cuadros] for k in ("balde", "balde-asa")}
        en, perfil = np.asarray(e.datos["balde"]["en"], float), e.datos["balde"]["perfil"][1:6]
        for (r0, z0), (r1, z1) in zip(perfil[:-1], perfil[1:]):
            n = max(int(round((z1 - z0) / 1.5)), 1)
            for i in range(n):
                za, zb = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
                out.append({"tipo": "cilindro", "a": (en + [0.0, 0.0, za]).tolist(), "b": (en + [0.0, 0.0, zb]).tolist(),
                            "r": float(r0 + (r1 - r0) * (i + 0.5) / n), "color": BALDE, "matriz": mov["balde"]})
        A = np.asarray(e.datos["asa"]["puntos"], float)[::3]
        for a, b in zip(A[:-1], A[1:]):
            out.append({"tipo": "cilindro", "a": a.tolist(), "b": b.tolist(), "r": float(e.datos["asa"]["r"]),
                        "color": ALAMBRE, "matriz": mov["balde-asa"]})
    if escena == "saco-de-arroz":
        # El saco, como tres cilindros de su perfil (el cuerpo, el hombro y la boca), que se mueven con él.
        sa = e.datos["saco"]
        en = np.asarray(sa["en"], float)
        mov = np.asarray(e.movimientos["saco"])[cuadros]
        for (z0, z1, r) in ((0.0, 33.0, 12.4), (33.0, 41.0, 7.5), (41.0, 50.0, 1.5)):
            out.append({"tipo": "cilindro", "a": (en + [0.0, 0.0, z0]).tolist(), "b": (en + [0.0, 0.0, z1]).tolist(),
                        "r": r, "color": MANTA, "matriz": mov})
    if escena == "tendedero-largo":
        # Los árboles B y C, y cada prenda (una caja de su ancho y lo que cuelga) y sus prensas, que se mueven.
        from .. import lugares as L
        from .. import utileria as U
        l = L.lugar("arboles")
        p = next(q for nombre, slug, q in l.nudos if slug == "margarita")
        for nombre in p["arboles"]:
            # El tronco no es redondo ni va derecho: el cilindro va por su eje a la altura de la cuerda, con lo que mide ahí
            # donde es más delgado, para que las vueltas del nudo no queden adentro.
            T = U.Tronco(l.objeto(nombre).datos)
            x, y = (float(v) for v in T.eje(p["alto"]))
            r = min(float(T.radio(a, p["alto"])) for a in np.linspace(0.0, 2 * np.pi, 72))
            out.append({"tipo": "cilindro", "a": [x, y, 0.0], "b": [x, y, 400.0], "r": r, "color": MADERA, "matriz": quieto})
        for nombre, mov in e.movimientos.items():
            o = l.objeto(nombre).datos
            w = np.asarray(o["w"], float)
            G = np.eye(4)
            G[:3, :3] = np.column_stack([w, np.cross([0.0, 0.0, 1.0], w), [0.0, 0.0, 1.0]])
            if nombre.startswith("prensa"):
                c, medio, color = np.asarray(o["en"], float) + [0.0, 0.0, 0.5], [0.6, 0.5, 3.5], MADERA
            else:
                c = np.asarray(o["medio"], float) - [0.0, 0.0, o["alto"] / 2]
                medio, color = [o["ancho"] / 2, 0.5, o["alto"] / 2], [v / 255 for v in o["color"]]
            # La caja va derecha en el origen y se gira y se lleva a su lugar: G, alrededor de su centro.
            T = np.eye(4)
            T[:3, 3] = c
            out.append({"tipo": "caja", "centro": [0.0, 0.0, 0.0], "medio": medio, "color": color,
                        "matriz": np.asarray([np.asarray(mov)[k] @ T @ G for k in cuadros])})
    if escena == "tendedero-de-argollas":
        out += _argollas(e, cuadros, quieto)
    if escena == "driza-en-la-roldana":
        # El asta (sus dos palos), la roldana y la cornamusa. La driza va sola: la bandera ya está guardada.
        from .. import lugares as L
        l = L.lugar("asta")
        for nombre in ("asta-abajo", "asta-arriba"):
            p = l.objeto(nombre).datos
            out.append({"tipo": "cilindro", "a": p["a"], "b": p["b"], "r": p["r"], "color": MADERA, "matriz": quieto})
        r = l.objeto("roldana").datos
        c, n = np.asarray(r["centro"], float), np.asarray(r["eje"], float)
        ancho = r["ancho"] / 2 + r["cachete"]
        out.append({"tipo": "cilindro", "a": (c - ancho * n).tolist(), "b": (c + ancho * n).tolist(),
                    "r": r["radio"] + r["sale"], "color": (0.55, 0.55, 0.58), "matriz": quieto})
        k = l.objeto("cornamusa").datos
        base = np.asarray(k["base"], float)
        out.append({"tipo": "caja", "centro": (base + [-2.5, 0.0, 0.0]).tolist(), "medio": [2.5, 1.0, 8.0],
                    "color": (0.3, 0.3, 0.32), "matriz": quieto})
    if escena == "asta-de-dos-palos":
        # Los dos palos, la roldana, la cornamusa y la bandera, que se mueven, y las tres estacas.
        from .. import lugares as L
        l = L.lugar("asta")
        for nombre in ("asta-abajo", "asta-arriba"):
            p = l.objeto(nombre).datos
            out.append({"tipo": "cilindro", "a": p["a"], "b": p["b"], "r": p["r"], "color": MADERA,
                        "matriz": np.asarray(e.movimientos[nombre])[cuadros]})
        r = l.objeto("roldana").datos
        c, n = np.asarray(r["centro"], float), np.asarray(r["eje"], float)
        ancho = r["ancho"] / 2 + r["cachete"]
        out.append({"tipo": "cilindro", "a": (c - ancho * n).tolist(), "b": (c + ancho * n).tolist(),
                    "r": r["radio"] + r["sale"], "color": (0.55, 0.55, 0.58),
                    "matriz": np.asarray(e.movimientos["roldana"])[cuadros]})
        base = np.asarray(l.objeto("cornamusa").datos["base"], float)
        out.append({"tipo": "caja", "centro": (base + [-2.5, 0.0, 0.0]).tolist(), "medio": [2.5, 1.0, 8.0],
                    "color": (0.3, 0.3, 0.32), "matriz": np.asarray(e.movimientos["cornamusa"])[cuadros]})
        b = l.objeto("bandera").datos
        arriba, abajo = np.asarray(b["arriba"], float), np.asarray(b["abajo"], float)
        out.append({"tipo": "caja", "centro": [arriba[0] - b["largo"] / 2, arriba[1], (arriba[2] + abajo[2]) / 2],
                    "medio": [b["largo"] / 2, 0.3, (arriba[2] - abajo[2]) / 2 + b["borde"]], "color": BANDERA,
                    "matriz": np.asarray(e.movimientos["bandera"])[cuadros]})
        for k in (1, 2, 3):
            p = l.objeto(f"estaca-{k}").datos
            out.append({"tipo": "cilindro", "a": p["a"], "b": p["b"], "r": p["r"], "color": MADERA, "matriz": quieto})
    if escena == "viento-al-arbol":
        # El árbol, un cilindro (junto al nudo lo es), y la tienda, una caja que termina en el palo de atrás.
        from .. import lugares as L
        l = L.lugar("tienda")
        o, c = l.objeto("arbol").datos, np.asarray(l.objeto("anilla-palo-atras").datos["centro"], float)
        out.append({"tipo": "cilindro", "a": [*o["en"], 0.0], "b": [*o["en"], 400.0], "r": o["r"], "color": MADERA,
                    "matriz": quieto})
        medio = [L.TIENDA_L / 2, L.TIENDA_A / 2, c[2] / 2 - 2.0]
        out.append({"tipo": "caja", "centro": [0.0, 0.0, medio[2]], "medio": medio, "color": LONA, "matriz": quieto})
    if escena in ("viento-a-la-estaca", "viento-a-la-anilla"):
        from .. import lugares as L
        from .tensor import VIENTO
        l = L.lugar("tienda")
        p = next(q for nombre, slug, q in l.nudos if slug == "tensor-ajustable")
        v = next(v for v in p["vientos"] if v["nombre"] == VIENTO)
        e_ = l.objeto(v["estaca"]).datos
        out.append({"tipo": "cilindro", "a": e_["a"], "b": e_["b"], "r": e_["r"], "color": MADERA, "matriz": quieto})
        # Su anilla, en pedacitos rectos.
        an = l.objeto(v["anilla"]).datos
        c, n, w = (np.asarray(an[q], float) for q in ("centro", "normal", "tira"))
        s = np.linspace(0.0, 2 * np.pi, 17)[:, None]
        aro = c + an["R"] * (np.cos(s) * w + np.sin(s) * np.cross(n, w))
        for a, b in zip(aro, aro[1:]):
            out.append({"tipo": "cilindro", "a": a.tolist(), "b": b.tolist(), "r": an["r"], "color": (0.45, 0.46, 0.5),
                        "matriz": quieto})
        # La tienda, una caja hasta las anillas del alero (la del viento queda en su cara).
        A = np.array([o.datos["centro"] for o in l.objetos if o.nombre.startswith("anilla-alero")])
        lo, hi = A.min(axis=0), A.max(axis=0)
        alto = float(hi[2]) + 10.0
        out.append({"tipo": "caja", "centro": [*((lo[:2] + hi[:2]) / 2).tolist(), alto / 2],
                    "medio": [*((hi[:2] - lo[:2]) / 2 - 0.5).tolist(), alto / 2], "color": LONA, "matriz": quieto})
    if escena == "tripode-del-fogon":
        # Las tres patas, que se mueven; el aro de piedras, para ubicarse; la olla y su cadena, que bajan.
        from .. import lugares as L
        l = L.lugar("fogon")
        for k in range(3):
            p = l.objeto(f"pata-{k}").datos
            out.append({"tipo": "cilindro", "a": p["a"], "b": p["b"], "r": p["r"], "color": MADERA,
                        "matriz": np.asarray(e.movimientos[f"pata-{k}"])[cuadros]})
        out.append({"tipo": "cilindro", "a": [0.0, 0.0, 0.0], "b": [0.0, 0.0, 10.0], "r": 60.0,
                    "color": (0.5, 0.5, 0.5), "matriz": quieto})
        o = l.objeto("olla").datos
        en = np.asarray(o["en"], float)
        mov = np.asarray(e.movimientos["olla"])[cuadros]
        out.append({"tipo": "cilindro", "a": en.tolist(), "b": (en + [0.0, 0.0, 22.0]).tolist(), "r": o["r"],
                    "color": (0.25, 0.25, 0.27), "matriz": mov})
        arriba = np.asarray(l.objeto("cadena").datos["eslabones"][0], float).mean(axis=0)
        out.append({"tipo": "cilindro", "a": (en + [0.0, 0.0, 30.0]).tolist(), "b": arriba.tolist(), "r": 0.5,
                    "color": (0.3, 0.3, 0.32), "matriz": mov})
    if escena == "diagonales-de-la-mesa":
        # La mesa entera con sus diagonales, y las ollas y la taza, que bajan.
        from .. import lugares as L
        l = L.lugar("cocina")
        for o in l.objetos:
            if o.tipo == "palo" and o.nombre != "palo-repisa":
                out.append({"tipo": "cilindro", "a": o.datos["a"], "b": o.datos["b"], "r": o.datos["r"],
                            "color": MADERA, "matriz": quieto})
        for nombre, mov in e.movimientos.items():
            o = l.objeto(nombre).datos
            en = np.asarray(o["en"], float)
            out.append({"tipo": "cilindro", "a": en.tolist(), "b": (en + [0.0, 0.0, o.get("alto", 6.0)]).tolist(),
                        "r": o["r"], "color": BANDERA, "matriz": np.asarray(mov)[cuadros]})
    if escena == "atado-de-lena":
        # Los palitos del atado, que se mueven con él; el tronco de al lado, el árbol y la rama.
        from .. import lugares as L
        l = L.lugar("lena")
        at, mov = e.datos["atado"], np.asarray(e.movimientos["atado"])[cuadros]
        a, b = np.asarray(at["a"], float), np.asarray(at["b"], float)
        w = (b - a) / np.linalg.norm(b - a)
        u, v = np.cross(w, [0.0, 0.0, 1.0]), np.array([0.0, 0.0, 1.0])
        for i, q in enumerate(at["palitos"]):
            c = q["u"] * u + q["v"] * v
            out.append({"tipo": "cilindro", "a": (a + c - q["antes"] * w).tolist(), "b": (b + c + q["despues"] * w).tolist(),
                        "r": q["r"], "color": tuple(m * (0.8 + 0.1 * (i % 4)) for m in MADERA), "matriz": mov})
        q = l.objeto("tronco-10").datos
        out.append({"tipo": "cilindro", "a": q["a"], "b": q["b"], "r": float(np.mean(q["r"])), "color": MADERA, "matriz": quieto})
        out.append({"tipo": "cilindro", "a": [*L.ARBOL_LENA, 0.0], "b": [*L.ARBOL_LENA, 700.0], "r": L.ARBOL_LENA_R,
                    "color": MADERA, "matriz": quieto})
        r = l.objeto("rama").datos
        for q in np.arange(-15.0, 320.0, 5.0):
            (a, _, _), (b, _, _), g = (L.en_la_rama(r, v) for v in (q, q + 5.0, max(q + 2.5, 0.0)))
            out.append({"tipo": "cilindro", "a": a.tolist(), "b": b.tolist(), "r": g[1], "color": MADERA, "matriz": quieto})
    if escena == "rama-alta":
        # El árbol A y su rama, con su grosor.
        from .. import lugares as L
        from .. import utileria as U
        l = L.lugar("arboles")
        T = U.Tronco(l.objeto("arbol-a").datos)
        x, y = (float(v) for v in T.eje(300.0))
        out.append({"tipo": "cilindro", "a": [x, y, 0.0], "b": [x, y, 700.0], "r": float(l.objeto("arbol-a").datos["r"]),
                    "color": MADERA, "matriz": quieto})
        # La rama, que se afina: en pedazos de 5 d, cada uno con el grosor de su medio.
        r = l.objeto("rama").datos
        for q in np.arange(-15.0, 220.0, 5.0):
            (a, _, _), (b, _, _), g = (L.en_la_rama(r, v) for v in (q, q + 5.0, max(q + 2.5, 0.0)))
            out.append({"tipo": "cilindro", "a": a.tolist(), "b": b.tolist(), "r": g[1], "color": MADERA, "matriz": quieto})
    if escena == "colchoneta-enrollada":
        out += _colchoneta(e, cuadros, quieto)
    if escena == "cuerda-en-el-gancho":
        out += _almacen(quieto)
    if escena == "anillo-de-panoleta":
        out += _panoleta(e, cuadros, quieto)
    if LINEAS[escena]["lugar"] == "comedor" and escena != "ojal-del-toldo":
        from . import comedor
        out += comedor.objetos(cuadros)
    if escena == "perimetro-de-estacas":
        from .. import lugares as L
        l = L.lugar("tienda")
        for o in l.objetos:
            if o.tipo == "estaca":
                out.append({"tipo": "cilindro", "a": o.datos["a"], "b": o.datos["b"], "r": o.datos["r"],
                            "color": MADERA, "matriz": quieto})
        out.append({"tipo": "caja", "centro": [0.0, 0.0, 90.0], "medio": [137.5, 112.5, 90.0], "color": LONA,
                    "matriz": quieto})
    return out


def _argollas(e, cuadros: list[int], quieto) -> list[dict]:
    """Los árboles A y B, y lo que cuelga de cada mariposa, que se mueve: su gancho en S en palitos, y la bolsa, la taza y el farol en
    cilindros de su tamaño."""
    from .. import lugares as L
    from .. import utileria as U
    l = L.lugar("arboles")
    p = next(q for nombre, slug, q in l.nudos if slug == "mariposa-alpina")
    METAL = (0.30, 0.31, 0.33)
    out = []
    for nombre in p["arboles"]:
        T = U.Tronco(l.objeto(nombre).datos)
        x, y = (float(v) for v in T.eje(p["alto"]))
        r = min(float(T.radio(a, p["alto"])) for a in np.linspace(0.0, 2 * np.pi, 72))
        out.append({"tipo": "cilindro", "a": [x, y, 0.0], "b": [x, y, 400.0], "r": r, "color": MADERA, "matriz": quieto})

    def barra(nombre, a, b, r, color):
        out.append({"tipo": "cilindro", "a": list(map(float, a)), "b": list(map(float, b)), "r": float(r), "color": color,
                    "matriz": np.asarray(e.movimientos[nombre])[cuadros]})
    for k, q in enumerate(p["argollas"], 1):
        g = l.objeto(f"gancho-{k}").datos
        Q = np.asarray(g["puntos"], float)[::6]
        for a, b in zip(Q[:-1], Q[1:]):
            barra(f"gancho-{k}", a, b, g["r"], METAL)
        W = Q[np.argmin(Q[:, 2])]
        o = l.objeto(q["que"]).datos
        if q["que"] == "bolsa":
            en = np.asarray(o["en"], float)
            perfil = np.asarray(o["perfil"], float)
            for (r0, z0), (r1, z1) in zip(perfil[:-1], perfil[1:]):
                if z1 - z0 > 0.2:
                    barra("bolsa", en + [0, 0, z0], en + [0, 0, z1], (r0 + r1) / 2, LONA)
            barra("bolsa", en + [0, 0, o["boca"][0]], W, 0.4, LONA)
        elif q["que"] == "taza":
            M, r = np.asarray(o["matriz"], float), o["r"]
            barra("taza", M[:3, 3], M[:3, 3] + 2.1 * r * M[:3, 2], r, ESPUMA)
        else:
            asa = np.asarray(o["asa"], float)
            barra("farol", [asa[0], asa[1], o["pie"]], [asa[0], asa[1], o["pie"] + 5.0], 7.5, METAL)
            barra("farol", [asa[0], asa[1], o["pie"] + 5.0], [asa[0], asa[1], o["pie"] + 20.0], 5.0, (0.85, 0.80, 0.55))
            barra("farol", [asa[0], asa[1], o["pie"] + 20.0], [asa[0], asa[1], asa[2] - 5.0], 4.0, METAL)
            f = np.linspace(0.0, np.pi, 9)
            A = asa + np.column_stack([L.FAROL_ASA * np.cos(f), 0 * f, L.FAROL_ASA * (np.sin(f) - 1)])
            for a, b in zip(A[:-1], A[1:]):
                barra("farol", a, b, 0.25, METAL)
    return out


def _almacen(quieto) -> list[dict]:
    """El perchero con su viga y sus ganchos, y las otras adujas, como bultos de su tamaño: la del medio es la de la escena."""
    from .. import lugares as L
    l = L.lugar("almacen")
    METAL = (0.30, 0.31, 0.33)
    out = []

    def barra(a, b, r, color):
        out.append({"tipo": "cilindro", "a": list(map(float, a)), "b": list(map(float, b)), "r": float(r), "color": color,
                    "matriz": quieto})
    for o in l.objetos:
        if o.nombre.startswith("perchero") or o.nombre == "viga":
            barra(o.datos["a"], o.datos["b"], o.datos["r"], MADERA)
        elif o.nombre.startswith("gancho"):
            Q = np.asarray(o.datos["puntos"], float)[::5]
            for a, b in zip(Q[:-1], Q[1:]):
                barra(a, b, o.datos["r"], METAL)
    p = next(q for nombre, _, q in l.nudos if nombre == "aduja")
    for k, (W, g) in enumerate(zip(np.asarray(p["ganchos"], float), p["gruesos"])):
        if k != L.ADUJA_FOCO:
            barra(W + [0, 0, -40 * g], W + [0, 0, -1.5 * g], 5.0 * g, ESPUMA)
    return out


def _panoleta(e, cuadros: list[int], quieto) -> list[dict]:
    """La percha y su gancho en palitos, el palo de la entrada, la tienda como una caja, y la pañoleta: sus dos brazos en rodajas, cada
    una con el grueso y el lugar que tiene en cada cuadro, y las dos orillas del triángulo de atrás."""
    from .. import lugares as L
    from .panoleta import percha_en_la_tienda, tela_de
    out, T = [], tela_de(e)
    for nombre, (Q, r) in percha_en_la_tienda().items():
        for a, b in zip(Q[:-1], Q[1:]):
            out.append({"tipo": "cilindro", "a": a.tolist(), "b": b.tolist(), "r": r,
                        "color": PERCHA if nombre == "madera" else ALAMBRE_GANCHO, "matriz": quieto})
    for q in T.orillas():
        for i, j in zip(q[:-1], q[1:]):
            a, b = (T.atras[0][k] for k in (i, j))
            out.append({"tipo": "cilindro", "a": a.tolist(), "b": b.tolist(), "r": 0.3, "color": RIBETE_PANOLETA, "matriz": quieto})
    V = np.stack([T.rollo(k)[::4, :-2] for k in cuadros])                                   # (cuadros, filas, lados, 3)
    C = V.mean(axis=2)
    r = np.sqrt(np.prod(np.ptp(V[..., :2], axis=2) / 2, axis=-1))
    for i in range(V.shape[1] - 1):
        a, b = C[:, i], C[:, i + 1]
        eje = b - a
        z = eje / np.linalg.norm(eje, axis=1)[:, None]
        x = np.cross(z, [1.0, 0.0, 0.0])
        x /= np.linalg.norm(x, axis=1)[:, None]
        M = np.repeat(np.eye(4)[None], len(cuadros), axis=0)
        g = np.maximum((r[:, i] + r[:, i + 1]) / 2, 0.05)
        M[:, :3, :3] = np.stack([x * g[:, None], np.cross(z, x) * g[:, None], eje], axis=2)
        M[:, :3, 3] = a
        out.append({"tipo": "cilindro", "a": [0.0, 0.0, 0.0], "b": [0.0, 0.0, 1.0], "r": 1.0, "color": PANOLETA, "matriz": M})
    p = L.lugar("tienda").objeto("palo-adelante").datos
    out.append({"tipo": "cilindro", "a": p["a"], "b": p["b"], "r": p["r"], "color": MADERA, "matriz": quieto})
    out.append({"tipo": "caja", "centro": [0.0, 0.0, 90.0], "medio": [134.0, 112.5, 90.0], "color": LONA, "matriz": quieto})
    return out


def _colchoneta(e, cuadros: list[int], quieto) -> list[dict]:
    """La colchoneta en rodajas a lo largo de su eje, cada una con su radio en cada cuadro (`colchoneta.cara`), y detrás, la
    tienda como una caja y el palo de su entrada."""
    from .. import lugares as L
    from .colchoneta import cara
    c = e.datos["colchoneta"]
    w = np.asarray(c["eje"], float)
    libre, fondo = (np.asarray(c[k], float)[cuadros] for k in ("libre", "fondo"))
    base = np.column_stack([w, np.cross([0.0, 0.0, 1.0], w), [0.0, 0.0, 1.0]])
    orillas = np.linspace(-c["largo"] / 2, c["largo"] / 2, 51)
    out = []
    for i, (a, b) in enumerate(zip(orillas[:-1], orillas[1:])):
        r = cara((a + b) / 2, libre, fondo)
        M = np.repeat(np.eye(4)[None], len(cuadros), axis=0)
        # La rodaja mide 1 de radio y la matriz la agranda de través.
        M[:, :3, :3] = np.einsum("ij,fj,kj->fik", base, np.column_stack([np.ones(len(r)), r, r]), base)
        M[:, :3, 3] = np.column_stack([np.tile(c["en"], (len(r), 1)), libre])
        out.append({"tipo": "cilindro", "a": (a * w).tolist(), "b": (b * w).tolist(), "r": 1.0, "color": ESPUMA, "matriz": M})
    l = L.lugar("tienda")
    p = l.objeto("palo-adelante").datos
    out.append({"tipo": "cilindro", "a": p["a"], "b": p["b"], "r": p["r"], "color": MADERA, "matriz": quieto})
    out.append({"tipo": "caja", "centro": [0.0, 0.0, 90.0], "medio": [134.0, 112.5, 90.0], "color": LONA, "matriz": quieto})
    return out


def previa(e, escena: str, destino: Path, nombre: str | None = None, aviso=print) -> Path:
    """La previa de la escena `e` (una `Escena33`) en `destino`/<nombre>.mp4."""
    from .. import planos as PL
    from ..prueba_falla import previa_escena
    lin = linea(e, escena)
    cuadros = [k for k, _ in lin]
    from .. import lugares as L
    lugar = L.lugar(LINEAS[escena]["lugar"])
    tomas = PL.tomas(lugar, None, 16 / 9)     # también las de `dist`, `elev` y `giro`
    camara = camaras(e, escena, lugar, lin, tomas)
    aviso(f"  previa de {escena}: {len(lin)} cuadros")
    return previa_escena(cuerdas_previa(e, cuadros), objetos_previa(escena, e, cuadros), camara, Path(destino),
                         nombre or escena, aviso, fov=PL.FOV)
