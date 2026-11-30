# Dónde estamos

Al 30 nov de 2026, 5:36. Lo edita solo la gestora, y al cerrar lo pone al día, hace commit y lo sube: reemplaza al brief de cierre. El tablero de Gabriel sale de aquí: https://claude.ai/artifact/58ZsCyquNQuR8coNZhap4c

**En una línea:** fase 5, los videos de los tres pilotos. El motor (T21e), la utilería (T22c) y el video (T22b) tienen hecho el as de guía, y falta la eslinga y el amarre; todo lo aprobado está en `main`.

- **`main`:** T22b integrada el 29 nov (cc842eb), con la suite entera pasando (1148 pruebas, en 2 min 59 s), y los archivos de `tasks/` separados encima.
- **El sitio:** publicado desde b954e11 (`gh-pages` 1d24562), con los 36 nudos. Desde entonces no cambió nada que mueva las fichas.
- **Por integrar, todo junto:** `claude/t22b-errores` (94567fb) es el ensayo, sobre `main`: T21e (hasta ef3c82a, con la foto C del trípode), «más presencia», la cocina de T22c y los errores en el video, con las piezas de verdad. Faltan por traer: lo último de T21e (75adea3, con la foto C del trípode; su pose sale de `python -m nudos --motor girar amarre-tripode`, que le falta a `docs/comandos.md`), el viento (`claude/viento-codigo`, b31ddd5, que ya trae 09b1b8e con un merge: al integrar se pasan sus commits uno por uno), su utilería (`claude/t22c-viento`, 5fd1abf) y `claude/color-y-ambiente` (ada207c). Lo que ató T21e vale al integrar si `video.codigo_atar()` con `NUDOS_MOTOR=1` empieza con `c5136b35a48689c9` y `fallas.py`, `cuerpos.py` y `acoplado.py` son los de e68d80b (comprobado en 09b1b8e; el viento tampoco los toca). Está en `D:\nudos\ensayo-t21e\cuadros`.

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
| El motor: la repisa, el error de la eslinga y los cuerpos | `tasks/t/t21e.md` | Las seis respuestas, aplicadas (75adea3), y los errores guardados otra vez | `referencia` y `comparar`, que piden el procesador |
| El amarre flojo, el error más común de los cuatro amarres | `tasks/t/amarre-flojo.md` | Las cinco fichas, aprobadas sin volver a atar (30 nov) | La integración. Publicar, después, con permiso |
| «En la práctica» con más presencia | `tasks/t/practica.md` | Terminada, en `claude/mas-presencia-codigo` (1a6ce35), con el orden para integrar | La integración, junto con T21e, el viento y el amarre flojo |
| El viento en el motor | `tasks/t/viento.md` | Programado, en `claude/viento-codigo` (b31ddd5): la escena entera, 0 fallas. Corre desde cero, del primer paso al viento (50 min, desde las 4:59) | Su utilería, la comparación con las tres librerías (sola) y el sonido en la lona |
| El color del video y el ambiente | `tasks/t/librerias.md` | Terminado, en `claude/color-y-ambiente` (ada207c) | La integración. Gabriel los confirma en la previa |
| El pasto y las hojas, y la tabla | `tasks/t/librerias.md` | Aprobados (30 nov); su código, en la sesión de librerías | Nada |
| El campamento aclarado | `tasks/t/campamento.md` | Aprobado (30 nov); su código, en la sesión de librerías | Nada |
| El video completo: los errores con sus cuerpos | `tasks/t/t22b.md` (punto 2) | En `claude/t22b-errores` (2eaf0e1): faltan las mallas de los cuerpos (92 s por cuadro) y el último cuadro de la falla, en curso | Su previa, que va en la integración |
| La utilería: la repisa y la mesa en la cocina | `tasks/t/t22c.md` | Terminada, dentro de `claude/t22b-errores`, sin dibujar | La integración |
| La utilería del viento: la cumbrera, los lados, el tensor y las anclas | `tasks/t/t22c.md` | Terminada, en `claude/t22c-viento` (5fd1abf), con ocho tomas corregidas por los cuadros clave | Que Gabriel vea los cuadros clave |
| Los 36 a la vez | `tasks/t/t19.md` | — | Espera a los pilotos en 4K |
| La cabeza de turco | `tasks/t/t8.md` | — | Gabriel la deja para el final |
| El libro | `tasks/t/fase-6.md` | — | Espera a la fase 5 |

## Las sesiones vivas

Desde el 30 nov: una corrida pesada en el procesador y otra en la tarjeta a la vez; la suite, el 4K y la que use las dos cosas van solas (`docs/decisiones.md`). **La cola:** en la tarjeta, nadie (después, los cuadros del pasto y la tabla); en el procesador, el motor del viento (hasta cerca de las 5:50) y después la `referencia` de T21e. La comparación de las tres librerías va sola.

| Sesión | Qué hace | Tipo | Id |
|---|---|---|---|
| «En la práctica» con más presencia | Entregó los cuadros clave; arregla las mallas y el último cuadro, sin tarjeta | Liviana | local_ea872171-e8f5-4440-845d-89bf873e5dd6 |
| Pruebas de librerías | Programa el campamento aclarado, el pasto y las hojas, y la tabla, sin tarjeta | Liviana (la tercera, con permiso del 30 nov) | local_6f04867b-cb3a-4106-8c8a-c5312d95ccac |
| El viento en el motor | Terminó el código (b31ddd5); ata la escena del toldo desde cero | Pesada, en el procesador | local_2c11faa2-a1b5-4667-94e6-8d0828f0c815 |
| T21e: la repisa, el error de la eslinga y los cuerpos | Sacó las cinco fichas; espera el procesador para `referencia` | Liviana por ahora | local_7c98bbec-656a-4831-82ec-f5d206a42ebf |

La gestora: la que abrió Gabriel el 29 nov, 22:30.

## La fila de Gabriel (los primeros)

1. Los cuadros clave: el prusik delante del nudo.
2. La puntita de la lona y las arrugas de la esquina.
3. La repisa, con la mesa al lado.

Cuando estén: el motor del viento atado desde cero, la comparación con las tres librerías, la previa de los tres pilotos y tu permiso para publicar las cinco fichas. La fila entera está en `tasks/gabriel.md`.

## La mudanza a D:

`build/` ya está en `D:\nudos\build`, con un enlace en A:, y los worktrees nuevos se crean en `D:\nudos\Worktrees`. El venv se mueve cuando las sesiones se detengan. `.git`, `entradas/`, `recursos/` y `revision/` se quedan en A: (`docs/entorno.md`, «Google Drive»).
