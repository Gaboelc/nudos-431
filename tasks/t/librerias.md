# Pruebas de librerías

## Objetivo

Probar librerías de terceros que podrían mejorar los videos, el motor y el visor, y que Gabriel decida con algo que ver u oír cuáles entran. Gabriel (30 nov): «me gustaría incluir la prueba de LibuIPC a ver si sirve, hacer la prueba de LUTS, prueba con ambient CG, prueba con Physically-based, prueba de fastnoiseLite y prueba de n8ao», y «podemos hacer una prueba con Sonniss a ver que tal».

Ninguna entra al proyecto con la prueba: lo que se baja va en D:, en entornos aparte, y nada toca el venv de A:, `recursos/`, `config/recursos.yaml` ni el código.

## Estado

**Gabriel eligió el 30 nov:** «Con los luts, elijo A y con N8ao elijo 1. Sonidos: Para el ruido ambiente me gustó 5 pero que sea sutil. La fogata me gustó la Otra fogata, de noche y con el resto cualquiera». Entran el color A y el ambiente 5; n8ao no entra.

- **El color y el ambiente están programados,** en la rama `claude/color-y-ambiente` (ada207c, sobre `claude/mas-presencia-codigo`, 1a6ce35), con sus pruebas, sin integrar. Falta que Gabriel los vea y oiga en la próxima previa.
- **Las tres del viento** (libuipc, Newton con Warp y OpenSimplex) están bajadas en `D:\nudos\viento\paquetes` desde el 30 nov: 13 archivos, 232,8 MB, con la huella de PyPI comprobada. Gabriel: «apruebo la descarga de las 3 librerias». De libuipc no se bajó `huggingface_hub`, que solo usa en `uipc/assets` y en sus medidas de velocidad.
- **Los materiales y el pasto: aprobados, programados y vistos en Blender** (30 nov). Gabriel: «Sí a las tres», y alrededor de las juntas, «El más suave». Entran el pasto y las hojas, con las fotos, y la tabla; quedan afuera la corteza, la tierra removida, las piedras, el latón y el peltre. El código está en `claude/campamento-y-materiales` (4412444), listo para entrar a `claude/integracion`. La página: `D:\nudos\librerias\paginas\materiales-codigo.html`.
- **Las mejoras 20 y 21, a ciegas** (2 dic): Gabriel no vio diferencia en ninguno de los diez pares («Ninguno»). No se aplican antes del 4K.
- **El audio, medido** (2 dic, abajo en «El audio»): la mezcla está bien en sonoridad, pico, AAC y cortes. De los seis pares a ciegas, Gabriel eligió el roce de la cuerda bajo la voz y la subida más lenta de la música. Están programados en `claude/audio-mezcla`, sobre `main`, con sus pruebas, y el par final espera en `D:\nudos\audio\par-final`.
- **La mejora 19, medida, y sus seis ahorros, programados y comprobados en Blender** (30 nov): en `main` (86d4221). La previa del as de guía pasa de 1 h 44 a unos 25 min. Las dos últimas secciones.

Lo que decidió Gabriel el 30 nov, y quién prueba cada cosa:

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

- El color y el ambiente se integran en la corrida de «más presencia», T21e y el viento. Esta rama de documentos (`claude/librerias-b072fd`) no tiene ese código: los guiones que lo importan (`codigo.py`, `comparar.py`) se corren con `claude/color-y-ambiente` puesta en el worktree.
- **La integración:** los commits propios son, en orden, 9c66d7e, 304ddc1, 6ecdc16, 0ddf820 y 4412444 (las dos uniones con `claude/t22c-viento`, f0462ef y 48ea2ea, no van). Probado en una copia local sobre `claude/integracion` (a1f80f5) con los cuatro primeros: choca solo `config/recursos.yaml`, al final del archivo, donde van las dos partes (el sonido de «más presencia» y las texturas de aquí); `nudos/armado.py`, `render/blender/utileria.py` y `tests/test_utileria.py` también se tocan en las dos, y se unen solos. Con los cuatro pasan 216 pruebas vecinas y `codigo_atar` sigue en `c5136b35a48689c9`.
- Cada prueba termina en algo que Gabriel mire u oiga, con lo de hoy al lado y a ciegas cuando sea de gusto.

## Qué falta

1. LUTs: elegida la A y programada (`nudos/color.py`). Falta integrarla y verla en la previa.
2. n8ao: no entra. El visor no cambia.
3. physically-based y ambientCG: elegido, programado y dibujado con el código. Falta que entre a la integración y los cuadros para confirmarlo.
4. Los sonidos de Sonniss: elegido el ambiente 5, «más bajo», y programado (`nudos/ambiente.py`). Falta integrarlo y oírlo en la previa. Los sueltos se ponen cuando se hagan sus lugares (abajo, en «Diseño», 4).
5. Lo de la sesión del viento está en `tasks/historial/viento.md`.

6. **SnapPy y Spherogram** (GPL-2+, unos 20 MB; después de integrar, como herramienta aparte, sin entrar al código): reconocer cada nudo por sus cruces. Antes de bajarlas, lo que ya se puede con código propio: el determinante del nudo en unas 40 líneas, en `D:\nudos\librerias\topologia` (`det.py`, `det3d.py`, `cierres.py` y `asdeguia.py`, de la gestora, 30 nov). Da lo esperado en 8 de 9 nudos libres: el simple 3, el ocho 5, y 1 en los seis que se hacen en el seno. En el as de guía el valor depende de cómo se unen las puntas (13 por encima, 9 por debajo), igual que en uno deducido aparte; las fuentes dicen que da el 6₂ (determinante 11), y eso queda por explicar. Un cruce volteado se nota en 65 de 94.
7. **PyPardiso** (BSD, con MKL; cholespy como alternativa): medir el motor con lo ya guardado, después de integrar. Si entra, cambia las huellas: después de los pilotos.
8. **VMAF,** que ya trae ffmpeg: en la primera previa y en los 4K.
9. **Lógica para adaptar** (Gabriel, 30 nov: «adaptemos todos los que se puedan»), después de integrar: el reconocedor de nudos por sus cruces (la idea de pyknotid, MIT) y FLIP (BSD-3) para `comparar`. El ordenamiento de la matriz (la banda) salió el 30 nov («Sí, así»): al atar, resolver es el 4 % del tiempo. Los invariantes más finos de Regina y las uniones de puntas de Topoly, escritos desde sus artículos, sin su código.

## Qué espera a Gabriel

- **El audio:** oír el par final de `D:\nudos\audio\par-final` (un trozo de cada piloto, la mezcla de hoy contra la nueva) y decir de cada uno cuál prefiere o si no nota diferencia. Lo programado está en «El audio», «Programado».

- **En la próxima previa:** confirmar el color y el ambiente («que sea sutil»). `NUDOS_COLOR=no` y `NUDOS_AMBIENTE=no` los apagan, para comparar.
- Los materiales y el pasto: nada. Los confirma en los cuadros de la integración y en la próxima previa.

## Archivos y órdenes

- Los cuadros del video: `D:\nudos\cuadros\<slug>\` y las previas de `D:\nudos\previas\29-nov\`.
- El color: `nudos/color.py` y `config/color/tarde.cube` (en `claude/color-y-ambiente`), `nudos/aspecto.py` (`VISTA`), `nudos/armado.py` (la composición) y `nudos/tarjetas.py`.
- El ambiente: `nudos/ambiente.py` (en la misma rama) y `recursos/sonidos/bosque_grillos_pajaros.wav` (en A:, fuera de git, en `config/recursos.yaml`).
- El visor: `sitio/fisico.js`, `sitio/visor.js` y `sitio/vendor/` (three.js 0.160.0).
- Los LUTs: `D:\nudos\librerias\lut` (1,7 GB): `venv` (Python 3.12 y spectral_film_lut 0.19.2), `pip-cache` (252 MB, se puede borrar), `cubos` (los .cube de 65³), `guiones`, `trabajo` y `clave.json` (qué es cada letra). En orden, con el Python de `venv`: `generar.py` (los .cube), `cartas.py` (lo medido), y `pagina.py`; con el venv de A:, `hoy.py` (comprueba que la composición es la de la previa), `componer.py` y `corte.py`. Con `OPENBLAS_NUM_THREADS=1` y `NUMBA_NUM_THREADS=2`: unos 5 min en total, sin tarjeta.
- n8ao: `D:\nudos\librerias\n8ao`: `paquete` (el de npm, comprobado con su hash), `sitio-hoy` y `sitio-n8ao` (copias de `build/sitio`), `pruebas` y `clave.json`. En orden, con el venv de A: `pruebas/armar.py`, `final.py` (imágenes y tiempos) y `pagina.py`.
- Los sonidos: `D:\nudos\librerias\sonidos`: `medir.py`, `mezclar.py`, `sueltos.py`, `pagina.py` y `clave.json`. Leen `D:\nudos\sonidos\Sonniss`; `SONNISS` da otra ruta.
- Los materiales y el pasto: `D:\nudos\librerias\materiales`: `lotes.py` (arma `trabajo/lote.json` desde `D:\nudos\rescate\utileria`, sin motor; `partes.py` le sumó el pie del poste y las tazas), `esparce.py` (dónde va cada copia, en numpy), `blender_prueba.py` (las trece variantes, `--expo` y `--k4`), `correr.sh rapido|entero|4k [variantes] [exposiciones]`, `clip.py` y `clips_pag.py` (el movimiento), `pagina2.py` y `texto.html` (la página), `bajar.py --si <nombres>` y `probar_sin_blender.py`. Los cuadros, en `trabajo/cuadros` y `trabajo/4k`. Lo de physically-based, en `D:\nudos\librerias\physically-based`.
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

**Como quedó programado** (30 nov):
- `nudos/color.py`: `revelar(imagen)`, `huella()` y `NUDOS_COLOR=no`, que lo apaga. El cubo es `config/color/tarde.cube`: «tarde» es su nombre propio, sin la marca, y mide 33 pasos (0,86 MB).
- Va en `armado._componer` y en `video._componer`, sobre el render y antes de la viñeta, el grano, el vidrio y las tarjetas; y en `huella_tramo` y `firma_imagen`. La copia del visor se corta del 4K, así que lo trae.
- Ninguna huella de un cuadro cambia: las de `nudos.animar`, `nudos.construir` y «En la práctica» son las mismas antes y después. Los tramos con color y sin él conviven.
- **Ojo con el 4K:** sus cuadros se borran al componer cada tramo, así que cambiar el color después de T19 sí los vuelve a dibujar. Las previas los guardan.

### 2. n8ao

No entra (Gabriel, 30 nov: «con N8ao elijo 1»). Queda lo que se hizo.


- **Funciona con three.js 0.160.0 y sin `postprocessing`.** El paquete pide `three >= 0.137`; de `postprocessing` importa una sola clase (`Pass`), para `N8AOPostPass`, que aquí no se usa. En `dist/N8AO.js` se cambian tres líneas: las rutas de three.js y de `Pass.js`, y esa clase por una vacía. Edge no da errores; da un aviso del compilador (X3595).
- **La licencia es CC0 1.0:** el archivo `LICENSE` del paquete es su texto entero. El «ISC» está solo en `package.json`.
- **Cómo va:** `N8AOPass` reemplaza a `RenderPass` y a `GTAOPass`; dibuja él mismo la escena, con su MSAA en 4, y después va el `OutputPass` de hoy con su alfa. `gammaCorrection` apagado.
- **Tres opciones en la página,** a ciegas: la de hoy; n8ao en calidad media con `aoRadius` 1,2 e `intensity` 3; y el GTAO de hoy más fuerte (`radius` 2, `scale` 2,2, `distanceExponent` 1), para saber si hacía falta una librería. Con los ajustes de T24 el GTAO casi no se nota.
- **Si entrara:** `sitio/fisico.js`, `sitio/vendor/n8ao/` y `LEEME.txt`, y volver a publicar los visores. No toca la huella de los modelos, de las fichas ni del video. Se le pueden quitar los modelos neuronales y el ruido que no use, para que pese menos: no se probó.

### 3. Los materiales y el pasto

**Qué se vio peor,** en los cuadros de T22c: el pasto, que se acaba a 1,4 m de cada foco y de ahí en adelante es foto estirada; las hojas secas, que son tiras planas; el poste con su corteza en manchas; la tabla de la repisa, y la tierra removida al pie de los postes.

**ambientCG** (CC0 1.0, en 2K JPG). Ninguno está en `recursos/`, que solo tenía cosas de Poly Haven. Bajados el 30 nov a `D:\nudos\librerias\ambientcg`: si entran, pasan a `recursos/`.

| Archivo | Para qué | Lugar | Pesa | Enlace |
|---|---|---|---|---|
| `Foliage001_2K-JPG.zip` | briznas de pasto | el comedor y la cocina | 12,2 MB | https://ambientcg.com/a/Foliage001 |
| `Foliage002_2K-JPG.zip` | espigas, entre el pasto | los dos | 9,2 MB | https://ambientcg.com/a/Foliage002 |
| `LeafSet013_2K-JPG.zip` | hojas angostas, teñidas de secas | los dos | 5,6 MB | https://ambientcg.com/a/LeafSet013 |
| `Rock061_2K-JPG.zip` | la piedra de las piedritas | los dos | 23,6 MB | https://ambientcg.com/a/Rock061 |
| `Bark014_2K-JPG.zip` | la corteza de los postes | los dos | 29,8 MB | https://ambientcg.com/a/Bark014 |
| `Ground103_2K-JPG.zip` | la tierra removida al pie de los postes | los dos | 33,8 MB | https://ambientcg.com/a/Ground103 |
| `Wood096_2K-JPG.zip` | la tabla de la repisa | la cocina | 19,6 MB | https://ambientcg.com/a/Wood096 |

- Son 133,8 MB para bajar; en disco, hasta el doble, porque se guardan el zip y los mapas que se usan. El pasto y las hojas son 27,0.
- **Sin HDRI:** la luz es la de hoy, y cambiar el HDRI cambia todo lo que ya aprobó. El campamento aclarado va en su tarea.
- **Lo que ya hay** y se sigue usando: `bark_bluegum` (los árboles), `leafy_grass` (la tierra), `grass_bermuda_01` (las matas), `book_pattern` (la lona) y `pot_enamel_01` (las ollas). De las descargas pensadas para los demás lugares (T22c), `rock_moss_set_01` y `bark_brown_02` podrían sobrar si estas gustan.
- **Vistos ya bajados,** sin Blender (`comprobar_acg.py` y `pintar_plantillas.py`): `LeafSet013` mide 2048 × 1024, así que el ancho de cada hoja se corrige (salían la mitad de anchas), y es verde amarillenta, por lo que se tiñe de seca al 80 %; de `Foliage002` se quitan las motas y quedan sus cuatro espigas enteras, con el tallo; `Foliage001` da nueve briznas; la veta de `Wood096` y la corteza de `Bark014` van a lo largo, como estaban puestas.

**physically-based** (CC0, `materials.json`, 69 KB, 86 materiales). Sirve poco: no tiene madera, pasto, tela, tierra, corteza, piedra ni nailon.

| Nuestro | Hoy | Medido | Qué cambia |
|---|---|---|---|
| El latón de los ojales | de (150, 120, 70) a (206, 176, 112), sin tinte de borde | (245, 228, 174), borde (0,995, 0,974, 0,747) | refleja 2,4 veces más que el medio de hoy, y 1,7 más que su parte clara; la aspereza baja de 0,26–0,51 a 0,22–0,42. La de la tabla es 0, un espejo: no sirve para un ojal usado |
| El peltre de las tazas | (236, 234, 228), aspereza 0,16 y un barniz de 0,4 encima | porcelana (224, 224, 221), IOR 1,5 | un 10 % más oscuro, sin el barniz de más, y la aspereza a 0,10 |
| El plástico del balde | el IOR por omisión, 1,5 | 1,492 (PP) | nada que se vea |
| El acero de la anilla y del gancho (todavía no están en la utilería) | — | inoxidable (214, 209, 203), borde (0,804, 0,791, 0,714); hierro (192, 190, 187); aluminio (245, 246, 246) | para cuando se hagan |
| El fogón, el agua y el vidrio (tampoco) | — | carbón (39, 39, 39) con aspereza 0,9; agua, IOR 1,3325; vidrio, IOR 1,52 | para cuando se hagan |

Los colores van en sRGB. Entran en la prueba los dos primeros. Los de las fichas (`render/blender/escena.py`) no se tocan.

**Esparcir con los nodos de geometría.** El lugar, el giro, el tamaño y la plantilla de cada copia salen de numpy con una semilla fija (`esparce.py`), y los nodos ponen una copia en cada punto, sin repetir mallas: el mismo pasto en todos los cuadros y en todas las llamadas a Blender.
- El comedor, hasta 5,6 m: 8113 matas (hoy 2820), 1150 hojas (hoy, 962) y 583 piedritas. La cocina, hasta 3,6 m: 4683, 376 y 219. Cerca del foco, igual de espeso que hoy; más allá, ralo y en manchas; las hojas, más al pie de los árboles. Nada cae sobre los troncos ni los postes.
- Cada mata toma el tono de la tierra del HDRI en su punto, con la calibración de `tierra`, para que no se vea pegada.
- Va en dos versiones: sin bajar nada (las matas y las hojas de hoy, y piedras hechas en código) y con los atlas de ambientCG.

**Los cuadros:** siete, en 1920 × 1080 y 32 muestras: el comedor de lejos, el árbol A, una esquina de la lona y el ojal; la mesa armada, la repisa y una junta. Seis variantes: hoy, los valores medidos, las fotos, lo esparcido sin bajar nada, lo esparcido con ambientCG y todo junto. Son 42 cuadros. Salen de los lotes rescatados de T22c, con los palos grises y el código de hoy: no corre el motor.

**La ventana: 45 min** con la tarjeta, unos 5 GB. Calculado con lo que tardó T22c (8,6 s en armar el comedor y de 1,0 a 2,2 s por cuadro de 1080p), sin medir todavía:
1. `correr.sh rapido` (640 × 360, 8 muestras), para arreglar lo que falle: unos 4 min cada vez. Es donde se va el tiempo, porque el guion no se ha corrido nunca dentro de Blender.
2. `correr.sh entero`: unos 7 min las seis variantes, y 3 las tres que no piden descargas (hoy, medidos y esparcido).
3. `correr.sh 4k`, un cuadro por lugar y variante, para saber cuánto más cuesta el video: unos 4 min.
Si el sí a las descargas tarda, la mitad se puede hacer antes (`hoy,medidos,esparcido`).

**Si algo entrara:** cambia `render/blender/utileria.py`, que está en la huella de «En la práctica» (`armado.CODIGO_PRACTICA`): los tres pilotos vuelven a dibujar esa parte, así que conviene que vaya en la misma corrida que lo demás que la cambia. Lo de ambientCG entra a `recursos/` y a `config/recursos.yaml`, como lo de Poly Haven.

### 4. Los sonidos

**Como quedó programado** (30 nov):
- `nudos/ambiente.py` arma la cama desde el WAV original, con los mismos 26 s y el mismo filtrado que oyó Gabriel; si la escena dura más, se repite cruzando 2 s. `mezcla.pista(ambiente=[(desde, hasta)])` la pone en un bus aparte, a −30 LUFS en la escala del máster, y `armado.tramos_de_practica` da los tramos: solo los planos de «En la práctica» con su escena dibujada, no su hueco.
- Entra en 0,35 s, sale en 0,8 y baja 6 dB con la voz, con los tiempos de la música. Sin el archivo, o si no es el del registro, el video se arma sin él, lo dice y queda en el informe (`ambiente`). `NUDOS_AMBIENTE=no` lo apaga.
- El WAV está en `recursos/sonidos/` de A:, copiado de Sonniss sin tocarlo, con su huella en `config/recursos.yaml`. No está en git ni pasó por ningún modelo.

**Para los lugares que vienen** (sin programar: esos lugares no están hechos):
- **El fogón:** «Otra fogata, de noche». Es `Ivo Vicic - Campfire FX - Ambisonic/Camp fire, crackling, putting oil in fire, close, night_B-format, Ambix.wav`, del segundo 28 al 42. Va en ambisónico (W, Y, Z, X): en estéreo, izquierda W + 0,7·Y y derecha W − 0,7·Y. Después, pasa altos a 90 Hz, y se sube a −26 LUFS con el limitador del proyecto a −3 dBTP, porque casi todo es silencio con chasquidos sueltos. El guion es `sueltos.py`, y lo que oyó, `trabajo/s-fogata3.m4a`.
- **De los demás sirve cualquiera** («con el resto cualquiera»): el fogón que se apaga con agua, la orilla del lago, el seguro y el golpe del mosquetón, la bolsa de lona y los dos de tela. Sus pedazos y sus filtros están en `sueltos.py`, y sus niveles, en `trabajo/sueltos.json`. La otra fogata (dos pedazos) no hace falta.

**Cómo se hizo la prueba:**

- **El ambiente** va desde el corte al campamento hasta el final de «En la práctica», sumado al sonido ya mezclado de la previa. Entra en 0,35 s y sale en 0,8; mientras habla la voz baja 6 dB, con los tiempos de la música (`mezcla.ANTES`, `SOSTEN` y `RAMPA`). Cinco versiones: sin ambiente, viento en los árboles, viento en el pasto con pájaros, bosque con grillos, y el viento con los pájaros; cada una a −30 y a −24 LUFS.
- **Los pedazos** se eligen por medidas (el más parejo, sin subidas de 100 a 350 Hz, de 350 a 1500 ni de 1500 a 8000). La sesión no oye: si hay un carro o un avión, lo dice Gabriel.
- **Los sueltos:** la fogata (dos grabaciones y un pedazo más fuerte), el fogón que se apaga con agua, la orilla del lago, los dos del mosquetón, la bolsa de lona y los dos de tela.
- **Si entrara:** una pista más en `nudos/mezcla.py`, agachada bajo la voz, y los WAV elegidos fuera de git, como `recursos/`, con su huella. Cambia la mezcla, no los cuadros.
- **Licencia:** nada pasó por un modelo; ni un archivo va a git, al sitio ni a una página publicada. `sonidos.html` queda solo en `revision/`.

## Lo medido

**LUTs (30 nov).** Con quince cuadros de las previas del 29 de noviembre (960 × 540) y un clip del corte.

- **La inversa del AgX:** ida y vuelta, 1 de 255 como mucho en los quince cuadros; el LUT contra el cálculo exacto, 0,8 de media y 1,4 en el 99 % de los píxeles (hasta 18 en unos pocos). La composición sin LUT contra la previa, de 2,3 a 3,8 de 255: es la compresión de la previa.
- **El corte** (la media del cuadro con sus tarjetas). Hoy, el as de guía baja de 112 a 73 (−39), y el amarre, de 114 a 58 (−56). La copia de cine, −43 y −62; la escaneada, −37 y −54; Portra, −40 y −61; Pro 400H, −39 y −59; Kodachrome, −43 y −67. **Ninguna lo arregla.**
- **Aclarar el campamento con la misma inversa,** sin película y sin volver a dibujar: con +0,5 pasos, −29 y −48; con +0,75, −23 y −44; con +1, −18 y −39. Los cuadros están en `lut-con-nombre.html`. Sirve para `tasks/historial/campamento.md`.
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

**El color, programado (30 nov).**
- El cubo de 33 pasos contra la A que vio Gabriel (65 pasos, con ffmpeg): ΔE 2000 de 0,52 de media y 1,5 en el 99 % de los píxeles; el de 65 con Pillow, 0,50 y 1,2. Hasta 3,6 en unos pocos bordes de la cuerda. Con 17 pasos ya se acerca a lo que se nota (2,5).
- Los quince cuadros de la página compuestos con `armado._componer`: de 0,8 a 1,0 de 255 de media contra la página y de 1 a 3 en el 99 %; el brillo, medio punto más alto, porque ffmpeg trunca y Pillow redondea. Con `NUDOS_COLOR=no`, idénticos a hoy. Un cuadro de cada previa, en `revision/librerias/color-a.html`.
- 18 fallas sembradas en el código, una por una: las pruebas las detectan todas. Dos pasaban al principio y se agregaron sus pruebas.

**El ambiente, programado (30 nov).** Contra el que oyó Gabriel: sin voz, −29,4 LUFS (antes, −29,2) en el as de guía y −29,3 (−29,1) en el amarre; con voz, −35,5 (−36,4) y −35,9 (−35,7). El filtrado es el mismo: la diferencia queda 54 dB por debajo.

**Los sonidos, medidos (30 nov).** En esos pedazos la previa da −13,4 LUFS con voz y −16,5 sin ella. El ambiente a −24 LUFS queda de 16 a 17 dB bajo la voz, y de 14 a 24 entre 300 Hz y 4 kHz (el viento en los árboles y la mezcla, de 14 a 15: los que rozan el límite de 15 de la música). A −30, 22 a 23 y 20 a 30. El pico de la mezcla sube como mucho 0,8 dB.

**Los sonidos de Sonniss** los bajó Gabriel el 30 nov. Están en `D:\nudos\sonidos\Sonniss` (347 WAV, 7,5 GB), fuera del repositorio, que es público. La licencia (`License - GDC Game Audio.pdf`, ahí mismo) deja usarlos y modificarlos en videos, también comerciales, sin dar crédito; no deja venderlos tal como vienen, no da permiso de redistribuirlos y prohíbe usarlos para entrenar o desarrollar inteligencia artificial. No se pasan por ningún modelo.

La lista de Sonniss (347 sonidos, 122 colecciones), leída el 30 nov: sirven unos 10 o 12. Viento en árboles y en pasto, pájaros de bosque, fogata (3), agua de lago, mosquetón con cuerda de escalar (2), una bolsa de lona y movimiento de tela (2). No trae lona batiendo con el viento ni cuerda que cruje.

### 3. Los materiales y el pasto, en Blender (30 nov)

Con los lotes rescatados del comedor (toldo, árbol, esquina y ojal) y de la cocina (mesa armada, repisa, junta suelta, pie del poste y tazas), sin motor. «Cambia» es la parte del cuadro que se mueve más de 8 de 255, con +0,75 y el color A. El tiempo en 4K es de cada cuadro, con 32 muestras: el menor de cuatro dibujos en dos corridas, una al derecho y otra al revés, sin el primero. Es el menor y no el promedio porque durante las dos T21e corría pruebas en el procesador (de 4:13 a 4:16 y de 4:20 a 4:24). Las diferencias de 0,05 s o menos son ruido.

| Parte | Donde más cambia | Los nueve cuadros, en promedio | 4K, más por cuadro (toldo / mesa) | Baja |
|---|---|---|---|---|
| El pasto y las hojas (Foliage001 y 002, LeafSet013) | 43,5 % (la junta) | 14,3 % | +0,13 / +0,12 s | 14,0 MB |
| Las piedras (Rock061) | 0,6 % | 0,1 % | ruido (−0,01 / +0,05) | 7,2 MB |
| La corteza del poste (Bark014) | 5,7 % (el pie) | 1,1 % | ruido (−0,01 / +0,01) | 10,7 MB |
| La tabla (Wood096) | 2,9 % (las tazas) | 0,4 % | ruido (0,00 / +0,02) | 8,7 MB |
| La tierra removida (Ground103) | 1,6 % | 0,2 % | ruido (0,00 / 0,00) | 11,0 MB |
| El latón / el peltre (physically-based) | 0,4 % / 0,3 % | 0,0 % | ruido | nada |
| Pasto, hojas y piedras, sin bajar nada | 42,6 % | 13,6 % | +0,08 / +0,11 | nada |
| Pasto, hojas y piedras, con las fotos | 43,6 % | 14,4 % | +0,17 / +0,13 | 21,2 MB |
| Todo junto | 47,1 % | 15,9 % | +0,16 / +0,12 | 51,6 MB |

- **Hoy en 4K:** 1,9 s el toldo y 2,15 s la mesa por cuadro; armar el lugar, 4,1 y 1,8 s (con el pasto, hasta 0,3 s más). La memoria de la tarjeta llegó a 6,3 GB de 12, con el escritorio usando 1,7: sobra.
- **Al mirar los primeros cuadros se corrigió:** el pasto salía casi negro a contraluz (ahora su normal va hacia arriba, así que se ilumina como la tierra donde crece y toma su tono); las briznas medían hasta 16 cm y tapaban el palo de abajo (ahora, menos de 10); la corteza tiraba a azul y naranja y la tabla, a rosado con el color A. Son cambios de la prueba, no del código.
- **El pasto oscurece el suelo de cerca** (la junta, −7 de 255; el pie del poste, −6; los demás, 1,5 como mucho) y algunas briznas tapan un pedazo del palo de abajo. Hoy está espeso solo a 1 m de cada punto de `hierba`; aquí va por todo el lugar, ralo y en manchas.
- **No titila más que hoy:** en un movimiento de cámara de 1,5 s a 720p, la segunda diferencia en el tiempo es 15,8 de 255 en la junta (hoy, 20,3) y 7,0 en el toldo (hoy, 6,9). No se midió en 4K ni con el viento: las briznas no se mueven, igual que las de hoy.
- **La huella, en todas:** la del dibujo de «En la práctica» (`armado.CODIGO_PRACTICA`: `render/blender/utileria.py`). El pasto y las piedras suman un archivo nuevo con los puntos, que tiene que entrar en esa lista, y las fotos van a `recursos/` y a `config/recursos.yaml`. **No se vuelve a atar nada:** `nudos/utileria.py`, que está en la huella del motor, no se toca. La apertura, la seguridad, el cierre, el estudio, las fichas y el visor no cambian.

**El código del pasto, las hojas y la tabla (30 nov),** en `claude/campamento-y-materiales`:

- **`nudos/pasto.py`** (nuevo, solo numpy) dice dónde va cada mata y cada hoja: el azar se saca antes de apartar nada, así que quitar un estorbo no mueve a las demás. `render/blender/utileria.py` pone las copias con los nodos de geometría. En el comedor van unas 8 000 matas y en la cocina 4 500, y son las mismas para las dos escenas de la cocina. La semilla es fija. La bermuda de hoy sigue, y se le suman `Foliage001` y `Foliage002`, con las briznas de menos de 10 cm, como en los cuadros que aprobó. Las matas no caen en los mismos puntos que en ellos.
- **El nudo no se tapa.** Alrededor de las cuatro juntas que se atan acostadas (las dos del primer costado y las dos del segundo), el pasto crece solo hasta donde la línea de la cámara más baja no lo alcanza, y debajo de los palos acostados no crece. La mata más cercana queda a 7 cm del amarre y las hojas, a 8; de ahí a 32 cm, las matas miden 4 cm. Es lo único que cambia a la vista de los cuadros que aprobó. El lugar de las juntas está escrito en `pasto.py`, porque Blender no lee las especificaciones, y una prueba lo compara con `practica.armar_mesa`. La línea va a 13° y la cámara más baja de `planos.TOMAS`, a 14,1° (la de la mesa, con las tomas que «más presencia» corrigió el 30 nov): queda un grado.
- **Comprobado, no a ojo:** se proyecta cada vértice de cada brizna (con la bermuda de verdad, leída del glTF, y las cajas de los atlas) en la cámara del video, con sus resortes, de los planos en que la junta está acostada, contra la cuerda de los seis pasos y los dos palos. Da 0 en todos, horizontal y reel, uno de cada tres cuadros; sin el límite, de 1 700 a 5 500 puntos tapan. En los demás planos de los tres pilotos la línea de la cámara al nudo nunca baja de las matas.
- **La tabla** de la repisa lleva `Wood096`, algo más oscura y cálida que la foto.
- **Los recursos:** 15 mapas (22,6 MB) copiados a `recursos/texturas/` de A: (fuera de git): `Foliage001`, `Foliage002` y `LeafSet013` (color, opacidad, aspereza y relieve) y `Wood096` (color, aspereza y altura). La huella de cada uno y la del zip del que salieron están en `config/recursos.yaml`. `preparar` los comprueba como a los demás: en otra computadora, si falta uno, dice de dónde bajarlo.
- **Pruebas:** `tests/test_pasto.py`, 19, en menos de 35 s, con los recursos y sin ellos. De 25 mutaciones, 24 las detecta alguna y la otra es la de control, que no cambia nada. Se tocó una línea de `tests/test_utileria.py` (el texto que dice Blender). Las vecinas (utilería, aspecto, planos, viento) pasan sin las que llaman a Blender. Falta la suite entera.
- **Las huellas:** las del dibujo y del aspecto del campamento, y ninguna del motor (la tabla, en `tasks/historial/campamento.md`).

**El código en Blender (30 nov),** con el color A y al lado de lo aprobado y de los cuadros clave (que son con el pasto de hoy). Los lotes son los de los cuadros clave (`D:\nudos\ensayo-cuadros-clave`), el de la página de los materiales y los de `campamento-blender.html`, con el aspecto de `utileria.aspecto_de` y sin ninguna exposición a mano.

- **Corrió a la primera** y sale como lo aprobado: los nodos, las hojas, la tabla, las copias y el tono.
- **Un defecto, arreglado en la rama (6ecdc16):** en «Atar en el árbol», la lona espera doblada en el suelo (un triángulo de 530 × 265 d, z de 0 a 5 d) y el pasto la atravesaba. Ahora no crece pasto ni caen hojas debajo de la lona doblada, de la pila del tablero ni de los palos que esperan (el travesaño corto también faltaba). Dos pruebas nuevas, y las siete mutaciones probadas las detecta alguna.
- **El círculo pelado se nota:** en la pata y en «por qué», casi todo el primer plano queda sin pasto, con el suelo de hojas a la vista. El nudo queda limpio.
- **La más suave** (no está en la rama): acorta el pasto solo en el pasillo que va de la cuerda a cada cámara, con 16 bolas de 6 d en vez de 3 de 12, y ahí pone matas cortas, más tupidas: a menos de 40 d de una junta hay 1 209 matas en vez de 464. Detrás y a los lados crece entero. Ninguna brizna tapa el nudo (uno de cada cuatro cuadros, horizontal y reels: 0). Las cámaras van escritas en `pasto.py`, como las juntas; si `planos.TOMAS` cambia y una brizna tapa, la prueba avisa.
- **Titilar:** la segunda diferencia en el tiempo, de 255, con la cámara en movimiento, en 720p: la pata 14,2 (hoy), 9,3 (el código) y 10,6 (más suave); el toldo 5,0 en los tres. No titila más que hoy.
- **El tiempo en 4K,** con las mallas incluidas, el menor de ocho dibujos en dos corridas: la pata 2,0 / 2,0 / 2,2 s; la mesa 4,5 / 4,8 / 4,8; el toldo 2,8 / 2,9 / 2,9; la repisa 2,6 / 2,7 / 2,7 (hoy / código / más suave; el reloj da décimas). La memoria de la tarjeta, con el escritorio: 5,2 / 5,3 / 5,3 GB.
- **Guiones:** `D:\nudos\librerias\codigo`: `correr.py` (los lotes y Blender), `mesa_codigo.py`, `suave2.py`, `suave_cuadros.py`, `hoja.py`, `pagina.py` y `ver.py`.

**El pasto más suave, en la rama (30 nov).** Gabriel: «El más suave». Es la versión que vio en `materiales-codigo.html`: el pasto se acorta solo en el pasillo que va de la cuerda a cada cámara que mira una junta acostada, y ahí pone matas cortas y tupidas; detrás y a los lados crece entero. Las 4 509 matas de la cocina pasan a 5 175, y 1 209 quedan a menos de 40 d de una junta (antes, 464). La diferencia con lo que vio es la de las cámaras de la pata, escritas al milímetro con lo que deriva la cámara.

- **Lo que está escrito en `pasto.py`:** las cuatro juntas acostadas, las 16 bolas de 6 d que cubren su cuerda en todos los pasos y sus dos palos, y las cámaras que las miran (cinco de la pata, dos de «por qué», dos del reel, dos del costado y tres de la mesa). Las pruebas las comparan con `practica.armar_mesa`, con la cuerda de cada paso y con las cámaras del video: a 2,5° de acimut, a 0,5° de alto y al 15 % de distancia, y ninguna sobra.
- **Si `planos.TOMAS` cambia y una brizna tapa, se sabe:** una prueba gira una toma al otro lado y otra la baja, y las dos comprobaciones (las briznas y las cámaras) fallan por «por-que». Si cambia sin que nada tape, falla solo la de las cámaras: se pone la cámara nueva en `pasto.py`.
- **Una medida que no era:** a 700 d, con 540 px de alto, un píxel mide 0,8 d y una brizna al lado del nudo parecía taparlo (1 punto de la mesa en un cuadro). A 2160 px, 0 en los 71 cuadros. La prueba de la mesa va a 2160.
- **Pruebas:** 26 en `tests/test_pasto.py`, con y sin los recursos. Las 27 mutaciones probadas las detecta alguna; la de las matas cortas pidió una comprobación más (4412444).
- **Los cuadros para confirmarlo en Blender, con los once de «más presencia»:** del amarre, `pata-1`, `pata-2`, `por-que-1`, `por-que-2`, `costado-1` y `mesa-1` (los que cambian con la versión suave); del as de guía, `atar-2` (la lona doblada en el suelo, el defecto que se arregló) y de la eslinga, `carga-2` (la tabla). Y el reel: un cuadro vertical de `por-que`. El clip: el plano de la pata, de `pata-1` a `pata-2`, 60 cuadros a 30 por segundo, 1280 × 720 y 32 muestras. Son 9 cuadros en 1080p (unos 3 s cada uno) y 1,5 min de clip.

## Las catorce mejoras (propuestas el 30 nov)

**Aprobadas (Gabriel, 30 nov): la 3, la 4, la 5, la 6, la 9 y la 13.** «Del A agreguemos 3, 4, 5, 6. Del B 9 y del C 13». La 3, 4, 5 y 6, después de integrar; la 9, después de los pilotos; la 13, cuando haya ventana. Las demás no entran, y ninguna está probada.

Las pidió Gabriel: «esas son todas las librerias que nos serían utiles? Piensa en posibles mejoras para el proyecto y librerías y bibliotecas». Versión y licencia, miradas en PyPI o en su repositorio el 30 nov. Cada descarga se le pide.

- **A. Después de integrar:** (1) respaldo cifrado fuera de la computadora, con restic (BSD): dónde, lo decide Gabriel; (2) revisar cada video con ffmpeg, ya instalado (`blackdetect`, `freezedetect`, `photosensitivity`, `signalstats`); (3) una prueba propia del estilo de los textos (diminutivos, «así», términos de sección, oraciones largas); (4) los colores para daltónicos, con las matrices de daltonlens (MIT) adaptadas; (5) medir en qué se va el tiempo del motor, con py-spy (MIT), antes de PyPardiso; (6) correr solo las pruebas afectadas, con pytest-testmon (MIT).
- **B. Después de los pilotos:** (7) casos al azar para el motor, con hypothesis (MPL-2); (8) errores puestos a propósito, con cosmic-ray (MIT); (9) que nada tape el nudo en cada toma, con embreex (BSD); (10) capturar las manos de Gabriel atando, con MediaPipe (Apache-2.0); (11) corrector de español, con LanguageTool (LGPL-2.1; pide Java, que no está instalado).
- **C. El sitio:** (12) el nudo en realidad aumentada, con model-viewer (Apache-2.0); (13) accesibilidad, con axe-core (MPL-2).
- **D. Fase 6, con la imprenta:** (14) prueba de color en CMYK, con littlecms2 (ya en Pillow) y pikepdf (MPL-2).

## En qué se va el tiempo del motor (medido, 30 nov)

Con el perfilador de Python, un proceso y otras corridas al lado: los primeros 210 subpasos del as de guía (550 nodos, 1199 iteraciones de Newton, 107 s). Los guiones: `perfil2.py` y `rapida.py`, de la gestora; nada entró al repositorio.

| Qué | s | % |
|---|---|---|
| La varilla (`varilla.py`): flexión 19,6 y memoria 19,1; de ahí, `einsum` es 28,3 | 41,7 | 39 |
| La barrera (`contacto.py`); de ahí, buscar los contactos (`ipctk.build`) es 14,4 | 37,1 | 35 |
| El roce | 6,4 | 6 |
| Resolver el sistema (SuperLU) | 4,8 | 4 |
| La CCD | 4,6 | 4 |
| Lo demás (armar y sumar las matrices) | 12 | 11 |

- **PyPardiso y la matriz de banda casi no ayudan al atar:** resolver es el 4 %. Donde pueden servir es en el toldo, con la lona de 2025 vértices.
- **Las cuentas de la varilla por bloques, sin `einsum`:** el Hessiano pasa de 6,4 a 2,2 ms con 550 nodos. Da lo mismo a 1e-16, no bit a bit.
- **Los contactos se buscan 2820 veces para 1199 iteraciones:** al aceptar un paso se calculan y en la iteración siguiente se vuelven a calcular en el mismo lugar.

## Las ocho mejoras del motor, el render y la voz (propuestas el 30 nov)

**Aprobadas (Gabriel, 30 nov, «Sí, las seis»): la 15, la 16, la 19, la 20, la 21 y la 22.** La 22 ya existía: `voz` y `montaje` revisan cada locución con Qwen3-ASR (`voz.transcribir`, `revisar`). No hay que bajar nada. La 17 y la 18 no entran. La matriz de banda tampoco, y PyPardiso se prueba solo en el toldo («Sí, así», 30 nov).

- **Motor** (15 a 18 cambian la huella de los 36: después de los pilotos en 4K y antes de los otros 33). **15:** la varilla por bloques, código propio (estimado, 24 % menos). **16:** no buscar dos veces los mismos contactos (estimado, 6 % menos; con las mismas entradas, el mismo resultado). **17:** empezar cada subpaso desde donde iba la cuerda (sin medir). **18:** compilar la varilla con Numba (BSD; sin medir).
- **Render.** **19:** medir un cuadro de 4K por fases: la malla, Blender y el PNG. **Hecha** (abajo, «Un cuadro de 4K por fases»). **20:** aplicar el color antes de pasar a 8 bits (medido en un degradado de cielo: el rojo pasa de 86 a 110 niveles y su salto mayor, de 3 a 1). **21:** entregar a YouTube en 10 bits (HEVC o AV1, ya en ffmpeg); hoy va H.264 de 8 bits a 68 Mb/s.
- **Voz. 22:** oír cada locución con un reconocedor local (faster-whisper, MIT) y comparar lo que dice con el guion. El alineador de hoy supone que el texto es el correcto.

## Lo bajado para las mejoras (30 nov, «Sí, bájalos»)

Los cinco archivos, comprobados con su sha256 (PyPI y jsDelivr), en `D:\nudos\librerias\paquetes-30nov` y `D:\nudos\librerias\axe-core-4.14.1`, fuera de git. **En el venv de A:** pytest-testmon 2.4.1, coverage 7.18.0 y py-spy 0.4.4 (`venv-antes.txt` tiene lo que había); la huella del atado no cambió. **Sin instalar:** embreex 4.4.0.post1, hasta después de los pilotos, y axe-core 4.14.1, un archivo suelto que se le da a Edge y no va al sitio. testmon se enciende solo con `--testmon`, y deja `.testmondata` en la raíz: hay que ponerlo en `.gitignore` antes de usarlo. Falta agregarlos a `pyproject.toml` (`[dev]`) al programar la 5 y la 6.

## Las tres skills de Blender que encontró Gabriel (30 nov, leídas sin instalar)

- **ra100/blender-claude-plugin** (la de mcpmarket; MIT, 31 archivos, abril de 2026): referencia de la API de Blender 5.x y 5.1. La mejor de las tres, pero de EEVEE solo trae tres ajustes, que ya usamos. Deja una idea para la 20: guardar el cuadro en EXR de medio punto con DWAA o HTJ2K en lugar de un PNG de 16 bits (sin probar en 5.2).
- **arjun988/blender-skills** (MIT, 94 skills, noviembre de 2026): para juegos y estilos. Su página de EEVEE es de antes de la 4.2 (bloom, reflejos y sombras de contacto que ya no existen). Deja una idea: revisar que los bordes no queden tangentes en el cuadro.
- **kevinbadi/blender-skills** (sin licencia, abril de 2026): videos de productos, con Meshy (sube las fotos a un servicio de pago) y Mixamo. Sin licencia no se copia nada.
- Las tres piden un servidor MCP que corre Python dentro de un Blender abierto. Lo nuestro es con guiones y sin interfaz, para que se repita igual. Recomendación: no instalar ninguna.
- **Mejora 23 (aprobada, «Sí, entra», 30 nov; después de la previa):** que en los cuadros quietos del paso a paso ningún borde de la cuerda quede tangente a otro borde, porque ahí no se lee el cruce. Código propio, con la geometría que ya hay.

## Ponytail (30 nov, leída sin instalar)

dietrichgebert/ponytail 5.3.3 (MIT): no es de Blender; es una manera de programar (el cambio más chico que hace la tarea entera, reusar antes de escribir, una prueba por cada cosa riesgosa), con `/ponytail-review` y `/ponytail-audit`. Como plugin trae tres ganchos con Node, en cada sesión, en cada subagente y en cada mensaje, y un CSV con el costo de cada turno (el envío a una dirección está apagado por omisión). Sus números los midió el autor, con una aplicación web. Recomendación: no instalarla. Lo mismo lo hacen `/code-review` y `/simplify`, que ya están, y borrar o juntar código del motor cambia la huella de los 36: una revisión así va después de los pilotos en 4K, con la 15 y la 16. Su regla de una línea por comentario choca con nuestros comentarios, que llevan lo medido.

## Un cuadro de 4K por fases (la mejora 19, medida el 30 nov, 8:24 a 8:44)

Con el código de `main` (a5b960e), sin cambiarlo, y las piezas de `D:\nudos\cuadros`: 20 cuadros seguidos del paso 4 del as de guía (el estudio) y 20 del viento en el toldo, en 3840 × 2160 y 32 muestras, con 4 procesos para las mallas. El montaje va con voces estimadas, porque las de «En la práctica» cambiaron y no están en el caché. Guiones y registros: `D:\nudos\librerias\cuadro-4k\` (`medir.py` es el reloj dentro de Blender; `real.py`, las dos corridas con el código tal cual; `seccion.md`, esto).

| Segundos por cuadro | Estudio | Toldo |
|---|---|---|
| Preparar la malla en Python, un proceso | 0,35 (265 mil vértices, 26,5 MB) | 1,09 (11 cuerdas, 755 mil vértices, 66,5 MB) |
| Esperarla | 0 (va 48 cuadros adelante) | los 1,09 enteros: se preparan todos antes de abrir Blender, uno por uno |
| Leer el npz y ponerla en Blender | 0,01 + 0,16 | 0,04 + 0,45 |
| Dibujar: lo que no depende del tamaño (evaluar la escena y subirla a la tarjeta) | 0,20 | 1,04 |
| Dibujar: los píxeles, con las 32 muestras | 1,72 | 0,89 |
| Escribir el PNG | 0,23 (sin comprimir, 25 MB) | 0,5 (comprimido, 10 MB) |
| **Un cuadro, con el código tal cual** | **2,33** | **3,1, y 1,09 de preparación** |
| Componerlo, un proceso: leer el PNG, color, viñeta y grano, vidrio y tarjeta, escribir | 0,06 + 0,10 + 0,40 + 0,05 + 0,03 = 0,64 | 0,12 + 0,10 + 0,40 + 0 + 0,03 = 0,65 |
| Componer y FFV1, 4 procesos (a la vez que se dibuja) | 0,26 | 0,28 |
| Dibujar la tarjeta en Edge, un proceso (antes de dibujar) | 0,21 | — |
| Codificar el final, 4 hilos (al terminar) | 0,22 | 0,21 |

- **La tarjeta ociosa** (nvidia-smi cada segundo, bajo el 5 %): en el estudio, el 22 % del rato con los cuadros en marcha y el 33 % con el arranque; en el toldo, el 56 % y el 71 %. Uso medio, 70 y 36 %. Memoria, 4,0 y 5,6 GB.
- **En qué se va:** el estudio, en dibujar los píxeles, y eso no se puede bajar sin cambiar la imagen. El toldo, en todo lo demás: de los 4,2 s por cuadro, los píxeles son 0,9.
- **«Ni un píxel» no se puede comprobar bit a bit:** EEVEE no da lo mismo dos veces. Dos corridas de hoy difieren en 1 de 255 en el 0,07 % de los píxeles del estudio y el 0,08 % del toldo. Las formas de abajo difieren de la de hoy en lo mismo: entre 0,06 y 0,09 %, nunca más de 1. El PNG sin comprimir, BMP, TGA y TIFF sí dan los mismos píxeles, exactos.
- **La preparación llena el disco:** preparar los 2628 cuadros de «En la práctica» del as de guía en 4K deja 175 GB en D: antes de dibujar el primero (unos 87 en la previa). En D: hay 485 GB libres.

**Lo que se puede ahorrar** (el código no está escrito; lo medido es con los guiones):

| | Qué | Estudio | Toldo | Dónde, y qué huella cambia |
|---|---|---|---|---|
| A | Preparar «En la práctica» mientras Blender dibuja, en 4 procesos por tandas. Medido: 0,27 s por cuadro, y 244 de 244 archivos idénticos bit a bit | — | −1,09 | Solo `armado.py`: ninguna |
| B | Dos Blender a la vez | 2,31 → 2,13 | 3,05 → 1,75 | Solo `armado.py`: ninguna. 9,2 GB de los 12 en el toldo |
| C | No hacer esperar a la tarjeta por Edge antes ni por x264 después (que se encadenen con el nudo siguiente) | 1 h por nudo, calculada | | `armado.py` y la cola: ninguna |
| D | TIFF sin comprimir en lugar de PNG: 0,12 s, y se lee igual de rápido | −0,11 | −0,4 | `render/blender/`: la de los dos |
| E | Mover los vértices en lugar de cambiar la malla, cuando las caras son las mismas (en 10 u 11 de las 11 cuerdas) | −0,13 | −0,33 | `render/blender/`: la de los dos |
| F | Un solo render animado en lugar de uno por cuadro: la escena no se evalúa entera cada vez | −0,06 | −0,6 | `render/blender/`: la de los dos |
| | **E y F juntos, sin D, con PNG sin comprimir (medido)** | **2,12** | **1,71; con dos Blender, 1,49** | |

- **No sirven:** `use_persistent_data` (igual), quitar el desenfoque (igual), dos Blender en el estudio con E y F (2,28 contra 2,12: peor que uno solo, porque la tarjeta ya es el límite).
- **Mallas repetidas:** de los 8461 cuadros del estudio y la mesa, 3206 mallas son distintas (en la órbita y en el cierre, una sola); de los 2628 del toldo, 2076. Con E, no volver a ponerlas es casi gratis.

**Cuánto baja** (calculado con lo medido; la mesa al sol no se midió y se cuenta como el estudio):

| | Hoy | A, B y C | Las seis |
|---|---|---|---|
| El 4K del as de guía (11 092 cuadros distintos, sin el reel) | 9,5 h | 6,3 h (−34 %) | 5,8 h (−39 %) |
| Los 36, si todos fueran como él, sin los reels | 14,3 días | 9,4 | 8,7 |
| Su previa en 960 × 540 (no medida: sale de dibujar a 77 × 43) | cerca de 1 h 30 | cerca de 40 min | cerca de 25 min |

El estudio casi no baja (de 2,33 a 2,0 s); «En la práctica», de 4,2 a 1,45. Las cuentas viejas (3,4 s por cuadro y 14 días con los reels) salían de 8 mil cuadros por video: con más presencia son 11 mil.

**Recomendación:** A, B y C primero, porque solo tocan `nudos/armado.py` y no cambian ninguna huella: entran en cualquier momento, también antes de la previa, y A evita los 175 GB. D, E y F cambian la huella de todos los cuadros: antes de la próxima previa, que igual los dibuja de nuevo, o nunca. La 20 (el color antes de 8 bits) se cruza con D: si los cuadros pasan a EXR de media precisión (0,04 s en escribir, 50 MB), D sobra; que se decidan juntas.

## Los seis ahorros, programados (30 nov)

Gabriel: «Se programan a A, B, C, D, E y E» (la segunda E es la F). **Rama `claude/render-rapido`** (sobre `main` 3bf1579): ee55587 (A), e5cdb62 (B), 1024577 (C), 0c3ff4b (D, E y F), 359a1eb, 9c7ae3d, 502d7e7 y acabce5. Archivos: `nudos/armado.py`, `render/blender/seguidos.py` (nuevo), `render/blender/video.py`, `render/blender/utileria.py`, `nudos/tarjetas.py`, una lista de `nudos/video.py`, `docs/comandos.md`, `tests/test_armado.py` (nuevo) y una línea de dos pruebas.

- **A.** Las mallas de «En la práctica» se preparan por tandas de 8 cuadros en todos los procesos del video, mientras Blender dibuja (`armado._dibujar_practica`). A lo más hay 48 cuadros sin dibujar por Blender, unos 4 GB, y cada tanda se borra al dibujarla: los 175 GB ya no existen. **Corrección:** dije que A solo tocaba `armado.py`; también toca `render/blender/utileria.py`, porque Blender tiene que esperar las tandas.
- **B.** Dos Blender a la vez que se reparten los cuadros por tandas (`armado.cuantos_blender`): en «En la práctica» y, en la previa, en todo, si caben en la memoria de la tarjeta y hay 64 cuadros o más. `NUDOS_BLENDERS` dice cuántos. Si uno se cae, el otro sigue y lo que le faltaba se vuelve a dibujar una vez, con uno solo; si no dibujó ninguno, no se insiste. Cada cuadro se escribe con otro nombre y se renombra.
- **C.** Edge dibuja las tarjetas mientras Blender empieza, si todavía no hay tramos (en 4K con tramos hechos, antes, como hoy). x264 va codificando por una tubería los tramos que ya están, con menos prioridad. Con un hilo da el mismo archivo, byte por byte, que uniendo los tramos; con varios, x264 tampoco repite consigo mismo.
- **D, E y F,** en `seguidos.py`: los cuadros en TIFF sin comprimir, la malla que solo mueve sus vértices si tiene las mismas caras, y un solo render animado. Si algo falla en medio del render, Blender se cierra: se traga las fallas de sus `handlers` y seguiría con la escena del cuadro anterior.
- **`escena.py` y `aspecto.py` no se tocaron:** las fichas no se mueven y la referencia no se repite. **Huellas iguales:** `codigo_atar` c5136b35a48689c9, `codigo_practica` 7a957d68bd73fa3d, la del toldo 09a2cbea37e93424 y `CODIGO_FALLAS` 3b1c37d3397fcb26. Cambian, como se esperaba, las de los cuadros: `CODIGO_RENDER` (784847186008a486) y `armado.CODIGO_PRACTICA` (a03ef79245d70074). Une sin conflictos con `main` y con `claude/viento-chicote`.

**La imagen, contra `main`** (166 cuadros en la previa, de los tres pilotos: el paso a paso, los errores, las fallas con cuerpos, la mesa al sol, el toldo, las cuerdas que aparecen, las juntas y la repisa; y 60 en 4K). EEVEE no repite, así que se compara con lo que difieren dos corridas de `main`:

| | `main` contra la rama | `main` contra `main` |
|---|---|---|
| Estudio, previa / 4K | 0,18 / 0,07 % | 0,19 / 0,07 % |
| Mesa al sol, previa / 4K | 0,38 / 0,43 % | 0,46 / 0,42 % |
| Toldo en el viento, previa / 4K | 0,28 / 0,08 % | 0,32 / 0,08 % |
| El toldo cuando aparecen sus cuerdas | 0,25 %, un píxel con 2 | 0,25 %, un píxel con 2 |
| Las juntas del amarre | 0,48 %, hasta 3 | 0,51 %, hasta 3 |

Son los píxeles distintos, casi todos en 1 de 255. El tope de 0,1 % valía solo para el estudio y el toldo en 4K: la mesa y la previa ya pasan de ahí entre dos corridas de hoy.

**Cuánto tarda** (as de guía, 30 nov, 9:45 a 10:21, nadie más en la tarjeta; segundos por cuadro, ya andando):

| | `main` | Rama, un Blender | Rama, dos |
|---|---|---|---|
| 4K, estudio | 2,37 | **2,13** | (2,28, medido en la mañana) |
| 4K, mesa al sol | 1,85 | **1,57** | 1,56 |
| 4K, toldo | 3,12, y 1,95 de preparación | 1,67 | **1,47** |
| Previa, estudio | 0,42 | 0,28 | **0,23** |
| Previa, mesa al sol | 0,38 | 0,22 | **0,17** |
| Previa, toldo | 1,54, y 1,95 de preparación | 0,56 | **0,36** |
| 1080 × 1920, estudio / toldo | — | **0,78** / 0,78 | 0,78 / **0,58** |

Con las voces de verdad (12 848 cuadros en 4K, 6 424 en la previa): **la previa del as de guía pasa de 1 h 44 a unos 25 min,** y su 4K, sin el reel, de 9,7 a 5,6 h (calculado con lo medido; sin las tarjetas ni la voz en la previa). Los 36, si todos fueran como él: de 14,5 a 8,4 días. La memoria de la tarjeta: dos en 4K, 8,9 GB de los 12 (con el escritorio); en la previa, 5,9. La tarjeta ociosa en el toldo de 4K, 9 % del rato.

**Los cuadros del chicote** (con `claude/viento-chicote` en una copia local): 4 antes y 4 ahora en `D:\nudos\previas\chicote\`, en 1080p y con el color, y un acercamiento. En la espera de «ahora» ya cuelgan también los dos anillos de prusik, que antes aparecían de golpe.

**Pruebas:** 54 en `tests/test_armado.py` (las mallas en paralelo, bit a bit; el video entero, el mismo que uniendo los tramos; las caídas; lo que se borra en 4K), y 411 con las vecinas. De 82 errores puestos a propósito, 68 los veía alguna prueba y los otros 14 pidieron pruebas nuevas: hoy se ven los 82. La suite la corre la gestora. Los guiones: `D:\nudos\librerias\render-rapido\` (`medir2.py`, `comparar.py`, `ventana1.sh`, `ventana3.sh`, `mut.py`).

**Lo que encontré aparte** (no toqué nada):
- **Windows pone nuestros procesos en los núcleos lentos.** La i7-14700KF tiene 8 rápidos y 12 lentos, y a un programa sin ventana le da los lentos: preparar un cuadro del toldo tarda 1,85 s; pidiendo la calidad de servicio alta (`SetProcessInformation`, sin la reducción de velocidad) o los núcleos rápidos, 0,93. Pasa con todo lo que corre desde la app: el motor, la suite y las mallas, quizá también Blender. Es una llamada al arrancar cada proceso. Está medido solo en las mallas; falta ver el motor y comprobar que da lo mismo bit a bit en los dos tipos de núcleo.
- **El video de hoy sale sin `color_transfer` ni `color_primaries`** (ffprobe dice «unknown»): los intermedios FFV1 no los llevan y el codificador toma los del cuadro, no los de `COLOR`. Se dejó igual. Ponerlos es agregar dos opciones a la entrada.
- **En el amarre, E casi no ayuda en el paso a paso** (0,61 contra 0,63 s): la cuerda que sale de la mano cambia de caras en cada cuadro.

## Las etiquetas de color del video (30 nov)

Gabriel: «Sí, agrégalas». **Rama `claude/etiquetas-color`** (b3cccec, sobre `main` 2a04d85): `nudos/video.py`, `nudos/armado.py` y `tests/test_armado.py`.

- **Por qué faltaban:** `COLOR` ya estaba en los cinco lugares donde se codifica (el intermedio, el video, la copia del visor y los dos de T18), pero ffmpeg toma la curva y los primarios de los cuadros, que no los traían. Ahora se los pone el último filtro, `setparams` (`video.ETIQUETAS`). El mp4 queda también con su caja `colr`, que hoy no tiene.
- **Con los intermedios de antes** también sale bien, porque al video se las pone el codificador y no el intermedio.
- **Nada se vuelve a hacer:** `COLOR` no cambia, porque está en el sello de los mp4. Iguales a `main`: `codigo_atar` c5136b35a48689c9, `codigo_practica` 7a957d68bd73fa3d, la del toldo 09a2cbea37e93424, `CODIGO_FALLAS` 3b1c37d3397fcb26, `CODIGO_RENDER` 784847186008a486 y `armado.CODIGO_PRACTICA` a03ef79245d70074. La de los tramos no mira la orden de ffmpeg. Por lo mismo, un mp4 ya armado no se arregla al volver a correr el video: para esos, las órdenes de abajo.
- **Pruebas:** 9 nuevas, con ffprobe en cada salida (los intermedios, los cuatro formatos con intermedios sin etiqueta y con la pista pegada, las dos copias del visor y los videos de T18), los mismos píxeles con ellas y sin ellas, y que `COLOR` no cambie. Ocho se vieron fallar sin el arreglo; la novena cuida el sello. 11 errores puestos a propósito, y los 11 se ven. 100 pruebas pasan (`test_armado.py`, `test_color.py`, `test_audio.py` y `test_video.py`).
- **Un mp4 ya hecho, sin codificar.** Son dos órdenes: la primera le pone las etiquetas al video y la segunda, al envase (`colr`), que la primera no escribe.

```
ffmpeg -nostdin -y -loglevel error -i previa.mp4 -map 0 -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 paso.mp4
ffmpeg -nostdin -y -loglevel error -i paso.mp4 -map 0 -c copy -movflags +faststart previa-con-etiquetas.mp4
```

  Comprobado con copias de las seis previas del 29 nov (21 248 cuadros): los mismos cuadros y tiempos (framemd5), el mismo sonido, la misma duración, las etiquetas puestas, `colr` y 19 bytes de más. El guion, que trabaja sobre una copia: `python D:/nudos/librerias/etiquetas/comprobar.py <mp4>`.

## El suelo que se mueve y parpadea (30 nov)

Gabriel, del amarre: «el suelo, la tierra removida y el pasto se mueven y parpadean». Guiones en `D:\nudos\librerias\parpadeo\`. Sin código: es la causa, con medidas, y lo que se va a probar.

**El número** (`medida.py`). La tierra es el plano z = 0 y se sabe la cámara de cada cuadro, así que lo que se mueve la tierra de un cuadro a otro es exacto. A cada cuadro se le restan el anterior y el siguiente, llevados a él: lo que queda no es de la cámara. `nivel` es eso, en niveles de 255 del brillo (la mediana de los pedazos de 24 px del suelo); un ruido parejo de desviación s da s. El grano que se pone al componer es de 1 a 2.

| Plano | Nivel | La cámara mueve el suelo, px por cuadro |
|---|---|---|
| As de guía (aprobado): atar, quieta / tensar, quieta / toldo / lejos, moviéndose | 0,8 a 0,9 / 0,7 a 1,0 / 1,7 a 2,0 / 1,7 a 3,3 | 0,14 / 0,15 / 0,13 / 0,1 a 0,7 |
| El mismo as de guía el 29 nov (sin el pasto ni las hojas de hoy): atar / toldo | 0,3 a 0,4 / 0,4 a 0,7 | 0,14 |
| Amarre: pata / por qué / costado / mesa / carga / lejos | 1,3 a 2,9 / 1,6 a 2,0 / 1,0 a 1,8 / 1,4 a 1,7 / 0,6 / 1,7 a 3,1 | 0,05 a 0,4 / 0,07 / 0,05 / 0,1 / 0,13 / 0,2 a 1,9 |

El amarre no parpadea más que el as de guía por este número, y los dos parpadean de 2 a 4 veces más que el 29 nov. Lo que cambia es que en el amarre la cámara está cerca del suelo, y ahí se ve **moverse**.

**Lo que se encontró: la tierra entera salta en cada cuadro.** Es un solo cuadrado con sus cuatro vértices a 400 000 d (`render/blender/utileria.py`, `tierra`). La tarjeta cuenta en 32 bits, y a esa distancia el paso entre dos números es de 0,03 d: con cada posición de la cámara, el plano cae un poco más acá o más allá y un poco más arriba o más abajo. Las pruebas:

- **La foto del suelo se corre toda junta,** hasta ±0,5 px de un cuadro a otro (`corre.py`, «por qué», a 45 d: 0,54, −0,15, 0,04, −0,30, −0,01, −0,43, −0,08 px…), con la cámara moviéndose 0,07 px. Los palos no se mueven nada (en el mapa de `mapa.py` salen negros). A 45 d son 0,025 d, del tamaño de ese paso. A más de 100 d ya no se nota de lado.
- **También sube y baja:** la tierra removida del poste, que es un cono muy tendido que se mete en el suelo, cambia de tamaño de un cuadro a otro (`tiras.png`): el borde se corre unos 3 d, o sea que el plano se mueve cerca de 0,3 d de alto a 450 d de la cámara (a ojo, en seis cuadros). Lo que está a esa altura (las hojas tiradas, el pie de las matas) aparecería y desaparecería con él.
- **Todo cambia a la vez** (`juntos.py`): en cada pedazo de 96 px, una sola cosa que sube y baja explica del 23 al 39 % de lo que cambia (el ruido daría el 9), y es la misma en el pedazo de al lado (0,97 a 0,99 de parecido; al azar, 0,23). Un ruido de muestreo no hace eso, pero deja sin explicar más de la mitad.
- **Hecho en la computadora** (`precision.py`), con los vértices a 400 000 d da de 0,27 a 0,48 px de temblor en los mismos puntos, y a 20 000 d, 0,04. No simula la tarjeta entera, así que no sirve para la altura.

**Cuánto explica, y lo que no está probado.** Quitando de cada pedazo su corrimiento de lado (`parte.py`), el nivel cerca de la cámara (hasta 60 d) baja de 1,8 a 1,2 en «por qué» y de 3,6 a 3,4 en «pata»; más allá de 100 d, entre 0 y 2 %. O sea: el salto de lado explica que el suelo se vea **moverse** de cerca, y poco del parpadeo. Que el resto (el del pasto, sobre todo) sea la altura del plano es lo más probable por lo de arriba, pero con los cuadros guardados no se puede separar del ruido de EEVEE (sombras con temblor, la transparencia de las hojas, la GI), que con 16 muestras también está. Lo dice la prueba «suelo» en la tarjeta.

**Lo que no es:** ni el render animado ni los dos Blender (con los cuadros guardados de la prueba del render, 0,764 con un render por cuadro, 0,763 con el animado y 0,762 con dos Blender), ni el pasto que se corre (los pedazos a más de 100 d no se corren, 0,01 px). La foto más fina que un píxel es poco probable en lo quieto: con la cámara a 0,07 px por cuadro cambiaría poco de uno a otro, y cambia como ruido nuevo (−0,6 de correlación). Con la cámara en movimiento sí puede pesar. Que la tierra y el suelo se peleen sí es: es el mismo salto.

**En 4K no se va solo.** El salto es de la escena, no del píxel: los mismos 0,025 d son 2 px de 4K. Con los cuadros guardados del viento del as de guía (4K, 32 muestras), vistos al tamaño de la previa y cada 1/30 s, el nivel es 0,44 contra 0,76: el 57 %.

**Cómo se quita (por probar en la tarjeta):** la misma tierra en pedazos: celdas de 25 d hasta 1000 d, y de ahí cada vez más grandes hasta 400 000. Son 11 mil vértices; no debería costar nada ni cambiar el aspecto, porque el plano es el mismo. Es un cambio solo en `tierra`, que mueve la huella de los cuadros de «En la práctica» (los de los tres pilotos se dibujan otra vez) y ninguna del motor. Lo que quede después se prueba encima, una por una y con su costo: más muestras (32, 64, 128), el recorte en lugar de la transparencia con ruido, las sombras (sin temblor, rayos, pasos, sol duro, filtro, resolución, sin la del pasto), los reflejos y la GI, el enfoque, el filtro del píxel, la tierra removida sin detalle fino, el relieve que se apaga lejos y el plano cercano de la cámara. El filtro temporal al componer, solo si nada alcanza.

**Los guiones, listos:** `preparar.py` (ya corrido: nueve tomas, cinco del amarre, dos del as de guía y dos de la eslinga), `probar.py` (dentro de Blender, sin tocar el código), `medir_prueba.py` (el nivel, lo que cuesta cada una por cuadro y cuánto se aparta del aspecto de hoy) y `ventana.sh`. Unos 20 min de tarjeta. La repisa de la eslinga, cuando esté dibujada.

**El límite para los otros 33,** por fijar con la tarjeta: dos números por plano, el nivel del suelo y el salto de la foto (px). Hoy el salto es de 0,3 a 0,5 px de cerca y debería quedar en menos de 0,05.

### En la tarjeta (30 nov, 20:06 a 20:32)

**Era eso, y hay dos defectos que no habíamos visto, de la misma causa.** Con la tierra en pedazos (celdas de 25 d hasta 1000 d y crecientes hasta 400 000; 11 mil vértices), sin cambiar nada más, el nivel (máscara: ninguna; las mismas tomas):

| Toma | Hoy | En pedazos | En pedazos, 32 muestras | 64 | Sin pasto ni hojas (no es una opción: dice de qué es lo que queda) |
|---|---|---|---|---|---|
| Por qué (casi quieta) | 1,84 | **0,99** | 0,74 | 0,50 | 0,22 |
| Pata (0,3 px por cuadro) | 2,64 | **1,86** | | | |
| Costado (casi quieta) | 1,11 | **0,85** | | | |
| Mesa (casi quieta) | 1,39 | **1,17** | 0,88 | 0,61 | 0,33 |
| Lejos (moviéndose, 1,5 px) | 2,83 | 2,79 | 2,45 | 2,28 | 1,97 |
| Toldo del as de guía | 1,68 | 1,68 | 1,23 | 0,84 | 0,38 |
| Repisa de la eslinga | 2,79 | 2,81 | | | |
| Cuánto cuesta un cuadro de la previa (por qué / mesa / toldo), s | 0,28 / 0,47 / 0,91 | igual | 0,39 / 0,68 / 1,01 | 0,71 / 1,07 / 1,33 | |

- **El salto de la foto** (`salto.py`; cuánto se corre de un cuadro a otro la tierra cercana, toda junta, quitando lo parejo): «por qué» de 0,099 a 0,007 px y «pata» de 0,121 a 0,010. En las demás, de 0,014 a 0,019 a menos de 0,010. En 4K, de 0,030 a 0,001 (de px de la previa).
- **Un cuadro roto que no habíamos visto:** en «lejos» del amarre, 3:32,3, por unos 10 a 15 cuadros el suelo entero se vuelve rayas horizontales (nivel 6,9; `lejos-previa.jpg`). En el clip nuevo con la tierra de hoy llega a 9,9; con la tierra en pedazos, 2,1. Es probablemente lo que se veía como «el suelo entero centellea». Con 1566 cuadros barridos (`barrido.py`), es el único del amarre.
- **En el as de guía, que está aprobado:** entre 2:19,3 y 2:20,4 la lona doblada en el suelo desaparece en 9 de 32 cuadros (tapada por el plano; medido en la esquina de abajo a la izquierda) y vuelve a aparecer (`as-picos.jpg`). No lo volví a dibujar con la tierra en pedazos.
- **El aspecto no cambia** (`aspecto.py`): en nueve tomas y en 4K, el brillo se mueve entre −0,20 y +0,05 %, los percentiles del brillo son los mismos, y los pedazos de 16 px de un cuadro difieren 0,03 a 0,30 de 255 en promedio (lo que salta hoy). Cuesta cero: 0,27 contra 0,28 s por cuadro en «por qué» y 2,04 contra 1,94 en 4K, dentro del ruido.

**Lo que queda es el pasto, más fino que un píxel.** En «mesa» quitarlo baja de 1,17 a 0,33; las hojas solas dan 0,42. Encima de la tierra en pedazos se probó, en «mesa» y «por qué»:

- **No cambian nada** (nivel entre 1,10 y 1,25 en «mesa»): el recorte en lugar de la transparencia con ruido, la sombra entera, rayos de sombra 1 y 4, sin temblor (cambia la luz, +2,2 %), sol duro (peor, 1,43), el filtro y la resolución de la sombra, sin sombras (ni las del sol ni ninguna), sin reflejos, sin GI, la GI solo de luz, sin enfoque, el plano cercano, sin relieve (1,11, pero cambia el suelo), la tierra removida sin detalle y el relieve que se apaga lejos. O sea: no es la luz, es la silueta. Con las matas sin luz, 1,14.
- **Lo que sí baja:** 32 muestras (0,88), 64 (0,61), 128 (0,50), y el filtro del píxel a 2,0 (0,90, pero desenfoca todo el cuadro; con 32 muestras, 0,66). Las sombras de las matas no se pudieron separar: `visible_shadow` en el objeto de puntos no llega a las copias, así que esa prueba no midió nada.
- **En 4K con 32 muestras** (visto al tamaño de la previa, cada 1/30 s; entre paréntesis, hoy): por qué 0,35 (0,60), mesa 0,57 (1,31), toldo 0,97 (1,03). Con 64 muestras, 0,28, 0,49 y 0,86, por el doble de tiempo: de 1,8 a 2,1 s a 3,3 a 4,2. **No vale.** El 4K de hoy, sin la tierra en pedazos, también salta.

**Lo que propongo** (para Gabriel, nada programado):

1. **La tierra en pedazos, en `tierra` de `render/blender/utileria.py`.** Cuesta cero y quita el movimiento, los saltos de altura y las rayas. Mueve `armado.CODIGO_PRACTICA` (los cuadros de «En la práctica» de los tres se dibujan otra vez) y ninguna huella del motor.
2. **Las previas, a 32 muestras en «En la práctica»**, como el 4K: así lo que Gabriel juzga es lo que va a ver. Cuesta 0,11 s por cuadro en «por qué», 0,21 en la mesa y 0,10 en el toldo con un Blender: unos 2 a 3 min por previa con dos, calculado. No toca el 4K, que ya va a 32.
3. Nada más: 64 muestras en el 4K cuesta el doble y casi no se nota, y no hace falta un filtro temporal.

**El límite para los otros 33,** por plano: el **salto de la foto** por debajo de 0,02 px de la previa (hoy, de cerca, 0,1; con la tierra en pedazos, 0,01), y el **nivel** con la cámara casi quieta (menos de 0,2 px por cuadro) por debajo de 1,7 en la previa, que es el del toldo del as de guía que aprobó, y de 1,0 en 4K al tamaño de la previa. Con la cámara moviéndose el nivel no sirve para comparar: sin pasto «lejos» ya da 1,97, que es interpolar la foto. Además, **ningún cuadro a más de 2,2 veces la mediana de su plano**: es lo que encontró las rayas. Los tres planos de la eslinga con la cámara casi quieta, en la previa aprobada: 0,9 a 1,4 (repisa, 1,4 a 3,0).

**Los clips** (`D:\nudos\previas\suelo\`), con el color, la viñeta y el grano, 60 cuadros a 30: «por qué» y «mesa» casi quietas y «lejos» moviéndose, antes y ahora, en 1280 × 720 y 32 muestras; y «por qué» en 960 × 540 y 16, antes, ahora y ahora con 32. En «lejos» antes se ven las rayas. La cuerda va quieta en todos (un cuadro del motor), y lo demás es igual.

### Programado (30 nov)

Gabriel: «Sí, los dos». **Rama `claude/suelo`** (sobre `main` d86cf47): `render/blender/utileria.py` (`en_pedazos`, y `tierra` la usa), `nudos/armado.py` (`_muestras_practica`), `tests/test_suelo.py` (nuevo), dos líneas de `tests/test_armado.py`, la ayuda de `--previa` y `docs/comandos.md`. Sin Blender: **falta verla dibujada**. La única diferencia con lo probado en la tarjeta es que la luz de la tierra se calibra ya con los pedazos (en la prueba se calibró con el cuadrado y se cambió después).

- **Huellas iguales a `main`:** `codigo_atar` c5136b35a48689c9, `codigo_practica` 7a957d68bd73fa3d, la del toldo 09a2cbea37e93424, `CODIGO_FALLAS` 3b1c37d3397fcb26 y `CODIGO_RENDER` 784847186008a486. Cambia solo `armado.CODIGO_PRACTICA` (a03ef79245d70074 → 73ea05abb5983685).
- **Los cuadros que se dibujan otra vez** (los nombres con el código de antes y con este, en los tres pilotos y los cuatro formatos): todos los de «En la práctica» y ninguno más; ni un cuadro del paso a paso, de los errores, de la apertura ni quieto cambia de nombre.

| | Previa | Previa del reel | 4K | Reel |
|---|---|---|---|---|
| As de guía | 1296 | 216 | 2592 | 432 |
| Amarre cuadrado | 1565 | 274 | 3131 | 548 |
| Eslinga de andamio | 1264 | 311 | 2527 | 623 |

- **Con el firme y la eslinga:** `claude/viento-firme-codigo` y `claude/eslinga-correcciones` se unen con esta sin conflictos, de a dos y las tres. En las tres juntas (copia local, sin subir) pasan 264 pruebas (`test_suelo`, `test_armado`, `test_firme`, `test_planos`, `test_errores_video`, `test_montaje`) y las huellas son las de arriba. El firme marca los cuadros que cambia en la cámara; como con la tierra se dibujan todos, con las tres juntas se dibuja una sola vez. Lo de la eslinga son cuadros de otros capítulos.
- **Pruebas:** 11 en `tests/test_suelo.py`. Hacen en 32 bits las cuentas de la tarjeta: con el cuadrado de 400 000 d la foto salta más de 0,1 px, y en pedazos, menos de 0,02, en todas las tomas de «En la práctica», del video y del reel. **Una escena nueva de los otros 33 pasa por ahí,** sin Blender. De 19 errores puestos a propósito se ven los 19. Pasan 202 con las vecinas.
- **Lo que cuesta:** los pedazos, nada. Las 32 muestras, de 0,10 a 0,21 s por cuadro de la previa con un Blender: 2 a 3 min por previa con dos, calculado.

**El guion del límite:** `python D:/nudos/librerias/suelo/limite.py <slug> <árbol que la dibujó> <carpeta de la previa>`. Lee los cuadros guardados, sin los objetos del lugar, y da por plano el nivel con la cámara quieta, el salto y los picos; sale con 1 si hay algo que mirar. Con las previas del 30 nov (la tierra de antes): as de guía 104 s, amarre 190 s y eslinga 91 s, un proceso. Ningún plano con suelo pasa, y encuentra las rayas del amarre (212,33 y 212,47 s). El nivel del as de guía aprobado da 1,8 en el toldo y 2,2 en la lona (la lona mueve su sombra sobre el suelo, y el guion no la quita): el límite de 1,7 hay que confirmarlo con las previas nuevas.

**Ponerlo en `calidad`: no conviene ahí.** `calidad` mide sin dibujar, y el nivel y los picos necesitan los cuadros. El salto ya lo cuida `test_suelo.py` sin costo. Lo que sí se puede, sin programar:
- Una orden aparte después de la previa (`python -m nudos suelo <slug>`): unas 140 líneas y 80 de pruebas, de 1,5 a 3 min por previa, ninguna huella.
- En el 4K, los cuadros se borran al componer cada tramo: habría que medir de a tres seguidos, cada 2 s, en `armar_tramos`, antes de borrarlos. Unas 30 líneas en `armado.py` y cerca de 30 s por nudo (estimado, no medido).

## El audio (2 dic)

Gabriel (2 dic): «También hemos dejado muy de lado el audio. Realiza una investigación similar a la que hicimos para las mejoras del campamento y render pero con el audio, a ver si hay alguna manera de hacerlo mejor o que se escuche mejor». Medido en las tres previas nuevas (`build/videos/<slug>/<slug>-previa.mp4` y `-previa-vertical.mp4`), solo con el procesador: nada se bajó, no se usó la tarjeta y no se generó ninguna voz.

### Cómo se midió

- **El video entero:** `ebur128` de ffmpeg y `nudos/sonoridad.py`, por capítulo, con voz y sin ella, y en cada corte.
- **Cada capa por separado:** la voz, la música, los efectos, el foley, el ambiente y el viento, rearmados con el código de `main` desde el caché (el modelo, el atado y las tomas de voz que se usaron, elegidas por su duración en `<slug>-previa.montaje.json`). La mezcla rearmada difiere de la del video entre −28,6 y −32,5 dB, que es lo que agrega el AAC: son las mismas. En el reel del as de guía da −1,8 dB, porque el montaje no anota qué toma usó cada locución del reel; ese reel queda fuera de lo que sigue.
- **El teléfono:** sin nada debajo de 300 Hz ni arriba de 8 kHz, y en mono.
- **La voz hablada media:** el reparto del espectro de Byrne y otros (1994), hombres, en tercios de octava contra el de 500 Hz.

### Cómo suena hoy

| | As de guía | Amarre cuadrado | Eslinga | Reel del amarre | Reel de la eslinga |
|---|---|---|---|---|---|
| Sonoridad del video (LUFS) | −14,3 | −14,4 | −14,2 | −14,5 | −14,2 |
| Pico real antes del AAC (dBTP) | −1,6 | −1,6 | −1,6 | −1,6 | −1,6 |
| La voz sobre la música, mediana (LU) | 23,1 | 22,4 | 22,2 | 21,6 | 21,5 |
| La voz sobre lo demás en el teléfono, el 5 % peor (LU) | 7,6 | 11,5 | **2,6** | 11,8 | **1,9** |
| Las eses, el 1 % más fuerte (dB sobre la voz) | 12,5 | 11,5 | 12,0 | **18,1** | 12,4 |
| El ruido entre palabras (dB) | −58,9 | −60,1 | −59,0 | −56,4 | −57,2 |

- **La sonoridad está donde la pide YouTube.** YouTube baja a unos −14 LUFS lo que pasa de ahí (lo dicen las mediciones de otros: YouTube no lo publica) y pide AAC-LC a 48 kHz, 384 kbps en estéreo ([su ayuda](https://support.google.com/youtube/answer/1722171)). Los videos quedan entre −14,2 y −14,5, con el pico real en −1,4 a −1,5 dBTP después del AAC y un rango de 3,7 a 5,4 LU, que es lo normal en un video hablado. Las dos a cinco décimas que faltan para −14 se las quita el limitador; no se oyen. Ningún capítulo pasa de −11,4 LUFS en 3 s.
- **El AAC a 256 kbps no pierde nada:** ida y vuelta, cada banda queda a 0,1 dB o menos. A 384 kbps no se gana nada medible. El que baja YouTube (unos 128 kbps) quita 3,8 dB arriba de 16 kHz, donde la voz ya no tiene nada.
- **En mono** (el altavoz de muchos teléfonos), la voz, la música, el foley y los efectos bajan lo mismo, y el ambiente, 2 dB más, porque es ancho. Nada se cancela: la correlación entre los dos canales va de 0,97 a 0,99.
- **Los cortes:** los saltos de más de 3 LU entre planos son la voz que entra justo en el corte y, al pasar al cierre, la música que vuelve a subir después de la locución larga de seguridad (de +8 a +13,7 LU). Ningún clic, y el cierre llega a lo mismo que los demás capítulos (de −12,3 a −12,8 LUFS en 3 s). No hay nada que arreglar.
- **La voz:** cada locución está a −16,1 a −16,3 LUFS, y entre palabras queda a −59 dB: está limpia. Las eses son las de Gabriel: en sus grabaciones de `entradas/_voz/grabaciones` el 1 % más fuerte da de 11,5 a 12,4 dB, igual que el clon; `gabriel-estudio.wav` da 22,8. El reel del amarre tiene una toma con más eses (18,1).
- **El color de la voz:** tiene un abultamiento alrededor de 500 Hz (250 Hz y 1 kHz quedan de 2,6 a 5,3 dB bajo la voz media) y 4 a 6 dB menos arriba de 4 kHz. Sus grabaciones tienen el mismo abultamiento: es su voz. Lo que el clon sí pierde es el aire de `gabriel-estudio.wav`: de 8 a 11 kHz queda 5,5 dB más abajo que esa grabación (contra lo de 200 Hz a 4 kHz).
- **La música baja mucho y seguido.** La regla de `mezcla.py` (`SEPARACION` 15 + `MARGEN` 1 bajo la voz, contra la música más fuerte de cada frase) la deja a 22 o 23 LU bajo la voz mientras hablo: baja 16,5 dB en cada frase (15,5 en la eslinga) y vuelve a subir unas 7 veces por minuto. Un artículo que aparece en las búsquedas da 10 LU entre un comentario y la música; no confirmé que venga de la EBU. Entre frases la música queda a 6 LU bajo la voz, como se diseñó.
- **El roce de la cuerda tapa la voz en la eslinga.** En el teléfono, el foley llega a 2 LU de la voz en 11,8 de los 96,5 s con voz (en los pasos y los errores: de 42 a 58 s y de 88 a 101 s); en el as de guía, 2,6 s de 102. El foley de la eslinga es el más fuerte de los tres (−23,7 LUFS, contra −27,1 y −29,6).

### Las variantes, medidas

Cada una cambia una sola cosa de la mezcla de hoy, y se compara a la misma sonoridad. En el as de guía y, la de la cuerda, en la eslinga.

| Variante | Qué cambia | Lo medido |
|---|---|---|
| `foley-bajo-voz` | El roce y el crujido bajan mientras hablo, hasta quedar 10 LU bajo cada frase (`ganancia_bajo_voz`, la misma de la música) | Eslinga, la voz sobre lo demás en el teléfono, el 5 % peor: de 2,6 a **10,6 LU**. Lo demás, igual |
| `musica-10` | `SEPARACION` de 15 a 10 | La música baja 11,5 dB en cada frase en lugar de 16,5 (eslinga: 10,5 en lugar de 15,5) y queda a 18 LU bajo la voz en lugar de 23 (el 5 % más cerca, a 14 en lugar de 19) |
| `sin-eses` | Un de-esser propio, de banda partida (`eses.py`): donde lo de 5 a 10 kHz pasa a lo de 200 Hz a 4 kHz por más de 3 dB, baja lo de arriba de 4,5 kHz, hasta 6 dB | El 1 % de eses más fuertes, de 12,5 a **7,4 dB**; la más fuerte, 5,3 dB menos; el 90 % no cambia. En el reel del amarre, de 18,1 a 12,7. A cambio, la voz media pierde 2,7 dB en 8 kHz |
| `voz-pareja` | Un compresor suave (2:1 desde −24 dB, ataque de 10 ms) | Lo fuerte contra lo débil dentro de cada locución, de 11,1 a 8,9 LU; lo de 4 a 8 kHz (las consonantes) sube de 2,6 a 3,7 dB. No arregla lo de la cuerda (2,8) |
| `rampa-lenta` | La música baja y sube en 0,6 s en lugar de 0,2 (`RAMPA`) | Sube y baja 5,6 veces por minuto en lugar de 7,3; baja lo mismo. `RAMPA` también da las rampas del ambiente y del viento |
| `voz-aire` | La voz con 3 dB más arriba de 6 kHz | En 8 kHz, de −4,5 a −2,6 dB, hacia `gabriel-estudio.wav`; las eses suben de 12,5 a 13,9 |
| `voz-clara` | La voz con 3 dB menos alrededor de 500 Hz | El reparto queda a 2 dB de la voz media, pero en el teléfono la voz pierde 0,6 LU sobre la música y se aleja de su voz. **No va a los pares** |

**El deesser de ffmpeg no sirve:** con `i=0.5` el 1 % más fuerte pasa de 12,5 a 12,2 dB, y con `i=1` no cambia nada. Por eso el de-esser es propio, con scipy, en unas 25 líneas.

### Lo que se buscó y no hace falta

Versión y licencia, miradas en su repositorio, en PyPI o en Hugging Face el 2 dic. Nada se bajó.

- **Limpiar la voz:** DeepFilterNet3 (MIT o Apache-2.0, unos 8 MB, a 48 kHz), Resemble Enhance (MIT; el tamaño no lo confirmé) y MossFormer2_SE_48K de ClearerVoice-Studio (Apache-2.0). La voz ya está a −59 dB de ruido, y Sidon ya la restaura: no ganan nada.
- **La sonoridad:** el `loudnorm` de ffmpeg en dos pasadas y pyloudnorm 0.2.0 (MIT) hacen lo que ya hace `nudos/sonoridad.py` (BS.1770, a −14 LUFS y −1,5 dBTP). `loudnorm` puede pasar a modo dinámico y cambiar la forma de la mezcla.
- **Los efectos:** pedalboard es GPL-3.0, y lo que haría se hace con scipy. noisereduce: no confirmé su licencia, y no hay ruido que quitar.
- **El modelo de voz:** Qwen3-TTS sigue en la versión del 22 de enero de 2026 (Apache-2.0), y Sidon, en la 0.1. Hay otros que clonan en español (Chatterbox, MIT; IndexTTS 2.5 y CosyVoice2, sin licencia confirmada), pero cambiar de modelo cambia la voz de Gabriel, pide la tarjeta y una descarga, y no hay nada medido que lo justifique.
- **La sala, la separación y el AAC:** la voz ya va un 3 % a la sala chica; separar no hace falta, porque las capas existen por separado; y el AAC a 256 kbps queda igual.

### Los pares a ciegas

En `D:\nudos\audio\pares\` (fuera de git; llevan su voz clonada y el ambiente de Sonniss, y no van a ninguna página): seis carpetas con `A.m4a` y `B.m4a`, el mismo trozo de 19 a 26 s, uno con la mezcla de hoy y otro con un cambio, sorteados, a la misma sonoridad y en AAC a 256 kbps como el video. `LEEME.txt` dice qué escuchar en cada uno. La clave está aparte, en `D:\nudos\audio\clave-de-los-pares.json`, y no se mira hasta que Gabriel elija. Conviene oírlos en el teléfono.

### La propuesta (para Gabriel, de a una)

1. **El roce de la cuerda, bajo la voz** (par `1-cuerda`). Lo recomiendo: es lo único que tapa la voz, y en el teléfono pasa de 2,6 a 10,6 LU. Unas 5 líneas en `mezcla.pista` y su prueba; no toca el motor.
2. **La música más presente** (par `2-musica`): baja 11,5 dB en cada frase en lugar de 16,5. De gusto; lo recomiendo si al oírlo no tapa la voz. Una constante.
3. **Las eses** (par `3-eses`). Lo recomiendo, sobre todo por los reels, que se oyen en el teléfono: baja el 1 % más fuerte en 5 dB sin tocar el resto. Unas 25 líneas en `mezcla.py` y su prueba.
4. **La voz más pareja** (par `4-pareja`): el final de cada frase se oye más. De gusto. Unas 20 líneas.
5. **La subida más lenta** (par `5-subida`): la música sube y baja menos seguido. De gusto; si entra la 2, cuenta menos. Una constante.
6. **El aire de la voz** (par `6-aire`): más cerca de su grabación de estudio, con más eses. De gusto; si entra, va con la 3.
7. **Lo que no cambia:** la sonoridad, el pico, el AAC a 256 kbps, los cortes, el mono, los modelos de limpieza, `loudnorm`, pyloudnorm, pedalboard y el modelo de voz. Está medido y está bien.

Las que entren se programan juntas, con un par final de la mezcla de hoy contra la nueva. Cambian el audio de todos los videos, no las imágenes: las previas se rearman con la mezcla nueva.

### Lo que eligió Gabriel (2 dic, a ciegas)

La gestora abrió la clave después de las seis respuestas. **Entran la 1 y la 5;** las demás no.

| Par | Lo que dijo | Era | Entra |
|---|---|---|---|
| `1-cuerda` | «B» | El cambio | Sí |
| `2-musica` | «No noto diferencia» | — | No |
| `3-eses` | «La B» | La de hoy | No |
| `4-pareja` | «La B» | La de hoy | No |
| `5-subida` | «B» | El cambio | Sí |
| `6-aire` | «Si me gusto este arreglo», y después «B» | La de hoy | No |

### Programado (2 dic)

En `claude/audio-mezcla`, sobre `main`:
- **El roce, el crujido y los tacs, bajo la voz** (`mezcla.pista`): el bus del foley, con su sala, baja con `ganancia_bajo_voz`, como la música, hasta quedar `SEPARACION_FOLEY` (10 dB) bajo cada frase. Sin voz no cambia nada.
- **La música sube en 0,6 s** (`mezcla.RAMPA`, antes 0,2).
- **El ambiente y el viento, como estaban:** tomaban la rampa de la música. Con 0,6, el ambiente bajaría solo 4,4 dB de los 6 al empezar cada frase (medido en las pistas del as de guía), porque su rampa va centrada en el borde de la frase: sonaría 1,5 dB más fuerte justo cuando entra la voz. Por eso tienen la suya, `ambiente.RAMPA` = 0,2, que también usa `rafagas.py`.
- **Las pruebas:** `test_el_foley_queda_10_db_bajo_la_voz` (`test_mezcla.py`), `test_la_musica_vuelve_a_subir_despacio` (`test_musica.py`) y `test_cuando_entra_la_voz_ya_bajo_del_todo` (`test_ambiente.py`). Con `test_mezcla`, `test_musica`, `test_ambiente`, `test_rafagas` y `test_audio`, pasan 91. Cada una de las tres falla si se deshace su cambio. La suite entera la corre la gestora.
- **El 4K ya armado se queda con la imagen:** `python -m nudos video` (`armado.hacer`) se salta la imagen si su sello no cambió (los tramos FFV1 se guardan), y en cada corrida rehace la pista con el código de hoy y la pega. Basta con volver a correrla: no se dibuja nada. La firma que mira solo `nudos/audio.py` es la de `video_pasos` (los videos de T18), que no se usa aquí. Lo asegura `test_el_audio_se_vuelve_a_pegar_aunque_la_imagen_ya_este_armada` (`test_armado.py`), que falla si alguien pone una puerta antes de `MZ.pegar`. Al volver a correrla también se rehace la copia del visor.
- **La música, más baja:** con la subida lenta no alcanza a volver entre frases cercanas. En el trozo del par 5 (as de guía, de 40,5 a 66,5 s) queda a −26,9 LUFS en lugar de −20,8, y en todo el video, 3,4 LU más abajo; en el cierre, donde suena sola, casi igual (−14,1 en lugar de −13,7). Es lo que se oyó en el par 5, que Gabriel eligió. Bajo la voz queda igual: 23 LU de mediana.

### Medido con el código nuevo (2 dic)

Las pistas de los tres pilotos, rearmadas con `claude/audio-mezcla` desde el caché, sin dibujar (`pistas.py` con `PISTAS_SALE=D:/nudos/audio/pistas-nuevas`), contra las de `main`. Cada capa, en la mezcla, con la ganancia del máster:

| | As de guía | Eslinga | Amarre |
|---|---|---|---|
| El video (LUFS) | −14,34 → −14,31 | −14,24 → −14,24 | −14,36 → −14,29 |
| El foley (LUFS) | −23,3 → −26,2 | −20,2 → −24,9 | −26,0 → −29,4 |
| La voz sobre lo demás en el teléfono, el 5 % peor (LU) | 7,6 → **13,3** | 2,6 → **10,7** | 11,5 → **13,6** |
| La música (LUFS) | −20,8 → −24,2 | −22,4 → −25,3 | −23,1 → −26,3 |
| La voz sobre la música, mediana (LU) | 23,1 → 23,1 | 22,2 → 22,3 | 22,4 → 22,4 |
| El ambiente (LUFS) | −32,68 → −32,74 | −33,77 → −33,78 | −33,10 → −33,19 |
| El viento (LUFS) | −31,27 → −31,26 | — | — |

El ambiente y el viento no cambian (menos de una décima); el pico sigue en −1,6 dBTP antes del AAC.

### El par final

En `D:\nudos\audio\par-final\` (fuera de git, como los otros): tres carpetas con `A.m4a` y `B.m4a`, un trozo de cada piloto con la mezcla de `main` y con la nueva, a la misma sonoridad y en AAC a 256 kbps: el as de guía de 140 a 165 s («En la práctica», con el ambiente, el viento y la cuerda), la eslinga de 41 a 60 s y el amarre de 79 a 99 s. `LEEME.txt` dice qué escuchar. La clave, aparte: `D:\nudos\audio\clave-par-final.json`. Lo arma `par_final.py`.

### Archivos y órdenes del audio

En `D:\nudos\audio\guiones`, con el venv de A: y `PYTHONUTF8=1`, solo el procesador. Leen el caché de la app (`%LOCALAPPDATA%` virtualizado: la ruta está en `pistas.py`) y bloquean el motor, Blender, la voz y el reconocedor.
- `medir.py`: cada previa entera (ffmpeg `ebur128` y lo propio), en `medidas/hoy.json`.
- `pistas.py [slug ...]`: cada capa por separado, en `pistas/<slug>-<formato>/` (WAV de 32 bits y `pista.json`). Unos 2 min por nudo.
- `analizar.py [carpeta ...]`: lo de arriba, en `medidas/pistas.json`. `sib.py`, `ltass.py` y `agudos.py`: lo mismo de una grabación suelta, que no sale de la máquina. `aac.py`: el AAC.
- `variantes.py <slug> [variante ...]`: cada variante, medida, en `variantes/<slug>/`. `eses.py`: el de-esser. `pares.py`: los pares.

## Las mejoras 20 y 21, a ciegas (2 dic)

La gestora (2 dic): la prueba a ciegas de la 20 (el color antes de pasar a 8 bits) y la 21 (entregar a YouTube en 10 bits), que Gabriel tiene que ver antes del 4K, con los cuadros guardados, sin dibujar nada, solo con el procesador.

### Con qué se pudo

- **Los cuadros de la previa están en 8 bits:** Blender los guarda así, después de su AgX y con su tramado (`dither_intensity` 1). La 20 necesita el cuadro antes de los 8 bits. El único guardado así es uno del estudio en 4K (el paso 4 del as de guía, en EXR de media precisión, de la mejora 19: `D:\nudos\librerias\cuadro-4k\sal-r-est1-0`). La 20 se prueba solo ahí. Para probarla en el campamento habría que dibujar unos cinco cuadros en EXR (unos minutos de tarjeta); no se hizo.
- **El AgX de Blender, en numpy** (`agx.py`, desde `config.ocio` y `AgX_Base_sRGB.cube` de Blender 5.2): sobre el EXR da el PNG de Blender con 0,0 niveles de diferencia media y 0,36 en valor absoluto, que es su tramado.
- **La 21** se prueba en el estudio en 4K y en el campamento, con los cuadros de la previa de anoche (960 × 540): 30 cuadros seguidos, compuestos como hoy, en H.264 de 8 bits y en HEVC (x265) de 10 bits, al mismo peso por píxel que los 68 Mb/s del 4K.
- **Lo que ve quien mira en YouTube:** según su ayuda, YouTube lleva los videos SDR a BT.709 de 8 bits ([su ayuda](https://support.google.com/youtube/answer/1722171)). Se simuló con VP9 de 8 bits a 18 Mb/s en 4K (1,1 en la previa). Es una aproximación: el codificador de YouTube no se conoce.
- **La medida:** el error de bandas, en niveles (RMS): cuánto se aparta lo suave de la imagen (desenfocada 3 px, sin el grano) de la ideal, toda en coma flotante y sin redondear. Menos de un nivel no se ve.

### Lo medido

| Estudio en 4K | El video (68 Mb/s) | Después de YouTube | MB por segundo |
|---|---|---|---|
| Hoy (H.264 de 8 bits) | 0,58 | 0,68 | 11,6 |
| La 20 | 0,50 | 0,65 | 11,5 |
| La 21 (HEVC de 10 bits) | 0,61 | 0,73 | 8,2 |
| Las dos | **0,32** | 0,56 | 8,3 |

Antes de codificar, el cuadro compuesto de hoy se aparta 0,13 niveles, y el de la 20, 0,03: el tramado de Blender y el grano del video ya tapan casi todo.

| Campamento (previa) | Hoy | La 21 | Hoy, después de YouTube | La 21, después de YouTube |
|---|---|---|---|---|
| El cielo (as de guía, 2:23) | 0,68 | 0,53 | 0,91 | 0,91 |
| La lona (2:39) | 0,76 | 0,49 | 0,86 | 0,89 |
| Las sombras en el pasto (2:42) | 0,78 | 0,59 | 0,95 | 0,93 |
| El cielo del cierre (amarre, 3:17) | 0,74 | 0,57 | 0,87 | 0,87 |

- **En el video que subimos no hay bandas,** en ninguna de las cuatro: el fondo del estudio, con el contraste por diez, es grano parejo. La 21 sola no mejora el estudio, porque el cuadro ya llega en 8 bits; las dos juntas sí, pero por debajo de un nivel.
- **Las bandas aparecen después de YouTube, en las cuatro por igual:** al recodificar se pierde el grano, y lo que queda se escalona. Ni la 20 ni la 21 lo evitan: después de YouTube, la 21 sola da lo mismo que hoy, y las dos juntas bajan de 0,68 a 0,56.

### Los pares

En `D:\nudos\previas\render-20-21`, como los de la 28: `prueba-01-a.png` y `-b.png` a tamaño real (960 × 720 del 4K, o el cuadro entero de la previa), `prueba-01-los-dos.png`, `hoja.jpg` con todos y `LEEME.txt`. Son diez: dos de la 20, tres de la 21 (uno en el estudio y dos en el campamento), uno de las dos, uno de las dos después de YouTube y uno de la 21 después de YouTube; y dos de control, iguales. En `videos/`, los clips de dos pares, con la misma letra; el códec se ve en las propiedades del archivo, así que esos se miran sin abrirlas. La clave, aparte: `D:\nudos\render2021\clave-ciegas.json`, que no se abre hasta que Gabriel conteste. Llevan texturas del campamento: no van a ninguna página.

**El reproductor:** esta pantalla trabaja en 8 bits por canal (Windows da 32 bits por píxel en la RTX 4070). El Reproductor multimedia de Windows, con las extensiones HEVC 2.5.48 y AV1 2.0.35 instaladas, abre los clips de 10 bits, pero los muestra en 8. Por eso cada lado de los pares está decodificado a 16 bits y llevado a 8 con el mismo ruido, como lo hace mpv en una pantalla de 8 bits (mpv no está instalado). Para ver 10 bits de verdad harían falta un monitor y el panel de NVIDIA en 10 bits por canal; no lo comprobé.

### Lo que vio Gabriel (2 dic)

**«Ninguno»:** no vio diferencia en ninguno de los diez pares. Ni la 20 ni la 21 se aplican antes del 4K. La clave, abierta después de su respuesta:

| Prueba | Qué era | Dónde | Hoy | Con el cambio |
|---|---|---|---|---|
| 01 | La 20 y la 21 | Estudio, el piso abajo a la derecha (4K) | B | A |
| 02 | La 21, después de YouTube | Campamento, el cielo del cierre (amarre, 3:17) | A | B |
| 03 | Control | Campamento, las sombras en el pasto (as de guía, 2:42) | A y B | — |
| 04 | La 20 | Estudio, la sombra de la cuerda en la mesa (4K) | B | A |
| 05 | La 21 | Campamento, el cielo detrás de los árboles (as de guía, 2:23) | A | B |
| 06 | La 20 y la 21, después de YouTube | Estudio, el fondo a la izquierda (4K) | B | A |
| 07 | La 20 | Estudio, el fondo a la izquierda (4K) | A | B |
| 08 | La 21 | Estudio, el fondo arriba a la derecha (4K) | A | B |
| 09 | Control | Estudio, el piso abajo a la derecha (4K) | A y B | — |
| 10 | La 21 | Campamento, la lona (as de guía, 2:39) | A | B |

Lo que no se vio es lo que dice lo medido: todo queda por debajo de un nivel. Los clips de `videos/` son los de las pruebas 01 y 05.

### La recomendación

Ninguna de las dos antes del 4K, salvo que Gabriel vea la diferencia en los pares (no la vio). En el video que subimos no hay bandas que quitar, y lo que ve quien mira en YouTube lo decide la recodificación de YouTube, en 8 bits y sin el grano. La 20 pide guardar cada cuadro en EXR (unos 50 MB por cuadro de 4K y 0,04 s en escribirlo, medido en la 19), componer en coma flotante y volver a dibujar todos los cuadros; la 21 solo cambia el codificador final. Si las bandas de YouTube preocupan, lo que podría cambiarlas es el grano (uno que sobreviva a la recodificación), no la 20 ni la 21; eso sería otra prueba.

### Archivos y órdenes

En `D:\nudos\render2021\guiones`, con el venv de A:, `PYTHONUTF8=1` y prioridad baja; solo el procesador. `agx.py` (el AgX y un lector de EXR sin comprimir), `cadena.py` (hoy, la 20, la 21, el «reproductor» y la medida), `cuadros.py <slug>` (qué cuadro guardado va en cada momento, desde el montaje del caché), `hoja_cuadros.py`, `estudio.py` (unos 5 min), `campamento.py` (medio minuto) y `pares.py`.
