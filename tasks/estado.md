# Dónde estamos

Al 8 dic de 2026, 16:55. Lo edita solo la gestora, y al cerrar lo pone al día, hace commit y lo sube: reemplaza al brief de cierre. El tablero de Gabriel sale de aquí: https://claude.ai/artifact/58ZsCyquNQuR8coNZhap4c

**En una línea:** fase 5. Los tres pilotos están terminados: el 4K, el reel y la copia del visor, aprobados («Ya los ví, está bien», 3 dic) y en el sitio. Ahora, los otros 33 (T19): los lugares, aprobados y en `main` (a9bc237, 8 dic); el atado de los 33, en su rama (el fugitivo 3, a ver en su previa); después, los planos de cada nudo y la cola de videos.

- **`main`:** de234f0 (3 dic, 23:55): el grupo 2 del motor (la 15, la 26 y la 27), sobre T8, el grupo 1, los tres ajustes y la memoria a 5500. La suite del grupo 2, sola: 2041 pasan. **La huella del atado es 7e5c9c06cc8bb734** (antes 9b5d477f7e9245e0, con el grupo 1). Los 4K de los pilotos, aprobados, no cambian si no se vuelven a dibujar. Ponytail, apagado.
- **El sitio:** publicado desde 434696f (`gh-pages` a1a8349, 6 dic, 21:20), con los 36 nudos, el anillo de la cabeza de turco y los videos de los tres pilotos en su visor; las 36 direcciones responden y los tres videos se sirven. Para publicar hubo que quitarles el atributo de solo lectura a tres carpetas de `build/sitio/recursos/vendor` (`fuentes`, `three` y la de arriba): `exportar._limpiar` ya las borra (128c7fc, «Sí, arréglalo», 6 dic; con su prueba).
- **Las piezas:** en `D:/nudos/cuadros`. Las de los tres pilotos son las del grupo 2 (huella 7e5c9c06cc8bb734, sin sellar; Gabriel, 3 dic), y `video` las toma sin atar. Las de antes, selladas con el grupo 1, en `D:/nudos/cuadros-antes-de-g2` (con su LEEME); sirven con `main` en a3c3ca8 para corregir un piloto sin dibujarlo entero.
- **Ojo, los sellos de los pilotos (4 dic, «Más presencia», en seco):** con las piezas del grupo 2 en `D:/nudos/cuadros`, ningún sello de los seis videos de los pilotos coincide (el nombre de cada cuadro sale de la posición de la cuerda). Correr `video` en un piloto, con `main` o con cualquier rama, lo vuelve a dibujar entero (unas 5 h el 4K). No hace falta: los videos están hechos y aprobados, y el sitio copia `videos/`. Si alguna vez hay que corregir uno: `main` en a3c3ca8 con `D:/nudos/cuadros-antes-de-g2`.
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
| La previa y el 4K de los tres pilotos | 5 | 3 | 100 | La previa con todo lo nuevo y el 4K, hechos y aprobados («Ya los ví, está bien», 3 dic) |
| Los lugares y los planos de los otros 33 | 5 | 8 | 50 | Los 33 textos y los lugares (comedor, cocina, tienda, leña, asta, árboles, fogón, almacén y arroyo), aprobados y en `main` (8 dic); faltan los planos de cada nudo |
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
| El motor en dos grupos, y T8 a `main`: el grupo 1 y el grupo 2, en `main` (de234f0; 2041 pruebas, solas). La eslinga, con la punta suelta distinta a mitad del paso 3 y del error, aceptada; las piezas del grupo 2, guardadas sin sellar en `D:/nudos/cuadros`, con respaldo (Gabriel, 3 dic) | hecho | T8 y gestora | 0 |
| La 29 (solo en la previa), la 31, la 32 y la 33, en `main` (7a72a39 y 0add508; 2000 pruebas, solas; las claves de los cuadros no cambian). Falta verlas con un nudo de verdad | hecho | T21e, T8 y gestora | 0 |
| El porcentaje del avance con dos decimales, en `main` (693b685) | hecho | «El avance del render…» y gestora | 0 |
| El sello del 4K y el avance en una línea, en `main` (228477c; 1974 pruebas, solas; una prueba de `test_color` necesitaba `planos` en su montaje de mentira). Falta ver el avance en una terminal con un video de verdad | hecho | Gestora | 0 |
| Los tres ajustes (sin trazado, el enfoque sin temblor y 24 muestras), en los 33, con la memoria a 5500 MB: en `main` (ab40689; 2024 pruebas, solas), sin «En la práctica» ni los pilotos. Ahora, dos cuadros en un Blender de verdad. «En la práctica» se mide aparte («Sí, medirlos», 3 dic), después del grupo 2 | sigue | «Más presencia» | 0,7 |
| Los otros 33 nudos (T19): el atado con el motor de `main`, hecho (5 y 6 dic, Gabriel): 2 atan sin fallas, 13 con fallas y 18 no se atan; la lista, en `tasks/t/t19.md` | después | Todas | 160 |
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
| El reel que nombra el nudo y la medida de «En la práctica» | Las dos ramas, en `main` (4 dic): el reel (feb2de9; 1988 pruebas, solas) y «En la práctica» de los 33 sin temblor y a 24 muestras (6418fe5; 1984 pruebas, solas; test_armado y test_tarjetas juntas, 119). El guion nuevo de «En la práctica» no ha corrido en un Blender de verdad: la primera corrida mira un cuadro antes de seguir | Quieta | local_ea872171-e8f5-4440-845d-89bf873e5dd6 |
| Lugares de T19: el fogón | Aprobados: el comedor, la cocina, la tienda, la leña, el asta y los árboles («Sí, apruebo», 7 dic, 0b44849). El fogón (d4a701c, `claude/lugares-t19`): la olla de aluminio tiznado, la pila partida y la cadena de eslabones quedaron. «El fogon con el suelo arreglado y el fuego se ve como un .png puesto, me gustaría que se viera más realista y un poco más grande» (7 dic): tierra quemada dentro del aro, y el fuego con volumen, realista y un poco más grande; En 4123174, la tierra quemada del aro quedó; el fuego en 3D se veía macizo. «Simulación de fuego» (7 dic): el fuego, con la simulación de fuego y humo de Blender (Mantaflow), calculada una vez; hecho en 37947bf: Mantaflow a 160, un OpenVDB de 18 MB, con humo; la llama mide 36 d (29 cm). «Con la llama más alta» (7 dic, 271fb7e): se recalcula con el quemado a 1,35, para unos 44 d (35 cm), sin llegar a la olla; hecho en 0a0688c: la llama llega a 47 d (38 cm) y quedan 20 d (16 cm) de aire hasta la olla, a la que solo llega el humo; pasan las 54 pruebas de los lugares. «Sí, apruebo» (7 dic, 98a3a78): el fogón queda aprobado. Los 7 cálculos viejos del fuego (44 MB), a la papelera («A la papelera», 7 dic). El almacén, dibujado sin las cajas (e90f7b8; 58 pruebas): el perchero con cinco adujas en ganchos en S, el toldo verde, el bidón, el balde y el saco; los palos del perchero y la viga, de 4 cm (no 8 y 6) para atarlos con el amarre cuadrado de la ficha. La caja: «La 01, sin letras» (7 dic, e956780), `wooden_crate_01` (Poly Haven, CC0, 8,29 MB); bajada (md5 comprobado) y puesta bajo el toldo, con el farol y el hacha en la tapa (c9f724e; 59 pruebas). «se podría ver como la imagen adjuntada. tambien añadir más tipos de cuerdas, de cabuya y otras al almacen» (7 dic): las adujas, en manojo como la referencia (no un marco plano), y más cuerdas, de cabuya y otras; cada descarga nueva se le pide a Gabriel. Hecho en 50486f9 y bd5a709, sin descargas ni tocar specs/adujado.yaml: siete ganchos (blanca, cabuya de 12 mm, mecate amarillo de 10 mm, la negra, azul, cabuya de 8 mm y ámbar de 6 mm), torcidas de tres cabos hechas en código, y las adujas en manojo; el seno que abraza todavía sale a cada lado como una oreja. Pasan las 59 pruebas de los lugares y las 14 con Blender. «Pedir cambios» (8 dic): cerrar las orejas en la copia del almacén y una cabuya más áspera, de fibra natural. Hecho en 4caa37c y 311767d: sin orejas (los 93 cruces iguales, 0,938 d lo mínimo) y la cabuya mate, con los cabos hondos; la pelusa no sale de la cuerda (haría falta pelo en 3D). «Sí, apruebo» (8 dic): el almacén queda aprobado. Ahora, el arroyo: «Sí, bájala» (8 dic) a `river_small_rocks` (Poly Haven, CC0, 12,2 MB), su única descarga, bajada con md5 (965a99a). Dibujado en cb42f93: el cauce, el agua, el puente y el balde con la eslinga y el as de guía (copias del motor, se rehacen al integrar el atado). El cauce se veía como una zanja pareja y gris. «Sí, todo lo que dijiste pero quiero que se vea muy realista» (8 dic): cauce irregular y curvo, orillas de tierra con pasto, la foto del lecho solo en lo mojado, piedras sueltas y agua que se lea como agua; el puente y el balde quedan. «Se podrían añadir plantas que están al borde de los arroyos y pecesitos» (8 dic): plantas de orilla y peces chicos. La tierra de la orilla: «La de musgo» (8 dic), `brown_mud_leaves_01` (Poly Haven, CC0, 14,4 MB), bajada. Las plantas: «Las tres» (8 dic), `fern_02`, `calathea_orbifolia_01` y `anthurium_botany_01` (Poly Haven, CC0, 16,2 MB). Las plantas, bajadas; sus tres mapas alfa (452 KB): «Sí, bájalas» (8 dic). El cauce nuevo, dibujado sin plantas ni peces (25545b1): serpentea, orillas suaves con tierra y musgo, agua clara que refleja; el borde del pasto adelante queda casi recto. Con plantas y peces, dibujado en f797e1f (pasan las 71 y las 2 con Blender): 52 plantas en matas, lejos del puente y del balde, que rompen el borde recto del pasto; nueve sardinas de río hechas en código, visibles en la toma del agua. «Sí dejalos pero casi no se ven» (8 dic): las nueve sardinas se quedan, pero tienen que verse en las tomas sin dejar de ser realistas; en código en ae8125f (cardumen junto y cerca de la superficie, de 6,4 a 8,4 cm, lomo oscuro y costado de plata, toma nueva de cerca; pasan las 72 sin Blender); dibujados en 405c39d, con Blender dentro del candado de la tarjeta de videos-scout (pasan las 72 y las 2 con Blender): en la toma del agua se ven las nueve (de 83 a 114 px); toma nueva «Las sardinas», de cerca; en la de lejos el puente las tapa. «Sí, así quedan» (8 dic): los peces, aprobados. «Sí, arréglalas» (8 dic): el agua, que refleje un poco y con ondas, más oscura y transparente, no lechosa; la orilla del fondo, baja, de tierra con musgo y piedras sueltas, no un muro. Hecho en 67a60cd, tras 10 corridas (pasan las 73 y las 2 con Blender): el agua bajo el puente, más oscura (gris 46 en vez de 62), sin el brillo blanco de la orilla mojada, refleja el cielo que ve cada punto y lo oscuro donde la tapan la orilla o el puente; la orilla del fondo, de tierra con musgo y 5 piedras sueltas. Queda: de lejos, a la derecha del puente, el agua algo gris y con grano; de cerca, las ondas casi no se notan. «Sí, apruebo» (8 dic): el arroyo, aprobado; los lugares de T19, terminados. En `main` (a9bc237, 8 dic), con la suite entera sola (2128 pasan, 9 min 14 s); la huella del atado (`video.codigo_atar`) no cambió. Después, el arroyo entero espera a Gabriel; cada descarga se le pide de a una. La margarita, el puño (con núcleo de cuerda) y la mariposa, firmes, con el atado de los 33; librerías rehace sus copias cuando se integre | Quieta | local_6f04867b-cb3a-4106-8c8a-c5312d95ccac |
| El atado de los 33 | `tasks/t/atado-33.md` («Sí, ábrela», 6 dic). Atan sin fallas 8 de 32: tensor ajustable, ocho, simple, ballestrinque, media llave, presilla de alondra y liberación rápida, más el redondo y el trípode (`claude/atado-33-b2f9cc`, e994352; 32 pruebas). `comparar_pasos.py` sale con 0: ningún paso queda peor que en main. Las poses de los tres pilotos siguen idénticas bit a bit (40 arreglos), pero la huella del atado cambia: antes de integrar, comprobar las piezas de `D:/nudos/cuadros` y volver a sellar, con la ventana de la gestora. Siguen fallando: constrictor 5 (un cruce al revés), cornamusa 3 (la cuerda se estira 3 % en el cuerno), tensor 2, 4 y 5 (lejos de la pose). Ahora: enhebrar un seno (ocho doble, margarita, fugitivo), con una previa para Gabriel («Sí, muéstrame la previa», 7 dic). Gabriel vio la previa del paso 2 del ocho doble (ata sin fallas): «Se comienza a torcer raro, arreglalo» (7 dic). La tercera previa («Levantar la punta», 0 fallas): «El ocho doble está bien así, se sigue doblando raro al pasar por debajo de la cuerda pero no se si se pueda hacer algo más?» (7 dic). El movimiento queda aprobado, con el doblez bajo la cuerda arreglado (la punta pasa cerrada, v12). El paso 3 del ocho doble ya ata con 0 fallas (el seno gira por el lado de la ficha). El paso 4 da 20 fallas (los cruces del rodeo quedan al revés) y sale caro: 17 min por corrida, varias; lo probado, en f203b65. Queda para después. El seno ya está en `nudos/animar.py` con 4 pruebas nuevas (ce4b6ab, sin integrar; solo el ocho doble va por el seno, ningún piloto cambia de camino). La vuelta de la margarita (pasos 4 y 6, 0 fallas, 994cc36), aprobada: «Sí, apruebo» (7 dic, b9bc3f7). Ahora: pasar la vuelta a `nudos/animar.py` con sus pruebas, y después el fugitivo (paso 3); la vuelta ya está en animar.py con 3 pruebas (7b4efe1, solo la margarita: VUELTA_NUDOS); los pasos 4 y 6 atan por animar.py con 0 fallas, idénticos a la previa aprobada (581c7bf). El fugitivo 3 ata sin fallas por animar.py (c7d1c98): el modo nuevo `_tramo_largo_seno_poste` lleva el seno ya formado a la cara del palo, bajo la punta del primero, y lo sube pegado; 58 s, a 0,20 d de la pose, sin cambiar ningún cruce, con 4 pruebas nuevas (pasan las 35 de test_largo_fijo). Es un movimiento nuevo: su previa (7,7 s, 0 fallas, `D:/nudos/atar-33/sesion/previa-fugitivo/`), dibujada dentro del candado de videos-scout, aprobada: «Sí, apruebo» (8 dic). El fugitivo 2 ata sin fallas (da1918b): `ASENTAR_MAS` en dos tandas (0,6 s y, si sigue lejos, 1,4 s más), a 0,03 d de la pose; los pasos que ya quedaban cerca no cambian; 37 pruebas. El ocho doble 4 con la bolsa grande, descartado (21 fallas: el lazo de 22 d queda sobre el nudo). Ahora, el fugitivo 4 (20 fallas, cruces 3 y 4 al revés en el motor, no en la especificación): la punta bajo el palo y después el seno pegado al palo, como en el 3. Después, el paso 4 | Trabajando | local_9ece8602-e5a4-4e6f-900a-e8c484665039 |
| T8: el grupo 2 del motor y los pilotos | El grupo 2, en `main` (de234f0), y sus piezas en `D:/nudos/cuadros`. Le queda el video del paso 6 (del nudo plano al anillo), pieza aparte | Quieta | local_c2de7ba4-81be-4f9d-9e5c-13ca39d8efab |
| YouTube: subir los videos y crecer en vistas | La frase del cierre del reel: Gabriel eligió la de la revisión (4 dic). Quieta: Gabriel sube el as de guía; Analytics del 24 al 31 dic | Quieta | local_a60b4d76-d16d-48b3-87cb-e69861dc82bd |

La gestora: la que abrió Gabriel el 29 nov, 22:30.

## La fila de Gabriel (los primeros)

Mirar el 4K del amarre y la eslinga cuando termine (corre desde las 3:59, unas 8 h). En pausa: las descargas de los lugares de T19. Sin prisa: preguntarle a la imprenta (D8) y las fallas con cuerda. La fila entera está en `tasks/gabriel.md`.

## La mudanza a D:

`build/` ya está en `D:\nudos\build`, con un enlace en A:, y los worktrees nuevos se crean en `D:\nudos\Worktrees`. El venv se mueve cuando las sesiones se detengan. `.git`, `entradas/`, `recursos/` y `revision/` se quedan en A: (`docs/entorno.md`, «Google Drive»).
