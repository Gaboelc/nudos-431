"""Los lugares de T19 (tasks/t/escenas.md, «Los lugares de T19»): los de los pilotos con lo que les falta para las
escenas de los demás nudos (el comedor y la cocina; Gabriel, 3 dic: «Sí, comedor y cocina») y los nuevos, la tienda
(aprobada el 4 dic) y la leña.

Va aparte de nudos/utileria.py a propósito. Ese archivo, render/blender/utileria.py y nudos/escenas.py están en la
huella de «En la práctica» de los tres pilotos (`armado.CODIGO_PRACTICA` y `video.CODIGO_PRACTICA`): tocarlos vuelve a
atar la mesa y la repisa con el motor y a dibujar «En la práctica» de los tres, también en el 4K. Aquí cada lugar se
arma sobre el de su piloto (`utileria.comedor()`, `utileria.cocina()`) y usa lo mismo: el catálogo, `utileria.preparar`
y las copias del nudo apretado de cada ficha. Los objetos nuevos los dibuja render/blender/lugares.py, que arma el
lugar con render/blender/utileria.py. Las escenas de los pilotos no cambian: siguen con `utileria.lugar`, sin nada de
lo de aquí. Cuando una escena de T19 se dibuje en el video, su huella tendrá que llevar este archivo y
render/blender/lugares.py.

Lo que se agrega:
- en el comedor, la mesa de palos bajo el toldo, con un amarre cuadrado en cada junta, tazas y el termo encima; el farol,
  colgado de un mosquetón enganchado en la gaza del ocho doble, en la punta del cordel que baja de la cumbrera; la
  cuerda de 12 mm de la esquina del toldo, que no alcanza el árbol C y sigue con un cordel de 8 mm, unida con la vuelta
  de escota; y la cuerda de algodón con el refuerzo de cabo en la punta, atada a una estaca y pasada por el ojal de en
  medio de un borde;
- en la cocina, dos diagonales cruzadas en un lado corto de la mesa, con el amarre diagonal; la tabla de picar en la
  mesa; el balde con su asa de alambre, el bidón y el saco de manta, cerrado con el constrictor.

Las copias son el nudo apretado de su ficha (`utileria.apretado`, con el motor), puesto con giros, nunca con un espejo;
la del refuerzo va además a escala, la de su cabo. Las que se unen con una cuerda del lugar (el ocho doble y la vuelta
de escota) se vuelven parte de esa cuerda; las demás son mallas aparte, como los amarres de la mesa. El farol, el termo,
el bidón y la tabla de picar son modelos de Poly Haven (CC0, en config/recursos.yaml; Gabriel, 3 dic), a su tamaño.

`python -m nudos prueba-lugares [lugar ...]` arma la página de prueba de cada lugar en build/lugares/prueba.pdf.
"""
from __future__ import annotations

import functools
import html
import math
import time
from dataclasses import dataclass, field, fields, replace
from pathlib import Path

import numpy as np

from . import BUILD, RAIZ
from . import utileria as U
from .utileria import Choque, Objeto, Toma, palo, taza

DESTINO = BUILD / "lugares"
RENDER_LUGARES = RAIZ / "render" / "blender" / "lugares.py"
RENDER_FUEGO = RAIZ / "render" / "blender" / "fuego.py"
CLAVES = ("comedor", "cocina", "tienda", "lena", "asta", "arboles", "fogon", "almacen", "arroyo")
Z = np.array([0.0, 0.0, 1.0])

# Lo que se agrega al catálogo de utileria.TIPOS (la tabla de T22c).
TIPOS = {
    **U.TIPOS,
    "farol": "farol de 29 cm colgado de su asa: el modelo Lantern_01; el asa, un barrido",
    "modelo": "un modelo de Poly Haven a su tamaño, apoyado o colgado donde va: lo que viste el lugar (el termo, el "
              "bidón, la tabla de picar) y la linterna de la tienda, sin choque",
    "mosqueton": "mosquetón de aluminio de 10 × 6 cm: un barrido cerrado",
    "balde": "balde de plástico de 28 cm de ancho y 26 de alto: una revolución",
    "asa": "asa de alambre de acero (la del balde): un barrido",
    "saco": "saco de manta de 30 × 45 cm, lleno y cerrado arriba; su boca fruncida, un cilindro",
    "colchoneta": "colchoneta de espuma de 60 × 15 cm, enrollada y acostada en la tierra: una malla de numpy, sin choque",
    "panoleta-enrollada": "la pañoleta torcida, colgada de una percha como iría en el cuello: la malla la trae su escena en cada "
                          "cuadro (nudos/escenas33/panoleta.py), sin choque",
    "percha": "percha de madera de 23 cm, donde cuelga la pañoleta torcida: un barrido, sin choque",
    "tienda": "tienda canadiense de lona caqui (2,2 × 1,8 m y 1,5 m de alto), con la puerta recogida: una malla de numpy, "
              "sin choque",
    "estaca": "estaca de 2,4 cm clavada, inclinada contra lo que tira de ella, con la cabeza aplastada: un cilindro",
    "anilla": "anilla de alambre de acero de 4 mm (3 cm por fuera) en una cinta cosida: un toro",
    "rama": "rama de un árbol, que sale del tronco y se adelgaza, con la corteza del árbol: una revolución",
    "tronco": "tronco con corteza acostado en la tierra, con las testas aserradas (o disparejo, más delgado en una "
              "punta): una revolución",
    "atado": "atado de leña menuda: palitos con corteza de 1,5 a 2,1 cm, juntos; un cilindro",
    "pila": "pila de leña partida: mitades y cuartos de troncos en hileras, con corteza, caras partidas y testas (la "
            "suelta, de mitades, tercios, cuartos y sextos, disparejos y acostados como caen); una extrusión (su caja)",
    "lona-pila": "lona café de 2 × 1,5 m sobre la pila de leña, que cae con su peso, y las tres piedras que la "
                 "aprietan (el modelo rock_moss_set_01): una malla de numpy, sin choque",
    "cancamo": "cáncamo de acero atornillado en el palo, con su espiga y su ojo de 2,4 cm: un toro",
    "roldana": "roldana de 3,8 cm en su caja de dos cachetes, colgada del cáncamo por su grillete: un cilindro",
    "cornamusa": "cornamusa de 13 cm (la de la ficha de la vuelta de cornamusa), atornillada al palo: un cilindro",
    "destorcedor": "destorcedor de acero: el ojo de la ficha del nudo aguja, su cuerpo y la argolla que pasa por el "
                   "ojal de la bandera; un cilindro",
    "bandera": "bandera de Costa Rica, la civil, de 60 × 100 cm, de tela al viento, con sus dos ojales de latón en la "
               "orilla del asta: una malla de numpy, sin choque",
    "gancho": "gancho en S de alambre de acero de 4,8 mm (6 cm), que cuelga de una gaza: un barrido",
    "bolsa": "bolsa de tela (el saco de manta, más chico: 14 × 33 cm) colgada de su cordel, sin choque",
    "taza-colgada": "la taza de peltre de la utilería, colgada de su asa en un gancho, sin choque",
    "ropa": "una prenda colgada del tendedero (toalla, camisa, pañoleta o media), que cae con su peso: una malla de numpy, "
            "sin choque",
    "prensa": "prensa de ropa de madera de 7 cm, que aprieta la tela contra la cuerda, sin choque",
    "copa": "la copa de un eucalipto: ramitas con hojas en tarjetas, en las tres ramas de su árbol (desde 5 m); sin choque",
    "cadena": "cadena de acero de eslabones de 22 × 12 mm por dentro (alambre de 3,5 mm): un barrido a lo largo de lo que "
              "cuelga",
    "olla-colgada": "la olla de la utilería (`pot_enamel_01`), de metal tiznado, sin la tapa, colgada de su asa de "
                    "alambre, sin choque",
    "tapa": "la tapa de la olla, de metal tiznado, apoyada en la tierra, sin choque",
    "lena-fogon": "la leña del fuego, en estrella: pedazos con corteza y la punta de adentro carbonizada y comida por el "
                  "fuego, sin choque",
    "fuego": "el fuego: el montón de ceniza y la tierra quemada de todo el aro, las brasas, los carboncitos, el fuego y "
             "el humo simulados (Mantaflow, calculados una vez: `hornear_fuego`), con su luz; sin choque",
    "piedra": "una piedra suelta en la tierra (el modelo rock_moss_set_01), sin choque",
    "toldo-quieto": "toldo chico de lona verde de 3 × 2 m, quieto, tendido en las puntas de sus cuatro palos, que lo "
                    "atraviesan: una malla de numpy, sin choque",
    "agua-arroyo": "el agua del arroyo, que corre por el cauce: una cinta de numpy a lo largo del cauce, transparente, "
                   "con el reflejo del cielo y una onda que avanza; sin choque. El cauce lo corta en la tierra "
                   "render/blender/lugares.py, con el lecho de piedritas",
    "plantas-orilla": "las plantas de las orillas del arroyo: helechos (fern_02), calateas (calathea_orbifolia_01) y "
                      "anturios (anthurium_botany_01), en matas, con su opacidad; sin choque",
    "peces": "el cardumen de sardinas del arroyo (Astyanax aeneus, de 5 a 7 cm), cerca del fondo y contra la corriente: "
             "mallas de numpy, con el cuerpo, la cola en horquilla y las aletas; sin choque",
}


@dataclass
class Lugar(U.Lugar):
    """Un lugar de T19: el de su piloto con lo nuevo, y las copias de los nudos que se ponen al prepararlo
    (`nudos`: [(nombre, slug, datos)]), porque su lugar sale de la copia misma (su gaza, sus firmes) o de lo que arma
    `utileria.preparar` (los ojales del toldo)."""
    nudos: list = field(default_factory=list)


def _de_piloto(l: U.Lugar) -> Lugar:
    return Lugar(**{f.name: getattr(l, f.name) for f in fields(U.Lugar)})


# --------------------------------------------------------------------------
# Los objetos nuevos del catálogo
# --------------------------------------------------------------------------
def _horizontal(giro: float) -> np.ndarray:
    g = math.radians(giro)
    return np.array([math.cos(g), math.sin(g), 0.0])


MOSQ_ALTO, MOSQ_ANCHO, MOSQ_R = 12.5, 7.5, 0.6     # d: 10 × 6 cm por fuera, con la barra de 9,6 mm


def curva_mosqueton(arriba, giro: float = 0.0, n: int = 96) -> np.ndarray:
    """La línea del centro de la barra de un mosquetón colgado: una D redondeada en el plano vertical que va hacia
    `giro` (grados desde x), que empieza en lo más alto (`arriba`, donde cuelga) y termina antes de volver a él."""
    a, b = (MOSQ_ANCHO - 2 * MOSQ_R) / 2, (MOSQ_ALTO - 2 * MOSQ_R) / 2
    t = np.linspace(0, 2 * math.pi, n, endpoint=False) + math.pi / 2
    c, s = np.cos(t), np.sin(t)
    x = a * np.sign(c) * np.abs(c) ** 0.75
    z = b * np.sign(s) * np.abs(s) ** 0.75
    centro = np.asarray(arriba, float) - b * Z
    return centro + x[:, None] * _horizontal(giro) + z[:, None] * Z


def abajo_del_mosqueton(arriba) -> np.ndarray:
    """Lo más bajo de la línea del centro de la barra: ahí se engancha lo que cuelga."""
    return np.asarray(arriba, float) - (MOSQ_ALTO - 2 * MOSQ_R) * Z


def mosqueton(nombre: str, arriba, giro: float = 0.0) -> Objeto:
    P = curva_mosqueton(arriba, giro)
    return Objeto(nombre, "mosqueton", {"puntos": P.tolist(), "r": MOSQ_R, "giro": float(giro)},
                  Choque("barrido", {"puntos": np.vstack([P, P[:1]]).tolist(), "radio": MOSQ_R}, metal=True))


# Los modelos de Poly Haven (CC0; Gabriel, 3 dic), con su caja medida en el glTF, en d y ya con z hacia arriba: de
# dónde a dónde van en x y en y alrededor de su origen, que está al pie, y su alto.
LANTERN = "modelos/Lantern_01/Lantern_01_2k.gltf"
TERMO = "modelos/modified_thermos/modified_thermos_2k.gltf"
BIDON = "modelos/plastic_jerrycan/plastic_jerrycan_2k.gltf"
TABLA_DE_PICAR = "modelos/wooden_cutting_board/wooden_cutting_board_2k.gltf"
CAJAS = {LANTERN: ((-7.6, 7.6), (-6.1, 6.1), 36.8), TERMO: ((-6.3, 11.5), (-6.3, 6.3), 38.3),
         BIDON: ((-16.8, 16.7), (-21.8, 20.8), 39.8), TABLA_DE_PICAR: ((-28.0, 28.2), (-15.4, 15.4), 5.2)}

# El tocón de partir leña de la leña (`tree_stump_01`, CC0; Gabriel, 4 dic): un tocón con raíces, a su tamaño (de 60
# cm de ancho y 38 de alto), con su origen al pie. Su caja es la de lo que queda sobre la tierra: las raíces bajan 24 d
# más. La cara de arriba, de 42 a 48 d, casi plana (2°).
TOCON = "modelos/tree_stump_01/tree_stump_01_2k.gltf"
CAJAS[TOCON] = ((-75.7, 62.5), (-74.9, 73.6), 47.5)
# El hacha (`hatchet`, CC0; Gabriel, 4 dic), de 29 cm, medida en su malla: el mango va a lo largo de su z (de -7,7 a 17
# d), la cabeza arriba (de 18 a 28 d) y el filo hacia -y (a -9,6 d); su origen está en el mango.
HACHA = "modelos/hatchet/hatchet_2k.gltf"
HACHA_CAJA = ((-1.65, 1.60), (-9.64, 3.39), (-7.73, 28.36))   # d: de dónde a dónde va en su x, en su y y en su z
# La caja de madera (`wooden_crate_01`, CC0; Gabriel, 7 dic), de 82 × 41 × 34 cm con sus asas de cuerda, medida en su
# malla: su origen está en el centro del fondo, 1 d sobre sus pies; el pestillo va adelante (−y). La tapa es plana a
# 41,1 d del origen, de x −44,2 a 44,2 y de y −24,5 a 24,5, salvo la grapa del pestillo, en su orilla de adelante.
CAJA = "modelos/wooden_crate_01/wooden_crate_01_2k.gltf"
CAJAS[CAJA] = ((-51.6, 51.6), (-26.6, 24.5), 42.7)
CAJA_PIE, CAJA_TAPA, CAJA_TAPA_MEDIA = 1.0, 41.1, (44.2, 24.5)
CAJA_GRAPA = ((-2.0, 1.2), (-26.6, -16.4))      # d: la grapa del pestillo sobre la tapa, en x y en y

FAROL_ALTO = CAJAS[LANTERN][2]        # d: el farol entero, del pie a lo más alto del asa (29 cm)
FAROL_ASA, FAROL_ALAMBRE = 5.2, 0.16  # d: el asa del modelo, medida en su malla: el radio del arco (4,1 cm) y el del
                                      # alambre (1,3 mm), en el plano de su x
ASA_R = 0.25                          # d: el alambre del asa del balde (4 mm)


def farol(nombre: str, asa, giro: float = 0.0) -> Objeto:
    """Un farol colgado de su asa: el modelo Lantern_01, a su tamaño. `asa` es lo más alto de la línea del centro del
    asa, donde se engancha, y el asa va en el plano vertical que va hacia `giro` (grados desde x): ahí va el x del
    modelo. Choca el asa, un arco de alambre."""
    asa = np.asarray(asa, float)
    h = _horizontal(giro)
    f = np.linspace(0.0, math.pi, 49)
    P = asa - FAROL_ASA * Z + FAROL_ASA * (np.cos(f)[:, None] * h + np.sin(f)[:, None] * Z)
    pie = float(asa[2] + FAROL_ALAMBRE - FAROL_ALTO)
    return Objeto(nombre, "farol", {"asa": asa.tolist(), "giro": float(giro), "pie": pie, "alto": FAROL_ALTO,
                                    "modelo": LANTERN},
                  Choque("barrido", {"puntos": P.tolist(), "radio": FAROL_ALAMBRE}, metal=True))


def modelo(nombre: str, clave: str, en, giro: float = 0.0, inclina: float = 0.0, aparta: float | None = None,
           vuelca: float = 0.0) -> Objeto:
    """Un modelo de Poly Haven (`clave`, de config/recursos.yaml) a su tamaño, con su origen en `en`, inclinado `inclina`
    grados alrededor de su x y girado `giro` grados alrededor de la vertical: lo que viste un lugar y no toca ninguna
    cuerda. `aparta`: hasta dónde no crece el pasto, si no es su caja entera (la del tocón lleva las raíces que van
    bajo la tierra). `vuelca`: grados alrededor de su y, antes de lo demás (el hacha acostada de plano)."""
    d = {"modelo": clave, "en": [float(v) for v in en], "giro": float(giro), "inclina": float(inclina)}
    if aparta is not None:
        d["aparta"] = float(aparta)
    if vuelca:
        d["vuelca"] = float(vuelca)
    return Objeto(nombre, "modelo", d)


# La linterna de 6 V (`pastic_torch_6v`, CC0; Gabriel, 4 dic), medida en su malla, en d alrededor de su origen, que está
# en su centro: el foco mira hacia -y, y el asa va arriba, a lo largo de y. La barra del asa va de y -3 a 8; abajo le
# queda un hueco de 4,8 d. La masa, la de un sólido lleno.
LINTERNA = "modelos/pastic_torch_6v/pastic_torch_6v_2k.gltf"
LINTERNA_CAJA = ((-8.6, 8.6), (-16.1, 11.9), (-8.8, 8.9))
LINTERNA_BARRA = (1.78, 0.6, 8.3)     # d: la mitad del ancho y del alto de la barra, y la altura de su centro
LINTERNA_MASA = (0.0, -5.3, -0.73)
LINTERNA_CUELGA = -2.0                # y: donde la toma el cordón, en la punta de adelante de la barra, la más cerca de
                                      # la masa


def linterna(nombre: str, barra, giro: float = 0.0) -> Objeto:
    """La linterna colgada del cordón que rodea la barra de su asa en LINTERNA_CUELGA: `barra` es ahí el centro de la
    barra, en el lugar. Se inclina hasta que su masa queda bajo el cordón, con el foco hacia abajo, y su y va hacia
    `giro` (grados desde y). No choca: colgarla la pone el motor."""
    ax, az, zb = LINTERNA_BARRA
    dy, dz = LINTERNA_MASA[1] - LINTERNA_CUELGA, LINTERNA_MASA[2] - (zb + az)
    inclina = math.degrees(math.atan(dy / dz))
    centro = np.array([0.0, LINTERNA_CUELGA, zb])
    en = np.asarray(barra, float) - _giro_de_modelo(giro, inclina) @ centro
    return modelo(nombre, LINTERNA, en, giro, inclina)


def _giro_de_modelo(giro: float, inclina: float, vuelca: float = 0.0) -> np.ndarray:
    """El giro de un modelo puesto con `modelo`: primero `vuelca` alrededor de su y, después `inclina` alrededor de su x
    y al final `giro` alrededor de z."""
    g, i, v = math.radians(giro), math.radians(inclina), math.radians(vuelca)
    Rz = np.array([[math.cos(g), -math.sin(g), 0.0], [math.sin(g), math.cos(g), 0.0], [0.0, 0.0, 1.0]])
    Rx = np.array([[1.0, 0.0, 0.0], [0.0, math.cos(i), -math.sin(i)], [0.0, math.sin(i), math.cos(i)]])
    Ry = np.array([[math.cos(v), 0.0, math.sin(v)], [0.0, 1.0, 0.0], [-math.sin(v), 0.0, math.cos(v)]])
    return Rz @ Rx @ Ry


def cordon_bajo_la_barra(d: dict, n: int = 25) -> np.ndarray:
    """La línea del centro de un cordón (de 1 d) que pasa por debajo de la barra del asa de la linterna `d` (sus datos)
    en LINTERNA_CUELGA: de su lado +x a su lado -x, en el lugar."""
    ax, az, zb = LINTERNA_BARRA
    f = np.linspace(0.0, math.pi, n)
    P = np.column_stack([(ax + 0.5) * np.cos(f), np.full(n, LINTERNA_CUELGA), zb - (az + 0.5) * np.sin(f)])
    return P @ _giro_de_modelo(d["giro"], d["inclina"]).T + np.asarray(d["en"], float)



# El perfil del balde, desde el centro de su fondo: (radio, altura). Por fuera hasta el borde, y por dentro de vuelta.
BALDE = ((0.01, 0.0), (13.4, 0.0), (14.0, 0.5), (17.5, 31.6), (18.1, 32.0), (18.2, 32.5), (17.8, 32.8), (17.2, 32.3),
         (13.6, 1.0), (0.01, 1.0))
BALDE_OREJA = 29.5    # d: la altura de donde gira el asa
BALDE_CAIDA = 86.0    # grados: lo que cae el asa hacia un lado, apoyada en el balde


def _radio_balde(z: float) -> float:
    afuera = BALDE[1:4]
    return float(np.interp(z, [p[1] for p in afuera], [p[0] for p in afuera]))


def balde(nombre: str, en, giro: float = 0.0, caida: float = BALDE_CAIDA) -> list[Objeto]:
    """Un balde de plástico parado (`en`: el centro de su fondo) y su asa de alambre, caída hacia un lado. Las orejas
    del asa van hacia `giro` (grados desde x), y el asa cae `caida` grados hacia la izquierda de esa dirección."""
    o = np.asarray(en, float)
    h = _horizontal(giro)
    m = np.cross(Z, h)
    R = _radio_balde(BALDE_OREJA) + 0.6
    k = math.radians(caida)
    f = np.linspace(0.0, math.pi, 61)
    asa = o + BALDE_OREJA * Z + R * (np.cos(f)[:, None] * h + np.sin(f)[:, None] * (math.cos(k) * Z + math.sin(k) * m))
    cuerpo = Objeto(nombre, "balde", {"en": o.tolist(), "perfil": [list(p) for p in BALDE], "oreja": h.tolist(),
                                      "z_oreja": BALDE_OREJA, "color": [58, 104, 160]},
                    Choque("revolucion", {"perfil": [[r, z] for r, z in BALDE[:6]], "origen": o.tolist(),
                                          "eje": [0.0, 0.0, 1.0]}))
    return [cuerpo, Objeto(f"{nombre}-asa", "asa", {"puntos": asa.tolist(), "r": ASA_R},
                           Choque("barrido", {"puntos": asa.tolist(), "radio": ASA_R}, metal=True))]


# El perfil del saco lleno, desde el centro de su fondo: (radio, altura). La boca fruncida es un cilindro del radio del
# poste de la ficha del constrictor (1,5 d), donde va su copia; arriba, lo que sobra de la tela.
SACO = ((0.01, 0.0), (10.5, 0.0), (12.0, 1.2), (12.6, 6.0), (12.4, 26.0), (11.0, 33.0), (7.5, 37.5), (3.5, 41.0),
        (1.5, 43.0), (1.5, 50.0), (2.6, 51.5), (4.6, 54.0), (5.2, 56.5), (3.4, 58.0), (0.01, 57.5))
SACO_HOMBRO, SACO_BOCA = 26.0, (43.0, 50.0)   # d: donde empieza a fruncirse y la boca


def saco(nombre: str, en, semilla: int = 7) -> Objeto:
    """Un saco de manta lleno, parado (`en`: el centro de su fondo), con la boca fruncida: ahí choca, un cilindro."""
    o = np.asarray(en, float)
    z0, z1 = SACO_BOCA
    return Objeto(nombre, "saco", {"en": o.tolist(), "perfil": [list(p) for p in SACO], "hombro": SACO_HOMBRO,
                                   "boca": [z0, z1], "semilla": int(semilla)},
                  Choque("cilindro", {"centro": (o + (z0 + z1) / 2 * Z).tolist(), "eje": [0.0, 0.0, 1.0],
                                      "radio": SACO[8][0], "largo": z1 - z0}))


# La colchoneta enrollada de la entrada de la tienda (T22c, «Tienda»: 60 cm, de 15 de grueso, de espuma con relieve).
ESPUMA_AZUL = (61, 92, 128)     # la de su previa
ESPUMA_LAMINA = 1.25            # d: lo grueso de la espuma (1 cm), de una vuelta del rollo a la siguiente
ORILLA = (100.0, 0.8, 0.5)      # la orilla con que termina el rollo: a cuántos grados de lo más alto, lo que sobresale (d) y en
#   cuántos radianes se empareja con la vuelta de abajo


def colchoneta(nombre: str, en, eje, largo: float, radio: float) -> Objeto:
    """Una colchoneta de espuma enrollada, acostada en la tierra (`en`: el medio, en planta; `eje`: hacia dónde va). Su `perfil` es
    su radio a lo largo; donde una cuerda la aprieta, lo da la escena (`malla_colchoneta`)."""
    w = U._unitario(np.array([*np.asarray(eje, float)[:2], 0.0]))
    y = np.linspace(-largo / 2, largo / 2, int(round(2 * largo)) + 1)
    return Objeto(nombre, "colchoneta", {"en": [float(x) for x in en[:2]], "eje": w.tolist(), "alto": float(radio),
                                         "perfil": np.column_stack([y, np.full(len(y), float(radio))]).tolist(),
                                         "color": list(ESPUMA_AZUL)})


def malla_colchoneta(d: dict, r=None, alto: float | None = None, lados: int = 160) -> dict:
    """La colchoneta `d` con el radio `r` en cada lugar de su perfil y su eje a `alto` (sin ellos, los suyos): la espuma por
    fuera, con la orilla en que termina, y las dos bocas, donde se ven las vueltas del rollo. Nada sale del radio, así que no entra
    en la cuerda que la rodea; y donde la cuerda la hunde, la orilla queda pareja. Da `V`, `F` (cuadriláteros), `uv` (en d) y el
    `material` de cada cara: 0, la espuma con relieve, y 1, las bocas."""
    y, r0 = np.asarray(d["perfil"], float).T
    r = r0 if r is None else np.asarray(r, float)
    grados, sale, empareja = ORILLA
    # La vuelta empieza y termina en la orilla: `a` es lo que va desde ella.
    a = np.linspace(0.0, 2 * math.pi, lados + 1)
    suelta = np.clip((r - r.min()) / max(np.ptp(r), 1e-9), 0.0, 1.0) if np.ptp(r) > 0.05 else np.ones(len(r))
    puntas = np.abs(y).max() - np.abs(y)
    redondo = 0.5 * np.clip(1 - puntas / 0.5, 0.0, 1.0) ** 2
    fuera = r - redondo - sale * suelta * np.exp(-a / empareja)[:, None]            # (vuelta, a lo largo)
    # Las bocas: las vueltas de la espuma, en espiral, con el surco entre una y otra; unas salen un poco más que otras, sin saltos
    # a lo largo de la lámina. Solo la de afuera sigue la orilla: así la espiral calza donde la vuelta se cierra.
    f = np.linspace(0.04, 1.0, 110)[:-1]
    capas = []
    for punta in (0, -1):
        dentro = r[punta] - redondo[punta] - sale
        R = f * dentro + f ** 14 * (fuera[:, [punta]] - dentro)
        vuelta = (r[punta] - R) / ESPUMA_LAMINA + a[:, None] / (2 * math.pi)
        surco = np.exp(-((vuelta - np.round(vuelta)) * ESPUMA_LAMINA / 0.16) ** 2) * (vuelta > 1.5)
        lamina = a[:, None] - 2 * math.pi * np.floor(vuelta)
        corre = 0.3 * np.sin(0.37 * lamina + punta) * np.clip((1 - f) / 0.15, 0.0, 1.0)
        capas.append((R, 0.55 * surco * np.clip((1 - f) / 0.05, 0.0, 1.0) + 0.3 * np.clip((1 - f) / 0.15, 0.0, 1.0) + corre))
    (Ra, ha), (Rb, hb) = capas
    R = np.hstack([Ra, fuera, Rb[:, ::-1]])
    Y = np.hstack([y[0] + ha, np.tile(y, (lados + 1, 1)), y[-1] - hb[:, ::-1]])
    w = np.asarray(d["eje"], float)
    u, t = np.cross(w, Z), math.radians(grados) + a
    fuera_ = np.cos(t)[:, None] * Z + np.sin(t)[:, None] * u
    P = R[..., None] * fuera_[:, None] + Y[..., None] * w + np.array([*d["en"], d["alto"] if alto is None else alto])
    uv = np.stack([np.tile((a * float(r0.max()))[:, None], (1, R.shape[1])), Y], -1)
    V, F, uv = _rejilla(P, uv)
    n = R.shape[1]
    j = np.arange(n - 1)
    ultima = lados * n
    F = np.vstack([F, np.column_stack([ultima + j, j, j + 1, ultima + j + 1])])            # el canto de la orilla
    k, m = np.tile(j, lados + 1), len(f)
    return {"V": V, "F": F, "uv": uv, "material": ((k < m) | (k >= m + len(y) - 1)).astype(np.int32)}


def mesa(px: float, py: float, largo_h: float, corto_h: float, cruz) -> tuple[list, list, float]:
    """Una mesa de palos como la de la cocina (`utileria.cocina`), de otro tamaño: las patas en (±px, ±py), en el orden
    de T21e; los travesaños largos por fuera a `largo_h` y los cortos a `corto_h`, con un amarre cuadrado en cada junta
    (sus matrices, `utileria.matriz_junta`), y el tablero de palos de 3 cm sobre los largos. Da los objetos, las
    matrices y la altura donde se apoya lo que va en el tablero."""
    r, sep = cruz.radio, cruz.zt - cruz.zb
    patas = [(-px, -py), (px, -py), (-px, py), (px, py)]
    juntas = []
    for x, y in patas:
        juntas.append(U.matriz_junta((x, y), largo_h, 0.0 if y < 0 else math.pi, cruz.zb))
        juntas.append(U.matriz_junta((x, y), corto_h, math.pi / 2 if x > 0 else -math.pi / 2, cruz.zb))
    objetos = [palo(f"pata-{k + 1}", (x, y, 0.0), (x, y, largo_h + 14.5), r) for k, (x, y) in enumerate(patas)]
    for k, s in enumerate((-1, 1)):
        objetos.append(palo(f"travesano-largo-{k + 1}", (-(px + 29.0), s * (py + sep), largo_h),
                            (px + 29.0, s * (py + sep), largo_h), r))
        objetos.append(palo(f"travesano-corto-{k + 1}", (s * (px + sep), -(py + 24.0), corto_h),
                            (s * (px + sep), py + 24.0, corto_h), r))
    zt = largo_h + r + 1.875
    n = int((2 * px - 21.0) // 3.9) + 1
    for k in range(n):
        x = (k - (n - 1) / 2) * 3.9
        objetos.append(palo(f"tablero-{k + 1}", (x, -(py + 14.0), zt), (x, py + 14.0, zt), 1.875))
    return objetos, juntas, zt + 1.875


# --------------------------------------------------------------------------
# Las copias de los nudos
# --------------------------------------------------------------------------
def _matriz(R, t, s: float = 1.0) -> np.ndarray:
    M = np.eye(4)
    M[:3, :3] = np.asarray(R, float) * s
    M[:3, 3] = t
    return M


def giro_que_lleva(A, B) -> np.ndarray:
    """La rotación sin espejo que mejor lleva los vectores A (filas) a los B, R @ a ≈ b (Kabsch)."""
    u, _, vt = np.linalg.svd(np.asarray(A, float).T @ np.asarray(B, float))
    d = float(np.sign(np.linalg.det(vt.T @ u.T))) or 1.0
    return vt.T @ np.diag([1.0, 1.0, d]) @ u.T


def nucleo(X, radio: float = 3.0) -> np.ndarray:
    """El centro de un nudo: donde más se junta la cuerda (el punto con más vecinos a menos de `radio` d), afinado
    con el promedio de lo que lo rodea."""
    X = np.asarray(X, float)
    Y = X[::max(1, len(X) // 600)]
    D = np.linalg.norm(Y[:, None] - Y[None], axis=-1)
    c = Y[int(np.argmax((D < radio).sum(axis=1)))]
    return X[np.linalg.norm(X - c, axis=1) < 2 * radio].mean(axis=0)


def entra(X, c, R: float) -> int:
    """Desde el principio de X (el firme), el primer punto a menos de R del centro del nudo: ahí empieza la copia."""
    i = np.flatnonzero(np.linalg.norm(np.asarray(X, float) - c, axis=1) < R)
    return int(i[0]) if len(i) else 0


def recortar(X, c, R: float) -> np.ndarray:
    """La cuerda de una copia sin lo que sobra en sus puntas: de donde entra a menos de R de `c` a donde sale."""
    X = np.asarray(X, float)
    i = np.flatnonzero(np.linalg.norm(X - c, axis=1) < R)
    return X[i[0]:i[-1] + 1] if len(i) else X


def _unir(*tramos) -> np.ndarray:
    """Los tramos de una cuerda, uno detrás de otro, sin repetir el punto donde se tocan."""
    out = [np.asarray(tramos[0], float)]
    for T in tramos[1:]:
        T = np.asarray(T, float)
        out.append(T[1:] if np.linalg.norm(T[0] - out[-1][-1]) < 1e-6 else T)
    return np.vstack(out)


def _hacia(P, i: int, j: int) -> np.ndarray:
    return U._unitario(np.asarray(P[j], float) - np.asarray(P[i], float))


def _copia(nombre: str, X, h: float, carpeta: Path, estilo: str, M, remates: bool = True) -> dict:
    """La malla de una copia quieta con su matriz (o una lista de matrices: la misma malla en cada una), como las de
    `utileria.preparar`. Sin `remates`, sus puntas no llevan cinta: ahí sigue una cuerda del lugar."""
    from .blender import guardar_trenza, malla_trenza
    from .prueba_atar import _tramos
    from .trenza import ESTILOS
    X = np.asarray(X, float)
    tramos = _tramos(len(X), h, None, True) if remates else [[0, len(X) - 1, 0]]
    m = malla_trenza(X, tramos=tramos, sub=4, lados=72, mosaico=ESTILOS[estilo].mosaico,
                     cabos=ESTILOS[estilo].cabos, surco=ESTILOS[estilo].surco)
    ruta = carpeta / f"{nombre}.npz"
    guardar_trenza(m, ruta)
    return {"nombre": nombre, "tipo": "copias", "malla": str(ruta), "estilo": estilo,
            "matrices": np.asarray(M, float).reshape(-1, 4, 4).tolist()}


def _ojal(datos: dict, k: int) -> tuple[np.ndarray, np.ndarray]:
    """La posición y la normal (hacia arriba) del ojal k del toldo quieto, como lo armó `utileria.preparar`."""
    o = next(o for o in datos["objetos"] if o["nombre"] == f"ojal-{k}")
    N = np.asarray(o["nor"], float)
    return np.asarray(o["pos"], float), (N if N[2] >= 0 else -N)


def _malla(nombre: str, P, carpeta: Path, grosor: float, estilo: str, h: float, remates: int = 2) -> dict:
    return U.malla_cuerda(nombre, P, carpeta, grosor, estilo, h=min(h, U.H_CUERDA), remates=remates)


# --- El ocho doble del farol
OCHO_ENTRA = 6.0       # d: del centro del ocho doble a donde empieza su copia, en el firme
VUELTA_CORDEL = 1.0    # d: del eje de la cumbrera al del cordel que la rodea


def vuelta_a_la_cumbrera(C, x0: float, tope: float, vueltas: float = 1.5, paso: float = 1.1, n: int = 90):
    """Vuelta y media de un cordel alrededor de la cumbrera quieta (C, tendida a lo largo de x), en x0: empieza arriba
    y termina abajo, de donde baja. Nunca pasa de `tope`, donde se apoya la lona."""
    C = np.asarray(C, float)
    cerca = np.abs(C[:, 0] - x0) < 50.0
    orden = np.argsort(C[cerca, 0])
    yc, zc = (float(np.interp(x0, C[cerca, 0][orden], C[cerca, k][orden])) for k in (1, 2))
    th = np.linspace(0.0, 2 * math.pi * vueltas, n)
    x = x0 - paso * vueltas / 2 + paso * th / (2 * math.pi)
    z = np.minimum(zc + VUELTA_CORDEL * np.cos(th), tope)
    return np.column_stack([x, yc + VUELTA_CORDEL * np.sin(th), z])


def _poner_ocho_doble(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """El cordel del farol: da vuelta y media a la cumbrera, baja derecho y termina en el ocho doble, con el firme
    hacia arriba y la gaza abajo, en el plano que atraviesa la barra del mosquetón; el mosquetón cuelga de lo más
    bajo de la gaza."""
    X, h = U.apretado(slug, aviso=aviso)
    c = nucleo(X)
    i = entra(X, c, OCHO_ENTRA)
    e = U._unitario(X[i] - c)
    g = X[i + int(np.argmin((X[i:] - c) @ e))]
    R = giro_que_lleva([e, U._unitario(g - c), Z], [Z, -Z, _horizontal(p["giro"])])
    Y = X @ R.T + (np.asarray(p["gaza"], float) - R @ g)
    lona = l.lona["cumbrera"]
    cumbrera = next(c_ for c_ in l.cuerdas if c_.nombre == "cumbrera").puntos
    arriba = vuelta_a_la_cumbrera(cumbrera, p["x"], lona["z"] + lona["r"] - 0.55)
    baja = U._bezier(arriba[-1], -Z, Y[i], _hacia(Y, i, i + 3), 60)
    datos["cuerdas"].append(_malla(nombre, _unir(arriba, baja, Y[i:]), carpeta, 1.0, "real", h))


# --- La vuelta de escota de la esquina del árbol C
ESCOTA_ENTRA = 7.0     # d: del centro de la vuelta de escota a donde empiezan las copias de sus dos firmes
ESCOTA_COMBA = 4.0     # d: lo que cuelga la unión bajo la recta del ojal al árbol


def _poner_escota(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """La cuerda de 12 mm de la esquina del toldo (la del ojal 3) no alcanza el árbol C: llega a la vuelta de escota,
    donde hace el seno, y el cordel de 8 mm sigue hasta el árbol y le da una vuelta. Reemplazan a la cuerda gruesa de
    `utileria` («viento-arbol»), que iba entera del ojal al árbol."""
    X, h, cu = U.apretado(slug, aviso=aviso, cuerdas=True)
    G, D = X[cu == 0], X[cu == 1]
    c = nucleo(X)
    ig, id_ = entra(G, c, ESCOTA_ENTRA), entra(D, c, ESCOTA_ENTRA)
    E, _ = _ojal(datos, 3)
    A = np.asarray(p["ancla"], float)
    K = (E + A) / 2 - ESCOTA_COMBA * Z
    wg, wd = U._unitario(E - K), U._unitario(A - K)
    # La cara del nudo, de lado: su normal (la de la mesa de la ficha) queda horizontal, de través a la cuerda.
    R = giro_que_lleva([U._unitario(G[ig] - c), U._unitario(D[id_] - c), Z], [wg, wd, U._unitario(np.cross(wd - wg, Z))])
    t = K - R @ c
    G, D = G @ R.T + t, D @ R.T + t
    gruesa = _unir(U._bezier(E, U._unitario(G[ig] - E), G[ig], _hacia(G, ig, ig + 3), 80), G[ig:])
    o = l.objeto("arbol-c").datos
    fin = U.vuelta(o["en"], o["r"], A[2], tuple(A[:2]), tronco=U.Tronco(o))
    cordel = _unir(D[id_:][::-1], U._bezier(D[id_], _hacia(D, id_ + 3, id_), A, U._unitario(A - K), 80), fin)
    datos["cuerdas"] = [m for m in datos["cuerdas"] if m["nombre"] != "viento-arbol"]
    datos["cuerdas"] += [_malla(f"{nombre}-gruesa", gruesa, carpeta, 1.5, "real-claro", h),
                         _malla(f"{nombre}-cordel", cordel, carpeta, 1.0, "real", h)]


# --- La cuerda de algodón con su refuerzo
ALGODON = 1.5          # d: la cuerda de algodón, de 12 mm: el cabo de la ficha del refuerzo
ESTACA_R = 1.5         # d: la estaca, de 2,4 cm


def cuerda_de_algodon(G, N, estaca: dict) -> np.ndarray:
    """La cuerda de algodón, de la estaca a su punta: le da una vuelta a la estaca, sube al ojal (G, con su normal N)
    por debajo de la lona, pasa por él, sale por encima hacia el borde y cuelga del otro lado. Los últimos 8 d van
    derechos hacia abajo: ahí va el refuerzo."""
    G, N = np.asarray(G, float), np.asarray(N, float)
    fuera = np.array([G[0], G[1], 0.0])
    fuera = U._unitario(fuera - (fuera @ N) * N)          # hacia el borde, en el plano de la lona
    a, b = np.asarray(estaca["a"], float), np.asarray(estaca["b"], float)
    z = b[2] - 4.0
    eje = a + (b - a) * (z - a[2]) / (b[2] - a[2])
    ata = U.vuelta(tuple(eje[:2]), ESTACA_R + (ALGODON - 1.0) / 2, z, tuple(G[:2]))
    borde = U.OJAL_BORDE
    Q = [G - 6.0 * N, G - 2.5 * N, G, G + 1.1 * N, G + 1.2 * N + 2.2 * fuera,
         G + 1.0 * N + (borde + 1.1) * fuera - 0.8 * Z, G + 0.6 * N + (borde + 1.9) * fuera - 3.0 * Z]
    pie = Q[-1] - 4.0 * Z
    Q += [pie, pie - 4.0 * Z, pie - 8.0 * Z, pie - 12.0 * Z]
    sube = U._bezier(ata[-1], _hacia(ata, -4, -1), Q[0], N, 80)
    return _unir(ata, sube, U.catmull_rom_puntos(np.array(Q)))


def _poner_refuerzo(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """La cuerda de algodón y, en su punta, la copia del refuerzo de cabo, a la escala de su cabo: el cabo de la ficha
    (`anfitrion.Cabo`) es la punta de esta cuerda. La cuerda va desde la punta, para que solo la otra lleve cinta."""
    from .anfitrion import Cabo
    from .spec import cargar
    G, N = _ojal(datos, p["ojal"])
    P = cuerda_de_algodon(G, N, l.objeto("estaca").datos)
    datos["cuerdas"].append(_malla(nombre, P[::-1], carpeta, ALGODON, "real-claro", U.H_CUERDA, remates=1))
    X, h = U.apretado(slug, aviso=aviso)
    cabo = Cabo(cargar(slug).anfitrion)
    s = ALGODON / 2 / cabo.radio
    punta, te = P[-1], _hacia(P, -6, -1)
    lado = U._unitario(np.cross(te, [1.0, 0.0, 0.0] if abs(te[0]) < 0.9 else [0.0, 1.0, 0.0]))
    # x de la ficha va hacia la punta cortada del cabo, y su eje (en z = zc) es el de la cuerda.
    R = np.column_stack([te, np.cross(lado, te), lado])
    datos["objetos"].append(_copia(f"{nombre}-refuerzo", X, h, carpeta, "real", _matriz(R, punta - s * (R @ [0, 0, cabo.zc]), s)))
    # El toldo relajado cuelga unos 40 d más abajo que el de las esquinas, con el que se armó el lugar: el foco y la
    # toma de cerca van a la punta de verdad.
    l.focos["refuerzo-de-cabo"] = punta.tolist()
    _mirar(l, "lugares-comedor-algodon", (G + punta) / 2)


def _mirar(l: Lugar, nombre: str, mira) -> None:
    """Apunta la toma de cerca `nombre` a `mira`, que sale al preparar el lugar."""
    l.tomas = [replace(t, cerca={**t.cerca, "mira": tuple(float(v) for v in mira)}) if t.nombre == nombre else t
               for t in l.tomas]


# --- La presilla de alondra de la linterna (la tienda)
PRESILLA_ENTRA = 6.0   # d: del centro de la presilla a donde se recortan sus patas


def _poner_presilla(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """La copia de la presilla de alondra apretada de la ficha en el palo `p["palo"]`, a `p["alto"]`: el poste de la
    ficha es el palo, sus patas salen hacia +x y su cara mira hacia -y, a las cámaras. Sus dos patas bajan a la barra del
    asa de la linterna y pasan por debajo: el cordón es un anillo cerrado. Las patas van por el lado en que se separan
    más."""
    from .anfitrion import Poste
    from .spec import cargar
    X, h = U.apretado(slug, aviso=aviso)
    zc = Poste(cargar(slug).anfitrion).zc
    c = nucleo(X)
    X = recortar(X, c, PRESILLA_ENTRA)
    palo = l.objeto(p["palo"]).datos
    R = np.column_stack([Z, [-1.0, 0.0, 0.0], [0.0, -1.0, 0.0]])
    t = np.array([palo["a"][0], palo["a"][1], p["alto"]]) - zc * R[:, 2]
    Y = X @ R.T + t
    W = cordon_bajo_la_barra(l.objeto(p["linterna"]).datos)
    mejor = None
    for V in (W, W[::-1]):
        baja = _tramo(Y[-1], _hacia(Y, -4, -1), V[0], _hacia(V, 0, 3), 0.0, 80, mano=3.0)
        sube = _tramo(V[-1], _hacia(V, -4, -1), Y[0], _hacia(Y, 0, 3), 0.0, 80, mano=3.0)
        aparte = float(np.linalg.norm(baja[16:-16, None] - sube[None, 16:-16], axis=-1).min())
        if mejor is None or aparte > mejor[0]:
            mejor = (aparte, _unir(Y, baja, V, sube))
    l.focos["presilla-de-alondra"] = (R @ c + t).tolist()
    datos["cuerdas"].append(U.malla_cuerda(nombre, mejor[1], carpeta, 1.0, p["estilo"], h=min(h, U.H_CUERDA), remates=0))


# --- Las copias que no se unen con nada
def _poner_copia(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """Una copia con su matriz; con `recorte`, sin lo que sobra de sus puntas más allá de ese radio de `centro` (en el
    marco de la ficha)."""
    X, h = U.apretado(slug, aviso=aviso)
    if p.get("recorte"):
        X = recortar(X, np.asarray(p["centro"], float), p["recorte"])
    datos["objetos"].append(_copia(nombre, X, h, carpeta, p.get("estilo", "real"), p["matriz"]))


# --- Las eslingas de la repisa
def eslinga_cargada(cache: Path = U.DESTINO / "apretados", aviso=print) -> tuple[np.ndarray, float]:
    """Una eslinga de la repisa de la cocina con sus dos as de guía, como termina su «En la práctica» (`repisa.py`): con la
    tabla, las tazas y la olla ya apoyadas, en el marco de su ficha. Sus puntos y su h. Se guarda en `cache`, como
    `utileria.apretado`; lo guardado del video de la eslinga no se lee ni se toca."""
    import hashlib
    import os

    from . import repisa
    from .construir import construir
    from .spec import cargar
    slug = "eslinga-de-andamio"
    huella = hashlib.sha256("".join([*map(U._huella_apretado, (slug, "as-de-guia")),
                                     (RAIZ / "nudos/repisa.py").read_text(encoding="utf-8")]).encode()).hexdigest()[:16]
    ruta = cache / "eslinga-cargada.npz"
    if ruta.exists():
        with np.load(ruta) as z:
            if str(z["huella"]) == huella:
                return z["X"].astype(float), float(z["h"])
    aviso("la repisa de la cocina: sus eslingas cargadas, con el motor (se atan una vez)")
    antes = os.environ.get("NUDOS_MOTOR")
    os.environ["NUDOS_MOTOR"] = "1"
    try:
        spec = cargar(slug)
        p = repisa.repisa_colgante(spec, construir(spec), aviso)
    finally:
        if antes is None:
            os.environ.pop("NUDOS_MOTOR", None)
        else:
            os.environ["NUDOS_MOTOR"] = antes
    if p.fallas:
        raise U.UtileriaError("la repisa de la cocina tiene fallas con el motor: " + "; ".join(p.fallas))
    X = np.asarray(p.X[-1], float)
    h = float(np.linalg.norm(np.diff(X, axis=0), axis=1).mean())
    cache.mkdir(parents=True, exist_ok=True)
    np.savez(ruta, X=X, h=h, huella=huella)
    return X, h


def _poner_repisa(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """Las dos eslingas que cuelgan la tabla de su palo: la misma, girada media vuelta en la otra punta (`repisa.marcos`)."""
    from .repisa import marcos
    X, h = eslinga_cargada(aviso=aviso)
    datos["objetos"].append(_copia(nombre, X, h, carpeta, "real", [M for _, M in marcos(l)]))


PONER = {"ocho-doble": _poner_ocho_doble, "vuelta-de-escota": _poner_escota, "refuerzo-de-cabo": _poner_refuerzo,
         "amarre-diagonal": _poner_copia, "constrictor": _poner_copia}   # y los de la tienda, abajo


# --------------------------------------------------------------------------
# Los lugares
# --------------------------------------------------------------------------
MESA_COMEDOR = (56.0, 38.0, 75.0, 50.0)   # d: las patas en (±56, ±38) y los travesaños a 60 y 40 cm: más chica y baja
FAROL_X = 0.0          # d: el farol cuelga sobre el medio de la mesa
MOSQ_ARRIBA = 144.0    # d: lo más alto del mosquetón: el ocho doble queda cerca de 1,2 m (T22c)
OJAL_ALGODON = 7       # el ojal de en medio del borde de la esquina del árbol C a la de A, del lado del sol


def comedor() -> Lugar:
    """El comedor del as de guía (`utileria.comedor`) con lo de T19, todo agregado después de lo que ya tenía (así cada
    palo conserva su escaneado): la mesa bajo el toldo, más chica y baja que la de la cocina, con sus amarres, tres
    tazas y el termo; el farol en el mosquetón de la gaza del ocho doble; la vuelta de escota de la cuerda del árbol C,
    y la cuerda de algodón del ojal de en medio del borde, atada a su estaca."""
    from .anfitrion import Cruz
    from .spec import cargar
    l = _de_piloto(U.comedor())
    px, py, largo_h, corto_h = MESA_COMEDOR
    objetos, juntas, arriba = mesa(px, py, largo_h, corto_h, Cruz(cargar("amarre-cuadrado").anfitrion))
    objetos += [taza("taza-1", (-26.0, -20.0, arriba)), taza("taza-2", (30.0, 18.0, arriba)),
                taza("taza-3", (-12.0, 24.0, arriba)), modelo("termo", TERMO, (28.0, -22.0, arriba), giro=200.0)]
    # El mosquetón cuelga de la gaza en el plano de la cumbrera, y el farol, de él, con el asa de través.
    giro = 0.0
    tope = (FAROL_X, 0.0, MOSQ_ARRIBA)
    objetos += [mosqueton("mosqueton", tope, giro),
                farol("farol", abajo_del_mosqueton(tope) - (MOSQ_R + FAROL_ALAMBRE) * Z, giro + 90.0)]
    gaza = np.asarray(tope) - (0.5 + MOSQ_R) * Z
    # La estaca de la cuerda de algodón: 80 d hacia afuera del ojal (el del toldo sin relajar), inclinada hacia afuera.
    u, v = U.uv_ojales(l.lona["lado"])[OJAL_ALGODON]
    e = [np.asarray(x, float) for x in l.lona["esquinas"]]
    ojal_ = (1 - u) * (1 - v) * e[0] + u * (1 - v) * e[1] + u * v * e[2] + (1 - u) * v * e[3]
    fuera = U._unitario(np.array([ojal_[0], ojal_[1], 0.0]))
    S = ojal_ * [1.0, 1.0, 0.0] + 80.0 * fuera
    objetos.append(palo("estaca", S - 2.0 * fuera - 10.0 * Z, S + 5.0 * fuera + 38.0 * Z, ESTACA_R))
    l.objetos = l.objetos + objetos
    l.copias = l.copias + [("amarres", "amarre-cuadrado", "real", [M.tolist() for M in juntas])]
    ancla = U.anclas_comedor(l)[1]
    union = (np.asarray(l.lona["esquinas"][3]) + ancla) / 2 - ESCOTA_COMBA * Z
    l.nudos = [("farol", "ocho-doble", {"gaza": gaza.tolist(), "giro": giro, "x": FAROL_X}),
               ("escota", "vuelta-de-escota", {"ancla": ancla.tolist()}),
               ("algodon", "refuerzo-de-cabo", {"ojal": OJAL_ALGODON})]
    punta = ojal_ + 5.0 * fuera - 14.0 * Z
    l.focos = {**l.focos, "ocho-doble": [FAROL_X, 0.0, MOSQ_ARRIBA + 9.0], "vuelta-de-escota": union.tolist(),
               "refuerzo-de-cabo": punta.tolist()}
    l.hierba = l.hierba + [(float(S[0]), float(S[1])), (px, -py)]
    l.tomas = [
        Toma("lugares-comedor", "El comedor de T19, de lejos",
             "El toldo con todo lo de las escenas: la mesa de palos bajo el toldo, con un amarre cuadrado en cada junta, "
             "tazas y el termo encima; el farol, colgado sobre la mesa; a la derecha, la cuerda del árbol C con la "
             "vuelta de escota, y a la izquierda, la cuerda de algodón del ojal de en medio del borde, atada a su estaca.",
             camara={"pos": (-300.0, 700.0, 190.0), "mira": (-20.0, 60.0, 115.0)}, fov=42.0),
        Toma("lugares-comedor-mesa", "La mesa y el farol",
             "La mesa de palos, más chica y baja que la de la cocina (0,9 × 0,6 m y 65 cm de alto), con sus ocho amarres "
             "cuadrados, tres tazas y el termo (31 cm). El farol cuelga sobre ella, 11 cm arriba del tablero. Se ve "
             "desde la punta del árbol B, donde la lona no tapa.",
             cerca={"mira": (0.0, 0.0, 100.0), "dist": 260.0, "elev": 12.0, "giro": -70.0}, fov=36.0),
        Toma("lugares-comedor-farol", "El ocho doble, el mosquetón y el farol, de cerca",
             "El cordel baja de la cumbrera y termina en la copia del ocho doble apretado, con la gaza abajo; en ella, el "
             "mosquetón de aluminio (10 × 6 cm), y en él, el asa del farol (Lantern_01, de 29 cm con el asa), de través: "
             "la barra pasa por adentro de la punta del asa. El farol entero sale en la toma de la mesa.",
             cerca={"mira": (FAROL_X, 0.0, 149.0), "dist": 105.0, "elev": 8.0, "giro": -55.0}, fov=34.0),
        Toma("lugares-comedor-escota", "La vuelta de escota, de cerca",
             "La cuerda de 12 mm de la esquina no alcanza el árbol C: hace el seno de la vuelta de escota, y el cordel de "
             "8 mm la rodea y sigue hasta el árbol, donde da una vuelta. La copia es la vuelta de escota apretada de la "
             "ficha, con la cara hacia un lado.",
             cerca={"mira": tuple(union), "dist": 95.0, "elev": 8.0, "giro": 71.0}, fov=34.0),
        Toma("lugares-comedor-algodon", "La cuerda de algodón y su refuerzo, de cerca",
             "La cuerda de algodón de 12 mm sube de su estaca, pasa por el ojal de en medio del borde de abajo arriba y "
             "cuelga del otro lado, con la copia del refuerzo de cabo en la punta (el cordel de 2 mm).",
             cerca={"mira": tuple(punta), "dist": 75.0, "elev": 8.0, "giro": -10.0}, fov=34.0),
    ]
    return l


DIAGONAL_Z = 38.0      # d: la altura del cruce de las diagonales
DIAGONAL_LARGO = (46.0, 43.0, 45.0)   # d: hasta dónde llegan, en y desde el cruce: abajo, las dos, enterradas junto a la pata;
                                # arriba, la 1 y la 2, hasta la pata (Gabriel, 25 dic: «un palo no llega al extremo de la mesa»)
                                # y sin tocar las cuerdas de los amarres cuadrados: la 1, que va pegada a la pata, entra en ellas con 43,5


def cocina() -> Lugar:
    """La cocina de los pilotos (`utileria.cocina`) con lo de T19, todo agregado después de lo que ya tenía:
    - las dos eslingas que cuelgan la tabla de la repisa, cargadas;
    - las dos diagonales, en el lado corto de las patas 1 y 3 y por dentro de ellas, cruzadas en ángulo recto, como
      los palos de la ficha del amarre diagonal, con su copia en el cruce. En un lado largo (1,2 × 0,75 m) se cruzarían
      a unos 60°, y la copia es la de la ficha, a 90°;
    - la tabla de picar en la mesa, en el hueco que dejan las ollas;
    - el balde, junto al poste de la repisa, con el asa caída, y el bidón, del otro lado del saco;
    - el saco de manta lleno, con la copia del constrictor en la boca, con su cara hacia el sol."""
    from .anfitrion import Cruz, Poste
    from .spec import cargar
    l = _de_piloto(U.cocina())
    cruz = Cruz(cargar("amarre-diagonal").anfitrion)
    r = cruz.radio
    pata = l.objeto("pata-1").datos
    x1 = pata["a"][0] + pata["r"] + r          # la primera diagonal toca las patas por dentro
    abajo, arriba, arriba_2 = DIAGONAL_LARGO
    d1, d2 = np.array([0.0, 1.0, 1.0]) / math.sqrt(2), np.array([0.0, 1.0, -1.0]) / math.sqrt(2)
    c1, c2 = np.array([x1, 0.0, DIAGONAL_Z]), np.array([x1 + cruz.zt - cruz.zb, 0.0, DIAGONAL_Z])
    k = math.sqrt(2)
    objetos = [palo("diagonal-1", c1 - abajo * k * d1, c1 + arriba * k * d1, r),
               palo("diagonal-2", c2 + abajo * k * d2, c2 - arriba_2 * k * d2, r)]
    # El palo de abajo de la ficha (a lo largo de y, en z = zb) es la diagonal 1 y el de arriba (a lo largo de x, en
    # z = zt), la 2; z de la ficha va de una a otra, hacia adentro de la mesa.
    R = np.column_stack([d2, d1, [1.0, 0.0, 0.0]])
    diagonal = _matriz(R, c1 - R @ [0.0, 0.0, cruz.zb])
    tablero = l.objeto("tablero-1").datos
    objetos.append(modelo("tabla-de-picar", TABLA_DE_PICAR, (-22.0, 36.0, tablero["a"][2] + tablero["r"])))
    objetos += balde("balde", (-115.0, 215.0, -2.0), giro=46.0)
    # El bidón, del otro lado del saco: así entra entero en las dos tomas y no tapa nada.
    objetos += [modelo("bidon", BIDON, (-150.0, 110.0, -2.0), giro=30.0), saco("saco", (-140.0, 160.0, -2.5))]
    poste = Poste(cargar("constrictor").anfitrion)
    sol = U.sol_en_planta(l)
    frente = np.array([sol[0], sol[1], 0.0])
    h = np.cross(frente, Z)
    # x de la ficha (el poste) va a lo largo de la boca, hacia arriba; quien ata (-y) mira al sol.
    Rc = np.column_stack([Z, np.cross(h, Z), h])
    boca = np.array([-140.0, 160.0, -2.5 + sum(SACO_BOCA) / 2])
    constrictor = _matriz(Rc, boca - Rc @ [0.0, 0.0, poste.zc])
    l.objetos = l.objetos + objetos
    # La tabla de la repisa cuelga de sus dos eslingas: en los pilotos las trae el motor, y aquí faltaban (24 dic).
    l.nudos = [("repisa", "eslinga-de-andamio", {"como": "repisa"}),
               ("diagonal", "amarre-diagonal", {"matriz": diagonal.tolist()}),
               ("constrictor", "constrictor", {"matriz": constrictor.tolist(), "centro": [0.0, 0.0, poste.zc],
                                               "recorte": 9.0})]
    l.focos = {**l.focos, "amarre-diagonal": ((c1 + c2) / 2).tolist(), "constrictor": boca.tolist()}
    l.hierba = l.hierba + [(-115.0, 215.0), (-140.0, 160.0)]
    l.tomas = [
        Toma("lugares-cocina", "La cocina de T19, de lejos",
             "La mesa con las dos diagonales en su lado corto y la tabla de picar; el balde junto al poste de la repisa, "
             "el saco de manta y el bidón, con todo lo de los pilotos: la repisa con su tabla y la mesa con sus amarres.",
             camara={"pos": (-380.0, 230.0, 170.0), "mira": (-40.0, 60.0, 50.0)}, fov=42.0),
        Toma("lugares-cocina-diagonales", "Las diagonales y el amarre diagonal",
             "Dos palos de 4,8 cm por dentro de las patas del lado corto, cruzados en ángulo recto, como los de la ficha, "
             "con la copia del amarre diagonal apretado en el cruce (la de hoy: los ahorcados todavía van en banda).",
             cerca={"mira": tuple((c1 + c2) / 2), "dist": 165.0, "elev": 6.0, "giro": 60.0}, fov=34.0),
        Toma("lugares-cocina-balde", "El balde, el bidón y el saco",
             "El balde de plástico (28 × 26 cm) con el asa caída, junto al poste de la repisa; el saco de manta lleno, "
             "y del otro lado del saco, el bidón (32 cm de alto).",
             cerca={"mira": (-138.0, 195.0, 22.0), "dist": 175.0, "elev": 12.0, "giro": 20.0}, fov=34.0),
        Toma("lugares-cocina-saco", "La boca del saco, de cerca",
             "La boca del saco fruncida, del grosor del poste de la ficha, y la copia del constrictor apretado alrededor. "
             "La tela es la manta fotografiada (hessian_230), con su tejido de unos 27 cm por cuadro.",
             cerca={"mira": tuple(boca), "dist": 48.0, "elev": 10.0, "giro": 0.0}, fov=34.0),
    ]
    return l


# --------------------------------------------------------------------------
# La tienda (T22c, «Tienda»: 8 escenas)
# --------------------------------------------------------------------------
# La tienda canadiense va con la cumbrera a lo largo de x, la puerta hacia +x y el centro en el origen, donde se tomó
# el HDRI. Todo en d.
TIENDA_L, TIENDA_A, TIENDA_H = 275.0, 225.0, 188.0   # 2,2 × 1,8 m y 1,5 m de alto
TIENDA_PARED = 37.5           # las paredes de los costados, de 30 cm
TIENDA_ALERO = 12.0           # lo que el techo sale de la pared, siguiendo su caída (10 cm)
TIENDA_COMBA = 3.0            # lo que cuelga la cumbrera de lona entre los palos
TIENDA_PANZA = 2.0            # lo que se hunde el techo entre la cumbrera y la pared
TIENDA_FESTON = 1.5           # lo que baja el alero entre dos vientos
PUERTA = (150.0, 176.0)       # la boca de la puerta: su ancho abajo y la altura de su punta
ROLLO_R = 3.5                 # las dos hojas de la puerta, enrolladas a los lados de la boca
AMARRAS = (40.0, 110.0)       # las alturas de las dos amarras de cada hoja
CAQUI = (150, 136, 98)        # la lona caqui
PALO_TIENDA_R = 1.5           # los palos de 2,4 cm
ESPIGA = 8.0                  # lo que cada palo sale por encima de la cumbrera
ANILLA_R, ANILLA_ALAMBRE = 1.625, 0.25   # la anilla de 3 cm por fuera, de alambre de 4 mm
CINTA = (2.5, 6.0)            # la cinta cosida que tiene la anilla: su ancho (2 cm) y su largo
VIENTO_ESTACA = 150.0         # de la tienda a la estaca de cada viento, 1,2 m
VIENTO_COMBA = 1.5            # lo que cuelga un viento tenso
ESTACA_VIENTO = (31.0, 25.0)  # las estacas de los vientos: lo que sale (25 cm) y lo que entra en la tierra
ESTACA_INCLINA = 20.0         # grados: lo más que se inclina una estaca hacia afuera, contra el viento que tira
TENSOR_SUBE = 2.0             # de la tierra a la mesa de la ficha del tensor ajustable, a lo largo de la estaca
ARBOL_TIENDA = (-TIENDA_L / 2 - 2 * U.M, 0.0)   # el árbol de 20 cm, 2 m detrás de la tienda
ARBOL_TIENDA_R = 12.5
ARBOL_NUDO = 1.0 * U.M        # la media llave y dos cotes, a 1 m
PERIMETRO = 2.5 * U.M         # el perímetro, a 2,5 m de la tienda
PERIMETRO_ALTO = 40 * U.CM    # su cuerda, a 40 cm
ESTACA_PERIMETRO = (62.5, 25.0)   # sus estacas: 50 cm afuera
PERIMETRO_COMBA = 6.0         # lo que cuelga su cuerda entre dos estacas
PERIMETRO_ENTRA = 5.0         # del centro de cada ballestrinque a donde se recortan sus puntas: el firme de la ficha
                              # va a lo largo del poste, y en la estaca quedaría parado
VIENTO_ROTO = "viento-alero-2"    # el viento que se rompió y está unido con el pescador: el del medio del costado −y
PRESILLA_ALTO = 1.1 * U.M     # la presilla de alondra de la linterna, en el palo de la entrada, a 1,1 m (T22c)
CORDON_CAE = 22.0             # de la presilla a la barra del asa de la linterna (18 cm)
CORDON_ESTILO = "azul"        # el cordón de la linterna


def _cumbrera_z(x):
    """La altura de la cumbrera de lona en x: cuelga un poco entre los palos."""
    return TIENDA_H - TIENDA_COMBA * (1 - (2 * np.asarray(x, float) / TIENDA_L) ** 2)


def alero(x, lado: int) -> np.ndarray:
    """El borde del alero del costado `lado` (±1: hacia ±y) en x, donde se cosen las cintas de los vientos: el techo
    sigue su caída TIENDA_ALERO más allá de la pared, y entre dos vientos baja un poco."""
    x = np.atleast_1d(np.asarray(x, float))
    costura = np.column_stack([x, np.full(len(x), lado * TIENDA_A / 2), np.full(len(x), TIENDA_PARED)])
    caida = costura - np.column_stack([x, np.zeros(len(x)), _cumbrera_z(x)])
    E = costura + TIENDA_ALERO * caida / np.linalg.norm(caida, axis=1, keepdims=True)
    E[:, 2] -= TIENDA_FESTON * np.abs(np.sin(2 * np.pi * (x + TIENDA_L / 2) / TIENDA_L))
    return E


def _rejilla(P: np.ndarray, uv: np.ndarray) -> tuple:
    """Los vértices, los cuadriláteros y la uv de una rejilla de puntos P (n, m, 3)."""
    n, m = P.shape[:2]
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    a = (i * m + j).ravel()
    return P.reshape(-1, 3), np.stack([a, a + m, a + m + 1, a + 1], -1), uv.reshape(-1, 2)


def _alto_de_la_pared(y) -> np.ndarray:
    """Hasta dónde llega la pared de un extremo de la tienda a una distancia |y| del eje: la pared y el triángulo."""
    y = np.abs(np.asarray(y, float))
    return np.where(y <= TIENDA_A / 2, TIENDA_PARED + (TIENDA_H - TIENDA_PARED) * (1 - y / (TIENDA_A / 2)), 0.0)


def _ancho_de_la_pared(z) -> np.ndarray:
    """La mitad del ancho de la pared de un extremo a la altura z."""
    z = np.asarray(z, float)
    return np.where(z <= TIENDA_PARED, TIENDA_A / 2, TIENDA_A / 2 * (TIENDA_H - z) / (TIENDA_H - TIENDA_PARED))


def _boca(z) -> np.ndarray:
    """La mitad del ancho de la boca de la puerta a la altura z."""
    return PUERTA[0] / 2 * np.clip(1 - np.asarray(z, float) / PUERTA[1], 0.0, 1.0)


def malla_tienda(nx: int = 45, nu: int = 26) -> dict:
    """La lona de la tienda, quieta: el techo con su panza y su alero, las paredes de los costados, la de atrás, la de
    adelante con la boca de la puerta, y el piso (`material` 1; lo demás, 0). Cuadriláteros, con la uv en d. Además,
    las dos hojas de la puerta enrolladas a los lados de la boca (`rollos`, polilíneas) y sus amarras (`amarras`: centro
    y eje)."""
    L, A, H, hw = TIENDA_L, TIENDA_A, TIENDA_H, TIENDA_PARED
    partes = []
    x = np.linspace(-L / 2, L / 2, nx)
    medio = 1 - (2 * x / L) ** 2      # en los extremos, la pared sostiene el borde del techo derecho
    for lado in (-1, 1):
        cumbre = np.column_stack([x, np.zeros(nx), _cumbrera_z(x)])
        costura = np.column_stack([x, np.full(nx, lado * A / 2), np.full(nx, hw)])
        E = alero(x, lado)
        largo = np.linalg.norm(costura - cumbre, axis=1)
        afuera = np.column_stack([np.zeros(nx), lado * (cumbre[:, 2] - hw), np.full(nx, A / 2)]) / largo[:, None]
        hasta = largo / (largo + TIENDA_ALERO)
        P, uv = np.empty((nx, nu, 3)), np.empty((nx, nu, 2))
        for j, u in enumerate(np.linspace(0, 1, nu)):
            u = hasta if j == int(hasta[0] * (nu - 1)) else u       # una fila justo en la costura, de donde cuelga la pared
            f = np.minimum(u / hasta, 1.0)
            g = np.clip((u - hasta) / (1 - hasta), 0.0, 1.0)
            techo = cumbre + f[:, None] * (costura - cumbre) - (TIENDA_PANZA * np.sin(np.pi * f) * medio)[:, None] * afuera
            P[:, j] = np.where((u <= hasta)[:, None], techo, costura + g[:, None] * (E - costura))
            uv[:, j] = np.column_stack([x, u * (largo + TIENDA_ALERO)])
        partes.append((P, uv, 0))
        # La pared del costado, de la costura del techo a la tierra.
        w = np.linspace(0, 1, 7)
        P = np.stack([np.repeat(x[:, None], 7, 1), np.full((nx, 7), lado * A / 2), np.tile(hw * (1 - w), (nx, 1))], -1)
        partes.append((P, np.stack([P[..., 0], hw * w[None].repeat(nx, 0)], -1), 0))
    # La pared de atrás, entera.
    y, v = np.linspace(-A / 2, A / 2, 31), np.linspace(0, 1, 25)
    Y, V = np.meshgrid(y, v, indexing="ij")
    Zp = V * _alto_de_la_pared(Y)
    partes.append((np.stack([np.full(Y.shape, -L / 2), Y, Zp], -1), np.stack([Y, Zp], -1), 0))
    # La de adelante, a los dos lados de la boca, y lo que queda arriba de su punta.
    z = np.linspace(0, PUERTA[1], 25)
    c = np.linspace(0, 1, 14)
    for lado in (-1, 1):
        Zg, C = np.meshgrid(z, c, indexing="ij")
        Yg = lado * (_boca(Zg) + C * (_ancho_de_la_pared(Zg) - _boca(Zg)))
        partes.append((np.stack([np.full(Zg.shape, L / 2), Yg, Zg], -1), np.stack([Yg, Zg], -1), 0))
    Zg, C = np.meshgrid(np.linspace(PUERTA[1], H - 0.5, 5), np.linspace(-1, 1, 15), indexing="ij")
    Yg = C * _ancho_de_la_pared(Zg)
    partes.append((np.stack([np.full(Zg.shape, L / 2), Yg, Zg], -1), np.stack([Yg, Zg], -1), 0))
    # El piso cosido.
    Xs, Ys = np.meshgrid([-L / 2, L / 2], [-A / 2, A / 2], indexing="ij")
    partes.append((np.stack([Xs, Ys, np.full(Xs.shape, 0.4)], -1), np.stack([Xs, Ys], -1), 1))
    Vs, Fs, UVs, mats, base = [], [], [], [], 0
    for P, uv, mat in partes:
        V_, F_, uv_ = _rejilla(P, uv)
        Vs.append(V_), Fs.append(F_ + base), UVs.append(uv_), mats.append(np.full(len(F_), mat))
        base += len(V_)
    # Las hojas de la puerta, enrolladas a los lados de la boca, cada una con dos amarras.
    zr = np.linspace(2.0, PUERTA[1] - 14.0, 40)
    rollos, amarras = [], []
    for lado in (-1, 1):
        R = np.column_stack([np.full(len(zr), L / 2 + ROLLO_R + 0.3), lado * (_boca(zr) + 0.8 * ROLLO_R), zr])
        rollos.append(R)
        for za in AMARRAS:
            k = int(np.argmin(np.abs(zr - za)))
            amarras.append((R[k], U._unitario(R[min(k + 1, len(R) - 1)] - R[max(k - 1, 0)])))
    return {"V": np.vstack(Vs), "F": np.vstack(Fs), "uv": np.vstack(UVs), "material": np.concatenate(mats),
            "rollos": rollos, "amarras": amarras}


def estaca(nombre: str, pie, afuera_dir, inclina: float, sale: float, entra_: float, r: float = ESTACA_R) -> Objeto:
    """Una estaca clavada en `pie` (en la tierra), inclinada `inclina` grados hacia `afuera_dir` (horizontal, lejos de lo
    que tira de ella): sale `sale` d y entra `entra_`. Su cabeza aplastada y la tierra al pie las dibuja
    render/blender/lugares.py; choca su cilindro."""
    pie = np.asarray(pie, float)
    t = math.radians(inclina)
    a = math.cos(t) * Z + math.sin(t) * U._unitario(np.asarray(afuera_dir, float) * [1.0, 1.0, 0.0])
    abajo, arriba = pie - entra_ * a, pie + sale * a
    return Objeto(nombre, "estaca", {"a": abajo.tolist(), "b": arriba.tolist(), "r": float(r), "pie": pie.tolist()},
                  Choque("cilindro", {"centro": ((abajo + arriba) / 2).tolist(), "eje": a.tolist(), "radio": float(r),
                                      "largo": float(sale + entra_)}))


def anilla(nombre: str, cosida, tira) -> Objeto:
    """La anilla de un viento: un toro de alambre, en la punta de la cinta cosida en `cosida`, que el viento tira hacia
    `tira` (unitario). Queda acostada como la cinta, que va plana a lo largo del borde: su plano tiene el viento y la
    horizontal que lo cruza."""
    cosida, w = np.asarray(cosida, float), U._unitario(tira)
    n = U._unitario(Z - (Z @ w) * w)
    c = cosida + (CINTA[1] + ANILLA_R) * w
    return Objeto(nombre, "anilla", {"centro": c.tolist(), "normal": n.tolist(), "tira": w.tolist(), "R": ANILLA_R,
                                     "r": ANILLA_ALAMBRE, "cinta": {"desde": cosida.tolist(), "ancho": CINTA[0]}},
                  Choque("toro", {"centro": c.tolist(), "normal": n.tolist(), "R": ANILLA_R, "r": ANILLA_ALAMBRE},
                         metal=True))


def _linea(a, b, n: int = 40) -> np.ndarray:
    return np.linspace(np.asarray(a, float), np.asarray(b, float), n)


def _tramo(p0, t0, p3, t3, comba: float = 0.0, n: int = 120, mano: float | None = None) -> np.ndarray:
    """De p0 a p3 como `utileria._bezier`, y además con una comba hacia abajo en el medio. Con `mano`, las asas de la
    curva miden a lo más eso (d): la cuerda dobla enseguida y sigue derecha, como una tensa."""
    if mano is None:
        P = U._bezier(p0, t0, p3, t3, n)
    else:
        p0, p3 = np.asarray(p0, float), np.asarray(p3, float)
        m = min(float(np.linalg.norm(p3 - p0)) / 3, mano)
        p1, p2 = p0 + m * np.asarray(t0, float), p3 - m * np.asarray(t3, float)
        s = np.linspace(0, 1, n)[:, None]
        P = (1 - s) ** 3 * p0 + 3 * (1 - s) ** 2 * s * p1 + 3 * (1 - s) * s ** 2 * p2 + s ** 3 * p3
    s = np.linspace(0, 1, n)
    P[:, 2] -= 4 * comba * s * (1 - s)
    return P


def tienda() -> Lugar:
    """La tienda: la tienda canadiense de lona caqui con sus dos palos y la puerta recogida; sus ocho vientos, cada uno
    con su anilla (el nudo de liberación rápida va cuando el motor tenga la anilla de anfitrión) y su estaca con la
    copia del tensor ajustable, salvo el de atrás del palo, que va al árbol (la media llave y dos cotes, a 1 m), y el
    roto, unido con la copia del pescador; el perímetro de 8 estacas a 2,5 m, con su cuerda a 40 cm y la copia del
    ballestrinque en cada una; en el palo de la entrada, la linterna de 6 V colgada de la presilla de alondra. Lo demás
    de la entrada (el gancho con la pañoleta, la mochila y la colchoneta) viene después."""
    L, A = TIENDA_L, TIENDA_A
    xp = L / 2 - PALO_TIENDA_R - 0.6
    objetos = [Objeto("tienda", "tienda", {"color": list(CAQUI)}),
               palo("palo-adelante", (xp, 0.0, 0.0), (xp, 0.0, TIENDA_H + ESPIGA), PALO_TIENDA_R),
               palo("palo-atras", (-xp, 0.0, 0.0), (-xp, 0.0, TIENDA_H + ESPIGA), PALO_TIENDA_R),
               U.arbol("arbol", ARBOL_TIENDA, ARBOL_TIENDA_R, 7, ARBOL_NUDO)]
    vientos = []
    # Los seis de los aleros: tres por costado, en las esquinas y en el medio, derechos hacia afuera.
    k = 0
    for lado in (-1, 1):
        for x in (L / 2, 0.0, -L / 2):
            k += 1
            E = alero(x, lado)[0]
            G = np.array([x, lado * (TIENDA_A / 2 + TIENDA_ALERO + VIENTO_ESTACA), 0.0])
            vientos.append((f"viento-alero-{k}", E, G, f"estaca-{k}", np.array([0.0, lado, 0.0])))
    # Los de lo alto de los palos, a lo largo de la cumbrera: el de adelante a su estaca y el de atrás al árbol.
    cima = np.array([L / 2, 0.0, TIENDA_H])
    vientos.append(("viento-palo-adelante", cima, np.array([L / 2 + VIENTO_ESTACA, 0.0, 0.0]), "estaca-adelante",
                    np.array([1.0, 0.0, 0.0])))
    tronco = np.array([ARBOL_TIENDA[0] + ARBOL_TIENDA_R, 0.0, ARBOL_NUDO])
    vientos.append(("viento-palo-atras", cima * [-1, 1, 1], tronco, None, None))
    datos_vientos = []
    for nombre, E, G, nombre_estaca, fuera in vientos:
        hacia = G + [0.0, 0.0, 6.0] if nombre_estaca else G
        objetos.append(anilla(f"anilla-{nombre[7:]}", E, hacia - E))
        if nombre_estaca:
            sube = math.degrees(math.atan2(E[2], float(np.linalg.norm((E - G)[:2]))))
            objetos.append(estaca(nombre_estaca, G, fuera, min(sube, ESTACA_INCLINA), *ESTACA_VIENTO))
        datos_vientos.append({"nombre": nombre, "anilla": f"anilla-{nombre[7:]}", "estaca": nombre_estaca,
                              "roto": nombre == VIENTO_ROTO})
    # El perímetro: 8 estacas derechas, en las esquinas y en el medio de cada lado, en el orden en que va la cuerda.
    px, py = L / 2 + PERIMETRO, A / 2 + PERIMETRO
    esquinas = [(-px, -py), (0.0, -py), (px, -py), (px, 0.0), (px, py), (0.0, py), (-px, py), (-px, 0.0)]
    for k, (x, y) in enumerate(esquinas, 1):
        objetos.append(estaca(f"perimetro-{k}", (x, y, 0.0), (x, y, 0.0), 0.0, *ESTACA_PERIMETRO))
    # La linterna, del lado de afuera del palo de la entrada, bajo la presilla: se apoya en el palo.
    barra = np.array([xp + PALO_TIENDA_R - LINTERNA_CAJA[0][0] + 0.3, 0.0, PRESILLA_ALTO - CORDON_CAE])
    objetos.append(linterna("linterna", barra))
    l = Lugar("tienda", "La tienda", objetos, [], focos={}, hierba=[], referencia={}, tomas=[])
    an = {o.nombre: o.datos for o in objetos if o.tipo == "anilla"}
    et = {o.nombre: o.datos for o in objetos if o.tipo == "estaca"}
    roto_a, roto_e = an["anilla-alero-2"]["centro"], et["estaca-2"]["b"]
    l.nudos = [("vientos", "tensor-ajustable", {"vientos": datos_vientos}),
               ("perimetro", "ballestrinque", {"estacas": [f"perimetro-{k}" for k in range(1, 9)]}),
               ("presilla", "presilla-de-alondra", {"palo": "palo-adelante", "alto": PRESILLA_ALTO, "linterna": "linterna",
                                                    "estilo": CORDON_ESTILO})]
    junto = np.array([xp + PALO_TIENDA_R + 2.0, 0.0, 0.0])
    l.focos = {"ballestrinque": [0.0, -py, PERIMETRO_ALTO],
               "cabeza-de-turco": (junto + [0.0, 0.0, 1.06 * U.M - 30.0]).tolist(),
               "rizo": [L / 2 + 45.0, -75.0, 16.0],
               "pescador": ((np.asarray(roto_a) + np.asarray(roto_e)) / 2).tolist(),
               "media-llave-y-dos-cotes": tronco.tolist(),
               "nudo-de-liberacion-rapida": an["anilla-alero-1"]["centro"],
               "tensor-ajustable": (np.asarray(et["estaca-1"]["pie"]) + [0.0, 0.0, 5.0]).tolist(),
               "presilla-de-alondra": [xp, 0.0, PRESILLA_ALTO]}
    l.hierba = [ARBOL_TIENDA, (0.0, -py), tuple(et["estaca-1"]["pie"][:2]), (L / 2 + 60.0, 0.0)]
    l.referencia = {"pos": (760.0, -700.0, 240.0), "mira": (-20.0, 0.0, 80.0)}
    C1, G1 = np.asarray(an["anilla-alero-1"]["centro"]), np.asarray(et["estaca-1"]["pie"])
    K = np.asarray(l.focos["pescador"])
    l.tomas = [
        Toma("lugares-tienda", "La tienda, de lejos",
             "La tienda canadiense de lona caqui (2,2 × 1,8 m y 1,5 m de alto), con la puerta recogida, sus dos palos y "
             "sus ocho vientos; el árbol de atrás y el perímetro de 8 estacas a 2,5 m, con su cuerda a 40 cm.",
             camara=dict(l.referencia), fov=42.0),
        Toma("lugares-tienda-entrada", "La entrada",
             "La boca de la puerta, con las dos hojas enrolladas y atadas, el palo de la entrada con la linterna "
             "colgada y su viento hasta la estaca. El gancho, la pañoleta, la mochila y la colchoneta vienen después.",
             camara={"pos": (470.0, -150.0, 120.0), "mira": (L / 2, 0.0, 85.0)}, fov=40.0),
        Toma("lugares-tienda-linterna", "La linterna, colgada de la presilla de alondra",
             "En el palo de la entrada, a 1,1 m, la copia de la presilla de alondra apretada de la ficha. Su cordón azul "
             "es un anillo: baja y pasa por debajo de la barra del asa de la linterna de 6 V, que se apoya en el palo.",
             camara={"pos": tuple(barra + [-2.0, 0.0, 4.0] + 85.0 * U._unitario([0.75, -1.0, 0.2])),
                     "mira": tuple(barra + [-2.0, 0.0, 4.0])}, fov=34.0),
        Toma("lugares-tienda-anilla", "La anilla de un alero, de cerca",
             "La cinta cosida en la esquina del alero y su anilla de alambre de 4 mm. El viento pasa por ella y vuelve "
             "junto a sí mismo: es provisional, hasta que el motor ate el nudo de liberación rápida en la anilla.",
             camara={"pos": tuple(C1 + 40.0 * U._unitario([0.45, -1.0, 0.4])), "mira": tuple(C1)}, fov=34.0),
        Toma("lugares-tienda-tensor", "El tensor ajustable en su estaca, de cerca",
             "La estaca de 2,4 cm, inclinada contra el viento, con la cabeza aplastada, y la copia del tensor ajustable "
             "apretado de la ficha: la gaza alrededor de la estaca y las vueltas en el firme, que sube a la tienda.",
             camara={"pos": tuple(G1 + [65.0, -5.0, 30.0]), "mira": tuple(G1 + [0.0, 14.0, 6.0])}, fov=34.0),
        Toma("lugares-tienda-pescador", "El viento roto, unido con el pescador",
             "Las dos partes del viento del medio del costado, unidas con la copia del pescador apretado de la ficha.",
             camara={"pos": tuple(K + [60.0, -8.0, 14.0]), "mira": tuple(K)}, fov=34.0),
        Toma("lugares-tienda-arbol", "El viento de atrás, en el árbol",
             "El viento de lo alto del palo de atrás llega al árbol de 20 cm a 1 m de alto y le da una vuelta: es "
             "provisional, hasta que el motor ate la media llave y dos cotes (su ficha es en un poste de 4 cm).",
             camara={"pos": (ARBOL_TIENDA[0] + 130.0, -95.0, 150.0), "mira": tuple(tronco)}, fov=34.0),
        Toma("lugares-tienda-perimetro", "Una estaca del perímetro, de cerca",
             "La estaca del medio del costado, 50 cm afuera, con la copia del ballestrinque apretado de la ficha y la "
             "cuerda del perímetro a 40 cm, que sigue a las dos estacas de al lado.",
             camara={"pos": (70.0, -py - 95.0, 85.0), "mira": (0.0, -py, 45.0)}, fov=34.0),
    ]
    return l


# --- Lo que se pone al preparar la tienda
TIENDA_ESTILO = "crema"          # los vientos
PERIMETRO_ESTILO = "real-claro"  # la cuerda del perímetro
FINOS_TIENDA = ((-460.0, 340.0), (-460.0, 60.0), 2.0)    # nudos/escenas.py: dónde va el suelo fino (lo de las tomas)


def _firme_primero(X) -> np.ndarray:
    """La cuerda de una copia empezando por su firme: la punta que llega más lejos del nudo."""
    X = np.asarray(X, float)
    c = nucleo(X)
    return X if np.linalg.norm(X[0] - c) >= np.linalg.norm(X[-1] - c) else X[::-1]


def _en_la_estaca(X, e: dict, hacia) -> tuple[np.ndarray, np.ndarray]:
    """La copia del tensor ajustable en la estaca `e`: la estaca de la ficha (parada en el origen) es esta, y el firme,
    que en la ficha llega por +x, va hacia `hacia`. Da la cuerda y la matriz."""
    a = U._unitario(np.subtract(e["b"], e["a"]))
    pie = np.asarray(e["pie"], float)
    d = np.asarray(hacia, float) - pie
    x = U._unitario(d - (d @ a) * a)
    R = np.column_stack([x, np.cross(a, x), a])
    M = _matriz(R, pie + TENSOR_SUBE * a)
    return np.asarray(X, float) @ R.T + M[:3, 3], M


def tensor_de_la_ficha(slug: str = "tensor-ajustable") -> np.ndarray:
    """El tensor ajustable terminado de la ficha, sin el motor, con su firme primero (en la ficha llega por +x): el que
    Gabriel aprobó para los vientos del asta (21 dic)."""
    import os
    from .construir import construir
    from .spec import cargar
    antes = os.environ.pop("NUDOS_MOTOR", None)
    try:
        X = np.asarray(construir(cargar(slug)).apretado.puntos, float)
    finally:
        if antes is not None:
            os.environ["NUDOS_MOTOR"] = antes
    return X if X[0, 0] >= X[-1, 0] else X[::-1]


def tensor_hacia(X, e: dict, p) -> np.ndarray:
    """El tensor X de la ficha en la estaca `e`, inclinado hacia p, de donde baja su línea."""
    from .escenas33.redondo import tensores
    return tensores([X], _en_la_estaca(X, e, p)[1], e, p)[0]


def _poner_vientos(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """Los ocho vientos de la tienda: cada uno sale de su anilla, atado con el nudo de liberación rápida, y termina en su
    estaca con el tensor ajustable de la ficha, inclinado hacia su línea, que va derecha entre los dos nudos (Gabriel,
    21 dic), como los del asta. El roto tiene en el medio la copia del pescador, y el de atrás del palo le da una vuelta
    al árbol."""
    from .escenas33.puntas import en_la_anilla
    from .escenas33.redondo import linea
    X, h = tensor_de_la_ficha(slug), U.apretado(slug, aviso=aviso)[1]
    for v in p["vientos"]:
        a = l.objeto(v["anilla"])
        seno = en_la_anilla(a)
        w = np.asarray(a.datos["tira"], float)
        if v["estaca"] is None:
            o = l.objeto("arbol").datos
            fin = U.vuelta(o["en"], o["r"], ARBOL_NUDO, tuple(seno[-1][:2]), tronco=U.Tronco(o))
            P = _unir(seno, _tramo(seno[-1], w, fin[0], _hacia(fin, 0, 2), VIENTO_COMBA), fin)
            datos["cuerdas"].append(_malla(v["nombre"], P, carpeta, 1.0, TIENDA_ESTILO, h))
            continue
        Y = tensor_hacia(X, l.objeto(v["estaca"]).datos, seno[-1])
        if not v["roto"]:
            P = _unir(seno, *linea(seno[-1], w, Y[0], _hacia(Y, 0, 3), VIENTO_COMBA), Y)
            datos["cuerdas"].append(_malla(v["nombre"], P, carpeta, 1.0, TIENDA_ESTILO, h))
            continue
        # El roto: las dos partes, unidas con la copia del pescador a medio camino, con su cara de lado.
        Xp, hp, cu = U.apretado("pescador", aviso=aviso, cuerdas=True)
        c = nucleo(Xp)
        A_, B_ = _firme_primero(Xp[cu == 0]), _firme_primero(Xp[cu == 1])
        K = (seno[-1] + Y[0]) / 2 - 2.0 * Z
        wa, wb = U._unitario(seno[-1] - K), U._unitario(Y[0] - K)
        R = giro_que_lleva([U._unitario(A_[0] - c), U._unitario(B_[0] - c), Z], [wa, wb, U._unitario(np.cross(wb - wa, Z))])
        t = K - R @ c
        A_, B_ = A_ @ R.T + t, B_ @ R.T + t
        l.focos["pescador"] = K.tolist()
        hh = min(h, hp)
        datos["cuerdas"] += [
            _malla(f"{v['nombre']}-a", _unir(seno, _tramo(seno[-1], w, A_[0], _hacia(A_, 0, 3)), A_), carpeta, 1.0,
                   TIENDA_ESTILO, hh),
            _malla(f"{v['nombre']}-b", _unir(B_[::-1], _tramo(B_[0], _hacia(B_, 3, 0), Y[0], _hacia(Y, 0, 3)), Y), carpeta,
                   1.0, TIENDA_ESTILO, hh)]


def _poner_perimetro(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """La cuerda del perímetro a PERIMETRO_ALTO, con la copia del ballestrinque apretado de la ficha en cada estaca: el
    poste de la ficha es la estaca, y la copia, sin lo que sobra de sus puntas, gira alrededor de ella para que sus dos
    puntas vayan hacia las estacas de al lado. En la estaca 1 hay dos, el del principio y el del final, cada uno con su
    chicote (Gabriel, 21 dic), y cada uno va en la cuerda que sale de él. Entre dos nudos, la cuerda dobla enseguida y
    cuelga un poco."""
    from .anfitrion import Poste
    from .escenas33.perimetro import JUNTOS, con_chicote, en_la_punta
    from .spec import cargar
    X, h = U.apretado(slug, aviso=aviso)
    zc = Poste(cargar(slug).anfitrion).zc
    Xf, i_f = X, entra(X, nucleo(X), PERIMETRO_ENTRA)
    X = recortar(X, nucleo(X), PERIMETRO_ENTRA)
    sale = [U._unitario(X[0] - X[min(6, len(X) - 1)]), U._unitario(X[-1] - X[max(len(X) - 7, 0)])]
    ang = [math.atan2(s[2], s[1]) for s in sale]
    pies = [np.asarray(l.objeto(n).datos["pie"], float) for n in p["estacas"]]
    n = len(pies)
    matrices, puntas = [], []
    for k, e in enumerate(pies):
        if k == 0:
            de_la_1 = []
            for otra, alto in ((pies[1], PERIMETRO_ALTO + JUNTOS), (pies[-1], PERIMETRO_ALTO - JUNTOS)):
                M = en_la_punta(Xf, i_f, zc, e, otra, alto)
                de_la_1.append(con_chicote(Xf[i_f:] @ M[:3, :3].T + M[:3, 3], M[:3, :3] @ nucleo(Xf) + M[:3, 3]))
            principio, final = de_la_1
            puntas.append({"despues": (principio[0], _hacia(principio, 6, 0)), "antes": (final[0], _hacia(final, 6, 0))})
            continue
        antes, despues = (math.atan2(*(pies[(k + d) % n] - e)[[1, 0]]) for d in (-1, 1))
        mejor = None
        for i, j in ((0, 1), (1, 0)):
            dif = np.array([antes - ang[i], despues - ang[j]])
            phi = math.atan2(np.sin(dif).sum(), np.cos(dif).sum())
            error = float(np.sum(1 - np.cos(dif - phi)))
            if mejor is None or error < mejor[0]:
                mejor = (error, phi, i, j)
        _, phi, i, j = mejor
        u = np.array([math.cos(phi), math.sin(phi), 0.0])
        R = np.column_stack([Z, u, np.cross(Z, u)])
        M = _matriz(R, np.array([e[0], e[1], PERIMETRO_ALTO]) - zc * R[:, 2])
        matrices.append(M)
        ext = [X[0], X[-1]]
        puntas.append({"antes": (R @ ext[i] + M[:3, 3], R @ sale[i]), "despues": (R @ ext[j] + M[:3, 3], R @ sale[j])})
    datos["objetos"].append(_copia(f"{nombre}-nudos", X, h, carpeta, PERIMETRO_ESTILO, matrices, remates=False))
    for k in range(n):
        (p0, t0), (p3, t3) = puntas[k]["despues"], puntas[(k + 1) % n]["antes"]
        P = _tramo(p0, t0, p3, -t3, PERIMETRO_COMBA, 400, mano=4.0)
        # Las dos de la estaca 1 terminan en su chicote, con su cinta.
        P = _unir(P[::-1], principio) if k == 0 else _unir(P, final) if k == n - 1 else P
        datos["cuerdas"].append(U.malla_cuerda(f"{nombre}-{k + 1}", P, carpeta, 1.0, PERIMETRO_ESTILO,
                                               h=min(h, U.H_CUERDA), remates=int(k in (0, n - 1)), lados=32, sub=2))


def _guardar_tienda(o: dict, carpeta: Path) -> None:
    """La malla de la lona de la tienda, en `carpeta`/tienda.npz, para render/blender/lugares.py."""
    m = malla_tienda()
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / f"{o['nombre']}.npz"
    np.savez(ruta, vertices=m["V"].astype(np.float32), caras=m["F"].astype(np.int32), uv=m["uv"].astype(np.float32),
             material=m["material"].astype(np.int32), rollos=np.asarray(m["rollos"], np.float32), rollo_r=ROLLO_R,
             amarras=np.asarray([np.r_[c, e] for c, e in m["amarras"]], np.float32))
    o["malla"] = str(ruta)


# --------------------------------------------------------------------------
# La leña (T22c, «Leña»: 5 escenas)
# --------------------------------------------------------------------------
# La pila de leña partida bajo su lona café, con la cuarta esquina en el poste del fugitivo; el árbol con su rama a 3 m,
# por donde pasan la cuerda del as de guía español (al tronco de 10 cm) y la de la vuelta de braza (al atado); el tronco
# de 15 cm con la cuerda de los tres arneses de hombre, y el disparejo con la silla de bombero. Todo en d.
PILA_CENTRO, PILA = (-220.0, -40.0), (187.5, 75.0, 100.0)   # la pila: 1,5 × 0,6 × 0,8 m, lo largo a lo largo de x
LONA_PILA = (250.0, 187.5)        # la lona de 2 × 1,5 m, lo largo a lo largo de la pila
CAFE = (112, 82, 54)
PIEDRA_ADENTRO = 18.0             # de las esquinas de arriba de la pila a donde las piedras aprietan la lona
PIEDRAS = "modelos/rock_moss_set_01/rock_moss_set_01_2k.gltf"
# Las tres piedras de la lona, de rock_moss_set_01 (seis peñascos de 2 a 3 m): cuál, a qué escala (de 21 a 30 cm de
# largo y de 11 a 13 de alto) y cuánto gira cada una.
PIEDRAS_LONA = (("rock_moss_set_01_rock03", 0.1, 20.0), ("rock_moss_set_01_rock05", 0.1, 100.0),
                ("rock_moss_set_01_rock06", 0.1, -35.0))
# El tocón, delante de la pila y lejos de la cuerda de los arneses; el pasto no crece donde las raíces abren sobre la
# tierra (86 d del origen, a 5 d de alto).
TOCON_EN, TOCON_GIRO, TOCON_APARTA = (-40.0, -250.0), 30.0, 86.0
# El hacha, clavada en la cara de arriba del tocón donde es casi plana, en (-16, -12) a 45 d (medido en su malla): la
# hoja entra 4 d y el mango sube 25° hacia afuera, de perfil para la toma de lejos. En el marco del tocón, sin su giro:
# su origen, cuánto gira y cuánto se inclina alrededor de su x (90° más lo que sube el mango).
HACHA_EN, HACHA_GIRO, HACHA_INCLINA = (-34.06, -24.65, 60.8), 125.0, 115.0
HACHA_CLAVA = (-16.0, -12.0, 45.0)
POSTE_LENA = ((-50.0, 95.0), 4.5, 150.0)   # el poste de la cuarta esquina: 7,2 cm (el de la ficha del fugitivo), 1,2 m
FUGITIVO_ALTO = 70.0              # el fugitivo, en el poste
ESQUINA_SALE = (22.0, 30.0, 52.0)  # la cuarta esquina de la lona, tirada: lo que sale en x y en y de la pila, y su alto
ARBOL_LENA, ARBOL_LENA_R = (270.0, 140.0), 22.0
RAMA_ALTO, RAMA_LARGO, RAMA_R, RAMA_SUBE = 3 * U.M, 330.0, (5.5, 2.0), 8.0   # la rama sale hacia -x, subiendo
CUELGA = {"espanol": 120.0, "braza": 200.0}    # de la corteza del árbol a donde pasa cada cuerda, a lo largo de la rama
TRONCO_10 = (6.25, 137.5)         # el tronco del as de guía español: 10 cm, 1,1 m
TRONCO_15 = (9.4, 125.0)          # el del arnés de hombre: 15 cm, 1 m
TRONCO_DISPAREJO = ((7.5, 4.4), 125.0)   # el de la silla de bombero: de 12 cm a 7, 1 m
ATADO = (4.5, 52.5)               # el atado de leña menuda: 7,2 cm (el poste de la ficha de la vuelta de braza), 42 cm
TRONCO_15_EN, TRONCO_DISPAREJO_EN = (130.0, -110.0), (60.0, 320.0)   # el disparejo, no detrás del poste: se veían en cruz
LENA_ESTILO = "real"              # las cuerdas de la leña
ALZA = 1.0                        # lo que se alza la punta de un tronco que tiene una vuelta o una gaza: la cuerda de 8 mm
TIRA_LEJOS = 110.0                # de debajo de la rama a donde llega a la tierra el otro lado de cada cuerda


def rama(nombre: str, arbol: Objeto, alto: float, largo: float, r, sube: float, hacia: float) -> Objeto:
    """Una rama que sale del tronco del árbol a la altura `alto` hacia `hacia` (grados desde x), subiendo `sube` grados:
    de `a`, en el eje del tronco, a `b`, con el radio de r[0] (donde sale de la corteza) a r[1] (la punta). Choca una
    revolución."""
    T = U.Tronco(arbol.datos)
    cx, cy = (float(v) for v in T.eje(alto))
    g, s = math.radians(hacia), math.radians(sube)
    u = np.array([math.cos(g) * math.cos(s), math.sin(g) * math.cos(s), math.sin(s)])
    a = np.array([cx, cy, alto])
    sale = float(arbol.datos["r"])
    b = a + (sale + largo) * u
    perfil = [[float(r[0]), sale], [float(r[1]), sale + largo]]
    return Objeto(nombre, "rama", {"a": a.tolist(), "b": b.tolist(), "r": [float(r[0]), float(r[1])], "sale": sale},
                  Choque("revolucion", {"perfil": perfil, "origen": a.tolist(), "eje": u.tolist()}))


def en_la_rama(d: dict, s: float) -> tuple[np.ndarray, float, np.ndarray]:
    """El punto del eje de la rama `d` a `s` d de la corteza del árbol, su radio ahí y su eje (unitario)."""
    a, b = np.asarray(d["a"], float), np.asarray(d["b"], float)
    u = U._unitario(b - a)
    L = float(np.linalg.norm(b - a)) - d["sale"]
    if "perfil" in d:                                   # la rama alta (`rama_alta`): se adelgaza a su manera
        P = np.asarray(d["perfil"], float)
        return a + (d["sale"] + s) * u, float(np.interp(s, P[:, 0], P[:, 1])), u
    t = min(max(s / L, 0.0), 1.0)
    return a + (d["sale"] + s) * u, d["r"][0] + (d["r"][1] - d["r"][0]) * t, u


def rama_alta(nombre: str, arbol: Objeto, alto: float, sube: float, hacia: float) -> Objeto:
    """La rama alta del árbol de los tendederos (Gabriel, 7 dic: más gruesa en la base, que se adelgace, con algo de
    curva y de nudos): sale del tronco a `alto` hacia `hacia`, subiendo `sube` grados, gruesa en la corteza
    (RAMA_ALTA) y más delgada cada vez. Es recta hasta `b`, donde pasa la cuerda y choca (una revolución de su
    perfil); de ahí la punta se curva hacia arriba y de lado (`punta`), sin choque. Trae dónde van sus nudos (los
    muñones de ramitas viejas, lejos de la cuerda) y sus ramitas, para render/blender/lugares.py."""
    largo, recta, (r0, r1), forma = RAMA_ALTA
    T = U.Tronco(arbol.datos)
    cx, cy = (float(v) for v in T.eje(alto))
    g, e = math.radians(hacia), math.radians(sube)
    u = np.array([math.cos(g) * math.cos(e), math.sin(g) * math.cos(e), math.sin(e)])
    a = np.array([cx, cy, alto])
    sale = float(arbol.datos["r"])
    b = a + (sale + recta) * u
    s_ = np.linspace(0.0, largo, 61)
    perfil = np.column_stack([s_, r1 + (r0 - r1) * (1.0 - s_ / largo) ** forma])
    # La punta: la dirección gira de a poco hacia arriba y de lado, con una onda.
    sube_mas, tuerce = (math.radians(x) for x in RAMA_ALTA_CURVA)
    punta, p = [b], b.copy()
    for si in np.arange(recta + 2.0, largo + 1e-6, 2.0):
        t = (si - recta) / (largo - recta)
        gi = g + tuerce * t + math.radians(4.0) * math.sin(3 * math.pi * t)
        ei = e + sube_mas * t ** 1.3
        p = p + 2.0 * np.array([math.cos(gi) * math.cos(ei), math.sin(gi) * math.cos(ei), math.sin(ei)])
        punta.append(p.copy())
    recto = np.vstack([perfil[perfil[:, 0] < recta - 1e-9], [recta, np.interp(recta, *perfil.T)]])
    return Objeto(nombre, "rama", {"a": a.tolist(), "b": b.tolist(), "r": [float(r0), float(np.interp(recta, *perfil.T))],
                                   "sale": sale, "perfil": perfil.tolist(), "punta": np.asarray(punta).tolist(),
                                   "nudos": [list(x) for x in RAMA_NUDOS], "ramitas": [list(x) for x in RAMA_RAMITAS]},
                  Choque("revolucion", {"perfil": [[float(r), sale + float(si)] for si, r in recto],
                                        "origen": a.tolist(), "eje": u.tolist()}))


def tronco(nombre: str, centro, r, largo: float, hacia: float, semilla: int, alza=(0.0, 0.0)) -> Objeto:
    """Un tronco con corteza acostado en la tierra, con su centro en `centro` (en planta) y a lo largo de `hacia` (grados
    desde x): de radio r[0] en `a` a r[1] en `b` (uno disparejo), con las testas aserradas. `alza`: lo que queda alzada
    cada punta, apoyada en la cuerda que pasa por debajo. Choca una revolución."""
    r0, r1 = (float(r), float(r)) if np.isscalar(r) else (float(r[0]), float(r[1]))
    g = math.radians(hacia)
    w = np.array([math.cos(g), math.sin(g), 0.0])
    c = np.array([centro[0], centro[1], 0.0])
    a, b = c - largo / 2 * w + [0.0, 0.0, r0 + alza[0]], c + largo / 2 * w + [0.0, 0.0, r1 + alza[1]]
    u = U._unitario(b - a)
    return Objeto(nombre, "tronco", {"a": a.tolist(), "b": b.tolist(), "r": [r0, r1], "semilla": int(semilla)},
                  Choque("revolucion", {"perfil": [[r0, 0.0], [r1, float(np.linalg.norm(b - a))]], "origen": a.tolist(),
                                        "eje": u.tolist()}))


def en_el_tronco(d: dict, s: float) -> tuple[np.ndarray, float, np.ndarray]:
    """El punto del eje del tronco `d` a `s` d de su punta `a`, su radio ahí y su eje (unitario)."""
    a, b = np.asarray(d["a"], float), np.asarray(d["b"], float)
    L = float(np.linalg.norm(b - a))
    t = min(max(s / L, 0.0), 1.0)
    return a + t * (b - a), d["r"][0] + (d["r"][1] - d["r"][0]) * t, (b - a) / L


def atado(nombre: str, centro, r: float, largo: float, hacia: float, semilla: int, alza: float = 0.0) -> Objeto:
    """El atado de leña menuda acostado: palitos con corteza de 1,5 a 2,1 cm, juntos en un cilindro de radio r (el que
    choca), cada uno un poco más largo o más corto y apenas torcido. `alza`, como en `tronco`."""
    rng = np.random.default_rng((431, 61, semilla))
    g = math.radians(hacia)
    w = np.array([math.cos(g), math.sin(g), 0.0])
    c = np.array([centro[0], centro[1], r + alza])
    palitos = [(0.0, 0.0, rng.uniform(1.0, 1.3))]
    for k, (n, rad) in enumerate(((6, 2.15), (11, 3.45))):
        for j in range(n):
            q = 2 * math.pi * (j + rng.uniform(-0.12, 0.12) + 0.5 * k) / n
            palitos.append((rad * math.cos(q), rad * math.sin(q), rng.uniform(0.95, 1.1 if k else 1.25)))
    datos = [{"u": float(x), "v": float(y), "r": float(rr), "antes": float(rng.uniform(-3.0, 4.0)),
              "despues": float(rng.uniform(-3.0, 4.0)), "tuerce": float(rng.uniform(-0.6, 0.6))}
             for x, y, rr in palitos]
    a, b = c - largo / 2 * w, c + largo / 2 * w
    return Objeto(nombre, "atado", {"a": a.tolist(), "b": b.tolist(), "r": float(r), "palitos": datos,
                                    "semilla": int(semilla)},
                  Choque("cilindro", {"centro": c.tolist(), "eje": w.tolist(), "radio": float(r), "largo": float(largo)}))


def pila(nombre: str, centro, medidas, semilla: int = 5, suelta: bool = False) -> Objeto:
    """La pila de leña partida: hileras de mitades y cuartos de troncos de 13 a 20 cm, acostados de través (a lo largo
    de y), cada uno con su corteza, sus caras partidas y sus testas. Choca su caja. `suelta`: sin lona, a la vista; sus
    pedazos son los de `malla_lena_suelta`."""
    L, A, H = medidas
    cx, cy = centro
    datos = {"centro": [float(cx), float(cy)], "medidas": [L, A, H], "semilla": int(semilla)}
    if suelta:
        datos["suelta"] = True
    return Objeto(nombre, "pila", datos,
                  Choque("extrusion", {"contorno": [[-L / 2, 0.0], [L / 2, 0.0], [L / 2, H], [-L / 2, H]],
                                       "origen": [float(cx), float(cy), 0.0], "eje_u": [1.0, 0.0, 0.0],
                                       "eje_v": [0.0, 0.0, 1.0], "eje_w": [0.0, 1.0, 0.0], "w0": -A / 2, "w1": A / 2}))


def malla_pila(d: dict, arco_n: int = 13) -> dict:
    """La malla de la pila `d`: cada pedazo es un sector de un círculo (la mitad o un cuarto de un tronco) extruido a lo
    largo de y. `material`: 0 la corteza, 1 lo partido, 2 las testas. La corteza es una tira con sus vértices
    compartidos (se ve redonda); lo partido y las testas, caras aparte (con canto). La uv va en d: alrededor y a lo largo
    en los costados, y desde la médula, sobre el diámetro, en las testas (como las puntas de los palos). Suelta, la de
    `malla_lena_suelta`."""
    if d.get("suelta"):
        return malla_lena_suelta(d)
    L, A, H = d["medidas"]
    cx, cy = d["centro"]
    rng = np.random.default_rng((431, 71, d["semilla"]))
    V, F, uv, mat = [], [], [], []

    def caras(puntos, coords, quads, m):
        base = sum(len(v) for v in V)
        V.append(np.asarray(puntos, float))
        uv.append(np.asarray(coords, float))
        F.append(np.asarray(quads, int) + base)
        mat.extend([m] * len(quads))

    # Las hileras, de 14 a 19 d, llevadas a que llenen el alto entero: la lona se apoya en la de arriba.
    altos = []
    while sum(altos) < H - 8.0:
        altos.append(rng.uniform(14.0, 19.0))
    altos = np.asarray(altos) * H / sum(altos)
    z = 0.0
    for alto in altos:
        x = -L / 2
        while x < L / 2 - 6.0:
            ancho = min(rng.uniform(15.0, 22.0), L / 2 - x)
            R = rng.uniform(0.95, 1.1) * max(ancho, alto) / (2 if rng.uniform() < 0.5 else 1.35)
            abre = math.pi / 2 if R > 0.75 * max(ancho, alto) else math.pi
            gira = rng.uniform(0, 2 * math.pi)
            # En las puntas de la hilera, la corteza hacia afuera: de lado, la pila no parece de tablas.
            if x <= -L / 2 + 1e-9 or x + ancho >= L / 2 - 6.0:
                gira = (math.pi if x <= -L / 2 + 1e-9 else 0.0) - abre / 2 + rng.uniform(-0.25, 0.25)
            q = gira + np.linspace(0, abre, arco_n)
            seccion = np.vstack([[0.0, 0.0], np.column_stack([np.cos(q), np.sin(q)]) * R])
            seccion -= (seccion.min(0) + seccion.max(0)) / 2
            seccion *= min(ancho / np.ptp(seccion[:, 0]), alto / np.ptp(seccion[:, 1]), 1.0) * 0.97
            seccion += [x + ancho / 2, z + alto / 2]
            # Cada pedazo, un poco más corto que el ancho de la pila, sin salir de su caja: así no atraviesa la lona.
            y0, y1 = cy - A / 2 + rng.uniform(0.0, 4.0), cy + A / 2 - rng.uniform(0.0, 4.0)
            arco = seccion[1:]
            s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(arco, axis=0), axis=1))]
            # La corteza: la tira del arco, de y0 a y1.
            k = np.arange(len(arco) - 1)
            caras([[cx + a[0], yy, a[1]] for yy in (y0, y1) for a in arco], [[si, yy] for yy in (y0, y1) for si in s],
                  np.stack([k, k + 1, k + 1 + len(arco), k + len(arco)], -1), 0)
            # Lo partido: las dos caras de la médula al arco.
            for a_, b_ in ((seccion[0], arco[0]), (arco[-1], seccion[0])):
                lado = float(np.linalg.norm(b_ - a_))
                caras([[cx + a_[0], y0, a_[1]], [cx + b_[0], y0, b_[1]], [cx + b_[0], y1, b_[1]], [cx + a_[0], y1, a_[1]]],
                      [[0.0, y0], [lado, y0], [lado, y1], [0.0, y1]], [[0, 1, 2, 3]], 1)
            # Las testas: un abanico desde el centro del pedazo, en cuadriláteros con un lado de largo cero.
            centro_, pm, n = seccion.mean(0), seccion[0], len(seccion)
            for yy, adelante in ((y0, True), (y1, False)):
                pts, cs, qs = [], [], []
                for i_ in range(n):
                    p_, s_ = seccion[i_], seccion[(i_ + 1) % n]
                    tri = [centro_, p_, s_, s_] if adelante else [centro_, s_, p_, p_]
                    qs.append([len(pts), len(pts) + 1, len(pts) + 2, len(pts) + 3])
                    pts += [[cx + t_[0], yy, t_[1]] for t_ in tri]
                    cs += [(t_ - pm) / (2 * R) for t_ in tri]
                caras(pts, cs, qs, 2)
            x += ancho
        z += alto
    return {"V": np.vstack(V), "F": np.vstack(F), "uv": np.vstack(uv), "material": np.array(mat, np.int32)}


# La leña suelta, a la vista (la pila chica del fogón; Gabriel, 7 dic: la de antes «parece de bloques de juguete»).
LENA_PEDAZOS = ((0.2, math.pi, (7.5, 10.0)), (0.25, 2 * math.pi / 3, (9.0, 11.5)), (0.35, math.pi / 2, (10.0, 12.5)),
                (0.2, math.pi / 3, (12.0, 15.0)))
#   cómo se parte un tronco: lo que sale de cada pedazo (mitades, tercios, cuartos y sextos), el ángulo de su cuña y el
#   radio del tronco del que sale (d; de 12 a 24 cm)
LENA_ANILLOS = 14             # los anillos de cada pedazo, a lo largo
LENA_FIBRA = (0.6, 3.0, 12.0)   # d: lo hondo de las fibras de lo partido, lo que hay de una a otra al través y a lo largo
LENA_TORCIDA = (0.06, 0.035, 0.5)   # lo que se tuerce cada pedazo: su sección, en la vuelta (por su radio) y a lo largo,
                                    # y su eje, en d
LENA_TESTA_SESGO = 5.0        # grados: lo más que se tuerce el corte de la sierra en cada punta
LENA_HUECO = (0.2, 1.4)       # d: lo que queda entre dos pedazos de una hilera


def _fbm(x, y, semilla: int, octavas: int = 3) -> np.ndarray:
    """Un ruido suave hecho de senos, de -1 a 1 más o menos, en x y y (cada uno en sus unidades)."""
    r = np.random.default_rng(semilla)
    total, amp = 0.0, 1.0
    for o in range(octavas):
        for _ in range(3):
            fx, fy, ph = r.normal(0, 2.0 ** o), r.normal(0, 2.0 ** o), r.uniform(0, 2 * math.pi)
            total = total + amp * np.sin(fx * x + fy * y + ph) / 3
        amp *= 0.5
    return total


def _seccion_partida(rng) -> tuple[list, float]:
    """La sección de un pedazo de leña partida, con la médula en el origen: [(puntos, material)] en orden, contra las
    agujas del reloj (la corteza, 0; lo partido, 1), y el radio del tronco. La corteza es un arco apenas desparejo; lo
    partido va de la corteza hacia la médula, en zigzag y combado, y la punta de la cuña, quebrada."""
    k = rng.choice(len(LENA_PEDAZOS), p=[x[0] for x in LENA_PEDAZOS])
    _, cuna, (r0, r1) = LENA_PEDAZOS[k]
    R = float(rng.uniform(r0, r1))
    cuna *= float(rng.uniform(0.88, 1.1))
    semilla = int(rng.integers(1 << 30))
    q = np.linspace(-cuna / 2, cuna / 2, 15)
    rr = R * (1 + 0.05 * _fbm(q * 3, 0.0, semilla))
    arco = np.column_stack([rr * np.cos(q), rr * np.sin(q)])
    partes = [(arco, 0)]

    def raja(a, b, n, sem):
        t = np.linspace(0.0, 1.0, n)
        P = a + t[:, None] * (b - a)
        nrm = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a)
        comba = rng.uniform(-0.1, 0.1) * R * np.sin(math.pi * t)
        zig = 0.05 * R * _fbm(t * 9.0, 0.0, sem)
        zig[[0, -1]] = 0.0
        return P + (comba + zig)[:, None] * nrm

    if cuna > 0.85 * math.pi:
        # Una mitad: una sola cara partida, de punta a punta del arco, que pasa cerca de la médula.
        partes.append((raja(arco[-1], arco[0], 11, semilla + 1), 1))
    else:
        punta = R * float(rng.uniform(0.06, 0.2))
        a = np.array([math.cos(cuna / 2), math.sin(cuna / 2)]) * punta
        b = np.array([math.cos(-cuna / 2), math.sin(-cuna / 2)]) * punta
        partes.append((raja(arco[-1], a, 8, semilla + 1), 1))
        partes.append((np.array([a, (a + b) / 2 * 0.8, b]), 1))
        partes.append((raja(b, arco[0], 8, semilla + 2), 1))
    return partes, R


def _apoyos(contorno: np.ndarray, rng) -> float:
    """El giro (radianes) que deja la sección acostada sobre uno de los lados de su casco (los largos, más seguido)."""
    from scipy.spatial import ConvexHull
    h = ConvexHull(contorno)
    lados = [(contorno[i], contorno[j]) for i, j in zip(h.vertices, np.roll(h.vertices, -1))]
    largos = np.array([np.linalg.norm(b - a) for a, b in lados])
    a, b = lados[int(rng.choice(len(lados), p=largos ** 2 / (largos ** 2).sum()))]
    ang = math.atan2(*(b - a)[::-1])
    return -ang          # el lado, en horizontal; el casco va contra las agujas, así que queda abajo


def malla_lena_suelta(d: dict) -> dict:
    """La pila chica de leña partida, a la vista: pedazos de mitades, tercios, cuartos y sextos de troncos de 12 a
    24 cm, cada uno con su sección (`_seccion_partida`), un poco torcido y de su largo, con las caras partidas en
    fibras y las testas cortadas un poco sesgadas. Se acuestan de a uno, en hileras de izquierda a derecha, cada uno
    sobre uno de sus lados (`_apoyos`), en lo más alto de lo que tiene debajo. `material`: 0 la corteza, 1 lo partido
    y 2 las testas; `azar`, de 0 a 1, uno por pedazo. La uv, como en `malla_pila`, empieza en otro lugar en cada uno."""
    L, A, H = d["medidas"]
    cx, cy = d["centro"]
    rng = np.random.default_rng((431, 72, d["semilla"]))
    V, F, uv, mat, azar = [], [], [], [], []
    paso = 0.25
    xs = np.arange(-L / 2, L / 2 + paso, paso)
    tope = np.zeros_like(xs)                    # lo más alto de lo que ya está, en cada x
    hondo, al_traves, a_lo_largo = LENA_FIBRA

    def caras(puntos, coords, quads, m, a):
        base = sum(len(v) for v in V)
        V.append(np.asarray(puntos, float))
        uv.append(np.asarray(coords, float))
        F.append(np.asarray(quads, int) + base)
        mat.extend([m] * len(quads))
        azar.append(np.full(len(puntos), a))

    def pedazo(partes, R, giro, x0, z0, y0, y1, gira_z):
        """Un pedazo: la sección girada `giro` y corrida a (x0, z0), de y0 a y1, con su eje girado `gira_z`."""
        a_ = float(rng.uniform())
        sem = int(rng.integers(1 << 30))
        du, dv = rng.uniform(0.0, 125.0, 2)
        c, s_ = math.cos(giro), math.sin(giro)
        G = np.array([[c, -s_], [s_, c]])
        ys = np.linspace(y0, y1, LENA_ANILLOS)
        t = (ys - y0) / (y1 - y0)
        tq, tr, te = LENA_TORCIDA
        escala = 1 + tq * _fbm(t * 3.0, 0.0, sem + 1)
        tuerce = tr * _fbm(t * 2.0, 1.0, sem + 2)
        eje = np.column_stack([te * _fbm(t * 2.5, 2.0, sem + 3), te * _fbm(t * 2.5, 3.0, sem + 4)])
        sesgo = np.radians(rng.uniform(-LENA_TESTA_SESGO, LENA_TESTA_SESGO, (2, 2)))
        yc = (ys[0] + ys[-1]) / 2
        cz, sz = math.cos(gira_z), math.sin(gira_z)

        def lugar(P2, k):
            """Los puntos P2 de la sección (sin girar) en el anillo k, en el lugar."""
            ct, st = math.cos(tuerce[k]), math.sin(tuerce[k])
            Q = P2 * escala[k] @ np.array([[ct, -st], [st, ct]]).T @ G.T + eje[k] + [x0, z0]
            y = np.full(len(Q), ys[k])
            if k in (0, LENA_ANILLOS - 1):
                sx, sz_ = sesgo[0 if k == 0 else 1]
                y = y + math.tan(sx) * (Q[:, 0] - x0) + math.tan(sz_) * (Q[:, 1] - z0)
            X = Q[:, 0] - x0
            return np.column_stack([cx + x0 + cz * X - sz * (y - yc), yc + sz * X + cz * (y - yc), Q[:, 1]])

        # Los costados: cada parte, su tira (sus vértices, aparte: con canto entre la corteza y lo partido). Lo partido
        # va en fibras: hondas al través y largas a lo largo.
        bordes = {0: [], LENA_ANILLOS - 1: []}
        for j, (P2, m) in enumerate(partes):
            n = len(P2)
            seg = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P2, axis=0), axis=1))]
            anillos = []
            for k in range(LENA_ANILLOS):
                Pk = P2
                if m == 1:
                    tg = np.gradient(P2, axis=0)
                    nrm = np.column_stack([tg[:, 1], -tg[:, 0]]) / np.linalg.norm(tg, axis=1)[:, None]
                    f = hondo * _fbm(seg / al_traves * 2 * math.pi, ys[k] / a_lo_largo * 2 * math.pi, sem + 10 + j)
                    f[[0, -1]] = 0.0
                    Pk = P2 + f[:, None] * nrm
                if k in bordes:
                    bordes[k].append(Pk[:-1])
                anillos.append(lugar(Pk, k))
            i = np.arange(n - 1)
            quads = [np.stack([k * n + i, (k + 1) * n + i, (k + 1) * n + i + 1, k * n + i + 1], -1)
                     for k in range(LENA_ANILLOS - 1)]
            coords = [[du + sg, dv + yy] for yy in ys for sg in seg]
            caras(np.vstack(anillos), coords, np.vstack(quads), m, a_)
        # Las testas: un abanico desde el centro de la sección, en cuadriláteros con un lado de largo cero; la uv, desde
        # la médula, en diámetros.
        for k, afuera in ((0, True), (LENA_ANILLOS - 1, False)):
            borde = np.vstack(bordes[k])
            plano = np.vstack([borde, borde.mean(axis=0)])
            Pk = lugar(plano, k)
            n = len(borde)
            pts, cs, qs = [], [], []
            for i_ in range(n):
                p_, s_i = i_, (i_ + 1) % n
                tri = [n, p_, s_i, s_i] if afuera else [n, s_i, p_, p_]
                qs.append([len(pts), len(pts) + 1, len(pts) + 2, len(pts) + 3])
                pts += [Pk[x] for x in tri]
                cs += [plano[x] / (2 * R) for x in tri]
            caras(pts, cs, qs, 2, a_)

    hilera = 0
    while tope.mean() < H - 10.0 and hilera < 6:
        x = -L / 2 + rng.uniform(0.0, 3.0)
        while True:
            partes, R = _seccion_partida(rng)
            contorno = np.vstack([P2[:-1] for P2, _ in partes])
            giro = _apoyos(contorno, rng) + (rng.uniform(-0.12, 0.12) if hilera else 0.0)
            c, s_ = math.cos(giro), math.sin(giro)
            Q = contorno @ np.array([[c, -s_], [s_, c]]).T * (1 + LENA_TORCIDA[0])
            largo = float(rng.uniform(A - 6.0, A - 1.0))
            gira_z = math.radians(rng.uniform(-1.5, 1.5))
            sale = largo / 2 * abs(math.tan(gira_z)) + LENA_TORCIDA[2]
            ancho = np.ptp(Q[:, 0]) + 2 * sale
            if x + ancho > L / 2:
                break
            x0 = x + sale - Q[:, 0].min()
            # Lo de abajo del pedazo en cada x que ocupa, y donde se apoya: en lo más alto de lo que tiene debajo.
            dentro = (xs >= x) & (xs <= x + ancho)
            abajo = np.full(dentro.sum(), np.inf)
            Qd = np.vstack([Q, Q[:1]])
            for a, b in zip(Qd[:-1], Qd[1:]):
                lo, hi = sorted((a[0], b[0]))
                for idx in np.nonzero((xs[dentro] - x0 >= lo - sale) & (xs[dentro] - x0 <= hi + sale))[0]:
                    xx = np.clip(xs[dentro][idx] - x0, lo, hi)
                    zz = a[1] + (b[1] - a[1]) * ((xx - a[0]) / (b[0] - a[0]) if b[0] != a[0] else 0.0)
                    abajo[idx] = min(abajo[idx], zz)
            z0 = float(np.max(tope[dentro] - abajo)) + LENA_TORCIDA[2]
            if z0 + Q[:, 1].max() > H + 2.0:
                x += ancho + rng.uniform(*LENA_HUECO)
                continue
            y0 = cy - A / 2 + rng.uniform(0.0, A - largo)
            pedazo(partes, R, giro, x0, z0, y0, y0 + largo, gira_z)
            tope[dentro] = np.maximum(tope[dentro], z0 + Q[:, 1].max())
            x += ancho + rng.uniform(*LENA_HUECO)
        hilera += 1
    return {"V": np.vstack(V), "F": np.vstack(F), "uv": np.vstack(uv), "material": np.array(mat, np.int32),
            "azar": np.concatenate(azar).astype(np.float32)}


def _resortes(nx: int, ny: int) -> list:
    """Los resortes de una tela de nx × ny vértices (los estructurales, los de cizalla y los de doblez), en grupos
    donde ningún vértice está dos veces: cada grupo se resuelve entero de una vez. [(I, J, rigidez)]."""
    idx = np.arange(nx * ny).reshape(nx, ny)
    fila, col = np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij")
    grupos = []
    for a, b, clave, k in ((idx[:-1, :], idx[1:, :], fila[:-1, :] % 2, 1.0),
                           (idx[:, :-1], idx[:, 1:], col[:, :-1] % 2, 1.0),
                           (idx[:-1, :-1], idx[1:, 1:], fila[:-1, :-1] % 2, 1.0),
                           (idx[1:, :-1], idx[:-1, 1:], fila[:-1, 1:] % 2, 1.0),
                           (idx[:-2, :], idx[2:, :], (fila[:-2, :] % 4) // 2, 0.3),
                           (idx[:, :-2], idx[:, 2:], (col[:, :-2] % 4) // 2, 0.3)):
        for g in (0, 1):
            m = clave == g
            grupos.append((a[m], b[m], k))
    return grupos


ASIENTA = 150          # los últimos pasos de la lona, quieta
CANTO = 2.5            # d: lo redondo de los cantos de la caja de la pila, para la lona: con filo, la estiraba


def _fuera_de_la_caja(P: np.ndarray, caja: tuple, mover) -> None:
    """Saca de la caja de cantos redondos `caja` (centro, mitades, radio del canto) los puntos de P que se pueden
    `mover`, por la normal de su superficie."""
    c, mitad, r = caja
    d = P - c
    s = np.where(d < 0, -1.0, 1.0)
    q = np.abs(d) - (mitad - r)
    fuera = np.maximum(q, 0.0)
    nf = np.linalg.norm(fuera, axis=1)
    dist = nf + np.minimum(q.max(1), 0.0) - r
    malo = (dist < 0) & mover
    if not malo.any():
        return
    g = fuera / np.maximum(nf, 1e-9)[:, None]
    hondo = nf <= 1e-9
    g[hondo] = 0.0
    g[hondo, q[hondo].argmax(1)] = 1.0
    P[malo] -= (dist[malo, None] * s[malo]) * g[malo]


def lona_sobre_la_pila(pila_: dict, esquina, pasos: int = 650, n: tuple = (41, 31), vueltas: int = 8) -> dict:
    """La lona quieta sobre la pila: una tela de LONA_PILA con resortes, que cae con su peso (numpy), apretada contra lo
    de arriba de la pila por las tres piedras, con la cuarta esquina tirada a `esquina` y sin entrar en la pila ni en la
    tierra. Da los vértices, los cuadriláteros, la uv (en d) y dónde van las piedras."""
    L, A, H = pila_["medidas"]
    cx, cy = pila_["centro"]
    nx, ny = n
    W, D = LONA_PILA
    u, v = np.meshgrid(np.linspace(-W / 2, W / 2, nx), np.linspace(-D / 2, D / 2, ny), indexing="ij")
    P = np.stack([cx + u, cy + v, np.full(u.shape, H + 1.0)], -1).reshape(-1, 3)
    uv = np.stack([u + W / 2, v + D / 2], -1).reshape(-1, 2)
    idx = np.arange(nx * ny).reshape(nx, ny)
    grupos = [(I, J, k, np.linalg.norm(P[I] - P[J], axis=1)) for I, J, k in _resortes(nx, ny)]
    # Cada piedra, en el vértice de la tela más cerca de donde va: así no la estira.
    cerca = [int(np.argmin(np.hypot(P[:, 0] - cx - sx * (L / 2 - PIEDRA_ADENTRO), P[:, 1] - cy - sy * (A / 2 - PIEDRA_ADENTRO))))
             for sx, sy in ((-1, -1), (-1, 1), (1, -1))]
    piedras = [np.array([P[k, 0], P[k, 1], H + 0.6]) for k in cerca]
    fijos = dict(zip(cerca, piedras))
    fijos[int(idx[-1, -1])] = np.asarray(esquina, float)
    fi = np.array(list(fijos))
    fp = np.array([fijos[k] for k in fi])
    libre = np.ones(len(P))
    libre[fi] = 0.0
    caja = (np.array([cx, cy, H / 2]), np.array([L / 2, A / 2, H / 2]) + 0.8, CANTO)
    inicio = P[fi].copy()
    antes = P.copy()
    g = np.array([0.0, 0.0, -0.2])
    for paso in range(pasos):
        # Al final, quieta, con poco peso y mucho freno: así los resortes le devuelven su largo.
        quieta = paso >= pasos - ASIENTA
        Pn = P + (0.5 if quieta else 0.96) * (P - antes) + (0.1 if quieta else 1.0) * g * libre[:, None]
        antes, P = P, Pn
        P[fi] = inicio + min(1.0, (paso + 1) / 80) * (fp - inicio)
        for _ in range(vueltas):
            for I, J, k, largo in grupos:
                d = P[J] - P[I]
                dist = np.maximum(np.linalg.norm(d, axis=1), 1e-9)
                wi, wj = libre[I], libre[J]
                s = k * (dist - largo) / dist / np.maximum(wi + wj, 1e-9)
                P[I] += (s * wi)[:, None] * d
                P[J] -= (s * wj)[:, None] * d
            _fuera_de_la_caja(P, caja, libre > 0)
            P[:, 2] = np.maximum(P[:, 2], 0.4)
    a = idx[:-1, :-1].ravel()
    F = np.stack([a, a + ny, a + ny + 1, a + 1], -1)
    return {"V": P, "F": F, "uv": uv, "piedras": [p.tolist() for p in piedras]}


# --- Las cuerdas de la leña
def sobre_la_rama(d: dict, s: float, P0, t0, cola: float = 45.0, lejos: float = TIRA_LEJOS, lado=None) -> np.ndarray:
    """Una cuerda que sube de P0 (saliendo hacia t0), pasa por encima de la rama `d` a `s` d de la corteza del árbol y
    baja del otro lado, tensa y en diagonal, hasta la tierra a `lejos` d de debajo de la rama (así no cae sobre lo que
    está atado), donde sigue `cola` d. Va de P0 a la punta que queda en la tierra. Baja del lado contrario a P0, o de `lado`."""
    C, r, u = en_la_rama(d, s)
    P0 = np.asarray(P0, float)
    h = U._unitario(np.cross(Z, u))
    h = -h if ((P0 - C) @ h > 0 if lado is None else np.asarray(lado, float) @ h < 0) else h    # P0 queda del lado de -h
    n = U._unitario(np.cross(u, h))
    n = -n if n[2] < 0 else n
    f = np.linspace(0.0, math.pi, 31)[:, None]
    arriba = C + (r + 0.5) * (-np.cos(f) * h + np.sin(f) * n)
    sube = _tramo(P0, U._unitario(t0), arriba[0], n, 0.0, 160, mano=25.0)
    suelo = C * [1.0, 1.0, 0.0] + lejos * h + [0.0, 0.0, 0.5]
    baja = U._unitario(suelo - arriba[-1])
    # Lo último de la diagonal se curva hacia la tierra y sigue por ella.
    antes = suelo - 10.0 * baja
    fin = suelo + cola * h
    return _unir(sube, arriba, _linea(arriba[-1], antes, 160), _tramo(antes, baja, suelo + 6.0 * h, h, 0.0, 30, mano=4.0),
                 _linea(suelo + 6.0 * h, fin, 40))


def vuelta_en_tronco(d: dict, s: float, vueltas: float = 2.0, paso: float = 1.2, n: int = 140) -> np.ndarray:
    """Vueltas de una cuerda (de 1 d) alrededor del tronco acostado `d`, a `s` d de su punta `a`: empieza arriba y
    avanza `paso` d por vuelta hacia `b`. Es provisional, como `utileria.vuelta`: la cambia la copia de su nudo."""
    _, _, w = en_el_tronco(d, s)
    h = U._unitario(np.cross(Z, w))
    arriba_ = np.cross(w, h)
    th = np.linspace(0.0, 2 * math.pi * vueltas, n)
    # Cada punto, con el eje y el radio de donde va: en un tronco disparejo, el eje baja y se adelgaza.
    C, r = (np.array(v) for v in zip(*[en_el_tronco(d, s + q / (2 * math.pi) * paso)[:2] for q in th]))
    return C + (r + 0.5)[:, None] * (np.cos(math.pi / 2 + th)[:, None] * h + np.sin(math.pi / 2 + th)[:, None] * arriba_)


def gaza_en_tronco(d: dict, s: float, p_sale, t_sale, p_entra, t_entra) -> np.ndarray:
    """Una gaza que sale del nudo en `p_sale` (hacia `t_sale`), le da una vuelta al tronco acostado `d` a `s` d de su
    punta `a` y vuelve al nudo en `p_entra` (entrando hacia `t_entra`): la gaza de la ficha, agrandada hasta que rodea el
    tronco. Es provisional: así la deja el motor cuando la agranda (T21e)."""
    anillo = vuelta_en_tronco(d, s - 0.6, 1.0, 1.2, 72)
    t0, t1 = _hacia(anillo, 0, 2), _hacia(anillo, -3, -1)
    return _unir(_tramo(p_sale, t_sale, anillo[0], t0, 0.0, 60, mano=8.0), anillo,
                 _tramo(anillo[-1], t1, p_entra, t_entra, 0.0, 60, mano=8.0))


def partes_de(X, c, R: float, minimo: float = 12.0) -> list:
    """La cuerda de una copia partida en lo de adentro de la esfera de radio R alrededor de c (el nudo, con las salidas
    cortas) y lo de afuera: las «gaza» salen y vuelven, y las «punta» son el principio y el fin. [(i0, i1, tipo)]."""
    X = np.asarray(X, float)
    fuera = np.linalg.norm(X - c, axis=1) >= R
    partes, i = [], 0
    while i < len(X):
        j = i
        while j + 1 < len(X) and fuera[j + 1] == fuera[i]:
            j += 1
        largo = float(np.linalg.norm(np.diff(X[i:j + 1], axis=0), axis=1).sum())
        tipo = ("punta" if i == 0 or j == len(X) - 1 else "gaza" if largo > minimo else "nudo") if fuera[i] else "nudo"
        if partes and tipo == "nudo" and partes[-1][2] == "nudo":
            partes[-1][1] = j
        else:
            partes.append([i, j, tipo])
        i = j + 1
    return partes


def _plano(giro: float, de, a) -> np.ndarray:
    """La matriz que acuesta la ficha en la tierra: gira `giro` grados alrededor de z y lleva el punto `de` (en la
    ficha) a `a`."""
    g = math.radians(giro)
    R = np.array([[math.cos(g), -math.sin(g), 0.0], [math.sin(g), math.cos(g), 0.0], [0.0, 0.0, 1.0]])
    return _matriz(R, np.asarray(a, float) - R @ np.asarray(de, float))


def sobre_el_lomo(M: np.ndarray, d: dict, a) -> np.ndarray:
    """La matriz M de una copia acostada sobre el tronco `d`, inclinada alrededor del punto `a` para que siga el lomo
    del tronco (lo de más arriba de su corteza), que baja si es disparejo o si una punta está alzada."""
    A_, B_ = np.asarray(d["a"], float), np.asarray(d["b"], float)
    e = U._unitario(B_ - A_)
    n = U._unitario(Z - (Z @ e) * e)
    lomo = U._unitario(B_ + d["r"][1] * n - A_ - d["r"][0] * n)
    plano_ = U._unitario(lomo * [1.0, 1.0, 0.0])
    k = np.cross(plano_, lomo)
    s, c = float(np.linalg.norm(k)), float(plano_ @ lomo)
    if s < 1e-9:
        return M
    k = k / s
    K = np.array([[0.0, -k[2], k[1]], [k[2], 0.0, -k[0]], [-k[1], k[0], 0.0]])
    R = np.eye(3) + s * K + (1 - c) * K @ K
    a = np.asarray(a, float)
    return _matriz(R @ M[:3, :3], R @ (M[:3, 3] - a) + a)


def _con_gazas(nombre: str, slug: str, X, h: float, M, troncos: list, puntas, carpeta: Path, estilo: str,
               por_largo: bool = False) -> dict:
    """La copia de un nudo con gazas puesta con la matriz M, con cada gaza agrandada alrededor de su tronco
    (`troncos`: [(datos, s)]: cada gaza va al que le queda más cerca o, con `por_largo`, la más larga al primero) y
    cada punta cambiada por `puntas[k](p, t)`, que da la cuerda desde ese punto del nudo (k = 0 la primera, 1 la
    última)."""
    X = np.asarray(X, float)
    c = nucleo(X)
    R_, t = M[:3, :3], M[:3, 3]
    Y = X @ R_.T + t
    partes = partes_de(X, c, NUDO_R)
    destinos = list(troncos)
    gazas = [(i0, i1) for i0, i1, tipo in partes if tipo == "gaza"]
    largo = {g: float(np.linalg.norm(np.diff(X[g[0]:g[1] + 1], axis=0), axis=1).sum()) for g in gazas}
    de_cada = {g: destinos[k] for k, g in enumerate(sorted(gazas, key=lambda g: -largo[g]))} if por_largo else {}
    tramos = []
    for i0, i1, tipo in partes:
        if tipo == "nudo":
            tramos.append(Y[i0:i1 + 1])
        elif tipo == "gaza":
            if por_largo:
                d, s = de_cada[(i0, i1)]
            else:
                medio = Y[i0:i1 + 1].mean(0)
                k = min(range(len(destinos)), key=lambda k: np.linalg.norm(en_el_tronco(*destinos[k])[0] - medio))
                d, s = destinos.pop(k)
            tramos.append(gaza_en_tronco(d, s, Y[i0 - 1], _hacia(Y, i0 - 3, i0 - 1), Y[i1 + 1], _hacia(Y, i1 + 1, i1 + 3))[1:-1])
        elif i0 == 0:
            tramos.append(puntas[0](Y[i1 + 1], _hacia(Y, i1 + 3, i1 + 1))[::-1][:-1])
        else:
            tramos.append(puntas[1](Y[i0 - 1], _hacia(Y, i0 - 3, i0 - 1))[1:])
    return _malla(nombre, _unir(*tramos), carpeta, 1.0, estilo, h)


NUDO_R = 5.0           # d: la esfera del nudo de una copia con gazas; lo de afuera son sus gazas y sus puntas
CHICOTE = 4.0          # d: lo que queda de una punta corta, afuera de esa esfera


def _corta(p, t) -> np.ndarray:
    return _linea(p, np.asarray(p, float) + CHICOTE * np.asarray(t, float), 12)


def _poner_espanol(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """El as de guía español en el tronco de 10 cm: el nudo arriba del medio del tronco, sus dos gazas agrandadas
    alrededor de sus dos puntas, el firme a la rama y del otro lado a la tierra, y el chicote corto."""
    X, h = U.apretado(slug, aviso=aviso)
    X = _firme_primero(X)
    tr = l.objeto(p["tronco"]).datos
    c = nucleo(X)
    C, r, w = en_el_tronco(tr, float(np.linalg.norm(np.subtract(tr["b"], tr["a"]))) / 2)
    giro = math.degrees(math.atan2(w[1], w[0]))
    sobre = C + [0.0, 0.0, r + 0.5 + c[2] - X[:, 2].min()]
    M = sobre_el_lomo(_plano(giro, c, sobre), tr, sobre)
    L_ = float(np.linalg.norm(np.subtract(tr["b"], tr["a"])))
    rama_ = l.objeto(p["rama"]).datos
    puntas = [lambda q, t: sobre_la_rama(rama_, p["cuelga"], q, t), _corta]
    datos["cuerdas"].append(_con_gazas(nombre, slug, X, h, M, [(tr, 12.0), (tr, L_ - 12.0)], puntas, carpeta,
                                       LENA_ESTILO))
    l.focos[slug] = (M[:3, :3] @ c + M[:3, 3]).tolist()


def _poner_silla(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """La silla de bombero en el tronco disparejo: el nudo arriba del medio, la gaza grande en la punta gruesa y la
    chica en la delgada, y los dos chicotes largos por la tierra, hacia donde se tira."""
    X, h = U.apretado(slug, aviso=aviso)
    tr = l.objeto(p["tronco"]).datos
    c = nucleo(X)
    L_ = float(np.linalg.norm(np.subtract(tr["b"], tr["a"])))
    C, r, w = en_el_tronco(tr, L_ / 2)
    # Las puntas de la ficha salen hacia -y: en la tierra, hacia `p["tira"]`, de través al tronco.
    tira = np.asarray(p["tira"], float)
    giro = math.degrees(math.atan2(tira[0], -tira[1]))
    sobre = C + [0.0, 0.0, r + 0.5 + c[2] - X[:, 2].min()]
    M = sobre_el_lomo(_plano(giro, c, sobre), tr, sobre)

    def larga(q, t):
        # Baja por el costado del tronco en arco, pegada a la corteza, y sigue por la tierra hacia donde se tira.
        q = np.asarray(q, float)
        s = float(np.clip((q - tr["a"]) @ w, 0.0, L_))
        eje, rq, _ = en_el_tronco(tr, s)
        eje = eje + ((q - eje) @ w) * w
        arco = por_la_corteza(eje, w, rq + 0.6, q, tira)
        lado = arco[-1]
        suelo = lado * [1.0, 1.0, 0.0] + 14.0 * tira + [0.0, 0.0, 0.5]
        fin = suelo + p["largo"] * tira
        # La bajada, con el brazo de la curva no más largo que lo que hay hasta la tierra: así no se mete en ella.
        baja = _tramo(lado, -Z, suelo, tira, 0.0, 40, mano=float(np.clip(lado[2] - 0.5, 1.0, 6.0)))
        return _unir(arco, baja, _linea(suelo, fin, 120))
    # La gaza grande, en la punta gruesa (`a`), y la chica en la delgada.
    datos["cuerdas"].append(_con_gazas(nombre, slug, X, h, M, [(tr, 12.0), (tr, L_ - 12.0)], [larga, larga], carpeta,
                                       LENA_ESTILO, por_largo=True))
    l.focos[slug] = (M[:3, :3] @ c + M[:3, 3]).tolist()


def _poner_braza(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """La vuelta de braza en el atado: el poste de la ficha es el atado, acostado, y el firme sube a la rama y baja del
    otro lado. El firme se corta donde deja de tocar el atado."""
    from .anfitrion import Poste
    from .spec import cargar
    X, h = U.apretado(slug, aviso=aviso)
    zc = Poste(cargar(slug).anfitrion).zc
    X = _firme_primero(X)
    toca = np.hypot(X[:, 1], X[:, 2] - zc) < ATADO[0] + 1.5
    X = X[int(np.argmax(toca)):]
    at = l.objeto(p["atado"]).datos
    a, b = np.asarray(at["a"], float), np.asarray(at["b"], float)
    w = U._unitario(b - a)
    medio = (X[:, 0].min() + X[:, 0].max()) / 2
    M = _plano(math.degrees(math.atan2(w[1], w[0])), [medio, 0.0, zc], (a + b) / 2)
    Y = X @ M[:3, :3].T + M[:3, 3]
    rama_ = l.objeto(p["rama"]).datos
    firme = sobre_la_rama(rama_, p["cuelga"], Y[0], _hacia(Y, 3, 0))[::-1]
    datos["cuerdas"].append(_malla(nombre, _unir(firme, Y), carpeta, 1.0, LENA_ESTILO, h))
    l.focos[slug] = (M[:3, :3] @ nucleo(X) + M[:3, 3]).tolist()


def _poner_fugitivo(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """El fugitivo en el poste de la lona: el poste de la ficha es el poste, parado, y las puntas de la ficha (hacia -y)
    van hacia la esquina de la lona. El firme llega a la esquina; el chicote, corto, cuelga."""
    from .anfitrion import Poste
    from .spec import cargar
    X, h = U.apretado(slug, aviso=aviso)
    zc = Poste(cargar(slug).anfitrion).zc
    X = recortar(X, nucleo(X), PRESILLA_ENTRA)
    po = l.objeto(p["poste"]).datos
    T = np.asarray(p["esquina"], float)
    w = U._unitario((T - [po["en"][0], po["en"][1], 0.0]) * [1.0, 1.0, 0.0])
    R = np.column_stack([Z, -w, np.cross(Z, -w)])
    t = np.array([po["en"][0], po["en"][1], p["alto"]]) - zc * R[:, 2]
    Y = X @ R.T + t
    firme = _tramo(T, U._unitario(Y[0] - T), Y[0], _hacia(Y, 0, 3), 2.0, 160, mano=10.0)
    cuelga = _tramo(Y[-1], _hacia(Y, -4, -1), Y[-1] - 18.0 * Z + 2.0 * w, -Z, 0.0, 40, mano=4.0)
    datos["cuerdas"].append(_malla(nombre, _unir(firme, Y, cuelga), carpeta, 1.0, LENA_ESTILO, h))
    l.focos[slug] = (R @ nucleo(X) + t).tolist()


def por_la_corteza(eje, w, radio: float, q, hacia, n: int = 40) -> np.ndarray:
    """De q, arriba de un tronco acostado, a su costado del lado de `hacia` (de través a su eje w, que pasa por `eje`),
    en arco alrededor del eje y llegando a `radio` de él: así una cuerda baja pegada a la corteza sin cortarla."""
    q, eje, w, hacia = (np.asarray(v, float) for v in (q, eje, w, hacia))
    u = U._unitario(hacia - (hacia @ w) * w)
    arriba_ = np.cross(w, u)
    arriba_ = arriba_ if arriba_[2] > 0 else -arriba_
    v = q - eje
    r0 = float(np.hypot(v @ u, v @ arriba_))
    a0 = math.atan2(v @ arriba_, v @ u)
    f = np.linspace(0.0, 1.0, n)[:, None]
    ang, rad = a0 * (1 - f), r0 + (radio - r0) * f
    return eje + (v @ w) * w + rad * (np.cos(ang) * u + np.sin(ang) * arriba_)


def en_la_tierra(v) -> np.ndarray:
    """La dirección v, horizontal."""
    return U._unitario(np.asarray(v, float) * [1.0, 1.0, 0.0])


def _girar_en_la_tierra(sale0, sale1, hacia0, hacia1) -> tuple[float, bool]:
    """El giro (grados, alrededor de z) que deja las dos puntas de una copia acostada, que salen hacia sale0 y sale1,
    lo más cerca de hacia0 y hacia1, o al revés (entonces, True)."""
    ang = lambda v: math.atan2(v[1], v[0])                          # noqa: E731
    mejor = None
    for cambia in (False, True):
        q0, q1 = (hacia1, hacia0) if cambia else (hacia0, hacia1)
        dif = np.array([ang(q0) - ang(sale0), ang(q1) - ang(sale1)])
        phi = math.atan2(np.sin(dif).sum(), np.cos(dif).sum())
        error = float(np.sum(1 - np.cos(dif - phi)))
        if mejor is None or error < mejor[0]:
            mejor = (error, math.degrees(phi), cambia)
    return mejor[1], mejor[2]


def _poner_arnes(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """La cuerda de los tres arneses de hombre, acostada en la tierra: sale del tronco de 15 cm, que rodea dos veces cerca
    de su punta (la vuelta de braza va cuando el tronco tenga su copia: su ficha es en un poste de 7,2 cm), y pasa por
    las tres copias, cada una girada para que sus puntas sigan la cuerda."""
    X, h = U.apretado(slug, aviso=aviso)
    tr = l.objeto(p["tronco"]).datos
    c = nucleo(X)
    sale0, sale1 = U._unitario(X[0] - X[6]), U._unitario(X[-1] - X[-7])
    w = -U._unitario(np.subtract(tr["b"], tr["a"]) * [1.0, 1.0, 0.0])     # de la punta `a` hacia afuera
    giro, cambia = _girar_en_la_tierra(sale0, sale1, -w, w)
    vuelta_ = vuelta_en_tronco(tr, ARNES_VUELTA, 2.25)[::-1]
    # De la vuelta, por el lomo del tronco hasta su punta, y de ahí, pasada la testa, a la tierra.
    C0, r0, eje = en_el_tronco(tr, 0.0)
    arriba_ = U._unitario(Z - (Z @ eje) * eje)
    canto = C0 + (r0 + 0.5) * arriba_
    suelo = canto * [1.0, 1.0, 0.0] + 18.0 * w + [0.0, 0.0, 0.5]
    tramos = [vuelta_, _linea(vuelta_[-1], canto, 40), _tramo(canto, -eje, suelo, w, 0.0, 40, mano=6.0)]
    fin = suelo
    t_fin = w
    base = np.asarray(tr["a"], float) * [1.0, 1.0, 0.0]
    focos = []
    for k, dist in enumerate(p["arneses"]):
        M = _plano(giro, c, base + dist * w + [0.0, 0.0, c[2]])
        Y = X @ M[:3, :3].T + M[:3, 3]
        Y = Y[::-1] if cambia else Y
        # Entre las copias, por la tierra: las tangentes, horizontales, para que la curva no se meta en ella.
        tramos += [_tramo(fin, t_fin, Y[0], en_la_tierra(_hacia(Y, 0, 3)), 0.0, 120, mano=10.0), Y]
        fin, t_fin = Y[-1], en_la_tierra(_hacia(Y, -4, -1))
        focos.append((M[:3, :3] @ c + M[:3, 3]).tolist())
    cola = fin * [1.0, 1.0, 0.0] + 40.0 * w + [0.0, 0.0, 0.5]
    tramos.append(_tramo(fin, t_fin, cola, w, 0.0, 60, mano=8.0))
    datos["cuerdas"].append(_malla(nombre, _unir(*tramos), carpeta, 1.0, LENA_ESTILO, h))
    l.focos[slug] = focos[0]


ARNESES = (110.0, 210.0, 310.0)   # de la punta del tronco de 15 cm a cada arnés, por la tierra
ARNES_VUELTA = 15.0               # de esa punta a la vuelta de la cuerda en el tronco
SILLA_TIRA = ((0.0, 1.0, 0.0), 150.0)   # hacia dónde van los dos chicotes de la silla de bombero, y cuánto
FINOS_LENA = ((-360.0, 300.0), (-200.0, 380.0), 2.0)   # nudos/escenas.py: el suelo fino, lo de las tomas de cerca
LONA_CAE = 4.0                    # lo que la lona sale de la pila cuando cuelga: ahí tampoco crece el pasto


def lena() -> Lugar:
    """La leña: la pila de leña partida (1,5 × 0,6 × 0,8 m) bajo su lona café de 2 × 1,5 m, con piedras en tres
    esquinas y la cuarta en el poste de 7,2 cm con el fugitivo; el árbol con su rama a 3 m, por donde pasan la cuerda
    del as de guía español (al tronco de 10 cm) y la de la vuelta de braza (al atado de leña menuda); el tronco de 15 cm
    con la cuerda de los tres arneses de hombre, y el disparejo (de 12 cm a 7) con la silla de bombero. Las gazas se
    agrandan alrededor de los troncos. Delante de la pila, el tocón de partir leña con el hacha clavada."""
    arbol_ = U.arbol("arbol", ARBOL_LENA, ARBOL_LENA_R, 11)
    rama_ = rama("rama", arbol_, RAMA_ALTO, RAMA_LARGO, RAMA_R, RAMA_SUBE, 180.0)
    Ce = en_la_rama(rama_.datos, CUELGA["espanol"])[0]
    Cb = en_la_rama(rama_.datos, CUELGA["braza"])[0]
    (px, py), pr, palto = POSTE_LENA
    pila_ = pila("pila", PILA_CENTRO, PILA)
    L, A, H = PILA
    esquina = [PILA_CENTRO[0] + L / 2 + ESQUINA_SALE[0], PILA_CENTRO[1] + A / 2 + ESQUINA_SALE[1], ESQUINA_SALE[2]]
    objetos = [arbol_, rama_, U.poste("poste", (px, py), pr, palto), pila_,
               Objeto("lona-pila", "lona-pila", {"color": list(CAFE), "esquina": esquina,
                                                "pila": {"centro": list(PILA_CENTRO), "medidas": list(PILA)}}),
               tronco("tronco-10", Ce[:2], TRONCO_10[0], TRONCO_10[1], 90.0, 3, (ALZA, ALZA)),
               # Alzado solo en la punta de la vuelta, lo justo para que la vuelta entera quede sobre la cuerda.
               tronco("tronco-15", TRONCO_15_EN, TRONCO_15[0], TRONCO_15[1], 90.0, 4,
                      (ALZA * TRONCO_15[1] / (TRONCO_15[1] - ARNES_VUELTA - 3.0), 0.0)),
               tronco("tronco-disparejo", TRONCO_DISPAREJO_EN, TRONCO_DISPAREJO[0], TRONCO_DISPAREJO[1], 0.0, 5,
                      (ALZA, ALZA)),
               atado("atado", Cb[:2], ATADO[0], ATADO[1], 90.0, 6, ALZA),
               modelo("tocon", TOCON, (*TOCON_EN, 0.0), TOCON_GIRO, aparta=TOCON_APARTA),
               modelo("hacha", HACHA, en_el_tocon(HACHA_EN), TOCON_GIRO + HACHA_GIRO, HACHA_INCLINA)]
    l = Lugar("lena", "La leña", objetos, [], focos={}, hierba=[], referencia={}, tomas=[])
    l.nudos = [("espanol", "as-de-guia-espanol", {"tronco": "tronco-10", "rama": "rama", "cuelga": CUELGA["espanol"]}),
               ("braza", "vuelta-de-braza", {"atado": "atado", "rama": "rama", "cuelga": CUELGA["braza"]}),
               ("arnes", "arnes-de-hombre", {"tronco": "tronco-15", "arneses": list(ARNESES)}),
               ("silla", "silla-de-bombero", {"tronco": "tronco-disparejo", "tira": list(SILLA_TIRA[0]),
                                               "largo": SILLA_TIRA[1]}),
               ("fugitivo", "fugitivo", {"poste": "poste", "esquina": esquina, "alto": FUGITIVO_ALTO})]
    t10, t15, td = (l.objeto(n).datos for n in ("tronco-10", "tronco-15", "tronco-disparejo"))
    medio = lambda d: ((np.asarray(d["a"]) + np.asarray(d["b"])) / 2).tolist()          # noqa: E731
    arnes1 = (np.asarray(t15["a"]) * [1.0, 1.0, 0.0] + [0.0, -ARNESES[0], 1.5]).tolist()
    l.focos = {"as-de-guia-espanol": (np.asarray(medio(t10)) + [0.0, 0.0, 2 * TRONCO_10[0]]).tolist(),
               "vuelta-de-braza": medio(l.objeto("atado").datos),
               "arnes-de-hombre": arnes1,
               "silla-de-bombero": (np.asarray(medio(td)) + [0.0, 0.0, 12.0]).tolist(),
               "fugitivo": [px, py, FUGITIVO_ALTO]}
    l.hierba = [(-40.0, 200.0), (210.0, -20.0), (-330.0, 160.0), (40.0, -330.0), (300.0, 300.0)]
    l.referencia = {"pos": (620.0, -560.0, 260.0), "mira": (-30.0, 40.0, 90.0)}
    l.tomas = [
        Toma("lugares-lena", "La leña, de lejos",
             "La pila de leña partida bajo su lona café, con la cuarta esquina en el poste; el árbol con su rama a 3 m y "
             "las dos cuerdas que pasan por ella; los tres troncos y el atado, y el tocón de partir leña con el "
             "hacha.", camara=dict(l.referencia), fov=46.0),
        Toma("lugares-lena-espanol", "El as de guía español en el tronco de 10 cm",
             "La copia del as de guía español apretado de la ficha, arriba del medio del tronco, con sus dos gazas "
             "agrandadas alrededor de sus puntas, y el firme que sube a la rama.",
             cerca={"mira": tuple(np.asarray(medio(t10)) + [0.0, 0.0, 30.0]), "dist": 190.0, "elev": 18.0, "giro": -25.0},
             fov=40.0),
        Toma("lugares-lena-rama", "Las dos cuerdas sobre la rama",
             "La rama de 9 cm que sale del árbol a 3 m: por encima pasan la cuerda del tronco y la del atado, que bajan "
             "del otro lado hasta la tierra.",
             cerca={"mira": tuple((Ce + Cb) / 2), "dist": 260.0, "elev": -12.0, "giro": 35.0}, fov=40.0),
        Toma("lugares-lena-braza", "La vuelta de braza en el atado",
             "La copia de la vuelta de braza apretada de la ficha en el atado de leña menuda (7,2 cm, el poste de la "
             "ficha), con el firme que sube a la rama.",
             cerca={"mira": tuple(np.asarray(l.focos["vuelta-de-braza"]) + [0.0, 0.0, 2.0]), "dist": 85.0, "elev": 28.0,
                    "giro": 20.0}, fov=36.0),
        Toma("lugares-lena-arnes", "Los arneses de hombre en la cuerda del tronco de 15 cm",
             "La cuerda sale del tronco, que rodea dos veces (provisional: la vuelta de braza va cuando el tronco tenga "
             "su copia), y pasa por las tres copias del arnés de hombre, acostadas en la tierra.",
             cerca={"mira": tuple(np.asarray(arnes1) + [0.0, 30.0, 0.0]), "dist": 150.0, "elev": 32.0, "giro": 30.0},
             fov=38.0),
        Toma("lugares-lena-silla", "La silla de bombero en el tronco disparejo",
             "El tronco de 12 cm en una punta y 7 en la otra, con la copia de la silla de bombero arriba del medio, la "
             "gaza grande en la punta gruesa y la chica en la delgada, y los dos chicotes por la tierra.",
             cerca={"mira": tuple(np.asarray(medio(td)) + [0.0, 10.0, 0.0]), "dist": 170.0, "elev": 30.0, "giro": -20.0},
             fov=38.0),
        Toma("lugares-lena-fugitivo", "El fugitivo en el poste de la lona",
             "La copia del fugitivo apretado de la ficha en el poste de 7,2 cm, con el firme hasta la cuarta esquina de "
             "la lona y el chicote que cuelga.",
             camara={"pos": (px + 60.0, py - 185.0, 110.0), "mira": (px - 5.0, py - 10.0, FUGITIVO_ALTO - 8.0)}, fov=36.0),
        Toma("lugares-lena-pila", "La pila de leña bajo su lona",
             "Las hileras de mitades y cuartos de troncos, con su corteza y sus testas, bajo la lona café que cae con su "
             "peso, apretada arriba por tres piedras.",
             camara={"pos": (PILA_CENTRO[0] + 70.0, PILA_CENTRO[1] - 300.0, 120.0),
                     "mira": (PILA_CENTRO[0], PILA_CENTRO[1], 55.0)}, fov=40.0),
        # De perfil: de frente a la hoja, del lado de la toma de lejos.
        Toma("lugares-lena-tocon", "El tocón con el hacha",
             "El tocón de partir leña, a su tamaño (60 cm de ancho y 38 de alto), con el hacha de 29 cm clavada en su "
             "cara de arriba.",
             camara={"pos": tuple(en_el_tocon((40.0, -125.0, 90.0))), "mira": tuple(en_el_tocon((-22.0, -16.0, 50.0)))},
             fov=36.0),
    ]
    return l


def en_el_tocon(p) -> list[float]:
    """Un punto `p` del marco del tocón (sin su giro, con su origen al pie) en el lugar."""
    g = math.radians(TOCON_GIRO)
    x, y = p[0], p[1]
    return [TOCON_EN[0] + math.cos(g) * x - math.sin(g) * y, TOCON_EN[1] + math.sin(g) * x + math.cos(g) * y,
            float(p[2])]


def _guardar_lena(o: dict, carpeta: Path) -> None:
    """Las mallas de la pila y de su lona, en `carpeta`, para render/blender/lugares.py."""
    carpeta.mkdir(parents=True, exist_ok=True)
    if o["tipo"] == "pila":
        m = malla_pila(o)
        extra = {"material": m["material"], **({"azar": m["azar"]} if "azar" in m else {})}
    else:
        m = lona_sobre_la_pila(o["pila"], o["esquina"])
        extra = {}
        o["piedras"] = [{"en": en, "cual": cual, "escala": escala, "giro": giro}
                        for en, (cual, escala, giro) in zip(m["piedras"], PIEDRAS_LONA)]
    ruta = carpeta / f"{o['nombre']}.npz"
    np.savez(ruta, vertices=m["V"].astype(np.float32), caras=m["F"].astype(np.int32), uv=m["uv"].astype(np.float32),
             **extra)
    o["malla"] = str(ruta)


# --------------------------------------------------------------------------
# El asta (T19): el amarre redondo, el nudo aguja, el ocho y la vuelta de cornamusa
# --------------------------------------------------------------------------
ASTA_LARGO = 375.0            # cada palo del asta, de 3 m
ASTA_TRASLAPE = 75.0          # los dos se traslapan 60 cm: el asta mide 5,4 m
ASTA_ENTIERRA = 50.0          # el de abajo entra 40 cm en la tierra: lo alto queda a 5 m
AMARRES_ASTA = (16.0, 59.0)   # el centro de cada amarre redondo, desde lo más bajo del traslape
CANCAMO = (0.4, 5.0, 1.5, 0.35)   # el cáncamo de acero: el radio de la espiga, lo que sale del palo, el radio del ojo
                                  # (al centro de su alambre) y el de su alambre
CANCAMO_BAJA = 14.0           # de la punta del palo de arriba al cáncamo
ROLDANA = (2.4, 1.3, 0.35, 1.2)   # la roldana: su radio (al fondo de la garganta), el ancho de la caja por dentro, el
                                  # grosor de cada cachete y lo que la caja sale alrededor de la roldana
GRILLETE = (1.1, 0.3)         # el anillo de la caja, que cuelga del ojo del cáncamo: su radio y el de su alambre
DRIZA_R = 0.5                 # la driza, de 8 mm: la cuerda de las fichas
CORNAMUSA_ALTO = 150.0        # la cornamusa, a 1,2 m, en el palo de abajo, del lado de la driza
OCHO_RECORTA = 5.0            # del centro de cada ocho a donde se recortan sus dos puntas: el nudo y un chicote corto
COLA_BANDERA = 30.0           # la cola corta que cuelga tras el ocho del destorcedor de abajo: 24 cm
OCHO_PUNTA = (-0.6, -5.25, -46.0)   # del pie de la cornamusa al centro del ocho de la punta de la driza, que cuelga
                                    # de la vuelta de cornamusa unos 30 cm, junto al palo (Gabriel, 9 dic)
JUNTO_A_LA_BANDERA = 5.3      # la driza que baja del nudo aguja al destorcedor de abajo, a esta distancia de la tela
AGUJA_BAJA = 42.0             # del centro de la roldana al ojo del destorcedor (34 cm); el nudo aguja queda a 22 cm
AGUJA_ENTRA = 13.0            # del centro del nudo aguja a donde se recorta su firme, un poco más allá de su chicote
AGUJA_SALE = (1.9, 2.8)       # medido en el apretado del nudo aguja: dónde queda la punta de su firme recortado, de
                              # lado (y y z de la ficha), para que suba derecho a la roldana
DESTORCEDOR_CUERPO = 7.0      # del ojo del destorcedor al gancho donde se engancha la bandera
OJO_DESTORCEDOR = (1.2, 2.6, 0.55)   # el ojo del destorcedor: el radio de su alambre, su radio (al centro del
                                     # alambre) y a qué altura de la ficha pasa la cuerda por él. El cilindro de la
                                     # ficha es su alambre: la gaza del nudo aguja lo rodea y pasa por el ojo
ANILLO_GANCHO = (1.5, 0.28)   # la argolla del destorcedor, que pasa por el ojal de la bandera: su radio (al centro del
                              # alambre) y el de su alambre. Pasa la orilla de la tela por arriba del ojal
BANDERA_OJAL = 2.6            # del centro de cada ojal de la bandera (el del toldo, utileria.ojal) a la orilla del asta y
                              # a la de arriba o la de abajo: 2 cm (Gabriel, 7 dic: «2 aros como los del toldo»)
OJAL_HOLGURA = 0.5            # del centro del ojal a donde pasa por él el alambre de la argolla, que cuelga la tela
BANDERA = (75.0, 125.0)       # la bandera de 60 × 100 cm (3:5): su alto y su largo
BANDERA_REJILLA = (33, 25)    # los vértices de la tela de la bandera, a lo largo y a lo alto (cada 3,9 y 3,1 d): 24
                              # filas, cuatro por cada sexto del alto, para que las franjas queden justas
BANDERA_VIENTO = (0.25, 0.3, 0.5)   # el viento de la bandera (d por paso): su fuerza, lo que crece y baja en las
                                    # ráfagas y lo que se tuerce hacia los lados, en ondas que corren por la tela
BANDERA_TELA = (0.005, 0.06, 0.01, 1500, 12)   # su peso (d por paso²), cuánto la empuja el viento de frente y de
                                               # lado, cuántos pasos y cuántas vueltas a los resortes en cada uno
BANDERA_FRANJAS = (1, 1, 2, 1, 1)      # la de Costa Rica, la civil, sin escudo (Gabriel, 28 nov): azul, blanco, rojo,
BANDERA_COLORES = ((0, 43, 127), (255, 255, 255), (206, 17, 38))   # azul, blanco y rojo
LASHING_LIBRE = 5.2           # la driza pasa por fuera de los amarres redondos, a esta distancia del eje del asta
VIENTOS_ASTA = ((395.0, 0.0), (415.0, 120.0), (435.0, 240.0))   # a qué altura sale cada viento del palo de arriba y
                                                                # hacia dónde va (grados desde x); la bandera, hacia -x
VIENTO_ASTA_LEJOS = 300.0     # las estacas de los vientos, a 2,4 m del asta
LLAVE_ENTRA = 8.0             # del centro de la media llave y dos cotes a donde se recorta su firme
DRIZA_ESTILO = "crema"        # la driza
VIENTO_ASTA_ESTILO = "real-claro"   # los vientos del asta
FINOS_ASTA = ((-220.0, 60.0), (-300.0, 80.0), 2.0)   # nudos/escenas.py: el suelo fino, lo de las tomas de cerca


def ejes_del_asta() -> tuple[float, float, float]:
    """El radio de los palos del asta (los de la ficha del amarre redondo) y la y del eje del de abajo y del de arriba:
    uno junto al otro, con el hueco de la ficha entre sus caras."""
    from .anfitrion import HUECO
    from .spec import cargar
    r = float(cargar("amarre-redondo").anfitrion.radio)
    s = r + HUECO / 2
    return r, -s, s


def cancamo(nombre: str, raiz, hacia) -> Objeto:
    """El cáncamo de acero atornillado en el palo: su espiga sale de `raiz` (un poco adentro de la madera) hacia
    `hacia` (horizontal) y termina en su ojo, un toro en el plano vertical de la espiga. Choca su ojo."""
    re, sale, R, r = CANCAMO
    w = U._unitario(hacia)
    raiz = np.asarray(raiz, float)
    c = raiz + (sale + R) * w
    n = np.cross(w, Z)
    return Objeto(nombre, "cancamo", {"raiz": raiz.tolist(), "hacia": w.tolist(), "ojo": c.tolist(), "normal": n.tolist(),
                                      "R": R, "r": r, "espiga": re, "sale": sale},
                  Choque("toro", {"centro": c.tolist(), "normal": n.tolist(), "R": R, "r": r}, metal=True))


def roldana(nombre: str, ojo: dict) -> Objeto:
    """La roldana en su caja, colgada del ojo del cáncamo `ojo` por su grillete (un anillo en el plano de la espiga
    y la vertical, enlazado con el ojo). La roldana gira alrededor de la normal del ojo; la driza pasa por su garganta.
    Choca la roldana."""
    rr, ancho, cachete, sale = ROLDANA
    Rg, rg = GRILLETE
    c, n = np.asarray(ojo["ojo"], float), np.asarray(ojo["normal"], float)
    arriba_g = c[2] - ojo["R"] + ojo["r"] + rg            # el alambre del grillete, apoyado en el del ojo
    g = np.array([c[0], c[1], arriba_g - Rg])
    S = np.array([c[0], c[1], g[2] - Rg - rg - (rr + sale)])
    return Objeto(nombre, "roldana", {"centro": S.tolist(), "eje": n.tolist(), "radio": rr, "ancho": ancho,
                                      "cachete": cachete, "sale": sale, "grillete": {"centro": g.tolist(),
                                      "normal": ojo["hacia"], "R": Rg, "r": rg}},
                  Choque("cilindro", {"centro": S.tolist(), "eje": n.tolist(), "radio": rr, "largo": ancho}, metal=True))


def _marco(x, y, z) -> np.ndarray:
    """La rotación cuyas columnas son a dónde van x, y, z de una ficha (sin espejo)."""
    R = np.column_stack([x, y, z]).astype(float)
    assert np.allclose(R.T @ R, np.eye(3), atol=1e-9) and np.linalg.det(R) > 0
    return R


def cornamusa(nombre: str, base, R) -> Objeto:
    """La cornamusa de la ficha de la vuelta de cornamusa, atornillada al palo: la mesa de la ficha es la corteza, en
    `base`, y R lleva su marco al lugar. Choca su barra."""
    from .anfitrion import Cornamusa
    from .spec import HUECO_CORNAMUSA, PIE_CORNAMUSA, cargar
    k = Cornamusa(cargar("vuelta-de-cornamusa").anfitrion)
    base, R = np.asarray(base, float), np.asarray(R, float)
    c = base + R @ [0.0, 0.0, k.zc]
    return Objeto(nombre, "cornamusa", {"base": base.tolist(), "R": R.tolist(), "radio": k.radio, "largo": k.largo,
                                        "zc": k.zc, "pie": PIE_CORNAMUSA, "hueco": HUECO_CORNAMUSA},
                  Choque("cilindro", {"centro": c.tolist(), "eje": (R @ [1.0, 0.0, 0.0]).tolist(), "radio": k.radio,
                                      "largo": k.largo}, metal=True))


def destorcedor(nombre: str, base, R, tela=None) -> Objeto:
    """Un destorcedor de la bandera, con su base (la de la ficha del nudo aguja) en `base` y el marco de la ficha R: su
    ojo es un anillo de acero cuyo alambre pasa por el cilindro de la ficha (a lo largo de su eje, z) y que se abre
    hacia x, en el plano de x y z; así la gaza del nudo aguja, que rodea el cilindro, pasa por el ojo. Después del ojo
    va el cuerpo, que gira, hasta la argolla del gancho, centrada en `gancho`. El cuerpo gira: la argolla queda
    atravesada a la tela de normal `tela`, para pasar por su ojal (`ojal_del_gancho`). Choca el cilindro de la ficha."""
    from .anfitrion import Destorcedor
    from .spec import cargar
    d = Destorcedor(cargar("nudo-aguja").anfitrion)
    alambre, radio, z0 = OJO_DESTORCEDOR
    base, R = np.asarray(base, float), np.asarray(R, float)
    eje, baja, hueco = R @ Z, R @ [1.0, 0.0, 0.0], R @ [0.0, 1.0, 0.0]
    c = base + d.alto / 2 * eje
    ojo = base + z0 * eje + radio * baja
    gancho = ojo + (radio + alambre + DESTORCEDOR_CUERPO) * baja
    na = U._unitario(np.cross(baja, eje if tela is None else np.asarray(tela, float)))
    return Objeto(nombre, "destorcedor", {"base": base.tolist(), "R": R.tolist(), "radio": d.radio, "alto": d.alto,
                                          "centro": ojo.tolist(), "baja": baja.tolist(), "gancho": gancho.tolist(),
                                          "ojo": {"centro": ojo.tolist(), "normal": hueco.tolist(), "radio": radio,
                                                  "alambre": alambre},
                                          "anillo": {"centro": gancho.tolist(), "normal": na.tolist(),
                                                     "R": ANILLO_GANCHO[0], "r": ANILLO_GANCHO[1]}},
                  Choque("cilindro", {"centro": c.tolist(), "eje": eje.tolist(), "radio": d.radio, "largo": d.alto},
                         metal=True))


def ojal_del_gancho(des: dict) -> np.ndarray:
    """El centro del ojal de la bandera por donde pasa la argolla de un destorcedor: el alambre de la argolla, en su
    punta, cruza la tela dentro del ojal, a OJAL_HOLGURA de su centro, del lado del destorcedor (la tela cuelga de ahí)."""
    a = des["anillo"]
    return np.asarray(a["centro"], float) + (a["R"] + OJAL_HOLGURA) * np.asarray(des["baja"], float)


def base_del_destorcedor(gancho, R) -> np.ndarray:
    """La base de un destorcedor de marco R cuyo gancho queda en `gancho`."""
    alambre, radio, z0 = OJO_DESTORCEDOR
    R = np.asarray(R, float)
    return np.asarray(gancho, float) - (2 * radio + alambre + DESTORCEDOR_CUERPO) * (R @ [1.0, 0.0, 0.0]) - z0 * (R @ Z)


def _normales_rejilla(P, nu: int, nv: int) -> np.ndarray:
    G = P.reshape(nu, nv, 3)
    N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)).reshape(-1, 3)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


def rejilla_bandera(largo: float, alto: float, borde: float, n: tuple) -> tuple[np.ndarray, np.ndarray]:
    """Las columnas de la tela de la bandera (desde la orilla del asta) y sus filas (desde arriba): la orilla, la de los
    ojales a `borde` de ella, y después parejas. En cada sexto del alto (las franjas de la de Costa Rica) van las
    mismas filas, para que las franjas queden justas; los ojales van en el primero y en el último."""
    nu, nv = n
    partes = sum(BANDERA_FRANJAS)
    por, sobra = divmod(nv - 1, partes)
    h = alto / partes
    if sobra or por < 2 or not 0 < borde < h:
        raise ValueError("la rejilla de la bandera no cuadra con sus franjas y sus ojales")
    v = np.concatenate([np.linspace(k * h, (k + 1) * h, por + 1)[:-1] for k in range(partes)] + [[alto]])
    v[1:por] = np.linspace(borde, h, por)[:-1]
    v[-por:-1] = alto - v[1:por][::-1]
    return np.concatenate([[0.0], np.linspace(borde, largo, nu - 1)]), v


@functools.lru_cache(maxsize=4)
def _tela_bandera(a0: tuple, a1: tuple, w: tuple, nn: tuple, largo: float, borde: float, n: tuple) -> np.ndarray:
    """La tela de la bandera al viento (numpy, como la lona de la leña): sus dos ojales, quietos en a0 y a1, a `borde`
    de sus orillas. La orilla del asta, doblada y cosida, va derecha y plana, con la normal nn, y también la tela
    alrededor de cada ojal: la argolla del destorcedor la atraviesa ahí. Con su peso, y con el viento que sopla hacia w en ráfagas, torcido hacia los lados (nn) en ondas que
    corren por la tela. Resortes como los de la lona. Da sus vértices, en la rejilla de `malla_bandera`."""
    a0, a1, w, nn = (np.asarray(v, float) for v in (a0, a1, w, nn))
    fuerza, rafaga, tuerce = BANDERA_VIENTO
    g, cn, ct, pasos, vueltas = BANDERA_TELA
    nu, nv = n
    entre = float(np.linalg.norm(a1 - a0))
    baja = (a1 - a0) / entre
    s, v = rejilla_bandera(largo, entre + 2 * borde, borde, n)
    P = (a0[None, None] + (s[:, None, None] - borde) * w + (v[None, :, None] - borde) * baja).reshape(-1, 3)
    idx = np.arange(nu * nv).reshape(nu, nv)
    grupos = [(I, J, k, np.linalg.norm(P[I] - P[J], axis=1)) for I, J, k in _resortes(nu, nv)]
    fijo, fp = np.array([idx[1, 1], idx[1, -2]]), np.stack([a0, a1])
    plano = np.unique(np.concatenate([idx[:2].ravel(), idx[:3, :3].ravel(), idx[:3, -3:].ravel()]))
    libre = np.ones(len(P))
    libre[fijo] = 0.0
    S_, V_ = np.repeat(s, nv), np.tile(v, nu)
    antes = P.copy()
    for paso in range(pasos):
        N = _normales_rejilla(P, nu, nv)
        vel = P - antes
        r = 1.0 + rafaga * (0.6 * math.sin(0.031 * paso) + 0.4 * math.sin(0.077 * paso + 1.3))
        lado = tuerce * np.sin(S_ / 21.0 - 0.19 * paso + V_ / 50.0)
        rel = fuerza * r * (w[None] + lado[:, None] * nn[None]) - vel
        pn = np.sum(rel * N, axis=1)
        F = cn * pn[:, None] * N + ct * (rel - pn[:, None] * N)
        antes, P = P, P + 0.985 * vel + (F - g * Z) * libre[:, None]
        P[fijo] = fp
        for _ in range(vueltas):
            for I, J, k, largo0 in grupos:
                d = P[J] - P[I]
                dist = np.maximum(np.linalg.norm(d, axis=1), 1e-9)
                wi, wj = libre[I], libre[J]
                c = k * (dist - largo0) / dist / np.maximum(wi + wj, 1e-9)
                P[I] += (c * wi)[:, None] * d
                P[J] -= (c * wj)[:, None] * d
            # La orilla del asta y lo de alrededor de los ojales, planos; nada pasa de la orilla hacia el asta.
            P[plano] -= ((P[plano] - a0) @ nn)[:, None] * nn
            P += np.maximum(0.0, -borde - (P - a0) @ w)[:, None] * w
    return P


def malla_bandera(d: dict, n: tuple = BANDERA_REJILLA) -> dict:
    """La bandera, de tela: una rejilla de su largo por su alto, colgada de sus dos ojales (`arriba` y `abajo`, a `borde`
    de sus orillas), por donde pasan las argollas de sus destorcedores, y soltada al viento, que sopla hacia `vuela`
    (`_tela_bandera`): cae con su peso y ondea. Da los vértices, las caras, la uv (en d) y la franja de cada cara (0
    azul, 1 blanco, 2 rojo)."""
    alto, largo, borde = d["alto"], d["largo"], d["borde"]
    nu, nv = n
    V = _tela_bandera(*(tuple(float(x) for x in d[k]) for k in ("arriba", "abajo", "vuela", "normal")), float(largo),
                      float(borde), tuple(n)).copy()
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing="ij")
    q = (i * nv + j).ravel()
    F = np.column_stack([q, q + nv, q + nv + 1, q + 1])
    s, v = rejilla_bandera(largo, alto, borde, n)
    uv = np.column_stack([np.repeat(s, nv), np.tile(alto - v, nu)])     # en d, como la tela de la tienda
    limites = np.cumsum(BANDERA_FRANJAS) / sum(BANDERA_FRANJAS)
    medio = (v[j.ravel()] + v[j.ravel() + 1]) / 2 / alto
    franja = np.searchsorted(limites, medio, side="right")
    color = np.array([0, 1, 2, 1, 0])[np.minimum(franja, 4)]
    return {"V": V, "F": F, "uv": uv, "material": color}


def pasa_por_el_ojo(des: dict) -> np.ndarray:
    """Donde la driza cruza el ojo de un destorcedor colgado al revés (el de abajo): la driza llega de arriba, del nudo
    aguja, y queda apoyada en el alambre de arriba, por dentro."""
    o = des["ojo"]
    return (np.asarray(o["centro"], float) + (o["radio"] - o["alambre"] - DRIZA_R) * np.asarray(des["baja"], float))


def ocho_en(des: dict) -> np.ndarray:
    """Dónde queda el ocho del destorcedor de abajo: pasado su ojo, hacia donde se abre."""
    return pasa_por_el_ojo(des) + OCHO_RECORTA * np.asarray(des["ojo"]["normal"], float)


def ocho_de_la_punta(cor: dict) -> np.ndarray:
    """Dónde queda el ocho de la punta de la driza: colgando de la vuelta de cornamusa, junto al palo."""
    return np.asarray(cor["base"], float) + OCHO_PUNTA


def asta() -> Lugar:
    """El asta de la bandera: dos palos de 4 cm y 3 m, uno junto al otro, traslapados 60 cm y unidos con dos copias
    del amarre redondo; arriba, el cáncamo con la roldana en su caja. La driza sube de la cornamusa (a 1,2 m, con la
    copia de la vuelta de cornamusa), pasa por la roldana y baja al destorcedor de arriba de la bandera, atada con la
    copia del nudo aguja; del nudo aguja baja junto a la bandera hasta el destorcedor de abajo, pasa por su ojo y la
    copia del ocho no la deja salir, con una cola corta que cuelga: la bandera va sujeta de sus dos esquinas, como una
    de verdad (Gabriel, 6 dic), por dos ojales de latón como los del toldo, donde se engancha la argolla de cada
    destorcedor (Gabriel, 7 dic). La otra punta de la driza cuelga de la cornamusa, con la copia del ocho: cuando se
    saca el cote y la bandera baja, la driza corre hacia arriba y el ocho se traba en la roldana (Gabriel, 9 dic). Es la de
    Costa Rica, la civil, de tela, al viento. Tres vientos sujetan el asta: cada uno sale de la copia de la media llave
    y dos cotes en el palo de arriba (su ficha es en un poste de 4 cm, como el asta) y llega derecho al tensor
    ajustable de su estaca."""
    r, y0, y1 = ejes_del_asta()
    z0 = -ASTA_ENTIERRA
    za = z0 + ASTA_LARGO - ASTA_TRASLAPE
    objetos = [palo("asta-abajo", (0.0, y0, z0), (0.0, y0, z0 + ASTA_LARGO), r),
               palo("asta-arriba", (0.0, y1, za), (0.0, y1, za + ASTA_LARGO), r)]
    arriba = za + ASTA_LARGO
    can = cancamo("cancamo", (-r + 0.3, y1, arriba - CANCAMO_BAJA), (-1.0, 0.0, 0.0))
    rol = roldana("roldana", can.datos)
    objetos += [can, rol]
    S = np.asarray(rol.datos["centro"], float)
    rho = ROLDANA[0] + DRIZA_R
    # La cornamusa en la cara -x del palo de abajo: x de la ficha baja, y su firme (que en la ficha sale por -x) sube.
    Rc = _marco(-Z, [0.0, -1.0, 0.0], [-1.0, 0.0, 0.0])
    objetos.append(cornamusa("cornamusa", (-r, y0, CORNAMUSA_ALTO), Rc))
    # El destorcedor bajo la pasada de afuera de la roldana: el firme del nudo aguja (por -x en la ficha) sube derecho.
    Ra = _marco(-Z, [-1.0, 0.0, 0.0], [0.0, 1.0, 0.0])
    sale_x, sale_y = AGUJA_SALE
    base = np.array([S[0] - rho + sale_x, S[1] - sale_y, S[2] - AGUJA_BAJA])   # la y de la ficha va hacia -x
    tela = np.array([0.0, 1.0, 0.0])
    des = destorcedor("destorcedor", base, Ra, tela)
    gancho = np.asarray(des.datos["gancho"], float)
    alto, largo = BANDERA
    # Los dos ojales de la bandera, en la orilla del asta, uno arriba y otro abajo (Gabriel, 7 dic): la argolla de cada
    # destorcedor pasa por el suyo.
    ojal_a = ojal_del_gancho(des.datos)
    ojal_b = ojal_a - (alto - 2 * BANDERA_OJAL) * Z
    # El destorcedor de abajo: la argolla arriba, en el ojal de abajo, y el ojo abajo, abierto hacia +y (un destorcedor
    # gira: su ojo queda fuera del plano de la bandera y del tramo de la driza que sube por el asta).
    Rb = _marco(Z, [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0])
    gancho_b = ojal_b - (ANILLO_GANCHO[0] + OJAL_HOLGURA) * (Rb @ [1.0, 0.0, 0.0])
    des_b = destorcedor("destorcedor-abajo", base_del_destorcedor(gancho_b, Rb), Rb, tela)
    objetos += [des, des_b, U.ojal("ojal-bandera-arriba", ojal_a, tela), U.ojal("ojal-bandera-abajo", ojal_b, tela)]
    objetos.append(Objeto("bandera", "bandera", {"arriba": ojal_a.tolist(), "abajo": ojal_b.tolist(),
                                                 "borde": BANDERA_OJAL, "vuela": [-1.0, 0.0, 0.0],
                                                 "normal": tela.tolist(), "alto": alto, "largo": largo,
                                                 "colores": [list(c) for c in BANDERA_COLORES]}))
    # Los tres vientos: de lo alto del palo de arriba a sus estacas.
    vientos = []
    for k, (z, g) in enumerate(VIENTOS_ASTA, 1):
        u = np.array([math.cos(math.radians(g)), math.sin(math.radians(g)), 0.0])
        pie = VIENTO_ASTA_LEJOS * u
        sube = math.degrees(math.atan2(z, VIENTO_ASTA_LEJOS))
        objetos.append(estaca(f"estaca-{k}", pie, u, min(sube, ESTACA_INCLINA), *ESTACA_VIENTO))
        vientos.append({"nombre": f"viento-{k}", "alto": z, "estaca": f"estaca-{k}"})
    l = Lugar("asta", "El asta", objetos, [], focos={}, hierba=[], referencia={}, tomas=[])
    amarres = [_matriz(_marco(Z, [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0]), [ejes_zc(), 0.0, za + a]).tolist()
               for a in AMARRES_ASTA]
    l.nudos = [("amarres", "amarre-redondo", {"matriz": amarres}),
               ("driza", "vuelta-de-cornamusa", {"como": "driza", "roldana": "roldana", "cornamusa": "cornamusa",
                                                 "destorcedor": "destorcedor", "abajo": "destorcedor-abajo"}),
               ("vientos", "tensor-ajustable", {"como": "vientos-del-asta", "vientos": vientos, "palo": "asta-arriba"})]
    cor = l.objeto("cornamusa").datos
    medio = za + sum(AMARRES_ASTA) / 2
    l.focos = {"amarre-redondo": [0.0, 0.0, medio],
               "nudo-aguja": des.datos["centro"],
               "ocho": ocho_de_la_punta(cor).tolist(),
               "vuelta-de-cornamusa": (np.asarray(cor["base"]) + np.asarray(cor["R"]) @ [0.0, 0.0, cor["zc"]]).tolist()}
    l.hierba = [(-60.0, -80.0)] + [tuple(VIENTO_ASTA_LEJOS * np.array([math.cos(math.radians(g)), math.sin(math.radians(g))]))
                                    for _, g in VIENTOS_ASTA]
    # De lejos, a 10 m y a 2,2 m de alto: el asta entera llena el cuadro y lo más alto que se ve de la pared del tazón
    # queda bajo lo que trae la foto (escenas.FRANJA, 40°); más arriba, la pared muestra el pasto.
    l.referencia = {"pos": (-805.0, -956.0, 275.0), "mira": (0.0, 0.0, 330.0)}
    C, E, O = (np.asarray(l.focos[k]) for k in ("vuelta-de-cornamusa", "nudo-aguja", "ocho"))
    D = ocho_en(des_b.datos)
    # La bandera, de frente y con el sol detrás de la cámara, desde 8 m y a la altura de una persona, con un lente largo:
    # se ve entera, con sus dos destorcedores, y nada de lo que se ve de la pared del tazón pasa de la foto.
    B = gancho + [-50.0, 0.0, -32.0]
    sol = U.sol_en_planta(l)
    sol = np.array([sol[0], sol[1], 0.0]) / math.hypot(sol[0], sol[1])
    pos_b = B + 1000.0 * sol
    pos_b[2] = 230.0
    # Los ojales, de cerca, del lado de la bandera que da el sol y un poco desde donde vuela: la argolla en cada uno.
    mira_ojal = np.array([-9.0, math.copysign(24.0, sol[1]), 3.0])
    e3 = np.asarray(l.objeto("estaca-3").datos["pie"], float)
    z3, g3 = VIENTOS_ASTA[2]
    u3 = np.array([math.cos(math.radians(g3)), math.sin(math.radians(g3)), 0.0])
    l.tomas = [
        Toma("lugares-asta", "El asta, de lejos",
             "El asta de 5 m, de dos palos de 4 cm unidos con dos amarres redondos, con sus tres vientos y sus estacas; "
             "arriba, la roldana y la bandera de Costa Rica.", camara=dict(l.referencia), fov=36.0),
        Toma("lugares-asta-amarres", "Los dos amarres redondos",
             "Los dos palos traslapados 60 cm, uno junto al otro, con las dos copias del amarre redondo apretado de la "
             "ficha; la driza pasa por fuera.",
             camara={"pos": (-95.0, -55.0, medio - 12.0), "mira": (0.0, 0.0, medio)}, fov=34.0),
        Toma("lugares-asta-roldana", "La roldana en lo alto",
             "El cáncamo atornillado en la punta del palo de arriba, la roldana en su caja colgada de su ojo, y la driza "
             "que pasa por ella: de un lado baja a la cornamusa; del otro, al nudo aguja del destorcedor, que cuelga la "
             "bandera.",
             camara={"pos": tuple(S + [-62.0, -54.0, 6.0]), "mira": tuple(S + [0.0, 0.0, -14.0])}, fov=34.0),
        Toma("lugares-asta-bandera", "La bandera en sus dos destorcedores",
             "La bandera de Costa Rica, la civil, de tela, al viento: arriba cuelga del destorcedor que la copia del "
             "nudo aguja ata a la driza, y abajo, del destorcedor por cuyo ojo pasa la driza que baja del nudo aguja, "
             "con la copia del ocho y una cola corta.",
             camara={"pos": tuple(pos_b), "mira": tuple(B)}, fov=8.5),
        Toma("lugares-asta-ojal-arriba", "El ojal de arriba de la bandera",
             "La argolla del destorcedor de arriba pasa por el ojal de latón de la bandera, en la orilla doblada de la "
             "tela, y la sostiene de ahí (Gabriel, 7 dic).",
             camara={"pos": tuple(ojal_a + mira_ojal), "mira": tuple(ojal_a + [0.0, 0.0, 1.2])}, fov=30.0),
        Toma("lugares-asta-ojal-abajo", "El ojal de abajo de la bandera",
             "La argolla del destorcedor de abajo pasa por el otro ojal; debajo, la driza que baja del nudo aguja "
             "pasa por el ojo del destorcedor, con la copia del ocho y una cola corta que cuelga.",
             camara={"pos": tuple(ojal_b + mira_ojal), "mira": tuple(ojal_b + [0.0, 0.0, -1.2])}, fov=30.0),
        Toma("lugares-asta-aguja", "El nudo aguja, de cerca",
             "La copia del nudo aguja: su gaza pasa por el ojo del destorcedor de arriba, y sus vueltas, en el firme, "
             "que sube a la roldana. Su chicote da la vuelta y baja junto a la bandera hasta el destorcedor de abajo.",
             camara={"pos": tuple(E + [-58.0, 24.0, 16.0]), "mira": tuple(E + [0.0, -1.5, 14.0])}, fov=34.0),
        Toma("lugares-asta-destorcedor-abajo", "El destorcedor de abajo, atado a la driza",
             "La driza que baja del nudo aguja pasa por el ojo del destorcedor de abajo; la copia del ocho no la deja "
             "salir y, tras él, cuelga una cola corta.",
             camara={"pos": tuple(D + [-92.0, 68.0, 4.0]), "mira": tuple(D + [0.0, 0.0, -12.0])}, fov=34.0),
        Toma("lugares-asta-cornamusa", "La vuelta de cornamusa",
             "La cornamusa a 1,2 m, con la copia de la vuelta de cornamusa apretada de la ficha: la driza llega de "
             "arriba, y su punta cuelga, con la copia del ocho.",
             camara={"pos": tuple(C + [-50.0, -32.0, 6.0]), "mira": tuple(C)}, fov=34.0),
        Toma("lugares-asta-ocho", "El ocho en la punta de la driza",
             "La punta de la driza cuelga de la vuelta de cornamusa, unos 30 cm, con la copia del ocho: cuando la "
             "bandera baja, la driza corre hacia arriba y el ocho se traba en la roldana.",
             camara={"pos": tuple(O + [-110.0, 70.0, 26.0]), "mira": tuple(O + [0.0, 2.0, 22.0])}, fov=34.0),
        Toma("lugares-asta-viento", "Un viento en lo alto del asta",
             "El viento de la estaca 3 sale del palo de arriba, a 3,5 m, con la copia de la media llave y dos cotes.",
             camara={"pos": (70.0 * u3[1], y1 - 70.0 * u3[0], z3 - 15.0), "mira": (0.0, y1, z3 - 4.0)}, fov=34.0),
        Toma("lugares-asta-tensor", "El tensor ajustable en su estaca",
             "La estaca 3, inclinada contra su viento, con el tensor ajustable terminado de la ficha.",
             camara={"pos": tuple(e3 + 60.0 * np.array([u3[1], -u3[0], 0.0]) + [0.0, 0.0, 30.0]),
                     "mira": tuple(e3 + [0.0, 0.0, 8.0])}, fov=34.0),
    ]
    return l


def ejes_zc() -> float:
    """La altura de los ejes de los palos en la ficha del amarre redondo: ahí van, en el asta, sobre su eje."""
    from .anfitrion import Palos
    from .spec import cargar
    return float(Palos(cargar("amarre-redondo").anfitrion).zc)


# --- Lo que se pone al preparar el asta
def tangente_al_circulo(P, c, rho: float, eje, lado: int) -> np.ndarray:
    """El punto donde la recta que sale de P toca el círculo de centro c y radio rho en el plano normal a `eje`, del
    lado `lado` (+1 o -1, alrededor de `eje`)."""
    P, c, n = (np.asarray(v, float) for v in (P, c, eje))
    n = U._unitario(n)
    d = (P - c) - ((P - c) @ n) * n
    L = float(np.linalg.norm(d))
    a = math.acos(min(1.0, rho / L))
    e1 = d / L
    e2 = np.cross(n, e1)
    return c + rho * (math.cos(a) * e1 + lado * math.sin(a) * e2)


def _arco_en(c, rho: float, eje, de, a, n: int = 40, lado: int = 1) -> np.ndarray:
    """El arco de radio rho alrededor de c, en el plano normal a `eje`, de `de` a `a` (puntos del círculo), girando
    hacia `lado` alrededor de `eje`."""
    c, n_ = np.asarray(c, float), U._unitario(eje)
    e1 = U._unitario(np.asarray(de, float) - c)
    e2 = np.cross(n_, e1)
    q = U._unitario(np.asarray(a, float) - c)
    ang = math.atan2(q @ e2, q @ e1)
    if lado > 0 and ang < 0:
        ang += 2 * math.pi
    if lado < 0 and ang > 0:
        ang -= 2 * math.pi
    t = np.linspace(0.0, ang, n)
    return c + rho * (np.cos(t)[:, None] * e1 + np.sin(t)[:, None] * e2)


def _poner_driza(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """La driza entera (`partes_de_la_driza`), una sola cuerda."""
    d = partes_de_la_driza(slug, p, l, aviso)
    P = _unir(*(d[k] for k in DRIZA_PARTES))
    datos["cuerdas"].append(_malla(nombre, P, carpeta, 1.0, DRIZA_ESTILO, d["h"]))


DRIZA_PARTES = ("cola", "ocho-abajo", "envuelve", "rabiza", "aguja", "sube", "vuelta", "baja", "cornamusa", "cuelga",
                "ocho")


def partes_de_la_driza(slug: str, p: dict, l: Lugar, aviso=print) -> dict:
    """Las partes de la driza (`DRIZA_PARTES`, en orden; también las usa la escena del ocho), una sola cuerda con dos
    puntas (Gabriel, 9 dic): empieza en la cola corta que cuelga del destorcedor de abajo, tras la copia del ocho que no
    la deja salir de su ojo; pasa por el ojo apoyada en el alambre
    de arriba y sube junto a la bandera hasta la copia del nudo aguja en el ojo del destorcedor de arriba (su firme sube
    derecho); la pasada de afuera hasta la roldana, la vuelta por su garganta, la pasada de adentro (por fuera de los
    amarres redondos) hasta la copia de la vuelta de cornamusa, y la punta, que cuelga con la otra copia del ocho.
    Cada copia es la de su ficha, quieta en el marco de su anfitrión."""
    des, rol, cor, db = (l.objeto(p[k]).datos for k in ("destorcedor", "roldana", "cornamusa", "abajo"))
    # El nudo aguja: la driza empieza en su chicote. Su firme, que en la ficha sigue 25 d, se recorta un poco más allá
    # de la punta del chicote; de ahí sube a la roldana.
    Xa, ha = U.apretado("nudo-aguja", aviso=aviso)
    Xa = _firme_primero(Xa)
    Xa = Xa[entra(Xa, nucleo(Xa), AGUJA_ENTRA):][::-1]
    Ra, ta = np.asarray(des["R"], float), np.asarray(des["base"], float)
    A_ = Xa @ Ra.T + ta
    # La vuelta de cornamusa: de su firme (que llega de arriba) a su chicote.
    Xc, hc = U.apretado(slug, aviso=aviso)
    Xc = _firme_primero(Xc)
    Rc, tc = np.asarray(cor["R"], float), np.asarray(cor["base"], float)
    C_ = Xc @ Rc.T + tc
    # Los dos ochos: solo el nudo y un chicote corto, con su firme (en la ficha, hacia +x). El del destorcedor de abajo,
    # pasado su ojo, con el firme de vuelta hacia el ojo; tras él, la cola corta, que cuelga.
    Xo, ho = U.apretado("ocho", aviso=aviso)
    Xo = _firme_primero(Xo)
    co = nucleo(Xo)
    Xo = recortar(Xo, co, OCHO_RECORTA)
    hueco = np.asarray(db["ojo"]["normal"], float)
    Ro = _marco(-hueco, np.cross(Z, -hueco), Z)
    O_ = (Xo - co) @ Ro.T + ocho_en(db)
    cola = _tramo(O_[-1], _hacia(O_, -4, -1), O_[-1] + 1.5 * hueco - COLA_BANDERA * Z, -Z, 0.0, 40, mano=2.5)
    # La vuelta por el alambre de arriba del ojo: la driza baja por el lado de -hueco y entra al ojo por debajo del
    # alambre (la bandera cuelga del destorcedor; la driza la sujeta de arriba).
    ojo, baja_b = np.asarray(db["ojo"]["centro"], float), np.asarray(db["baja"], float)
    W = ojo + db["ojo"]["radio"] * baja_b
    ro = db["ojo"]["alambre"] + DRIZA_R
    de, a = W - ro * hueco, W - ro * baja_b
    envuelve = _arco_en(W, ro, np.cross(de - W, a - W), de, a, 20, lado=1)
    # Del chicote del nudo aguja, que sale hacia arriba junto al firme, la driza da la vuelta hacia -y y baja derecha,
    # junto a la orilla de la bandera (a JUNTO_A_LA_BANDERA de la tela), hasta el ojo del destorcedor de abajo.
    y_ = float(l.objeto("bandera").datos["arriba"][1]) - JUNTO_A_LA_BANDERA
    K0 = np.array([A_[0, 0], y_, A_[0, 2] - 4.0])
    K1 = np.array([de[0], y_, W[2] + 9.0])
    rabiza = _unir(_tramo(A_[0], _hacia(A_, 3, 0), K0, -Z, 0.0, 40, mano=3.0), _linea(K0, K1, 200),
                   _tramo(K1, -Z, de, -Z, 0.0, 40, mano=4.0))
    # La punta: cuelga de la vuelta de cornamusa, con el firme del ocho hacia arriba y el nudo mirando hacia -x.
    Rp = _marco(Z, [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0])
    O2 = (Xo - co) @ Rp.T + ocho_de_la_punta(cor)
    # La roldana: la driza toca su garganta a rho del centro, en el plano normal a su eje.
    S, n = np.asarray(rol["centro"], float), np.asarray(rol["eje"], float)
    rho = rol["radio"] + DRIZA_R
    afuera = min((tangente_al_circulo(A_[-1], S, rho, n, k) for k in (-1, 1)), key=lambda q: q[0])
    # La pasada de adentro: de la roldana baja casi derecho y pasa por fuera de los amarres redondos.
    r, y0, y1 = ejes_del_asta()
    za = -ASTA_ENTIERRA + ASTA_LARGO - ASTA_TRASLAPE
    arriba_am, abajo_am = za + max(AMARRES_ASTA) + 12.0, za + min(AMARRES_ASTA) - 12.0
    def en_y(z):                                          # noqa: E306
        return float(np.interp(z, [C_[0, 2], S[2]], [C_[0, 1], S[1]]))
    K1 = np.array([-LASHING_LIBRE, en_y(arriba_am), arriba_am])
    K2 = np.array([-LASHING_LIBRE, en_y(abajo_am), abajo_am])
    adentro = max((tangente_al_circulo(K1, S, rho, n, k) for k in (-1, 1)), key=lambda q: q[0])
    vuelta = _arco_en(S, rho, n, afuera, adentro, 50, lado=1)
    if vuelta[len(vuelta) // 2, 2] < S[2]:                 # por arriba de la roldana, no por abajo
        vuelta = _arco_en(S, rho, n, afuera, adentro, 50, lado=-1)
    sube = _tramo(A_[-1], _hacia(A_, -4, -1), afuera, U._unitario(afuera - A_[-1]), 0.0, 60)
    baja = _unir(_linea(adentro, K1, 120), _linea(K1, K2, 40),
                 _tramo(K2, U._unitario(K2 - K1), C_[0], _hacia(C_, 0, 4), 0.0, 80))
    # De la cornamusa, la punta cuelga derecha hasta el ocho.
    cuelga = _tramo(C_[-1], _hacia(C_, -4, -1), O2[0], -Z, 0.0, 80, mano=6.0)
    return {"cola": cola[::-1], "ocho-abajo": O_[::-1], "envuelve": envuelve[::-1], "rabiza": rabiza[::-1], "aguja": A_,
            "sube": sube, "vuelta": vuelta, "baja": baja, "cornamusa": C_, "cuelga": cuelga, "ocho": O2,
            "h": min(ha, hc, ho), "K1": K1, "K2": K2, "afuera": afuera, "adentro": adentro}


def _poner_vientos_asta(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """Los tres vientos del asta, cada uno una cuerda tensa: empieza en la copia de la media llave y dos cotes en el palo
    de arriba y termina en el tensor ajustable de la ficha en su estaca. Los dos nudos se inclinan hacia la línea, que va
    derecha entre ellos, y el chicote de arriba cuelga (Gabriel, 21 dic), como en la escena del amarre redondo."""
    from .escenas33.redondo import chicote_colgado, inclinado, linea, nudos_de_arriba
    X = tensor_de_la_ficha(slug)
    h = U.apretado("media-llave-y-dos-cotes", aviso=aviso)[1]
    for a in nudos_de_arriba(l, p, aviso):
        N = a["nudo"]
        for _ in range(3):              # los dos nudos se miran: cada uno se inclina hacia donde queda la punta del otro
            N = inclinado(a["nudo"], a["sale"], a["eje"], tensor_hacia(X, a["estaca"], N[-1])[0])
        N = chicote_colgado(N, a["sale"])
        Y = tensor_hacia(X, a["estaca"], N[-1])
        P = _unir(N, *linea(N[-1], _hacia(N, -7, -1), Y[0], _hacia(Y, 0, 3), VIENTO_COMBA), Y)
        datos["cuerdas"].append(_malla(a["nombre"], P, carpeta, 1.0, VIENTO_ASTA_ESTILO, h))


def _guardar_asta(o: dict, carpeta: Path) -> None:
    """La malla de la bandera, en `carpeta`, para render/blender/lugares.py."""
    carpeta.mkdir(parents=True, exist_ok=True)
    m = malla_bandera(o)
    ruta = carpeta / f"{o['nombre']}.npz"
    np.savez(ruta, vertices=m["V"].astype(np.float32), caras=m["F"].astype(np.int32), uv=m["uv"].astype(np.float32),
             material=m["material"].astype(np.int32))
    o["malla"] = str(ruta)


# --------------------------------------------------------------------------
# Los árboles (T19): la mariposa alpina, la margarita y el puño de mono
# --------------------------------------------------------------------------
ARBOLES_R = 18.75             # los tres eucaliptos de los tendederos, de 30 cm (T22c)
ARBOLES_EN = {"arbol-a": (-500.0, 0.0), "arbol-b": (0.0, 0.0), "arbol-c": (409.6, 286.8)}   # A y B a 4 m; C, a 4 m de B
ARGOLLAS_ALTO = 212.5         # el tendedero de argollas, de A a B, a 1,7 m en los árboles (T22c)
LARGO_ALTO = 195.0            # el tendedero largo, de B a C, a 1,56 m: en B, su vuelta queda debajo de la del otro
TENDEDERO_ESTILO = "real-claro"
ARGOLLAS = ((125.0, 10.0, "bolsa"), (250.0, 14.0, "taza"), (375.0, 11.0, "farol"))   # cada mariposa, a lo largo de A
                              # a B (de eje a eje): dónde va, cuánto la baja lo que cuelga de ella y qué cuelga
ARGOLLAS_COMBA = 1.0          # lo que cuelga por su peso cada tramo del tendedero de argollas, entre sus puntos
MARIPOSA_ENTRA = 7.0          # del centro de la mariposa a donde se recortan los dos tramos del tendedero
MARIPOSA_GAZA = 15.4          # medido en el apretado de la mariposa alpina: del centro a lo más lejos de su gaza
GANCHO = (2.2, 0.3)           # el gancho en S de alambre de acero (6 cm): el radio de sus curvas y el de su alambre
GANCHO_ABRE = (20.0, 200.0)   # grados: dónde termina la curva de arriba (por la derecha) y la de abajo (por la izquierda)
BOLSA_ESCALA = 0.7            # la bolsa de tela es el saco de manta de la cocina, más chico (14 × 33 cm)
BOLSA_CORDEL = (0.3, 7.0)     # el cordel que cierra su boca y la cuelga del gancho: su radio y lo que baja del gancho
TAZA_R = 4.2                  # la taza de peltre de la utilería (render/blender/utileria.py, `taza`): su radio,
TAZA_ASA = (2.6, 0.45, 1.6, 0.55)   # y su asa: el radio del toro, el de su tubo, lo que sale del borde y a qué altura
                                    # (por el alto de la taza)
LARGO_COMBA = 4.0             # lo que cuelga el tendedero largo en medio, ya tenso con la margarita
MARGARITA_MAS = 3.0           # lo que sigue la copia de la margarita más allá de sus dos senos, por cada lado
ROPA = (("toalla", 40.0, 75.0, 62.5, (206, 104, 40)),      # cada prenda del tendedero largo: qué es, dónde empieza a
        ("camisa", 130.0, 100.0, 84.0, (64, 104, 72)),     # lo largo de B a C (de eje a eje), su ancho a lo largo del
        ("panoleta", 285.0, 100.0, 50.0, (175, 29, 32)),   # tendedero, lo que cuelga y su color. La pañoleta, la que
        ("media", 385.0, 11.0, 54.0, (66, 68, 72)),     # escaneó Gabriel (roja con el ribete azul); las medias, un par
        ("media", 418.0, 11.0, 54.0, (66, 68, 72)))     # (su ancho, aplastadas, y su largo, de la caña a la punta)
MEDIA = (26.0, 28.0, 11.0, 1.4, 35.0, 6.0)
#   d: cada media, un tubo aplastado: su caña, su pie, su ancho, su grueso (las dos capas), el ángulo en que cae el pie
#   con su peso (grados desde abajo) y el radio del talón, donde se dobla
TOALLA_DOBLEZ = 0.44          # dónde se dobla la toalla sobre la cuerda, de su largo: la mitad de adelante, más corta
RIBETE = (33, 65, 129)        # el ribete azul de la pañoleta (Gabriel, 28 nov)
ROPA_REJILLA = 2.0            # d: lo que mide cada cuadro de la tela de una prenda (1,6 cm: con 3 d, pliegues de juguete)
ROPA_PASOS = (500, 12)        # los pasos de la tela de la ropa y las vueltas de sus resortes en cada paso
ROPA_FRUNCE = 0.88            # lo que se junta la tela en sus prensas (la toalla, en la cuerda): de ahí salen los pliegues
ROPA_ONDA = 2.0               # d: la onda de la tela hacia los lados al colgarla, que decide hacia dónde va cada pliegue
ROPA_DOBLADAS = ("toalla", "camisa")   # las que se cuelgan dobladas encima de la cuerda (la camisa, por los hombros)
ROPA_DOBLEZ = 0.1             # lo que la tela de la ropa resiste el doblez (la de las lonas y la bandera, 0,3): algodón
ROPA_ARRUGAS = ({"camisa": 1.3, "panoleta": 1.0, "toalla": 0.6}, 1 / 220.0, (2.0, 5.0))
#   las arrugas de la ropa lavada y exprimida, que la tela guarda al colgarla (Gabriel, 7 dic: sin ellas, recortes de
#   color): lo alto de cada una (d; la toalla, gruesa, se arruga menos), cuántas hay por d² y su ancho (d)
ROPA_COSIDA = ("camisa",)     # las de dos capas cosidas, que se mueven juntas: el frente no deja asomar la espalda
CAMISA_CUERPO = 0.3           # la mitad del cuerpo de la camisa, de su ancho (con las mangas): 48 cm de cuerpo
CAMISA_MANGA = (26.0, 21.0, 18.0, 40.0)
#   d: cada manga, desde el hombro: su largo por arriba (21 cm), su ancho en la sisa y en el puño, y lo que baja desde
#   el hombro (grados). Gabriel, 7 dic: con las mangas derechas a lo largo de la cuerda, era casi un rectángulo
CAMISA_CUELLO = (0.1, 0.08, 0.03)   # el cuello redondo: la mitad de su ancho (de lo ancho) y su hondo adelante y atrás
#                                     (de lo que cuelga)
CAMISA_COSTURA = 0.25         # d: lo que se apartan el frente y la espalda en sus costuras (los costados y las mangas)
ROPA_VIENTO = (0.0016, 0.4)   # el viento en la ropa: lo que la empuja de lado (d por paso²; la ladea unos 8°) y lo que
                              # crece en ráfagas
PRENSA = (8.75, 1.25, 1.0)    # la prensa de ropa de madera: su largo (7 cm), su ancho y su grueso
RAMA_ARBOLES = (437.5, 6.0, 180.0)   # la rama alta del árbol A: a 3,5 m, subiendo 6°, hacia -x: lejos de los tendederos
RAMA_ALTA = (360.0, 220.0, (8.5, 1.0), 1.4)   # d: su largo desde la corteza, lo recto, su radio en la corteza (13,6 cm
#                                               de grueso) y en la punta, y lo que tarda en adelgazarse (la potencia)
RAMA_ALTA_CURVA = (30.0, 18.0)    # lo que la punta sube y lo que se tuerce de lado, en grados, después de lo recto
RAMA_NUDOS = ((55.0, 150.0, 7.0, 1.4), (92.0, -35.0, 4.0, 0.9), (192.0, 100.0, 6.0, 1.1), (262.0, -120.0, 8.0, 0.8))
#   los nudos de la rama, lejos de donde pasa la cuerda: a cuánto de la corteza, hacia dónde (grados desde arriba, hacia
#   +y positivo), el largo del muñón y su radio
RAMA_RAMITAS = ((285.0, 75.0, 50.0, 0.2), (318.0, 60.0, -60.0, 0.5), (345.0, 45.0, 15.0, 0.8))   # dónde, largo, giro, fase
                                                         # de los tendederos
PUNO_EN = 140.0               # de la corteza del árbol a donde pasa la cuerda del puño de mono por la rama
PUNO_ALTO = 160.0             # el centro del puño, colgado a 1,3 m del lado de -y (de las tomas); la cuerda baja por +y
PUNO_ENTRA = 9.0              # del centro del puño a donde se recorta su firme
PUNO_ESTILO = "real"
                               # del eje
FINOS_ARBOLES = ((-720.0, 280.0), (-120.0, 220.0), 2.0)   # nudos/escenas.py: el suelo fino, lo de las tomas de cerca


def ancla_en(o: dict, z: float, hacia) -> np.ndarray:
    """El punto de la corteza del árbol `o` a la altura z que mira hacia `hacia` (en planta): ahí empieza la vuelta de una
    cuerda tendida hacia allá (`utileria.vuelta`)."""
    return U.vuelta(o["en"], o["r"], z, tuple(np.asarray(hacia, float)[:2]), tronco=U.Tronco(o))[0]


def gancho_en_s(G, h, sobre: float = DRIZA_R, rc: float | None = None) -> dict:
    """El gancho en S que cuelga de la cuerda en G (su línea del centro, donde la toca el gancho desde arriba), en el
    plano vertical que va hacia `h`: la curva de arriba pasa por encima de la cuerda y termina por la derecha (+h); la
    de abajo, abierta por la izquierda, es donde se cuelga algo. `sobre`: el radio de lo que cuelga el gancho (la
    cuerda, el alambre de un eslabón o un palo). `rc`: el radio de sus curvas, si no es el de GANCHO (la viga del
    almacén pide uno más grande). Da sus puntos, su radio y W, la línea del centro de su alambre en lo más bajo, donde
    se apoya lo que cuelga."""
    rc, ra = (GANCHO[0] if rc is None else rc), GANCHO[1]
    G, h = np.asarray(G, float), U._unitario(np.asarray(h, float))
    Tc = G + (sobre + ra - rc) * Z
    Bc = Tc - 2 * rc * Z
    a0, a1 = (math.radians(v) for v in GANCHO_ABRE)
    th = np.linspace(a0, 1.5 * math.pi, 50)
    fi = np.linspace(0.5 * math.pi, a1 - 2 * math.pi, 50)
    arriba = Tc + rc * (np.cos(th)[:, None] * h + np.sin(th)[:, None] * Z)
    abajo = Bc + rc * (np.cos(fi)[:, None] * h + np.sin(fi)[:, None] * Z)
    return {"puntos": _unir(arriba, abajo).tolist(), "r": ra, "W": (Bc - rc * Z).tolist(), "h": h.tolist()}


def bolsa(nombre: str, W, w) -> tuple[Objeto, U.Cuerda]:
    """La bolsa de tela colgada de un gancho (W, la línea del centro de su alambre en lo más bajo): el saco de manta de
    la cocina, más chico, y el cordel que cierra su boca y sube al gancho por encima de su alambre, en el plano de w."""
    rc, ra = GANCHO
    r_, baja = BOLSA_CORDEL
    W, w = np.asarray(W, float), U._unitario(np.asarray(w, float))
    perfil = [[p[0] * BOLSA_ESCALA, p[1] * BOLSA_ESCALA] for p in SACO]
    z0, z1 = (v * BOLSA_ESCALA for v in SACO_BOCA)
    boca = W - baja * Z                       # el cordel aprieta la boca a media altura
    fondo = boca - (z0 + z1) / 2 * Z
    rb = 1.5 * BOLSA_ESCALA + r_
    n_ = np.cross(Z, w)
    # Una vuelta a la boca, que termina del lado de w; de ahí sube al gancho, pasa por encima de su alambre y baja del
    # otro lado hasta la boca.
    q = np.linspace(math.radians(20.0), 2 * math.pi, 18)
    anillo = boca + rb * (np.cos(q)[:, None] * w + np.sin(q)[:, None] * n_)
    tope = W + (ra + r_) * Z
    Q = np.vstack([anillo, [boca + rb * w + 2.5 * Z, tope + 0.7 * w, tope - 0.7 * w, boca - rb * w + 2.5 * Z,
                            boca - (rb + 0.4) * w - 0.5 * Z]])
    cordel = U.catmull_rom_puntos(Q)
    saco_ = Objeto(nombre, "bolsa", {"en": fondo.tolist(), "perfil": perfil, "hombro": SACO_HOMBRO * BOLSA_ESCALA,
                                     "boca": [z0, z1], "semilla": 11})
    return saco_, U.Cuerda(f"{nombre}-cordel", cordel, 2 * r_, "real")


def taza_colgada(nombre: str, W, h) -> Objeto:
    """La taza de peltre de la utilería colgada de su asa en un gancho (W, como en `bolsa`): el alambre del gancho pasa
    por el asa a lo largo de h, y la taza cuelga ladeada, con su centro debajo del asa. Da su matriz (del marco de la
    taza de render/blender/utileria.py, con el pie en el origen, al lugar)."""
    R, t, sale, alto = TAZA_ASA
    r = TAZA_R
    H = 2.1 * r
    W, h = np.asarray(W, float), U._unitario(np.asarray(h, float))
    centro_asa = np.array([r + sale, 0.0, alto * H])
    peso = np.array([0.0, 0.0, 0.42 * H])                  # el centro de la taza vacía, un poco abajo del medio
    v = U._unitario(peso - centro_asa)
    # El marco de la taza: su y (el eje del asa) va a h; v, hacia abajo.
    w = np.cross(h, Z)
    Rm = giro_que_lleva([[0.0, 1.0, 0.0], v, np.cross([0.0, 1.0, 0.0], v)], [h, -Z, np.cross(h, -Z)])
    t_ = W + (GANCHO[1] + t) * Z - Rm @ (centro_asa - R * v)
    return Objeto(nombre, "taza-colgada", {"r": r, "matriz": _matriz(Rm, t_).tolist(), "w": w.tolist()})


def prenda_forma(prenda: str, ancho: float, alto: float):
    """Qué puntos (u a lo largo del tendedero, desde el medio; v hacia abajo, desde el tendedero) son de la prenda."""
    def toalla(u, v):
        return np.ones_like(u, bool)

    def camisa(u, v):
        # El cuerpo y las mangas, que bajan desde el hombro (`en_la_manga`). El cuello lo abre `_tela_de_prenda`.
        return (np.abs(u) <= CAMISA_CUERPO * ancho) | en_la_manga(u, v, ancho)[0]

    def panoleta(u, v):
        return v <= alto * (1.0 - np.abs(u) / (ancho / 2)) + 1e-9

    def media(u, v):
        pierna = (np.abs(u) <= 0.28 * ancho) & (v <= 0.78 * alto)
        pie = (v > 0.62 * alto) & (u >= -0.28 * ancho) & (u <= 0.5 * ancho)
        return pierna | pie
    return {"toalla": toalla, "camisa": camisa, "panoleta": panoleta, "media": media}[prenda]


def en_la_manga(u, v, ancho: float, margen: float = 0.0) -> tuple:
    """Dónde queda cada punto de la camisa (u desde su medio, v hacia abajo desde el hombro) respecto de su manga
    (CAMISA_MANGA): si es de la manga (o está a menos de `margen` d de ella), lo que avanza a lo largo de ella desde el
    hombro y lo que baja de su orilla de arriba."""
    largo, sisa, puno, ang = CAMISA_MANGA
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    x = np.abs(u) - CAMISA_CUERPO * ancho
    a_lo_largo, baja = x * c + v * s_, v * c - x * s_
    es = ((a_lo_largo >= -margen) & (a_lo_largo <= largo + margen) & (baja >= -margen)
          & (baja <= sisa + (puno - sisa) * a_lo_largo / largo + margen))
    return es, a_lo_largo, baja


def axila(ancho: float) -> float:
    """Lo que baja la axila de la camisa desde el hombro (d): donde la orilla de abajo de la manga llega al cuerpo."""
    largo, sisa, puno, ang = CAMISA_MANGA
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return sisa / (c - (puno - sisa) * s_ / largo)


def prensas_de(prenda: str, ancho: float) -> list[float]:
    """Dónde va cada prensa de una prenda, a lo largo del tendedero, desde su medio."""
    if prenda == "toalla":
        return [-0.49 * ancho, 0.49 * ancho]
    if prenda == "camisa":
        return [-0.2 * ancho, 0.2 * ancho]
    if prenda == "media":
        return [0.0]
    return [-0.45 * ancho, 0.0, 0.45 * ancho]          # la pañoleta, también en medio: si no, cae entre las puntas


def _arrugas(prenda: str, U_: np.ndarray, baja: np.ndarray, ancho: float, semilla: int) -> np.ndarray:
    """Las arrugas de una prenda lavada (ROPA_ARRUGAS): lo que se sale cada punto de su tela hacia los lados (d), en la
    rejilla `U_` (a lo ancho) por `baja` (lo que baja desde la cuerda). Son lomos largos y angostos que se afinan en
    sus puntas: casi la mitad bajan casi derechos de la cuerda (los que deja el peso) y los demás van en cualquier
    dirección, más bajos (los del exprimido). Las dos capas de una prenda doblada tienen las mismas: van juntas."""
    altos, densidad, (s0, s1) = ROPA_ARRUGAS
    if prenda not in altos:
        return np.zeros_like(U_)
    rng = np.random.default_rng((431, 86, semilla))
    largo = float(baja.max())
    z = np.zeros_like(U_)
    for _ in range(int(round(densidad * ancho * largo))):
        derecha = rng.random() < 0.45
        th = rng.normal(0.0, 0.25) if derecha else rng.uniform(0.0, math.pi)
        cu, cb = rng.uniform(-ancho / 2, ancho / 2), rng.uniform(0.0, largo)
        lo = rng.uniform(12.0, 40.0) if derecha else rng.uniform(8.0, 22.0)
        s = rng.uniform(s0, s1)
        a = rng.uniform(0.5, 1.0) * (1.0 if derecha else 0.8) * rng.choice((-1.0, 1.0))
        du, db = U_ - cu, baja - cb
        a_lo_largo, de_lado = du * math.sin(th) + db * math.cos(th), du * math.cos(th) - db * math.sin(th)
        z += a * np.exp(-(de_lado / s) ** 2) * np.clip(1.0 - (2 * a_lo_largo / lo) ** 2, 0.0, None) ** 2
    return altos[prenda] * z


@functools.lru_cache(maxsize=16)
def _tela_de_prenda(prenda: str, medio: tuple, w: tuple, ancho: float, alto: float, semilla: int) -> tuple:
    """La tela de una prenda colgada del tendedero (numpy, como la bandera): una rejilla de su ancho por su alto, solo
    con lo que es de la prenda (`prenda_forma`), colgada de sus prensas en la cuerda (o doblada por la mitad encima
    de ella: la toalla, y la camisa por los hombros, con el frente de un lado y la espalda del otro), que cae con su
    peso y se mece apenas con el viento, con las arrugas de lavada (`_arrugas`). Da sus vértices, sus caras y su uv (en
    d)."""
    medio, w = np.asarray(medio, float), U._unitario(np.asarray(w, float))
    n_ = U._unitario(np.cross(Z, w))
    doblada = prenda in ROPA_DOBLADAS
    largo = 2 * alto if doblada else alto
    nu, nv = int(round(ancho / ROPA_REJILLA)) + 1, int(round(largo / ROPA_REJILLA)) + 1
    u, v = np.linspace(-ancho / 2, ancho / 2, nu), np.linspace(0.0, largo, nv)
    U_, V_ = np.meshgrid(u, v, indexing="ij")
    afuera = DRIZA_R + 0.15                   # la tela, apoyada en la cuerda
    tope = medio + afuera * Z
    doblez = TOALLA_DOBLEZ * largo if prenda == "toalla" else alto
    if doblada:
        # Doblada encima de la cuerda: una parte de un lado y otra del otro (la toalla, sin emparejar).
        lado = np.where(V_ < doblez, 1.0, -1.0)
        baja = np.abs(V_ - doblez)
    else:
        # Pasa por encima de la cuerda y cuelga de un lado (+n), donde la aprieta la prensa.
        lado, baja = np.ones_like(V_), V_
    def colgada(Uc):
        return (tope + Uc[..., None] * w - baja[..., None] * Z
                + (lado * np.minimum(baja, afuera + 0.1))[..., None] * n_).reshape(-1, 3)
    # Los resortes miden lo de la tela extendida; se cuelga fruncida en sus prensas y con una onda hacia los lados
    # (la misma en las dos mitades de la toalla), que crece al bajar de la cuerda: así hace sus pliegues.
    P0 = colgada(U_)
    r_ = np.random.default_rng((431, 84, semilla))
    # Pliegues a lo largo de lo que cuelga, unos más anchos y otros más finos, un poco inclinados, y algo de desorden.
    onda = sum(r_.uniform(0.4, 1.0) * np.sin(2 * math.pi * (U_ + r_.uniform(-0.25, 0.25) * baja) / r_.uniform(5.0, 24.0)
                                             + r_.uniform(0, 2 * math.pi)) for _ in range(6)) / 2.5
    onda = onda + r_.normal(0.0, 0.08, onda.shape)
    # Las arrugas: la tela las guarda porque sus resortes las miden, así que no se alisan al colgarla.
    arrugas = (_arrugas(prenda, U_, baja, ancho, semilla) * np.minimum(1.0, baja / 6.0)).reshape(-1, 1) * n_
    P0 = P0 + arrugas
    P = colgada(U_ * ROPA_FRUNCE) + (ROPA_ONDA * onda * np.minimum(1.0, baja / 6.0)).reshape(-1, 1) * n_ + arrugas
    dentro = prenda_forma(prenda, ancho, alto)(U_, baja)
    if prenda == "panoleta":
        # Las orillas inclinadas, de cuadros de la rejilla, serían una escalera: la malla pasa un poco de ellas y el
        # material de render/blender/lugares.py la corta derecha.
        dentro |= prenda_forma(prenda, ancho + 4 * ROPA_REJILLA, alto + 2 * ROPA_REJILLA)(U_, V_)
    if prenda == "camisa":
        # Las orillas inclinadas de las mangas, como las de la pañoleta: la malla pasa un poco de ellas y el material
        # las corta derechas.
        dentro |= en_la_manga(U_, baja, ancho, 1.5 * ROPA_REJILLA)[0]
        # El cuello, abierto en las dos capas: la malla llega un poco adentro y el material lo corta redondo (en la
        # rejilla sería una escalera).
        a_, h_frente, h_espalda = CAMISA_CUELLO
        hondo = np.where(lado > 0, h_frente, h_espalda) * alto
        dentro &= (np.hypot(U_ / (a_ * ancho), baja / hondo) - 1.0) * hondo > -1.0
    idx = np.arange(nu * nv).reshape(nu, nv)
    if doblada and prenda != "camisa":
        fijo = idx[:, int(np.argmin(np.abs(v - doblez)))]
    elif doblada:
        # Colgada de los hombros, solo de sus dos prensas (con todo el doblez quieto, las mangas no caían).
        f0 = int(np.argmin(np.abs(v - doblez)))
        fijo = np.unique([idx[i, f0] for x in prensas_de(prenda, ancho) for i in np.flatnonzero(np.abs(u - x) <= 1.6)])
    else:
        # Cada prensa aprieta unos 2 cm del borde de arriba.
        fijo = np.unique([idx[i, 0] for x in prensas_de(prenda, ancho) for i in np.flatnonzero(np.abs(u - x) <= 1.6)]
                         or [idx[int(np.argmin(np.abs(u - x))), 0] for x in prensas_de(prenda, ancho)])
    vale = dentro.ravel()
    grupos = []
    for I, J, k in _resortes(nu, nv):
        m = vale[I] & vale[J]
        grupos.append((I[m], J[m], k if k == 1.0 else ROPA_DOBLEZ, np.linalg.norm(P0[I[m]] - P0[J[m]], axis=1)))
    if doblada:
        # Cada punto de una parte y el que le queda enfrente, en la otra.
        f = int(np.argmin(np.abs(v - doblez)))
        j = np.arange(f)
        j = j[2 * f - j < nv]
        frente, atras = idx[:, j].ravel(), idx[:, 2 * f - j].ravel()
        # Lo que se aparta cada par: lo justo para no cruzarse; en las costuras de la camisa (sus orillas, salvo el
        # cuello, el ruedo y los puños), pegados.
        aparte = np.full(len(frente), 0.6)
        costura = np.zeros(len(frente), bool)
        if prenda == "camisa":
            orilla = dentro & ~(np.pad(dentro, 1)[2:, 1:-1] & np.pad(dentro, 1)[:-2, 1:-1]
                                & np.pad(dentro, 1)[1:-1, 2:] & np.pad(dentro, 1)[1:-1, :-2])
            es_manga, a_lo_largo, _ = en_la_manga(U_, baja, ancho)
            abierta = (baja > alto - 1.0) | (es_manga & (a_lo_largo > CAMISA_MANGA[0] - 1.5 * ROPA_REJILLA))
            cosida = (orilla & ~abierta & (np.abs(U_) >= CAMISA_CUERPO * ancho - 1.0)).ravel()
            costura = cosida[frente] & cosida[atras]
            aparte[costura] = CAMISA_COSTURA
    libre = np.ones(len(P))
    libre[fijo] = 0.0
    fp = P[fijo].copy()
    rng = np.random.default_rng((431, 83, semilla))
    fase = rng.uniform(0, 2 * math.pi)
    empuja, rafaga = ROPA_VIENTO
    antes = P.copy()
    pasos, vueltas = ROPA_PASOS
    for paso in range(pasos):
        vel = P - antes
        r = 1.0 + rafaga * math.sin(0.05 * paso + fase)
        F = (-0.006 * Z + empuja * r * n_)[None] * vale[:, None]
        antes, P = P, P + 0.97 * vel + F * libre[:, None]
        P[fijo] = fp
        for _ in range(vueltas):
            for I, J, k, largo0 in grupos:
                d = P[J] - P[I]
                dist = np.maximum(np.linalg.norm(d, axis=1), 1e-9)
                wi, wj = libre[I], libre[J]
                c = k * (dist - largo0) / dist / np.maximum(wi + wj, 1e-9)
                P[I] += (c * wi)[:, None] * d
                P[J] -= (c * wj)[:, None] * d
            # Nada dentro de la cuerda: lo que entra, afuera de ella.
            q = P - medio
            radial = q - (q @ w)[:, None] * w
            dist = np.maximum(np.linalg.norm(radial, axis=1), 1e-9)
            P += (np.maximum(0.0, afuera - dist) / dist)[:, None] * radial
            # Ni más arriba de la cuerda: la tela fruncida que se apoya encima no se levanta.
            q = P - medio
            P[:, 2] -= np.maximum(0.0, q[:, 2] - (q @ w) * w[2] - afuera - 0.1)
            if doblada:
                # Las dos mitades de la toalla no se cruzan.
                falta = (aparte - (P[frente] - P[atras]) @ n_) / 2
                falta = np.where(costura, falta, np.maximum(0.0, falta))
                P[frente] += (falta * libre[frente])[:, None] * n_
                P[atras] -= (falta * libre[atras])[:, None] * n_
                if prenda in ROPA_COSIDA:
                    # Cosidas: cada punto de la espalda, detrás del suyo del frente, sin correrse de lado ni de alto.
                    d = P[frente] - P[atras]
                    d = (d - (d @ n_)[:, None] * n_) / 2
                    P[frente] -= libre[frente][:, None] * d
                    P[atras] += libre[atras][:, None] * d
    caras = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            q = [idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]]
            if vale[q].all():
                caras.append(q)
    usados = np.unique(np.asarray(caras).ravel())
    nuevo = -np.ones(len(P), int)
    nuevo[usados] = np.arange(len(usados))
    uv = np.column_stack([U_.ravel() + ancho / 2, V_.ravel()])
    return P[usados], nuevo[np.asarray(caras)], uv[usados]


def malla_ropa(d: dict) -> dict:
    """La malla de una prenda: la tela que cae (`_tela_de_prenda`) o, la media, su tubo (`_media_colgada`; su uv va
    por esquina de cada cara, para que no tenga costura)."""
    if d["prenda"] == "media":
        V, F, uv = _media_colgada(tuple(d["medio"]), tuple(d["w"]), int(d["semilla"]))
    else:
        V, F, uv = _tela_de_prenda(d["prenda"], tuple(d["medio"]), tuple(d["w"]), float(d["ancho"]), float(d["alto"]),
                                   int(d["semilla"]))
    return {"V": V.copy(), "F": F.copy(), "uv": uv.copy()}


@functools.lru_cache(maxsize=4)
def _media_colgada(medio: tuple, w: tuple, semilla: int) -> tuple:
    """Una media colgada de su prensa por el puño (Gabriel, 7 dic: eran dos bloques grises; con caña, talón y punta,
    colgando con su peso): un tubo aplastado, sus dos capas con las orillas redondas, a lo largo de su eje. La caña baja
    recta; en el talón el eje se dobla (MEDIA) y la orilla de atrás se abomba; el pie cae ladeado hacia +w, un poco
    torcido, hasta la punta redonda. Arriba, el puño, delgado, apretado entre la cuerda y la prensa (del lado de +n);
    abajo, al tobillo, unas arrugas. Da sus vértices, sus caras y su uv por esquina, en d: alrededor, de 0 a dos veces
    su ancho; a lo largo, desde el puño."""
    cana, pie, ancho, grueso, angulo, r_t = MEDIA
    medio, w = np.asarray(medio, float), U._unitario(np.asarray(w, float))
    n_ = U._unitario(np.cross(Z, w))
    rng = np.random.default_rng((431, 85, semilla))
    ang = math.radians(angulo + rng.uniform(-6.0, 6.0))
    tuerce = math.radians(rng.uniform(-10.0, 10.0))
    L = cana + pie
    s = np.arange(0.0, L + 1e-9, 0.8)
    t = np.clip((s - (cana - r_t * ang / 2)) / (r_t * ang), 0.0, 1.0)
    t = t * t * (3 - 2 * t)
    phi, tw = ang * t, tuerce * t
    d = (np.sin(phi)[:, None] * (np.cos(tw)[:, None] * w + np.sin(tw)[:, None] * n_) - np.cos(phi)[:, None] * Z)
    G = 0.3 + (grueso - 0.3) * np.clip(s / 4.0, 0.0, 1.0)            # el puño, apretado por la prensa
    C = medio + 0.3 * Z + np.r_[[[0.0, 0.0, 0.0]], np.cumsum(0.5 * (d[1:] + d[:-1]) * np.diff(s)[:, None], axis=0)]
    C = C + (0.6 + G / 2)[:, None] * n_
    # El ancho: el puño un poco más angosto, el pie apenas más y la punta redonda.
    W = np.interp(s, [0.0, 3.0, cana, L], [ancho - 1.0, ancho, ancho, 0.95 * ancho])
    r_p = 0.95 * ancho / 2
    W = np.where(s > L - r_p, 2 * r_p * np.sqrt(np.clip(1 - ((s - (L - r_p)) / r_p) ** 2, 0.0, 1.0)), W)
    W = np.maximum(W, 0.6)
    lomo = 2.2 * np.exp(-((s - cana - 1.0) / 3.5) ** 2)              # el talón, que se abomba atrás
    lados = 32
    th = np.linspace(0.0, 2 * math.pi, lados, endpoint=False)
    V = []
    for k in range(len(s)):
        lado = U._unitario(np.cross(d[k], n_))                        # +: adelante (la canilla, el empeine)
        hondo = np.cross(lado, d[k])
        c, sn = np.cos(th), np.sin(th)
        x = W[k] / 2 * c + lomo[k] * np.minimum(c, 0.0) ** 2 * -1.0
        arruga = 0.25 * np.sin(2 * math.pi * s[k] / 2.4) * math.exp(-((s[k] - cana) / 4.0) ** 2) * np.maximum(c, 0.0)
        y = G[k] / 2 * sn + arruga
        V.append(C[k] + x[:, None] * lado + y[:, None] * hondo)
    V = np.vstack(V)
    F, uv = [], []
    for k in range(len(s) - 1):
        for j in range(lados):
            j1 = (j + 1) % lados
            F.append([k * lados + j, k * lados + j1, (k + 1) * lados + j1, (k + 1) * lados + j])
            u0, u1 = 2 * ancho * j / lados, 2 * ancho * (j + 1) / lados
            uv += [(u0, s[k]), (u1, s[k]), (u1, s[k + 1]), (u0, s[k + 1])]
    return V, np.asarray(F, np.int64), np.asarray(uv, float)


def prensa(nombre: str, en, w) -> Objeto:
    """Una prensa de ropa de madera, parada sobre la cuerda en `en` (la línea del centro de la cuerda), atravesada a ella
    (w): aprieta la tela contra la cuerda."""
    return Objeto(nombre, "prensa", {"en": [float(v) for v in en], "w": U._unitario(np.asarray(w, float)).tolist(),
                                     "medidas": list(PRENSA)})


def margarita_en(X) -> tuple[np.ndarray, float]:
    """El centro de la margarita de la ficha y el radio que encierra sus dos senos: donde la cuerda da la vuelta a lo
    largo de x (sus dos senos), a medio camino."""
    X = np.asarray(X, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    x = np.interp(np.arange(0.0, s[-1], 0.5), s, X[:, 0])
    dx = np.diff(np.convolve(x, np.ones(9) / 9, mode="same"))
    vuelve = np.flatnonzero(np.sign(dx[4:-5]) != np.sign(dx[5:-4])) + 5
    if len(vuelve) < 2:
        return nucleo(X), 12.0
    x0, x1 = float(x[vuelve].min()), float(x[vuelve].max())
    c = X[(X[:, 0] >= x0) & (X[:, 0] <= x1)].mean(axis=0)
    c[0] = (x0 + x1) / 2
    return c, (x1 - x0) / 2 + MARGARITA_MAS


def arboles() -> Lugar:
    """Los árboles: tres eucaliptos de 30 cm. Entre A y B, a 1,7 m, el tendedero de argollas, con tres mariposas
    alpinas: de cada una cuelga un gancho en S, con la bolsa de tela, la taza y el farol. Entre B y C, el tendedero
    largo, tenso con la margarita en medio, con la ropa colgada de sus prensas: la toalla, la camisa, la pañoleta y las
    medias. En el árbol A, la rama alta a 3,5 m (`rama_alta`): por encima pasa la cuerda del puño de mono, que cuelga
    del otro lado. Cada árbol, con la copa en sus ramas altas."""
    from .escenas33.puntas import tendido
    objetos = [U.arbol(n, en, ARBOLES_R, 21 + k) for k, (n, en) in enumerate(ARBOLES_EN.items())]
    a, b, c = (o.datos for o in objetos)
    rama_ = rama_alta("rama", objetos[0], *RAMA_ARBOLES)
    objetos.append(rama_)
    # El tendedero de argollas: cada mariposa baja con lo que cuelga, y su gaza cae en el gancho.
    A0, B0 = ancla_en(a, ARGOLLAS_ALTO, b["en"]), ancla_en(b, ARGOLLAS_ALTO, a["en"])
    w = U._unitario((B0 - A0) * [1.0, 1.0, 0.0])
    h = np.cross(Z, w)
    ea, eb = np.array([*a["en"], 0.0]), np.array([*b["en"], 0.0])
    argollas, cuerdas = [], []
    for k, (s, baja, que) in enumerate(ARGOLLAS, 1):
        p = ea + s * U._unitario(eb - ea)
        t = ((p - A0) @ w) / ((B0 - A0) @ w)
        M = A0 + t * (B0 - A0) - baja * Z
        M[:2] = p[:2]
        G = M - MARIPOSA_GAZA * Z
        g = gancho_en_s(G, h)
        objetos.append(Objeto(f"gancho-{k}", "gancho", {"puntos": g["puntos"], "r": g["r"]},
                              Choque("barrido", {"puntos": g["puntos"], "radio": g["r"]}, metal=True)))
        W = np.asarray(g["W"])
        if que == "bolsa":
            saco_, cordel = bolsa("bolsa", W, w)
            objetos.append(saco_)
            cuerdas.append(cordel)
        elif que == "taza":
            objetos.append(taza_colgada("taza", W, h))
        else:
            objetos.append(farol("farol", W + (GANCHO[1] + FAROL_ALAMBRE) * Z, math.degrees(math.atan2(w[1], w[0]))))
        argollas.append({"centro": M.tolist(), "gaza": G.tolist(), "que": que})
    # El tendedero largo, tenso, con la ropa: la cuerda es la recta con su comba, salvo en la margarita.
    B1, C1 = tendido(b, c, LARGO_ALTO)
    wl = U._unitario((C1 - B1) * [1.0, 1.0, 0.0])
    L_ = float(np.linalg.norm((C1 - B1)[:2]))
    eb_ = np.array([*b["en"], 0.0])
    linea = U.recta(B1, C1, LARGO_COMBA, 400)
    ropa = []
    for k, (prenda, desde, ancho, cuelga, color) in enumerate(ROPA, 1):
        s_medio = desde + ancho / 2 - (B1 - eb_) @ wl
        j = int(np.argmin(np.abs((linea - B1) @ wl - s_medio)))
        medio, tangente = linea[j], _hacia(linea, j - 2, j + 2)     # la prenda sigue la cuerda donde cuelga
        nombre = f"{prenda}-{k}"
        objetos.append(Objeto(nombre, "ropa", {"prenda": prenda, "medio": medio.tolist(), "w": tangente.tolist(),
                                              "ancho": ancho, "alto": cuelga, "color": list(color),
                                              "ribete": list(RIBETE), "semilla": k,
                                              **({"cana": MEDIA[0]} if prenda == "media" else {}),
                                              **({"forma": {"cuerpo": CAMISA_CUERPO, "manga": list(CAMISA_MANGA),
                                                            "cuello": list(CAMISA_CUELLO), "axila": axila(ancho)}}
                                                 if prenda == "camisa" else {})}))
        for j, x in enumerate(prensas_de(prenda, ancho)):
            q = linea[int(np.argmin(np.abs((linea - B1) @ wl - (s_medio + ROPA_FRUNCE * x))))]   # fruncida
            objetos.append(prensa(f"prensa-{k}-{j + 1}", q, wl))
        ropa.append(nombre)
    # El puño de mono, colgado del otro lado de la rama.
    C_, r_, u_ = en_la_rama(rama_.datos, PUNO_EN)
    lado = U._unitario(np.cross(Z, u_))
    puno = C_ + (r_ + DRIZA_R) * lado
    puno[2] = PUNO_ALTO
    for k, o in enumerate(objetos[:3]):
        objetos.append(Objeto(f"copa-{'abc'[k]}", "copa", {"arbol": o.nombre, "semilla": 31 + k}))
    l = Lugar("arboles", "Los árboles", objetos, cuerdas, focos={}, hierba=[], referencia={}, tomas=[])
    l.nudos = [("argollas", "mariposa-alpina", {"como": "argollas", "arboles": ["arbol-a", "arbol-b"],
                                                  "alto": ARGOLLAS_ALTO, "argollas": argollas}),
               ("largo", "margarita", {"como": "tendedero-largo", "arboles": ["arbol-b", "arbol-c"],
                                         "alto": LARGO_ALTO, "ropa": ropa}),
               ("puno", "puno-de-mono", {"como": "puno", "rama": "rama", "en": PUNO_EN, "puno": puno.tolist()})]
    Mm = B1 + (C1 - B1) / 2 - LARGO_COMBA * Z
    l.focos = {"mariposa-alpina": argollas[1]["centro"], "margarita": Mm.tolist(), "puno-de-mono": puno.tolist()}
    l.hierba = [(-250.0, -120.0), (200.0, 40.0), (-520.0, -200.0), (380.0, 120.0), (-120.0, 180.0)]
    l.referencia = {"pos": (-330.0, -1000.0, 230.0), "mira": (-180.0, 60.0, 200.0)}
    sol = U.sol_en_planta(l)
    sol = np.array([sol[0], sol[1], 0.0]) / math.hypot(sol[0], sol[1])
    M2, M3 = (np.asarray(argollas[k]["centro"]) for k in (1, 2))
    lado_a = math.copysign(1.0, sol @ h)
    lado_l = math.copysign(1.0, sol @ np.cross(Z, wl))
    camisa = np.asarray(l.objeto("camisa-2").datos["medio"])
    l.tomas = [
        Toma("lugares-arboles", "Los árboles, de lejos",
             "Los tres eucaliptos con sus dos tendederos: el de argollas, con la bolsa, la taza y el farol colgados de "
             "sus mariposas, y el largo, con la ropa; en el árbol A, la rama alta con la cuerda del puño de mono.",
             camara=dict(l.referencia), fov=40.0),
        Toma("lugares-arboles-argollas", "El tendedero de argollas",
             "El tendedero de A a B con tres copias de la mariposa alpina: de la gaza de cada una cuelga un gancho en S "
             "con la bolsa de tela, la taza de peltre y el farol.",
             camara={"pos": tuple(M2 + 260.0 * lado_a * h - 120.0 * w + [0.0, 0.0, -30.0]),
                     "mira": tuple(M2 + [0.0, 0.0, -22.0])}, fov=40.0),
        Toma("lugares-arboles-mariposa", "La mariposa alpina, de cerca",
             "La copia de la mariposa alpina apretada de la ficha en el tendedero; su gaza, abajo, con el gancho de la "
             "taza.",
             camara={"pos": tuple(M2 + 46.0 * lado_a * h - 14.0 * w + [0.0, 0.0, -6.0]),
                     "mira": tuple(M2 + [0.0, 0.0, -9.0])}, fov=34.0),
        Toma("lugares-arboles-farol", "El farol en su gancho",
             "La tercera mariposa, con el gancho en S en su gaza y el farol colgado de su asa.",
             camara={"pos": tuple(M3 + 110.0 * lado_a * h + 27.0 * w + [0.0, 0.0, -30.0]),
                     "mira": tuple(M3 + [0.0, 0.0, -37.0])}, fov=38.0),
        Toma("lugares-arboles-margarita", "La margarita en el tendedero largo",
             "La copia de la margarita apretada de la ficha, en medio del tendedero largo: le quita lo que sobraba y lo "
             "deja tenso.",
             camara={"pos": tuple(Mm + 44.0 * lado_l * np.cross(Z, wl) + [0.0, 0.0, -4.0]),
                     "mira": tuple(Mm + [0.0, 0.0, -1.0])}, fov=34.0),
        Toma("lugares-arboles-ropa", "La ropa en el tendedero largo",
             "La toalla, la camisa, la pañoleta y las medias, colgadas con sus prensas del tendedero de B a C.",
             camara={"pos": tuple(Mm + 330.0 * lado_l * np.cross(Z, wl) + [0.0, 0.0, -50.0]),
                     "mira": tuple(Mm + [0.0, 0.0, -35.0])}, fov=44.0),
        Toma("lugares-arboles-prensas", "La camisa y sus prensas",
             "La camisa colgada de los hombros, con dos prensas de madera que la aprietan contra la cuerda.",
             camara={"pos": tuple(camisa + 95.0 * lado_l * np.cross(Z, wl) + [0.0, 0.0, -12.0]),
                     "mira": tuple(camisa + [0.0, 0.0, -20.0])}, fov=36.0),
        Toma("lugares-arboles-rama", "La cuerda sobre la rama alta",
             "La rama alta del árbol A, a 3,5 m, gruesa en la base y con la punta curva: por encima pasa la cuerda, "
             "con el puño de mono colgado del otro lado. Con el sol de lado (antes, a contraluz).",
             camara={"pos": tuple(C_ + [300.0, 330.0, -150.0]), "mira": tuple(C_ + [-40.0, 0.0, -140.0])}, fov=44.0),
        Toma("lugares-arboles-puno", "El puño de mono, de cerca",
             "La copia del puño de mono en la punta de la cuerda, que cuelga de la rama.",
             camara={"pos": tuple(puno + [-22.0, -42.0, 6.0]), "mira": tuple(puno + [0.0, 0.0, 2.0])}, fov=34.0),
    ]
    return l


def _poner_argollas(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """El tendedero de argollas: de una vuelta en el árbol A a otra en el B, con las tres copias de la mariposa alpina.
    Cada copia, con un tramo hacia cada árbol y la gaza abajo, va donde su gaza cae en su gancho; entre ellas, la cuerda
    con su comba."""
    X, h = U.apretado(slug, aviso=aviso)
    c = nucleo(X)
    dentro = np.flatnonzero(np.linalg.norm(X - c, axis=1) < MARIPOSA_ENTRA)
    i0, i1 = int(dentro[0]), int(dentro[-1])
    tramo = X[i0:i1 + 1]
    g = tramo[int(np.argmax(np.linalg.norm(tramo - c, axis=1)))]
    a, b = (l.objeto(n).datos for n in p["arboles"])
    A0, B0 = ancla_en(a, p["alto"], b["en"]), ancla_en(b, p["alto"], a["en"])
    puntos = [A0] + [np.asarray(q["centro"], float) for q in p["argollas"]] + [B0]
    partes = [U.vuelta(a["en"], a["r"], p["alto"], tuple(b["en"]), tronco=U.Tronco(a))[::-1]]
    sale, t_sale = A0, U._unitario(puntos[1] - A0)
    for k, q in enumerate(p["argollas"], 1):
        M = puntos[k]
        R = giro_que_lleva([U._unitario(X[i0] - c), U._unitario(X[i1] - c), U._unitario(g - c)],
                           [U._unitario(puntos[k - 1] - M), U._unitario(puntos[k + 1] - M), -Z])
        Y = (tramo - c) @ R.T
        # Donde la gaza cae en el gancho: lo más bajo de la gaza, en su punto.
        Y += np.asarray(q["gaza"], float) - Y[int(np.argmin(Y[:, 2]))]
        partes.append(_tramo(sale, t_sale, Y[0], _hacia(Y, 0, 3), ARGOLLAS_COMBA, 80, mano=6.0))
        partes.append(Y)
        sale, t_sale = Y[-1], _hacia(Y, -4, -1)
    partes.append(_tramo(sale, t_sale, B0, U._unitario(B0 - sale), ARGOLLAS_COMBA, 80, mano=6.0))
    partes.append(U.vuelta(b["en"], b["r"], p["alto"], tuple(a["en"]), tronco=U.Tronco(b)))
    datos["cuerdas"].append(_malla(nombre, _unir(*partes), carpeta, 1.0, TENDEDERO_ESTILO, h))


def _poner_largo(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """El tendedero largo, atado al árbol B y al C con una media llave y dos cotes (Gabriel, 21 dic): la recta con su comba,
    y en medio la copia de la margarita, que le quitó lo que sobraba: sus dos tramos van hacia cada árbol, y sus senos, de lado (su cara, de
    frente a quien mira el tendedero)."""
    from .escenas33.puntas import en_el_arbol, tendido
    X, h = U.apretado(slug, aviso=aviso)
    c, R_ = margarita_en(X)
    b, c_ = (l.objeto(n).datos for n in p["arboles"])
    B1, C1 = tendido(b, c_, p["alto"])
    linea = U.recta(B1, C1, LARGO_COMBA, 400)
    M = linea[len(linea) // 2]
    dentro = np.flatnonzero(np.linalg.norm(X - c, axis=1) < R_)
    i0, i1 = int(dentro[0]), int(dentro[-1])
    wl = U._unitario(C1 - B1)
    Rm = giro_que_lleva([U._unitario(X[i0] - c), U._unitario(X[i1] - c), Z],
                        [-wl, wl, U._unitario(np.cross(Z, wl))])
    Y = (X[i0:i1 + 1] - c) @ Rm.T + M
    cerca = np.linalg.norm(linea - M, axis=1) < R_ + 8.0
    j0, j1 = int(np.flatnonzero(cerca)[0]), int(np.flatnonzero(cerca)[-1])
    antes = _tramo(linea[j0], _hacia(linea, j0 - 3, j0), Y[0], _hacia(Y, 0, 3), 0.0, 30, mano=3.0)
    despues = _tramo(Y[-1], _hacia(Y, -4, -1), linea[j1], _hacia(linea, j1, j1 + 3), 0.0, 30, mano=3.0)
    P = _unir(en_el_arbol(b, p["alto"], C1), linea[:j0 + 1], antes, Y, despues, linea[j1:],
              en_el_arbol(c_, p["alto"], B1)[::-1])
    datos["cuerdas"].append(_malla(nombre, P, carpeta, 1.0, TENDEDERO_ESTILO, h))


def _poner_puno(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """La cuerda del puño de mono: la copia del puño cuelga en `puno`, con su firme hacia arriba; la cuerda sube, pasa
    por encima de la rama y baja del otro lado hasta la tierra, donde sigue un poco."""
    X, h = U.apretado(slug, aviso=aviso)
    c = (X[len(X) // 10:].min(0) + X[len(X) // 10:].max(0)) / 2
    i0 = entra(X, c, PUNO_ENTRA)
    R = giro_que_lleva([U._unitario(X[i0] - c), [0.0, 0.0, 1.0]],
                       [Z, U._unitario(np.cross(Z, en_la_rama(l.objeto(p["rama"]).datos, p["en"])[2]))])
    Y = (X[i0:] - c) @ R.T + np.asarray(p["puno"], float)
    sube = sobre_la_rama(l.objeto(p["rama"]).datos, p["en"], Y[0], Z, cola=80.0, lejos=140.0)
    datos["cuerdas"].append(_malla(nombre, _unir(sube[::-1], Y), carpeta, 1.0, PUNO_ESTILO, h))


def _guardar_arboles(o: dict, carpeta: Path) -> None:
    """La malla de una prenda, en `carpeta`, para render/blender/lugares.py."""
    carpeta.mkdir(parents=True, exist_ok=True)
    m = malla_ropa(o)
    ruta = carpeta / f"{o['nombre']}.npz"
    np.savez(ruta, vertices=m["V"].astype(np.float32), caras=m["F"].astype(np.int32), uv=m["uv"].astype(np.float32))
    o["malla"] = str(ruta)


# --------------------------------------------------------------------------
# El fogón (T19): el amarre trípode
# --------------------------------------------------------------------------
# El trípode de tres palos sobre el fuego, con la olla colgada de una cadena; alrededor, tres troncos para sentarse, el
# balde con agua y una pila chica de leña; el fuego, dentro de un aro de piedras. Todo en d, con el centro del fuego en
# el origen.
TRIPODE_R, TRIPODE_LARGO = 2.5, 250.0   # los palos: 4 cm (los de la ficha) y 2 m
TRIPODE_AMARRE = 225.0        # del pie de la pata del medio al centro del amarre, a lo largo del palo (1,8 m)
TRIPODE_PIES = 112.5          # del centro del fuego a cada pie, en planta (90 cm): afuera del aro de piedras
TRIPODE_ENTRA = 4.0           # lo que cada pata entra en la tierra, a lo largo del palo (3 cm)
TRIPODE_CORRE = (4.0, -2.25, -1.75)  # lo que se corre cada pata en el amarre hacia la cara de la ficha (la de delante,
                              # la del medio y la de atrás): así se cruzan bajo el amarre tocándose, sin entrar una en otra
TRIPODE_MEZCLA = 0.8          # d: cómo se reparte la copia entre dos palos vecinos (`tripode_abierto`)
TRIPODE_RELAJA = 4000         # las vueltas de la relajación de la copia en las patas abiertas (unos 15 s)
CADENA = (2.75, 1.5, 0.22)    # el eslabón por dentro, su largo (22 mm) y su ancho (12 mm), y el radio de su alambre
CADENA_HOLGURA = 1.2          # d: lo que el lazo de la cadena queda flojo alrededor de las patas
LAZO_CURVA = (35.0, 10.0, 22.0)   # los eslabones del lazo: en lo derecho, acostados y parados, como los que cuelgan;
#   en las vueltas cerradas alrededor de las patas, inclinados hasta 35° (acostados y parados, ahí se metían 1,7 mm uno
#   en otro; así, 1,3), según lo que dobla la cadena en cada junta (de 10 a 22°). Todos inclinados 45°, uno para cada
#   lado, se veían de lado como un resorte (Gabriel, 7 dic).
CADENA_LAZO = 1.0             # d: del cruce de las patas de afuera a la altura del lazo, hacia abajo
OLLA_ASA = ((15.6, 12.6), 1.25, 16.4)
#   la olla de peltre (`pot_enamel_01`, de 18 cm), medida en su malla: el centro de la barra de cada una de sus asas
#   (afuera, a lo largo de su x, y su alto desde el fondo), el radio de la vuelta del asa de alambre alrededor de esa
#   barra y lo que sube el arco del asa sobre la barra
OLLA_FONDO = 69.0             # el fondo de la olla colgada, a 55 cm de la tierra
OLLA_R_COLGADA = 11.25        # d: el radio del cuerpo de la olla, el del modelo (render/blender/utileria.py, OLLA_R)
TAPA_EN = (100.0, 215.0, -45.0)   # la tapa de la olla, en la tierra junto al balde: hacia dónde, a cuánto y lo que la
                                  # corre a lo largo del tronco
FUEGO = (7, 46.0, (3.0, 4.6), 9.0)   # la leña en estrella: cuántos pedazos, hasta dónde llegan desde el centro, su
                                     # radio y dónde empiezan (las puntas de adentro, sobre las brasas)
BRASAS = (60, 15.0, (0.9, 2.4), 28.0)   # las brasas: cuántas, hasta dónde, su tamaño y el radio de la ceniza
LLAMA_ALTO = 47.0             # d: hasta dónde llega la llama (38 cm, Gabriel, 7 dic: no más grande, y sin tocar la olla)
TRONCOS_FOGON = ((180.0, 20.0, 150.0), (100.0, 18.0, 140.0), (-105.0, 20.0, 150.0))
#   los tres troncos para sentarse, a 2 m del centro: hacia dónde (grados desde la cara de la ficha), su radio y su largo
FOGON_TRONCOS_A = 250.0
BALDE_FOGON = (100.0, 205.0, 70.0)   # el balde con agua, junto al segundo tronco: hacia dónde, a cuánto y lo que lo
                                     # corre a lo largo del tronco
BALDE_AGUA = 24.0             # d: el agua del balde, de 32,5 d de alto
PILA_FOGON = (-120.0, 360.0, (100.0, 50.0, 50.0))   # la pila chica, detrás del tercer tronco: hacia dónde, a cuánto y
                                                   # sus medidas (sin lona)
PIEDRA_PATA = ("rock_moss_set_01_rock05", 0.075, 14.0)   # la piedra que traba la pata de delante: cuál, su escala y
                                                        # del eje de la pata a su centro, hacia afuera
FINOS_FOGON = ((-320.0, 320.0), (-300.0, 320.0), 2.0)    # nudos/escenas.py: el suelo fino, lo de las tomas de cerca
FOGON_TAPADO = 92.0           # d: donde va el aro de piedras no crece el pasto
# El aro de piedras (`stone_fire_pit`, CC0; Gabriel, 7 dic), de 1,45 m, medido en su malla: un hoyo de 19 cm con su borde
# de piedras, que suben hasta 24 d sobre la tierra; su origen está en la tierra. El hoyo queda bajo la tierra del lugar,
# y el fuego va en ella, dentro del aro. El centro del aro, corrido del origen (en d, ya con z hacia arriba), y lo de
# adentro de las piedras a la altura de la tierra (de 60 a 72 d del centro): ahí cabe la leña.
ARO_FOGON = "modelos/stone_fire_pit/stone_fire_pit_2k.gltf"
ARO_CENTRO = (-1.47, -1.03)
ARO_ADENTRO = 60.0
ARO_GIRO = 15.0               # grados: cómo va girado el aro, desde la cara de la ficha
TRIPODE_ESTILO = "real"


@functools.lru_cache(maxsize=4)
def _palos_de_la_ficha(slug: str = "amarre-tripode"):
    from .anfitrion import Palos
    from .spec import cargar
    return Palos(cargar(slug).anfitrion)


def _girar_hacia(u) -> np.ndarray:
    """El giro más corto que lleva z a u (unitario)."""
    u = U._unitario(np.asarray(u, float))
    k = np.cross(Z, u)
    s, c = float(np.linalg.norm(k)), float(u[2])
    if s < 1e-12:
        return np.eye(3)
    k /= s
    K = np.array([[0.0, -k[2], k[1]], [k[2], 0.0, -k[0]], [-k[1], k[0], 0.0]])
    return np.eye(3) + s * K + (1 - c) * K @ K


def patas_del_tripode(frente: float, corre=None) -> dict:
    """Las tres patas del trípode sobre el centro del fuego, con la cara de la ficha (la de arriba de sus palos) hacia
    `frente` (grados desde x, en planta). Se abren como dice la ficha: las dos de afuera se cruzan bajo el amarre y la
    del medio va hacia el otro lado. Cada una se corre en el amarre hacia la cara de la ficha lo que dice
    TRIPODE_CORRE, para que no entren una en otra: la de delante de la ficha (0) cruza por delante de la de atrás (2).

    Da `centro` (el del amarre) y, por pata: `pie` (donde entra en la tierra), `a` y `b` (sus puntas, la de abajo
    enterrada), `u` (su eje, hacia arriba) y `M`, la matriz que lleva su palo de la ficha a la pata con el centro del
    amarre en su lugar (las puntas de los palos de la ficha, hacia -x, van arriba)."""
    pa = _palos_de_la_ficha()
    F = _horizontal(frente)
    E1 = np.cross(Z, F)
    rho = TRIPODE_PIES
    H = math.sqrt(TRIPODE_AMARRE ** 2 - rho ** 2)
    O = H * Z
    R0 = np.column_stack([-Z, E1, F])
    pies = [rho * (0.5 * F + math.sqrt(0.75) * E1), -rho * F, rho * (0.5 * F - math.sqrt(0.75) * E1)]
    corre = TRIPODE_CORRE if corre is None else corre
    patas = []
    for i, (pie, c) in enumerate(zip(pies, corre)):
        Q = O + pa.ys[i] * E1 + c * F
        u = U._unitario(Q - pie)
        R = _girar_hacia(u) @ R0
        a = pie - TRIPODE_ENTRA * u
        patas.append({"pie": pie.tolist(), "a": a.tolist(), "b": (a + TRIPODE_LARGO * u).tolist(), "u": u.tolist(),
                      "M": _matriz(R, Q - R @ np.array([0.0, pa.ys[i], pa.zc])).tolist(), "Q": Q.tolist()})
    return {"centro": O.tolist(), "frente": F.tolist(), "lado": E1.tolist(), "patas": patas}


def _empujar_de_las_patas(Y, patas, rb: float, vueltas: int = 4) -> np.ndarray:
    """Saca de cada pata, hacia afuera de su eje, lo que quedó a menos de rb de él."""
    Y = np.array(Y, float)
    for _ in range(vueltas):
        for p in patas:
            a, u = np.asarray(p["a"], float), np.asarray(p["u"], float)
            v = Y - a
            s = v @ u
            radial = v - s[:, None] * u
            r = np.linalg.norm(radial, axis=1)
            m = (r < rb) & (s > 0.0) & (s < TRIPODE_LARGO)
            Y[m] += ((rb - r[m]) / np.maximum(r[m], 1e-9))[:, None] * radial[m]
    return Y


def tripode_abierto(X, tripode: dict, h: float, pa=None, vueltas: int | None = None) -> np.ndarray:
    """La copia del amarre trípode apretado de la ficha, que está cerrado (los tres palos juntos), llevada a las patas
    abiertas. Provisional, hasta que el motor abra las patas (T21e).

    Primero, cada punto sigue a los palos según lo cerca que está de cada uno (lo que está junto a un palo va con él;
    lo de un hueco, con los dos). Así las vueltas entre la pata de delante y la del medio se estiran hasta cinco veces y
    la cuerda se mete en sí misma: en el trípode abierto, la de delante se corre 6 d hacia la cara respecto a la del
    medio, para que las patas no entren una en otra. Después se relaja en las patas, con las piezas de la relajación
    de las fichas (nudos/libre.py): el largo de cada tramo, los choques de la cuerda consigo misma y la curva mínima, y
    la cuerda fuera de las patas; sus puntas son chicotes y van sueltas. Al final, lo que quedó dentro de una pata sale
    hasta tocarla."""
    from .libre import Reparto, _colisiones, _largos, _limitar_curva
    pa = pa or _palos_de_la_ficha()
    X = np.asarray(X, float)
    d = np.stack([np.hypot(X[:, 1] - y, X[:, 2] - pa.zc) for y in pa.ys], axis=1)
    w = np.exp(-(d - d.min(axis=1, keepdims=True)) / TRIPODE_MEZCLA)
    w /= w.sum(axis=1, keepdims=True)
    Xh = np.c_[X, np.ones(len(X))]
    Y = sum(w[:, [i]] * (Xh @ np.asarray(p["M"], float).T)[:, :3] for i, p in enumerate(tripode["patas"]))
    Y = _empujar_de_las_patas(Y, tripode["patas"], pa.rb)
    rep = Reparto.una(len(Y))
    salto, radio = rep.salto(h), rep.radio
    libre = np.ones(len(Y), bool)
    for _ in range(TRIPODE_RELAJA if vueltas is None else vueltas):
        _limitar_curva(Y, h, libre, rmin=1.1, ganancia=0.35, grosor=rep.grosor, interior=rep.interior)
        _colisiones(Y, salto, libre, rep, radio)
        Y = _empujar_de_las_patas(Y, tripode["patas"], pa.rb, vueltas=1)
        _largos(Y, h, libre, pasadas=8, seguido=rep.seguido)
    return _empujar_de_las_patas(Y, tripode["patas"], pa.rb)


def cruce_de_las_patas(tripode: dict) -> tuple[np.ndarray, float]:
    """Donde se cruzan las dos patas de afuera, bajo el amarre (el medio de lo más cerca entre sus ejes), y lo que
    hay entre sus ejes ahí."""
    p0, p2 = tripode["patas"][0], tripode["patas"][2]
    a0, u0, a2, u2 = (np.asarray(p[k], float) for p in (p0, p2) for k in ("a", "u"))
    w0 = a0 - a2
    b = u0 @ u2
    t0 = (b * (u2 @ w0) - (u0 @ w0)) / (1 - b * b)
    t2 = ((u2 @ w0) - b * (u0 @ w0)) / (1 - b * b)
    c0, c2 = a0 + t0 * u0, a2 + t2 * u2
    return (c0 + c2) / 2, float(np.linalg.norm(c0 - c2))


def _en_la_pata(p: dict, z: float) -> np.ndarray:
    a, u = np.asarray(p["a"], float), np.asarray(p["u"], float)
    return a + (z - a[2]) / u[2] * u


def _eslabon(c, t, e, n: int = 28) -> np.ndarray:
    """La línea del centro del alambre de un eslabón con su centro en c, a lo largo de t y abierto hacia e."""
    largo, ancho, a = CADENA
    rc = ancho / 2 + a
    recto = largo - ancho
    q = np.linspace(-0.5 * math.pi, 0.5 * math.pi, n // 2)
    arriba = [c + (recto / 2 + rc * math.cos(x)) * t + rc * math.sin(x) * e for x in q]
    abajo = [c - (recto / 2 + rc * math.cos(x)) * t - rc * math.sin(x) * e for x in q]
    return np.array(arriba + abajo)


def _juntas(P, cuerda: float, n: int) -> np.ndarray:
    """n + 1 juntas sobre la polilínea cerrada P, desde P[0], cada una a `cuerda` (en recta) de la anterior y más
    adelante en P."""
    P = np.vstack([P, P[:1]])
    J, i = [P[0]], 0
    for _ in range(n):
        c = J[-1]
        while i < len(P) - 1 and np.linalg.norm(P[i + 1] - c) < cuerda:
            i += 1
        if i >= len(P) - 1:
            J.append(P[-1])
            continue
        a, b = P[i], P[i + 1]
        # el punto de a-b a `cuerda` de c: |a + x (b - a) - c| = cuerda, la raíz más adelante
        d, f = b - a, a - c
        A, B, C = d @ d, 2 * f @ d, f @ f - cuerda ** 2
        x = (-B + math.sqrt(max(B * B - 4 * A * C, 0.0))) / (2 * A)
        J.append(a + min(max(x, 0.0), 1.0) * d)
    return np.array(J)


def eslabones(P, lado, cerrada: bool = False, inclina: float = 0.0, curva=None) -> list[np.ndarray]:
    """Los eslabones de una cadena que sigue la polilínea P, uno abierto hacia `lado` (lo más cerca, perpendicular a P)
    y el siguiente, de canto. Van de junta a junta, con las juntas sobre P: cada eslabón tiene su punta de adelante en
    su junta y su punta de atrás, 2 alambres antes de la junta anterior, abrazando la punta del eslabón de antes. Así,
    en una curva, gira sobre el alambre del anterior y no se mete en él. Entre dos juntas hay CADENA[0] (lo que hay
    entre los centros de dos eslabones que se enganchan) o, cerrada, un poco más: el primero va en P[0] y los reparte
    parejos y un poco flojos en la vuelta, un número par. `inclina`: lo que se gira cada eslabón alrededor de su largo
    (grados). `curva` (grados: lo más que se gira, y entre qué vueltas de la cadena en una junta): solo en las curvas
    cerradas, cada eslabón se gira según lo que dobla la cadena en sus juntas; en lo derecho va acostado y parado."""
    largo, ancho, a = CADENA
    P = np.asarray(P, float)
    if cerrada:
        vuelta = float(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1).sum())
        n = int(vuelta // (largo * 1.03))
        n -= n % 2
        lo, hi = largo, 2 * largo
        for _ in range(40):                    # la cuerda que cierra la vuelta con n eslabones
            c = (lo + hi) / 2
            J = _juntas(P, c, n)
            lo, hi = (c, hi) if np.linalg.norm(J[-1] - J[0]) > c * 0.5 and _vuelta_corta(J, P) else (lo, c)
        J = _juntas(P, lo, n)
        J[-1] = J[0]
    else:
        s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        n = int(s[-1] // largo)
        J = np.array([[np.interp(k * largo, s, P[:, j]) for j in range(3)] for k in range(n + 1)])
    T = [U._unitario(J[k + 1] - J[k]) for k in range(n)]
    giros = [inclina] * n
    if curva is not None:
        tope, desde, hasta = curva
        dobla = [math.degrees(math.acos(min(1.0, float(T[k] @ T[(k + 1) % n])))) if cerrada or k + 1 < n else 0.0
                 for k in range(n)]
        for k in range(n):
            x = max(dobla[k], dobla[k - 1] if cerrada or k > 0 else 0.0)
            s = min(max((x - desde) / (hasta - desde), 0.0), 1.0)
            giros[k] = inclina + tope * s * s * (3 - 2 * s)
    out = []
    for k in range(n):
        t = T[k]
        e = U._unitario(np.asarray(lado, float) - (np.asarray(lado, float) @ t) * t)
        q = math.radians(giros[k])
        e = math.cos(q) * e + math.sin(q) * np.cross(t, e)
        out.append(_eslabon(J[k + 1] - (largo / 2 + a) * t, t, np.cross(t, e) if k % 2 else e))
    return out


def _vuelta_corta(J, P) -> bool:
    """Si las juntas J no alcanzaron a dar la vuelta entera a P (la última quedó antes de volver a P[0])."""
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]
    Q = np.vstack([P, P[:1]])
    i = int(np.argmin(np.linalg.norm(Q - J[-1], axis=1)))
    return s[i] < s[-1] * 0.999 and i < len(Q) - 1


def lazo_de_cadena(tripode: dict) -> tuple[np.ndarray, np.ndarray]:
    """El lazo de cadena alrededor de las tres patas, un poco bajo el cruce de las dos de afuera, donde las patas se
    abren hacia abajo y no lo dejan bajar. Va flojo alrededor de lo que ocupan las patas a esa altura (cada una, una
    elipse en el plano: se inclinan 30°). Da su polilínea cerrada y el punto de delante, de donde baja la cadena."""
    m, _ = cruce_de_las_patas(tripode)
    z = m[2] - CADENA_LAZO
    C = np.array([_en_la_pata(p, z) for p in tripode["patas"]])
    largo, ancho, a = CADENA
    R = (TRIPODE_R + ancho / 2 + 2 * a + CADENA_HOLGURA) / min(p["u"][2] for p in tripode["patas"])
    th = np.linspace(0.0, 2 * math.pi, 720, endpoint=False)
    D = np.column_stack([np.cos(th), np.sin(th), np.zeros_like(th)])
    k = np.argmax(C @ D.T, axis=0)
    P = C[k] + R * D
    F = np.asarray(tripode["frente"], float)
    return P, P[int(np.argmax(P @ F))]


def cadena_del_tripode(tripode: dict) -> dict:
    """La cadena de la olla: el lazo alrededor de las patas y lo que baja de su punto de delante, derecho, hasta el
    gancho en S, del que cuelga la olla por su asa de alambre. Da los eslabones del lazo y de la cadena, el gancho, el
    asa (su línea del centro) y la olla (el centro de su fondo y hacia dónde van sus asas)."""
    lazo, delante = lazo_de_cadena(tripode)
    F, E1 = (np.asarray(tripode[k], float) for k in ("frente", "lado"))
    largo, ancho, a = CADENA
    ra, rc = GANCHO[1], GANCHO[0]
    (bx, bz), rv, sube = OLLA_ASA
    # De abajo hacia arriba: el fondo de la olla, la punta del arco del asa, el gancho y el último eslabón.
    alto_asa = bz + sube
    W_z = OLLA_FONDO + alto_asa - ASA_R - ra
    G_z = W_z - (a + ra - 4 * rc)
    # El primer eslabón que baja cuelga del lado de abajo del eslabón del lazo que queda más adelante: va de canto a él;
    # cada uno, de canto al anterior. El gancho pasa por el último, de canto a él, y el asa por la curva de abajo del
    # gancho, de canto a ella.
    i = int(np.argmin(np.linalg.norm(lazo - delante, axis=1)))
    eslabones_lazo = eslabones(np.roll(lazo, -i, axis=0), Z, cerrada=True, curva=LAZO_CURVA)
    E = max(eslabones_lazo, key=lambda e: e.mean(axis=0) @ F)
    tk = U._unitario((E[6] + E[7]) / 2 - (E[20] + E[21]) / 2)
    lados = [E[j] + x * (E[(j + 1) % len(E)] - E[j]) for j in range(len(E)) for x in np.linspace(0.0, 1.0, 20)]
    bajo = min(lados, key=lambda q: q[2])
    arriba = bajo + (a - largo / 2) * Z
    abajo_z = G_z + largo / 2 + a
    n = max(1, int(round((arriba[2] - abajo_z) / largo)) + 1)
    centros = arriba - np.arange(n)[:, None] * largo * Z
    e0 = U._unitario(np.cross(Z, tk))
    abre = [e0 if j % 2 == 0 else tk for j in range(n)]
    colgada = [_eslabon(c, Z, e) for c, e in zip(centros, abre)]
    G = centros[-1] - (largo / 2 + a) * Z
    h = U._unitario(np.cross(abre[-1], Z))
    g = gancho_en_s(G, h, sobre=a)
    W = np.asarray(g["W"], float)
    asas = np.cross(Z, h)
    fondo = W + (ra + ASA_R - alto_asa) * Z
    asa_ = asa_de_la_olla(fondo, asas)
    return {"lazo": eslabones_lazo, "cadena": colgada, "linea_lazo": lazo,
            "linea": np.vstack([centros[0] + (largo / 2) * Z, centros[-1] - (largo / 2) * Z]),
            "gancho": g, "asa": asa_, "fondo": fondo, "asas": asas}


def asa_de_la_olla(fondo, asas, n: int = 120) -> np.ndarray:
    """El asa de alambre de la olla colgada: cada punta da una vuelta a la barra de un asa de la olla (de adentro, por
    debajo, hacia afuera) y sube; el arco pasa por encima de la olla, en el plano de sus asas."""
    (bx, bz), rv, sube = OLLA_ASA
    fondo, g = np.asarray(fondo, float), U._unitario(np.asarray(asas, float))
    lado = []
    for s in (-1.0, 1.0):
        c = fondo + s * bx * g + bz * Z
        q = np.linspace(math.radians(160.0), math.radians(360.0), 20)
        lado.append(np.array([c + rv * (s * math.cos(x) * g + math.sin(x) * Z) for x in q]))
    x0 = bx + rv
    q = np.linspace(math.pi, 0.0, n)
    arco = np.array([fondo + bz * Z + x0 * math.cos(x) * g + sube * math.sin(x) * Z for x in q])
    return _unir(lado[0][::-1], arco, lado[1])


def fogon() -> Lugar:
    """El fogón: el trípode de tres palos de 4 cm y 2 m, con el amarre trípode a 1,55 m y las patas abiertas sobre el
    fuego; de un lazo de cadena alrededor de las patas, bajo el amarre, cuelga la olla de metal tiznada con su asa de
    alambre y un gancho en S. El fuego, en estrella: siete pedazos de leña con la punta carbonizada sobre las brasas, el
    montón de ceniza y las llamas, dentro del aro de piedras. Alrededor, tres troncos para sentarse, el balde con agua,
    la tapa de la olla y una pila chica de leña partida, suelta; una piedra traba la pata de delante."""
    l = Lugar("fogon", "El fogón", [], [], focos={}, hierba=[], referencia={}, tomas=[])
    l.referencia = {"pos": (150.0, -600.0, 175.0), "mira": (0.0, 0.0, 85.0)}
    sol = U.sol_en_planta(l)
    frente = math.degrees(math.atan2(sol[1], sol[0]))
    tri = patas_del_tripode(frente)
    F, E1, O = (np.asarray(tri[k], float) for k in ("frente", "lado", "centro"))
    objetos = [U.palo(f"pata-{k}", p["a"], p["b"], TRIPODE_R) for k, p in enumerate(tri["patas"])]
    c = cadena_del_tripode(tri)
    objetos.append(Objeto("cadena", "cadena", {"eslabones": [e.tolist() for e in c["lazo"] + c["cadena"]],
                                              "r": CADENA[2]},
                          Choque("barrido", {"puntos": c["linea"].tolist(), "radio": CADENA[1] / 2 + 2 * CADENA[2]},
                                 metal=True)))
    g = c["gancho"]
    objetos.append(Objeto("gancho", "gancho", {"puntos": g["puntos"], "r": g["r"]},
                          Choque("barrido", {"puntos": g["puntos"], "radio": g["r"]}, metal=True)))
    objetos.append(Objeto("olla-asa", "asa", {"puntos": c["asa"].tolist(), "r": ASA_R},
                          Choque("barrido", {"puntos": c["asa"].tolist(), "radio": ASA_R}, metal=True)))
    objetos.append(Objeto("olla", "olla-colgada", {"en": c["fondo"].tolist(), "r": OLLA_R_COLGADA,
                                                   "giro": math.degrees(math.atan2(c["asas"][1], c["asas"][0]))}))
    # El fuego, en el centro.
    rng = np.random.default_rng((431, 71))
    n, hasta, (r0, r1), desde = FUEGO
    lena_ = []
    for k in range(n):
        q = math.radians(frente + 25.0 + 360.0 * k / n + rng.uniform(-9.0, 9.0))
        w = np.array([math.cos(q), math.sin(q), 0.0])
        r = float(rng.uniform(r0, r1))
        afuera = (hasta + rng.uniform(-5.0, 5.0)) * w + r * Z
        adentro = (desde + rng.uniform(-2.0, 2.0)) * w + (r + 2.5 + rng.uniform(0.0, 2.0)) * Z
        lena_.append({"a": afuera.tolist(), "b": adentro.tolist(), "r": r, "semilla": 40 + k})
    objetos.append(Objeto("lena-fogon", "lena-fogon", {"pedazos": lena_}))
    nb, hb, (sb0, sb1), ceniza = BRASAS
    brasas = []
    for k in range(nb):
        rr = hb * math.sqrt(rng.uniform(0.0, 1.0))
        q = rng.uniform(0.0, 2 * math.pi)
        s = float(rng.uniform(sb0, sb1))
        brasas.append([rr * math.cos(q), rr * math.sin(q), 0.4 + 0.4 * s, s, float(rng.uniform(0.0, 2 * math.pi)),
                       float(rng.uniform(0.3, 1.0) * (1.0 - 0.5 * rr / hb))])
    objetos.append(Objeto("fuego", "fuego", {"centro": [0.0, 0.0, 1.0], "brasas": brasas, "ceniza": ceniza,
                                             "alto": LLAMA_ALTO, "semilla": 7,
                                             "luz": [0.0, 0.0, 24.0], "puntas": [p["b"] for p in lena_]}))
    giro = frente + ARO_GIRO
    en = -(_giro_de_modelo(giro, 0.0) @ np.r_[ARO_CENTRO, 0.0])
    objetos.append(modelo("aro", ARO_FOGON, en, giro, aparta=FOGON_TAPADO + 3.0))
    # Alrededor.
    troncos = []
    for k, (hacia, r, largo) in enumerate(TRONCOS_FOGON):
        q = math.radians(frente + hacia)
        en = FOGON_TRONCOS_A * np.array([math.cos(q), math.sin(q)])
        troncos.append(tronco(f"tronco-{k + 1}", en, r, largo, frente + hacia + 90.0, 50 + k))
    objetos += troncos
    hacia, dist, corre = BALDE_FOGON
    q = math.radians(frente + hacia)
    en = dist * np.array([math.cos(q), math.sin(q), 0.0]) + corre * np.array([-math.sin(q), math.cos(q), 0.0])
    balde_, asa_b = balde("balde", en, frente + hacia)
    balde_.datos["agua"] = BALDE_AGUA
    balde_.datos["color"] = [58, 104, 160]
    objetos += [balde_, asa_b]
    hacia, dist, medidas = PILA_FOGON
    q = math.radians(frente + hacia)
    objetos.append(pila("pila", (dist * math.cos(q), dist * math.sin(q)), medidas, suelta=True))
    hacia, dist, corre = TAPA_EN
    q = math.radians(frente + hacia)
    en_tapa = dist * np.array([math.cos(q), math.sin(q), 0.0]) + corre * np.array([-math.sin(q), math.cos(q), 0.0])
    objetos.append(Objeto("tapa", "tapa", {"en": en_tapa.tolist(), "r": OLLA_R_COLGADA, "giro": 20.0}))
    cual, escala, sale = PIEDRA_PATA
    p0 = tri["patas"][0]
    afuera = U._unitario(np.asarray(p0["pie"], float) * [1.0, 1.0, 0.0])
    objetos.append(Objeto("piedra-pata", "piedra", {"cual": cual, "escala": escala,
                                                    "en": (np.asarray(p0["pie"], float) + sale * afuera).tolist(),
                                                    "giro": frente + 40.0}))
    l.objetos = objetos
    l.nudos = [("tripode", "amarre-tripode", {"como": "tripode", "frente": frente})]
    l.focos = {"amarre-tripode": O.tolist()}
    l.hierba = [(-260.0, 120.0), (240.0, 200.0), (300.0, -150.0), (-320.0, -220.0), (60.0, 340.0)]
    olla_ = c["fondo"] + 10.0 * Z
    pie = np.asarray(tri["patas"][0]["pie"], float)
    afuera = U._unitario(pie * [1.0, 1.0, 0.0])
    al_sol = np.cross(Z, afuera)
    al_sol = al_sol if al_sol @ np.r_[sol, 0.0] > 0 else -al_sol
    t2, t3 = (np.asarray(l.objeto(n).datos["a"], float) / 2 + np.asarray(l.objeto(n).datos["b"], float) / 2
              for n in ("tronco-2", "tronco-3"))
    sentado = t3 + U._unitario(t3 * [1.0, 1.0, 0.0]) * 15.0
    sentado[2] = 130.0
    l.tomas = [
        Toma("lugares-fogon", "El fogón, de lejos",
             "El trípode de tres palos de 2 m sobre el fuego, con la olla colgada de su cadena; alrededor, los troncos "
             "para sentarse, el balde con agua y la pila de leña; el fuego, dentro de su aro de piedras.",
             camara=dict(l.referencia), fov=44.0),
        Toma("lugares-fogon-amarre", "El amarre trípode, de cerca",
             "La copia del amarre trípode apretado de la ficha, en las patas abiertas: las dos de afuera se cruzan "
             "bajo el amarre y la del medio va hacia el otro lado. Debajo, el lazo de cadena alrededor de las patas. "
             "Provisional: la copia de la ficha está cerrada, y aquí se dobló y se relajó en las patas abiertas, hasta "
             "que el motor las abra (T21e).",
             cerca={"mira": tuple(O + [0.0, 0.0, -6.0]), "dist": 78.0, "elev": 6.0, "giro": 0.0}, fov=36.0),
        Toma("lugares-fogon-olla", "La olla colgada sobre el fuego",
             "La olla de metal tiznada, sin su tapa, colgada de su asa de alambre, que pasa por un gancho en S en el "
             "último eslabón de la cadena; debajo, el humo del fuego, que sube y la rodea.",
             cerca={"mira": tuple(olla_ + [0.0, 0.0, 4.0]), "dist": 115.0, "elev": 10.0, "giro": 30.0}, fov=36.0),
        Toma("lugares-fogon-fuego", "El fuego",
             "La leña en estrella, con las puntas carbonizadas sobre las brasas y el montón de ceniza, y el fuego, "
             "claro en el centro, con las puntas que se rompen y el humo, dentro del aro de piedras.",
             cerca={"mira": (0.0, 0.0, 18.0), "dist": 115.0, "elev": 14.0, "giro": -25.0}, fov=36.0),
        Toma("lugares-fogon-pata", "Una pata en la tierra",
             "La pata de delante entra 3 cm en la tierra, afuera del aro de piedras, y una piedra la traba "
             "por fuera: lo que dice la precaución de la ficha.",
             camara={"pos": tuple(pie + 75.0 * al_sol + 25.0 * afuera + [0.0, 0.0, 28.0]),
                     "mira": tuple(pie + 6.0 * afuera + [0.0, 0.0, 10.0])}, fov=36.0),
        Toma("lugares-fogon-troncos", "Los troncos y el balde",
             "Un tronco para sentarse, con el balde con agua al lado y la tapa de la olla en la tierra.",
             camara={"pos": tuple(t2 * [1.0, 1.0, 0.0] + 160.0 * U._unitario(t2 * [1.0, 1.0, 0.0])
                                  + [-60.0, 0.0, 110.0]),
                     "mira": tuple(t2 * [1.0, 1.0, 0.0] + [10.0, 25.0, 22.0])}, fov=40.0),
        Toma("lugares-fogon-sentado", "Desde un tronco",
             "Lo que ve quien está sentado en un tronco: el fuego, la olla y el trípode.",
             camara={"pos": tuple(sentado), "mira": tuple(olla_ * [1.0, 1.0, 0.0] + [0.0, 0.0, 62.0])}, fov=44.0),
    ]
    return l


# El fuego simulado (Gabriel, 7 dic: «Simulación de fuego»): Mantaflow, en metros, calculado una vez (`hornear_fuego`)
# y guardado fuera de A:, en NUDOS_FUEGO o %LOCALAPPDATA%/nudos/fuego; las tomas leen su último cuadro (un OpenVDB).
FUEGO_SIM = {"fps": 24, "cuadros": 72,
             "dominio": ((-0.32, 0.32), (-0.32, 0.32), (0.0, 0.9)),     # m, desde el centro del fuego en la tierra
             "gas": {"alpha": -0.2, "beta": 0.8, "vorticidad": 0.25, "quema": 1.35, "humo": 0.5,
                     "vorticidad_llama": 0.6, "ignicion": 1.25, "temperatura_max": 1.75, "se_deshace": 30,
                     "tiempo": 0.6},
             "flujo": {"superficie": 1.5, "combustible": 1.0, "calor": 1.0, "densidad": 0.3, "ruido": 1.0}}
FUEGO_QUEMA = 9.0             # d: lo que arde de cada pedazo de leña, desde su punta de adentro
FUEGO_LECHO = (8.0, 2.0)      # d: el lecho de brasas que arde: su radio y su alto
FUEGO_RESOLUCION = (48, 160)  # la de prueba (liviana) y la final


def datos_del_fuego(l: Lugar, resolucion: int) -> dict:
    """Lo que necesita render/blender/fuego.py para simular el fuego del fogón `l`, en metros (d / 125): las puntas
    de la leña que arden (a, b y su radio), el lecho de brasas (su centro, su radio y su alto), la olla que el humo
    rodea (el centro de su fondo, su radio y su alto) y lo de FUEGO_SIM."""
    m = 1 / 125.0
    puntas = []
    for p in l.objeto("lena-fogon").datos["pedazos"]:
        a, b = np.asarray(p["a"], float), np.asarray(p["b"], float)
        u = (a - b) / np.linalg.norm(a - b)
        puntas.append([(b * m).tolist(), ((b + FUEGO_QUEMA * u) * m).tolist(), 0.9 * p["r"] * m])
    f = l.objeto("fuego").datos
    o = l.objeto("olla").datos
    radio, alto = FUEGO_LECHO
    (x0, x1), (y0, y1), z = FUEGO_SIM["dominio"]
    cx, cy = f["centro"][0] * m, f["centro"][1] * m
    return {**FUEGO_SIM, "dominio": [[cx + x0, cx + x1], [cy + y0, cy + y1], list(z)],
            "resolucion": int(resolucion), "puntas": puntas,
            "brasas": [[f["centro"][0] * m, f["centro"][1] * m, 0.5 * m], radio * m, alto * m],
            "olla": [[x * m for x in o["en"]], o["r"] * m, 0.1317 * o["r"] / OLLA_R_COLGADA * 125.0 * m]}


def carpeta_fuego() -> Path:
    """Donde se guarda el fuego calculado: NUDOS_FUEGO o %LOCALAPPDATA%/nudos/fuego."""
    import os
    base = os.environ.get("NUDOS_FUEGO") or str(Path(os.environ.get("LOCALAPPDATA", Path.home())) / "nudos" / "fuego")
    return Path(base)


def huella_fuego(datos: dict) -> str:
    """La huella de un fuego: render/blender/fuego.py y sus datos. Si cambia algo, se vuelve a calcular."""
    import hashlib
    import json
    h = hashlib.sha256(RENDER_FUEGO.read_bytes())
    h.update(json.dumps(datos, sort_keys=True).encode("utf-8"))
    return h.hexdigest()[:16]


def fuego_guardado(l: Lugar) -> tuple[Path, int] | None:
    """El fuego ya calculado de mayor resolución para el fogón `l`, si hay: su OpenVDB y su resolución (las de
    FUEGO_RESOLUCION o las de 16 en 16, hasta 256)."""
    for res in sorted({*FUEGO_RESOLUCION, *range(16, 257, 16)}, reverse=True):
        ruta = carpeta_fuego() / f"{huella_fuego(datos_del_fuego(l, res))}-r{res}" / "fuego.vdb"
        if ruta.exists():
            return ruta, res
    return None


def _guardar_fuego(o: dict, l: Lugar, aviso) -> None:
    """El fuego calculado del fogón, si está (`fuego_guardado`): su OpenVDB y dónde va la esquina de su dominio (d). Si
    no está, render/blender/lugares.py no lo dibuja y avisa; `prueba` lo calcula antes, a la resolución de prueba."""
    hay = fuego_guardado(l)
    if hay is None:
        return
    ruta, res = hay
    (x0, _), (y0, _), (z0, _) = datos_del_fuego(l, res)["dominio"]
    o["vdb"], o["vdb_en"] = str(ruta), [125.0 * x0, 125.0 * y0, 125.0 * z0]
    if res < max(FUEGO_RESOLUCION):
        aviso(f"el fuego es el de prueba ({res}): el final se calcula con python -m nudos fuego")


def hornear_fuego(resolucion: int, aviso=print, hilos: int | None = None) -> Path:
    """Calcula el fuego del fogón con Mantaflow (render/blender/fuego.py) y guarda su último cuadro; si ya está, no
    lo vuelve a calcular. Usa el procesador entero, o solo `hilos`."""
    import json
    import subprocess
    from .blender import BlenderError, ejecutable
    l = lugar("fogon")
    datos = datos_del_fuego(l, resolucion)
    carpeta = carpeta_fuego() / f"{huella_fuego(datos)}-r{resolucion}"
    if (carpeta / "fuego.vdb").exists():
        aviso(f"el fuego ya estaba calculado: {carpeta / 'fuego.vdb'}")
        return carpeta / "fuego.vdb"
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "datos.json").write_text(json.dumps(datos, indent=1), encoding="utf-8")
    orden = [ejecutable(), "--background", "--factory-startup", *(["-t", str(hilos)] if hilos else []),
             "--python-exit-code", "1", "--python", str(RENDER_FUEGO), "--", "--datos", str(carpeta / "datos.json"),
             "--salida", str(carpeta)]
    t0 = time.time()
    r = subprocess.run(orden, capture_output=True, text=True, encoding="utf-8", errors="replace")
    (carpeta / "blender.log").write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
    if r.returncode or not (carpeta / "fuego.vdb").exists():
        raise BlenderError(f"Blender falló con el fuego ({r.returncode}); ver {carpeta / 'blender.log'}:\n"
                           + "\n".join((r.stderr or r.stdout).splitlines()[-12:]))
    for linea in r.stdout.splitlines():
        if linea.startswith(("calculo:", "guardado:", "llama:")):
            aviso(linea)
    aviso(f"el fuego, en {time.time() - t0:.0f} s")
    return carpeta / "fuego.vdb"


def _poner_tripode(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """La copia del amarre trípode en las patas abiertas (`tripode_abierto`): ya va en el lugar, con una matriz de
    identidad."""
    X, h = U.apretado(slug, aviso=aviso)
    Y = tripode_abierto(X, patas_del_tripode(p["frente"]), h)
    datos["objetos"].append(_copia(nombre, Y, h, carpeta, p.get("estilo", TRIPODE_ESTILO), np.eye(4)))


# --------------------------------------------------------------------------
# El almacén (T19): el adujado
# --------------------------------------------------------------------------
PERCHERO_X = 110.0            # d: los dos palos del perchero, en x = ±110 (1,76 m entre uno y otro)
PERCHERO_ALTO = 225.0         # d: la viga, a 1,8 m (T22c)
PERCHERO_SOBRA = (20.0, 29.0)   # d: lo que cada palo sube más allá de la viga, y lo que la viga sale más allá de cada palo
GANCHOS_X = (-90.0, -60.0, -30.0, 0.0, 30.0, 60.0, 90.0)   # d: los siete ganchos en S, a lo largo de la viga
GANCHO_VIGA = 3.2             # d: el radio de las curvas de los ganchos de la viga: la de arriba pasa por encima del palo;
                              # el gancho de una cuerda más gruesa que la de la ficha es más grande, en proporción
ADUJAS = (("real-claro", 1.0), ("cabuya", 1.5), ("mecate", 1.25), ("real", 1.0), ("azul", 1.0), ("cabuya", 1.0),
          ("ambar", 0.75))    # cada aduja, de -x a +x: su cuerda y lo gruesa que es (por la de la ficha, de 8 mm)
ADUJA_FOCO = 3                # la aduja del medio, la negra: la de la escena, que cae a la tierra
ADUJA_CAPA = 1.05             # d: lo que se aparta un seno del de al lado a lo largo del alambre del gancho, donde se apoyan
ADUJA_JUNTA = (55.0, 120.0)   # grados, desde lo más alto del ojo de arriba: hasta dónde se juntan los senos, y desde
                              # dónde la aduja sigue como en la ficha
ADUJA_CHICOTE = 13.0          # d: el chicote de la aduja, lo último de la cuerda: lo que sale de lado en la ficha
ADUJA_CAE = 0.8               # lo que el chicote cae hacia abajo, de lo que le falta para colgar derecho
ADUJA_ALTO = (2.4, 3.2)       # d: en el manojo, el medio alto del seno de adentro en el ojo de abajo y en el de arriba
                              # (en la ficha, 4,5 y 5,5): más angosta, sin que se cierre el hueco por donde pasa el seno
ADUJA_PUNTAS = 0.06           # de la vuelta de un seno: hasta dónde, desde cada punta, el manojo va con la forma nueva
                              # entera; en los costados, cada cuerda solo se acerca a las otras, sin moverse a lo largo
TOLDO_LONA = ((-187.5, 187.5), (-130.0, 120.0))   # d: la lona del toldo chico, de 3 × 2 m: de dónde a dónde en x y en y
TOLDO_PALOS = 4.0             # d: lo que entra cada palo desde las orillas de la lona, donde la atraviesa
TOLDO_ALTO = (290.0, 270.0)   # d: la lona en los palos de adelante y en los de atrás (2,32 y 2,16 m): el agua cae atrás
TOLDO_COMBA = 6.0             # d: lo que cuelga en medio cada orilla entre dos palos (el medio de la lona, el doble)
PALO_TOLDO_R = 2.5            # d: los palos del toldo, de 4 cm
VERDE = (104, 118, 80)        # la lona verde olivo del toldo, desteñida por el sol
# La caja, atrás a la derecha, bajo el toldo y lejos de donde cae la aduja: de costado, con el pestillo hacia la toma de
# lejos (+x). En su tapa, el farol parado y el hacha acostada de plano, con el filo hacia el pestillo: dónde va cada uno
# y cuánto gira, en el marco de la caja (el hacha, desde su origen, en el mango).
CAJA_EN, CAJA_GIRO = (155.0, 55.0), 90.0
FAROL_TAPA, FAROL_TAPA_GIRO = (-24.0, 4.0), 30.0
HACHA_TAPA, HACHA_TAPA_GIRO = (2.0, 3.0), 12.0
BIDON_ALMACEN = ((162.0, -80.0, 0.0), 105.0)    # el bidón, adelante, fuera de la toma de la caja
FINOS_ALMACEN = ((-280.0, 280.0), (-320.0, 200.0), 2.0)   # nudos/escenas.py: el suelo fino, lo de las tomas de cerca


def aduja_de_la_ficha(slug: str = "adujado") -> tuple[np.ndarray, float]:
    """La cuerda del último paso de la ficha del adujado y su h. Su plantilla la deja suelta (`APRETAR = False`), así que
    no tiene apretado con el motor: se cuelga la aduja de la ficha."""
    X, h = _aduja_de_la_ficha(slug)
    return X.copy(), h


@functools.lru_cache(maxsize=None)
def _aduja_de_la_ficha(slug: str) -> tuple[np.ndarray, float]:
    from .construir import construir
    from .spec import cargar
    r = construir(cargar(slug)).pasos[-1]
    return np.asarray(r.puntos, float), float(r.h)


@functools.lru_cache(maxsize=None)
def _forma_de_la_plantilla(slug: str):
    """Las cuerdas de la plantilla del adujado de la ficha (nudos/plantillas/adujado.py): en `junta`, la forma de los
    senos de la aduja juntada (el seno de adentro y lo que va de un seno al siguiente), y en `xB`, por dónde sale el
    chicote del ojo."""
    from .plantillas.adujado import Cuerda
    from .spec import cargar
    return Cuerda(cargar(slug).plantilla)


def aduja_en_manojo(X, slug: str = "adujado", alto=ADUJA_ALTO, puntas: float = ADUJA_PUNTAS) -> np.ndarray:
    """La aduja de la ficha (X, acostada) apretada como queda una de verdad: los senos del mismo tamaño, juntos, cuerda
    contra cuerda, y los ojos más angostos (`alto`). La ficha los dibuja uno por fuera del otro, cada vez más separados
    hacia las puntas, para que se vea cada cruce; así la aduja colgada parece una pera.

    Es la misma cuerda con los mismos cruces, cada uno con su encima y su debajo. Cada punto de los senos se lleva de la
    forma de la plantilla (el seno de adentro y lo que está afuera de él) a la del manojo: en los costados, donde están
    los cruces con las vueltas, el seno que abraza la aduja y el chicote, cada cuerda solo se acerca a las otras, sin
    moverse a lo largo de la aduja, y lo demás de la cuerda la sigue (`puntas`: hasta dónde llega la forma nueva entera
    desde cada punta). En la punta de abajo, donde los senos se cierran sobre el extremo, uno por encima y el siguiente
    por debajo, las puntas quedan juntas: el extremo va derecho a media altura, y las puntas de los senos que se cierran
    por encima de él suben. Y el seno que abraza la aduja la rodea pegado a ella (`_seno_cerrado`)."""
    from scipy.spatial import cKDTree

    from .plantillas import adujado as A
    c = _forma_de_la_plantilla(slug)
    v, n = c.junta, c.junta.n
    F = np.asarray(X, float)
    X = F.copy()

    def medio(x, a):
        fuera = np.where(x < v.xb0, v.xb0 - x, np.where(x > v.xb1, x - v.xb1, 0.0))
        return A.G / 2 + (np.where(x < v.xb0, a[0], a[1]) - A.G / 2) * A._suave(fuera / v.transicion)

    P = v._P
    Pn = np.column_stack([P[:, 0], P[:, 1] * medio(P[:, 0], alto) / medio(P[:, 0], (A.ALTO_OJO_IZQ, A.ALTO_OJO_DER))])
    d = np.gradient(Pn, axis=0)
    Nn = np.column_stack([d[:, 1], -d[:, 0]]) / np.linalg.norm(d, axis=1)[:, None]

    def nuevo(t, o):
        t = np.mod(t, 1.0)
        q = np.column_stack([np.interp(t, v._t, Pn[:, k]) for k in range(2)])
        m = np.column_stack([np.interp(t, v._t, Nn[:, k]) for k in range(2)])
        return q + (A.G * np.asarray(o, float))[:, None] * m / np.linalg.norm(m, axis=1)[:, None]

    # De qué seno es cada punto y dónde está a lo largo de él: el t y el o de la plantilla.
    _, i = cKDTree(P).query(X[:, :2])
    off = np.einsum("ij,ij->i", X[:, :2] - P[i], v._N[i])
    o, t = off / v.paso(P[i, 0]), v._t[i]
    resto = np.linalg.norm(X[:, :2] - P[i] - off[:, None] * v._N[i], axis=1)
    a = int(np.argmax((resto < 0.03) & (np.abs(o) < 0.05) & (X[:, 1] < -0.3)))   # sale del extremo, por delante
    b = a + int(np.argmax(X[a:, 2] > 0.5 + 1.5 * A.HOLGURA))     # sube sobre la banda: la primera vuelta
    # En los costados: el y de cada seno según x, en la ficha y en el manojo.
    tt = np.linspace(0.0, 1.0, 8001)
    lejos = np.minimum(np.abs(tt - 0.5), np.minimum(tt, 1.0 - tt)) > 0.02

    def tabla(f, lado):
        out = []
        for k in range(n):
            Q = f(tt, np.full(len(tt), float(k)))
            m = (Q[:, 1] * lado > 0) & lejos
            j = np.argsort(Q[m, 0])
            out.append((Q[m, 0][j], np.abs(Q[m, 1][j])))
        return out
    tablas = {lado: (tabla(v.punto, lado), tabla(nuevo, lado)) for lado in (-1.0, 1.0)}

    def costados(x, y):
        """El y en el manojo de lo que estaba en (x, y): entre dos senos, en su lugar entre ellos; afuera del último,
        igual de afuera; adentro del primero, en el hueco del ojo, cerca de él, y el medio del hueco no se mueve (por
        ahí pasan el seno que abraza la aduja y el chicote)."""
        s = np.where(y >= 0, 1.0, -1.0)
        r, out = np.abs(y), np.empty(len(y))
        for lado in (-1.0, 1.0):
            m = s == lado
            yv = np.array([np.interp(x[m], *tablas[lado][0][k]) for k in range(n)])
            yn = np.array([np.interp(x[m], *tablas[lado][1][k]) for k in range(n)])
            ay = r[m]
            res = yn[-1] + ay - yv[-1]
            for k in range(n - 1, 0, -1):
                f = (ay - yv[k - 1]) / (yv[k] - yv[k - 1])
                res = np.where(ay <= yv[k], yn[k - 1] + f * (yn[k] - yn[k - 1]), res)
            c = np.minimum(1.0, 0.6 * yn[0])
            res = np.where(ay <= yv[0], c + (ay - c) * (yn[0] - c) / (yv[0] - c), res)
            out[m] = np.where(ay <= c, ay, res)
        return s * out

    dt = np.minimum(np.abs(t - 0.5), np.minimum(t, 1.0 - t))
    lam = A._suave(np.clip((dt - puntas) / 0.04, 0.0, 1.0))[a:b, None]
    lado = np.column_stack([X[a:b, 0], costados(X[a:b, 0], X[a:b, 1])])
    X[a:b, :2] = lam * lado + (1.0 - lam) * nuevo(t[a:b], o[a:b])
    otros = np.r_[0:a, b:len(X)]
    otros = otros[np.abs(X[otros, 0]) < v.largo - 1.0]
    X[otros, 1] = costados(X[otros, 0], X[otros, 1])
    # La punta de abajo: el extremo, derecho a media altura; los senos que se cierran por encima de él (el primero, el
    # tercero…: o par), una cuerda más arriba en su punta.
    ze = 0.5 + 1.02 * A.HOLGURA
    sube = A._suave(np.clip((-X[:a, 0] - (v.largo - 4.0)) / 2.5, 0.0, 1.0))
    X[:a, 2] += (ze - X[:a, 2]) * sube
    cerca = A._suave(np.clip((puntas - np.minimum(t, 1.0 - t)) / (puntas * 2 / 3), 0.0, 1.0))
    encima = (0.5 + 0.5 * np.cos(math.pi * o)) * A._suave(np.clip((n - 0.7 - o) / 0.3, 0.0, 1.0))
    w = (cerca * encima)[a:b]
    X[a:b, 2] += np.maximum(ze + 1.02 * A.HOLGURA - X[a:b, 2], 0.0) * w
    # Lo que hay entre las vueltas y el hueco del ojo se acorta a lo largo de la aduja, y lo de más allá se corre sin
    # cambiar. Después, el seno que abraza la aduja se cierra alrededor de ella (`_seno_cerrado`).
    X[:, 0] = _apretado_contra_las_vueltas(X[:, 0], v.xb1)
    return _seno_cerrado(X, F, c)


ADUJA_APRIETA = (0.5, 0.6, 5.6)   # dónde empieza, desde el fin de la banda; lo que queda (por uno); y su largo (d)
ADUJA_CIERRA = (0.6, 0.9)     # d: el seno que abraza la aduja, cerrado: cuánto más allá de donde se abre el hueco del ojo
                              # pasa adelante, y el radio de su vuelta ahí
ADUJA_LIBRE = 0.95            # d: lo que se aparta de los senos de adentro, al pasar por el hueco del ojo


def _apretado_contra_las_vueltas(x, xb1: float, aprieta=ADUJA_APRIETA) -> np.ndarray:
    """x a lo largo de la aduja, con lo que va de `xb1` + aprieta[0] a lo largo de aprieta[2] acortado a aprieta[1],
    sin quiebres: lo de antes no se mueve y lo de después se corre. Es solo a lo largo: ningún cruce cambia."""
    from scipy.integrate import cumulative_trapezoid
    x0, k, largo = xb1 + aprieta[0], aprieta[1], aprieta[2]
    xs = np.linspace(x0 - 2.0, x0 + largo + 2.0, 2001)
    rampa = 0.7
    sube = np.clip((xs - x0) / rampa, 0.0, 1.0)
    baja = np.clip((x0 + largo - xs) / rampa, 0.0, 1.0)
    paso = 1.0 - (1.0 - k) * (3 * sube ** 2 - 2 * sube ** 3) * (3 * baja ** 2 - 2 * baja ** 3)
    ys = xs[0] + np.concatenate([[0.0], cumulative_trapezoid(paso, xs)])
    x = np.asarray(x, float)
    return np.where(x < xs[0], x, np.where(x > xs[-1], x - (xs[-1] - ys[-1]), np.interp(x, xs, ys)))


def _seno_cerrado(X, F, c, cierra=ADUJA_CIERRA, libre: float = ADUJA_LIBRE) -> np.ndarray:
    """La aduja del manojo (X) con el seno que la abraza cerrado alrededor de ella, como queda al tirar del chicote. F es
    la de la ficha, de donde salen los tramos de ese seno, y c, las cuerdas de su plantilla.

    En la ficha, acostada, ese seno pasa por encima de todos los senos junto a las vueltas, y por debajo de los de cada
    lado del ojo, más allá; por fuera de cada lado, una vuelta une las dos pasadas y queda abierta, como una oreja. Aquí,
    lo que va por debajo pasa pegado a los senos (una cuerda más abajo que ellos) y la vuelta de cada lado rodea el seno
    de afuera, del de abajo al de encima. Desde las vueltas, la cuerda sube por el medio del hueco, sin acercarse a los
    senos de adentro a menos de `libre`; donde el hueco ya es ancho baja (cierra[0] más allá) y gira (radio cierra[1])
    hacia el borde. Al otro lado, del borde vuelve al medio y gira hacia el chicote. Así va por los mismos cruces, cada
    uno con su encima y su debajo. Los senos, que en la ficha subían para pasar por encima de lo de debajo, bajan donde
    no se acercan a otra cuerda."""
    from scipy.ndimage import gaussian_filter1d
    from scipy.spatial import cKDTree

    from .plantillas import adujado as A
    X, F = np.asarray(X, float).copy(), np.asarray(F, float)
    i = np.arange(len(F))
    giro = A.GIRO
    xb, x_arriba = c.xd + giro, c.xa + 2 * giro

    def tramo(m):
        k = np.flatnonzero(m)
        return int(k[0]), int(k[-1])
    # Los tramos del seno, en la ficha: donde llega al hueco (xd), por debajo de cada lado (en xb) y por encima (junto a
    # las vueltas), y donde sigue hacia el chicote.
    i_d = int(np.argmin(np.linalg.norm(F[:, :2] - [c.xd, 0.0], axis=1)))
    u0, u1 = tramo((i > i_d) & (np.abs(F[:, 0] - xb) < 0.02) & (F[:, 1] < -0.5))
    o0, o1 = tramo((i > u1) & (np.abs(F[:, 0] - x_arriba) < 0.02))
    v0, v1 = tramo((i > o1) & (np.abs(F[:, 0] - xb) < 0.02) & (F[:, 1] > 0.5))
    i_h = int(i[(i > v1) & (np.abs(F[:, 1]) < 0.02) & (F[:, 0] >= xb + giro - 0.01)][0])
    paso = float(np.linalg.norm(F[1] - F[0]))
    xo = X[o0, 0]
    # Desde donde la cuerda, ya en el medio, pasó bajo lo de encima, hasta un poco después del giro hacia el chicote.
    iA = i_d
    while abs(F[iA - 1, 1]) < 0.05 and X[iA - 1, 0] > xo + 0.3:
        iA -= 1
    iG = i_h + int(round(0.6 / paso))
    senos = np.zeros(len(X), bool)
    senos[:iA - int(round(12.0 / paso))] = True
    S = X[senos]

    def borde(x, lado):
        m = (np.abs(S[:, 0] - x) < 0.1) & (S[:, 1] * lado > 0)
        return S[m, 1].min() if lado < 0 else S[m, 1].max()
    # Los senos que pasaban por encima de lo de debajo bajan, cada cerro lo que puede sin acercarse a otra cuerda.
    t = cKDTree(X[senos, :2])
    js = sorted({int(i[senos][j]) for a, b in ((u0, u1), (v0, v1)) for k in range(a, b + 1)
                 for j in t.query_ball_point(X[k, :2], 0.5)})
    fijo, i_fijo = cKDTree(X[senos]), i[senos]
    w = int(round(4.0 / paso))

    def lo_mas_cerca(ven):
        d, k = fijo.query(X[ven], k=40)
        return float(np.where(np.abs(i_fijo[k] - ven[:, None]) > 30, d, np.inf).min())
    for g in np.split(np.asarray(js), np.flatnonzero(np.diff(js) > 5) + 1):
        ven = np.arange(g[len(g) // 2] - w, g[len(g) // 2] + w + 1)
        z0, antes = X[ven, 2].copy(), min(libre, lo_mas_cerca(ven))
        for k in np.linspace(0.0, 1.0, 21):
            X[ven, 2] = 0.5 + (z0 - 0.5) * k
            if lo_mas_cerca(ven) >= antes - 1e-9:
                break
    zf = 0.5 - A.G                                   # lo que va por debajo, una cuerda más abajo que los senos
    x_fe = xo + A.G                                  # donde llega al borde, una cuerda más allá de lo de encima

    def oreja(i_b, lado):
        """La vuelta alrededor del seno de afuera de un lado, de lo de debajo en x_fe a lo de encima en X[i_b]."""
        q = np.linspace(0.0, math.pi, 120)
        f = A._suave(q / math.pi)
        x = x_fe + (X[i_b, 0] - x_fe) * f
        P = np.column_stack([x, [borde(v, lado) for v in x], np.full(len(q), 0.5)])
        P += np.column_stack([np.zeros(len(q)), lado * A.G * np.sin(q), -A.G * np.cos(q)])
        return P + (X[i_b] - P[-1]) * (q / math.pi)[:, None] ** 2

    def tangente(C, r, P, s):
        """El ángulo f del arco C + r (s sen f, s cos f) donde la recta desde P le es tangente."""
        f = np.linspace(0.0, math.pi, 4000)
        Q = np.column_stack([C[0] + s * r * np.sin(f), C[1] + s * r * np.cos(f)])
        T = np.column_stack([np.cos(f), -np.sin(f)])
        v = P[:2] - Q
        cr = T[:, 0] * v[:, 1] - T[:, 1] * v[:, 0]
        return float(f[np.flatnonzero(np.sign(cr) != np.sign(cr[1]))[0]])

    def pareja(P, n, sigma=0.25):
        """La polilínea P suavizada (sigma, en d) sin mover sus puntas, en n puntos parejos."""
        s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        q = np.append(np.arange(0.0, s[-1], 0.02), s[-1])
        D = np.column_stack([np.interp(q, s, P[:, k]) for k in range(3)])
        D += (gaussian_filter1d(D, sigma / 0.02, axis=0, mode="nearest") - D) * np.clip(
            np.minimum(q, q[-1] - q) / (3 * sigma), 0.0, 1.0)[:, None]
        s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))])
        u = np.linspace(0.0, s[-1], n)
        return np.column_stack([np.interp(u, s, D[:, k]) for k in range(3)])
    # Por el medio del hueco: sin acercarse a los senos de adentro hasta donde el hueco ya es ancho (x_gap); de ahí baja
    # hasta zf en x_t.
    xg = np.arange(X[iA, 0], X[i_h, 0], 0.02)
    yi = np.array([np.abs(S[np.abs(S[:, 0] - x) < 0.06, 1]).min() for x in xg])
    x_gap = float(xg[np.flatnonzero(yi >= libre)[0]])
    x_t, r = x_gap + cierra[0], cierra[1]
    xs = np.linspace(X[iA, 0], x_t, 300)
    zx = np.maximum(np.interp(xs, X[iA:i_d, 0], X[iA:i_d, 2]),
                    0.55 + np.sqrt(np.maximum(0.0, libre ** 2 - np.interp(xs, xg, yi) ** 2)))
    k0 = int(np.flatnonzero(xs >= x_gap)[0])
    u = A._suave(np.clip((xs - x_gap) / (x_t - x_gap), 0.0, 1.0))
    sube = np.column_stack([xs, np.zeros(len(xs)), np.where(xs < x_gap, zx, zx[k0] + (zf - zx[k0]) * u)])
    # Un lado: gira hacia el borde, va por debajo de los senos y rodea el de afuera.
    iL = o0 + int(np.argmin(np.abs(X[o0:o1 + 1, 1] - borde(xo, -1))))
    FL = np.array([x_fe, borde(x_fe, -1), zf])
    C = np.array([x_t, -r])
    f = np.linspace(0.0, tangente(C, r, FL, 1.0), 80)
    arco = np.column_stack([C[0] + r * np.sin(f), C[1] + r * np.cos(f), np.full(len(f), zf)])
    recta = arco[-1] + (FL - arco[-1]) * np.linspace(0.0, 1.0, 60)[:, None]
    X[iA:iL + 1] = pareja(np.vstack([sube, arco[1:], recta[1:], oreja(iL, -1.0)[1:]]), iL - iA + 1)
    # El otro: rodea el seno de afuera, va por debajo de los senos hasta el medio y gira hacia el chicote.
    iR = o0 + int(np.argmin(np.abs(X[o0:o1 + 1, 1] - borde(xo, 1))))
    FR = np.array([x_fe, borde(x_fe, 1), zf])
    x_c = x_t + math.sqrt(4 * r + 1) + 0.05          # sus dos giros, a una cuerda uno del otro
    C = np.array([x_c, r])
    f = np.linspace(tangente(C, r, FR, -1.0), 0.0, 80)
    arco = np.column_stack([C[0] - r * np.sin(f), C[1] - r * np.cos(f), np.full(len(f), zf)])
    recta = FR + (arco[0] - FR) * np.linspace(0.0, 1.0, 60)[:, None]
    xs = np.linspace(x_c, X[iG, 0], 200)
    u = (xs - x_c) / (X[iG, 0] - x_c)
    va = np.column_stack([xs, X[iG, 1] * u ** 2, zf + (X[iG, 2] - zf) * A._suave(u)])
    X[iR:iG + 1] = pareja(np.vstack([oreja(iR, 1.0)[::-1], recta[1:], arco[1:], va[1:]]), iG - iR + 1)
    return X


def cimas(X, desde: float = 0.5, ventana: float = 3.0) -> list[int]:
    """Lo más alto de cada seno en el ojo de +x de la aduja de la ficha (acostada, con las vueltas en el medio): donde x
    es lo más grande a `ventana` d a cada lado, a lo largo de la cuerda, en lo que pasa de `desde` del x más grande. Del
    seno de adentro al de afuera."""
    X = np.asarray(X, float)
    x = X[:, 0]
    w = max(1, int(round(ventana / float(np.median(np.linalg.norm(np.diff(X, axis=0), axis=1))))))
    # Donde la cuerda da la vuelta: x baja a los dos lados (no un tramo derecho a lo largo de y, como el chicote).
    i = [k for k in range(w, len(X) - w) if x[k] > desde * x.max() and x[k] == x[k - w:k + w + 1].max()
         and x[k] > max(x[k - w], x[k + w]) + 0.1]
    return sorted(i, key=lambda k: x[k])


def ojo_de_arriba(X, k: int, baja: float = 6.0) -> tuple[np.ndarray, float]:
    """El centro del seno de adentro del ojo de +x (k, lo más alto de ese seno): el del círculo que mejor sigue lo que
    hay a `baja` d de lo más alto, en la planta. Y lo que hay de ese centro a lo más alto."""
    X = np.asarray(X, float)
    i0, i1 = k, k
    while i0 > 0 and X[i0, 0] > X[k, 0] - baja:
        i0 -= 1
    while i1 < len(X) - 1 and X[i1, 0] > X[k, 0] - baja:
        i1 += 1
    P = X[i0:i1 + 1, :2]
    cx, cy, _ = np.linalg.lstsq(np.column_stack([2 * P, np.ones(len(P))]), (P ** 2).sum(axis=1), rcond=None)[0]
    c = np.array([cx, cy])
    return c, float(np.linalg.norm(X[k, :2] - c))


def chicote_que_cae(X, ch, abajo, gira: float = ADUJA_CAE, libre: float = 1.05) -> np.ndarray:
    """La cuerda X con su chicote (los puntos `ch`, del último) doblado hacia `abajo` (en el plano de la aduja), `gira`
    de lo que le falta para llegar, cada vez más hacia la punta, sin cambiar su largo; y apoyado por delante (−z) de lo
    que tiene detrás, a `libre` d, sin saltos."""
    X = np.asarray(X, float).copy()
    P = X[ch].copy()
    dP = np.diff(P, axis=0)
    t, b = P[-1, :2] - P[0, :2], np.asarray(abajo, float)[:2]
    ang = math.atan2(t[0] * b[1] - t[1] * b[0], t @ b)
    u = np.linspace(0.0, 1.0, len(dP))
    phi = gira * ang * np.minimum(1.0, 2.0 * u) ** 2
    co, si = np.cos(phi), np.sin(phi)
    dP[:, 0], dP[:, 1] = co * dP[:, 0] - si * dP[:, 1], si * dP[:, 0] + co * dP[:, 1]
    P[1:] = P[0] + np.cumsum(dP, axis=0)
    Q = np.delete(X, ch, axis=0)
    D = np.hypot(P[:, None, 0] - Q[None, :, 0], P[:, None, 1] - Q[None, :, 1])
    tope = np.where(D < libre + 0.3, Q[None, :, 2], np.inf).min(axis=1) - libre
    z = np.minimum(P[:, 2], tope)
    w = max(1, len(z) // 8)
    for _ in range(3):                                         # sin saltos: suavizado, sin volver a entrar
        z = np.minimum(np.convolve(np.pad(z, w, mode="edge"), np.ones(2 * w + 1) / (2 * w + 1), "valid"), tope)
    sube = np.minimum(1.0, 4.0 * u)
    P[1:, 2] = P[0, 2] + (z[1:] - P[0, 2]) * sube
    X[ch] = P
    return X


def aduja_colgada(X, W, h, capa: float = ADUJA_CAPA, junta=ADUJA_JUNTA, chicote: float = ADUJA_CHICOTE,
                  escala: float = 1.0, rc: float = GANCHO_VIGA) -> tuple[np.ndarray, np.ndarray]:
    """La aduja de la ficha (X, acostada) colgada de un gancho por su ojo de +x: W es la línea del centro del alambre en lo
    más bajo del gancho, y h, hacia dónde va ese alambre (horizontal). En la mitad de arriba del ojo, los senos se juntan
    sobre el de adentro, uno junto al otro a lo largo del alambre (`capa`, por seno), como caen con su peso: ninguno pasa
    por encima del gancho. Se apoyan todos en la curva de abajo del gancho (de radio `rc`): el de adentro en el medio, y
    cada uno más afuera, a un lado y al otro, un poco más arriba en la curva. Más abajo, desde `junta` (grados desde lo
    más alto, alrededor del centro del seno de adentro), la aduja vuelve a como la dejó la ficha. El chicote (lo último de la cuerda, `chicote` d), que en la ficha sale de
    lado, cae con su peso por delante de la aduja (`chicote_que_cae`). Cuelga con su centro debajo del gancho. Da la cuerda juntada (en el marco de la ficha) y su matriz, que es solo un giro: lo que era
    +x sube, y el alambre pasa a lo largo de z de la ficha. Con `escala`, la aduja es de una cuerda más gruesa (o más
    delgada) que la de la ficha: la matriz la agranda entera, y el alambre, que no cambia, queda en lo más alto del ojo."""
    X = np.asarray(X, float).copy()
    tops = cimas(X)
    if not tops:
        raise U.UtileriaError("la aduja de la ficha no tiene senos en su ojo de +x")
    c, r0 = ojo_de_arriba(X, tops[0])
    d = X[:, :2] - c
    rho, th = np.hypot(d[:, 0], d[:, 1]), np.arctan2(d[:, 1], d[:, 0])
    a0, a1 = (math.radians(v) for v in junta)
    f = 0.5 - 0.5 * np.cos(math.pi * np.clip((a1 - np.abs(th)) / (a1 - a0), 0.0, 1.0))
    # El lugar de cada seno en la curva del gancho: el de adentro (el más cerca del centro del ojo, en la ficha) en el
    # medio, y los de más afuera, cada vez más a los lados. Así, el que queda más arriba en la curva es también el de más
    # afuera en el ojo, y al juntarse ninguno pasa por donde va otro. `rg`: el radio de la curva por donde va el centro
    # de la cuerda, en el marco de la ficha.
    n = len(tops)
    rg = (rc - GANCHO[1]) / escala - 0.5
    sitios = sorted(np.arange(n) - (n - 1) / 2, key=lambda v: (abs(v), v))
    fi_seno = np.empty(n)
    fi_seno[np.argsort(rho[tops], kind="stable")] = np.asarray(sitios) * capa / rg
    # De qué seno es cada punto de la mitad de arriba: lo que sigue, a lo largo de la cuerda, a lo más alto de cada uno.
    fi = np.zeros(len(X))
    for k, i in enumerate(tops):
        i0, i1 = i, i
        while i0 > 0 and f[i0 - 1] > 0:
            i0 -= 1
        while i1 < len(X) - 1 and f[i1 + 1] > 0:
            i1 += 1
        fi[i0:i1 + 1] = fi_seno[k]
    z0 = float(np.mean(X[tops, 2]))
    # De uno junto al otro en el plano de la aduja a uno junto al otro a lo largo del alambre, por un arco: a medio
    # camino no se acercan más que en las puntas.
    al = 0.5 * math.pi * f
    rho = r0 + (rho - r0) * np.where(rho > r0, np.cos(al), 1.0) + rg * (1.0 - np.cos(fi)) * np.sin(al)
    X[:, 0], X[:, 1] = c[0] + rho * np.cos(th), c[1] + rho * np.sin(th)
    X[:, 2] += rg * np.sin(fi) * np.sin(al)
    # Donde la aduja se apoya en el alambre: bajo lo más alto del seno de adentro, en el medio de los senos juntos.
    apoyo = np.array([c[0] + r0 - (GANCHO[1] / escala + 0.5), c[1], z0])
    v = X.mean(axis=0)[:2] - apoyo[:2]
    a = math.pi - math.atan2(v[1], v[0])                       # el giro que deja el centro debajo del apoyo
    Rz = np.array([[math.cos(a), -math.sin(a), 0.0], [math.sin(a), math.cos(a), 0.0], [0.0, 0.0, 1.0]])
    # El chicote, que en la ficha sale de lado, cae con su peso y se apoya por delante de la aduja.
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])
    X = chicote_que_cae(X, np.flatnonzero(s > s[-1] - chicote), Rz.T @ [-1.0, 0.0, 0.0])
    h = U._unitario(np.asarray(h, float) * [1.0, 1.0, 0.0])
    R = np.column_stack([Z, np.cross(h, Z), h]) @ Rz
    return X, _matriz(R, np.asarray(W, float) - escala * R @ apoyo, escala)


def alto_del_toldo(d: dict, x, y) -> np.ndarray:
    """Lo alto de la lona del toldo del almacén en (x, y): en las puntas de sus cuatro palos, que la atraviesan, lo de
    `alto` (más alta adelante, −y), con cada orilla colgada en medio por su peso, y el medio, por las dos."""
    (x0, x1), (y0, y1) = d["lona"]
    a = d["palos"]
    s = (np.asarray(x, float) - (x0 + a)) / (x1 - x0 - 2 * a)
    t = (np.asarray(y, float) - (y0 + a)) / (y1 - y0 - 2 * a)

    def cae(q):
        q = (2 * q - 1) ** 2
        return np.where(q <= 1.0, 1.0 - q, 0.6 * (q - 1.0))   # afuera de los palos, la orilla cae apenas
    za, zb = d["alto"]
    return za + (zb - za) * t - d["comba"] * (cae(s) + cae(t))


def malla_toldo(d: dict, n: tuple = (49, 33)) -> dict:
    """El toldo chico del almacén, quieto (`alto_del_toldo`): sus vértices, sus cuadriláteros y su uv (en d)."""
    (x0, x1), (y0, y1) = d["lona"]
    u, v = np.meshgrid(np.linspace(x0, x1, n[0]), np.linspace(y0, y1, n[1]), indexing="ij")
    V, F, uv = _rejilla(np.stack([u, v, alto_del_toldo(d, u, v)], -1), np.stack([u - x0, v - y0], -1))
    return {"V": V, "F": F, "uv": uv}


def _guardar_toldo(o: dict, carpeta: Path) -> None:
    """La malla del toldo del almacén, en `carpeta`, para render/blender/lugares.py."""
    carpeta.mkdir(parents=True, exist_ok=True)
    m = malla_toldo(o)
    ruta = carpeta / f"{o['nombre']}.npz"
    np.savez(ruta, vertices=m["V"].astype(np.float32), caras=m["F"].astype(np.int32), uv=m["uv"].astype(np.float32))
    o["malla"] = str(ruta)


def caja_con_herramientas() -> list[Objeto]:
    """La caja de madera del almacén (`CAJA_EN`), en la tierra, con el farol parado en la tapa y el hacha acostada de
    plano junto a él: la cara de su hoja, abajo, en la tapa."""
    o = np.array([*CAJA_EN, CAJA_PIE])
    R = _giro_de_modelo(CAJA_GIRO, 0.0)
    farol_en = o + R @ [*FAROL_TAPA, CAJA_TAPA]
    hacha_en = o + R @ [*HACHA_TAPA, CAJA_TAPA + HACHA_CAJA[0][1]]   # volcada, su x baja: lo más alto de su x, en la tapa
    return [modelo("caja", CAJA, o, CAJA_GIRO),
            modelo("farol", LANTERN, farol_en, CAJA_GIRO + FAROL_TAPA_GIRO),
            modelo("hacha", HACHA, hacha_en, CAJA_GIRO + HACHA_TAPA_GIRO, vuelca=90.0)]


def almacen() -> Lugar:
    """El almacén: el perchero de dos palos de 4 cm clavados, con la viga a 1,8 m atada a cada uno con un amarre
    cuadrado, y siete ganchos en S en la viga, cada uno con una aduja (la de la ficha del adujado) de su cuerda: de nylon
    de colores, de cabuya y de mecate, unas más gruesas y otras más delgadas; encima,
    el toldo chico de lona verde, en cuatro palos que lo atraviesan; abajo, a la izquierda, el balde y el saco, y a la
    derecha, la caja de madera con el farol y el hacha en la tapa, y el bidón. Debajo de los ganchos no hay nada: por
    ahí cae la aduja de la escena."""
    from .anfitrion import Cruz
    from .spec import cargar
    l = Lugar("almacen", "El almacén", [], [], focos={}, hierba=[], referencia={}, tomas=[])
    # Desde adelante a la derecha: así el sol (atrás a la izquierda de esta toma) da en el frente del perchero, donde
    # cuelgan las adujas.
    l.referencia = {"pos": (600.0, -260.0, 170.0), "mira": (0.0, -20.0, 160.0)}
    cruz = Cruz(cargar("amarre-cuadrado").anfitrion)
    r, yv = cruz.radio, cruz.zb - cruz.zt               # la viga va delante de los palos (−y), como un travesaño
    sube, sale = PERCHERO_SOBRA
    objetos = [palo(f"perchero-{k + 1}", (s * PERCHERO_X, 0.0, 0.0), (s * PERCHERO_X, 0.0, PERCHERO_ALTO + sube), r)
               for k, s in enumerate((-1, 1))]
    objetos.append(palo("viga", (-(PERCHERO_X + sale), yv, PERCHERO_ALTO), (PERCHERO_X + sale, yv, PERCHERO_ALTO), r))
    juntas = [U.matriz_junta((s * PERCHERO_X, 0.0), PERCHERO_ALTO, 0.0, cruz.zb) for s in (-1, 1)]
    h = np.array([0.0, 1.0, 0.0])                       # los ganchos, de través: la curva de abajo abre hacia adelante
    ganchos, radios = [], []
    for k, (x, (_, grueso)) in enumerate(zip(GANCHOS_X, ADUJAS)):
        radios.append(GANCHO_VIGA * max(1.0, grueso))
        g = gancho_en_s((x, yv, PERCHERO_ALTO), h, sobre=r, rc=radios[-1])
        objetos.append(Objeto(f"gancho-{k + 1}", "gancho", {"puntos": g["puntos"], "r": g["r"]},
                              Choque("barrido", {"puntos": g["puntos"], "radio": g["r"]}, metal=True)))
        ganchos.append([float(v) for v in g["W"]])
    # El toldo: la lona y sus cuatro palos, que la atraviesan y salen arriba lo que los de la tienda.
    (x0, x1), (y0, y1) = TOLDO_LONA
    a = TOLDO_PALOS
    objetos.append(Objeto("toldo", "toldo-quieto", {"lona": [[x0, x1], [y0, y1]], "palos": a, "alto": list(TOLDO_ALTO),
                                                    "comba": TOLDO_COMBA, "color": list(VERDE)}))
    for k, (x, y, z) in enumerate(((x0 + a, y0 + a, TOLDO_ALTO[0]), (x1 - a, y0 + a, TOLDO_ALTO[0]),
                                   (x1 - a, y1 - a, TOLDO_ALTO[1]), (x0 + a, y1 - a, TOLDO_ALTO[1]))):
        objetos.append(palo(f"palo-toldo-{k + 1}", (x, y, 0.0), (x, y, z + ESPIGA), PALO_TOLDO_R))
    objetos += caja_con_herramientas()
    objetos.append(modelo("bidon", BIDON, *BIDON_ALMACEN))
    objetos += balde("balde", (-165.0, -55.0, 0.0), 30.0)
    objetos.append(saco("saco", (-160.0, 50.0, 0.0), semilla=13))
    l.objetos = objetos
    l.copias = [("amarres", "amarre-cuadrado", "real", [M.tolist() for M in juntas])]
    l.nudos = [("aduja", "adujado", {"como": "adujas", "ganchos": ganchos, "h": h.tolist(), "radios": radios,
                                     "estilos": [e for e, _ in ADUJAS], "gruesos": [g for _, g in ADUJAS]})]
    W = np.asarray(ganchos[ADUJA_FOCO], float)
    Wg = np.asarray(ganchos[max(range(len(ADUJAS)), key=lambda k: ADUJAS[k][1])], float)   # el de la más gruesa
    l.focos = {"adujado": W.tolist()}
    l.hierba = [(-330.0, -170.0), (310.0, -210.0), (-290.0, 230.0), (330.0, 190.0), (70.0, -340.0)]
    junta = np.array([PERCHERO_X, yv / 2, PERCHERO_ALTO])
    l.tomas = [
        Toma("lugares-almacen", "El almacén, de lejos",
             "El perchero de dos palos, con la viga a 1,8 m y las siete adujas colgadas de sus ganchos, bajo "
             "el toldo chico de lona verde en sus cuatro palos; a la izquierda, el balde y el saco, y a la derecha, la "
             "caja de madera con el farol y el hacha en la tapa, y el bidón.",
             camara=dict(l.referencia), fov=40.0),
        Toma("lugares-almacen-perchero", "El perchero",
             "La viga de 4 cm, atada a cada palo con la copia del amarre cuadrado apretado de la ficha, y los siete ganchos "
             "en S de alambre de acero. De cada uno cuelga una aduja: la del adujado de la ficha, con los senos apretados "
             "en manojo y juntos sobre el alambre; de nylon de colores, de cabuya y de mecate, unas más gruesas y otras más "
             "delgadas.",
             camara={"pos": (0.0, -400.0, 190.0), "mira": (0.0, yv, 182.0)}, fov=24.0),
        Toma("lugares-almacen-aduja", "La aduja del medio, de cerca",
             "La aduja negra, la de la escena: el gancho pasa por encima de la viga y por el ojo de la aduja; las vueltas "
             "la aprietan por la mitad, y abajo cuelga el extremo del principio.",
             camara={"pos": tuple(W + [-38.0, -82.0, -8.0]), "mira": tuple(W + [0.0, 0.0, -22.0])}, fov=34.0),
        Toma("lugares-almacen-cabuya", "La cabuya gruesa, de cerca",
             "La aduja de cabuya de 12 mm, en su gancho más grande: los tres cabos torcidos, la fibra con pelusa y los "
             "senos juntos en manojo; a la derecha, la de mecate amarillo.",
             camara={"pos": tuple(Wg + [-24.0, -66.0, -10.0]), "mira": tuple(Wg + [4.0, 0.0, -17.0])}, fov=30.0),
        Toma("lugares-almacen-amarre", "Un amarre cuadrado de la viga",
             "La viga y el palo de la derecha, con la copia del amarre cuadrado apretado de la ficha.",
             camara={"pos": tuple(junta + [-45.0, -60.0, 8.0]), "mira": tuple(junta)}, fov=32.0),
        Toma("lugares-almacen-costado", "El almacén desde un costado",
             "El toldo de 3 × 2 m, más alto adelante para que el agua caiga atrás, con los palos que lo atraviesan en sus "
             "esquinas; bajo él, el perchero con las adujas.",
             camara={"pos": (-430.0, -250.0, 150.0), "mira": (0.0, 0.0, 170.0)}, fov=42.0),
        Toma("lugares-almacen-caja", "La caja de madera",
             "La caja de madera de 82 × 41 cm, con tapa, pestillo y asas de cuerda; en la tapa, el farol parado y el "
             "hacha acostada.",
             camara={"pos": (CAJA_EN[0] + 165.0, CAJA_EN[1] - 60.0, 110.0),
                     "mira": (CAJA_EN[0] - 5.0, CAJA_EN[1] - 5.0, 32.0)}, fov=36.0),
    ]
    return l


def _poner_adujas(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """Las adujas del perchero: la de la ficha, apretada en manojo (`aduja_en_manojo`) y colgada de cada gancho
    (`aduja_colgada`), cada una de su cuerda y de su grueso."""
    X, h_ = aduja_de_la_ficha(slug)
    X = aduja_en_manojo(X, slug)
    for k, (W, rc, estilo, grueso) in enumerate(zip(p["ganchos"], p["radios"], p["estilos"], p["gruesos"])):
        Y, M = aduja_colgada(X, W, p["h"], escala=grueso, rc=rc)
        datos["objetos"].append(_copia(f"{nombre}-{k + 1}", Y, h_, carpeta, estilo, M))


# --------------------------------------------------------------------------
# El arroyo
# --------------------------------------------------------------------------
CAUCE = (110.0, 50.0, 0.25)   # d: la mitad del ancho del cauce, del medio al borde de la orilla, donde empieza el pasto
                              # (sin lo que cambia a lo largo: CAUCE_ANCHO y CAUCE_PUENTE); lo hondo del lecho (40 cm); y
                              # hasta dónde llega el lecho desde el medio, de esa mitad (por uno): de ahí sube la orilla
CAUCE_ORILLA = 0.55           # la forma de la orilla (`perfil_de_la_orilla`): sube empinada desde el lecho, pasa el agua
                              # con un escalón corto y llega suave al pasto, a unos 23° sobre el agua
CAUCE_VUELTAS = ((55.0, 250.0, 2.62), (18.0, 90.0, 4.71), (5.0, 35.0, 2.0))   # d: el medio del cauce serpentea,
                                                                              # y = Σ a (sin(x/λ + φ) − sin φ)
CAUCE_ANCHO = (((0.16, 200.0, 0.4), (0.07, 65.0, 1.9)), ((0.16, 170.0, 5.5), (0.07, 55.0, 2.09)))
# Lo que cambia a lo largo el ancho de cada orilla (la de +y y la de −y), en dos ondas: cuánto (por uno), cada cuánto (d)
# y desde dónde. Las dos orillas son distintas. Con estas fases, los durmientes, los palos de la baranda y el balde
# quedan en tierra plana, y el cauce cruza el puente casi derecho (unos 14°).
CAUCE_PUENTE = (0.12, 110.0)      # junto al puente el cauce es más angosto (por eso va ahí): cuánto (por uno) y en qué
                                  # largo (d)
CAUCE_DISPAREJO = (3.0, 0.06)     # lo que sube y baja el lecho (d) y lo que entra y sale la orilla (por uno del ancho)
CAUCE_PASTO = 0.86                # hasta dónde llega el pasto, de la mitad del ancho: más adentro, la orilla es de tierra
CAUCE_FIN = (650.0, 850.0)        # d: lejos del centro el cauce se acaba: se hace bajo y angosto entre estas distancias
CAUCE_X = 900.0                   # d: hasta dónde llega el agua, a cada lado
CAUCE_TRAMO = 20.0                # d: el largo de cada tramo de lo que tapa el cauce (nudos/pasto.py quiere polígonos
                                  # convexos: el cauce va en tramos)
AGUA_Z = -25.0                    # d: el agua, a 20 cm del lecho: unos 1,1 m de orilla a orilla
AGUA_CORRE = 25.0                 # d por segundo: lo que avanza la onda del agua (20 cm/s)
DURMIENTE = (7.5, 130.0, 140.0)   # d: los dos troncos de 12 cm en que se apoya el puente en cada orilla: su radio, su
                                  # largo y a qué y del medio
LARGUERO = (6.25, 380.0, 40.0)    # d: los dos palos del puente, de 10 cm y 3 m: su radio, su largo y a qué x del medio
PISO = ((2.2, 2.9), (1.0, 1.6), 52.0, 150.0)   # d: los palitos del piso, de 3,5 a 4,6 cm: su radio, el hueco entre dos,
                                               # hasta qué x llegan y hasta qué y llega el piso, a cada lado
PISO_CORDEL = (0.75, (0.25, 0.85), 4.5)   # el cordel del piso (6 mm): su grueso (d), por dónde sube a cada palito y
                                          # por dónde baja de él (del radio del larguero, hacia afuera) y lo que se
                                          # aparta de cada durmiente, por debajo del larguero (d)
PISO_ESTILO = "cabuya"            # el cordel del piso, de cabuya
BARANDA = (135.0, 20.0, 15.0, 8.0)   # d: la baranda de cada lado: la altura del pasamanos, lo que cada palo sube más
                                     # allá, lo que el pasamanos sale más allá de cada palo y de dónde termina el piso a
                                     # cada palo
BALDE_ARROYO = (-100.0, -145.0)   # d: el balde lleno en la orilla de adelante, a la izquierda del puente: el sol le da
                                  # de lado, y las tomas de cerca, del lado del sol, quedan en la orilla. Su boca queda a
                                  # unos 8 d de la barranca: más cerca, el fondo quedaba en el aire
PALO_BALDE = ((-108.0, 62.0), 1.2, (0.9, 1.75, 1.4, 4.5))   # el palo de donde cuelga la cuerda del balde (Gabriel, 23 dic:
                                  # «Sí, ponlo»), atravesado sobre los dos pasamanos: de qué x a qué x (d) y lo que gira
                                  # en planta (grados), para que su amarre no toque el de la baranda. Y las dos ramitas
                                  # cortadas entre las que pasa la cuerda, que no la dejan correrse (d): su radio, a cuánto
                                  # de la cuerda nace cada una, lo que se abre hacia la punta y lo que sale del palo
BALDE_LLENO = 29.0                # d: el agua del balde lleno, de 32,5 d de alto
BALDE_SOBRE = 1.0                 # d: el fondo del balde, sobre la cuerda que le pasa por debajo (como el barril de la
                                  # ficha, `spec.BASE_BARRIL`)
BALDE_ASA = -15.0                 # grados: el asa del balde, casi parada y caída hacia atrás, lejos de la cámara: así
                                  # no se cruza con la eslinga (hacia adelante, una pierna le pasa por la punta)
PIEDRAS_ARROYO = ((16, (0.0, 0.42), (0.03, 0.09), 0.35), (10, (0.42, 0.62), (0.04, 0.11), 0.4),
                  (5, (0.62, 0.85), (0.05, 0.12), 0.45), (4, (1.05, 1.35), (0.06, 0.14), 0.4))
# Las piedras sueltas de `rock_moss_set_01` (`piedras_del_arroyo`), por grupos: en el agua, en el borde del agua (medio
# hundidas), en la orilla de tierra y en el pasto. Cada grupo: cuántas, dónde a lo ancho del cauce (por uno de la mitad
# de su orilla: el agua llega a unos 0,46), su escala (más chicas que grandes) y cuánto de su alto se hunde.
PIEDRAS_LEJOS = (420.0, 45.0)     # d: hasta qué x a cada lado del puente hay piedras, y lo que se apartan del balde
FINOS_ARROYO = ((-460.0, 460.0), (-330.0, 300.0), 2.0)   # nudos/escenas.py: el suelo fino: el cauce que se ve


def medio_del_cauce(x) -> tuple[np.ndarray, np.ndarray]:
    """El medio del cauce en x: su y y su pendiente (dy/dx). Pasa por el origen, bajo el puente."""
    x = np.asarray(x, float)
    y = sum(a * (np.sin(x / l_ + f) - math.sin(f)) for a, l_, f in CAUCE_VUELTAS)
    dy = sum(a / l_ * np.cos(x / l_ + f) for a, l_, f in CAUCE_VUELTAS)
    return y, dy


def ancho_del_cauce(x, lado: int = 1) -> np.ndarray:
    """La mitad del ancho del cauce en x, del medio al borde de la orilla del lado `lado` (1, la de +y; −1, la de −y):
    cada orilla con sus ondas (CAUCE_ANCHO), y las dos más cerca junto al puente (CAUCE_PUENTE)."""
    x = np.asarray(x, float)
    ondas = CAUCE_ANCHO[0 if lado > 0 else 1]
    angosto = 1 - CAUCE_PUENTE[0] * np.exp(-(x / CAUCE_PUENTE[1]) ** 2)
    return CAUCE[0] * (1 + sum(a * np.sin(x / l_ + f) for a, l_, f in ondas)) * angosto


def _en_el_cauce(x, y) -> tuple[np.ndarray, np.ndarray]:
    """Dónde cae cada punto a lo ancho del cauce (0 en el medio, 1 en el borde de su orilla, con lo que entra y sale) y
    cuánto se acaba ahí (CAUCE_FIN)."""
    from .pasto import ondas, suave
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    fin = suave(np.hypot(x, y), *CAUCE_FIN)
    d = y - medio_del_cauce(x)[0]
    b = np.where(d >= 0, ancho_del_cauce(x, 1), ancho_del_cauce(x, -1))
    b = b * (1 - 0.6 * fin) * (1 + CAUCE_DISPAREJO[1] * ondas(x, y, 23, 0.02, 5))
    return np.abs(d) / b, fin


def perfil_de_la_orilla(u) -> np.ndarray:
    """De 1 en el lecho (hasta CAUCE[2]) a 0 en el borde de la orilla (u = 1), sin quiebres: arriba llega plana al pasto
    y abajo sube empinada (CAUCE_ORILLA)."""
    s = np.clip((np.asarray(u, float) - CAUCE[2]) / (1 - CAUCE[2]), 0.0, 1.0) ** CAUCE_ORILLA
    return 1 - s * s * (3 - 2 * s)


def hondo_del_cauce(x, y) -> np.ndarray:
    """Lo que el cauce baja el suelo en (x, y): nada afuera de las orillas; adentro, la orilla (`perfil_de_la_orilla`) y
    el lecho, a CAUCE[1] y disparejo. Lejos del centro se acaba (CAUCE_FIN). Siempre ≤ 0, como pide nudos/escenas.py."""
    from .pasto import ondas
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    u, fin = _en_el_cauce(x, y)
    lecho = CAUCE[1] + CAUCE_DISPAREJO[0] * ondas(x, y, 17, 0.03, 5)
    return -lecho * perfil_de_la_orilla(u) * (1 - fin)


def tapado_del_cauce() -> list:
    """Lo que tapa el cauce para nudos/pasto.py (`TAPADO`): el agua y la orilla de tierra, hasta CAUCE_PASTO del ancho;
    ahí no crece pasto ni caen hojas. Más afuera, el pasto llega al borde, por donde la orilla ya es suave. En tramos de
    CAUCE_TRAMO, cada uno un cuadrilátero convexo (sus lados en x son paralelos), en el sentido contrario al reloj."""
    from .pasto import suave
    out = []
    xs = np.arange(-CAUCE_X, CAUCE_X + 1e-6, CAUCE_TRAMO)
    yc = medio_del_cauce(xs)[0]
    bm, bp = ancho_del_cauce(xs, -1), ancho_del_cauce(xs, 1)
    cerca = np.hypot(xs, np.maximum(np.abs(yc) - np.maximum(bm, bp), 0.0))   # lo del tramo más cerca del centro
    k = CAUCE_PASTO * (1 - 0.6 * suave(cerca, *CAUCE_FIN))
    for i in range(len(xs) - 1):
        if min(cerca[i], cerca[i + 1]) >= CAUCE_FIN[1]:
            continue
        out.append([[float(xs[i]), float(yc[i] - k[i] * bm[i])], [float(xs[i + 1]), float(yc[i + 1] - k[i + 1] * bm[i + 1])],
                    [float(xs[i + 1]), float(yc[i + 1] + k[i + 1] * bp[i + 1])], [float(xs[i]), float(yc[i] + k[i] * bp[i])]])
    return out


AGUA_CIELO = ((60.0, 90.0, 120.0), (12.0, 18.0, 24.0), (38.0, 46.0, 54.0),
              (6.0, 12.0, 20.0, 30.0, 45.0, 65.0, 90.0, 130.0))
#   lo que el agua ve del cielo, para su reflejo (`cielo_del_agua`): hacia dónde (grados; las tomas miran desde la orilla
#   de adelante, así que el agua les refleja lo que está hacia la del fondo, +y); en qué alturas, las bajas (lo que
#   refleja vista de lejos) y las altas (vista de cerca, desde arriba) (grados); y a qué distancias se busca lo que lo
#   tapa (d). De lejos, sin esto, el agua reflejaba el cielo claro aun bajo el puente y frente a la orilla: se veía como
#   una franja lechosa


def cielo_del_agua(x, y) -> tuple[np.ndarray, np.ndarray]:
    """Lo que se ve del cielo desde el agua en (x, y), en las alturas bajas y en las altas de AGUA_CIELO (de 0 a 1): lo
    tapan la tierra (la orilla y el pasto, con `hondo_del_cauce`) y el puente (una caja, de lo de abajo de los palos a lo
    de arriba del piso)."""
    rumbos, bajas, altas, pasos = AGUA_CIELO
    x, y = np.asarray(x, float).ravel(), np.asarray(y, float).ravel()
    t = np.asarray(pasos, float)
    z0, z1 = 2 * DURMIENTE[0], 2 * DURMIENTE[0] + 2 * LARGUERO[0] + 2 * PISO[0][1]
    out = []
    for alturas in (bajas, altas):
        libre = np.zeros(len(x))
        for a in rumbos:
            for e in alturas:
                c, s, k = math.cos(math.radians(a)), math.sin(math.radians(a)), math.tan(math.radians(e))
                X, Y = x[:, None] + t * c, y[:, None] + t * s
                tapa = np.any(AGUA_Z + t * k < hondo_del_cauce(X, Y), axis=1)
                tp = np.linspace((z0 - AGUA_Z) / k, (z1 - AGUA_Z) / k, 6)
                X, Y = x[:, None] + tp * c, y[:, None] + tp * s
                tapa |= np.any((np.abs(X) < PISO[2]) & (np.abs(Y) < PISO[3]), axis=1)
                libre += ~tapa
        out.append(libre / (len(rumbos) * len(alturas)))
    return out[0], out[1]


def malla_agua(paso: float = 4.0, filas: int = 25) -> dict:
    """El agua del arroyo, a AGUA_Z: una cinta a lo largo del medio del cauce, más ancha que el agua (la orilla la tapa:
    ahí está la orilla del agua). Su uv, en d: a lo largo del cauce (desde el puente) y a lo ancho (desde el medio), para
    la onda que avanza. Y en cada vértice, lo hondo del agua (d; 0 bajo la orilla), para lo turbio, y lo que ve del cielo
    (`cielo_del_agua`), para su reflejo."""
    x = np.arange(-CAUCE_X, CAUCE_X + 1e-6, paso)
    yc, dy = medio_del_cauce(x)
    s = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(x), np.diff(yc)))])
    s -= np.interp(0.0, x, s)
    v = np.linspace(-0.9, 0.9, filas)
    Y = yc[:, None] + v[None] * np.where(v[None] >= 0, ancho_del_cauce(x, 1)[:, None], ancho_del_cauce(x, -1)[:, None])
    P = np.stack([np.repeat(x[:, None], filas, 1), Y, np.full(Y.shape, AGUA_Z)], -1)
    V, F, uv = _rejilla(P, np.stack([np.repeat(s[:, None], filas, 1), Y - yc[:, None]], -1))
    bajo, alto = cielo_del_agua(V[:, 0], V[:, 1])
    return {"V": V, "F": F, "uv": uv, "hondo": np.maximum(AGUA_Z - hondo_del_cauce(V[:, 0], V[:, 1]), 0.0),
            "cielo_bajo": bajo, "cielo_alto": alto}


def _guardar_arroyo(o: dict, carpeta: Path) -> None:
    """La malla del agua del arroyo, en `carpeta`, para render/blender/lugares.py."""
    carpeta.mkdir(parents=True, exist_ok=True)
    m = malla_agua()
    ruta = carpeta / f"{o['nombre']}.npz"
    np.savez(ruta, vertices=m["V"].astype(np.float32), caras=m["F"].astype(np.int32), uv=m["uv"].astype(np.float32),
             **{k: m[k].astype(np.float32) for k in ("hondo", "cielo_bajo", "cielo_alto")})
    o["malla"] = str(ruta)


PEZ = (7.5, 0.13, 0.055)          # la sardina de los arroyos (Astyanax aeneus), de 6 cm: su largo (d) y la mitad de su
                                  # alto y de su ancho, por su largo: alta y aplastada de lado
PEZ_CUERPO = ((0.0, 0.03, 0.1, 0.22, 0.35, 0.5, 0.65, 0.76, 0.84),   # el cuerpo, de la trompa (0) a la cola (0,84):
              (0.0, 0.42, 0.72, 0.95, 1.0, 0.88, 0.58, 0.36, 0.32),  # su alto y su ancho, por uno de lo más grueso
              (0.0, 0.5, 0.82, 1.0, 0.95, 0.75, 0.45, 0.28, 0.24))
PEZ_COLA = (0.82, 0.2, 0.95, 0.6)  # la aleta de la cola: de dónde sale (por uno del largo), su largo, su alto en la punta
                                   # (por uno del alto del cuerpo) y lo que mide su medio (por uno de las puntas): en
                                   # horquilla
PEZ_ALETAS = (((0.42, 0.55), 0.6, 1), ((0.58, 0.8), 0.32, -1))   # la dorsal y la anal: de dónde a dónde va su base,
                                                                 # su alto (por uno del alto del cuerpo) y hacia dónde
PEZ_OJO = (0.075, 0.33, 0.045)    # el ojo: dónde (por uno del largo y del alto) y su radio (por uno del largo)
PEZ_MANCHAS = ((0.8, 0.0, 0.06, 0.55, 1.0), (0.27, 0.25, 0.025, 0.18, 1.0), (0.6, 0.08, 0.22, 0.12, 0.4))
#   la mancha negra de la cola (en el pedúnculo, hasta la base de la aleta), la del hombro y la banda oscura del costado,
#   que llega a la de la cola: dónde (largo, alto), qué tan grande (largo, alto) y qué tan oscura
PECES = (9, (-145.0, -92.0), (8.0, 10.5), 0.3, 10.0)
#   el cardumen: cuántos, entre qué x del cauce (lejos del puente, en las tomas del agua y de los peces: desde la toma de
#   lejos el puente tapa esa agua), de qué largo (d: de 6,4 a 8,4 cm, las grandes; la sardina llega a 12 cm), hasta
#   dónde a lo ancho del agua (por uno de la mitad del cauce) y cuánto se aparta cada una de nadar contra la corriente
#   (grados): juntas y casi parejas, como un cardumen en el agua que corre
PECES_ALTO = (3.0, 3.5, 8.0)      # d: lejos del lecho, y entre cuánto bajo el agua va lo de arriba del cuerpo: nadan cerca
                                  # de la superficie, donde el agua turbia casi no las tapa
PECES_LADEO = (3, (25.0, 45.0))   # las que van de lado, como cuando comen, con el costado de plata hacia la orilla de
                                  # adelante, de donde miran las tomas: cuántas y cuánto (grados)


def malla_pez(largo: float = PEZ[0], fase: float = 0.0, dobla: float = 0.05, n: int = 36, m: int = 20) -> dict:
    """Una sardina de `largo` d, de numpy, con la trompa en el origen y el cuerpo hacia −x; doblada de lado como al nadar
    (`dobla`, por uno del largo, en la cola; `fase`, por uno de la onda). Triángulos: el cuerpo, la cola en horquilla y
    la dorsal y la anal, delgadas. Sus atributos por vértice: «lomo» (de −1, la panza, a 1, el lomo), «aleta» (1 en las
    aletas), «ojo» (1 en el centro del ojo) y «mancha» (las dos manchas negras)."""
    from scipy.interpolate import PchipInterpolator
    L = float(largo)
    a0, b0 = PEZ[1] * L, PEZ[2] * L
    ks, ka, kb = (np.asarray(k, float) for k in PEZ_CUERPO)
    alto, ancho = PchipInterpolator(ks, ka), PchipInterpolator(ks, kb)

    def lado(s):
        return dobla * L * np.asarray(s, float) ** 2 * np.sin(2 * np.pi * (np.asarray(s, float) - fase))

    s = ks[-1] * np.linspace(0.0, 1.0, n)[1:] ** 1.5
    t = np.linspace(0.0, 2 * np.pi, m, endpoint=False)
    A, B = a0 * alto(s)[:, None], b0 * ancho(s)[:, None]
    P = np.stack([np.repeat(-s[:, None] * L, m, 1), lado(s)[:, None] + B * np.sin(t), A * np.cos(t)], -1).reshape(-1, 3)
    V = [np.zeros((1, 3)), P]
    lomo = [np.ones(1), np.tile(np.cos(t), n - 1)]
    aleta = [np.zeros(2 + len(P))]
    F = [np.stack([np.zeros(m, int), 1 + (np.arange(m) + 1) % m, 1 + np.arange(m)], -1)]
    i, j = np.meshgrid(np.arange(n - 2), np.arange(m), indexing="ij")
    a, b = 1 + i * m + j, 1 + i * m + (j + 1) % m
    F += [np.stack([a, b, b + m], -1).reshape(-1, 3), np.stack([a, b + m, a + m], -1).reshape(-1, 3)]
    fin = 1 + (n - 2) * m                                 # la cola del cuerpo, cerrada con un vértice al medio
    F.append(np.stack([fin + (np.arange(m) + 1) % m, fin + np.arange(m), np.full(m, len(P) + 1)], -1))
    V.append(np.array([[-s[-1] * L, lado(s[-1]), 0.0]]))
    lomo.append(np.zeros(1))
    cuenta = 2 + len(P)

    def hoja(Q, z_rel):
        """Una aleta: una rejilla de puntos Q (p, q, 3), en triángulos."""
        nonlocal cuenta
        p, q = Q.shape[:2]
        ii, jj = np.meshgrid(np.arange(p - 1), np.arange(q - 1), indexing="ij")
        c = cuenta + ii * q + jj
        F.extend([np.stack([c, c + q, c + q + 1], -1).reshape(-1, 3), np.stack([c, c + q + 1, c + 1], -1).reshape(-1, 3)])
        V.append(Q.reshape(-1, 3))
        lomo.append(np.clip(z_rel, -1.0, 1.0).reshape(-1))
        aleta.append(np.ones(p * q))
        cuenta += p * q

    s0, lc, punta, medio = PEZ_COLA
    u, w = np.linspace(0.0, 1.0, 6), np.linspace(-1.0, 1.0, 9)
    a_ped = a0 * float(alto(ks[-1]))
    largo_c = lc * L * (medio + (1 - medio) * np.abs(w) ** 1.3)
    xs = s0 * L + u[:, None] * largo_c[None]
    z = w[None] * (a_ped + (punta * a0 - a_ped) * u[:, None] ** 0.8)
    hoja(np.stack([-xs, lado(xs / L), z], -1), z / a0)
    for (sa, sb), h, haciaz in PEZ_ALETAS:
        u, k = np.linspace(0.0, 1.0, 5), np.linspace(0.0, 1.0, 4)
        sb_ = sa + (sb - sa) * u
        base = 0.92 * a0 * alto(sb_)
        hd = h * a0 * (1 - 0.75 * u)
        xs = sb_[:, None] * L + 0.08 * L * k[None]
        z = haciaz * (base[:, None] + hd[:, None] * k[None])
        hoja(np.stack([-xs, lado(xs / L), z], -1), z / a0)
    V = np.concatenate(V)
    F = np.concatenate(F).astype(np.int32)
    lomo = np.concatenate(lomo)
    aleta = np.concatenate(aleta)
    xe, ze, re = PEZ_OJO
    ojo = np.clip(1 - np.hypot(V[:, 0] + xe * L, V[:, 2] - ze * a0) / (re * L), 0.0, 1.0) * (1 - aleta)
    mancha = np.zeros(len(V))
    for sm, zm, ds, dz, cuanto in PEZ_MANCHAS:
        mancha = np.maximum(mancha, cuanto * np.exp(-((-V[:, 0] / L - sm) / ds) ** 2 - ((V[:, 2] / a0 - zm) / dz) ** 2))
    return {"V": V, "F": F, "lomo": lomo, "aleta": aleta, "ojo": ojo, "mancha": mancha}


def peces_del_arroyo(semilla: int = 431) -> list[tuple]:
    """El cardumen de sardinas del arroyo (PECES): x, y, z del medio de cada una, rumbo (grados), largo, fase, dobla y
    ladeo (grados, de lado sobre su largo: PECES_LADEO). Nadan juntas contra la corriente (hacia −x, con el cauce), cerca
    de la superficie (PECES_ALTO), lejos de las piedras y una de otra."""
    rng = np.random.default_rng((semilla, 71))
    cuantos, (x0, x1), (l0, l1), ancho, aparta = PECES
    piedras = [(x, y, 125.0 * e) for _, x, y, _, e, _ in piedras_del_arroyo()]
    out = []
    for _ in range(4000):
        if len(out) == cuantos:
            break
        x = float(rng.uniform(x0, x1))
        lado = 1 if rng.uniform() < 0.5 else -1
        y = float(medio_del_cauce(x)[0] + lado * rng.uniform(0.0, ancho) * ancho_del_cauce(x, lado))
        largo = float(rng.uniform(l0, l1))
        if any(math.hypot(x - q[0], y - q[1]) < q[2] + largo for q in piedras):
            continue
        if any(math.hypot(x - q[0], y - q[1]) < 1.3 * max(largo, q[4]) for q in out):
            continue
        lejos, h0, h1 = PECES_ALTO
        a = PEZ[1] * largo
        bajo, alto_ = max(float(hondo_del_cauce(x, y)) + lejos + a, AGUA_Z - h1 - a), AGUA_Z - h0 - a
        if bajo > alto_:
            continue
        rumbo = math.degrees(math.atan2(-float(medio_del_cauce(x)[1]), -1.0)) + float(rng.uniform(-aparta, aparta))
        out.append((x, y, float(rng.uniform(bajo, alto_)), rumbo, largo, float(rng.uniform()),
                    float(rng.uniform(0.03, 0.07)), 0.0))
    n, (g0, g1) = PECES_LADEO
    for k in rng.choice(len(out), n, replace=False):
        out[k] = (*out[k][:7], float(rng.uniform(g0, g1)))
    return out


def malla_peces(semilla: int = 431) -> dict:
    """Las mallas de las sardinas del cardumen (`peces_del_arroyo`), juntas, con sus atributos y lo hondo del agua donde
    nada cada una («hondo», como el de `malla_agua`: lo turbio que el agua le pone encima a lo que está en el lecho)."""
    partes = []
    for x, y, z, rumbo, largo, fase, dobla, ladeo in peces_del_arroyo(semilla):
        p = malla_pez(largo, fase, dobla)
        g, t = math.radians(rumbo), math.radians(ladeo)
        R = np.array([[math.cos(g), -math.sin(g), 0.0], [math.sin(g), math.cos(g), 0.0], [0.0, 0.0, 1.0]])
        Rl = np.array([[1.0, 0.0, 0.0], [0.0, math.cos(t), -math.sin(t)], [0.0, math.sin(t), math.cos(t)]])
        p["V"] = p["V"] @ Rl.T @ R.T + [x + largo / 2 * math.cos(g), y + largo / 2 * math.sin(g), z]
        p["hondo"] = np.full(len(p["V"]), AGUA_Z - float(hondo_del_cauce(x, y)))
        partes.append(p)
    out, base = {k: [] for k in partes[0]}, 0
    for p in partes:
        for k, v in p.items():
            out[k].append(v + base if k == "F" else v)
        base += len(p["V"])
    return {k: np.concatenate(v) for k, v in out.items()}


def _guardar_peces(o: dict, carpeta: Path) -> None:
    """Las mallas del cardumen, en `carpeta`, para render/blender/lugares.py."""
    carpeta.mkdir(parents=True, exist_ok=True)
    m = malla_peces()
    ruta = carpeta / f"{o['nombre']}.npz"
    np.savez(ruta, vertices=m["V"].astype(np.float32), caras=m["F"].astype(np.int32),
             **{k: m[k].astype(np.float32) for k in ("lomo", "aleta", "ojo", "mancha", "hondo")})
    o["malla"] = str(ruta)


def palitos_del_piso(semilla: int = 431) -> list[dict]:
    """Los palitos del piso del puente, acostados de través (a lo largo de x) sobre los dos largueros, uno junto al otro
    con su hueco, de −PISO[3] a PISO[3]: cada uno con su radio, su y, la altura de su eje y de dónde a dónde va en x."""
    rng = np.random.default_rng((semilla, 3))
    (r0, r1), (h0, h1), xs, ys = PISO
    rl = LARGUERO[0]
    arriba = 2 * DURMIENTE[0] + 2 * rl            # lo de arriba de los largueros, apoyados en los durmientes
    out, y = [], -ys
    while True:
        r = float(rng.uniform(r0, r1))
        if out:
            y += out[-1]["r"] + r + float(rng.uniform(h0, h1))
        else:
            y += r
        if y + r > ys:
            break
        corre = float(rng.uniform(-2.0, 2.0))
        out.append({"r": r, "y": y, "z": arriba + r, "x": [-xs + corre + float(rng.uniform(-3.0, 0.0)),
                                                          xs + corre + float(rng.uniform(0.0, 3.0))]})
    return out


def puente() -> tuple[list, list, list]:
    """El puente de dos palos: los dos largueros de 10 cm, apoyados en un durmiente en cada orilla, con el piso de palitos
    de través, atado a cada larguero con el amarre de piso (`amarre_de_piso`), y una baranda a cada lado, de dos palos
    clavados en las orillas y el pasamanos atado a cada uno con un amarre cuadrado. Los objetos, las matrices de las
    copias del amarre cuadrado y los palitos del piso."""
    from .anfitrion import Cruz
    from .spec import cargar
    rd, ld, yd = DURMIENTE
    rl, ll, xl = LARGUERO
    objetos = [tronco(f"durmiente-{k + 1}", (0.0, s * yd), rd, ld, 0.0, 70 + k) for k, s in enumerate((-1, 1))]
    zl = 2 * rd + rl
    objetos += [palo(f"larguero-{k + 1}", (s * xl, -ll / 2, zl), (s * xl, ll / 2, zl), rl) for k, s in enumerate((-1, 1))]
    piso = palitos_del_piso()
    objetos += [palo(f"piso-{k + 1:02d}", (p["x"][0], p["y"], p["z"]), (p["x"][1], p["y"], p["z"]), p["r"])
                for k, p in enumerate(piso)]
    cruz = Cruz(cargar("amarre-cuadrado").anfitrion)
    alto, sube, sale, aparta = BARANDA
    junto = cruz.zt - cruz.zb                      # de cada palo al pasamanos, que va por dentro
    xp = xl + rl + cruz.radio + 1.0
    yp = PISO[3] + aparta
    juntas = []
    for k, s in enumerate((-1, 1)):
        for j, t in enumerate((-1, 1)):
            objetos.append(palo(f"baranda-{k + 1}-{j + 1}", (s * xp, t * yp, 0.0), (s * xp, t * yp, alto + sube), cruz.radio))
            juntas.append(U.matriz_junta((s * xp, t * yp), alto, -s * math.pi / 2, cruz.zb))
        xr = s * (xp - junto)
        objetos.append(palo(f"pasamanos-{k + 1}", (xr, -yp - sale, alto), (xr, yp + sale, alto), cruz.radio))
    return objetos, juntas, piso


def palo_del_balde() -> tuple[list, list]:
    """El palo de donde cuelga la cuerda del balde (PALO_BALDE): atravesado sobre los dos pasamanos, atado a cada uno con
    un amarre cuadrado, y con su punta encima del balde, para que suba derecho. La cuerda le pasa por encima entre dos
    ramitas cortadas. Los objetos y las matrices de las copias del amarre."""
    from .anfitrion import Cruz
    from .spec import cargar
    cruz = Cruz(cargar("amarre-cuadrado").anfitrion)
    (x0, x1), gira, (r, junto, abre, sale) = PALO_BALDE
    xb, yb = BALDE_ARROYO
    z, m = BARANDA[0] + cruz.zt - cruz.zb, math.tan(math.radians(gira))

    def eje(x):                                    # donde cuelga la cuerda, justo detrás de ella: así sube derecho
        return x, yb + cruz.radio + 0.55 + m * (x - xb), z

    objetos = [palo("palo-balde", eje(x0), eje(x1), cruz.radio)]
    for k, s in enumerate((-1, 1)):
        x = xb + s * junto
        objetos.append(palo(f"ramita-{k + 1}", eje(x), np.add(eje(x), (s * abre, 0.0, cruz.radio + sale)), r))
    # El amarre de la ficha, acostado: su palo parado es el pasamanos y el de encima, este. Va girado la mitad que el palo:
    # así queda igual de cerca de los dos. Los chicotes, hacia el medio del puente.
    xp = LARGUERO[2] + LARGUERO[0] + cruz.radio + 1.0 - (cruz.zt - cruz.zb)
    a = math.pi + math.radians(gira) / 2
    juntas = []
    for s in (-1, 1):
        M = np.eye(4)
        M[:2, :2] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
        M[:3, 3] = (s * xp, eje(s * xp)[1], BARANDA[0] - cruz.zb)
        juntas.append(M)
    return objetos, juntas


def _fuera_de_palos(P, palos: list, r: float, vueltas: int = 300, tira: float = 0.5, holgura: float = 0.03,
                    margen: float = 2.0) -> np.ndarray:
    """La cuerda P (de radio r) tirante entre sus dos puntas y afuera de los palos [(a, b, radio)]: en cada vuelta se
    estira un poco hacia la recta de sus vecinos y después sale de cada palo donde entra. Cada palo mira solo los puntos
    que estaban a menos de `margen` de tocarlo, y la lista se rehace cuando algún punto se movió más que eso."""
    P = np.asarray(P, float).copy()
    palos = [(np.asarray(a, float), np.asarray(b, float) - np.asarray(a, float), rad + r + holgura) for a, b, rad in palos]

    def pie(Q, a, e):
        C = a + np.clip((Q - a) @ e / (e @ e), 0.0, 1.0)[:, None] * e
        return C, Q - C

    cerca, P0 = None, None
    for _ in range(vueltas):
        P[1:-1] += tira * (0.5 * (P[:-2] + P[2:]) - P[1:-1])
        if cerca is None or np.einsum("ij,ij->i", P - P0, P - P0).max() > margen ** 2:
            P0 = P.copy()
            cerca = [np.flatnonzero(np.linalg.norm(pie(P, a, e)[1], axis=1) < rr + margen) for a, e, rr in palos]
        for (a, e, rr), i in zip(palos, cerca):
            if not len(i):
                continue
            C, d = pie(P[i], a, e)
            n = np.linalg.norm(d, axis=1)
            m = (n < rr) & (n > 1e-9)
            P[i[m]] = C[m] + d[m] * (rr / n[m])[:, None]
    return P


def amarre_de_piso(s: int, piso: list[dict]) -> np.ndarray:
    """El cordel que ata el piso al larguero del lado s (−1 o 1), por fuera: da dos vueltas al larguero antes del primer
    palito; pasa por encima de cada palito, del lado de afuera del larguero; entre uno y el siguiente baja por fuera,
    rodea el larguero por debajo, sube por dentro y cruza por encima, por el hueco; y al final da otras dos vueltas. Donde
    el larguero se apoya en un durmiente, no lo rodea: pasa de un palito al siguiente. Se tira y se saca de los palos
    (`_fuera_de_palos`)."""
    rd, _, yd = DURMIENTE
    rl, _, xl = LARGUERO
    rc = PISO_CORDEL[0] / 2
    xb, zb = s * xl, 2 * rd + rl
    Rb = rl + rc + 0.05
    # Sube a cada palito cerca de lo alto del larguero y baja de él más afuera: así lo que baja y lo que sube no se
    # juntan en el hueco.
    sube, baja = (math.asin(f * rl / Rb) for f in PISO_CORDEL[1])

    def vueltas(y0, y1, a0, a1):
        al = np.linspace(a0, a1, int(36 * (a1 - a0) / (2 * math.pi)) + 2)
        yy = np.linspace(y0, y1, len(al))
        return np.column_stack([xb + s * Rb * np.sin(al), yy, zb + Rb * np.cos(al)])

    def encima(p):
        f = np.radians(np.linspace(-60.0, 60.0, 9))
        R = p["r"] + rc + 0.05
        x = xb + s * Rb * np.linspace(math.sin(sube), math.sin(baja), len(f))
        return np.column_stack([x, p["y"] + R * np.sin(f), p["z"] + R * np.cos(f)])

    y0, y1 = piso[0]["y"], piso[-1]["y"]
    tramos = [np.array([[xb + s * (Rb + 2.0), y0 - 14.0, zb + 4.0]]), vueltas(y0 - 11.0, y0 - 3.0, sube - 4 * math.pi, sube)]
    for k, p in enumerate(piso):
        tramos.append(encima(p))
        if k + 1 == len(piso):
            break
        q = piso[k + 1]
        hueco = (p["y"] + p["r"] + q["y"] - q["r"]) / 2
        if min(abs(hueco - yd), abs(hueco + yd)) > PISO_CORDEL[2]:
            tramos.append(vueltas(p["y"] + 2.2, q["y"] - 2.2, baja, sube + 2 * math.pi))
    tramos.append(vueltas(y1 + 3.0, y1 + 11.0, baja, baja + 4 * math.pi))
    tramos.append(np.array([[xb + s * (Rb + 2.0), y1 + 14.0, zb - 4.0]]))
    P = U.remuestrear(np.vstack(tramos), 0.25)
    palos = [((xb, -LARGUERO[1] / 2, zb), (xb, LARGUERO[1] / 2, zb), rl)]
    palos += [((p["x"][0], p["y"], p["z"]), (p["x"][1], p["y"], p["z"]), p["r"]) for p in piso]
    palos += [((-DURMIENTE[1] / 2, t * yd, rd), (DURMIENTE[1] / 2, t * yd, rd), rd) for t in (-1, 1)]
    return _fuera_de_palos(P, palos, rc)


def _cordel(nombre: str, P, carpeta: Path, grosor: float, estilo: str, h: float = 0.25) -> dict:
    """Como `utileria.malla_cuerda`, con los cabos de las cuerdas torcidas (la cabuya) y menos lados: para un cordel
    largo y delgado, que se ve de lejos."""
    from .blender import guardar_trenza, malla_trenza
    from .prueba_atar import _tramos
    from .trenza import ESTILOS
    e = ESTILOS[estilo]
    X = U.remuestrear(P, h)
    m = malla_trenza(X, radio=grosor / 2, grosor=grosor, tramos=_tramos(len(X), h, None, True), sub=2, lados=20,
                     mosaico=e.mosaico, cabos=e.cabos, surco=e.surco)
    ruta = carpeta / f"{nombre}.npz"
    guardar_trenza(m, ruta)
    return {"nombre": nombre, "malla": str(ruta), "estilo": estilo}


def _poner_piso(nombre: str, datos: dict, carpeta: Path) -> None:
    """Los dos cordeles del piso del puente (`amarre_de_piso`), de cabuya. No son un nudo de las fichas: van con el
    lugar, como las cuerdas de utilería."""
    piso = palitos_del_piso()
    for k, s in enumerate((-1, 1)):
        datos["cuerdas"].append(_cordel(f"{nombre}-{k + 1}", amarre_de_piso(s, piso), carpeta, PISO_CORDEL[0],
                                        PISO_ESTILO))


# --- La eslinga de barril en el balde
ESLINGA_ALTO = (6.0, 18.85, 1.0)   # d: en la ficha, la altura sobre la mesa desde la que la eslinga va a su medida
                                   # en el balde, y lo que sube ahí: el anillo queda cerca de la boca, debajo de las
                                   # orejas del asa; lo de más abajo se estira hasta el fondo del balde. Y lo que tarda
                                   # en pasar de una cosa a la otra, a cada lado
NUDO_GUIA = (28.0, 7.5)       # d: del medio de la boca del balde al centro del as de guía, hacia arriba; y la
                              # esfera del as de guía: lo de afuera de ella es su gaza, las dos piernas de la eslinga
ARROYO_ESTILO = "real"        # la cuerda de la eslinga
ARROYO_LLEGA = (-22.0, -88.0) # d: dónde llega al piso del puente la cuerda que baja del palo, junto a quien tira
ARROYO_PISO = (70.0, 6.0)     # d: lo que queda de la cuerda en el piso del puente, y lo que serpentea ahí
ESLINGA_PIERNAS = (104.0, 284.0)  # grados, en el barril de la ficha (0 hacia quien ata, 90 a la derecha): por dónde
                                  # suben las dos puntas de la eslinga, desde el anillo


@functools.lru_cache(maxsize=None)
def _meridianos() -> tuple:
    """El meridiano del eje de una cuerda que toca por fuera el barril de la ficha de la eslinga de barril y el del
    balde, del centro de la base hacia arriba: el largo acumulado, la distancia al eje y la altura sobre la tierra (los
    dos se apoyan sobre la cuerda que les pasa por debajo). Del barril, también dónde se acaba lo de abajo de la base,
    dónde empieza el costado y dónde se acaba. `Barril._contorno` sirve para los dos: solo usa el perfil."""
    from types import SimpleNamespace
    from .anfitrion import COSTADO, MESA, Barril
    from .spec import cargar
    b = Barril(cargar("eslinga-de-barril").anfitrion)
    lado = b.m[b.mzona == COSTADO]
    m, r, z, _ = Barril._contorno(SimpleNamespace(_perfil=np.array([(0.0, 0.0), *BALDE[1:6]])), 0.5)
    return ((b.m, b.mr, b.mz), (float(b.m[b.mzona == MESA].max()), float(lado.min()), float(lado.max())),
            (m, r, z + BALDE_SOBRE))


def _en_el_meridiano(m, M) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Los puntos (distancia al eje, altura) del meridiano M en m, su tangente (hacia arriba) y su normal (hacia
    afuera)."""
    mm, r, z = M
    P = np.column_stack([np.interp(m, mm, r), np.interp(m, mm, z)])
    t = np.column_stack([np.interp(m, mm, np.gradient(r, mm)), np.interp(m, mm, np.gradient(z, mm))])
    t /= np.linalg.norm(t, axis=1)[:, None]
    return P, t, np.column_stack([t[:, 1], -t[:, 0]])


def alto_en_el_balde(z) -> np.ndarray:
    """La altura en el costado del balde de lo que en el barril de la ficha está a la altura z (las dos sobre la tierra):
    lo de arriba de ESLINGA_ALTO[0] sube ESLINGA_ALTO[1], a su medida, y lo de abajo se estira hasta el pie del costado.
    Lo que se estira pasa de una cosa a la otra poco a poco, en ESLINGA_ALTO[2] a cada lado: una cuerda que cruza esa
    altura de través no se quiebra ahí."""
    (bm, _, bz), (_, l0, _), _ = _meridianos()
    z0 = float(np.interp(l0, bm, bz))
    z1, sube, w = ESLINGA_ALTO
    z = np.asarray(z, float)
    # Lo que se estira cada d, de (z1 + sube − z0)/(z1 − z0) a 1 con un paso suave; esto es su integral.
    x = np.clip(z - (z1 - w), 0.0, 2 * w)
    u = x / (2 * w)
    return z + sube / (z1 - z0) * (np.minimum(z, z1 - w) - z0 + x - 2 * w * (u ** 3 - u ** 4 / 2))


def eslinga_en_el_balde(X, centro, giro: float) -> np.ndarray:
    """La copia de la eslinga de barril (X, en el barril de la ficha) en el balde parado en `centro` (en planta), girada
    `giro` grados alrededor de su eje: lo de debajo de la base, debajo del fondo del balde; el costado, a la altura que
    da `alto_en_el_balde`; cada punto, a lo que estaba de la cubeta y en su mismo ángulo. Lo de la tapa se quita: desde
    ahí las dos puntas suben (`pierna`). Da la cuerda que queda, que empieza y termina en el costado."""
    from scipy.spatial import cKDTree
    B, (m_mesa, l0, l1), K = _meridianos()
    X = np.asarray(X, float)
    rho = np.hypot(X[:, 0], X[:, 1])
    _, i = cKDTree(np.column_stack(B[1:])).query(np.column_stack([rho, X[:, 2]]))
    C, T, N = _en_el_meridiano(B[0][i], B)
    d = np.column_stack([rho, X[:, 2]]) - C
    m = B[0][i] + (d * T).sum(1)
    sobre = (d * N).sum(1)
    adentro = np.flatnonzero(m <= l1 + 0.05)
    i0 = adentro[0]
    i1 = adentro[-1]
    m, sobre = m[i0:i1 + 1], sobre[i0:i1 + 1]
    # En el costado cuentan la altura del punto y lo que está afuera del barril a esa altura, de lado: lo más cerca en
    # el meridiano salta en el escalón de la banda, que el balde no tiene, y la cuerda se quebraba ahí. El radio del
    # barril, con las esquinas de la banda suavizadas media cuerda: la cuerda no las sigue.
    from scipy.ndimage import gaussian_filter1d
    costado = m >= l0
    en_b = (B[0] >= l0) & (B[0] <= l1)
    zs = np.arange(B[2][en_b][0], B[2][en_b][-1], 0.05)
    rs = gaussian_filter1d(np.interp(zs, B[2][en_b], B[1][en_b]), 0.5 / 0.05, mode="nearest")
    zx = X[i0:i1 + 1, 2]
    sobre = np.where(costado, rho[i0:i1 + 1] - np.interp(zx, zs, rs), sobre)
    # El meridiano del balde: lo de abajo, a lo largo; el borde, a lo largo; el costado, por la altura.
    km, kr, kz = K
    k_mesa = float(BALDE[1][0])
    z_l0 = float(np.interp(l0, B[0], B[2]))
    lado = kz >= z_l0
    k_l0 = float(km[lado][0])
    zk = alto_en_el_balde(np.where(costado, np.maximum(zx, z_l0), np.interp(np.clip(m, l0, None), B[0], B[2])))
    mk = np.where(m <= m_mesa, m * k_mesa / m_mesa,
                  np.where(m < l0, k_mesa + (m - m_mesa) / (l0 - m_mesa) * (k_l0 - k_mesa),
                           np.interp(zk, kz[lado], km[lado])))
    P, _, Nk = _en_el_meridiano(mk, K)
    P = P + sobre[:, None] * Nk
    u = X[i0:i1 + 1, :2] / np.maximum(rho[i0:i1 + 1], 1e-9)[:, None]
    g = math.radians(giro)
    u = u @ np.array([[math.cos(g), math.sin(g)], [-math.sin(g), math.cos(g)]])
    Y = np.column_stack([centro[0] + P[:, 0] * u[:, 0], centro[1] + P[:, 0] * u[:, 1], P[:, 1]])
    # El balde no tiene el escalón de la banda del barril: donde una vuelta pasa por encima de otra junto a él, se
    # juntan un poco. Se apartan.
    return despegar(Y, centro)


def despegar(P, centro, minimo: float = 0.97, salto: int = 30, vueltas: int = 60) -> np.ndarray:
    """La cuerda P con los tramos que no son vecinos (a más de `salto` puntos) apartados hasta `minimo`: cada uno la
    mitad de lo que falta, por la recta que los une, con lo de alrededor, y sin entrar en el balde parado en `centro`.
    Donde una pasa por encima de otra, sigue por encima."""
    from scipy.ndimage import gaussian_filter1d
    from scipy.spatial import cKDTree
    P = fuera_del_balde(np.asarray(P, float), centro, 0.5)
    for _ in range(vueltas):
        pares = cKDTree(P).query_pairs(minimo, output_type="ndarray")
        pares = pares[np.abs(pares[:, 0] - pares[:, 1]) > salto] if len(pares) else pares
        if not len(pares):
            break
        d = P[pares[:, 1]] - P[pares[:, 0]]
        n = np.linalg.norm(d, axis=1)
        mueve = d / np.maximum(n, 1e-9)[:, None] * ((minimo - n) / 2 + 0.01)[:, None]
        D, cuantos = np.zeros_like(P), np.zeros(len(P))
        np.add.at(D, pares[:, 0], -mueve)
        np.add.at(D, pares[:, 1], mueve)
        np.add.at(cuantos, pares.ravel(), 1.0)
        D /= np.maximum(cuantos, 1.0)[:, None]
        S = gaussian_filter1d(D, 2.0, axis=0, mode="nearest")
        P += S * (np.linalg.norm(D, axis=1).max() / max(np.linalg.norm(S, axis=1).max(), 1e-9))
        P = fuera_del_balde(P, centro, 0.5)
    return P


def _dentro(q, poli) -> np.ndarray:
    """Si cada punto q (n, 2) cae dentro del polígono cerrado `poli`."""
    x, y = q[:, 0], q[:, 1]
    adentro = np.zeros(len(q), bool)
    for (ax, ay), (bx, by) in zip(poli, np.roll(poli, -1, axis=0)):
        cruza = (ay > y) != (by > y)
        xc = ax + (y - ay) * (bx - ax) / np.where(by != ay, by - ay, 1e-12)
        adentro ^= cruza & (x < xc)
    return adentro


def fuera_del_balde(P, centro, r: float = 0.55) -> np.ndarray:
    """Los puntos P sacados de la pared del balde (su perfil, BALDE, girado alrededor del eje en `centro`) hasta quedar
    a r de ella: así una cuerda que pasa por la boca no la atraviesa."""
    P = np.asarray(P, float).copy()
    poli = np.array(BALDE, float) + [0.0, BALDE_SOBRE]
    v = P[:, :2] - np.asarray(centro, float)[:2]
    rho = np.linalg.norm(v, axis=1)
    u = v / np.maximum(rho, 1e-9)[:, None]
    q = np.column_stack([rho, P[:, 2]])
    mejor, cerca = np.full(len(q), np.inf), np.zeros_like(q)
    for a, b in zip(poli, np.roll(poli, -1, axis=0)):
        e = b - a
        t = np.clip((q - a) @ e / (e @ e), 0.0, 1.0)
        c = a + t[:, None] * e
        dd = np.linalg.norm(q - c, axis=1)
        k = dd < mejor
        mejor[k], cerca[k] = dd[k], c[k]
    dentro = _dentro(q, poli)
    k = dentro | (mejor < r)
    hacia = q - cerca
    hacia[dentro] *= -1
    hacia /= np.maximum(np.linalg.norm(hacia, axis=1), 1e-9)[:, None]
    q[k] = cerca[k] + r * hacia[k]
    P[k, :2] = np.asarray(centro, float)[:2] + q[k, :1] * u[k]
    P[k, 2] = q[k, 1]
    return P


def pierna(E, tE, Q, tQ, centro, vueltas: int = 200) -> np.ndarray:
    """Una pierna de la eslinga: de E, donde sale del costado del balde hacia arriba (tE), por encima del labio de la
    boca, a Q, donde entra en la esfera del as de guía (tQ: hacia adentro). Tirante y afuera de la pared del balde."""
    E, Q = np.asarray(E, float), np.asarray(Q, float)
    e = U._unitario(E[:2] - np.asarray(centro, float)[:2])
    c = np.array([centro[0], centro[1], 0.0])
    labio = BALDE[5]                                   # lo de más afuera de la boca
    W = [E, E + 2.0 * np.asarray(tE, float),
         c + [*(e * (labio[0] + 0.8)), BALDE_SOBRE + labio[1]],
         c + [*(e * (labio[0] - 0.6)), BALDE_SOBRE + labio[1] + 1.4],
         Q - 3.0 * np.asarray(tQ, float), Q]
    P = U.remuestrear(np.vstack([_linea(a, b, 20)[:-1] for a, b in zip(W, W[1:])] + [W[-1:]]), 0.2)
    fijos = 6
    for _ in range(vueltas):
        P[fijos:-fijos] += 0.5 * (0.5 * (P[fijos - 1:-fijos - 1] + P[fijos + 1:-fijos + 1]) - P[fijos:-fijos])
        P[fijos:-fijos] = fuera_del_balde(P[fijos:-fijos], centro)
    return P


def sobre_el_piso(x, y, piso: list[dict], r: float = 0.5) -> np.ndarray:
    """La altura del eje de una cuerda de radio r acostada sobre el piso del puente a lo largo de los puntos (x, y), uno
    detrás de otro: sobre los palitos que toca, y sobre el hueco entre dos, de uno al otro, apenas hundida."""
    from scipy.ndimage import gaussian_filter1d
    x, y = np.asarray(x, float), np.asarray(y, float)
    z = np.full(len(x), -np.inf)
    for p in piso:
        dy = y - p["y"]
        k = (np.abs(dy) < p["r"] + r) & (x > p["x"][0]) & (x < p["x"][1])
        z[k] = np.maximum(z[k], p["z"] + np.sqrt((p["r"] + r) ** 2 - dy[k] ** 2))
    apoya = np.isfinite(z)
    if not apoya.any():
        return np.full(len(x), 2 * DURMIENTE[0] + 2 * LARGUERO[0] + 2 * PISO[0][1] + r)
    i = np.arange(len(x))
    z[~apoya] = np.interp(i[~apoya], i[apoya], z[apoya])
    toca = z.copy()
    for _ in range(12):                                # una cuerda no se dobla en una esquina: se apoya en lo alto
        z = np.maximum(gaussian_filter1d(z, 2.0, mode="nearest"), toca)
    return z


def por_el_palo(p0, t0, palo: dict, piso: list[dict]) -> np.ndarray:
    """La cuerda floja que sale del as de guía en p0 (t0: hacia afuera), sube derecho al palo (`palo_del_balde`), le pasa
    por encima entre las dos ramitas, baja al piso del puente (ARROYO_LLEGA) y queda acostada en él, serpenteando."""
    a, b = np.asarray(palo["a"], float), np.asarray(palo["b"], float)
    c = a + (BALDE_ARROYO[0] - a[0]) / (b[0] - a[0]) * (b - a)
    rho = palo["r"] + 0.55
    X_ = np.array([1.0, 0.0, 0.0])
    largo, serpentea = ARROYO_PISO
    s = np.linspace(0.0, largo, int(largo / 0.25))
    xs = ARROYO_LLEGA[0] - serpentea * np.sin(math.pi * s / largo) ** 2 * np.sin(2 * math.pi * s / largo + 0.4)
    ys = ARROYO_LLEGA[1] + s
    acostada = np.column_stack([xs, ys, sobre_el_piso(xs, ys, piso)])
    A = min((tangente_al_circulo(p0, c, rho, X_, k) for k in (-1, 1)), key=lambda q: q[1])
    B = max((tangente_al_circulo(acostada[0], c, rho, X_, k) for k in (-1, 1)), key=lambda q: q[2])
    arco = max((_arco_en(c, rho, X_, A, B, 40, k) for k in (-1, 1)), key=lambda q: q[:, 2].max())
    baja = _tramo(B, _hacia(arco, -2, -1), acostada[0], [0.0, 1.0, 0.0], mano=15.0)
    # Al llegar no entra en los palitos que tiene debajo.
    k = int(np.argmax(baja[:, 0] > piso[0]["x"][0]))
    abajo = _unir(baja[k:], acostada)
    abajo[:, 2] = np.maximum(abajo[:, 2], sobre_el_piso(abajo[:, 0], abajo[:, 1], piso))
    return _unir(_tramo(p0, t0, A, _hacia(arco, 0, 1)), arco, baja[:k], abajo)


def _poner_eslinga(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """La eslinga de barril en el balde lleno de la orilla (`eslinga_en_el_balde`), con sus dos puntas unidas encima con
    un as de guía, como dice el paso 4 de su ficha: la gaza del as de guía son las dos piernas que suben del balde
    (`pierna`). Del as de guía sale la cuerda floja al palo atravesado en el puente; pasa por encima y queda acostada
    en el piso (`por_el_palo`). Una sola cuerda: el firme, el as de guía, una pierna, la eslinga, la otra
    pierna y el chicote."""
    X, h = U.apretado(slug, aviso=aviso)
    G, hg = U.apretado("as-de-guia", aviso=aviso)
    G = _firme_primero(G)
    centro = np.asarray(p["balde"], float)
    boca = np.array([*centro, BALDE_SOBRE + BALDE[5][1]])
    dF, eL = Z, np.array([0.0, 1.0, 0.0])
    K = boca + NUDO_GUIA[0] * dF
    # El as de guía: su firme hacia el palo, su gaza hacia el balde y lo ancho de la gaza a lo largo de eL.
    cg = nucleo(G)
    partes = partes_de(G, cg, NUDO_GUIA[1])
    g0, g1 = next((a, b) for a, b, t in partes if t == "gaza")
    uf = U._unitario(G[0] - cg)
    w = G[g0] - G[g1]
    w = U._unitario(w - (w @ uf) * uf)
    R = giro_que_lleva(np.array([uf, w, np.cross(uf, w)]), np.array([dF, eL, np.cross(dF, eL)]))
    Yg = G @ R.T + (K - R @ cg)
    # La eslinga: sus piernas salen del costado a los dos lados de eL.
    giro = math.degrees(math.atan2(eL[1], eL[0])) - (ESLINGA_PIERNAS[0] - 90.0)
    E = eslinga_en_el_balde(X, centro, giro)
    if np.linalg.norm(E[0] - Yg[g0]) > np.linalg.norm(E[-1] - Yg[g0]):
        E = E[::-1]
    p1 = pierna(E[0], _hacia(E, 3, 0), Yg[g0], _hacia(Yg, g0, g0 - 3), centro)[::-1]
    p2 = pierna(E[-1], _hacia(E, -4, -1), Yg[g1], _hacia(Yg, g1, g1 + 3), centro)
    tramos = []
    for i0, i1, tipo in partes:
        if tipo == "nudo":
            tramos.append(Yg[i0:i1 + 1])
        elif tipo == "gaza":
            tramos.append(_unir(p1, E, p2))
        elif i0 == 0:
            tramos.append(por_el_palo(Yg[i1 + 1], _hacia(Yg, i1 + 3, i1 + 1), l.objeto("palo-balde").datos,
                                      p["piso"])[::-1][:-1])
        else:
            tramos.append(_corta(Yg[i0 - 1], _hacia(Yg, i0 - 3, i0 - 1))[1:])
    P = _unir(*tramos)
    datos["cuerdas"].append(_malla(nombre, P, carpeta, 1.0, ARROYO_ESTILO, min(h, hg)))
    l.focos[slug] = K.tolist()



def piedras_del_arroyo(semilla: int = 431) -> list[tuple]:
    """Las piedras sueltas del arroyo (PIEDRAS_ARROYO): cuál, x, y, z, escala y giro. Cada una lejos de las demás, del
    balde y de los durmientes; las del pasto, solo del lado de atrás o lejos del balde, donde no tapan las tomas de cerca.
    Su z, lo hondo del cauce en su centro menos lo que se hunde (su escala da su tamaño: 2,5 m a escala 1)."""
    rng = np.random.default_rng((semilla, 61))
    cuales = [f"rock_moss_set_01_rock0{k}" for k in range(1, 7)]
    out, puestas = [], []
    bx, by = BALDE_ARROYO
    for n, (v0, v1), (e0, e1), hunde in PIEDRAS_ARROYO:
        puestas_grupo = 0
        for _ in range(400):
            if puestas_grupo == n:
                break
            x = float(rng.uniform(-PIEDRAS_LEJOS[0], PIEDRAS_LEJOS[0]))
            lado = 1 if rng.uniform() < 0.5 else -1
            v = float(rng.uniform(v0, v1))
            e = float(e0 + (e1 - e0) * rng.uniform() ** 2)
            g = float(rng.uniform(0.0, 360.0))
            y = float(medio_del_cauce(x)[0] + lado * v * ancho_del_cauce(x, lado))
            r = 125.0 * e
            if math.hypot(x - bx, y - by) < PIEDRAS_LEJOS[1] + r:
                continue
            if abs(x) < LARGUERO[0] + LARGUERO[2] + DURMIENTE[1] / 2 and abs(y) > DURMIENTE[2] - 35.0:
                continue
            if v0 >= 1.0 and lado < 0 and x < 60.0:
                continue
            if any(math.hypot(x - q[0], y - q[1]) < r + q[2] + 4.0 for q in puestas):
                continue
            z = float(hondo_del_cauce(x, y)) - hunde * r
            out.append((cuales[int(rng.integers(len(cuales)))], x, y, z, e, g))
            puestas.append((x, y, r))
            puestas_grupo += 1
    return out


PIEDRAS_FONDO = (5, (-215.0, -85.0), (0.44, 0.62), (0.035, 0.07), 0.4)
# Unas piedras sueltas más en la orilla del fondo, frente a las tomas del agua y de las sardinas (`piedras_del_fondo`):
# cuántas, entre qué x, dónde a lo ancho (por uno de la mitad de la orilla: el agua llega a unos 0,46, así que unas
# quedan en el borde), su escala (más chicas que grandes) y cuánto de su alto se hunde. Van aparte de
# `piedras_del_arroyo`, de las que se apartan las sardinas y las plantas: así ellas no cambian.


def piedras_del_fondo(semilla: int = 431) -> list[tuple]:
    """Las piedras sueltas de la orilla del fondo (PIEDRAS_FONDO), como las de `piedras_del_arroyo`: cuál, x, y, z, escala
    y giro. Lejos de las demás piedras, de las plantas y del cardumen."""
    rng = np.random.default_rng((semilla, 97))
    cuantas, (x0, x1), (v0, v1), (e0, e1), hunde = PIEDRAS_FONDO
    cuales = [f"rock_moss_set_01_rock0{k}" for k in range(1, 7)]
    otras = [(x, y, 125.0 * e) for _, x, y, _, e, _ in piedras_del_arroyo()]
    radio = {c: r for c, *_, r in PLANTAS_ORILLA}
    plantas = [(x, y, radio[c] * e) for c, x, y, _, _, e, _ in plantas_del_arroyo()]
    peces = [(x, y, largo) for x, y, _, _, largo, *_ in peces_del_arroyo()]
    out = []
    for _ in range(400):
        if len(out) == cuantas:
            break
        x, v = float(rng.uniform(x0, x1)), float(rng.uniform(v0, v1))
        e = float(e0 + (e1 - e0) * rng.uniform() ** 2)
        g = float(rng.uniform(0.0, 360.0))
        y = float(medio_del_cauce(x)[0] + v * ancho_del_cauce(x, 1))
        r = 125.0 * e
        if any(math.hypot(x - q[0], y - q[1]) < r + q[2] + 4.0 for q in otras):
            continue
        if any(math.hypot(x - q[0], y - q[1]) < r + 0.5 * q[2] for q in plantas):
            continue
        if any(math.hypot(x - q[0], y - q[1]) < r + q[2] for q in peces):
            continue
        out.append((cuales[int(rng.integers(len(cuales)))], x, y, float(hondo_del_cauce(x, y)) - hunde * r, e, g))
        otras.append((x, y, r))
    return out


PLANTAS_ORILLA = (("fern_02", 26, (0.55, 1.08), (0.5, 0.9), 50.0),
                  ("calathea_orbifolia_01", 14, (0.5, 0.74), (0.8, 1.2), 32.0),
                  ("anthurium_botany_01", 12, (0.58, 0.92), (0.65, 1.0), 45.0))
# Las plantas de la orilla (`plantas_del_arroyo`): cuál, cuántas, dónde a lo ancho del cauce (por uno de la mitad de
# su orilla: el agua llega a unos 0,46 y el pasto empieza en 0,86), su escala y su radio a escala 1 (d). Los helechos,
# en la tierra y sobre el borde del pasto; las calateas, junto al agua; los anturios, entre las piedras de la orilla.
PLANTAS_MATAS = (14, 30.0)        # crecen en matas: cuántas, y lo que se aparta cada planta del medio de su mata (d)
PLANTAS_LEJOS = (130.0, 90.0, 440.0)   # d: ninguna a menos de tanto en x del puente ni del balde, ni más allá de
                                       # esta x
PLANTAS_VISTA = (-260.0, 130.0)   # d: en la orilla de adelante, entre estas x, ninguna: ahí miran las tomas del agua,
                                  # del puente y del balde


def plantas_del_arroyo(semilla: int = 431) -> list[tuple]:
    """Las plantas de las orillas del arroyo (PLANTAS_ORILLA): cuál, x, y, z, giro (grados), escala y qué variante del
    modelo. En matas (PLANTAS_MATAS), en las dos orillas, lejos del puente y del balde y fuera de lo que miran las tomas
    de cerca (PLANTAS_LEJOS, PLANTAS_VISTA); no nacen en una piedra ni encima de otra planta. Su z, la tierra en su pie,
    un poco hundida."""
    rng = np.random.default_rng((semilla, 83))
    lejos_x, lejos_balde, hasta = PLANTAS_LEJOS
    bx, by = BALDE_ARROYO

    def se_puede(x, lado):
        return (lejos_x <= abs(x) <= hasta
                and not (lado < 0 and PLANTAS_VISTA[0] <= x <= PLANTAS_VISTA[1]))

    matas = []
    while len(matas) < PLANTAS_MATAS[0]:
        x, lado = float(rng.uniform(-hasta, hasta)), (1 if rng.uniform() < 0.5 else -1)
        if se_puede(x, lado) and all(abs(x - m[0]) > 45.0 or lado != m[1] for m in matas):
            matas.append((x, lado))
    piedras = [(x, y, 125.0 * e) for _, x, y, _, e, _ in piedras_del_arroyo()]
    out, puestas = [], []
    for cual, n, (v0, v1), (e0, e1), radio in PLANTAS_ORILLA:
        puestas_cual = 0
        for _ in range(3000):
            if puestas_cual == n:
                break
            xm, lado = matas[int(rng.integers(len(matas)))]
            x = float(xm + rng.normal(0.0, PLANTAS_MATAS[1]))
            v = float(rng.uniform(v0, v1))
            e = float(rng.uniform(e0, e1))
            y = float(medio_del_cauce(x)[0] + lado * v * ancho_del_cauce(x, lado))
            r = radio * e
            if not se_puede(x, lado) or math.hypot(x - bx, y - by) < lejos_balde + r:
                continue
            if any(math.hypot(x - q[0], y - q[1]) < q[2] + 4.0 for q in piedras):
                continue
            if any(math.hypot(x - q[0], y - q[1]) < 0.45 * (r + q[2]) for q in puestas):
                continue
            out.append((cual, x, y, float(hondo_del_cauce(x, y)) - 1.0, float(rng.uniform(0.0, 360.0)), e,
                        int(rng.integers(0, 6))))
            puestas.append((x, y, r))
            puestas_cual += 1
    return out


def arroyo() -> Lugar:
    """El arroyo: el cauce de 1,5 m de ancho y 40 cm de hondo, que serpentea por el lugar, con su lecho de piedritas,
    piedras sueltas y el agua que corre; sobre él, el puente de dos palos de 10 cm, apoyados en un durmiente en cada
    orilla, con el piso de palitos atado con cabuya y una baranda a cada lado, con el pasamanos atado con un amarre
    cuadrado a cada palo. En la orilla de adelante, a la izquierda del puente, el balde lleno con la eslinga de barril,
    unida arriba con un as de guía, y la cuerda floja que sube a un palo atravesado sobre los dos pasamanos, le pasa por
    encima y queda en el piso del puente. En las
    orillas, helechos, calateas y anturios; en el agua, cerca de la superficie, un cardumen de sardinas."""
    l = Lugar("arroyo", "El arroyo", [], [], focos={}, hierba=[], referencia={}, tomas=[])
    # Desde adelante a la derecha, un poco alto: el arroyo, el puente y el balde.
    l.referencia = {"pos": (330.0, -560.0, 200.0), "mira": (10.0, -20.0, 20.0)}
    objetos, juntas, piso = puente()
    del_balde, sus_juntas = palo_del_balde()
    objetos, juntas = objetos + del_balde, juntas + sus_juntas
    objetos.append(Objeto("agua", "agua-arroyo", {"z": AGUA_Z, "corre": AGUA_CORRE}))
    centro = np.array(BALDE_ARROYO, float)
    balde_, asa_ = balde("balde", (*centro, BALDE_SOBRE), 180.0, caida=BALDE_ASA)
    balde_.datos["agua"] = BALDE_LLENO
    objetos += [balde_, asa_]
    for k, (cual, x, y, z, escala, g) in enumerate(piedras_del_arroyo()):
        objetos.append(Objeto(f"piedra-{k + 1}", "piedra", {"cual": cual, "escala": escala, "giro": g, "en": [x, y, z]}))
    for k, (cual, x, y, z, escala, g) in enumerate(piedras_del_fondo()):
        objetos.append(Objeto(f"piedra-fondo-{k + 1}", "piedra", {"cual": cual, "escala": escala, "giro": g,
                                                                   "en": [x, y, z]}))
    objetos.append(Objeto("plantas", "plantas-orilla", {"plantas": [list(q) for q in plantas_del_arroyo()]}))
    objetos.append(Objeto("peces", "peces", {}))
    l.objetos = objetos
    l.copias = [("amarres", "amarre-cuadrado", "real", [M.tolist() for M in juntas])]
    l.nudos = [("eslinga", "eslinga-de-barril", {"como": "balde-del-arroyo", "balde": centro.tolist(), "piso": piso})]
    l.hierba = [(-230.0, -150.0), (240.0, -120.0), (-200.0, 160.0), (260.0, 140.0), (-60.0, 240.0), (170.0, -250.0)]
    junta = np.array([l.objeto("pasamanos-1").datos["a"][0] - 5.0, -PISO[3] - BARANDA[3], BARANDA[0]])
    ring = np.array([*centro, BALDE_SOBRE + ESLINGA_ALTO[1] + 8.0])
    gancho = ring + [0.0, -(_radio_balde(ESLINGA_ALTO[1] + 8.0) + 0.5), 0.0]   # el enganche de adelante
    l.focos = {"eslinga-de-barril": ring.tolist()}
    l.tomas = [
        Toma("lugares-arroyo", "El arroyo, de lejos",
             "El arroyo de 1,5 m de ancho, con el agua que corre entre las piedras, y el puente de dos palos con su "
             "piso atado y su baranda; en la orilla, a la izquierda, el balde lleno con la cuerda que sube al puente.",
             camara=dict(l.referencia), fov=42.0),
        Toma("lugares-arroyo-balde", "El balde en la orilla",
             "El balde lleno de agua, con la copia de la eslinga de barril de la ficha: la cuerda pasa por debajo del "
             "centro del fondo y el anillo abraza el costado cerca de la boca. Las dos puntas suben y se unen arriba con "
             "un as de guía, y de ahí la cuerda floja sube al puente.",
             cerca={"mira": tuple(ring + [0.0, 0.0, 4.0]), "dist": 150.0, "elev": 12.0, "giro": 55.0}, fov=36.0),
        Toma("lugares-arroyo-eslinga", "La eslinga, de cerca",
             "El anillo de la eslinga en el costado del balde: a cada lado, el extremo que sube queda enganchado con "
             "el anillo.",
             cerca={"mira": tuple(gancho), "dist": 62.0, "elev": 8.0, "giro": 85.0}, fov=36.0),
        Toma("lugares-arroyo-puente", "El piso del puente",
             "Los palitos del piso, de través sobre los dos palos, atados a cada uno con un cordel de cabuya que pasa "
             "por encima de cada palito y rodea el palo entre uno y otro; los palos se apoyan en un tronco en cada "
             "orilla.",
             camara={"pos": (-150.0, -280.0, 85.0), "mira": (-35.0, -95.0, 28.0)}, fov=34.0),
        Toma("lugares-arroyo-baranda", "La baranda",
             "El pasamanos de la baranda, atado al palo de la orilla con la copia del amarre cuadrado apretado de la "
             "ficha.",
             camara={"pos": tuple(junta + [-70.0, -55.0, 12.0]), "mira": tuple(junta)}, fov=32.0),
        # Desde la orilla, un poco desde arriba: más bajo, la orilla de adelante tapaba el cardumen.
        Toma("lugares-arroyo-agua", "El agua",
             "El agua del arroyo, que corre sobre el lecho de piedritas y entre las piedras, y el cardumen de sardinas "
             "cerca de la superficie, contra la corriente.",
             camara={"pos": (-160.0, -95.0, 90.0), "mira": (-118.0, 22.0, -34.0)}, fov=32.0),
        # Desde la orilla de adelante, como quien se agacha a mirarlas: el cardumen llena el cuadro.
        Toma("lugares-arroyo-peces", "Las sardinas",
             "El cardumen de sardinas de 6 a 8 cm, con el lomo oscuro y los costados de plata, que nada contra la "
             "corriente cerca de la superficie; unas van de lado y brillan.",
             camara={"pos": (-137.0, -30.0, 46.0), "mira": (-118.0, 22.0, -33.0)}, fov=30.0),
        # Con el sol detrás (el sol está bajo, hacia −x).
        Toma("lugares-arroyo-plantas", "Las plantas de la orilla",
             "Los helechos, las calateas y los anturios de la orilla de adelante, a la derecha del puente, entre la "
             "tierra con musgo y el pasto, sobre el agua.",
             camara={"pos": (75.0, -175.0, 62.0), "mira": (190.0, -100.0, 6.0)}, fov=36.0),
    ]
    return l


def miran(l: Lugar) -> list:
    """Desde dónde miran las tomas de un lugar, como `escenas.MIRAN`: x, y, z, hacia dónde (grados) y la mitad del ancho
    (grados; la imagen es de 16:9)."""
    out = []
    for t in l.tomas:
        c = U.camara_de(l, t)
        p, m = np.asarray(c["pos"], float), np.asarray(c["mira"], float)
        medio = math.degrees(math.atan(math.tan(math.radians(c["fov"]) / 2) * 16 / 9))
        out.append([float(p[0]), float(p[1]), float(p[2]), math.degrees(math.atan2(m[1] - p[1], m[0] - p[0])), medio])
    return out


def escenas_de(l: Lugar) -> dict:
    """Lo que un lugar nuevo necesita en nudos/escenas.py y nudos/pasto.py para su tierra: las cámaras, el suelo fino,
    los arbustos y lo que tapa la tienda. Va en el lote y render/blender/lugares.py lo pone en esas tablas: así esos
    archivos, que están en la huella de los pilotos, no cambian. En la leña, también los troncos y el atado (`PALOS`),
    donde el suelo queda en 0 y no crece el pasto."""
    if l.clave == "tienda":
        x, y = TIENDA_L / 2, TIENDA_A / 2
        finos, tapado, palos = FINOS_TIENDA, [[[-x, -y], [x, -y], [x, y], [-x, y]]], None
    elif l.clave == "lena":
        (cx, cy), (L_, A, _) = PILA_CENTRO, PILA
        x0, x1, y0, y1 = cx - L_ / 2 - LONA_CAE, cx + L_ / 2 + LONA_CAE, cy - A / 2 - LONA_CAE, cy + A / 2 + LONA_CAE
        finos, tapado = FINOS_LENA, [[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]]
        palos = [[o.datos["a"][:2], o.datos["b"][:2], float(np.max(o.datos["r"]))]
                 for o in l.objetos if o.tipo in ("tronco", "atado")]
    elif l.clave == "asta":
        finos, tapado, palos = FINOS_ASTA, [], None
    elif l.clave == "arboles":
        finos, tapado, palos = FINOS_ARBOLES, [], None
    elif l.clave == "almacen":
        finos, tapado, palos = FINOS_ALMACEN, [], None
    elif l.clave == "arroyo":
        # El cauce, en tramos; lo de debajo del puente, de un durmiente al otro; y el balde, que se apoya en la cuerda.
        finos, tapado = FINOS_ARROYO, tapado_del_cauce()
        x = LARGUERO[2] + LARGUERO[0] + 6.0
        y = DURMIENTE[2]
        tapado.append([[-x, -y], [x, -y], [x, y], [-x, y]])
        b = l.objeto("balde").datos
        q = np.linspace(0.0, 2 * math.pi, 12, endpoint=False)
        r = max(p_[0] for p_ in BALDE) + 1.0
        tapado.append([[b["en"][0] + r * math.cos(a), b["en"][1] + r * math.sin(a)] for a in q])
        palos = [[o.datos["a"][:2], o.datos["b"][:2], float(np.max(o.datos["r"]))]
                 for o in l.objetos if o.tipo == "tronco"]
    elif l.clave == "fogon":
        finos = FINOS_FOGON
        q = np.linspace(0.0, 2 * math.pi, 16, endpoint=False)
        tapado = [[[FOGON_TAPADO * math.cos(x), FOGON_TAPADO * math.sin(x)] for x in q]]
        for o in l.objetos:
            if o.tipo == "pila":
                (cx, cy), (L_, A, _) = o.datos["centro"], o.datos["medidas"]
                tapado.append([[cx - L_ / 2, cy - A / 2], [cx + L_ / 2, cy - A / 2], [cx + L_ / 2, cy + A / 2],
                               [cx - L_ / 2, cy + A / 2]])
        palos = [[o.datos["a"][:2], o.datos["b"][:2], float(np.max(o.datos["r"]))]
                 for o in l.objetos if o.tipo == "tronco"]
    else:
        return {}
    e = {"formas": {"MIRAN": miran(l), "FINOS": [list(finos[0]), list(finos[1]), finos[2]], "ARBUSTOS": []},
         "donde": {"TAPADO": tapado}}
    if palos:
        e["donde"]["PALOS"] = palos
    return e


LUGARES = {"comedor": comedor, "cocina": cocina, "tienda": tienda, "lena": lena, "asta": asta, "arboles": arboles,
           "fogon": fogon, "almacen": almacen, "arroyo": arroyo}

PONER.update({"repisa": _poner_repisa, "tensor-ajustable": _poner_vientos, "ballestrinque": _poner_perimetro,
              "presilla-de-alondra": _poner_presilla, "as-de-guia-espanol": _poner_espanol,
              "silla-de-bombero": _poner_silla, "vuelta-de-braza": _poner_braza, "fugitivo": _poner_fugitivo,
              "arnes-de-hombre": _poner_arnes, "amarre-redondo": _poner_copia, "driza": _poner_driza,
              "vientos-del-asta": _poner_vientos_asta, "argollas": _poner_argollas,
              "tendedero-largo": _poner_largo, "puno": _poner_puno, "tripode": _poner_tripode,
              "adujas": _poner_adujas, "balde-del-arroyo": _poner_eslinga})


def lugar(clave: str) -> Lugar:
    if clave not in LUGARES:
        raise U.UtileriaError(f"no hay un lugar de T19 «{clave}»: los que hay son {', '.join(LUGARES)}")
    return LUGARES[clave]()


def preparar(l: Lugar, carpeta: Path, aviso=print) -> dict:
    """El lugar quieto, como lo lee render/blender/lugares.py: lo de `utileria.preparar` y las copias de `Lugar.nudos`,
    con las cuerdas que salen de ellas. Todavía sin los cuadros de ninguna escena (T21e)."""
    datos = U.preparar(l, carpeta, aviso)
    for o in datos["objetos"]:
        if o["tipo"] == "tienda":
            _guardar_tienda(o, carpeta)
        elif o["tipo"] in ("pila", "lona-pila"):
            _guardar_lena(o, carpeta)
        elif o["tipo"] == "bandera":
            _guardar_asta(o, carpeta)
        elif o["tipo"] == "ropa":
            _guardar_arboles(o, carpeta)
        elif o["tipo"] == "fuego":
            _guardar_fuego(o, l, aviso)
        elif o["tipo"] == "toldo-quieto":
            _guardar_toldo(o, carpeta)
        elif o["tipo"] == "agua-arroyo":
            _guardar_arroyo(o, carpeta)
            datos["cauce"] = True
        elif o["tipo"] == "peces":
            _guardar_peces(o, carpeta)
    if l.clave == "arroyo":
        _poner_piso("piso", datos, carpeta)
    for nombre, slug, p in l.nudos:
        PONER[p.get("como", slug)](nombre, slug, p, l, datos, carpeta, aviso)
    if escenas_de(l):
        datos["escenas"] = escenas_de(l)
    return datos


# --------------------------------------------------------------------------
# La página de prueba
# --------------------------------------------------------------------------
def prueba(claves=CLAVES, destino: Path = DESTINO, rapido: bool = False, aviso=print) -> Path:
    """La página de prueba de los lugares de T19, en `destino`/prueba.pdf: sus tomas, como las de `utileria.prueba`,
    con EEVEE a 32 muestras y en 1920 × 1080 (con `rapido`, 8 muestras y 640 × 360)."""
    t0 = time.time()
    lugares = [lugar(c) for c in claves]
    datos = []
    for l in lugares:
        if any(o.tipo == "fuego" for o in l.objetos) and fuego_guardado(l) is None:
            aviso("el fuego no está calculado: se calcula el de prueba")
            hornear_fuego(FUEGO_RESOLUCION[0], aviso)
        d = preparar(l, destino / l.clave / "mallas", aviso)
        d["tomas"] = [{"nombre": t.nombre, "camara": U.camara_de(l, t)} for t in l.tomas]
        datos.append(d)
    aviso(f"mallas listas en {time.time() - t0:.0f} s")
    _dibujar(datos, destino, rapido, aviso)
    return pagina(lugares, destino, rapido)


def _dibujar(datos: list[dict], destino: Path, rapido: bool, aviso=print) -> None:
    """`utileria._dibujar` con render/blender/lugares.py en lugar de render/blender/utileria.py: así nudos/utileria.py,
    que está en la huella de los pilotos, no cambia."""
    antes = U.RENDER_UTILERIA
    U.RENDER_UTILERIA = RENDER_LUGARES
    try:
        U._dibujar(datos, destino, rapido, aviso)
    finally:
        U.RENDER_UTILERIA = antes


def pagina(lugares: list[Lugar], destino: Path, rapido: bool = False) -> Path:
    """La página de prueba: cada toma de cada lugar en su hoja, con su título y lo que muestra."""
    from PIL import Image

    from .aspecto import _pdf_horizontal
    hojas = ["<style>.toma img { display: block; width: 100%; max-height: 165mm; object-fit: contain; }"
             ".toma p { margin-top: 1mm; }</style>"]
    for l in lugares:
        primera = True
        for t in l.tomas:
            png = destino / f"{t.nombre}.png"
            if not png.exists():
                continue
            jpg = png.with_suffix(".jpg")
            Image.open(png).convert("RGB").save(jpg, quality=90)
            cabeza = (f"<h1>T19 · Los lugares: {html.escape(l.nombre.lower())}"
                      f"{' (prueba rápida)' if rapido else ''}</h1>") if primera else ""
            primera = False
            hojas.append(f"<div class='hoja'>{cabeza}<div class='toma'><img src='{jpg.name}'>"
                         f"<h2>{html.escape(t.titulo)}</h2><p>{html.escape(t.texto)}</p></div></div>")
    return _pdf_horizontal("\n".join(hojas), destino, "prueba")
