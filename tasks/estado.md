# Dónde estamos

Al 30 nov de 2026, 3:03. Lo edita solo la gestora, y al cerrar lo pone al día, hace commit y lo sube: reemplaza al brief de cierre. El tablero de Gabriel sale de aquí: https://claude.ai/artifact/58ZsCyquNQuR8coNZhap4c

**En una línea:** fase 5, los videos de los tres pilotos. El motor (T21e), la utilería (T22c) y el video (T22b) tienen hecho el as de guía, y falta la eslinga y el amarre; todo lo aprobado está en `main`.

- **`main`:** T22b integrada el 29 nov (cc842eb), con la suite entera pasando (1148 pruebas, en 2 min 59 s), y los archivos de `tasks/` separados encima.
- **El sitio:** publicado desde b954e11 (`gh-pages` 1d24562), con los 36 nudos. Desde entonces no cambió nada que mueva las fichas.
- **Por integrar, todo junto:** `claude/t22b-errores` (c67d24c) es el ensayo, sobre `main`: T21e (cfeb30f), «más presencia» (1a6ce35), la cocina de T22c (fadd0ef) y los errores en el video. La sesión de «más presencia» le está trayendo 873c269 de T21e (`fallas.py` y `cuerpos.py`, lo medido en la ventana del motor). Encima entra `claude/color-y-ambiente` (ada207c) sin choque, comprobado. Falta el viento (`claude/viento-codigo`, en curso). Lo que ató T21e vale al integrar si `video.codigo_atar()` con `NUDOS_MOTOR=1` empieza con `c5136b35a48689c9` y `fallas.py`, `cuerpos.py` y `acoplado.py` son los de 873c269. Está en `D:\nudos\ensayo-t21e\cuadros`.

## Las fases

| Fase | Qué es | Estado |
|---|---|---|
| 1 | El as de guía de principio a fin | Cerrada |
| 2 | Un piloto por tipo de nudo | Cerrada (T8 sigue abierta) |
| 3 | El paso de IA y la operación | Cerrada |
| 4 | Los 30 nudos restantes | Los 36 en el sitio; falta el anillo de la cabeza de turco (T8, para el final) |
| 5 | Blender, el motor de física y los videos | En curso |
| 6 | El libro y la primera edición | Espera a la fase 5 |

## El próximo punto de control

**La previa entera de los tres pilotos (T22b).** Para pasarlo, Gabriel tiene que ver las tres previas y aprobarlas, en `D:\nudos\previas\`. La del as de guía y la de la eslinga ya las vio; la del amarre no está aprobada. Para llegar, en orden:
1. Gabriel ve los cuadros del campamento aclarado y las pruebas del viento. El diseño de «En la práctica» con más presencia ya está aprobado (29 nov).
2. El motor entrega la repisa, el error de la eslinga y la falla del amarre (T21e), y la utilería los viste (T22c).
3. Una sola corrida vuelve a dibujar «En la práctica» de los pilotos con todo lo que la cambia.

## Los frentes abiertos

T21e, el amarre flojo, «más presencia» y el viento entran a `main` en una sola corrida (Gabriel, 29 nov: «No, todo junto»). El viento marca el ritmo. Se usa en 8 de las 36 escenas, y en otras 6 podría.

| Frente | Archivo | Sesión | Lo que lo bloquea |
|---|---|---|---|
| El motor: la repisa, el error de la eslinga y los cuerpos | `tasks/t/t21e.md` | El motor terminó a las 2:57 (873c269). Dibuja sus previas en la tarjeta y revisa las piezas | Cómo termina la eslinga con el error (la tabla queda de canto), y `referencia` |
| El amarre flojo, el error más común de los cuatro amarres | `tasks/t/amarre-flojo.md` | Las fichas de antes y después están en `D:\nudos\previas\t21e\fichas` | El diagonal y el redondo no caben, y en el trípode el flojo casi no se distingue |
| «En la práctica» con más presencia | `tasks/t/practica.md` | Terminada, en `claude/mas-presencia-codigo` (1a6ce35), con el orden para integrar | La integración, junto con T21e, el viento y el amarre flojo |
| El viento en el motor | `tasks/t/viento.md` | Diseño aprobado (30 nov); programa, sin corridas largas | El motor, que hoy usa T21e. La comparación con las tres librerías, también |
| El color del video y el ambiente | `tasks/t/librerias.md` | Terminado, en `claude/color-y-ambiente` (ada207c) | La integración. Gabriel los confirma en la previa |
| Pruebas de librerías: los materiales y el pasto | `tasks/t/librerias.md` | Preparada, sin Blender; las siete descargas, en D: (30 nov) | Una ventana de Blender de 45 min |
| El campamento aclarado: los cuadros | `tasks/t/campamento.md` | En la sesión de librerías, la primera pasada, sin tarjeta | Los cuadros en Blender esperan la tarjeta |
| El video completo: los errores con sus cuerpos | `tasks/t/t22b.md` (punto 2) | Terminado, en `claude/t22b-errores` (c67d24c), sin cuadros de verdad | Las piezas del motor de T21e, y después su previa |
| La utilería: la repisa y la mesa en la cocina | `tasks/t/t22c.md` | Terminada, en `claude/t22c-cocina` (fadd0ef), sin dibujar | La integración, después de T21e |
| Los 36 a la vez | `tasks/t/t19.md` | — | Espera a los pilotos en 4K |
| La cabeza de turco | `tasks/t/t8.md` | — | Gabriel la deja para el final |
| El libro | `tasks/t/fase-6.md` | — | Espera a la fase 5 |

## Las sesiones vivas

Desde el 30 nov: una corrida pesada en el procesador y otra en la tarjeta a la vez; la suite, el 4K y la que use las dos cosas van solas (`docs/decisiones.md`). **La cola:** en la tarjeta, las previas de T21e (ahora), los materiales y el pasto (45 min) y los cuadros del campamento; en el procesador, el motor del viento (ahora) y la `referencia` de T21e. La comparación de las tres librerías va sola.

| Sesión | Qué hace | Tipo | Id |
|---|---|---|---|
| «En la práctica» con más presencia | Trae 873c269 a `claude/t22b-errores` y mira sus planos con las piezas de verdad | Liviana | local_ea872171-e8f5-4440-845d-89bf873e5dd6 |
| Pruebas de librerías | El campamento aclarado, primera pasada sin tarjeta; después, los materiales y el pasto | Liviana (la tercera, con permiso del 30 nov) | local_6f04867b-cb3a-4106-8c8a-c5312d95ccac |
| El viento en el motor | Programa, y tiene el procesador desde las 3:01 | Pesada, en el procesador | local_2c11faa2-a1b5-4667-94e6-8d0828f0c815 |
| T21e: la repisa, el error de la eslinga y los cuerpos | Revisa las piezas y las fichas, y dibuja las previas | Pesada, en la tarjeta | local_7c98bbec-656a-4831-82ec-f5d206a42ebf |

La gestora: la que abrió Gabriel el 29 nov, 22:30.

## La fila de Gabriel (los primeros)

Nada por ahora. Cuando estén: las previas de T21e, las fichas que cambian (antes y después), la comparación del viento con las tres librerías, la página de los materiales y el pasto, y los cuadros del campamento aclarado. La fila entera está en `tasks/gabriel.md`.

## La mudanza a D:

`build/` ya está en `D:\nudos\build`, con un enlace en A:, y los worktrees nuevos se crean en `D:\nudos\Worktrees`. El venv se mueve cuando las sesiones se detengan. `.git`, `entradas/`, `recursos/` y `revision/` se quedan en A: (`docs/entorno.md`, «Google Drive»).
