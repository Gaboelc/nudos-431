# Prueba: la cuerda que se aplasta donde aprieta

## Objetivo

Que en un nudo terminado la cuerda se vea aplastada donde otra la aprieta, como una cuerda real. Gabriel (22 dic): «Aplica Telas que se mueven, Pasto que se mece un poco, Cuerda que se aplasta donde aprieta y Tela que guarda arrugas como pruebas, sin integrar nada, todas en pararelo a la vez». La propuesta entera y sus fuentes, en `tasks/t/motor-mejoras.md`.

## Qué hacer

1. **Un solo nudo, el as de guía, y solo su terminado.** Es uno de los tres pilotos y nadie lo está apretando ahora. Hoy, sus ejes quedan a 1,01 d o más, y por eso la sección sale redonda.
2. **El dibujo ya sabe aplastar** (`blender.APLASTAR`, `nudos/blender.py`): aplana la sección donde los ejes quedan a menos de 1 d. Lo que falta es que el apretado los deje acercarse: el contacto guarda 0,95 d (`DMIN`, en `nudos/fisica/contacto.py`), y lo usan `asentar.py`, `conjunto.py` y el apretado de la ficha (`nudos/apretar.py`). El límite nuevo va como opción de esta prueba, nunca como cambio de `DMIN` para todos.
3. **Tres imágenes iguales, por delante y por detrás:** hoy, un poco aplastada y más aplastada. Busca los dos valores mirando la imagen; 0,90 y 0,82 d sirven para empezar. En una cuerda real, al aplastarse, la sección se ensancha hacia los lados: comprueba si el dibujo lo hace y, si no, pruébalo.
4. Una lámina con las tres, en Blender y con la cámara de la ficha. Aquí no hace falta un video.

## Qué medir

- **Los mismos cruces** y 0 fallas en las comprobaciones de la ficha; que ninguna cuerda atraviese a otra en el dibujo.
- La distancia más chica entre ejes y cuánto se aplasta la sección en cada valor.
- **Qué arrastraría llevarlo a los 36:** qué terminados y finales de video cambian, y si las piezas ya atadas sirven. Se calcula leyendo el código y las huellas, sin correrlos.

## Reglas de las cuatro pruebas

- **No se integra nada.** Todo va en la rama de esta sesión, que se sube a GitHub como respaldo; nunca a `main`, y sin abrir un PR. Lo nuevo queda apagado por defecto: sin encenderlo, todo sale igual que hoy.
- **No cambia ninguna ficha, ningún nudo atado ni ninguna escena aprobada.** No se toca `nudos/animar.py` ni las especificaciones, y no se corre `python -m nudos video` de ninguno de los 33: el atado está sellando sus piezas.
- **Lo que sale** va a `D:/nudos/pruebas-motor/cuerda/`, con nombres nuevos. No se cambia ni se borra nada de `D:/nudos/cuadros` ni de otra carpeta.
- **El worktree:** con el venv de A:, desde la raíz del worktree y con `PYTHONPATH` en el worktree. Un guion suelto importa el código de A: si no se le dice: imprime `nudos.__file__` al empezar.
- **La máquina, compartida con otras ocho sesiones:** programa mientras no haya memoria. Lo del motor, de a una corrida, con más de 4 GB libres. Blender, con más de 8 GB libres, de a una toma de menos de 10 minutos y siempre dentro del candado de la tarjeta; si está ocupado, espera. Con menos de 3 GB libres, para solo lo tuyo, por su id. No se toca WSL ni ningún programa ajeno.
- **El candado,** con el worktree en `PYTHONPATH`: `"A:/Scouts/06 Identidad/Diseños Propios/Videos Scout/.venv/Scripts/python" -m videoscout con gpu -- <orden>`, con `A:/Scouts/06 Identidad/Diseños Propios/Videos Scout` también en `PYTHONPATH`.
- **Las pruebas:** las del módulo que tocas. La suite entera no hace falta.
- **Las descargas** se le piden a Gabriel. Las fuentes de la web se leen y se citan; no se copia su código.
- **Los mensajes, el archivo y el cierre,** en español y en tuteo. Esta sesión solo edita este archivo y el código.

## Qué es terminar

Un video corto, lado a lado, de hoy y de la prueba, con la misma toma y el mismo viento o la misma luz; las medidas de abajo; cuánto costaría llevarla a los videos; y una recomendación: sí, no o con qué cambios. Si no se nota o sale mal, se dice así: también es un resultado. Primero, un dibujo sencillo, apenas exista; después, la toma en Blender. Cada video se le manda a la gestora (`SendMessage` a local_e994bdae-c658-4d33-80d7-069406598189) con su ruta y lo que falta por comprobar. Gabriel decide después de ver las cuatro.

## Estado

23 dic: terminada. Hechos el código (apagado por defecto: sin las opciones, el apretado sale idéntico al de hoy, punto por punto), las medidas, el costo para los 36, tres láminas en dibujo sencillo y **la lámina en Blender: `D:/nudos/pruebas-motor/cuerda/lamina-ficha.png`**. En la rama `claude/prueba-cuerda-da17da`, subida; nada en `main`. Gabriel decidió el 23 dic: «Más junta»; la cuerda no se aplasta en ningún nudo.

**El cambio en la ficha:** commit `79cc3178`, en `claude/as-de-guia-mas-junta` (sobre 02d291d8), para la junta de los diez. La fila va en `AJUSTES_FICHA`, una tabla aparte, porque una en `AJUSTES` también cambia el video. Comprobado: el terminado es el de la lámina punto por punto, con los mismos cruces; con el motor, los 91 cuadros del apretado del video salen idénticos; y de doce nudos comparados solo cambia este. La ficha entera, en `D:/nudos/pruebas-motor/cuerda/`: `ficha-as-de-guia-mas-junta.pdf` y `.png`, y `ficha-as-de-guia-antes-y-despues.png`. Falta que Gabriel la vea y diga si quiere volver a atar el terminado. No se corrieron las otras pruebas del apretado ni la suite entera: van en la junta.

**Cómo se corre:** `python -m nudos.prueba_cuerda {apretar|escenas|medir|sencilla|blender|lamina} [grados]`. Todo sale en `D:/nudos/pruebas-motor/cuerda/`.

## Resultado

**El as de guía tiene dos apretados,** y la prueba cubre los dos: el del motor (el final del video) y el de la ficha impresa, que va sin motor.

- **Con el motor, bajar el límite no bastaba.** El apretado para cuando el nudo se levanta sobre la mesa y cambia el dibujo de sus cruces, antes de llegar al tope: con el límite en 0,90 d, los ejes quedaban en 0,97 d. Hizo falta un contacto más blando (`Franja.blanda`, en `nudos/fisica/contacto.py`), que se hunde de a poco como una cuerda.
- **En la ficha, bajar solo la holgura deja el nudo más flojo** (100,4 d de cuerda contra 94,7 d), porque la curva mínima de 0,9 rechaza las rondas apretadas. Hay que bajar las dos juntas.
- **El dibujo no ensanchaba la sección hacia los lados:** la agrandaba pareja, un 2 %. Se probó (`blender.malla_cuerda(ensanchar=True)`); solo lo hace la malla de la ficha, no la del video (`malla_trenza`).

Las medidas, por delante / por detrás, en gruesos de cuerda (d). Los mismos 7 cruces en todos:

| | Ejes, lo más cerca | La sección pierde | Grueso | Ancho | Curva mínima | Largo |
|---|---|---|---|---|---|---|
| Motor, hoy | 1,019 / 1,014 | 0 | 1 | 1 | 0,942 / 0,912 | 109,8 |
| Motor, un poco | 0,914 / 0,892 | 8 / 11 % | 0,93 / 0,91 | 1,06 / 1,07 | 0,955 / 0,904 | 109,8 |
| Motor, más | 0,855 / 0,839 | 14 / 16 % | 0,87 / 0,86 | 1,13 / 1,15 | 0,916 / 0,903 | 109,8 |
| Ficha, hoy | 1,073 / 1,081 | 0 | 1 | 1 | 0,966 / 0,911 | 94,7 / 94,2 |
| Ficha, un poco | 0,840 / 0,838 | 16 / 16 % | 0,85 / 0,86 | 1,15 / 1,17 | 0,782 / 0,807 | 90,2 / 89,4 |
| Ficha, más | 0,748 / 0,736 | 25 / 26 % | 0,76 / 0,76 | 1,17 / 1,15 | 0,705 / 0,746 | 88,4 / 87,2 |

- **Las comprobaciones:** 0 fallas con los límites de cada grado. Con los de hoy, los cuatro grados aplastados fallan en la separación mínima (0,95 y 0,97), y los dos de la ficha, también en la curva mínima (0,9).
- **Ninguna cuerda atraviesa a otra** más de 0,0023 d (0,02 mm en una cuerda de 8 mm), lo que da el tamaño de la malla.

## ¿Lo cierra aplastar la cuerda o apretar más?

La pregunta es de la gestora (22 dic). **Sobre todo, apretar más.** La ficha, con «la cuerda dentro del nudo» (sin la gaza) como medida de lo cerrado que queda; por delante / por detrás, los mismos 7 cruces en todas. Lámina: `lamina-sencilla-que-lo-cierra.png`.

| | Dentro del nudo | Ejes, lo más cerca | Curva mínima | Con los límites de hoy |
|---|---|---|---|---|
| Hoy (30 rondas, holgura 1,12) | 40,3 / 39,9 | 1,07 / 1,08 | 0,97 / 0,91 | cumple |
| Redonda, con más rondas (75, como en `AJUSTES`) | 37,9 / 37,1 | 1,07 / 1,07 | 0,94 / 0,93 | cumple |
| **Redonda y más junta** (75, holgura 1,03, curva 0,2) | 35,7 / 35,5 | 0,99 / 1,00 | 0,96 / 0,98 | cumple |
| Aplastada sin pasar la curva (75, holgura 1, curva 0,2) | 34,5 / 34,3 | 0,96 / 0,95 | 0,92 / 0,93 | falla la separación |
| Un poco aplastada (30, holgura 0,9) | 33,2 / 33,0 | 0,84 / 0,84 | 0,78 / 0,81 | fallan las dos |
| Un poco aplastada, con las mismas 75 rondas | 32,3 / 32,0 | 0,84 / 0,85 | 0,78 / 0,77 | fallan las dos |

- **Con las mismas rondas,** apretar más da 4,5 de los 8 d que se cierran; aplastar, los otros 3,5.
- **La corrección de la curva hace zigzag.** En cada vuelta, `_ronda` corrige de una vez una parte del doblez de más; hoy, 0,35. Es mucho: corrige un nodo de más, dobla los vecinos y en la vuelta siguiente pasa al revés. La cuerda queda en sierra fina y la curva mínima baja de 0,9, así que esa ronda se descarta aunque sea de las más apretadas. Con 75 rondas, por delante / por detrás:

  | Holgura | Corrección | Rondas que cumplen | Salto del doblez de un nodo al siguiente |
  |---|---|---|---|
  | 1,12 (hoy) | 0,35 (hoy) | 60 / 67 | 11,6° / 10,3° |
  | 1,12 | 0,2 | 75 / 75 | 6,5° / 6,7° |
  | 1,03 | 0,35 | 15 / 20 | 12,2° / 11,8° |
  | 1,03 | 0,2 | 72 / 75 | 6,6° / 6,8° |

- **Los valores exactos de «Redonda y más junta»:** `apretar.apretar(..., rondas=75, holgura=1.03, curva=0.2)`, con los límites de hoy (separación 0,97 y curva 0,9). No se llevan a otros nudos ni a la tabla: quedan aquí para proponérselos a Gabriel.
- **No se puede aplastar mucho sin pasar la curva de 0,9:** donde una cuerda abraza a otra, su radio es la distancia entre los dos ejes. Lo más que se pudo fue 0,95 d; con menos, el nudo sale más flojo.
- **«Más aplastada», descartada:** por detrás cuesta seguir los tramos, y la curva baja a 0,71.

## Lo que se ve en Blender

Tres columnas (hoy, redonda y más junta, un poco aplastada), por las dos caras: con la cámara de la ficha, de cerca y donde más aprieta. Son del apretado de la ficha; los grados del motor (el final del video) solo se vieron en dibujo sencillo.

- **Los hilos no se deforman.** En la aplastada, el 98 % de la trenza se ensancha o se angosta a lo ancho un 12 % como mucho, y a lo largo se estira casi lo mismo que hoy en las curvas (de 0,52 a 1,55; hoy, de 0,55 a 1,45). No hay hilos cortados ni manchas. En la redonda, a lo ancho no cambia nada.
- **La aplastada tiene dientes en el borde,** donde empieza y termina el contacto: la sección salta hasta 0,07 d de un anillo de la malla al siguiente. Se ven en el acercamiento; en la ficha impresa, con la cuerda de 3,2 mm, son unos 0,2 mm. Habría que suavizarlos antes de usarla. La redonda no los tiene.
- **Se lee por dónde pasa cada tramo en las tres.** Las dos nuevas cierran casi todo el hueco del medio, que es lo que hoy hace ver flojo el nudo.
- **La redonda se ladea por delante:** la gaza pequeña, la que aprieta al chicote, baja hacia la derecha. En la aplastada queda más pareja, como hoy. Por detrás, las dos se ven derechas.

**La memoria de Blender,** para las próximas tomas: 6 imágenes en 132 a 150 s; pico de 2,8 GB en uso y 4,6 GB reservados. La imagen a un cuarto dio 1,0 y 2,6 GB: se queda corta y no sirve para calcular el pico. Con su cuenta (pico más 3), una corrida arrancó con 6,0 GB y la memoria libre bajó a 3,6 GB. Para esta toma hacen falta 7,6 GB.

## Qué arrastraría llevarlo a los 36

Leído del código, del caché y de las huellas, sin correr ningún nudo.

- **Hoy ninguno se aplasta en el terminado.** En los 27 que la ficha aprieta, los ejes quedan de 1,05 a 1,12 d; con el motor, de 1,015 a 1,04 d.
- **Las fichas:** se vuelven a dibujar esos 27 terminados, 16 por las dos caras. No cambian los 7 de plantilla (adujado, los 4 amarres, puño de mono y refuerzo de cabo), la cabeza de turco ni el constrictor, que hoy termina igual que su último paso.
- **Los videos:** cambia el tramo «apretar» de cada nudo que se aprieta, y lo que sale de él: las escenas que muestran el nudo apretado, la falla que lo empuja (`nudos/fallas.py`) y la portada (el rizo).
- **Las piezas ya atadas:** los pasos sirven como están, y solo se ata otra vez el último tramo. Pero la huella del atado sale de todo el código que importa `nudos/animar.py`: **integrarlo, aunque sea apagado, vence las 52 piezas de `D:/nudos/cuadros`** y hay que resellarlas. Y tocar `nudos/blender.py` vence todos los cuadros ya dibujados.
- **Lo que falta programar:** el contacto blando con anfitrión (14 nudos libres van sobre un poste, un palo u otra pieza; hoy la opción da un error), el ensanche en la malla del video, y los límites nuevos en `diagnostico` y `revision`.

**Apretar más con la cuerda redonda cuesta mucho menos:** va nudo por nudo, en la tabla `AJUSTES`, y solo se vuelve a dibujar ese terminado. También vence las piezas atadas, pero ya lo hace el cambio de `claude/apretar-tres`: si entran juntos, se resella una sola vez. No toca `nudos/blender.py`, así que los cuadros dibujados siguen sirviendo. Le faltan dos claves a la tabla (la holgura y la fuerza de la corrección de la curva).

## Qué cambiaría en la ficha del as de guía

Con «Redonda y más junta», y solo en las dos imágenes del terminado; los siete pasos quedan iguales.

- **Los cruces:** los mismos 7, con las mismas etiquetas y el mismo encima y debajo. Una ronda que cambia uno se descarta.
- **Los nombres:** FIRME y CHICOTE siguen en las dos vistas. Se colocan solos; por delante, CHICOTE pasa a quedar justo debajo de la punta.
- **El chicote:** la punta queda en el mismo lugar. Desde el último cruce mide 4,1 d por delante (hoy, 5,2) y 5,3 por detrás (hoy, 5,4). Un poco más corto a la vista por delante; el texto pide que sobre «por lo menos el largo de tu mano», y ninguno de los dos dibujos llega a mostrarlo.
- **La gaza:** del mismo tamaño (24,2 d contra 25,3 por delante; 24,6 contra 24,9 por detrás). El firme sale más derecho.
- **¿Atarlo otra vez?** No hace falta por los cruces. La regla de Gabriel es que, si cambia la forma y ningún cruce, aprueba viendo el antes y el después, y se le pregunta si quiere volver a atar (`docs/decisiones.md`, «El filtro 1 sin cambio de cruces»).

**Para los 36, una estimación sin correrlos:** les tocaría a los 27 terminados que la ficha aprieta sin motor, 43 imágenes con los reversos. Todos tienen hoy el mismo aire que el as de guía (1,05 a 1,12 d entre ejes), así que deberían cerrarse parecido, cerca de un 10 % menos de cuerda dentro del nudo; es una suposición a partir de un solo nudo. Los cruces no pueden cambiar. Apretar tarda 45 s por cara en vez de unos 15, y cada uno pediría que Gabriel vea el antes y el después.

## Recomendación

1. **Aplastar la cuerda en los 36: no.** Obliga a aflojar dos límites, vence todo lo atado y dibujado, y da menos de la mitad de lo que se cierra el nudo. En el final del video casi no se nota (en dibujo sencillo). No es por la trenza, que aguanta bien: es por el costo.
2. **Apretar más la ficha del as de guía, con la cuerda redonda: sí,** como «Redonda y más junta», si a Gabriel le gusta la forma. Cumple los límites de hoy, no tiene dientes y cierra más de la mitad de lo que cierra la aplastada. Lo que tiene que mirar es si le gusta cómo se ladea la gaza pequeña por delante.
3. **El video del as de guía no se toca** (Gabriel, 22 dic: «A, el de hoy»). Cuidado: una fila en `AJUSTES` también cambia el video, porque `animar` mira esa tabla antes que `APRETAR_CON_EL_MOTOR`. Haría falta que la fila valga solo para la ficha.
4. **En los otros nudos,** la holgura y la corrección más suave pueden servir donde las rondas se descartan por la curva. Solo se probaron en el as de guía, y siete de los diez que se están apretando ya están aprobados como están: no se cambian por esto.
