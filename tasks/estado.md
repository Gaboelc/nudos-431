# Dónde estamos

Al 2 dic de 2026, 4:01. Lo edita solo la gestora, y al cerrar lo pone al día, hace commit y lo sube: reemplaza al brief de cierre. El tablero de Gabriel sale de aquí: https://claude.ai/artifact/58ZsCyquNQuR8coNZhap4c

**En una línea:** fase 5, los videos de los tres pilotos. Las escenas más reales, las cuatro correcciones del amarre, la luz C de la eslinga, y Vulkan con los cinco ajustes (la 28) y la 30 ya están en `main`. Antes del 4K faltan la previa de «En la práctica» de los tres con todo lo nuevo y las mejoras 20 y 21 a ciegas.

- **`main`:** 864a8c5 (1 dic, 22:30): Vulkan con los cinco ajustes de EEVEE en todo el video, también en «En la práctica» (la 28: «Sí, prográmala» y «Sí, pasa»), y el marco de la trenza con floats de Python, bit a bit (la 30: «Sí, antes del 4K»), sobre las escenas (96b06c3) y el amarre con la luz C (cc79b5a). La suite, sola: 1878 pasan en 5 min 31 s. Cambian las claves de los cuadros del video (el aspecto y la GPU); el atado no: su huella, con el motor (`NUDOS_MOTOR=1`), sigue en 5b988b600b8b2c9c, y los atados guardados de los tres valen.
- **El sitio:** publicado desde b42d621 (`gh-pages` bfcf3d3, 30 nov, 8:41), con los 36 nudos; las 36 direcciones responden. Solo cambió el visor (`recursos/escena.js`, el palo girado): el sitio no lleva el error ni los textos de la ficha, así que los cambios de las cinco fichas no se ven en línea. Esas fichas son PDF y salen al imprimir la edición.
- **Las piezas:** el atado y los errores de los tres y el toldo con viento están en `D:\nudos\cuadros`; lo de antes quedó al lado con `-hasta-30nov`. La huella del atado, 5b988b600b8b2c9c (calculada en A: el 1 dic).
- **Medido el 1 dic, con la máquina sola:** el motor con las seis mejoras ata 2,4 veces más rápido (T8, código de verdad); la 28, de 22 a 32 % menos en el estudio, sin diferencia a ciegas en 29 pares; los núcleos rápidos no ganan nada (no se programan); el viento: ninguna de las tres librerías vale la pena.

## Las fases

| Fase | Qué es | Estado |
|---|---|---|
| 1 | El as de guía de principio a fin | Cerrada |
| 2 | Un piloto por tipo de nudo | Cerrada (T8 sigue abierta) |
| 3 | El paso de IA y la operación | Cerrada |
| 4 | Los 30 nudos restantes | Los 36 en el sitio; falta el anillo de la cabeza de turco (T8), que entra después del 4K |
| 5 | Blender, el motor de física y los videos | En curso |
| 6 | El libro y la primera edición | T11 y T12, adelantados; T13 espera a la fase 5 |

## El avance

Es una estimación de la gestora por el trabajo que pide cada parte, no una medida de horas. Los pesos suman 100. Cada vez que una parte cambia de verdad se corrige lo hecho; los pesos los cambia Gabriel.

| Parte | Fase | Peso | Hecho | De dónde sale |
|---|---|---|---|---|
| El as de guía de principio a fin, los pilotos, el paso de IA y la operación | 1 a 3 | 14 | 100 | Cerradas |
| Los 36 nudos modelados, con el filtro 1 y en el sitio | 4 | 16 | 100 | 36 de 36 |
| El anillo de la cabeza de turco (T8) | 4 | 2 | 95 | El filtro 1, aprobado; su entrada, ensayada; falta entrar a `main` y al sitio, después de los pilotos en 4K |
| Las fichas en Blender, el motor, el aspecto, el sonido y el visor | 5 | 14 | 100 | T14 a T18, T20, T23 y T24 |
| El motor al atar, con el largo fijo | 5 | 6 | 100 | T21a a T21d |
| Los tres pilotos: errores, fallas, «En la práctica», viento, lugares y color | 5 | 10 | 100 | En `main`, con las piezas, la voz y las escenas nuevas, aprobadas |
| La previa y el 4K de los tres pilotos | 5 | 3 | 85 | Las previas, aprobadas; las escenas y las correcciones, en `main`; faltan la previa con todo lo nuevo y el 4K |
| Los lugares y los planos de los otros 33 | 5 | 8 | 15 | Los 33 textos, aprobados |
| Los 36 videos (T19) | 5 | 9 | 0 | Espera a los pilotos en 4K |
| El material inicial del libro (T11) | 6 | 4 | 0 | Espera a la fase 5 |
| Los anexos de la Wak y de la Tropa (T12) | 6 | 5 | 0 | Espera a la fase 5 |
| La edición 1 y la imprenta (T13) | 6 | 9 | 0 | Espera a la fase 5 |

## El próximo punto de control

**Los tres pilotos en 4K y en vertical (T22b).** El anterior, la previa entera de los tres, pasó el 1 dic. Para llegar, en orden:
1. Las mejoras 20 y 21, a ciegas: el color antes de los 8 bits y el video en 10 bits.
2. La previa de «En la práctica» de los tres, con las escenas, Vulkan y las 64 muestras: unas 2 a 3 h, sola. Se mira el corte de «Una sola eslinga» al campo (77 niveles con la luz C).
3. El 4K, de noche y solo en la máquina: el as de guía, unas 6 a 7 h.

## El flujo

Lo que dibuja el diagrama del tablero. Estado: hecho, ahora, sigue o después. «Falta» son horas de máquina o de trabajo, estimadas por la gestora con lo medido; no cuentan lo que Gabriel tarde en mirar. El 4K se cuenta con lo de hoy (as de guía 6,3 h con las escenas) menos lo que ahorra la 28.

| Paso | Estado | Quién | Falta |
|---|---|---|---|
| Las escenas del campamento, en `main` | hecho | Los números ABOK | Junta las tres dudas en un commit; la eslinga, después del 4K | En marcha | local_ec0620e3-cd93-442a-b5b5-0ba953bdece8 |
| Pruebas de librerías | Investiga el audio: mide las previas y busca librerías y técnicas (2 dic) | En marcha | local_6f04867b-cb3a-4106-8c8a-c5312d95ccac |
| Las cuatro del amarre y la luz C, en `main` | hecho | «Más presencia» | 0 |
| Las mediciones: motor, Blender, núcleos y viento | hecho | T8, «más presencia», T21e, viento | 0 |
| La malla liviana (29): solo en la previa | hecho | Gabriel decidió | 0 |
| La prueba que fallaba en la cola (31 y 33) | hecho | T8 | 0 |
| Vulkan con los cinco ajustes (28): programado y aprobado, también en «En la práctica» | hecho | «Más presencia» | 0 |
| La memoria: la foto del cielo, medida: nada baja sin que se vea | hecho | «Más presencia» | 0 |
| La 30, el marco rápido, lista en su rama | hecho | T21e | 0 |
| Fase 6: buscar librerías para el libro, y la propuesta | hecho | «Fase 6» | 0 |
| Fase 6: las preguntas de Gabriel, contestadas | hecho | Gabriel | 0 |
| Vulkan y la 30: la suite sola y a `main` | hecho | Gestora | 0 |
| Las mejoras 20 y 21, a ciegas: los pares, con los cuadros de la previa (solo procesador) | ahora | Pruebas de librerías, y Gabriel mira | 1,5 |
| La previa de los tres, con todo lo nuevo: hecha (23:12 a 2:30) y vista por Gabriel | hecho | Gestora | 0 |
| Antes del 4K: el cierre centrado del amarre y la eslinga, y los números de las vueltas de la eslinga | ahora | «Más presencia» | 2 |
| El audio: medir cómo suena y buscar cómo mejorarlo | ahora | Pruebas de librerías | 3 |
| Los números ABOK: todo decidido (2 dic); los once cambios de los no pilotos, a `main` con la suite; la eslinga, sin número, después del 4K | ahora | «ABOK» y gestora | 0,5 |
| Los tres pilotos en 4K | sigue | De noche, sola | 15 |
| El motor en dos grupos, y T8 a `main` | después | T8 | 4 |
| Las previas y la cola (29, 31, 32 y 33) | después | T21e y T8 | 1,5 |
| Los otros 33 nudos (T19) | después | Todas | 190 |
| Fase 6: T11, T12 y la cursiva B, aprobados por Gabriel (2 dic) | hecho | Gabriel | 0 |
| Fase 6: la página 79 en PDF, lista; Gabriel se la manda a la dirigencia | ahora | Gabriel | 0 |
| Fase 6: la portada D2 entera en Blender (la prueba, aprobada) | ahora | «Fase 6» | 1 |
| Fase 6 a `main`: T11, T12, la cursiva y la portada (4c7564b; 1911 pruebas, solas) | hecho | Gestora | 0 |

## Los frentes abiertos

| Frente | Archivo | Sesión | Lo que lo bloquea |
|---|---|---|---|
| El motor: la repisa, el error de la eslinga y los cuerpos | `tasks/t/t21e.md` | En `main`, con la mesa y la repisa atadas. La previa, aprobada (1 dic) | El 4K |
| El amarre flojo, y los ahorcados uno encima del otro | `tasks/t/amarre-flojo.md` | En `main`, con las cuatro correcciones y la luz C (cc79b5a). La previa, aprobada | El 4K |
| «En la práctica» con más presencia | Centra el cierre del amarre y la eslinga, y numera las vueltas de la eslinga (2 dic) | En marcha | local_ea872171-e8f5-4440-845d-89bf873e5dd6 |
| Las escenas del campamento, más reales | `tasks/t/escenas.md` | En `main` (96b06c3), con la corteza de sauce, el óvalo y las previas a 64. La memoria del 4K, medida: con x264 a 8 hilos quedan unos 7 GB | La previa de los tres y el 4K |
| Más rápido, el motor y el render | `tasks/t/velocidad.md` | Todo decidido (1 dic). La 28 (Vulkan y cinco ajustes) y la 30, antes del 4K; el motor (15, 16, 24 a 27), en dos grupos después; la 29, solo en la previa; 31 y 33, «como están»; los núcleos rápidos, no. La 28 y la 30, en `main` (864a8c5) | La 20 y la 21 a ciegas; el motor, después del 4K |
| El video completo: los errores con sus cuerpos | `tasks/t/t22b.md` (punto 2) | En `main`. La previa, aprobada (1 dic) | El 4K |
| La utilería: la repisa, la mesa y el viento | `tasks/t/t22c.md` | En `main`. La previa, aprobada (1 dic) | El 4K |
| El color del video, el ambiente, el pasto, la tabla y el suelo | `tasks/t/librerias.md`, `tasks/t/campamento.md` | En `main`. Quedan las mejoras 20 y 21 a ciegas, y la 13 | La prueba a ciegas de la 20 y la 21 |
| La cabeza de turco: el anillo (T8) | `tasks/t/t8.md` | Su entrada, ensayada en `claude/t8-sobre-main`; el sello del primer grupo, ensayado en una copia | Entra a `main` después de los pilotos en 4K, en dos grupos («Sí, dos grupos», 1 dic) |
| El viento en el motor | `tasks/t/viento.md` | Cerrado. En `main`, con su sonido y el firme en una sola curva (la A). La comparación, hecha: ninguna librería vale la pena («Sí, como está», 1 dic) | Nada |
| Los 36 a la vez | `tasks/t/t19.md` | — | Espera a los pilotos en 4K |
| El libro | `tasks/t/fase-6.md` | T11 y T12, en `main` (4c7564b), aprobados; la portada, por ver | T13 espera a T19 y a D8 (la imprenta) |

## Las sesiones vivas

Desde el 30 nov: una corrida pesada en el procesador y otra en la tarjeta a la vez; la suite, el 4K y la que use las dos cosas van solas (`docs/decisiones.md`). **La cola:** la tarjeta, a ratos para las previas cortas de «Más presencia» (el cierre y los números); el procesador, para las medidas del audio. El 4K, cuando estén esas correcciones y la 20 y la 21.

| Sesión | Qué hace | Tipo | Id |
|---|---|---|---|
| «En la práctica» con más presencia | Entregó Vulkan con los cinco ajustes y la medida del cielo, en `main` (864a8c5) | Quieta | local_ea872171-e8f5-4440-845d-89bf873e5dd6 |
| T21e: la repisa, el error de la eslinga y los cuerpos | Entregó la 30 sola, en `main` (864a8c5), y la 29 y la 32 (`claude/previas-29-30-32-sobre-main`; la 29, solo en la previa) | Quieta | local_7c98bbec-656a-4831-82ec-f5d206a42ebf |
| T8: el anillo de la cabeza de turco | Entregó la 31 y la 33 arregladas (`claude/cola-31-33-main`); el motor en dos grupos (`claude/motor-15-16`) | Quieta | local_c2de7ba4-81be-4f9d-9e5c-13ca39d8efab |
| Fase 6: librerías del libro, y después T11 y T12 | T11, T12 y la cursiva, en `main`; prepara cuatro propuestas de portada | En marcha | local_f2dbb069-2a1f-48ec-abef-f467b58bafaa |
| Pruebas de librerías | Entregó las escenas en el código, ya en `main` | Quieta | local_6f04867b-cb3a-4106-8c8a-c5312d95ccac |
| El viento en el motor | Entregó la comparación (59f4252); nada pendiente | Quieta | local_2c11faa2-a1b5-4667-94e6-8d0828f0c815 |

La gestora: la que abrió Gabriel el 29 nov, 22:30.

## La fila de Gabriel (los primeros)

Nada por ahora.

Cuando estén: las mejoras 20 y 21 a ciegas, y la previa de los tres con todo lo nuevo. La fila entera está en `tasks/gabriel.md`.

## La mudanza a D:

`build/` ya está en `D:\nudos\build`, con un enlace en A:, y los worktrees nuevos se crean en `D:\nudos\Worktrees`. El venv se mueve cuando las sesiones se detengan. `.git`, `entradas/`, `recursos/` y `revision/` se quedan en A: (`docs/entorno.md`, «Google Drive»).
