# Dónde estamos

Al 30 nov de 2026, 8:13. Lo edita solo la gestora, y al cerrar lo pone al día, hace commit y lo sube: reemplaza al brief de cierre. El tablero de Gabriel sale de aquí: https://claude.ai/artifact/58ZsCyquNQuR8coNZhap4c

**En una línea:** fase 5, los videos de los tres pilotos. Todo lo de los pilotos está programado y aprobado: los errores y sus fallas, «En la práctica» con más presencia, el viento, la cocina, el color y la luz. Se está integrando; después vienen la voz y la previa de los tres.

- **`main`:** T22b integrada el 29 nov (cc842eb), con la suite entera pasando (1148 pruebas, en 2 min 59 s), y los archivos de `tasks/` separados encima.
- **El sitio:** publicado desde b954e11 (`gh-pages` 1d24562), con los 36 nudos. Desde entonces no cambió nada que mueva las fichas.
- **Por integrar, todo junto:** `claude/integracion` (a1f80f5), 75 commits en línea sobre `main`, con todo menos el campamento y el pasto más suave, que entran al final (9c66d7e, 304ddc1, 6ecdc16, 0ddf820 y 4412444). Comprobado por la gestora: frente al ensayo de las ramas solo cambian el color, el script de los textos (borrado) y los archivos de la gestora. Falta: los cuadros en la tarjeta, la `referencia` de después, la suite sola y `main`. Lo que queda después, en orden y con tiempos, está en `tasks/t/practica.md` de esa rama.

## Las fases

| Fase | Qué es | Estado |
|---|---|---|
| 1 | El as de guía de principio a fin | Cerrada |
| 2 | Un piloto por tipo de nudo | Cerrada (T8 sigue abierta) |
| 3 | El paso de IA y la operación | Cerrada |
| 4 | Los 30 nudos restantes | Los 36 en el sitio; falta el anillo de la cabeza de turco (T8, para el final) |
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
| Los tres pilotos: errores, fallas, «En la práctica», viento, lugares y color | 5 | 10 | 85 | Programado y aprobado; faltan la integración y la voz |
| La previa y el 4K de los tres pilotos | 5 | 3 | 10 | Las previas del 29 nov; faltan las nuevas y el 4K |
| Los lugares y los planos de los otros 33 | 5 | 8 | 15 | Los 33 textos, aprobados |
| Los 36 videos (T19) | 5 | 7 | 0 | Espera a los pilotos en 4K |
| El material inicial del libro (T11) | 6 | 4 | 0 | Espera a la fase 5 |
| Los anexos de la Wak y de la Tropa (T12) | 6 | 5 | 0 | Espera a la fase 5 |
| La edición 1 y la imprenta (T13) | 6 | 9 | 0 | Espera a la fase 5 |

## El próximo punto de control

**La previa entera de los tres pilotos (T22b).** Para pasarlo, Gabriel tiene que ver las tres previas y aprobarlas, en `D:\nudos\previas\`. Ahí confirma también el color A, el ambiente, el viento en la lona y el crujido de la cuerda fuera del viento. Para llegar, en orden:
1. La integración: los 20 cuadros que confirman, la `referencia` de después, la suite entera y `main`.
2. Copiar lo atado, y volver a atar la mesa, la repisa y la pose del trípode (14 min).
3. La voz de los pilotos: 19 locuciones (30 min de tarjeta).
4. La previa y el reel de los tres (unas 7 horas de tarjeta, estimadas). Puede ir primero uno.

## Los frentes abiertos

T21e, el amarre flojo, «más presencia» y el viento entran a `main` en una sola corrida (Gabriel, 29 nov: «No, todo junto»). El viento marca el ritmo. Se usa en 8 de las 36 escenas, y en otras 6 podría.

| Frente | Archivo | Sesión | Lo que lo bloquea |
|---|---|---|---|
| El motor: la repisa, el error de la eslinga y los cuerpos | `tasks/t/t21e.md` | La `referencia` de antes terminó (7:12); corre los modelos de la de después | La tarjeta, para sus imágenes |
| El amarre flojo, el error más común de los cuatro amarres | `tasks/t/amarre-flojo.md` | Las cinco fichas, aprobadas sin volver a atar (30 nov) | La integración. Publicar, después, con permiso |
| «En la práctica» con más presencia | `tasks/t/practica.md` | Terminada, en `claude/mas-presencia-codigo` (1a6ce35), con el orden para integrar | La integración, junto con T21e, el viento y el amarre flojo |
| El viento en el motor | `tasks/t/viento.md` | Terminado (b1cdbc5). Su sonido, programado en `claude/viento-sonido` (50be755) y comprobado: unido con la integración, sin conflictos, 239 pruebas pasan y la huella del atado no cambia | Aprobado: «El 2» (30 nov). Se une a la integración cuando «más presencia» y T21e terminen con ella. La comparación con las tres librerías, sola en la máquina |
| El color del video y el ambiente | `tasks/t/librerias.md` | Terminado, en `claude/color-y-ambiente` (ada207c) | La integración. Gabriel los confirma en la previa |
| El pasto y las hojas, y la tabla | `tasks/t/librerias.md` | Terminados, con el pasto más suave (4412444); entran a la integración | Los cuadros que confirman |
| El campamento aclarado | `tasks/t/campamento.md` | Terminado, en la misma rama; entra a la integración | Los cuadros que confirman |
| El video completo: los errores con sus cuerpos | `tasks/t/t22b.md` (punto 2) | Terminado, en `claude/t22b-errores` (2b872f0): la tabla se apoya en la mesa al caer | Su previa, después de integrar |
| La utilería: la repisa y la mesa en la cocina | `tasks/t/t22c.md` | Terminada, dentro de `claude/t22b-errores`, sin dibujar | La integración |
| La utilería del viento: la cumbrera, los lados, el tensor y las anclas | `tasks/t/t22c.md` | Terminada, en `claude/t22c-viento` (836c36c), con las tres respuestas de los cuadros clave | Once cuadros y dos clips en Blender, desde la integración |
| Los 36 a la vez | `tasks/t/t19.md` | — | Espera a los pilotos en 4K |
| La cabeza de turco | `tasks/t/t8.md` | — | Gabriel la deja para el final |
| El libro | `tasks/t/fase-6.md` | — | Espera a la fase 5 |

## Las sesiones vivas

Desde el 30 nov: una corrida pesada en el procesador y otra en la tarjeta a la vez; la suite, el 4K y la que use las dos cosas van solas (`docs/decisiones.md`). **La cola:** en la tarjeta, los 20 cuadros de «más presencia» y después las imágenes de la `referencia`; en el procesador, los modelos de la `referencia`. Después, sola: la suite. La comparación de las tres librerías va sola.

| Sesión | Qué hace | Tipo | Id |
|---|---|---|---|
| «En la práctica» con más presencia | Entregó los 20 cuadros, los 3 clips y la corrección de la orilla de la lona (2f81bb8); su último push es e8d286b | Quieta | local_ea872171-e8f5-4440-845d-89bf873e5dd6 |
| Pruebas de librerías | Terminó el pasto más suave (4412444) | Quieta | local_6f04867b-cb3a-4106-8c8a-c5312d95ccac |
| El viento en el motor | Entregó el sonido del viento en la lona | Quieta | local_2c11faa2-a1b5-4667-94e6-8d0828f0c815 |
| T21e: la repisa, el error de la eslinga y los cuerpos | Dibuja las imágenes de la `referencia` de después (desde las 7:39) y corre `comparar` | Pesada, en la tarjeta | local_7c98bbec-656a-4831-82ec-f5d206a42ebf |

La gestora: la que abrió Gabriel el 29 nov, 22:30.

## La fila de Gabriel (los primeros)

1. La matriz de banda y PyPardiso: ¿sale la banda, y PyPardiso solo en el toldo?
2. Las descargas de las mejoras aprobadas (unos 16 MB).

Cuando estén: la previa de los tres pilotos, la comparación con las tres librerías y tu permiso para publicar las cinco fichas. La fila entera está en `tasks/gabriel.md`.

## La mudanza a D:

`build/` ya está en `D:\nudos\build`, con un enlace en A:, y los worktrees nuevos se crean en `D:\nudos\Worktrees`. El venv se mueve cuando las sesiones se detengan. `.git`, `entradas/`, `recursos/` y `revision/` se quedan en A: (`docs/entorno.md`, «Google Drive»).
