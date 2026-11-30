# Pruebas de librerías

## Objetivo

Probar librerías de terceros que podrían mejorar los videos, el motor y el visor, y que Gabriel decida con algo que ver u oír cuáles entran. Gabriel (30 nov): «me gustaría incluir la prueba de LibuIPC a ver si sirve, hacer la prueba de LUTS, prueba con ambient CG, prueba con Physically-based, prueba de fastnoiseLite y prueba de n8ao», y «podemos hacer una prueba con Sonniss a ver que tal».

Ninguna entra al proyecto con la prueba: lo que se baja va en D:, en entornos aparte, y nada toca el venv de A:, `recursos/`, `config/recursos.yaml` ni el código.

## Estado

**Las páginas de LUTs, de n8ao y de los sonidos están listas y esperan a Gabriel** (30 nov). Falta la de los materiales y el pasto, que espera ventana de Blender. Lo que decidió Gabriel el 30 nov, y quién prueba cada cosa:

| Qué | Para qué | Licencia | Lo que se baja | Quién |
|---|---|---|---|---|
| libuipc (`pyuipc` 0.0.30) | El viento: tela y cuerda acopladas, en la tarjeta, con IPC | Apache-2.0 | 65,5 MB, y matplotlib, polyscope y huggingface_hub (unos 21 MB) | La sesión del viento |
| Newton 1.8.0 con Warp 1.19 | Lo mismo, para comparar: solo la lona y una cuerda tensa, sin nudo | Apache-2.0 | 8,6 y 135 MB | La sesión del viento |
| OpenSimplex 0.4.5.1 | La turbulencia del viento. Reemplaza a FastNoiseLite, que no tiene versión para Python en Windows | MIT | 0,27 MB | La sesión del viento |
| spectral_film_lut 0.19.2 | LUTs de película | MIT | 0,95 MB, y sus dependencias (numba, OpenCV, PyQt6 y otras) | Esta tarea |
| n8ao 2.1.0 | La oclusión ambiental del visor | ISC en npm (CC0 en GitHub) | 1 MB, y postprocessing si hace falta | Esta tarea |
| physically-based | Valores reales de materiales | CC0 | 59 KB | Esta tarea |
| ambientCG | Materiales y HDRI para los lugares | CC0 | Los que se elijan, en 2K: de 10 a 40 MB cada uno | Esta tarea |
| Los nodos de geometría de Blender | Esparcir pasto, hojas y piedras | — | Nada | Esta tarea |
| Sonniss GDC 2026 | Sonidos grabados: el ambiente del campamento, el fogón y el mosquetón | La de Sonniss | 7,47 GB, que baja Gabriel a `D:\nudos\sonidos` | Esta tarea, cuando estén |

**Lo que no:** el OpenScatter de Open3D-Suite es para 3ds Max 2027; el de joseph-wardle es para Blender, pero tiene 0 estrellas, un solo autor y se conecta a un servidor ajeno, y Gabriel eligió los nodos de Blender. El de GitMay3D está archivado.

## Para la próxima sesión

- Esperan a Gabriel, en `revision/librerias/` del worktree `librerias-b072fd`: `lut.html` (a ciegas; `lut-con-nombre.html`, después de elegir), `n8ao.html` y `sonidos.html` (a ciegas, con los nombres al final). La de los sonidos no se manda ni se publica: lleva grabaciones de Sonniss. Sigue la 3.
- Empieza por lo que no usa la tarjeta: los LUTs y n8ao. Lo que dibuja en Blender (ambientCG, physically-based y los nodos) se prepara y espera una ventana.
- Cada prueba termina en algo que Gabriel mire u oiga, con lo de hoy al lado y a ciegas cuando sea de gusto.

## Qué falta

1. La página de LUTs: lista, espera a Gabriel.
2. n8ao en el visor: la página está lista, espera a Gabriel.
3. physically-based y ambientCG, con los nodos de Blender, en unos cuadros.
4. Los sonidos de Sonniss: la página está lista, espera a Gabriel.
4. Los sonidos de Sonniss, que ya están (ver «Lo medido»).
5. Lo de la sesión del viento está en `tasks/t/viento.md`.

## Qué espera a Gabriel

- **LUTs:** qué letra le gusta más para todo el video, o «ninguna» o «da igual» (`lut.html`, a ciegas). Recomendación: ninguna, y aclarar el campamento con la exposición, porque ninguna arregla el corte y él ya eligió el color de la mesa, de los palos y de las lonas con AgX (`docs/decisiones.md`, «Video»: «Prefiero aclarar el campamento y ver cómo se ve», y los palos gris oscuro). Si le gusta una, va en la composición y no vuelve a dibujar nada.
- **n8ao:** el 1, el 2, el 3 o «da igual» (`n8ao.html`, a ciegas). Recomendación: si le gusta el que es n8ao, que entre; si no nota la diferencia, quedarse como está. Pesa 110 KB más en un visor que se abre con un QR, y `docs/decisiones.md` dice que de las mejoras del render «solo entra lo que se nota» («Fichas y texto»).
- **Sonidos:** un número y más bajo o más alto, o «sin ambiente», y cuáles de los sueltos sirven (`sonidos.html`). Sin recomendación de cuál: «Elige por oído» (`docs/decisiones.md`, «Voz y sonido»).
- Elegir los materiales y el pasto, cuando esté la página.

## Archivos y órdenes

- Los cuadros del video: `D:\nudos\cuadros\<slug>\` y las previas de `D:\nudos\previas\29-nov\`.
- El color: `nudos/aspecto.py` (`VISTA`), `nudos/armado.py` (la composición) y `nudos/tarjetas.py`.
- El visor: `sitio/fisico.js`, `sitio/visor.js` y `sitio/vendor/` (three.js 0.160.0).
- Los LUTs: `D:\nudos\librerias\lut` (1,7 GB): `venv` (Python 3.12 y spectral_film_lut 0.19.2), `pip-cache` (252 MB, se puede borrar), `cubos` (los .cube de 65³), `guiones`, `trabajo` y `clave.json` (qué es cada letra). En orden, con el Python de `venv`: `generar.py` (los .cube), `cartas.py` (lo medido), y `pagina.py`; con el venv de A:, `hoy.py` (comprueba que la composición es la de la previa), `componer.py` y `corte.py`. Con `OPENBLAS_NUM_THREADS=1` y `NUMBA_NUM_THREADS=2`: unos 5 min en total, sin tarjeta.
- n8ao: `D:\nudos\librerias\n8ao`: `paquete` (el de npm, comprobado con su hash), `sitio-hoy` y `sitio-n8ao` (copias de `build/sitio`), `pruebas` y `clave.json`. En orden, con el venv de A: `pruebas/armar.py`, `final.py` (imágenes y tiempos) y `pagina.py`.
- Los sonidos: `D:\nudos\librerias\sonidos`: `medir.py`, `mezclar.py`, `sueltos.py`, `pagina.py` y `clave.json`. Leen `D:\nudos\sonidos\Sonniss`; `SONNISS` da otra ruta. El 30 nov ya estaban ahí y no en A:.
- La utilería: `nudos/utileria.py`, `render/blender/utileria.py` y `config/recursos.yaml`.

## Diseño

### 1. LUTs

- **El color.** Un LUT de película espera la luz de la escena, y los PNG ya traen el AgX («Base Contrast», pantalla sRGB). Puesto encima de un PNG, el contraste se suma dos veces. Cada .cube hace las tres cosas: deshace el AgX de Blender 5.2 (la receta de su `config.ocio` y su `AgX_Base_sRGB.cube`, en numpy, sin abrir Blender; la inversa con Newton), expone la película y la lleva a sRGB.
- **Las cinco películas,** de unas 50: Vision3 250D en copia 2383, Vision3 50D escaneada, Portra 400 en papel Endura, Pro 400H en papel Crystal Archive y Kodachrome 64. Con las sombras abiertas (`shadow_comp`) o un paso menos de revelado (`push_pull`), porque al natural el campamento queda casi negro. Quedaron fuera las que tiñen los grises (Eterna, Ektachrome) o mueven el ámbar (Provia, 14°; Portra, Pro 400H y Ektar escaneadas, de 27 a 30°).
- **La exposición de cada una** se ajusta para que el estudio tenga el brillo de hoy: si no, gana la más clara.
- **Dónde va:** en el render, antes de la viñeta, el grano, el vidrio y las tarjetas, como en `armado._componer`. La composición de la prueba es la de `nudos/armado.py`, con las tarjetas guardadas de las previas, y sin LUT da el cuadro de la previa.

Si una entrara:
- **Código:** `armado._componer` y `huella_tramo`, con `PIL.ImageFilter.Color3DLUT` (Pillow ya está; contra `lut3d` de ffmpeg, 0,5 de 255 de media y 3 como mucho). También `video.py`, en el cuadro del paso a paso del visor. No en `nudos/aspecto.py`: está en la huella de «En la práctica» y la volvería a dibujar.
- **Huella:** la de los tramos, que se componen otra vez. Ningún cuadro se vuelve a dibujar, así que se puede decidir hasta antes de T19.
- **Cuesta:** 0,12 s por cuadro de 4K en un proceso, una o dos horas en los 36. Entra un .cube: 7,7 MB con 65 pasos por lado, 1 MB con 33.
- **Licencia:** spectral_film_lut es MIT (mirado el archivo). El .cube lo generamos nosotros. Kodak, Fuji y los demás son marcas: en el repositorio y en los videos, un nombre propio. PyQt6 (GPL) se queda en el entorno de la prueba.

### 2. n8ao

- **Funciona con three.js 0.160.0 y sin `postprocessing`.** El paquete pide `three >= 0.137`; de `postprocessing` importa una sola clase (`Pass`), para `N8AOPostPass`, que aquí no se usa. En `dist/N8AO.js` se cambian tres líneas: las rutas de three.js y de `Pass.js`, y esa clase por una vacía. Edge no da errores; da un aviso del compilador (X3595).
- **La licencia es CC0 1.0:** el archivo `LICENSE` del paquete es su texto entero. El «ISC» está solo en `package.json`.
- **Cómo va:** `N8AOPass` reemplaza a `RenderPass` y a `GTAOPass`; dibuja él mismo la escena, con su MSAA en 4, y después va el `OutputPass` de hoy con su alfa. `gammaCorrection` apagado.
- **Tres opciones en la página,** a ciegas: la de hoy; n8ao en calidad media con `aoRadius` 1,2 e `intensity` 3; y el GTAO de hoy más fuerte (`radius` 2, `scale` 2,2, `distanceExponent` 1), para saber si hacía falta una librería. Con los ajustes de T24 el GTAO casi no se nota.
- **Si entrara:** `sitio/fisico.js`, `sitio/vendor/n8ao/` y `LEEME.txt`, y volver a publicar los visores. No toca la huella de los modelos, de las fichas ni del video. Se le pueden quitar los modelos neuronales y el ruido que no use, para que pese menos: no se probó.

### 3. Los materiales y el pasto

Los propone la sesión cuando llegue a ellos.

### 4. Los sonidos

- **El ambiente** va desde el corte al campamento hasta el final de «En la práctica», sumado al sonido ya mezclado de la previa. Entra en 0,35 s y sale en 0,8; mientras habla la voz baja 6 dB, con los tiempos de la música (`mezcla.ANTES`, `SOSTEN` y `RAMPA`). Cinco versiones: sin ambiente, viento en los árboles, viento en el pasto con pájaros, bosque con grillos, y el viento con los pájaros; cada una a −30 y a −24 LUFS.
- **Los pedazos** se eligen por medidas (el más parejo, sin subidas de 100 a 350 Hz, de 350 a 1500 ni de 1500 a 8000). La sesión no oye: si hay un carro o un avión, lo dice Gabriel.
- **Los sueltos:** la fogata (dos grabaciones y un pedazo más fuerte), el fogón que se apaga con agua, la orilla del lago, los dos del mosquetón, la bolsa de lona y los dos de tela.
- **Si entrara:** una pista más en `nudos/mezcla.py`, agachada bajo la voz, y los WAV elegidos fuera de git, como `recursos/`, con su huella. Cambia la mezcla, no los cuadros.
- **Licencia:** nada pasó por un modelo; ni un archivo va a git, al sitio ni a una página publicada. `sonidos.html` queda solo en `revision/`.

## Lo medido

**LUTs (30 nov).** Con quince cuadros de las previas del 29 de noviembre (960 × 540) y un clip del corte.

- **La inversa del AgX:** ida y vuelta, 1 de 255 como mucho en los quince cuadros; el LUT contra el cálculo exacto, 0,8 de media y 1,4 en el 99 % de los píxeles (hasta 18 en unos pocos). La composición sin LUT contra la previa, de 2,3 a 3,8 de 255: es la compresión de la previa.
- **El corte** (la media del cuadro con sus tarjetas). Hoy, el as de guía baja de 112 a 73 (−39), y el amarre, de 114 a 58 (−56). La copia de cine, −43 y −62; la escaneada, −37 y −54; Portra, −40 y −61; Pro 400H, −39 y −59; Kodachrome, −43 y −67. **Ninguna lo arregla.**
- **Aclarar el campamento con la misma inversa,** sin película y sin volver a dibujar: con +0,5 pasos, −29 y −48; con +0,75, −23 y −44; con +1, −18 y −39. Los cuadros están en `lut-con-nombre.html`. Sirve para `tasks/t/campamento.md`.
- **El tramo resaltado en gris** (paso 6 del as de guía): hoy, ámbar 73, cuerda 28 y mesa 128. Del ámbar a la cuerda, 45 hoy y de 38 (Kodachrome) a 47 (la escaneada y el cine); del ámbar a la mesa, 55 hoy y de 47 (la escaneada) a 68 (Kodachrome). Se distingue en todas.
- **Los colores** (ΔE 2000 contra hoy): el azul, de 2 (Portra) a 10 (Kodachrome); el ámbar, de 2 (la escaneada) a 7 (Portra); el granate, de 3 (Pro 400H) a 10 (Kodachrome). Ningún par que haya que distinguir baja de 9; el granate y la cinta de la punta pasan de 17 a 9 en Portra, a 9,6 en Pro 400H y a 10,5 en la escaneada.

**n8ao (30 nov).** Edge con la RTX 4070 y D3D11, con un Blender de otra sesión abierto; la mediana de siete rondas intercaladas, esperando a la tarjeta en cada cuadro.

| | 1800 × 1280 px, amarre (as de guía) | 780 × 780 px | Oscurece más de 8 de 255: amarre (as de guía) |
|---|---|---|---|
| Sin oclusión | 1,1 ms (0,9) | 0,8 ms (0,7) | |
| El GTAO de hoy | 3,0 ms (2,9) | 1,4 ms (1,3) | 2,5 % (1,2) |
| n8ao, media | 3,3 ms (3,1) | 1,6 ms (1,4) | 11,8 % (8,3) |
| n8ao, media neuronal | 3,7 ms (3,6) | 1,5 ms (1,4) | 10,7 % (8,6) |
| El GTAO más fuerte | 5,3 ms (5,2) | 1,7 ms (1,6) | 7,6 % (4,6) |

- Pesa 122 KB comprimido (301 KB sin comprimir), contra 14 KB de `GTAOPass` y los suyos. three.js pesa 167 KB.
- Sin tarjeta (SwiftShader, 780 × 780, el amarre): 184 ms sin postprocesado y más de 400 con cualquiera. Todos pasan de los 90 ms de `LENTO`, así que el visor se queda sin oclusión, como hoy. No se midió en un teléfono de verdad.
- El GTAO más fuerte ensucia el borde de la cuerda con puntos; n8ao no.
- El amarre de `build/sitio` es del 28 de noviembre. Solo sirve para comparar la sombra.

**Los sonidos, medidos (30 nov).** En esos pedazos la previa da −13,4 LUFS con voz y −16,5 sin ella. El ambiente a −24 LUFS queda de 16 a 17 dB bajo la voz, y de 14 a 24 entre 300 Hz y 4 kHz (el viento en los árboles y la mezcla, de 14 a 15: los que rozan el límite de 15 de la música). A −30, 22 a 23 y 20 a 30. El pico de la mezcla sube como mucho 0,8 dB.

**Los sonidos de Sonniss** los bajó Gabriel el 30 nov. Están en `D:\nudos\sonidos\Sonniss` (347 WAV, 7,5 GB), fuera del repositorio, que es público. La licencia (`License - GDC Game Audio.pdf`, ahí mismo) deja usarlos y modificarlos en videos, también comerciales, sin dar crédito; no deja venderlos tal como vienen, no da permiso de redistribuirlos y prohíbe usarlos para entrenar o desarrollar inteligencia artificial. No se pasan por ningún modelo.

La lista de Sonniss (347 sonidos, 122 colecciones), leída el 30 nov: sirven unos 10 o 12. Viento en árboles y en pasto, pájaros de bosque, fogata (3), agua de lago, mosquetón con cuerda de escalar (2), una bolsa de lona y movimiento de tela (2). No trae lona batiendo con el viento ni cuerda que cruje.
