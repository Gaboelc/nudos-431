# Dónde estamos

Al 30 nov de 2026, 18:00. Lo edita solo la gestora, y al cerrar lo pone al día, hace commit y lo sube: reemplaza al brief de cierre. El tablero de Gabriel sale de aquí: https://claude.ai/artifact/58ZsCyquNQuR8coNZhap4c

**En una línea:** fase 5, los videos de los tres pilotos. Todo lo de los pilotos está en `main` desde el 30 nov: los errores y sus fallas, «En la práctica» con más presencia, el viento y su sonido, la cocina, el color, la luz y el pasto. Las piezas del motor y la voz están completas; falta la previa de los tres.

- **`main`:** la integración entera (a5b960e, 8:20) y, encima, los seis ahorros del render y el chicote (86d4221, 30 nov, 10:57). La suite, sola en la máquina: 1615 pasan en 7 min 15 s. Las huellas del atado (c5136b35a48689c9), de «En la práctica» y de los 36 modelos, iguales; los cuadros, los mismos que antes (266 comparados).
- **El sitio:** publicado desde b42d621 (`gh-pages` bfcf3d3, 30 nov, 8:41), con los 36 nudos; las 36 direcciones responden. Solo cambió el visor (`recursos/escena.js`, el palo girado): el sitio no lleva el error ni los textos de la ficha, así que los cambios de las cinco fichas no se ven en línea. Esas fichas son PDF y salen al imprimir la edición.
- **Las piezas:** el atado y los errores de los tres y el toldo con viento están en `D:\nudos\cuadros`; lo de antes quedó al lado con `-hasta-30nov`. La huella del atado, c5136b35a48689c9, también en A: (tenía nueve archivos con CRLF, y la huella salía otra).

## Las fases

| Fase | Qué es | Estado |
|---|---|---|
| 1 | El as de guía de principio a fin | Cerrada |
| 2 | Un piloto por tipo de nudo | Cerrada (T8 sigue abierta) |
| 3 | El paso de IA y la operación | Cerrada |
| 4 | Los 30 nudos restantes | Los 36 en el sitio; falta el anillo de la cabeza de turco (T8, en marcha) y decidir el filtro 2 |
| 5 | Blender, el motor de física y los videos | En curso |
| 6 | El libro y la primera edición | Espera a la fase 5 |

## El avance

Es una estimación de la gestora por el trabajo que pide cada parte, no una medida de horas. Los pesos suman 100. Cada vez que una parte cambia de verdad se corrige lo hecho; los pesos los cambia Gabriel.

| Parte | Fase | Peso | Hecho | De dónde sale |
|---|---|---|---|---|
| El as de guía de principio a fin, los pilotos, el paso de IA y la operación | 1 a 3 | 14 | 100 | Cerradas |
| Los 36 nudos modelados, con el filtro 1 y en el sitio | 4 | 16 | 100 | 36 de 36 |
| El anillo de la cabeza de turco (T8) | 4 | 1 | 50 | Falta un paso; Gabriel lo deja para el final |
| El filtro 2, con alguien que nunca ató el nudo | 4 | 3 | 3 | 1 de 36; en pausa |
| Las fichas en Blender, el motor, el aspecto, el sonido y el visor | 5 | 14 | 100 | T14 a T18, T20, T23 y T24 |
| El motor al atar, con el largo fijo | 5 | 6 | 100 | T21a a T21d |
| Los tres pilotos: errores, fallas, «En la práctica», viento, lugares y color | 5 | 10 | 100 | En `main`, con las piezas y la voz, aprobadas |
| La previa y el 4K de los tres pilotos | 5 | 3 | 30 | La del as de guía, aprobada menos un fragmento; corren el amarre y la eslinga; falta el 4K |
| Los lugares y los planos de los otros 33 | 5 | 8 | 15 | Los 33 textos, aprobados |
| Los 36 videos (T19) | 5 | 7 | 0 | Espera a los pilotos en 4K |
| El material inicial del libro (T11) | 6 | 4 | 0 | Espera a la fase 5 |
| Los anexos de la Wak y de la Tropa (T12) | 6 | 5 | 0 | Espera a la fase 5 |
| La edición 1 y la imprenta (T13) | 6 | 9 | 0 | Espera a la fase 5 |

## El próximo punto de control

**La previa entera de los tres pilotos (T22b).** Para pasarlo, Gabriel tiene que ver las tres previas y aprobarlas, en `D:\nudos\previas\30-nov`. La del as de guía está aprobada menos el firme al atar (2:10 a 2:26), que se corrige. Para llegar, en orden:
1. Hecho (30 nov): la integración, en `main`.
2. Hecho (30 nov): las piezas de los tres, atadas y guardadas. El video no vuelve a atar nada.
3. Hecho (30 nov): la voz de los pilotos, 19 locuciones en 10 min de tarjeta. Los reels dan 48,4, 56,2 y 50,2 s; ninguno pasa de 60. Gabriel las oyó: «Sí, todas».
4. Hecho (30 nov): los seis ahorros del render y el chicote, en `main`. Después, la previa y el reel de los tres: el as de guía baja de 1 h 44 a unos 25 min de dibujo (calculado). Puede ir primero uno.

## Los frentes abiertos

T21e, el amarre flojo, «más presencia», el viento, el color y el campamento entraron a `main` juntos el 30 nov («No, todo junto», 29 nov).

| Frente | Archivo | Sesión | Lo que lo bloquea |
|---|---|---|---|
| El motor: la repisa, el error de la eslinga y los cuerpos | `tasks/t/t21e.md` | En `main` | Atar otra vez la mesa y la repisa; la previa |
| El amarre flojo, el error más común de los cuatro amarres | `tasks/t/amarre-flojo.md` | En `main`, con las cinco fichas aprobadas; el sitio, publicado (no lleva el error) | Antes de T19, el flojo del diagonal, el redondo y el trípode con cuerda |
| «En la práctica» con más presencia | `tasks/t/practica.md` | En `main`. Los 20 cuadros, los 3 clips y las 19 voces, aprobados | La previa |
| El viento en el motor | `tasks/t/viento.md` | En `main`, con su sonido, y confirmado en la previa | El firme al atar (2:10 a 2:26), que se ve poco natural. La comparación con las tres librerías, sola en la máquina |
| El color del video, el ambiente, el campamento aclarado, el pasto y la tabla | `tasks/t/librerias.md`, `tasks/t/campamento.md` | En `main`, y confirmados en la previa del as de guía | El pasto y la tabla, en las del amarre y la eslinga |
| El video completo: los errores con sus cuerpos | `tasks/t/t22b.md` (punto 2) | En `main` | La previa |
| La utilería: la repisa, la mesa y el viento | `tasks/t/t22c.md` | En `main` | La previa |
| Las mejoras aprobadas (3, 4, 5, 6, 9, 13, 15, 16, 19, 20 y 21) | `tasks/t/librerias.md` | La 19 se mide ahora; las demás, en su momento | Nada. Todo bajado. La 9, la 15 y la 16, después de los pilotos en 4K |
| Los 36 a la vez | `tasks/t/t19.md` | — | Espera a los pilotos en 4K |
| La cabeza de turco: el anillo (T8) | `tasks/t/t8.md` | Se programa desde el 30 nov, en su worktree | Entra a `main` después de los pilotos en 4K, con la 15 y la 16, porque mueve la huella del atado. El filtro 1 del anillo |
| El libro | `tasks/t/fase-6.md` | — | Espera a la fase 5 |

## Las sesiones vivas

Desde el 30 nov: una corrida pesada en el procesador y otra en la tarjeta a la vez; la suite, el 4K y la que use las dos cosas van solas (`docs/decisiones.md`). **La cola:** la previa de los tres, sola. Después, los núcleos rápidos en el motor y la comparación de las tres librerías, sola.

| Sesión | Qué hace | Tipo | Id |
|---|---|---|---|
| «En la práctica» con más presencia | La previa y el reel de los tres pilotos, seguidos, desde las 17:04 | Pesada, sola en la máquina | local_ea872171-e8f5-4440-845d-89bf873e5dd6 |
| Pruebas de librerías | Entregó las etiquetas de color (`claude/etiquetas-color`, b3cccec); entran con una suite, después de la previa | Quieta | local_6f04867b-cb3a-4106-8c8a-c5312d95ccac |
| El viento en el motor | Diseña cómo se ve natural el firme al atar en «En la práctica» del as de guía (lo señaló Gabriel en la previa) | Liviana | local_2c11faa2-a1b5-4667-94e6-8d0828f0c815 |
| T21e: la repisa, el error de la eslinga y los cuerpos | Los guiones de los núcleos rápidos están listos; se corren después de la previa (unas 2 h, en partes) | Quieta | local_7c98bbec-656a-4831-82ec-f5d206a42ebf |
| T8: el anillo de la cabeza de turco | Lee el diseño y prepara el del código | Liviana | local_c2de7ba4-81be-4f9d-9e5c-13ca39d8efab |

La gestora: la que abrió Gabriel el 29 nov, 22:30.

## La fila de Gabriel (los primeros)

1. El filtro 2, para cerrar la fase 4: ¿pasa a la fase 6, uno por tipo, o los 35 ahora?

Cuando estén: la previa de los tres pilotos y la comparación con las tres librerías. La fila entera está en `tasks/gabriel.md`.

## La mudanza a D:

`build/` ya está en `D:\nudos\build`, con un enlace en A:, y los worktrees nuevos se crean en `D:\nudos\Worktrees`. El venv se mueve cuando las sesiones se detengan. `.git`, `entradas/`, `recursos/` y `revision/` se quedan en A: (`docs/entorno.md`, «Google Drive»).
