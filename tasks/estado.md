# Dónde estamos

Al 30 nov de 2026, 6:15. Lo edita solo la gestora, y al cerrar lo pone al día, hace commit y lo sube: reemplaza al brief de cierre. El tablero de Gabriel sale de aquí: https://claude.ai/artifact/58ZsCyquNQuR8coNZhap4c

**En una línea:** fase 5, los videos de los tres pilotos. El motor (T21e), la utilería (T22c) y el video (T22b) tienen hecho el as de guía, y falta la eslinga y el amarre; todo lo aprobado está en `main`.

- **`main`:** T22b integrada el 29 nov (cc842eb), con la suite entera pasando (1148 pruebas, en 2 min 59 s), y los archivos de `tasks/` separados encima.
- **El sitio:** publicado desde b954e11 (`gh-pages` 1d24562), con los 36 nudos. Desde entonces no cambió nada que mueva las fichas.
- **Por integrar, todo junto:** «más presencia» arma `claude/integracion`, lineal sobre `main`, con T21e (6c54e35), «más presencia», la cocina, los errores (`claude/t22b-errores`, 2b872f0), el viento (`claude/viento-codigo`, a6af78b), su utilería (`claude/t22c-viento`, 836c36c) y `claude/color-y-ambiente` (ada207c). `claude/campamento-y-materiales` (304ddc1) entra al final, cuando se vea en Blender. Lo que ató T21e vale si `video.codigo_atar()` con `NUDOS_MOTOR=1` empieza con `c5136b35a48689c9` y `fallas.py`, `cuerpos.py` y `acoplado.py` son los de e68d80b; está en `D:\nudos\ensayo-t21e\cuadros`. El toldo atado desde cero está en `D:\nudos\viento\desde-cero` (huella 0d140a34c8d20115).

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
| El motor: la repisa, el error de la eslinga y los cuerpos | `tasks/t/t21e.md` | Corre la `referencia` de «antes», con `main` | La de «después», con la rama de integración |
| El amarre flojo, el error más común de los cuatro amarres | `tasks/t/amarre-flojo.md` | Las cinco fichas, aprobadas sin volver a atar (30 nov) | La integración. Publicar, después, con permiso |
| «En la práctica» con más presencia | `tasks/t/practica.md` | Terminada, en `claude/mas-presencia-codigo` (1a6ce35), con el orden para integrar | La integración, junto con T21e, el viento y el amarre flojo |
| El viento en el motor | `tasks/t/viento.md` | Terminado (a6af78b): la escena desde cero, 0 fallas. Hace la página de escucha del viento en la lona | La comparación con las tres librerías, sola en la máquina |
| El color del video y el ambiente | `tasks/t/librerias.md` | Terminado, en `claude/color-y-ambiente` (ada207c) | La integración. Gabriel los confirma en la previa |
| El pasto y las hojas, y la tabla | `tasks/t/librerias.md` | Programados en la misma rama; se comprueban en Blender | Que Gabriel vea el pasto alrededor de las juntas |
| El campamento aclarado | `tasks/t/campamento.md` | Programado, en `claude/campamento-y-materiales` (304ddc1); se comprueba en Blender | Nada |
| El video completo: los errores con sus cuerpos | `tasks/t/t22b.md` (punto 2) | Terminado, en `claude/t22b-errores` (2b872f0): la tabla se apoya en la mesa al caer | Su previa, después de integrar |
| La utilería: la repisa y la mesa en la cocina | `tasks/t/t22c.md` | Terminada, dentro de `claude/t22b-errores`, sin dibujar | La integración |
| La utilería del viento: la cumbrera, los lados, el tensor y las anclas | `tasks/t/t22c.md` | Terminada, en `claude/t22c-viento` (836c36c), con las tres respuestas de los cuadros clave | Once cuadros y dos clips en Blender, desde la integración |
| Los 36 a la vez | `tasks/t/t19.md` | — | Espera a los pilotos en 4K |
| La cabeza de turco | `tasks/t/t8.md` | — | Gabriel la deja para el final |
| El libro | `tasks/t/fase-6.md` | — | Espera a la fase 5 |

## Las sesiones vivas

Desde el 30 nov: una corrida pesada en el procesador y otra en la tarjeta a la vez; la suite, el 4K y la que use las dos cosas van solas (`docs/decisiones.md`). **La cola:** en la tarjeta, librerías (el campamento, el pasto y la tabla) y después los once cuadros de «más presencia»; en el procesador, la `referencia` de T21e. Después, sola: la suite. La comparación de las tres librerías va sola.

| Sesión | Qué hace | Tipo | Id |
|---|---|---|---|
| «En la práctica» con más presencia | Arma la rama de integración, con un proceso | Liviana | local_ea872171-e8f5-4440-845d-89bf873e5dd6 |
| Pruebas de librerías | Dibuja los cuadros del campamento, el pasto y la tabla con el código (10 min) | Pesada, en la tarjeta | local_6f04867b-cb3a-4106-8c8a-c5312d95ccac |
| El viento en el motor | La página de escucha del viento en la lona, con un proceso | Liviana | local_2c11faa2-a1b5-4667-94e6-8d0828f0c815 |
| T21e: la repisa, el error de la eslinga y los cuerpos | La `referencia` de `main`, desde las 6:16 | Pesada, en el procesador | local_7c98bbec-656a-4831-82ec-f5d206a42ebf |

La gestora: la que abrió Gabriel el 29 nov, 22:30.

## La fila de Gabriel (los primeros)

Nada por ahora. Cuando estén: el motor del viento atado desde cero, la comparación con las tres librerías, la previa de los tres pilotos y tu permiso para publicar las cinco fichas. La fila entera está en `tasks/gabriel.md`.

## La mudanza a D:

`build/` ya está en `D:\nudos\build`, con un enlace en A:, y los worktrees nuevos se crean en `D:\nudos\Worktrees`. El venv se mueve cuando las sesiones se detengan. `.git`, `entradas/`, `recursos/` y `revision/` se quedan en A: (`docs/entorno.md`, «Google Drive»).
