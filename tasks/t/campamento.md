# El campamento aclarado

## Objetivo

Suavizar los cortes entre el estudio y el campamento. El campamento está a la sombra de los árboles, y en los cortes el brillo cambia de golpe. Gabriel (29 nov): «Prefiero aclarar el campamento y ver cómo se ve».

## Estado

**Aprobado, programado y visto en Blender** (30 nov). Gabriel: «Sí a las tres». El código está en `claude/campamento-y-materiales` (6ecdc16), sobre `claude/t22c-viento` (al día con 836c36c, en 48ea2ea), sin integrar: la misma rama que el pasto y la tabla (`tasks/t/librerias.md`). Los cuadros con el código, al lado de los aprobados: `D:\nudos\librerias\paginas\materiales-codigo.html`.

## Para la próxima sesión

- **Los doce cuadros con el código, hechos:** la mesa (los cuatro de la apertura y la seguridad) sale igual a la aprobada, 0,00 de 255; «En la práctica» difiere solo en el pasto y las hojas (de 1,0 a 14,9 de media).
- Se integra con la corrida de «más presencia», T21e y el viento: es la que vuelve a dibujar «En la práctica».
- Las previas del 29 de noviembre del amarre tienen la falla de la tierra que se daba sombra a sí misma, ya arreglada en `main`: en la mesa, el código de hoy sale hasta 10 de brillo más claro que ellas (de cerca, 45 a 50; al salir, 55 a 65), sin aclarar nada. Lo que se mida contra esas previas lleva esa diferencia.

## Qué falta

1. Decidir el pasto alrededor de la junta (`tasks/t/librerias.md`).
2. Integrar, con la suite entera en su ventana.

## Qué espera a Gabriel

Nada: lo ve en la próxima previa.

## Archivos y órdenes

- `render/blender/utileria.py` (`tierra()`, el sol del lugar), `render/blender/aspecto.py` (`mundo_campamento`) y `nudos/aspecto.py`.
- La primera pasada: `D:\nudos\librerias\campamento`: `cubos.py` (deshacer AgX, la exposición y el color A, en un solo cubo), `hallar.py` (qué PNG es cada cuadro), `componer_todo.py`, `clips.py`, `clips2.py`, `medir_c.py`, `rejilla2.py` (todas las combinaciones) y `pagina.py`. Un proceso, un hilo y prioridad baja. Usa los cuadros de `D:\nudos\cuadros`, sin tocarlos.
- Los doce cuadros: en la misma carpeta, `reconstruir.py` (el montaje del 29 de noviembre desde lo guardado, con el motor, la voz y el reconocimiento de voz bloqueados: da los mismos PNG y los mismos cortes), `doce.py` (los 24 cuadros, en 2,5 min con la tarjeta), `medir_b.py` y `pagina_b.py`. Los PNG y `medido.json`, en `blender\`.
- `python -m nudos prueba-utileria [lugar ...] [--aplicacion <carpeta>]`: los cuadros clave de cada lugar, con `NUDOS_RECURSOS` en un worktree.

## Diseño

Aclarar el campamento es subir su luz sin que parezca otro lugar. La otra salida que se le ofreció a Gabriel era un fundido corto en los cortes.

**La propuesta: la exposición de la cámara, por escena.** Es lo que imitan los cuadros de la página: `view_settings.exposure`, que ya se pone en `asp.vista` con `a["exposicion"]` (hoy 0). `calibrar` la apaga para medir la tierra y la devuelve, así que la tierra calibrada no cambia.
- **La mesa** (la apertura, la seguridad, el cierre y los quietos del campamento): `AJUSTES_ESCENA["campamento"]["exposicion"]` en `nudos/aspecto.py`.
- **«En la práctica»:** una llave aparte, `"exposicion_practica"`, en el mismo sitio, y que `render/blender/utileria.py` la ponga en vez de la otra. **No en `nudos/utileria.py` (`aspecto_de`),** aunque sería lo natural: ese archivo está en `video.CODIGO_PRACTICA`, y cambiarlo vuelve a atar «En la práctica» con el motor (51 y 8 min). `nudos/aspecto.py` y `render/blender/utileria.py` no están ahí (comprobado), solo en la del dibujo.

| Cómo | Qué cambia | Huella y lo que se vuelve a dibujar | Sirve |
|---|---|---|---|
| **La exposición de la cámara** | todo parejo, el cielo también | `nudos/aspecto.py` y, por separado, `render/blender/utileria.py`: los cuadros del campamento (la apertura, la seguridad, el cierre y «En la práctica») de los tres pilotos. El estudio y las fichas, no. No se vuelve a atar nada | Sí |
| La fuerza del HDRI (`hdri_fuerza`) | los objetos y la tierra de lejos | la misma, pero además hay que cambiar `tierra`: su color se divide por la luz medida (`1/luz`), así que de cerca no aclara, y entre 25 y 50 m quedaría una costura con la de lejos, que sí sube. Puede cambiar también qué píxeles toma EEVEE como sol (`umbral_sol`). Según el código, sin probarlo | No |
| El sol (`umbral_sol`, `sol_angulo`, el giro) | las sombras | la misma. En la tierra las sombras vienen en la foto, así que no se van; las de los objetos dejarían de coincidir con ellas | No |
| Una luz de relleno | los objetos, no la tierra de cerca (la calibración la descuenta) ni el cielo | la misma. El nudo se vería mejor, pero despegado del suelo | No, salvo que falte |
| En la composición (`nudos/color.py`, un cubo por escena) | lo mismo que la exposición | solo los tramos: no se dibuja nada | Como está la página. En 8 bits, lo muy oscuro sube con escalones de 1,9 niveles con +1,5 (hoy, 1,25) |

- **Cuándo:** en la corrida que ya vuelve a dibujar «En la práctica» (más presencia, T21e y el viento). Aparte, costaría los 684 cuadros de «En la práctica» de cada previa y los de la mesa. Antes de T19, porque en 4K los cuadros se borran al componer.
- **El viento:** los cuadros que aprobó (`D:\nudos\previas\viento`) son con la luz de hoy. Al aclarar cambia solo su luz.

**Los cuadros de Blender para confirmarlo:** doce, en 1920 × 1080 y 32 muestras, con el color A después. Del as de guía y del amarre: el primero de «En la práctica», de cerca, de lejos y el último antes de la seguridad, a +0,75 (8); y la apertura y la seguridad, a +0,5 (4). Cada uno, también sin aclarar, para medir.

## Lo medido

Al entrar a «En la práctica», el brillo medio baja de unos 112 a 70 u 80, y al volver al estudio sube a más de 90 (T22b, 29 nov).

**Aclarar sin volver a dibujar (pruebas de librerías, 30 nov).** Deshaciendo el AgX del cuadro y subiendo la exposición, el corte del as de guía y el del amarre bajan, en brillo medio: hoy, −39 y −56; con +0,5 pasos, −29 y −48; con +0,75, −23 y −44; con +1, −18 y −39. El as de guía pasa de 112 a 73 y el amarre de 114 a 58, con sus tarjetas. La inversa está en `D:\nudos\librerias\lut\guiones`, sin Blender, y los cuadros, en `lut-con-nombre.html`. Sirve para elegir cuánto aclarar antes de gastar tarjeta; el cambio bueno es en la luz de la escena. Ninguna película lo arregla. **Gabriel eligió la A (Portra) el 30 nov:** con ella el corte baja −40 y −61, así que los cuadros de aquí se miran con la A puesta.

**La primera pasada, con el color A (30 nov).** Con los PNG limpios de `D:\nudos\cuadros`: deshacer el AgX, subir la exposición, volver a AgX y el color A (`config/color/tarde.cube`), en un solo cubo. La composición sin color ni nivel da el cuadro de la previa (2,1 a 3,9 de 255, que es la compresión; en el último quieto del cierre el acercamiento quedó aproximado). El brillo medio, con sus tarjetas, del último cuadro antes de cada corte y del primero después:

| Corte | Hoy | +0,5 | +0,75 | +1 | Por separado |
|---|---|---|---|---|---|
| As de guía: del estudio a «En la práctica» | 110 → 70 (−40) | −29 | −23 | −18 | −6 |
| As de guía: de «En la práctica» a la seguridad | 59 → 94 (+34) | +41 | +44 | +47 | +24 |
| As de guía: de la apertura al estudio | 90 → 121 (+31) | +16 | +8 | +1 | +16 |
| Amarre: del estudio a «En la práctica» | 114 → 58 (−56) | −48 | −43 | −38 | −27 |
| Amarre: de «En la práctica» a la seguridad | 55 → 82 (+27) | +34 | +38 | +41 | +19 |
| Amarre: de la apertura al estudio | 61 → 101 (+41) | +32 | +27 | +22 | +32 |
| El mayor / los seis sumados | 56 / 228 | 48 / 199 | 44 / 183 | 47 / 166 | 32 / 123 |

- **El corte que no se había medido:** de «En la práctica» a la seguridad, los dos en el campamento. La mesa está al sol y «En la práctica», a la sombra; subirlos igual lo empeora. Otras combinaciones: +1 y +0,5, 38 / 163; +1,25 y +0,5, 33 / 144; +1,5 y +0,75, 31 / 124.
- **Se lee mejor en todos los niveles.** En la caja del nudo (contraste de L* / detalle / casi negro): el as de guía en el árbol, 14,3 / 3,5 / 43 % hoy; 15,8 / 4,0 / 8 % con +0,5; 17,2 / 4,4 / 6 % con +1; 18,2 / 4,7 / 4 % con +1,5. El amarre de la pata, 23,1 / 4,8 / 36 %; 26,0 / 5,7 / 27 %; 28,2 / 6,4 / 21 %; 29,8 / 7,1 / 15 %. La apertura y el cierre, igual.
- **No se quema nada:** con un canal en 250 o más hay 0,07 % como mucho, en la seguridad con +1 y en el tronco con +1,5. El cielo entre los árboles no llega a blanco en ninguno.
- **Se lava:** el croma del cielo, 13,5 hoy, 11,0 con +1 y 9,1 con +1,5; el de la lona, 21,0, 16,1 y 13,2, y su claridad, 60, 74 y 80. El tronco, de 44 a 61 y 70.
- **Los palos grises** al sol: claridad 44 hoy (en el estudio, 46), 52 con +0,5, 60 con +1 y 66 con +1,5. No se tiñen, pero dejan de ser el gris oscuro que eligió.
- **Las sombras:** casi negro, el toldo de lejos del 40 % al 26 % con +1 y al 19 % con +1,5; la mesa de lejos, del 11 % al 3 % y al 2 %.
- **El ruido y los escalones** de los 8 bits: el grano fino de los árboles del fondo, 2,4 hoy, 3,9 con +1 y 4,7 con +1,5; el escalón más grande, 1,25, 1,58 y 1,87 niveles.
- **La apertura del as de guía,** con +1, queda en su último medio segundo más clara que el estudio que sigue (126 contra 121).

**Los doce cuadros en Blender, con +0,75 y la mesa +0,5, y el color A (30 nov).** El brillo medio, con tarjetas, a los dos lados de cada corte. La página de la primera pasada no tenía esta combinación, así que su columna se compuso otra vez:

| Corte | Hoy | La página | Blender |
|---|---|---|---|
| As de guía: del estudio a «En la práctica» | 110 → 70 (−40) | −23 | 110 → 86 (−24) |
| As de guía: de «En la práctica» a la seguridad | 59 → 93 (+34) | +37 | 69 → 107 (+38) |
| As de guía: de la apertura al estudio | 90 → 121 (+31) | +16 | 105 → 121 (+16) |
| Amarre: del estudio a «En la práctica» | 114 → 58 (−56) | −43 | 114 → 72 (−42) |
| Amarre: de «En la práctica» a la seguridad | 55 → 82 (+27) | +31 | 79 → 94 (+15) |
| Amarre: de la apertura al estudio | 61 → 101 (+41) | +32 | 69 → 101 (+32) |
| El mayor / los seis sumados | 56 / 228 | 43 / 182 | 42 / 166 |

- **Coinciden con la composición.** El PNG de hoy aclarado después, contra el dibujado con la exposición: 0,7 a 1,1 de 255 de media, de 2 a 7 en el 99 % y menos de 0,6 de brillo. La exposición en Blender y en la composición dan lo mismo.
- **La salida del amarre** baja a +15, y en la página era +31: es la falla de la tierra de las previas, que ya no está (de 55 a 65 sin aclarar nada, y 79 con +0,75).
- **El ruido de los árboles del fondo** en 1080p: 1,01 hoy, 1,44 aclarado después y 1,44 en Blender; la tierra en sombra, 1,21, 1,75 y 1,74. Es el detalle de la foto, que se ve más: con 32 muestras no aparece ruido. El recorte al 100 % está en la página.
- **No se quema nada:** 0,02 % como mucho con un canal en 250 o más (la seguridad del as de guía).
- **Se lee mejor:** la caja del nudo del árbol, de contraste 14,3 a 16,4 y de 45 % a 7 % casi negro; el amarre de la pata, de 23,2 a 27,3 y de 36 % a 23 %.
- **El color:** la lona, de claridad 59,7 a 70,5 y de croma 21,0 a 17,5; el palo de cerca, de 44 a 56 (en el estudio, 46).
- **Lo que tardó:** en 1080p y 32 muestras, 0,9 a 5,5 s por cuadro de «En la práctica» y 8 a 10 s los de la mesa, con el arranque de Blender; armar cada lugar, de 2 a 5 s. Con aclarado o sin él, igual.

**El código (30 nov),** en `claude/campamento-y-materiales`: `AJUSTES_ESCENA["campamento"]` en `nudos/aspecto.py` lleva `"exposicion": 0.5` (la mesa) y `"exposicion_practica": 0.75`, y `main()` de `render/blender/utileria.py` pone la segunda. `calibrar` ya apagaba la exposición y la devolvía: una prueba lo comprueba con un `bpy` de mentira, y otra, que `main` pone 0,75 en «En la práctica» y 0,5 si la llave no está. El estudio sigue en 0.

Las huellas, con `NUDOS_MOTOR=1`:

| | Antes | Ahora |
|---|---|---|
| `codigo_atar` (motor) | c5136b35a48689c9 | c5136b35a48689c9 |
| `codigo_practica` (motor de «En la práctica») | cc8e3e3de21d6bc8 | cc8e3e3de21d6bc8 |
| `CODIGO_TOLDO` y `CODIGO_FALLAS` (motor) | 4f55e0a5b79ac306 y 3b1c37d3397fcb26 | iguales |
| `CODIGO_RENDER` y el aspecto del estudio | 2fd6536140372806 y bfc69e8bd85cf7f8 | iguales |
| `armado.CODIGO_PRACTICA` (el dibujo de «En la práctica») | a5cb1c4fd5a75a72 | 7719021e28e9d0c3 (con «más presencia» unida, 21e6f86ab5e04a03) |
| El aspecto del campamento (la mesa: la apertura, la seguridad y el cierre) | a378d2eae38f4b1d | 8320d2f3bc7f6ed2 |
