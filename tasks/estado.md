# Dónde estamos

Al 1 dic de 2026, 16:15. Lo edita solo la gestora, y al cerrar lo pone al día, hace commit y lo sube: reemplaza al brief de cierre. El tablero de Gabriel sale de aquí: https://claude.ai/artifact/58ZsCyquNQuR8coNZhap4c

**En una línea:** fase 5, los videos de los tres pilotos. Todo lo de los pilotos está en `main` desde el 30 nov: los errores y sus fallas, «En la práctica» con más presencia, el viento y su sonido, la cocina, el color, la luz y el pasto. Las piezas del motor, la voz y la previa de los tres están completas y aprobadas (1 dic); faltan las escenas más reales y el 4K.

- **`main`:** d2b9a70 (1 dic, 2:43): los ahorcados del amarre cuadrado, uno encima del otro, y las correcciones del amarre (el contraluz, el título y el cierre del reel, y la tarjeta «Correcto»), sobre f13d359. La suite, sola en la máquina: 1734 pasan en 6 min 39 s. Con `referencia` y `comparar`, 35 nudos iguales y solo cambia el amarre cuadrado. La huella del atado pasó de c5136b35a48689c9 a 5b988b600b8b2c9c, la misma en A:.
- **El sitio:** publicado desde b42d621 (`gh-pages` bfcf3d3, 30 nov, 8:41), con los 36 nudos; las 36 direcciones responden. Solo cambió el visor (`recursos/escena.js`, el palo girado): el sitio no lleva el error ni los textos de la ficha, así que los cambios de las cinco fichas no se ven en línea. Esas fichas son PDF y salen al imprimir la edición.
- **Las piezas:** el atado y los errores de los tres y el toldo con viento están en `D:\nudos\cuadros`; lo de antes quedó al lado con `-hasta-30nov`. La huella del atado, 5b988b600b8b2c9c (calculada en A: el 1 dic).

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
| La previa y el 4K de los tres pilotos | 5 | 3 | 80 | Las tres previas, aprobadas (1 dic); faltan las correcciones vistas en cuadros y el 4K |
| Los lugares y los planos de los otros 33 | 5 | 8 | 15 | Los 33 textos, aprobados |
| Los 36 videos (T19) | 5 | 9 | 0 | Espera a los pilotos en 4K |
| El material inicial del libro (T11) | 6 | 4 | 0 | Espera a la fase 5 |
| Los anexos de la Wak y de la Tropa (T12) | 6 | 5 | 0 | Espera a la fase 5 |
| La edición 1 y la imprenta (T13) | 6 | 9 | 0 | Espera a la fase 5 |

## El próximo punto de control

**Los tres pilotos en 4K y en vertical (T22b).** El anterior, la previa entera de los tres, pasó el 1 dic: las tres están aprobadas. Para llegar, en orden:
1. Las cuatro correcciones del amarre y la luz C de la eslinga: aprobadas (1 dic); falta la suite y entrar a `main`.
2. Las escenas: aprobadas (1 dic); falta meterlas en el código y dibujar otra vez el campamento de los tres.
3. La falla del as de guía con la gaza al revés, con cuerda real: «Ya la probe con la gaza al revez y pasa igual que al vídeo» (1 dic). Con esa quedan comprobadas las fallas de los tres pilotos.
4. Las mejoras 20 y 21 a ciegas, y la 13 cuando haya ventana.
5. El 4K, de noche y solo en la máquina.

## Los frentes abiertos

T21e, el amarre flojo, «más presencia», el viento, el color y el campamento entraron a `main` juntos el 30 nov («No, todo junto», 29 nov).

| Frente | Archivo | Sesión | Lo que lo bloquea |
|---|---|---|---|
| El motor: la repisa, el error de la eslinga y los cuerpos | `tasks/t/t21e.md` | En `main`, con la mesa y la repisa atadas. La previa, aprobada (1 dic) | El 4K |
| El amarre flojo, y los ahorcados uno encima del otro | `tasks/t/amarre-flojo.md` | En `main` (d2b9a70). La previa, aprobada. Las cuatro correcciones, aprobadas («sí las cuartro», 1 dic), en `claude/amarre-cuatro` | La luz C de la eslinga en esa rama; después, la suite y a `main` |
| «En la práctica» con más presencia | `tasks/t/practica.md` | En `main`. La previa de los tres, aprobada (1 dic) | Las escenas y el 4K |
| El viento en el motor | `tasks/t/viento.md` | En `main`, con su sonido y el firme en una sola curva (la A), aprobado en el as de guía | La comparación con las tres librerías, sola en la máquina |
| El color del video, el ambiente, el campamento aclarado, el pasto, la tabla y el suelo | `tasks/t/librerias.md`, `tasks/t/campamento.md` | En `main`, con la tierra en pedazos y las previas a 32 muestras. «En la práctica» de los tres, aprobada | Las escenas |
| Las escenas del campamento, más reales | `tasks/t/escenas.md` | La A con los palos de Megascans entra al proyecto («Sí, entra», 1 dic). El clip del árbol salió con la cuerda de antes de la corrección del firme: se dibuja de nuevo | El clip del árbol y el poste en gris; después, las siete cosas en el código |
| El video completo: los errores con sus cuerpos | `tasks/t/t22b.md` (punto 2) | En `main`. La previa, aprobada (1 dic) | El 4K |
| La utilería: la repisa, la mesa y el viento | `tasks/t/t22c.md` | En `main`. La previa, aprobada (1 dic) | Las escenas |
| Las mejoras aprobadas (3, 4, 5, 6, 9, 13, 15, 16, 19, 20 y 21) | `tasks/t/librerias.md` | La 19, hecha (30 nov). La 15 y la 16 las programa la sesión de T8; las demás, en su momento | Nada. Todo bajado. La 9, la 15 y la 16 entran después de los pilotos en 4K |
| Más rápido, el motor y el render | `tasks/t/velocidad.md` | Buscado y medido en parte (1 dic): el motor, 2,3 veces; el render, sin medir | Que Gabriel decida |
| Los 36 a la vez | `tasks/t/t19.md` | — | Espera a los pilotos en 4K |
| La cabeza de turco: el anillo (T8) | `tasks/t/t8.md` | Programado, con la ficha y el filtro 1 aprobado, en `claude/t8-anillo-0fda7b` | Entra a `main` después de los pilotos en 4K, con la 15 y la 16, porque mueve la huella del atado. Faltan `referencia` y la suite |
| El libro | `tasks/t/fase-6.md` | — | Espera a la fase 5 |

## Las sesiones vivas

Desde el 30 nov: una corrida pesada en el procesador y otra en la tarjeta a la vez; la suite, el 4K y la que use las dos cosas van solas (`docs/decisiones.md`). **La cola,** en orden: (1) en la tarjeta, el clip del árbol y el poste en gris; (2) la suite de `claude/amarre-cuatro` con la luz C, sola, y a `main`; (3) los núcleos rápidos en el motor (T21e), solos, unas 2 h; (4) la comparación del viento con libuipc, Newton y OpenSimplex, sola («Agenda la comparacion de El viento y medir los nucleos rapídos de T21e», 1 dic); (5) las pruebas y los cuadros de las escenas en el código. El 4K de los pilotos espera las escenas. Los programas de Gabriel van primero.

| Sesión | Qué hace | Tipo | Id |
|---|---|---|---|
| «En la práctica» con más presencia | La luz C de la eslinga en `claude/amarre-cuatro`, sobre `main`, sin Blender | En marcha (desde las 15:34) | local_ea872171-e8f5-4440-845d-89bf873e5dd6 |
| Pruebas de librerías | El clip del árbol con la cuerda corregida y el poste en gris; después, las escenas en el código | La tarjeta (desde las 15:19) | local_6f04867b-cb3a-4106-8c8a-c5312d95ccac |
| El viento en el motor | Deja listos los guiones de la comparación con las tres librerías, sin correrla | En marcha (desde las 15:41) | local_2c11faa2-a1b5-4667-94e6-8d0828f0c815 |
| T21e: la repisa, el error de la eslinga y los cuerpos | Deja lista la medida de los núcleos rápidos, sin correrla | En marcha (desde las 15:41) | local_7c98bbec-656a-4831-82ec-f5d206a42ebf |
| T8: el anillo de la cabeza de turco | Ensaya su entrada sobre `main` y después programa la 15 y la 16, que entran con ella; sin atar, sin Blender | En marcha (desde las 15:46) | local_c2de7ba4-81be-4f9d-9e5c-13ca39d8efab |

La gestora: la que abrió Gabriel el 29 nov, 22:30.

## La fila de Gabriel (los primeros)

1. Más rápido, el motor y el render: si se programan de la 24 a la 27, si se mide la 28 antes del 4K y si de la 29 a la 33 van antes de los otros 33.

Cuando estén: el clip del árbol con el poste en gris, las escenas en el código y la comparación con las tres librerías. La fila entera está en `tasks/gabriel.md`.

## La mudanza a D:

`build/` ya está en `D:\nudos\build`, con un enlace en A:, y los worktrees nuevos se crean en `D:\nudos\Worktrees`. El venv se mueve cuando las sesiones se detengan. `.git`, `entradas/`, `recursos/` y `revision/` se quedan en A: (`docs/entorno.md`, «Google Drive»).
