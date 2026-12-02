# Más rápido: el motor y el render

## Objetivo

Que atar y dibujar los 36 nudos tarde menos, sin que se vea distinto. Gabriel (1 dic): «no hay más formas de optimizar el motor o los renders para que corran más rápido?».

## Estado

Buscado y medido en parte por la gestora (1 dic). Lo de antes está en `tasks/t/librerias.md`: los seis ahorros del render (hechos), en qué se va el tiempo del motor, y la 15 y la 16 (aprobadas). Las nuevas van de la 24 a la 33. La 24, 25, 26 y 27, aprobadas («Sí, las cuatro», 1 dic): las programa la sesión de T8. La 28, medida: con Vulkan y cinco ajustes, de 22 a 32 % menos en el estudio. Gabriel no vio diferencia en ninguno de los 29 pares y aprobó programarla («Sí, prográmala», 1 dic): la programa «más presencia». De la 29 a la 33, aprobadas («Sí, las cinco», 1 dic): después de los pilotos en 4K y antes de los otros 33; la 29 en el reel se le muestra antes. Se escriben ya («Si, que escriban», 1 dic): la 29, 30 y 32, T21e (`claude/previas-29-30-32`); la 31 y la 33, T8 (`claude/cola-31-33`), sobre las escenas en el código.

## Para la próxima sesión

- Los guiones y los registros: `D:\nudos\velocidad\` (`motor_ideas2.py`, `paso_entero.py`, `cruces_rapidos.py` y `mallas_tiempo.py`). Son parches en memoria: no tocan el repositorio ni escriben en `D:\nudos\cuadros`. Se corren con `PYTHONPATH` a la raíz del repositorio.
- El reloj solo sirve con el proceso fijado a un núcleo rápido (los guiones lo hacen) y con las variantes intercaladas: sin eso, la misma cuenta dio 14,0 y 9,0 s.

## Qué falta

1. Lo que decida Gabriel (abajo).
2. Los núcleos rápidos (T21e, agendado), también para el proceso de Blender.

## Qué espera a Gabriel

Nada por ahora: lo decidido está en «Estado».

## Archivos y órdenes

`nudos/fisica/integrador.py` (24 y 27), `nudos/cruces.py` (25), `nudos/fisica/contacto.py` (26), `nudos/fisica/conjunto.py` (24 en el toldo), `render/blender/aspecto.py` (28), `nudos/blender.py` (29 y 30), `nudos/tarjetas.py` (31), `nudos/video.py` (32) y la cola de T19 (33).

## El motor, medido (1 dic)

Un proceso, en un núcleo rápido, con el código de `main` (0c119e6). El as de guía, pasos enteros, de principio a fin:

| | Paso 3 | Paso 4 | ¿Da lo mismo? |
|---|---|---|---|
| Cuando se ató de verdad (`atado.json`) | 44,3 s | 226,0 s | |
| Hoy, en un núcleo rápido | 15,2 | 93,3 | bit a bit (los mismos 658 y 5119 Newton) |
| Con la 24 y la 25 | 11,2 (1,35 veces) | 79,6 (1,17) | **bit a bit**, en todos los cuadros |
| Con la 15 sola | 11,8 (1,28) | 62,7 (1,49) | a 3e-13 d |
| Con la 15, 24, 25 y 26 | 8,1 (1,88) | 48,5 (1,92) | a 4e-13 d, sin fallas |
| Y con la 27 | 6,4 (2,36) | 41,4 (2,25) | a 2,8e-6 d (22 millonésimas de milímetro), sin fallas |

- **24. El Hessiano, solo si hace falta.** En cada subpaso, la última vuelta de Newton lo calcula y lo tira, porque ya convergió: es el 19 % de los que se calculan. Con la energía y el gradiente primero, ahorra del 11 al 16 % y da lo mismo bit a bit. Vale también para asentar los 36 modelos (el mismo `newton`) y, con su cambio aparte, para el toldo (`conjunto.py`, sin medir).
- **25. Buscar los cruces solo entre tramos cuyas cajas se tocan.** `cruces_2d` mira todos los pares: 96 ms por forma en promedio (550, 1303 y 2128 nodos). Barriendo por x y en el mismo orden, 0,44 ms: 220 veces menos, y el mismo resultado exacto en 51 de 51 formas. En el paso 3 buscar cruces era 1,7 de 14,6 s.
- **26. Los candidatos de contacto guardados al atar,** como ya hace `acoplado.MallaAcoplada`: la búsqueda gruesa, 54 veces en vez de 1300, y cambia en 4e-15 d. Con ella, la 16 casi no agrega nada.
- **27. Newton termina en 1e-4 N,** no en 1e-6: del 12 al 16 % menos de vueltas. No es bit a bit. Entra solo si `referencia` y `comparar` dan los 36 iguales a la vista.
- **Los núcleos rápidos:** de 2,4 a 2,9 veces entre lo que tardó de verdad y lo de hoy en un núcleo rápido. Cuenta también lo que corría al lado, así que es un tope; lo mide T21e.
- **Todo junto:** el atado del as de guía, de 13 min (la suma de sus pasos, un proceso) a cerca de 2 y medio, calculado con los pasos 3 y 4. Los pasos ya van en procesos aparte (`procesos.mapa`).

## El render: dónde está el tiempo

El 4K del as de guía, 5,6 h sin el reel y sin las escenas nuevas: el estudio, 6 644 cuadros a 2,13 s, 3,9 h (el 70 %); «En la práctica», 1,1 h; la mesa al sol, 0,6. Con las escenas nuevas, 6,3 h; los 36, si todos fueran como él, unos 9,5 días. **El render es casi todo lo que falta:** el motor, en un proceso, es cerca de un día.

- **28. Qué cuesta cada ajuste de EEVEE en 4K, en el estudio. No está medido.** Lo que se sabe: el tiempo crece derecho con las muestras (en 4K, 64 cuestan el doble que 32), así que casi todo va por muestra; y el estudio cuesta 2,13 s contra 1,57 de la mesa al sol, que tiene una luz en vez de tres y no tiene barniz. Nuestros ajustes son más caros que los de Blender por omisión: los reflejos trazados a resolución entera (por omisión, la mitad), 2 rayos de sombra (1), 8 pasos (6) y rugosidad hasta 0,6 (0,5), y Blender corre con OpenGL (también trae Vulkan). Las pruebas del parpadeo (30 nov) los quitaron de a uno, pero en la previa y en el campamento, donde casi no pesan.
  - La medida: diez cuadros de 4K del paso 4 y diez del amarre, con cada ajuste y con Vulkan: unos 40 min de tarjeta, sola. Lo que cambie la imagen, a ciegas para Gabriel. «Sin temblor» en las sombras ya se vio: salen duras y dentadas (T22c).
  - Cada 10 % que baje el estudio son unos 24 min por nudo y 14 h en los 36.
  - La tarjeta llega a su tope de potencia (200 W) en el estudio, y no se puede subir.
- **Blender en los núcleos rápidos** (con T21e): de los 2,13 s, unos 0,4 son del procesador (poner la malla, evaluar la escena y escribir el TIFF), con la tarjeta esperando.

## Las previas y la cola

- **29. La malla según el tamaño del cuadro,** en las previas y el reel: hoy lleva 480 vértices por nodo en todos los formatos, y en 960 × 540 miden menos de un píxel. Con 3 anillos y 48 lados son 3,3 veces menos, y armarla baja de 0,81 a 0,38 s en el amarre (1,02 millones de vértices). Cambia la previa en menos de un píxel; el 4K queda igual. Sin medir en Blender.
- **30. Armar la malla sin numpy anillo por anillo:** la mitad del tiempo es `varilla.transportar` (0,19 de 0,37 s con el perfilador). El mismo resultado, o a 1e-15. En un núcleo rápido armarla tarda la mitad que en uno lento (0,21 contra 0,43 s).
- **31. Las tarjetas repetidas:** en la previa del as de guía Edge dibuja 4757 y solo 2181 son distintas; en el amarre, 5580 y 2274. Con las mismas imágenes, entre 2 y 6 min menos de Edge por previa, y deja libre el procesador.
- **32. La pose del error, guardada:** `video.errores` la arma con el motor cada vez, aunque la pieza ya esté atada (en el amarre, 4 min por orden con la máquina cargada). Da lo mismo.
- **33. La cola de los 33, encadenada:** mientras la tarjeta dibuja un nudo, el procesador ata, arma las mallas y dibuja las tarjetas del siguiente. Va en T19.

## Lo que no se recomienda

- **30 cuadros por segundo o dibujar más chico y agrandar:** Gabriel decidió «en 4K a 60 fps, sin reescalar» (25 nov).
- **Menos muestras en todo:** con 16 se ve ruido y las escenas pasan el límite del parpadeo. En el estudio, 24 se puede probar a ciegas dentro de la 28.
- **Alquilar una tarjeta en internet:** cuesta plata y hay que subir los modelos y las texturas afuera (Megascans no se reparte).
- **Numba, PyPardiso al atar o el motor en la tarjeta:** D11 sigue vigente; la comparación del viento dice si vale la pena mirarlo.

## La 28, programada (1 dic, en `claude/eevee-rapido`)

Gabriel: «Ninguno» (a ciegas, no vio diferencia en los 29 pares) y «Sí, prográmala» (1 dic).
- **La combinación,** en `render/blender/aspecto.motor`: el trazado a la mitad, el denoise sin la parte bilateral, la GI a un cuarto, un rayo de sombra (también en `aspecto.AJUSTES_MOTOR`) y seis pasos. Las 32 muestras, como estaban.
- **Vulkan,** con `video.orden_blender` (`--gpu-backend`): el estudio y la mesa al sol (`video.GPU_VIDEO`), «En la práctica» (`armado.GPU_PRACTICA`) y los videos de los pasos solos (`video.dibujar`). Las fichas (Cycles, `blender.renderizar`) se abren como siempre. La GPU va en la base de la huella de cada cuadro.
- **La huella:** cambian todos los cuadros del video (el código de `render/blender/aspecto.py` y la GPU). La del atado sigue en `5b988b600b8b2c9c`: nada de lo que cambia está en su cierre.
- **La memoria, con Vulkan** (`D:\nudos\velocidad\eevee\rapido`, `guiones/rapido.py`). Es la de Blender, sin el escritorio:

| | OpenGL | Vulkan | Con el escritorio, Vulkan |
|---|---|---|---|
| «En la práctica», el árbol, 4K | 6,2 GB | 9,6 a 10,0 | 10,6 a 11,2 de 12 |
| «En la práctica», la pata, 4K | 5,8 | 8,9 a 9,2 | 10,0 a 10,4 |
| La previa del estudio (as de guía, paso 4) | 1,4 | 2,8 | |
| El estudio y la mesa al sol, 4K, un cuadro | 2,8 a 2,9 | 2,9 a 3,3 | |

  No pasa de 10,5 GB, así que «En la práctica» va con Vulkan, pero queda poco margen. `armado.MEMORIA` pasa de 3 000 a 5 000 MB: un Blender de la previa con Vulkan, 2 814, más lo que pesa de más la escena más pesada.
- **La velocidad en «En la práctica»,** que no se había medido: el árbol, de 1,41 a 1,16 s por cuadro con Vulkan (los dos con la combinación); la pata, de 1,59 a 1,48. La primera vez la pata salió despareja (de 1,5 a 2,3 s) mientras Vulkan compilaba sus shaders; la segunda, pareja.
- **La imagen,** un cuadro de cada toma antes (main, a058349, OpenGL) y después, en `D:\nudos\previas\eevee-rapido\hoja-antes-despues.jpg`. En el estudio y la mesa al sol, el después es el de la prueba que vio Gabriel: contra la combinación con Vulkan de la medida, media de 0,001 a 0,003 y percentil 99,9 de 0 a 1, que es el ruido. **«En la práctica» no estuvo en la prueba a ciegas:** el árbol cambia poco (media 0,19, percentil 99,9 de 6, el mismo brillo), pero en la pata el pasto queda un nivel más oscuro (brillo de 64,5 a 63,5; media 1,5, percentil 99,9 de 20). Es la combinación (con OpenGL, 1,1) más Vulkan (0,7). A la vista casi no se nota; está en la hoja para que lo vea Gabriel.
- **Las pruebas:** siete nuevas en `tests/test_armado.py`, y los 21 errores a propósito se notan. Pasan 390 más las nuevas, en ocho módulos, sin Blender. La suite entera, la gestora.

**La foto del cielo y las texturas grandes,** medidas (Gabriel: «Sí, que lo mida», 1 dic). Nada programado. «En la práctica», 4K, con Vulkan y el código de esta rama, 12 cuadros del árbol y 12 de la pata por variante, sin tocar el repositorio (`guiones/cielo.py` y `cielo_dentro.py`, en `D:\nudos\velocidad\eevee`). La memoria es la de Blender, sin el escritorio (de 1,1 a 1,2 GB); la diferencia, contra «hoy» en los mismos cuadros, en niveles de 255, en todo el cuadro y en su franja de arriba (el fondo):

| Variante | Árbol | Pata | Árbol: media y 99,9 % (arriba) | Pata |
|---|---|---|---|---|
| Hoy | 9,47 GB | 8,94 | | |
| Hoy, otra vez (el ruido) | 9,42 | 9,20 | 0,001 y 1 (0,001 y 0) | 0,002 y 1 |
| La foto de 16K en media precisión | 9,60 | 7,53 | 0,001 y 1 | 0,003 y 1 |
| La foto del fondo a 8K (solo de referencia) | 8,35 | 8,37 | 0,09 y 2 (0,11 y 3) | 0,002 y 1 |
| La corteza del eucalipto a 4K | 8,74 | 7,53 | 0,22 y 4 (0,27 y 5) | 0,002 y 1 |
| El límite de textura en 8192 | 8,72 | 8,31 | 0,09 y 2 (0,11 y 3) | 0,002 y 1 |
| El límite de textura en 4096 | 8,14 | 8,10 | 0,48 y 8 (0,68 y 11) | 0,04 y 2 |

- **La foto de 16K ya va en media precisión:** Blender carga así las imágenes de coma flotante, y la franja también. Esa variante no cambia nada.
- **La memoria varía de una corrida a otra,** más en la pata: con lo mismo, de 7,5 a 9,2 GB. En el árbol, de 9,4 a 9,6. Así, solo una diferencia de más de 1 GB dice algo.
- **Todas las imágenes juntas son unos 2 GB** de los 9,5 que pide Blender en el árbol (la franja de 16K, 0,4 GB; la corteza de 8K, 0,5). Lo demás es la escena: el pasto, los árboles, las sombras y los búferes de Vulkan en 4K.
- **Lo que baja, cambia lo que se ve:** la foto del fondo a 8K (−1,1 GB en el árbol) y el límite en 8192, que hace lo mismo porque la franja mide 16 384 de ancho, ablandan el fondo. Gabriel eligió la de 16K («los 16K sí valen en el comedor de lejos»), y el plano de lejos, donde más se nota, no se midió. La corteza a 4K (−0,7 GB) se ve de cerca en el árbol, junto a la cuerda, y queda más blanda. El límite en 4096 (−1,3 GB) cambia el fondo de árboles y cielo. Los recortes, en `D:\nudos\previas\eevee-rapido\cielo-recortes.jpg`.
- **El tiempo no cambia:** de 1,15 a 1,17 s por cuadro en el árbol y de 1,43 a 1,48 en la pata, en todas.
