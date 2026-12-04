# Dónde estamos

Al 3 dic de 2026, 23:03. Lo edita solo la gestora, y al cerrar lo pone al día, hace commit y lo sube: reemplaza al brief de cierre. El tablero de Gabriel sale de aquí: https://claude.ai/artifact/58ZsCyquNQuR8coNZhap4c

**En una línea:** fase 5, los videos de los tres pilotos. Todo lo de antes del 4K está en `main` (adee2d5): la previa aprobada, el cierre C, los números de la eslinga, los dos cambios del audio y la portada. Sigue el 4K de los tres, de noche, que lanza Gabriel.

- **`main`:** 43f5a7c (3 dic, 3:15): la mejora 34 (dos Blender en el estudio y la mesa del 4K y del reel: −20 % el estudio, −25 % la mesa, −24 % el reel, medido con la máquina sola), sobre el cierre C (adee2d5), el audio y la portada (a747fee). La suite, sola: 1948 pasan. **La huella del atado cambió a dd2f087ef728eee3 por Windows, no por el código:** el reinicio de Windows Update del 2 dic subió la compilación de 26200 a 26300, y la huella la incluye (`cache._plataforma`). Los tres pilotos ya se volvieron a atar con ella (2 dic, de 17:05 a 21:19) y valen. Ponytail, apagado.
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
| El anillo de la cabeza de turco (T8) | 4 | 2 | 95 | El filtro 1, aprobado; su entrada, ensayada; falta entrar a `main` y al sitio; los pilotos ya están aprobados (3 dic) |
| Las fichas en Blender, el motor, el aspecto, el sonido y el visor | 5 | 14 | 100 | T14 a T18, T20, T23 y T24 |
| El motor al atar, con el largo fijo | 5 | 6 | 100 | T21a a T21d |
| Los tres pilotos: errores, fallas, «En la práctica», viento, lugares y color | 5 | 10 | 100 | En `main`, con las piezas, la voz y las escenas nuevas, aprobadas |
| La previa y el 4K de los tres pilotos | 5 | 3 | 85 | Las previas, aprobadas; las escenas y las correcciones, en `main`; faltan la previa con todo lo nuevo y el 4K |
| Los lugares y los planos de los otros 33 | 5 | 8 | 15 | Los 33 textos, aprobados |
| Los 36 videos (T19) | 5 | 9 | 0 | Los pilotos, aprobados (3 dic); espera lo de después de los pilotos |
| El material inicial del libro (T11) | 6 | 4 | 0 | Espera a la fase 5 |
| Los anexos de la Wak y de la Tropa (T12) | 6 | 5 | 0 | Espera a la fase 5 |
| La edición 1 y la imprenta (T13) | 6 | 9 | 0 | Espera a la fase 5 |

## El próximo punto de control

**Lo de después de los pilotos.** Los tres pilotos en 4K, aprobados por Gabriel («Ya los ví, está bien», 3 dic). Antes de la cola de los otros 33 faltan: la eslinga sin número ABOK; las previas y la cola (29, 31, 32 y 33), puestas al día sobre el sello y el avance; T8 y el motor en dos grupos; y la medida de los tres ajustes, con la tarjeta sola. En ese orden («Sï, en el orden que me dijiste», 3 dic).

## El flujo

Lo que dibuja el diagrama del tablero. Estado: hecho, ahora, sigue o después. «Falta» son horas de máquina o de trabajo, estimadas por la gestora con lo medido; no cuentan lo que Gabriel tarde en mirar. El 4K se cuenta con lo de hoy (as de guía 6,3 h con las escenas) menos lo que ahorran la 28 y la 34.

| Paso | Estado | Quién | Falta |
|---|---|---|---|
| Las escenas del campamento, en `main` | hecho | Pruebas de librerías | 0 |
| Las cuatro del amarre y la luz C, en `main` | hecho | «Más presencia» | 0 |
| Vulkan con los cinco ajustes (28) y la 30, en `main` | hecho | «Más presencia», T21e y gestora | 0 |
| La previa de los tres, con todo lo nuevo (23:12 a 2:30), vista por Gabriel | hecho | Gestora | 0 |
| Fase 6 a `main`: T11, T12 y la cursiva (4c7564b; 1911 pruebas, solas) | hecho | «Fase 6» y gestora | 0 |
| Los números ABOK: todo decidido por Gabriel | hecho | «ABOK» y Gabriel | 0 |
| Los números de las vueltas de la eslinga: aprobados (c3354c5); entran a `main` con el cierre | hecho | Gabriel | 0 |
| El cierre C, el empate y los números de la eslinga, en `main` (adee2d5; 1947 pruebas, solas) | hecho | Gestora | 0 |
| La portada D2: la final, igual al boceto (88c1e74) | hecho | «Fase 6» y Gabriel | 0 |
| El audio: los dos cambios, programados (9bc0e41); entran sin el par final («de una, sin los pares») | hecho | Pruebas de librerías y Gabriel | 0 |
| La portada y el audio, en `main` (a747fee; 1928 pruebas, solas) | hecho | Gestora | 0 |
| Las mejoras 20 y 21, a ciegas: Gabriel no vio diferencia en ninguno de los diez pares; no se aplican | hecho | Gabriel | 0 |
| Los once números ABOK, en `main` (290caa5; 1911 pruebas, solas) | hecho | Gestora | 0 |
| Los tres pilotos en 4K, con su reel y su copia del visor: listos (el amarre a las 7:06 y la eslinga a las 12:21 del 3 dic, sin fallas; los nueve archivos, con su duración) | hecho | Gabriel, sola | 0 |
| Gabriel mira los tres pilotos en 4K y sus reels: «Ya los ví, está bien» (3 dic) | hecho | Gabriel | 0 |
| 34. Dos Blender en el estudio, la mesa y el reel: en `main` (43f5a7c; −20 a −25 %) | hecho | «Más presencia» y gestora | 0 |
| Los lugares de T19 (`claude/lugares-t19`): el comedor y la cocina primero («Sí, comedor y cocina», 3 dic), en código; cada descarga, de a una (la primera, el farol). La página de prueba de cada lugar, con una ventana de tarjeta | ahora | «Pruebas de librerías» | 12 |
| Que un 4K ya hecho no se vuelva a dibujar, y los seis videos de los pilotos, comprobados con Edge sin Blender: en `main` con el avance (228477c) | hecho | «Que un 4K ya hecho…» y gestora | 0 |
| La eslinga sin número ABOK, en `main` (2e4173e; 1990 pruebas, solas, con la 29, la 32 y los decimales). El video no cambia; falta regenerar su ficha y su visor (se construyen solos; publicarlos se le pide a Gabriel) | hecho | «ABOK» y gestora | 0 |
| El motor en dos grupos, y T8 a `main`: el grupo 1, en `main` y los pilotos, sellados. El grupo 2 (la 15, la 26 y la 27; `claude/t8-grupo2-main`, 4f7248d): con el motor, 33 iguales, la silla con su ruido y dos reversos en otra pose (vuelta de escota y ocho doble), aceptados por Gabriel («Sí, aceptarlos», 3 dic). Sigue la ventana: sin el motor, lo atado de los pilotos y la suite; después el sello | ahora | T8 | 1,5 |
| La 29 (solo en la previa), la 31, la 32 y la 33, en `main` (7a72a39 y 0add508; 2000 pruebas, solas; las claves de los cuadros no cambian). Falta verlas con un nudo de verdad | hecho | T21e, T8 y gestora | 0 |
| El porcentaje del avance con dos decimales, en `main` (693b685) | hecho | «El avance del render…» y gestora | 0 |
| El sello del 4K y el avance en una línea, en `main` (228477c; 1974 pruebas, solas; una prueba de `test_color` necesitaba `planos` en su montaje de mentira). Falta ver el avance en una terminal con un video de verdad | hecho | Gestora | 0 |
| Los tres ajustes (sin trazado, el enfoque sin temblor y 24 muestras), en los 33, con la memoria a 5500 MB: en `main` (ab40689; 2024 pruebas, solas), sin «En la práctica» ni los pilotos. Ahora, dos cuadros en un Blender de verdad. «En la práctica» se mide aparte («Sí, medirlos», 3 dic), después del grupo 2 | sigue | «Más presencia» | 0,7 |
| Los otros 33 nudos (T19) | después | Todas | 160 |
| El libro: la edición 1 (T13) | después | «Fase 6» | 9 |

## Los frentes abiertos

| Frente | Archivo | Sesión | Lo que lo bloquea |
|---|---|---|---|
| El motor: la repisa, el error de la eslinga y los cuerpos | `tasks/t/t21e.md` | En `main`, con la mesa y la repisa atadas. La previa, aprobada (1 dic) | El 4K |
| El amarre flojo, y los ahorcados uno encima del otro | `tasks/t/amarre-flojo.md` | En `main`, con las cuatro correcciones y la luz C (cc79b5a). La previa, aprobada | El 4K |
| «En la práctica» con más presencia | `tasks/t/practica.md` | En `main`, con las dos correcciones y la 34 (43f5a7c). La previa de los tres, aprobada (2 dic) | El 4K |
| Las escenas del campamento, más reales | `tasks/t/escenas.md` | En `main` (96b06c3), con la corteza de sauce, el óvalo y las previas a 64. La memoria del 4K, medida: con x264 a 8 hilos quedan unos 7 GB | La previa de los tres y el 4K |
| Más rápido, el motor y el render | `tasks/t/velocidad.md` | Todo decidido (1 dic). La 28 (Vulkan y cinco ajustes) y la 30, antes del 4K; el motor (15, 16, 24 a 27), en dos grupos después; la 29, solo en la previa; 31 y 33, «como están»; los núcleos rápidos, no. La 28 y la 30, en `main` (864a8c5) | El motor, después del 4K. Con dos Blender la tarjeta es el límite: medir sin trazado, el enfoque sin temblor y 24 muestras para los otros 33, después del 4K («Sí, después del 4K», 3 dic) |
| El video completo: los errores con sus cuerpos | `tasks/t/t22b.md` (punto 2) | En `main`. La previa, aprobada (1 dic) | El 4K |
| La utilería: la repisa, la mesa y el viento | `tasks/t/t22c.md` | En `main`. La previa, aprobada (1 dic) | El 4K |
| El color del video, el ambiente, el pasto, la tabla y el suelo | `tasks/t/librerias.md`, `tasks/t/campamento.md` | En `main`. Quedan las mejoras 20 y 21 a ciegas, y la 13 | La prueba a ciegas de la 20 y la 21 |
| La cabeza de turco: el anillo (T8) | `tasks/t/t8.md` | Su entrada, ensayada en `claude/t8-sobre-main`; el sello del primer grupo, ensayado en una copia | Entra a `main` después de los pilotos en 4K, en dos grupos («Sí, dos grupos», 1 dic) |
| El viento en el motor | `tasks/t/viento.md` | Cerrado. En `main`, con su sonido y el firme en una sola curva (la A). La comparación, hecha: ninguna librería vale la pena («Sí, como está», 1 dic) | Nada |
| Los 36 a la vez | `tasks/t/t19.md` | — | Los pilotos, aprobados (3 dic); espera lo de después de los pilotos |
| El libro | `tasks/t/fase-6.md` | T11 y T12, en `main` (4c7564b), aprobados; la portada D2, en Blender; la página 79, aprobada por la dirigencia de la Tropa (2 dic) | T13 espera a T19 y a D8 (la imprenta) |
| Las referencias ABOK | `tasks/t/abok.md` | En `main` (290caa5): los once cambios; la eslinga, sin número, después del 4K | El 4K |

## Las sesiones vivas

Desde el 30 nov: una corrida pesada en el procesador y otra en la tarjeta a la vez; la suite, el 4K y la que use las dos cosas van solas (`docs/decisiones.md`). **La cola:** terminada (3 dic, 12:21, sin fallas): el amarre en 187 min y la eslinga en 315, con dos Blender. La de las 3:25 había vuelto a dibujar entero el as de guía, que ya estaba hecho; Gabriel la cortó y la relanzó a las 3:59 sin él, y sus 21 GB sueltos se borraron. A las 14:00 la PC se apagó de golpe (Kernel-Power 41, sin pantalla azul ni botón; no fue Windows Update: la compilación sigue en 26300 y no entró ningún parche), con la cola ya terminada; no se perdió nada. El sello del 4K y el avance en una línea, en `main` (228477c, 3 dic). Queda en `%TEMP%` una carpeta `nudos-armado-3bo2b42d` (1,2 GB) del corte del 2 dic: borrarla se le pregunta a Gabriel. Ojo con Windows Update: un reinicio corta la cola y una compilación nueva de Windows cambia la huella del atado.

| Sesión | Qué hace | Tipo | Id |
|---|---|---|---|
| «En la práctica» con más presencia | Programa el reel con la frase que nombra el nudo; después, la medida de «En la práctica» (espera la ventana) | Trabajando | local_ea872171-e8f5-4440-845d-89bf873e5dd6 |
| Fase 6: librerías del libro, y después T11 y T12 | T11, T12, la cursiva y la portada final, en `main` | Quieta | local_f2dbb069-2a1f-48ec-abef-f467b58bafaa |
| Pruebas de librerías | Arma el comedor y la cocina de los lugares de T19, en código, y baja el farol, la manta del saco, el termo, el bidón y la tabla de picar (sin máquina hasta su ventana) | Trabajando | local_6f04867b-cb3a-4106-8c8a-c5312d95ccac |
| Los números ABOK | La eslinga sin número, en `main` (2e4173e); nada pendiente | Quieta | local_ec0620e3-cd93-442a-b5b5-0ba953bdece8 |
| T21e: la repisa, el error de la eslinga y los cuerpos | La 29 y la 32, en `main` (7a72a39) | Quieta | local_7c98bbec-656a-4831-82ec-f5d206a42ebf |
| T8: el anillo de la cabeza de turco | Con la ventana: el grupo 2, sin el motor, lo atado de los pilotos y la suite | Trabajando | local_c2de7ba4-81be-4f9d-9e5c-13ca39d8efab |
| T19: todos los nudos a la vez | Abierta por error (3 dic) y parada al empezar: Gabriel pedía los lugares, no T19. Quieta | Quieta | local_1856916b-1e03-4ace-9b1c-bee189740c54 |
| YouTube: subir los videos y crecer en vistas | Entregó el estudio de la promoción pagada (806a0db): esperar a 5 a 10 videos y la prueba A/B, y probar con $100 | Quieta | local_a60b4d76-d16d-48b3-87cb-e69861dc82bd |
| El viento en el motor | Cerrado; nada pendiente | Quieta | local_2c11faa2-a1b5-4667-94e6-8d0828f0c815 |
| Que un 4K ya hecho no se vuelva a dibujar | En `main` (228477c); nada pendiente | Quieta | local_0ce6cabf-79f9-42d5-a6ed-f4d0ceb106d7 |
| El avance del render, en una línea con la hora de fin | En `main` (228477c y 693b685); falta verlo en una terminal con un video de verdad | Quieta | local_b95350a4-1f9d-45ad-9b3f-f4527a5dce13 |

La gestora: la que abrió Gabriel el 29 nov, 22:30.

## La fila de Gabriel (los primeros)

Mirar el 4K del amarre y la eslinga cuando termine (corre desde las 3:59, unas 8 h). En pausa: las descargas de los lugares de T19. Sin prisa: preguntarle a la imprenta (D8) y las fallas con cuerda. La fila entera está en `tasks/gabriel.md`.

## La mudanza a D:

`build/` ya está en `D:\nudos\build`, con un enlace en A:, y los worktrees nuevos se crean en `D:\nudos\Worktrees`. El venv se mueve cuando las sesiones se detengan. `.git`, `entradas/`, `recursos/` y `revision/` se quedan en A: (`docs/entorno.md`, «Google Drive»).
