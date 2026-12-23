"""La prueba de las telas con el motor (`tasks/t/prueba-telas.md`): `python -m nudos.escenas33.telas_prueba <tela> [paso]`,
con la tela `bandera`, `tienda`, `ropa` o `lona` y el paso `motor` (la corrida, a un .npz), `mide` o `dibuja`; sin paso, los
tres. `… telas_prueba blender <tela> <hoy|motor> [toma]` dibuja su toma, y `junta <tela> [toma]`, las dos lado a lado. Todo va a `D:/nudos/pruebas-motor/telas/`. No toca ningún video ni ningún lugar."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

from .. import lugares as L
from .. import planos as PL
from . import telas as T
from . import telas_dibujo as D

DESTINO = Path("D:/nudos/pruebas-motor/telas")
Z = np.array([0.0, 0.0, 1.0])


def va(nombre: str) -> Path:
    """Dónde se guarda cómo va la corrida de una tela."""
    DESTINO.mkdir(parents=True, exist_ok=True)
    return DESTINO / f"{nombre}-va.npz"


def guardar(nombre: str, t: T.Tela, **mas) -> Path:
    va(nombre).unlink(missing_ok=True)
    ruta = DESTINO / f"{nombre}.npz"
    X = np.asarray(t.X, np.float32)
    np.savez_compressed(ruta, X=X, F=t.caras, medidas=json.dumps(t.medidas), **mas)
    print(f"{ruta}: {ruta.stat().st_size / 1e6:.1f} MB", flush=True)
    return ruta


def leer(nombre: str) -> dict:
    with np.load(DESTINO / f"{nombre}.npz") as z:
        d = {k: z[k] for k in z.files}
    d["medidas"] = json.loads(str(d["medidas"]))
    d["MB"] = round((DESTINO / f"{nombre}.npz").stat().st_size / 1e6, 1)
    return d


def escribir(nombre: str, medidas: dict) -> None:
    (DESTINO / f"{nombre}-medidas.json").write_text(json.dumps(medidas, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(medidas, ensure_ascii=False, indent=1), flush=True)


def al_eje(P, a, b) -> np.ndarray:
    """La distancia de los puntos P al segmento de a a b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    s = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(P - a - s[:, None] * (b - a), axis=1)


# --------------------------------------------------------------------------
# La bandera: el izar y el viento de `redondo` (15 s)
# --------------------------------------------------------------------------
class Asta:
    """Lo que hacen hoy el asta, la driza y la bandera mientras se iza y con el viento."""

    def __init__(self, con_driza: bool = True):
        from . import puesto as P
        from . import redondo as R
        self.R, self.l = R, L.lugar("asta")
        self.b = self.l.objeto("bandera").datos
        self.aire = T.ya_sopla(R.campo())
        self.n_iza = int(round(R.IZA * T.FPS))
        self.n = self.n_iza + int(round(R.VIENTO_S * T.FPS)) + 1
        self.punta, self.gira = R.vaiven(self.aire, self.n - self.n_iza)
        self.driza = None
        ruta = DESTINO / "driza.npz"
        if ruta.exists():
            with np.load(ruta) as z:
                self.BAJA, self.quieta, self.lado = float(z["baja"]), z["quieta"], z["lado"]
        elif con_driza:
            pd = next(q for nombre, _, q in self.l.nudos if nombre == "driza")
            self.driza = R.Driza(L.partes_de_la_driza("vuelta-de-cornamusa", pd, self.l))
            self.BAJA, self.quieta, self.lado = self.driza.baja(self.b), self.driza.quieta, self.driza.lado
            DESTINO.mkdir(parents=True, exist_ok=True)
            np.savez(ruta, baja=self.BAJA, quieta=self.quieta, lado=self.lado)
        self.suave = P.suave

    def baja(self, k: float) -> float:
        """Lo que le falta por subir a la bandera en el cuadro k."""
        return self.BAJA * (1.0 - float(self.suave(min(max(k / self.n_iza, 0.0), 1.0))))

    def matriz(self, k: float) -> np.ndarray:
        """La del asta en el cuadro k."""
        f = min(max(k - self.n_iza, 0.0), len(self.punta) - 1.0)
        i = min(int(f), len(self.punta) - 2)
        return self.R.ladeada(self.punta[i] + (f - i) * (self.punta[i + 1] - self.punta[i]))

    def ojales(self, k: float) -> list:
        M, s = self.matriz(k), self.baja(k)
        return [M[:3, :3] @ (np.asarray(self.b[q], float) - s * Z) + M[:3, 3] for q in ("arriba", "abajo")]

    def hoy(self, k: int) -> np.ndarray:
        """La bandera de hoy: la malla quieta, que sube y gira entera."""
        if not hasattr(self, "quieta_b"):
            self.quieta_b = np.asarray(L.malla_bandera(self.b)["V"], float)
        g = float(self.gira[max(k - self.n_iza, 0)])
        eje = np.asarray(self.b["arriba"], float)
        G = self.R._rodrigues(Z, g)
        M = self.matriz(k)
        return ((self.quieta_b - eje) @ G.T + eje - self.baja(k) * Z) @ M[:3, :3].T + M[:3, 3]

    def cuerda(self, k: int) -> np.ndarray:
        """El tramo de la driza junto a la bandera y lo que sigue hasta la roldana."""
        s, M = self.baja(k), self.matriz(k)
        Q = np.vstack([self.lado - s * Z, self.quieta[len(self.lado):]]) if s > 0 else self.quieta
        return Q @ M[:3, :3].T + M[:3, 3]

    def palos(self) -> list:
        r, y0, y1 = L.ejes_del_asta()
        z0 = -L.ASTA_ENTIERRA
        za = z0 + L.ASTA_LARGO - L.ASTA_TRASLAPE
        return [(np.array([0, y0, z0]), np.array([0, y0, z0 + L.ASTA_LARGO]), r),
                (np.array([0, y1, za]), np.array([0, y1, za + L.ASTA_LARGO]), r)]


def bandera_motor() -> None:
    a = Asta()
    f = T.FPS
    t = T.bandera(a.b, a.aire, (a.n - 1) / f, previo=T.PREVIO, anclas=lambda s: a.ojales(s * f + a.n_iza), inicio=-a.n_iza / f,
                  guarda=va("bandera"))
    guardar("bandera", t)


def bandera_mide() -> None:
    a, d = Asta(), leer("bandera")
    X = d["X"].astype(float)
    m = {"corrida": d["medidas"], "MB": d["MB"]}
    zmin = X[:, :, 2].min(1)
    hoy = np.array([a.hoy(k)[:, 2].min() for k in range(0, len(X), 3)])
    m["suelo"] = {"motor_d": round(float(zmin.min()), 1), "motor_cm": round(float(zmin.min()) * 0.8, 1),
                  "cuadro": int(zmin.argmin()), "en_el_viento_d": round(float(zmin[a.n_iza:].min()), 1),
                  "hoy_d": round(float(hoy.min()), 1)}
    palo, dri, pd, cuadros = [], [], 1e9, range(0, len(X), 2)
    from scipy.spatial import cKDTree
    from . import puesto as P
    for k in cuadros:
        M = a.matriz(k)
        q = (X[k] - M[:3, 3]) @ M[:3, :3]
        palo.append(min(float((al_eje(q, p0, p1) - r).min()) for p0, p1, r in a.palos()))
        s = a.baja(k)
        C = np.vstack([a.lado - s * Z, a.quieta[len(a.lado):]]) if s > 0 else a.quieta
        C = P.remuestrear(C, 0.5) if hasattr(P, "remuestrear") else C
        dri.append(float(cKDTree(C).query(q)[0].min()) - L.DRIZA_R)
    m["palo"] = {"menor_d": round(min(palo), 2), "cuadro": int(2 * np.argmin(palo))}
    m["driza"] = {"menor_d": round(min(dri), 2), "cuadro": int(2 * np.argmin(dri)),
                  "quieta_hoy_d": round(float(cKDTree(a.quieta).query(a.hoy(a.n_iza))[0].min()) - L.DRIZA_R, 2)}
    m["se_atraviesa"] = T.se_atraviesa(X, d["F"])
    m["forma"] = {"motor": T.cambia_de_forma(X[a.n_iza:]),
                  "hoy": T.cambia_de_forma(np.array([a.hoy(k) for k in range(a.n_iza, len(X))]))}
    # La punta de abajo y la orilla del asta: lo que se dobla.
    nu, nv = L.BANDERA_REJILLA
    G = X.reshape(len(X), nu, nv, 3)
    o = G[:, 0, 1:nv - 1]
    e0, e1 = G[:, 1, 1][:, None], G[:, 1, nv - 2][:, None]
    w = (e1 - e0) / np.linalg.norm(e1 - e0, axis=2, keepdims=True)
    q = G[:, 1, 1:nv - 1] - e0
    m["orilla_panza_d"] = round(float(np.linalg.norm(q - (q * w).sum(2, keepdims=True) * w, axis=2).max()), 2)
    m["ojales_error_d"] = round(float(max(np.abs(G[k, 1, [1, nv - 2]] - a.ojales(k)).max() for k in range(0, len(X), 5))), 3)
    escribir("bandera", m)


def bandera_dibuja() -> None:
    a, d = Asta(), leer("bandera")
    F, mat = d["F"], L.malla_bandera(a.b)["material"]
    col = np.array([(0, 43, 127), (242, 242, 240), (206, 17, 38)], float)[mat]

    def resto(k):
        M = a.matriz(k)
        out = [D.linea(np.linspace(p0, p1, 40) @ M[:3, :3].T + M[:3, 3], r, (142, 116, 86)) for p0, p1, r in a.palos()]
        return out + [D.linea(a.cuerda(k)[::4], L.DRIZA_R, (232, 220, 190))]
    hoy = lambda k: [D.tela(a.hoy(k), F, col)] + resto(k)
    motor = lambda k: [D.tela(d["X"][k], F, col)] + resto(k)
    tomas = PL.tomas(a.l, None, 16 / 9)
    n0, f = a.n_iza, T.FPS
    cam = {t: D.Camara(tomas[t]) for t in ("bandera-medio", "bandera", "asta-medio")}
    D.tira(DESTINO / "bandera-dibujo-tira.png", cam["bandera-medio"], [n0, n0 + 3 * f, n0 + 5 * f, n0 + 8 * f], hoy, motor)
    D.video(DESTINO / "bandera-dibujo.mp4", cam["bandera-medio"], range(n0, n0 + 10 * f, 2), hoy, motor)
    D.video(DESTINO / "bandera-izar-dibujo.mp4", cam["asta-medio"], range(0, n0 + 3 * f, 2), hoy, motor)


# --------------------------------------------------------------------------
# La tienda: el viento de `tensor` (15 s)
# --------------------------------------------------------------------------
def tienda_motor() -> None:
    from . import tensor
    t = T.tienda(T.ya_sopla(tensor.campo()), 15.0, guarda=va("tienda"))
    guardar("tienda", t)
    np.savez_compressed(DESTINO / "tienda-nodos.npz", X=t.nodos)


def tienda_malla() -> None:
    """La malla de la tienda de nuevo, de los nodos guardados, sin repetir la corrida."""
    with np.load(DESTINO / "tienda-nodos.npz") as z:
        X = z["X"]
    k, panos, lona = T.lona_tienda()
    V, m = T.tienda_en_su_malla(X, lona.X0, panos, lona.donde, k)
    guardar("tienda", T.Tela("tienda", V, m["F"], medidas=leer("tienda")["medidas"]))


def tienda_mide() -> None:
    d, l = leer("tienda"), L.lugar("tienda")
    X, m0 = d["X"].astype(float), L.malla_tienda()
    V = np.asarray(m0["V"], float)
    m = {"corrida": d["medidas"], "MB": d["MB"]}
    mueve = np.linalg.norm(X - V, axis=2)
    k, i = np.unravel_index(mueve.argmax(), mueve.shape)
    m["mueve_desde_hoy"] = {"mayor_d": round(float(mueve[k, i]), 2), "cuadro": int(k), "donde": V[i].round(0).tolist()}
    vaiven = np.linalg.norm(np.ptp(X, axis=0), axis=1)
    m["va_y_viene_d"] = {"mayor": round(float(vaiven.max()), 2), "donde": V[vaiven.argmax()].round(0).tolist(),
                         "medio": round(float(vaiven.mean()), 2)}
    # Las cuerdas: lo que se corre la tela en cada anilla.
    m["anillas_d"] = {}
    for o in l.objetos:
        if o.tipo == "anilla":
            j = int(np.argmin(np.linalg.norm(V - np.asarray(o.datos["centro"], float), axis=1)))
            m["anillas_d"][o.nombre] = round(float(np.linalg.norm(X[:, j] - V[j], axis=1).max()), 3)
    m["palos_d"] = {}
    for o in l.objetos:
        if o.nombre in ("palo-adelante", "palo-atras"):
            a, b, r = (np.asarray(o.datos[q], float) for q in ("a", "b", "r"))
            cerca = np.flatnonzero((np.abs(V[:, 0] - a[0]) < 20) & (V[:, 2] > 1) & (np.linalg.norm(V - [0, 0, 0], axis=1) > 0))
            dist = np.array([(al_eje(X[k][cerca], a, b) - r).min() for k in range(0, len(X), 3)])
            m["palos_d"][o.nombre] = {"motor": round(float(dist.min()), 2),
                                      "hoy": round(float((al_eje(V[cerca], a, b) - r).min()), 2)}
    m["suelo_d"] = round(float(X[:, :, 2].min()), 2)
    lona = d["F"][m0["material"] == 0]                 # sin el piso, que es una sola cara
    m["se_atraviesa"] = T.se_atraviesa(X, lona, cada=30)
    m["se_atraviesa_hoy"] = T.Cruces(lona, len(V)).en(V)
    escribir("tienda", m)


def tienda_dibuja() -> None:
    d, l = leer("tienda"), L.lugar("tienda")
    m0 = L.malla_tienda()
    V, F = np.asarray(m0["V"], float), d["F"]
    col = np.where(m0["material"][:, None] == 1, [[90, 84, 70]], [[186, 164, 118]]).astype(float)
    resto = []
    an = {o.nombre: o.datos for o in l.objetos if o.tipo == "anilla"}
    et = {o.nombre: o.datos for o in l.objetos if o.tipo == "estaca"}
    for o in l.objetos:
        if o.nombre.startswith("palo-"):
            resto.append(D.linea(np.linspace(o.datos["a"], o.datos["b"], 20), float(o.datos["r"]), (142, 116, 86)))
        if o.tipo == "estaca" and not o.nombre.startswith("perimetro"):
            resto.append(D.linea([o.datos["pie"], o.datos["b"]], 1.2, (120, 96, 70)))
    for nombre, _, p in l.nudos:
        if nombre == "vientos":
            for v in p["vientos"]:
                e = np.asarray(et[v["estaca"]]["b"], float) if v["estaca"] else np.array(
                    [L.ARBOL_TIENDA[0] + L.ARBOL_TIENDA_R, 0.0, L.ARBOL_NUDO])
                resto.append(D.linea(np.linspace(an[v["anilla"]]["centro"], e, 30), 0.5, (214, 92, 40)))
    hoy = lambda k: [D.tela(V, F, col)] + resto
    motor = lambda k: [D.tela(d["X"][k], F, col)] + resto
    tomas = PL.tomas(l, None, 16 / 9)
    cam = {t: D.Camara(tomas[t]) for t in ("viento-tela", "tienda-costado", "anilla-tensa")}
    f, sol = T.FPS, np.array([-0.62, -0.35, 0.7])         # el sol de la tienda viene de −x
    D.tira(DESTINO / "tienda-dibujo-tira.png", cam["tienda-costado"], [0, 2 * f, int(6.5 * f), 9 * f], hoy, motor, sol=sol)
    D.video(DESTINO / "tienda-dibujo.mp4", cam["tienda-costado"], range(0, 9 * f, 2), hoy, motor, sol=sol)
    D.video(DESTINO / "tienda-cerca-dibujo.mp4", cam["viento-tela"], range(0, 9 * f, 2), hoy, motor, sol=sol)


# --------------------------------------------------------------------------
# La ropa del tendedero largo (la mariposa alpina), 7,5 s, y la lona de la leña (el fugitivo), 10 s
# --------------------------------------------------------------------------
ROPA_S, ROPA_PREVIO, LONA_S = 7.5, 2.5, 10.0


def ropa() -> list:
    return [o for o in L.lugar("arboles").objetos if o.tipo == "ropa"]


def ropa_motor(*cuales) -> None:
    for o in ropa():
        if not cuales or o.nombre in cuales or o.datos["prenda"] in cuales:
            guardar(o.nombre, T.prenda(o.datos, T.ya_sopla(T.campo_ropa(o.datos["w"])), ROPA_S, ROPA_PREVIO,
                                       guarda=va(o.nombre)))


def ropa_mide() -> None:
    m = {}
    for o in ropa():
        d, V = leer(o.nombre), np.asarray(L.malla_ropa(o.datos)["V"], float)
        X = d["X"].astype(float)
        medio, w = np.asarray(o.datos["medio"], float), np.asarray(o.datos["w"], float)
        w = w / np.linalg.norm(w)
        cuerda = np.array([(al_eje(q, medio - 40 * w, medio + 40 * w) - L.DRIZA_R).min() for q in X[::3]])
        m[o.nombre] = {"corrida": d["medidas"], "MB": d["MB"], "suelo_d": round(float(X[:, :, 2].min()), 1),
                       "cuerda_d": {"motor": round(float(cuerda.min()), 2),
                                    "hoy": round(float((al_eje(V, medio - 40 * w, medio + 40 * w) - L.DRIZA_R).min()), 2)},
                       "se_atraviesa": T.se_atraviesa(X, d["F"], cada=5), "se_atraviesa_hoy": T.Cruces(d["F"], len(V)).en(V),
                       "forma": T.cambia_de_forma(X)}
    escribir("ropa", m)


def ropa_dibuja() -> None:
    from PIL import Image
    l, ps = L.lugar("arboles"), ropa()
    M = {o.nombre: L.malla_ropa(o.datos) for o in ps}
    X = {o.nombre: leer(o.nombre)["X"] for o in ps}
    resto = []
    for o in l.objetos:
        if o.tipo == "arbol":
            c = np.asarray(o.datos["en"], float)[:2]
            resto.append(D.linea(np.linspace([*c, 0], [*c, 260], 30), float(o.datos["r"]), (112, 92, 72)))
    a, b = (np.asarray(q.datos["medio"], float) for q in (ps[0], ps[-1]))
    u = (b - a) / np.linalg.norm(b - a)
    resto.append(D.linea(np.linspace(a - 60 * u, b + 60 * u, 60), L.DRIZA_R, (232, 220, 190)))
    hoy = lambda k: [D.tela(M[n]["V"], M[n]["F"], c) for n, c in col.items()] + resto
    motor = lambda k: [D.tela(X[n][k], M[n]["F"], c) for n, c in col.items()] + resto
    col = {o.nombre: o.datos["color"] for o in ps}
    cam = {t: D.Camara(c) for t, c in PL.tomas(l, None, 16 / 9).items() if t in ("ropa", "tendedero-b", "largo-lejos")}
    f = T.FPS
    D.tira(DESTINO / "ropa-dibujo-tira.png", cam["ropa"], [0, int(2.5 * f), 5 * f, int(6.5 * f)], hoy, motor)
    D.video(DESTINO / "ropa-dibujo.mp4", cam["ropa"], range(0, int(ROPA_S * f), 2), hoy, motor)
    D.cuadro(cam["tendedero-b"], motor(0), "tendedero-b").save(DESTINO / "ropa-en-su-toma.png")


def lona_datos() -> dict:
    return L.lugar("lena").objeto("lona-pila").datos


def lona_motor() -> None:
    guardar("lona-2", T.lona_de_la_lena(lona_datos(), T.campo_lena(), LONA_S, guarda=va("lona-2")))


def lona_mide() -> None:
    o, d = lona_datos(), leer("lona-2")
    X, V = d["X"].astype(float), np.asarray(L.lona_sobre_la_pila(o["pila"], o["esquina"])["V"], float)
    Lp, A, H = o["pila"]["medidas"]
    cx, cy = o["pila"]["centro"]
    forma = T.caja([cx, cy, H / 2], np.array([Lp / 2, A / 2, H / 2]), L.CANTO)
    hondo = np.array([forma(q)[0].min() for q in X[::3]])
    m = {"corrida": d["medidas"], "MB": d["MB"], "suelo_d": round(float(X[:, :, 2].min()), 2),
         "pila_d": {"motor": round(float(hondo.min()), 2), "hoy": round(float(forma(V)[0].min()), 2)},
         "se_atraviesa": T.se_atraviesa(X, d["F"], cada=5), "se_atraviesa_hoy": T.Cruces(d["F"], len(V)).en(V),
         "forma": T.cambia_de_forma(X), "desde_hoy_d": round(float(np.linalg.norm(X - V, axis=2).max()), 1),
         "sube_d": round(float((X[:, :, 2] - V[:, 2]).max()), 1), "primer_cuadro_d": round(float(np.abs(X[0] - V).max()), 4)}
    escribir("lona-2", m)


def lona_dibuja() -> None:
    l, o, d = L.lugar("lena"), lona_datos(), leer("lona-2")
    m0 = L.lona_sobre_la_pila(o["pila"], o["esquina"])
    (Lp, A, H), (cx, cy) = o["pila"]["medidas"], o["pila"]["centro"]
    esq = np.array([[sx * Lp / 2 + cx, sy * A / 2 + cy, z] for z in (0, H) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    # La pila, en tablas, para que la tela que queda detrás no se dibuje delante.
    cara = []
    for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)):
        for r in range(10):
            for q in range(8):
                g = lambda a_, b_: esq[i] + a_ * (esq[j] - esq[i]) + b_ * (esq[i + 4] - esq[i])
                cara.append([g(r / 10, q / 8), g((r + 1) / 10, q / 8), g((r + 1) / 10, (q + 1) / 8), g(r / 10, (q + 1) / 8)])
    cara = np.array(cara)
    pila = D.tela(cara.reshape(-1, 3), np.arange(4 * len(cara)).reshape(-1, 4), (138, 100, 66))
    resto = [pila] + [D.linea([np.asarray(p) + [-3, 0, 2], np.asarray(p) + [3, 0, 2]], 4.0, (120, 118, 112)) for p in m0["piedras"]]
    col = (150, 108, 62)
    hoy = lambda k: [D.tela(m0["V"], m0["F"], col)] + resto
    motor = lambda k: [D.tela(d["X"][k], m0["F"], col)] + resto
    tomas = PL.tomas(l, None, 16 / 9)
    cam = {t: D.Camara(tomas[t]) for t in ("lona-viento", "pila-lona")}
    f, sol = T.FPS, np.array([-0.62, -0.35, 0.7])         # el sol de la leña viene de −x
    D.tira(DESTINO / "lona-2-dibujo-tira.png", cam["pila-lona"], [0, 3 * f, 5 * f, int(7.5 * f)], hoy, motor, sol=sol)
    D.video(DESTINO / "lona-2-dibujo.mp4", cam["pila-lona"], range(0, 9 * f, 2), hoy, motor, sol=sol)
    D.video(DESTINO / "lona-2-cerca-dibujo.mp4", cam["lona-viento"], range(0, 9 * f, 2), hoy, motor, sol=sol)


# --------------------------------------------------------------------------
# Las tomas en Blender (con la tarjeta: dentro del candado de videos-scout)
# --------------------------------------------------------------------------
def _gira(eje, ang: float) -> np.ndarray:
    c, s = np.cos(ang), np.sin(ang)
    M = np.eye(4)
    M[:3, :3] = [[c, -s, 0], [s, c, 0], [0, 0, 1]]
    M[:3, 3] = np.asarray(eje, float) - M[:3, :3] @ eje
    return M


def _en_la_bandera(version: str, cuadros) -> tuple:
    """La bandera en el marco del asta (la cámara va con ella: el asta se mece menos de 1 cm por metro), en las dos."""
    a = Asta()
    ojo = {n: np.asarray(a.b[q], float) for n, q in (("ojal-bandera-arriba", "arriba"), ("ojal-bandera-abajo", "abajo"))}
    X = leer("bandera")["X"].astype(float) if version == "motor" else None
    giro = T.giro_de_la_orilla(X) if version == "motor" else None
    out = []
    for k in cuadros:
        sube = np.eye(4)
        sube[2, 3] = -a.baja(k)
        if version == "hoy":
            G = (sube @ _gira(ojo["ojal-bandera-arriba"], float(a.gira[max(k - a.n_iza, 0)]))).tolist()
            out.append({"movimientos": {n: G for n in a.R.GIRAN}})
        else:
            M = a.matriz(k)
            out.append({"telas": {"bandera": (X[k] - M[:3, 3]) @ M[:3, :3]},
                        "movimientos": {n: (sube @ _gira(p, float(giro[k, j]))).tolist() for j, (n, p) in enumerate(ojo.items())}})
    return a.l, out


def _quieta_hoy(lugar: str, telas: dict):
    def en(version: str, cuadros) -> tuple:
        if version == "hoy":
            return L.lugar(lugar), [{}]
        X = {n: leer(ruta)["X"] for n, ruta in telas.items()}
        return L.lugar(lugar), [{"telas": {n: x[k] for n, x in X.items()}} for k in cuadros]
    return en


BLENDER = {"bandera": (_en_la_bandera, "bandera-medio", 216 + 120, 6.0), "izada": (_en_la_bandera, "bandera-medio", 96, 3.0),
           "tienda": (_quieta_hoy("tienda", {"tienda": "tienda"}), "tienda-costado", 60, 6.0),
           "ropa": (_quieta_hoy("arboles", {f"{p[0]}-{k}": f"{p[0]}-{k}" for k, p in enumerate(L.ROPA, 1)}), "ropa", 90, 6.0),
           "lona-2": (_quieta_hoy("lena", {"lona-pila": "lona-2"}), "pila-lona", 60, 4.0)}


SIN_SUELO = {"bandera-medio"}       # las tomas donde la tierra no entra: van sin el pasto, que pide cerca de 2 GB


def blender(tela: str, version: str, toma: str = "", solo: str = "", muestras: int = 16) -> None:
    """Una toma en Blender de la tela, `hoy` o `motor`, a 30 cuadros por segundo; con `solo`, un cuadro cada tantos, en su
    propia carpeta."""
    pinta(prepara(tela, version, toma, solo, muestras))


def prepara(tela: str, version: str, toma: str = "", solo: str = "", muestras: int = 16) -> Path:
    """Los archivos de la toma, sin abrir Blender: su carpeta."""
    from ..aspecto import AJUSTES_MOTOR, MOTOR_VIDEO, motor_y_muestras
    en, suya, desde, dura = BLENDER[tela]
    toma = toma or suya
    cuadros = list(range(desde, desde + int(dura * T.FPS), 2 * int(solo or 1)))
    l, partes = en(version, cuadros)
    carpeta = DESTINO / "blender" / f"{tela}-{toma}-{version}{f'-cada{solo}' if solo else ''}"
    (carpeta / "cuadros").mkdir(parents=True, exist_ok=True)
    datos = L.preparar(l, carpeta / "mallas", print)
    datos["tomas"] = []
    datos["sin_plantas"] = toma in SIN_SUELO
    c = PL.tomas(l, None, 16 / 9)[toma]
    trabajos = []
    for i, p in enumerate(partes):
        for n, V in p.get("telas", {}).items():
            ruta = carpeta / f"{n}-{i:04d}.npy"
            np.save(ruta, np.asarray(V, np.float32))
            p["telas"][n] = str(ruta)
        trabajos.append({"k": int(cuadros[i]), "toma": toma, "titulo": "", "cuerdas": [], **p,
                         "salida": str(carpeta / "cuadros" / f"f{i:05d}.png"),
                         "camara": {"pos": c["pos"], "mira": c["target"], "fov": float(c["fov"])}})
    datos["cuadros"] = {"toldo": None, "trabajos": trabajos}
    motor, _ = motor_y_muestras(MOTOR_VIDEO)
    ruta = carpeta / "lote.json"
    ruta.write_text(json.dumps({"motor": motor, "ajustes": {**AJUSTES_MOTOR[motor], "muestras": int(muestras)}, "ancho": 960,
                                "alto": 540, "salida": str(carpeta), "lugares": [datos]}), encoding="utf-8")
    print(carpeta, flush=True)
    return carpeta


def pinta(carpeta) -> None:
    """Los cuadros que le faltan a una toma preparada: los más nuevos que su lote se quedan."""
    from .dibujo import dibujar
    carpeta = Path(carpeta)
    lote = json.loads((carpeta / "lote.json").read_text(encoding="utf-8"))
    ya = [q for q in carpeta.glob("cuadros/f*.png") if q.stat().st_mtime > (carpeta / "lote.json").stat().st_mtime]
    ya = {q.name for q in sorted(ya, key=lambda q: q.stat().st_mtime)[:-1]}      # el último pudo quedar a medias
    d = lote["lugares"][0]["cuadros"]
    todos = len(d["trabajos"])
    d["trabajos"] = [t for t in d["trabajos"] if Path(t["salida"]).name not in ya]
    print(f"{carpeta.name}: faltan {len(d['trabajos'])} cuadros de {todos}", flush=True)
    if todos - len(ya) > 1 or not ya:
        ruta = carpeta / "lote-va.json"
        ruta.write_text(json.dumps(lote), encoding="utf-8")
        dibujar(ruta)


def junta(tela: str, toma: str = "") -> Path:
    """El video de las dos tomas de Blender lado a lado, con su letrero."""
    import subprocess
    toma = toma or BLENDER[tela][1]
    entra, filtro = [], []
    for j, (v, t) in enumerate((("hoy", "Hoy"), ("motor", "Con el motor"))):
        q = DESTINO / "blender" / f"{tela}-{toma}-{v}" / "cuadros"
        una = len(list(q.glob("f*.png"))) == 1
        entra += [*(["-loop", "1"] if una else []), "-framerate", "30", "-i", str(q / ("f00000.png" if una else "f%05d.png"))]
        filtro.append(f"[{j}:v]drawbox=0:0:{16 + 14 * len(t)}:40:white:fill,drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':"
                      f"text='{t}':x=10:y=8:fontsize=24:fontcolor=black[v{j}]")
    ruta = DESTINO / f"{tela}-{toma}-lado-a-lado.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *entra, "-filter_complex", ";".join(filtro) + ";[v0][v1]hstack=shortest=1",
                    "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(ruta)], check=True,
                   stdin=subprocess.DEVNULL)
    print(ruta, flush=True)
    return ruta


PASOS = ("motor", "mide", "dibuja")

if __name__ == "__main__":
    import nudos
    print(nudos.__file__, flush=True)
    if sys.argv[1] in ("blender", "prepara", "pinta", "junta"):
        globals()[sys.argv[1]](*sys.argv[2:])
        sys.exit()
    tela, pasos = sys.argv[1], [q for q in sys.argv[2:] if "=" not in q] or PASOS
    solo = [q.split("=")[1] for q in sys.argv[2:] if q.startswith("solo=")]        # solo=panoleta: esa prenda
    for p in pasos:
        t0 = time.time()
        globals()[f"{tela}_{p}"](*(solo if p == "motor" else ()))
        print(f"{tela} {p}: {time.time() - t0:.0f} s", flush=True)
