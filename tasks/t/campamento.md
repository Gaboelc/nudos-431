# El campamento aclarado

## Objetivo

Suavizar los cortes entre el estudio y el campamento. El campamento está a la sombra de los árboles, y en los cortes el brillo cambia de golpe. Gabriel (29 nov): «Prefiero aclarar el campamento y ver cómo se ve».

## Estado

**La primera pasada está lista y espera a Gabriel** (30 nov): `D:\nudos\librerias\paginas\campamento.html`, sin Blender ni tarjeta, con los cuadros de las previas del 29 de noviembre y el color A puesto. Muestra hoy, +0,5, +0,75, +1 y una quinta opción que salió al medir: **por separado**, «En la práctica» con +1,5 y la mesa (la apertura, la seguridad y el cierre) con +0,5. No hay código todavía.

## Para la próxima sesión

- Con lo que elija Gabriel: los cuadros de confirmación en Blender («Diseño», abajo) y, con su visto bueno, el código. No se vuelve a dibujar un video entero para esto.
- Va entre corridas del motor o cuando la sesión pesada esté libre, porque usa la tarjeta.
- Aclarar el campamento cambia también «En la práctica» del as de guía, que ya estaba aprobada: los cuadros clave tienen que mostrar los dos, el as de guía y la mesa, y el corte con el estudio. Gabriel decide viendo el antes y el después.

## Qué falta

1. Que Gabriel elija el nivel en la página.
1b. Los doce cuadros de confirmación en Blender, con ese nivel.
2. Con el visto bueno de Gabriel: el cambio en el código. Va en la misma corrida que todo lo demás que vuelve a dibujar «En la práctica» (`tasks/t/t22b.md`).

## Qué espera a Gabriel

Elegir en `campamento.html`: hoy, +0,5, +0,75, +1 o por separado. Recomendación: por separado (+1,5 en «En la práctica» y +0,5 en la mesa), porque es la única que baja los seis cortes sin empeorar ninguno y la que mejor deja ver el nudo. Se basa en lo que pidió: «Prefiero aclarar el campamento y ver cómo se ve» (`docs/decisiones.md`, «Video»). Lo que pierde: los palos al sol quedan más claros que el gris oscuro que eligió (claridad 66; en el estudio, 46) y la lona pierde color. Si eso le molesta, +1 y +0,5.

## Archivos y órdenes

- `render/blender/utileria.py` (`tierra()`, el sol del lugar), `render/blender/aspecto.py` (`mundo_campamento`) y `nudos/aspecto.py`.
- La primera pasada: `D:\nudos\librerias\campamento`: `cubos.py` (deshacer AgX, la exposición y el color A, en un solo cubo), `hallar.py` (qué PNG es cada cuadro), `componer_todo.py`, `clips.py`, `clips2.py`, `medir_c.py`, `rejilla2.py` (todas las combinaciones) y `pagina.py`. Un proceso, un hilo y prioridad baja. Usa los cuadros de `D:\nudos\cuadros`, sin tocarlos.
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

**Los cuadros de Blender para confirmarlo:** doce, en 1920 × 1080 y 32 muestras, con el nivel que elija y con el color A después. Del as de guía y del amarre: el primero de «En la práctica» después del corte, de cerca, de lejos y el último antes de la seguridad (8); y la apertura y la seguridad de cada uno (4). Son dos lugares que se arman en unos 9 s cada uno, y de 1 a 2 s por cuadro: unos 2 min. Salen de los lotes rescatados de T22c, como los de la prueba 3 de librerías, así que caben en su ventana de 45 min. Lo que hay que mirar: que el ruido de los árboles del fondo no se note y que coincidan con los de la página.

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
