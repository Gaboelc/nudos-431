# Dónde estamos

Al 1 dic de 2026, 20:07. Lo edita solo la gestora, y al cerrar lo pone al día, hace commit y lo sube: reemplaza al brief de cierre. El tablero de Gabriel sale de aquí: https://claude.ai/artifact/58ZsCyquNQuR8coNZhap4c

**En una línea:** fase 5, los videos de los tres pilotos. Todo lo de los pilotos está en `main` desde el 30 nov: los errores y sus fallas, «En la práctica» con más presencia, el viento y su sonido, la cocina, el color, la luz y el pasto. Las piezas del motor, la voz y la previa de los tres están completas y aprobadas (1 dic); faltan las escenas más reales y el 4K.

- **`main`:** cc79b5a (1 dic, 16:23): las cuatro correcciones del amarre («sí las cuartro») y la luz C de la eslinga, sobre d2b9a70 (los ahorcados uno encima del otro). La suite, sola en la máquina: 1746 pasan en 4 min 38 s; las dos que se saltaron, porque la orden iba sin `NUDOS_RECURSOS`, pasan con él. La huella del atado sigue en 5b988b600b8b2c9c, la misma en A:.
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
1. Las cuatro correcciones del amarre y la luz C de la eslinga: en `main` (cc79b5a). El último cuadro de «Una sola eslinga», visto: sin borde en las esquinas. El corte a «En la práctica» salta 77 niveles (antes 44): se mira con las escenas nuevas.
2. Las escenas: aprobadas (1 dic); falta meterlas en el código y dibujar otra vez el campamento de los tres.
3. La falla del as de guía con la gaza al revés, con cuerda real: «Ya la probe con la gaza al revez y pasa igual que al vídeo» (1 dic). Con esa quedan comprobadas las fallas de los tres pilotos.
4. Las mejoras 20 y 21 a ciegas, y la 13 cuando haya ventana.
5. El 4K, de noche y solo en la máquina.

## Los frentes abiertos

T21e, el amarre flojo, «más presencia», el viento, el color y el campamento entraron a `main` juntos el 30 nov («No, todo junto», 29 nov).

| Frente | Archivo | Sesión | Lo que lo bloquea |
|---|---|---|---|
| El motor: la repisa, el error de la eslinga y los cuerpos | `tasks/t/t21e.md` | En `main`, con la mesa y la repisa atadas. La previa, aprobada (1 dic) | El 4K |
| El amarre flojo, y los ahorcados uno encima del otro | `tasks/t/amarre-flojo.md` | En `main`, con las cuatro correcciones y la luz C (cc79b5a). La previa, aprobada | El 4K |
| «En la práctica» con más presencia | `tasks/t/practica.md` | En `main`. La previa de los tres, aprobada (1 dic) | Las escenas y el 4K |
| El viento en el motor | `tasks/t/viento.md` | En `main`, con su sonido y el firme en una sola curva (la A). La comparación con las tres librerías, lista y sin correr (5675590) | La ventana de esta noche |
| El color del video, el ambiente, el campamento aclarado, el pasto, la tabla y el suelo | `tasks/t/librerias.md`, `tasks/t/campamento.md` | En `main`, con la tierra en pedazos y las previas a 32 muestras. «En la práctica» de los tres, aprobada | Las escenas |
| Las escenas del campamento, más reales | `tasks/t/escenas.md` | Aprobadas («Sí, entra», 1 dic). El clip del árbol, con la cuerda corregida; el poste en gris, dibujado. En el código desde las 16:24. Falta el suelo de adelante del reel de lejos y la memoria: con su Blender abierto quedaron 691 MB por comprometer | El código y sus cuadros. El poste, la corteza de sauce («Sí, la de sauce», 1 dic) |
| El video completo: los errores con sus cuerpos | `tasks/t/t22b.md` (punto 2) | En `main`. La previa, aprobada (1 dic) | El 4K |
| La utilería: la repisa, la mesa y el viento | `tasks/t/t22c.md` | En `main`. La previa, aprobada (1 dic) | Las escenas |
| Las mejoras aprobadas (3, 4, 5, 6, 9, 13, 15, 16, 19, 20 y 21) | `tasks/t/librerias.md` | La 19, hecha (30 nov). La 15 y la 16 las programa la sesión de T8; las demás, en su momento | Nada. Todo bajado. La 9, la 15 y la 16 entran después de los pilotos en 4K |
| Más rápido, el motor y el render | `tasks/t/velocidad.md` | Todo aprobado (1 dic): de la 24 a la 27 las programa T8; la 28 se mide esta noche; de la 29 a la 33, después de los pilotos | Las ventanas |
| Los 36 a la vez | `tasks/t/t19.md` | — | Espera a los pilotos en 4K |
| La cabeza de turco: el anillo (T8) | `tasks/t/t8.md` | Su entrada, ensayada en `claude/t8-sobre-main` (907f2b6): 397 pruebas pasan | Entra a `main` después de los pilotos en 4K, porque mueve la huella del atado. Entra en dos grupos («Sí, dos grupos», 1 dic) |
| El libro | `tasks/t/fase-6.md` | — | Espera a la fase 5 |

## Las sesiones vivas

Desde el 30 nov: una corrida pesada en el procesador y otra en la tarjeta a la vez; la suite, el 4K y la que use las dos cosas van solas (`docs/decisiones.md`). **La cola:** Gabriel salió (16:44). Medidos, de a uno: los núcleos rápidos (sin las mallas: «Sí, sáltalas»), la 28 (Vulkan y cinco ajustes: de 22 a 32 % menos en el estudio) y las mejoras del motor con el código de verdad (2,4 veces al atar). Las escenas en el código: la suite pasa sola (1862, 5 min 35 s, sobre 1c002fe), sin entrar a `main` hasta que Gabriel vea sus cuadros. Ahora, sola, la comparación del viento (desde las 20:08, 1 h 50). Los programas de Gabriel van primero.

| Sesión | Qué hace | Tipo | Id |
|---|---|---|---|
| «En la práctica» con más presencia | Prepara la medida de los ajustes de EEVEE en 4K (la 28), sin correrla | En marcha (desde las 16:41) | local_ea872171-e8f5-4440-845d-89bf873e5dd6 |
| Pruebas de librerías | Las escenas en el código (`claude/escenas-codigo`) | En marcha (desde las 16:24); la tarjeta, hasta las 22:00 | local_6f04867b-cb3a-4106-8c8a-c5312d95ccac |
| El viento en el motor | La comparación con las tres librerías, lista (1 h 50, calculado) | Quieta; su ventana, la tercera | local_2c11faa2-a1b5-4667-94e6-8d0828f0c815 |
| T21e: la repisa, el error de la eslinga y los cuerpos | La medida de los núcleos rápidos, lista (ffeff2a): 1 h 44 y 9 min con Blender | Espera su ventana, cerca de las 17:00 | local_7c98bbec-656a-4831-82ec-f5d206a42ebf |
| T8: el anillo de la cabeza de turco | La 16, la 24 y la 25, y después la 15, la 26 y la 27, en commits separados (`claude/motor-15-16`) | En marcha (desde las 16:24), un proceso | local_c2de7ba4-81be-4f9d-9e5c-13ca39d8efab |

La gestora: la que abrió Gabriel el 29 nov, 22:30.

## La fila de Gabriel (los primeros)

1. Al volver, de a una: las escenas en el código, la prueba a ciegas de la 28, los núcleos rápidos y el viento.

Cuando estén: las escenas en el código, los núcleos rápidos y la comparación con las tres librerías. La fila entera está en `tasks/gabriel.md`.

## La mudanza a D:

`build/` ya está en `D:\nudos\build`, con un enlace en A:, y los worktrees nuevos se crean en `D:\nudos\Worktrees`. El venv se mueve cuando las sesiones se detengan. `.git`, `entradas/`, `recursos/` y `revision/` se quedan en A: (`docs/entorno.md`, «Google Drive»).
