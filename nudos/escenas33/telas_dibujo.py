"""El dibujo sencillo de las telas de prueba (`escenas33.telas`): con PIL, sin la tarjeta, con la cámara de verdad de cada
toma (`planos.tomas`). Dos versiones lado a lado, «Hoy» y «Con el motor»."""
from __future__ import annotations

import math
import subprocess
from pathlib import Path

import numpy as np

ANCHO, ALTO, FINO = 960, 540, 2
SOL = np.array([-0.35, 0.75, 0.6]) / np.linalg.norm([-0.35, 0.75, 0.6])
CIELO, PASTO = (178, 197, 214), (128, 146, 98)


class Camara:
    def __init__(self, toma: dict):
        self.o = np.asarray(toma["pos"], float)
        w = np.asarray(toma["target"], float) - self.o
        self.w = w / np.linalg.norm(w)
        self.u = np.cross(self.w, [0.0, 0.0, 1.0])
        self.u /= np.linalg.norm(self.u)
        self.v = np.cross(self.u, self.w)
        self.f = ALTO / 2 / math.tan(math.radians(toma["fov"]) / 2)

    def __call__(self, P) -> tuple[np.ndarray, np.ndarray]:
        q = np.asarray(P, float) - self.o
        z = np.maximum(q @ self.w, 1.0)
        return np.column_stack([ANCHO / 2 + self.f * (q @ self.u) / z, ALTO / 2 - self.f * (q @ self.v) / z]), q @ self.w


def tela(V, F, color) -> dict:
    """Una malla; `color`, uno o uno por cara."""
    return {"V": np.asarray(V, float), "F": np.asarray(F, int),
            "color": np.broadcast_to(np.asarray(color, float), (len(F), 3))}


def linea(Q, radio: float, color) -> dict:
    return {"Q": np.asarray(Q, float), "r": float(radio), "color": tuple(int(c) for c in color)}


def cuadro(cam: Camara, cosas: list, titulo: str, sol=SOL):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (ANCHO * FINO, ALTO * FINO), CIELO)
    d = ImageDraw.Draw(im)
    y = (ALTO / 2 + cam.f * cam.w[2] / math.hypot(cam.w[0], cam.w[1])) * FINO      # el horizonte
    if y < ALTO * FINO:
        d.rectangle([0, max(y, 0), ANCHO * FINO, ALTO * FINO], fill=PASTO)
    orden, dibuja = [], []
    for c in cosas:
        if "V" in c:
            q, z = cam(c["V"])
            P = c["V"][c["F"]]
            k = P.shape[1]
            n = np.cross(P[:, 2] - P[:, 0], P[:, k - 1] - P[:, 1])
            n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
            a = (n @ sol) * np.sign(np.einsum("ni,ni->n", n, cam.o - P.mean(1)))
            luz = 0.45 + 0.6 * np.clip(a, 0, 1) + 0.2 * np.clip(-a, 0, 1)
            col = np.clip(c["color"] * luz[:, None], 0, 255).astype(int)
            ve = (z[c["F"]] > 2.0).all(1)
            for i in np.flatnonzero(ve):
                orden.append(z[c["F"][i]].mean())
                dibuja.append((0, [tuple(t) for t in q[c["F"][i]] * FINO], tuple(col[i])))
        else:
            q, z = cam(c["Q"])
            for i in np.flatnonzero((z[:-1] > 2.0) & (z[1:] > 2.0)):
                m = (z[i] + z[i + 1]) / 2
                orden.append(m)
                dibuja.append((max(int(round(2 * c["r"] * cam.f / m * FINO)), 2), [tuple(t) for t in q[i:i + 2] * FINO], c["color"]))
    for i in np.argsort(orden)[::-1]:
        g, puntos, col = dibuja[i]
        if g:
            d.line(puntos, fill=col, width=g)
        else:
            d.polygon(puntos, fill=col)
    im = im.resize((ANCHO, ALTO), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 14 + 13 * len(titulo), 40], fill=(255, 255, 255))
    d.text((10, 6), titulo, fill=(0, 0, 0), font=ImageFont.truetype("arial.ttf", 24))
    return im


def video(ruta, cam, cuadros, hoy, motor, fps: int = 30, sol=SOL) -> Path:
    """El video lado a lado: `hoy(k)` y `motor(k)` dan las cosas del cuadro k; `cam`, una cámara o una por cuadro."""
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{2 * ANCHO}x{ALTO}",
                           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(ruta)],
                          stdin=subprocess.PIPE)
    for k in cuadros:
        ff.stdin.write(np.concatenate([np.asarray(cuadro(cam, f(k), t, sol)) for f, t in ((hoy, "Hoy"), (motor, "Con el motor"))],
                                      axis=1).tobytes())
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError("ffmpeg falló")
    return Path(ruta)


def tira(ruta, cam, cuadros, hoy, motor, sol=SOL) -> Path:
    """Los cuadros `cuadros`, uno por fila, lado a lado."""
    from PIL import Image
    T = Image.new("RGB", (2 * ANCHO, ALTO * len(cuadros)))
    for r, k in enumerate(cuadros):
        for j, (f, t) in enumerate(((hoy, "Hoy"), (motor, "Con el motor"))):
            T.paste(cuadro(cam, f(k), t, sol), (j * ANCHO, r * ALTO))
    T.save(ruta)
    return Path(ruta)
