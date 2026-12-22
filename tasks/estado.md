# Dónde estamos

Al 22 dic de 2026, 4:13. Lo edita solo la gestora, y al cerrar lo pone al día, hace commit y lo sube: reemplaza al brief de cierre. El tablero de Gabriel sale de aquí: https://claude.ai/artifact/58ZsCyquNQuR8coNZhap4c

**En una línea:** fase 5. Los tres pilotos están terminados y en el sitio. De los otros 33, los lugares y los planos están en `main`; ahora se termina de atar cada nudo y de armar su escena de «En la práctica», y después vienen las previas enteras y los 4K.

- **`main`:** los ocho nudos que no ataban entraron el 21 dic (928bd784; la suite entera, sola: 3173 pruebas en 94 archivos, 0 fallas). Lo de después, hasta el 22 dic, son documentos y una limpieza chica.
- **El prusik está mal** (Gabriel, 22 dic: «si sigues tirando del firme se desata»): la ficha publicada, la nueva y el video llevan los tramos por encima de la gaza. La forma correcta, con la gaza cruzada por encima de los tramos («Sí, como la derecha»), la corrige su sesión, sin motor ni tarjeta. Su página en el sitio muestra desde hoy un aviso en lugar de los pasos («Sí, publícalo»).
- **El orden para integrar:** la previa rápida (no mueve huellas), el atado de los 33, las escenas, la rama nueva de no-atan y el prusik, cuando esté corregido (sale del primer lugar). Cada una con su suite entera sola y su ventana; el atado, además, con la comparación de los 36.
- **El sitio:** publicado desde 434696f (6 dic), con los 36 nudos y los videos de los tres pilotos; el 22 dic, solo la página del prusik, con el aviso (`gh-pages` 2680821, comprobado en línea). `main` lleva además el paso 4 nuevo del tensor ajustable, que espera su filtro 1: hasta entonces, se publica con `--solo`.
- **Las piezas atadas:** en `D:/nudos/cuadros`. Las vigentes de las escenas: `constrictor-21dic-c`, `tensor-ajustable-21dic-c`, `margarita-21dic-b` y `nudo-de-liberacion-rapida-lugar-c` (aguanta la ráfaga de 10 N y se suelta con el tirón de 20 N, según las escenas). Las de los tres pilotos son del 3 dic y su huella ya no coincide con `main`: correr `video` en un piloto lo ata y lo dibuja entero otra vez. No hace falta, porque sus videos están aprobados y el sitio copia `videos/`.
- **El git, limpio el 22 dic:** 53 ramas locales ya enteras en `main`, borradas, con respaldo (`docs/entorno.md`, «Lo que vive fuera de git»). Con el sí de Gabriel, también 11 ramas de GitHub, cuatro worktrees viejos y los 168 GB de previas de los tres pilotos: D: quedó con 462 GB libres.
- **La revisión del proyecto** (22 dic): qué se limpió, qué frena y qué se puede mejorar, en `tasks/t/revision-22dic.md`.

## Las fases

| Fase | Qué es | Estado |
|---|---|---|
| 1 | El as de guía de principio a fin | Cerrada |
| 2 | Un piloto por tipo de nudo | Cerrada |
| 3 | El paso de IA y la operación | Cerrada |
| 4 | Los 30 nudos restantes | Cerrada |
| 5 | Blender, el motor de física y los videos | En curso |
| 6 | El libro y la primera edición | T11 y T12, adelantados; T13 espera a la fase 5 |

## El avance

Es una estimación de la gestora por el trabajo que pide cada parte, no una medida de horas. Los pesos suman 100. Cada vez que una parte cambia de verdad se corrige lo hecho; los pesos los cambia Gabriel.

| Parte | Fase | Peso | Hecho | De dónde sale |
|---|---|---|---|---|
| El as de guía de principio a fin, los pilotos, el paso de IA y la operación | 1 a 3 | 14 | 100 | Cerradas |
| Los 36 nudos modelados, con el filtro 1 y en el sitio | 4 | 16 | 100 | 36 de 36 |
| El anillo de la cabeza de turco (T8) | 4 | 2 | 100 | En `main` (3 dic) y en el sitio (6 dic) |
| Las fichas en Blender, el motor, el aspecto, el sonido y el visor | 5 | 14 | 100 | T14 a T18, T20, T23 y T24 |
| El motor al atar, con el largo fijo | 5 | 6 | 100 | T21a a T21d |
| Los tres pilotos: errores, fallas, «En la práctica», viento, lugares y color | 5 | 10 | 100 | En `main`, con las piezas, la voz y las escenas nuevas, aprobadas |
| La previa y el 4K de los tres pilotos | 5 | 3 | 100 | La previa con todo lo nuevo y el 4K, hechos y aprobados («Ya los ví, está bien», 3 dic) |
| Los lugares y los planos de los otros 33 | 5 | 8 | 100 | Los 33 textos, los lugares y los planos de cada nudo, aprobados y en `main` |
| Los 36 videos (T19) | 5 | 9 | 0 | Ningún 4K de los 33 está dibujado: faltan sus previas enteras |
| El material inicial del libro (T11) | 6 | 4 | 100 | En `main` desde el 2 dic (4c7564b), con la portada D2; aprobado por Gabriel |
| Los anexos de la Wak y de la Tropa (T12) | 6 | 5 | 100 | En `main` desde el 2 dic (4c7564b), «Sí, como están»; lo que responda la dirigencia de la Tropa entra antes de T13 |
| La edición 1 y la imprenta (T13) | 6 | 9 | 0 | Espera a la fase 5 |

## El próximo punto de control

**Las previas de los 33.** Para pasarlo, Gabriel ve la previa entera de cada nudo, con su apretado y su escena. Antes faltan las integraciones de arriba. Los 4K no se corren hasta tener las 33 («Entonces si no son el video final para que lo voy a correr?», 10 dic).

## El flujo

Lo que dibuja el diagrama del tablero. Estado: hecho, ahora, sigue o después. «Falta» son horas de máquina, y solo se pone cuando hay una medida.

| Paso | Estado | Quién | Falta |
|---|---|---|---|
| Los tres pilotos: el 4K, el reel y la copia del visor | hecho | Gabriel | 0 |
| Los lugares y los planos de los 33, en `main` | hecho | «Lugares de T19» y «Los planos de los 33» | 0 |
| Los ocho nudos que no ataban, en `main` | hecho | «Los nudos que todavía no atan» | 0 |
| El prusik: la ficha y el video están mal, se desata; se corrige con la gaza por encima | ahora | «El prusik en el video» | 0 |
| El apretado de la silla de bombero (los del español y del arnés, aprobados: la B) | ahora | «Los nudos que todavía no atan» | 0 |
| El ballestrinque doble, atado en su lugar (la liberación rápida, hecha) | ahora | «El atado de los 33» | 0 |
| Las escenas de «En la práctica» de los 33 | ahora | «Las escenas de “En la práctica” de los 33» | 0 |
| La previa rápida, aprobada; faltan sus últimas pruebas e integrarla | ahora | «La previa rápida de cada nudo» | 0 |
| El aspecto: la mesa, elegida (la D, el naranja más vivo); siguen la luz de «En la práctica», y la tarjeta y la cuerda | ahora | «El aspecto de los videos» | 0 |
| Integrar el atado, las escenas y lo último de no-atan | sigue | Gestora | 0 |
| Las previas enteras de los 33, vistas por Gabriel | sigue | Todas | 0 |
| Los 4K de los 33 (estimación del 3 dic) | después | Gabriel, de noche | 160 |
| El libro: la edición 1 (T13) | después | «Fase 6» | 9 |

## Los frentes abiertos

| Frente | Archivo | Dónde va | Lo que lo bloquea |
|---|---|---|---|
| El atado de los 33 | `tasks/t/atado-33.md` | En su rama, `atado-33-fug3` | El ballestrinque doble en su lugar |
| Los nudos de dos cuerdas | `tasks/t/dos-cuerdas.md` | El prusik, en `claude/prusik-sobre-main-2`: se corrige | La lámina, y otro filtro 1 con cuerda |
| Los nudos que no ataban | `tasks/t/no-atan.md` | En `main`; lo nuevo, en `claude/no-atan-silla-espanol` | La silla entera, que Gabriel la vea |
| Las escenas de los 33 | `tasks/t/escenas-33.md` | En su rama, `claude/escenas-33-549ea1` | Las piezas del atado y la tarjeta |
| La previa rápida | `tasks/t/previa-rapida.md` (en su rama) | Aprobada (22 dic), en `claude/previa-rapida-06b916` | Sus últimas pruebas y la suite |
| El aspecto de los videos | `tasks/t/aspecto-videos.md` (en su rama) | La mesa, elegida; sigue la luz | La tarjeta, y lo que elija Gabriel |
| El atado por paso y lo que queda de la suite | `tasks/t/revision-22dic.md` | Aprobados | Las integraciones |
| YouTube | `tasks/t/youtube.md` | Gabriel sube el as de guía; los números, del 24 al 31 dic | Gabriel |
| El libro | `tasks/t/fase-6.md` | T11 y T12, en `main` | T13 espera a los videos y a la imprenta (D8) |

## Las sesiones vivas

El motor, en varias sesiones a la vez; la tarjeta, de a una (`CLAUDE.md`). Lo que hizo cada una está en su archivo de tarea.

| Sesión | Qué hace | Tipo | Id |
|---|---|---|---|
| El prusik en el video | Corrige los cruces, los textos y la voz; después, la lámina | En marcha | local_56a42590-3b12-4691-9aa2-f50a1f167d7b |
| El atado de los 33 | El ballestrinque doble 2, un último intento; después, los nudos viejos | En marcha | local_9ece8602-e5a4-4e6f-900a-e8c484665039 |
| Los nudos que todavía no atan | La previa entera de la silla, con la previa rápida | En marcha | local_bf30ee69-4618-4038-894c-5b83d5e19692 |
| Las escenas de «En la práctica» de los 33 | La liberación, el saco en Blender y las tomas del grupo 3; el tendedero y el asta vertical, aprobados | En marcha | local_da61a81c-0fbc-4731-af40-6c9ed8ace463 |
| La previa rápida de cada nudo | Las últimas pruebas; después pide la ventana de la suite | En marcha | local_1f238737-561d-4916-a560-3a3561f2560c |
| El aspecto de los videos: mesa, luz y cuerda | Las láminas para elegir, de a una; ahora la luz | En marcha | local_2c1ac54a-090a-4adb-8b9d-3e4c154c38d5 |
| YouTube: subir los videos y crecer en vistas | Espera los números del as de guía, del 24 al 31 dic | Quieta | local_a60b4d76-d16d-48b3-87cb-e69861dc82bd |
| El reel que nombra el nudo; Lugares de T19; T8 | Terminadas, en `main`; se pueden archivar cuando Gabriel diga | Quieta | local_ea872171, local_6f04867b y local_c2de7ba4 |

La gestora abrió el 21 dic en la mañana (local_e994bdae-c658-4d33-80d7-069406598189).

## La fila de Gabriel (los primeros)

La fila entera está en `tasks/gabriel.md`.

## La mudanza a D:

`build/` ya está en `D:\nudos\build`, con un enlace en A:, y los worktrees nuevos se crean en `D:\nudos\Worktrees`. El venv se mueve cuando las sesiones se detengan. `.git`, `entradas/`, `recursos/` y `revision/` se quedan en A: (`docs/entorno.md`, «Google Drive»).
