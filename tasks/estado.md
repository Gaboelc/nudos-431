# Dónde estamos

Al 30 nov de 2026, 1:56. Lo edita solo la gestora, y al cerrar lo pone al día, hace commit y lo sube: reemplaza al brief de cierre. El tablero de Gabriel sale de aquí: https://claude.ai/artifact/58ZsCyquNQuR8coNZhap4c

**En una línea:** fase 5, los videos de los tres pilotos. El motor (T21e), la utilería (T22c) y el video (T22b) tienen hecho el as de guía, y falta la eslinga y el amarre; todo lo aprobado está en `main`.

- **`main`:** T22b integrada el 29 nov (cc842eb), con la suite entera pasando (1148 pruebas, en 2 min 59 s), y los archivos de `tasks/` separados encima.
- **El sitio:** publicado desde b954e11 (`gh-pages` 1d24562), con los 36 nudos. Desde entonces no cambió nada que mueva las fichas.
- **Por integrar, todo junto,** en este orden: `claude/t21e-codigo` (cfeb30f), la del viento (hoy, solo su diseño: 3a4b4f7), `claude/mas-presencia-codigo` (1a6ce35), `claude/t22c-cocina` (fadd0ef), `claude/t22b-errores` (en curso) y `claude/color-y-ambiente` (ada207c). Lo que ate T21e en su ventana vale al integrar si `video.codigo_atar()` con `NUDOS_MOTOR=1` empieza con `c5136b35a48689c9`.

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
| El motor: la repisa, el error de la eslinga y los cuerpos | `tasks/t/t21e.md` | Programado entero, en `claude/t21e-codigo` (cfeb30f) | La ventana del motor (unos 75 min) y después la de Blender, cuando el viento suelte la máquina. A `main` entra en una sola corrida |
| El amarre flojo, el error más común de los cuatro amarres | `tasks/t/amarre-flojo.md` | Programado en la sesión de T21e; falta atarlo | La misma ventana. Después, que Gabriel vea el antes y el después de las fichas |
| «En la práctica» con más presencia | `tasks/t/practica.md` | Terminada, en `claude/mas-presencia-codigo` (1a6ce35), con el orden para integrar | La integración, junto con T21e, el viento y el amarre flojo |
| El viento en el motor | `tasks/t/viento.md` | Abierta: usa el motor mientras T21e solo diseña | Que Gabriel vea las pruebas y apruebe el diseño |
| El color del video y el ambiente | `tasks/t/librerias.md` | Terminado, en `claude/color-y-ambiente` (ada207c) | La integración. Gabriel los confirma en la previa |
| Pruebas de librerías: los materiales y el pasto | `tasks/t/librerias.md` | Preparada, sin Blender; las siete descargas, en D: (30 nov) | Una ventana de Blender de 45 min |
| El campamento aclarado: los cuadros | `tasks/t/campamento.md` | Poco render, por abrir | Se abre cuando el viento suelte la tarjeta |
| El video completo: los errores con sus cuerpos | `tasks/t/t22b.md` (punto 2) | En la sesión de «más presencia», sin tarjeta | La previa espera a los de arriba |
| La utilería: la repisa y la mesa en la cocina | `tasks/t/t22c.md` | Terminada, en `claude/t22c-cocina` (fadd0ef), sin dibujar | La integración, después de T21e |
| Los 36 a la vez | `tasks/t/t19.md` | — | Espera a los pilotos en 4K |
| La cabeza de turco | `tasks/t/t8.md` | — | Gabriel la deja para el final |
| El libro | `tasks/t/fase-6.md` | — | Espera a la fase 5 |

## Las sesiones vivas

| Sesión | Qué hace | Tipo | Id |
|---|---|---|---|
| «En la práctica» con más presencia | Terminó la cocina de T22c (fadd0ef); sigue con los errores de T21e en el video, sin tarjeta | Liviana | local_ea872171-e8f5-4440-845d-89bf873e5dd6 |
| Pruebas de librerías | Terminó el color A y el ambiente (ada207c); espera la ventana de Blender para los materiales y el pasto | Liviana (la tercera, con permiso del 30 nov) | local_6f04867b-cb3a-4106-8c8a-c5312d95ccac |
| El viento en el motor | El diseño, con pruebas que se ven, y se detiene | Pesada por ahora | local_2c11faa2-a1b5-4667-94e6-8d0828f0c815 |
| T21e: la repisa, el error de la eslinga y los cuerpos | Su ventana está lista en una copia de ensayo (c7c73e5, en D:); empieza cuando el viento termine de dibujar | Espera la máquina | local_7c98bbec-656a-4831-82ec-f5d206a42ebf |

La gestora: la que abrió Gabriel el 29 nov, 22:30.

## La fila de Gabriel (los primeros)

Nada por ahora. Cuando estén: las previas del viento, con sus cinco preguntas, la página de los materiales y el pasto, las previas de T21e, las fichas que cambian (antes y después) y los cuadros del campamento aclarado. La fila entera está en `tasks/gabriel.md`.

## La mudanza a D:

`build/` ya está en `D:\nudos\build`, con un enlace en A:, y los worktrees nuevos se crean en `D:\nudos\Worktrees`. El venv se mueve cuando las sesiones se detengan. `.git`, `entradas/`, `recursos/` y `revision/` se quedan en A: (`docs/entorno.md`, «Google Drive»).
