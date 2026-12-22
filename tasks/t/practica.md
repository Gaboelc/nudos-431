# «En la práctica» con más presencia

## Objetivo

Que la sección «En la práctica» tenga más presencia en el video, en los 36 nudos. Al ver la previa del amarre cuadrado, Gabriel dijo (29 nov): «sin tomar en cuenta los parpadeos, me parece que a la hora de "En la práctica", pasa muy rápido, me gustaría que dure un poco más o que sea más explicativo y tenga más presencia en el vídeo». Y: «esta regla de que la sección de "En práctica" tenga más presencia en el vídeo me gustaría que se aplique a todos los nudos».

Más presencia, como lo precisó en la entrevista, es:
- **la voz explica por qué:** qué hace el nudo en esa construcción y por qué funciona;
- **se ve el resultado en uso:** cargar la mesa, colgar las ollas, tensar el toldo, y que se note que aguanta.

No eligió «más tiempo a velocidad real» ni una duración mínima: la escena dura lo que pidan la explicación y el uso.

## Estado

Todo está unido en `claude/integracion`, en línea sobre `main` (30 nov): T21e y el amarre flojo, «más presencia», la cocina, los errores con cuerpos, el viento, su utilería, el color con el ambiente y el campamento aclarado, con su pasto («El más suave», Gabriel, 30 nov). Lo que sigue, con sus tiempos, en «Para la próxima sesión».

**Hecho:**
- **El diseño,** aprobado el 29 nov con las siete recomendaciones («Sí a todo y me encantó la idea del viento, quiero meterle esfuerzo a eso en el motor, que quede muy bien»).
- **El formato v1.16** (la voz por ideas) y `video.aplicacion` de los tres pilotos con el texto aprobado.
- **Los planos** de «En la práctica» y los del reel (`nudos/planos.py`), puestos en el montaje. La huella de `video.practica` lleva solo la escena, así que un cambio de texto ya no vuelve a atarla.
- **El reel** lleva `por-que` si sin ella no llega a 45 s. Si ni con ella llega, el último plano, el del uso, sigue callado hasta 45 s, y el cierre cae en el pulso de la canción. Con las voces estimadas, hoy le toca solo al simple (44,5 s). Lo deciden las voces de verdad.
- **El sonido:** el crujido de la cuerda en lo que va a velocidad real, y la madera de lo que se apoya («Me gustó el sonido 2», 30 nov), en el cuadro en que cada cosa toca.
- **Los 33 textos,** aprobados el 30 nov en tres tandas («Sí, con las dos frases», «Sí, con la frase» y «Sí, con la frase»). Son 160 ideas, y ya están en sus especificaciones: `voz_por_ideas.py` dijo 33, se corrió una vez con `--escribir`, dijo 0 y se borró con su prueba. Solo cambió `video.aplicacion.voz`, y cada frase es la de este archivo. En el constrictor, el saco sube tomado de la tela («Sí, de la tela»).
- **El ensayo de la integración** con T21e (29bc2b8) y la cocina de T22c: «El ensayo de la integración», más abajo.

**Espera a los demás:**
- **Al sonido del viento en la lona:** su página de escucha, con los cuadros del viento, que ya están.
- **A T22c:** las escenas de los 33.
- **A Gabriel:** nada. Aprobó las once frases «por confirmar» («Apruebo las once fases», 2 dic): quedan como están.

## Para la próxima sesión

**Lo que sigue a la integración, en orden.** `claude/integracion` está en línea sobre `origin/main` en dd420b9, sin uniones; la pasa a `main` la gestora. Si `main` avanzó, se le hace un rebase en una copia local: probado sobre 7ad6791, choca solo `tasks/historial/viento.md`, donde vale el de `main` (`git checkout --ours`, que en un rebase es él), y lo demás pasa limpio. El campamento son sus cinco commits propios (9c66d7e, 304ddc1, 6ecdc16, 0ddf820 y 4412444); en `config/recursos.yaml` van las dos partes.

**Los cuadros que confirman** (30 nov, 7:20 a 7:38): los 11 cuadros y 2 clips, los nueve de librerías y su clip de la pata, dibujados con el código de la integración y con el color A, en `D:\nudos\previas\cuadros-clave-2\index.html` (todos en una imagen, `hoja.jpg`; los guiones, al lado). Ningún encuadre cambió. Se corrigió la orilla de la lona, que la cuerda atravesaba con el viento (`tasks/t/t22c.md`). Lo que tardó, con 32 muestras: en 1920 × 1080, 2,0 s por cuadro en el toldo y 1,2 en la mesa; en 1280 × 720, 1,8 y 0,5 (en el estudio, 0,7); más 10 a 25 s de armar el lugar. Blender usó hasta 3,9 GB de memoria, y la tarjeta, 4,0 de 12.

| | Qué | Cuánto | Con qué |
|---|---|---|---|
| 1 | `referencia` y `comparar` de los 36: el `modelo.json` cambia solo en los cuatro amarres, por su error nuevo | la corre T21e | el procesador |
| 2 | La suite entera, una vez y sola en la máquina; y a `main` por avance directo | la corre la gestora | el procesador |
| 3 | Copiar las piezas a `D:\nudos\cuadros` (abajo) | 5 min | nada |
| 4 | «En la práctica» de la mesa y de la repisa, atadas otra vez: su huella cambió con `utileria.py` | 8 min y 1 min | el procesador |
| 5 | `python -m nudos --motor girar amarre-tripode`, para su ficha | unos 5 min | el procesador |
| 6 | El sonido del viento en la lona: su página de escucha | 30 min | nada |

**La previa y el reel de los tres** (30 nov, 17:07 a 20:07, la máquina entera, con `main` en 64f9658): en `D:\nudos\previas\30-nov\<slug>\`, con sus hojas de cuadros, su `informe.json` y su `revision.json`; lo que Gabriel va a mirar, con su segundo, en `mirar.md`, y los guiones, al lado. No se ató ni se generó nada, y no hubo fallas.

| | As de guía | Amarre cuadrado | Eslinga |
|---|---|---|---|
| El video y el reel duran | 214,1 y 48,4 s | 247,7 y 56,2 s | 201,4 y 50,1 s |
| Sonoridad (LUFS) y pico (dBTP) | −14,3 y −14,5; −1,6 | −14,4 y −14,5; −1,6 | −14,2 y −14,2; −1,6 |
| Ambiente, viento y color | puestos | puestos (sin viento) | puestos (sin viento) |
| VMAF del video: media y peor segundo | 96,1 y 93,5 | 96,0 y 93,6 | 96,2 y 93,2 |
| VMAF del reel | 96,4 y 94,1 | 96,5 y 93,6 | 95,9 y 92,9 |
| Dibujar: el video y el reel (min) | 21,7 y 7,0 | 51,9 y 14,7 | 42,4 y 13,7 |
| De eso, los cuadros quietos (min) | 1,2 | 7,2 | 4,7 |
| De eso, «En la práctica» (min) | 6,2 y 1,6 | 7,7 y 1,1 | 7,4 y 1,9 |
| Las tarjetas, a la vez (min) | 4,7 y 1,2 | 10,7 y 2,7 | 8,4 y 1,6 |
| Componer, a la vez (min) | 2,4 y 0,6 | 4,0 y 0,8 | 2,7 y 0,8 |
| La pista (min) | 0,8 y 0,2 | 2,4 y 0,3 | 2,4 y 2,0 |
| El reconocimiento de las voces (min) | 1,8 | 2,8 | 2,8 |
| La orden entera (min) | 32,1 | 74,8 | 64,0 |

- **x264 va a la vez que todo:** después del último tramo le falta 1 s o menos. El as de guía se calculó en 25 min de dibujo y fueron 28,7, el video y el reel.
- **Lo que frena al amarre y a la eslinga es el procesador:** en los cuadros quietos la tarjeta va del 0 al 7 %. Mientras tanto, Edge dibuja las tarjetas con tres procesos que gastan unos 10 núcleos (medido en la eslinga, a los 7 min).
- **VMAF** se mide por el número de cuadro (`setpts=N`): por los tiempos, el mkv redondea al milisegundo, uno de cada tres cuadros se compara con el de al lado, y da 90,5 y 63,9 en vez de 96,1 y 93,5. Es el modelo de 1080p, en 960 × 540.
- **La memoria:** hasta 8,8 GB los Blender, y 3,7 GB libres de RAM en el peor momento. De la tarjeta, 6,7 GB, en las voces. Los cuadros de los tres son 30,6 GB en D:.
- **Se vio, y es de antes:** en la seguridad y el cierre del amarre el nudo va a contraluz; en la apertura de su reel el título lo tapa a medias; los últimos 11 s de los tres videos van en silencio. La voz calla 10,7 s seguidos en los errores de la eslinga (9,5 en su reel).

**La voz de los pilotos** (30 nov, 8:46 a 8:56, en la tarjeta): las 19 locuciones que faltaban, con `montaje.voces(..., revisar=True)`. Están en el caché de la voz y, para oírlas, en `D:\nudos\previas\voz-pilotos\index.html` (los guiones, al lado).
- **18 se entienden,** 17 en la primera toma. «Qué hace» de la eslinga se repitió dos veces («un as» salía «una as», y «al palo», «el palo») y queda la tercera.
- **Una no,** en ninguna de sus tres tomas: «qué hace» del amarre, «Cada amarre sujeta un travesaño a su pata, para que no se corra ni gire.» El reconocimiento oyó «sujetaba un», «Cada marré sujeto a un» y «sujetado a un». Queda la primera, sin tocar el texto (Gabriel, 30 nov: «Sí, la primera»).
- **De las que ya estaban,** una tampoco se entiende, y es de antes: «Por detrás, el chicote rodea el firme» (`revisa-3` del as de guía; oyó «rodea al firme» en las tres).
- **Lo que duran con ellas:** el as de guía, 214,1 s y su reel, 48,4; el amarre, 247,7 y 56,2; la eslinga, 201,4 y 50,2. Ningún reel pasa de 60 s, y ninguno lleva «por-que».
- **`calidad`:** en los tres, cero paradas de la cámara y cero brincos, picos y temblores en el paso a paso y en «En la práctica». En los errores de la eslinga siguen los de antes: 2 brincos al atar el error, 8 en la vuelta atrás y el paso correcto, y la caída, que va fuera de la cuenta (`tasks/t/t22b.md`).
- **`calidad` mide con la primera toma** de cada locución (`montaje.voces_disponibles`), y el video lleva la que eligió `montaje.voces`: en el amarre son 1,3 s de diferencia. Los números de arriba son con las elegidas.

**Las piezas ya atadas,** comprobadas con el código de la integración (`NUDOS_MOTOR=1`): `video` las toma como guardadas.
- **El atado y los errores** de los tres: `D:\nudos\ensayo-t21e\cuadros\<slug>\atado.*` y `errores.*`, a `D:\nudos\cuadros\<slug>\`. La huella del atado, `c5136b35a48689c9`. El error del amarre arma una pose con el motor para comprobarse: tarda 4 min con la máquina cargada, cada vez.
- **El toldo:** `D:\nudos\viento\desde-cero\as-de-guia\practica`, entera, a `D:\nudos\cuadros\as-de-guia\practica`. Su huella, 0d140a34c8d20115; no lleva la utilería, así que el campamento no la cambia.
- Lo que ya está en `D:\nudos\cuadros\<slug>\` es de antes: se renombra, no se borra, hasta que Gabriel diga.

**Lo que conviene saber:**
- La v1.16 es una sola: de aquí es lo de `Video` y `Aplicacion`, y de T21e, lo del error y los `otros`.
- **Cuatro pruebas dibujan con Blender** y usan la tarjeta: una de `tests/test_utileria.py` (si están las descargas, `NUDOS_RECURSOS`), dos de `tests/test_aspecto.py` y una de `tests/test_blender.py`.
- **Si una toma de `planos.TOMAS` cambia** en la mesa, su cámara va también en `nudos/pasto.py` (`_PATA`, `_POR_QUE`, `_COSTADO`, `_MESA`): el pasto deja libre lo que ve cada una. Dos pruebas de `tests/test_pasto.py` lo dicen.
- Los planos de los 33 no están escritos: se escriben en `planos.PLANOS` y `planos.REEL` al diseñar cada lugar (T22c), con lo que dice cada tanda en «Los planos». Hasta entonces van con un solo plano y toda su voz. El último plano de cada lista de `REEL` es el del uso, porque es el que se alarga.
- Si la carga entra **después** de que la cosa se apoya, el plano tiene que seguir hasta la fase en que termina de entrar. En la repisa es «quieta» (0,4 s para el peso de la última): con «olla-3» como final, ese peso no entraba nunca. Al programar las ollas de la mesa, lo mismo.
- Al corregir una frase, cuida los «la», «lo», «uno» y «otro» que quedan lejos de lo que nombran (lo que Gabriel cambió en la primera tanda), las palabras que se repiten hasta cansar (en la segunda) y las frases al revés (en la tercera). Para comprobarla sin tocar la especificación, se le pone la lista de ideas a sus datos en memoria y se llama a `guion.problemas`.

## Qué falta

1. Lo que sigue a la integración, arriba.
2. La voz (T23) de los 33: 160 locuciones, con T19.
3. El sonido del viento en la lona: su página de escucha.
4. Los planos de los 33, al diseñar cada lugar.

## Qué espera a Gabriel

Nada: cerrada. Gabriel aprobó las once frases el 2 dic («Apruebo las once fases») y quedan como están:
1. **Cabeza de turco:** «Cada pasada sujeta a la que cruza, y el anillo no se abre», y que suelto no baja por las puntas («ahí se queda»).
2. **Simple:** «la vuelta se cierra sobre el chicote: queda más gruesa que el ojal» (el ojal mide 1,6 cm por dentro, con cuerda de 8 mm).
3. **Ocho:** «Con el tirón, los dos lazos se aprietan juntos».
4. **Ocho doble:** «el peso tira de los dos lados, y el nudo se aprieta».
5. **As de guía español:** «Entre más tiran los firmes, más se aprietan los lazos».
6. **Arnés de hombre:** «Al tirar de la gaza, quedan apretadas ahí».
7. **Rizo:** «Cuando la colchoneta empuja, las dos U se cierran».
8. **Presilla de alondra:** con la linterna colgada de un palo parado, «la presilla no se corre».
9. **Vuelta de cornamusa:** «al cote del final le llega muy poca fuerza».
10. **Adujado:** «lo que tuerce el primero, lo quita el segundo».
11. **Puño de mono:** «que se sujetan entre ellos».

## Archivos y órdenes

- **El formato y el guion:** `nudos/spec.py` (`IDEAS`, `Idea`, `_voz_aplicacion`), `nudos/guion.py` (`partes`, `idea`, `reel`, `lleva_por_que`, `problemas`, `MARGEN_IDEA`, `MARGEN_REEL`), `docs/formato-spec.md` («La voz de «En la práctica»») y `specs/<slug>.yaml`.
- **Los planos:** `nudos/planos.py` (`PLANOS`, `REEL`, `TOMAS`, `horario`, `metas`, `cuadros`, `para_oir`). `nudos/montaje.py` los pone en el video y en el reel (`_planos_practica`, `_aplicacion_reel`), y `nudos/armado.py` les pone el sonido (`pista`).
- **El sonido de lo que se apoya:** `nudos/apoyo.py` (`madera`, `apoyar`, `llegadas`, `sonidos`); `armado.pista` lo pone en el video y en el reel.
- **Las pruebas:** `tests/test_planos.py`, `tests/test_guion.py`, `tests/test_montaje.py` y `tests/test_apoyo.py`. Ninguna usa el motor, Blender ni la voz.
- `python -m nudos guion <slug> [--oir]` y `python -m nudos calidad <slug>`, que mide también la cámara de «En la práctica» si sus cuadros están guardados.
- **Para mirar los encuadres sin Blender:** `revision/encuadres/` del worktree tiene los del amarre y la eslinga, en líneas.
- Las previas del 29 nov, en `D:\nudos\previas\29-nov\`. Los cuadros del motor, en `D:\nudos\cuadros\<slug>\practica\`.

**Lo que el código espera del motor** (para T21e, el viento y T22c). Si un nombre cambia, se cambia en `planos.PLANOS`:
- **Las fases** (`ap["fases"]`; en la mesa, también `medidas["pasos_amarre"]`):
  - as de guía: «rodear el tronco», «paso 2» a «paso 7», «tensar la cumbrera», «colocar el toldo», «tensar el toldo», «quitar el apoyo» y «viento»;
  - mesa: «la otra pata», «parar el costado», de «el otro costado» a «tablero» (seguidas) y «ollas»; y los pasos 2 a 7 y «apretar» del amarre;
  - repisa: «colgada», «taza-2», «taza-3», «olla-3» y «quieta» (seguidas: de «taza-2» a «quieta» va a velocidad real, porque el peso de la última cosa entra en «quieta»). Es lo que da `repisa.tiempos` de T21e.
- **Cuándo un plano deja de estar pendiente** (`planos.falta`): el viento, cuando la cuerda (`X`) se mueve más de 0,05 d en la fase «viento» y la fase dura lo que sus tres planos (unos 13 s; con 15 alcanza); las ollas, cuando la fase «ollas» dura 3 s o más.
- **Lo que se apoya** (`apoyo.llegadas`): suena cada olla y cada taza que esté en `movimientos` (su matriz en cada cuadro, sobre su lugar en la utilería), en el primer cuadro en que le faltan 0,3 d o menos por tocar. Se mide contra su soporte: si la tabla de la repisa está en `movimientos`, se descuenta lo que baja. No hace falta ninguna fase ni ningún nombre nuevo: la olla grande suena sola cuando T22c la ponga en la cocina (de 20 d de radio o más suena a la grande).
- **El sonido:** en lo que va a velocidad real, el foley oye `X` (en la mesa y la repisa, en el marco de la ficha, con la matriz de `juntas[0]`). Si el viento mueve la cuerda sobre sí misma, cruje solo.
- **La huella de `video.practica`** lleva `ap.escena` en vez de toda la aplicación (una línea de `nudos/video.py`). T21e toca esa función para buscar `nudos/repisa.py`, en la misma línea: es el único choque que git ve («El ensayo de la integración»).
- **`nudos/spec.py`:** solo `_CAMPOS_APLICACION` (debajo, `IDEAS`), `Idea`, `Aplicacion`, `_video` y `_voz_aplicacion`, como en el reparto de T21e (G). La v1.16 de `docs/formato-spec.md` ya tiene su entrada: T21e le agrega lo suyo.
- **Para T22c:** las tomas de la repisa siguen a `tabla-repisa` (su `centro`) y a `palo-repisa`, así que bajar la tabla no las rompe. Lo suyo ya está en `claude/t22c-cocina`: `LUGAR_DE`, la tabla a z = 116 y la olla grande (`olla-4`), en (8, −30), hacia el medio de la mesa y la pata 2. Aquí decía la pata 4, y estaba mal: hacia la 4 está `olla-2`. Con su tapa mide 49,6 d, y no 26 como la de la página, así que las tomas de la carga, la esquina y la repisa de lejos se corrigieron.

**Las huellas que cambian al integrar:**

| Qué cambia | Por qué | Qué vuelve a hacerse |
|---|---|---|
| Los 36 modelos | `nudos/spec.py` está en el cierre de `nudos.construir` | Los 36 se construyen otra vez, y dan el mismo `modelo.json` (`voz` y `video` no entran) |
| El atado y los errores de los pilotos | `nudos/spec.py` está en el cierre de `nudos.animar` | El paso a paso de los tres y el error del as de guía |
| «En la práctica» | Lleva la del atado, y además pasa a llevar solo la escena | El as de guía (51 min) y la mesa (8). Desde ahí, un cambio de texto ya no la vuelve a atar |
| Los cuadros dibujados de «En la práctica» | Su huella y la cámara de los planos | El capítulo entero de los tres pilotos y la aplicación del reel |

`nudos/planos.py`, `nudos/montaje.py`, `nudos/guion.py`, `nudos/armado.py` y `nudos/apoyo.py` no están en ninguna de esas huellas: corregir un plano o una toma solo vuelve a dibujar los cuadros que cambian.

**El ensayo de la integración** (30 nov), con `main`, `claude/t21e-codigo` (29bc2b8) y `claude/t22c-cocina`, en la rama local `claude/mas-presencia-ensayo` (no se sube ni se integra). Con T21e en 584fded pasaron 402 pruebas de 13 archivos; con 29bc2b8 y la cocina, 275 de 276 de los diez que comparten. No corrieron las que construyen modelos ni las del motor.
- **Lo que choca en git,** solo una línea de `nudos/video.py`, en `practica`: la huella. Se queda con las dos cosas:

  ```python
  huella = _huella(*[p.puntos for p in P], ap.escena, codigo_practica(),
                   *([_codigo("nudos/repisa.py")] if repisa else []))
  ```
- **Lo que git no ve y hay que arreglar:**
  - `tests/test_practica.py`, `test_la_olla_grande_va_de_ultima` (de T21e): agrega su propia olla grande a la cocina, que ahora ya trae `olla-4`. Es la prueba que falla: se arregla quitando `olla-4` de la lista antes de agregar la suya, o esperando las dos al final.
  - `docs/formato-spec.md`: la entrada v1.16 solo dice lo de la voz. Se le agrega lo de T21e: `error.terminado`, los usos `empujar`, `levantar-de-una-punta` y `ninguno`, `variante` en `otros` y la variante `floja`.
  - `error.terminado` dice v1.15 en el formato y en dos comentarios de `nudos/spec.py`, pero la v1.15 se aprobó el 28 nov sin él: es de la v1.16.
- **Lo que arreglé en mi rama al ensayar:**
  - los planos de la repisa terminaban en «olla-3», y el peso de la última cosa entra después, en «quieta»: nunca se habría visto. Ahora siguen hasta ahí, y el plano del reel dura 8,1 s en vez de 6, para que todo quede quieto 2 s;
  - en el reel de la mesa, la olla grande se apoyaba 0,1 s antes del corte: el plano de lejos dura 6,4 s en vez de 4,4;
  - la olla grande no cabía en la carga ni en la esquina, y se asomaba en la repisa de lejos.
- **Lo que calza sin tocar nada:** las fases de `repisa.tiempos` y de `armar_mesa`, sus movimientos y las siete llegadas del sonido (la grande suena a grande); la voz de los pilotos; y `voz_por_ideas.py` sobre las cuatro especificaciones que cambia T21e.
- **Lo que queda raro, y es de T21e o de T22b:**
  - `cambio: lejos` ya no lo usa nadie;
  - `empujar` reemplaza a `empujar-el-palo` y `correr-el-palo`: quitar un valor es un cambio incompatible según el propio formato, pero ninguna especificación llegó a usarlos. Conviene decirlo en la entrada (en el ensayo está dicho);
  - el montaje todavía no arma `uso: ninguno` ni la `variante` de `otros` (la ✗ quieta).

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

Los dos se sintetizan en el procesador con numpy y scipy, sin grabaciones, sin descargas y sin la tarjeta, con las piezas de `nudos/audio.py` y `nudos/foley.py`, y con semilla fija.

**1. Lo que se apoya** (las ollas y las tazas en la madera). **Gabriel eligió la madera** (30 nov, 0:12, a ciegas, entre cuatro): «Me gustó el sonido 2».
- **Cómo es:** solo la madera que recibe el golpe, como el «tac» de la cuerda, más grande: un golpe corto de ruido (3 ms) que excita cinco resonadores (de 176 a 1820 Hz, apagados en 20 a 110 ms) sobre un grave que dice cuánto pesa. Más grande es más grave, más largo y más fuerte. Nada timbra: de 1,2 kHz para arriba, todo se apaga en menos de 50 ms.
- **El nivel** es el de la página que oyó: −14 dBFS la olla grande, −16 la mediana y −18,5 la taza. Con los del diseño (−18, −21 y −26), la taza quedaba 13 dB por debajo de la música y casi no se oía. Con estos, las ollas quedan parejas con la música en el golpe, y la taza, 6 dB más abajo; bajo la voz, la música baja y el golpe queda de 9 a 19 dB por encima de ella.
- **Cuándo suena:** en el primer cuadro del video en que se ve que la cosa ya toca, y del lado en que se ve, en la mesa y en la repisa, en el video y en el reel. Solo en lo que va a velocidad real. En un plano pendiente no suena: con los cuadros de hoy, la carga de la mesa va muda hasta que T21e entregue las ollas una tras otra.
- **Lo que no quedó:** las otras tres maneras (con el peltre, en dos toques y el golpe del cierre), la página y su orden `prueba-apoyo` salieron del código. Están en el commit 5d81ba4, y la página que oyó Gabriel, en `revision/apoyo/` de A:. El sonido del video es, muestra por muestra, el de esa página.

**2. El viento en la lona** (el toldo del as de guía, y después los demás lugares con viento).
- **De dónde sale:** de los cuadros del motor, no de una grabación. La rapidez media de la lona (`deformables`) da la fuerza del aire, y la aceleración de cada vértice, los golpes del borde: suena cuando se ve.
- **Cómo se hace:** dos capas. El aire, ruido cuyo color sube con la ráfaga (`foley._ruido_por_bandas`, de 120 a 900 Hz). La lona, granos cortos (`audio._granos`, de 200 a 1800 Hz) donde un borde da un latigazo.
- **Nivel:** unos −24 dBFS el aire y −20 los latigazos. En el plano del nudo en el viento, 6 dB menos, para que se oiga la cuerda; de lejos, 4 menos.
- **Los candidatos:**
  1. **Solo el aire.**
  2. **El aire y la lona,** con los latigazos suaves.
  3. **La lona que bate:** los latigazos adelante y el aire apenas.
- **Recomiendo el 2.** Espera al viento del motor (`tasks/historial/viento.md`): con los cuadros de hoy la lona se infla y casi no bate, y los tres sonarían igual.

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
- **Cuelga o levanta** (farol, balde, saco, tabla, tronco): el peso llega a la vista, la cuerda se tensa y todo queda quieto 2 s o más. El saco del constrictor sube tomado de la tela, no de la cuerda (30 nov).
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

### La primera tanda de los 33 (aprobada el 30 nov)

Once nudos: el ballestrinque, la vuelta de escota, la cabeza de turco y los ocho libres de una cuerda. Gabriel la aprobó con dos frases cambiadas («Sí, con las dos frases»): `arma` del ballestrinque y `cierre` de la vuelta de escota, donde «la» y «uno» quedaban lejos de lo que nombran. Los textos están solo aquí: pasan a las especificaciones al integrar, todas juntas (`scripts/voz_por_ideas.py`), para construir los modelos una sola vez.
- **Lo aprobado sigue:** cada oración que Gabriel ya había aprobado está tal cual, salvo la de la vuelta de escota, que cambió él. La primera es `para`, la del reel, y las demás pasaron a `hace` o a `cierre`.
- **El porqué sale de la ficha.** Lo que la ficha no dice va marcado «por confirmar»: son seis frases, que Gabriel prueba con cuerda. No detienen nada.
- **El viento:** lo llevan la vuelta de escota, el simple y la mariposa alpina, y se dice en su prueba. La margarita y el ballestrinque van sin viento a propósito, porque sus fichas dicen que se sueltan si la cuerda se sacude o cambia de dirección.
- **Comprobado:** los once pasan `estilo_del_guion`, los términos de sección y `guion.problemas` enteros, con sus ideas puestas en memoria. La duración es la estimada (`guion.estimar`); la escena dura unos 9 s más que su voz, como en los pilotos.
- **El reel:** llevan `por-que`, porque sin ella no llegan a 45 s, la vuelta de escota, el simple, el ocho y el ocho doble. El simple queda en unos 44 s aun con ella: se le alarga el uso hasta llegar a 45 (`montaje._aplicacion_reel`).

**Por confirmar, con cuerda:**
- **Cabeza de turco:** «Cada pasada sujeta a la que cruza, y el anillo no se abre», y que suelto no baja por las puntas («ahí se queda»): la ficha solo dice que, flojo, se corre solo.
- **Nudo simple:** «la vuelta se cierra sobre el chicote» y «queda más gruesa que el ojal»: la ficha dice que por un agujero ancho se puede pasar. El ojal del toldo mide 1,6 cm por dentro (T22c), con cuerda de 8 mm.
- **Ocho:** «Con el tirón, los dos lazos se aprietan juntos».
- **Ocho doble:** «el peso tira de los dos lados, y el nudo se aprieta»: la ficha dice que no se corre.
- **As de guía español:** «Entre más tiran los firmes, más se aprietan los lazos».
- **Arnés de hombre:** «Al tirar de la gaza, quedan apretadas ahí».

#### 1. Ballestrinque, en la tienda (`perimetro-de-estacas`)

«El perímetro del campamento». La voz dura 36,5 s, y la escena, unos 45. El reel, unos 47 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con ballestrinques se arma el perímetro del campamento alrededor de la tienda de campaña, uno en cada estaca.» | 6,6 s |
| hace | «Cada uno sujeta la cuerda a su estaca, y la cuerda sigue hasta la siguiente.» | 5,1 s |
| por qué | «La diagonal pasa por encima de los dos tramos, que salen por debajo, uno hacia cada lado. Al tirar, las vueltas aprietan la estaca, y el nudo no se corre.» | 8,9 s |
| arma | «Atas la cuerda en la primera, la tensas hasta la segunda y la atas otra vez, hasta cerrar la vuelta.» | 6,0 s |
| uso | «Ahora la cuerda se tensa hacia la estaca que sigue, y el nudo se queda en su lugar.» | 5,4 s |
| cierre | «Se hace rápido, y si hace falta correrlo, se afloja fácil.» | 4,4 s |

- **Los planos.** 1, nudo: la estaca de cerca; el ballestrinque se ata en cámara rápida y la cuerda queda floja hacia la siguiente. 2, por qué: más cerca y de frente, la diagonal con los dos tramos por debajo; la cuerda tira a velocidad real y las vueltas aprietan la estaca. 3, construcción: de medio plano, las estacas que siguen, cada una con su copia, en cámara rápida. 4, prueba. 5, de lejos: la cámara sigue la cuerda hasta el perímetro entero, con la tienda en medio.
- **La prueba que se ve:** la cuerda se tensa hacia la estaca siguiente (de medio plano) y el nudo no se corre por la estaca (de cerca, con 2 a 3 s sin voz). Tira siempre hacia el mismo lado y sin viento: su ficha dice que se puede correr y soltar si la carga cambia de dirección.
- **De dónde sale el porqué:** la diagonal, los dos tramos que salen por debajo hacia lados opuestos y las vueltas que aprietan son de su `verificacion`. La voz dice «los dos tramos», y no el firme y el chicote, porque en el perímetro la cuerda sigue hacia los dos lados.

#### 2. Vuelta de escota, en el comedor (`cuerda-del-toldo`), con viento

«Una cuerda que no alcanza». La voz dura 29,2 s, y la escena, unos 38. El reel, unos 52 s, con el porqué.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Cuando la cuerda del toldo no alcanza, le unes un cordel con una vuelta de escota.» | 5,1 s |
| hace | «La cuerda gruesa hace el seno y el cordel lo rodea. La lona tira de una, y el árbol sostiene el otro.» | 6,6 s |
| por qué | «El chicote del cordel queda entre el seno y su propio tramo. Cuando las dos cuerdas tiran, el nudo se aprieta y lo traba ahí: por eso no se desliza.» | 8,6 s |
| uso | «Sopla el viento, la lona tira de la cuerda, y la unión no se suelta.» | 4,6 s |
| cierre | «Aunque una cuerda sea más gruesa que la otra, la unión aguanta.» | 4,3 s |

- **Los planos.** 1, nudo: la unión de cerca, entre la esquina del toldo y el árbol C; el cordel se ata al seno de la gruesa en cámara rápida. 2, por qué: más cerca, el chicote del cordel entre el seno y su propio tramo; las dos cuerdas se tensan a velocidad real. No lleva construcción. 4, prueba. 5, de lejos: la cámara sigue el cordel hasta el árbol, con el toldo armado.
- **La prueba que se ve:** con viento del motor. La lona tira en ráfagas (de medio plano, 3 s) y la unión no se desliza (de cerca, 4 s, y 2 a 3 s sin voz). Las ráfagas suben y bajan la tensión, pero la cuerda nunca queda floja: su ficha dice que se puede aflojar si queda suelta o se sacude.
- **De dónde sale el porqué:** el seno de la gruesa, el cordel que lo rodea, el chicote apretado entre el seno y su tramo, y que al tirar no se desliza, de su `verificacion`; «lo traba ahí», de su error.

#### 3. Cabeza de turco, en la tienda (`anillo-de-panoleta`)

«El anillo de la pañoleta». La voz dura 29,3 s, y la escena, unos 38. El reel, unos 47 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «La cabeza de turco es el anillo de la pañoleta: pasas las dos puntas por dentro y lo subes hasta donde quieras.» | 6,6 s |
| hace | «El anillo mantiene juntas las dos puntas, a la altura donde lo dejas.» | 4,6 s |
| por qué | «La cuerda va tejida, una vez por encima y la siguiente por debajo, y todo el nudo va doble. Cada pasada sujeta a la que cruza, y el anillo no se abre.» (por confirmar) | 9,2 s |
| uso | «Lo subes por las dos puntas, lo sueltas, y ahí se queda.» | 3,9 s |
| cierre | «Si queda flojo, se corre solo: ajústalo otra vez, siguiendo la cuerda.» | 4,9 s |

- **Los planos.** 1, nudo: la pañoleta colgada del gancho, con el anillo abajo en las dos puntas. 2, por qué: el anillo muy de cerca, con la cámara que da la vuelta despacio para que se vea el tejido doble; no se mueve nada. No lleva construcción. 4, prueba: el anillo sube por las dos puntas a velocidad real y se queda. 5, de lejos: la pañoleta entera en el palo de la entrada.
- **La prueba que se ve:** su oficio: no lleva carga. Sube (de medio plano), se suelta y no baja (de cerca, 2 a 3 s sin voz). Sin viento.
- **De dónde sale el porqué:** el tejido alternado y que va doble, de su `verificacion`; el cierre, de sus cuidados. Espera a T8: si el anillo cambia, se revisa.

#### 4. Nudo simple, en el comedor (`ojal-del-toldo`), con viento

«El tope en el ojal». La voz dura 26,7 s, y la escena, unos 36. El reel, unos 44 s, con el porqué.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con un nudo simple en la punta, la cuerda ya no se sale del ojal.» | 4,3 s |
| hace | «Es un tope: la cuerda corre por el ojal hasta que el nudo llega a la lona.» | 5,0 s |
| por qué | «El nudo es una sola vuelta, con el chicote atravesado. Tira del firme, y la vuelta se cierra sobre el chicote: queda más gruesa que el ojal.» (por confirmar) | 8,4 s |
| uso | «Sopla el viento, el toldo tira de la cuerda, y el nudo se traba contra el ojal.» | 5,1 s |
| cierre | «Es el tope más chico, y queda justo contra la lona.» | 3,8 s |

- **Los planos.** 1, nudo: la punta de la cuerda en el ojal de la esquina del poste; el nudo se hace en cámara rápida y queda separado de la lona. 2, por qué: más cerca, el firme tira a velocidad real y la vuelta se cierra sobre el chicote. No lleva construcción. 4, prueba: la cuerda corre por el ojal y el nudo topa. 5, de lejos: la esquina del toldo y su poste.
- **La prueba que se ve:** con viento del motor. El toldo tira, la cuerda corre por el ojal (de medio plano) y el nudo se traba contra él (de cerca, 2 a 3 s sin voz); las ráfagas siguientes lo aprietan contra la lona y no pasa.
- **De dónde sale el porqué:** una sola vuelta con el chicote atravesándola y que al tirar se aprieta, de su `verificacion`; que es un tope chico y hay que ver que quede atascado, de sus cuidados.

#### 5. Ocho, en el asta (`driza-en-la-roldana`)

«El tope de la driza». La voz dura 28,4 s, y la escena, unos 37. El reel, unos 45 s, con el porqué.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «El ocho en la punta de la driza no la deja escapar por la roldana del asta.» | 4,9 s |
| hace | «Es un tope: la driza corre por la roldana, y el nudo no cabe.» | 4,6 s |
| por qué | «Tiene dos lazos, uno junto al otro, y la cuerda pasa una vez por encima y una por debajo. Con el tirón, los dos lazos se aprietan juntos.» (por confirmar) | 8,1 s |
| uso | «La driza se suelta y corre hacia arriba. El ocho sube con ella, llega a la roldana, y de ahí no pasa.» | 6,7 s |
| cierre | «Es más grueso que el nudo simple, y después se desata fácil.» | 4,1 s |

- **Los planos.** 1, nudo: el ocho en la punta de la driza, abajo, junto al asta, atado en cámara rápida. 2, por qué: más cerca, se tira del firme y del chicote a velocidad real, hasta que se forma el 8. No lleva construcción. 4, prueba: la driza corre hacia arriba a velocidad real, la cámara sube con el nudo y llega a la roldana cuando se traba. 5, de lejos: el asta entera.
- **La prueba que se ve:** la driza se suelta y corre; el ocho llega a la roldana y no pasa (de cerca, 2 a 3 s sin voz, con un segundo tirón). Sin viento: aquí la carga es la driza que corre.
- **De dónde sale el porqué:** los dos lazos juntos y la cuerda que alterna, de su `verificacion`; que es más grueso que el simple, de sus usos. La abertura de la roldana (1,2 cm) y el ocho (unos 2,5 cm), de T22c.

#### 6. Ocho doble, en el comedor (`farol-del-comedor`)

«El farol del comedor». La voz dura 30,9 s, y la escena, unos 40. El reel, unos 50 s, con el porqué.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con un ocho doble cuelgas el farol del comedor de un mosquetón.» | 4,1 s |
| hace | «El nudo hace una gaza fija en la punta de la cuerda, y en ella se engancha el mosquetón.» | 5,7 s |
| por qué | «Todo el nudo va con la cuerda doble, las dos juntas y sin cruzarse. El firme y el chicote salen por un lado, y la gaza por el otro: el peso tira de los dos lados, y el nudo se aprieta.» (por confirmar) | 10,4 s |
| uso | «Ahora cuelga el farol. La cuerda se tensa, el farol se mece, y la gaza no cambia de tamaño.» | 6,0 s |
| cierre | «La gaza no se corre, aguanta el peso y se revisa fácil a la vista.» | 4,7 s |

- **Los planos.** 1, nudo: la punta del cordel que baja de la cumbrera; el ocho doble se ata en cámara rápida y el mosquetón se engancha en la gaza. 2, por qué: más cerca, el peso entra a velocidad real y el nudo se aprieta. No lleva construcción. 4, prueba: el farol baja hasta el mosquetón y queda colgando. 5, de lejos: el farol sobre la mesa, bajo el toldo.
- **La prueba que se ve:** el farol cuelga, el cordel se tensa y se mece (de medio plano), y la gaza no cambia de tamaño (de cerca, 2 a 3 s sin voz). Si el motor da el viento del comedor, el farol se mece con él; si no, con el vaivén de haberlo colgado.
- **De dónde sale el porqué:** la cuerda doble sin cruzarse, el firme y el chicote por un lado y la gaza por el otro, y que no se corre, de su `verificacion`.

#### 7. As de guía español, en la leña (`tronco-levantado`)

«Un tronco con dos gazas». La voz dura 27,3 s, y la escena, unos 36. El reel, unos 56 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con las dos gazas del as de guía español levantas un tronco, una gaza en cada punta: sube horizontal y las gazas no se cierran.» | 7,4 s |
| hace | «Cada gaza sostiene una punta, y las dos cargan por igual. Los dos firmes tiran juntos hacia arriba.» | 6,1 s |
| por qué | «Junto al nudo, cada gaza pasa por un lazo pequeño que la abraza. Entre más tiran los firmes, más se aprietan los lazos, y ninguna gaza se corre.» (por confirmar) | 8,4 s |
| uso | «La cuerda se tensa, el tronco se levanta del suelo, y las dos gazas siguen del mismo tamaño.» | 5,5 s |

- **Los planos.** 1, nudo: el nudo de cerca, en cámara rápida, con una gaza en cada punta del tronco acostado. 2, por qué: más cerca, los firmes tiran a velocidad real y cada lazo pequeño abraza su gaza. No lleva construcción. 4, prueba: el tronco se levanta del suelo. 5, de lejos: el tronco colgado de la rama, horizontal.
- **La prueba que se ve:** el tronco sube (de medio plano) y las dos gazas no se cierran ni se corren (de cerca, 2 a 3 s sin voz, con el tronco quieto en el aire). Con un objeto y nadie debajo. Sin viento. Sus dos gazas cargan por igual, porque si carga una sola la cuerda se corre hacia ella.
- **De dónde sale el porqué:** el lazo pequeño que abraza cada gaza y que no se cierran ni se corren, de su `verificacion`; que carguen por igual, de sus cuidados. Son cuatro ideas: no lleva cierre.

#### 8. Mariposa alpina, en los árboles (`tendedero-de-argollas`), con viento

«Argollas en el tendedero». La voz dura 38,0 s, y la escena, unos 47. El reel, unos 55 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «En la cuerda del tendedero, cada mariposa alpina hace una argolla fija para colgar cosas, y aguanta aunque tire para cualquier lado.» | 7,9 s |
| hace | «La gaza sale en medio de la cuerda, sin usar las puntas, y de ella cuelgas la bolsa, la taza o el farol.» | 6,3 s |
| por qué | «Los dos firmes salen del nudo hacia lados opuestos, y la gaza, entre ellos. Si tiras de los dos a la vez, el nudo se aprieta, y la gaza no se cierra ni se corre.» | 9,0 s |
| arma | «Haces una donde vas a colgar cada cosa, del tamaño que necesitas, y después tensas la cuerda.» | 5,8 s |
| uso | «La cuerda baja con el peso, el viento mueve lo que cuelga, y las argollas no se corren.» | 5,2 s |
| cierre | «Y aunque haya aguantado mucho, se desata fácil.» | 3,8 s |

- **Los planos.** 1, nudo: una mariposa de cerca, en la cuerda todavía floja, atada en cámara rápida. 2, por qué: más cerca, los dos firmes se tensan a velocidad real y la gaza queda entre ellos. 3, construcción: de medio plano, las otras a lo largo de la cuerda y el tendedero que se tensa, en cámara rápida. 4, prueba. 5, de lejos: la cámara recorre el tendedero.
- **La prueba que se ve:** con viento del motor. Se cuelgan la bolsa, la taza y el farol, la cuerda baja con el peso (de medio plano), el viento mueve lo que cuelga, y la gaza no se cierra ni se corre (de cerca, 2 a 3 s sin voz). Aquí el viento sí puede tirar hacia los dos lados: su ficha dice que aguanta un tirón hacia cualquiera de los firmes.
- **De dónde sale el porqué:** los firmes hacia lados opuestos con la gaza entre ellos, y que no se cierra ni se corre, de su `verificacion`; que al tirar queda firme, del paso 7; «cada una del tamaño que necesitas» antes de tensar, de sus cuidados.

#### 9. Margarita, en los árboles (`tendedero-largo`)

«Un tendedero que quedó largo». La voz dura 29,7 s, y la escena, unos 39. El reel, unos 52 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Si el tendedero quedó largo y no alcanzas sus puntas, lo acortas en medio con una margarita, y vuelve a quedar tenso.» | 7,0 s |
| hace | «La cuerda va doblada en tres, y lo que sobra queda en medio, sin cortarla.» | 4,7 s |
| por qué | «En cada punta hay un seno, y el firme de ese lado le hace una vuelta. Cuando los dos firmes tiran, las vueltas se aprietan sobre los senos, y nada se corre.» | 8,8 s |
| uso | «La cuerda se tensa, cuelgas la ropa, y la margarita no se mueve.» | 4,4 s |
| cierre | «Aguanta mientras la cuerda esté tensa: en cuanto la aflojas, se deshace.» | 4,9 s |

- **Los planos.** 1, nudo: el medio del tendedero flojo, con la margarita que se hace en cámara rápida. 2, por qué: más cerca, en una punta; los dos firmes tiran a velocidad real y la vuelta se aprieta sobre el seno. No lleva construcción. 4, prueba: el tendedero tenso y la ropa que se cuelga. 5, de lejos: el tendedero entero, con la ropa.
- **La prueba que se ve:** la cuerda se tensa y se cuelga la ropa, prenda por prenda (de medio plano), y la margarita no se corre (de cerca, 2 a 3 s sin voz). Sin viento, y la ropa no se mece: su ficha dice que si la cuerda se afloja o se sacude, se deshace sola.
- **De dónde sale el porqué:** todo el porqué, de su `verificacion`; el cierre, de sus usos y sus cuidados.

#### 10. Arnés de hombre, en la leña (`tronco-entre-varios`)

«Un tronco entre varios». La voz dura 33,7 s, y la escena, unos 43. El reel, unos 49 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Para arrastrar un tronco entre varios, haces una gaza de arnés de hombre para cada uno, a lo largo de la misma cuerda: cada gaza es un asa para tirar.» | 8,8 s |
| hace | «Cada gaza sale hacia un costado, y la cuerda sigue entera hasta el tronco.» | 5,0 s |
| por qué | «Las dos patas de la gaza pasan por encima de la vuelta y por debajo del otro firme. Al tirar de la gaza, quedan apretadas ahí, y no se cierra ni se corre.» (por confirmar) | 8,8 s |
| uso | «Las tres gazas tiran a la vez, el tronco avanza por la tierra, y ninguna se corre.» | 5,1 s |
| cierre | «Aguanta mientras la gaza tira: si la sueltas y la cuerda sigue tirando, el nudo se puede correr.» | 5,9 s |

- **Los planos.** 1, nudo: una gaza de cerca, atada en cámara rápida. 2, por qué: más cerca, la gaza tira hacia su costado a velocidad real y sus patas quedan apretadas. 3, construcción: no lleva idea «arma»; las otras dos gazas se ven hechas al abrir el plano. 4, prueba: las tres tiran a la vez hacia fuera del cuadro. 5, de lejos: la cámara acompaña al tronco.
- **La prueba que se ve:** el tronco se arrastra por la tierra (de medio plano) y la gaza no se cierra ni se corre (de cerca, 2 a 3 s sin voz). Con el tronco y sin personas: las gazas tiran hacia fuera del cuadro. Mientras dura, la gaza nunca deja de tirar. Sin viento.
- **De dónde sale el porqué:** las patas por encima de la vuelta y por debajo del otro firme, y que no se cierra ni se corre, de su `verificacion`; el cierre, de sus cuidados y su seguridad.

#### 11. Silla de bombero, en la leña (`tronco-disparejo`)

«Un tronco disparejo». La voz dura 30,5 s, y la escena, unos 39. El reel, unos 54 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con la silla de bombero arrastras un tronco con una gaza en cada punta.» | 4,7 s |
| hace | «Antes de trabarlas, ajustas cada gaza a su grosor. La más grande va en la punta más gruesa.» | 5,7 s |
| por qué | «Cada gaza pasa por un cote, hecho con el firme de su lado. Un lado del cote va por encima de las dos patas y el otro por debajo: cerrado contra el nudo, no las deja correrse.» | 10,0 s |
| uso | «La cuerda se tensa, el tronco se arrastra parejo, y cada gaza conserva su tamaño.» | 5,4 s |
| cierre | «Con los cotes cerrados ya no se ajustan: el tamaño lo decides antes.» | 4,8 s |

- **Los planos.** 1, nudo: el nudo de cerca, en cámara rápida; las gazas se ajustan, una más grande y otra más chica, a las dos puntas del tronco. 2, por qué: más cerca, en un cote, que se cierra contra el nudo a velocidad real. No lleva construcción. 4, prueba: el tronco se arrastra. 5, de lejos: la cámara acompaña al tronco.
- **La prueba que se ve:** la cuerda se tensa, el tronco se arrastra parejo (de medio plano) y los cotes no dejan que las gazas se corran (de cerca, 2 a 3 s sin voz). Con un objeto y sin personas. Sin viento.
- **De dónde sale el porqué:** el cote de cada lado, por encima y por debajo de las dos patas, de su `verificacion`; que traba la gaza para que no se corra, de sus usos; el cierre, de sus cuidados.

### La segunda tanda de los 33 (aprobada el 30 nov)

Once nudos: los tres que unen dos puntas (el rizo, el pescador y el pescador doble), el nudo aguja y los siete que van sobre un poste o un palo (el ballestrinque doble, la vuelta de braza, la media llave y dos cotes, el fugitivo, el constrictor, el de liberación rápida y la presilla de alondra). Gabriel la aprobó con una frase cambiada («Sí, con la frase»): `por-que` del fugitivo, donde «seno» se repetía cinco veces. Los textos están solo aquí, como los de la primera.
- **Lo aprobado sigue,** palabra por palabra, como en la primera. En el rizo, la segunda oración pasó a `hace`, para que «Queda apretada» quede junto a la colchoneta que nombra.
- **Leídos de corrido,** por los «la», «lo», «uno» y «otro» que quedan lejos: cada uno repite el nombre cuando hay dos a los que podría referirse.
- **El viento:** lo llevan el pescador, el pescador doble, el nudo aguja, la media llave y dos cotes, el fugitivo y el de liberación rápida. En el fugitivo y en el de liberación rápida es una sola ráfaga, que crece y no afloja la cuerda, porque sus fichas dicen que se aflojan con los tirones que van y vienen. Van sin viento el rizo, el ballestrinque doble, la vuelta de braza, el constrictor y la presilla.
- **Los que se sueltan** (la vuelta de braza, el fugitivo y el de liberación rápida): primero aguantan y después se sueltan, en ese orden y a velocidad real. El tirón necesita cuadros del motor en los tres.
- **Comprobado:** los once pasan `estilo_del_guion`, los términos de sección y `guion.problemas` enteros, con sus ideas puestas en memoria.
- **El reel:** con las voces estimadas, llevan `por-que` el rizo y el fugitivo, que sin ella quedan en poco menos de 45 s, y no la llevan el constrictor y el de liberación rápida, que pasan por tres décimas. Los cuatro los deciden las voces de verdad, al montarlos.

**Por confirmar, con cuerda:**
- **Rizo:** «Cuando la colchoneta empuja, las dos U se cierran».
- **Presilla de alondra:** que con la linterna colgada de un palo parado no baja («la presilla no se corre»): la ficha dice que aguanta mejor cuando tiran los dos extremos, y no dice nada de tirar a lo largo del palo.

#### 1. Rizo, en la tienda (`colchoneta-enrollada`)

«La colchoneta enrollada». La voz dura 26,7 s, y la escena, unos 36. El reel, unos 55 s, con el porqué.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con un rizo atas la colchoneta enrollada.» | 3,5 s |
| hace | «Queda apretada, el nudo es plano y no molesta, y después se desata fácil. El rizo une las dos puntas de una misma cuerda.» | 7,5 s |
| por qué | «Cada punta forma una U que abraza los dos tramos de la otra punta, y sale junto a su propio firme. Cuando la colchoneta empuja, las dos U se cierran, y el nudo no se suelta.» (por confirmar) | 9,7 s |
| uso | «Ahora la colchoneta empuja para desenrollarse. La cuerda se tensa, y el nudo sigue plano.» | 6,1 s |

- **Los planos.** 1, nudo: la colchoneta enrollada junto a la tienda; las dos puntas se juntan encima y el rizo se ata en cámara rápida. 2, por qué: más cerca y desde arriba, las dos U; la cuerda se tensa a velocidad real y se cierran. No lleva construcción. 4, prueba. 5, de lejos: la mochila y la tienda (los últimos segundos de la prueba, sin voz).
- **La prueba que se ve:** la colchoneta empuja para desenrollarse y la cuerda se tensa (de medio plano), y el nudo queda plano y no se suelta (de cerca, 2 a 3 s sin voz). Sin viento, y la carga no da tirones: su ficha dice que si se tira fuerte o la cuerda se sacude, se deforma y se suelta. Ata, no une dos cuerdas que cargan.
- **De dónde sale el porqué:** la U de cada punta que abraza los dos tramos de la otra, la punta junto a su firme y que queda plano, de su `verificacion`; que une las dos puntas de una misma cuerda, de sus usos. Son cuatro ideas: la segunda oración aprobada pasó a `hace`, junto a la colchoneta que nombra.

#### 2. Pescador, en la tienda (`viento-roto`), con viento

«Un viento roto». La voz dura 27,8 s, y la escena, unos 37. El reel, unos 50 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Si se rompe un viento de la tienda de campaña, unes las dos partes con un pescador.» | 5,0 s |
| hace | «Cada parte lleva un nudo simple que abraza a la otra parte, y los dos nudos quedan juntos.» | 5,5 s |
| por qué | «Al tirar de los dos firmes, los nudos se corren hasta toparse y se traban. Con los nudos trabados, las cuerdas ya no se separan.» | 7,1 s |
| uso | «Llega una ráfaga, la tienda tira de la cuerda, y la unión no se suelta.» | 4,8 s |
| cierre | «En cuerdas delgadas o resbalosas, donde un rizo se soltaría, el pescador aguanta.» | 5,4 s |

- **Los planos.** 1, nudo: las dos partes del viento roto, una junto a la otra; los dos nudos se atan en cámara rápida y quedan separados. 2, por qué: más cerca, se tira de los dos firmes a velocidad real: los nudos corren, se topan y se traban. No lleva construcción. 4, prueba. 5, de lejos: la cámara sigue la cuerda hasta la tienda.
- **La prueba que se ve:** con viento del motor. Una ráfaga mueve la tienda y tensa la cuerda (de medio plano, 3 s), y los dos nudos siguen juntos (de cerca, 4 s, y 2 a 3 s sin voz).
- **De dónde sale el porqué:** el nudo simple que abraza a la otra, los dos juntos y que al tirar se traban y no se separan, de su `verificacion`; que corren hasta toparse, del paso 6.

#### 3. Pescador doble, en el comedor (`anillo-del-prusik`), con viento

«El anillo del prusik». La voz dura 30,3 s, y la escena, unos 39. El reel, unos 51 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con un pescador doble cierras un cordino en anillo, firme aunque sea resbaloso.» | 5,1 s |
| hace | «Ese anillo es el que se usa en el prusik. El nudo une las dos puntas del mismo cordino.» | 5,7 s |
| por qué | «Cada punta da dos vueltas alrededor de los dos tramos del cordino, y su chicote pasa por dentro de esas vueltas. Al tirar del anillo, los dos nudos se juntan y se traban.» | 9,1 s |
| uso | «Sopla el viento, la esquina del toldo tira del anillo, y los dos nudos siguen juntos.» | 5,2 s |
| cierre | «Es un nudo para dejarlo hecho: apretado, a veces no se puede desatar.» | 5,1 s |

- **Los planos.** 1, nudo: el cordino de cerca, con las dos puntas lado a lado; los dos nudos se atan en cámara rápida. 2, por qué: más cerca, se tira del anillo a velocidad real: los nudos se juntan y se traban. No lleva construcción. 4, prueba: el anillo en el prusik de la esquina del toldo. 5, de lejos: el toldo.
- **La prueba que se ve:** con viento del motor. El toldo tira del anillo en ráfagas (de medio plano, 3 s) y los dos nudos siguen juntos (de cerca, 4 s, y 2 a 3 s sin voz). Con el toldo y sin personas.
- **De dónde sale el porqué:** las dos vueltas con el chicote por dentro y los nudos juntos, de su `verificacion`; que al tirar se juntan y se traban, del paso 6; el cierre, de sus cuidados.

#### 4. Nudo aguja, en el asta (`destorcedor-de-la-bandera`), con viento

«El destorcedor de la bandera». La voz dura 27,5 s, y la escena, unos 36. El reel, unos 49 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con un nudo aguja atas la driza al destorcedor de la bandera: con el viento la bandera gira, y la driza no se tuerce.» | 7,1 s |
| hace | «La driza pasa por el ojo del destorcedor y vuelve, y el nudo une los dos tramos.» | 5,1 s |
| por qué | «El chicote da dos vueltas al firme, y una vuelta y media al tramo que vuelve del destorcedor. Al tirar del firme, todas esas vueltas se aprietan, y no se corren.» | 8,8 s |
| uso | «La bandera sube, el viento la hace girar, y el destorcedor gira con la bandera. El nudo no se corre.» | 6,4 s |

- **Los planos.** 1, nudo: el destorcedor de cerca; la driza pasa por el ojo y el nudo se ata en cámara rápida. 2, por qué: más cerca, se tira del firme a velocidad real y las vueltas se aprietan. No lleva construcción. 4, prueba: la bandera se engancha y sube. 5, de lejos: la cámara sube hasta la bandera en lo alto.
- **La prueba que se ve:** con viento: la bandera gira y el destorcedor gira con ella (de medio plano, 3 s), la driza no se tuerce y el nudo no se corre (de cerca, 4 s, y 2 a 3 s sin voz). Hoy la bandera la mueve una onda de la utilería (T22c): si el motor no la mueve, al menos el destorcedor tiene que girar con ella.
- **De dónde sale el porqué:** las dos vueltas al firme, la vuelta y media al otro tramo y que al tirar se aprietan y no se corren, de su `verificacion`. Son cuatro ideas: no lleva cierre. La ficha habla de un sedal; en la escena es la driza, como ya estaba aprobada.

#### 5. Ballestrinque doble, en la cocina (`balde-en-el-poste`)

«Un balde en el poste». La voz dura 32,2 s, y la escena, unos 41. El reel, unos 53 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Cuando la carga tira a lo largo del palo, el ballestrinque doble no resbala: con él cuelgas un balde de un poste parado.» | 7,0 s |
| hace | «El nudo sujeta la cuerda al poste, y de la cuerda cuelga el balde.» | 4,5 s |
| por qué | «Del lado de la carga, la cuerda da dos vueltas, y las dos vueltas pasan por encima del firme. Al tirar a lo largo del poste, aprietan el firme contra la madera.» | 8,6 s |
| uso | «El balde se llena, la cuerda tira hacia abajo, y el nudo se queda en su lugar.» | 5,2 s |
| cierre | «Eso sí, tira siempre a lo largo del poste y hacia el lado de las dos vueltas: hacia un costado, el nudo se corre.» | 6,8 s |

- **Los planos.** 1, nudo: el poste de cerca; el nudo se ata en cámara rápida, con las dos vueltas hacia abajo. 2, por qué: más cerca y de lado, se tira del firme hacia abajo a velocidad real: las dos vueltas aprietan el firme contra el poste. No lleva construcción. 4, prueba. 5, de lejos: la cocina.
- **La prueba que se ve:** el balde se llena y la cuerda se tensa (de medio plano, 3 s), y el nudo no resbala por el poste (de cerca, 4 s, y 2 a 3 s sin voz). Tira siempre hacia abajo y sin viento: su ficha dice que hacia un costado, o hacia el otro lado, se corre.
- **De dónde sale el porqué:** las dos vueltas del lado hacia donde tira el firme, que las dos pasan por encima de él y que al tirar a lo largo aprietan y no se corre, de su `verificacion`; «aprietan el firme contra la madera», de su error; el cierre, de sus cuidados.

#### 6. Vuelta de braza, en la leña (`atado-de-lena`)

«Un atado de leña». La voz dura 29,8 s, y la escena, unos 39. El reel, unos 49 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con una vuelta de braza levantas un atado de leña: mientras tiras, aguanta, y cuando dejas de tirar, se deshace casi sola.» | 7,4 s |
| hace | «La cuerda rodea el atado, y el firme levanta toda la leña.» | 4,5 s |
| por qué | «El chicote rodea el firme y después se enrolla tres veces en su propio tramo. Al tirar del firme, la vuelta se cierra sobre la leña, y el chicote queda apretado contra los palos.» | 9,8 s |
| uso | «El firme se tensa, el atado sube, y el nudo no se corre. Cuando el atado vuelve al suelo, la cuerda se afloja y la vuelta se deshace.» | 8,1 s |

- **Los planos.** 1, nudo: el atado en el suelo; la vuelta se ata en cámara rápida. 2, por qué: más cerca, se tira del firme a velocidad real: la vuelta se cierra y el chicote queda apretado contra los palos. No lleva construcción. 4, prueba: el atado sube y vuelve al suelo. 5, de lejos: la pila de leña (los últimos segundos, con la cuerda suelta).
- **La prueba que se ve:** primero aguanta: el atado sube y queda quieto en el aire 2 s o más (de medio plano y de cerca). Después se suelta: baja, la cuerda se afloja y la vuelta se deshace casi sola, a velocidad real. En ese orden. Con un objeto y nadie debajo. Sin viento: su ficha dice que si la cuerda se afloja, el nudo se suelta.
- **De dónde sale el porqué:** el chicote que rodea el firme y se enrolla tres veces en su propio tramo, la vuelta que se cierra y el chicote apretado contra el palo, de su `verificacion`. Son cuatro ideas: no lleva cierre.

#### 7. Media llave y dos cotes, en la tienda (`viento-al-arbol`), con viento

«Un viento a un árbol». La voz dura 30,0 s, y la escena, unos 39. El reel, unos 50 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Cuando un viento de la tienda de campaña va a un árbol, lo amarras con una media llave y dos cotes: aguanta aunque las ráfagas tiren para todos lados, y después se desata fácil.» | 9,8 s |
| hace | «La media llave son las vueltas al árbol, y los dos cotes cierran la cuerda sobre su propio firme.» | 5,4 s |
| por qué | «La cuerda da dos vueltas completas al árbol, y esas vueltas aguantan el tirón. Los cotes rodean solo el firme, los dos hacia el mismo lado: por eso no se corren.» | 8,9 s |
| uso | «Llega una ráfaga. La tienda se mueve, la cuerda cambia de dirección, y el nudo no se suelta.» | 5,9 s |

- **Los planos.** 1, nudo: el árbol de cerca, con la cuerda floja; las vueltas y los dos cotes se hacen en cámara rápida. 2, por qué: más cerca, se tira del firme a velocidad real: las vueltas aprietan el tronco y los cotes no se corren. No lleva construcción. 4, prueba. 5, de lejos: la tienda, sujeta al árbol.
- **La prueba que se ve:** con viento del motor. Una ráfaga mueve la tienda y la cuerda tira hacia un lado y hacia el otro (de medio plano, 3 s), y el nudo no se corre (de cerca, 4 s, y 2 a 3 s sin voz). Aquí el viento sí puede cambiar de dirección: es lo que dice su ficha.
- **De dónde sale el porqué:** las dos vueltas completas, los cotes que rodean solo el firme hacia el mismo lado y que al tirar no se corren, de su `verificacion`; que las vueltas aguantan el tirón, del paso 2. «por eso no se corren», de su error: girados al revés, se aflojan al tirar. Son cuatro ideas: no lleva cierre.

#### 8. Fugitivo, en la leña (`lona-de-la-lena`), con viento

«La lona de la leña». La voz dura 27,6 s, y la escena, unos 37. El reel, unos 53 s, con el porqué.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «El fugitivo deja algo amarrado por un rato: aunque la cuerda tire, con un tirón del chicote se suelta.» | 6,5 s |
| hace | «Aquí amarra al poste la cuerda de la lona que cubre la leña.» | 4,3 s |
| por qué | «Un seno rodea el poste. Por dentro pasa el seno del firme, y por dentro de ese, el del chicote: cuando el firme tira, lo aprieta.» | 8,0 s |
| uso | «El viento levanta la lona, la cuerda tira, y el nudo aguanta. Ahora, un tirón del chicote: el nudo se suelta entero, aunque la lona siga tirando.» | 9,0 s |

- **Los planos.** 1, nudo: el poste de cerca, con la cuerda de la lona; los tres senos se hacen en cámara rápida. 2, por qué: más cerca, el firme tira a velocidad real y aprieta el seno del chicote. No lleva construcción. 4, prueba: aguanta y se suelta. 5, de lejos: la pila de leña, con la lona que se levanta de esa esquina.
- **La prueba que se ve:** con viento del motor, y en este orden. Primero aguanta: el viento levanta la lona y la cuerda tira, 2 s o más (de medio plano y de cerca). Después, un tirón del chicote y se suelta entero, a velocidad real, con la lona todavía tirando. La ráfaga solo crece y no afloja la cuerda: su ficha dice que con el firme flojo, o con tirones que van y vienen, se puede aflojar.
- **De dónde sale el porqué:** el seno del firme por dentro del que rodea el palo, el del chicote por dentro del seno del firme, que el firme aprieta al tirar, y que al tirar del chicote se suelta entero, de su `verificacion`. Son cuatro ideas: no lleva cierre.

#### 9. Constrictor, en la cocina (`saco-de-arroz`)

«La boca de un saco». La voz dura 30,5 s, y la escena, unos 40. El reel, unos 45 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «El constrictor aprieta y no suelta: con él cierras la boca de un saco, y aunque lo levantes, no se abre.» | 6,3 s |
| hace | «La cuerda da dos vueltas a la boca del saco y junta toda la tela.» | 4,4 s |
| por qué | «La diagonal cruza por encima de los dos extremos, y el chicote pasa por debajo de la diagonal y también del firme. Al tirar de los dos extremos, el nudo aprieta la tela y no se corre.» | 10,0 s |
| uso | «El saco se levanta del suelo, el peso tira de la tela, y la boca sigue cerrada.» | 5,4 s |
| cierre | «Apretado, cuesta mucho desatarlo: a veces hay que cortarlo.» | 4,5 s |

- **Los planos.** 1, nudo: la boca del saco, recogida; el constrictor se ata en cámara rápida. 2, por qué: más cerca, se tira de los dos extremos a velocidad real: la diagonal los aprieta y la tela se cierra. No lleva construcción. 4, prueba. 5, de lejos: la cocina.
- **La prueba que se ve:** el saco se levanta del suelo y el peso tira de la tela (de medio plano, 3 s), y la boca sigue cerrada (de cerca, 4 s, y 2 a 3 s sin voz). El saco sube tomado de la tela, por encima del nudo, como si lo levantara una mano que no se ve, y no colgado de la cuerda: su ficha dice que no sirve para colgar ni arrastrar cargas. Lo decidió Gabriel el 30 nov («Sí, de la tela»). Sin viento.
- **De dónde sale el porqué:** la diagonal por encima de los dos extremos, el chicote por debajo de la diagonal y del firme, y que al tirar de los dos no se corre, de su `verificacion`; el cierre, de sus cuidados. La ficha dice que muerde el palo; aquí es la tela recogida, que también es algo redondo.

#### 10. Nudo de liberación rápida, en la tienda (`viento-a-la-anilla`), con viento

«El viento en la anilla». La voz dura 32,3 s, y la escena, unos 41. El reel, unos 45 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «En la tienda de campaña, el viento se ancla a la anilla con un nudo de liberación rápida, y en la estaca se tensa con un tensor ajustable.» | 8,0 s |
| hace | «El nudo sujeta la cuerda a la anilla, y el chicote queda suelto, del lado contrario.» | 5,5 s |
| por qué | «El lazo va por encima del firme y el seno por debajo, atrapado entre el lazo y el firme. Al tirar del firme, el lazo se cierra sobre el seno, y el nudo no se corre.» | 9,6 s |
| uso | «Llega una ráfaga, la tienda tira de la cuerda, y el nudo aguanta.» | 4,7 s |
| cierre | «Al desarmar la tienda, un tirón del chicote y se suelta al instante.» | 4,5 s |

- **Los planos.** 1, nudo: la anilla de cerca; el nudo se ata en cámara rápida. 2, por qué: más cerca, se tira del firme a velocidad real y el lazo se cierra sobre el seno. 3, construcción: no lleva idea «arma»; al abrir el plano se ve la cuerda tensa hasta la estaca, con su tensor ajustable. 4, prueba: aguanta. 5, de lejos (con el cierre): el tirón del chicote, y la cuerda que cae desde la anilla.
- **La prueba que se ve:** con viento del motor, y en este orden. Primero aguanta: una ráfaga tensa la cuerda y el nudo no se corre, 2 s o más (de medio plano y de cerca). Después se suelta de un tirón, a velocidad real, con el cierre. Una sola ráfaga, sin tirones que van y vienen: su ficha dice que con los tirones se afloja o se traba, y que no se deje en algo que se mueve todo el día.
- **De dónde sale el porqué:** el lazo encima del firme, el seno atrapado entre los dos, y que al tirar del firme el lazo se cierra y no se corre, de su `verificacion`.

#### 11. Presilla de alondra, en la tienda (`linterna-en-la-entrada`)

«La linterna de la entrada». La voz dura 28,6 s, y la escena, unos 38. El reel, unos 46 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con una presilla de alondra cuelgas la linterna del palo de la tienda de campaña.» | 5,1 s |
| hace | «El nudo sujeta el cordón al palo, y la linterna cuelga de los dos extremos del cordón.» | 5,3 s |
| por qué | «La cuerda rodea el palo con dos vueltas, y el firme y el chicote salen juntos por el medio. Cuando el firme y el chicote tiran a la vez, las vueltas aprietan el palo.» | 9,1 s |
| uso | «La linterna queda colgando, el cordón se tensa, y la presilla no se corre.» (por confirmar) | 4,8 s |
| cierre | «Se hace rápido, y aunque quede tirante, se desata fácil.» | 4,3 s |

- **Los planos.** 1, nudo: el palo de la entrada de cerca; la presilla se ata en cámara rápida y los dos extremos quedan sueltos. 2, por qué: más cerca, el firme y el chicote tiran a la vez, a velocidad real, y las vueltas aprietan el palo. No lleva construcción. 4, prueba: la linterna se cuelga. 5, de lejos: la tienda.
- **La prueba que se ve:** la linterna queda colgando de los dos extremos y el cordón se tensa (de medio plano, 3 s), y la presilla no baja por el palo (de cerca, 4 s, y 2 a 3 s sin voz). Sin viento. Tiran los dos extremos a la vez: su ficha dice que si tira solo el firme, se puede correr.
- **De dónde sale el porqué:** las dos vueltas, el firme y el chicote juntos por el medio, y que al tirar de los dos a la vez aprietan, de su `verificacion`.

### La tercera tanda de los 33 (aprobada el 30 nov)

Los once que quedaban, y con ellos se acaban los textos: los cuatro del comedor, la tienda y el asta que se tensan (el prusik, el tensor, el tensor ajustable y la vuelta de cornamusa), la eslinga de barril, los amarres redondo, diagonal y trípode, el refuerzo de cabo, el adujado y el puño de mono. Gabriel la aprobó con una frase cambiada («Sí, con la frase»): `hace` del prusik, que iba al revés («…y de los tramos del anillo tira la esquina»). Los textos están solo aquí, como los de las otras dos.
- **Lo aprobado sigue,** palabra por palabra. El tensor ajustable y la vuelta de cornamusa son los dos ejemplos de la regla, aprobados con el diseño (29 nov): van tal cual, y no hay nada que revisar en ellos.
- **Los tres amarres** explican qué aprieta (los ahorcados, sobre las vueltas) y que la cuerda va tensa, que es lo que falta en su nuevo error, el amarre flojo (T21e). En el trípode, las vueltas van firmes, sin exagerar, para que se pueda abrir. Podrían nombrar a la gente, pero ninguno lo necesita, y ninguno la muestra.
- **Leídos de corrido,** por los «la», «lo», «uno» y «otro» que quedan lejos, y por las palabras que se repiten: en ninguna idea una misma palabra suena más de dos veces (se contó).
- **El viento:** lo llevan el prusik, el tensor, el tensor ajustable, la vuelta de cornamusa y el amarre redondo, y se dice en su prueba. Van sin viento la eslinga de barril (con la cuerda floja, el anillo se afloja), los amarres diagonal y trípode, el refuerzo, el adujado y el puño de mono.
- **Lo que no lleva carga** (el refuerzo, el adujado y el puño de mono): la prueba es su oficio.
- **Comprobado:** los once pasan `estilo_del_guion`, los términos de sección y `guion.problemas` enteros, con sus ideas puestas en memoria.
- **El reel:** con las voces estimadas, llevan `por-que` el prusik, el tensor ajustable y la eslinga de barril, que sin ella no llegan a 45 s. El prusik y la eslinga quedan a pocas décimas: los deciden las voces de verdad, al montarlos.

**Por confirmar, con cuerda:**
- **Vuelta de cornamusa:** «al cote del final le llega muy poca fuerza» (ya estaba por confirmar en el ejemplo).
- **Adujado:** «lo que tuerce el primero, lo quita el segundo»: la ficha dice que cada seno tuerce un poco la cuerda y que, sin alternar, salen cocas.
- **Puño de mono:** «que se sujetan entre ellos»: la ficha dice que en cada cara unas vueltas pasan por encima de otras, y en su error, que si el tercer juego va por fuera, nada lo sujeta.

#### 1. Prusik, en el comedor (`esquina-en-la-cumbrera`), con viento

«La esquina del toldo». La voz dura 34,2 s, y la escena, unos 43. El reel, unos 55 s, con el porqué.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «El prusik se corre por la cuerda cuando está suelto, y con carga se aprieta y no se mueve: con él ajustas la esquina del toldo en la cumbrera.» | 7,9 s |
| hace | «El anillo de cordino agarra la cumbrera, que es más gruesa, y la esquina tira de los dos tramos del anillo.» | 6,4 s |
| por qué | «El cordino abraza la cumbrera con tres vueltas arriba y tres abajo, y los tramos salen del medio. Al tirar de los tramos, las vueltas se aprietan contra la cuerda, y el nudo no se corre.» | 9,8 s |
| uso | «Sopla el viento, la esquina del toldo tira del anillo, y el prusik no se mueve de su lugar.» | 5,6 s |
| cierre | «Para cambiarlo de lugar, quítale la carga y vuelve a correrlo.» | 4,3 s |

- **Los planos.** 1, nudo: el prusik en la cumbrera, sin carga; se corre por la cuerda hasta su lugar, a 2 veces. 2, por qué: más cerca, los tramos se tensan a velocidad real y las vueltas de los dos lados se aprietan. No lleva construcción. 4, prueba. 5, de lejos: el toldo.
- **La prueba que se ve:** con viento del motor. La esquina del toldo tira en ráfagas (de medio plano, 3 s) y el prusik no se corre por la cumbrera (de cerca, 4 s, y 2 a 3 s sin voz). Con el toldo y sin personas: su ficha dice que se practica sin carga o con un objeto.
- **De dónde sale el porqué:** tres vueltas arriba y tres abajo, los tramos que salen del medio y que al tirar agarra y no se corre, de su `verificacion`; que la cuerda es más gruesa y que con carga se aprieta, de sus usos.

#### 2. Tensor, en el comedor (`cumbrera-tensa`), con viento

«La cumbrera del toldo». La voz dura 32,2 s, y la escena, unos 41. El reel, unos 48 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con un tensor tensas la cuerda del toldo entre dos árboles.» | 3,9 s |
| hace | «El seno del nudo trabaja de polea: tiras con menos fuerza, y la cuerda queda firme.» | 5,5 s |
| por qué | «El chicote rodea el árbol y vuelve por dentro del seno: al tirar, se tensa el firme. Arriba, el primer lazo aprieta la punta del segundo, y por eso el nudo no se corre.» | 9,8 s |
| uso | «La cumbrera cuelga floja. Tiras del chicote, la cuerda sube, y el toldo queda firme. Sopla el viento, y la cuerda no se afloja.» | 7,7 s |
| cierre | «Para desarmar el tensor, sueltas el chicote y tiras de la punta del lazo de arriba.» | 5,3 s |

- **Los planos.** 1, nudo: el tensor de cerca, en la punta de la cumbrera floja, junto al árbol B; los dos lazos se hacen en cámara rápida. 2, por qué: más cerca, la cuerda que rodea el árbol y vuelve por el seno, y arriba, el primer lazo que aprieta la punta del segundo, a 3 veces como mucho; la cumbrera sigue floja, porque se tensa en la prueba. No lleva construcción. 4, prueba. 5, de lejos: el toldo armado y firme.
- **La prueba que se ve:** con viento del motor. La cumbrera sube y se tensa (de medio plano, 3 s), y con las ráfagas el nudo de arriba no se corre (de cerca, 4 s, y 2 a 3 s sin voz), ya asegurado con sus dos cotes, como en el paso 6. El cierre no se muestra: solo se dice.
- **De dónde sale el porqué:** la punta del segundo lazo apretada por el primero, el chicote que sube por el seno y que al tirar el firme se tensa y el nudo de arriba no se corre, de su `verificacion`; el cierre, también.

#### 3. Tensor ajustable, en la tienda (`viento-a-la-estaca`), con viento

«El viento en la estaca». La voz dura 31,2 s, y la escena, unos 40. El reel, unos 52 s, con el porqué.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «En la tienda de campaña, el viento ya está anclado a la anilla con un nudo de liberación rápida.» | 6,1 s |
| hace | «En la estaca, lo tensas con un tensor ajustable: lo corres por la cuerda para tensar o aflojar, y cuando la cuerda tira, se traba.» | 7,6 s |
| por qué | «Las vueltas del chicote rodean el firme. Con la cuerda floja resbalan por él, y por eso el nudo se corre. Cuando la tienda tira, lo aprietan y no lo dejan pasar.» | 9,1 s |
| uso | «Llega una ráfaga, la tienda tira, y el nudo no se mueve.» | 4,3 s |
| cierre | «Y si con la lluvia la cuerda cambia de largo, lo corres otra vez.» | 4,2 s |

- **Los planos.** los del ejemplo 1 de la regla, sin cambios.
- **La prueba que se ve:** la del ejemplo 1, con viento del motor: la ráfaga en la tela (de medio plano, 3 s) y en el nudo (de cerca, 4 s, y 2 a 3 s sin voz).
- **De dónde sale el porqué:** es el ejemplo 1 de la regla, que Gabriel aprobó con el diseño (29 nov): va tal cual.

#### 4. Vuelta de cornamusa, en el asta (`driza-en-la-cornamusa`), con viento

«La driza de la bandera». La voz dura 31,3 s, y la escena, unos 40. El reel, unos 51 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «La driza que sube la bandera se asegura en la cornamusa del asta: aguanta los tirones del viento, y se suelta en un momento, aunque esté tensa.» | 8,4 s |
| hace | «La cornamusa sostiene la driza, y la driza sostiene la bandera en lo alto.» | 5,0 s |
| por qué | «La cuerda pasa bajo los dos cuernos y se cruza por encima. En cada pasada roza contra la cornamusa, y al cote del final le llega muy poca fuerza.» (por confirmar) | 8,3 s |
| uso | «Sopla el viento, la bandera tira de la driza, y la vuelta no se corre.» | 4,7 s |
| cierre | «Para bajarla, sacas el cote y las diagonales, y la driza queda libre.» | 4,8 s |

- **Los planos.** los del ejemplo 2 de la regla, sin cambios.
- **La prueba que se ve:** la del ejemplo 2, con viento, y en este orden: primero aguanta (la bandera en el viento y la cornamusa de cerca, con 2 a 3 s sin voz) y después se suelta y la bandera baja. La bandera la mueve hoy una onda de la utilería (T22c): la driza tiene que tirar con ella.
- **De dónde sale el porqué:** es el ejemplo 2 de la regla, que Gabriel aprobó con el diseño (29 nov): va tal cual.

#### 5. Eslinga de barril, en el arroyo (`balde-del-arroyo`)

«Agua del arroyo». La voz dura 31,0 s, y la escena, unos 40. El reel, unos 57 s, con el porqué.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «La eslinga de barril sube un balde lleno de agua sin inclinarlo: aunque esté abierto, no se derrama.» | 6,3 s |
| hace | «La cuerda sostiene el balde por debajo y lo abraza por el costado.» | 4,5 s |
| por qué | «La cuerda pasa por el centro de la base, y el anillo abraza el costado por encima de la mitad. A cada lado, el extremo que sube queda enganchado con el anillo: por eso el balde no se voltea.» | 11,1 s |
| uso | «La cuerda se tensa desde el puente, el balde se despega del suelo, y el agua no se derrama.» | 5,6 s |
| cierre | «Levanta despacio y parejo, sin tirones.» | 3,4 s |

- **Los planos.** 1, nudo: el balde lleno en la orilla; el medio nudo se abre y baja por el borde en cámara rápida. 2, por qué: más cerca y a un costado, la cuerda se tensa a velocidad real y el extremo que sube engancha el anillo. No lleva construcción. 4, prueba. 5, de lejos: la cámara sube con el balde hasta el puente.
- **La prueba que se ve:** el balde se despega del suelo y sube derecho (de medio plano, 3 s), y el anillo no se corre ni el agua se derrama (de cerca, 4 s, y 2 a 3 s sin voz, con el balde quieto en el aire). Despacio y parejo, sin tirones, y nadie debajo. Sin viento: su ficha dice que con la cuerda floja el anillo se afloja.
- **De dónde sale el porqué:** la cuerda por el centro de la base, el anillo por encima de la mitad y el extremo enganchado a cada lado, de su `verificacion`; que el balde no se voltea, de sus errores (con el anillo bajo o solo apoyado, se voltea); el cierre, de sus cuidados.

#### 6. Amarre redondo, en el asta (`asta-de-dos-palos`), con viento

«El asta de la bandera». La voz dura 31,2 s, y la escena, unos 40. El reel, unos 56 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con amarres redondos unes dos palos a lo largo para alargarlos: con ellos se arma el asta de la bandera, y los palos no se corren.» | 7,7 s |
| hace | «Van dos amarres, separados, en el tramo donde los palos quedan lado a lado.» | 5,0 s |
| por qué | «Las vueltas rodean los dos palos, y los ahorcados, por el medio, aprietan las vueltas. Con la cuerda tensa de principio a fin no quedan huecos, y la madera no resbala.» | 9,0 s |
| uso | «La bandera sube, el viento mueve el asta, y los palos siguen en su lugar.» | 4,8 s |
| cierre | «Para probar el amarre, tira de un palo a lo largo: no se corre.» | 4,7 s |

- **Los planos.** 1, nudo: los dos palos juntos, acostados; las vueltas del primer amarre se dan en cámara rápida. 2, por qué: más cerca, los ahorcados entre los palos, a 3 veces como mucho, con «y los ahorcados». No lleva idea «arma»: al abrir el plano se ven los dos amarres y el asta parada. 4, prueba. 5, de lejos: la cámara sube desde los amarres hasta la bandera.
- **La prueba que se ve:** con viento: la bandera sube, el asta se mueve (de medio plano, 3 s) y los palos no se corren en los dos amarres (de cerca, 4 s, y 2 a 3 s sin voz). Sin personas en la imagen.
- **De dónde sale el porqué:** las vueltas alrededor de los dos palos, los ahorcados que aprietan por el medio y que no se corre al tirar a lo largo, de su `verificacion`; que van dos amarres, de su error «Un solo amarre para alargar un palo»; «con la cuerda tensa de principio a fin no quedan huecos», del amarre flojo, que pasa a ser su error más común (T21e).

#### 7. Amarre diagonal, en la cocina (`diagonales-de-la-mesa`)

«Las patas de la mesa». La voz dura 32,7 s, y la escena, unos 42. El reel, unos 55 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Las diagonales que refuerzan las patas de la mesa se unen con un amarre diagonal.» | 5,1 s |
| hace | «No se cruzan en ángulo recto, y tienden a separarse. El amarre mantiene juntos los dos palos.» | 5,9 s |
| por qué | «La vuelta de braza del principio junta los palos, aunque haya un hueco. La cuerda rodea el cruce en los dos sentidos, y los ahorcados aprietan todo: con la cuerda bien tensa, los palos no se abren.» | 10,5 s |
| uso | «Ahora la mesa se carga con ollas. El peso empuja las diagonales a separarse, y el cruce no se mueve.» | 6,6 s |
| cierre | «Para probar el amarre, empuja un palo: no se corre ni gira.» | 4,6 s |

- **Los planos.** 1, nudo: el cruce de las diagonales de cerca; la vuelta de braza y las vueltas se dan en cámara rápida. 2, por qué: la misma junta, de frente al hueco entre los palos; los ahorcados, a 3 veces como mucho, con «y los ahorcados». No lleva construcción: la mesa ya está armada. 4, prueba. 5, de lejos: la mesa cargada.
- **La prueba que se ve:** las ollas bajan a la mesa, una tras otra (de medio plano, 3 s o más, con su golpe en la madera), y el cruce no se abre ni gira (de cerca, 4 s, y 2 a 3 s sin voz). Sin personas en la imagen.
- **De dónde sale el porqué:** la vuelta de braza que junta los palos aunque haya un hueco, de sus usos; las vueltas en las dos diagonales, los ahorcados que aprietan y que no se corre ni gira, de su `verificacion`; «con la cuerda bien tensa», del amarre flojo, que pasa a ser su error más común (T21e).

#### 8. Amarre trípode, en el fogón (`tripode-del-fogon`)

«El trípode del fogón». La voz dura 32,3 s, y la escena, unos 41. El reel, unos 56 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con el amarre trípode unes tres palos por una punta y los paras abiertos: es la base de un fogón, y de arriba puedes colgar la olla.» | 7,8 s |
| hace | «El amarre sujeta los tres palos por arriba y deja que las patas se abran abajo.» | 5,2 s |
| por qué | «Las vueltas van firmes, sin exagerar, para que el trípode se pueda abrir. Lo que aprieta son los ahorcados, en cada hueco entre dos palos: si tiras fuerte al ahorcar, las patas no resbalan.» | 10,3 s |
| uso | «La olla se llena, el peso empuja las patas hacia afuera, y el amarre no cede.» | 5,4 s |
| cierre | «Con las patas abiertas, el trípode se para solo.» | 3,7 s |

- **Los planos.** 1, nudo: los tres palos juntos, acostados; las vueltas se dan en cámara rápida. 2, por qué: más cerca, los ahorcados en cada hueco, a 3 veces como mucho, con «Lo que aprieta son los ahorcados». 3, construcción: no lleva idea «arma»; al abrir el plano, las patas se abren y el trípode se para. 4, prueba. 5, de lejos: el fogón.
- **La prueba que se ve:** la olla se llena (de medio plano, 3 s), y los palos no resbalan en el amarre ni las patas se abren más (de cerca, 4 s, y 2 a 3 s sin voz). Sin viento y sin personas en la imagen.
- **De dónde sale el porqué:** las vueltas firmes, sin exagerar, del paso 3; los ahorcados en cada hueco que aprietan las vueltas, y que las patas no resbalan, de su `verificacion`. No choca con sus dos errores: ni flojo (los ahorcados con fuerza, como dice el de T21e) ni demasiado apretado (las vueltas sin exagerar).

#### 9. Refuerzo de cabo, en el comedor (`punta-por-el-ojal`)

«Una punta que no se deshilacha». La voz dura 27,4 s, y la escena, unos 36. El reel, unos 56 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con el refuerzo de cabo, la punta de la cuerda no se deshilacha, aunque pase muchas veces por el ojal.» | 6,0 s |
| hace | «Sirve en las cuerdas que no se pueden fundir, las de algodón. Un cordel delgado aprieta la punta, y las hebras no se abren.» | 6,9 s |
| por qué | «El cordel va enrollado y apretado, una vuelta junto a otra, y sus dos puntas quedan escondidas debajo. Ahí las sujeta el mismo cordel, y el refuerzo no se corre.» | 9,4 s |
| uso | «La punta pasa por el ojal, una y otra vez, y no se abre ninguna hebra.» | 5,0 s |

- **Los planos.** 1, nudo: la punta de la cuerda de algodón junto al ojal de la lona; las vueltas se dan en cámara rápida. 2, por qué: muy de cerca, se tira del extremo corto a velocidad real y las dos puntas quedan debajo. No lleva construcción. 4, prueba: la punta pasa por el ojal. 5, de lejos: la cámara se acerca a la punta, como en la escena aprobada (los últimos segundos de la prueba, sin voz).
- **La prueba que se ve:** su oficio: la punta pasa por el ojal varias veces a velocidad real (de medio plano) y no se abre ninguna hebra ni se corre el cordel (muy de cerca, 2 a 3 s sin voz). Sin viento.
- **De dónde sale el porqué:** las vueltas apretadas una junto a otra, las puntas que quedan debajo y que no se corre, de su `verificacion`. Son cuatro ideas: la segunda oración aprobada pasó a `hace`, junto al refuerzo, porque al final parecía hablar del cordel.

#### 10. Adujado, en el almacén (`cuerda-en-el-gancho`)

«La cuerda del almacén». La voz dura 29,9 s, y la escena, unos 39. El reel, unos 54 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «Con el adujado guardas la cuerda sin que se enrede, y cuando la necesitas, la sueltas rápido.» | 5,8 s |
| hace | «La cuerda queda recogida, apretada por la mitad y lista para colgar del gancho.» | 5,1 s |
| por qué | «Cada seno tuerce un poco la cuerda. Por eso van alternados, uno por encima del extremo y el siguiente por debajo: lo que tuerce el primero, lo quita el segundo.» (por confirmar) | 9,3 s |
| uso | «Sacas el seno de la punta, deshaces las vueltas, y la cuerda cae y sale sin enredarse.» | 5,5 s |
| cierre | «Guárdala seca: si está mojada, déjala secar suelta.» | 4,2 s |

- **Los planos.** 1, nudo: la cuerda extendida; los senos se hacen en cámara rápida. 2, por qué: más cerca y desde arriba, dos senos seguidos, uno por encima del extremo y el otro por debajo, a 3 veces como mucho. 3, construcción: no lleva idea «arma»; al abrir el plano, la aduja cuelga del gancho. 4, prueba. 5, de lejos: la cámara sigue la cuerda hasta el suelo.
- **La prueba que se ve:** su oficio: se saca el seno de la punta, se deshacen las vueltas y la cuerda cae y se desenrolla sin enredarse, a velocidad real. Se suelta como dice su ficha: primero el seno y después las vueltas. Sin viento.
- **De dónde sale el porqué:** que cada seno tuerce un poco la cuerda y van alternados, de su error; que no tiene torceduras, de su `verificacion`; el uso y el cierre, de sus cuidados.

#### 11. Puño de mono, en los árboles (`rama-alta`)

«Por encima de una rama». La voz dura 30,3 s, y la escena, unos 39. El reel, unos 55 s.

| Idea | Lo que dice | Dura |
|---|---|---|
| para | «El peso del puño de mono lleva la cuerda más lejos: con él la lanzas por encima de una rama alta.» | 6,1 s |
| hace | «El puño va en la punta de la cuerda, y al lanzarlo, la cuerda sale detrás.» | 4,8 s |
| por qué | «Son tres juegos de vueltas, que se sujetan entre ellos. Se aprietan de a poco, desde el centro hasta el firme, y el puño queda redondo y duro, con algo de peso.» (por confirmar) | 9,0 s |
| uso | «El puño pasa por encima de la rama, baja del otro lado con su propio peso, y la cuerda queda colgada.» | 6,3 s |
| cierre | «Un cuidado: no le metas una piedra ni nada pesado.» | 4,1 s |

- **Los planos.** 1, nudo: el puño de cerca, en la punta; las vueltas se dan en cámara rápida. 2, por qué: más cerca, se aprieta vuelta por vuelta, a 3 veces como mucho, hasta que queda redondo. No lleva construcción. 4, prueba: el puño vuela por encima de la rama. 5, de lejos: la cuerda colgada de la rama.
- **La prueba que se ve:** su oficio: pasa por encima de la rama y baja del otro lado, llevado por su peso, a velocidad real, y la cuerda queda colgada (2 a 3 s sin voz). Hacia donde no hay nadie, y sin nada pesado adentro: lo dice su ficha. Sin viento. Es la más difícil para el motor; si no sale, el puño va de tirador en la cuerda de la campana, como ya estaba aprobado, y cambian `para` y `uso`.
- **De dónde sale el porqué:** las vueltas que pasan por encima de otras en cada cara y que queda redondo y firme, de su `verificacion`; que se aprietan de a poco, desde el centro hasta el firme, de sus cuidados y del paso 6; «algo de peso», de sus usos. El cierre, de sus cuidados.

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
