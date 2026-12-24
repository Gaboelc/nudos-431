# Dónde estamos

Al 23 dic de 2026, 19:18. Lo edita solo la gestora, y al cerrar lo pone al día, hace commit y lo sube: reemplaza al brief de cierre. El tablero de Gabriel sale de aquí: https://claude.ai/artifact/58ZsCyquNQuR8coNZhap4c

**En una línea:** fase 5. Los tres pilotos están terminados y en el sitio. De los otros 33, los lugares y los planos están en `main`; ahora se termina de atar cada nudo y de armar su escena de «En la práctica», y después vienen las previas enteras y los 4K.

- **Lo primero desde las 12:53 del 23 dic: el primer 4K** (Gabriel: «Necesito empezar a sacar los 4K lo antes posible»). Nudo por nudo, sin esperar a las 33. **Los errores en el motor, al 23 dic:** el ballestrinque y la vuelta de braza hacen lo que dice su `falla`; Gabriel hizo las pruebas con cuerda (`docs/decisiones.md`, «Las cinco pruebas con cuerda real»): la presilla y el diagonal hacen lo que dice la ficha, y se corrige el motor; el constrictor pide mover la cuerda; el ocho se queda como está («Déjalo»), y se busca el tamaño de ojal donde el simple pasa y el ocho no. **Falta también el error de 33 nudos:** solo los tres pilotos tienen `error.uso` y su error atado; sin eso, el video lleva la tarjeta de «Pendiente» (lo vio la sesión del prusik, que revisa los ocho primeros). El más cercano es el ballestrinque: un solo error, que comparte código con la presilla, y le falta el perímetro. Además hay 42 errores secundarios en 30 nudos (van quietos, menos 7: Gabriel, 23 dic; los programa la sesión del prusik después del ballestrinque; sus formas van en `specs/otros/<slug>.yaml`, que no vence sellos). **El camino:** conectar las escenas al video (`escenas33.EN_EL_VIDEO` está vacío), congelar los cambios generales (el pasto en 4K), una previa entera por nudo, el sí de Gabriel y el 4K, que **lo corre él con un comando** (las pruebas en 4K sí las corren las sesiones). Los más cercanos tienen la escena aprobada y sin cambios, y el atado sellado. Hay 15 escenas de 33 armadas; faltan 18. **El orden:** el ballestrinque (su error, hecho en `claude/uso-en-su-poste`, y su escena, el perímetro, aprobados por Gabriel el 23 dic; faltan integrar las dos ramas y su previa entera desde `main`) y después el ocho (sin errores secundarios; la roldana, dibujada en su video; su error espera la prueba de Gabriel con un aro). El atado, el guion y la voz de los ocho nudos con escena armada ya están. **`claude/escenas-33-fila`** (con `main` junto y sin escenas encendidas): **86ac654e no se integra**, porque falla una prueba de la cámara vertical del perímetro, que quedó vieja; viene un commit encima con la prueba al día, y se repiten las de la conexión. Falta también el grupo de Blender. Después, `claude/uso-en-su-poste` y `claude/4k-nudo`.
- **El plan del 23 dic** (Gabriel durmió de las 04:26 a las 10:03; aprobó las cinco decisiones que la gestora tomó por él; se fue a las 10:49, con el mismo protocolo, y volvió a las 12:18). Las ramas entran en dos tandas, cada una con una sola suite:
  1. **Primera tanda: en `main`** (f2fb5a43, 10:34): los diez más apretados con la ficha del as de guía, la eslinga de barril, el prusik y las escenas de los 33. La suite entera, sola, por grupos: 3656 pasan, 1 se salta y 5 fallaron, todas pruebas viejas o una lista, ya arregladas (08e9e7d3). De los 36, sin el motor, cambian los 13 aprobados y los otros 23 quedan con diferencia cero (`D:/nudos/escenas-33/quien/c36.txt`). La pose girada del trípode, idéntica. **Ahora el atado sella** los 15, los diez y los que se sumen, solo el atado.
  2. **Segunda tanda: en `main`** (7ce90fe7, 12:44): la tarjeta de los reels, las telas y el pasto que se mueven, los dobleces dibujados, el viento de los 33 y el prusik del toldo del comedor, desde `claude/junta-segunda` (8222cd7d). La suite entera, sola, en tres grupos: 3818 pasan y 1 se salta. **El tercer grupo, el de Blender, va con un solo proceso:** con dos o cuatro abre dos Blender a la vez y se queda sin memoria. El código del atado no cambió (b09cb2a75047): lo sellado vale. Ya se puede guardar «En la práctica» de los 33, con el código de `main`. **Nadie vuelve a correr `python -m nudos video` de un piloto:** vence los cuadros de su práctica. Falta: el 4K del as de guía con el prusik corregido (lo prepara el prusik) y el pasto en 4K, en pausa hasta que terminen las previas de las escenas (la tienda a 1080 pide 14 GB libres).
     **Ahora:** las escenas rehacen cuatro que se tensaban con los nudos ya hechos (el perímetro, la media llave del árbol, el tendedero y el toldo; Gabriel, 23 dic), en `claude/escenas-33-fila`; el atado ata el ballestrinque doble y la media llave de la ficha y prepara las previas cortas.
  3. **No se hace sin Gabriel:** publicar, borrar, descargar ni el filtro 1. El ballestrinque doble aguantó el balde en un palo delgado (23 dic): su ficha y su video final ya no esperan por eso. Lo que elija la gestora queda en `tasks/gabriel.md`, «Decidido mientras no estabas». **Las cuatro páginas del sitio** las autorizó antes de irse y ya están publicadas.
  4. **El límite de uso de la semana** iba por el 72 % a las 04:29 y se renueva el 27 dic a las 20:00.
- **`main`:** los ocho nudos que no ataban entraron el 21 dic (928bd784; la suite entera, sola: 3173 pruebas en 94 archivos, 0 fallas). El 22 dic entró la previa rápida (43c6982a; la suite entera: 3126 pasan, 61 se saltan porque ese worktree no tiene `recursos/`, 0 fallas en 18 minutos). Y el atado de los 33 (640a7806; la suite entera, sola: 3236 pasan, 0 se saltan; las 2 que fallaron quedaron resueltas y pasan; de los 36, solo cambia la pose del video del tensor ajustable, y lo impreso no cambia en ninguno). Y las escenas de los 33 (e973f4a3; la suite entera: 3416 pasan y 1 se salta; la que falló, por un archivo guardado que se cambió antes de tiempo, pasa con el archivo en su lugar): entran apagadas, y ningún video las usa hasta que se conecte su dibujo. Lo demás son documentos, el aviso del sitio y una limpieza chica.
- **El prusik está mal** (Gabriel, 22 dic: «si sigues tirando del firme se desata»): la ficha publicada, la nueva y el video llevan los tramos por encima de la gaza. La forma correcta, con la gaza cruzada por encima de los tramos («Sí, como la derecha»), ya está en la ficha nueva, que Gabriel aprobó («Apruebo la ficha») y ató con cuerda real: aguantó al tirar fuerte («Sí, aguantó»). Está en `main` y publicada desde el 23 dic, sin el aviso.
- **La eslinga de barril, publicada, tiene mal el paso 4** (22 dic, lo encontró no-atan): las puntas van por fuera del anillo y la ficha las dibuja por dentro. Gabriel aprobó la ficha corregida («Apruebo la ficha») y la dejó sin aviso en el sitio («Sin aviso»): en el motor, la publicada sostiene un balde igual que la corregida, y el error se suelta. La ató con cuerda real y un balde, siguiendo la hoja, y pasó el filtro 1 (22 dic: «Pasó», «Sí, la até»). Está en `main`, atada entera con el motor, y publicada desde el 23 dic.
- **El orden para integrar:** la previa rápida, el atado, las escenas y no-atan ya entraron (no-atan, 7a4da749: el as de guía español con su paso 2 nuevo y su apretado, la silla de bombero y el arnés de hombre; la suite entera, sola: 3449 pruebas, 0 fallas en 20 minutos). La rama del atado, con la de las escenas adentro, entró el 22 dic (812328dd; la suite entera, por partes: 3456 pasan, 0 fallan y 1 se salta, la del balde lleno, que midieron las escenas; los nueve lugares, de a uno, porque juntos no caben en la memoria). El prusik, la eslinga de barril y los nudos más apretados entraron el 23 dic, en la primera tanda.
- **Los terminados, más apretados** (Gabriel, 22 dic): revisó los 36 y marcó nueve; antes, el tensor ajustable, con el remate pegado a las vueltas. **Los diez, aprobados** (el último, el 23 dic): la mariposa alpina, la silla de bombero, el nudo aguja, el pescador doble, el ballestrinque doble, la media llave y dos cotes, el tensor, el tensor ajustable, el pescador y la vuelta de escota. Cambian la ficha, el final del video y las copias de las escenas; el atado junta las tres ramas, con una suite y un sellado. **El video de esos nudos terminaba flojo** con el motor: `animar.apretado_quieto` daba por quieto un apretado con otra cantidad de nodos. Corregido en 914acb55 (`claude/apretar-dos-cuerdas`, sin integrar; `main` no tenía la falla), con una prueba para toda la tabla `AJUSTES`: pasan la mariposa, la silla, el nudo aguja y el tensor ajustable, con el movimiento del apretado reemplazado. Falta el apretado entero con el motor, que la sesión del prusik corre con la mariposa.
- **El sitio:** publicado el 23 dic a las 10:54 desde 161ac365 (`gh-pages` c918a562, «Sí, publícalas»), con los 36 nudos y los videos de los tres pilotos. Cambiaron cuatro páginas, el prusik (sin el aviso), la eslinga de barril, el tensor ajustable y el puño de mono, y el visor; comprobadas en línea, iguales a lo construido. El prusik y la eslinga de barril ya están en `publicado` (11727bd8): los 36.
- **El sello del 23 dic** (477f25ab; `tasks/t/atado-33.md`, «El sello del 23 dic»): **34 de los 36 corren `video` sin atar**, con el código de `main`, y también las piezas de los lugares (`-lugar-f`, `-lugar-e` y `-lugar-d`). Reemplaza al del 22 dic. El as de guía y el amarre cuadrado se sellaron cambiando solo la línea `huella`, con copia. El ballestrinque doble (29715058248331b6) y la media llave de la ficha (b8d3c36f5dd48eb7) se ataron de nuevo el 23 dic; las carpetas viejas, en `D:/nudos/respaldo/cuadros-<nudo>-vieja`. Faltan 2: la eslinga de andamio (cuando se vuelva a dibujar) y la cabeza de turco (pide código). **El ocho doble** (bbbd14bccbd94e67) va con el A que eligió Gabriel. El sello no distingue el A del B: el A es el `atado.npz` con sha256 85503683…, y **nadie lo vuelve a atar con `--rehacer`**, porque el motor da el B. `claude/escenas-33-fila` (a6f59cd9) conecta el balde, la anilla y la estaca con su pieza: falta que entre, con sus pruebas.
- **La ventana de volver a sellar** (la da la gestora; después de la previa y del 4K del ballestrinque): `claude/pescador-curva` cambia `nudos/dos_cuerdas.py` y vence los 34 sellos, aunque ningún otro nudo cambia de forma. Entra junto con lo demás que toque el código del atado (el rizo, aprobado con la cuerda blanca recta), se vuelve a sellar en seguida sin atar y se pone `render-4k` en el `main` nuevo. En la ventana no corre ningún `video` ni 4K.
- **El borde de la mesa en el video final:** la previa rápida dibuja la mesa más grande que el video. En el final, la tabla solo pasa 10 gruesos de la cuerda y el borde asoma. Gabriel lo aprobó así en el as de guía y en la mesa del ballestrinque, y se queda. En el ocho doble puede quedar fuera de la mesa un tercio del cuadro: se le pregunta con su previa hecha con la mesa final.
- **Los errores quietos:** 29 de los 30 que no piden el motor, trazados en `claude/errores-quietos` (a6bb6577; láminas en `D:/nudos/prusik/quietos/`), sin tocar los sellos. Gabriel los ve por grupos; el 1, aprobado. Siguen con «Pendiente» 13: los chicotes del pescador doble, 5 del motor y 7 animados. **El orden del motor:** constrictor, liberación rápida, diagonal, presilla, ocho y los demás. **El error de la vuelta de braza,** atado y guardado sin fallas en `D:/nudos/prusik/braza-error-guardado` (`claude/braza-error`, b158e2fb): la mal hecha suelta el palo y la bien hecha aguanta. Faltan la suite, su previa y saber si el cambio en su especificación deja igual la huella de su atado.
- **La suite de la rama del ballestrinque la corre la gestora** desde las 18:16 del 23 dic: `D:/nudos/suite-gestora/corre.sh`, en el worktree `suite-gestora` (86865bb1: `claude/uso-en-su-poste` 49cbee07 con `main`). Los resultados, en `D:/nudos/suite-gestora/corre.log`. Si pasa, entra a `main` como avance directo.
- **El refuerzo de cabo ya se monta** (900adb24, `claude/pescador-curva`, sin subir todavía): termina en el paso 6. Pero las dos puntas del cordel se ven sin cortar hasta el final, y la voz dice «siete pasos» y «no se ve ninguna punta». Gabriel eligió «Puntas cortadas» (23 dic): un corte de toma después del 6, con la voz del 7; lo programa el atado. Lámina: `D:/nudos/atar-33/sesion/sello-23dic/refuerzo-puntas.png`.
- **Las piezas atadas:** en `D:/nudos/cuadros`. **Selladas el 22 dic, 23:12, con el código de `main` (812328dd):** simple, ocho, constrictor, presilla de alondra, margarita, ballestrinque, fugitivo, puño de mono, as de guía, vuelta de braza, vuelta de cornamusa y los cuatro amarres; también `nudo-de-liberacion-rapida-lugar-d`. En esos 15, `video` corre sin volver a atar, **solo desde `main`**: una rama que cambie `animar.py` o `apretar.py` los ataría otra vez, y cuando entre una así hay que sellar de nuevo. Los demás nudos esperan. De las que se cambiaron, las viejas, en `D:/nudos/respaldo/cuadros-<nudo>-vieja` (92 GB). Las vigentes de las escenas: `constrictor-21dic-c`, `tensor-ajustable-21dic-c`, `margarita-21dic-b`, `ballestrinque-doble-lugar-e` (sostiene el balde lleno), `puno-de-mono-22dic-c` (el paso 4 sin ondas), `ocho-22dic` (la cola en curva) y `nudo-de-liberacion-rapida-lugar-d` (el apretado C que eligió Gabriel; falta repetir en la escena la ráfaga de 10 N y el tirón de 80 N) y `ballestrinque-perimetro` (la vieja, solo para la escena del perímetro). Correr `video` en un piloto puede dibujarlo entero otra vez. No hace falta, porque sus videos están aprobados y el sitio copia `videos/`.
- **El git, limpio el 22 dic:** 53 ramas locales ya enteras en `main`, borradas, con respaldo (`docs/entorno.md`, «Lo que vive fuera de git»). Con el sí de Gabriel, también 11 ramas de GitHub, cuatro worktrees viejos y los 168 GB de previas de los tres pilotos: D: quedó con 462 GB libres.
- **La revisión del proyecto** (22 dic): qué se limpió, qué frena y qué se puede mejorar, en `tasks/t/revision-22dic.md`.
- **Cuatro pruebas del motor, sin integrar nada** (Gabriel, 22 dic): las telas que se mueven, el pasto que se mece, la cuerda que se aplasta y la tela que guarda arrugas, a la vez y cada una en su rama. Gabriel decidió las cuatro el 23 dic: se mueven la bandera, la tienda, la lona de la leña y la toalla; el pasto se mece en las escenas con viento; la cuerda no se aplasta, y la ficha del as de guía se aprieta más; las arrugas van solo dibujadas. Cada sesión lo programa en su rama, sin integrar: `tasks/t/motor-mejoras.md`.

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
| El prusik: la ficha corregida, aprobada, atada por Gabriel y publicada | hecho | «El prusik en el video» | 0 |
| Los nudos terminados, más apretados: los diez, aprobados y en `main`; ocho, sellados | ahora | El atado los junta | 0 |
| La eslinga de barril: la ficha corregida, aprobada, atada por Gabriel y publicada | hecho | «Los nudos que todavía no atan» | 0 |
| La silla de bombero entera, con el apretado nuevo, aprobada | hecho | Gabriel | 0 |
| El ballestrinque doble y la liberación rápida, atados en su lugar | hecho | «El atado de los 33» | 0 |
| Las escenas de «En la práctica» de los 33 | ahora | «Las escenas de “En la práctica” de los 33» | 0 |
| La previa rápida, en `main` | hecho | «La previa rápida de cada nudo» | 0 |
| El aspecto: la mesa, la cinta, la luz, la tarjeta y el brillo, elegidos; se programan y se ven en movimiento | ahora | «El aspecto de los videos» | 0 |
| El atado de los 33, en `main` | hecho | «El atado de los 33» | 0 |
| Las escenas de los 33, en `main` y apagadas | hecho | «Las escenas de “En la práctica” de los 33» | 0 |
| El as de guía español, la silla y el arnés, en `main` | hecho | «Los nudos que todavía no atan» | 0 |
| Las previas enteras de los 33, vistas por Gabriel | sigue | Todas | 0 |
| Los 4K de los 33 (estimación del 3 dic) | después | Gabriel, de noche | 160 |
| El libro: la edición 1 (T13) | después | «Fase 6» | 9 |

## Los frentes abiertos

| Frente | Archivo | Dónde va | Lo que lo bloquea |
|---|---|---|---|
| El atado de los 33 | `tasks/t/atado-33.md` | En `main` (812328dd); 15 nudos sellados. El fugitivo ató con su apretado y la media llave del árbol, sin el gancho. Gabriel aprobó el fugitivo. Aprieta cuatro nudos en `atado-33-tensor-pegado`: los cuatro, aprobados. La media llave del árbol va más apretada que la ficha (Gabriel, 22 dic). Falta probar el balde lleno y mostrárselo | Que Gabriel apruebe los terminados, y juntar las tres ramas |
| Los nudos de dos cuerdas | `tasks/t/dos-cuerdas.md` | El prusik, en `claude/prusik-sobre-main-2`: la ficha, el movimiento y el apretado con las vueltas juntas, aprobados, y el filtro 1, pasado; la ficha entera, aprobada (e40e2a14) | Sus pruebas, el turno de la tarjeta y su suite |
| Los nudos que no ataban | `tasks/t/no-atan.md` | Los ocho, en `main` (7a4da749). Falta la eslinga de barril, que nunca ató: la ficha corregida y el movimiento de su guía propia, aprobados; en `claude/eslinga-de-barril-guia`. Y tres terminados más apretados, aprobados, en `claude/apretar-tres` | Atar los tres pasos con el motor, y el filtro 1 |
| Las escenas de los 33 | `tasks/t/escenas-33.md` | En `main` (e973f4a3), apagadas. El saco, el balde y el puño de mono, aprobados. Se rehacen la liberación (el apretado C), el atado de leña (el nudo en el medio y de frente) y el perímetro (casi sin aire al tensarse), y vuelven a Gabriel | Esas tres previas y conectar el dibujo de cada una en el video |
| El aspecto de los videos | `tasks/t/aspecto-videos.md` (en su rama) | La mesa, la cinta (blanca en la negra, azul marino en la crema), la luz C, la tarjeta al lado libre y el brillo B, elegidos | El video corto con todo junto, que ve Gabriel |
| El atado por paso y lo que queda de la suite | `tasks/t/revision-22dic.md` | Aprobados | Las integraciones |
| YouTube | `tasks/t/youtube.md` | Gabriel sube el as de guía; los números, del 24 al 31 dic | Gabriel |
| El libro | `tasks/t/fase-6.md` | T11 y T12, en `main` | T13 espera a los videos y a la imprenta (D8) |

## Las sesiones vivas

El motor, en varias sesiones a la vez; la tarjeta, de a una (`CLAUDE.md`). Lo que hizo cada una está en su archivo de tarea.

| Sesión | Qué hace | Tipo | Id |
|---|---|---|---|
| El prusik en el video | Los pasos 2 a 4 atan sin fallas (d6f86c34) y Gabriel aprobó el movimiento y el apretado con las vueltas juntas (8ac3f475); la ficha entera, aprobada, y el filtro 1, pasado. Sus tres más apretados, cerrados y subidos (02d291d8). Ahora trae `main` al prusik (`claude/prusik-con-main`); después, la previa, las dos imágenes definitivas y la integración, detrás de los diez | En marcha | local_56a42590-3b12-4691-9aa2-f50a1f167d7b |
| El atado de los 33 | Su rama entró a `main` (812328dd). Selló 15 nudos. Junta los diez más apretados: la junta, hecha en su carpeta, corre sus pruebas. El salto del final del tensor ajustable ya estaba corregido en su rama (cdd1a38f), y se comprueba atándolo con el código junto; después, la suite y el sello | En marcha | local_9ece8602-e5a4-4e6f-900a-e8c484665039 |
| Los nudos que todavía no atan | La eslinga de barril, atada entera con el motor y con el paso 4 sin la pausa (bd8984ec); termina como la ficha (Gabriel, 23 dic) y entra a `main` después de la junta de los diez. Sus tres apretados, cerrados (de2548b5) | En espera de la junta de los diez | local_bf30ee69-4618-4038-894c-5b83d5e19692 |
| Las escenas de «En la práctica» de los 33 | La leña, aprobada con un arreglo (Gabriel, 23 dic): al final, la punta queda acostada. La liberación con el apretado C, aprobada (Gabriel, 23 dic). El perímetro, con todos los tramos tensos (Gabriel, 23 dic): sus dos previas, listas (35c113c3). El saco pasó sus pruebas (a9d06083, `claude/escenas-33-saco-main`) y entra después de la junta de los diez, junto con `claude/escenas-33-fila`; falta la suite entera | En marcha | local_da61a81c-0fbc-4731-af40-6c9ed8ace463 |
| Prueba: las telas que se mueven | La bandera, la tienda, lo colgado en el tendedero y la lona de la leña, con el motor: `tasks/t/prueba-telas.md`. Gabriel eligió «Las cuatro» (23 dic): la bandera, la tienda, la lona y la toalla. Se programa sin integrar | En marcha | local_79ddaec9-d5d4-4950-b6f6-e9db1e7bb552 |
| Prueba: el pasto que se mece un poco | Una toma de 5 segundos, quieto y mecido, y su parpadeo: `tasks/t/prueba-pasto.md`. Sin integrar | Gabriel dijo que sí (23 dic): se mide en 4K y con la cámara en movimiento, y se programa sin integrar | local_a3aff6b3-bd7a-4f2e-ac29-02a90b76eb94 |
| Prueba: la cuerda que se aplasta donde aprieta | El as de guía terminado, en tres grados: `tasks/t/prueba-cuerda.md`. Gabriel eligió «Más junta» (23 dic): no se aplasta, y la ficha del as de guía se aprieta más. Está en la junta de los diez (79cc3178) | Terminada; la ficha entera, aprobada el 23 dic; falta publicarla | local_665da547-3f8f-4dfa-a613-db5155eeac1c |
| Prueba: la tela que guarda arrugas | La fricción interna de la tela, en la bandera y en un paño: `tasks/t/prueba-arrugas.md`. Gabriel eligió «Solo dibujadas» (23 dic): la opción del motor no entra, y están dibujadas en cuatro telas (`dd852817` y `8aeb00dd`, solo esos dos entran en la segunda tanda). Al conectar los 33 al video, `render/blender/lugares.py` tiene que entrar en la huella de «En la práctica». El almacén entero llega a 10,6 GB en Blender a 1080 | Terminada; entra en la segunda tanda | local_57a2ef32-5941-49af-8227-d7903e90c18d |
| La previa rápida de cada nudo | Terminada, en `main`; se puede archivar cuando Gabriel diga | Quieta | local_1f238737-561d-4916-a560-3a3561f2560c |
| El aspecto de los videos: mesa, luz y cuerda | La mesa con todo junto, aprobada con el arreglo de la tarjeta (Gabriel, 23 dic), que se programa ahora. El video corto está entero, mesa y perímetro (af372ad1), y espera a Gabriel. Cargando la escena por partes, a 1080 llegó a 9,2 GB en tramos de 100 cuadros, con 4,0 libres (se empieza con 14 GB libres; con 12 se cortó): el 4K de los 33 no se programa sin medir antes el pico. Ahora, la tarjeta en vertical, más chica y con el nudo 50 px más abajo (la eligió la gestora esta noche), y la carga por partes para los 33 | En marcha | local_2c1ac54a-090a-4adb-8b9d-3e4c154c38d5 |
| YouTube: subir los videos y crecer en vistas | Espera los números del as de guía, del 24 al 31 dic | Quieta | local_a60b4d76-d16d-48b3-87cb-e69861dc82bd |
| El reel que nombra el nudo; Lugares de T19; T8 | Terminadas, en `main`; se pueden archivar cuando Gabriel diga | Quieta | local_ea872171, local_6f04867b y local_c2de7ba4 |

La gestora abrió el 21 dic en la mañana (local_e994bdae-c658-4d33-80d7-069406598189).

## La fila de Gabriel (los primeros)

La fila entera está en `tasks/gabriel.md`.

## La mudanza a D:

`build/` ya está en `D:\nudos\build`, con un enlace en A:, y los worktrees nuevos se crean en `D:\nudos\Worktrees`. El venv se mueve cuando las sesiones se detengan. `.git`, `entradas/`, `recursos/` y `revision/` se quedan en A: (`docs/entorno.md`, «Google Drive»).
