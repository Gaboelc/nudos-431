# Más rápido: el motor y el render

## Objetivo

Que atar y dibujar los 36 nudos tarde menos, sin que se vea distinto. Gabriel (1 dic): «no hay más formas de optimizar el motor o los renders para que corran más rápido?».

## Estado

Buscado y medido en parte por la gestora (1 dic). Lo de antes está en `tasks/t/librerias.md`: los seis ahorros del render (hechos), en qué se va el tiempo del motor, y la 15 y la 16 (aprobadas). Las nuevas van de la 24 a la 33. La 24, 25, 26 y 27, aprobadas («Sí, las cuatro», 1 dic): las programa la sesión de T8. La 28, medida: con Vulkan y cinco ajustes, de 22 a 32 % menos en el estudio. Gabriel no vio diferencia en ninguno de los 29 pares y aprobó programarla («Sí, prográmala», 1 dic), también en «En la práctica» («Sí, pasa», 1 dic): en `main` (864a8c5), con la 30 («Sí, antes del 4K»). La foto del cielo, medida: lo que baja la memoria ablanda el fondo, y no se hace. De la 29 a la 33, aprobadas («Sí, las cinco», 1 dic): después de los pilotos en 4K y antes de los otros 33; la 29, solo en la previa. Escritas: la 29 y la 32, T21e (`claude/previas-29-30-32-sobre-main`); la 31 y la 33, T8 (`claude/cola-31-33-main`). Los núcleos rápidos no ganan nada con la máquina sola («No, déjalo»).

## Para la próxima sesión

- Los guiones y los registros: `D:\nudos\velocidad\` (`motor_ideas2.py`, `paso_entero.py`, `cruces_rapidos.py` y `mallas_tiempo.py`). Son parches en memoria: no tocan el repositorio ni escriben en `D:\nudos\cuadros`. Se corren con `PYTHONPATH` a la raíz del repositorio.
- El reloj solo sirve con el proceso fijado a un núcleo rápido (los guiones lo hacen) y con las variantes intercaladas: sin eso, la misma cuenta dio 14,0 y 9,0 s.

## Qué falta

1. Después del 4K: el motor en dos grupos (T8), la 29 y la 32, y la 31 y la 33. (La 20 y la 21: Gabriel no vio diferencia a ciegas y no se aplican.)
2. Después del 4K, con la tarjeta sola: medir sin trazado, el enfoque sin temblor y, ya sin temblor, 24 muestras, encima de la 28 y la 34, con pares a ciegas y el parpadeo, para los otros 33 («Sí, después del 4K», 3 dic; «Sí, que la prepare», 3 dic). Medida el 3 dic: «Los tres ajustes, medidos». Gabriel: «Sí, los tres» (3 dic). Programados en `claude/tres-ajustes-33` («Los tres ajustes, programados»): falta integrarlos. En «En la práctica», Gabriel: «Sí, medirlos» (3 dic). Medida el 4 dic con el grupo 2 («En la práctica» con los tres ajustes, medida»): con los tres juntos ahorra del 27 al 35 % y no sube el parpadeo. Gabriel, después de los 14 pares a ciegas: «Todos menos el del trazado» (4 dic). Programado en `claude/tres-practica` («En la práctica» con dos ajustes, programada») y en `main` (6418fe5, 4 dic). El guion corrió en un Blender de verdad, sin dibujar, el 9 dic, y pone lo que tiene que poner («El guion de «En la práctica», en un Blender de verdad»). Falta mirar el primer cuadro de verdad, cuando el primero de los 33 tenga su escena de «En la práctica».
3. La memoria con dos Blender en 4K pasa de 2 × `MEMORIA_GRANDE` en el amarre («Los tres ajustes, medidos»). Gabriel: «Sí, a 5500» (3 dic): `MEMORIA_GRANDE` pasa de 5200 a 5500, en `claude/tres-ajustes-33`.

## Qué espera a Gabriel

Nada de código. Cuándo borrar lo de la medida de «En la práctica» (12 GB en `D:\nudos\velocidad\tres-practica\sal\`, y lo demás de esa carpeta) lo decide Gabriel. Lo demás está decidido en «Estado».

## Archivos y órdenes

`nudos/fisica/integrador.py` (24 y 27), `nudos/cruces.py` (25), `nudos/fisica/contacto.py` (26), `nudos/fisica/conjunto.py` (24 en el toldo), `render/blender/aspecto.py` (28), `nudos/blender.py` (29 y 30), `nudos/tarjetas.py` (31), `nudos/video.py` (32), la cola de T19 (33), y `nudos/armado.py` con `render/blender/video_ajustes.py` (los tres ajustes) y `render/blender/utileria_ajustes.py` (los dos de «En la práctica»).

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

## Lo medido en el 4K de verdad (3 dic)

- **El as de guía, en 4K:** de 17:02 a 21:17 después del reinicio de Windows Update (4 h 15), más 1 h 36 antes del corte (8:21 a 9:57). El horizontal terminó a las 20:49 y el reel tardó 28 min.
- **El amarre cuadrado, en 4K:** cada tramo de 10 s (600 cuadros) tarda de 18 a 26 min, unos 2,0 s por cuadro; son unos 25 tramos.
- **34. La tarjeta espera al procesador un tercio del tiempo.** Con `nvidia-smi` cada medio segundo, mientras dibuja el amarre: unos 2 s al 97 % y después de 1 a 1,5 s en 0 %, cuadro tras cuadro (10 de 30 muestras en 0 % y 4 a medias). En ese hueco Blender pone la malla, evalúa la escena y escribe el TIFF de 25 MB. Usa de 4,7 a 5,7 GB de 12. Hoy el estudio y la mesa del 4K van con un solo Blender (`armado.cuantos_blender`: un cuadro mayor que `CUADRO_CHICO` da 1); con dos, uno dibuja mientras el otro prepara, y los cuadros salen iguales. Podría bajar de un 25 a un 35 % el estudio, que es el 70 % del video. Sin medir: hace falta la máquina sola, unos 20 min de tarjeta. `NUDOS_BLENDERS=2` no sirve tal cual: también pondría dos en «En la práctica», que con las escenas usa casi toda la tarjeta.

## La 34, medida (3 dic, 2:42 a 2:59)

Rama `claude/dos-blender-estudio`. `armado.cuantos_blender` da dos Blender en el estudio y la mesa también en 4K y en el reel, si caben 2 × `MEMORIA_GRANDE` (5200 MB) en la tarjeta; «En la práctica» sigue con uno. No toca `CODIGO_RENDER` ni las rutas de los cuadros. Medido con 60 cuadros seguidos del amarre cuadrado, con la máquina sola (`D:\nudos\velocidad\dos-blender\`: `medir.py`, `resumen.json` y `pixeles.json`):

| Toma | Uno | Dos | Ahorra | Tarjeta: pico con uno y con dos | En 0 % con uno y con dos |
|---|---|---|---|---|---|
| Estudio, 4K | 2,16 s | 1,72 s | 20 % | 6 675 y 10 474 MB | 20 % y 6 % |
| Mesa, 4K | 1,23 s | 0,92 s | 25 % | 6 995 y 11 339 MB | 13 % y 3 % |
| Estudio del reel | 1,16 s | 0,88 s | 24 % | 4 331 y 7 544 MB | 35 % y 24 % |

- **Los cuadros salen como con uno.** Nunca son iguales bit a bit: el TIFF lleva la hora en que se escribió (etiqueta 306). En los píxeles, dos corridas con uno se apartan lo mismo que una con uno y otra con dos: el 99,6 % de los píxeles iguales en el estudio (como mucho 5 niveles, en uno de cada millón) y el 99,2 % en la mesa (como mucho 2). Es la tarjeta de una corrida a otra. Las rutas no cambian, así que los tramos que ya están se usan.
- **La memoria:** la tarjeta en reposo usa unos 943 de 12 282 MB. Solo, un Blender llega a 6 045 en la mesa; con dos, cada uno usa menos: 10 397 entre los dos en la mesa y 9 531 en el estudio. La RAM libre no bajó de 13,3 GB.
- **El control:** el estudio y la mesa con uno, otra vez: 2,14 y 1,24 s por cuadro.

## Con dos Blender, en el 4K de verdad (3 dic, 3:50)

Con `nvidia-smi` cada medio segundo, 30 s, mientras la cola dibujaba el as de guía en 4K: la tarjeta al 85 % en promedio, ninguna muestra en 0 % (14 de 60 a medias), 180 W en promedio y 197 de pico, con el tope en 200 W (`power.max_limit`: no se puede subir), y hasta 9,3 GB de 12. El procesador, al 20 %. **Ahora la tarjeta es el límite:** lo que queda es que cada cuadro le cueste menos. De lo medido en la 28, dos ajustes que Gabriel no distinguió a ciegas y que no entraron porque cambian los números más que el umbral: sin trazado (de 21 a 24 % menos en el estudio y 31 % en la mesa) y el enfoque sin temblor (10 %; con temblor, EEVEE dibuja más de 32 muestras). Tocan `render/blender/aspecto.py`, así que mueven las claves de todos los cuadros: solo para los otros 33, medidos encima de la 28 y la 34, después del 4K.

- **Sin cambiar lo que se ve queda poco:** el 15 % de huecos de la tarjeta no lo llena un tercer Blender (con dos ya llega a 11,3 de 12 GB en la mesa); la 32 ahorra unos 4 min por nudo antes de abrir Blender, y la 31 le quita trabajo a Edge mientras Blender dibuja. La rugosidad 0,5 baja 19 % la mesa al sol con la imagen casi igual (media 0,06), pero es un 2 % del video y también toca `aspecto.py`.
- **Cambiando lo que se ve, para los otros 33:** sin trazado, el enfoque sin temblor y, ya sin temblor, 24 muestras (sin medir: con temblor daban lo mismo que 32 por el redondeo). Calculado, sin medirlos juntos: de un 25 a un 40 % menos en el estudio y la mesa, y los otros 33 de unas 160 h de tarjeta a unas 110 o 120. Se miden en la tarjeta sola (unos 40 min), con pares a ciegas y el parpadeo, antes de decidir.
- **Lo que lo bajaría a la mitad ya está descartado:** 30 cuadros por segundo o dibujar más chico y agrandar (Gabriel, 25 nov). Más tarjeta cuesta plata; alquilarla no sirve porque Megascans no sale de la máquina.

## La medida de los tres ajustes, lista para correr (3 dic)

Sin correr (Gabriel: «Sí, que la prepare», 3 dic). Los guiones, en `D:\nudos\velocidad\tres-ajustes\guiones\`, con el código de `main` congelado en `arbol\` (5541bb3, el mismo código que 0add508: la 28 con Vulkan y la 34). No toca el repositorio ni escribe en `D:\nudos\cuadros`: lee el atado y las voces, escribe en esa carpeta y, al final, los recortes en `D:\nudos\previas\tres-ajustes`.

**En orden,** desde `guiones\` y con `. ./entorno.sh`:
1. `preparar.py`: los datos de las seis tomas, sin la tarjeta, unos 15 min de un núcleo (montar los tres nudos, 2,5 min cada uno; en el amarre y la eslinga abre unos segundos un Edge sin ventana). Lee el atado con la huella de hoy (dd2f087ef728eee3): conviene correrlo antes de que cambie el motor en `main`.
2. `probar.py`: las pruebas, con un Blender de mentira, unos 3 min. `probar.py muta`: los errores a propósito.
3. `correr.py prueba`: unos 2 min de tarjeta. Dos cuadros por Blender del amarre y de su mesa, con la base y los cuatro ajustes, en `sal-prueba`; `ver_prueba.py` arma la hoja para mirarlos con las máscaras encima.
4. `correr.py plan` y `correr.py todo --tope 45`: la medida, unos 31 min de tarjeta, calculados.
5. Con la tarjeta ya libre, `medir.py` y `ciegas.py`: unos 20 min de un proceso, calculados.

**Qué mide:**
- **Seis tomas** en 4K, 60 por segundo, 32 cuadros seguidos de cada una: el paso 4 del as de guía, el 5 del amarre y el 3 de la eslinga (el estudio), y la órbita de la apertura de los tres (la mesa al sol). Con dos Blender a la vez, como el 4K: cada uno con dos tandas de 8 (`armado._repartir`), y antes de cada corrida se esperan el uno al otro (`dentro.py`), así los dos dibujan siempre lo mismo.
- **Cuatro corridas contra la base** (lo de `main`), de a una: sin trazado; el enfoque sin temblor; sin temblor y 24 muestras; y los tres juntos. La base, al principio, en medio y al final. Cada corrida anota lo que había en la escena y lo que quedó: si la base no es la de `main` (trazado, temblor y 32 muestras) o el ajuste no quedó puesto, `medir.py` lo dice.
- **De cada una:** los segundos por cuadro con los dos Blender, 1 / (1/s₀ + 1/s₁), sin los tres primeros cuadros de cada uno, contra la base de ese momento; la memoria y el uso de la tarjeta (nvidia-smi cada medio segundo); lo que se aparta de la base contra lo que se apartan las bases entre sí, en todo el cuadro y en la cuerda con su sombra; y el parpadeo, a 1080, como en la 28.
- **A ciegas** (`ciegas.py`): cada ajuste que cambia la imagen más que el ruido, en cada toma (hasta 24 pares), y dos de control, base contra base (uno del estudio y uno de la mesa). El recorte de 960 × 720 a tamaño real donde más se aparta, con el color del video. Los nombres no dicen nada; la clave queda en `D:\nudos\velocidad\tres-ajustes\clave-ciegas.json` y no se abre hasta que Gabriel conteste.

**Qué se puede cortar:** la mesa (`--sin mesa`, 11 min) o una toma (`--sin eslinga`). El archivo `PARA` en esa carpeta la corta en menos de un segundo; al volver a correr sigue donde iba, con otra base antes. Mira la máquina como la 28 (`nucleos/mira.py`) y, si los Blender se caen dos veces en la misma corrida, la salta y lo dice.

**El disco:** unos 45 GB en esa carpeta (los cuadros de 4K, unos 35, y las mallas, unos 8). Borrarlos después lo decide Gabriel.

**«En la práctica» no se mide:** también llama a `aspecto.motor`, así que el cambio le llegaría si no se separa.

**Probado sin la tarjeta:** el Blender de mentira (`falso.py`) corre `dentro.py` de verdad, con `bpy`, `seguidos` y `video` de mentira. Las 25 pruebas de `probar.py` pasan, y los 50 errores a propósito (`probar.py muta`) se notan todos (`muta-1a19.log` y `muta.log`).

## Los tres ajustes, medidos (3 dic, 18:52 a 19:38)

Con la máquina sola (T8 soltó la ventana a las 18:50): `preparar.py`, 10 min (18:52 a 19:02); `correr.py prueba`, 2 min, dos veces; `correr.py todo`, 30,7 min (19:07 a 19:38), sin cortes ni caídas; `medir.py` y `ciegas.py`, 27 min de un proceso (19:44 a 20:11), al lado de las pruebas de módulos de T8. Los cuatro Blender dibujaron con Vulkan en la RTX 4070, y en las 42 corridas la base era la de `main` y quedó lo pedido. Las tablas enteras: `D:\nudos\velocidad\tres-ajustes\tabla.md` y `medidas.json`.

**Lo que ahorra, con dos Blender,** solo en las tomas limpias: el estudio del amarre y el de la eslinga, y la mesa de la eslinga (las bases se apartan 6,5, 5,2 y 1,5 %):

| Ajuste | Estudio (amarre y eslinga) | Mesa (eslinga) |
|---|---|---|
| Sin trazado | 19,8 % (27,8 y 11,8) | 18,7 % |
| El enfoque sin temblor | 11,2 % (10,3 y 12,1) | 10,2 % |
| Sin temblor y 24 muestras | 31,7 % (31,2 y 32,2) | 36,3 % |
| Los tres juntos | 35,6 % (35,8 y 35,4) | 39,2 % |

- **Tres tomas ruidosas, sin tiempos:** el estudio del as de guía (las bases se apartan 26 %), la mesa del as de guía (11,6 %) y la mesa del amarre (35 %). En el as de guía, la barrera hace arrancar juntos a los dos Blender en cada corrida: cuando dibujan a la par, la tarjeta está al 80-85 % (como en el 4K de verdad, 85 %); en dos bases se desfasaron, la tarjeta llegó al 96 % y fueron un 20 % más rápidas. En la mesa del amarre, la memoria (abajo). La imagen y el parpadeo de esas tomas sí valen.
- **Sin temblor, 24 muestras sí ahorra:** confirma que con temblor EEVEE dibujaba más de 32.
- **Con los tres juntos, la tarjeta baja al 66-74 %:** ya espera al procesador (poner la malla, escribir el TIFF), y por eso sumar sin trazado a «sin temblor y 24» agrega solo un 4 %.
- **La imagen:** todos cambian más que el ruido (entre dos bases: media 0,001 y percentil 99,9 de 1). En la cuerda con su sombra, la media y el percentil 99,9: sin trazado, de 0,3 a 2,0 y de 18 a 35 (en el estudio, como en la 28: 0,3 a 0,7 y 18 a 20); sin temblor, de 0,5 a 1,8 y de 6 a 50; sin temblor y 24, de 0,6 a 1,9 y de 8 a 52; los tres, de 1,0 a 3,2 y de 20 a 48. La mesa cambia más que el estudio: con los tres, los píxeles a más de 2 niveles son del 2 al 10 % en el estudio y del 9 al 23 % en la mesa.
- **El parpadeo:** sin trazado casi no lo mueve (en la cuerda, hasta un 5 % más). Sin temblor lo baja, sobre todo en la cuerda de la mesa: de 0,49 a 0,35 en el as de guía y de 0,33 a 0,23 en el amarre. Con 24 muestras sube un poco contra sin temblor; en la cuerda de la mesa de la eslinga queda por encima de la base (0,360 contra 0,338).
- **A ciegas:** 26 pares en `D:\nudos\previas\tres-ajustes`: los cuatro ajustes en las seis tomas y dos de control, base contra base (uno del estudio y uno de la mesa). La clave, en `D:\nudos\velocidad\tres-ajustes\clave-ciegas.json`.
- **Lo que vio Gabriel (3 dic; `respuestas-gabriel.json`):** nunca eligió la base. De los 24 pares con un ajuste, eligió el ajuste en 13 y en 11 no vio diferencia: sin trazado, 2 el ajuste y 4 iguales (en la mesa, los 3 iguales); sin temblor, 3 y 3 (en el estudio, los 3 iguales; en la mesa, los 3 el ajuste); sin temblor y 24, 5 y 1 (los 3 de la mesa, el ajuste); los tres, 3 y 3. En los controles, que eran iguales, dijo una vez «No hay diferencia» y otra «la B».
- **El sol de la mesa está donde dice el código** (atrás a la izquierda): sobre la base dibujada, la sombra bajo la máscara con el sol del código es de 37 a 44 niveles más oscura que el resto de la mesa, y con el sol al revés, de −17 a 8 (`sol_mesa.py`, `sol-hipotesis.jpg`). En el amarre y la eslinga la máscara proyecta la sombra de la cuerda sobre la mesa, pero los palos y la tabla la reciben antes: ahí la «sombra» incluye algo de mesa iluminada.
- **El disco:** 33 GB en `sal\` y 9,4 en `datos\`. Borrarlos lo decide Gabriel.

**La memoria con dos Blender, para la cola de los 33 (la 34).** Con `nvidia-smi` cada medio segundo; la tarjeta, 12 282 MB, y en reposo, antes de abrir, 802. Lo más que hubo en la primera base de cada toma (antes de cambiar ningún ajuste) y en toda la toma:

| Toma | Primera base | Sobre el reposo | Lo más en la toma | Sobre el reposo |
|---|---|---|---|---|
| Estudio, as de guía | 10 737 MB | 9 935 | 10 737 | 9 935 |
| Estudio, amarre | 11 604 | **10 802** | 11 604 | **10 802** |
| Estudio, eslinga | 10 734 | 9 932 | 11 504 | **10 702** |
| Mesa, as de guía | 9 675 | 8 873 | 11 756 | **10 954** |
| Mesa, amarre | 11 466 | **10 664** | 11 474 | **10 672** |
| Mesa, eslinga | 10 386 | 9 584 | 11 439 | **10 637** |

- `armado.MEMORIA_GRANDE` (5200) supone que dos Blender en 4K usan como mucho 2 × 5200 = 10 400 MB sobre el reposo, lo medido en la 34 (10 397 en la mesa del amarre). Aquí, en la primera base, el estudio y la mesa del amarre ya pasan de eso (10 802 y 10 664), y con los ajustes cambiados casi todas las tomas llegan a 10 600 o 10 950. Lo que crece después de la primera base puede ser de esta medida: Blender guarda en la tarjeta lo de cada ajuste que ya dibujó.
- **En la mesa del amarre hubo cuadros de 4 a 13 s** (lo normal, 1,7 a 2,5 por Blender), en cuatro de las siete corridas, con la tarjeta en 11 466 a 11 474 MB: parece la tarjeta sin memoria, pasando datos a la RAM. En la 34, la misma toma no tuvo ninguno (pico 11 339).
- Hoy, con la tarjeta en reposo quedan unos 11 480 MB libres, más que 2 × 5200, así que la cola va con dos Blender aunque la escena pida más.

## Los tres ajustes, programados (3 dic, en `claude/tres-ajustes-33`)

Gabriel: «Sí, los tres» (3 dic). Sobre `main` (88a5a3a), con T8 y el grupo 1 del motor.
- **Qué cambia:** el 4K y el reel de los 33 se dibujan sin trazado de rayos, con el enfoque sin temblor y con 24 muestras (`armado.TRES_AJUSTES`), en el estudio y en la mesa al sol. Las 24 muestras van en los ajustes del lote, que `aspecto.motor` ya lee. Los otros dos los pone un guion nuevo, `render/blender/video_ajustes.py`: es `video.py` con esos dos encima de `aspecto.motor`. `armado.blender` abre ese guion cuando el lote los trae (`armado.guion`).
- **Dónde no cambia:** en los tres pilotos (`armado.PILOTOS_HECHOS`: el as de guía, la eslinga y el amarre cuadrado), en las previas, en «En la práctica» y en los videos de los pasos solos (`video.dibujar`).
- **Las claves de los cuadros:** `CODIGO_RENDER` y `CODIGO_PRACTICA` no cambian, porque no se tocó ningún archivo de esas listas. La base de la huella de una escena (`armado._base`) lleva el lote entero. En el 4K y el reel de los 33 cambia por los ajustes, y además lleva el código de `video_ajustes.py`: si ese archivo cambia, cambian solo esos cuadros. En los pilotos, las previas y «En la práctica», la base es la de antes, bit a bit. Los 33 todavía no tienen cuadros de 4K ni del reel (`D:\nudos\cuadros` solo tiene los tres pilotos), así que no se pierde nada.
- **Los pilotos y su sello:** sus cuadros conservan los nombres. Así, sus tramos, la imagen de su sello (`sello()` en `armado.armar`) y lo que entra («entrada») quedan iguales: al volver a armarlos, «ya está armado con lo mismo que entra», sin abrir Blender. Eso dura, como antes, hasta que cambie un archivo de `CODIGO_RENDER`.
- **Por qué un guion aparte y no dos líneas en `aspecto.motor`:** `render/blender/aspecto.py` está en `CODIGO_RENDER` y en `CODIGO_PRACTICA`, así que cambiarlo cambia la huella de todos los cuadros de todos los nudos. Los pilotos perderían su sello, y se volverían a dibujar las previas y «En la práctica» de los nudos hechos. Cuando otro cambio toque `aspecto.py`, los dos ajustes pueden pasar ahí, y el guion se borra.
- **«En la práctica», sin los ajustes:** no se midió ni estuvo en los pares a ciegas, y `armado._muestras_practica` dice que con menos muestras el pasto parpadea más (en la previa, 2,0 de 255 con 32, contra un límite de 1,7). La 28 llegó a «En la práctica» con su propia aprobación («Sí, pasa», 1 dic). Gabriel: «Sí, medirlos» (3 dic): se miden antes de aplicarlos.
- **`MEMORIA_GRANDE`, de 5200 a 5500** (Gabriel: «Sí, a 5500», 3 dic), en la misma rama: dos piden 11 000 MB, más que lo más que hubo en la medida (10 954 sobre el reposo), y caben con la tarjeta en reposo (11 339 libres con 943 en uso). Los cuadros de 4 a 13 s de la mesa del amarre pueden seguir: para eso habría que dibujarla con un Blender, y sería otro cambio.
- **Nada corrió en la tarjeta.** Que Blender 5.2 pone esos dos ajustes así ya se vio en la medida: `dentro.py` los ponía y los leía en cada corrida. Lo que no corrió nunca en un Blender de verdad es el guion: que importe `video.py` y cambie su `asp.motor`. Las pruebas lo cargan con un `bpy` de mentira.
- **Las pruebas:** tres nuevas en `tests/test_armado.py`: el guion pone los dos ajustes, cada uno por su lado, y deja lo demás de la 28; los ajustes van en el 4K y el reel de los 33 y no en los pilotos ni en las previas, con la base de antes bit a bit donde no van; y Blender se abre con el guion que toca. La de la memoria, con los números nuevos. Los 17 errores a propósito sobre el código nuevo se notan (dos sobrevivían hasta que las pruebas pusieron cada ajuste solo). Pasan los cuatro módulos que lo tocan (`test_armado`, `test_video`, `test_color` y `test_suelo`) con `-k "not blender"`, en un proceso. La suite entera, la gestora.

## El guion de «En la práctica», en un Blender de verdad (9 dic, sin dibujar)

Gabriel aprobó la primera corrida real del guion («Sí, las dos», 9 dic). La idea era dibujar un cuadro de «En la práctica» de uno de los 33, pero ninguno puede todavía, y tampoco podrá después de integrar el atado. «En la práctica» solo existe para los nudos de `utileria.LUGAR_DE`, que son los tres pilotos, con las escenas `toldo`, `mesa-de-campamento` y `repisa-colgante`. Los 33 piden cada uno su escena, 33 distintas, y ninguna está en `practica.PRACTICAS` ni en `repisa.PRACTICAS`: `video.practica` da None. Las escenas del motor de los 33 van en una sesión nueva después de integrar el atado (Gabriel, «Sí, después», 9 dic). La gestora aprobó, en vez del cuadro, comprobar el guion en Blender sin dibujar.

- **Cómo:**
  - `comprobar_guion.py` corre dentro de Blender 5.2.0 LTS, con la orden que usa el video (`--gpu-backend vulkan --background --factory-startup`) y dentro del candado de la tarjeta (`videoscout con gpu`).
  - Carga el guion como lo carga el video, pero sin correr su `main`. Después corre `utileria.main` con el lote de cada caso, armado como en `armado._dibujar_practica` (motor, ajustes y guion).
  - Un espía en `asp.motor` anota con qué quedó la escena y qué motor la puso, y para antes de dibujar.
  - Sin motor de nudos, sin piezas, sin `D:\nudos\cuadros`, y con `main` en 13d9363.
- **Con `utileria_ajustes.py`:**
  - el guion importa `utileria.py`, `aspecto.py` y `video_ajustes.py`, todos de `render/blender`;
  - `utileria.main` llama a `asp.motor`, y ese es el de `video_ajustes`;
  - el amarre redondo, en 4K y en el reel, queda con EEVEE, 24 muestras, sin temblor y con el trazado (`SCREEN`), como pidió Gabriel;
  - el control: con el lote de un piloto, el mismo guion deja el temblor y 32 muestras, porque el lote no los pide.
- **Con `utileria.py`, el de los pilotos y las previas:** el motor es el de `aspecto`. En el 4K y el reel del as de guía, 32 muestras, con temblor y con el trazado; en las previas del as de guía y del amarre redondo, 64. Como antes.
- **El error a propósito:** con una copia del guion sin la línea que importa `video_ajustes` (borrada al terminar), el motor fue el de `aspecto` y el temblor quedó puesto. La comprobación lo marca.
- **El tiempo:** 2,4 s y 2,2 s de Blender, con la espera del candado (estaba libre). No hubo errores ni avisos en sus registros.
- **Lo que falta:** el primer cuadro de verdad, cuando el primero de los 33 tenga su escena; esa corrida mira un cuadro antes de seguir. Lo que no se comprobó aquí: que la escena entera se arme y se dibuje con esos ajustes (lo hace `utileria.main` después de `asp.motor`, con el mismo código de siempre).

Guiones y registros: `D:\nudos\velocidad\tres-practica\blender\` (`correr.py`, `comprobar_guion.py`, `correr.log`, `resultado.json` y los `blender-*.log`).

## «En la práctica» con dos ajustes, programada (4 dic, en `claude/tres-practica`)

Gabriel vio los 14 pares a ciegas. En los 12 de verdad eligió 3 veces el ajuste, 1 la base y 8 sin diferencia; en los dos de control, una vez «No veo diferencia» y otra «B». Su decisión: «Todos menos el del trazado» (4 dic). «El del trazado» es el trazado de rayos de EEVEE (`use_raytracing`), que se queda prendido. Sobre `main` 994f874, con el grupo 2 del motor.
- **Qué cambia:** «En la práctica» del 4K y el reel de los 33 se dibuja con el enfoque sin temblor y 24 muestras (`armado.AJUSTES_PRACTICA`). Medido, ahorra del 20,7 al 21,9 % («Sin temblor y 24 muestras» en la tabla de abajo). Las 24 muestras van en «muestras» del lote, que `aspecto.motor` ya lee. El enfoque sin temblor lo pone un guion nuevo, `render/blender/utileria_ajustes.py`: es `utileria.py` con el `aspecto.motor` de `video_ajustes.py`, el de los tres ajustes del estudio, que ya lee «sin_temblor». `armado._dibujar_practica` abre ese guion cuando `armado._ajustes_practica` da ajustes.
- **Dónde no cambia:** en los tres pilotos (`PILOTOS_HECHOS`) y en las previas (fuera de `FORMATOS_AJUSTES`), que siguen con `utileria.py` y 32 o 64 muestras.
- **Las claves de los cuadros:** `CODIGO_PRACTICA` no cambia. La base de «En la práctica» (`armado._base_practica`, que ahora recibe el nudo) lleva, solo en el 4K y el reel de los 33, los ajustes y el código de `utileria_ajustes.py` y `video_ajustes.py`: si cambian, se vuelven a dibujar solo esos cuadros. En los pilotos y las previas, la base es la de antes, bit a bit. Los 33 todavía no tienen cuadros de «En la práctica» en 4K ni en el reel, así que no se pierde nada.
- **Los pilotos, en seco** (4 dic, 03:58 a 04:01, sin Blender, Edge, motor ni tarjeta). El sello de un video (`armado.armar`) sale de los nombres de sus cuadros. Se armaron los montajes de los seis videos de los pilotos (el 4K y el reel), con sus piezas del grupo 2 y la voz del caché, como en la comprobación de las tarjetas. Luego se sacaron los nombres de todos sus cuadros (`armado.rutas`), los cuadros quietos y la base de «En la práctica», con `main` 994f874 y con la rama:
  - **Son iguales en los 49 111 cuadros**, 9816 de ellos de «En la práctica», y la rama no les da ajustes.
  - **El control:** en la rama, con los ajustes prendidos también en los pilotos, cambian justo los cuadros de «En la práctica», todos y solo esos, y los quietos no.

  Guion y registro: `D:\nudos\velocidad\tres-practica\seco\` (`rutas_pilotos.py`, `correr.sh`, `correr.log`).
- **Nada corrió en la tarjeta.** Que Blender 5.2 pone el enfoque sin temblor y 24 muestras en «En la práctica» se vio en la medida. Lo que no corrió nunca en un Blender de verdad es el guion: que importe `utileria.py` y `video_ajustes.py`, y que `utileria.main` llame al `motor` de este. Las pruebas lo cargan con un `bpy` de mentira. (Corrió el 9 dic, sin dibujar: «El guion de «En la práctica», en un Blender de verdad».)
- **Las pruebas:** tres nuevas en `tests/test_armado.py`:
  - el guion pone sin temblor y 24 muestras y deja el trazado, y sin ajustes deja lo de antes;
  - los ajustes van en el 4K y el reel de los 33 y no en los pilotos ni en las previas, con la base de antes bit a bit donde no van; si cambian los ajustes o el código de los dos guiones, cambia solo la base de los 33;
  - Blender se abre con el guion y el lote que tocan, en un piloto y en uno de los 33.

  Las de `tests/test_suelo.py` le dan el nudo a la base. Se notan los 14 errores a propósito sobre el código nuevo; uno, quitar los ajustes de la base, sobrevivía hasta que la prueba los cambió. Pasan `test_armado` y `test_suelo` con `-k "not blender"`. La suite entera, la gestora.

## «En la práctica» con los tres ajustes, medida (4 dic, 00:34 a 01:18)

Con la máquina sola y el grupo 2 del motor. El código de `claude/tres-practica` (8adb388: `main` 994f874, sin código nuevo hasta 9ec532c) está congelado en `arbol\`; el de antes, en `arbol-27dd1be\`. Los montajes del as de guía y el amarre cuadrado se rehicieron con `montar.py`, con las piezas del grupo 2 de `D:\nudos\cuadros`, que solo se leen: las huellas del atado y de «En la práctica» son las de ahí y no las del respaldo de antes. Las tres tomas caen en los mismos cuadros y con las mismas cámaras que con los montajes viejos.

Tiempos: `practica.py prueba`, 2 min; `todo`, 30,7 min (00:34 a 01:05), las 21 corridas bien a la primera, con Vulkan en la RTX 4070 y lo pedido puesto al dibujar; `medir.py`, 12,7 min de un proceso; `ciegas.py`, 32 s. Las tablas enteras: `D:\nudos\velocidad\tres-practica\tabla.md` y `medidas.json`.

**Lo que ahorra, con un Blender.** Las tres tomas están limpias (las bases se apartan 0,8, 1,0 y 1,7 %):

| Ajuste | Árbol | Pata | Lejos |
|---|---|---|---|
| Sin trazado | 8,9 % | 15,9 % | 10,2 % |
| El enfoque sin temblor | 24,3 % | 5,3 % | 7,2 % |
| Sin temblor y 24 muestras | 20,7 % | 21,9 % | 20,7 % |
| Los tres juntos | 26,6 % | 34,5 % | 26,6 % |

- **El tiempo por cuadro:** la base tarda 1,38 s en el árbol, 1,63 en la pata y 1,93 de lejos; con los tres juntos, 1,02, 1,07 y 1,42. La memoria va de 8,6 a 10,4 GB, con ajustes y sin ellos.
- **La imagen:** todos cambian más que el ruido (dos bases dan lo mismo: percentil 99,9 de 1). La media y el percentil 99,9:
  - sin trazado, de 0,4 a 1,4 y de 8 a 17;
  - sin temblor, de 1,0 a 3,1 y de 23 a 38;
  - sin temblor y 24, de 1,1 a 3,2 y de 23 a 38;
  - los tres, de 1,4 a 3,6 y de 26 a 36.

  La pata es la que más cambia.
- **El parpadeo del pasto** (a la mitad y a un cuarto; el límite, 1,7 a un cuarto): ningún ajuste lo sube contra la base.
  - Sin trazado casi no lo mueve.
  - Sin temblor lo baja: a un cuarto, en el árbol, de 0,42 a 0,32, y en la pata, de 0,99 a 0,76.
  - Con 24 muestras sube un poco contra sin temblor (0,34 y 0,85), y sigue debajo de la base.
  - **De lejos, la base ya pasa el límite:** 3,09 a un cuarto (con los tres, 3,02). Da lo mismo a la mitad (3,08), y en cambio en el árbol y la pata baja al achicar, como el grano del render. Es algo grande que cambia de un cuadro al otro, quizá la sombra del toldo que mueve el viento. No se miró, y no lo trae ningún ajuste.
- **A ciegas:** 14 pares en `D:\nudos\previas\tres-practica`: los cuatro ajustes en las tres tomas, y dos de control, base contra base (uno del comedor y uno de la cocina). La clave está en `D:\nudos\velocidad\tres-practica\clave-ciegas.json`, sin abrir.
- **El disco:** 12 GB en `sal\`, 95 MB en `sal-prueba\`, 724 MB en `datos\` (los montajes) y 57 MB de pares. Borrarlo lo decide Gabriel.
- **Tres arreglos de los guiones antes de medir:**
  - `dentro.py` no anotaba lo que había al dibujar: `utileria.main` empieza con `read_factory_settings`, que borra los manejadores que no son persistentes. Ahora el suyo lo es, y el Blender de mentira los borra igual.
  - `practica.py` no sabía si había un Blender abierto: `tasklist` contesta en la página de la consola, no en UTF-8.
  - En `ciegas.py` sobrevivían dos errores a propósito: el recorte cabía entero en el cuadro de prueba, y el lado de la base salía al azar. Ya tienen su prueba.

  Los 49 errores a propósito (48 y el del manejador) se notaron todos, cada uno al menos una vez; no se volvieron a correr todos después del último arreglo. Pasan las 12 pruebas.

## «En la práctica» con los tres ajustes, lista para correr (3 dic)

Cómo se preparó, el 3 dic. Se corrió el 4 dic con el grupo 2 («medida», arriba): el código y los montajes cambiaron como dice ahí. Sin correr (Gabriel: «Sí, medirlos», 3 dic). Los guiones, en `D:\nudos\velocidad\tres-practica\guiones\`, con el código de `claude/tres-ajustes-33` congelado en `arbol\` (27dd1be). Los montajes son los de la medida del estudio y la mesa (`D:\nudos\velocidad\tres-ajustes\datos`), que traen «En la práctica» entera: no se monta ni se ata nada, así que no depende de la huella del atado. No toca el repositorio ni escribe en `D:\nudos\cuadros`: lo que prepara «En la práctica» va a `tres-practica\cuadros` (`NUDOS_CUADROS`), y los recortes, a `D:\nudos\previas\tres-practica`.

**En orden,** desde `guiones\` y con `. ./entorno.sh`:
1. `practica.py preparar`: ya corrido. Elige 24 cuadros seguidos de cada toma, en `datos\` (segundos, sin la tarjeta).
2. `probar.py`: las pruebas, con un Blender de mentira, menos de 1 min. `probar.py muta`: los errores a propósito.
3. `practica.py prueba`: unos 2 min de tarjeta. Dos cuadros de la pata con la base y con los tres juntos, en `sal-prueba`. Dice si Blender abrió con Vulkan y si los ajustes quedaron puestos al dibujar.
4. `practica.py todo --tope 40`: la medida, unos 23 min de tarjeta, calculados (de 20 a 30). Si hay un Blender abierto, no arranca.
5. Con la tarjeta ya libre, `medir.py` y `ciegas.py`: unos 13 min de un proceso, medidos con cuadros de mentira de 4K.

**Qué mide:**
- **Tres tomas** de «En la práctica» en 4K, a 60 por segundo, con 24 cuadros seguidos de cada una: el árbol (la de «atar» del as de guía, en el comedor, la misma de la 28), la pata (la de la cocina del amarre, también de la 28) y la de lejos del as de guía, que muestra más pasto y más fondo. Va con un Blender, como siempre va «En la práctica», y con `armado._dibujar_practica` de la rama: el mismo camino que el video. Solo cambia el guion de Blender, que es `dentro.py` en lugar de `render/blender/utileria.py`, y pone los ajustes encima de `aspecto.motor`.
- **Las mismas corridas que en el estudio,** de a una: sin trazado; el enfoque sin temblor; sin temblor y 24 muestras; y los tres juntos. La base va al principio, en medio y al final. Cada corrida anota lo que había, lo que quedó y lo que había al dibujar el primer cuadro, además de la tarjeta (Vulkan). Si la base no es la de la rama (trazado, temblor y 32 muestras) o el ajuste no quedó puesto, la corrida no vale y se repite una vez. Si falla dos veces, se corta todo.
- **De cada una:**
  - **El tiempo:** los segundos por cuadro (la mediana entre un cuadro escrito y el siguiente), lo que tarda hasta el primero (preparar el lugar y abrir Blender) y la memoria de la tarjeta (`nvidia-smi` cada 0,2 s).
  - **La imagen:** lo que se aparta de la base en el primer cuadro, el del medio y el último, contra lo que se apartan dos bases.
  - **El parpadeo del pasto:** el método de `D:\nudos\librerias\suelo\medida.py`, que quita el movimiento de la cámara sobre la tierra. Se mide con los cuadros a la mitad y a un cuarto; a un cuarto es la escala de la previa, donde se fijó el límite de 1,7.
  - **Las tomas ruidosas:** si las bases de una toma se apartan más de un 8 %, sus tiempos no se dan.
- **A ciegas** (`ciegas.py`): cada ajuste que cambia la imagen más que el ruido, en cada toma (hasta 12 pares), y dos de control, base contra base (uno del comedor y uno de la cocina). El recorte es de 960 × 720 a tamaño real, del último cuadro y donde más se aparta, con el color del video. Los nombres no dicen nada; la clave queda en `D:\nudos\velocidad\tres-practica\clave-ciegas.json`.

**Qué se puede cortar:** el archivo `PARA` en esa carpeta termina la corrida en curso y no empieza otra. Al volver a correr, sigue donde iba. Con `--tope`, no empieza una corrida pasados esos minutos.

**La máquina:** usa la tarjeta (de 9 a 10 GB) y también el procesador. Cada corrida prepara el lugar otra vez (unos 35 s, con dos procesos que arman las mallas por tandas), y en la 28 «En la práctica» llegó a comprometer 16,5 GB de memoria. Conviene que corra sola.

**El disco:** unos 12,5 GB en esa carpeta (21 corridas de 24 cuadros de 4K, de 25 MB cada uno), más unos 60 MB de recortes. Lo de `cuadros\` se borra al terminar cada corrida. Borrar los cuadros después lo decide Gabriel.

**Probado sin la tarjeta:**
- El Blender de mentira (`falso.py`) corre `dentro.py` de verdad, con `bpy`, `gpu` y `utileria` de mentira.
- En la prueba de una corrida, el que abre ese Blender es el de verdad (`armado._Blender`), con el guion que `practica.py` puso en `utileria.RENDER_UTILERIA`.
- El parpadeo y los pares se prueban con una tierra de mentira que se mueve con la cámara.
- Las 11 pruebas de `probar.py` pasan. De los 48 errores a propósito, los primeros 33 corrieron y se notan 32. El que sobrevivía (una corrida sin registro que tomaba el de la corrida anterior) ya tiene su prueba, sin correr todavía. Los otros 15 esperan la ventana.

## Lo que no se recomienda

- **30 cuadros por segundo o dibujar más chico y agrandar:** Gabriel decidió «en 4K a 60 fps, sin reescalar» (25 nov).
- **Menos muestras en todo:** con 16 se ve ruido y las escenas pasan el límite del parpadeo. En el estudio, 24 se puede probar a ciegas dentro de la 28.
- **Bajarle el voltaje a la tarjeta para que rinda más dentro de sus 200 W:** unos pocos por ciento, con un programa aparte (una descarga) y el riesgo de que Blender se caiga a media cola.
- **Alquilar una tarjeta en internet:** cuesta plata y hay que subir los modelos y las texturas afuera (Megascans no se reparte).
- **Numba, PyPardiso al atar o el motor en la tarjeta:** D11 sigue vigente; la comparación del viento dice si vale la pena mirarlo.

## La medida de la 28, lista para correr (1 dic)

Sin correr: los guiones y los datos, en `D:\nudos\velocidad\eevee\`, con el código de `main` congelado en `arbol\` (17146b6: `nudos`, `render`, `specs`, `config`, `sitio` y `libro`). No toca el repositorio ni escribe en `D:\nudos\cuadros`: lee el atado y las voces, y escribe en esa carpeta y, al final, los recortes en `D:\nudos\previas\ajustes-eevee`.

**En orden,** desde `guiones\` y con `. ./entorno.sh`:
1. `preparar.py`: los datos de las cuatro tomas. Ya están (1 dic, 17:40); se vuelve a correr solo si cambia el código congelado. En el amarre y la eslinga abre unos segundos un Edge sin ventana, que dibuja por software (`prueba_atar.mallas_anfitrion`).
2. `probar.py`: las pruebas, con un Blender de mentira, 1 min. `probar.py muta`: los errores a propósito, 16 min.
3. `correr.py prueba`: unos 2 min de tarjeta. Pone y quita los 18 ajustes en Blender, dibuja dos cuadros de seis de ellos y dos con Vulkan, en `sal-prueba`.
4. `correr.py plan`: qué falta y cuánto tarda. `correr.py todo --tope 60`: la medida.
5. Con la tarjeta ya libre, `medir.py todo` y `ciegas.py`: unos 10 min de un proceso.

**Qué mide:**
- **Cuatro tomas** en 4K, 60 por segundo y 32 muestras, ocho cuadros seguidos de cada una, de los que no cuentan los tres primeros: el paso 4 del as de guía, el 5 del amarre, el 3 de la eslinga y la órbita de la apertura del as de guía (la mesa al sol). `dentro.py` corre `render/blender/video.py` tal cual y, en el lugar de dibujar el lote una vez, lo dibuja con `seguidos.dibujar` una vez por ajuste.
- **18 ajustes,** de a uno (17 en el estudio y 14 en la mesa, que no tiene las luces del estudio ni barniz): el trazado a la mitad y apagado; rugosidad 0,5; el denoise sin la parte bilateral, sin la temporal y apagado; la GI apagada y a un cuarto; un rayo de sombra; seis pasos; el temblor de la ventana, el contraluz, el relleno y el sol; el barniz en 0; el enfoque sin temblor; 24 muestras, y 16 de referencia. La base, al principio, en medio y al final. Un ajuste que ya estaba así, o que Blender no deja cambiar, se anota como fallo: no da «no ahorra» de mentira.
- **Vulkan:** la base en las cuatro tomas, con `--gpu-backend vulkan`. Son Blender distintos, así que es lo menos fino. Si Blender no pudo y volvió a OpenGL, no se anota.
- **La combinación** se escoge sola, sin la tarjeta (1,5 min): de cada grupo, el que más ahorra de los que ahorran más que el ruido (y al menos 1 %) y casi no cambian en ninguna toma, o sea, en todo el cuadro y en la cuerda con su sombra, media de 0,5 niveles o menos y percentil 99,9 de 8 o menos. El grano del video tiene 1,9 de desviación y 6,3 en ese percentil. Los dos números son míos. Va con OpenGL y, si Vulkan ahorra 5 % o más, también con Vulkan.
- **De cada uno:** segundos por cuadro, contra la base de ese momento (en línea recta entre las del mismo Blender); la memoria, con nvidia-smi cada medio segundo (incluye lo de antes: Blender no la suelta entre un ajuste y otro); lo que se aparta de la base contra lo que se apartan las bases entre sí, en todo y en la cuerda con su sombra (la máscara sale de la cuerda proyectada y de las luces); y el parpadeo, a 1080: en la mesa quitando el movimiento de la cámara (`parpadeo/medida.py`), y en la cuerda sin quitar nada, así que ahí solo sirve contra la base.
- **A ciegas** (`ciegas.py`): de lo que ahorra 5 % o más en el estudio y cambia por encima del ruido, el recorte de 960 × 720 a tamaño real donde más se aparta, con el color del video, y dos pares de control (la base contra la base). Los nombres no dicen nada (`prueba-01-a.png`…) y la clave queda en `D:\nudos\velocidad\eevee\clave-ciegas.json`, que no se abre hasta que Gabriel conteste.

**Cuánto tarda, calculado:** 38 min de tarjeta. As de guía, amarre y eslinga, 7,1 cada uno; la mesa, 4,8; Vulkan, 4,6; la combinación, 6,0 y 1,5 para escogerla. Con tope de 60 min no empieza otra corrida.

**Qué se puede cortar,** en este orden: la eslinga (`--sin eslinga`, 10 min con lo suyo de Vulkan y la combinación), la mesa (`--sin mesa`, 7), Vulkan y la combinación. Con el as de guía solo ya hay una respuesta; con el amarre se sabe si vale en otro nudo.

**Cortar y seguir:** crear el archivo `PARA` en esa carpeta la corta en menos de un segundo. Cada ajuste queda anotado apenas termina; al volver a correr sigue en el que falta, con otra base antes. Un Blender a la vez, y mira si hay un programa de Gabriel u otra corrida antes y durante (`nucleos/mira.py`): si aparece, lo cierra, espera a que la máquina lleve un minuto libre y repite solo el ajuste que quedó a medias. Si Blender se cae dos veces en el mismo, lo salta y lo dice.

**Probado, sin la tarjeta:** con un Blender de mentira, pasan 20 pruebas. Se notan 38 de los 39 errores a propósito; el que queda (quitar el aviso de «se pasó la hora») da lo mismo, porque la vuelta siguiente lo ataja. Tres errores se escapaban en la primera vuelta y por ellos se reforzaron tres pruebas: que `PARA` corte en medio de un ajuste y no al terminarlo, que con `PARA` puesto no empiece, y que si Gabriel abre un programa dos veces en el mismo ajuste no se lo salte como si fallara. Las máscaras se miraron encima de un cuadro de verdad de la eslinga. Los nombres de los ajustes están en los paneles de Blender 5.2. Los datos de las cuatro tomas están (el amarre, 1432 nodos y 69 MB por malla). **En Blender** (`correr.py prueba`, 1 dic, 18:08 a 18:09, 1 min de tarjeta): pone y quita los 17 ajustes del estudio y los 14 de la mesa sin fallos, dibuja con OpenGL la base y seis ajustes, y la base con Vulkan (Blender dice VULKAN, en la RTX 4070). Los cuadros se ven bien (`prueba-cuadros.jpg`) y la máscara cae en la cuerda y su sombra (`prueba-mascara.jpg`). Dos cuadros por corrida no son una medida, pero ya se ve que el barniz en 0 cambia la mesa entera (media 0,52, percentil 99,9 de 13), que el trazado a la mitad casi no cambia nada (0,007 y 1), y que con Vulkan un cuadro tardó 1,82 s contra 2,06.

## La 28, medida (1 dic, 18:30 a 19:08)

Con el código de `main` (17146b6), en la tarjeta sola, con 37,8 min de reloj. Las tablas enteras están en `D:\nudos\velocidad\eevee\tabla.md` (y `medidas.json`), y el registro, en `todo.log`. En el procesador corría la orden del sello de T8, un proceso de un núcleo. Como cada ajuste va contra la base del mismo Blender, repetida, alcanza: las bases se apartan entre 0,4 y 1,9 % en tiempo. A las 18:31 librerías corrió un VMAF de 25 núcleos: la medida se cortó, esperó 1,7 min y siguió sola. «Sin trazado» del as de guía, que terminó justo cuando empezaba el VMAF, se volvió a medir en otro Blender.

**Segundos por cuadro de la base** (4K, 32 muestras): as de guía 2,02; amarre 2,79; eslinga 2,26; la mesa al sol 1,50.

**Lo que ahorra cada ajuste,** de a uno, y lo que cambia la imagen. Primero, el as de guía, el amarre y la eslinga; después, la mesa. La diferencia es contra la base, en niveles de 255, en la cuerda con su sombra: la media y el percentil 99,9. Entre dos corridas de la base, 0,001 y 1.

| Ajuste | Ahorra en el estudio | En la mesa | Cuerda y sombra |
|---|---|---|---|
| Vulkan en vez de OpenGL | 10 %, 13 %, 7 % | 19 % | 0,05 a 0,13 y 4 a 5 (la mesa, 0,28 y 9) |
| **La combinación** (los cinco de abajo con ✓) | **23 %, 19 %, 23 %** | **17 %** | 0,37 a 0,43 y 6 a 7 |
| **La combinación con Vulkan, contra OpenGL** | **32 %, 22 %, 27 %** | **33 %** | |
| Sin trazado | 24 %, 24 %, 21 % | 31 % | 0,3 a 0,7 y 19 a 22 |
| El enfoque sin temblor | 11 %, 10 %, 10 % | 10 % | 0,5 a 0,7 y 6 a 18 |
| La mesa sin barniz | 10 %, 7 %, 11 % | — | la mesa entera: media 0,5 a 0,9, 9 a 17 % de los píxeles a más de 2 niveles |
| ✓ Un rayo de sombra | 10 %, 7 %, 8 % | 2 % | 0,2 y 4 |
| Sin denoise | 9 %, 10 %, 9 % | 8 % | 0,2 a 0,3 y 10 a 11 |
| ✓ El trazado a la mitad | 6,5 %, 4,5 %, 6,5 % | 8 % | 0,03 a 0,08 y 2 a 3 |
| ✓ La GI a un cuarto | 5 %, 3 %, 4 % | 5 % | 0,01 a 0,03 y 1 |
| ✓ Seis pasos de sombra | 5 %, 3 %, 4 % | 1 % | 0,2 a 0,3 y 5 a 6 |
| El denoise sin la parte temporal | 4 %, 5 %, 4 % | 4 % | 0,1 a 0,2 y 7 a 8 |
| ✓ El denoise sin la parte bilateral | 2 %, 2 %, 1 % | 1 % | 0,01 y 1 |
| El temblor de las sombras, apagado (de a una luz) | 0 a 1,5 % | 0,5 % | hasta 5 y 64: sombras duras, como en T22c |
| Rugosidad 0,5 | 0 % | **19 %** | la mesa: 0,10 y 1 |
| 24 muestras | 0 % | 0 % | **idéntico a 32** |
| 16 muestras (solo de referencia) | 39 %, 38 %, 40 % | 36 % | 0,9 y 10 a 12 (la mesa, 15) |
| Sin la GI rápida | cuesta: 15 %, 5 %, 12 % | 7 % | |

- **24 muestras dan exactamente lo mismo que 32**, en tiempo y en píxeles. Lo más probable, sin mirarlo en Blender: con el enfoque con temblor, EEVEE redondea las muestras hacia arriba hasta completar los anillos del desenfoque, así que 24 y 32 terminan en el mismo número, y 16 en uno más chico. Lo apoya que «el enfoque sin temblor» ahorre 10 %: ahí no hay redondeo. O sea: hoy el 4K dibuja más de 32 muestras.
- **La combinación** se escogió sola (`medir.py elegir`): de cada grupo, el que más ahorra entre los que casi no cambian la imagen (media de 0,5 o menos y percentil 99,9 de 8 o menos). Quedaron el trazado a la mitad, el denoise sin la parte bilateral, la GI a un cuarto, un rayo de sombra y seis pasos. Donde más cambia es en el amarre: el 2,2 % de los píxeles a más de 2 niveles, por el rayo y los pasos de sombra. El parpadeo casi no se mueve: en la mesa, de 0,201 a 0,204; en la cuerda, 2 % más en el amarre y nada en las otras.
- **Vulkan ocupa más memoria de la tarjeta:** de 4,9 a 6,8 GB contra 3,6 a 4,1 con OpenGL. Con dos Blender a la vez no cabría, y toca lo que librerías va a cambiar en `armado.MEMORIA`.
- **Rugosidad 0,5 solo sirve en la mesa al sol:** 19 % menos y la imagen casi igual (media 0,06). En el estudio no ahorra nada. Sin medir en «En la práctica».
- **Lo que ahorraría,** si todo entrara: en el as de guía, el estudio pasaría de 3,9 h a unas 2,7, y la mesa al sol de 0,6 a 0,4 h. Son unas 1,4 h menos por nudo como él, y del orden de 45 h en los 36.

**A ciegas,** en `D:\nudos\previas\ajustes-eevee`: 29 pares, `prueba-01-a.png` y `-b.png` a tamaño real (960 × 720 del 4K, con el color del video), y `prueba-01-los-dos.png` con los dos lados. Van todos los ajustes que ahorran 5 % o más en el estudio y cambian la imagen más que el ruido: sin trazado, el enfoque sin temblor, sin barniz, un rayo de sombra, sin denoise y el trazado a la mitad; la combinación con OpenGL y con Vulkan, y Vulkan solo. Cada uno en las tres tomas del estudio, más dos pares de control, base contra base. La clave está en `D:\nudos\velocidad\eevee\clave-ciegas.json`; no se abre hasta que Gabriel conteste. Para cada par se pregunta si ve la diferencia y, si la ve, cuál le gusta más.

**Nada está programado.** Si Gabriel acepta la combinación y Vulkan, cambian `render/blender/aspecto.motor` y la orden con que se abre Blender. Eso mueve la huella de todos los cuadros del video: el 4K de los pilotos todavía no está dibujado, pero las previas guardadas tendrían otra clave si el cambio les llega también a ellas.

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
