# «En la práctica» con más presencia

## Objetivo

Que la sección «En la práctica» tenga más presencia en el video, en los 36 nudos. Al ver la previa del amarre cuadrado, Gabriel dijo (29 nov): «sin tomar en cuenta los parpadeos, me parece que a la hora de "En la práctica", pasa muy rápido, me gustaría que dure un poco más o que sea más explicativo y tenga más presencia en el vídeo». Y: «esta regla de que la sección de "En práctica" tenga más presencia en el vídeo me gustaría que se aplique a todos los nudos».

Más presencia, como lo precisó en la entrevista, es:
- **la voz explica por qué:** qué hace el nudo en esa construcción y por qué funciona;
- **se ve el resultado en uso:** cargar la mesa, colgar las ollas, tensar el toldo, y que se note que aguanta.

No eligió «más tiempo a velocidad real» ni una duración mínima: la escena dura lo que pidan la explicación y el uso.

## Estado

El diseño está aprobado (29 nov, con las siete recomendaciones: «Sí a todo y me encantó la idea del viento, quiero meterle esfuerzo a eso en el motor, que quede muy bien»), y el código está en la rama `claude/mas-presencia-codigo`, sin integrar. No se dibujó ni se generó nada: ni motor, ni Blender, ni voz.
- **Hecho:** el formato v1.16 (la voz por ideas), `video.aplicacion` de los tres pilotos con el texto aprobado, los planos de «En la práctica» y los del reel (`nudos/planos.py`), el crujido de la cuerda en lo que va a velocidad real, la huella de `video.practica` con solo la escena, y la página de escucha de lo que se apoya (`revision/apoyo/`, en el worktree), que espera a que Gabriel elija. El viento es de su propia tarea (`tasks/t/viento.md`).
- **Lo que queda marcado como pendiente en el video,** hasta que el motor lo tenga: en el as de guía, los planos del nudo en el viento y de lejos; en el amarre, la carga, la junta cargada y de lejos; la repisa entera va con su hueco. Se arman solos en cuanto estén los cuadros.
- **No se integra solo:** `nudos/spec.py` está en la huella de los modelos, así que los 36 se vuelven a construir. Entra junto con T21e, el viento y el amarre flojo.

## Para la próxima sesión

- La voz de la eslinga ya dice lo que Gabriel decidió el 29 nov con T21e («se unen con un as de guía. De ahí, la cuerda sube al palo»): es lo único que cambió del texto aprobado.
- Los textos de los errores de la eslinga (con una sola, la tabla «Se inclinó»; `lejos` sale de `otros`) los cambia T21e. La v1.16 es una sola: aquí va lo de `Video` y `Aplicacion`, y T21e pone lo del error y los `otros` en su rama; al integrar se juntan.
- El código espera del motor, con estos nombres: en el as de guía, la fase «viento», con la cuerda que se mueve y 15 s o más; en la mesa, la fase «ollas» de 3 s o más (hoy 1,5); en la repisa, las fases «colgada», «taza-2», «taza-3» y «olla-3». Lo entero está en «Lo que el código espera del motor».
- Los encuadres se eligieron con un dibujo de líneas en el procesador (la cuerda, los palos, la lona), no con Blender: al dibujar la previa, míralos primero en unos cuadros clave. Si hay que corregir una toma, va en `planos.TOMAS`: no vuelve a atar nada.
- Los 33 se escriben después, por tandas, con «La regla para los 36».

## Qué falta

1. Integrar la rama, con T21e, el viento y el amarre flojo.
2. La voz (T23): 17 locuciones, 14 nuevas.
3. Los cuadros del motor: el viento (`tasks/t/viento.md`), las ollas y la repisa (`tasks/t/t21e.md`). De la utilería (T22c): la olla grande, la tabla más abajo y `LUGAR_DE` de la eslinga.
4. Los dos sonidos. El de lo que se apoya: la página está hecha; cuando Gabriel elija, el montaje lo pone en el cuadro en que cada cosa llega. El del viento en la lona: su página espera al viento del motor.
5. La previa de los tres pilotos, en la corrida que junta todo lo que vuelve a dibujar «En la práctica» (`tasks/t/t22b.md`).
6. Los 33 textos por ideas, por tandas, y sus planos al diseñar cada lugar. La primera tanda es lo que sigue, como borrador en este archivo: el ballestrinque, la vuelta de escota, la cabeza de turco y los ocho libres de una cuerda.

## Qué espera a Gabriel

- Elegir por oído el sonido de lo que se apoya, en `revision/apoyo/index.html`: el número, o «ninguno».
- Revisar los 33 textos por tandas.

Las siete preguntas del diseño, contestadas el 29 nov («Sí a todo»), están en `docs/decisiones.md` («Más presencia, en los 36 nudos»).

## Archivos y órdenes

- **El formato y el guion:** `nudos/spec.py` (`IDEAS`, `Idea`, `_voz_aplicacion`), `nudos/guion.py` (`partes`, `idea`, `reel`, `lleva_por_que`, `problemas`, `MARGEN_IDEA`, `MARGEN_REEL`), `docs/formato-spec.md` («La voz de «En la práctica»») y `specs/<slug>.yaml`.
- **Los planos:** `nudos/planos.py` (`PLANOS`, `REEL`, `TOMAS`, `horario`, `metas`, `cuadros`, `para_oir`). `nudos/montaje.py` los pone en el video y en el reel (`_planos_practica`, `_aplicacion_reel`), y `nudos/armado.py` les pone el sonido (`pista`).
- **El sonido de lo que se apoya:** `nudos/apoyo.py` (`MANERAS`, `apoyar`, `prueba_apoyo`).
- **Las pruebas:** `tests/test_planos.py`, `tests/test_guion.py`, `tests/test_montaje.py` y `tests/test_apoyo.py`. Ninguna usa el motor, Blender ni la voz.
- `python -m nudos guion <slug> [--oir]` y `python -m nudos calidad <slug>`, que mide también la cámara de «En la práctica» si sus cuadros están guardados. `python -m nudos prueba-apoyo` arma la página de escucha (medio minuto, sin la tarjeta; con `NUDOS_ENTRADAS`, la voz de una frase que ya está en el caché).
- **Para mirar los encuadres sin Blender:** `revision/encuadres/` del worktree tiene los del amarre y la eslinga, en líneas.
- Las previas del 29 nov, en `D:\nudos\previas\29-nov\`. Los cuadros del motor, en `D:\nudos\cuadros\<slug>\practica\`.

**Lo que el código espera del motor** (para T21e, el viento y T22c). Si un nombre cambia, se cambia en `planos.PLANOS`:
- **Las fases** (`ap["fases"]`; en la mesa, también `medidas["pasos_amarre"]`):
  - as de guía: «rodear el tronco», «paso 2» a «paso 7», «tensar la cumbrera», «colocar el toldo», «tensar el toldo», «quitar el apoyo» y «viento»;
  - mesa: «la otra pata», «parar el costado», de «el otro costado» a «tablero» (seguidas) y «ollas»; y los pasos 2 a 7 y «apretar» del amarre;
  - repisa: «colgada», «taza-2», «taza-3» y «olla-3» (seguidas: de «taza-2» a «olla-3» va a velocidad real).
- **Cuándo un plano deja de estar pendiente** (`planos.falta`): el viento, cuando la cuerda (`X`) se mueve más de 0,05 d en la fase «viento» y la fase dura lo que sus tres planos (unos 13 s; con 15 alcanza); las ollas, cuando la fase «ollas» dura 3 s o más.
- **El sonido:** en lo que va a velocidad real, el foley oye `X` (en la mesa y la repisa, en el marco de la ficha, con la matriz de `juntas[0]`). Si el viento mueve la cuerda sobre sí misma, cruje solo.
- **La huella de `video.practica`** lleva `ap.escena` en vez de toda la aplicación (una línea de `nudos/video.py`). T21e toca esa función para buscar `nudos/repisa.py`: no chocan, pero son líneas vecinas.
- **`nudos/spec.py`:** solo `_CAMPOS_APLICACION` (debajo, `IDEAS`), `Idea`, `Aplicacion`, `_video` y `_voz_aplicacion`, como en el reparto de T21e (G). La v1.16 de `docs/formato-spec.md` ya tiene su entrada: T21e le agrega lo suyo.
- **Para T22c:** las tomas de la repisa siguen a `tabla-repisa` (su `centro`) y a `palo-repisa`, así que bajar la tabla no las rompe. Faltan `LUGAR_DE["eslinga-de-andamio"] = "cocina"` y la olla grande; en el plano de la carga, su lugar se ve bien hacia el medio de la mesa y la pata 4 (en la página va en (−2, −34)). De la mesa no hace falta quitar nada en la escena de la repisa: la cámara sube más abajo que el palo, y la mesa queda fuera del cuadro.

**Las huellas que cambian al integrar:**

| Qué cambia | Por qué | Qué vuelve a hacerse |
|---|---|---|
| Los 36 modelos | `nudos/spec.py` está en el cierre de `nudos.construir` | Los 36 se construyen otra vez, y dan el mismo `modelo.json` (`voz` y `video` no entran) |
| El atado y los errores de los pilotos | `nudos/spec.py` está en el cierre de `nudos.animar` | El paso a paso de los tres y el error del as de guía |
| «En la práctica» | Lleva la del atado, y además pasa a llevar solo la escena | El as de guía (51 min) y la mesa (8). Desde ahí, un cambio de texto ya no la vuelve a atar |
| Los cuadros dibujados de «En la práctica» | Su huella y la cámara de los planos | El capítulo entero de los tres pilotos y la aplicación del reel |

`nudos/planos.py`, `nudos/montaje.py`, `nudos/guion.py`, `nudos/armado.py` y `nudos/apoyo.py` no están en ninguna de esas huellas: corregir un plano o una toma solo vuelve a dibujar los cuadros que cambian.

## Diseño

### La idea

La voz dice cuatro cosas, y cada una lleva su plano: **para qué** sirve el nudo en esa construcción, **qué hace** en ella, **por qué funciona** y **cómo aguanta**. Lo que se ve es lo que se dice. Hoy la voz dice la primera y un poco de la última.

Van dos velocidades:
- **Atar y armar,** en cámara rápida (de 2 a 5 veces), porque el paso a paso ya lo enseñó.
- **La prueba** (la carga que entra, el viento, el peso), a velocidad real y de cerca, con unos segundos sin voz al final en los que se ve que el nudo no se corre.

### El as de guía: el toldo (43,7 s; hoy 22,8)

**La voz** (34,2 s):

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «En el campamento, el as de guía sirve para tender un toldo.» | 4,2 s |
| hace | «La gaza rodea el árbol, y el firme cruza hasta el otro: es la cuerda que sostiene la lona.» | 5,9 s |
| por qué | «Al tensarla, la gaza pequeña se cierra sobre el chicote: entre más tira el firme, más lo aprieta. Por eso la gaza grande conserva su tamaño, y el nudo se queda donde lo ataste.» | 10,2 s |
| arma | «Encima va la lona, y todo lo que ella tire lo aguanta el nudo.» | 4,6 s |
| uso | «Ahora sopla el viento. Aunque tire del cabo, la gaza no se cierra ni se corre.» | 5,3 s |
| cierre | «Y cuando desarmas el toldo, el nudo se desata fácil.» | 3,9 s |

Sigue lo que Gabriel ya aprobó: la primera frase, «La gaza rodea el árbol» y «aunque el viento tire del cabo, no se cierra ni se corre».

**Los planos** (el segundo 0 es el comienzo del capítulo, con su tarjeta):

| Plano | Cuándo | Lo que se ve | Lo que mueve el motor, y a qué velocidad |
|---|---|---|---|
| 1. Atar | 0,3–11,8 | De cerca, como hoy: la punta rodea el tronco y se ata el nudo. Con «el firme cruza hasta el otro», la cámara se abre en 3,2 s hasta la cumbrera. | Rodear, a 3 veces; los pasos, a 4,5 (hoy, 4 y 6) |
| 2. Tensar | 11,8–22,7 | El nudo, 1,6 veces más grande que hoy (a unos 42 d): la cumbrera se tensa y la gaza pequeña aprieta el chicote. Después la cámara sigue la gaza alrededor del tronco: no se cerró. | «Tensar la cumbrera», a 1 vez (4,5 s; hoy al doble y de lejos); después, quieto |
| 3. El toldo | 22,7–29,1 | Como hoy: la lona se coloca y se tensa. | 2,5, 1,5 y 2,5 veces, como hoy |
| 4. La lona en el viento | 29,1–32,4 | Más cerca y más bajo que hoy: la lona se infla y bate. | El viento, a 1 vez |
| 5. El nudo en el viento | 32,4–38,0 | De cerca: el cabo se tensa y se afloja con cada ráfaga, y la gaza sigue en su lugar. Los últimos 3,3 s, sin voz. | El viento, a 1 vez |
| 6. De lejos | 38,0–43,7 | El toldo armado entre los árboles, movido por el viento; la cámara se aleja. | El viento, a 1 vez |

**Con lo guardado** salen los planos 1, 2 y 3, y el 4 (hay 6 s de viento). **Cuadros nuevos:** el 5 y el 6.
- En el viento guardado la cuerda no se mueve nada (0,0 d en sus 361 cuadros): la tela la siente, pero ella no siente la tela. La lona se infla 30 d en los primeros 2 s y después casi no bate.
- Al quitar el apoyo, la cumbrera olvida los 100 N y aguanta con 15 (lo dice `practica.quitar_apoyo`): el nudo baja 5 d y queda colgando flojo. De cerca se vería lo contrario de lo que dice la voz.
- **Lo que se le pide a T21e:** que el largo de reposo de «tensar» pase a «quitar el apoyo» y al viento, para que la cumbrera siga tensa; que en el viento la mano de la punta tire con las mismas ráfagas de la tela (por ejemplo, entre 60 y 100 N); ráfagas más marcadas, que se vean en la lona, y 15 s de viento. Sin fallas nuevas: las mismas comprobaciones, y el nudo con sus 7 cruces. Son unos 20 min de motor, y van en la corrida en que el as de guía se vuelve a atar de todas maneras (`guia_mapa`, en `tasks/t/t22b.md`).
- **Sin ellos** (si Gabriel dice que no a la pregunta 3): el plano 4 usa los 6 s que hay, el 5 no va y el 6 muestra el toldo quieto. El capítulo queda en unos 40 s, y lo que se ve aguantar es solo el plano 2.

### El amarre cuadrado: la mesa (53,7 s; hoy 22,8)

**La voz** (40,7 s):

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con amarres cuadrados se arma la mesa del campamento, uno en cada cruce.» | 4,9 s |
| hace | «Cada amarre sujeta un travesaño a su pata, para que no se corra ni gire.» | 5,1 s |
| por qué | «Las vueltas juntan los dos palos, y los ahorcados, que pasan entre ellos, aprietan las vueltas. Con los palos apretados uno contra otro, el travesaño ya no resbala por la pata.» | 9,5 s |
| arma | «Los dos costados se amarran en el suelo, se paran y se unen con los travesaños cortos. Encima va el tablero.» | 6,6 s |
| uso | «Ahora, las ollas. A los travesaños solo los sostienen los amarres: todo ese peso lo cargan ellos, y la mesa no se mueve.» | 7,6 s |
| cierre | «Con los mismos amarres se hacen torres y puentes, donde sí se sube la gente: por eso cada amarre tiene que quedar firme.» | 7,0 s |

La primera frase y el cierre son los que ya estaban aprobados, sin cambios. Es un amarre, así que puede nombrar a la gente (D1); en la imagen no hay personas.

**Los planos:**

| Plano | Cuándo | Lo que se ve | Lo que mueve el motor, y a qué velocidad |
|---|---|---|---|
| 1. La pata | 0,3–12,1 | La junta, más cerca que hoy. Las tres vueltas se dan mientras la voz dice qué sujeta el amarre. | Las vueltas (pasos 2 y 3), a 2 veces (hoy, todo a 3) |
| 2. Por qué | 12,1–22,3 | La misma junta, de frente al hueco entre los palos. Con «y los ahorcados» empiezan los ahorcados; con «Con los palos apretados», el cierre y el apretado. | Los ahorcados (pasos 4 y 5), a 3 veces; el cierre y el apretado, a 2,5 |
| 3. El costado | 22,3–27,5 | De medio plano: se ata la otra pata y el costado se para. Es la primera vez que los amarres cargan. Empieza «Los dos costados se amarran». | La otra pata, al doble; pararse, a 1 vez |
| 4. La mesa | 27,5–34,6 | La mesa entera, como hoy: el otro costado, los travesaños cortos y el tablero. «Encima va el tablero» se dice cuando llega el tablero. | 5 veces, como hoy |
| 5. La carga | 34,6–42,4 | A la altura del tablero, con el amarre de una esquina en primer plano, a la derecha: las ollas bajan una tras otra a su lado y se apoyan. | A 1 vez |
| 6. La junta cargada | 42,4–44,9 | Casi de lado, apenas por debajo del tablero: el amarre llena la mitad del alto, con el travesaño que carga las tablas y la pata, quietos. Sin voz. | Quieto: solo se mueve la cámara |
| 7. De lejos | 44,9–53,7 | La cámara se aleja desde la junta hasta la mesa en el campamento. | Quieto: solo se mueve la cámara |

**Con lo guardado** salen los planos 1 a 4: las fases de cada paso están en `medidas.pasos_amarre`. **Cuadros nuevos:** el 5, el 6 y el 7.
- Hoy las dos ollas (la mayor, de 20 cm) y la taza salen a la vez de una pila del suelo, en 1,5 s que la cámara rápida deja en 0,3, y la mesa cargada se ve menos de un segundo.
- **No es física:** son los movimientos rígidos de `practica.armar_mesa`. Cambian sus caminos (bajan de fuera del cuadro, una tras otra, en 1,5 s cada una y con 0,4 s entre ellas) y entra una olla grande de 40 cm, con la `olla` que ya tiene la utilería (T22c). Se calculan en segundos; lo que se vuelve a atar es la pata, en 8 min, porque cambia `nudos/practica.py`.
- La mesa no se mueve al recibir la carga, y no se finge un temblor que el motor no da.

### La eslinga de andamio: la repisa (41,8 s; hoy un hueco de 9,7)

**La voz** (35,3 s):

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «En la cocina del campamento, dos eslingas de andamio cuelgan una tabla de un palo, y queda una repisa para las ollas, lejos del suelo.» | 7,9 s |
| hace | «Cada eslinga sostiene una punta de la tabla. El firme sube por delante y el chicote por detrás, y se unen con un as de guía. De ahí, la cuerda sube al palo.» | 9,3 s |
| por qué | «El seno los abraza a los dos contra la tabla. Con peso encima, uno tira por delante y el otro por detrás, parejo: por eso la tabla no gira.» | 8,5 s |
| uso | «Ahora ponle las tazas y la olla. Las eslingas se tensan, y la tabla sigue horizontal.» | 5,7 s |
| cierre | «Y cuando desarmas la cocina, las dos se deshacen fácil.» | 3,9 s |

La primera frase es la aprobada, y la segunda idea, la que Gabriel decidió con T21e (29 nov): «Como en mis fotos». La repisa lleva tazas y una olla, y que no sostiene personas lo dice el capítulo de seguridad que sigue.

**Los planos,** todos con cuadros nuevos:

| Plano | Cuándo | Lo que se ve | Lo que mueve el motor, y a qué velocidad |
|---|---|---|---|
| 1. La repisa | 0,3–9,2 | La tabla ya colgada, vacía, entre los dos postes; la cámara se acerca a su punta derecha. | Un cuadro quieto |
| 2. La eslinga | 9,2–18,5 | De cerca: la cámara va del frente (el firme) a la parte de atrás (el chicote), por dentro. Con «De ahí, la cuerda sube al palo», sube del as de guía que une los extremos, por la cuerda, hasta el de arriba y el palo. | El mismo cuadro quieto |
| 3. Desde la punta | 18,5–27,5 | A lo largo de la tabla, desde su punta derecha: el seno, y los dos extremos que suben, uno por cada lado, hasta su as de guía. | El mismo cuadro quieto |
| 4. La carga | 27,5–33,6 | De medio plano: bajan de arriba, una tras otra, las dos tazas y la olla. La tabla se asienta y sigue horizontal. | A 1 vez |
| 5. La eslinga cargada | 33,6–36,1 | La eslinga de cerca, con los extremos tensos. Sin voz. | Quieto: solo se mueve la cámara |
| 6. De lejos | 36,1–41,8 | La cámara se aleja hasta la repisa cargada, con la cocina alrededor. | Quieto: solo se mueve la cámara |

**Cómo quedó con T21e** (su diseño, aprobado el 29 nov, en `tasks/t/t21e.md`, A):
- los planos 1 a 3 y el 5 van en la punta derecha, donde el firme sube por delante y el chicote por detrás: la otra eslinga es la misma, girada media vuelta;
- los extremos se unen con un as de guía cerca de la tabla, sube una sola cuerda y arriba hay otro as de guía con su gaza alrededor del palo, los dos en pose fija («Como en mis fotos»). La tabla baja de 35 a 48 cm del palo (lo pone T22c): las tomas la siguen, y la de arriba sigue al palo;
- una fase por cada cosa que se apoya, de 1,5 s y con 0,4 s entre una y otra. Las tazas y la olla bajan por delante del palo;
- cuánto baja la tabla se sabe al correrlo; por eso la voz dice que las eslingas se tensan y la tabla sigue horizontal, y no que baja.

### Cómo quedó en el código

Los tiempos salen de las voces estimadas; con las de verdad, el horario se corre solo.

| | El diseño | El código, con las voces estimadas | El reel |
|---|---|---|---|
| As de guía | 43,7 s | 41,4 s | la aplicación, 6,7 s |
| Amarre cuadrado | 53,7 s | 51,6 s | 7,4 s |
| Eslinga de andamio | 41,8 s | 42,7 s | 10,9 s, y con el porqué unos 23 |

- Un plano no termina antes que su voz ni que su movimiento, y el diseño contaba cada locución con su silencio del final: por eso es un poco menos. La eslinga dura un poco más, por la frase nueva y la cámara que sube con ella.
- **La cámara:** cero paradas en los tres, y como mucho 50 d/s² (la apertura de la cumbrera, que ya se aprobó, hacía 71). La eslinga, 41, también con la tabla a 48 cm del palo.
- **En el as de guía,** la cámara no se abre a la cumbrera hasta que el nudo está atado, aunque la voz ya diga «y el firme cruza».
- **El crujido:** al tensar la cumbrera suena el crujido que ya se aprobó, con su roce, en lo que va a velocidad real. En la mesa, los amarres no crujen: giran enteros con su costado y nada se desliza.
- **El reel decide el porqué con las voces de verdad** (`montaje._aplicacion_reel`), no con el estimado.
- **Los 33** siguen con su texto y su hueco, sin cambios.

### Los dos sonidos: la página de escucha

Los dos se sintetizan en el procesador con numpy y scipy, sin grabaciones, sin descargas y sin la tarjeta, con las piezas de `nudos/audio.py` y `nudos/foley.py`, y con semilla fija. La de lo que se apoya está hecha; la del viento en la lona, diseñada.

**La página** (`python -m nudos prueba-apoyo`, en `revision/apoyo/`): un solo archivo, con todo adentro. Los cuatro sonidos van sin nombre y en otro orden (`clave.json` dice cuál es cuál), como cuando Gabriel eligió a ciegas. Cada uno lleva un botón por tamaño (la olla de 40 cm, la de 20 y la taza), y la mesa y la repisa con la música del nudo y con la voz encima. La escena es un dibujo de líneas con la cámara del plano, y cada cosa suena cuando le faltan 0,3 d por bajar. La voz es una frase que ya estaba en el caché. La música y la voz van a su nivel de verdad, y las escenas, todas a la misma ganancia: si se nivelaran una por una, sin voz todo sonaría más fuerte que en el video.

**1. Lo que se apoya** (las ollas y las tazas en la madera).
- **Cuándo suena:** en el cuadro en que cada cosa llega a su lugar, que sale de `movimientos` (la altura deja de bajar). El montaje lo pone como un evento `apoya`, con su lugar en el cuadro y su tamaño: la olla de 40 cm, la de 20 y la taza.
- **Cómo se hace:** un golpe corto de ruido (de 2 a 5 ms) que excita unos resonadores (`audio._resonador`), cada uno con su nota y lo que tarda en apagarse. Más grande, más grave y más largo.
- **Nivel:** −14 dBFS la olla grande, −16 la mediana y −18,5 la taza. Con los del diseño (−18, −21 y −26), la taza quedaba 13 dB por debajo de la música y casi no se oía. Con estos, las ollas quedan parejas con la música en el golpe, y la taza, 6 dB más abajo; bajo la voz, la música baja y el golpe queda de 10 a 18 dB por encima de ella.
- **Los candidatos:**
  1. **Madera.** Solo el palo que recibe el golpe: 170 a 240 Hz de cuerpo y 400 a 900 de madera, apagado en unos 60 ms. Es el «tac» de la cuerda, más grande. Nada metálico.
  2. **Madera y peltre.** El 1, con tres notas del peltre (620, 1480 y 2350 Hz) 12 dB más abajo y apagadas en 70 ms: se oye de qué es la olla, sin que timbre.
  3. **En dos toques.** El 2, con un segundo golpe más suave (−10 dB) de 60 a 90 ms después: primero se apoya un borde y después el otro.
  4. **El golpe aprobado, más bajo.** El golpe del cierre (`audio.golpe`), más corto, con la nota según el tamaño y 3 dB por debajo de los otros.
  - Medido: lo agudo (de 1,2 kHz para arriba) se apaga en menos de 0,16 s en todos, y cada sonido entero, en menos de 0,45.
  - No va ninguno que timbre: lo metálico largo se parece a una campana, y Gabriel no las quiere al empezar el video («Voz y sonido», 26 nov).
- **Recomiendo el 3:** es el que más dice que la cosa pesa.

**2. El viento en la lona** (el toldo del as de guía, y después los demás lugares con viento).
- **De dónde sale:** de los cuadros del motor, no de una grabación. La rapidez media de la lona (`deformables`) da la fuerza del aire, y la aceleración de cada vértice, los golpes del borde: suena cuando se ve.
- **Cómo se hace:** dos capas. El aire, ruido cuyo color sube con la ráfaga (`foley._ruido_por_bandas`, de 120 a 900 Hz). La lona, granos cortos (`audio._granos`, de 200 a 1800 Hz) donde un borde da un latigazo.
- **Nivel:** unos −24 dBFS el aire y −20 los latigazos. En el plano del nudo en el viento, 6 dB menos, para que se oiga la cuerda; de lejos, 4 menos.
- **Los candidatos:**
  1. **Solo el aire.**
  2. **El aire y la lona,** con los latigazos suaves.
  3. **La lona que bate:** los latigazos adelante y el aire apenas.
- **Recomiendo el 2.** Espera al viento del motor (`tasks/t/viento.md`): con los cuadros de hoy la lona se infla y casi no bate, y los tres sonarían igual.

### Qué sale con lo guardado

| Piloto | Con los cuadros guardados | Cuadros nuevos | De quién es | Se vuelve a dibujar |
|---|---|---|---|---|
| As de guía | planos 1 a 4 | 5 y 6: el viento que tira de la cuerda | T21e, unos 20 min de motor | Todo el capítulo y la aplicación del reel |
| Amarre | planos 1 a 4 | 5 a 7: las ollas | T21e (los movimientos, sin física) y T22c (la olla grande) | Lo mismo |
| Eslinga | ninguno | 1 a 6: la repisa | T21e (la repisa) y T22c (las tazas, la olla y los extremos) | Lo mismo |

- **El dibujo:** aunque los cuadros del motor sirvan, todos los planos se dibujan otra vez, porque cambian la cámara y la velocidad. En la previa, de 2 a 4 s por cuadro: 1 h 30 el as de guía, 1 h el amarre y 45 min la eslinga, más los reels.
- **La voz** (T23): 17 locuciones, unos 110 s. Las tres «para» ya están en el caché, porque son las del reel, así que se generan 14: unos 15 min con la tarjeta.
- **El sonido:** hoy «En la práctica» solo lleva los soplidos de la cámara, porque `armado.pista` no pasa esos planos por el foley del motor. T22a pedía el crujido de la carga: entra en los planos a velocidad real, con el foley que Gabriel ya aprobó. Los sonidos nuevos esperan la pregunta 5.

**Lo que sale caro sin querer:**
- `video.practica` mete en su huella toda la aplicación (`str(ap)`), con la voz y el título: cambiar una palabra vuelve a atar, 51 min en el as de guía y 8 en el amarre. En la misma corrida, la huella pasa a llevar solo la escena (`ap.escena`).
- Las tomas nuevas van en `nudos/planos.py`, y no en `utileria.TOMAS_APLICACION`: `nudos/utileria.py` está en la huella de «En la práctica» de los dos pilotos y en la del dibujo.
- Los cambios de `nudos/practica.py` (el viento, las ollas y la repisa) van juntos: cada uno por separado vuelve a atar los dos pilotos.

### La voz por ideas (formato v1.16)

`video.aplicacion.voz` pasa a ser una lista en orden, cada elemento con su `idea` y lo que `dice`. Así cada idea es una locución corta, que se genera y se corrige sola, y el montaje la pone en su plano sin cortar la voz por frases. Las ideas son `para`, `hace`, `por-que`, `arma`, `uso` y `cierre`; `para` va primero, y `para`, `hace`, `por-que` y `uso` son obligatorias. `guion.problemas` revisa que estén. Un texto suelto sigue siendo válido, para los 33 hasta su tanda. Es un cambio compatible: no entra al `modelo.json` ni a la ficha.

### El reel

- **Sigue con la primera frase** de la aplicación, que es `para`, dicha sobre el uso: primero la prueba de cerca (la carga que entra, 3 s a velocidad real) y después el plano de lejos, que sigue hasta 3 s después de la voz. Hoy va un hueco que termina 0,6 s después de la voz. Lleva su propia cámara vertical y los mismos cuadros del motor.
- **Si no llega a 45 s,** lleva también `por-que`, en su plano. Si con ella pasa de 60 s, no.
- **Los pilotos,** con la voz de la previa del 29 nov: el as de guía pasa de 46,6 a 49 s, y el amarre, de 52,3 a 54,7. La eslinga, que hoy dura 41,5 s, quedaría en 43,9, así que lleva `por-que` y dura 52,7 s.
- **El estimado se pasa:** `MARGEN_REEL` da 53,3, 57,9 y 46,0 s, y las previas midieron 46,6, 52,3 y 41,5 (de 0,8 a 1,1 s de más por paso). Con `pasos` en 1,35 en vez de 2,2, y `aplicacion` en 4,5 en vez de 1,5, los 36 quedan entre 35 y 56 s: ninguno pasa de 60. Por debajo de 45 quedan, al menos, simple, ocho, ocho doble, tensor ajustable, vuelta de escota, fugitivo y prusik, además de la eslinga: llevan `por-que`.

### La regla para los 36

**La voz.** De 4 a 6 locuciones, sin duración mínima ni máxima (en los pilotos, de 34 a 41 s):
1. **`para`** (obligatoria): dónde y para qué, en una sola oración que se entiende sola, porque es la del reel. Es la primera oración que Gabriel ya aprobó, tal cual.
2. **`hace`** (obligatoria): qué une, sostiene, rodea o traba el nudo en esa construcción, con el nombre de las cosas que se ven en el plano. Si la voz aprobada tenía más oraciones, entran aquí, en `uso` o en `cierre`.
3. **`por-que`** (obligatoria): qué parte de la cuerda aprieta a cuál, y qué impide. Con las palabras de los pasos (firme, chicote, gaza, seno, vuelta, ahorcado) y lo que pide revisar la `verificacion` de su ficha. Si no sale de la ficha, se marca «por confirmar» y Gabriel lo ata antes de aprobarlo. No dice cuánto peso aguanta.
4. **`arma`** (solo si hay una construcción): cómo se llega del nudo a la construcción.
5. **`uso`** (obligatoria): la carga que entra y lo que no pasa («ponle la olla», «sopla el viento»; «no se corre», «sigue horizontal»).
6. **`cierre`** (opcional): lo que se gana al desarmar, u otro uso de los que dice su ficha.

El estilo es el de siempre: sin diminutivos ni «así», sin comparaciones ni imágenes, sin puntos suspensivos, sin tono de youtuber, en tuteo y sin términos de una sección; y la ficha manda: sus cuidados no se contradicen. Cada texto se comprueba con `guion.estilo_del_guion` y `ficha.terminos_encontrados`. Con objetos y sin personas: solo los amarres pueden nombrar a la gente, y ni ellos la muestran. «Lo que pasa» de la tabla de `tasks/historial/t22a.md` no cambia: la regla le agrega la explicación y los planos.

**Los planos,** en este orden, con corte entre uno y otro:
1. **El nudo** (`para` y `hace`): de cerca y en su lugar. Se ata o se coloca, en cámara rápida (de 2 a 5 veces).
2. **Por qué** (`por-que`): más cerca, donde una parte aprieta a la otra. La carga entra a velocidad real, o el paso que lo muestra va a 3 veces como mucho.
3. **La construcción** (`arma`): de medio plano o de lejos; lo que se repite, en cámara rápida. Si no hay construcción, no va.
4. **La prueba** (`uso`): dos tomas a velocidad real, una de medio plano con lo que carga y una de cerca con el nudo. Termina con 2 a 3 s sin voz, en los que se ve que no se corre.
5. **De lejos** (`cierre`): la cámara se aleja hasta mostrar el uso entero, 3 s o más.

La cámara nunca se queda quieta (`camara.deriva`), aunque el motor lo esté.

**Lo que se tiene que ver,** según lo que hace el nudo:
- **Tensa o amarra** (vientos, cabos, drizas, tendederos): la carga tira y afloja, y el nudo no se corre. Si hay viento, el motor mueve la cuerda, no solo la tela.
- **Cuelga o levanta** (farol, balde, saco, tabla, tronco): el peso llega a la vista, la cuerda se tensa y todo queda quieto 2 s o más.
- **Une o hace de tope:** la carga tira, y la unión o el tope se traba a la vista.
- **Arma palos:** la carga pasa de un palo al otro por el amarre, y la cámara lo muestra de cerca y por debajo.
- **Se suelta** (el fugitivo, el de liberación rápida, la vuelta de braza, la cornamusa): primero aguanta y después se suelta, en ese orden y a velocidad real.
- **No lleva carga** (el adujado, el refuerzo, la cabeza de turco, el puño de mono): la prueba es su oficio.

**De qué parte cada uno.** La razón sale de la `verificacion` de su ficha y la prueba, de la tabla de T22a. Es el punto de partida de quien escriba su tanda, y Gabriel la revisa con el texto:

| Nudo | Por qué funciona | La prueba que se ve |
|---|---|---|
| Ballestrinque | La diagonal aprieta contra la estaca los dos extremos, que salen por debajo de ella. | La cuerda se tensa hacia la estaca siguiente |
| Vuelta de escota | El seno de la gruesa aprieta el chicote de la delgada contra su propio tramo. | El toldo tira y la unión no se desliza |
| Cabeza de turco | El tejido abraza las dos puntas (espera a T8). | El anillo sube y se queda |
| Simple | El nudo es más grueso que el ojal. | El toldo tira y el nudo topa |
| Ocho | Es más grueso que el simple y no pasa por la roldana. | La driza corre y el nudo topa |
| Ocho doble | Todo el nudo va con la cuerda doble. | El farol se mece y la gaza no se corre |
| As de guía español | Cada gaza pasa por un lazo pequeño que la abraza. | El tronco sube horizontal |
| Mariposa alpina | La gaza sale entre los dos firmes, y el nudo se aprieta tiren hacia donde tiren. | El peso y el viento en el tendedero |
| Margarita | Al tirar de los dos firmes, cada vuelta se aprieta sobre su seno. | El tendedero tenso, con la ropa |
| Arnés de hombre | Las patas de la gaza quedan atrapadas entre la vuelta y el otro firme. | Las tres gazas tiran del tronco |
| Silla de bombero | El cote de cada firme traba su gaza. | El tronco se arrastra parejo |
| Rizo | Cada seno aprieta las dos puntas del otro. | La colchoneta empuja |
| Pescador | Cada nudo rodea la otra cuerda, y al tirar los dos se traban uno contra otro. | La ráfaga tensa el viento |
| Pescador doble | Lo mismo, con dos vueltas en cada nudo. | La esquina tira del anillo |
| Nudo aguja | Al tirar, las vueltas se aprietan sobre el tramo que vuelve del destorcedor. | La bandera tira y gira |
| Ballestrinque doble | Las dos vueltas van del lado de la carga, y la diagonal las aprieta contra el poste. | El balde se llena |
| Vuelta de braza | El firme cierra la vuelta y aprieta las del chicote contra el palo. | El atado sube; al aflojar, se suelta |
| Media llave y dos cotes | Las vueltas del poste llevan la carga, y los cotes no las dejan soltarse. | Ráfagas a un lado y al otro |
| Fugitivo | El seno del firme aprieta el del chicote mientras tira. | La lona tira; un tirón, y se suelta |
| Tensor | El seno trabaja de polea: se tira con menos fuerza. | La cumbrera se tensa |
| Constrictor | La diagonal aprieta los dos extremos contra la boca del saco. | El saco se levanta y no se abre |
| Liberación rápida | El lazo se cierra sobre el seno; al tirar del chicote, el seno se sale. | El viento tira; un tirón, y se suelta |
| Presilla de alondra | El firme y el chicote tiran juntos y aprietan las dos vueltas. | La linterna queda colgando |
| Prusik | Cuando el cordino tira, sus vueltas aprietan la cumbrera. | Se corre sin carga y se traba con ella |
| Amarre redondo | Los ahorcados pasan entre los dos palos y aprietan las vueltas por el medio. | El viento mueve el asta |
| Amarre diagonal | Los ahorcados aprietan las vueltas de las dos diagonales. | La mesa se carga |
| Amarre trípode | En cada hueco entre dos palos, los ahorcados aprietan las vueltas. | La olla se llena |
| Refuerzo de cabo | Las vueltas aprietan las dos puntas del cordel, que quedan debajo. | La punta pasa por el ojal sin deshilacharse |
| Adujado | Las vueltas abrazan la aduja por el medio. | Se suelta y no se enreda |
| Puño de mono | Su peso lleva la cuerda. | El puño pasa la rama y baja |
| Eslinga de barril | La cuerda pasa por debajo del centro, y el anillo abraza por encima de la mitad. | El balde sube parado |
| Tensor ajustable, vuelta de cornamusa | Los dos ejemplos de abajo. | |

**Ejemplo 1, en la tienda: el tensor ajustable** (31,2 s de voz; la escena, unos 39):

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «En la tienda de campaña, el viento ya está anclado a la anilla con un nudo de liberación rápida.» | 6,1 s |
| hace | «En la estaca, lo tensas con un tensor ajustable: lo corres por la cuerda para tensar o aflojar, y cuando la cuerda tira, se traba.» | 7,6 s |
| por qué | «Las vueltas del chicote rodean el firme. Con la cuerda floja resbalan por él, y por eso el nudo se corre. Cuando la tienda tira, lo aprietan y no lo dejan pasar.» | 9,1 s |
| uso | «Llega una ráfaga, la tienda tira, y el nudo no se mueve.» | 4,3 s |
| cierre | «Y si con la lluvia la cuerda cambia de largo, lo corres otra vez.» | 4,2 s |

`para` y `hace` son la voz aprobada, partida en sus dos oraciones. Los planos: el nudo (la estaca de cerca; el tensor se corre por la cuerda floja, a 2 veces), por qué (las vueltas, más cerca; la tienda tira y el nudo se traba, a 1 vez), la prueba (la ráfaga en la tela de medio plano, 3 s, y en el nudo de cerca, 4 s y 2 más sin voz) y de lejos (de la estaca a la anilla, hasta la tienda entera). No hay construcción que armar, así que `arma` no va.

**Ejemplo 2, en el asta: la vuelta de cornamusa** (31,3 s de voz; la escena, unos 39):

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «La driza que sube la bandera se asegura en la cornamusa del asta: aguanta los tirones del viento, y se suelta en un momento, aunque esté tensa.» | 8,4 s |
| hace | «La cornamusa sostiene la driza, y la driza sostiene la bandera en lo alto.» | 5,0 s |
| por qué | «La cuerda pasa bajo los dos cuernos y se cruza por encima. En cada pasada roza contra la cornamusa, y al cote del final le llega muy poca fuerza.» | 8,3 s |
| uso | «Sopla el viento, la bandera tira de la driza, y la vuelta no se corre.» | 4,7 s |
| cierre | «Para bajarla, sacas el cote y las diagonales, y la driza queda libre.» | 4,8 s |

`para` es la voz aprobada. Los planos: el nudo (la bandera sube en cámara rápida y la vuelta queda hecha), por qué (la cornamusa más cerca; la driza tira, a 1 vez), la prueba (la bandera en el viento de medio plano, 3 s, y la cornamusa de cerca, 4 s y 2 más sin voz) y de lejos (la vuelta se suelta, la bandera baja y la cámara se aleja). Es de los que se sueltan: primero aguanta. «Le llega muy poca fuerza» no sale de su ficha: va «por confirmar» con cuerda.

### Lo que cuesta

| | «En la práctica» hoy | Con el diseño | Se alarga | Render de más en 4K (3,4 s por cuadro) |
|---|---|---|---|---|
| As de guía (3:14 → 3:35) | 22,8 s | 43,7 s | 20,9 s | 1 h 11 |
| Amarre cuadrado (3:33 → 4:04) | 22,8 s | 53,7 s | 30,9 s | 1 h 45 |
| Eslinga de andamio (2:41 → 3:13) | 9,7 s, el hueco | 41,8 s | 32,1 s | 1 h 49 |
| Cada uno de los 33 | unos 11 s, estimados | unos 40 s | unos 29 s | 1 h 40 |

- **Los 36:** a 60 cuadros por segundo, cada segundo de más son 3,4 min de render. Son 4 h 45 los pilotos, unas 54 h los 33 y unas 2 h 30 los reels: **unos 2,6 días más**, sobre unos 14.
- **Lo que falta medir:** T22c estimó que un cuadro con utilería cuesta unos 5 s en 4K. Si es eso, son 3,8 días más. Se sabe con los pilotos en 4K.
- **El motor:** unos 20 min más el as de guía y 8 el amarre, en la corrida que ya está prevista. En los 33, lo que pida su lugar al diseñarlo; lo que cambia es que el viento mueva también la cuerda.

## Lo medido

Hoy, en la previa del amarre (3:33), «En la práctica» dura 22,8 s: el amarre de la pata a 3 veces su velocidad, con la primera frase, y lo demás en cámara rápida, con la segunda. En el diseño de T22a duraba unos 11 o 12 s en cada piloto.

Con los cuadros guardados de `D:\nudos\cuadros\<slug>\practica\` y las previas (29 nov):
- **As de guía,** 3549 cuadros: rodear el tronco 8,1 s, los pasos 24,6, tensar la cumbrera 4,5, colocar el toldo 10, tensarlo 1,5, quitar el apoyo 2,5 y el viento 6. En el viento, la cuerda se mueve 0,0 d y la lona, hasta 30,7 d: casi todo en los primeros 2,5 s.
- **Amarre,** 4789 cuadros de la escena: la pata explicada 36,3 s (las vueltas 13,9, los ahorcados 13,1, el cierre y el apretado 9,3), la otra pata 6, pararse 2, el otro costado 6 y pararse 4, los travesaños cortos 15,1, el tablero 8,3 y las ollas 1,5.
- **Los textos:** cada uno con `guion.estimar`, por idea, con su silencio. Los tiempos de los planos salen de ahí, con 0,3 s entre una idea y la siguiente.
