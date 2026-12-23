# Prueba: el pasto que se mece un poco

## Objetivo

Que el pasto cercano se meza apenas con las ráfagas de la escena, sin parpadear. Gabriel (22 dic): «Aplica Telas que se mueven, Pasto que se mece un poco, Cuerda que se aplasta donde aprieta y Tela que guarda arrugas como pruebas, sin integrar nada, todas en pararelo a la vez». La propuesta entera y sus fuentes, en `tasks/t/motor-mejoras.md`.

Ojo: en la previa del amarre cuadrado, a Gabriel le molestó que «el suelo, la tierra removida y el pasto se mueven y parpadean» (30 nov). El pasto tampoco lleva brillo («Quítalo», 22 dic).

## Qué hacer

1. **Una toma de unos 5 segundos,** cerca del nudo, en la tienda o en el asta, que tienen viento. La misma toma, con el pasto quieto y con el pasto que se mece.
2. **El césped** se hace en `nudos/escenas.py` (`cesped`, por celdas) y en `nudos/pasto.py`, y se dibuja en `render/blender/utileria.py`. Cada brizna se dobla desde su raíz, que no se mueve; la punta se mueve poco; las vecinas se mueven parecido, y la ráfaga avanza por el suelo con el mismo viento de la escena (`nudos/fisica/viento.py`, `Campo`). Mira si conviene moverlo en Blender con nodos, sin guardar una malla por cuadro.
3. **El suelo, la tierra y las hojas caídas no se mueven.** El pasto lejano, tampoco.
4. Si se ve bien, dos fuerzas para elegir: apenas y un poco más.

## Qué medir

- **El parpadeo,** con el método que ya existe («El parpadeo del pasto», en `tasks/t/velocidad.md`; el límite es 1,7 a un cuarto). Mide también el pasto quieto con la misma toma, y separa lo que se mueve de lo que parpadea.
- Los segundos por cuadro y la memoria de la tarjeta, con el pasto quieto y con el que se mece.
- Que ninguna brizna tape el nudo ni atraviese la cuerda (`limite` y `tapado`, en `nudos/pasto.py`).

## Reglas de las cuatro pruebas

- **No se integra nada.** Todo va en la rama de esta sesión, que se sube a GitHub como respaldo; nunca a `main`, y sin abrir un PR. Lo nuevo queda apagado por defecto: sin encenderlo, todo sale igual que hoy.
- **No cambia ninguna ficha, ningún nudo atado ni ninguna escena aprobada.** No se toca `nudos/animar.py` ni las especificaciones, y no se corre `python -m nudos video` de ninguno de los 33: el atado está sellando sus piezas.
- **Lo que sale** va a `D:/nudos/pruebas-motor/pasto/`, con nombres nuevos. No se cambia ni se borra nada de `D:/nudos/cuadros` ni de otra carpeta.
- **El worktree:** con el venv de A:, desde la raíz del worktree y con `PYTHONPATH` en el worktree. Un guion suelto importa el código de A: si no se le dice: imprime `nudos.__file__` al empezar.
- **La máquina, compartida con otras ocho sesiones:** programa mientras no haya memoria. Lo del motor, de a una corrida, con más de 4 GB libres. Blender, con más de 8 GB libres, de a una toma de menos de 10 minutos y siempre dentro del candado de la tarjeta; si está ocupado, espera. Con menos de 3 GB libres, para solo lo tuyo, por su id. No se toca WSL ni ningún programa ajeno.
- **El candado,** con el worktree en `PYTHONPATH`: `"A:/Scouts/06 Identidad/Diseños Propios/Videos Scout/.venv/Scripts/python" -m videoscout con gpu -- <orden>`, con `A:/Scouts/06 Identidad/Diseños Propios/Videos Scout` también en `PYTHONPATH`.
- **Las pruebas:** las del módulo que tocas. La suite entera no hace falta.
- **Las descargas** se le piden a Gabriel. Las fuentes de la web se leen y se citan; no se copia su código.
- **Los mensajes, el archivo y el cierre,** en español y en tuteo. Esta sesión solo edita este archivo y el código.

## Qué es terminar

Un video corto, lado a lado, de hoy y de la prueba, con la misma toma y el mismo viento o la misma luz; las medidas de abajo; cuánto costaría llevarla a los videos; y una recomendación: sí, no o con qué cambios. Si no se nota o sale mal, se dice así: también es un resultado. Primero, un dibujo sencillo, apenas exista; después, la toma en Blender. Cada video se le manda a la gestora (`SendMessage` a local_e994bdae-c658-4d33-80d7-069406598189) con su ruta y lo que falta por comprobar. Gabriel decide después de ver las cuatro.

## Estado

Abierta el 22 dic, en la rama `claude/prueba-pasto-b9fbac`. **Medida el 23 dic; falta el tramo en 4K y la recomendación final.** El movimiento está en `nudos/mece.py` y `render/blender/mece.py`; las órdenes, en `nudos/prueba_pasto.py`. Gabriel todavía no la ha visto corriendo.

- **El video:** `D:/nudos/pruebas-motor/pasto/lado-a-lado-un-poco-mas.mp4`: 5 s de la estaca del asta, 1080 a 60 por segundo, quieto a la izquierda y «un poco más» a la derecha.
- **La fuerza:** «un poco más» (la punta de una brizna de 4 cm se inclina 0,2 rad en la ráfaga más fuerte). «Apenas» y «el doble» están programadas y sin dibujar.

## Lo medido (23 dic)

Las dos tomas enteras, 300 cuadros a 1080, con los ajustes del 4K de los 33 (24 muestras y el enfoque sin temblor). En 255 niveles, con la cámara quitada, por cuadritos de 24 px; la mediana del pasto cercano, en el peor de cinco tramos. El límite, 1,7, es a un cuarto del 4K. El parpadeo es lo que se aparta de la misma toma con 256 muestras.

| | Quieto | Un poco más |
|---|---|---|
| Todo lo que cambia, a un cuarto / a la mitad | 0,77 / 0,88 | 1,37 / 1,64 |
| De eso, movimiento | 0,32 / 0,34 | 0,56 / 0,65 |
| De eso, parpadeo | 0,77 / 0,87 | **1,14 / 1,39** |
| Cuadritos que parpadean más de 1,7, a un cuarto | 0,6 % | **6,6 %** (el peor, 2,7) |
| El pasto de atrás, todo, a un cuarto | 1,21 | 1,21 |
| La cuerda y la estaca, todo, a un cuarto | 0,17 | 0,18 |
| Segundos por cuadro | 0,60 | 0,63 |
| Pico de RAM / de la tarjeta (solo Blender) | 5,5 / 5,7 GB | 5,7 / 5,8 GB |

- **El parpadeo sube, y es grano.** La sombra sobre las briznas trae un grano fino con 24 muestras. En el pasto quieto sale casi igual de un cuadro al otro; cuando la brizna se mueve, cambia. Con 256 muestras no está. No es un salto del movimiento: una fila de la imagen seguida en los 300 cuadros da ondas continuas.
- **El movimiento es desparejo** (lo vio la gestora). El viento sopla casi igual en todo lo que se ve (de 4,0 a 4,8 grados), pero el pasto de la izquierda y del centro es más corto (de 2,4 a 3 d contra 4,1) y en el modelo lo corto cede menos: en la mitad de abajo la punta recorre 2,0 px a la izquierda y 7,5 a la derecha, y el 21 % de las briznas casi no se mueve (menos de 1,5 px).
- **El nudo queda despejado.** Entre lo quieto y lo mecido cambia el 1,0 % de la cuerda y la estaca (lo más, 1,7 %), casi todo por dos plantas que hoy ya están delante de la cuerda, junto a la estaca. Las espigas que hoy rozan el nudo se quedan quietas.
- **Las matas altas** de `nudos/pasto.py` (las de espiga en estrella) se mecen con el césped. Las plantas de `utileria.plantas` (celandina, diente de león y `grass_medium_01`) no se mueven; en esta toma son pocas. La tierra, las hojas caídas, el tronco y el pasto de más de 300 d no se mueven.

**Los arreglos que propongo, sin aplicar:**
1. Que lo corto ceda casi como lo largo (`mece.CEDE`, de (0,35, 1,5) a (0,8, 1,0)). Calculado sin dibujar: las briznas casi quietas bajan de 21 a 10 %, la derecha pasa de moverse 3,6 veces lo de la izquierda a 2,5, y lo que más se mueve no sube.
2. Que las plantas de `utileria.plantas` también cedan.
3. Menos grano en el pasto que se mueve, si en el 4K también se ve: más muestras en las tomas con pasto cercano. Cuesta: a 1080, cada muestra son 0,013 s, y con 48 el cuadro tarda la mitad más.

## La foto del fondo en 16K: el pico al armar la escena

Encontrado el 22 dic, al cortarse la primera corrida. **No está en `main`;** la gestora decide si va.

- **Dónde está:** `render/blender/utileria.py`, `franja()`. Abre la foto de 16K entera como imagen de Blender (16 384 × 8 192, 2,1 GB), la copia entera a un arreglo (otros 2,1 GB) y de ahí saca la franja de −30° a 40° (`escenas.FRANJA`, 0,8 GB). La usan todas las escenas de «En la práctica».
- **Cómo se evita:** `prueba_pasto.filas_hdr` lee del `.hdr` solo las filas que hacen falta, línea por línea, fuera de Blender (3,5 s una sola vez), y Blender recibe la franja ya sacada. En esta toma, que mira hacia abajo, basta de −30° a −12° (0,2 GB); las que ven el horizonte llevarían la franja entera, 0,8 GB.
- **La imagen sale igual** (23 dic, cuadros 214 a 216, `toma quieto --cuadros 214:217 --sufijo=-entera --foto-entera`): los números de la franja son idénticos, y los cuadros difieren como mucho en 1 nivel de 255, lo mismo que dos corridas iguales entre sí. Eso vale para el fondo, la luz y los reflejos de esta toma, donde no se ve el horizonte. Para `main` falta un cuadro de una escena que lo vea.
- **Lo que ahorra, medido:**

| Pico de RAM de Blender | Foto entera | Solo el pedazo |
|---|---|---|
| Al armar la tierra (se carga la foto) | 5,94 GB | 1,62 GB |
| De toda la corrida (el primer cuadro) | 6,40 GB | 5,48 GB |

- **Vale menos de lo que dije el 22 dic:** quita el pico de la carga, no el de la corrida, que es el del primer cuadro. En esta toma ese baja 0,9 GB porque además guarda solo el pedazo que se ve. En una escena con el horizonte, que guarda la franja entera, ese pico quedaría casi igual que hoy (calculado, no medido).
