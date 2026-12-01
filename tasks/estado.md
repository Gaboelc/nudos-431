# Dónde estamos

Al 1 dic de 2026, 5:11. Lo edita solo la gestora, y al cerrar lo pone al día, hace commit y lo sube: reemplaza al brief de cierre. El tablero de Gabriel sale de aquí: https://claude.ai/artifact/58ZsCyquNQuR8coNZhap4c

**En una línea:** fase 5, los videos de los tres pilotos. Todo lo de los pilotos está en `main` desde el 30 nov: los errores y sus fallas, «En la práctica» con más presencia, el viento y su sonido, la cocina, el color, la luz y el pasto. Las piezas del motor y la voz están completas; falta la previa de los tres.

- **`main`:** d2b9a70 (1 dic, 2:43): los ahorcados del amarre cuadrado, uno encima del otro, y las correcciones del amarre (el contraluz, el título y el cierre del reel, y la tarjeta «Correcto»), sobre f13d359. La suite, sola en la máquina: 1734 pasan en 6 min 39 s. Con `referencia` y `comparar`, 35 nudos iguales y solo cambia el amarre cuadrado. La huella del atado pasó de c5136b35a48689c9 a 5b988b600b8b2c9c, la misma en A:.
- **El sitio:** publicado desde b42d621 (`gh-pages` bfcf3d3, 30 nov, 8:41), con los 36 nudos; las 36 direcciones responden. Solo cambió el visor (`recursos/escena.js`, el palo girado): el sitio no lleva el error ni los textos de la ficha, así que los cambios de las cinco fichas no se ven en línea. Esas fichas son PDF y salen al imprimir la edición.
- **Las piezas:** el atado y los errores de los tres y el toldo con viento están en `D:\nudos\cuadros`; lo de antes quedó al lado con `-hasta-30nov`. La huella del atado, c5136b35a48689c9, también en A: (tenía nueve archivos con CRLF, y la huella salía otra).

## Las fases

| Fase | Qué es | Estado |
|---|---|---|
| 1 | El as de guía de principio a fin | Cerrada |
| 2 | Un piloto por tipo de nudo | Cerrada (T8 sigue abierta) |
| 3 | El paso de IA y la operación | Cerrada |
| 4 | Los 30 nudos restantes | Los 36 en el sitio; falta el anillo de la cabeza de turco (T8, en marcha) |
| 5 | Blender, el motor de física y los videos | En curso |
| 6 | El libro y la primera edición | Espera a la fase 5 |

## El avance

Es una estimación de la gestora por el trabajo que pide cada parte, no una medida de horas. Los pesos suman 100. Cada vez que una parte cambia de verdad se corrige lo hecho; los pesos los cambia Gabriel.

| Parte | Fase | Peso | Hecho | De dónde sale |
|---|---|---|---|---|
| El as de guía de principio a fin, los pilotos, el paso de IA y la operación | 1 a 3 | 14 | 100 | Cerradas |
| Los 36 nudos modelados, con el filtro 1 y en el sitio | 4 | 16 | 100 | 36 de 36 |
| El anillo de la cabeza de turco (T8) | 4 | 2 | 95 | El filtro 1, aprobado; falta entrar a `main` y al sitio, después de los pilotos en 4K |
| Las fichas en Blender, el motor, el aspecto, el sonido y el visor | 5 | 14 | 100 | T14 a T18, T20, T23 y T24 |
| El motor al atar, con el largo fijo | 5 | 6 | 100 | T21a a T21d |
| Los tres pilotos: errores, fallas, «En la práctica», viento, lugares y color | 5 | 10 | 100 | En `main`, con las piezas y la voz, aprobadas |
| La previa y el 4K de los tres pilotos | 5 | 3 | 70 | El as de guía, aprobado entero; la eslinga, aprobada, y el amarre se dibujan otra vez; falta el 4K |
| Los lugares y los planos de los otros 33 | 5 | 8 | 15 | Los 33 textos, aprobados |
| Los 36 videos (T19) | 5 | 9 | 0 | Espera a los pilotos en 4K |
| El material inicial del libro (T11) | 6 | 4 | 0 | Espera a la fase 5 |
| Los anexos de la Wak y de la Tropa (T12) | 6 | 5 | 0 | Espera a la fase 5 |
| La edición 1 y la imprenta (T13) | 6 | 9 | 0 | Espera a la fase 5 |

## El próximo punto de control

**La previa entera de los tres pilotos (T22b).** Para pasarlo, Gabriel tiene que ver las tres previas y aprobarlas, en `D:\nudos\previas\30-nov`. La del as de guía está aprobada entera, y la de la eslinga también (se dibuja otra vez con sus correcciones); la del amarre, con los ahorcados y el suelo corregidos, está en `D:\nudos\previas\1-dic` y espera que Gabriel la vea. Para llegar, en orden:
1. Hecho (30 nov): la integración, en `main`.
2. Hecho (30 nov): las piezas de los tres, atadas y guardadas. El video no vuelve a atar nada.
3. Hecho (30 nov): la voz de los pilotos, 19 locuciones en 10 min de tarjeta. Los reels dan 48,4, 56,2 y 50,2 s; ninguno pasa de 60. Gabriel las oyó: «Sí, todas».
4. Hecho (30 nov): los seis ahorros del render y el chicote, en `main`. Después, la previa y el reel de los tres: el as de guía baja de 1 h 44 a unos 25 min de dibujo (calculado). Puede ir primero uno.

## Los frentes abiertos

T21e, el amarre flojo, «más presencia», el viento, el color y el campamento entraron a `main` juntos el 30 nov («No, todo junto», 29 nov).

| Frente | Archivo | Sesión | Lo que lo bloquea |
|---|---|---|---|
| El motor: la repisa, el error de la eslinga y los cuerpos | `tasks/t/t21e.md` | En `main` | Atar otra vez la mesa y la repisa; la previa |
| El amarre flojo, y los ahorcados uno encima del otro | `tasks/t/amarre-flojo.md` | En `main` (d2b9a70), sellado y con las piezas puestas. La previa, dibujada el 1 dic | Las cuatro correcciones («Sí, las cuatro», 1 dic), y que Gabriel vea la previa |
| «En la práctica» con más presencia | `tasks/t/practica.md` | En `main`. Los 20 cuadros, los 3 clips y las 19 voces, aprobados. Las previas del amarre y de la eslinga, listas (1 dic) | Que Gabriel las vea |
| El viento en el motor | `tasks/t/viento.md` | En `main`, con su sonido y el firme en una sola curva (la A), aprobado en el as de guía | La comparación con las tres librerías, sola en la máquina |
| El color del video, el ambiente, el campamento aclarado, el pasto, la tabla y el suelo | `tasks/t/librerias.md`, `tasks/t/campamento.md` | En `main`, con la tierra en pedazos y las previas a 32 muestras | Dibujar otra vez «En la práctica» de los tres, y mirar la luz en el primer cuadro |
| Las escenas del campamento, más reales | `tasks/t/escenas.md` | Lo de Poly Haven, bajado y comprobado (124 archivos, 1 560,5 MB); la lista de Megascans y el plan, en `claude/escenas` (801db79). El fondo en tazón endereza los troncos, que hoy se ven acostados | La tarjeta para los dos primeros cuadros. Las ocho de Megascans, bajadas por Gabriel |
| El video completo: los errores con sus cuerpos | `tasks/t/t22b.md` (punto 2) | En `main` | La previa |
| La utilería: la repisa, la mesa y el viento | `tasks/t/t22c.md` | En `main` | La previa |
| Las mejoras aprobadas (3, 4, 5, 6, 9, 13, 15, 16, 19, 20 y 21) | `tasks/t/librerias.md` | La 19 se mide ahora; las demás, en su momento | Nada. Todo bajado. La 9, la 15 y la 16, después de los pilotos en 4K |
| Los 36 a la vez | `tasks/t/t19.md` | — | Espera a los pilotos en 4K |
| La cabeza de turco: el anillo (T8) | `tasks/t/t8.md` | Programado, con la ficha y el filtro 1 aprobado, en `claude/t8-anillo-0fda7b` | Entra a `main` después de los pilotos en 4K, con la 15 y la 16, porque mueve la huella del atado. Faltan `referencia` y la suite |
| El libro | `tasks/t/fase-6.md` | — | Espera a la fase 5 |

## Las sesiones vivas

Desde el 30 nov: una corrida pesada en el procesador y otra en la tarjeta a la vez; la suite, el 4K y la que use las dos cosas van solas (`docs/decisiones.md`). **La cola:** los dos primeros cuadros de la prueba de las escenas (una hora de tarjeta, calculada). Después, los cuadros y clips de las cuatro correcciones del amarre. El 4K de los pilotos espera las escenas. Los programas de Gabriel van primero.

| Sesión | Qué hace | Tipo | Id |
|---|---|---|---|
| «En la práctica» con más presencia | Las cuatro correcciones del amarre, en `claude/amarre-cuatro`. Las dos previas, listas | El código, ya; la tarjeta, después de las escenas | local_ea872171-e8f5-4440-845d-89bf873e5dd6 |
| Pruebas de librerías | Los dos primeros cuadros de la prueba de las escenas | La tarjeta (desde las 5:10) | local_6f04867b-cb3a-4106-8c8a-c5312d95ccac |
| El viento en el motor | Entregó el firme en una sola curva, la A (8c5bbbd) | Quieta | local_2c11faa2-a1b5-4667-94e6-8d0828f0c815 |
| T21e: la repisa, el error de la eslinga y los cuerpos | Los ahorcados, en `main`, sellados y con las piezas puestas | Quieta | local_7c98bbec-656a-4831-82ec-f5d206a42ebf |
| T8: el anillo de la cabeza de turco | El filtro 1, registrado (651581d). La rama espera a los pilotos en 4K | Quieta | local_c2de7ba4-81be-4f9d-9e5c-13ca39d8efab |

La gestora: la que abrió Gabriel el 29 nov, 22:30.

## La fila de Gabriel (los primeros)

1. La previa del amarre cuadrado: ¿pasa?
2. Los ahorcados del error «por encima del palo de arriba»: ¿se quedan uno al lado del otro?
3. La previa de la eslinga: ¿pasa?
4. La misma luz en la falla y en «Bien» de la eslinga: ¿se pone?

Cuando estén: la previa de los tres pilotos y la comparación con las tres librerías. La fila entera está en `tasks/gabriel.md`.

## La mudanza a D:

`build/` ya está en `D:\nudos\build`, con un enlace en A:, y los worktrees nuevos se crean en `D:\nudos\Worktrees`. El venv se mueve cuando las sesiones se detengan. `.git`, `entradas/`, `recursos/` y `revision/` se quedan en A: (`docs/entorno.md`, «Google Drive»).
