# Más rápido: el motor y el render

## Objetivo

Que atar y dibujar los 36 nudos tarde menos, sin que se vea distinto. Gabriel (1 dic): «no hay más formas de optimizar el motor o los renders para que corran más rápido?».

## Estado

Buscado y medido en parte por la gestora (1 dic). Lo de antes está en `tasks/t/librerias.md`: los seis ahorros del render (hechos), en qué se va el tiempo del motor, y la 15 y la 16 (aprobadas). Las nuevas van de la 24 a la 33. La 24, 25, 26 y 27, aprobadas («Sí, las cuatro», 1 dic): las programa la sesión de T8. La 28, aprobada para medir antes del 4K («Sí, mídelos», 1 dic): la prepara la sesión de «más presencia». De la 29 a la 33, aprobadas («Sí, las cinco», 1 dic): después de los pilotos en 4K y antes de los otros 33; la 29 en el reel se le muestra antes.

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
