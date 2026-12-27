"""Los planos de «En la práctica» (Gabriel, 29 nov: más presencia en los 36 nudos).

La voz de «En la práctica» va por ideas (formato v1.16): para qué sirve el nudo en esa construcción,
qué hace en ella, por qué funciona, cómo se arma, cómo aguanta y el cierre. Cada idea es una locución
y lleva su plano: lo que se ve es lo que se dice. Hay dos velocidades:

- **atar y armar,** en cámara rápida (de 2 a 5 veces), porque el paso a paso ya lo enseñó;
- **la prueba** (la carga que entra, el viento, el peso), a velocidad real y de cerca, con unos segundos
  sin voz al final en los que se ve que el nudo no se corre.

Cómo está hecho:
- `PLANOS`: los planos de cada escena (`video.aplicacion.escena`), en orden. Cada `Plano` dice qué ideas
  empiezan en él, qué mueve el motor y a qué velocidad, por qué tomas pasa la cámara y lo que dura.
- `REEL`: los del reel vertical, sin «por-que» y con ella.
- `horario`: cuándo va cada plano, cada fase del motor y cada locución. La voz manda el tiempo: un plano
  no termina antes que su voz ni que su movimiento. Sin los cuadros del motor (`ap` None) los tiempos son
  los mismos y el montaje deja el hueco.
- `cuadros`: los cuadros de un plano, con su cámara.
- `tomas`: las cámaras de cada lugar. Están acá y no en nudos/utileria.py porque ese archivo entra en la
  huella de «En la práctica»: cambiar una toma allá vuelve a atar los pilotos (51 min el as de guía).

Los planos que piden cuadros que el motor todavía no tiene (`pide`) se arman igual, con lo que haya, y
van marcados como pendientes: el viento que tira de la cuerda (`tasks/t/viento.md`), las ollas una tras
otra y la repisa (`tasks/t/t21e.md`).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import camara as K

# --------------------------------------------------------------------------
# Los tiempos (s)
# --------------------------------------------------------------------------
ENTRE_IDEAS = 0.3       # entre una idea de la voz y la siguiente
VOZ_PLANO = 0.25        # la voz de un plano, después de su corte
MOVER_PLANO = 0.3       # el motor se mueve, después del corte
# La cuerda empieza a moverse cuando ya salió la tarjeta «En la práctica», en las escenas en que tapaba más de un tercio de lo
# que se movía (la gestora, 25 dic, por «la tarjeta que no tape la cuerda», Gabriel, 22 dic). Mientras tanto se mueve la cámara:
# en la margarita entra corrida, y en las demás llega desde un poco más lejos (LLEGA). El video solo se alarga en el
# fugitivo, unos 2 s (Gabriel, 25 dic: «Sí a todo»).
TRAS_TITULO = 2.25      # s: montaje.CAPITULO_TITULO menos montaje.CORTE
LLEGA = (1.12, 0.0, 3.0)    # su `acerca_ancho`: solo con girar (0,3° por segundo), esos segundos se veían congelados
CON_LA_VOZ = 0.1        # lo que va con una palabra empieza esto antes de ella
ABRIR = 3.2             # lo que tarda la cámara en ir del nudo a la cumbrera (de golpe, 153 d/s²)
ANTES_DE_QUIETO = 0.6   # y empieza, como mucho, esto antes de que el motor termine de moverse
DERIVA_PLANO = 1.0      # la cámara nunca se queda quieta: gira como en las pausas (`camara.deriva`)
ALEJA_PLANO = 0.008     # por segundo, en el logaritmo: lo que se aleja en un plano abierto
SILENCIO = 2.5          # s sin voz al final de una prueba: se ve que el nudo no se corre
QUIETO_MOTOR = 0.05     # d: una cuerda que se mueve menos que esto en el viento está quieta
TERMINA_QUIETO = 0.3    # d: si en su último segundo se mueve menos que esto, la ráfaga ya terminó
OLLAS_MIN = 3.0         # s: las ollas, una tras otra, duran más que esto (hoy caen juntas en 1,5)
FPS_MOTOR = 60.0


# --------------------------------------------------------------------------
# Lo que describe un plano
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Motor:
    """Un pedazo de lo que mueve el motor: de su fase `de` a su fase `a` (la misma, sin decirla), a `vel`
    veces su velocidad (con `rampa`, más lenta al empezar y al terminar). `con` (idea, frase, cláusula): no
    empieza antes de esas palabras; `espera`, ni antes de esos segundos del plano: mientras tanto se ve el último
    cuadro de la fase anterior, así que va en 0 si la escena cambia de golpe entre las dos. Con `sigue`, el plano no
    lo espera y el siguiente lo continúa. Con `fin`, se queda en su último cuadro; con `segundo`, empieza en
    el segundo: el primero es también el último de la fase de antes, sin lo que aparece en esta."""
    de: str
    vel: float
    a: str | None = None
    rampa: bool = False
    con: tuple | None = None
    espera: float = MOVER_PLANO
    sigue: bool = False
    fin: bool = False
    segundo: bool = False


@dataclass(frozen=True)
class Voz:
    """Una idea de la voz que empieza en el plano: entera o, con `frase`, solo esa. Con `con`, no empieza
    antes de que el motor llegue a esa fase o, si es (fase, segundos), antes de que lleve esos segundos de ella,
    contados a velocidad real como en `Plano.empieza` (una fase más corta, hasta su final)."""
    idea: str
    frase: int | None = None
    con: str | tuple | None = None


@dataclass(frozen=True)
class Plano:
    """Un plano de «En la práctica»: las ideas que empiezan en él, lo que mueve el motor, las tomas por las
    que pasa la cámara (`camara`: pares de cuándo y cuál; cuándo es una parte del plano, de 0 a 1, o la
    (idea, frase, cláusula) con la que empieza a moverse hacia ella, en ABRIR s), lo menos que dura, lo que
    sigue después de su voz (`cola`) y, si la espera, lo que sigue callado después de la última
    (`silencio`). Con `sigue`, no espera a su voz: termina en el plano siguiente. `pide` es lo que le falta
    al motor, si todavía no lo tiene (PIDE). Con `empieza` (fase, segundos), el corte cae cuando el motor lleva esos
    segundos de esa fase, contados a velocidad real, y no cuando termina el plano de antes: el motor sigue andando. Con
    unas palabras (`empieza="y lo subes"`), cae CON_LA_VOZ antes de que la voz las diga."""
    clave: str
    voces: tuple = ()
    motor: tuple = ()
    camara: tuple = ()
    minimo: float = 0.0
    cola: float = 0.3
    silencio: float | None = None
    sigue: bool = False
    aleja: float = 0.0
    pide: str | None = None
    empieza: tuple | str | None = None


FIN_CAPITULO = 1.5      # s después de la última voz (montaje.MARGEN de la aplicación)

_VIENTO = (Motor("viento", 1.0, sigue=True, espera=0.0),)
PRIMERA_VUELTA = ("deshacer", 1.8)      # s del motor: cuando la primera vuelta de la aduja ya bajó
# La carga sigue en el plano de después, con la fase «quieta»: el peso de la última cosa entra cuando ya se
# apoyó, y la eslinga termina de tensarse de cerca.
_CARGA_REPISA = (Motor("taza-2", 1.0, a="quieta", sigue=True),)

PLANOS: dict[str, tuple[Plano, ...]] = {
    # El as de guía: el nudo se ata alrededor del árbol, la cumbrera se tensa, se pone la lona y sopla.
    "toldo": (
        Plano("atar", (Voz("para"), Voz("hace")),
              (Motor("rodear el tronco", 3.0), Motor("paso 2", 4.5, a="paso 7", rampa=True, espera=0.0)),
              ((0.0, "nudo"), (("hace", 0, 1), "cumbrera")), minimo=8.9),
        # La mano tira del chicote (peinar) en cámara rápida, y la cumbrera se tensa a su velocidad.
        Plano("tensar", (Voz("por-que"),), (Motor("peinar", 2.0), Motor("tensar la cumbrera", 1.0)),
              ((0.0, "nudo-cerca"), (0.5, "nudo-cerca"), (0.95, "gaza")), minimo=4.8, cola=0.4),
        # «Quitar el apoyo» no se ve, pero el plano espera en su último cuadro, con el chicote ya colgando.
        Plano("toldo", (Voz("arma"),),
              (Motor("quitar el apoyo", 1.0, fin=True, espera=0.0), Motor("colocar el toldo", 2.5, espera=0.2, sigue=True)),
              ((0.0, "toldo"),), minimo=4.4, aleja=ALEJA_PLANO),
        # Las dos cuerdas de los lados salen ya puestas al empezar «tensar el toldo»: ahí va el corte. El mínimo del plano
        # de antes es lo que tarda en colocarse la lona. El plano que sigue continúa la misma toma, sin otro corte.
        Plano("lona-tensa", (), (Motor("tensar el toldo", 2.0, espera=0.0, segundo=True),), ((0.0, "lona-tensa"),),
              minimo=2.1, aleja=ALEJA_PLANO),
        # El viento sopla 15 s, con una o dos ráfagas para cada plano (`toldo.RACHAS`).
        Plano("lona", (Voz("uso"),), _VIENTO, ((0.0, "lona"),), minimo=3.3, sigue=True, aleja=ALEJA_PLANO),
        Plano("nudo-en-el-viento", (), (), ((0.0, "esquina-viento"), (0.35, "esquina-viento"), (0.9, "nudo-viento")),
              minimo=5.6, silencio=3.0, pide="viento"),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "toldo"), (1.0, "comedor")), minimo=5.7, cola=FIN_CAPITULO,
              pide="viento"),
    ),
    # El amarre cuadrado: la pata con su razón, el costado, la mesa, las ollas y la mesa cargada.
    "mesa-de-campamento": (
        Plano("pata", (Voz("para"), Voz("hace")), (Motor("paso 2", 2.0, a="paso 3", espera=2.5),),
              ((0.0, "junta"), (1.0, "junta-cerca")), minimo=8.0),
        Plano("por-que", (Voz("por-que"),),
              (Motor("paso 4", 3.0, a="paso 5", con=("por-que", 0, 1)),
               Motor("paso 6", 2.5, a="apretar", con=("por-que", 1, 0), espera=0.0)),
              ((0.0, "junta-hueco"),), minimo=8.5, cola=0.4),
        Plano("costado", (Voz("arma", 0),),
              (Motor("la otra pata", 2.0, rampa=True, espera=0.2), Motor("parar el costado", 1.0, espera=0.0)),
              ((0.0, "costado"),), minimo=5.2, sigue=True),
        Plano("mesa", (Voz("arma", 1, con="tablero"),), (Motor("el otro costado", 5.0, a="tablero", rampa=True, espera=0.2),),
              ((0.0, "mesa"),), minimo=7.1, cola=0.2, aleja=ALEJA_PLANO),
        Plano("carga", (Voz("uso"),), (Motor("ollas", 1.0, espera=0.6),), ((0.0, "carga"),), minimo=7.8, cola=0.0,
              pide="ollas"),
        Plano("junta-cargada", (), (), ((0.0, "debajo"), (1.0, "debajo-cerca")), minimo=SILENCIO, pide="ollas"),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "esquina"), (1.0, "cocina")), minimo=5.0, cola=FIN_CAPITULO,
              pide="ollas"),
    ),
    # La eslinga: la tabla ya colgada, la eslinga por los dos lados y desde la punta, la carga y la repisa.
    "repisa-colgante": (
        Plano("repisa", (Voz("para"),), (Motor("colgada", 1.0, fin=True),),
              ((0.0, "repisa"), (1.0, "repisa-cerca")), minimo=5.0, cola=0.2),
        Plano("eslinga", (Voz("hace"),), (),
              # Da la vuelta por dentro y, con «De ahí, la cuerda sube al palo», sube del as de guía de abajo
              # (une los extremos, cerca de la tabla) al de arriba y al palo.
              ((0.0, "delante"), (0.36, "adentro"), (0.72, "atras"), (("hace", 2, 0), "arriba")), minimo=6.0, cola=0.2),
        Plano("punta", (Voz("por-que"),), (), ((0.0, "punta"),), minimo=5.0, cola=0.2),
        Plano("carga", (Voz("uso"),), _CARGA_REPISA, ((0.0, "repisa-media"),), minimo=6.1, cola=0.0),
        Plano("eslinga-cargada", (), (), ((0.0, "delante"),), minimo=SILENCIO),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "repisa-media"), (1.0, "cocina-repisa")), minimo=3.0,
              cola=FIN_CAPITULO),
    ),
    # ---- Los 33, cada uno sobre su lugar (tasks/t/practica.md, las tres tandas) ----
    # Las fases que pide cada escena al motor (T21e) son las de sus `Motor`: los pasos de la ficha («paso 1»…), el
    # apretado («apretar») y lo de su lugar. Una fase que el motor todavía no tiene no se mueve: el plano dura lo mismo.
    #
    # Los árboles. La mariposa alpina: una argolla atada en la cuerda floja, sus firmes que tiran, las otras dos y el
    # tendedero que se tensa, las cargas en el viento y el tendedero entero.
    "tendedero-de-argollas": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 7", rampa=True),),
              ((0.0, "mariposa"),), minimo=8.0),
        # Los dos firmes se tensan a velocidad real, y la gaza queda entre ellos.
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0),), ((0.0, "mariposa-cerca"),), minimo=5.0, cola=0.4),
        Plano("argollas", (Voz("arma"),),
              # Sin espera: entre el apretado y esta fase cambia la cuerda entera, y la espera mostraba el cambio de golpe.
              (Motor("las otras argollas", 4.0, rampa=True, espera=0.0), Motor("tensar el tendedero", 2.0, espera=0.0)),
              ((0.0, "argollas"),), minimo=5.5, aleja=ALEJA_PLANO),
        # Se cuelgan la bolsa, la taza y el farol, la cuerda baja con el peso, y sopla (su ficha: aguanta un tirón
        # hacia cualquiera de los firmes).
        # La voz espera a que las cargas pesen, para que el viento llegue cuando lo dice.
        Plano("carga", (Voz("uso", con=("colgar", 3.2)),), (Motor("colgar", 1.0, espera=0.4), *_VIENTO), ((0.0, "carga"),), minimo=6.5,
              cola=0.0, sigue=True, pide="viento"),
        Plano("argolla-en-el-viento", (), (), ((0.0, "farol-viento"), (1.0, "mariposa-viento")), minimo=3.0,
              silencio=SILENCIO, pide="viento"),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "tendedero-a"), (1.0, "tendedero-b")), minimo=5.0,
              cola=FIN_CAPITULO, pide="viento"),
    ),
    # La margarita: el tendedero flojo y la margarita en medio, una punta que se aprieta, el tendedero tenso con su
    # ropa, prenda por prenda, y entero. Sin viento: su ficha dice que se deshace si la cuerda se sacude.
    "tendedero-largo": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 6", rampa=True, espera=TRAS_TITULO),),
              ((0.0, "margarita"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0),), ((0.0, "margarita-punta"),), minimo=5.0,
              cola=0.4),
        # Nadie jala en los árboles: la cuerda ya quedó tensa al apretar (Gabriel, 23 dic).
        Plano("ropa", (Voz("uso"),), (Motor("ropa", 1.0, espera=1.4),), ((0.0, "ropa"),), minimo=8.5, cola=0.0),
        Plano("margarita-tensa", (), (), ((0.0, "margarita-tensa"),), minimo=SILENCIO),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "ropa"), (1.0, "largo-lejos")), minimo=4.0, cola=FIN_CAPITULO),
    ),
    # El puño de mono: las vueltas en la punta de la cuerda, el apretado vuelta por vuelta (a 3 veces como mucho), el
    # puño que pasa por encima de la rama y baja del otro lado, y la cuerda colgada.
    "rama-alta": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 5", rampa=True),),
              ((0.0, "puno"),), minimo=8.0),
        # El apretado termina quieto 1 s; y el tiro pasa a «puno-colgado» cuando el puño sale de «rama» (Gabriel, 22 dic:
        # «Apruebo»). La última toma empieza en «rama-baja», con el puño entero desde el primer cuadro (Gabriel, 23 dic:
        # «La nueva»).
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 3.0),), ((0.0, "puno-cerca"),), minimo=5.0, cola=1.0),
        Plano("lanzar", (Voz("uso"),), (Motor("lanzar", 1.0, espera=0.0),), ((0.0, "lanzar"), (1.0, "rama")),
              minimo=5.0, cola=0.0, sigue=True),
        Plano("colgada", (), (Motor("cuelga", 1.0, espera=0.0),), ((0.0, "puno-colgado"),), minimo=SILENCIO),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "rama-baja"), (1.0, "rama-lejos")), minimo=4.0, cola=FIN_CAPITULO),
    ),
    # La tienda. El ballestrinque: una estaca del perímetro, la diagonal con los dos tramos por debajo, las estacas
    # que siguen, la cuerda que se tensa hacia la siguiente y el perímetro entero. Sin viento: su ficha dice que se
    # corre si la carga cambia de dirección. La cuerda se tensa antes de atar cada estaca, y no al final (Gabriel, 23 dic):
    # la mano la lleva a la 3 y la jala mientras la voz lo dice; las demás se atan con «se hace rápido», mientras la cámara
    # se aleja, y al final no se mueve nada.
    # La diagonal mira hacia la tienda, y desde afuera se veían las dos vueltas de atrás mientras la voz la nombraba: con el nudo
    # ya hecho, la cámara gira a la vista hasta verla, y vuelve cuando la voz deja de nombrarla. Así ningún corte cambia la
    # cuerda de lado (23 dic).
    "perimetro-de-estacas": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 5", rampa=True),),
              ((0.0, "estaca"), (0.62, "estaca-gira"), (0.98, "estaca-diagonal")), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0),),
              ((0.0, "estaca-diagonal-cerca"), (0.52, "estaca-diagonal-cerca"), (1.0, "estaca-cerca")), minimo=5.0,
              cola=0.4),
        Plano("llevar", (Voz("arma"),), (Motor("llevar", 1.0, espera=1.0),), ((0.0, "perimetro"),), minimo=5.5,
              aleja=ALEJA_PLANO),
        Plano("tensar", (Voz("uso"),), (Motor("tensar", 1.0, espera=0.4),), ((0.0, "perimetro-tenso"),), minimo=3.0,
              sigue=True),
        Plano("estaca-tensa", (), (), ((0.0, "estaca-cerca"),), minimo=4.0, silencio=SILENCIO),
        Plano("lejos", (Voz("cierre"),), (Motor("las otras estacas", 4.0, rampa=True, espera=0.2),),
              ((0.0, "perimetro"), (0.8, "perimetro-lejos")), minimo=9.5, cola=FIN_CAPITULO),
    ),
    # El tensor ajustable (el ejemplo 1 de la regla): la estaca de cerca, el tensor que se corre por la cuerda floja,
    # las vueltas que se traban cuando la tienda tira, la ráfaga en la tela y en el nudo, y de la estaca a la tienda.
    "viento-a-la-estaca": (
        Plano("atar", (Voz("para"), Voz("hace")),
              (Motor("paso 1", 4.0, a="paso 4", rampa=True, espera=TRAS_TITULO), Motor("correr", 2.0, espera=0.0)),
              ((0.0, "tensor"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("tensar", 1.0),), ((0.0, "tensor-cerca"),), minimo=5.0, cola=0.4),
        Plano("rafaga", (Voz("uso"),), _VIENTO, ((0.0, "viento-tela"),), minimo=3.0, sigue=True, pide="viento"),
        Plano("tensor-en-el-viento", (), (), ((0.0, "tensor-cerca"),), minimo=4.0, silencio=SILENCIO, pide="viento"),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "tensor"), (0.45, "anilla-tensa"), (1.0, "tienda-costado")),
              minimo=7.0,
              cola=FIN_CAPITULO, pide="viento"),
    ),
    # El de liberación rápida, en la anilla del mismo viento: primero aguanta una sola ráfaga (su ficha: con los
    # tirones que van y vienen se afloja), y después se suelta de un tirón del chicote, con el cierre.
    "viento-a-la-anilla": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 4", rampa=True, espera=TRAS_TITULO),),
              ((0.0, "anilla"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0),), ((0.0, "anilla-cerca"),), minimo=5.0, cola=0.4),
        # Al abrir, la cuerda tensa hasta la estaca, con su tensor ajustable.
        Plano("rafaga", (Voz("uso"),), _VIENTO, ((0.0, "anilla-tensa"),), minimo=3.0, sigue=True, pide="viento"),
        Plano("anilla-en-el-viento", (), (), ((0.0, "anilla-cerca"),), minimo=4.0, silencio=SILENCIO, pide="viento"),
        # La ráfaga ya pasó: el viento queda en su último cuadro, que es donde empieza el tirón.
        Plano("soltar", (Voz("cierre"),),
              (Motor("viento", 1.0, fin=True, espera=0.0), Motor("soltar", 1.0, con=("cierre", 0, 1))),
              ((0.0, "anilla"), (0.4, "anilla"), (1.0, "anilla-tensa")), minimo=6.0, cola=FIN_CAPITULO,
              pide="viento"),
    ),
    # El pescador, en el viento roto: los dos nudos se atan separados, se corren hasta toparse, la ráfaga, y la
    # cuerda hasta la tienda.
    "viento-roto": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 5", rampa=True, espera=TRAS_TITULO),),
              ((0.0, "pescador"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("paso 6", 1.0),), ((0.0, "pescador-cerca"),), minimo=5.0, cola=0.4),
        Plano("rafaga", (Voz("uso"),), _VIENTO, ((0.0, "viento-roto"),), minimo=3.0, sigue=True, pide="viento"),
        Plano("pescador-en-el-viento", (), (), ((0.0, "pescador-cerca"),), minimo=4.0, silencio=SILENCIO,
              pide="viento"),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "viento-roto"), (1.0, "tienda-costado")), minimo=6.0,
              cola=FIN_CAPITULO, pide="viento"),
    ),
    # La media llave y dos cotes, en el árbol de atrás: aquí el viento sí cambia de dirección (su ficha). Sin cierre:
    # de lejos va callado.
    "viento-al-arbol": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 5", rampa=True, espera=TRAS_TITULO),),
              ((0.0, "arbol"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0),), ((0.0, "arbol-cerca"),), minimo=5.0, cola=0.4),
        # «La tienda se mueve, la cuerda cambia de dirección» espera a que el viento cambie de lado (`arbol.CAMBIA`).
        Plano("rafaga", (Voz("uso", 0), Voz("uso", 1, con=("viento", 3.4))), _VIENTO, ((0.0, "arbol-viento"),), minimo=3.0,
              sigue=True, pide="viento"),
        # De los 3 a los 12 s de viento: la línea se corre para un lado y, a los 11 s, da su tirón más grande para el otro.
        Plano("arbol-en-el-viento", (), (), ((0.0, "arbol-rafaga"),), minimo=9.0, silencio=SILENCIO, pide="viento"),
        Plano("lejos", (), (), ((0.0, "arbol-lejos"),), minimo=3.0, aleja=ALEJA_PLANO, pide="viento"),
    ),
    # La presilla de alondra: el palo de la entrada, las dos vueltas que aprietan cuando tiran los dos extremos, la
    # linterna que se cuelga y la presilla que no baja por el palo. Sin viento.
    "linterna-en-la-entrada": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 5", rampa=True),),
              ((0.0, "palo"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0),), ((0.0, "palo-cerca"),), minimo=5.0, cola=0.4),
        Plano("colgar", (Voz("uso"),), (Motor("colgar", 1.0, espera=0.4),), ((0.0, "linterna"),), minimo=3.0,
              sigue=True),
        Plano("presilla-cargada", (), (), ((0.0, "palo-cerca"),), minimo=4.0, silencio=SILENCIO),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "entrada"), (1.0, "tienda-lejos")), minimo=7.0,
              cola=FIN_CAPITULO),
    ),
    # El rizo en la colchoneta enrollada, junto a la entrada: las dos U desde arriba, la colchoneta que empuja sin
    # tirones (su ficha: con un tirón se deforma), y de lejos, callado.
    "colchoneta-enrollada": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 5", rampa=True, espera=TRAS_TITULO),),
              ((0.0, "colchoneta"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0),), ((0.0, "colchoneta-arriba"),), minimo=5.0,
              cola=0.4),
        Plano("empujar", (Voz("uso"),), (Motor("empujar", 1.0, espera=0.4),), ((0.0, "colchoneta"),), minimo=3.0,
              sigue=True),
        Plano("rizo-plano", (), (), ((0.0, "colchoneta-arriba"),), minimo=4.0, silencio=SILENCIO),
        # Una décima más que antes: la cámara sale de más cerca, y en 6,5 s se alejaba con un tirón.
        Plano("lejos", (), (), ((0.0, "colchoneta"), (1.0, "colchoneta-lejos")), minimo=6.6),
    ),
    # La cabeza de turco, que ya está hecha: la pañoleta en el gancho de la entrada, el anillo muy de cerca con la
    # cámara que le da la vuelta (no se mueve nada), el anillo que sube y se queda, y la entrada. Espera a T8.
    "anillo-de-panoleta": (
        Plano("panoleta", (Voz("para"), Voz("hace")), (), ((0.0, "panoleta"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (),
              ((0.0, "anillo-abajo-a"), (0.5, "anillo-abajo-b"), (1.0, "anillo-abajo-c")),       # todavía en las puntas
              minimo=6.0, cola=0.4),
        Plano("subir", (Voz("uso"),), (Motor("subir", 1.0, espera=0.4),), ((0.0, "panoleta"),), minimo=3.0,
              sigue=True),
        Plano("anillo-quieto", (), (), ((0.0, "anillo-a"),), minimo=4.0, silencio=SILENCIO),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "panoleta"), (1.0, "entrada")), minimo=5.0, cola=FIN_CAPITULO),
    ),
    # El asta. El ocho: el tope en la punta de la driza, junto a la cornamusa, los dos lazos que se aprietan, la driza que
    # corre hacia arriba hasta la roldana, el segundo tirón y el asta entera. Sin viento. Mientras corre, la cámara sube
    # con el ocho de «ocho» a «roldana» (Gabriel, 21 dic: «A»): la da la escena, `escenas33.roldana.siguiendo`. Al
    # final, el ocho topado, en «roldana», y un corte al asta entera (Gabriel, 21 dic: «A»).
    "driza-en-la-roldana": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 3", rampa=True),), ((0.0, "ocho"),),
              minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0),), ((0.0, "ocho-cerca"),), minimo=5.0, cola=0.4),
        # «El ocho sube con ella, llega a la roldana» espera a que esté por llegar.
        Plano("correr", (Voz("uso", 0), Voz("uso", 1, con=("correr", 5.9))), (Motor("correr", 1.0, espera=0.4),),
              ((0.0, "roldana"),), minimo=10.2, cola=0.0),
        Plano("trabado", (), (Motor("tiron", 1.0, espera=0.5),), ((0.0, "roldana-cerca"),), minimo=3.0,
              silencio=SILENCIO),
        Plano("topado", (), (), ((0.0, "roldana"),), minimo=2.5),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "asta-entera"),), minimo=4.5, cola=FIN_CAPITULO),
    ),
    # El nudo aguja en el destorcedor de arriba: la bandera se engancha y sube, el viento la hace girar con el
    # destorcedor, y de lejos sube hasta la bandera, callado (no lleva cierre).
    "destorcedor-de-la-bandera": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 5", rampa=True),), ((0.0, "aguja"),),
              minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0),), ((0.0, "aguja-cerca"),), minimo=5.0, cola=0.4),
        # Los cortes de la previa que aprobó Gabriel (24 dic). La izada (3,6 s) empieza desde más lejos, porque desde
        # «bandera-driza» la bandera todavía no se ve; se corta a los 2 s, y el viento sopla cuando termina de subir. La
        # bandera aparece en el corte: si la izada esperara, se vería el nudo sin ella, donde se ató, lejos del asta.
        # La voz espera a que esté por llegar arriba, para que el viento sople cuando lo dice.
        Plano("sube", (Voz("uso", con=("izar", 2.4)),), (Motor("izar", 1.0, espera=0.0, sigue=True),), ((0.0, "asta-medio"),), minimo=2.0,
              sigue=True, pide="viento"),
        Plano("bandera", (), (Motor("viento", 1.0, espera=1.6, sigue=True),), ((0.0, "bandera-driza"),), minimo=2.7,
              pide="viento"),
        Plano("aguja-en-el-viento", (), (), ((0.0, "aguja-cerca"),), minimo=6.1, silencio=SILENCIO, pide="viento"),
        Plano("nudo-entero", (), (), ((0.0, "aguja"),), minimo=2.0, pide="viento"),
        Plano("lejos", (), (), ((0.0, "bandera-aguja"),), minimo=3.0, pide="viento"),
    ),
    # La vuelta de cornamusa (el ejemplo 2 de la regla): la bandera sube en cámara rápida y la vuelta queda hecha, la
    # driza tira, el viento, la vuelta que se suelta con el cierre y, de lejos, la bandera que baja.
    "driza-en-la-cornamusa": (
        Plano("atar", (Voz("para"), Voz("hace")),
              (Motor("izar", 4.0, rampa=True), Motor("paso 1", 4.0, a="paso 6", rampa=True, espera=0.0)),
              ((0.0, "cornamusa"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("tirar", 1.0),), ((0.0, "cornamusa-cerca"),), minimo=5.0,
              cola=0.4),
        Plano("rafaga", (Voz("uso"),), _VIENTO, ((0.0, "bandera-driza"),), minimo=3.0, sigue=True, pide="viento"),
        Plano("cornamusa-en-el-viento", (), (), ((0.0, "cornamusa-cerca"),), minimo=4.0, silencio=SILENCIO,
              pide="viento"),
        # La ráfaga ya pasó; con «sacas el cote y las diagonales», la vuelta se suelta y la bandera baja.
        Plano("soltar", (Voz("cierre"),),
              (Motor("viento", 1.0, fin=True, espera=0.0), Motor("soltar", 1.0, con=("cierre", 0, 1)),
               Motor("bajar", 1.0, espera=0.0, sigue=True)),
              ((0.0, "cornamusa"),), minimo=5.4, sigue=True, pide="viento"),
        # Se corta a verla bajar, entera, como en la previa que aprobó Gabriel (24 dic): con la cámara alejándose desde la
        # cornamusa, la bandera bajaba la mitad del camino fuera del cuadro.
        Plano("baja", (), (), ((0.0, "asta-baja"),), minimo=3.6, silencio=FIN_CAPITULO, pide="viento"),
    ),
    # El amarre redondo: las vueltas del primer amarre, los ahorcados con «y los ahorcados» (a 3 veces), el otro
    # amarre y el asta que se para (no hay idea «arma»: se ve al abrir), la bandera que sube y el viento, y de lejos,
    # de los amarres a la bandera.
    "asta-de-dos-palos": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 3", rampa=True, espera=TRAS_TITULO),),
              ((0.0, "amarre"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),),
              (Motor("paso 4", 3.0, a="paso 5", con=("por-que", 0, 1)), Motor("paso 6", 3.0, a="paso 7", espera=0.0),
               Motor("el otro amarre", 4.0, rampa=True, con=("por-que", 1, 0), espera=0.0)),
              ((0.0, "amarre-cerca"), (("por-que", 1, 0), "amarres")), minimo=8.0, cola=0.4),
        # De lejos (Gabriel, 21 dic): el asta se para y los vientos llegan a sus estacas.
        Plano("parar", (), (Motor("parar el asta", 2.0, espera=0.0),), ((0.0, "asta-se-para"),), minimo=4.0),
        Plano("viento", (Voz("uso"),), (Motor("izar", 2.0, espera=0.0), *_VIENTO), ((0.0, "asta-medio"),),
              minimo=3.0, sigue=True, pide="viento"),
        Plano("amarres-en-el-viento", (), (), ((0.0, "amarres-cerca"),), minimo=4.0, silencio=SILENCIO,
              pide="viento"),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "amarres"), (1.0, "bandera")), minimo=6.0, cola=FIN_CAPITULO,
              pide="viento"),
    ),
    # El comedor, con el toldo del as de guía. El nudo simple: el tope de la cuerda del poste en el ojal de su esquina;
    # el toldo tira, la cuerda corre por el ojal y el nudo topa, y las ráfagas lo aprietan contra la lona.
    "ojal-del-toldo": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 3", rampa=True),), ((0.0, "ojal"),),
              minimo=8.0),
        # El porqué, entero sobre el simple: se aprieta y corre hasta el ojal. La cuerda se tensa y después se ata al poste:
        # el corte llega con las vueltas puestas, y los dos cotes van callados, unos 5 s (Gabriel, 23 dic: «La B»).
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0, a="correr"),), ((0.0, "ojal-cerca"),), minimo=7.5,
              cola=0.4),
        Plano("al-poste", (), (Motor("atar al poste", 5.0, espera=0.0), Motor("apretar en el poste", 1.0, espera=0.0)),
              ((0.0, "poste-nudo"),), minimo=5.0),
        Plano("viento", (Voz("uso"),), _VIENTO, ((0.0, "esquina-poste"),), minimo=3.0, sigue=True, pide="viento"),
        Plano("topado", (), (), ((0.0, "ojal-cerca"),), minimo=4.0, silencio=SILENCIO, pide="viento"),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "esquina-alta"), (1.0, "poste-lejos")), minimo=6.0,
              cola=FIN_CAPITULO, pide="viento"),
    ),
    # El ocho doble: la gaza en la punta del cordel que baja de la cumbrera, el mosquetón que se engancha, el peso que
    # la aprieta, el farol que cuelga y se mece, y el farol sobre la mesa. Sin viento: se mece de haberlo colgado.
    "farol-del-comedor": (
        Plano("atar", (Voz("para"), Voz("hace")),
              (Motor("paso 1", 4.0, a="paso 4", rampa=True), Motor("enganchar", 2.0, espera=0.0)),
              ((0.0, "farol"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0),), ((0.0, "farol-cerca"),), minimo=5.0, cola=0.4),
        Plano("colgar", (Voz("uso"),), (Motor("colgar", 1.0, espera=0.4),), ((0.0, "mesa-farol"),), minimo=3.0,
              sigue=True),
        Plano("gaza-quieta", (), (), ((0.0, "farol-cerca"),), minimo=4.0, silencio=SILENCIO),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "farol"), (1.0, "comedor-mesa")), minimo=6.0, cola=FIN_CAPITULO),
    ),
    # La vuelta de escota: el cordel que alarga la cuerda de la esquina hasta el árbol C, la ráfaga que tira sin dejar
    # la cuerda floja (su ficha), y el cordel hasta el árbol con el toldo armado.
    "cuerda-del-toldo": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 4", rampa=True, espera=TRAS_TITULO),),
              ((0.0, "escota"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0),), ((0.0, "escota-cerca"),), minimo=5.0, cola=0.4),
        Plano("rafaga", (Voz("uso"),), _VIENTO, ((0.0, "esquina-c"),), minimo=3.0, sigue=True, pide="viento"),
        Plano("escota-en-el-viento", (), (), ((0.0, "escota-cerca"),), minimo=4.0, silencio=SILENCIO, pide="viento"),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "esquina-c"), (1.0, "arbol-c")), minimo=6.0, cola=FIN_CAPITULO,
              pide="viento"),
    ),
    # El pescador doble, en el anillo de cordino del prusik de la esquina de A.
    "anillo-del-prusik": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 6", rampa=True),), ((0.0, "anillo"),),
              minimo=8.0),
        # Sin espera: el apretado empieza con los nudos ya acomodados, y ese cambio cae en el corte.
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0, espera=0.0),), ((0.0, "anillo-cerca"),), minimo=5.0,
              cola=0.4),
        Plano("rafaga", (Voz("uso"),), _VIENTO, ((0.0, "esquina-a"),), minimo=3.0, sigue=True, pide="viento"),
        Plano("anillo-en-el-viento", (), (), ((0.0, "anillo-viento"),), minimo=4.0, silencio=SILENCIO, pide="viento"),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "esquina-a"), (1.0, "toldo-a")), minimo=6.0, cola=FIN_CAPITULO,
              pide="viento"),
    ),
    # El prusik de la esquina de A en la cumbrera: se corre sin carga hasta su lugar, a 2 veces; los tramos se tensan y
    # las vueltas aprietan; la esquina tira con el viento y no se corre.
    "esquina-en-la-cumbrera": (
        Plano("atar", (Voz("para"), Voz("hace")),
              (Motor("paso 1", 4.0, a="paso 4", rampa=True), Motor("correr", 2.0, espera=0.0)), ((0.0, "prusik"),),
              minimo=8.0),
        # Empieza en el corte, donde aparece el toldo puesto: si esperara, el prusik saltaría de colgar a estar tenso a la vista.
        Plano("por-que", (Voz("por-que"),), (Motor("tensar", 1.0, espera=0.0),), ((0.0, "prusik-cerca"),), minimo=5.0,
              cola=0.4),
        Plano("rafaga", (Voz("uso"),), _VIENTO, ((0.0, "esquina-a"),), minimo=3.0, sigue=True, pide="viento"),
        Plano("prusik-en-el-viento", (), (), ((0.0, "prusik-cerca"),), minimo=4.0, silencio=SILENCIO, pide="viento"),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "esquina-a"), (1.0, "toldo-a")), minimo=6.0, cola=FIN_CAPITULO,
              pide="viento"),
    ),
    # El tensor en el árbol B: los dos lazos, la cuerda que rodea el árbol y sube por el seno (a 3 veces; la cumbrera
    # sigue floja), y con la voz del uso, la cumbrera que sube y el viento. El cierre se dice y no se muestra.
    "cumbrera-tensa": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 4", rampa=True),),
              ((0.0, "tensor-b"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("paso 5", 3.0),), ((0.0, "tensor-b-cerca"),), minimo=5.0, cola=0.4),
        # «Sopla el viento» espera a que terminen los dos cotes, que la voz no nombra.
        Plano("tensar", (Voz("uso", 0), Voz("uso", 1), Voz("uso", 2, con="viento")),
              (Motor("paso 6", 1.0, con=("uso", 1, 0)), Motor("viento", 1.0, sigue=True, espera=0.0)),
              ((0.0, "cumbrera-b"),), minimo=14.9, sigue=True, pide="viento"),
        Plano("tensor-en-el-viento", (), (), ((0.0, "tensor-b-cerca"),), minimo=4.0, silencio=SILENCIO, pide="viento"),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "cumbrera-b"), (1.0, "toldo-b")), minimo=6.0, cola=FIN_CAPITULO,
              pide="viento"),
    ),
    # El refuerzo de cabo, en la punta de la cuerda de algodón junto al ojal 7 de la lona: no lleva carga, su prueba es
    # su oficio. El video termina en el paso 6: el 7 (cortar las puntas) va solo en la ficha (Gabriel, 9 dic). Sin
    # cierre: al final la cámara se abre, callada, hasta el toldo entero, como en los otros nudos del comedor (Gabriel,
    # 9 dic).
    "punta-por-el-ojal": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 5", rampa=True, espera=TRAS_TITULO),),
              ((0.0, "algodon"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("paso 6", 1.0),), ((0.0, "algodon-cerca"),), minimo=5.0, cola=0.4),
        # La punta pasa por el ojal unas cuantas veces: unos 6 s. Empieza en el corte, donde el cordel ya está cortado: si
        # esperara, sus puntas largas desaparecerían a la vista.
        Plano("pasar", (Voz("uso"),), (Motor("pasar", 1.0, espera=0.0),), ((0.0, "ojal-algodon"),), minimo=6.5,
              sigue=True),
        Plano("punta-entera", (), (), ((0.0, "algodon-cuelga"),), minimo=4.0, silencio=SILENCIO),
        Plano("lejos", (), (), ((0.0, "algodon"), (1.0, "toldo-a")), minimo=7.5),
    ),
    # La leña. El as de guía español: el nudo sobre el tronco de 10 cm, con una gaza en cada punta; los firmes que
    # tiran, el tronco que sube horizontal desde la rama, y colgado. Sin cierre.
    "tronco-levantado": (
        Plano("atar", (Voz("para"), Voz("hace")),
              (Motor("paso 1", 4.0, a="paso 7", rampa=True, espera=TRAS_TITULO), Motor("poner las gazas", 2.0, espera=0.0)),
              ((0.0, "espanol"),), minimo=8.0),
        # El nudo aparece ya colgado en el corte: si el apretado esperara, se vería un momento acostado en el tronco.
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0, espera=0.0),), ((0.0, "espanol-cerca"),), minimo=5.0,
              cola=0.4),
        Plano("levantar", (Voz("uso"),), (Motor("levantar", 1.0, espera=0.4),), ((0.0, "tronco-sube"),), minimo=5.0,
              sigue=True),
        Plano("tronco-en-el-aire", (), (), ((0.0, "espanol-arriba"),), minimo=4.0, silencio=SILENCIO),
        Plano("lejos", (), (), ((0.0, "tronco-sube"), (1.0, "rama-lejos")), minimo=6.0),
    ),
    # La vuelta de braza en el atado de leña menuda: primero aguanta (sube y queda quieto en el aire, callado) y
    # después, con «Cuando el atado vuelve al suelo», baja; de cerca, la mano desenrolla el chicote y lo suelta, y cae
    # (Gabriel, 23 dic: «Apruebo con arreglo»). Sin cierre.
    "atado-de-lena": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 5", rampa=True),), ((0.0, "braza"),),
              minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0),), ((0.0, "braza-cerca"),), minimo=5.0, cola=0.4),
        Plano("subir", (Voz("uso", 0),), (Motor("subir", 1.0, espera=0.0),), ((0.0, "atado-sube"),), minimo=8.0,
              sigue=True),
        Plano("atado-en-el-aire", (), (Motor("en el aire", 1.0, espera=0.0),), ((0.0, "braza-arriba"),), minimo=4.0,
              silencio=SILENCIO),
        # La voz espera a que el atado esté por llegar al suelo, para que la vuelta se deshaga cuando lo dice.
        Plano("soltar", (Voz("uso", 1, con=("bajar", 3.6)),), (Motor("bajar", 1.0),), ((0.0, "atado-sube"),), minimo=5.3,
              sigue=True),
        Plano("deshacer", (), (Motor("deshacer", 4.0, espera=0.0),), ((0.0, "braza-cerca"),), minimo=6.0, sigue=True),
        Plano("suelta", (), (Motor("soltar", 1.0, espera=0.0),), ((0.0, "braza-suelta"),), minimo=4.7, silencio=SILENCIO),
        Plano("lejos", (), (), ((0.0, "atado-sube"), (1.0, "lena-oeste")), minimo=7.0),
    ),
    # El arnés de hombre: una gaza atada de cerca, sus patas que quedan apretadas al tirar hacia su costado y, al abrir
    # (no hay idea «arma»), las otras dos ya hechas; las tres tiran hacia fuera del cuadro y el tronco se arrastra. El paso
    # 5, en que el seno pasa por dentro, va a la mitad de rápido (Gabriel, 24 dic).
    "tronco-entre-varios": (
        Plano("atar", (Voz("para"), Voz("hace")),
              (Motor("paso 1", 4.0, a="paso 4", rampa=True), Motor("paso 5", 2.0, espera=0.0)), ((0.0, "arnes"),),
              minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0),),
              ((0.0, "arnes-cerca"), (("por-que", 1, 0), "arneses")), minimo=6.0, cola=0.4),
        # Empieza en el corte, donde aparecen las otras dos gazas: si esperara, saldrían de golpe a la vista.
        Plano("arrastrar", (Voz("uso"),), (Motor("arrastrar", 1.0, espera=0.0),), ((0.0, "arneses-tiran"),),
              minimo=5.0, sigue=True),
        Plano("gaza-tira", (), (), ((0.0, "arnes-cerca"),), minimo=4.0, silencio=SILENCIO),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "arneses-tiran"), (1.0, "lena-sur")), minimo=6.0,
              cola=FIN_CAPITULO),
    ),
    # La silla de bombero en el tronco disparejo: las gazas se ajustan a cada punta antes de trabarlas, los cotes se
    # cierran contra el nudo (a velocidad real), y el tronco se arrastra parejo.
    "tronco-disparejo": (
        Plano("atar", (Voz("para"), Voz("hace")),
              (Motor("paso 1", 4.0, a="paso 5", rampa=True), Motor("ajustar", 2.0, espera=0.0)), ((0.0, "silla"),),
              minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("paso 6", 1.0, a="paso 7"),), ((0.0, "silla-cerca"),), minimo=5.0,
              cola=0.4),
        # Empieza en el corte, donde el nudo ya está del lado del que se tira: si esperara, brincaría a la vista.
        Plano("arrastrar", (Voz("uso"),), (Motor("arrastrar", 1.0, espera=0.0),), ((0.0, "silla-tira"),),
              minimo=5.0, sigue=True),
        Plano("gazas-tiran", (), (), ((0.0, "silla-cerca"),), minimo=4.0, silencio=SILENCIO),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "silla-tira"), (1.0, "lena-norte")), minimo=6.0,
              cola=FIN_CAPITULO),
    ),
    # El fugitivo en el poste de la lona de la leña: primero aguanta (la ráfaga solo crece: su ficha dice que con
    # tirones que van y vienen se afloja) y, con «un tirón del chicote», se suelta entero. Sin cierre.
    "lona-de-la-lena": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 4", rampa=True, espera=TRAS_TITULO),),
              ((0.0, "poste"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0),), ((0.0, "poste-cerca"),), minimo=5.0, cola=0.4),
        Plano("viento", (Voz("uso", 0),), _VIENTO, ((0.0, "lona-viento"),), minimo=3.0, sigue=True, pide="viento"),
        Plano("aguanta", (), (), ((0.0, "poste-cerca"),), minimo=4.0, silencio=SILENCIO, pide="viento"),
        # El viento queda en su último cuadro, donde empieza el tirón; la lona sigue tirando en «soltar».
        Plano("soltar", (Voz("uso", 1),),
              (Motor("viento", 1.0, fin=True, espera=0.0), Motor("soltar", 1.0, con=("uso", 1, 1)),
               Motor("caer la cuerda", 1.0, espera=0.0, sigue=True)),
              ((0.0, "poste"),), minimo=6.0, sigue=True, pide="viento"),
        # La cuerda sale del cuadro del poste y se corta a verla caer (Gabriel, 24 dic), aunque la voz no haya terminado.
        Plano("cae", (), (), ((0.0, "lona-viento"),), minimo=2.5, pide="viento"),
        Plano("lejos", (), (), ((0.0, "lona-viento"), (1.0, "pila-lona")), minimo=6.0, pide="viento"),
    ),
    # El fogón. El amarre trípode: las vueltas (a 4 veces), los ahorcados con «Lo que aprieta son los ahorcados» (a 3)
    # y el ballestrinque de cierre; al abrir la prueba (no hay idea «arma»), las patas se abren y el trípode se para,
    # la olla se llena, el amarre de cerca, quieto, y de lejos, el fogón.
    "tripode-del-fogon": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 3", rampa=True, espera=TRAS_TITULO),),
              ((0.0, "amarre"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),),
              (Motor("paso 4", 3.0, a="paso 5", con=("por-que", 1, 0)), Motor("paso 6", 3.0, espera=0.0)),
              ((0.0, "amarre-cerca"),), minimo=10.0, cola=0.4),
        # «La olla se llena» espera a que se abran las patas y entre la olla.
        Plano("llenar", (Voz("uso", con="llenar"),), (Motor("paso 7", 2.0, espera=0.0), Motor("llenar", 1.0, espera=0.4)),
              ((0.0, "tripode"),), minimo=6.5, sigue=True),
        Plano("amarre-cargado", (), (), ((0.0, "amarre"),), minimo=4.0, silencio=SILENCIO),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "tripode"), (1.0, "fogon-lejos")), minimo=6.0,
              cola=FIN_CAPITULO),
    ),
    # La cocina (la de los pilotos, con lo de T19). El amarre diagonal en las diagonales de las patas 1 y 3: la vuelta
    # de braza y las vueltas (a 4 veces), los ahorcados con «y los ahorcados aprietan todo» (a 3) y el ballestrinque
    # de cierre; las ollas bajan a la mesa una tras otra, el cruce quieto, y la mesa cargada de lejos.
    "diagonales-de-la-mesa": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 4", rampa=True),),
              ((0.0, "diagonal"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),),
              (Motor("paso 5", 3.0, a="paso 6", con=("por-que", 1, 1)), Motor("paso 7", 3.0, espera=0.0)),
              ((0.0, "diagonal-cerca"),), minimo=10.0, cola=0.4),
        Plano("ollas", (Voz("uso"),), (Motor("ollas", 1.0, espera=0.4),), ((0.0, "mesa-diagonal"),), minimo=6.0,
              sigue=True),
        Plano("cruce-quieto", (), (), ((0.0, "diagonal-cerca"),), minimo=4.0, silencio=SILENCIO),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "mesa-diagonal"), (1.0, "mesa-lejos")), minimo=6.0,
              cola=FIN_CAPITULO),
    ),
    # El ballestrinque doble en el poste de la repisa, con las dos vueltas hacia abajo: el firme que tira hacia abajo
    # (a velocidad real) y las aprieta, el balde que se llena, el nudo quieto, y la cocina.
    "balde-en-el-poste": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 6", rampa=True),),
              ((0.0, "poste-balde"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0),), ((0.0, "poste-balde-cerca"),), minimo=5.0,
              cola=0.4),
        Plano("llenar", (Voz("uso"),), (Motor("llenar", 1.0, espera=0.0),), ((0.0, "balde-colgado"),), minimo=5.0,
              sigue=True),
        Plano("nudo-quieto", (), (), ((0.0, "poste-balde-cerca"),), minimo=4.0, silencio=SILENCIO),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "balde-colgado"), (1.0, "balde-lejos")), minimo=7.0,
              cola=FIN_CAPITULO),
    ),
    # El constrictor en la boca del saco: los dos extremos que tiran (a velocidad real) y la tela que se cierra, el
    # saco que sube tomado de la tela por encima del nudo (Gabriel, 30 nov), la boca cerrada, y la cocina.
    "saco-de-arroz": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 5", rampa=True),), ((0.0, "saco"),),
              minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("apretar", 1.0),), ((0.0, "saco-cerca"),), minimo=5.0, cola=0.4),
        Plano("levantar", (Voz("uso"),), (Motor("levantar", 1.0, espera=0.4),), ((0.0, "saco-sube-cerca"),), minimo=4.0,
              sigue=True),
        Plano("boca-cerrada", (), (), ((0.0, "saco-cerca"),), minimo=4.0, silencio=SILENCIO),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "saco-sube"), (1.0, "saco-lejos")), minimo=6.0,
              cola=FIN_CAPITULO),
    ),
    # El almacén. El adujado: los senos en cámara rápida, con la cuerda extendida en la tierra (pasos 1 y 2); el porqué,
    # desde arriba, en dos senos seguidos (no se mueve nada); al abrir la prueba la aduja ya cuelga del gancho (no hay
    # idea «arma»: los pasos 3 a 7 y el colgarla quedan en el corte), y se suelta como dice su ficha, cada cosa con su
    # palabra: el seno de la punta, las vueltas, y la cuerda que cae. De lejos, la cámara sigue la cuerda hasta el suelo.
    "cuerda-en-el-gancho": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 2", rampa=True),),
              ((0.0, "aduja-suelo"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (), ((0.0, "aduja-arriba"),), minimo=6.0, cola=0.4),
        Plano("soltar", (Voz("uso"),),
              # La aduja colgada: el último cuadro de «colgar», donde empieza a soltarse.
              # La mano, más rápida para que no se quede atrás de la voz, y la caída a velocidad real (Gabriel, 24 dic: «Apruebo»).
              (Motor("colgar", 1.0, fin=True, espera=0.0), Motor("sacar el seno", 1.5, con=("uso", 0, 0)),
               Motor("deshacer", 2.0, con=("uso", 0, 1), espera=0.0),
               Motor("caer", 1.0, a="quedar", con=("uso", 0, 2), espera=0.0)),
              ((0.0, "aduja-cerca"),), minimo=4.0, sigue=True),
        # De cerca hasta que baja la primera vuelta; y al suelo mientras cae: así el gancho no se queda vacío en el cuadro.
        Plano("vueltas", (), (), ((0.0, "aduja-cae"),), minimo=2.0, sigue=True, empieza=PRIMERA_VUELTA),
        Plano("cuerda-en-el-suelo", (), (), ((0.0, "cuerda-suelo"),), minimo=4.9, silencio=SILENCIO, empieza=("caer", 1.1)),
        Plano("lejos", (Voz("cierre"),), (), ((0.0, "aduja-cae"), (1.0, "almacen-lejos")), minimo=6.0,
              cola=FIN_CAPITULO),
    ),
    # El arroyo. La eslinga de barril en el balde lleno de la orilla: el medio nudo que se abre y baja por el borde
    # (a 4 veces), la cuerda que se tensa desde el puente y engancha el anillo (a velocidad real), el balde que se
    # despega y queda quieto en el aire, y de lejos, la cámara que sube con el balde hasta el puente.
    "balde-del-arroyo": (
        Plano("atar", (Voz("para"), Voz("hace")), (Motor("paso 1", 4.0, a="paso 4", rampa=True),),
              ((0.0, "balde"),), minimo=8.0),
        Plano("por-que", (Voz("por-que"),), (Motor("tensar", 1.0),), ((0.0, "balde-cerca"),), minimo=5.0, cola=0.4),
        Plano("despegar", (Voz("uso"),), (Motor("despegar", 1.0, espera=0.4),), ((0.0, "balde-sube"),), minimo=4.0,
              sigue=True),
        Plano("balde-en-el-aire", (), (), ((0.0, "balde-aire"),), minimo=4.0, silencio=SILENCIO),
        Plano("lejos", (Voz("cierre"),), (Motor("subir", 1.0, espera=0.0),),
              ((0.0, "balde-sube"), (1.0, "puente-lejos")), minimo=6.0, cola=FIN_CAPITULO),
    ),
}

# Los del reel: la primera frase («para») sobre la prueba y de lejos, hasta USO_REEL s después de la voz;
# con «por-que», cuando sin ella no llega a 45 s, su plano va en el medio.
_USO_REEL = 3.0         # guion.USO_REEL
REEL: dict[str, tuple[tuple[Plano, ...], tuple[Plano, ...]]] = {
    "toldo": (
        (Plano("prueba", (Voz("para"),), _VIENTO, ((0.0, "nudo-viento"),), minimo=3.0, sigue=True, pide="viento"),
         Plano("lejos", (), (), ((0.0, "toldo"),), silencio=_USO_REEL, aleja=ALEJA_PLANO, pide="viento")),
        (Plano("prueba", (Voz("para"),), _VIENTO, ((0.0, "nudo-viento"),), minimo=3.0, pide="viento"),
         # Viene del viento: espera con el nudo ya peinado, que es como empieza a tensar.
         Plano("por-que", (Voz("por-que"),), (Motor("peinar", 1.0, fin=True, espera=0.0), Motor("tensar la cumbrera", 1.0)),
               ((0.0, "nudo-cerca"),), minimo=4.8),
         Plano("lejos", (), (Motor("viento", 1.0, espera=0.0, sigue=True),), ((0.0, "toldo"),), silencio=_USO_REEL,
               aleja=ALEJA_PLANO, pide="viento")),
    ),
    "mesa-de-campamento": (
        (Plano("prueba", (Voz("para"),), (Motor("ollas", 1.0, espera=0.1, sigue=True),), ((0.0, "carga"),), minimo=3.0,
               sigue=True, pide="ollas"),
         # Hasta 2 s después de que se apoya la olla grande, la última (a los 7,3 s).
         Plano("lejos", (), (), ((0.0, "cocina"),), minimo=6.4, silencio=_USO_REEL, aleja=ALEJA_PLANO, pide="ollas")),
        (Plano("prueba", (Voz("para"),), (Motor("ollas", 1.0, espera=0.1),), ((0.0, "carga"),), minimo=3.0, pide="ollas"),
         Plano("por-que", (Voz("por-que"),),
               (Motor("paso 3", 1.0, fin=True, espera=0.0), Motor("paso 4", 3.0, a="paso 5", con=("por-que", 0, 1)),
                Motor("paso 6", 2.5, a="apretar", con=("por-que", 1, 0), espera=0.0)), ((0.0, "junta-hueco"),), minimo=8.5),
         Plano("lejos", (), (Motor("ollas", 1.0, fin=True, espera=0.0),), ((0.0, "cocina"),),
               silencio=_USO_REEL, aleja=ALEJA_PLANO, pide="ollas")),
    ),
    "repisa-colgante": (
        (Plano("prueba", (Voz("para"),), (Motor("taza-2", 1.0, a="quieta", espera=0.1, sigue=True),),
               ((0.0, "repisa-media"),), minimo=5.5, sigue=True),
         Plano("lejos", (), (), ((0.0, "cocina-repisa"),), silencio=_USO_REEL, aleja=ALEJA_PLANO)),
        (Plano("repisa", (Voz("para"),), (Motor("colgada", 1.0, fin=True),), ((0.0, "repisa"), (1.0, "repisa-cerca")),
               minimo=5.0),
         Plano("por-que", (Voz("por-que"),), (), ((0.0, "punta"),), minimo=5.0),
         Plano("prueba", (), _CARGA_REPISA, ((0.0, "repisa-media"),), minimo=8.1, silencio=_USO_REEL)),
    ),
}


# Con una prueba más larga que su voz, el tensor se quedaba sin ella (24 dic). El cierre puede empezar hasta medio pulso antes:
# con 2,4 quedan 2 s o más.
LEJOS_REEL = 2.4        # s de la toma de lejos en los reels de los 33, por lo menos


def _reel_33(motor: tuple, prueba: str, cerca: str, lejos: str, pide: str | None = None):
    """Los dos reels de uno de los 33: la prueba con «para» (lo que mueve el motor en ella, con la toma `prueba`) y de
    lejos, callado hasta USO_REEL s después de la voz y LEJOS_REEL s por lo menos; con «por-que», el nudo de cerca, que ya
    carga, en medio. El viento sigue en los planos de después; lo demás termina en la prueba."""
    from dataclasses import replace
    sigue = tuple(replace(m, sigue=True) if k == len(motor) - 1 else m for k, m in enumerate(motor))
    return (
        (Plano("prueba", (Voz("para"),), sigue, ((0.0, prueba),), minimo=3.0, sigue=True, pide=pide),
         Plano("lejos", (), (), ((0.0, lejos),), minimo=LEJOS_REEL, silencio=_USO_REEL, aleja=ALEJA_PLANO, pide=pide)),
        (Plano("prueba", (Voz("para"),), motor, ((0.0, prueba),), minimo=3.0, pide=pide),
         Plano("por-que", (Voz("por-que"),), (), ((0.0, cerca),), minimo=5.0, pide=pide),
         Plano("lejos", (), (), ((0.0, lejos),), minimo=LEJOS_REEL, silencio=_USO_REEL, aleja=ALEJA_PLANO, pide=pide)),
    )


def _corre_y_traba(reel: tuple) -> tuple:
    """El reel corto del tensor ajustable con el nudo de cerca, y la cámara con él, mientras se oye cómo se corre y se traba, y
    después la tienda (Gabriel, 26 dic, con la previa): con la ráfaga en la tela, quedaba diminuto en el borde. El que lleva
    «por-que» ya tiene su toma de cerca."""
    from dataclasses import replace
    prueba, lejos = reel[0]
    return (replace(prueba, motor=(Motor("correr", 1.0, espera=0.1), Motor("tensar", 1.0, espera=0.0, sigue=True)),
                    camara=((0.0, "tensor"), (0.3, "tensor"), (0.75, "tensor-corrido")), minimo=8.5, pide=None), lejos), reel[1]


def _aguanta_y_se_deshace(reel: tuple) -> tuple:
    """El reel corto de la vuelta de braza (Gabriel, 26 dic, con la previa): el atado sube, y su nudo se ve de cerca con «mientras
    tiras, aguanta» y otra vez, ya en el suelo, mientras se deshace, apenas más rápido que en el video para que el reel dure lo
    mismo que antes. De lejos no se veía ninguna de las dos cosas. Los cortes van en la pausa antes de cada frase. El que lleva
    «por-que» no cambia."""
    from dataclasses import replace
    prueba = reel[0][0]
    return (replace(prueba, camara=((0.0, "atado-empieza"),)),
            Plano("aguanta", (), (), ((0.0, "braza-aguanta"),), minimo=2.0, sigue=True, empieza=("subir", 3.0)),
            Plano("deshacer", (), (Motor("deshacer", 4.5, espera=0.0),), ((0.0, "braza-deshace"),), minimo=4.3,
                  silencio=_USO_REEL)), reel[1]


AL_PIE = 1.4            # s: lo que se ve el pie del saco, que se despega del pasto, antes de pasar a su nudo


def _con_todo(planos: tuple, fase: str, corta: float | None = None) -> tuple:
    """Un reel cuyo plano de lejos muestra la escena terminada, sin lo que falta de `fase`. La prueba dura hasta que termina
    su movimiento o, con `corta`, esos segundos."""
    from dataclasses import replace
    return tuple(replace(p, motor=(Motor(fase, 1.0, espera=0.0, fin=True),)) if p.clave == "lejos" else
                 replace(p, motor=tuple(replace(m, sigue=False) for m in p.motor)) if corta is None else
                 replace(p, minimo=max(p.minimo, corta)) for p in planos)


def _al_pie(planos: tuple, pie: str, nudo: str) -> tuple:
    """Un reel con su prueba en dos planos: lo que sube, visto desde su pie, AL_PIE s, y el nudo que lo aguanta, en lo que
    queda del movimiento y de la voz. En el vertical, el nudo y el pasto no caben juntos sin que el nudo quede arriba, donde
    van las tarjetas y los botones de las aplicaciones (Gabriel, 22 dic: la boca del saco, fuera del cuadro)."""
    from dataclasses import replace
    p, m = planos[0], planos[0].motor[-1]
    return (replace(p, motor=(*p.motor[:-1], replace(m, sigue=True)), camara=((0.0, pie),), minimo=m.espera + AL_PIE,
                    sigue=True),
            Plano("nudo-que-sube", (), (), ((0.0, nudo),), minimo=p.minimo, silencio=p.cola, sigue=p.sigue, pide=p.pide),
            *planos[1:])


def _de_cerca(planos: tuple, cerca: str, clave: str, hasta: tuple) -> tuple:
    """Un reel cuya prueba empieza en la toma `cerca` y sigue en la suya, en el plano `clave`, desde `hasta` (`Plano.empieza`)."""
    from dataclasses import replace
    p = planos[0]
    return (replace(p, camara=((0.0, cerca),), sigue=True),
            Plano(clave, (), (), p.camara, minimo=1.0, silencio=None if p.sigue else p.cola, sigue=p.sigue, empieza=hasta, pide=p.pide),
            *planos[1:])


def _al_oirlo(reel: tuple, *cortes: tuple) -> tuple:
    """El reel corto con el nudo de cerca mientras la voz lo nombra (Gabriel, 27 dic): de lejos no se veía. Cada corte es (las
    palabras con las que empieza, su toma), y el último llega hasta el final; sin toma, es el plano de lejos. La voz y la
    duración son las mismas. El que lleva «por-que» ya tiene su toma de cerca."""
    from dataclasses import replace
    prueba, lejos = reel[0]
    planos = [replace(lejos, empieza=dice) if toma is None else
              Plano("de-cerca", (), (), ((0.0, toma),), minimo=1.0, sigue=True, empieza=dice, pide=lejos.pide)
              for dice, toma in cortes]
    planos[-1] = replace(planos[-1], minimo=LEJOS_REEL, silencio=_USO_REEL, sigue=False)
    return (prueba, *planos), reel[1]


def _sube_al_decirlo(reel: tuple) -> tuple:
    """El reel corto de la cabeza de turco (Gabriel, 27 dic): el anillo de cerca, con las puntas por dentro, y sube con «y lo
    subes»; antes subía al empezar y lo que seguía era la tienda de lejos."""
    from dataclasses import replace
    prueba, _ = reel[0]
    return (replace(prueba, motor=(), camara=((0.0, "anillo-abajo-a"), (1.0, "anillo-abajo-b"))),
            Plano("sube", (), (Motor("subir", 1.0, espera=0.0),), ((0.0, "anillo-sube"),), minimo=LEJOS_REEL,
                  silencio=_USO_REEL, empieza="y lo subes")), reel[1]


# Con «por-que», su plano muestra el nudo que ya carga: los firmes tensos, la vuelta sobre su seno, el puño colgado.
_COLGAR_ARGOLLAS = (Motor("colgar", 1.0, espera=0.1), *_VIENTO)
REEL.update({
    "tendedero-de-argollas": _al_oirlo(_reel_33(_COLGAR_ARGOLLAS, "carga", "mariposa-viento", "tendedero-b", "viento"),
                                       ("y aguanta", "mariposa-viento")),
    # De lejos se ve hasta la tierra, y la ropa aparecía en el aire: se corta con toda ya colgada, apenas cuelga la
    # pañoleta; las dos medias van fuera del cuadro de la prueba.
    "tendedero-largo": tuple(_con_todo(r, "ropa", 4.6) for r in _reel_33(
        (Motor("ropa", 1.0, espera=0.1),), "ropa", "margarita-tensa", "largo-lejos")),
    "rama-alta": _reel_33((Motor("lanzar", 1.0, a="cuelga", espera=0.1),), "lanzar", "puno-colgado", "rama-lejos"),
    # La cuerda se tensa hacia la 3 antes de atar las demás (Gabriel, 23 dic).
    "perimetro-de-estacas": tuple(_con_todo(r, "las otras estacas") for r in _reel_33(
        (Motor("tensar", 1.0, espera=0.1),), "perimetro-tenso", "estaca-cerca", "perimetro-lejos")),
    "viento-a-la-estaca": _corre_y_traba(_reel_33(_VIENTO, "viento-tela", "tensor-cerca", "tienda-costado", "viento")),
    "viento-a-la-anilla": _al_oirlo(_reel_33(_VIENTO, "anilla-tensa", "anilla-cerca", "tienda-costado", "viento"),
                                    ("el viento se ancla", "anilla-cerca"), ("y en la estaca", None)),
    "viento-roto": _al_oirlo(_reel_33(_VIENTO, "viento-roto", "pescador-cerca", "tienda-costado", "viento"),
                             ("unes las dos partes", "pescador-cerca")),
    "viento-al-arbol": _reel_33(_VIENTO, "arbol-rafaga", "arbol-cerca", "arbol-lejos", "viento"),
    "linterna-en-la-entrada": _reel_33((Motor("colgar", 1.0, espera=0.1),), "linterna", "palo-cerca", "tienda-lejos"),
    "colchoneta-enrollada": _reel_33((Motor("empujar", 1.0, espera=0.1),), "colchoneta", "colchoneta-arriba",
                                     "colchoneta-lejos"),
    "anillo-de-panoleta": _sube_al_decirlo(_reel_33((Motor("subir", 1.0, espera=0.1),), "panoleta", "anillo-b", "entrada")),
    "driza-en-la-roldana": _reel_33((Motor("correr", 1.0, espera=0.1),), "roldana", "roldana-cerca", "asta-entera"),
    "destorcedor-de-la-bandera": _reel_33((Motor("izar", 1.0, espera=0.1), *_VIENTO), "bandera-driza", "aguja-cerca",
                                          "bandera-aguja", "viento"),
    "driza-en-la-cornamusa": _reel_33(_VIENTO, "bandera-driza", "cornamusa-cerca", "asta-entera", "viento"),
    "asta-de-dos-palos": _reel_33((Motor("izar", 2.0, espera=0.1), *_VIENTO), "asta-medio", "amarres-cerca",
                                  "asta-entera", "viento"),
    # Con la voz de verdad, el reel con «por-que» pide 15,6 s y el viento del toldo dura 15: el toldo espera quieto antes de
    # la primera ráfaga, y no se detiene de golpe al final (23 dic).
    "ojal-del-toldo": _reel_33((Motor("viento", 1.0, sigue=True, espera=0.7),), "esquina-poste", "ojal-cerca",
                               "poste-lejos", "viento"),
    "farol-del-comedor": _reel_33((Motor("colgar", 1.0, espera=0.1),), "mesa-farol", "farol-cerca", "comedor-mesa"),
    "cuerda-del-toldo": _reel_33(_VIENTO, "esquina-c", "escota-cerca", "arbol-c", "viento"),
    "anillo-del-prusik": _al_oirlo(_reel_33(_VIENTO, "esquina-a", "anillo-viento", "toldo-a", "viento"),
                                   ("firme", "anillo-viento")),
    "esquina-en-la-cumbrera": _reel_33(_VIENTO, "esquina-a", "prusik-cerca", "toldo-a", "viento"),
    "cumbrera-tensa": _reel_33((Motor("paso 6", 1.0, espera=0.1), *_VIENTO), "cumbrera-b", "tensor-b-cerca", "toldo-b",
                               "viento"),
    "punta-por-el-ojal": _reel_33((Motor("pasar", 1.0, espera=0.1),), "ojal-algodon", "algodon-cerca", "algodon"),
    "tronco-levantado": _reel_33((Motor("levantar", 1.0, espera=0.1),), "tronco-sube", "espanol-arriba", "rama-lejos"),
    "atado-de-lena": _aguanta_y_se_deshace(_reel_33((Motor("subir", 1.0, espera=0.1),), "atado-sube", "braza-arriba",
                                                    "lena-oeste")),
    "tronco-entre-varios": _reel_33((Motor("arrastrar", 1.0, espera=0.1),), "arneses-tiran", "arnes-cerca",
                                    "lena-sur"),
    "tronco-disparejo": _reel_33((Motor("arrastrar", 1.0, espera=0.1),), "silla-tira", "silla-cerca", "lena-norte"),
    "lona-de-la-lena": _reel_33(_VIENTO, "lona-viento", "poste-cerca", "pila-lona", "viento"),
    "tripode-del-fogon": _reel_33((Motor("llenar", 1.0, espera=0.1),), "tripode", "amarre-cerca", "fogon-lejos"),
    "diagonales-de-la-mesa": _al_oirlo(_reel_33((Motor("ollas", 1.0, espera=0.1),), "mesa-diagonal", "diagonal-cerca",
                                                "mesa-lejos"), ("se unen", "diagonal-cerca")),
    "balde-en-el-poste": _al_oirlo(_reel_33((Motor("llenar", 1.0, espera=0.1),), "balde-colgado", "poste-balde-cerca",
                                            "balde-lejos"), ("el ballestrinque doble", "poste-balde-cerca"), ("con él", None)),
    "saco-de-arroz": tuple(_al_pie(r, "saco-pie", "saco-nudo") for r in _reel_33(
        (Motor("levantar", 1.0, espera=0.1),), "saco-sube-cerca", "saco-cerca", "saco-lejos")),
    "cuerda-en-el-gancho": tuple(_de_cerca(r, "aduja-cerca", "vueltas", PRIMERA_VUELTA) for r in _reel_33(
        (Motor("sacar el seno", 1.5, espera=0.1), Motor("deshacer", 2.0, espera=0.0),
         Motor("caer", 1.0, a="quedar", espera=0.0)), "aduja-cae", "cuerda-suelo", "almacen-lejos")),
    "balde-del-arroyo": _reel_33((Motor("despegar", 1.0, espera=0.1),), "balde-sube", "balde-aire", "puente-lejos"),
})


# El lugar de cada escena de los 33 (nudos/lugares.py). Los de los pilotos están en utileria.LUGAR_DE, por nudo.
LUGAR = {"tendedero-de-argollas": "arboles", "tendedero-largo": "arboles", "rama-alta": "arboles",
         **dict.fromkeys(("perimetro-de-estacas", "viento-a-la-estaca", "viento-a-la-anilla", "viento-roto",
                          "viento-al-arbol", "linterna-en-la-entrada", "colchoneta-enrollada", "anillo-de-panoleta"),
                         "tienda"),
         **dict.fromkeys(("driza-en-la-roldana", "destorcedor-de-la-bandera", "driza-en-la-cornamusa",
                          "asta-de-dos-palos"), "asta"),
         **dict.fromkeys(("ojal-del-toldo", "farol-del-comedor", "cuerda-del-toldo", "anillo-del-prusik",
                          "esquina-en-la-cumbrera", "cumbrera-tensa", "punta-por-el-ojal"), "comedor"),
         **dict.fromkeys(("tronco-levantado", "atado-de-lena", "tronco-entre-varios", "tronco-disparejo",
                          "lona-de-la-lena"), "lena"),
         "tripode-del-fogon": "fogon",
         **dict.fromkeys(("diagonales-de-la-mesa", "balde-en-el-poste", "saco-de-arroz"), "cocina"),
         "cuerda-en-el-gancho": "almacen", "balde-del-arroyo": "arroyo"}

# Lo que el motor todavía no tiene de cada escena, dicho como lo muestra la tarjeta del hueco.
PIDE = {"viento": "Pendiente: el viento que tira de la cuerda, con el motor",
        "ollas": "Pendiente: las ollas que bajan una tras otra, con la mesa cargada"}


# --------------------------------------------------------------------------
# Las fases del motor
# --------------------------------------------------------------------------
def fase(ap: dict, nombre: str) -> tuple[int, int] | None:
    """[desde, hasta] de una fase en los cuadros de la escena: las de la escena y, en la mesa, los pasos
    del amarre de la pata explicada (que empieza en el primer cuadro)."""
    f = ap["fases"].get(nombre)
    if f is None:
        f = (ap.get("medidas") or {}).get("pasos_amarre", {}).get(nombre)
    return None if f is None else (int(f[0]), int(f[1]))


def _tramo(ap: dict, m: Motor) -> tuple | None:
    """(nombre, cuadro inicial, cuadro final, velocidad, rampa) de un pedazo del motor, o None si la escena
    no tiene alguna de sus fases."""
    de, a = fase(ap, m.de), fase(ap, m.a or m.de)
    if de is None or a is None:
        return None
    f0, f1 = de[0] + m.segundo, a[1]
    # Entre una fase y la siguiente puede haber un rato quieto: «colocar el toldo» empieza donde termina
    # «tensar la cumbrera», que es lo que se ve al cortar.
    return (m.de, f1 if m.fin else f0, f1, m.vel, m.rampa)


def dura(seg: tuple) -> float:
    return (seg[2] - seg[1]) / FPS_MOTOR / seg[3]


def rapida(x: float) -> float:
    """La cámara rápida, más lenta al empezar y al terminar (montaje._rapida)."""
    from .montaje import _rapida
    return _rapida(x)


def motor_en(segmentos: list, tau: float) -> tuple[int, str]:
    """El cuadro del motor (y su fase) que se ve en el instante tau: dentro de una fase, a su velocidad (la
    cámara rápida, más lenta en las puntas); entre dos, quieto en el último de la anterior; antes de la
    primera, en su primer cuadro."""
    if not segmentos:
        return 0, "pausa"
    t_ini, s_ini = segmentos[0]
    if tau < t_ini:
        return int(s_ini[1]), "pausa"
    for t_s, (nombre, f0, f1, vel, rampa) in reversed(segmentos):
        if tau >= t_s:
            d = (f1 - f0) / FPS_MOTOR / vel
            u = min((tau - t_s) / d, 1.0) if d > 0 else 1.0
            if u >= 1.0:
                return int(f1), "pausa"
            u = rapida(u) if rampa else u
            # Los medios, siempre hacia arriba: `round` los lleva al par, y un tramo que empieza a mitad de cuadro
            # repetía uno y se saltaba el siguiente (1784, 1784, 1786, 1786: el saco subía a tirones, 23 dic).
            return math.floor(f0 + (f1 - f0) * u + 0.5 + 1e-6), nombre
    return int(s_ini[1]), "pausa"


def cuando(segmentos: list, cuadro: int) -> float | None:
    """El instante en que los segmentos llegan a un cuadro del motor, o None si no llegan."""
    for t_s, (_, f0, f1, vel, rampa) in segmentos:
        if f0 <= cuadro <= f1 and f1 > f0:
            u = (cuadro - f0) / (f1 - f0)
            if rampa:
                lo, hi = 0.0, 1.0
                for _ in range(40):
                    m = (lo + hi) / 2
                    lo, hi = (m, hi) if rapida(m) < u else (lo, m)
                u = (lo + hi) / 2
            return t_s + u * (f1 - f0) / FPS_MOTOR / vel
    return None


def _lo_que_mueve(cuadros: list) -> float:
    """Lo más que un punto de una cuerda se aparta de su primer cuadro, sin los que todavía no se ven."""
    P = np.asarray(cuadros, float)
    if not len(P):
        return 0.0
    d = np.abs(P - P[0])
    return float(d[np.isfinite(d)].max(initial=0.0))


def _se_mueve(ap: dict, ks) -> float:
    """Lo más que se mueve en los cuadros `ks` una cuerda de la escena: la del nudo o las demás."""
    otras = (ap.get("cuerdas") or {}).values()
    return max(_lo_que_mueve([ap["X"][k] for k in ks]),
               *(_lo_que_mueve([c["pos"][k - int(c["desde"])] for k in ks if 0 <= k - int(c["desde"]) < len(c["pos"])])
                 for c in otras), 0.0)


def falta(ap: dict, pide: str | None, hasta: float | None = None) -> bool:
    """Si al motor le falta lo que pide un plano: que el viento mueva la cuerda y dure hasta `hasta` s de
    la fase, o que las ollas bajen una tras otra. En una de los 33 puede mover otra cuerda de la escena y no la del
    nudo, que está quieta en su anilla (la línea de la tienda, en la liberación). Y si la ráfaga termina quieta,
    puede durar menos: lo que falta es su último cuadro, y no se ve que se detuvo."""
    if pide == "viento":
        f = fase(ap, "viento")
        if f is None:
            return True
        if _se_mueve(ap, range(f[0], f[1] + 1, 15)) < QUIETO_MOTOR:
            return True
        corto = hasta is not None and (f[1] - f[0]) / FPS_MOTOR < hasta - 0.5
        return corto and _se_mueve(ap, range(max(f[0], f[1] - int(FPS_MOTOR)), f[1] + 1, 5)) > TERMINA_QUIETO
    if pide == "ollas":
        f = fase(ap, "ollas")
        return f is None or (f[1] - f[0]) / FPS_MOTOR < OLLAS_MIN
    return False


# --------------------------------------------------------------------------
# El horario
# --------------------------------------------------------------------------
@dataclass
class EnTiempo:
    """Un plano puesto en el video: [desde, hasta) en s, los instantes de sus tomas y lo que le falta."""
    clave: str
    desde: float
    hasta: float
    camara: list
    aleja: float = 0.0
    pendiente: str | None = None


@dataclass
class Horario:
    """«En la práctica» puesta en el tiempo: sus planos, los pedazos del motor (cuándo y cuál), las
    locuciones (cuándo, la clave de su parte y la locución), cuándo termina y cuándo calla la voz."""
    planos: list
    segmentos: list
    frases: list
    fin: float
    ultima_voz: float

    @property
    def real(self) -> list[tuple[float, float]]:
        """Los ratos en que el motor se mueve a velocidad real: ahí suena su foley. La cámara rápida no:
        sería un chorro de roces."""
        out = []
        for k, (t, s) in enumerate(self.segmentos):
            fin = t + dura(s)
            if k + 1 < len(self.segmentos):
                fin = min(fin, self.segmentos[k + 1][0])
            if s[3] <= 1.0 and fin > t:
                out.append((t, fin))
        return out


def _planos_de(escena: str, ideas) -> tuple[Plano, ...]:
    """Los planos de una escena, o uno solo con toda la voz si todavía no los tiene (los 33) o si su voz es
    un solo texto."""
    if escena in PLANOS and "aplicacion" not in ideas:
        return PLANOS[escena]
    return (Plano("todo", tuple(Voz(i) for i in ideas), (), (), cola=FIN_CAPITULO),)


def ideas_de(voces: dict) -> dict:
    """Las locuciones de «En la práctica» por idea, de las de todo el video (`aplicacion-<idea>`, o
    `aplicacion` si la voz es un solo texto)."""
    return {("aplicacion" if c == "aplicacion" else c.removeprefix("aplicacion-")): L for c, L in voces.items()
            if c == "aplicacion" or c.startswith("aplicacion-")}


def horario(escena: str, ap: dict | None, voces: dict, t0: float, planos=None, primera: float | None = None) -> Horario:
    """Cuándo va cada plano de «En la práctica», cada pedazo del motor y cada locución. `voces` son las de
    sus ideas (`ideas_de`); `t0`, el comienzo del primer plano, y `primera`, cuándo empieza la voz (sin
    decirlo, VOZ_PLANO s después). Un plano no termina antes que su voz (más `cola`), que su movimiento ni
    que su `minimo`; sin los cuadros del motor, solo cuentan la voz y el mínimo."""
    from .montaje import _clausula, _fin_palabras, frases
    planos = planos if planos is not None else _planos_de(escena, list(voces))
    partes = {i: frases(L) for i, L in voces.items()}
    clave = lambda i: "aplicacion" if i == "aplicacion" else f"aplicacion-{i}"   # noqa: E731
    dichas: dict = {}        # (idea, frase) → (cuándo, la locución)
    salida: list = []
    segs: list = []
    hechos: list[EnTiempo] = []
    fin_voz = (primera if primera is not None else t0 + VOZ_PLANO) - ENTRE_IDEAS
    t = t0
    anda = t0               # hasta cuándo se mueve el motor de los planos de antes

    def decir(idea: str, k: int | None, ini: float) -> None:
        nonlocal fin_voz
        L = voces[idea] if k is None else partes[idea][k]
        salida.append((round(ini, 4), clave(idea), L))
        if k is None:
            x = 0.0
            for j, f in enumerate(partes[idea]):
                dichas[(idea, j)] = (ini + x, f)
                x += float(f.segundos)
        else:
            dichas[(idea, k)] = (ini, L)
        fin_voz = ini + _fin_palabras(L)

    def palabra(con) -> float | None:
        """Cuándo empieza la cláusula de una frase ya puesta."""
        idea, k, c = con
        if (idea, k) not in dichas:
            return None
        ini, f = dichas[(idea, k)]
        return ini + _clausula(f, c)

    def llega(con) -> float | None:
        """Cuándo llega el motor a lo que espera una voz (`Voz.con`), o None si la escena no tiene esa fase."""
        nombre, s = con if isinstance(con, tuple) else (con, 0.0)
        f = fase(ap, nombre)
        return cuando(segs, min(f[0] + int(round(s * FPS_MOTOR)), f[1])) if f is not None else None

    def corte(p: Plano | None) -> float | None:
        """Cuándo llega el motor a donde empieza el plano (`Plano.empieza`), si lo dice y la escena tiene esa fase, o la voz a
        esas palabras."""
        if p is not None and isinstance(p.empieza, str):
            return _al_decir(dichas, p.empieza) - CON_LA_VOZ
        f = fase(ap, p.empieza[0]) if p is not None and p.empieza is not None and ap is not None else None
        return cuando(segs, f[0] + int(round(p.empieza[1] * FPS_MOTOR))) if f is not None else None

    for p, otro in zip(planos, (*planos[1:], None)):
        a = t
        voces_p = [v for v in p.voces if v.idea in voces and (v.frase is None or v.frase < len(partes[v.idea]))]
        for v in voces_p:
            if v.con is None or ap is None:
                decir(v.idea, v.frase, max(fin_voz + ENTRE_IDEAS, a + VOZ_PLANO))
        cur = espera_a = max(a, anda) if p.empieza is not None else a
        for m in p.motor:
            s = _tramo(ap, m) if ap is not None else None
            if s is None:
                continue
            ini = max(cur, a + m.espera)
            tv = palabra(m.con) if m.con is not None else None
            if tv is not None:
                ini = max(ini, tv - CON_LA_VOZ)
            segs.append((ini, s))
            cur = ini + (0.0 if m.sigue else dura(s))
            espera_a = max(espera_a, cur)
        for v in voces_p:
            if v.con is not None and ap is not None:
                x = llega(v.con)
                decir(v.idea, v.frase, max(fin_voz + ENTRE_IDEAS, a + VOZ_PLANO, x if x is not None else a))
        fin = max(a + p.minimo, espera_a + (0.1 if espera_a > a else 0.0))
        if voces_p and not p.sigue:
            fin = max(fin, fin_voz + p.cola)
        if p.silencio is not None:
            fin = max(fin, fin_voz + p.silencio)
        c = corte(otro)
        if c is not None and c > a:
            fin = c
        anda = espera_a
        instantes = _instantes(p, a, fin, palabra, espera_a)
        fin = max(fin, max((x for x, _ in instantes), default=a))
        hechos.append(EnTiempo(p.clave, round(a, 4), round(fin, 4), instantes, p.aleja))
        t = fin
    # Hasta dónde del viento se ve: en el reel con «por-que» empieza dos veces.
    hasta = [*(x for x, _ in segs[1:]), hechos[-1].hasta]
    sopla = max((b - a for (a, s), b in zip(segs, hasta) if s[0] == "viento"), default=None)
    for e, p in zip(hechos, planos):
        if p.pide is not None and ap is not None and falta(ap, p.pide, sopla):
            e.pendiente = PIDE[p.pide]
    return Horario(hechos, segs, salida, hechos[-1].hasta, fin_voz)


def _al_decir(dichas: dict, texto: str) -> float:
    """Cuándo empieza la voz a decir `texto`, unas palabras seguidas de una de las frases ya puestas."""
    from .voz import _clave
    busca = [_clave(w) for w in texto.split()]
    for ini, f in dichas.values():
        ps = [_clave(w.texto) for w in f.palabras]
        for i in range(len(ps) - len(busca) + 1):
            if ps[i:i + len(busca)] == busca:
                return ini + float(f.palabras[i].inicio)
    raise ValueError(f"La voz de «En la práctica» no dice «{texto}», donde empieza un plano: cámbialo en nudos/planos.py.")


def _instantes(p: Plano, a: float, b: float, palabra, quieto: float) -> list[tuple[float, str]]:
    """Las tomas del plano con su instante: una parte del plano o, con una cláusula de la voz, dos: la de
    antes cuando empieza a decirla y la nueva ABRIR s después. Ese movimiento no empieza hasta que termina
    lo que mueve el motor (`quieto`), menos ANTES_DE_QUIETO s: la cámara no se va del nudo que se ata."""
    out: list[tuple[float, str]] = []
    for cuando_, toma in p.camara:
        if isinstance(cuando_, tuple):
            tv = palabra(cuando_)
            tv = max(b - ABRIR if tv is None else tv, quieto - ANTES_DE_QUIETO, a, *(x for x, _ in out[-1:]))
            if out:
                out.append((tv, out[-1][1]))
            out.append((tv + ABRIR, toma))
        else:
            out.append((a + cuando_ * (b - a), toma))
    return out


# --------------------------------------------------------------------------
# Las tomas
# --------------------------------------------------------------------------
# Cada toma mira a un punto desde una distancia: con el sol detrás, girada (`cerca`, como en la utilería),
# o desde un lugar (`pos`). `alto` es lo que más lejos va en el reel, que es angosto: la toma se compuso
# para el horizontal, y en el vertical se aleja para que quepa lo mismo a lo ancho.
FOV = 34.0
TOMAS = {
    "comedor": {
        # La del nudo es la de la utilería, a 68 d y no a 95 (el nudo se veía chico); la de tensar, a 42.
        "nudo": {"mira": (-318.0, 0.0, 236.0), "dist": 68.4, "elev": 10.0, "giro": 40.0, "alto": 1.25},
        "nudo-cerca": {"mira": (-309.0, 0.0, 238.0), "dist": 42.0, "elev": 12.0, "giro": 34.0, "alto": 1.25},
        "gaza": {"mira": (-327.0, 2.0, 237.0), "dist": 70.0, "elev": 14.0, "giro": 62.0, "alto": 1.25},
        "cumbrera": {"mira": (-280.0, 0.0, 234.0), "dist": 259.0, "elev": 12.0, "giro": 70.0, "alto": 1.4},
        "toldo": {"mira": (-30.0, 30.0, 170.0), "pos": (-780.0, 661.0, 212.0), "alto": 1.7},
        "lona": {"mira": (-40.0, 30.0, 186.0), "pos": (-455.0, 470.0, 112.0), "alto": 1.7},
        # La de «lona» 2,1 s antes: con lo que gira y se aleja en su plano, termina donde «lona» empieza.
        "lona-tensa": {"mira": (-40.0, 30.0, 186.0), "pos": (-443.3, 467.13, 113.23), "alto": 1.7},
        # Con el viento la cumbrera cede y el nudo queda unos 6 d más abajo. Empieza con la esquina de la lona
        # que tira del anillo y se acerca al nudo, como en las previas del viento (Gabriel, 30 nov).
        "esquina-viento": {"mira": (-297.0, -1.0, 231.5), "pos": (-266.3, 80.5, 254.5), "alto": 1.3},
        "nudo-viento": {"mira": (-310.5, -1.0, 231.0), "pos": (-291.7, 48.9, 246.1), "alto": 1.3},
        "comedor": {"mira": (-20.0, 20.0, 160.0), "pos": (-900.0, 790.0, 225.0), "alto": 1.7},
        # Las de los otros siete nudos del comedor (nudos/lugares.py, `comedor`), con el sol de +y. El toldo es un rombo:
        # sus esquinas, en la cumbrera hacia A (−265, 0) y hacia B (265, 0), hacia el poste (0, −240) y hacia el árbol C
        # (0, 240), a 1,4 m.
        # El ocho doble y el farol, sobre la mesa (en el centro).
        # El atado del video tiene la gaza más larga que la copia del lugar, y su nudo queda más arriba: las dos lo miran a él
        # (Gabriel, 24 dic).
        "farol": {"mira": (0.0, 0.0, 148.0), "pos": (92.0, 60.0, 160.0), "alto": 1.3},
        "farol-cerca": {"mira": (0.0, 0.0, 159.0), "pos": (35.0, 47.5, 165.25), "alto": 1.3},
        # «mesa-farol» y «comedor-mesa», desde el lado del árbol B y más abajo: desde el del árbol C, la lona tapaba el nudo al
        # colgar el farol, y el nudo y el farol de lejos (24 dic; propuesta, falta que Gabriel la vea).
        "mesa-farol": {"mira": (0.0, 0.0, 122.0), "pos": (226.0, 82.0, 130.0), "alto": 1.5},
        "comedor-mesa": {"mira": (0.0, 0.0, 122.0), "pos": (437.0, 125.0, 132.0), "alto": 1.6, "lado": (0.94, 0.342, 0.03)},
        # El nudo simple en el ojal de la esquina del poste. Desde arriba (Gabriel, 21 dic: de canto no se leían el lazo
        # ni los cruces), con el firme hacia arriba a la izquierda, casi como en la ficha.
        "ojal": {"mira": (3.0, -228.0, 138.0), "pos": (24.0, -210.5, 202.4), "alto": 1.3,
                 "desde_arriba": True},
        # «ojal-cerca» se abrió (Gabriel, 21 dic: el toldo se mueve): con el viento, el ojal sube 40 d y se corre 22, y
        # el nudo cabe entero en todo el viento, también en el reel.
        "ojal-cerca": {"mira": (-7.0, -236.0, 163.0), "pos": (86.0, -255.0, 174.0), "alto": 1.8},
        # En el vertical, estas tres miran entre el ojal y el poste para que entren los dos: se ve de dónde se jala la cuerda y
        # a dónde quedó amarrada (Gabriel, 23 dic: «Sí, la propuesta»).
        "esquina-poste": {"mira": (0.0, -320.0, 110.0), "angosto": (-5.0, -325.0, 112.0),
                          "pos": (230.0, -200.0, 190.0), "lado": (160.0, -180.0, 100.0), "alto": 1.8},
        # El nudo del poste, que se ata con la cuerda ya tensa (Gabriel, 23 dic): del mismo lado que «esquina-poste».
        "poste-nudo": {"mira": (-2.0, -415.0, 90.0), "pos": (78.0, -388.0, 112.0), "alto": 1.4},
        # De lejos, desde arriba y del lado del poste, hacia donde baja la lona: desde +y quedaba de canto y casi
        # no se veía (Gabriel, 21 dic). «esquina-alta» es donde empieza ese plano.
        "esquina-alta": {"mira": (0.0, -290.0, 125.0), "pos": (200.0, -370.0, 300.0), "alto": 1.6,
                         "angosto": (-5.0, -328.0, 111.0), "lado": (200.0, -200.0, 190.0)},
        "poste-lejos": {"mira": (0.0, -280.0, 110.0), "pos": (340.0, -480.0, 390.0), "alto": 1.6,
                        "angosto": (-5.0, -325.0, 110.0)},
        # La vuelta de escota, en la cuerda de la esquina del árbol C.
        "escota": {"mira": (40.3, 343.1, 109.5), "pos": (-47.5, 376.9, 122.7), "alto": 1.3, "acerca_ancho": LLEGA},
        "escota-cerca": {"mira": (40.3, 343.1, 109.5), "pos": (-12.0, 363.0, 116.0), "alto": 1.3},
        "esquina-c": {"mira": (30.0, 300.0, 120.0), "pos": (-160.0, 420.0, 170.0), "angosto": (22.0, 297.0, 121.0), "alto": 2.5},
        "arbol-c": {"mira": (40.0, 250.0, 130.0), "pos": (-330.0, 700.0, 220.0), "alto": 1.6},
        # El prusik de la esquina de A, a 25 cm de ella en la cumbrera (x = −292), y su anillo con el pescador doble. En
        # «prusik-cerca», el nudo cabe entero quieto y con el viento, que lo baja 7 d, también en el reel; en «anillo», el
        # pescador doble va en el medio y el prusik, entero, a un lado.
        "prusik": {"mira": (-276.0, 0.0, 237.0), "pos": (-306.8, 58.1, 260.9), "angosto": (-278.0, 0.0, 237.0), "alto": 1.55},
        "prusik-cerca": {"mira": (-289.0, 0.0, 234.5), "pos": (-305.0, 30.0, 245.5), "alto": 1.3},
        # En el vertical, los dos nudos del anillo mientras se atan (Gabriel, 24 dic: «Apruebo»).
        "anillo": {"mira": (-278.0, 0.0, 236.0), "pos": (-298.0, 40.0, 250.0), "angosto": (-275.5, 0.0, 236.0), "alto": 1.3},
        "anillo-cerca": {"mira": (-270.0, 0.0, 236.0), "pos": (-280.0, 22.0, 243.0), "alto": 1.3},
        # Con el viento, que baja la cumbrera: en «anillo-cerca» el nudo salía del cuadro por abajo (Gabriel, 24 dic).
        "anillo-viento": {"mira": (-270.5, 1.5, 229.0), "pos": (-280.5, 23.5, 236.0), "alto": 1.65},
        "esquina-a": {"mira": (-265.0, 0.0, 225.0), "pos": (-240.0, 230.0, 250.0), "alto": 1.5},
        # El toldo de lejos, desde cada lado de la cumbrera: más cerca que «toldo», para que la cámara no se aleje de
        # golpe desde una esquina.
        "toldo-a": {"mira": (-80.0, 20.0, 170.0), "pos": (-360.0, 520.0, 215.0), "angosto": (-190.0, 20.0, 180.0), "alto": 1.6},
        "toldo-b": {"mira": (80.0, 20.0, 170.0), "pos": (330.0, 530.0, 215.0), "alto": 1.6},
        # El tensor en el árbol B, a 60 cm del tronco.
        "tensor-b": {"mira": (341.0, 0.0, 226.0), "pos": (301.0, 146.0, 248.0), "angosto": (322.0, 0.0, 222.0), "alto": 1.3},
        "tensor-b-cerca": {"mira": (355.0, 0.0, 226.0), "pos": (319.0, 118.0, 243.0), "angosto": (347.0, 0.0, 224.0), "alto": 2.3,
                           "lado": (-0.72, 0.66, 0.2)},
        "cumbrera-b": {"mira": (300.0, 0.0, 225.0), "pos": (150.0, 330.0, 240.0), "angosto": (322.0, 0.0, 225.0), "alto": 1.8,
                       "lado": (-0.1, 1.0, 0.05)},
        # La cuerda de algodón con su refuerzo, junto al ojal 7 de la lona. El ojal, con la lona relajada, queda a
        # unos 1,5 m, y la punta con su refuerzo cuelga unos 15 d más abajo: el foco del lugar (175) es el del toldo
        # sin relajar.
        "algodon": {"mira": (-134.0, 123.0, 142.0), "pos": (-120.0, 188.0, 150.0), "alto": 1.3, "acerca_ancho": LLEGA},
        # Con el ojal y la punta enteros, también en el vertical (Gabriel, 24 dic).
        "algodon-cerca": {"mira": (-134.0, 123.0, 142.0), "pos": (-127.0, 154.0, 146.0), "alto": 1.9,
                          "angosto": (-130.2, 120.0, 143.5)},
        # La misma toma, con el foco en la punta que ya cuelga del borde, 25 d más atrás que en la mano: el refuerzo salía borroso.
        "algodon-cuelga": {"mira": (-139.54, 98.45, 138.83), "pos": (-127.0, 154.0, 146.0), "alto": 1.9},
        "ojal-algodon": {"mira": (-129.5, 99.0, 137.5), "pos": (-113.0, 158.0, 150.5), "alto": 1.5,
                         "angosto": (-134.0, 103.5, 138.0)},
    },
    "cocina": {
        # La junta de la pata explicada, acostada: su `mira` la da el cuadro (`_mira_junta`).
        "junta": {"junta": (0.0, 0.0, 2.0), "dist": 80.0, "elev": 28.0, "giro": 30.0, "alto": 1.25},
        "junta-cerca": {"junta": (0.0, 0.0, 2.0), "dist": 62.0, "elev": 30.0, "giro": 22.0, "alto": 1.25},
        "junta-hueco": {"junta": (0.0, 0.0, 2.5), "dist": 58.0, "elev": 20.0, "giro": 48.0, "alto": 1.25},
        "costado": {"mira": (-8.0, 0.0, 44.0), "pos": (-205.0, 215.0, 118.0), "alto": 1.7},
        # Con el sol detrás, como el costado: de frente a él la mesa se veía negra (los cuadros clave, 30 nov).
        "mesa": {"mira": (85.0, -20.0, 45.0), "pos": (-365.0, 275.0, 205.0), "alto": 1.5},
        # Con el sol detrás y por la esquina de la pata 3, entre la mesa y la repisa (y = 235). Cabe la olla
        # grande entera, que con su tapa llega a z = 141.
        "carga": {"mira": (-38.0, 24.0, 96.0), "pos": (-98.0, 118.0, 102.0), "alto": 1.6},
        "debajo": {"mira": (-62.0, 46.0, 88.0), "pos": (-90.0, 110.0, 77.0), "alto": 1.4},
        "debajo-cerca": {"mira": (-63.0, 46.0, 88.0), "pos": (-88.0, 103.0, 79.0), "alto": 1.4},
        "esquina": {"mira": (-40.0, 24.0, 95.0), "pos": (-107.0, 130.0, 106.0), "alto": 1.3},
        "cocina": {"mira": (-6.0, 24.0, 66.0), "pos": (-325.0, 275.0, 168.0), "alto": 1.6},
        # La repisa: en la punta derecha, donde el firme sube por delante (−y) y el chicote por detrás.
        # `tabla`: desde el centro de la tabla colgada, que T22c baja a 48 cm del palo; `palo`, desde el suyo.
        # El sol viene de +y y de −x: desde −y la cuerda, que es negra, se veía como una silueta (los cuadros
        # clave, 30 nov). Van del lado del sol, por la punta derecha, con la mesa a la izquierda y no detrás; la
        # de «por delante», desde adentro, con la luz de lado.
        "repisa": {"tabla": (0.0, 0.0, 20.0), "pos": (205.0, 150.0, 42.0), "alto": 2.0},
        "repisa-cerca": {"tabla": (30.0, 0.0, 18.0), "pos": (150.0, 105.0, 28.0), "alto": 1.9},
        "delante": {"tabla": (52.0, 0.0, 9.0), "pos": (-20.0, -85.0, 20.0), "alto": 1.25},
        "adentro": {"tabla": (54.0, 0.0, 9.0), "pos": (-14.0, -6.0, 24.0), "alto": 1.25},
        "atras": {"tabla": (52.0, 0.0, 10.0), "pos": (112.0, 52.0, 8.0), "alto": 1.25},
        "arriba": {"palo": (54.0, 0.0, -9.0), "pos": (100.0, 70.0, -31.0), "alto": 1.25},
        "punta": {"tabla": (53.0, 0.0, 12.0), "pos": (104.0, 48.0, 22.0), "alto": 1.25},
        "repisa-media": {"tabla": (4.0, 0.0, 16.0), "pos": (170.0, 130.0, 34.0), "alto": 2.4},
        # La repisa y, a la izquierda, la mesa con sus ollas.
        "cocina-repisa": {"tabla": (-6.0, 0.0, 40.0), "pos": (355.0, 240.0, 85.0), "alto": 1.6},
        # Las de los 33 (nudos/lugares.py, `cocina`; el sol viene de −x +y). El cruce de las diagonales, en el lado
        # corto de las patas 1 y 3: «diagonal» es la del lugar aprobado.
        "diagonal": {"mira": (-60.5, 0.0, 38.0), "pos": (-224.3, 10.3, 55.2), "alto": 1.3},
        "diagonal-cerca": {"mira": (-60.5, 0.0, 38.0), "pos": (-150.0, 30.0, 52.0), "alto": 1.3},
        "mesa-diagonal": {"mira": (-30.0, 5.0, 65.0), "pos": (-300.0, 125.0, 145.0), "alto": 1.5},
        "mesa-lejos": {"mira": (-20.0, 10.0, 60.0), "pos": (-470.0, 120.0, 190.0), "alto": 1.6},
        # El ballestrinque doble no está en el lugar (lo ata el motor): va en el poste 1 de la repisa, a 1 m, sobre
        # el balde.
        # Al principio, más lejos, para que quepa el lazo de cada vuelta; la cola que espera se puede salir (la gestora,
        # 22 dic: que el nudo se lea en el teléfono).
        "poste-balde": {"mira": (-87.5, 235.0, 100.0), "dist": 75.0, "elev": 8.0, "giro": -25.0, "alto": 1.3,
                        "acerca_ancho": (1.39, 6.7, 9.2), "acerca": (1.4, 13.6, 15.2)},
        "poste-balde-cerca": {"mira": (-87.5, 235.0, 100.0), "dist": 50.0, "elev": 8.0, "giro": -25.0,
                              "alto": 1.3},
        # En el horizontal, más abajo y más lejos: el fondo del balde colgado se salía del cuadro.
        "balde-colgado": {"mira": (-92.0, 232.0, 68.0), "ancho": (-92.0, 232.0, 52.0), "dist": 240.0, "elev": 8.0,
                          "giro": -25.0, "alto": 1.375},
        "balde-lejos": {"mira": (-70.0, 190.0, 70.0), "dist": 470.0, "elev": 13.0, "giro": -25.0, "alto": 1.6},
        # El constrictor en la boca del saco: «saco» es la del lugar aprobado.
        "saco": {"mira": (-140.0, 160.0, 44.0), "pos": (-161.0, 202.3, 52.3), "alto": 1.4},
        # Las demás, desde −x: desde +y el balde quedaba delante y el bidón llenaba medio cuadro.
        "saco-cerca": {"mira": (-140.0, 160.0, 44.0), "pos": (-158.0, 181.5, 49.0), "alto": 1.3},
        "saco-sube": {"mira": (-140.0, 160.0, 38.0), "pos": (-295.0, 238.0, 95.0), "alto": 1.5},
        # La subida (Gabriel, 22 dic: «B, más cerca»), sin la boca del saco en ningún cuadro: en el horizontal, el nudo
        # arriba y el pasto abajo, y la cámara sube con el saco (`escenas33/saco.siguiendo`). El vertical va en dos: el pie
        # del saco, con la cámara quieta, y el nudo.
        "saco-sube-cerca": {"mira": (-140.0, 160.0, 20.1), "pos": (-222.1, 201.3, 39.6), "alto": 1.0},
        "saco-pie": {"mira": (-140.0, 160.0, 11.7), "pos": (-233.3, 207.0, 30.1), "alto": 1.0},
        "saco-nudo": {"mira": (-140.0, 160.0, 41.2), "pos": (-162.7, 171.4, 46.6), "alto": 1.0},
        "saco-lejos": {"mira": (-120.0, 140.0, 60.0), "pos": (-420.0, 300.0, 160.0), "alto": 1.6},
    },
    "arboles": {
        # Las del lugar aprobado (nudos/lugares.py, `arboles`), con el sol detrás: del lado de +y. El tendedero de
        # argollas va de A (x = −500) a B (x = 0) a 1,7 m; la mariposa del medio, la de la taza, en x = −250, y la del
        # farol, en −125.
        "mariposa": {"mira": (-250.0, 0.0, 186.0), "pos": (-268.0, 64.0, 192.0), "alto": 1.3},
        "mariposa-cerca": {"mira": (-250.0, 0.0, 191.0), "pos": (-236.0, 44.0, 197.0), "alto": 1.3},
        # «argollas» y «carga», más lejos en el vertical; y «farol-viento», un poco más arriba, con la mariposa entera (Gabriel,
        # 24 dic: «Apruebo»).
        "argollas": {"mira": (-250.0, 0.0, 176.0), "pos": (-372.0, 259.0, 168.0), "alto": 2.4},
        "carga": {"mira": (-190.0, 0.0, 172.0), "pos": (-262.0, 190.0, 166.0), "alto": 2.1},
        "farol-viento": {"mira": (-125.0, 0.0, 172.0), "pos": (-99.0, 110.0, 172.0), "alto": 1.8},
        "mariposa-viento": {"mira": (-125.0, 0.0, 190.0), "pos": (-110.0, 60.0, 196.0), "alto": 1.3},
        "tendedero-a": {"mira": (-330.0, 0.0, 180.0), "pos": (-470.0, 300.0, 190.0), "alto": 1.6},
        # En el vertical se mira más a lo largo, desde el lado del árbol A: caben los dos árboles y las tres cargas, más de
        # cerca (Gabriel, 24 dic: «Apruebo»).
        "tendedero-b": {"mira": (-260.0, 0.0, 170.0), "pos": (-430.0, 640.0, 235.0), "angosto": (-350.0, 0.0, 172.0),
                        "lado": (-633.0, 256.0, 96.0), "alto": 1.037},
        # El tendedero largo va de B a C (hacia 35°) a 1,56 m, con la margarita en medio.
        # En el vertical, la margarita entera. La cámara entra con el doblez del paso 2, que viene de la izquierda, en los
        # dos formatos (Gabriel, 22 dic: «Apruebo con el arreglo»).
        "margarita": {"mira": (205.6, 142.8, 190.0), "pos": (180.5, 179.0, 187.0), "alto": 2.1, "entra": (0.9, 3.0),
                      "entra_ancho": (0.5, 7.0)},      # todavía entrando cuando nace el doblez, que espera a la tarjeta
        # Con la margarita entera: con la mira en una punta, el seno de la otra se salía del cuadro (22 dic). En el
        # vertical, también cuando se alarga al apretarla (23 dic).
        "margarita-punta": {"mira": (206.4, 141.6, 191.0), "pos": (193.4, 168.6, 193.0), "alto": 3.1},
        "ropa": {"mira": (205.6, 142.8, 156.0), "pos": (17.9, 414.2, 141.0), "alto": 1.6},
        "margarita-tensa": {"mira": (205.6, 142.8, 186.0), "pos": (174.0, 186.0, 176.0), "alto": 1.6},
        "largo-lejos": {"mira": (205.0, 143.0, 150.0), "pos": (-170.0, 640.0, 210.0), "alto": 1.6},
        # La rama alta del árbol A, a 3,5 m hacia −x; la cuerda pasa a 1,4 m de la corteza, y el puño cuelga a 1,3 m.
        # Con el puño entero y sus vueltas sueltas; al apretarlo, «puno-cerca» se acerca y gira (`escenas33.rama`).
        "puno": {"mira": (-655.5, -11.2, 162.0), "pos": (-677.5, -53.2, 166.0), "alto": 1.755},
        "puno-cerca": {"mira": (-655.5, -11.2, 162.8), "pos": (-675.8, -48.7, 167.0), "alto": 1.996},
        # La rama, de lado (de +y): va hacia −x, de la corteza en x = −497 a la punta en −735.
        # En el horizontal, 20 d más arriba, para que quepa el arco del tiro.
        "lanzar": {"mira": (-645.0, -6.0, 350.0), "pos": (-650.0, 470.0, 310.0), "alto": 1.5, "angosto": (-645.0, -6.0, 330.0)},
        "rama": {"mira": (-640.0, -6.0, 350.0), "pos": (-610.0, 540.0, 320.0), "alto": 1.5},
        # La misma, 50 d más abajo en el horizontal: con «rama», el puño colgado quedaba 1 s fuera del cuadro.
        "rama-baja": {"mira": (-640.0, -6.0, 300.0), "pos": (-610.0, 540.0, 270.0), "alto": 1.5, "angosto": (-640.0, -6.0, 350.0)},
        "puno-colgado": {"mira": (-655.5, -11.2, 170.0), "pos": (-690.0, -80.0, 180.0), "alto": 1.3},
        "rama-lejos": {"mira": (-600.0, 0.0, 300.0), "pos": (-540.0, 900.0, 320.0), "alto": 1.5},
    },
    "tienda": {
        # La tienda (nudos/lugares.py, `tienda`), con la cumbrera a lo largo de x y la puerta hacia +x; el sol viene
        # de −x. El perímetro, a 2,5 m: el ballestrinque, en la estaca del medio del lado −y (0, −425).
        # Las dos de cerca, giradas 16° alrededor de la estaca: desde (−45, −470), un viento de la tienda pasaba detrás del
        # nudo y parecía salir de él (Gabriel, 23 dic).
        "estaca": {"mira": (0.0, -425.0, 48.0), "pos": (-55.7, -455.9, 66.0), "alto": 1.3},
        "estaca-cerca": {"mira": (0.0, -425.0, 50.0), "pos": (-33.4, -443.5, 60.0), "alto": 1.3},
        # Mientras se ata, la cámara ya va despacio hacia donde girará después: así no se detiene para cambiar de sentido.
        "estaca-gira": {"mira": (0.0, -425.0, 48.0), "pos": (-56.7, -447.9, 65.3), "alto": 1.3},
        # Las mismas dos, desde el lado de la tienda (a 130°): la diagonal entera, con el firme a un lado y el chicote al otro.
        "estaca-diagonal": {"mira": (0.0, -425.0, 48.0), "pos": (-40.9, -376.2, 66.0), "alto": 1.3},
        "estaca-diagonal-cerca": {"mira": (0.0, -425.0, 50.0), "pos": (-24.5, -395.8, 60.0), "alto": 1.3},
        "perimetro": {"mira": (200.0, -425.0, 40.0), "angosto": (190.1, -399.3, 40.0), "pos": (-150.0, -560.0, 110.0),
                      "alto": 1.5},
        # En el vertical, más a lo largo de la cuerda (`lado`): así caben la estaca que tiene el nudo y la siguiente, a donde
        # llega y se tensa.
        "perimetro-tenso": {"mira": (110.0, -425.0, 45.0), "angosto": (110.0, -428.5, 45.0),
                            "pos": (-110.0, -525.0, 90.0), "lado": (-220.0, -64.0, 45.0), "alto": 1.55},
        # La mira, bajo el suelo: así entran enteros los dos nudos de la estaca 1 y sus chicotes (Gabriel, 21 dic: la B).
        # En el horizontal, más abajo todavía, para que haya suelo bajo el pie de la estaca.
        "perimetro-lejos": {"mira": (0.0, -150.0, -20.0), "ancho": (0.0, -150.0, -32.0), "angosto": (-32.3, -109.7, -20.0),
                            "pos": (-760.0, -760.0, 330.0), "alto": 1.45},
        # El viento del alero de la esquina −y de la puerta: el nudo de liberación rápida en su anilla y el tensor
        # ajustable en el pie de su estaca.
        "tensor": {"mira": (137.5, -272.0, 8.0), "angosto": (133.8, -267.3, 8.0), "pos": (95.0, -306.0, 28.0),
                   "alto": 1.3, "acerca_ancho": LLEGA},
        # Hacia donde se corre el nudo, en el reel: caben él, corrido del todo, y el pie de la estaca. Desde el principio no,
        # que se vería la unión de la cuerda (Gabriel, 22 dic: fuera del cuadro).
        "tensor-corrido": {"mira": (137.5, -272.0, 8.0), "angosto": (134.65, -262.3, 8.0), "pos": (95.0, -306.0, 28.0),
                           "alto": 1.5},
        "tensor-cerca": {"mira": (137.5, -272.0, 8.0), "pos": (112.0, -293.0, 19.0), "alto": 1.3},
        # El nudo de liberación rápida, entero mientras se ata en los dos formatos. El vertical lo ve más a lo largo del
        # chicote que sale: así cabe más cerca y, al soltarlo, la punta no deja el cuadro hasta que cae.
        "anilla": {"mira": (144.1, -137.6, 23.2), "angosto": (136.9, -142.4, 26.0), "pos": (106.6, -177.6, 43.2),
                   "alto": 2.3, "lado": (-0.749, -0.159, 0.643), "acerca_ancho": LLEGA},
        "anilla-cerca": {"mira": (139.1, -132.7, 23.2), "angosto": (141.2, -133.3, 26.0), "pos": (118.6, -155.7, 34.2),
                         "alto": 2.1},
        "anilla-tensa": {"mira": (137.5, -200.0, 18.0), "angosto": (141.4, -203.1, 18.0), "pos": (20.0, -350.0, 100.0),
                         "alto": 1.7},
        "viento-tela": {"mira": (110.0, -150.0, 55.0), "angosto": (125.7, -160.5, 55.0), "pos": (-70.0, -420.0, 125.0),
                        "alto": 1.5},
        "tienda-costado": {"mira": (30.0, -80.0, 70.0), "angosto": (84.2, -112.8, 70.0), "pos": (-260.0, -560.0, 200.0),
                           "alto": 1.6},
        # El viento roto del medio del costado −y, con el pescador a medio camino: cuelga unos 6 d más abajo que su foco.
        "pescador": {"mira": (-1.0, -195.0, 15.0), "pos": (-52.0, -217.0, 33.0), "angosto": (-1.0, -192.5, 15.5), "alto": 1.9,
                    "acerca_ancho": LLEGA},
        "pescador-cerca": {"mira": (-1.0, -196.5, 14.5), "pos": (-33.0, -205.5, 24.5), "angosto": (-1.0, -195.5, 14.5), "alto": 2.6},
        "viento-roto": {"mira": (0.0, -165.0, 50.0), "pos": (-200.0, -430.0, 125.0), "alto": 1.5},
        # El viento de atrás va al árbol (−387,5, 0), a 1 m: con el sol de lado, porque el nudo mira a la tienda.
        # En un tronco de 20 cm los cotes quedan a unos 28 d de su eje: caben con las vueltas, y en el vertical se miran de
        # más lejos y más desde la tienda.
        "arbol": {"mira": (-377.0, 0.0, 125.0), "pos": (-338.0, -62.0, 140.0), "alto": 2.2, "angosto": (-369.0, 0.0, 125.0),
                  "lado": (1.0, -0.7, 0.25), "acerca_ancho": LLEGA},
        # El horizontal mira más abajo y de más lejos: la punta, que cuelga derecho, cabe entera (la gestora, 23 dic).
        "arbol-cerca": {"mira": (-372.0, 0.0, 117.0), "pos": (-343.3, -52.3, 127.35), "alto": 1.826, "angosto": (-364.0, 0.0, 125.0),
                        "lado": (1.0, -1.0, 0.25)},
        # La ráfaga cruza la línea: se nota mirando a lo largo de ella, desde la tienda y desde arriba. La línea sale del
        # cuadro por debajo del nudo, sin taparlo. Más de lado, el corrimiento va a lo largo de la cuerda y no se ve.
        "arbol-rafaga": {"mira": (-345.0, 0.0, 130.0), "pos": (-255.2, 12.6, 172.3), "alto": 1.45},
        "arbol-viento": {"mira": (-260.0, 0.0, 140.0), "angosto": (-320.0, 0.0, 140.0), "pos": (-310.0, -390.0, 175.0),
                         "alto": 1.5},
        "arbol-lejos": {"mira": (-200.0, 0.0, 90.0), "pos": (-700.0, -560.0, 280.0), "alto": 1.6},
        # La entrada: el palo de adelante (135,4, 0) con la presilla y la linterna, y la colchoneta al lado. La puerta
        # queda a la sombra de la tienda: son las de la página aprobada (4 dic).
        "palo": {"mira": (136.0, 0.0, 135.0), "pos": (190.0, -60.0, 146.0), "alto": 1.3},
        "palo-cerca": {"mira": (136.0, 0.0, 137.0), "pos": (166.0, -32.0, 142.0), "alto": 1.3},
        "linterna": {"mira": (143.8, 0.0, 119.5), "pos": (194.2, -67.1, 132.9), "alto": 1.4},
        "entrada": {"mira": (137.5, 0.0, 85.0), "pos": (470.0, -150.0, 120.0), "alto": 1.6},
        "tienda-lejos": {"mira": (-20.0, 0.0, 80.0), "pos": (600.0, -560.0, 210.0), "alto": 1.6},
        # «colchoneta», más de cerca y más baja; y de lejos, la suya, con la tienda y la colchoneta enteras (Gabriel, 24 dic:
        # «Apruebo»). «entrada» queda como estaba para la linterna y la pañoleta.
        "colchoneta": {"mira": (183.0, -75.0, 18.0), "pos": (164.5, -106.3, 37.3), "angosto": (182.5, -75.0, 16.0),
                       "alto": 2.28, "acerca_ancho": LLEGA},
        "colchoneta-lejos": {"mira": (137.5, -8.0, 74.0), "pos": (510.0, -165.0, 126.0), "angosto": (137.5, -30.0, 68.0),
                             "alto": 1.45},
        "colchoneta-arriba": {"mira": (182.5, -75.0, 18.0), "pos": (172.0, -96.0, 64.0), "alto": 1.3},
        # La pañoleta torcida, entera, con su percha; y el anillo de cerca, en las puntas y arriba: la cámara le da la vuelta.
        # Propuestas por la sesión (24 dic), y 24 cm más abajo, con ella (la gestora): Gabriel todavía no las aprueba.
        "panoleta": {"mira": (142.5, 0.0, 112.5), "pos": (227.5, -79.0, 134.5), "alto": 1.4},
        "anillo-abajo-a": {"mira": (142.5, 0.0, 91.5), "pos": (161.6, -22.0, 94.0), "alto": 1.3},
        "anillo-abajo-b": {"mira": (142.5, 0.0, 91.5), "pos": (171.6, 0.0, 95.0), "alto": 1.3},
        "anillo-abajo-c": {"mira": (142.5, 0.0, 91.5), "pos": (161.6, 22.0, 94.0), "alto": 1.3},
        # Para el vertical: el anillo cabe abajo y arriba, y se ve subir sin que la cámara se mueva.
        "anillo-sube": {"mira": (142.5, 0.0, 97.0), "pos": (171.6, 0.0, 100.5), "alto": 1.9},
        "anillo-a": {"mira": (142.5, 0.0, 102.5), "pos": (161.6, -22.0, 105.0), "alto": 1.3},
        "anillo-b": {"mira": (142.5, 0.0, 102.5), "pos": (171.6, 0.0, 106.0), "alto": 1.3},
        "anillo-c": {"mira": (142.5, 0.0, 102.5), "pos": (161.6, 22.0, 105.0), "alto": 1.3},
    },
    "asta": {
        # El asta (nudos/lugares.py, `asta`): dos palos parados en x = 0, unidos por los amarres redondos a 2,66 y
        # 3,09 m; la roldana arriba, a 6,04 m, y la bandera hacia −x, de los destorcedores a 5,59 y 4,64 m. El sol
        # viene de +y. Ninguna mira tan alto que se vea la pared del tazón por encima de la foto. El ocho cuelga de la
        # cornamusa, en la punta de la driza (Gabriel, 9 dic): se mira desde +y, con el palo detrás.
        "ocho": {"mira": (-3.1, -8.3, 104.0), "pos": (-19.1, 19.7, 108.0), "alto": 1.3},
        "ocho-cerca": {"mira": (-3.1, -8.3, 104.0), "pos": (-13.4, 8.9, 106.8), "alto": 1.3},
        "roldana": {"mira": (-8.7, 3.0, 604.0), "pos": (-60.0, 55.0, 616.0), "alto": 1.3},
        # En el vertical, 4 d más abajo: el subtítulo tapaba el nudo mientras dice cómo se cruza (la previa, 26 dic).
        "roldana-cerca": {"mira": (-8.7, 3.0, 606.0), "pos": (-35.0, 30.0, 610.0), "alto": 1.3, "angosto": (-8.7, 3.0, 602.0)},
        "asta-entera": {"mira": (-20.0, 0.0, 345.0), "pos": (-460.0, 1100.0, 330.0), "alto": 1.2},
        # Con el nudo y el ojo del destorcedor enteros (Gabriel, 24 dic).
        "aguja": {"mira": (-9.7, 0.8, 570.0), "pos": (-54.3, 18.6, 568.5), "alto": 1.3},
        "aguja-cerca": {"mira": (-9.7, 0.8, 567.6), "pos": (-45.7, 14.6, 569.0), "alto": 1.3},
        "bandera-medio": {"mira": (-45.0, 0.0, 515.0), "pos": (-150.0, 330.0, 470.0), "alto": 1.4},
        # La misma, con la bandera entera en el vertical, también cuando el viento la mueve (Gabriel, 24 dic).
        "bandera-driza": {"mira": (-45.0, 0.0, 515.0), "pos": (-150.0, 330.0, 470.0), "alto": 1.6,
                          "angosto": (-69.0, 0.0, 515.0)},
        # La de la página tiene un teleobjetivo (8,5°): aquí, con el mismo campo que las demás, más cerca.
        "bandera": {"mira": (-59.7, 0.8, 516.6), "pos": (-122.0, 236.0, 520.0), "alto": 1.4},
        # La misma, con la bandera entera en el vertical.
        "bandera-aguja": {"mira": (-59.7, 0.8, 516.6), "pos": (-122.0, 236.0, 520.0), "alto": 2.05,
                          "angosto": (-69.5, 0.8, 516.6)},
        "cornamusa": {"mira": (-4.5, -3.0, 150.0), "pos": (-54.5, -35.0, 156.0), "alto": 1.3},
        "cornamusa-cerca": {"mira": (-4.5, -3.0, 150.0), "pos": (-34.0, -22.0, 154.0), "alto": 1.3},
        "amarre": {"mira": (2.0, 0.0, 266.0), "pos": (49.0, 30.0, 272.0), "alto": 1.3, "acerca_ancho": LLEGA},
        "amarre-cerca": {"mira": (2.0, 0.0, 266.0), "pos": (32.0, 18.0, 268.0), "alto": 1.65},
        # Los dos amarres, desde +x: desde −x, el viento que va a la estaca 2 pasa por delante.
        "amarres": {"mira": (2.0, 0.0, 287.5), "pos": (110.0, 180.0, 286.0), "alto": 1.3},
        "amarres-cerca": {"mira": (2.0, 0.0, 287.5), "pos": (70.0, 115.0, 287.0), "alto": 1.3},
        "asta-medio": {"mira": (-20.0, 0.0, 420.0), "pos": (-260.0, 560.0, 340.0), "alto": 1.5},
        # El asta que se para, entera, de acostada a parada, con las estacas de sus tres vientos, que «amarres» no ve.
        # Gabriel: «A, de lejos» (21 dic). El vertical la mira desde otro lado: desde este no cabía y quedaba detrás del
        # fondo (22 dic).
        "asta-se-para": {"mira": (0.0, -180.0, 280.0), "pos": (1211.0, 695.0, 433.0), "angosto": (65.4, -147.8, 320.5),
                         "lado": (-65.4, 1597.8, 359.7), "alto": 1.0914},
        # El asta con la cornamusa y la bandera que baja, entera desde que empieza, del lado de la cornamusa (Gabriel, 24 dic).
        "asta-baja": {"mira": (-20.0, 0.0, 365.0), "pos": (-731.0, -453.0, 256.0), "alto": 1.08},
    },
    "lena": {
        # La leña (nudos/lugares.py, `lena`), con el sol de −x. La rama del árbol, a 3 m, va de x = 271 a −77 en
        # y = 150: de ella cuelgan el tronco de 10 cm (el as de guía español, en x = 130) y el atado (la vuelta de braza,
        # en x = 51). Las tomas de cerca van del lado del sol.
        "espanol": {"mira": (130.6, 150.3, 22.0), "pos": (60.0, 175.0, 55.0), "alto": 1.3, "acerca_ancho": LLEGA},
        # El nudo colgado de sus firmes queda más alto que acostado en el tronco (Gabriel, 23 dic).
        "espanol-cerca": {"mira": (130.6, 150.3, 28.5), "pos": (85.0, 165.0, 46.5), "alto": 1.3},
        # La mira, abajo: el tronco se ve entero mientras sube (Gabriel, 24 dic: «Sí, bájala», del horizontal). En el vertical, más
        # hacia −y y más alto que en el horizontal: la cámara quedaba detrás de la pila, que tapaba el nudo (24 dic; propuesta,
        # falta que Gabriel la vea, igual que el «lado» de «rama-lejos»).
        "tronco-sube": {"mira": (130.0, 150.0, 74.0), "pos": (-120.0, -60.0, 130.0), "alto": 1.5, "lado": (-0.606, -0.776, 0.174)},
        "espanol-arriba": {"mira": (130.6, 150.3, 60.0), "pos": (40.0, 180.0, 80.0), "alto": 1.3},
        # De lejos, la rama se mira de lado, desde −y: de punta no se ve.
        "rama-lejos": {"mira": (100.0, 150.0, 210.0), "pos": (-380.0, -330.0, 230.0), "alto": 1.6, "lado": (-0.498, -0.863, 0.087)},
        "braza": {"mira": (51.4, 150.3, 7.5), "pos": (-12.1, 110.2, 47.4), "alto": 1.3},
        # En el vertical, más lejos y corrida hacia el firme, para que el nudo quepa entero.
        "braza-cerca": {"mira": (51.4, 150.3, 8.0), "pos": (20.0, 130.0, 25.0), "alto": 1.7, "angosto": (51.4, 153.3, 8.0)},
        # El chicote que se suelta y queda en la tierra, de este lado. En el vertical, más desde la punta de la leña.
        "braza-suelta": {"mira": (47.0, 166.0, 5.0), "pos": (-18.5, 129.4, 43.2), "alto": 1.75, "angosto": (44.0, 179.0, 6.0),
                         "lado": (-0.62, 0.55, 0.56)},
        # En el horizontal, la mira más abajo: el atado y el chicote caben también al llegar al suelo.
        "atado-sube": {"mira": (51.0, 150.0, 60.0), "ancho": (51.0, 150.0, 42.0), "pos": (-150.0, 190.0, 90.0), "alto": 1.5},
        # El del reel, que lo muestra solo al empezar a subir: más abajo, para que el subtítulo no lo tape (26 dic).
        "atado-empieza": {"mira": (51.0, 150.0, 30.0), "pos": (-150.0, 190.0, 60.0), "alto": 1.2},
        # Las del reel de cerca: el nudo mientras sube, y en el suelo con su chicote, los dos por encima del subtítulo.
        "braza-aguanta": {"mira": (50.0, 148.0, 18.0), "pos": (-20.0, 171.0, 35.2), "alto": 1.3},
        "braza-deshace": {"mira": (51.4, 153.3, 5.0), "pos": (20.0, 133.0, 22.0), "alto": 1.75},
        "braza-arriba": {"mira": (50.0, 147.5, 40.0), "pos": (-20.0, 170.5, 57.2), "alto": 1.15},
        # En el vertical, al atado y más cerca: con la mira del horizontal quedaba chico y medio afuera (25 dic).
        "lena-oeste": {"mira": (-40.0, 40.0, 70.0), "pos": (-650.0, 260.0, 240.0), "alto": 1.15, "angosto": (35.0, 140.0, 60.0)},
        # Los arneses de hombre, acostados en la tierra en la cuerda que sale del tronco de 15 cm hacia −y.
        "arnes": {"mira": (130.0, -282.5, 2.0), "pos": (85.0, -300.0, 40.0), "alto": 1.3},
        "arnes-cerca": {"mira": (130.0, -282.5, 2.0), "pos": (100.0, -292.0, 22.0), "alto": 1.3},
        "arneses": {"mira": (130.0, -252.5, 1.5), "pos": (35.9, -338.1, 81.0), "alto": 1.4},
        # Por encima del tocón (−40, −250), que no tapa la cuerda.
        # En el vertical, desde el lado del que se tira: el tronco se ve todo el arrastre y las gazas salen del cuadro. Y la de
        # lejos, sin la punta de la primera gaza, que quedaría quieta en el aire (Gabriel, 24 dic).
        "arneses-tiran": {"mira": (130.0, -300.0, 5.0), "pos": (-120.0, -330.0, 200.0), "alto": 1.2,
                          "angosto": (129.1, -276.1, -17.0), "lado": (-0.284, -0.779, 0.559)},
        "lena-sur": {"mira": (124.0, -290.0, 14.0), "pos": (-150.0, -482.0, 196.0), "alto": 1.35,
                     "angosto": (110.2, -293.4, 2.9), "lado": (-0.476, -0.679, 0.559)},
        # La silla de bombero en el tronco disparejo (y = 320), con sus chicotes hacia +y.
        "silla": {"mira": (60.0, 325.0, 15.0), "pos": (0.0, 345.0, 55.0), "alto": 1.3},
        # En el vertical, más lejos, hasta que se ve la punta fina del tronco, por donde pasa el lazo del paso 6; y el
        # arrastre, desde el lado del que se tira, con el tronco, las gazas y el nudo enteros (Gabriel, 24 dic).
        "silla-cerca": {"mira": (60.0, 322.0, 17.0), "pos": (25.0, 338.0, 40.0), "alto": 2.0, "angosto": (64.0, 325.0, 14.0)},
        "silla-tira": {"mira": (60.0, 360.0, 10.0), "pos": (-150.0, 420.0, 110.0), "alto": 2.0,
                       "angosto": (50.0, 384.8, -11.1), "lado": (-0.3, 0.72, 0.62)},
        "lena-norte": {"mira": (60.0, 400.0, 20.0), "pos": (-420.0, 620.0, 200.0), "alto": 1.6},
        # El fugitivo en el poste (−50, 95), a 70 cm, con la esquina de la lona de la pila hacia −x −y.
        # Desde −x +y, para que el árbol no quede detrás del poste.
        "poste": {"mira": (-50.0, 95.0, 70.0), "pos": (-112.0, 125.0, 88.0), "alto": 1.3, "acerca_ancho": LLEGA},
        "poste-cerca": {"mira": (-50.0, 95.0, 70.0), "pos": (-88.0, 113.0, 80.0), "alto": 1.3},
        # Gabriel, 24 dic: en el vertical, el poste, la cuerda y más lona; y la pila, del lado del poste, con la cuerda caída.
        "lona-viento": {"mira": (-90.0, 60.0, 60.0), "pos": (-260.0, 140.0, 140.0), "alto": 2.8,
                        "angosto": (-118.0, 34.0, 62.0)},
        "pila-lona": {"mira": (-170.0, 5.0, 45.0), "pos": (-500.0, 270.0, 190.0), "alto": 2.65,
                      "angosto": (-155.0, 25.0, 50.0)},
    },
    "fogon": {
        # El fogón (nudos/lugares.py, `fogon`): el amarre trípode en (0, 0, 195), sobre el aro de piedras. Todas con el
        # sol detrás (`dist`, `elev` y `giro`, como las de cerca del lugar); «amarre» es la del lugar aprobado. El
        # trípode y el fogón de lejos, en la misma dirección: la cámara se aleja sin girar.
        "amarre": {"mira": (0.0, 0.0, 188.9), "dist": 78.0, "elev": 6.0, "giro": 0.0, "alto": 1.3, "acerca_ancho": LLEGA},
        "amarre-cerca": {"mira": (0.0, 0.0, 190.0), "angosto": (1.4, -2.5, 192.3), "dist": 52.0, "elev": 6.0,
                         "giro": 15.0, "alto": 1.5},
        # Al pararse, el amarre arranca acostado a la izquierda: en el vertical la cámara lo acompaña (Gabriel, 22 dic).
        "tripode": {"mira": (0.0, 0.0, 125.0), "dist": 450.0, "elev": 10.0, "giro": 35.0, "alto": 1.5, "entra": (1.0, 2.0)},
        "fogon-lejos": {"mira": (0.0, 0.0, 90.0), "dist": 620.0, "elev": 14.0, "giro": 35.0, "alto": 1.6},
    },
    "almacen": {
        # El almacén (nudos/lugares.py, `almacen`): la aduja de la escena cuelga del gancho del medio (0, −5, 215), y
        # debajo no hay nada, porque por ahí cae. El sol viene de −x −y: da en el frente del perchero. Todas con el
        # sol detrás (`dist`, `elev` y `giro`). La cuerda extendida no está en el lugar (la ata el motor): se supone en
        # la tierra, delante del perchero, debajo del gancho.
        "aduja-suelo": {"mira": (0.0, -40.0, 2.0), "dist": 90.0, "elev": 40.0, "giro": 0.0, "alto": 1.3},
        "aduja-arriba": {"mira": (0.0, -40.0, 2.0), "dist": 55.0, "elev": 70.0, "giro": 0.0, "alto": 1.3},
        # La aduja y la cuerda que cae, de medio plano, con el palo del toldo de −x fuera de la línea.
        "aduja-cae": {"mira": (0.0, -5.0, 150.0), "dist": 340.0, "elev": 5.0, "giro": 20.0, "alto": 1.5},
        # Más cerca, para ver cómo sale el seno; y en el vertical, la cuerda del suelo entera (Gabriel, 24 dic: «Apruebo»).
        "aduja-cerca": {"mira": (0.0, -12.0, 200.0), "dist": 130.0, "elev": 5.0, "giro": 20.0, "alto": 1.5},
        "cuerda-suelo": {"mira": (0.0, -30.0, 5.0), "angosto": (20.0, -24.0, 5.0), "dist": 110.0, "elev": 35.0, "giro": 20.0,
                         "alto": 2.2},
        "almacen-lejos": {"mira": (0.0, -20.0, 90.0), "dist": 520.0, "elev": 10.0, "giro": 20.0, "alto": 1.6},
    },
    "arroyo": {
        # El arroyo (nudos/lugares.py, `arroyo`): el balde lleno en la orilla de adelante (−100, −145), a la izquierda
        # del puente, con la cuerda que sube al pasamanos. El sol viene de −x; las tomas van desde la orilla, del lado
        # del sol. «balde» y «balde-cerca» son las del lugar aprobado (el balde y la eslinga de cerca).
        "balde": {"mira": (-100.0, -145.0, 31.85), "pos": (-193.0, -258.5, 63.0), "alto": 1.3},
        "balde-cerca": {"mira": (-100.0, -162.5, 27.85), "pos": (-110.0, -223.0, 36.5), "alto": 1.3},
        "balde-sube": {"mira": (-100.0, -145.0, 50.0), "pos": (-305.0, -395.0, 105.0), "alto": 1.5},
        # El as de guía, entero y con aire encima; en el vertical, un poco menos, para que quepa también el fondo del balde
        # (Gabriel, 24 dic).
        "balde-aire": {"mira": (-100.0, -145.0, 68.0), "pos": (-150.0, -225.0, 93.0), "alto": 1.3,
                       "angosto": (-100.0, -145.0, 66.0)},
        "puente-lejos": {"mira": (-70.0, -140.0, 110.0), "pos": (-330.0, -420.0, 230.0), "alto": 1.6},
    },
}


def tomas(lugar, ap: dict | None, asp: float, area=None) -> dict:
    """Las tomas de un lugar como cámaras del video (pos, target, fov y aspecto), todas con el mismo campo
    de visión. En el vertical (`asp` < 1) se alejan su `alto` y suben lo que mira, para que quede en el
    medio de `area` (el nudo, entre el 22 % y el 62 % del alto). `ancho`: la mira del horizontal, si es otra. `angosto`: la del vertical,
    si es otra; la cámara entera se corre con ella, sin girar. `lado`: hacia dónde queda la cámara del vertical desde lo que
    mira, si lo ve desde otro lado."""
    from . import utileria as U
    out = {}
    for nombre, t in TOMAS[lugar.clave].items():
        if "junta" in t:
            mira = _mira_junta(ap) + np.asarray(t["junta"])
        elif "tabla" in t or "palo" in t:
            centro = _centro_tabla(lugar) if "tabla" in t else _centro_palo(lugar)
            mira = centro + np.asarray(t.get("tabla", t.get("palo")))
        else:
            mira = np.asarray(t["ancho"] if asp >= 1.0 and "ancho" in t else t["mira"], float)
        if "pos" in t:
            pos = np.asarray(t["pos"], float) + (centro if "tabla" in t or "palo" in t else 0.0)
        else:
            c = U.camara_de(lugar, U.Toma(nombre, "", "", cerca={"mira": tuple(mira), "dist": t["dist"],
                                                                 "elev": t["elev"], "giro": t["giro"]}, fov=FOV))
            pos = np.asarray(c["pos"], float)
        if asp < 1.0:
            va = (pos - mira) * t["alto"]
            if "lado" in t:
                va = np.asarray(t["lado"], float) * np.linalg.norm(va) / np.linalg.norm(t["lado"])
            mira = np.asarray(t.get("angosto", mira), float)
            pos = mira + va
            if area is not None:
                # Lo que mira sube en el cuadro de su medio al medio del área: la cámara entera baja.
                d = float(np.linalg.norm(pos - mira))
                baja = ((area[1] + area[3]) / 2 - 0.5) * 2 * d * math.tan(math.radians(FOV) / 2)
                hacia = np.array([0.0, 0.0, 1.0])
                if t.get("desde_arriba"):       # mirando casi a plomo, bajar no corre el cuadro: se corre hacia su pie
                    f = (mira - pos) / d
                    hacia = hacia - (hacia @ f) * f
                    hacia /= np.linalg.norm(hacia)
                mira, pos = mira + baja * hacia, pos + baja * hacia
        out[nombre] = {"pos": pos.tolist(), "target": mira.tolist(), "fov": FOV, "aspecto": asp}
    return out


def entrando(camara, toma: dict, s: float, asp: float) -> np.ndarray:
    """La cámara (posición y mira) de una de `TOMAS` a los `s` segundos de empezar. Con `entra` (cuántos anchos del cuadro y
    cuántos segundos) en el vertical, o `entra_ancho` en el horizontal, arranca corrida a la izquierda y llega a la suya
    sin girar, saliendo pronto y frenando suave. Con `acerca` (vertical) o `acerca_ancho` (horizontal), (veces, desde, hasta),
    empieza esas veces más lejos de lo que mira y llega a la suya entre esos segundos, una sola vez. Las demás no cambian."""
    c = np.array(camara, float)
    veces, desde, hasta = toma.get("acerca_ancho" if asp >= 1.0 else "acerca", (1.0, 0.0, 0.0))
    if s < hasta:
        u = max((s - desde) / (hasta - desde), 0.0)
        c[:3] = c[3:] + (c[:3] - c[3:]) * (veces - (veces - 1.0) * u * u * (3.0 - 2.0 * u))
    anchos, dura = toma.get("entra_ancho" if asp >= 1.0 else "entra", (0.0, 0.0))
    if s >= dura:
        return c
    f = c[3:] - c[:3]
    derecha = np.cross(f, [0.0, 0.0, 1.0])
    derecha /= np.linalg.norm(derecha)
    u = max(s / dura, 0.0) ** 0.7
    falta = 1.0 - u ** 3 * (10.0 - 15.0 * u + 6.0 * u * u)
    corre = anchos * falta * 2.0 * math.tan(math.radians(FOV) / 2) * asp * np.linalg.norm(f) * derecha
    return c - np.r_[corre, corre]


def lugar_de(spec):
    """El lugar de «En la práctica» de un nudo: el de la utilería en los pilotos y, en los 33, el de su escena."""
    from . import utileria as U
    if spec.slug in U.LUGAR_DE:
        return U.lugar(U.LUGAR_DE[spec.slug])
    from . import lugares
    return lugares.lugar(LUGAR[spec.video.aplicacion.escena])


def _mira_junta(ap: dict | None) -> np.ndarray:
    """Dónde está la junta de la pata explicada, a la mitad de su amarre (no se mueve mientras se ata)."""
    if ap is None or not ap.get("juntas") or "pata explicada" not in ap["fases"]:
        return np.zeros(3)
    a, b = ap["fases"]["pata explicada"]
    return np.asarray(ap["juntas"][0]["matriz"][(a + b) // 2], float)[:3, 3]


def _centro_tabla(lugar) -> np.ndarray:
    """El centro de la tabla colgada de la repisa, de la utilería."""
    return np.asarray(lugar.objeto("tabla-repisa").datos["centro"], float)


def _centro_palo(lugar) -> np.ndarray:
    """El medio del palo del que cuelga la repisa."""
    o = lugar.objeto("palo-repisa")
    return (np.asarray(o.datos["a"], float) + np.asarray(o.datos["b"], float)) / 2


# --------------------------------------------------------------------------
# Los cuadros
# --------------------------------------------------------------------------
def metas(e: EnTiempo, camaras: dict, taus: np.ndarray, fps: float, asp: float) -> K.Metas:
    """Las metas de la cámara del plano: pasa por sus tomas sin pararse en las de en medio (una curva por
    todas, que arranca y frena suave en las puntas), con el acimut por el camino corto, y entre tanto
    deriva, para que nunca se quede quieta. Dos veces la misma toma seguida es un rato en ella."""
    from scipy.interpolate import PchipInterpolator

    from .montaje import _componentes
    pasos = e.camara or [(e.desde, next(iter(camaras)))]
    comp = [_componentes(camaras[n]) for _, n in pasos]
    az = [comp[0][3]]
    for c in comp[1:]:
        az.append(az[-1] + (c[3] - az[-1] + math.pi) % (2 * math.pi) - math.pi)
    ts = np.array([x for x, _ in pasos], float)
    V = np.column_stack([np.array([c[0] for c in comp]), np.log([c[1] for c in comp]), [c[2] for c in comp], az])
    n = len(taus)
    Y = np.tile(V[0], (n, 1))
    i = 0
    while i + 1 < len(ts):
        # Un movimiento: las tomas seguidas hasta la próxima en que se queda un rato.
        j = i + 1
        while j + 1 < len(ts) and pasos[j][1] != pasos[j - 1][1] and pasos[j + 1][1] != pasos[j][1]:
            j += 1
        t0, t1 = ts[i], max(ts[j], ts[i] + 1e-6)
        dentro = taus >= t0
        u = np.clip((taus[dentro] - t0) / (t1 - t0), 0.0, 1.0)
        u = u * u * (3 - 2 * u)
        Y[dentro] = V[i] + (V[j] - V[i]) * u[:, None] if j == i + 1 else PchipInterpolator(
            np.maximum.accumulate(ts[i:j + 1] + 1e-6 * np.arange(j + 1 - i)), V[i:j + 1])(t0 + u * (ts[j] - t0))
        i = j
    m = K.Metas(Y[:, :3].copy(), np.exp(Y[:, 3]), Y[:, 4].copy(), Y[:, 5].copy(), FOV, asp)
    if e.aleja:
        K.alejar(m, e.aleja, fps)
    K.deriva(m, np.ones(n, bool), fps, signo=DERIVA_PLANO, aleja=False)
    return m


def cuerda_de(ap: dict, k: int) -> np.ndarray:
    """La cuerda de un cuadro de la escena, como se oye: la del motor, en el mundo, o, en la mesa y la repisa, la de
    su primera junta, en el marco de la ficha. La que se dibuja puede ser otra: el firme en una sola curva
    (nudos/firme.py)."""
    from . import firme
    if not ap.get("juntas"):
        return firme.del_motor(ap, k)
    return np.asarray(ap["X"][max(int(ap["juntas"][0]["atado"][k]), 0)], float)


def para_oir(ap: dict, k: int, camara: dict) -> tuple[np.ndarray, dict]:
    """La cuerda de un cuadro y su cámara, como las oye el foley: en la mesa y la repisa, las dos en el
    marco de la ficha de la primera junta. Un costado que se para lleva su amarre entero: en el mundo, cada
    vuelta gira y parecería que roza con la de al lado; en su marco, no se desliza nada."""
    X = cuerda_de(ap, k)
    if not ap.get("juntas"):
        return X, camara
    M = np.asarray(ap["juntas"][0]["matriz"][k], float)
    local = lambda p: M[:3, :3].T @ (np.asarray(p, float) - M[:3, 3])   # noqa: E731
    return X, {**camara, "pos": local(camara["pos"]), "target": local(camara["target"])}


def cuadros(e: EnTiempo, a: int, b: int, fps: int, hp: Horario, ap: dict, spec, asp: float, area=None) -> list:
    """Los cuadros de un plano, con su cámara y, en `practica`, el cuadro de la escena que muestra."""
    from . import firme
    from .video import Cuadro
    camaras = tomas(lugar_de(spec), ap, asp, area)
    total = len(spec.pasos)
    taus = np.arange(a, b) / fps
    lista = []
    for tau in taus:
        # El corte cae entre dos cuadros del video: el primero del plano puede ser un poco antes que él, y
        # mostraría el motor del plano anterior. `e.desde` va redondeado a 0,1 ms; los pedazos del motor, no.
        k, fase_ = motor_en(hp.segmentos, max(tau, e.desde + 1e-4))
        lista.append(Cuadro(cuerda_de(ap, k), total + 1, fase_, None, 0, practica=k))
    cams = K.ruta(metas(e, camaras, taus, fps, asp), fps).camaras()
    if ap.get("escena") in LUGAR:                       # una de los 33: hay tomas que siguen algo o entran corridas
        from .practica33 import mover_camaras
        cams = mover_camaras(cams, e, hp.planos, [c.practica for c in lista], taus, ap, camaras, lugar_de(spec))
    nombres = [n for _, n in e.camara] or [next(iter(camaras))]
    foco = np.asarray(camaras[nombres[0]]["target"], float)
    for c, cam in zip(lista, cams):
        c.camara = firme.marcar(ap, c.practica, cam)
        c.foco = foco
    return lista
