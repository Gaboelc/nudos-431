"""El montaje del video completo de un nudo (T22b): los capítulos de T22a, con el tiempo que marca
la voz.

`montar(modelo, tramos, formato, voces)` arma el video entero cuadro por cuadro, con la cámara de
cada cuadro (nudos/camara.py), las tarjetas que dibuja Edge (render/tarjetas/), las locuciones y los
eventos del sonido. `montar_reel` arma el reel vertical, con sus subtítulos.

| Capítulo | Escena | Lo que se ve |
|---|---|---|
| Apertura | campamento | El nudo apretado, con la cámara girando despacio a su alrededor. |
| Lo que necesitas | estudio | Un cuadro quieto de la cuerda del paso 1, con un acercamiento lento que termina justo en el primer cuadro del paso a paso. |
| Paso a paso | estudio | Cada paso con su movimiento, que empieza MOVER_TRAS s después de su voz y se estira o se encoge (ESTIRAR) para terminar TERMINAR_TRAS s después de ella. |
| Cómo saber que quedó bien | estudio | El nudo apretado de cerca: la cámara va a cada cosa y, por detrás, el nudo se voltea. |
| Errores comunes | estudio | El error atado con la ✗ y usado hasta que falla, y el paso correcto con la ✓, que aguanta. Después, los otros errores: con su falla, quietos con la ✗ o, si el motor no los tiene, con su hueco. |
| En la práctica | el lugar de la utilería | Los planos de nudos/planos.py, con cada idea de la voz en el suyo. Sin los cuadros del motor, un hueco con los mismos tiempos. |
| Seguridad | campamento | Un cuadro quieto del nudo de lejos, con un acercamiento lento. |
| Cierre | campamento | La cámara se aleja; en el golpe entra el nombre. Después, la pantalla final, quieta. |

- **Los capítulos caen en el pulso** de la canción del nudo (`musica.al_pulso`): el comienzo de cada
  capítulo se corre hasta medio pulso, nunca la voz. Cada uno empieza con su tarjeta de capítulo,
  salvo la apertura, el paso a paso y el cierre, y el cambio de escena va detrás de ella (CORTE s
  después de que empieza a abrirse).
- **La voz manda el tiempo:** cada parte dura su voz más lo que la imagen necesita. La tarjeta de
  cada paso aparece TARJETA_ANTES s antes de su voz, con el clic.
- **Los huecos** (lo que todavía no tiene los cuadros del motor) llevan su tarjeta y su voz sobre
  un cuadro quieto, con un aviso de que la imagen está pendiente: `Plano.pendiente`.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

import numpy as np

from . import camara as K

# --------------------------------------------------------------------------
# Los tiempos (s)
# --------------------------------------------------------------------------
CORTE = 0.35            # el cambio de escena, después de que empieza la tarjeta de capítulo
CAPITULO = 1.9          # lo que dura la tarjeta de capítulo
CAPITULO_TITULO = 2.6   # y la de la aplicación, con su título (planos.TRAS_TITULO sale de aquí)
VOZ_CAPITULO = 0.8      # la voz empieza esto después de la tarjeta de capítulo
DESPUES_CAPITULO = 1.75  # una tarjeta de contenido, no antes de esto desde la de capítulo
LETRERO = (96, 348, 956, 732)   # px de 1920: la caja de la tarjeta de capítulo; la primera ✓ espera si caería encima
# Los que ya aprobó Gabriel (los tres 4K, el piloto y las etiquetas del prusik, 23 dic): su primera ✓ se queda como está.
MARCA_SIN_ESPERA = ("as-de-guia", "amarre-cuadrado", "ballestrinque", "eslinga-de-andamio", "prusik")
TARJETA_ANTES = 0.25    # la tarjeta de un paso aparece esto antes de su voz
ENTRE_TARJETAS = 0.3    # entre que sale una tarjeta y entra la siguiente
CLIC = 0.04             # el clic de una tarjeta, cuando ya se ve
MOVER_TRAS = 0.3        # el movimiento de un paso empieza esto después de su voz
TERMINAR_TRAS = 0.8     # y termina esto después de ella, si cabe
ESTIRAR = (0.75, 1.35)  # cuánto se puede estirar o encoger el tiempo del motor
PAUSA_PASO = 1.0        # quieto después de la voz y del movimiento de cada paso
PAUSA_ULTIMO = 2.0      # y después del nudo apretado
CORTADO = 2.0           # lo menos que se ve un nudo con las puntas ya cortadas; al ir al pulso de la música, hasta medio menos
VOZ_PASOS = 0.6         # la voz del paso 1, después del corte
VOZ_APERTURA = 1.0
FIN_APERTURA = 1.0      # quieto después de la voz de la apertura
MARGEN = {"materiales": 1.0, "verificacion": 1.2, "seguridad": 1.0}
# Los que ya tienen su 4K final: en ellos la última frase de la seguridad se va 0,3 s antes que su tarjeta, y así quedan.
SEGURIDAD_HECHA = ("as-de-guia", "eslinga-de-andamio", "amarre-cuadrado", "ballestrinque")
MINIMO = {"apertura": 6.0, "materiales": 3.0}
VOLTEAR = 1.4           # lo que tarda el nudo en voltearse
# El capítulo de errores con el error animado (T21e; T22b, segunda parte): la velocidad de cada pieza.
TERMINAR_RAPIDO = 4.0   # s: el nudo terminado con el error, en cámara rápida
LENTO_PUNTAS = 0.6      # cuánto se frena la cámara rápida al empezar y al terminar (0: pareja; 1: se detiene)
VEL_FALLA = 1.5         # el uso (la falla y el bien hecho que aguanta), a esta velocidad
USO_LARGO = 6.2         # s: si a VEL_FALLA un uso dura en el video más que esto, va más rápido, para durar esto
VEL_FALLA_MAX = 2.0     # y hasta aquí
PAUSA_FALLA = 0.6       # s quieto al terminar el uso con el error, antes del corte
VEL_VUELTA = 2.0        # la vuelta atrás del error: sus cuadros al revés
VEL_CORRECTO = (1.0, 3.0)   # el paso correcto, entre estas velocidades, para terminar con su frase
PAUSA_CORRECTO = 1.0    # s en el paso correcto, con la ✓, antes del corte al uso bien hecho
PAUSA_BIEN = 1.2        # s quieto al final del uso bien hecho
VEL_ERROR = 2.0         # lo más que se acelera el atado del error, para llegar a tiempo con su frase
TERMINAR_MIN = 2.5      # s: lo menos que dura la cámara rápida del nudo terminado con el error
ATAR_PLANTILLA = 4.5    # s: en una plantilla, el nudo entero con el error, en cámara rápida
REHACER = (4.5, 7.0)    # s: y el bien hecho, que se rehace, entre estos dos, para terminar con su frase
PESO_SERIE = 4.0        # al rehacerlo, los pasos en que se tira fuerte (las series) van esto más despacio
VEL_CUERPO_CORTO = 4.0  # s: un uso con cuerpos que dura menos que esto va a velocidad real, para que se vea
ANTES_DE_MOVER = 0.6    # s: con cuerpos, un uso se ve desde esto antes de que se muevan, y su cláusula empieza con ellos
MUEVE_CUERPO = 1.0      # d: lo que se corre una esquina del cuerpo cuando ya se ve que se mueve
# Una tabla que se zafa y cae: el video corta cuando toca la mesa, y la caída, de 0,17 s, va a velocidad real
# (Gabriel, 30 nov: «Sí a las seis» y «No, a velocidad real»).
CAE = 3.0               # d: lo que tiene que haber subido la punta para que bajar hasta la mesa sea caerse
VEL_ESPERA = 1.2        # entre que termina de girar y cae: más rápido, la cuerda que se acomoda da un brinco
ANTES_DE_TOCAR = 0.05   # s entre que termina la cláusula («se zafa», con la cuerda que sale) y el golpe
FPS_GRUESO = 30         # cuadros por segundo del formato más grueso (la previa): el golpe cae en uno de sus cuadros
ANTES_DE_CAER = 8       # cuadros del motor antes de que caiga, ya a velocidad real: ahí la cuerda empieza a salir
FUERA_CAIDA = ("la cuerda que sale de la punta de la tabla, suelta de golpe, pasa de verdad el umbral de brinco, "
               "y va a velocidad real (Gabriel, 30 nov)")   # por qué ese rato no entra en la cuenta de la calidad
SUAVIZA_VEL = 25        # cuadros del motor en que se pasa de una velocidad a otra
POLAR_TABLA = 1.0       # rad: un uso con la tabla se mira más de lado, para que se note si sube derecha o se inclina
CALLA_QUIETA = 2.0      # s: lo menos que se queda el paso correcto, con la ✓, de un error que se ve quieto
VOZ_QUIETA = 0.35       # s: la voz de un error que se ve quieto empieza esto después de su plano
CERCA_POSTE = 11.0      # d: en un uso, la cámara encuadra la cuerda a menos de esto del poste
HOLGURA_VOLTEO = 0.5    # mientras se voltea, ningún punto de la cuerda a menos de esto por la distancia de la cámara
VOLTEO_ANTES, VOLTEO_DESPUES = 0.5, 0.3   # s: la cámara se aleja esto antes del volteo y vuelve esto después
GOLPE_TRAS = 0.4        # el golpe del cierre, después del corte
VOZ_CIERRE = 1.1        # la voz del cierre, después del golpe
FIN_CIERRE = 1.2
PANTALLA_FINAL = 10.0   # los últimos 10 s, libres a la derecha para YouTube
ANTICIPA = 0.7          # la cámara sale hacia el paso siguiente esto antes de que empiece a moverse

# --------------------------------------------------------------------------
# La cámara
# --------------------------------------------------------------------------
# Una cámara más quieta (Gabriel, 28 nov): sigue menos a la mano, se acerca menos a los cruces y gira
# menos en la apertura y el cierre.
PESO_MANO = {"libre": 0.15, "plantilla": 0.07}   # cuánto mira la cámara a la mano mientras ata
ACERCA_CRUCE = 0.07     # lo que se acerca a un cruce nuevo (en el logaritmo de la distancia)
LIMITE_MANO = 0.3       # lo más que se corre el blanco hacia la mano, en fracción del medio alto
# Los nudos en que la cámara no se corre hacia la mano cerca de una pausa con la punta a la vista (`video.ENCUADRE_PUNTA`): esa toma
# ya la incluye, con el nudo junto al borde. En la cabeza de turco, el video cortaba una décima del nudo 1,5 s al tirar en el paso 4
# y otros 1,5 s al empezar el 5 (25 dic). En los demás no pasa (medido ese día; el nudo aguja roza el borde 0,8 s), y no cambian.
PUNTA_SIN_MANO = {"cabeza-de-turco": 0.3}     # cuánto del corrimiento queda al llegar a esa pausa
PUNTA_SUELTA = 1 / 3    # la parte del movimiento en que se deja de correr, o vuelve a correrse
GIRO_ENTRE_PASOS = math.radians(60)   # en una plantilla, lo más que cambia el ángulo de la cámara de un paso al siguiente
# Las cámaras de un paso que no se eligen solas, por la plantilla y el hito al que llega (Gabriel, 1 dic: «Sí, las cuatro»).
# `sin_giro`: se queda con el ángulo del paso anterior. `llega`: termina mirando desde ahí (en grados: el giro desde la vista
# 3d y el ángulo desde la vertical), bajo, para que se cuenten los ahorcados, que van uno encima del otro; baja desde esa
# parte del movimiento (`desde`) y el paso siguiente sale de ahí.
TOMAS_ELEGIDAS = {"amarre-cuadrado": {"ahorcado-1": {"sin_giro": True}, "ahorcados": {"llega": (-135, 64), "desde": 0.5}}}
# Dónde va la ✓ de una cosa de la revisión: en la última vuelta, donde pasa por encima del palo de arriba, y no en la mitad
# de su tramo, que cae por debajo, en la esquina de los ahorcados.
MARCA_ARRIBA = {"amarre-cuadrado": ("vueltas",)}
# Las marcas de «Cómo saber que quedó bien» que no señalaban lo que dicen (25 dic): al apretar, la cuerda corre por el nudo, y el
# tramo de la especificación, medido en el último paso, se iba con ella (en la braza, 23 d, hasta la punta). Por nudo y etiqueta:
# desde dónde hasta dónde encuadra la cámara y el punto de la ✓, en d a lo largo de la cuerda ya apretada, y, si hace falta, lo que
# cambia de su toma: la altura (`polar`, desde la vertical), la parte del cuadro que usa (`area`, para que quepa la etiqueta) o el
# punto que enfoca, si no es el de la ✓ (`foco`, en d; el foco va en el nombre del cuadro).
# Un nudo que se vuelve a atar los mueve: lo cuida test_montaje_de_todos.
MARCA_APRETADA = {
    "amarre-diagonal": {"La vuelta de braza, apretada": (0, 73.8, 25)},
    # 26 dic: la ✓ caía en el palo. Encuadra y enfoca lo mismo que la previa aprobada: ningún cuadro cambia de nombre.
    "amarre-tripode": {"Dos ahorcados en cada hueco": (380.62, 453, 410, {"foco": 416.8})},
    "arnes-de-hombre": {"La gaza sale a un costado": (28, 86, 62), "Sobre la vuelta, bajo el firme": (34, 80, 66)},
    "as-de-guia-espanol": {"Dos gazas arriba, firmes abajo": (40, 192, 71), "Un lazo abraza cada gaza": (54, 80, 172)},
    "constrictor": {"Salen bajo la diagonal": (21, 59, 23)},
    "eslinga-de-barril": {"Por el centro de la base": (26, 80, 37, {"polar": 1.0})},
    "mariposa-alpina": {"La gaza sale entre los firmes": (80, 157, 112), "Del tamaño que necesitas": (100, 140, 116),
                        "La gaza no se cierra": (80, 157, 122), "Aguanta hacia los dos lados": (80, 157, 150)},
    "media-llave-y-dos-cotes": {"Los cotes, solo en el firme": (44, 112, 93)},
    "nudo-de-liberacion-rapida": {"El chicote queda suelto": (63.4, 107.2, 102)},
    "ocho": {"Salen por lados opuestos": (10, 46, 39), "Encima y debajo, alternando": (16, 40, 22),
             "Sobra el ancho de tu mano": (18, 58.8, 58.3, {"area": (0.05, 0.05, 0.72, 0.78)})},
    "ocho-doble": {"Sobra el ancho de tu mano": (118, 160.3, 159.9)},
    # 27 dic: «Chicotes hacia afuera» caía en un tramo tapado por la vuelta. Encuadra y enfoca lo mismo que la previa.
    "pescador-doble": {"Vueltas juntas, sin montarse": (164, 196, 180),
                       "Chicotes hacia afuera": (178.7, 199.2, 194.7, {"foco": 189.0})},
    "puno-de-mono": {"Tres sobre tres en cada cara": (122, 470, 269), "El chicote, escondido": (122, 470, 412),
                     "Redondo y firme": (122, 470, 375)},
    "rizo": {"Queda plano": (72, 95.3, 80)},
    "silla-de-bombero": {"Cada gaza, con su cote": (60, 80, 72), "Del tamaño que necesitas": (84, 164, 148)},
    "simple": {"Encima y debajo, alternando": (17, 38, 24), "Sobra el ancho de tu mano": (18, 47.9, 47.4)},
    "tensor": {"El primer lazo la aprieta": (30, 80, 39)},
    "tensor-ajustable": {"Dos vueltas dentro de la gaza": (72, 100, 82)},
    "vuelta-de-braza": {"Tres vueltas en su tramo": (22, 84, 73), "Juntas y apretadas": (22, 84, 56)},
    "vuelta-de-cornamusa": {"Una vez bajo cada cuerno": (24, 46, 41)},
}
# Las etiquetas que van a la izquierda de su ✓: a la derecha tapaban lo que señalan. En el rizo, el borde del nudo (26 dic); en el
# ballestrinque doble, la diagonal que nombra la voz, y en el amarre diagonal, el chicote enrollado (28 dic).
ETIQUETA_IZQUIERDA = {"rizo": ("Por el mismo borde", "Queda plano"), "ballestrinque-doble": ("Sale bajo la diagonal",),
                      "amarre-diagonal": ("La vuelta de braza, apretada",)}
# Lo que gira la luz del estudio en ese capítulo (25 dic). En la vuelta de braza, el enrollado queda en la cara del palo que da la
# espalda a la ventana, y con la cuerda negra casi no se veía. El capítulo empieza con un corte de toma: la luz no salta en una.
LUZ_REVISA = {"vuelta-de-braza": math.radians(70)}
# Los nudos que quedan en la sombra de su palo con el sol de lado (`armado.SOL_APERTURA`) en «Seguridad» o en el cierre: ahí el sol
# les da del otro lado, el mismo en los dos y en el reel, para que la luz no salte (25 dic). Lo que tapa el palo de lo que se ve
# del nudo, en el peor de esos planos, con el sol de un lado y del otro: la media llave, 68 y 12 %; la presilla, 49 y 16; la
# liberación rápida, 53 y 4; la braza, solo en «Seguridad», 39 y 8. En los demás no pasa del 26 %, o no mejora.
SOL_OTRO_LADO = {"media-llave-y-dos-cotes", "nudo-de-liberacion-rapida", "presilla-de-alondra", "vuelta-de-braza"}
# Los números de las vueltas, encima de cada una en el paso a paso (Gabriel, 2 dic: «en el andamio, estaría bueno que
# arriba de cada vuelta saliera un número para saber de cuál se está hablando»): en cada paso, el segmento de cada número.
# Van aquí y no en la especificación, que está en la huella del atado. La 2 se hace seno en el paso 3.
NUMEROS = {"eslinga-de-andamio": {
    1: {"1": "vuelta-1", "2": "arriba-2", "3": "vuelta-3"},
    2: {"1": "vuelta-1b", "2": "arriba-2", "3": "vuelta-3"},
    3: {"1": "vuelta-1b", "2": "seno-mesa", "3": "vuelta-3"},
    4: {"1": "vuelta-1b", "2": "anillo", "3": "vuelta-3d"}}}
NUMERO_DICHO = {"1": "uno", "2": "dos", "3": "tres"}   # sale cuando la voz lo nombra, no antes de que esté la vuelta
ALTO_NUMERO = 1.2       # d sobre lo más alto de su vuelta
RADIO_NUMERO = 34.0     # px de CSS: el del círculo (render/tarjetas/tarjetas.js, RADIO_NUMERO)
AIRE_NUMERO = 8.0       # px de CSS entre el círculo y la cuerda
SUAVE_NUMERO = 0.3      # s: su lugar, promediado, para que no salte de un nodo a otro
NUMERO_TRAS = 0.6       # s después de que empieza el paso a paso, si el primer paso no se mueve
POLAR_REVISA = 0.42     # el plano cenital de la revisión, desde la vertical (unos 24°)
SEMIANCHO_REVISA = 4.5  # d: lo más cerca que encuadra la revisión, y el paso que corta las puntas (`_cuadros_corte`)
POLAR_APERTURA = 1.2     # la apertura, el cierre y los quietos del campamento, bajos: se ven los árboles (T20a)
GIRO_APERTURA = 0.3     # rad que gira la cámara alrededor del nudo en la apertura
# Un nudo que se abre desde otro lado: el azimut del medio de su apertura, en el video y en el reel, y lo que gira. El refuerzo de
# cabo (Gabriel, 23 dic: «Sí, del otro lado»): desde el de los demás se veían la punta cortada, en el hueco que dejan las vueltas
# de encima, y la mesa iluminada por las rendijas. Más allá de esos giros asoma una de las dos puntas. El sol se queda donde
# estaba (`Montaje.sol_de`): así el cierre y lo demás del campamento no cambian.
# El puño y la mariposa (25 dic), que van de cerca (SOLO_EL_NUDO): desde el de los demás asomaba el canto de la mesa, con una mancha
# oscura, porque ahí el sol lo roza.
APERTURA_LADO = {"refuerzo-de-cabo": (math.radians(13), math.radians(4), 0.1),
                 "puno-de-mono": (math.radians(-3), math.radians(-5), 0.3),
                 "mariposa-alpina": (math.radians(-10), math.radians(-5), 0.3)}
# Y el azimut del cierre de esos dos en el video: desde la toma más cercana, el firme subía por detrás del nombre.
CIERRE_LADO = {"puno-de-mono": math.radians(-73), "mariposa-alpina": math.radians(-66)}
# Y el azimut de «Seguridad» en la mariposa, también de cerca (28 dic): con todo el firme y de lejos, el nudo medía cerca del 5 %
# del alto. Va encima de su tarjeta; desde ahí se ven la gaza abierta y los dos firmes, y no asoma el canto de la mesa. El puño, ya
# aprobado, se queda como está.
SEGURIDAD_LADO = {"mariposa-alpina": math.radians(132)}
AREA_SEGURIDAD = (0.20, 0.08, 0.95, 0.60)
AREA_APERTURA = (0.32, 0.06, 0.95, 0.70)   # el nudo, lejos de la tarjeta del nombre (abajo a la izquierda)
# En el cierre, el nudo va abajo: el nombre ocupa la izquierda a media altura y, en los últimos 10 s,
# los elementos de YouTube la derecha (T22a). En el reel, entre el nombre y los subtítulos.
AREA_CIERRE = (0.30, 0.70, 0.92, 0.95)
AREA_CIERRE_VERTICAL = (0.08, 0.47, 0.92, 0.63)
AREA_CIERRE_TABLA = (0.08, 0.50, 0.92, 0.66)   # la de la eslinga: su nombre va en dos renglones y la dirección llega al 51 %
# Los otros a los que la dirección tapaba el nudo (25 dic), medidos en los 36: casi todos tienen el nombre en dos renglones. En la
# silla, un poco menos alta: con la de la tabla, el nudo llegaba al subtítulo.
CIERRE_BAJO = {**dict.fromkeys(("arnes-de-hombre", "ballestrinque-doble", "media-llave-y-dos-cotes", "presilla-de-alondra",
                                "vuelta-de-cornamusa"), AREA_CIERRE_TABLA),
               **dict.fromkeys(("eslinga-de-barril", "refuerzo-de-cabo"), (0.08, 0.512, 0.92, 0.662)),
               "silla-de-bombero": (0.08, 0.50, 0.92, 0.645)}
AREA_CIERRE_AMARRE = (0.08, 0.53, 0.92, 0.67)  # la de los amarres, por lo mismo: los palos quedan debajo de la dirección
FIN_DIRECCION = 0.516   # del alto: hasta donde llega la dirección del visor en el cierre del reel, con un poco de aire
AREA_CIERRE_CRUZ = (0.08, 0.505, 0.92, 0.622)  # con los palos cruzados, uno viene hacia la cámara: así cabe sobre el subtítulo (1 dic)
AREA_APERTURA_AMARRE = (0.05, 0.30, 0.95, 0.64)   # en el reel: su nombre va en dos renglones y llega al 28,6 % del alto
SOL_AMARRE = math.radians(37)   # lo que se aparta el sol de la cámara en la seguridad y el cierre de un amarre: casi de frente
# El cuidado de los nudos sobre un palo, del lado del sol: a contraluz se veían casi negros. Por nudo, cuánto se aparta la
# cámara del sol (grados) y su altura (desde la vertical). El sol les da por detrás: en los tres primeros las vueltas se ven
# igual desde ahí, con el palo de costado; en los demás el palo tapa el nudo, y van a 45° y desde más arriba.
SOL_PALO = {**dict.fromkeys(("ballestrinque", "ballestrinque-doble", "constrictor"), (-40, POLAR_APERTURA)),
            **dict.fromkeys(("fugitivo", "media-llave-y-dos-cotes", "nudo-de-liberacion-rapida", "presilla-de-alondra",
                             "tensor", "vuelta-de-braza"), (45, 0.9))}
# Los nudos con mucha cuerda por fuera, que la apertura y el cierre encuadran solos (`_solo_el_nudo`): con todo el tramo de la ficha,
# el puño de mono medía el 11 % del alto del cuadro y la mariposa alpina, el 7 %. El firme sale por el borde.
SOLO_EL_NUDO = {"puno-de-mono", "mariposa-alpina"}
AIRE_NUDO = 2.0         # d de firme que se ven antes del primer cruce, como poco
GIRO_CIERRE = 0.1       # rad que gira la cámara alrededor del nudo en el cierre
# Dos tomas del cierre a menos de esto de la misma distancia empatan, y gana la que tiene el sol más de frente (Gabriel, 2
# dic: «Sí, arréglalo»). En el as de guía, las de punta, a 90° de cada lado, quedaban a 84,1 y 84,2, y una diferencia de
# 0,01° en el paso a paso hacía que el 4K eligiera la del otro lado que la previa. En la eslinga empataban igual, y desde
# el lado del sol la tabla tapaba el nudo: esas no sirven, como en el reel (`_tabla_delante`).
EMPATE_TOMA = 0.005
TASA_CIERRE = 0.04      # por segundo, en el logaritmo de la distancia: el alejamiento del cierre
TASA_FINAL = 0.03       # y el de la pantalla final, quieta, hecho en la composición
# El final del video (Gabriel, 2 dic: «me gusta como está centrada la tabla y el nudo del as de guía, pero del amarre
# cuadrado y el andamio no»; eligió la C): en los últimos PANTALLA_FINAL s, la cámara se mueve hasta dejar la mesa como en
# el as de guía. AREA_FINAL es la caja de su mesa (x0, y0, x1, y1) en el último cuadro de su previa del 1 dic.
AREA_FINAL = (0.25, 0.582, 0.819, 1.009)
FIN_NOMBRE_CIERRE = 0.66   # del alto: hasta donde llega la dirección del cierre del video, con un poco de aire
IGUAL_FINAL = 0.03         # si el final quieto ya deja la mesa así, se queda como está (el as de guía, a 0,022)
MUEVE_FINAL = 6.0          # s que tarda la cámara en llegar; después sigue alejándose despacio (TASA_FINAL)
ACERCA_QUIETO = 0.06    # lo que se acerca un cuadro quieto (en el logaritmo)
X_TARJETA = -0.35       # dónde suena una tarjeta del horizontal (de −1 a 1)
X_TARJETA_VERTICAL = 0.0

PENDIENTE = {"errores": "Pendiente: la animación de cada error y de lo que pasa al usarlo",
             "aplicacion": "Pendiente: la escena de la aplicación, con su utilería"}


class MontajeError(ValueError):
    """El video no se puede montar así."""


# --------------------------------------------------------------------------
# Lo que sale
# --------------------------------------------------------------------------
@dataclass
class Dicho:
    """Una locución puesta en el video: cuándo empieza (s), su parte y su capítulo."""
    t: float
    clave: str
    capitulo: str
    locucion: object

    @property
    def fin(self) -> float:
        return self.t + float(self.locucion.segundos)


@dataclass
class Plano:
    """Un tramo seguido de cuadros con la misma escena: [desde, hasta) en cuadros del video."""
    capitulo: str
    escena: str
    tipo: str               # «orbita», «pasos», «revisa», «quieto», «cierre», «final», «anima» (el error, T22b)
    desde: int
    hasta: int
    pendiente: str | None = None
    utileria: list | None = None   # las mallas de la utilería que se ve en el plano (el poste de la falla)
    real: list | None = None       # en «practica», los tramos de cuadros en que el motor va a velocidad real
    cuerpos: bool = False          # la utilería son los cuerpos que se mueven, en lugar del anfitrión
    suelta: int | None = None      # el cuadro desde el que una cuerda se suelta de golpe: no cuenta en la calidad
    clave: str = ""                # en «practica», la de su plano (nudos/planos.py)


@dataclass
class Quieto:
    """El render de un cuadro quieto: la cuerda, su cámara (la del render entero) y su escena."""
    X: np.ndarray
    camara: dict
    escena: str
    resaltado: tuple | None = None
    visible: float | None = None
    foco: np.ndarray | None = None
    zoom: float = 1.0       # lo más que se acerca la composición: el render va a esta escala
    cinta: bool = True      # si las puntas llevan la cinta (`video.Cuadro.cinta`)
    firme: np.ndarray | None = None     # hasta dónde sigue el firme que se dibuja (`video.Cuadro.firme`)
    mallas: list | None = None      # lo que va en lugar del anfitrión (una forma sobre una tabla, nudos/otros.py)


@dataclass
class Montaje:
    slug: str
    formato: str
    fps: int
    cuadros: list           # video.Cuadro, con su cámara, su escena y su capítulo
    planos: list
    tarjetas: list          # las de render/tarjetas/tarjetas.js, en s del video
    dichos: list
    eventos: list           # foley.Evento: las tarjetas y el golpe
    capitulos: list         # (capítulo, inicio, fin) en s
    golpe: float | None
    quietos: dict           # clave → Quieto
    pasos: tuple = (0.0, 0.0)    # (inicio, fin) del paso a paso: el video del visor
    h: float = 0.2
    practica: object = None      # los cuadros de «En la práctica» (`video.practica`), para dibujarlos
    sol_de: dict | None = None   # la cámara que pone el sol del campamento, si no es la primera (APERTURA_LADO)

    @property
    def duracion(self) -> float:
        return len(self.cuadros) / self.fps


# --------------------------------------------------------------------------
# Las voces
# --------------------------------------------------------------------------
@dataclass
class Estimada:
    """Una locución que todavía no se generó: su texto, lo que dura (`guion.estimar`) y sus
    palabras con los tiempos estimados. Sirve para medir el video sin la tarjeta."""
    texto: str
    segundos: float
    palabras: list
    audio: object = None


def estimada(texto: str) -> Estimada:
    from .guion import estimar
    from .tarjetas import palabras
    from .voz import Palabra
    ps = [Palabra(p["texto"], p["texto"], p["desde"], p["hasta"]) for p in palabras(texto, 0.0)]
    seg = max(estimar(texto), (ps[-1].fin + 0.3) if ps else 0.0)
    return Estimada(texto, seg, ps)


def voces_estimadas(partes) -> dict:
    return {p.clave: estimada(p.voz) for p in partes}


def frases(L) -> list:
    """Las frases de una locución (las que terminan en punto), cada una como una locución aparte:
    su pedazo de audio y sus palabras con los tiempos desde su comienzo. Se corta en el medio del
    silencio entre una frase y la siguiente. Así el video pone cada frase sobre lo que dice (los
    errores, T22b). Con una sola frase, la locución tal cual."""
    return _cortar(L, {i for i, p in enumerate(L.palabras) if p.texto.rstrip().endswith((".", "?", "!"))})


def _en_tres(fr: list) -> list:
    """Las frases de un error de dos, en tres: la primera también dice qué pasa («…: no las abraza, y la
    tabla se voltea.»), y se corta en sus dos puntos o, sin ellos, en su última coma. Así lo que pasa espera
    a que se vea. Si no tiene dónde, tal cual."""
    if len(fr) != 2:
        return fr
    ps = fr[0].palabras
    for signo in (":", ","):
        cortes = [i for i, p in enumerate(ps[:-1]) if p.texto.rstrip().endswith(signo)]
        if cortes:
            return [*_cortar(fr[0], {cortes[-1]}), fr[1]]
    return fr


def _cortar(L, finales: set) -> list:
    """Una locución cortada después de cada palabra de `finales` (su número), en el medio del silencio."""
    from dataclasses import replace

    from .voz import SR
    grupos, actual = [], []
    for i, p in enumerate(L.palabras):
        actual.append(p)
        if i in finales:
            grupos.append(actual)
            actual = []
    if actual:
        grupos.append(actual)
    if len(grupos) < 2:
        return [L]
    cortes = [0.0] + [(a[-1].fin + b[0].inicio) / 2 for a, b in zip(grupos, grupos[1:])] + [float(L.segundos)]
    out = []
    for k, g in enumerate(grupos):
        c0, c1 = cortes[k], cortes[k + 1]
        palabras = [replace(p, inicio=round(p.inicio - c0, 4), fin=round(p.fin - c0, 4)) for p in g]
        texto = " ".join(p.texto for p in g)
        if L.audio is None:
            out.append(Estimada(texto, c1 - c0, palabras))
        else:
            audio = L.audio[int(round(c0 * SR)):int(round(c1 * SR))]
            out.append(replace(L, texto=texto, audio=audio, palabras=palabras, huella=f"{L.huella}-{k + 1}"))
    return out


def _fin_palabras(L) -> float:
    return float(L.palabras[-1].fin) if L.palabras else float(L.segundos)


def _clausula(L, k: int) -> float:
    """Cuándo empieza, en una frase, lo que va después de su coma número k (o la frase, si tiene menos)."""
    ps = L.palabras
    comas = [i for i, p in enumerate(ps[:-1]) if p.texto.rstrip().endswith(",")]
    if k <= 0 or len(comas) < k:
        return float(ps[0].inicio) if ps else 0.0
    return float(ps[comas[k - 1] + 1].inicio)


def _ultima_clausula(L) -> float:
    """Cuándo empieza, en una frase, lo que va después de su última coma (o la frase, sin coma)."""
    ps = L.palabras
    for i in range(len(ps) - 2, -1, -1):
        if ps[i].texto.rstrip().endswith(","):
            return float(ps[i + 1].inicio)
    return float(ps[0].inicio) if ps else 0.0


def voces(partes, aviso=print, revisar: bool = True) -> dict:
    """Las locuciones de las partes con la voz de los videos, como las genera T22a: sin titubeos
    y, con `revisar`, con el reconocimiento de voz revisando que cada una diga su texto. Quedan en
    el caché de la voz y no se generan dos veces."""
    from . import voz as V
    textos = [p.voz for p in partes]
    rev = None
    if revisar:
        from .prueba_sonido import _se_entiende
        rev = lambda ts, ls: _se_entiende(ts, ls, aviso)  # noqa: E731
    locs = V.locuciones_sin_titubeos(textos, V.VOZ, aviso=aviso, revisar=rev)
    return {p.clave: L for p, L in zip(partes, locs)}


# --------------------------------------------------------------------------
# Ayudas
# --------------------------------------------------------------------------
def _pulso(t: float, pulso: float, minimo: float) -> float:
    """El pulso más cercano a t que no cae antes de `minimo`."""
    from .musica import al_pulso
    p = al_pulso(t, 0.0, pulso)
    while p < minimo - 1e-9:
        p += pulso
    return round(p, 6)


def _componentes(c: dict) -> tuple[np.ndarray, float, float, float]:
    d, polar, az = K.angulos(c)
    return np.asarray(c["target"], float), d, polar, az


def _proyectar(c: dict, p, css: tuple[int, int], zoom: float = 1.0) -> tuple[float, float]:
    """Dónde cae el punto p en el cuadro (en px de CSS), con la cámara c y el acercamiento de la
    composición."""
    from .video import _mirar
    M = _mirar(np.asarray(c["pos"], float), np.asarray(c["target"], float))
    q = (np.asarray(p, float) - M[:3, 3]) @ M[:3, :3]
    th = math.tan(math.radians(c["fov"]) / 2)
    x = q[0] / (-q[2] * th * c["aspecto"])
    y = q[1] / (-q[2] * th)
    w, h = css
    return (w / 2 + x * zoom * w / 2, h / 2 - y * zoom * h / 2)


def _ancho(c: dict, factor: float) -> dict:
    """La misma cámara con el campo de visión abierto `factor` veces (en la tangente)."""
    out = dict(c)
    out["fov"] = math.degrees(2 * math.atan(math.tan(math.radians(c["fov"]) / 2) * factor))
    return out


def equivalente(c: dict, zoom: float) -> dict:
    """La cámara que vería lo mismo que el render de c acercado `zoom` en la composición: más
    cerca del blanco. Sirve para medir la cámara y para el foley."""
    if abs(zoom - 1.0) < 1e-9:
        return c
    out = dict(c)
    t = np.asarray(c["target"], float)
    out["pos"] = t + (np.asarray(c["pos"], float) - t) / zoom
    return out


def _con_minimo(pts: np.ndarray, semi: float) -> np.ndarray:
    c = (pts[:, :2].min(axis=0) + pts[:, :2].max(axis=0)) / 2
    caja = np.array([[c[0] + sx * semi, c[1] + sy * semi, 0.0] for sx in (-1, 1) for sy in (-1, 1)])
    return np.vstack([pts, caja])


def _voltear(X: np.ndarray, centro: np.ndarray, u: float, alto: float) -> np.ndarray:
    """El nudo volteado de a poco sobre el eje y (como una página, igual que la vista de atrás
    de la ficha), levantado para que no toque la mesa: u = 0 de frente, 1 de espaldas."""
    th = _giro_volteo(u)
    c, s = math.cos(th), math.sin(th)
    Y = np.asarray(X, float) - centro
    out = np.empty_like(Y)
    out[:, 0] = c * Y[:, 0] + s * Y[:, 2]
    out[:, 1] = Y[:, 1]
    out[:, 2] = -s * Y[:, 0] + c * Y[:, 2]
    out += centro
    out[:, 2] += alto * math.sin(th)
    return out


def _toma_mas_cerca(toma_en, az0: float, pasos: int = 4, sol: float | None = None, sirve=None,
                    luz: float | None = None) -> dict:
    """De las tomas cada 22,5° alrededor de az0 (hasta 90° a cada lado), la más cercana: la que ve
    el nudo más grande en su área. En la franja baja del cierre, visto de punta, el nudo se veía
    diminuto (28 nov). Con `sol` (su azimut), de las de toda la vuelta que lo tienen casi de frente (a SOL_AMARRE, con
    media toma de más): a 90° de cada lado no siempre hay una. Con `sirve`, de las que sirven, si hay. Con `luz` (el
    azimut del sol), de las que empatan (EMPATE_TOMA), la que lo tiene más de frente."""
    azs = [az0 + k * math.pi / 8 for k in (range(-pasos, pasos + 1) if sol is None else range(16))]
    if sol is not None:
        azs = [az for az in azs if abs(math.remainder(sol - az, 2 * math.pi)) < SOL_AMARRE + math.pi / 16]
    todas = [(az, toma_en(az)) for az in azs]
    validas = [t for t in todas if sirve is None or sirve(t[1])] or todas
    if luz is None:
        return min(validas, key=lambda t: K.angulos(t[1])[0])[1]
    cerca = min(K.angulos(c)[0] for _, c in validas)
    empatan = [t for t in validas if K.angulos(t[1])[0] <= cerca * (1 + EMPATE_TOMA)]
    return min(empatan, key=lambda t: abs(math.remainder(luz - t[0], 2 * math.pi)))[1]


def _apertura(spec, toma_en, az0: float, giro: float, n: int, fov: float, asp: float, fps: int, reel: bool = False) -> tuple:
    """Las cámaras de la apertura, que gira `giro` desde `az0`, con la toma `toma_en(az)`. Un nudo que se abre desde otro lado
    (APERTURA_LADO) da también la primera de la de siempre, que es la que pone el sol del campamento."""
    def gira(az0, giro):
        b, dd, po, az = _componentes(toma_en(az0))
        return K.ruta(K.orbita(b, dd, po, az, giro, n, fov, asp), fps).camaras()
    camaras = gira(az0, giro)
    if spec.slug not in APERTURA_LADO:
        return camaras, None
    video, vertical, otro = APERTURA_LADO[spec.slug]
    return gira((vertical if reel else video) - otro / 2, otro), camaras[0]


def _amarre(spec) -> bool:
    """Si es un amarre: su anfitrión son los palos que junta."""
    return spec.anfitrion is not None and spec.anfitrion.tipo in ("cruz", "palos")


def _sol(spec, az_apertura: float) -> float | None:
    """El azimut del sol del campamento en el video, si hay que mirar el nudo del lado del sol: en los amarres, que
    son altos y a contraluz se veían casi negros (Gabriel, 30 nov: «B, casi de frente»)."""
    return _sol_campamento(az_apertura) if _amarre(spec) else None


def _sol_campamento(az_apertura: float) -> float:
    """El azimut del sol del campamento en el video: atrás a la izquierda de la primera cámara de la apertura
    (`aspecto.SOL_CAMPAMENTO`), que mira desde `az_apertura`."""
    from .aspecto import SOL_CAMPAMENTO
    return az_apertura + math.radians(SOL_CAMPAMENTO)


# La tarjeta «Correcto» de un error que no está en un solo paso, por su variante: el título de su paso no dice qué
# hacer (Gabriel, 30 nov). Va aquí y no en la especificación, que cambia la huella de lo que ata el motor.
CORRECTO = {"floja": "Mantén la cuerda tensa"}


def _correcto(spec) -> str:
    """Lo que dice la tarjeta «Correcto» del error de un nudo: lo de su variante o el título de su paso en el video."""
    from .guion import titulo_en_video
    return CORRECTO.get(spec.error.variante) or titulo_en_video(spec, spec.error.paso)


def _de_frente(spec, camara: dict) -> bool:
    """En un nudo con un anillo (el prusik), si la cámara ve la gruesa atravesada y los tramos hacia ella, como la ficha: de lado,
    la gruesa se iba de frente y se le veía la punta. En el refuerzo de cabo, si ve el cabo atravesado: de punta se veían los
    dos cortes del cordel. En los demás nudos, siempre."""
    x, y, _ = np.asarray(camara["pos"], float) - np.asarray(camara["target"], float)
    if spec.anfitrion is not None and spec.anfitrion.tipo == "cabo":
        return abs(y) >= math.cos(math.radians(35.0)) * math.hypot(x, y)
    if not any(c.dos_firmes for c in spec.cuerdas or ()):
        return True
    return -x >= math.cos(math.radians(35.0)) * math.hypot(x, y)


def _tabla_delante(spec, camara: dict, nudo) -> bool:
    """Si la tabla de la eslinga queda entre la cámara y el nudo: si, desde él, sale más hacia la cámara que al otro
    lado."""
    a = spec.anfitrion
    if a is None or a.tipo != "tablon":
        return False
    x = (nudo[:, 0].min() + nudo[:, 0].max()) / 2         # la tabla va a lo largo de x, de -largo a su punta, en 0
    return (x + a.largo > -x) == (camara["pos"][0] < x)


def _palos_bajo_la_direccion(spec, camara: dict) -> bool:
    """Si los palos cruzados de un amarre quedan enteros debajo de la dirección del visor, en el cierre del reel."""
    from .anfitrion import solido
    s = solido(spec.anfitrion)
    f = np.linspace(0, 2 * math.pi, 12, endpoint=False)
    c, z = s.radio * np.cos(f), s.radio * np.sin(f)
    puntas = [np.column_stack(q) for k in (-s.largo / 2, s.largo / 2)
              for q in ((c, 0 * f + k, s.zb + z), (0 * f + k, c, s.zt + z))]
    return min(_proyectar(camara, q, (1, 1))[1] for q in np.vstack(puntas)) > FIN_DIRECCION


def _toma_cierre_vertical(spec, toma_en, az0: float, nudo, sol: float | None = None, luz: float | None = None) -> dict:
    """La toma del cierre del reel: la más cercana (`toma_en` la da por su azimut y su área). Si desde ahí la tabla
    tapa la eslinga, la del lado de su punta, como en el video, y debajo de la dirección (Gabriel, 30 nov). Con el
    sol de un amarre, la que lo tiene casi de frente, también debajo de la dirección («Sí, corrígelo», 30 nov) y encima
    del subtítulo («Sí, las cuatro», 1 dic). Los de CIERRE_BAJO, también debajo de la dirección.
    De las que empatan, como en el video, la que tiene el sol (`luz`) más de frente: si no, la previa y el 4K elegían lados
    opuestos. Los que ya tienen su 4K (SEGURIDAD_HECHA) la eligen como siempre: sus cuadros ya están hechos."""
    if sol is not None:
        if spec.anfitrion.tipo == "cruz":
            return _toma_mas_cerca(lambda az: toma_en(az, AREA_CIERRE_CRUZ), az0, sol=sol,
                                   sirve=lambda c: _palos_bajo_la_direccion(spec, c))
        return _toma_mas_cerca(lambda az: toma_en(az, AREA_CIERRE_AMARRE), az0, sol=sol)
    area = CIERRE_BAJO.get(spec.slug, AREA_CIERRE_VERTICAL)
    c = _toma_mas_cerca(lambda az: toma_en(az, area), az0, sirve=lambda c: _de_frente(spec, c), luz=luz)
    if _tabla_delante(spec, c, nudo):
        c = _toma_mas_cerca(lambda az: toma_en(az, AREA_CIERRE_TABLA), az0 + math.pi)
    return c


def _movimientos(lista: list) -> dict:
    """De cada paso, el primer y el último cuadro de `lista` en que se mueve la cuerda."""
    out: dict = {}
    for j in range(1, len(lista)):
        X, Y = np.asarray(lista[j].X, float), np.asarray(lista[j - 1].X, float)
        if lista[j].paso == lista[j - 1].paso and X.shape == Y.shape and np.abs(X - Y).max() > 1e-4:
            j0, _ = out.get(lista[j].paso, (j - 1, j))
            out[lista[j].paso] = (j0, j)
    return out


def _en_el_cuadro(c: dict, P, css) -> tuple[np.ndarray, np.ndarray]:
    """Dónde caen muchos puntos en el cuadro (px de CSS) y cuántos px mide ahí un diámetro de cuerda."""
    from .video import _mirar
    M = _mirar(np.asarray(c["pos"], float), np.asarray(c["target"], float))
    q = (np.asarray(P, float) - M[:3, 3]) @ M[:3, :3]
    th = math.tan(math.radians(c["fov"]) / 2)
    z = np.maximum(-q[:, 2], 1e-6)
    w, h = css
    uv = np.column_stack([w / 2 + q[:, 0] / (z * th * c["aspecto"]) * w / 2, h / 2 - q[:, 1] / (z * th) * h / 2])
    return uv, h / 2 / (z * th)


def _numeros(modelo, P: dict, lista: list, a: int, fps: float, css, dichos: list) -> list[dict]:
    """Las tarjetas de los números de las vueltas (NUMEROS) en el paso a paso, cuyos cuadros son `lista`, desde el
    cuadro `a` del video. Cada número sale cuando termina de moverse el primer paso, o después, cuando la voz dice «la
    uno», «la dos» o «la tres», y sigue a su vuelta hasta que termina el paso a paso. Mientras un paso se mueve, su tramo
    de la cuerda pasa del del paso anterior al suyo. El número va arriba de su vuelta: más allá de la punta de lo más
    alto de ella que queda más arriba en el cuadro, siguiendo la vuelta; si ahí tapa la cuerda u otro número, en el lugar
    de alrededor que menos los tapa, y cambia de lugar despacio."""
    por_paso = NUMEROS.get(modelo.spec.slug)
    if not por_paso:
        return []
    h = modelo.pasos[-1].h
    tramos = {n: {k: _region_en_paso(modelo, P, n, nombre) for k, nombre in m.items()} for n, m in por_paso.items()}
    mov = _movimientos(lista)
    n1 = min(por_paso)
    hecho = (a + mov[n1][1]) / fps if n1 in mov else a / fps + NUMERO_TRAS     # si no se mueve, cuando ya entró su tarjeta
    voz = next((d for d in dichos if d.clave == f"paso-{n1}"), None)
    palabras = [(w.strip(".,;:").lower(), t0) for w, t0, _ in (palabras_de(voz) if voz is not None else [])]
    claves = sorted({k for m in por_paso.values() for k in m}, key=int)
    desde, anclas = {}, {}
    for k in claves:
        # «Pase tres veces por arriba: la uno, la dos y la tres»: el «tres» de antes no es la vuelta 3.
        dicho = [t0 for (w0, _), (w, t0) in zip(palabras, palabras[1:]) if w0 == "la" and w == NUMERO_DICHO.get(k)]
        desde[k] = max(hecho, dicho[0]) if dicho else hecho + 0.3 * (int(k) - 1)
        js, pts = [], []
        for j, c in enumerate(lista):
            if (a + j) / fps < desde[k] - SUAVE_NUMERO:
                continue
            n = min(max(c.paso, n1), max(por_paso))
            r1, r0 = tramos.get(n, {}).get(k), tramos.get(n - 1, {}).get(k)
            if r1 is None:
                break
            if r0 is not None and n in mov:
                j0, j1 = mov[n]
                u = float(np.clip((j - j0) / max(j1 - j0, 1), 0.0, 1.0))
                r1 = (r0[0] + u * (r1[0] - r0[0]), r0[1] + u * (r1[1] - r0[1]))
            X = np.asarray(c.X, float)
            i0, i1 = (int(np.clip(round(x / h), 0, len(X) - 1)) for x in sorted(r1))
            tramo = X[i0:i1 + 1]
            arriba = tramo[tramo[:, 2] >= tramo[:, 2].max() - 0.3]           # lo más alto de la vuelta, de punta a punta
            js.append(j)
            pts.append(np.concatenate([arriba[0], arriba[-1]]))
        if js:
            anclas[k] = (js, _promedio(np.asarray(pts, float), max(1, int(round(SUAVE_NUMERO * fps)))))
    # El lado de cada número, cuadro por cuadro: de 12 direcciones alrededor de su punto, la de menos encimado.
    lados = np.array([[math.sin(t), -math.cos(t)] for t in np.radians(np.arange(0, 360, 30))])
    lugar: dict = {k: {} for k in anclas}
    antes: dict = {}
    for j, c in enumerate(lista):
        vivos = [k for k in claves if k in anclas and j in anclas[k][0]]
        if not vivos:
            continue
        uv, px = _en_el_cuadro(c.camara, np.asarray(c.X, float), css)
        puestos = []
        for k in vivos:
            js, Q = anclas[k]
            q = Q[js.index(j)].reshape(2, 3) + [0.0, 0.0, ALTO_NUMERO]
            (pa, pb), (ra, rb) = _en_el_cuadro(c.camara, q, css)
            (p0, r0, otra) = (pa, ra, pb) if pa[1] <= pb[1] else (pb, rb, pa)      # la punta que queda más arriba
            sigue = (p0 - otra) / max(float(np.linalg.norm(p0 - otra)), 1e-6)
            cerca = RADIO_NUMERO + AIRE_NUMERO + 0.6 * r0
            mejor = None
            for lejos in (1.0, 1.7, 2.5):           # junto a la vuelta y, si no cabe, un poco más allá
                for v in lados:
                    d = v * cerca * lejos
                    centro = p0 + d
                    tapa = np.maximum(0.0, RADIO_NUMERO + AIRE_NUMERO + 0.5 * px - np.linalg.norm(uv - centro, axis=1)).sum()
                    tapa += sum(1e4 * max(0.0, 2 * RADIO_NUMERO + AIRE_NUMERO - float(np.linalg.norm(centro - o))) for o in puestos)
                    costo = (tapa + 30.0 * (1.0 - float(v @ sigue)) + 40.0 * (lejos - 1.0)
                             + (0.0 if antes.get(k) is None else 0.5 * float(np.linalg.norm(d - antes[k]))))
                    if mejor is None or costo < mejor[0]:
                        mejor = (costo, d, centro)
            antes[k] = mejor[1]
            puestos.append(mejor[2])
            lugar[k][j] = (p0, mejor[1])
    out = []
    w = max(1, int(round(SUAVE_NUMERO * fps)))
    for k in claves:
        if k not in anclas or not lugar[k]:
            continue
        js = sorted(lugar[k])
        p0 = np.array([lugar[k][j][0] for j in js])
        off = _promedio(np.array([lugar[k][j][1] for j in js]), w)
        centro = p0 + off
        ruta = [[round((a + j) / fps, 4), round(float(x), 1), round(float(y), 1)] for j, (x, y) in zip(js, centro)]   # el centro del círculo
        out.append({"tipo": "vuelta", "numero": k, "desde": round(desde[k], 3), "hasta": round(ruta[-1][0], 3),
                    "x": ruta[0][1], "y": ruta[0][2], "ruta": ruta})
    return out


def _promedio(Q: np.ndarray, w: int) -> np.ndarray:
    """El promedio móvil de w filas de Q, con los bordes repetidos."""
    if w <= 1 or len(Q) < 2:
        return Q
    return np.column_stack([np.convolve(np.pad(Q[:, i], (w // 2, w - 1 - w // 2), mode="edge"), np.ones(w) / w, mode="valid")
                            for i in range(Q.shape[1])])


def _giro_volteo(u: float) -> float:
    """El ángulo del nudo cuando lleva u del volteo: arranca y llega despacio."""
    return math.pi * u * u * (3 - 2 * u)


def distancia_libre(X, blanco, polar: float, az: float, holgura: float = HOLGURA_VOLTEO) -> float:
    """Lo más cerca de `blanco` que puede ir una cámara que mira desde (polar, az) sin que ningún
    punto de X le quede a menos de `holgura` veces esa distancia: con la cámara en blanco + d·u, el
    punto p cumple |blanco + d·u − p| ≥ holgura·d para toda d más allá de la raíz mayor de
    (1 − holgura²)·d² − 2·d·(u·(p − blanco)) + |p − blanco|² = 0."""
    u = K.direccion(polar, az)
    P = np.asarray(X, float) - np.asarray(blanco, float)
    q = P @ u
    r2 = np.einsum("ij,ij->i", P, P)
    a = 1.0 - holgura * holgura
    disc = q * q - a * r2
    hay = disc >= 0.0
    return float(np.max((q[hay] + np.sqrt(disc[hay])) / a)) if hay.any() else 0.0


# --------------------------------------------------------------------------
# Lo que mira la revisión (`mira`)
# --------------------------------------------------------------------------
def _partes_del_trazado(slug: str, n: int) -> list[tuple[str, list[int]]]:
    """(segmento, índices de sus puntos) del trazado del paso n, como los lee la especificación."""
    import yaml

    from . import SPECS
    from .spec import _ref
    datos = yaml.safe_load((SPECS / f"{slug}.yaml").read_text(encoding="utf-8"))
    segmentos = datos.get("segmentos") or {}
    trazado = datos["pasos"][n - 1]["trazado"]
    if isinstance(trazado, dict):
        trazado = [r for lista in trazado.values() for r in lista]
    out = []
    for ref in trazado:
        nombre, sel = _ref(ref, MontajeError)
        puntos = segmentos[nombre]
        if isinstance(puntos, dict):
            puntos = next(iter(puntos.values()))
        out.append((nombre, list(range(len(puntos)))[sel]))
    return out


def region_mira(modelo, P: dict, mira: str | None) -> tuple[float, float] | None:
    """El tramo de la cuerda del video (en σ) que mira una cosa de la revisión: un segmento, un
    punto (`chicote-baja[-1]`) o un hito de la plantilla. None si no mira nada: el nudo entero."""
    spec = modelo.spec
    if spec.en_anillo:          # el anillo se mira siempre entero, y la ✓ va al frente (`anillo_en_video.frente`)
        ultima = P[max(P)]
        return 0.0, (len(ultima.X) - 1) * ultima.h
    if mira is None:
        return None
    if spec.plantilla is not None:
        return _region_hito(spec, P, mira)
    return _region_en_paso(modelo, P, max(n for n in P if n <= len(spec.pasos)), mira)


def _en_el_terminado(P: dict, X_f, visible, region):
    """Una región de la última pose (`region_mira`), en el nudo apretado X_f. En un anillo la cuerda corre por el nudo al juntar
    las vueltas (`vueltas_juntas.donde_queda`); con las puntas cortadas, empieza más adelante (`cortado.PoseCortada`); en los
    demás, es la misma."""
    if region is None:
        return None
    quitado = getattr(P[max(P)], "quitado", 0.0)
    if quitado:
        return max(0.0, region[0] - quitado), region[1] - quitado       # lo que se cortó ya no está
    if not np.ndim(visible):
        return region
    from .vueltas_juntas import donde_queda
    return donde_queda(P[max(P)], X_f, region)


def _region_en_paso(modelo, P: dict, ultimo: int, mira: str) -> tuple[float, float] | None:
    """Lo mismo en la pose del paso `ultimo`, en un nudo sin plantilla. None si ese paso no tiene el segmento."""
    spec = modelo.spec
    from .spec import _ref
    nombre, sel = _ref(mira, MontajeError)
    partes = _partes_del_trazado(spec.slug, ultimo)
    base = 0
    for usado, indices in partes:
        if usado == nombre:
            break
        base += len(indices)
    else:
        return None
    paso = spec.pasos[ultimo - 1]
    reparto, h = None, 1.0
    if spec.anfitrion is not None and not spec.anfitrion.en_la_mesa:
        from .anfitrion import _curva, sobre_superficie
        _, _, ctrl_s, _ = _curva(paso, sobre_superficie(spec.anfitrion))
    else:
        from .libre import _curva
        _, h, ctrl_s, reparto = _curva(paso, spec.cuerdas)
    pose = P[ultimo]
    if isinstance(sel, int):
        i = sel if sel >= 0 else sel + len(_indices_completos(spec.slug, nombre))
        if i not in indices:
            return None
        s, (lo, hi) = _en_video(pose, reparto, h, float(ctrl_s[base + indices.index(i)]))
        return max(lo, s - 0.8), min(hi, s + 0.8)
    s0, _ = _en_video(pose, reparto, h, float(ctrl_s[base]))
    s1, _ = _en_video(pose, reparto, h, float(ctrl_s[base + len(indices) - 1]))
    return s0, s1


def _en_video(pose, reparto, h: float, s: float) -> tuple[float, tuple[float, float]]:
    """El σ del video del punto a s a lo largo de la ficha, y el tramo de σ de su cuerda. Con varias
    cuerdas (`dos_cuerdas.PoseCuerdas`), la ficha es una polilínea con las cuerdas una detrás de otra
    (σ = índice × h, `libre._curva`) y el video también, cada una con su depósito y su cola: el punto
    va a su cuerda (`reparto`), al σ de ella (`PoseVideo.en_video`) y de ahí al σ de X. Con una
    cuerda, el de `PoseVideo.en_video`, sin tope."""
    if reparto is None or not hasattr(pose, "cuerdas"):
        return pose.en_video(s), (-math.inf, math.inf)
    k = int(reparto.cuerda[min(max(int(round(s / h)), 0), len(reparto.cuerda) - 1)])
    a, _ = reparto.tramos[k]
    q = pose.cuerdas[k]
    o = float(pose.cortes[k]) * pose.h
    return o + q.en_video(s - a * h), (o, o + (len(q.X) - 1) * pose.h)


def _indices_completos(slug: str, nombre: str) -> list:
    import yaml

    from . import SPECS
    datos = yaml.safe_load((SPECS / f"{slug}.yaml").read_text(encoding="utf-8"))
    puntos = datos["segmentos"][nombre]
    return next(iter(puntos.values())) if isinstance(puntos, dict) else puntos


def _region_hito(spec, P: dict, hito: str) -> tuple[float, float] | None:
    """En una plantilla, el tramo de un hito: lo que agregan los pasos que llegan a él o a uno de
    su familia (`vueltas` es de la familia de `vuelta-2`; `cierre`, de `cierre-1`)."""
    familia = hito.rstrip("s").split("-")[0]
    desde, hasta = [], []
    for p in spec.pasos:
        h = (p.hasta or "")
        if h == hito or h.rstrip("s").split("-")[0] == familia:
            r = P[p.n].resaltado
            if r:
                desde.append(r[0])
                hasta.append(r[1])
    if not desde:
        return None
    return min(desde), max(hasta)


def _marca_arriba(spec, mira: str | None) -> bool:
    """Si la ✓ de lo que mira esta cosa de la revisión va donde la cuerda pasa por encima (`MARCA_ARRIBA`)."""
    return spec.plantilla is not None and mira in MARCA_ARRIBA.get(spec.plantilla.tipo, ())


def _sobre_el_letrero(x: float, y: float, W: int) -> bool:
    """Si la ✓ de la revisión, con su punto en (x, y), cae sobre la tarjeta de capítulo (LETRERO). Mide 72 px; un roce de 6 o
    menos, mientras aparece, no cuenta."""
    x0, y0, x1, y1 = (v * W / 1920 for v in LETRERO)
    r = 30 * W / 1920
    return x0 - r < x < x1 + r and y0 - r < y < y1 + r


def _ultima_por_encima(z: np.ndarray) -> int:
    """El nodo de en medio de la última pasada por encima del palo, entre las alturas de un tramo."""
    arriba = np.flatnonzero(z > z.max() - 0.25)           # d: lo de arriba de cada pasada
    pasadas = np.split(arriba, np.flatnonzero(np.diff(arriba) > 1) + 1)
    return int(pasadas[-1][len(pasadas[-1]) // 2])


# --------------------------------------------------------------------------
# El paso a paso
# --------------------------------------------------------------------------
def _elegidas(spec) -> dict[int, dict]:
    """Lo que no se elige solo de la cámara de cada paso (`TOMAS_ELEGIDAS`), por su número. El anillo se mira más de lado, y la
    cámara llega a él antes de que se ajuste."""
    if getattr(spec, "en_anillo", False):
        from .anillo_en_video import CAMARA, POLAR
        return {len(spec.pasos): {"llega": (0, math.degrees(POLAR)), "hasta": CAMARA}}
    por_hito = TOMAS_ELEGIDAS.get(spec.plantilla.tipo, {}) if spec.plantilla is not None else {}
    return {p.n: por_hito[p.hasta] for p in spec.pasos if p.hasta in por_hito}


@dataclass
class _Paso:
    n: int
    voz: float                    # cuándo empieza su voz
    dura_voz: float
    fin: float                    # cuándo empieza el siguiente (su voz)
    cuadros: list | None = None   # los del motor (a 60 por segundo): (X, visible, fase, resaltado, apretado)
    m0: float = 0.0               # el movimiento, de m0 a m1, al tiempo del motor por `s`
    m1: float = 0.0
    s: float = 1.0
    inicio_apretado: int | None = None   # el primer cuadro del motor que es del apretado
    corta: float | None = None    # si corta las puntas (nudos/cortado.py), cuándo, desde su voz: con un corte de toma, y quieto

    @property
    def corte(self) -> float | None:
        """Cuándo es el corte de toma que muestra las puntas cortadas."""
        return None if self.corta is None else self.voz + self.corta

    @property
    def entra(self) -> float:
        """Desde cuándo se ve: si no se mueve y corta las puntas, desde el corte de toma."""
        return self.voz if self.corta is None or self.cuadros is not None else self.corte


def _cuadros_motor(tramo, pose, apretar: bool) -> list:
    """Los cuadros de un tramo del atado: (X, visible, fase, resaltado, apretado)."""
    fase_de = {}
    for nombre, (f0, f1) in tramo.fases.items():
        for f in range(f0, f1 + 1):
            fase_de[f] = nombre
    vis = tramo.visible
    res = None if apretar else getattr(pose, "resaltado_al_moverse", None) or pose.resaltado
    return [(np.asarray(X, float), None if vis is None else vis[i], fase_de.get(i, "recta"), res, apretar)
            for i, X in enumerate(tramo.X)]


def horario_pasos(modelo, tramos, P: dict, voces: dict, t0: float, fps_motor: float = 60.0,
                  estirar=ESTIRAR) -> list[_Paso]:
    """Cuándo dice cada paso su voz y cuándo se mueve: el movimiento empieza MOVER_TRAS s después
    de la voz y se estira o se encoge entre `estirar` veces su tiempo del motor para terminar
    TERMINAR_TRAS s después de ella. Si aun así no cabe, el paso dura más; si sobra, la pose se
    queda. El último paso lleva el apretado. El que levanta un anillo va con las palabras de su voz
    (`anillo_en_video.al_ritmo`), que también dicen cuándo se cortan sus extremos."""
    from .anillo_en_video import MODO, al_ritmo
    spec = modelo.spec
    por_n = {t.n: t for t in tramos if t.modo != "apretar"}
    apretado = next((t for t in tramos if t.modo == "apretar"), None)
    N = len(spec.pasos)
    out = []
    t = t0
    for p in spec.pasos:
        L = voces[f"paso-{p.n}"]
        v = float(L.segundos)
        paso = _Paso(p.n, t, v, 0.0, corta=-TARJETA_ANTES if hasattr(P.get(p.n), "quitado") else None)
        tramo = por_n.get(p.n)
        if tramo is not None:
            cs = _cuadros_motor(tramo, P[p.n], False)
            if p.n == N and apretado is not None:
                paso.inicio_apretado = len(cs)
                cs = cs + _cuadros_motor(apretado, P[p.n], True)[1:]
            tras, s = MOVER_TRAS, None
            if tramo.modo == MODO:
                cs, tras, paso.corta, s = al_ritmo(cs, tramo.fases, L, estirar, tras, TERMINAR_TRAS, fps_motor)
            paso.cuadros = cs
            T = (len(cs) - 1) / fps_motor
            paso.s = s if s is not None else float(np.clip((v + TERMINAR_TRAS - MOVER_TRAS) / max(T, 1e-6), *estirar))
            paso.m0 = t + tras
            paso.m1 = paso.m0 + T * paso.s
            fin = max(paso.m1, t + v)
        else:
            fin = t + v
        paso.fin = max(fin + (PAUSA_ULTIMO if p.n == N else PAUSA_PASO), (paso.corte or 0.0) + CORTADO)
        out.append(paso)
        t = paso.fin
    return out


def _estado_pasos(pasos: list[_Paso], P: dict, tau: float, h: float, fps_motor: float = 60.0):
    """Lo que se ve en el instante tau del paso a paso: (X, visible, fase, paso, resaltado, foco,
    índice del paso en `pasos`, avance del movimiento o None en una pausa)."""
    from .video import _foco_apretado, _foco_de, _foco_mano, mano
    k = 0
    while k + 1 < len(pasos) and tau >= pasos[k + 1].entra - 1e-9:
        k += 1
    p = pasos[k]
    if p.cuadros is not None and p.m0 - 1e-9 <= tau < p.m1:
        q = (tau - p.m0) / p.s * fps_motor
        j = min(int(q), len(p.cuadros) - 2)
        u = q - j
        a, b = p.cuadros[j], p.cuadros[j + 1]
        X = a[0] + u * (b[0] - a[0])
        # En una plantilla, el apretado no dice hasta dónde se ve: ya se ve toda la cuerda.
        vis = None if (a[1] is None or b[1] is None) else a[1] + u * (b[1] - a[1])
        foco = _foco_apretado(X, vis) if a[4] else _foco_mano(mano(X, h, vis), _foco_de(P[p.n]))
        return X, vis, a[2], p.n, a[3], foco, k, q / (len(p.cuadros) - 1)
    if p.cuadros is not None and tau >= p.m1:
        if p.corta is not None:         # espera el corte de toma, todavía con las puntas
            return p.cuadros[-1][0], None, "pausa", p.n, None, _foco_de(P[p.n]), k, None
        if p.inicio_apretado is not None:
            X, vis = p.cuadros[-1][0], p.cuadros[-1][1]
            return X, vis, "pausa", p.n + 1, None, _foco_apretado(X, vis), k, None
        pose = P[p.n]
    else:
        pose = P[p.n - 1] if (p.cuadros is not None and p.n - 1 in P) else P[p.n]
    return (pose.puntos, getattr(pose, "visible", None), "pausa", pose.n, pose.resaltado, _foco_de(pose), k, None)


def _cruces_nuevos(modelo, n: int) -> list[tuple[float, float]]:
    """Los cruces que forma el paso n (vistos desde arriba, en la mesa), en un nudo libre."""
    if modelo.spec.plantilla is not None or (modelo.spec.anfitrion is not None
                                              and not modelo.spec.anfitrion.en_la_mesa):
        return []
    por_n = {r.n: r for r in modelo.pasos}
    if n not in por_n or n - 1 not in por_n:
        return []
    antes = set(por_n[n - 1].cruces)
    return [tuple(xy) for k, xy in por_n[n].cruces.items() if k not in antes]


def metas_pasos(modelo, pasos: list[_Paso], P: dict, ts: dict, cuadros: list, fps: int, t_desde: float,
                h: float) -> K.Metas:
    """Las metas de la cámara del paso a paso: dentro de un paso, de su toma de partida a la de
    llegada, con el blanco corrido hacia la mano (PESO_MANO) y un acercamiento a cada cruce nuevo;
    en las pausas, la toma del paso con el acimut que sigue girando y el alejamiento que revela, y
    ANTICIPA s antes de moverse, la toma del paso siguiente."""
    from .video import ENCUADRE_PUNTA, mano
    n_cuadros = len(cuadros)
    plantilla = "plantilla" if modelo.spec.plantilla is not None else "libre"
    pesos = PESO_MANO[plantilla]
    movidos = sorted(ts)
    B, D, PO, AZ = np.zeros((n_cuadros, 3)), np.zeros(n_cuadros), np.zeros(n_cuadros), np.zeros(n_cuadros)
    quieto = np.zeros(n_cuadros, bool)
    comp = {n: (_componentes(a), _componentes(b)) for n, (a, b) in ts.items()}
    tarda = {n: (e.get("desde", 0.0), e.get("hasta", 1.0)) for n, e in _elegidas(modelo.spec).items()}

    formato = "vertical" if ts[movidos[0]][0]["aspecto"] < 1 else "horizontal"
    queda = PUNTA_SIN_MANO.get(modelo.spec.slug)
    con_punta = {n for s, n, f in ENCUADRE_PUNTA if queda is not None and s == modelo.spec.slug and f == formato}

    def mezcla(n, u):
        (b0, d0, p0, a0), (b1, d1, p1, a1) = comp[n]
        desde, hasta = tarda.get(n, (0.0, 1.0))
        u = min(1.0, max(0.0, (u - desde) / (hasta - desde)))
        u = u * u * (3 - 2 * u)
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        return b0 + u * (b1 - b0), math.exp(math.log(d0) + u * (math.log(d1) - math.log(d0))), p0 + u * (p1 - p0), a0 + u * da

    for i, c in enumerate(cuadros):
        tau = t_desde + i / fps
        X, vis, fase, n, res, foco, k, avance = _estado_pasos(pasos, P, tau, h)
        p = pasos[k]
        if avance is not None:
            if p.inicio_apretado is not None and avance * (len(p.cuadros) - 1) >= p.inicio_apretado and (p.n + 1) in comp:
                a = p.inicio_apretado
                # En un anillo, la cámara llega cuando terminan de juntarse las vueltas (`vueltas_juntas`).
                junta = sum(c_[2] == "juntar" for c_ in p.cuadros)
                u = min(1.0, (avance * (len(p.cuadros) - 1) - a) / max(1, junta or len(p.cuadros) - 1 - a))
                b, d, po, az = mezcla(p.n + 1, u)
            elif p.n in comp:
                u = avance if p.inicio_apretado is None else min(1.0, avance * (len(p.cuadros) - 1) / p.inicio_apretado)
                b, d, po, az = mezcla(p.n, u)
            else:
                b, d, po, az = mezcla(movidos[0], 0.0)
            # El blanco, corrido hacia la mano (con un tope, para que el nudo no salga del cuadro).
            m = mano(X, h, vis)
            off = pesos * (m - b)
            off[2] = 0.0
            if np.ndim(vis) and p.inicio_apretado is not None:      # el anillo sale del cuadro al apretarlo: se mira el nudo
                a = p.inicio_apretado
                off *= 1.0 - min(1.0, max(0.0, (avance * (len(p.cuadros) - 1) - a) / (0.3 * (len(p.cuadros) - 1 - a))))
            tope = LIMITE_MANO * d * math.tan(math.radians(ts[movidos[0]][0]["fov"]) / 2)
            norma = float(np.linalg.norm(off))
            if norma > tope:
                off *= tope / norma
            for lejos in ([avance] if p.n - 1 in con_punta else []) + ([1.0 - avance] if p.n in con_punta else []):
                q = min(1.0, max(0.0, lejos) / PUNTA_SUELTA)
                off *= queda + (1.0 - queda) * q * q * (3 - 2 * q)
            b = b + off
        else:
            quieto[i] = True
            # Después del paso que se movió: su toma de llegada; ANTICIPA s antes de que se mueva
            # el siguiente, la de partida de ese.
            if p.cuadros is not None and tau >= p.m1:
                hecho = p.n + 1 if p.inicio_apretado is not None else p.n
                j = k + 1
            else:
                hecho = p.n - 1 if p.cuadros is not None else None
                j = k
            while j < len(pasos) and pasos[j].cuadros is None:
                j += 1
            sig = pasos[j] if j < len(pasos) else None
            if sig is not None and sig.n in comp and tau >= sig.m0 - ANTICIPA:
                b, d, po, az = mezcla(sig.n, 0.0)
            elif hecho is not None and hecho in comp:
                b, d, po, az = mezcla(hecho, 1.0)
            elif sig is not None and sig.n in comp:
                b, d, po, az = mezcla(sig.n, 0.0)
            else:
                b, d, po, az = mezcla(movidos[-1], 1.0)
        B[i], D[i], PO[i], AZ[i] = b, d, po, az
    c0 = ts[movidos[0]][0]
    fov, asp = c0["fov"], c0["aspecto"]
    metas = K.Metas(B, D, PO, np.unwrap(AZ), fov, asp)
    # El acercamiento a cada cruce nuevo, cuando la mano pasa junto a él (dos por paso como mucho).
    for p in pasos:
        if p.cuadros is None or p.m1 - p.m0 < 2.0:
            continue
        hechos = []
        for xy in _cruces_nuevos(modelo, p.n):
            j0 = max(0, int((p.m0 - t_desde) * fps))
            j1 = min(n_cuadros, int((p.m1 - t_desde) * fps))
            if j1 <= j0:
                continue
            dist = [np.linalg.norm(mano(cuadros[j].X, h, cuadros[j].visible)[:2] - np.asarray(xy)) for j in range(j0, j1)]
            j = j0 + int(np.argmin(dist))
            tc = j / fps
            if hechos and min(abs(tc - x) for x in hechos) < 1.8:
                continue
            if len(hechos) >= 2:
                break
            hechos.append(tc)
            K.acercar(metas, tc - 0.5, fps, punto=(xy[0], xy[1], 1.0), cuanto=ACERCA_CRUCE)
    K.deriva(metas, quieto, fps)
    return metas


def _sin_cinta(cuadros: list, quietos: dict, X) -> None:
    """Les quita la cinta de las puntas a los cuadros con la cuerda recién cortada, X."""
    for c in (*cuadros, *quietos.values()):
        if c.X is X:
            c.cinta = False


def _giro_del_comienzo(X, h: float) -> float:
    """Cuánto dobla la cuerda, en grados, en sus primeros 2,5 d."""
    u = np.diff(np.asarray(X, float)[:int(round(2.5 / h)) + 1], axis=0)
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    return float(np.degrees(np.arccos(np.clip(np.sum(u[:-1] * u[1:], axis=1), -1, 1)).sum()))


def _firme_sin_gancho(spec, cuadros: list, h: float) -> None:
    """En el paso de `video.FIRME_GANCHO`, mientras el comienzo del firme se enrosca, sus primeros GANCHO_LARGO d se dibujan con
    la forma que tenían antes, que pasa poco a poco a la de después, llevados por la cuerda que les sigue."""
    from .video import FIRME_GANCHO, GANCHO_LARGO
    cs = [c for c in cuadros if c.escena == "estudio" and c.capitulo == "pasos" and c.paso == FIRME_GANCHO.get(spec.slug)]
    giros = [_giro_del_comienzo(c.X, h) for c in cs]
    mal = [i for i, g in enumerate(giros) if g > giros[0] + 35]
    if not mal:
        return
    m, q = int(round(GANCHO_LARGO / h)), int(round(1 / h))
    # Desde el último cuadro sano de antes hasta el primero de después.
    a = max((i for i in range(mal[0]) if giros[i] <= giros[0] + 5), default=0)
    b = min((i for i in range(mal[-1], len(cs)) if giros[i] <= giros[0] + 5), default=len(cs) - 1)

    def ejes(X):
        d = (X[m + q, :2] - X[m, :2]) / np.linalg.norm(X[m + q, :2] - X[m, :2])
        return np.array([[d[0], d[1], 0], [-d[1], d[0], 0], [0, 0, 1]])
    antes, despues = ((X[:m] - X[m]) @ ejes(X).T for X in (np.asarray(cs[i].X, float) for i in (a, b)))
    for i in range(a + 1, b):
        X, t = np.array(cs[i].X, float), (i - a) / (b - a)
        t = t * t * (3 - 2 * t)
        X[:m] = ((1 - t) * antes + t * despues) @ ejes(X) + X[m]
        X[:m, 2] = np.maximum(X[:m, 2], 0.5)
        tramos = np.diff(X[:m + 1], axis=0)
        X[:m] = X[m] - np.cumsum((tramos * (h / np.linalg.norm(tramos, axis=1, keepdims=True)))[::-1], axis=0)[::-1]
        cs[i].X = X


def _firme_que_sigue(spec, cuadros: list, quietos: dict, h: float) -> None:
    """En los nudos de `video.FIRME_SIGUE`, el firme que se dibuja en la mesa del estudio sigue siempre hasta un mismo punto: por
    donde salía al empezar, y FIRME_PASA d (o FIRME_PASA_MAS) más allá de donde llega la cuerda en todo el video. Ahí todavía
    hay mesa, que no cambia. Una forma sobre una tabla, que va en otro lugar, queda como está."""
    from .video import FIRME_PASA, FIRME_PASA_MAS, FIRME_SIGUE, rumbo_firme
    en_mesa = [c for c in cuadros if c.escena == "estudio" and c.practica is None]
    if spec.slug not in FIRME_SIGUE or not en_mesa:
        return
    Xs = [c.X for c in (*en_mesa[::20], en_mesa[-1])]      # los cuadros con que se hace la mesa (`aspecto.escenario_video`)
    orilla = np.min([X[:, :2].min(axis=0) for X in Xs], axis=0), np.max([X[:, :2].max(axis=0) for X in Xs], axis=0)
    X = next((c.X for c in en_mesa if c.capitulo == "pasos"), en_mesa[0].X)
    d, pasa = rumbo_firme(X, h), FIRME_PASA_MAS.get(spec.slug, FIRME_PASA)
    lejos = X[0, :2] + d * min((orilla[int(d[j] > 0)][j] - X[0, j] + math.copysign(pasa, d[j])) / d[j]
                               for j in (0, 1) if abs(d[j]) > 1e-6)
    for c in (*en_mesa, *(q for q in quietos.values() if q.escena == "estudio" and q.mallas is None)):
        c.firme = lejos


def _cuadros_corte(pose, previa: dict, n: int, fps: float, asp: float, area, foco, abajo=None) -> list:
    """Los n cuadros del paso que corta las puntas, después del corte de toma: la cuerda quieta y ya cortada, desde el mismo
    lado que `previa`, la última cámara del paso de antes, y más cerca, porque ya no hay puntas que encuadrar. `abajo` baja el
    nudo en el cuadro (`lado.bajar`)."""
    from .video import POLAR, Cuadro, toma
    c = toma(_con_minimo(pose.puntos, SEMIANCHO_REVISA), pose.polar or POLAR, K.angulos(previa)[2], asp, area, previa["fov"])
    b, d, po, az = _componentes(c if abajo is None else abajo(c))
    metas = K.Metas(np.tile(b, (n, 1)), np.full(n, d), np.full(n, po), np.full(n, az), previa["fov"], asp)
    K.deriva(metas, np.ones(n, bool), fps)
    return [Cuadro(pose.puntos, pose.n, "pausa", None, pose.n, camara=cam, foco=foco) for cam in K.ruta(metas, fps).camaras()]


# --------------------------------------------------------------------------
# El montaje del video completo
# --------------------------------------------------------------------------
def _nudo(P: dict, X: np.ndarray, modelo, visible=None) -> np.ndarray:
    """Los puntos del nudo terminado que encuadra la cámara: el tramo de la ficha del último paso
    (sin el depósito ni lo que sale del cuadro). `visible`: lo que se ve de él apretado."""
    from .video import _nudo_del_video
    ultimo = P[max(n for n in P if n <= len(modelo.spec.pasos))]
    if modelo.spec.plantilla is None and hasattr(ultimo, "tramo_ficha"):
        a, b = _nudo_del_video(ultimo, visible=visible)
        return np.asarray(X, float)[a:b + 1]
    return np.asarray(X, float)


def _solo_el_nudo(spec, X: np.ndarray, h: float, nudo: np.ndarray, centro: np.ndarray) -> tuple:
    """Lo que encuadran la apertura y el cierre, y su centro: el `nudo` de siempre o, en los de SOLO_EL_NUDO, la cuerda del
    primer cruce a la punta: solo el firme sale del cuadro."""
    if spec.slug not in SOLO_EL_NUDO:
        return nudo, centro
    from .cruces import encontrar_cruces
    solo = X[max(0, int((min(min(c.sa, c.sb) for c in encontrar_cruces(X, h)) - AIRE_NUDO) / h)):]
    return solo, (solo.min(axis=0) + solo.max(axis=0)) / 2


def _nudo_de(pose, modelo) -> np.ndarray | None:
    """Los puntos de una pose que encuadra la cámara: en un nudo libre, su tramo de la ficha desde
    antes del primer cruce; en una plantilla, lo que se ve."""
    from .animar import cuerda_visible
    from .video import _nudo_del_video
    if modelo.spec.plantilla is None and hasattr(pose, "tramo_ficha"):
        a, b = _nudo_del_video(pose)
        return np.asarray(pose.puntos, float)[a:b + 1]
    return cuerda_visible(pose.puntos, pose.h, getattr(pose, "visible", None))[0]


def _final(tramos, P: dict, modelo):
    """El nudo terminado y apretado: el último cuadro del apretado (o la última pose) y lo que se
    ve de él. Un anillo, con lo que no se ve ya recogido, como en sus cuadros: la mesa del final se mide con él."""
    apretado = next((t for t in tramos if t.modo == "apretar"), None)
    if apretado is not None:
        X, vis = apretado.X[-1], None if apretado.visible is None else apretado.visible[-1]
    else:
        ultimo = P[len(modelo.spec.pasos)]
        X, vis = ultimo.puntos, getattr(ultimo, "visible", None)
    if np.ndim(vis):
        from .guia_tramos import recogido
        X = recogido(X, vis)
    return np.asarray(X, float), vis


def montar(modelo, tramos, formato: str, voces: dict, partes=None, errores=None, practica=None) -> Montaje:
    """El video completo de un nudo ya atado, en `formato` («horizontal» o «previa»): sus cuadros
    con la cámara, sus tarjetas, sus locuciones y los eventos del sonido. `voces` da la locución de
    cada parte (`voces()` o `voces_estimadas()`). Con `errores` (`video.errores`), el capítulo de
    errores muestra el error con imagen atado, la falla y el paso correcto; sin él, va su hueco, o quieto,
    si no lleva falla (`uso: ninguno`). Con `practica` (`video.practica`), «En la práctica» muestra la escena de la
    utilería con el motor."""
    from . import guion as G
    from . import planos as PL
    from . import tarjetas as T
    from .cortado import con_el_corte
    from .foley import Evento
    from .musica import cancion_de
    from .video import FORMATOS, POLAR, Cuadro, poses_de, toma, tomas, simulacion, visto
    spec = modelo.spec
    F = FORMATOS[formato]
    fps = F["fps"]
    W, H = F["css"]
    asp = F["tam"][0] / F["tam"][1]
    area = F["area"]
    h = modelo.pasos[-1].h
    partes = partes if partes is not None else G.partes(spec)
    faltan = [p.clave for p in partes if p.clave not in voces]
    if faltan:
        raise MontajeError(f"{spec.slug}: faltan las voces de {', '.join(faltan)}")
    por_clave = {p.clave: p for p in partes}
    pulso = cancion_de(spec.slug).pulso
    P = con_el_corte(modelo, {p.n: p for p in poses_de(modelo)})
    X_f, vis_f = _final(tramos, P, modelo)
    nudo_f = _nudo(P, X_f, modelo, vis_f)
    centro_f = np.array([*((nudo_f[:, :2].min(axis=0) + nudo_f[:, :2].max(axis=0)) / 2), 0.8])
    nudo_c, centro_c = _solo_el_nudo(spec, X_f, modelo.pasos[-1].h, nudo_f, centro_f)
    sim, _ = simulacion(modelo, tramos)
    ts, az_libre = tomas(modelo, sim, formato, continuo=GIRO_ENTRE_PASOS, elegidas=_elegidas(spec))

    tarjetas, dichos, eventos, caps = [], [], [], []
    planos_t: list[dict] = []     # cada plano, con su comienzo en s
    quietos: dict = {}

    def decir(clave, t):
        p = por_clave[clave]
        d = Dicho(round(t, 4), clave, p.capitulo, voces[clave])
        dichos.append(d)
        return d

    def tarjeta(d: dict, x=X_TARJETA, sonar=True):
        tarjetas.append(d)
        if sonar:
            eventos.append(Evento("tarjeta", round(d["desde"] + CLIC, 4), x))

    def capitulo(nombre, t_fin_previo, voz_previa, sub="", con_tarjeta=True):
        t0 = 0.0 if not caps else _pulso(t_fin_previo, pulso, voz_previa + 0.2)
        caps.append([nombre, t0])
        if con_tarjeta:
            tarjeta(T._capitulo(nombre, t0, G.NOMBRES[nombre], sub, dura=CAPITULO_TITULO if sub else CAPITULO))
        return t0

    def plano(capitulo_, escena, tipo, desde, **kw):
        planos_t.append({"capitulo": capitulo_, "escena": escena, "tipo": tipo, "desde": desde, **kw})

    # ---- La apertura --------------------------------------------------------------------
    t = 0.0
    ultima_voz = 0.0
    if "apertura" in por_clave:
        capitulo("apertura", 0.0, 0.0, con_tarjeta=False)
        d = decir("apertura", VOZ_APERTURA)
        fin = max(d.fin + FIN_APERTURA, MINIMO["apertura"])
        tarjeta({"tipo": "nombre", "desde": 0.5, "hasta": round(fin - 0.4, 3), "nombre": spec.nombre,
                 "sub": T.GRUPO}, sonar=False)
        plano("apertura", "campamento", "orbita", 0.0)
        t, ultima_voz = fin, d.fin
    # ---- Lo que necesitas ---------------------------------------------------------------
    if "materiales" in por_clave:
        t0 = capitulo("materiales", t, ultima_voz)
        d = decir("materiales", t0 + VOZ_CAPITULO)
        fin = max(d.fin + MARGEN["materiales"], t0 + MINIMO["materiales"])
        tarjeta({"tipo": "materiales", "desde": round(max(d.t - TARJETA_ANTES, t0 + DESPUES_CAPITULO), 3),
                 "hasta": round(fin - 0.3, 3), "texto": spec.materiales or ""})
        plano("materiales", "estudio", "quieto", t0 + CORTE, clave="materiales")
        t, ultima_voz = fin, d.fin
    # ---- El paso a paso -----------------------------------------------------------------
    t0 = capitulo("pasos", t, ultima_voz, con_tarjeta=False)
    pasos = horario_pasos(modelo, tramos, P, voces, t0 + (VOZ_PASOS if caps[:-1] else VOZ_APERTURA))
    total = len(pasos)
    for k, p in enumerate(pasos):
        decir(f"paso-{p.n}", p.voz)
        hasta = (pasos[k + 1].voz - TARJETA_ANTES - ENTRE_TARJETAS) if k + 1 < len(pasos) else p.fin - 0.3
        tarjeta({"tipo": "paso", "desde": round(p.voz - TARJETA_ANTES, 3), "hasta": round(hasta, 3), "n": p.n,
                 "total": total, "titulo": G.titulo_en_video(spec, p.n)})
    plano("pasos", "estudio", "pasos", t0)
    if pasos[-1].corta is not None:
        plano("pasos", "estudio", "corte", pasos[-1].corte)
    pasos_t = (t0, pasos[-1].fin)
    t, ultima_voz = pasos[-1].fin, pasos[-1].voz + pasos[-1].dura_voz
    # ---- Cómo saber que quedó bien ------------------------------------------------------
    revisiones = []
    if spec.video.verificacion:
        t0 = capitulo("verificacion", t, ultima_voz)
        tt = t0 + VOZ_CAPITULO
        lado = "delante"
        for i, r in enumerate(spec.video.verificacion, 1):
            volteo = None
            if r.lado != lado:
                volteo = (tt, tt + VOLTEAR, r.lado)
                tt += VOLTEAR + 0.2
                lado = r.lado
            d = decir(f"revisa-{i}", tt)
            suya = MARCA_APRETADA.get(spec.slug, {}).get(r.etiqueta)
            revisiones.append({"i": i, "revisa": r, "voz": d.t, "fin": d.fin, "volteo": volteo, "lado": lado,
                               "region": suya[:2] if suya else _en_el_terminado(P, X_f, vis_f, region_mira(modelo, P, r.mira)),
                               "punto": suya[2] if suya else None, "toma": suya[3] if suya and len(suya) > 3 else {},
                               "tarjeta": {"tipo": "revisa", "desde": round(d.t - TARJETA_ANTES, 3),
                                           "hasta": round(d.fin + 0.9, 3), "etiqueta": r.etiqueta or "",
                                           **({"izquierda": True} if r.etiqueta in ETIQUETA_IZQUIERDA.get(spec.slug, ()) else {})}})
            tt = d.fin + MARGEN["verificacion"]
        plano("verificacion", "estudio", "revisa", t0)
        t, ultima_voz = tt, revisiones[-1]["fin"]
    # ---- Errores comunes: el error con imagen atado (T21e) o, sin él, su hueco -----------
    horario_err = None
    otros: dict = {"horarios": {}, "poses": {}}

    def otros_errores(tt: float, ultima: float) -> tuple[float, float]:
        """Pone los «otros errores» desde tt (`_otros_errores`). Da cuándo terminan y cuándo calla la voz."""
        otros.update(_otros_errores(spec, errores, [k for k in por_clave if k.startswith("otro-")], voces,
                                    lambda o: _otro_quieto(modelo, o, X_f, errores), tt, ultima))
        for desde_, tipo, kw in otros["planos"]:
            plano("errores", "estudio", tipo, desde_, **kw)
        dichos.extend(Dicho(round(t_, 4), clave, "errores", L) for t_, clave, L in otros["dichos"])
        for d_ in otros["tarjetas"]:
            if d_["tipo"] == "pendiente":
                tarjetas.append(d_)
            else:
                tarjeta(d_)
        return otros["fin"], otros["ultima_voz"]

    if spec.error is not None and "error" in por_clave and errores is not None and spec.error.uso != "ninguno":
        t0 = capitulo("errores", t, ultima_voz)
        horario_err = _horario_errores(spec, errores, tramos, voces["error"], t0)
        for tt_, fr in horario_err["frases"]:
            dichos.append(Dicho(round(tt_, 4), "error", "errores", fr))
        for d_ in horario_err["tarjetas"]:
            tarjeta(d_)
        for clave_, desde_ in horario_err["planos"]:
            plano("errores", "estudio", "anima", desde_, clave=clave_, **_con_que_se_usa(spec, errores, clave_),
                  suelta=_se_suelta(horario_err["reloj"].get(clave_), desde_))
        tt, ultima = otros_errores(horario_err["fin"], horario_err["ultima_voz"])
        t, ultima_voz = tt, ultima
    elif spec.error is not None and "error" in por_clave and spec.error.uso == "ninguno":
        t0 = capitulo("errores", t, ultima_voz)
        hz = _horario_quieto(spec, voces["error"], t0)
        dichos += [Dicho(round(tt_, 4), "error", "errores", fr) for tt_, fr in hz["frases"]]
        for d_ in hz["tarjetas"]:
            tarjeta(d_)
        plano("errores", "estudio", "quieto", t0 + CORTE, clave="error")
        plano("errores", "estudio", "quieto", hz["corte"], clave="error-bien")
        t, ultima_voz = otros_errores(hz["fin"], hz["ultima_voz"])
        otros["poses"]["error"] = _error_quieto(modelo, P)
    elif spec.error is not None and "error" in por_clave:
        t0 = capitulo("errores", t, ultima_voz)
        d = decir("error", t0 + VOZ_CAPITULO)
        tarjeta({"tipo": "error", "desde": round(max(d.t - TARJETA_ANTES, t0 + DESPUES_CAPITULO), 3),
                 "hasta": round(d.fin + 0.6, 3), "titulo": spec.error.titulo})
        plano("errores", "estudio", "quieto", t0 + CORTE, clave="error", pendiente=PENDIENTE["errores"])
        tc = d.fin + 0.8
        tarjeta({"tipo": "error", "si": True, "desde": round(tc, 3), "hasta": round(tc + 2.6, 3),
                 "titulo": _correcto(spec)})
        plano("errores", "estudio", "quieto", tc - 0.1, clave="correcto", pendiente=PENDIENTE["errores"])
        tt, ultima = tc + 2.9, d.fin
        tarjetas.append({"tipo": "pendiente", "desde": round(t0 + CORTE, 3), "hasta": round(tt - 0.2, 3),
                         "texto": PENDIENTE["errores"]})
        t, ultima_voz = otros_errores(tt, ultima)
    # ---- En la práctica: los planos de su escena, con el motor y la utilería, o su hueco ----
    horario_practica = None
    ideas = PL.ideas_de({c: voces[c] for c in por_clave})
    if spec.video.aplicacion is not None and ideas:
        t0 = capitulo("aplicacion", t, ultima_voz, sub=spec.video.aplicacion.titulo)
        hp = PL.horario(spec.video.aplicacion.escena, practica, ideas, t0 + CORTE, primera=t0 + VOZ_CAPITULO + 0.3)
        dichos += [Dicho(tt_, clave_, "aplicacion", L) for tt_, clave_, L in hp.frases]
        t, ultima_voz = hp.fin, hp.ultima_voz
        if practica is not None:
            horario_practica = hp
            _planos_practica(spec, hp, plano, tarjetas)
        else:
            # Sin los cuadros del motor, los mismos tiempos sobre un cuadro quieto, con su aviso.
            plano("aplicacion", "campamento", "quieto", t0 + CORTE, clave="aplicacion",
                  pendiente=PENDIENTE["aplicacion"])
            tarjetas.append({"tipo": "pendiente", "desde": round(t0 + CORTE, 3), "hasta": round(hp.fin - 0.2, 3),
                             "texto": PENDIENTE["aplicacion"]})
    # ---- Seguridad ----------------------------------------------------------------------
    if "seguridad" in por_clave:
        t0 = capitulo("seguridad", t, ultima_voz)
        d = decir("seguridad", t0 + VOZ_CAPITULO)
        fin = d.fin + MARGEN["seguridad"]
        se_va = round(fin - 0.3, 3)
        tarjeta({"tipo": "seguridad", "desde": round(max(d.t - TARJETA_ANTES, t0 + DESPUES_CAPITULO), 3), "hasta": se_va,
                 "frases": frases_dichas(d, None if spec.slug in SEGURIDAD_HECHA else se_va)})
        plano("seguridad", "campamento", "quieto", t0 + CORTE, clave="seguridad")
        t, ultima_voz = fin, d.fin
    # ---- El cierre ----------------------------------------------------------------------
    golpe = None
    t_final = None
    if "cierre" in por_clave:
        t0 = capitulo("cierre", t, ultima_voz, con_tarjeta=False)
        golpe = round(t0 + GOLPE_TRAS, 4)
        eventos.append(Evento("golpe", golpe, 0.0))
        d = decir("cierre", golpe + VOZ_CIERRE)
        fin_cierre = d.fin + FIN_CIERRE
        t_final = fin_cierre + PANTALLA_FINAL
        tarjetas.append({"tipo": "cierre", "desde": round(t0, 3), "golpe": golpe, "final": round(golpe + 1.6, 3),
                         "hasta": round(t_final, 3), "nombre": spec.nombre,
                         "url": G.url(spec.slug).removeprefix("https://"), "grupo": T.GRUPO,
                         **T.letra_cierre(spec.nombre, "horizontal")})
        plano("cierre", "campamento", "cierre", t0)
        plano("cierre", "campamento", "quieto", fin_cierre, clave="final")
        t = t_final
    duracion = t
    n_total = int(round(duracion * fps))

    # ---- Los cuadros de cada plano --------------------------------------------------------
    for k, pt in enumerate(planos_t):
        pt["a"] = int(round(pt["desde"] * fps))
        pt["b"] = int(round(planos_t[k + 1]["desde"] * fps)) if k + 1 < len(planos_t) else n_total
    cuadros: list = [None] * n_total
    planos: list[Plano] = []
    camaras_de: dict = {}       # tipo de plano → cámaras, para continuar o para los cuadros quietos

    def poner(pt, lista):
        for j, c in enumerate(lista):
            c.escena, c.capitulo = pt["escena"], pt["capitulo"]
            cuadros[pt["a"] + j] = c
        planos.append(Plano(pt["capitulo"], pt["escena"], pt["tipo"], pt["a"], pt["b"], pt.get("pendiente"),
                            pt.get("utileria"), pt.get("real"), pt.get("cuerpos", False),
                            None if pt.get("suelta") is None else int(pt["suelta"] * fps), pt.get("clave") or ""))

    def de(tipo):
        return next(p for p in planos_t if p["tipo"] == tipo)

    # El paso a paso primero: su primer cuadro es el último de lo que necesitas.
    pp = de("pasos")
    lista = []
    for j in range(pp["b"] - pp["a"]):
        tau = (pp["a"] + j) / fps
        X, vis, fase, n, res, foco, _, _ = _estado_pasos(pasos, P, tau, h)
        lista.append(Cuadro(X, n, fase, res, n if n <= total else 0, foco=foco, visible=vis))
    metas = metas_pasos(modelo, pasos, P, ts, lista, fps, pp["a"] / fps, h)
    camaras = K.ruta(metas, fps).camaras()
    for c, cam in zip(lista, camaras):
        c.camara = cam
    camaras_de["pasos"] = camaras
    poner(pp, lista)
    tarjetas.extend(_numeros(modelo, P, lista, pp["a"], fps, (W, H), dichos))
    for pt in planos_t:
        if pt["tipo"] == "corte":
            lista = _cuadros_corte(P[total], camaras[-1], pt["b"] - pt["a"], fps, asp, area, centro_f)
            camaras_de["pasos"] = camaras + [c.camara for c in lista]
            poner(pt, lista)

    az_base = K.angulos(camaras[0])[2]
    fov = camaras[0]["fov"]
    sol_de = None

    def toma_nudo(X, polar, az, area_=area, semi=7.0, nudo=None):
        pts = nudo if nudo is not None else X
        return toma(_con_minimo(np.asarray(pts, float), semi), polar, az, asp, area_, fov)

    for pt in planos_t:
        if pt["tipo"] in ("pasos", "corte"):
            continue
        n = pt["b"] - pt["a"]
        if n <= 0:
            continue
        if pt["tipo"] == "orbita":
            camaras, sol_de = _apertura(spec, lambda az_: toma_nudo(X_f, POLAR_APERTURA, az_, AREA_APERTURA, 6.0, nudo_c),
                                        az_base - GIRO_APERTURA / 2, GIRO_APERTURA, n, fov, asp, fps)
            lista = [Cuadro(X_f, total + 1, "pausa", None, 0, camara=cam, foco=centro_c, visible=vis_f)
                     for cam in camaras]
            camaras_de["orbita"] = camaras
            poner(pt, lista)
        elif pt["tipo"] == "revisa":
            lista, cams = _cuadros_revision(modelo, revisiones, X_f, vis_f, nudo_f, h, pt, fps,
                                            camaras_de["pasos"][-1], asp, area, fov, total, W, H, tarjetas)
            for r in revisiones:
                tarjeta(r["tarjeta"], x=r.get("x_sonido", X_TARJETA))
            camaras_de["revisa"] = cams
            poner(pt, lista)
        elif pt["tipo"] == "cierre":
            # El nudo, abajo y quieto en su lugar del cuadro: la cámara gira alrededor de él y
            # retrocede por la recta que la une con él (antes, el nombre lo tapaba, 28 nov).
            c0 = _toma_mas_cerca(lambda az_: toma_nudo(X_f, POLAR_APERTURA - 0.08, az_, AREA_CIERRE, 6.0, nudo_c),
                                 az_base + GIRO_APERTURA, sol=_sol(spec, az_base - GIRO_APERTURA / 2),
                                 sirve=lambda c: not _tabla_delante(spec, c, nudo_f) and _de_frente(spec, c),
                                 luz=_sol_campamento(az_base - GIRO_APERTURA / 2)) if spec.slug not in CIERRE_LADO else \
                toma_nudo(X_f, POLAR_APERTURA - 0.08, CIERRE_LADO[spec.slug], AREA_CIERRE, 6.0, nudo_c)
            b, dd, po, az = _componentes(c0)
            metas = K.Metas(np.tile(b, (n, 1)), np.full(n, dd), np.full(n, po), np.full(n, az), fov, asp)
            K.girar_alrededor(metas, centro_c, GIRO_CIERRE)
            K.retroceder(metas, centro_c, TASA_CIERRE, fps)
            camaras = K.ruta(metas, fps).camaras()
            lista = [Cuadro(X_f, total + 1, "pausa", None, 0, camara=cam, foco=centro_c, visible=vis_f)
                     for cam in camaras]
            camaras_de["cierre"] = camaras
            poner(pt, lista)
        elif pt["tipo"] == "anima":
            lista = _cuadros_errores(pt["clave"], pt["a"], pt["b"], fps,
                                     otros["horarios"].get(pt["clave"], horario_err), errores, modelo, P, az_base,
                                     toma_nudo)
            poner(pt, lista)
        elif pt["tipo"] == "practica":
            pt["real"] = _tramos_reales(horario_practica, pt["a"], pt["b"], fps)
            poner(pt, PL.cuadros(pt["en_tiempo"], pt["a"], pt["b"], fps, horario_practica, practica, spec, asp))
    # Los cuadros quietos: cada uno, un render que la composición acerca despacio.
    for pt in planos_t:
        if pt["tipo"] != "quieto":
            continue
        n = pt["b"] - pt["a"]
        if n <= 0:
            continue
        clave = pt["clave"]
        if clave == "final":
            camaras = _camaras_del_final(camaras_de["cierre"], _mesa_del_final(spec, X_f),
                                         np.vstack([X_f, _anfitrion_puntos(spec)]), n, fps)
            if camaras is not None:
                pt["tipo"] = "final"
                poner(pt, [Cuadro(X_f, total + 1, "pausa", None, 0, camara=cam, foco=centro_f, visible=vis_f)
                           for cam in camaras])
                continue
        quieto, zooms = _quieto(clave, modelo, P, X_f, vis_f, nudo_f, centro_c if clave == "final" else centro_f, camaras_de,
                                n, fps, asp, area, fov, az_base, toma_nudo, otros["poses"])
        quietos[clave] = quieto
        lista = [Cuadro(quieto.X, total + 1, "pausa", quieto.resaltado, 0, camara=quieto.camara,
                        foco=quieto.foco, visible=quieto.visible, quieto=clave, zoom=float(z)) for z in zooms]
        poner(pt, lista)
    if any(c is None for c in cuadros):
        raise MontajeError(f"{spec.slug}: quedaron cuadros sin plano")
    _sin_huecos(spec, planos, cuadros, practica)
    if pasos[-1].corta is not None:
        _sin_cinta(cuadros, quietos, X_f)
    _firme_sin_gancho(spec, cuadros, h)
    _firme_que_sigue(spec, cuadros, quietos, h)
    planos.sort(key=lambda p: p.desde)
    capitulos = [(nombre, t0, caps[k + 1][1] if k + 1 < len(caps) else duracion) for k, (nombre, t0) in enumerate(caps)]
    tarjetas.sort(key=lambda d: d["desde"])
    return Montaje(spec.slug, formato, fps, cuadros, planos, tarjetas, dichos, eventos, capitulos, golpe,
                   quietos, pasos_t, h, practica if horario_practica is not None else None, sol_de)


def _anfitrion_puntos(spec) -> np.ndarray:
    """Hasta dónde llega el anfitrión (de sus datos, `anfitrion.solido`): en la cruz, las puntas de los dos palos; en los
    demás, las esquinas de su caja, en la mesa y a su altura. Sin anfitrión, ninguno."""
    if spec.anfitrion is None:
        return np.zeros((0, 3))
    from .anfitrion import solido
    d = solido(spec.anfitrion).datos()
    r = float(d.get("radio", 0.0))
    uno = (-1.0, 1.0)
    if d["tipo"] == "cruz":
        # El de abajo va a lo largo de y y el de arriba, a lo largo de x: el corte de cada uno en sus dos puntas. Con las
        # esquinas de su caja, el amarre quedaba más alto en el cuadro de lo que llegan los palos.
        m = d["largo"] / 2
        return np.array([[a * r, b * m, d["z_abajo"] + c * r] for a in uno for b in uno for c in uno]
                        + [[b * m, a * r, d["z_arriba"] + c * r] for a in uno for b in uno for c in uno], float)
    if "desde" in d:
        xs = (d["desde"], d["hasta"])
    elif d["tipo"] == "cabo":
        xs = (-d["largo"], 0.0)            # la punta en x = 0 y el cabo hacia -x
    elif "largo" in d:
        xs = (-d["largo"] / 2, d["largo"] / 2)
    else:
        xs = (-r, r)
    y = np.atleast_1d(np.asarray(d.get("y", 0.0), float))
    ancho = float(d.get("ancho", 2 * r)) / 2
    ys = (float(y.min()) - ancho, float(y.max()) + ancho)
    if "alto" in d:
        zt = float(d["alto"])
    else:
        zt = max(float(d.get(k, 0.0)) for k in ("z", "z_abajo", "z_arriba")) + (float(d["grueso"]) / 2 if "grueso" in d else r)
    return np.array([[x, y_, z] for z in (0.0, zt) for x in xs for y_ in ys], float)


def _mesa_del_final(spec, X) -> np.ndarray:
    """Las cuatro esquinas de la mesa del campamento, como la arma `aspecto.escenario_video`: cubre la cuerda y el
    anfitrión, con su margen."""
    from .aspecto import _escenario
    X = np.asarray(X, float)
    m = _escenario(np.vstack([X[::3], X[-1:], _anfitrion_puntos(spec)]), X, 0.0)["mesa"]
    (cx, cy), (sx, sy) = m["centro"], m["semi"]
    return np.array([[cx + i * sx, cy + j * sy, 0.0] for i in (-1, 1) for j in (-1, 1)], float)


def _caja_en(c: dict, P) -> np.ndarray:
    """La caja (x0, y0, x1, y1) de unos puntos en el cuadro, en fracciones."""
    uv = np.array([_proyectar(c, p, (1, 1)) for p in P])
    return np.array([*uv.min(axis=0), *uv.max(axis=0)])


def _toma_final(po: float, az: float, c: dict, mesa, alto, junto: float = 1.0) -> dict:
    """La cámara del último cuadro del video, desde el ángulo `po` y el acimut `az`: la mesa entera en AREA_FINAL, del
    tamaño que cabe y centrada. Si lo más alto de `alto` (la cuerda y su anfitrión) quedara debajo de la dirección
    (FIN_NOMBRE_CIERRE), más chica, con la misma base y el mismo centro de lado a lado. Eso se mira donde más cerca está la
    cámara: al llegar, `junto` veces su distancia del centro de la mesa (después se aleja, `_camaras_del_final`)."""
    from .video import toma
    centro = np.array([*np.asarray(mesa, float)[:, :2].mean(axis=0), 0.0])

    def arriba(cf):
        d = (np.asarray(cf["pos"], float) - centro) * (junto - 1.0)
        return float(_caja_en({**cf, "pos": np.asarray(cf["pos"], float) + d, "target": np.asarray(cf["target"], float) + d},
                              alto)[1])

    def en(area):
        # `video.toma` encuadra la caja de los puntos de la mesa a 1 d de alto y, con la mesa grande, la dejaba un 1,4 %
        # más abajo: se corrige con lo que mide.
        meta, tam = (np.add(area[:2], area[2:]) / 2, np.subtract(area[2:], area[:2]))
        cen, lado = meta.copy(), tam.copy()
        for _ in range(8):
            cf = toma(mesa, po, az, c["aspecto"], (*(cen - lado / 2), *(cen + lado / 2)), c["fov"])
            f = _caja_en(cf, mesa)
            fc, ft = (f[:2] + f[2:]) / 2, f[2:] - f[:2]
            k = float(np.min(tam / ft))
            if abs(k - 1.0) < 1e-3 and np.abs(fc - meta).max() < 1e-3:
                break
            cen, lado = cen + (meta - fc) * lado / ft, lado * k
        return cf

    def con(e):
        return en((cx - e * ancho / 2, y1 - e * alto_, cx + e * ancho / 2, y1))

    cf = en(AREA_FINAL)
    x0, y0, x1, y1 = _caja_en(cf, mesa)
    cx, ancho, alto_ = (x0 + x1) / 2, x1 - x0, y1 - y0
    if arriba(cf) >= FIN_NOMBRE_CIERRE:
        return cf
    # Lo más grande que deja lo más alto justo debajo de la dirección.
    a, b = 0.2, 1.0
    for _ in range(14):
        e = (a + b) / 2
        if arriba(con(e)) >= FIN_NOMBRE_CIERRE:
            a = e
        else:
            b = e
    return con(a)


def _camaras_del_final(cierre: list, mesa, alto, n: int, fps: float) -> list | None:
    """Las cámaras del plano final (Gabriel, 2 dic, «La C»): la cámara sale con la velocidad con que termina el cierre
    y en MUEVE_FINAL s llega a dejar la mesa como en el as de guía (`_toma_final`, donde habría girado el cierre en ese
    tiempo); después sigue alejándose despacio (TASA_FINAL), con el centro de la mesa quieto en el cuadro, para no
    pararse, y llega a esa toma en el último cuadro. None si el final quieto (`_quieto`) ya la deja así: el as de guía."""
    c1, c0 = cierre[-1], cierre[-2]
    k1, k0 = (np.array([*b, math.log(d), po, az]) for b, d, po, az in map(_componentes, (c1, c0)))
    k0[5] = k1[5] + (k0[5] - k1[5] + math.pi) % (2 * math.pi) - math.pi
    v = (k1 - k0) * fps
    po, az = k1[4] + v[4] * MUEVE_FINAL, k1[5] + v[5] * MUEVE_FINAL
    meta = _toma_final(po, az, c1, mesa, alto, math.exp(-TASA_FINAL * (n / fps - MUEVE_FINAL)))
    hoy = _caja_en(_ancho(c1, math.exp(TASA_FINAL * n / fps)), mesa)
    if np.abs(hoy - _caja_en(meta, mesa)).max() < IGUAL_FINAL:
        return None
    t = np.arange(1, n + 1) / fps                            # el primero, un cuadro después del último del cierre
    p = np.array([*np.asarray(mesa, float)[:, :2].mean(axis=0), 0.0])
    s = np.exp(TASA_FINAL * (t - t[-1])) - 1.0                # el alejamiento que deja p en su lugar (`camara.retroceder`)
    blanco = np.asarray(meta["target"], float) + s[:, None] * (np.asarray(meta["pos"], float) - p)
    llega = np.column_stack([blanco, np.full((n, 3), [math.log(meta["d"]), po, az])])
    u = np.clip(t / MUEVE_FINAL, 0.0, 1.0)
    w = (u ** 3 * (10 - 15 * u + 6 * u * u))[:, None]       # sale y llega sin tirón
    k = (1 - w) * (k1 + v * t[:, None]) + w * llega
    return K.Ruta(k[:, :3], np.exp(k[:, 3]), k[:, 4], k[:, 5], c1["fov"], c1["aspecto"]).camaras()


def _quieto(clave, modelo, P, X_f, vis_f, nudo_f, centro_f, camaras_de, n, fps, asp, area, fov, az_base, toma_nudo,
            otros=None):
    """El render de un cuadro quieto y el acercamiento de cada cuadro del plano. `otros`: la pose de cada
    «otro error» que se ve quieto, por su clave, y la del error con imagen (`_error_quieto`), si también."""
    from .video import POLAR, _foco_de
    sube = np.exp(ACERCA_QUIETO * np.linspace(0.0, 1.0, n))       # de 1 a e^ACERCA_QUIETO, parejo
    if clave == "materiales":
        # Termina justo en el primer cuadro del paso a paso: el mismo render, más abierto.
        c = camaras_de["pasos"][0]
        primero = P[min(P)]
        Z = float(sube[-1])
        return Quieto(primero.puntos, _ancho(c, Z), "estudio", primero.resaltado, getattr(primero, "visible", None),
                      _foco_de(primero), Z), sube
    if clave == "final":
        # Sigue alejándose desde el último cuadro del cierre: el render, abierto, y la composición
        # que empieza cerca y va soltando.
        c = camaras_de["cierre"][-1]
        Z = math.exp(TASA_FINAL * n / fps)
        zooms = Z * np.exp(-TASA_FINAL * np.arange(n) / fps)
        return Quieto(X_f, _ancho(c, Z), "campamento", None, vis_f, centro_f, Z), zooms
    if clave == "seguridad" and modelo.spec.slug in SEGURIDAD_LADO:
        nudo_c, centro_c = _solo_el_nudo(modelo.spec, X_f, modelo.pasos[-1].h, nudo_f, centro_f)
        cam = toma_nudo(X_f, POLAR_APERTURA, SEGURIDAD_LADO[modelo.spec.slug], AREA_SEGURIDAD, 6.0, nudo_c)
        return Quieto(X_f, _ancho(cam, 1.0), "campamento", None, vis_f, centro_c, float(sube[-1])), sube
    if clave == "seguridad" or clave == "aplicacion":
        lejos = 2.1 if clave == "seguridad" else 1.5
        sol = _sol(modelo.spec, az_base - GIRO_APERTURA / 2) if clave == "seguridad" else None
        az0 = az_base + (0.9 if clave == "seguridad" else -0.6) if sol is None else sol + SOL_AMARRE
        palo = SOL_PALO.get(modelo.spec.slug) if clave == "seguridad" else None
        if palo is not None:
            az0 = _sol_campamento(az_base - GIRO_APERTURA / 2) + math.radians(palo[0])
        c0 = toma_nudo(X_f, POLAR_APERTURA, az0, area, 6.0, nudo_f)
        b, dd, po, az = _componentes(c0)
        po = po if palo is None else palo[1]       # más alta, a la misma distancia: el nudo no se achica
        cam = {**c0, "pos": b + dd * lejos * K.direccion(po, az)}
        Z = float(sube[-1])
        return Quieto(X_f, _ancho(cam, 1.0), "campamento", None, vis_f, centro_f, Z), sube
    spec = modelo.spec
    if clave == "error" and modelo.error is not None and "error" not in (otros or {}):
        X, resaltado, visible = np.asarray(modelo.error.puntos, float), modelo.error.resaltado, None
        from .dos_cuerdas import es_de_varias
        if es_de_varias(modelo):
            # La ficha del error es una polilínea con las cuerdas una detrás de otra y sin depósito ni cola: en el
            # pescador doble, 799 nodos, y el video dibuja 998 (la previa del 15 dic). Va la pose del video.
            from .dos_cuerdas_dibujo import pose_error_cuerdas
            X, resaltado, visible = pose_error_cuerdas(modelo, P[spec.error.paso])
        e = spec.error.encuadre or spec.encuadre
        pts = X
        if e is not None:
            dentro = ((X[:, 0] > e.x[0]) & (X[:, 0] < e.x[1]) & (X[:, 1] > e.y[0]) & (X[:, 1] < e.y[1]))
            pts = X[dentro] if dentro.any() else X
        c = toma_nudo(X, POLAR, az_base, area, 6.0, pts)
        foco = None if visible is None else _foco_de(P[spec.error.paso])
        return Quieto(X, c, "estudio", resaltado, visible, foco, float(sube[-1])), sube
    otro = (otros or {}).get(clave.removesuffix("-bien"))
    if otro is not None:
        # «Otro error» que no lleva falla: su forma o su variante y, en el otro plano, el mismo paso bien hecho (o el
        # nudo apretado, si la forma lo pide), con la misma toma para que se comparen.
        # El encuadre del error es del principal: una forma va con el suyo o con el del nudo entero.
        from .otros import Quieta
        e, vistas = spec.error.encuadre or spec.encuadre, [otro.puntos, P[otro.n].puntos]
        giro, vertical = 0.0, None          # el paso de una plantilla también lleva `giro`, y es otra cosa
        if isinstance(otro, Quieta):
            # Y con lo que se ve: en una plantilla, la cuerda del paso lleva también lo que falta por atar.
            from .animar import cuerda_visible
            e, giro, vertical = otro.encuadre or spec.encuadre, otro.giro, otro.giro_vertical
            vistas = [cuerda_visible(np.asarray(p.puntos, float), P[otro.n].h, getattr(p, "visible", None))[0]
                      for p in (otro, P[otro.n])]
        region = np.vstack([_dentro(X, e) for X in vistas])
        usado = getattr(otro, "usado", None)
        if usado is not None:       # los palos, enteros: lo que se compara es cómo quedan
            from .cuerpos_video import mallas
            region = np.vstack([region, usado.puntos, *(np.reshape(m["pos"], (-1, 3)) for m in (*mallas(modelo.spec), *usado.mallas))])
        c = toma_nudo(region, POLAR, az_base + math.radians(vertical if asp < 1 and vertical is not None else giro), area, 6.0, region)
        if clave.endswith("-bien") and getattr(otro, "bien", None) is not None and usado is None:
            return Quieto(X_f, c, "estudio", None, vis_f, centro_f, float(sube[-1])), sube
        pose = (usado or P[otro.n]) if clave.endswith("-bien") else otro
        return Quieto(np.asarray(pose.puntos, float), c, "estudio", pose.resaltado, getattr(pose, "visible", None),
                      None, float(sube[-1]), mallas=getattr(pose, "mallas", None)), sube
    if clave == "correcto" and spec.error is not None:
        pose = P[spec.error.paso]
        Xv = pose.puntos
        c = toma_nudo(Xv, POLAR, az_base, area, 6.0, _nudo_de(pose, modelo))
        return Quieto(Xv, c, "estudio", pose.resaltado, getattr(pose, "visible", None), _foco_de(pose),
                      float(sube[-1])), sube
    c = toma_nudo(X_f, POLAR, az_base, area, 6.0, nudo_f)
    return Quieto(X_f, c, "estudio", None, vis_f, centro_f, float(sube[-1])), sube


# --------------------------------------------------------------------------
# El error con imagen (T21e; T22b, segunda parte)
# --------------------------------------------------------------------------
def _con_que_se_usa(spec, err, pieza: str) -> dict:
    """Con qué se dibuja un plano del error además de la cuerda: los cuerpos que se mueven (la tabla, los
    palos), en lugar del anfitrión, o la utilería del uso (el poste), además de él."""
    if mueve := (getattr(err, "movimientos", None) or {}).get(pieza):
        from .cuerpos_video import mallas
        return {"utileria": mallas(spec, mueve), "cuerpos": True}
    return {"utileria": err.utileria if pieza in ("mal", "bien") else None}


def _vel_uso(spec, err, piezas: tuple, fps_motor: float = 60.0) -> float:
    """A qué velocidad va un uso: a VEL_FALLA; si así dura en el video más de USO_LARGO, más rápido, hasta
    VEL_FALLA_MAX; y con cuerpos que se mueven y poco rato, a velocidad real. La misma para todas las `piezas`:
    manda la más larga. Lo que dura es lo que se ve (`_reloj_del_uso`), sin la espera que se recorta."""
    movs = getattr(err, "movimientos", None) or {}
    dura = max(len(_piezas_de(err, p)) - 1 for p in piezas) / fps_motor
    if dura < VEL_CUERPO_CORTO and any(movs.get(p) for p in piezas):
        return 1.0
    largo = max(_reloj_del_uso(spec, err, p, VEL_FALLA, fps_motor).dura for p in piezas)
    return min(VEL_FALLA * max(1.0, largo / USO_LARGO), VEL_FALLA_MAX)


@dataclass(frozen=True)
class Reloj:
    """Qué cuadro del motor se ve en cada instante de un uso: `ts`, los segundos desde el corte, y `ks`, los
    cuadros. `suelta`: si termina con algo que cae (cuando toca la mesa), desde cuándo se suelta la cuerda, y
    `caida`, los cuadros en que empieza a caer y en que toca."""
    ts: np.ndarray
    ks: np.ndarray
    suelta: float | None = None
    caida: tuple[int, int] | None = None

    @property
    def cae(self) -> bool:
        return self.suelta is not None

    @property
    def dura(self) -> float:
        return float(self.ts[-1])

    def q(self, t: float) -> float:
        return float(np.interp(t, self.ts, self.ks))


def _se_suelta(reloj: "Reloj | None", desde: float) -> float | None:
    """El instante del video en que se suelta la cuerda de un uso que empieza en `desde`, o None."""
    return None if reloj is None or reloj.suelta is None else desde + reloj.suelta


def _caida(spec, movs: dict | None) -> tuple[int, int, int] | None:
    """Los cuadros de una tabla que se zafa y cae: cuándo termina de girar, cuándo empieza a caer y cuándo su
    punta toca la mesa. None si nada cae (el palo de un amarre, una tabla que queda arriba)."""
    from .cuerpos_video import CERCA_PUNTA, esquinas
    for nombre, Ms in (movs or {}).items():
        z = np.array([esquinas(spec, M, nombre, CERCA_PUNTA)[:, 2].min() for M in Ms])
        alto = int(np.argmax(z))
        abajo = np.flatnonzero(z[alto:] <= z[0] + 0.3)
        if z[alto] - z[0] < CAE or not len(abajo):
            continue
        toca = alto + int(abajo[0])
        cae = int(np.flatnonzero(z[:toca] >= z[0] + 0.9 * (z[alto] - z[0]))[-1])
        R0 = np.asarray(Ms[0], float)[:3, :3]
        giro = np.array([np.arccos(np.clip((np.trace(np.asarray(M, float)[:3, :3] @ R0.T) - 1) / 2, -1, 1))
                         for M in Ms[:cae + 1]])
        return int(np.flatnonzero(giro >= 0.97 * giro.max())[0]), cae, toca
    return None


def _reloj_del_uso(spec, err, pieza: str, vU: float, fps_motor: float = 60.0) -> Reloj:
    """El reloj de un uso: parejo, a vU, desde un poco antes de que algo se mueva (`_desde_que_se_mueve`)
    hasta el final. Si algo cae (`_caida`), la espera de antes va a VEL_ESPERA y la caída, a velocidad real, y
    el uso termina cuando toca la mesa."""
    q0, fin = _desde_que_se_mueve(spec, err, pieza, vU, fps_motor), len(_piezas_de(err, pieza)) - 1
    caida = _caida(spec, (getattr(err, "movimientos", None) or {}).get(pieza))
    if caida is None:
        return Reloj(np.array([0.0, (fin - q0) / fps_motor / vU]), np.array([q0, float(fin)]))
    gira, cae, toca = caida
    ks = np.append(np.arange(q0, toca), float(toca))
    # El cambio de velocidad termina antes de que la cuerda salga: de golpe, sería un brinco de toda la cuerda.
    v = np.where(ks > cae - ANTES_DE_CAER - SUAVIZA_VEL // 2, 1.0, np.where(ks > gira, VEL_ESPERA, vU))
    v = np.convolve(np.pad(v, SUAVIZA_VEL // 2, mode="edge"), np.ones(SUAVIZA_VEL) / SUAVIZA_VEL, mode="valid")
    ts = np.concatenate([[0.0], np.cumsum(np.diff(ks) / fps_motor / v[1:])])
    return Reloj(ts, ks, float(np.interp(cae - ANTES_DE_CAER, ks, ts)), (cae, toca))


def _desde_que_se_mueve(spec, err, pieza: str, vU: float, fps_motor: float = 60.0) -> float:
    """El cuadro del motor desde el que se ve un uso: con cuerpos, ANTES_DE_MOVER s antes de que alguno se
    mueva. Mientras las manos recogen la cuerda floja (3 s en la eslinga con el error) no pasa nada, y la voz
    ya dijo qué pasa. Si no se mueve en toda la pieza (un amarre bien hecho), como en la falla."""
    movs = getattr(err, "movimientos", None) or {}
    if not movs.get(pieza):
        return 0.0
    from .cuerpos_video import esquinas
    k = None
    for nombre, M in movs[pieza].items():
        P0 = esquinas(spec, M[0], nombre)
        lejos = [np.linalg.norm(esquinas(spec, m, nombre) - P0, axis=1).max() for m in M]
        mueve = np.flatnonzero(np.asarray(lejos) > MUEVE_CUERPO)
        if len(mueve):
            k = int(mueve[0]) if k is None else min(k, int(mueve[0]))
    if k is None:
        return _desde_que_se_mueve(spec, err, "mal", vU, fps_motor) if pieza != "mal" else 0.0
    return max(0.0, k - ANTES_DE_MOVER * fps_motor * vU)


def _se_rehace(spec) -> bool:
    """Si el error no se corrige sino que se rehace: un amarre flojo (T21e, `tasks/t/amarre-flojo.md`)."""
    return getattr(spec, "plantilla", None) is not None


def _rehacer(spec, tramos) -> list:
    """Los tramos con que se rehace el nudo de una plantilla, con cuánto pesa cada uno en su cámara rápida:
    desde la primera serie (las vueltas) hasta el apretado. Los que terminan una serie, en los que se tira
    fuerte en cada vuelta, van PESO_SERIE veces más despacio. Los de `palos_en_uso` terminan en su último paso, del que parte
    su uso (`palos_en_uso.bien_hecho`): al apretarlos, el chicote sale hacia la mano, y brincaría de vuelta a su lugar."""
    from .palos_en_uso import va_aqui
    series = [p.n for p in spec.pasos if p.hasta.isalpha() and p.hasta.endswith("s")]
    desde = min([n for n in series if n <= spec.error.paso] or [spec.error.paso])
    return [(x, PESO_SERIE if x.modo != "apretar" and x.n in series else 1.0)
            for x in tramos if (x.n >= desde if x.modo != "apretar" else not va_aqui(spec))]


def _tiempo_rehacer(partes: list) -> list[float]:
    """Dónde termina cada tramo de `_rehacer`, en partes del tiempo entero (de 0 a 1)."""
    w = np.array([(len(x.X) - 1) * p for x, p in partes], float)
    return (np.cumsum(w) / w.sum()).tolist()


def _horario_errores(spec, err, tramos, L, t0: float, fps_motor: float = 60.0) -> dict:
    """Cuándo va cada pieza del error con imagen (`video.Errores`) y cada frase de su voz. Cuatro
    planos, con un corte entre cada uno:
    - «error»: el error se ata desde el paso anterior mientras la primera frase lo nombra y se
      queda con la ✗; después el nudo se termina con el error en cámara rápida;
    - «mal»: el uso, que falla; lo que va después de la última coma de la segunda frase («y al tirar
      del firme se deshace») empieza con él;
    - «correcto»: con la tercera frase, el error vuelve atrás («deshaz la gaza») y se ata el paso
      correcto, que se queda con la ✓;
    - «bien»: el nudo bien hecho aguanta el mismo uso. Si la voz tiene una cuarta frase, es la de este plano y lo
      espera: la liberación rápida bien hecha, además de aguantar, se suelta con el chicote.
    Si la voz tiene dos frases, la primera dice también lo que pasa, y se corta ahí (`_en_tres`); el atado se
    acelera (VEL_ERROR como mucho) para durar lo que dura decirlo, y la cámara rápida, TERMINAR_MIN s.
    En una plantilla (un amarre flojo, `_se_rehace`), el nudo entero se ata mal en cámara rápida y la ✗ va al
    terminarlo; y no hay vuelta atrás: con la tercera frase se corta al bien hecho, que se rehace acelerado
    hasta el apretado (`_rehacer`)."""
    fr = frases(L)
    junta = len(fr) == 2
    fr = _en_tres(fr)
    rehecho = _se_rehace(spec)
    correcto = _rehacer(spec, tramos) if rehecho else next(x for x in tramos if x.n == spec.error.paso
                                                           and x.modo != "apretar")
    nE, nT = len(err.error) - 1, len(err.terminar) - 1
    vU = _vel_uso(spec, err, ("mal", "bien"), fps_motor)
    reloj = {p: _reloj_del_uso(spec, err, p, vU, fps_motor) for p in ("mal", "bien")}
    # Con cuerpos, el uso se ve un poco antes de su cláusula, que empieza cuando se mueven; si algo cae, la
    # cláusula termina cuando toca la mesa: «se zafa» suena con la cuerda que sale.
    ad = ANTES_DE_MOVER if (getattr(err, "movimientos", None) or {}).get("mal") else 0.0
    if reloj["mal"].cae and len(fr) >= 2:
        ad = max(0.0, reloj["mal"].dura - ANTES_DE_TOCAR - (_fin_palabras(fr[1]) - _ultima_clausula(fr[1])))
    v = t0 + VOZ_CAPITULO
    tA = max(t0 + CORTE + 0.3, v - 0.5)
    fin_voz = v + _fin_palabras(fr[0])
    vA, dB = 1.0, TERMINAR_RAPIDO
    if rehecho:
        vA = (nE + nT) / fps_motor / ATAR_PLANTILLA
        dA = nE / fps_motor / vA
        tB = tA + dA                # el terminado sigue sin pausa: es una sola cámara rápida
        dB = ATAR_PLANTILLA - dA
        tX = tB + dB                # la ✗, con el nudo ya terminado
        tC = max(tX + 0.6, fin_voz + 0.2)
    else:
        if junta:
            vA = float(np.clip(nE / fps_motor / max(fin_voz - tA, 1e-9), 1.0, VEL_ERROR))
            dB = TERMINAR_MIN
        dA = nE / fps_motor / vA
        tB = max(tA + dA + 0.6, fin_voz + 0.2)
        tX = tA + dA
        tC = tB + dB
    salida = [(v, fr[0])]
    if len(fr) >= 2:
        off = _ultima_clausula(fr[1])
        tS2 = max(fin_voz + 0.5, tC + ad - off)
        tC = max(tC, tS2 + off - ad)
        salida.append((tS2, fr[1]))
        fin_voz = tS2 + _fin_palabras(fr[1])
    if not rehecho:
        dB = tC - tB
    dC = reloj["mal"].dura
    if reloj["mal"].cae:
        # El plano termina en el cuadro siguiente al del golpe, que así es su último cuadro en todos los formatos:
        # si terminara en el golpe, el último sería el de antes.
        tD = (math.ceil(max(tC + dC, fin_voz) * FPS_GRUESO - 1e-6) + 1) / FPS_GRUESO
    else:
        tD = max(tC + dC + PAUSA_FALLA, fin_voz + 0.3)
    tD0 = tD + 0.3
    tE = tD0 if rehecho else tD0 + nE / fps_motor / VEL_VUELTA
    for f in fr[2:3]:
        salida.append((tD + 0.2, f))
        fin_voz = tD + 0.2 + _fin_palabras(f)
    if rehecho:
        sE, dE = 1.0, float(np.clip(fin_voz + 0.2 - tE, *REHACER))
    else:
        T_correcto = (len(correcto.X) - 1) / fps_motor
        sE = float(np.clip(T_correcto / max(1.5, fin_voz + 0.2 - tE), *VEL_CORRECTO))
        dE = T_correcto / sE
    tF = max(tE + dE + PAUSA_CORRECTO, fin_voz + 0.3)
    for k, f in enumerate(fr[3:]):
        t_f = tF + 0.2 if k == 0 else fin_voz + 0.4
        salida.append((t_f, f))
        fin_voz = t_f + _fin_palabras(f)
    fin = max(tF + reloj["bien"].dura + PAUSA_BIEN, fin_voz + 0.3)
    tarjetas = [{"tipo": "error", "desde": round(tX - 0.4, 3), "hasta": round(tD - 0.15, 3),
                 "titulo": spec.error.titulo},
                {"tipo": "error", "si": True, "desde": round(tE + dE - 0.2, 3), "hasta": round(fin - 0.3, 3),
                 "titulo": _correcto(spec)}]
    return {"frases": salida, "tarjetas": tarjetas, "fin": fin, "ultima_voz": fin_voz,
            "planos": [("error", t0 + CORTE), ("mal", tC), ("correcto", tD), ("bien", tF)],
            "tA": tA, "dA": dA, "vA": vA, "tB": tB, "dB": dB, "tC": tC, "tD0": tD0, "tE": tE, "sE": sE, "dE": dE,
            "tF": tF, "vU": vU, "reloj": reloj, "correcto": correcto, "rehecho": rehecho}


# --------------------------------------------------------------------------
# Los otros errores
# --------------------------------------------------------------------------
def _modo_de_otro(spec, o, err) -> tuple[str, str | None]:
    """Cómo se muestra un «otro error»: con su «falla», si el motor la hizo (y su id en `Errores.otras`: el
    `cambio`, el `uso` o su lugar, `otro-1`…); «quieta», con su forma de specs/otros (nudos/otros.py) o la variante de la
    plantilla, si no lleva escena (`uso: ninguno`); o con su «hueco»."""
    from . import otros
    que = o.cambio or o.uso or f"otro-{spec.error.otros.index(o) + 1}"
    if o.uso != "ninguno" and que in (getattr(err, "otras", None) or {}):
        return "falla", que
    if o.uso == "ninguno" and o.variante is not None and _se_rehace(spec) or otros.tiene(spec, o):
        # El que se compara con el bien hecho ya usado necesita el error principal atado.
        falta = otros.tiene(spec, o) and otros.formas(spec)[o.titulo].bien == otros.USADO and not getattr(err, "bien", None)
        return "hueco" if falta else "quieta", None
    return "hueco", None


def _otro_quieto(modelo, o, X_f, err=None):
    """La pose de un «otro error» que se ve quieto: su forma (nudos/otros.py), que puede salir del nudo apretado X_f, o su
    variante. Con `bien: usado`, trae también el bien hecho como queda al final del uso del error principal, `err`."""
    from dataclasses import replace

    from . import otros
    if not otros.tiene(modelo.spec, o):
        return _variante_quieta(modelo, o.variante)
    p = otros.pose(modelo, o, X_f)
    return replace(p, usado=_ya_usado(modelo.spec, err, p.n)) if p.bien == otros.USADO else p


def _ya_usado(spec, err, n: int):
    """El nudo bien hecho en el último cuadro del uso del error principal, con los palos donde quedaron."""
    from .cuerpos_video import mallas, movida
    from .otros import Quieta
    M = {nombre: m[-1] for nombre, m in err.movimientos["bien"].items()}
    return Quieta(n, np.asarray(err.bien[-1], float), mallas=[movida(m, M.get(m["cuerpo"], np.eye(4))) for m in mallas(spec, M)])


def _variante_quieta(modelo, variante: str):
    """La pose de una variante que se ve quieta (`animar.variante_quieta`), armada una sola vez."""
    from .animar import variante_quieta
    hechas = modelo.__dict__.setdefault("_variantes_quietas", {})
    if variante not in hechas:
        hechas[variante] = variante_quieta(modelo.spec, variante)
    return hechas[variante]


def _despues_de_dos_puntos(L) -> float:
    """Cuándo empieza, en una frase, lo que va después de sus dos puntos o, sin ellos, de su primera coma."""
    ps = L.palabras
    for a, b in zip(ps[:-1], ps[1:]):
        if a.texto.rstrip().endswith(":"):
            return float(b.inicio)
    return _clausula(L, 1)


def _otros_errores(spec, err, claves: list, voces: dict, quieto, tt: float, ultima: float) -> dict:
    """Los «otros errores», uno tras otro desde tt: con su falla si el motor la hizo, quietos (con la ✗ y el
    paso correcto con la ✓) si no llevan escena, o con su hueco. `quieto(o)` da la pose de uno que se ve
    quieto. Da los planos (desde, tipo y con qué), las tarjetas, las locuciones (cuándo, la clave y cuál),
    el horario de cada uno con escena, la pose de cada uno que se ve quieto, cuándo terminan y cuándo calla
    la voz."""
    from .guion import titulo_en_video
    planos, tarjetas, dichos, horarios, poses = [], [], [], {}, {}
    for clave in claves:
        o = spec.error.otros[int(clave.split("-")[1]) - 1]
        modo, que = _modo_de_otro(spec, o, err)
        if modo == "hueco":
            planos.append((tt, "quieto", {"clave": f"hueco-{clave}", "pendiente": PENDIENTE["errores"]}))
            t_voz = tt + 0.35
            ultima = t_voz + float(voces[clave].segundos)
            fin = ultima + 0.9 + ENTRE_TARJETAS
            dichos.append((t_voz, clave, voces[clave]))
            tarjetas += [{"tipo": "error", "mono": "Otro error", "desde": round(tt + 0.1, 3),
                          "hasta": round(ultima + 0.6, 3), "titulo": o.titulo},
                         {"tipo": "pendiente", "desde": round(tt, 3), "hasta": round(fin - 0.2, 3),
                          "texto": PENDIENTE["errores"]}]
            tt = fin
            continue
        if modo == "falla":
            hz = _horario_otra(o, _reloj_del_uso(spec, err, que, _vel_uso(spec, err, (que,))), voces[clave], tt)
            horarios[clave] = {**hz, "pieza": que}
            planos.append((tt, "anima", {"clave": clave, **_con_que_se_usa(spec, err, que),
                                         "suelta": _se_suelta(hz["reloj"], hz["tM"])}))
        else:
            poses[clave] = quieto(o)
            hz = _horario_otra_quieta(o, titulo_en_video(spec, poses[clave].n), voces[clave], tt)
            if dicen := getattr(poses[clave], "letreros", None):
                for x, letrero in zip(hz["tarjetas"], (f"Otro error: {dicen[0].lower()}", dicen[1])):
                    x["mono"] = letrero
            planos += [(tt, "quieto", {"clave": clave}), (hz["corte"], "quieto", {"clave": f"{clave}-bien"})]
        dichos += [(t_, clave, L) for t_, L in hz["frases"]]
        tarjetas += hz["tarjetas"]
        tt, ultima = hz["fin"], hz["ultima_voz"]
    return {"planos": planos, "tarjetas": tarjetas, "dichos": dichos, "horarios": horarios, "poses": poses,
            "fin": tt, "ultima_voz": ultima}


def _horario_otra(o, reloj: Reloj, L, t0: float) -> dict:
    """«Otro error» con su falla: lo que se usa se mueve con lo que dice que pasa («la tabla se inclina…») y
    la última frase, lo que hay que hacer, va cuando ya se vio."""
    fr = frases(L)
    v = t0 + 0.35
    salida, fin_voz = [(v, fr[0])], v + _fin_palabras(fr[0])
    tM = max(t0 + 0.5, v + _despues_de_dos_puntos(fr[0]) - ANTES_DE_MOVER)
    dM = reloj.dura
    for k, f in enumerate(fr[1:]):
        t_f = fin_voz + 0.4
        if k == len(fr) - 2:
            t_f = max(t_f, tM + dM)
        salida.append((t_f, f))
        fin_voz = t_f + _fin_palabras(f)
    fin = max(tM + dM + PAUSA_BIEN, fin_voz + 0.8)
    tarjetas = [{"tipo": "error", "mono": "Otro error", "desde": round(t0 + 0.1, 3), "hasta": round(fin - 0.2, 3),
                 "titulo": o.titulo}]
    return {"frases": salida, "tarjetas": tarjetas, "fin": fin, "ultima_voz": fin_voz, "tM": tM, "reloj": reloj}


def _horario_otra_quieta(o, correcto: str, L, t0: float) -> dict:
    """«Otro error» sin falla: se ve quieto, con la ✗, mientras se cuenta, y con la última frase se corta al
    paso correcto (`correcto`, su título), con la ✓."""
    fr = frases(L)
    v = t0 + VOZ_QUIETA
    salida, fin_voz = [], v - 0.4
    for f in fr[:-1] or fr:
        t_f = fin_voz + 0.4
        salida.append((t_f, f))
        fin_voz = t_f + _fin_palabras(f)
    corte = fin_voz + 0.3
    if len(fr) > 1:
        salida.append((corte + 0.15, fr[-1]))
        fin_voz = corte + 0.15 + _fin_palabras(fr[-1])
    fin = max(corte + CALLA_QUIETA, fin_voz + 0.8)
    tarjetas = [{"tipo": "error", "mono": "Otro error", "desde": round(t0 + 0.1, 3), "hasta": round(corte - 0.1, 3),
                 "titulo": o.titulo},
                {"tipo": "error", "si": True, "desde": round(corte + 0.1, 3), "hasta": round(fin - 0.2, 3),
                 "titulo": correcto}]
    return {"frases": salida, "tarjetas": tarjetas, "fin": fin, "ultima_voz": fin_voz, "corte": corte}


def _error_quieto(modelo, P):
    """La pose del error con imagen que se ve quieto (`uso: ninguno`): la cuerda del video en su paso, con el error. Se
    compara con el paso bien hecho como los otros errores, con la misma cámara y el encuadre del error. En una plantilla
    es su variante; con varias cuerdas, la de cada una (`dos_cuerdas_dibujo.pose_error_cuerdas`). `P`: las poses del
    video, por paso."""
    from .animar import _paso_de_variante, pose_error
    from .dos_cuerdas import es_de_varias
    from .otros import Quieta, con_su_cola, vista_del_error
    spec = modelo.spec
    if spec.en_anillo:
        from .poses_turco import pose_error
    e = spec.error
    cerca, giro, vertical = vista_del_error(spec)
    vista = {"encuadre": cerca or e.encuadre, "giro": giro, "giro_vertical": vertical}
    if spec.plantilla is not None:
        p, bien = _paso_de_variante(spec, e.variante, e.paso), P[e.paso]
        # La cuerda sale de la mano tan cerca de lo atado como en el paso bien hecho (como `otros._pose`).
        sale = getattr(bien, "visible", None)
        visible = float(p.resaltado[1] + sale - bien.resaltado[1]) if sale is not None and p.resaltado else None
        return Quieta(e.paso, np.asarray(p.puntos, float), p.resaltado, visible, **vista)
    if es_de_varias(modelo):
        from .dos_cuerdas_dibujo import pose_error_cuerdas
        return Quieta(e.paso, *pose_error_cuerdas(modelo, P[e.paso]), **vista)
    p = pose_error(modelo)[1]
    return Quieta(e.paso, con_su_cola(p, P[e.paso]), p.resaltado, **vista)


def _horario_quieto(spec, L, t0: float) -> dict:
    """El error con imagen que se ve quieto (`uso: ninguno`), desde la tarjeta de su capítulo: los tiempos de
    `_horario_otra_quieta`, con la suya sin «Otro error» y cuando ya pasó la del capítulo."""
    hz = _horario_otra_quieta(spec.error, _correcto(spec), L, t0 + VOZ_CAPITULO - VOZ_QUIETA)
    x = hz["tarjetas"][0]
    del x["mono"]
    x["desde"] = round(max(x["desde"], t0 + DESPUES_CAPITULO), 3)
    return hz


REEL_VEL_ERROR = 1.5    # en el reel, el error se ata a esta velocidad
REEL_VEL_VUELTA = 4.0   # y vuelve atrás a esta
REEL_CORRECTO = 1.6     # s que dura, más o menos, el paso correcto en el reel
REEL_ATAR = 2.5         # s: en una plantilla, el nudo entero con el error, en cámara rápida (o lo que dure su frase)
REEL_REHACER = 2.0      # s: y el bien hecho, que se rehace


def _horario_errores_reel(spec, err, tramos, L, t0: float, fps_motor: float = 60.0) -> dict:
    """El error del reel, corto: el error se ata con su frase y se queda con la ✗; corte: vuelve atrás
    y se ata el paso correcto, que se queda con la ✓. Sin el nudo terminado ni el uso. En una plantilla
    va el nudo entero, mal y después rehecho, en cámara rápida. Las claves, como las de
    `_horario_errores` (`_cuadros_errores` dibuja los dos planos)."""
    rehecho = _se_rehace(spec)
    nE, nT = len(err.error) - 1, len(err.terminar) - 1
    tA, voz = t0 + 0.1, t0 + 0.3
    fin_voz = voz + _fin_palabras(L)
    if rehecho:
        # Una plantilla: el nudo entero, mal, en cámara rápida; y el bien hecho, que se rehace.
        correcto = _rehacer(spec, tramos)
        dAT = max(REEL_ATAR, fin_voz - tA)
        vA = (nE + nT) / fps_motor / dAT
        dA, dB = nE / fps_motor / vA, nT / fps_motor / vA
        tB = tA + dA
        tX = tB + dB
        tD = max(tX + 0.5, fin_voz + 0.2)
        tD0 = tE = tD + 0.15
        sE, dE = 1.0, REEL_REHACER
    else:
        correcto = next(x for x in tramos if x.n == spec.error.paso and x.modo != "apretar")
        vA, dA = REEL_VEL_ERROR, nE / fps_motor / REEL_VEL_ERROR
        tB, dB, tX = math.inf, 1.0, tA + dA
        tD = max(tA + dA + 0.5, fin_voz + 0.2)
        tD0 = tD + 0.15
        tE = tD0 + nE / fps_motor / REEL_VEL_VUELTA
        T_correcto = (len(correcto.X) - 1) / fps_motor
        sE = float(np.clip(T_correcto / REEL_CORRECTO, *VEL_CORRECTO))
        dE = T_correcto / sE
    fin = tE + dE + (0.8 if rehecho else 1.0)
    tarjetas = [{"tipo": "error", "desde": round(tX - 0.4, 3), "hasta": round(tD - 0.1, 3),
                 "titulo": spec.error.titulo},
                {"tipo": "error", "si": True, "desde": round(tE + dE - 0.2, 3), "hasta": round(fin - 0.15, 3),
                 "titulo": _correcto(spec)}]
    return {"voz": voz, "tarjetas": tarjetas, "fin": fin, "planos": [("error", t0), ("correcto", tD)],
            "tA": tA, "dA": dA, "vA": vA, "tB": tB, "dB": dB, "tD0": tD0, "vD": REEL_VEL_VUELTA,
            "tE": tE, "sE": sE, "dE": dE, "correcto": correcto, "rehecho": rehecho}


def _en(frames: list, q: float) -> np.ndarray:
    """La cuerda en el cuadro q (con decimales) de una pieza a 60 por segundo: entre dos cuadros, en
    línea recta, como `_estado_pasos`."""
    n = len(frames)
    q = float(np.clip(q, 0.0, n - 1))
    j = min(int(q), n - 2) if n > 1 else 0
    if n == 1:
        return np.asarray(frames[0], float)
    u = q - j
    a, b = np.asarray(frames[j], float), np.asarray(frames[j + 1], float)
    return a + u * (b - a)


def _rapida(x: float) -> float:
    """La cámara rápida: de 0 a 1, lenta al empezar y al terminar (LENTO_PUNTAS) y rápida al medio."""
    x = float(np.clip(x, 0.0, 1.0))
    return x - LENTO_PUNTAS * math.sin(2 * math.pi * x) / (2 * math.pi)


def _dentro(X, encuadre) -> np.ndarray:
    """Los puntos de X dentro del encuadre (x, y) de la especificación; todos si no hay ninguno."""
    X = np.asarray(X, float)
    if encuadre is None:
        return X
    m = ((X[:, 0] > encuadre.x[0]) & (X[:, 0] < encuadre.x[1]) & (X[:, 1] > encuadre.y[0])
         & (X[:, 1] < encuadre.y[1]))
    return X[m] if m.sum() >= 2 else X


def _con_margen(pts, margen: float) -> np.ndarray:
    """Los puntos y las esquinas de su caja agrandada `margen` d hacia los lados (y la mitad hacia
    arriba): la cámara de un plano gira y se aleja despacio, y lo encuadrado no debe tocar el borde."""
    P = np.asarray(pts, float)
    lo, hi = P.min(axis=0), P.max(axis=0)
    caja = np.array([[x, y, z] for x in (lo[0] - margen, hi[0] + margen) for y in (lo[1] - margen, hi[1] + margen)
                     for z in (0.0, hi[2] + margen / 2)])
    return np.vstack([P, caja])


def _cerca_del_poste(frames: list, solido: dict) -> np.ndarray:
    """Lo que encuadra un uso (como nudos/prueba_falla.py): la cuerda a menos de CERCA_POSTE del
    poste, en un cuadro de cada seis, y el poste hasta 4 d de alto."""
    c = np.array([solido["x"], solido["y"]])
    pts = [np.asarray(x, float)[np.linalg.norm(np.asarray(x, float)[:, :2] - c, axis=1) < CERCA_POSTE]
           for x in frames[::6]]
    r, alto = solido["radio"], min(solido["alto"], 4.0)
    pts.append(np.array([[solido["x"] + sx * r, solido["y"] + sy * r, z]
                         for sx in (-1, 1) for sy in (-1, 1) for z in (0.0, alto)]))
    return np.vstack([p for p in pts if len(p)])


def _vis_en(visible, q: float) -> float | None:
    """Hasta dónde se ve la cuerda en el cuadro q de una pieza; None si se ve entera."""
    if not visible:
        return None
    return float(np.interp(q, np.arange(len(visible)), visible))


def _en_rehacer(partes: list, u: float) -> tuple[np.ndarray, float | None]:
    """La cuerda (y hasta dónde se ve) en la parte u (de 0 a 1) de los tramos de `_rehacer`."""
    fines = _tiempo_rehacer(partes)
    k = min(int(np.searchsorted(fines, u)), len(partes) - 1)
    a = fines[k - 1] if k else 0.0
    x = partes[k][0]
    q = (len(x.X) - 1) * float(np.clip((u - a) / max(fines[k] - a, 1e-9), 0.0, 1.0))
    return _en(x.X, q), _vis_en(x.visible, q)


def _region_del_uso(spec, err, piezas: tuple) -> np.ndarray:
    """Lo que encuadra un uso, en todos sus cuadros: con un poste, la cuerda cerca de él; con cuerpos que se
    mueven, la punta de la tabla (o la tabla entera, en lo que no es la falla del error) o los palos, con el
    nudo."""
    frames = [X for p in piezas for X in _piezas_de(err, p)]
    movs = [(err.movimientos or {}).get(p) for p in piezas] if getattr(err, "movimientos", None) else []
    if not any(movs):
        return _cerca_del_poste(frames, err.solido) if err.solido else _dentro(frames[0], spec.encuadre)
    from .cuerpos_video import CERCA_PUNTA, PARTE_PALO, esquinas, matrices
    cerca = CERCA_PUNTA if set(piezas) <= {"mal", "bien"} else None
    pts = [_dentro(_piezas_de(err, p)[0], _encuadre_terminado(spec)) for p in piezas]
    for p, mov in zip(piezas, movs):
        n = len(_piezas_de(err, p))
        for q in (*range(0, n, 6), n - 1):
            for nombre, M in (matrices(mov, q) or {}).items():
                pts.append(esquinas(spec, M, nombre, cerca, PARTE_PALO))
    return np.vstack(pts)


def _encuadre_terminado(spec):
    """El encuadre del nudo terminado o, sin él, el del nudo."""
    return getattr(getattr(spec, "terminado", None), "encuadre", None) or spec.encuadre


def _piezas_de(err, pieza: str) -> list:
    """Los cuadros de una pieza del error (`mal`, `bien`) o de otro error (su id en `otras`)."""
    return getattr(err, pieza) if pieza in ("error", "terminar", "mal", "bien") else err.otras[pieza]


def _cuadros_errores(clave: str, a: int, b: int, fps: int, hz: dict, err, modelo, P: dict, az_base: float,
                     toma_nudo) -> list:
    """Los cuadros de un plano del error con imagen (`_horario_errores`) o de otro error con su falla
    (`_horario_otra`), con su cámara: cerca del `encuadre` del error mientras se ata y vuelve atrás, sobre
    el nudo terminado con el error en la cámara rápida, y la misma toma del uso con el error y con el bien
    hecho, para compararlos. Con cuerpos que se mueven, cada cuadro lleva dónde están. La cámara nunca se
    queda quieta: gira despacio (`camara.deriva`) y, en el uso, se aleja."""
    from .cuerpos_video import al_zafarse, matrices
    from .video import POLAR, Cuadro
    spec = modelo.spec
    paso = spec.error.paso
    fm = 60.0
    E, T = err.error, err.terminar
    vis = getattr(err, "visible", None) or {}
    movs = dict(getattr(err, "movimientos", None) or {})
    del_motor = {}
    # Una tabla que se zafa se apoya en la mesa al caer.
    if clave == "mal" and hz["reloj"]["mal"].cae:
        del_motor["mal"] = movs["mal"]
        movs["mal"] = {n: al_zafarse(spec, err.mal, M, *hz["reloj"]["mal"].caida) for n, M in movs["mal"].items()}
    vE, vT = vis.get("error"), vis.get("terminar")
    rehecho, rehecho_spec, con_cuerpos = hz.get("rehecho", False), _se_rehace(spec), False
    C = hz.get("correcto")
    res_err, res_ok = err.resaltado, P[paso].resaltado
    vA, vD = hz.get("vA", 1.0), hz.get("vD", VEL_VUELTA)
    usos = {"mal": ("mal", hz.get("tC")), "bien": ("bien", hz.get("tF"))}
    n = b - a
    lista, partes = [], []
    for j in range(n):
        tau = (a + j) / fps
        visible, cuerpos, motor = None, None, None
        if clave in usos or "pieza" in hz:
            pieza, desde = usos[clave] if clave in usos else (hz["pieza"], hz["tM"])
            q = (hz["reloj"][pieza] if clave in usos else hz["reloj"]).q(max(0.0, tau - desde))
            X, fase, res, parte = _en(_piezas_de(err, pieza), q), "usar", None, "uso"
            cuerpos, motor = matrices(movs.get(pieza), q), matrices(del_motor.get(pieza), q)
        elif clave == "error" and rehecho:
            # Todo en una sola cámara rápida: el error y el terminado, seguidos.
            u = _rapida((tau - hz["tA"]) / (hz["dA"] + hz["dB"]))
            q = u * (len(E) + len(T) - 2)
            en_T = q > len(E) - 1
            q = q - (len(E) - 1) if en_T else q
            X, visible = (_en(T, q), _vis_en(vT, q)) if en_T else (_en(E, q), _vis_en(vE, q))
            fase, res, parte = "terminar", None, "terminar"
        elif clave == "error":
            if tau < hz["tA"]:
                X, fase, res, parte, visible = E[0], "pausa", res_err, "error", _vis_en(vE, 0)
            elif tau < hz["tA"] + hz["dA"]:
                q = (tau - hz["tA"]) * fm * vA
                X, fase, res, parte, visible = _en(E, q), "error", res_err, "error", _vis_en(vE, q)
            elif tau < hz["tB"]:
                X, fase, res, parte, visible = E[-1], "pausa", res_err, "error", _vis_en(vE, len(E))
            else:
                q = (len(T) - 1) * _rapida((tau - hz["tB"]) / hz["dB"])
                X, fase, res, parte, visible = _en(T, q), "terminar", None, "terminar", _vis_en(vT, q)
        elif rehecho:
            X, visible = _en_rehacer(C, _rapida((tau - hz["tE"]) / hz["dE"]))
            fase, res, parte = "terminar", None, "terminar"
        else:
            if tau < hz["tD0"]:
                X, fase, res = E[-1], "pausa", res_err
            elif tau < hz["tE"]:
                X, fase, res = _en(E, (len(E) - 1) - (tau - hz["tD0"]) * fm * vD), "vuelta", res_err
            elif tau < hz["tE"] + hz["dE"]:
                X, fase, res = _en(C.X, (tau - hz["tE"]) * fm * hz["sE"]), "correcto", res_ok
            else:
                X, fase, res = C.X[-1], "pausa", res_ok
            parte = "error"
        lista.append(Cuadro(np.asarray(X, float), paso, fase, res, 0, visible=visible, cuerpos=cuerpos, en_el_motor=motor))
        partes.append(parte)
    # Lo que encuadra cada parte, y su foco. Si el error con imagen se ve quieto, no trae cuadros: solo va el uso.
    regiones = {"error": _con_margen(_dentro(E[-1], spec.error.encuadre or spec.encuadre), 1.5),
                "terminar": _con_margen(_dentro(T[-1], _encuadre_terminado(spec)), 1.5)} if len(E) else {}
    if clave in usos or "pieza" in hz:
        piezas = ("mal", "bien") if clave in usos else (hz["pieza"],)
        con_cuerpos = any(movs.get(p) for p in piezas)
        regiones["uso"] = _con_margen(_region_del_uso(spec, err, piezas), 1.0 if con_cuerpos else 2.5)
    # Un amarre flojo se mira como se ató; los palos del otro error del redondo, de costado: desde arriba no se nota que giran.
    polar = lambda k: POLAR_TABLA if k == "uso" and con_cuerpos and not (rehecho_spec and clave in usos) else POLAR   # noqa: E731
    camaras = {k: toma_nudo(v, polar(k), az_base, semi=6.0, nudo=v) for k, v in regiones.items()}
    focos = {}
    for k, v in regiones.items():
        f = (v.min(axis=0) + v.max(axis=0)) / 2
        f[2] = 0.8
        focos[k] = f
    if "uso" in focos and con_cuerpos:
        # Con una tabla o un palo, el foco va en el nudo, y no en el medio de todo lo que se mueve.
        X0 = _dentro(lista[0].X, _encuadre_terminado(spec))
        focos["uso"] = (X0.min(axis=0) + X0.max(axis=0)) / 2
    # La meta de cada cuadro: la toma de su parte, ANTICIPA s antes de que cambie.
    adelante = int(round(ANTICIPA * fps))
    metas_de = [partes[min(j + adelante, n - 1)] for j in range(n)]
    comp = {k: _componentes(c) for k, c in camaras.items()}
    metas = K.Metas(np.array([comp[p][0] for p in metas_de], float), np.array([comp[p][1] for p in metas_de]),
                    np.array([comp[p][2] for p in metas_de]), np.array([comp[p][3] for p in metas_de]),
                    *(next(iter(camaras.values()))[k] for k in ("fov", "aspecto")))
    if clave in usos or "pieza" in hz:
        K.alejar(metas, 0.01, fps)
    K.deriva(metas, np.ones(n, bool), fps, aleja=False)
    for c, cam, p in zip(lista, K.ruta(metas, fps).camaras(), partes):
        c.camara = cam
        c.foco = focos[p]
    return lista


# --------------------------------------------------------------------------
# «En la práctica» (los planos, en nudos/planos.py)
# --------------------------------------------------------------------------
def _planos_practica(spec, hp, plano, tarjetas: list) -> None:
    """Los planos de «En la práctica» en el video: cada uno en el lugar de su utilería y, los que piden
    cuadros que el motor todavía no tiene, con su aviso."""
    from .utileria import LUGAR_DE
    for e in hp.planos:
        plano("aplicacion", LUGAR_DE.get(spec.slug, "comedor"), "practica", e.desde, clave=e.clave, en_tiempo=e,
              pendiente=e.pendiente)
        if e.pendiente:
            tarjetas.append({"tipo": "pendiente", "desde": round(e.desde, 3), "hasta": round(e.hasta - 0.1, 3),
                             "texto": e.pendiente})


def _sin_huecos(spec, planos: list, cuadros: list, practica) -> None:
    """Para el montaje si un plano queda sin cuadros o si uno de «En la práctica» tiene cuadros sin el suyo de la escena (el
    cierre que se le encima): el dibujo se caería después de horas (el reel del tensor, 24 dic)."""
    malos = [p.clave or p.tipo for p in planos if p.hasta <= p.desde or practica is not None and p.tipo == "practica"
             and any(c.practica is None for c in cuadros[p.desde:p.hasta])]
    if malos:
        raise MontajeError(f"{spec.slug}: planos sin cuadros o encimados con el que sigue: {', '.join(malos)}")


def _tramos_reales(hp, a: int, b: int, fps: int) -> list[tuple[int, int]]:
    """Los tramos de cuadros del plano [a, b) en que el motor se mueve a velocidad real (`Horario.real`)."""
    out = []
    for t0, t1 in hp.real:
        i, j = max(a, int(math.ceil(t0 * fps))), min(b, int(math.floor(t1 * fps)))
        if j - i >= 3:
            out.append((i, j))
    return out


def _cuadros_revision(modelo, revisiones, X_f, vis_f, nudo_f, h, pt, fps, cam_previa, asp, area, fov, total,
                      W, H, tarjetas):
    """Los cuadros de la revisión: el nudo apretado (volteado para lo que se mira por detrás) y la
    cámara que va a cada cosa, cenital, y la ruta de cada ✓ sobre su punto."""
    from . import anillo_en_video as AV
    from .video import Cuadro, toma
    n = pt["b"] - pt["a"]
    t_desde = pt["a"] / fps
    centro = np.array([*((nudo_f[:, :2].min(axis=0) + nudo_f[:, :2].max(axis=0)) / 2),
                       float(nudo_f[:, 2].mean())])
    alto = float(np.max(np.abs(nudo_f[:, 0] - centro[0]))) + 1.0
    sin_vuelta = modelo.spec.plantilla is not None or modelo.spec.anfitrion is not None
    N = len(X_f)

    def lado_en(tau):
        """(u del volteo: 0 delante, 1 detrás)."""
        u = 0.0
        for r in revisiones:
            v = r["volteo"]
            if v is None or sin_vuelta:
                continue
            a, b, hacia = v
            if tau >= b:
                u = 1.0 if hacia == "detras" else 0.0
            elif tau >= a:
                w = (tau - a) / (b - a)
                u = w if hacia == "detras" else 1.0 - w
        return u

    def geometria(u):
        return X_f if u <= 0.0 else _voltear(X_f, centro, u, alto)

    def nodos(r):
        reg = r["region"]
        if reg is None:
            return None
        a = max(0, int(reg[0] / h))
        b = min(N - 1, int(math.ceil(reg[1] / h)))
        return a, max(b, a + 1)

    # Las metas: hasta el primer cambio, la cámara del final del paso a paso; ANTICIPA s antes de
    # cada voz (o del volteo), la toma de lo que mira.
    b0, d0, p0, a0 = _componentes(cam_previa)
    polar = AV.POLAR if modelo.spec.en_anillo else POLAR_REVISA
    B, D, PO, AZ = np.tile(b0, (n, 1)), np.full(n, d0), np.full(n, p0), np.full(n, a0)
    quieto = np.ones(n, bool)
    def nudo_en(u):
        return _voltear(nudo_f, centro, u, alto) if u else nudo_f

    for r in revisiones:
        u_final = 1.0 if (r["lado"] == "detras" and not sin_vuelta) else 0.0
        ij = nodos(r)
        pts = geometria(u_final)[ij[0]:ij[1] + 1] if ij is not None else nudo_en(u_final)
        suya = r.get("toma", {})
        c = toma(_con_minimo(pts, SEMIANCHO_REVISA), suya.get("polar", polar), a0, asp, suya.get("area", area), fov)
        bb, dd, po, az = _componentes(c)
        empieza = (r["volteo"][0] if r["volteo"] is not None else r["voz"]) - ANTICIPA - t_desde
        j = 0 if r is revisiones[0] and modelo.spec.slug in LUZ_REVISA else max(0, int(empieza * fps))
        B[j:], D[j:], PO[j:], AZ[j:] = bb, dd, po, az
        r["punto_local"] = (ij, u_final)
    # Mientras el nudo se voltea, la cuerda sube hacia la cámara: en el as de guía, la gaza pasaba
    # casi por el lente (28 nov). La meta sube con el nudo y se aleja lo que haga falta para que
    # ningún punto de la cuerda quede a menos de HOLGURA_VOLTEO veces su distancia.
    from .animar import cuerda_visible
    for r in revisiones:
        v = r["volteo"]
        if v is None or sin_vuelta:
            continue
        a, b, _hacia = v
        j0 = max(0, int((a - VOLTEO_ANTES - t_desde) * fps))
        j1 = min(n, int(math.ceil((b + VOLTEO_DESPUES - t_desde) * fps)))
        if j1 <= j0:
            continue
        for j in range(j0, j1):
            B[j, 2] += alto * math.sin(_giro_volteo(lado_en(t_desde + j / fps)))
        lejos = max(distancia_libre(cuerda_visible(geometria(w), h, vis_f)[0], B[j], PO[j], AZ[j])
                    for w in np.linspace(0.0, 1.0, 13) for j in (j0, (j0 + j1) // 2, j1 - 1))
        D[j0:j1] = np.maximum(D[j0:j1], lejos)
    # El acimut sigue girando todo el capítulo, también mientras el nudo se voltea: si no, la cámara
    # llegaba a su toma y se quedaba quieta hasta que terminaba el volteo.
    metas = K.Metas(B, D, PO, np.unwrap(AZ), fov, asp)
    K.deriva(metas, quieto, fps, aleja=False)
    ruta = K.ruta(metas, fps)
    cams = ruta.camaras()
    lista = []
    for j in range(n):
        tau = t_desde + j / fps
        u = lado_en(tau)
        X = geometria(u)
        lista.append(Cuadro(X, total + 1, "voltear" if 0.0 < u < 1.0 else "pausa", None, 0, camara=cams[j],
                            foco=None, visible=vis_f))
    # La ✓ de cada cosa, sobre su punto, proyectado con la cámara de cada cuadro.
    for r in revisiones:
        ij, u_final = r["punto_local"]
        d = r["tarjeta"]
        ruta_ = []
        j0 = max(0, int((d["desde"] - t_desde) * fps))
        j1 = min(n - 1, int((d["hasta"] - t_desde) * fps) + 1)
        for j in range(j0, j1 + 1):
            X = lista[j].X
            if r.get("punto") is not None:
                p = X[int(round(r["punto"] / h))] + np.array([0.0, 0.0, 0.5])
            elif ij is not None:
                seg = X[ij[0]:ij[1] + 1]
                k = (AV.frente(seg, lista[j0].camara) if modelo.spec.en_anillo else _ultima_por_encima(seg[:, 2])
                     if _marca_arriba(modelo.spec, r["revisa"].mira) else len(seg) // 2)
                p = seg[k] + np.array([0.0, 0.0, 0.5])
            else:
                p = nudo_en(lado_en(t_desde + j / fps)).mean(axis=0) + np.array([0.0, 0.0, 0.5])
            x, y = _proyectar(lista[j].camara, p, (W, H))
            ruta_.append([round(t_desde + j / fps, 4), round(x, 1), round(y, 1)])
            if lista[j].foco is None:
                foco = r.get("toma", {}).get("foco")
                lista[j].foco = p if foco is None else X[int(round(foco / h))] + np.array([0.0, 0.0, 0.5])
        if r is revisiones[0] and modelo.spec.slug not in MARCA_SIN_ESPERA:
            espera = pt["a"] / fps + CAPITULO
            if any(t < espera and _sobre_el_letrero(x, y, W) for t, x, y in ruta_ if t >= d["desde"]):
                d["desde"] = round(max(d["desde"], espera), 3)
                ruta_ = [q for q in ruta_ if q[0] >= d["desde"] - 1 / fps]
        if ruta_:
            d["x"], d["y"] = ruta_[0][1], ruta_[0][2]
            d["ruta"] = ruta_
            r["x_sonido"] = float(np.clip(ruta_[0][1] / (W / 2) - 1.0, -1, 1))
    for c in lista:
        if c.foco is None:
            c.foco = centro
    return lista, cams


# --------------------------------------------------------------------------
# Las frases de la seguridad, los subtítulos y los capítulos para YouTube
# --------------------------------------------------------------------------
def palabras_de(d: Dicho) -> list[tuple[str, float, float]]:
    """Las palabras de una locución puesta en el video, con su tiempo en el video."""
    return [(p.texto, d.t + float(p.inicio), d.t + float(p.fin)) for p in d.locucion.palabras]


def frases_dichas(d: Dicho, hasta_tarjeta: float | None = None) -> list[dict]:
    """La seguridad frase por frase (por punto o punto y coma), con el tiempo de la voz. La última se queda hasta que se va
    su tarjeta (`hasta_tarjeta`): si no, la tarjeta se veía un momento sin texto. Y cada una sale sola en la
    tarjeta: la de antes de un punto y coma termina en punto, y la de después empieza en mayúscula. Los que ya tienen su 4K van
    sin `hasta_tarjeta` y quedan igual."""
    out, actual = [], []
    for texto, a, b in palabras_de(d):
        actual.append((texto, a, b))
        if texto.endswith((".", ";", "?", "!")):
            out.append(actual)
            actual = []
    if actual:
        out.append(actual)
    frases = []
    for k, f in enumerate(out):
        desde = f[0][1] - 0.15
        hasta = (out[k + 1][0][1] - 0.15) if k + 1 < len(out) else (hasta_tarjeta or f[-1][2] + 0.4)
        texto = " ".join(w for w, _, _ in f).rstrip(";")
        if hasta_tarjeta is not None:
            texto = texto[:1].upper() + texto[1:] + "." * f[-1][0].endswith(";")
        frases.append({"texto": texto, "desde": round(desde, 3), "hasta": round(hasta, 3)})
    return frases


LARGO_LINEA = 42
DURA_SUBTITULO = (1.0, 6.0)


def _en_lineas(texto: str, largo: int = LARGO_LINEA) -> list[str] | None:
    """El texto en una o dos líneas de `largo` letras como mucho, cortado en el espacio más
    parejo; None si no cabe."""
    if len(texto) <= largo:
        return [texto]
    mejor = None
    for m in re.finditer(" ", texto):
        a, b = texto[:m.start()], texto[m.end():]
        if len(a) <= largo and len(b) <= largo:
            k = abs(len(a) - len(b))
            if mejor is None or k < mejor[0]:
                mejor = (k, [a, b])
    return None if mejor is None else mejor[1]


def subtitulos(dichos: list[Dicho]) -> list[tuple[float, float, list[str]]]:
    """Los subtítulos de la voz para YouTube: hasta dos líneas de LARGO_LINEA letras, cortados en
    la puntuación, de DURA_SUBTITULO s cada uno."""
    out = []
    for d in sorted(dichos, key=lambda x: x.t):
        actual: list = []
        palabras = palabras_de(d)
        for k, (w, a, b) in enumerate(palabras):
            prueba = " ".join([x[0] for x in actual] + [w])
            if actual and (_en_lineas(prueba) is None or b - actual[0][1] > DURA_SUBTITULO[1]):
                out.append(actual)
                actual = []
            actual.append((w, a, b))
            fin_frase = w.endswith((".", "?", "!", ";", ":"))
            coma = w.endswith(",") and len(" ".join(x[0] for x in actual)) > LARGO_LINEA
            if (fin_frase or coma) and actual[-1][2] - actual[0][1] >= DURA_SUBTITULO[0] * 0.8:
                out.append(actual)
                actual = []
        if actual:
            if out and out[-1][-1][2] > actual[0][1] - 0.6 and _en_lineas(
                    " ".join(x[0] for x in out[-1] + actual)) is not None and actual[-1][2] - actual[0][1] < 1.0:
                out[-1] = out[-1] + actual
            else:
                out.append(actual)
    subs = []
    for k, grupo in enumerate(out):
        a, b = grupo[0][1], grupo[-1][2]
        sig = out[k + 1][0][1] if k + 1 < len(out) else b + DURA_SUBTITULO[0]
        b = min(max(b + 0.3, a + DURA_SUBTITULO[0]), sig - 0.04, a + DURA_SUBTITULO[1])
        subs.append((a, max(b, a + 0.5), _en_lineas(" ".join(w for w, _, _ in grupo)) or [" ".join(w for w, _, _ in grupo)]))
    return subs


def _reloj_srt(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def srt(dichos: list[Dicho]) -> str:
    return "\n".join(f"{k}\n{_reloj_srt(a)} --> {_reloj_srt(b)}\n" + "\n".join(lineas) + "\n"
                     for k, (a, b, lineas) in enumerate(subtitulos(dichos), 1))


def youtube(m: Montaje, spec) -> str:
    """La descripción de YouTube: los capítulos (el primero en 0:00, cada uno de 10 s o más), la
    dirección del visor y el nudo que sigue."""
    from . import guion as G
    from .tarjetas import GRUPO, _siguiente
    yt = G.youtube(spec, m.capitulos)
    lineas = [f"{G.reloj(a)} {t}" for a, t in yt]
    return ("\n".join(lineas) + f"\n\nEl modelo 3D y la ficha: {G.url(spec.slug)}\n"
            f"El que sigue: {_siguiente(spec)}\n\n{spec.nombre} · {GRUPO}\n")


# --------------------------------------------------------------------------
# El reel vertical
# --------------------------------------------------------------------------
REEL_ESTIRAR = (0.55, 0.75)    # unas dos veces la velocidad del motor: con (0,35, 0,65), los títulos
                               # dichos (de 1,3 a 2,2 s) dejaban los pasos casi al triple y el reel en 39 s
REEL_PAUSA = 0.5
REEL_FIN = 2.8                 # el nombre, quieto, antes de que el reel vuelva a empezar
REEL_GANCHO = 1.0              # después del gancho
REEL_VOZ_CIERRE = 1.1          # la voz del cierre, después de su corte (0,8 s después del golpe)


def _aplicacion_reel(spec, practica, voces: dict, rl: dict, t0: float, resto: float, pulso: float):
    """La aplicación del reel puesta en el tiempo, desde t0: con `para` (o la primera frase) sobre la prueba
    y, si sin «por-que» el reel entero no llega a 45 s y con ella no pasa de 60, también con ella. Si ni con
    ella llega, el último plano, que muestra el uso, sigue callado hasta que el reel dure 45. `resto` es lo
    que dura el cierre, que va después y empieza en el `pulso` de la canción."""
    from dataclasses import replace

    from . import guion as G
    from . import planos as PL
    escena = spec.video.aplicacion.escena
    ideas = {"para": voces["aplicacion"]}
    sin, con = PL.REEL.get(escena, (None, None))
    if sin is None or not spec.video.aplicacion.ideas:
        # Los 33 que todavía no tienen sus planos: un hueco, con su primera frase y el mismo rato de uso.
        todo = (PL.Plano("todo", (PL.Voz("para"),), silencio=G.USO_REEL),)
        sin, con = todo, todo
    # Las locuciones del reel llevan la clave de su parte: la primera frase es «aplicacion».
    clave = {"aplicacion-para": "aplicacion"}

    def armar(planos, ideas_):
        hp = PL.horario(escena, practica, ideas_, t0, planos=planos)
        hp.frases = [(a, clave.get(c, c), L) for a, c, L in hp.frases]
        return hp

    def dura(hp_):
        return (_pulso(hp_.fin, pulso, hp_.ultima_voz + 0.2) if resto else hp_.fin) + resto

    planos, hp = sin, armar(sin, ideas)
    if "aplicacion-por-que" in voces and "aplicacion-por-que" in rl:
        con_ella = {**ideas, "por-que": voces["aplicacion-por-que"]}
        hp2 = armar(con, con_ella)
        if G.lleva_por_que(dura(hp), dura(hp2)):
            planos, hp, ideas = con, hp2, con_ella
    if dura(hp) < G.REEL[0] - 1e-6:
        fin = G.REEL[0] - resto
        if resto:
            fin = math.ceil(fin / pulso - 1e-9) * pulso
        hp = armar((*planos[:-1], replace(planos[-1], minimo=fin - hp.planos[-1].desde)), ideas)
    return hp


def _tarjeta_cierre_reel(spec, cierre, t0: float, golpe: float, hasta: float) -> dict:
    """La tarjeta del cierre del reel, de `t0` (donde empieza la escena) a `hasta`, con el golpe del nombre. Si la parte del
    cierre (`guion.reel`) trae el llamado al video completo, va también: llamado.js lo muestra desde `t0` hasta el final
    (Gabriel, 4 dic)."""
    from . import guion as G
    from . import tarjetas as T
    return {"tipo": "cierre", "desde": round(t0, 3), "golpe": golpe, "final": round(golpe + 1.6, 3), "hasta": round(hasta, 3),
            "nombre": spec.nombre, "url": G.url(spec.slug).removeprefix("https://"), "grupo": T.GRUPO,
            **T.letra_cierre(spec.nombre, "vertical"),
            **({"llamado": cierre.tarjeta["llamado"]} if "llamado" in cierre.tarjeta else {})}


def montar_reel(modelo, tramos, formato: str, voces: dict, errores=None, practica=None) -> Montaje:
    """El reel vertical (desde 45 s, y lo que necesite el nudo): el gancho sobre el nudo girando en el campamento, el título de
    cada paso dicho mientras se ata a unas dos veces la velocidad, el error con la ✗ y la ✓ (con
    `errores`, el error atado y el paso correcto; sin él, quieto o un hueco), la aplicación (la primera frase
    sobre la prueba y de lejos, con `practica`, o un hueco) y el cierre, con los subtítulos palabra por
    palabra quemados entre el 65 % y el 75 % del alto. Con la voz por ideas, lleva también «por-que» si
    sin ella no llega a 45 s (`guion.lleva_por_que`), con lo que duran las voces de verdad; si ni con ella
    llega, el uso se alarga."""
    from . import guion as G
    from . import lado
    from . import planos as PL
    from . import tarjetas as T
    from .cortado import con_el_corte
    from .foley import Evento
    from .video import FORMATOS, POLAR, Cuadro, poses_de, toma, tomas, simulacion
    spec = modelo.spec
    F = FORMATOS[formato]
    fps = F["fps"]
    W, H = F["css"]
    asp = F["tam"][0] / F["tam"][1]
    area = F["area"]
    h = modelo.pasos[-1].h
    rl = {p.clave: p for p in G.reel(spec, por_que=True)}
    P = con_el_corte(modelo, {p.n: p for p in poses_de(modelo)})
    X_f, vis_f = _final(tramos, P, modelo)
    nudo_f = _nudo(P, X_f, modelo, vis_f)
    centro_f = np.array([*((nudo_f[:, :2].min(axis=0) + nudo_f[:, :2].max(axis=0)) / 2), 0.8])
    nudo_c, centro_c = _solo_el_nudo(spec, X_f, modelo.pasos[-1].h, nudo_f, centro_f)
    sim, _ = simulacion(modelo, tramos)
    ts, az_libre = tomas(modelo, sim, formato, continuo=GIRO_ENTRE_PASOS, elegidas=_elegidas(spec))
    # En los 33, el nudo un poco más abajo en el paso a paso, para que no toque la tarjeta (nudos/lado.REEL_CHICA).
    if abajo := lado.abajo_en_el_reel(spec.slug):
        ts = {n: tuple(lado.bajar(c, abajo, (W, H)) for c in cs) for n, cs in ts.items()}
    from .musica import cancion_de
    pulso = cancion_de(spec.slug).pulso
    tarjetas, dichos, eventos, caps, planos_t = [], [], [], [], []
    quietos: dict = {}
    sol_de = None

    def decir(clave, t):
        p = rl[clave]
        d = Dicho(round(t, 4), clave, p.capitulo, voces[clave])
        dichos.append(d)
        return d

    def plano(capitulo_, escena, tipo, desde, **kw):
        planos_t.append({"capitulo": capitulo_, "escena": escena, "tipo": tipo, "desde": desde, **kw})

    # El gancho.
    caps.append(["apertura", 0.0])
    d = decir("gancho", 0.5)
    fin = d.fin + REEL_GANCHO
    tarjetas.append({"tipo": "nombre", "desde": 0.3, "hasta": round(fin - 0.3, 3), "nombre": spec.nombre, "sub": T.GRUPO})
    plano("apertura", "campamento", "orbita", 0.0)
    # Los pasos, a unas dos veces la velocidad.
    t0 = _pulso(fin, pulso, d.fin + 0.2)
    caps.append(["pasos", t0])
    voces_pasos = {f"paso-{p.n}": voces[f"paso-{p.n}"] for p in spec.pasos}
    pasos = horario_pasos(modelo, tramos, P, voces_pasos, t0 + 0.3, estirar=REEL_ESTIRAR)
    total = len(pasos)
    # El mismo horario, con las pausas cortas del reel.
    t = t0 + 0.3
    for p in pasos:
        corrido = t - p.voz
        p.voz += corrido
        p.m0 += corrido
        p.m1 += corrido
        fin_p = max(p.m1 if p.cuadros is not None else 0.0, p.voz + p.dura_voz)
        p.fin = max(fin_p + (REEL_PAUSA if p.n < total else 1.0), (p.corte or 0.0) + CORTADO)
        t = p.fin
    for k, p in enumerate(pasos):
        decir(f"paso-{p.n}", p.voz)
        hasta = (pasos[k + 1].voz - TARJETA_ANTES - ENTRE_TARJETAS) if k + 1 < len(pasos) else p.fin - 0.3
        tarjetas.append({"tipo": "paso", "desde": round(p.voz - TARJETA_ANTES, 3), "hasta": round(hasta, 3), "n": p.n,
                         "total": total, "titulo": G.titulo_en_video(spec, p.n)})
        eventos.append(Evento("tarjeta", round(p.voz - TARJETA_ANTES + CLIC, 4), X_TARJETA_VERTICAL))
    plano("pasos", "estudio", "pasos", t0)
    if pasos[-1].corta is not None:
        plano("pasos", "estudio", "corte", pasos[-1].corte)
    t, ultima = pasos[-1].fin, pasos[-1].voz + pasos[-1].dura_voz
    # El error: atado y con el paso correcto (T21e) o, sin él, quieto o su hueco.
    hz_reel = error_quieto = None
    if spec.error is not None and "error" in rl and errores is not None and spec.error.uso != "ninguno":
        t0 = _pulso(t, pulso, ultima + 0.2)
        caps.append(["errores", t0])
        hz_reel = _horario_errores_reel(spec, errores, tramos, voces["error"], t0)
        d = decir("error", hz_reel["voz"])
        for d_ in hz_reel["tarjetas"]:
            tarjetas.append(d_)
            eventos.append(Evento("tarjeta", round(d_["desde"] + CLIC, 4), X_TARJETA_VERTICAL))
        for clave_, desde_ in hz_reel["planos"]:
            plano("errores", "estudio", "anima", desde_, clave=clave_)
        t, ultima = hz_reel["fin"], d.fin
    elif spec.error is not None and "error" in rl:
        falta = {} if spec.error.uso == "ninguno" else {"pendiente": PENDIENTE["errores"]}
        error_quieto = None if falta else {"error": _error_quieto(modelo, P)}
        t0 = _pulso(t, pulso, ultima + 0.2)
        caps.append(["errores", t0])
        d = decir("error", t0 + 0.3)
        tarjetas.append({"tipo": "error", "desde": round(t0 + 0.05, 3), "hasta": round(d.fin + 0.4, 3),
                         "titulo": spec.error.titulo})
        eventos.append(Evento("tarjeta", round(t0 + 0.05 + CLIC, 4), X_TARJETA_VERTICAL))
        plano("errores", "estudio", "quieto", t0, clave="error", **falta)
        tc = d.fin + 0.6
        tarjetas.append({"tipo": "error", "si": True, "desde": round(tc, 3), "hasta": round(tc + 1.8, 3),
                         "titulo": _correcto(spec)})
        eventos.append(Evento("tarjeta", round(tc + CLIC, 4), X_TARJETA_VERTICAL))
        plano("errores", "estudio", "quieto", tc - 0.1, clave="correcto" if falta else "error-bien", **falta)
        if falta:
            tarjetas.append({"tipo": "pendiente", "desde": round(t0, 3), "hasta": round(tc + 1.9, 3),
                             "texto": PENDIENTE["errores"]})
        t, ultima = tc + 2.1, d.fin
    # La aplicación: la primera frase sobre la prueba y de lejos, o su hueco; con «por-que» si hace falta.
    horario_practica = None
    if "aplicacion" in rl:
        t0 = _pulso(t, pulso, ultima + 0.2)
        caps.append(["aplicacion", t0])
        resto = (REEL_VOZ_CIERRE + float(voces["cierre"].segundos) + REEL_FIN) if "cierre" in rl else 0.0
        hp = _aplicacion_reel(spec, practica, voces, rl, t0, resto, pulso)
        dichos += [Dicho(tt_, clave_, "aplicacion", L) for tt_, clave_, L in hp.frases]
        t, ultima = hp.fin, hp.ultima_voz
        if practica is not None:
            horario_practica = hp
            _planos_practica(spec, hp, plano, tarjetas)
        else:
            plano("aplicacion", "campamento", "quieto", t0, clave="aplicacion", pendiente=PENDIENTE["aplicacion"])
            tarjetas.append({"tipo": "pendiente", "desde": round(t0, 3), "hasta": round(hp.fin - 0.2, 3),
                             "texto": PENDIENTE["aplicacion"]})
    # El cierre.
    golpe = None
    if "cierre" in rl:
        t0 = _pulso(t, pulso, ultima + 0.2)
        caps.append(["cierre", t0])
        golpe = round(t0 + 0.3, 4)
        eventos.append(Evento("golpe", golpe, 0.0))
        d = decir("cierre", t0 + REEL_VOZ_CIERRE)
        t = d.fin + REEL_FIN
        tarjetas.append(_tarjeta_cierre_reel(spec, rl["cierre"], t0, golpe, t))
        plano("cierre", "campamento", "cierre", t0)
    duracion = t
    # Los subtítulos, palabra por palabra.
    palabras = [{"texto": w, "desde": round(a, 3), "hasta": round(b, 3)} for dd in sorted(dichos, key=lambda x: x.t)
                for w, a, b in palabras_de(dd)]
    tarjetas.append({"tipo": "subtitulos", "desde": 0.0, "hasta": round(duracion, 3), "palabras": T.trozos(palabras)})
    n_total = int(round(duracion * fps))
    for k, pt in enumerate(planos_t):
        pt["a"] = int(round(pt["desde"] * fps))
        pt["b"] = int(round(planos_t[k + 1]["desde"] * fps)) if k + 1 < len(planos_t) else n_total
    cuadros: list = [None] * n_total
    planos: list[Plano] = []
    camaras_de: dict = {}

    def poner(pt, lista):
        for j, c in enumerate(lista):
            c.escena, c.capitulo = pt["escena"], pt["capitulo"]
            cuadros[pt["a"] + j] = c
        planos.append(Plano(pt["capitulo"], pt["escena"], pt["tipo"], pt["a"], pt["b"], pt.get("pendiente"),
                            real=pt.get("real"), clave=pt.get("clave") or ""))

    pp = next(p for p in planos_t if p["tipo"] == "pasos")
    lista = []
    for j in range(pp["b"] - pp["a"]):
        tau = (pp["a"] + j) / fps
        X, vis, fase, n, res, foco, _, _ = _estado_pasos(pasos, P, tau, h)
        lista.append(Cuadro(X, n, fase, res, n if n <= total else 0, foco=foco, visible=vis))
    metas = metas_pasos(modelo, pasos, P, ts, lista, fps, pp["a"] / fps, h)
    camaras = K.ruta(metas, fps).camaras()
    for c, cam in zip(lista, camaras):
        c.camara = cam
    camaras_de["pasos"] = camaras
    poner(pp, lista)
    tarjetas.extend(_numeros(modelo, P, lista, pp["a"], fps, (W, H), dichos))
    for pt in planos_t:
        if pt["tipo"] == "corte":
            lista = _cuadros_corte(P[total], camaras[-1], pt["b"] - pt["a"], fps, asp, area, centro_f,
                                   (lambda c: lado.bajar(c, abajo, (W, H))) if abajo else None)
            camaras_de["pasos"] = camaras + [c.camara for c in lista]
            poner(pt, lista)
    az_base = K.angulos(camaras[0])[2]
    fov = camaras[0]["fov"]

    def toma_nudo(X, polar, az, area_=area, semi=6.0, nudo=None):
        pts = nudo if nudo is not None else X
        return toma(_con_minimo(np.asarray(pts, float), semi), polar, az, asp, area_, fov)

    for pt in planos_t:
        n = pt["b"] - pt["a"]
        if n <= 0 or pt["tipo"] in ("pasos", "corte"):
            continue
        if pt["tipo"] == "orbita":
            camaras, sol_de = _apertura(spec, lambda az_: toma_nudo(X_f, POLAR_APERTURA, az_, AREA_APERTURA_AMARRE
                                                                    if _amarre(spec) else area, 5.0, nudo_c),
                                        az_base - 0.2, 0.35, n, fov, asp, fps, reel=True)
        if pt["tipo"] == "cierre":
            # Como en el video: el nudo, quieto en su lugar, entre el nombre y los subtítulos.
            c0 = _toma_cierre_vertical(spec, lambda az_, area_: toma_nudo(X_f, POLAR_APERTURA, az_, area_, 5.0, nudo_c),
                                       az_base - 0.2, nudo_f, _sol(spec, az_base - 0.2),
                                       None if spec.slug in SEGURIDAD_HECHA else _sol_campamento(az_base - 0.2))
            b, dd, po, az = _componentes(c0)
            metas = K.Metas(np.tile(b, (n, 1)), np.full(n, dd), np.full(n, po), np.full(n, az), fov, asp)
            K.girar_alrededor(metas, centro_c, GIRO_CIERRE)
            K.retroceder(metas, centro_c, TASA_CIERRE, fps)
            camaras = K.ruta(metas, fps).camaras()
        if pt["tipo"] in ("orbita", "cierre"):
            camaras_de[pt["tipo"]] = camaras
            poner(pt, [Cuadro(X_f, total + 1, "pausa", None, 0, camara=cam, foco=centro_c, visible=vis_f)
                       for cam in camaras])
        if pt["tipo"] == "anima":
            poner(pt, _cuadros_errores(pt["clave"], pt["a"], pt["b"], fps, hz_reel, errores, modelo, P, az_base,
                                       toma_nudo))
        if pt["tipo"] == "practica":
            pt["real"] = _tramos_reales(horario_practica, pt["a"], pt["b"], fps)
            poner(pt, PL.cuadros(pt["en_tiempo"], pt["a"], pt["b"], fps, horario_practica, practica, spec, asp, area))
    for pt in planos_t:
        n = pt["b"] - pt["a"]
        if n <= 0 or pt["tipo"] != "quieto":
            continue
        clave = pt["clave"]
        quieto, zooms = _quieto(clave, modelo, P, X_f, vis_f, nudo_f, centro_f, camaras_de, n, fps, asp, area, fov,
                                az_base, toma_nudo, error_quieto)
        quietos[clave] = quieto
        poner(pt, [Cuadro(quieto.X, total + 1, "pausa", quieto.resaltado, 0, camara=quieto.camara, foco=quieto.foco,
                          visible=quieto.visible, quieto=clave, zoom=float(z)) for z in zooms])
    if any(c is None for c in cuadros):
        raise MontajeError(f"{spec.slug}: quedaron cuadros del reel sin plano")
    _sin_huecos(spec, planos, cuadros, practica)
    if pasos[-1].corta is not None:
        _sin_cinta(cuadros, quietos, X_f)
    _firme_sin_gancho(spec, cuadros, h)
    _firme_que_sigue(spec, cuadros, quietos, h)
    planos.sort(key=lambda p: p.desde)
    capitulos = [(nombre, t0, caps[k + 1][1] if k + 1 < len(caps) else duracion) for k, (nombre, t0) in enumerate(caps)]
    tarjetas.sort(key=lambda d: d["desde"])
    return Montaje(spec.slug, formato, fps, cuadros, planos, tarjetas, dichos, eventos, capitulos, golpe, quietos,
                   (capitulos[1][1], capitulos[1][2]) if len(capitulos) > 1 else (0.0, 0.0), h,
                   practica if horario_practica is not None else None, sol_de)


# --------------------------------------------------------------------------
# La calidad
# --------------------------------------------------------------------------
def voces_disponibles(partes) -> dict:
    """Las locuciones que ya están en el caché de la voz de los videos y, las que faltan, estimadas:
    para medir el video sin la tarjeta."""
    from . import voz as V
    try:
        hechas = V.en_cache([p.voz for p in partes], V.VOZ)
    except Exception:            # sin la muestra de la voz (un clon sin entradas): todo estimado
        hechas = [None] * len(partes)
    return {p.clave: (L if L is not None else estimada(p.voz)) for p, L in zip(partes, hechas)}


def calidad(modelo, tramos, formato: str = "horizontal", errores=None, practica=None) -> dict:
    """La calidad del video completo, sin dibujarlo: la cámara de cada plano (las paradas y el
    tiempo quieta, cuya meta es cero) y el movimiento de la cuerda en el paso a paso, al tiempo que
    marca la voz (las voces del caché, o estimadas). Con `errores` (`video.errores`), también el del
    error con imagen, sin la cámara rápida, y con `practica` (`video.practica`), la cámara de los planos
    de «En la práctica», y el movimiento de su cuerda, su lona y sus demás cuerdas, a su velocidad. La
    medida de T21 (`video.calidad`) no cambia."""
    from . import guion as G
    from .fisica.calidad import largo, medir
    from .video import mano
    partes = G.partes(modelo.spec)
    mo = montar(modelo, tramos, formato, voces_disponibles(partes), partes, errores=errores, practica=practica)
    pp = next(p for p in mo.planos if p.tipo == "pasos")
    cuadros = mo.cuadros[pp.desde:pp.hasta]
    puntas = None
    if any(c.visible is not None for c in cuadros):
        puntas = [mano(c.X, mo.h, c.visible) for c in cuadros]
    pasos = medir([c.X for c in cuadros], mo.fps, fases=[c.fase for c in cuadros], puntas=puntas,
                  largos=[largo(c.X) for c in cuadros])
    out = {"segundos": round(mo.duracion, 2), "capitulos": [(c, round(a, 2), round(b, 2)) for c, a, b in mo.capitulos],
           "camara": camara_por_plano(mo), "pasos": pasos}
    # El error con imagen, plano por plano: cada uno es un corte, y la cámara rápida no se mide (va a
    # propósito a saltos de casi un segundo del motor por cuadro). La cuerda que se suelta de golpe tampoco
    # entra en la cuenta de su plano: va en `fuera`, con lo que mide y por qué.
    errs = {}
    for p in mo.planos:
        if p.tipo != "anima":
            continue
        cs = [c for c in mo.cuadros[p.desde:p.hasta] if c.fase != "terminar"]
        if len(cs) >= 4:
            def mide(lista):
                m = medir([c.X for c in lista], mo.fps, fases=[c.fase for c in lista], largos=[largo(c.X) for c in lista])
                return {k: m[k] for k in ("brincos", "picos", "temblores", "aceleracion")}
            k = len(cs) if p.suelta is None else p.suelta - p.desde
            e = errs[f"{p.capitulo}-{p.desde}"] = mide(cs[:k])
            if k < len(cs):
                # Desde dos cuadros antes, para que el primero de `fuera` también tenga su aceleración.
                e["fuera"] = {"desde": round(p.suelta / mo.fps, 2), "cuadros": len(cs) - k,
                              **mide(cs[max(0, k - 2):]), "razon": FUERA_CAIDA}
    if errs:
        out["errores"] = errs
    # «En la práctica» con el motor, a su velocidad: la cuerda, la lona y las demás cuerdas.
    if practica is not None and practica.get("X"):
        from .prueba_falla import calidad_de
        out["practica"], out["practica_otras"] = calidad_de(practica)
    return out
def camara_por_plano(m: Montaje) -> dict:
    """La cámara de cada plano (la equivalente en los cuadros quietos), medida aparte: un corte
    entre planos no es una parada. Da las paradas, la parte del tiempo quieta y la aceleración
    máxima, en total y por plano."""
    from .fisica.calidad import medir
    out, paradas, quietos, cuadros = [], 0, 0.0, 0
    acel = 0.0
    for p in m.planos:
        cams = [equivalente(c.camara, c.zoom) for c in m.cuadros[p.desde:p.hasta]]
        if len(cams) < 4:
            continue
        r = medir([np.asarray(c["pos"], float).reshape(1, 3) for c in cams], m.fps)
        out.append({"capitulo": p.capitulo, "tipo": p.tipo, "paradas": r["paradas"], "quietos": r["quietos"],
                    "aceleracion": r["aceleracion"]["max"] if r["aceleracion"] else 0.0})
        paradas += r["paradas"]
        quietos += r["quietos"] * len(cams)
        cuadros += len(cams)
        acel = max(acel, out[-1]["aceleracion"])
    return {"paradas": paradas, "quietos": round(quietos / max(1, cuadros), 4), "aceleracion_max": round(acel, 2),
            "planos": out}
