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

Abierta el 22 dic, en la rama `claude/prueba-pasto-b9fbac`. **Terminada y medida el 23 dic.** El movimiento está en `nudos/mece.py` y `render/blender/mece.py`; las órdenes, en `nudos/prueba_pasto.py`. **Gabriel dijo que sí el 23 dic** («Sí, que se meza»): en las escenas que ya tienen viento, con las tomas de lejos quietas. Ya está programado cómo entra («Cómo entra en las escenas», abajo), en la rama y sin integrar. **Falta** medir el parpadeo en 4K, de la versión pareja y de una toma con la cámara en movimiento; si alguna pasa de 1,7, se le vuelve a preguntar.

- **El video para Gabriel:** `D:/nudos/pruebas-motor/pasto/lado-a-lado-un-poco-mas-parejo-2.mp4`: 5 s de la estaca del asta, 1080 a 60 por segundo, quieto a la izquierda y «un poco más», ya parejo, a la derecha. Muestra la mitad central del cuadro. La toma mecida completa, sola: `toma-completa-un-poco-mas-parejo-2.mp4`.
- **Los de antes,** para comparar: `lado-a-lado-un-poco-mas.mp4` (desparejo) y `lado-a-lado-un-poco-mas-parejo.mp4` (con los arreglos 1 y 2, del commit aeb63766).
- **Los cuadros:** en `D:/nudos/pruebas-motor/pasto/cuadros/`; toda la carpeta ocupa 5,5 GB. Borrarlos lo decide Gabriel.
- **La fuerza:** «un poco más» (la punta de una brizna de 4 cm se inclina 0,2 rad en la ráfaga más fuerte). «Apenas» y «el doble» están programadas y sin dibujar.

## Cómo entra en las escenas (23 dic)

Todo está en `nudos/mece33.py`; las cuentas del movimiento siguen en `nudos/mece.py` y el dibujo, en `render/blender/mece.py`. `escenas33/dibujo.lote` llama a `mece33.poner` y `dibujar` elige el guion con `mece33.guion`.

- **Qué escenas:** las que tienen la fase «viento», con el mismo campo que mueve su cuerda (`VIENTOS`). Antes de esa fase el pasto está quieto. Una prueba falla si una escena nueva con viento no está en la lista. Los tres pilotos no entran.
- **Qué tomas son de lejos:** se cuenta por lo lejos que queda el pasto de la cámara, no por el nombre de la toma. Hasta 180 d (1,4 m) se mece entero, desde 360 d (2,9 m) nada, y en medio se apaga de a poco. Si todo el pasto que se ve queda a más de 360 d, la toma es de lejos y sale igual que hoy. En la toma que Gabriel aprobó da casi lo mismo que antes (0,887 contra 0,881 del movimiento, de media en el cuadro).
- **Qué huellas mueve:** ninguna de las de dibujo de hoy (`CODIGO_PRACTICA` y la del atado): `mece33.clave` da lo que se le agrega a la huella de cada cuadro que se mece, y nada en los demás. Quien conecte los 33 al video la suma a la de sus cuadros. Sí cambia `video.codigo_33` una vez, porque `escenas33/dibujo.py` cambia en tres líneas; todavía no hay ninguna pieza guardada con esa huella, y la rama de las escenas la cambia de todos modos. De ahí en adelante, tocar el pasto no la mueve.
- **Al juntar las ramas** (ensayado el 23 dic en una copia temporal con `main`, el aspecto, las telas, las arrugas y `escenas-33-fila`: no choca nada y las pruebas de `test_mece33.py` pasan, con `viento-al-arbol` ya en el motor):
  - `por_partes` está dos veces, aquí y en el aspecto: queda una, y se llama después de `mece.armar`, que todavía agrega datos al césped. Si va al final de `luz_practica.armar`, corre antes de tiempo.
  - En el video los cuadros llegan a Blender por tandas (`armado._dibujar_practica`): los mapas se calculan antes, con todos los cuadros y sus cámaras (`mece33.poner`), y cada trabajo lleva su número en «mece».
  - La base de la huella de los 33 (`armado._base_practica`) no cambia: `mece33.clave` se suma en `_clave_practica`, solo si no es None.
- **Las escenas sin viento salen iguales:** su lote es idéntico byte a byte y las dibuja `render/blender/lugares.py`, como hoy (`tests/test_mece33.py`).

**Las 14 escenas con viento, y a cuántos d de la cámara queda el pasto más cercano que se ve en ellas mientras sopla:**

| Escena (nudo) | Cambia | Dónde |
|---|---|---|
| `viento-a-la-estaca` (tensor ajustable) | sí | `tensor-cerca` 33, `tensor` 46, `anilla-tensa` 155, `viento-tela` 256; `tienda-costado`, no |
| `viento-a-la-anilla` (liberación rápida) | sí | `anilla-cerca` 57, `anilla` 72, `anilla-tensa` 155 |
| `viento-roto` (pescador), sin motor todavía | sí | `pescador-cerca` 58, `viento-roto` 252; `tienda-costado`, no |
| `lona-de-la-lena` (fugitivo), sin motor todavía | sí | `poste-cerca` 158, `poste` 168, `lona-viento` 218, `pila-lona` 299 |
| `viento-al-arbol` (media llave y dos cotes), en la rama de las escenas | poco | `arbol-cerca` 294: a un tercio; las otras dos, no |
| `cuerda-del-toldo` (vuelta de escota), sin motor todavía | poco | `escota-cerca` 289: a un tercio; las otras dos, casi nada o nada |
| `ojal-del-toldo` (simple) | casi nada | `esquina-poste` 339: al 4 %; las demás, no |
| `asta-de-dos-palos`, `destorcedor-de-la-bandera`, `driza-en-la-cornamusa`, `tendedero-de-argollas`, `anillo-del-prusik`, `esquina-en-la-cumbrera`, `cumbrera-tensa` | no | miran hacia arriba: el pasto queda a más de 360 d en todas sus tomas |

## La toma con la cámara en movimiento

El plano «lejos» del tensor ajustable: 7 s en los que la cámara va del nudo a la anilla y a la tienda entera, con la escena guardada (`D:/nudos/escenas-33/tensor-sigue-dev.pkl`, que solo se lee). Pasa por todas las distancias, y la tercera ráfaga cae con la cámara a media distancia. Se mide en cinco ventanas de 9 cuadros (12, 132, 192, 252 y 312; desde la 372 ya es de lejos), y por zonas: el pasto que se mece entero, el que se está apagando y el de atrás.

```
python -m nudos.prueba_pasto camara quieto|mece [--formato 4k] [--muestras 256] [--cuadros 12:21,72:81,…]
python -m nudos.prueba_pasto parpadeo camara-mece-4k --referencia camara-mece-4k-256 --formato 4k
```

- **La memoria:** la tienda entera pide mucho más que la toma de la estaca. El primer ensayo (8 cuadros a 1080, 23 dic) llegó a 9,2 GB de RAM y se cortó solo al bajar el equipo de 3 GB libres, antes de terminar el primer cuadro. Las escenas enteras ya gastaban hasta 8,8 GB sin mecer el pasto (`tasks/t/practica.md`). Desde entonces, sin cambiar la imagen: la escena sube a la tarjeta por partes (`render/blender/por_partes.py`, de la rama del aspecto), la foto del fondo va ya sacada, las celdas del césped que no alcanza ninguna cámara conservan su material de siempre y no se arman las que no se ven.
- **Con eso cabe el 4K completo:** 8,8 GB de RAM y 8,9 de tarjeta (un cuadro, 23 dic); la toma de la estaca, 4,6 y 5,5. Pide 11,8 GB libres para arrancar. Con muchos cuadros seguidos la tarjeta sube más: 10,6 GB en la toma de la cámara (99 cuadros) y 7,1 en la de la estaca (204), así que mi fila espera a que haya 11 000 MB libres en la tarjeta, no 9 000.
- **Se mece bien dentro de la escena:** 8 cuadros a 1080 y uno en 4K, en plena ráfaga. El movimiento se apaga con la distancia, y la cuerda, el nudo, la estaca y la tienda quedan intactos. Falta verlo corriendo.
- **La parte de abajo del cuadro** (`--abajo`, el 45 %) mide lo mismo que esa zona en el cuadro entero (0,513 contra 0,509 en la estaca, quieto), pero ahí parpadea menos que en todo el cuadro (0,60). Pide la misma RAM, así que se mide el cuadro completo.
- **Con la cámara en movimiento, «todo» no sirve contra el 1,7:** a 1080 ya da 3,27 con el pasto quieto y 3,50 mecido, porque las briznas de adelante y las de atrás se corren distinto. Se compara el parpadeo, que sale de restar la referencia de 256 muestras, y se mide también el quieto.
- **Las corridas del 4K de esta prueba las hace la sesión** (Gabriel, 23 dic: «si son pruebas sí correlos tú»; los que lanza él son los videos finales). Van en la fila desde las 13:22, detrás de las previas y de los 4K de Gabriel. Queda además un comando que hace lo mismo desde una terminal normal, por si sirve: `powershell -ExecutionPolicy Bypass -File D:\nudos\pasto-4k.ps1`: corre `python -m nudos.prueba_pasto deciden` con el código de esta rama, el mismo con que se dibujó lo demás. **Esta rama y su worktree no se tocan ni se archivan hasta que termine.** Pide 12,8 GB libres para la cámara y 10 para la estaca, 11 000 MB de tarjeta, y 3 minutos sin otro Blender ni el PDF2MD; se corta con menos de 4 GB libres. Dice qué espera y por cuál corrida va; con Ctrl+C se cierra todo, y el mismo comando sigue donde quedó. Después de cada corrida mide y dice el número contra 1,7.
- **Ensayado sin la tarjeta** (23 dic), con un Blender de mentira en `D:/nudos/pruebas-motor/pasto-ensayo`: esperar la memoria, el candado ocupado, Ctrl+C esperando y dibujando (todo cerrado en medio segundo), la terminal cerrada de golpe, seguir con los 14 cuadros que faltaban de 18 y terminar las cuatro.
- **Lo que ya se sabe con las 3 corridas hechas** (todo lo mecido con 24 muestras; `parpadeo-sin-dibujar-4k.json`):
  - **La estaca cumple:** en 4K, «todo» (lo que se mueve más lo que parpadea) da 0,78, 0,85, 0,88, 1,04 y 0,95 en las cinco ventanas; el parpadeo es una parte de eso, así que no llega a 1,7. En plena ráfaga, contra la referencia de 256 a 1080, 1,05; ese atajo da de más (en la versión vieja, 1,05 cuando con la de 4K son 0,78).
  - **La cámara no se puede decidir:** «todo» da 1,27, 2,43 y 3,73 en las tres ventanas con pasto que se mece, y crece con lo que se corre la cámara, no con el parpadeo. Hace falta su referencia de 256.
  - **De las cuatro corridas, solo la primera es imprescindible:** las tres ventanas de la cámara con pasto que se mece (12, 132 y 192) caen en ella. La segunda mira el pasto que ya se apaga, y las dos de la estaca solo afinan un número que ya cumple.
- **Los trozos en 4K para verlo corriendo:** `D:/nudos/pruebas-motor/pasto/trozo-4k-estaca.mp4` (3,3 s) y `trozo-4k-camara.mp4` (3,2 s).

Va con `NUDOS_RECURSOS` en `A:/Scouts/06 Identidad/Diseños Propios/Libro Nudos/recursos`, porque el worktree no los tiene.

## La recomendación

**Sí, con cambios, si a Gabriel le gusta al verlo corriendo.** En 4K el pasto que se mece no parpadea más de lo que se deja: 0,78 contra 0,60 quieto, con el límite en 1,7. Cuesta 0,06 s por cuadro. Antes de llevarlo a los videos:

1. **El movimiento parejo,** ya hecho en la segunda toma («El movimiento parejo», abajo).
2. **Otra toma con la cámara moviéndose** antes de integrarlo, y con ella el parpadeo de la versión pareja en 4K.
3. **Dejar las 24 muestras.** Con 48 el parpadeo baja a 0,55, menos que hoy con el pasto quieto, pero cada cuadro tarda un 40 % más. Solo si a Gabriel le molesta el grano.
4. **Solo en las escenas que ya tienen viento** (el asta y el toldo, y la anilla, el redondo y el tensor ajustable de los 33). En las demás habría que inventarlo.

**Lo que esta prueba no dice:** es una sola toma, con la cámara casi quieta. Las tomas de lejos ya pasan el límite sin mover el pasto (3,09, `tasks/t/velocidad.md`), así que ahí habría que medirlo aparte o dejarlo quieto. Si se nota, y si parece una brisa o plantas sueltas, solo lo dice quien lo vea corriendo. El video de la prueba va a 1080, donde el grano es mayor que en el 4K.

## El movimiento parejo (23 dic, pedido por la gestora)

La versión `un-poco-mas-parejo-2`, con la misma fuerza y tres arreglos:

1. **Las briznas:** lo corto cede casi como lo largo (`mece.PAREJO`, (0,8, 1,0)). Las matas, con la misma regla.
2. **Las plantas sueltas** (`utileria.plantas`: celandina, diente de león y `grass_medium_01`) también se mecen.
3. **Las matas debajo de la cuerda** (no estaba en el pedido): la calma junto a la cuerda las medía en planta y sin su altura, así que dejaba quietas matas bajas que pasan por debajo sin tocarla. Era lo que más frenaba la izquierda. Ahora la que no llega a la altura de la cuerda se mece, y la que llega se queda quieta (`mece.hueco`).

| A 1080 | Como estaba | Arreglos 1 y 2 | Los tres |
|---|---|---|---|
| Briznas casi quietas en la mitad de abajo, según el modelo | 21 % | 10 % | 10 % |
| Cuadritos de abajo que cambian poco, en los cuadros dibujados | 15 % | 14 % | **9 %** |
| Lo que cambia la mitad de abajo, izquierda / derecha (0 quieto, 1,41 otra imagen) | 0,49 / 1,06 | 0,51 / 1,04 | 0,57 / 1,06 |
| Parpadeo, cuadros 200 a 208, a un cuarto / a la mitad | 1,14 / 1,39 | 1,15 / 1,38 | **1,18 / 1,43** |
| La cuerda y la estaca que cambian, mediana / lo más | 1,0 / 1,7 % | 1,0 / 1,7 % | 1,1 / 1,8 % |
| Segundos por cuadro | 0,63 | 0,63 | 0,63 |

- **Los arreglos 1 y 2 solos casi no se notan en la imagen,** aunque en el modelo sí: por eso hizo falta el tercero.
- **Mejora, pero poco.** La gestora comparó en el video la mitad quieta con la mecida, en plena ráfaga y en la mitad de abajo (en 255 niveles): el tercio izquierdo pasa de 9,3 a 10,4; el del medio, de 9,8 a 10,5; y el derecho, de 17,3 a 18,0. La derecha se sigue moviendo cerca de un 70 % más, porque a la izquierda hay menos pasto y más tierra a la vista.
- **La cuerda y la estaca quedan despejadas:** mirado en seis momentos de la toma. Las espigas que hoy rozan el nudo siguen quietas y ninguna planta estorba.
- **Falta el parpadeo de esta versión en 4K.** A 1080 el parpadeo sube 0,04 contra la versión de antes, que en 4K da 0,78.

## Lo que costaría llevarlo a los videos

- **La tarjeta:** 0,06 s más por cuadro en 4K. Con los 1 640 cuadros de «En la práctica» por video de los pilotos, 1,6 min por video; para el 4K y el reel de los 33, unas 2 h, y eso si todas las tomas lo llevaran. Con 48 muestras serían unos 21 min por video y 23 h en total.
- **La memoria:** 0,2 GB más de tarjeta y 0,2 de RAM.
- **El trabajo que queda:** mirar cada escena una por una para que ninguna brizna tape el nudo. Lo demás ya está hecho («Cómo entra en las escenas»).
- **Los cuadros hechos no se tocan** si va como `utileria_ajustes.py`: un guion aparte, solo en el 4K y el reel de los 33, que todavía no se dibujan. Ponerlo en `nudos/pasto.py`, `nudos/escenas.py` o `utileria.py` cambia `CODIGO_PRACTICA` y vuelve a dibujar todo.

## Lo medido con la primera toma, la despareja (23 dic)

**En 4K,** en plena ráfaga (cuadros 200 a 223 para el tiempo y la memoria; 200 a 208 para el parpadeo, contra la misma toma con 256 muestras):

| | Quieto, 24 muestras | Un poco más, 24 | Un poco más, 48 |
|---|---|---|---|
| Todo lo que cambia, a un cuarto / a la mitad | 0,61 / 0,68 | 1,04 / 1,19 | 0,78 / 0,89 |
| De eso, movimiento | 0,27 / 0,29 | 0,48 / 0,52 | 0,48 / 0,52 |
| De eso, parpadeo | 0,60 / 0,66 | **0,78 / 0,91** | **0,55 / 0,62** |
| Cuadritos que parpadean más de 1,7, a un cuarto | 0,3 % | 0,3 % | 0 |
| Segundos por cuadro | 1,71 | 1,77 | 2,49 |
| Pico de RAM / de la tarjeta (solo Blender) | 5,6 / 7,2 GB | 5,8 / 7,4 GB | 5,8 / 6,5 GB |

**A 1080,** las dos tomas enteras, 300 cuadros, con los ajustes del 4K de los 33 (24 muestras y el enfoque sin temblor). En 255 niveles, con la cámara quitada, por cuadritos de 24 px; la mediana del pasto cercano, en el peor de cinco tramos. El límite, 1,7, es a un cuarto del 4K. El parpadeo es lo que se aparta de la misma toma con 256 muestras.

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

- **El parpadeo sube, y es grano.** A 1080 se ve más que en 4K. La sombra sobre las briznas trae un grano fino con 24 muestras. Al moverse la brizna, ese grano cambia más de un cuadro al otro. Con 256 muestras no está, y con 48 baja. No es un salto del movimiento: una fila de la imagen seguida en los 300 cuadros da ondas continuas.
- **El movimiento es desparejo** (lo vio la gestora; arreglado en la segunda toma). El viento sopla casi igual en todo lo que se ve (de 4,0 a 4,8 grados), pero el pasto de la izquierda y del centro es más corto (de 2,4 a 3 d contra 4,1) y en el modelo lo corto cede menos: en la mitad de abajo la punta recorre 2,0 px a la izquierda y 7,5 a la derecha, y el 21 % de las briznas casi no se mueve (menos de 1,5 px).
- **El nudo queda despejado.** Entre lo quieto y lo mecido cambia el 1,0 % de la cuerda y la estaca (lo más, 1,7 %), casi todo por dos plantas que hoy ya están delante de la cuerda, junto a la estaca. Las espigas que hoy rozan el nudo se quedan quietas.
- **Las matas altas** de `nudos/pasto.py` (las de espiga en estrella) se mecen con el césped. Las plantas de `utileria.plantas` (celandina, diente de león y `grass_medium_01`) no se mueven en esta toma. La tierra, las hojas caídas, el tronco y el pasto de más de 300 d no se mueven.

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
