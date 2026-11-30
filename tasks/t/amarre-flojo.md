# El amarre flojo, el error más común de los cuatro amarres

## Objetivo

Que el error más común del amarre cuadrado, el diagonal, el redondo y el trípode sea hacer el amarre flojo, en la ficha y en el video. Gabriel (29 nov, al subir las fotos del amarre cuadrado con la cuerda floja): «Quiero que esa misma falla de hacer los amarres flojos sea el error más común de todos». Contestó que es en los cuatro amarres, «En la ficha y en el video», y que el palo «Gira y también se corre».

Reemplaza lo que decidió esa misma noche, unas horas antes: que la ficha no cambiaba y que su error seguía siendo `ahorcados-por-fuera`.

## Estado

Gabriel aprobó el diseño el 29 nov, de noche: «Sí, todo». El código está escrito (30 nov), en la rama remota `claude/t21e-codigo`, sin integrar:
- `nudos/plantillas/floja.py` afloja el amarre bien hecho en rondas, con las correcciones de la relajación; los cuatro construyen sin fallas y con todos sus cruces, con el largo entre 9 y 13 % mayor. El trípode lleva sus propias medidas.
- Las cuatro especificaciones tienen `variante: floja` como error con imagen, y el de antes en `otros`, con su `variante` y `uso: ninguno`.
- En el video, la cuerda de la variante se ata como la de cualquier plantilla (`poses_de_variante`). Su falla (`empujar`) está en `nudos/fallas.py`: con 20 N en la punta, el flojo gira 12° y se corre 1,4 d en lo que se corrió.

## Para la próxima sesión

- Lo que sigue pide una ventana: el antes y el después de las cuatro fichas (en color y en gris, un PDF por grupo, en `revision/`), y atar el cuadrado flojo con su falla (`prueba-falla amarre-cuadrado`, `tasks/t/t21e.md`).
- Si con los palos a escuadra no se entiende que está flojo, se gira el palo en la imagen (Gabriel, 29 nov).
- **El diagonal y el redondo no caben** (30 nov): a cada uno le sobra un renglón en la página 2 (15 px). `ficha` lo dice y no los saca. Con un texto más corto en uno de sus «otro error» caben; las propuestas, palabra por palabra, en el mensaje a la gestora. El texto lo aprueba Gabriel.
- **En el trípode casi no se distingue el flojo del bien hecho,** y en gris menos. Las dos maneras que pidió Gabriel (30 nov: «Sí, las dos») están en `D:/nudos/previas/t21e/tripode/tripode.pdf`, al tamaño de la ficha, en color y en gris, para que elija. Sin subir: el código está en la copia `t21e-tripode` y en `D:/nudos/ensayo-t21e` (`tripode2.py`, `tripode3.py`, `girar.py`, `hoja_tripode.py`).
  - **A, los ahorcados más abiertos, y B, además las vueltas separadas:** abrirlos parejo pierde cruces (de 48 a 47 o 45); arquearlos solo en el medio los conserva, pero se ven con joroba, dibujados. Tocan `floja.py`, que está en el cierre de `construir` y de `animar`: se pierden los 36 modelos, el atado y los errores de los tres pilotos.
  - **C, el palo girado:** el palo de adelante se abre 7,5° empujando su punta con 20 N (el motor, 6 a 8 min con la máquina ocupada), y los ahorcados se arquean solos. Conserva los 48 cruces y la secuencia declarada hasta los 7,5°; a los 8,3° la comprobación ya no la reconoce, porque el mapa supone los palos paralelos. Nada se atraviesa. Se puede hacer sin tocar el cierre: como imagen de la ficha, en `imprimir` (que no está en él), con la pose guardada. El visor y el `modelo.json` quedan con el flojo de hoy.

## Qué falta

1. El antes y el después de las cuatro fichas, para que Gabriel las apruebe; que quepan; y si quiere repetir el filtro 1. Los pasos y el terminado no cambian.
2. El cuadrado flojo atado con el motor, su falla y sus previas.
3. `referencia` y `comparar`: los otros 32 nudos no cambian (aquí entra también la eslinga, por lo suyo).
4. La voz de los cuatro otra vez, y el capítulo de errores del video (T22b).
5. Publicar el sitio, con el permiso de Gabriel.

## Qué espera a Gabriel

Ver el antes y el después de las cuatro fichas, en color y en gris, y decir si quiere repetir el filtro 1. Si con los palos a escuadra no se entiende que el amarre está flojo, se gira el palo en la imagen. Publicar, con su permiso.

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

## Lo medido

De las fotos del amarre cuadrado flojo, con paracord (las leyó la gestora, y la sesión de T21e lo comprobó: 17° y 19°; sus medidas, en «Lo medido» de `tasks/t/t21e.md`):
- sobre la mesa, de frente y por detrás: las vueltas y los ahorcados están en su lugar, con huecos entre la cuerda y los palos, y los ballestrinques quedan separados de la cruz;
- con un palo en la mano, parado, el otro queda girado unos 17 a 20° respecto de la perpendicular, solo con su peso.
