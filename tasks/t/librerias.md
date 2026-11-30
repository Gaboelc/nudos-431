# Pruebas de librerías

## Objetivo

Probar librerías de terceros que podrían mejorar los videos, el motor y el visor, y que Gabriel decida con algo que ver u oír cuáles entran. Gabriel (30 nov): «me gustaría incluir la prueba de LibuIPC a ver si sirve, hacer la prueba de LUTS, prueba con ambient CG, prueba con Physically-based, prueba de fastnoiseLite y prueba de n8ao», y «podemos hacer una prueba con Sonniss a ver que tal».

Ninguna entra al proyecto con la prueba: lo que se baja va en D:, en entornos aparte, y nada toca el venv de A:, `recursos/`, `config/recursos.yaml` ni el código.

## Estado

Sin empezar. Lo que decidió Gabriel el 30 nov, y quién prueba cada cosa:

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

- Empieza por lo que no usa la tarjeta: los LUTs y n8ao. Lo que dibuja en Blender (ambientCG, physically-based y los nodos) se prepara y espera una ventana.
- Cada prueba termina en algo que Gabriel mire u oiga, con lo de hoy al lado y a ciegas cuando sea de gusto.

## Qué falta

1. La página de LUTs.
2. n8ao en el visor.
3. physically-based y ambientCG, con los nodos de Blender, en unos cuadros.
4. Los sonidos de Sonniss, cuando Gabriel los baje.
5. Lo de la sesión del viento está en `tasks/t/viento.md`.

## Qué espera a Gabriel

- Elegir, cuando estén las páginas.

## Archivos y órdenes

- Los cuadros del video: `D:\nudos\cuadros\<slug>\` y las previas de `D:\nudos\previas\29-nov\`.
- El color: `nudos/aspecto.py` (`VISTA`), `nudos/armado.py` (la composición) y `nudos/tarjetas.py`.
- El visor: `sitio/fisico.js`, `sitio/visor.js` y `sitio/vendor/` (three.js 0.160.0).
- La utilería: `nudos/utileria.py`, `render/blender/utileria.py` y `config/recursos.yaml`.

## Diseño

Lo propone la sesión.

## Lo medido

**Los sonidos de Sonniss** los bajó Gabriel el 30 nov, a `sonido/Sonniss/` de A: (347 WAV, 7,5 GB). Está dentro del repositorio, que es público: va excluida en `.git/info/exclude`. La licencia (`License - GDC Game Audio.pdf`, ahí mismo) deja usarlos y modificarlos en videos, también comerciales, sin dar crédito; no deja venderlos tal como vienen, no da permiso de redistribuirlos y prohíbe usarlos para entrenar o desarrollar inteligencia artificial. No se pasan por ningún modelo.

La lista de Sonniss (347 sonidos, 122 colecciones), leída el 30 nov: sirven unos 10 o 12. Viento en árboles y en pasto, pájaros de bosque, fogata (3), agua de lago, mosquetón con cuerda de escalar (2), una bolsa de lona y movimiento de tela (2). No trae lona batiendo con el viento ni cuerda que cruje.
