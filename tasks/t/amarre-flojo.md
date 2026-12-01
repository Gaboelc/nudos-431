# El amarre flojo, el error más común de los cuatro amarres

## Objetivo

Que el error más común del amarre cuadrado, el diagonal, el redondo y el trípode sea hacer el amarre flojo, en la ficha y en el video. Gabriel (29 nov, al subir las fotos del amarre cuadrado con la cuerda floja): «Quiero que esa misma falla de hacer los amarres flojos sea el error más común de todos». Contestó que es en los cuatro amarres, «En la ficha y en el video», y que el palo «Gira y también se corre».

Reemplaza lo que decidió esa misma noche, unas horas antes: que la ficha no cambiaba y que su error seguía siendo `ahorcados-por-fuera`.

## Estado

Gabriel aprobó el diseño el 29 nov, de noche: «Sí, todo». Está en `main` (30 nov, a5b960e):
- `nudos/plantillas/floja.py` afloja el amarre bien hecho en rondas, con las correcciones de la relajación; los cuatro construyen sin fallas y con todos sus cruces, con el largo entre 9 y 13 % mayor. El trípode lleva sus propias medidas.
- Las cuatro especificaciones tienen `variante: floja` como error con imagen, y el de antes en `otros`, con su `variante` y `uso: ninguno`.
- En el video, la cuerda de la variante se ata como la de cualquier plantilla (`poses_de_variante`). Su falla (`empujar`) está en `nudos/fallas.py`: con 20 N en la punta, desde que se empuja, el flojo gira 22,4° y se corre 3,01 d; el bien hecho, 2,5° y 0,02 d.

## Para la próxima sesión

- **El diagonal y el redondo no cabían** (30 nov): les sobraba un renglón en la página 2. Con un texto más corto en uno de sus «otro error» caben (medido en la página). Gabriel aprobó los dos textos ese día; la voz no cambia.
- **En el trípode, el palo girado** (Gabriel eligió la C, 30 nov): el palo de adelante se abre 7,5° y los ahorcados se arquean solos. Es solo la imagen del error en la ficha (`nudos/girado.py`, que usa `imprimir`): el modelo, el visor y el bien hecho de al lado no cambian, y no entra en el cierre de `construir` ni de `animar`. La pose la saca `python -m nudos --motor girar amarre-tripode`, comprueba que nada se atraviese y que la cuerda conserve la secuencia declarada, y se guarda con su huella en `NUDOS_MODELOS/girados`. Sin ella, `ficha` e `imprimir` fallan y dicen esa orden. Lo que se probó y no quedó: abrir más los ahorcados (parejo pierde cruces; solo en el medio, se ve con joroba) y separar las vueltas.

## Qué falta

0. Los ahorcados del amarre cuadrado, uno encima del otro: el diseño está abajo («Los ahorcados, uno encima del otro»), con las imágenes en `D:/nudos/previas/ahorcados/index.html`. Va antes que la voz y la previa.
1. La voz de los cuatro otra vez, y el capítulo de errores del video («más presencia»).
2. Publicar el sitio, con el permiso de Gabriel.

## Qué espera a Gabriel

Los ahorcados uno encima del otro: si la propuesta es como los ata él, el texto del paso 5, y si los del diagonal van igual (30 nov).

Aprobó las cinco fichas sin volver a atar, y el diagonal como está (30 nov: «Sí a las tres»). Publicar se le pide aparte, después de integrar.

## Archivos y órdenes

- `specs/amarre-cuadrado.yaml`, `amarre-diagonal.yaml`, `amarre-redondo.yaml` y `amarre-tripode.yaml` (`error` y `otros`).
- `nudos/plantillas/amarre.py`, `amarre_diagonal.py`, `paralelos.py` y `pasos.py`; `nudos/spec.py` (`variante`); `docs/formato-spec.md`.
- Las fotos: `entradas/amarre-cuadrado/fallas/IMG_20261129_230643.jpg` a `_230729.jpg` (fuera de git).
- `python -m nudos construir`, `hoja`, `ficha`, `referencia` y `comparar`; `--motor construir`.

## Diseño

Propuesta de la sesión de T21e (29 nov, de noche), sin correr el motor ni Blender. Aprobada el mismo día.

**1. Qué es la variante `floja`.** La misma cuerda del método, con los mismos cruces y en el mismo orden, dada sin tirar: cada vuelta pasa separada de los palos, las vueltas van más separadas entre sí y los ahorcados quedan abiertos, colgando hacia afuera. Sale de las fotos del amarre cuadrado de Gabriel: las vueltas a 1,2 a 1,4 d una de otra (bien hechas, a 1,1), los ahorcados a 2,7 a 3,8 d del palo en el medio de cada costado, y los dos ballestrinques a unos 5,2 d de la cruz (bien hechos, a 4). En la variante, el de cierre va a 5,2; el de inicio, como en el bien hecho, porque el paso 1 es el mismo.
- **Se ve desde la primera vuelta** (`vuelta-1` en las cuatro plantillas): el ballestrinque o la vuelta de braza del comienzo van iguales, y por eso el error y el bien hecho comparten el paso 1.
- **Cómo la traza cada plantilla:** con la cuerda a una holgura de los palos (0,6 d en las vueltas y 0,9 en los ahorcados, que se ajustan viendo la imagen), el paso entre vueltas en 1,4 y una variación fija de una vuelta a otra, para que no se vea como un resorte. En `amarre.py` y `paralelos.py` la holgura entra en el radio con que la cuerda rodea cada palo; en `amarre_diagonal.py`, en el corte de cada plano (`_Corte`). Los cruces y la secuencia son los del bien hecho: la plantilla los escribe igual, y la comprobación de siempre los confirma.
- **Con el motor,** lo atado se asienta sin tensión de atado (hoy, 60 N en todo y 150 en los ahorcados), con su largo de reposo: la cuerda se acomoda con su peso y queda floja de verdad. El terminado no se talla.
- **Sin el motor** (la suite y `construir` sin `--motor`), queda la de la plantilla, sin relajar lo que ya va separado (`quietos`).

**2. Cómo se ve en la ficha.**
- **El paso:** el de completar los ahorcados (el 5 en el cuadrado y el redondo, el 6 en el diagonal y el 5 en el trípode), con el mismo encuadre y el mismo resaltado que el paso bien hecho que va al lado. Es el paso que dice «tira fuerte», tiene a la vista las vueltas y los ahorcados, y cabe en el encuadre de hoy.
- **Que se distinga en gris:** por la forma, no por el color. Los huecos entre la cuerda y los palos (de 0,6 a 0,9 d, unos 2 a 3 mm impresos) dejan ver el palo y la sombra de la cuerda despegada; en el bien hecho no hay ninguno. Se mide en la imagen en gris: la parte del palo que se ve entre las vueltas.
- **Los palos no giran en la imagen:** girado se entendería todavía mejor, pero la plantilla traza la cuerda sobre la cruz a escuadra, y girarla es otra geometría en los tres archivos. Si en el antes y el después no se entiende, es lo que sigue.

**3. El texto y la voz** (propuesta, en los cuatro):
- **Cuadrado y diagonal.** Título: «El amarre flojo». Texto: «Soltaste la cuerda entre una vuelta y otra: quedan huecos entre la cuerda y los palos, y el palo gira y se corre, aunque todo esté en su lugar. Mantenla tensa de principio a fin y tira fuerte en cada vuelta y en cada ahorcado.» Voz: «El error más común es dejar el amarre flojo. Si sueltas la cuerda entre una vuelta y otra, quedan huecos, y el palo gira y se corre. Mantenla tensa de principio a fin, y tira fuerte en cada vuelta y en cada ahorcado.»
- **Redondo.** Lo mismo, con «y un palo se corre y gira contra el otro».
- **Trípode.** Con cuidado, porque «las vueltas demasiado apretadas» también es un error suyo. Texto: «Dejaste flojos los ahorcados: las vueltas no agarran las patas, y al abrirlas resbalan. Da las vueltas firmes, sin exagerar, y tira fuerte al ahorcar cada hueco.» Voz: «El error más común es dejar flojo el amarre. Si no aprietas los ahorcados, las vueltas no agarran las patas, y al abrirlas resbalan. Da las vueltas firmes, sin exagerar, y tira fuerte al ahorcar cada hueco.» Aquí la variante afloja sobre todo los ahorcados, y las vueltas, menos (0,3 d).
- Lo que la ficha del redondo y del trípode dirían de más (gira, resbala) se comprueba con cuerda real antes de dibujar su falla, en T19. Con cuerda real está comprobado solo el cuadrado.

**4. Qué pasa con el error de hoy.** Pasa a `otros`, el primero, con su texto y su voz de hoy (la voz empieza «Otro error está en los ahorcados»; en el redondo y el trípode, «Otro error es ir directo al ballestrinque»). «La cuerda floja mientras atas», que hoy es «otro error» del cuadrado y del diagonal, se va: es el nuevo error con imagen.
- **En la ficha** pierde su imagen y queda en el recuadro de texto, como los demás.
- **En el video** no lleva escena de falla: con los ahorcados por fuera, el motor no da una falla que se vea, y `empujar-el-palo` con ellos ya no hace falta. Se muestra el error quieto con la ✗ y, después, el paso correcto con la ✓, con la voz encima. Para eso, dos cosas en el formato (v1.16, junto con la voz por ideas de «más presencia»): `variante` en un error de `otros`, para construir su pose (la plantilla ya sabe hacerla), y `uso: ninguno`, que dice que no lleva falla, y con él `guion` no reclama la `falla`. `uso: ninguno` sirve también para los dos errores de T19 que no fallan al usarlos.

**5. El video del cuadrado.** Con los cuatro planos de `montaje._horario_errores`:
1. **«error»:** desde la pose del paso 1, el amarre se ata flojo en cámara rápida (los pasos 2 a 7 de la variante, unos 36 s de motor en 4 a 5 s), con la primera frase, y se queda con la ✗.
2. **«mal»:** con «y el palo gira y se corre», una mano empuja la punta del palo de arriba: gira unos 18° y se corre.
3. **«correcto»:** con la tercera frase, los pasos 3 y 5 bien hechos, acelerados, hasta el terminado apretado, con la ✓. Aquí no hay vuelta atrás: un amarre flojo no se arregla, se rehace, y por eso se corta al bien hecho en vez de deshacerlo.
4. **«bien»:** el mismo empujón, y no se mueve.
- **Para atarlo flojo,** `animar.pose_error` y `poses_con_error` aprenden la plantilla: las poses de la variante, con la cuerda de la variante (es más larga que la del bien hecho, así que tiene su propia cantidad de nodos), y `animar_plantilla` como en el bien hecho.

**6. La falla, con física** (con `fisica/cuerpos.py`, que hace la eslinga; `tasks/t/t21e.md`, C).
- **El cuerpo** es el palo de arriba, con dos grados de libertad: gira alrededor del eje vertical del cruce y se corre a lo largo del de abajo. No se separa de él.
- **El uso,** `empujar`: una mano empuja su punta, a 10 d/s y con 20 N como mucho, en diagonal, para que se vea el giro y el corrimiento. En `USOS` reemplaza a `empujar-el-palo` y `correr-el-palo`, que ninguna especificación usa todavía.
- **La medida es la foto:** con el palo parado, el otro gira 17° a 19° solo con su peso. La holgura de la variante se ajusta para que, con el peso de su palo y sin empujar, el motor dé entre 15° y 20°; con el empujón, no más de 25°.
- **Lo que se comprueba:** flojo, el palo gira más de 12° y se corre más de 0,5 d; bien hecho, menos de 3° y 0,2 d, y vuelve al soltarlo. En el bien hecho tallado ya se midió: 243 N·d a 1° y 514 a 2°, así que 20 N en la punta (unos 400 N·d, a 20 d del cruce) lo giran 1,6°.
- **El riesgo** es el de siempre: que la física no dé el giro. Con la holgura en todo lo atado, lo flojo no se lo lleva nadie (en el error de los ahorcados, sí), así que es mejor candidato que el de antes. Si no da, el plan B: el palo sigue el giro de la foto.

**7. Las pruebas y las imágenes.** `referencia` antes y después, el mismo día, y `comparar`: los otros 32 nudos, iguales byte a byte; en los cuatro amarres cambia solo el error. Que el error de la ficha quepa con su texto nuevo. El antes y el después de las cuatro fichas en `revision/`, en color y en gris, para Gabriel, con la pregunta de si quiere repetir el filtro 1 (los pasos y el terminado no cambian; cambia la imagen del error).

**8. Lo que cuesta y las huellas.**
- El trabajo: L. El cuadrado primero (M), hasta que Gabriel apruebe su antes y después; después el diagonal y los paralelos (M), que copian la manera. La falla (M) va con los cuerpos.
- Las plantillas y `spec.py` están en el cierre de `construir` y del atado: cambiarlos vuelve a construir los 36 modelos (44 min con el motor, 10 procesos y sus imágenes; los pilotos, unos minutos) y a atar los tres pilotos. Por eso entra en la misma tanda que el error de la eslinga (`tasks/t/t21e.md`, E).
- El motor: unos 13 min para atar el cuadrado flojo, y de 5 a 10 para las dos fallas.
- La voz: cuatro locuciones nuevas y, en el error de hoy, cuatro más con otro comienzo.
- Publicar las cuatro fichas, con su permiso, al final.

## Los ahorcados, uno encima del otro (30 nov): programado

En la rama `claude/ahorcados`, sin integrar. Gabriel: «Sí, prográmalo», con los dos textos del paso 5.

- **El código:** solo `nudos/plantillas/amarre.py` (`RECTOS`, `APILA_ARRIBA`, `CORRE`, `CORRE_FIRME`, `SALE` y `ESCALON`). Hasta tres ahorcados van rectos; de cuatro en adelante, en escalera, como antes. El ballestrinque se mide con ellos en escalera, así que no se mueve. Da las mismas formas que la copia del diseño, byte a byte, en los pasos 2 a 7, el apretado y el flojo.
- **Con el motor:** el modelo, sin fallas. Los pasos 1 y 2 son los de hoy, byte a byte. Los trazados del error por fuera y de los otros tres amarres, también.
- **Las dos fallas del flojo, sin ajustar nada:** con el empujón, el bien hecho gira 0,8° y se corre 0,03 d (hoy, 2,5° y 0,02; el límite, 3° y 0,2). El flojo gira 24,2° y se corre 2,92 d (hoy, 22,4° y 3,01; tiene que pasar de 12° y 0,5). 157 cuadros cada una, sin brincos, picos ni temblores. Sus seis tramos (pasos 2 a 7) se atan sin fallas. La forma es la definitiva: se puede hacer el filtro 1.
- **Guardado** en `D:/nudos/ahorcados/flojo-*.pkl` (los tramos y las dos fallas), sin tocar `D:/nudos/cuadros`.
- **Las pruebas:** `test_amarre_cuadrado.py`, 78, con dos nuevas (uno encima del otro por los cuatro lados; los primeros pasos y el error no se mueven) y la de las alturas, con rectos y en escalera. La huella de `test_apretar.py` cambia a propósito. Con `main` adentro, 251 pruebas más pasan: `test_apretar`, `test_spec`, `test_estado`, `test_guion`, `test_plantilla_largo_fijo`, `test_fallas`, `test_prueba_tallado` y `test_largo_fijo`. Los 36 modelos sin motor quedaron en el caché (28 min con un proceso): la suite ya los encuentra.
- **El filtro 1** de los pasos 4 a 7 y el terminado, con la ficha de Blender (2e88d85): «Sí, pasa» (30 nov). Está en la especificación. La locución del paso 5: «La voz, sí» (30 nov); es la que está en el caché de la voz.
- **Sobre `main`** (f13d359 y 3d88333), con un merge, para no mover 2e88d85 ni usar force push: `main` puede avanzar directo. El cierre de `nudos.animar`, `nudos.construir` y `nudos.girado` cambia solo en `plantillas/amarre.py`, contra a5b960e; `codigo_atar` pasa de c5136b35a48689c9 a 5b988b600b8b2c9c.
- **Con el motor, contra a5b960e** (`D:/nudos/ahorcados/compara.log`): los siete pasos, el apretado y el error del diagonal, el redondo y el trípode, iguales byte a byte, y también el error por fuera. En el cuadrado, los pasos 1 y 2 son iguales, y los demás tienen la misma secuencia.
- **El sellado, comprobado en una copia** (`D:/nudos/ahorcados/sellar.py` y `sellar.log`; 7 min, un proceso): reconstruidos sin caché, el as de guía y la eslinga dan las seis huellas escritas; hasta el primer subpaso del motor no corre ninguna función de `amarre.py`; se cambian solo las seis huellas, los `.npz` quedan con el mismo SHA-256, y el video toma las seis piezas sin atar nada:

  | Archivo (en `NUDOS_CUADROS`) | De | A |
  |---|---|---|
  | `as-de-guia/atado.json` | 62c5cd9aa3fa01d1 | 3cfa83a9216ef9a5 |
  | `as-de-guia/errores.json` | 1f8b0b3872e7b903 | e154380ad10d24b9 |
  | `as-de-guia/practica/huella.txt` | 0d140a34c8d20115 | 2377c18f02294582 |
  | `eslinga-de-andamio/atado.json` | 33ce655061aea295 | 070ac5522216ebf3 |
  | `eslinga-de-andamio/errores.json` | 4243ba980d9292be | ab141508821460e1 |
  | `eslinga-de-andamio/practica/huella.txt` | 9ef3b3e3e81a6ebb | dd5905037cc51752 |

  Las huellas valen mientras el cierre del atado no cambie en nada más: el guion lo vuelve a comprobar todo antes de escribir, y deja una copia `-antes-de-sellar`.
- **Los cuadros de «En la práctica» del as de guía** (`D:/nudos/ahorcados/renombrar.py`): después de sellar, cada cuadro dibujado se enlaza con su nombre nuevo, en la previa, el reel y, si los hay, el 4K. No borra ni copia nada. Simulado en la copia: 1296 y 216 cuadros, y al video no le falta ninguno. Con la tarjeta libre lleva `--oir`, que elige las tomas de la voz como el video. Los tramos ya compuestos se componen otra vez (procesador), porque su nombre lleva el de sus cuadros. Los de la eslinga no se enlazan: en su cocina se ve la mesa con el amarre nuevo.
- **Las piezas nuevas del amarre,** en una copia (`D:/nudos/ahorcados/cuadros-nuevas/amarre-cuadrado/`, con `piezas.py` y `piezas.log`; un proceso, con la tarjeta ocupada por otro programa). Todo sin fallas:
  - el atado, 14 min 34 s (tramos 2 a 7: 145, 100, 86, 162, 120 y 130 s; el apretado, 130 s): 7 tramos y 2140 cuadros, huella 1c1c0aebe35226a2;
  - el error, 2 min 31 s: las poses del flojo se volvieron a construir y son las mismas, byte a byte, así que se guardó con los tramos y las dos fallas ya hechos. 1584 + 439 cuadros y 157 + 157 de las fallas, huella 9703f77941cbab4f;
  - la mesa, 13 s más (la pata es el mismo atado): 2134 cuadros de la pata y 5208 de la escena, huella 2065101e7421a319.
- **El trípode girado** (`girar amarre-tripode`): 3 min 45 s, los mismos 7,5° en 56 cuadros. Queda en el caché de los modelos.
- **Los 36 modelos con el motor, en el caché, sin fallas** (`modelos.py`; un proceso, en dos tandas): 42 min (`modelos-1.log`) y 1 h 37 min (`modelos.log`, 22 nudos, los más largos el prusik, 12 min 25 s, y el rizo, 7 min 45 s). En la primera, la eslinga de barril sola tardó 22 min 15 s.
- **`referencia` y `comparar`, listas, sin correr:** `bash D:/nudos/ahorcados/ref.sh`, con la tarjeta (28 min la última vez, 8 procesos). El «antes» es la referencia del 30 nov (`D:/nudos/referencia-30nov/despues`, 913ad66): desde entonces no cambió nada de su cierre. Deja `ref.log` y `comparar.log`.
- **Con `gestora/integra3` (61e5998), solo leyendo** (`int3.log` y `poner-int3.log`): es esta rama más las correcciones del amarre, y de código cambia solo `nudos/montaje.py`. Los cierres de `referencia`, `imprimir`, `exportar`, `ficha`, `prueba_blender`, `girado`, `construir` y `animar` son los de esta rama, así que los 36 modelos y la referencia valen igual. Con su código, las seis huellas selladas se toman sin atar y `poner.py` pasa en seco.
- **Los cuadros que dibujó la previa del as de guía** (30 nov, 23:49) llevan los nombres que espera `renombrar.py`, también con el código de integra3: 1296 de 1296 en la previa y 198 de 198 en el reel. Sin `--oir` el reel pide 216, porque la primera toma de «aplicación» dura 3,92 s; al oírla, el video eligió la segunda, de 3,6 s. Por eso va con `--oir`.
- **`poner.py` y `renombrar.py` fijan ahora un proceso:** sin `NUDOS_PROCESOS=1` en la consola, `poner.py` abría otros procesos que volvían a correr el guion y fallaba. No había escrito nada. `sellar.py` ya lo fijaba. Las copias de la carpeta de notas están al día.
- **Cuando entre a `main`,** en este orden, con nada que dibuje ni ate: `sellar.py <raíz de main> D:/nudos/cuadros` (solo comprueba), lo mismo con `--aplicar`, `poner.py <raíz de main> D:/nudos/cuadros --aplicar` (las piezas nuevas del amarre; lo que hay queda al lado, con `-antes-de-los-ahorcados`), y `renombrar.py <raíz de main> D:/nudos/cuadros --oir --aplicar`.
- **Falta:** `referencia` y `comparar`, con la tarjeta, y la suite; después, lo de «Cuando entre a `main`».

## Los ahorcados, uno encima del otro (30 nov): el diseño

Sin programar. Gabriel, al ver la previa: «En el vídeo sigue diciendo que el ahorcado va uno junto al otro y en el vídeo se muestra eso, me parece que habíamos quedado en que era una sobre otra, no?». Probado con el motor en una copia (`D:/nudos/ahorcados/codigo`, a5b960e; un proceso, sin Blender). Las imágenes, en `D:/nudos/previas/ahorcados/` (`index.html`, con sus fotos: local, no se publica ni entra a git).

**En corto.** Sí caben los tres, uno encima del otro por los cuatro lados, con las mismas 40 etiquetas en el mismo orden y sin fallas en los pasos 2 a 7, el apretado y el flojo, y el video los ata sin fallas. Del primero al último hay hoy 1,8 d hacia afuera detrás y 2,1 delante; quedan 0,45 y 0,73. Es lo que se ve en la foto 1: del lado del ballestrinque de inicio (delante) asoman dos, y del otro, solo el último. Cambia solo el amarre cuadrado, desde el final del paso 3. Los pasos 1 y 2, los otros 35 nudos y el error de los ahorcados por fuera no se mueven.

**1. Hasta dónde se apilan.** De un ahorcado al siguiente, con el motor, en diámetros (afuera / arriba):

| Paso 7 | Hoy, 1 a 2 | Hoy, 2 a 3 | Propuesta, 1 a 2 | Propuesta, 2 a 3 |
|---|---|---|---|---|
| Detrás, sobre el palo de abajo | 0,86 / 1,07 | 0,92 / 1,05 | 0,22 / 1,07 | 0,23 / 1,24 |
| Delante, sobre el firme | 1,22 / 0,08 | 0,84 / 1,00 | 0,46 / 0,98 | 0,27 / 1,12 |
| A la derecha, bajo el de arriba | 0,88 / 0,70 | 0,98 / 0,65 | 0,34 / 1,22 | 0,41 / 1,10 |
| A la izquierda, bajo el de arriba | 1,00 / 0,63 | 0,86 / 0,76 | 0,41 / 1,15 | 0,42 / 1,07 |
| **Apretado** | | | | |
| Detrás | 0,78 / 0,85 | 0,76 / 0,97 | 0,25 / 1,06 | 0,21 / 1,16 |
| Delante | 1,09 / −0,06 | 0,72 / 0,77 | 0,62 / 0,86 | 0,18 / 1,05 |
| A la derecha | 1,01 / 1,06 | 0,93 / 0,55 | 0,76 / 1,49 | 0,44 / 1,04 |
| A la izquierda | 0,91 / 0,62 | 0,88 / 0,58 | 0,38 / 1,09 | 0,45 / 0,96 |

En las cuatro esquinas, de 0,1 a 0,5 afuera y de 1,0 a 1,25 arriba (hoy, 0,6 y 0,95). En el apretado, a la derecha, el primero todavía viene subiendo de la última vuelta: por eso queda más lejos del segundo.

- **Por qué no quedaron encima el 28.** Tres causas, medidas. (a) `junto_a` compara cada ahorcado con los de antes por su altura nominal, 0,4 d más baja que la que llevan sobre el palo: aunque `CORRE` fuera 0, lo aparta 0,87. (b) Delante, el firme sube al primero 1,08 d, y el segundo no lo cuenta: va a su misma altura, al lado. (c) Bajo el palo de arriba van a 0,7 d de alto, así que tienen que correrse.
- **Lo que se cambia, todo en `nudos/plantillas/amarre.py`:** lo que ya pasó sobre el palo de abajo o bajo el de arriba no estorba al que va encima, que lo monta (`monta`, que ya existe); `APILA_ARRIBA` de 0,7 a 1,1; `CORRE` de 0,9 a 0,2 (0,3 delante); la última vuelta deja el palo de abajo a −50° y no a 0°; detrás y a los lados, las pasadas van en el mapa de la cintura; y el ballestrinque de inicio se queda donde está (c1 = 10,0022).
- **Hacia arriba, con el último arriba.** Sobre el palo de abajo, el primero va pegado al palo; bajo el de arriba, el último. Hacia abajo, el primero quedaría en el aire sobre el palo de abajo, a 2,2 d, y los demás escondidos debajo: lo contrario de sus fotos. Con el primero pegado a los dos palos y los demás hacia afuera, cada ahorcado cruzaría a los anteriores cuatro veces por vuelta, y no serían 40 cruces.
- **El hueco entre los palos no limita:** bajo el de arriba hay 5,5 d hasta la mesa, y sobre el de abajo, otros 5 hasta lo alto del de arriba.
- **El límite era la cuenta de los cruces.** Encimados, en el mapa del palo dos ahorcados casi coinciden y el motor los mueve 0,1 o 0,2 d: en la primera prueba salió un cruce de más en los pasos 5 y 6. En el mapa de la cintura van a 1,1 de altura uno de otro y no se tocan. Delante no se puede, porque ahí el cruce es con el firme: por eso 0,3.
- **El otro límite era la salida de la última vuelta** (la arruga del 24 nov): dejando el palo de abajo a −50°, por abajo y en diagonal, el radio de la salida pasa de 0,40 (y 0,59 hoy) a más de 1, y la arruga desaparece.
- **El motor los deja ahí.** En los cuatro cortes se mueven menos de 0,15 d. Cruces: 2, 2, 14, 38, 39 y 40 en los pasos 2 a 7, y 40 en el apretado. Radio mínimo: 0,95, 1,01, 0,93 y 0,96 en los pasos 4 a 7, y 0,96 en el apretado (el límite es 0,9; hoy, 0,94). Separación mínima: 1,04. El chicote del apretado se alarga 13,4 d (hoy, 18,4).
- **El video lo ata** (`animar`, en la copia): los tramos de los pasos 3 a 7 y el apretado, sin fallas, sin esperas y con el largo a menos de 0,4 %.
- **Con cuántos cabe:** con dos y con tres, con 2, 3 y 4 vueltas. Con cuatro, con 3 y 4 vueltas se traza, pero más apretado (0,85 antes del motor), y con 2 vueltas o con cinco ahorcados sale algún cruce de más. De cuatro en adelante se dejan como hoy: el libro lleva tres.
- **Lo que se pierde:** en el paso 4, solo, el primero pasa 2,2 d por debajo del palo de arriba (hoy, 1,4), para dejar lugar a los otros dos. No se ve desde arriba ni en la cámara de la ficha (`paso-4.png`).

**2. El flojo, el otro error, la pata y el diagonal.**
- **El flojo** sale de la misma cuerda y queda apilado solo, sin tocar `floja.py`: 38 y 40 cruces en los pasos 5 y 7, sin fallas, y 13 % más largo. Detrás, 0,22 y 0,55 afuera; delante, 0,60 y 0,33. Los huecos se ven contra los palos y las vueltas (1,8 d); entre un ahorcado y otro, desde arriba, ya no (`flojo.png`). Su falla hay que volver a medirla: el bien hecho tiene que girar menos de 3° y correrse menos de 0,2 d, y el flojo, más de 12° y 0,5 d. Es lo que no se probó.
- **El otro error (por fuera):** su trazado sale igual byte a byte, porque lleva sus propias alturas y el ballestrinque no se mueve.
- **La pata de «En la práctica»** usa las poses del video: sale sola al volver a atarla. Las copias de la mesa salen del apretado.
- **El diagonal: no los lleva igual.** Van en una banda plana, uno por fuera del otro: 1,0 a 1,1 afuera y 0,35 a 0,45 arriba, y sobre el palo de abajo el primero y el segundo, a la misma altura (`diagonal.png`). Su texto también dice «cada uno por fuera del anterior». De sus fuentes: el manual lo dibuja con las vueltas entrecruzadas, y en las fotos de Animated Knots no se distingue si van encima o al lado. No hay fotos de Gabriel. Las mismas fuentes dibujan el cuadrado uno al lado del otro, y Gabriel lo corrigió con su cuerda: hay que preguntarle. Si también van encima, es otra tarea: su trazado no puede bajar al primero, porque cruzaría la vuelta de braza fuera del mapa (T15e). Con esto sale igual byte a byte, como el redondo y el trípode.

**3. Los dibujos,** en `D:/nudos/previas/ahorcados/`: `index.html` con sus fotos al lado; `cortes.png` (los tres en corte, por los cuatro lados), `paso-4.png` a `paso-7.png` y `apretado.png` (hoy y la propuesta, desde arriba, de frente, de lado y como en la ficha; un color por ahorcado), `flojo.png` y `diagonal.png`. Son las formas del motor, dibujadas sin Blender.

**4. El texto del paso 5.**
- Ficha: «Da más ahorcados por el mismo camino, cada uno encima del anterior, hasta tener {ahorcados}. Tira fuerte en cada uno.»
- Voz: «Dos ahorcados más, por el mismo camino, cada uno encima del anterior. Con tres bien apretados, el cruce ya no se mueve.» Es una locución.
- Es verdad por los cuatro lados: cada uno pasa más alto que el anterior, también bajo el palo de arriba. Los demás textos no dicen cómo van. Es más corto que el de hoy, así que cabe donde está.

**5. Lo que cuesta y las huellas.**
- **Programarlo: S** (medio día). Unas 40 líneas en `amarre.py` y cuatro pruebas que cambian en `test_amarre_cuadrado.py` (las que piden `CORRE` y `APILA_ARRIBA`), más las huellas de `test_apretar.py`. Pruebas nuevas: cada uno encima del anterior por los cuatro lados (menos de 0,5 d afuera y al menos 0,95 arriba), y los pasos 1 y 2 y el error por fuera, iguales byte a byte.
- **Lo que se mueve:** `codigo_atar`, la de «En la práctica» y la de `girar` cambian para todos, porque la plantilla está en su cierre. De los puntos cambian solo los del amarre cuadrado.

| Qué | Cuánto | ¿Hace falta? |
|---|---|---|
| Amarre: el atado | 7 min | sí |
| Amarre: el flojo (poses y tramos) | 5 min | sí |
| Amarre: sus dos fallas | 21 y 12 min | sí |
| Amarre: la mesa | 7 min | sí |
| Amarre: la ficha, con Blender | 2 min | sí |
| Amarre: sus cuadros del video, desde el paso 3, el error y la mesa | tarjeta | sí |
| La voz del paso 5 | una locución | sí |
| La cocina de la eslinga (la mesa del fondo lleva el amarre) | tarjeta | sí |
| El trípode girado | 5 min | sí (o sellarlo) |
| Los 36 modelos, para `comparar` | 25 a 31 min | sí |
| `referencia` | 24 a 28 min de tarjeta | sí |
| As de guía: atado, errores y toldo | 5 + 8 min, y más de una hora | no, si se sellan |
| Eslinga: atado, errores y repisa | 5 + 16 + 7 min | no, si se sellan |

  Sin contar la tarjeta, cerca de una hora de motor para el amarre (un proceso) y media para los 36; el sellado ahorra unas dos horas.
- **Sellar el as de guía, la eslinga y el toldo: sí se puede, y la mitad ya está comprobada.** Con el código de a5b960e, en un proceso:
  - reconstruidos los dos sin caché, sus poses, su apretado y su error dan las huellas guardadas: 6 de 6 (`atado`, `errores` y `practica`). Los puntos son los mismos, byte a byte;
  - anotando cada función que corre (`sys.monitoring`, `D:/nudos/ahorcados/veneno3.py` y `veneno3.log`), en la construcción entera, las poses, el atado, el apretado, el error, el terminado con él y «En la práctica» de los dos, hasta el primer subpaso del motor de cada una, no corre ninguna de `amarre.py`: solo las seis clases que se definen al importarlo. De control, con el amarre cuadrado corren 66;
  - fuera de `nudos/plantillas/` nadie importa nada de `amarre.py`, y en `animar.py` todo lo de plantillas va detrás de `spec.plantilla is not None`. Los dos tienen `plantilla: None`. Del primer subpaso en adelante el motor trabaja con las poses; eso no se siguió corriendo (sería volver a atar).
  - **Cómo se sella:** (1) `git diff a5b960e` sobre el cierre de `nudos.animar`: solo `plantillas/amarre.py`; si hay otro archivo, no se sella. (2) Con el código nuevo, construir los dos sin caché y comprobar que, con el `codigo_atar` viejo, dan la huella guardada. (3) La misma anotación, con el código nuevo. (4) Guardar una copia de `atado.json`, `errores.json` y `practica/huella.txt` y cambiar solo la huella por la nueva. (5) Leer las seis piezas con `solo_guardado` y comparar los cuadros con la copia. Son unos 10 min de un proceso, sin atar nada. Los `.npz` no se tocan.
  - **Los cuadros dibujados:** los del atado y los del error van por sus puntos y se quedan. Los de «En la práctica» llevan la huella de la pieza en el nombre (`armado._base_practica`): los del as de guía se renombran con la clave nueva, y no se vuelve a dibujar nada de lo aprobado. Los de la eslinga se dejan caer: en su cocina se ve la mesa con el amarre nuevo.
- **Qué fichas cambian:** solo la del amarre cuadrado, en las imágenes de los pasos 3 a 7, el terminado y el error, y su visor. Los pasos 1 y 2 salen iguales byte a byte (comprobado con el motor el 2; el 1, en el trazado). El 3 cambia solo en el final de la última vuelta, por donde la cuerda sale a la mesa.
- **El filtro 1:** sí, los pasos 4 a 7 y el terminado, como el 24 y el 28 de noviembre: Gabriel los ata con cuerda real. Las etiquetas y la secuencia de los cruces no cambian en ningún paso. El as de guía y las otras fichas no lo piden. Publicar la ficha y el visor, con su permiso.
- **Orden, si Gabriel aprueba:** programar en la rama; construir el amarre; las pruebas; el antes y el ahora con Blender (la ficha) para el filtro 1; después atar, la falla (aquí puede haber que ajustar), la mesa, `referencia` y `comparar`; sellar; y la previa otra vez.

**Lo que no se probó:** las dos fallas del flojo, su atado y la mesa, ni con Blender ni la suite. La copia es de prueba: al programarlo se escribe limpio, y las cifras pueden moverse un poco.

## La aprobación

El 30 nov, con la integración en `main` (a5b960e): en los cuatro amarres cambia solo el error. Los siete pasos dan la misma huella que en dd420b9, y `comparar` da iguales los otros 32 nudos. Gabriel aprobó las cinco fichas viendo el antes y el ahora, sin volver a atar («Sí a las tres»), y después publicarlas («Sí, publica»). No es un filtro 1: lo flojo del diagonal, el redondo y el trípode se prueba con cuerda antes de T19. El antes y el ahora están en `D:/nudos/previas/referencia-30nov`.

## Lo medido

De las fotos del amarre cuadrado flojo, con paracord (las leyó la gestora, y la sesión de T21e lo comprobó: 17° y 19°; sus medidas, en «Lo medido» de `tasks/t/t21e.md`):
- sobre la mesa, de frente y por detrás: las vueltas y los ahorcados están en su lugar, con huecos entre la cuerda y los palos, y los ballestrinques quedan separados de la cruz;
- con un palo en la mano, parado, el otro queda girado unos 17 a 20° respecto de la perpendicular, solo con su peso.
