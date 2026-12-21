# La fila de Gabriel

Lo que espera de Gabriel, en orden: qué tiene que ver o hacer, dónde está y qué destraba. Lo edita solo la gestora. Con más de 5 pendientes en «Ahora», la gestora no abre sesiones nuevas y se lo dice.

## Ahora

- **La escena de la margarita en el tendedero largo** (21 dic, de las escenas; **espera**: usa un atado de antes del 15 dic, el atado vuelve a atar la margarita y la previa se rehace): `D:/nudos/escenas-33/tendedero-previa-1.mp4` (27 s) y la tira de 7 momentos `tendedero-tira-1.png` (ba51f41, `claude/escenas-33-549ea1`). Los 6 pasos en medio del tendedero, con los dos lados que se templan mientras se ata; «tensar» en los árboles, sin que el nudo se corra; después la ropa, una prenda cada 1,6 s (toalla, camisa, pañoleta y dos medias), y el tendedero baja con su peso hasta la comba del lugar. Sin fallas; la escena agrega a lo más 13° de doblez. En la previa la ropa son cajas (con Blender va la del lugar). El tendedero no pasa por el motor: su comba sale del largo y del peso, sin rebote; si se quiere el rebote, se agrega. La vuelta del lugar en cada árbol se redondea en 3 d (antes doblaba en seco, a 90°). Recomendación de la sesión y de la gestora: aprobarla así.
- **La ficha del prusik: explicar los números** (21 dic, del prusik; preguntada): «Cómo leer las imágenes» explica el ámbar y no los números. Agregar, solo en esta ficha: «Los números son las vueltas, en el orden en que las das.». Recomendación de la sesión y de la gestora: sí. El borrador: `D:/nudos/prusik/filtro-1/prusik-ficha-girada-borrador.pdf` (122fac9).
- **El simple en el ojal, con las dos cámaras nuevas** (21 dic, de las escenas): `D:/nudos/escenas-33/ojal-previa-4.mp4` (31 s), `ojal-tira-4.png` y `ojal-contra-ficha-4.png`. Mientras se ata se ve desde arriba, como en la ficha, y al final la lona se ve durante todo el plano, con el viento. Lo demás no cambia. Recomendación: aprobarla.
- **El prusik: la voz nueva** (21 dic, después): los pasos 1 a 4 y la verificación, en `specs/prusik.yaml` de `claude/prusik-38d3b2` (122fac9), y en «En la práctica», «tres vueltas a cada lado» en vez de «tres vueltas arriba y tres abajo». Recomendación: aprobarla, para que diga lo mismo que la ficha.
- **El amarre redondo: qué toma se usa mientras el asta se para** (21 dic, de las escenas; **espera** su previa): la toma aprobada, «amarres», mira solo los dos amarres, y ahí no se ven los vientos que se arrastran ni las estacas. A: una toma nueva de lejos, «asta-se-para», con el asta entera y las tres estacas. B: dejar «amarres»; los vientos se atan fuera del cuadro. Recomendación de la sesión y de la gestora: A, porque sin ella no se ve lo que eligió («A, atados arriba»). La previa se hace con A (22a4db3); los planos no cambian hasta que conteste.
- **Los vientos del asta, arqueados** (21 dic, de las escenas; con la previa del asta): en el lugar aprobado cuelgan unos 41 d, como flojos; en el amarre redondo ya van derechos, y en las otras escenas del asta (el ocho, el nudo aguja, la cornamusa) se verían arqueados. ¿Se enderezan en `lugares.py`? Recomendación de la gestora: sí, un viento que sostiene un asta va tenso. Falta su imagen.
- **Las previas que vayan llegando**, una a la vez (21 dic): del atado, el paso 3 del fugitivo con la cola en U y el paso 2 del tensor ajustable sin las ondas; de no-atan, el ocho doble y el refuerzo de cabo más apretado; de las escenas, el tensor ajustable en su estaca, el simple en el ojal y el ocho en la roldana, y las que cambien con los atados nuevos (la linterna, el saco); del prusik, la hoja nueva para otro filtro 1.
- **La mariposa, la silla de bombero, el arnés y el as de guía español:** no hay cruces que cambiar (21 dic): sus especificaciones están bien y la falla es de la guía «firme»; no-atan la arregla en `nudos/animar.py`, con una guía propia que solo entra cuando la de hoy falla.
- **Los videos en 4K:** no se corren hasta que estén las previas de los 36 y T19 («Entonces si no son el video final para que lo voy a correr?», 10 dic); `D:/nudos/render-4k.ps1` se pone al día antes.

Para hacer él, cuanto antes (21 dic, para no esperar a la imprenta al final):
- Preguntarle a la imprenta el sangrado, el perfil de color y el formato del archivo (D8, antes de T13): el mensaje (`mensaje.txt`, se lo mandé el 21 dic; falta poner cuántos ejemplares) y dos PDF de muestra, en `D:/nudos/imprenta`.

## Cuando estén

- **La promoción pagada en YouTube** (`tasks/t/youtube.md`, «La promoción pagada»): con 5 a 10 videos y la prueba A/B del as de guía terminada, una prueba de $100 ($50 el mejor largo y $50 su short, 7 días, crecimiento del público, español). Lo decide y lo paga él.
- Los tres pilotos en 4K y en vertical.

## Puede esperar

Gabriel (29 nov): «está bien».

- **La utilería** (`tasks/t/t22c.md`): las descargas de los demás lugares, y el emblema de la pañoleta (el bordado, la flor de lis con el 431, o el logo del libro).
- **El paso de preparar del ocho** (abierto desde la tanda 1).
- **Si el visor anima los pasos en 3D** (`tasks/t/t24.md`).
- **Antes de T19:** todo decidido (3 dic): las fallas con cuerda, los dos errores que no fallan, los ahorcados del diagonal, `relajar()` y el reel del tensor ajustable.
- **Ramas que no se borran:** `claude/ahorcados` y `claude/t8-anillo-0fda7b`, en GitHub: sus commits 2e88d85 y 519c634 son las fichas del filtro 1 que nombran dos especificaciones.
- **Limpieza, hecha el 3 dic** (unos 54 GB) y el 9 dic («Te doy permiso de borrar render 2021, las ramas viejas»): borrados `D:/nudos/render2021` (3,3 GB) y 35 ramas de GitHub ya enteras en `main` (la lista con sus commits, en el scratchpad de la gestora, `ramas-borradas.txt`). Quedan los 9,4 GB de datos de la medida de los tres ajustes, después de la de «En la práctica». El 10 dic («Sí, bórralos»): 5,5 GB de pruebas viejas de `D:/nudos`; los 178 GB de cuadros de previas guardados, después del fin de semana.
