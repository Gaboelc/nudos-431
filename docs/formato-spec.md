# Formato de especificación de nudo (v2)

Cada nudo es un archivo `specs/<slug>.yaml`. Es la fuente de verdad: los modelos 3D, las imágenes y la ficha se generan desde aquí. Esta es la versión 2 del formato. Cómo puede cambiar desde aquí, está al final, en «Versiones».

Los ejemplos son los nudos publicados: `specs/as-de-guia.yaml`, el más completo, con una cuerda sobre la mesa; `specs/ballestrinque.yaml`, sobre un poste; `specs/vuelta-de-escota.yaml`, con dos cuerdas, y `specs/amarre-cuadrado.yaml`, con una plantilla.

## Unidades y ejes

- El diámetro de la cuerda vale 1. Todas las medidas están en diámetros. En un nudo de varias cuerdas, 1 es el diámetro de la cuerda de siempre y cada cuerda declara su grosor.
- x crece hacia la derecha, y hacia el fondo de la mesa (lejos de quien ata) y z hacia arriba desde la mesa.
- La cuerda se recorre desde el firme hasta el chicote. Los primeros puntos del firme quedan fijos. Con varias cuerdas, cada una se recorre desde su firme. Un nudo en medio de la cuerda se recorre desde uno de sus dos firmes hasta el otro (ver «En medio de la cuerda»).

## Campos

| Campo | Obligatorio | Qué es |
|---|---|---|
| `slug` | sí | Identificador permanente, con minúsculas, números y guiones. Es igual al nombre del archivo. Cuando su QR se imprime, ya no cambia. |
| `nombre` | sí | Nombre del nudo en la ficha. |
| `otros_nombres` | no | Lista de otros nombres, cuando una sección lo llama distinto. La ficha los pone bajo el nombre. |
| `familia` | sí | Familia del índice: De tope, De unión, Gazas, De sujeción, Autoblocantes, Corredizos, De ligadura, Amarres, Decorativos, De acortamiento… |
| `abok` | no | Número en *The Ashley Book of Knots*. |
| `usos` | para la ficha | Para qué sirve. |
| `materiales` | para la ficha | Qué cuerda y qué objetos hacen falta. |
| `verificacion` | para la ficha | Lista de criterios para revisar el nudo terminado. Cada uno se tiene que poder comprobar mirando o tirando del nudo. |
| `precauciones` | para la ficha | Lista de cuidados y peligros al usar el nudo: cuándo se afloja, se corre o se aprieta demasiado, y qué hacer. Lo que va en `seguridad` no se repite aquí. |
| `alternativas` | para la ficha | Lista de otros nudos que convienen en su lugar, cada uno con `nudo` (su nombre) y `cuando` (en qué caso conviene más que este). Si el otro nudo está en el libro, usa el mismo nombre de su ficha. |
| `seguridad` | no | Solo cuando aplica. Si el nudo tiene usos con personas, sigue la postura de seguridad del libro (D1 del plan). |
| `encuadre` | no | Zona de la mesa que se muestra, como `x: [mín, máx]` e `y: [mín, máx]`. Si falta, se calcula con todos los pasos. |
| `giro` | no | Cuánto se gira el nudo sobre la mesa en las imágenes de la ficha, en el visor y en el video: 0, 90, 180 o 270 grados, en contra del reloj visto desde arriba (ver «El giro, los números y la flecha»). Sin él, 0. |
| `anfitrion` | no | El objeto alrededor del que se ata el nudo, por ejemplo un poste o los dos palos de un amarre (ver abajo). |
| `dos_firmes` | no | Solo en un nudo que se ata en medio de la cuerda, como la mariposa alpina: `true` dice que la cuerda termina en otro firme y no en un chicote (ver «En medio de la cuerda»). Sin él, `false`. |
| `cuerdas` | no | Solo en los nudos de dos o más cuerdas: el nombre, el grosor y el color de cada una (ver abajo). Un nudo de una sola cuerda no lo lleva. |
| `segmentos` | sí, salvo con `plantilla` | Tramos de cuerda con nombre. Cada uno es una lista de puntos `[x, y]` sobre la mesa, o `{poste: [[x, ángulo], ...]}` sobre el poste. |
| `plantilla` | no | En un nudo que se genera a partir de unas pocas medidas, como un amarre, el tipo de plantilla y sus medidas (ver abajo). Entonces el nudo no lleva `segmentos`. |
| `pasos` | sí | Lista de pasos en orden. |
| `error` | no | El error más común (ver abajo). La ficha lo necesita, así que todo nudo publicado lo lleva. |
| `terminado` | no | Cómo se muestra el nudo terminado (ver abajo). |
| `filtros` | no | Registro del filtro 1, la prueba con cuerda real (ver abajo). |
| `estado` | no | Estado de producción: `borrador`, `modelado`, `cuerda-ok` o `publicado` (ver abajo). Sin él, `borrador`. |
| `video` | para el video | Lo que dice la voz en el video del nudo fuera de los pasos y los errores (ver «Video», abajo). |

Los campos desconocidos producen un error, así que un error de tipeo se detecta al cargar.

Los datos de `entradas/` (por ejemplo, los `info.txt` de Animated Knots) sirven para saber qué escribir en estos campos, pero el texto se escribe de nuevo: nunca se copia. La ficha y la página del visor muestran los mismos campos.

Los campos marcados «para la ficha» se pueden dejar para después mientras se modela el nudo, pero `python -m nudos ficha` no genera la ficha sin ellos ni sin `error`. Todo el texto va en tuteo, es propio y no usa términos de ninguna sección: la ficha no se genera si aparece alguno de `config/terminos_seccion.txt`.

## Segmentos y referencias

Un segmento es una lista de puntos de control por donde pasa la curva. Cada paso encadena segmentos, así que un tramo que no cambia entre pasos se define una sola vez.

| Referencia | Significa | Dónde se usa |
|---|---|---|
| `gaza` | El segmento completo | trazado |
| `gaza[1:]`, `gaza[:-2]` | Un tramo, con la notación de Python | trazado |
| `gaza[0]`, `gaza[-1]` | Un punto del segmento | resaltar |
| `fin` | El último punto del paso | resaltar |

Los índices se cuentan sobre el segmento tal como está definido. Dos puntos seguidos no pueden quedar a menos de 0,05 diámetros.

## Anfitrión

Algunos nudos se atan alrededor de un objeto rígido. Por ahora son el poste, la cruz de los amarres, los palos paralelos, el cabo del refuerzo de cabo, el destorcedor, la estaca, el tablón, la cornamusa y el barril; los demás (argolla, cuerda anfitriona) se agregan con el primer nudo que los necesite.

| Campo | Qué es |
|---|---|
| `tipo` | `poste`, `cruz`, `palos`, `cabo`, `destorcedor`, `estaca`, `tablon`, `cornamusa` o `barril`. |
| `radio` | Radio del poste, en diámetros de cuerda. Un palo de escoba con una cuerda de 8 mm da alrededor de 1,5. |
| `desde`, `hasta` | Dónde empieza y termina el poste a lo largo de x. |

La cruz son dos palos del mismo grosor, cruzados en ángulo recto sobre la mesa, para los amarres. Solo se usa con una `plantilla`.

| Campo | Qué es |
|---|---|
| `tipo` | `cruz`. |
| `radio` | Radio de los dos palos, en diámetros de cuerda. Un palo de 4 cm con una cuerda de 8 mm da 2,5. |
| `largo` | Largo de cada palo. Los dos están centrados en el cruce. |

Los palos se cruzan en x = y = 0. El de abajo va a lo largo de y, hacia el fondo de la mesa, y se apoya en la cuerda que pasa por debajo: su eje queda a la altura `radio + 1`, como el del poste. El de arriba va a lo largo de x y se apoya sobre el de abajo. Con el amarre diagonal, bajo el palo de abajo se cruzan las dos diagonales, así que se apoya en dos capas de cuerda y su eje queda a `radio + 2,1`: la décima de más es aire, para que la capa de abajo no quede apretada contra la mesa. La especificación no lo escribe: lo dice la plantilla.

Los palos paralelos son dos o tres palos del mismo grosor, acostados uno junto al otro, para el amarre redondo y el trípode. Solo se usan con una `plantilla`.

| Campo | Qué es |
|---|---|
| `tipo` | `palos`. |
| `cantidad` | Cuántos palos: 2 (el amarre redondo) o 3 (el trípode). Cada plantilla pide los suyos. |
| `radio` | Radio de los palos, en diámetros de cuerda. Un palo de 4 cm con una cuerda de 8 mm da 2,5. |
| `largo` | Largo de cada palo. Están centrados en x = 0. |

```yaml
anfitrion: {tipo: palos, cantidad: 2, radio: 2.5, largo: 30}
```

Van a lo largo de x, uno junto al otro a lo largo de y y simétricos alrededor de y = 0, con un hueco de 1,1 diámetros entre sus caras: por ahí bajan los ahorcados, que en la cuerda real apartan los palos lo mismo. El de delante es el de y negativa, hacia quien ata. Sus ejes quedan a la altura `radio + 2,1`: por debajo del hueco pasan dos capas de cuerda, la vuelta y el ahorcado que la rodea, con algo de holgura. Así ninguna cuerda baja de la mesa, pero los palos quedan un poco sobre ella en todos los pasos.

El poste es horizontal y va a lo largo de x, con el eje en y = 0. Se apoya sobre la cuerda que pasa por debajo, así que su eje queda a la altura `radio + 1`.

Un segmento sobre el poste se escribe `{poste: [[x, ángulo], ...]}`. `x` es la posición a lo largo del eje y `ángulo`, en grados, el giro alrededor del eje: 0 arriba, 90 hacia quien ata, 180 abajo y 270 atrás. El ángulo no vuelve a 0: una vuelta por encima del poste que empieza al frente va, por ejemplo, de 90 a -270, y la siguiente sigue bajando. Así el sentido de cada vuelta queda escrito en los números. No hay capas: qué tramo queda encima en cada cruce lo dice la secuencia, igual que sobre la mesa.

Un paso puede pasar de la mesa al poste y volver. Conviene que la cuerda no suba por el frente del poste para bajar enseguida a la mesa: esa esquina no existe en la cuerda real y la relajación no la resuelve.

El tablón es una tabla acostada, para la eslinga de andamio: el poste con otro perfil, rectangular y con los cantos redondeados.

| Campo | Qué es |
|---|---|
| `tipo` | `tablon`. |
| `ancho` | Su ancho, a lo largo de y, en diámetros de cuerda. Es de 2 o más. |
| `grueso` | Su grueso, de la cara de abajo a la de arriba. Es de 2 o más. Una tabla de 10 × 2,4 cm con una cuerda de 8 mm da 12 y 3. |
| `largo` | Lo que se ve del tablón desde la punta. Es mayor que `grueso`. |

```yaml
anfitrion: {tipo: tablon, ancho: 12, grueso: 3, largo: 30}
```

Va a lo largo de x, centrado en y = 0. La punta está en x = 0, a la derecha, y el tablón sigue hacia x negativo hasta `-largo`, como el cabo. Se apoya sobre la cuerda que pasa por debajo, así que su cara de abajo queda a la altura 1, como el poste. Sus cantos, también los de la punta, están apenas redondeados, con radio 0,45 (en el código, no en la especificación): en un canto vivo la cuerda se doblaría con radio 0,5, y el mínimo es 0,9; con 0,45 se dobla con 0,95.

Un segmento sobre el tablón se escribe `{tablon: [[x, ángulo], ...]}`, igual que sobre el poste: 0 arriba, 90 hacia quien ata, 180 abajo y 270 atrás, sin volver a 0. El ángulo se reparte parejo a lo largo del contorno que sigue el eje de una cuerda que toca el tablón, así que 0, 90, 180 y 270 caen en el medio de cada cara, y un ángulo cuenta más en las caras anchas que en las angostas. Un segmento `{poste: …}` sobre el tablón es un error, y uno `{tablon: …}` sobre el poste también. Todo lo demás es como en el poste. En las imágenes y en el visor es de madera, con las testas más oscuras, para que se lea como una tabla y no como un palo; en la hoja de revisión, color madera.

La cornamusa es la de la vuelta de cornamusa, fija a la mesa, a lo largo de x y centrada en x = y = 0.

| Campo | Qué es |
|---|---|
| `tipo` | `cornamusa`. |
| `radio` | Radio de la barra de los cuernos, en diámetros de cuerda. |
| `largo` | Largo de punta a punta, de al menos 10. |

```yaml
anfitrion: {tipo: cornamusa, radio: 1, largo: 16}
```

Los cuernos son una barra con las puntas redondas, con el eje a la altura `radio + 1`: como el poste, se apoya en la cuerda que pasa bajo un cuerno. En el medio, un pie de 5 diámetros de largo, del ancho de la barra y con las puntas redondas vistas desde arriba, la une a la mesa; por ahí no pasa la cuerda, y un punto dentro del pie, sobre la mesa o rodeando la barra por debajo, es un error al cargar. Lo que va pegado a la barra se escribe `{cornamusa: [[x, ángulo], ...]}`, como sobre el poste; lo demás, `[x, y]` sobre la mesa. Los cruces se buscan todos desde arriba: donde un tramo pasa sobre un cuerno y otro por debajo, el de arriba va encima, y ese cruce no se eleva al construir, porque la barra ya separa las dos pasadas. Dos pasadas a menos de 3 diámetros a lo largo de la cuerda no cuentan como cruce. Al subir de la mesa a la barra o bajar de ella, conviene que la cuerda llegue con espacio (unos 2,5 diámetros) y salga por debajo del cuerno, no por su frente. El nudo terminado se aprieta y se mira como sobre el poste. En las imágenes y en el visor es de metal gris; en la hoja de revisión, gris.

El barril es el de la eslinga de barril, con forma de cubeta: parado, con el eje vertical en x = y = 0.

| Campo | Qué es |
|---|---|
| `tipo` | `barril`. |
| `radio` | El de la banda de arriba, de 3 a 12 diámetros de cuerda. |
| `alto` | De la base a la tapa, de al menos 4. |

```yaml
anfitrion: {tipo: barril, radio: 6, alto: 10}
```

Con una cuerda de 8 mm, 6 y 10 son una cubeta de 10 cm de ancho: con una de verdad, la cuerda se vería como un hilo en la ficha. Su forma va fija en el código, en proporción a `radio` y `alto`: se angosta hacia la base (el radio de la base es el 86 % del de arriba) y arriba tiene una banda, el 22 % del alto, que sobresale un poco, con dos ranuras, y la tapa. Se apoya sobre la cuerda que pasa por debajo, así que su base queda a la altura 1, como el poste, y los bordes van redondeados con radio 0,6: la cuerda que los rodea se dobla con radio 1,1. La cuerda le pasa por tres caras:
- Por debajo, sobre la mesa, `[x, y]`, como siempre.
- Por el costado, `{barril: [[ángulo, altura], ...]}`. El ángulo va alrededor del eje: 0 hacia quien ata, 90 a la derecha, 180 al fondo y 270 a la izquierda, sin volver a 0, como en el poste. La altura es la del eje de la cuerda sobre la mesa, entre los dos bordes redondeados: con `alto: 10`, de 1,6 a 10,4. La distancia al eje la pone la forma de la cubeta, a esa altura. Ojo con el orden: los grados van primero.
- Por la tapa, `{tapa: [[x, y], ...]}`, dentro de su parte plana (con `radio: 6`, hasta 5,4 del centro).

Lo que va por el costado se densifica sobre él, como sobre el poste. Entre el costado y la tapa, la cuerda sigue la forma de la cubeta en el ángulo del punto del costado más cercano: sube (o baja) por el costado, rodea el borde y sigue por la tapa; por eso conviene que ese punto esté en el ángulo por donde se quiere cruzar el borde. Entre el costado y un punto de la mesa debajo del barril, rodea igual el borde de la base. Desde la mesa, fuera del barril, sube sola. De la tapa a la mesa no se pasa sin un segmento por el costado: es un error al cargar. Cerca del barril no hay gravedad, así que lo que rodea el costado se queda a la altura dibujada. El nudo terminado se aprieta y se mira como sobre el poste. En las imágenes y en el visor es una cubeta de plástico amarilla con la tapa crema: roja, en gris, se oscurecía tanto como la cuerda azul. En la hoja de revisión es amarilla, y la hoja lleva además su costado desenrollado, con cada cruce.

El destorcedor es el ojo de un destorcedor de pesca, como en el nudo aguja: un cilindro corto, parado sobre la mesa, con el eje vertical en x = y = 0. La cuerda le da la vuelta a ras de la mesa y nunca pasa por encima de él.

| Campo | Qué es |
|---|---|
| `tipo` | `destorcedor`. |
| `radio` | Radio del cilindro, en diámetros de cuerda. |
| `alto` | Alto del cilindro desde la mesa. Es mayor que 1, para que la cuerda que lo rodea no quede por encima. Solo cambia el dibujo. |

```yaml
anfitrion: {tipo: destorcedor, radio: 1.5, alto: 2}
```

Con el destorcedor, todo el nudo va sobre la mesa: los segmentos son `[x, y]`, como sin anfitrión, y un segmento `{poste: …}` es un error. El paso se construye como un nudo libre, pero al relajar la cuerda no puede entrar en el destorcedor: lo que entra se empuja hacia afuera, en el plano de la mesa. Traza la cuerda que lo rodea con su eje a `radio + 0,5` del centro, o un poco más, con puntos cada medio diámetro: así la curva suave no lo corta por dentro y la cuerda no se estira al salir. En las imágenes y en el visor es de metal, gris; en la hoja de revisión, gris.

La estaca es la del tensor ajustable, clavada en el suelo: el mismo cilindro parado que el destorcedor, en x = y = 0, de madera y más alto. La cuerda le da la vuelta a ras del suelo, que es la mesa, y todo lo que dice el párrafo anterior vale igual para ella.

| Campo | Qué es |
|---|---|
| `tipo` | `estaca`. |
| `radio` | Radio de la estaca, en diámetros de cuerda. |
| `alto` | Lo que sale la estaca del suelo. Es mayor que 1, como en el destorcedor, y solo cambia el dibujo. Una estaca muy alta tapa, en la vista de los pasos, la parte de la cuerda que pasa detrás de ella, y echa una sombra larga: con 5 se ve como estaca y no tapa casi nada. |

```yaml
anfitrion: {tipo: estaca, radio: 1.5, alto: 5}
```

En las imágenes y en el visor es de madera, como los palos; en la hoja de revisión, color madera. Al encuadrar, su alto no agranda la zona que se muestra: se encuadra su tapa, para que se vea entera sin achicar el nudo.

El cabo es la punta de una cuerda gruesa, para el refuerzo de cabo: la cuerda del nudo es el cordel con que se refuerza, y todas las medidas van en diámetros del cordel. Solo se usa con una `plantilla`.

| Campo | Qué es |
|---|---|
| `tipo` | `cabo`. |
| `radio` | Radio del cabo, en diámetros del cordel, de 1,5 a 8. Un cabo de 12 mm con un cordel de 2 mm da 3. |
| `largo` | Lo que se ve del cabo, desde la punta. La plantilla pide que el refuerzo quepa. |

```yaml
anfitrion: {tipo: cabo, radio: 3, largo: 30}
```

Es un sólido, un cilindro horizontal a lo largo de x con el eje en y = 0, como el poste, pero se dibuja como una cuerda gruesa, crema y con la trenza de las cuerdas. La punta, cortada, está en x = 0, a la derecha, y el cabo sigue hacia x negativo hasta `-largo`. Se apoya en la mesa sobre las vueltas del cordel, así que su eje queda a la altura `radio + 1`, como el del poste. Más allá de la punta el cordel puede pasar libre, por delante del corte. Alrededor del eje, un ángulo se mide como sobre el poste: 0 arriba, 90 hacia quien ata. En la hoja de revisión es color crema y va además desenrollado, como el tubo.

## En medio de la cuerda

Algunos nudos se atan en medio de la cuerda, sin usar sus extremos, como la mariposa alpina. Tienen dos firmes y ningún chicote. Se declaran con `dos_firmes: true`, y la cuerda se recorre desde uno de los dos firmes, normalmente el que queda quieto, hasta el otro, que es con el que se trabaja.

- En las imágenes y en el visor, los dos extremos llevan «Firme» y ninguno lleva «Chicote». El primero va donde la cuerda entra al encuadre y el otro donde sale o, si no sale, junto a su final. Las imágenes del error común también llevan los dos.
- Solo cambian los nombres. La cuerda, los cruces, el remate del final y el nudo apretado son los de siempre: después de su último cruce, el otro firme es la cola, que el nudo arrastra al apretarse (ver «El nudo apretado»).
- En el texto, el otro firme no se llama «chicote». Puede ser «el otro firme» o «el firme de la izquierda».
- `dos_firmes` en la especificación es de un nudo de una sola cuerda y sin plantilla. Con varias cuerdas va en la cuerda que termina en otro firme, dentro de `cuerdas` (ver «Varias cuerdas»), y en un nudo de plantilla es la plantilla la que dice qué nombres lleva cada paso.

## Varias cuerdas

Algunos nudos unen dos cuerdas, a veces de distinto grosor. Se declaran en `cuerdas`, en orden:

```yaml
cuerdas:
  - {nombre: gruesa, grosor: 1.5, color: azul}
  - {nombre: delgada, grosor: 1, color: crema}
```

| Campo | Qué es |
|---|---|
| `nombre` | Nombre de la cuerda, con minúsculas, números y guiones. Es la clave de esa cuerda en el trazado y la secuencia de cada paso. |
| `grosor` | Diámetro de la cuerda, relativo al de la cuerda de siempre, que mide 1. |
| `color` | `azul` o `crema`. Cada cuerda lleva uno distinto. El ámbar queda para el tramo que se mueve en cada paso; en gris, el crema queda claro, el ámbar medio y el azul oscuro. |
| `dos_firmes` | Opcional. `true` en una cuerda que termina en otro firme y no en un chicote, como el cordino del prusik, cuyos dos tramos van al pescador doble que lo cierra. Ningún extremo de esa cuerda lleva «Chicote»: su nombre va junto a su firme, como en las demás, y el otro extremo no lleva nombre. Sin él, `false`. |

En cada paso, `trazado` y `secuencia` pasan a ser mapas con todas las cuerdas:

```yaml
trazado:
  gruesa: [gruesa-firme]
  delgada: [delgada-firme, delgada-cruza]
secuencia:
  gruesa: "1U"
  delgada: "1O"
```

Aquí la delgada cruza una vez por encima de la gruesa. El ejemplo no es de ningún nudo del libro.

- Cada paso lleva todas las cuerdas. Una cuerda que no pasa por cruces se escribe `""`.
- Los segmentos son de todo el nudo, pero cada uno pertenece a una sola cuerda: si un paso lo pone en otra cuerda, es un error.
- Un tramo resaltado va en una sola cuerda, y ahí `fin` es el último punto de la cuerda donde empieza.
- Por ahora un nudo de varias cuerdas no lleva anfitrión.
- Donde una cuerda gruesa pasa por encima de una más delgada, dibuja el cruce en diagonal, a unos 60° o menos. En ángulo recto, la gruesa se apoya sobre la delgada con un radio igual a la suma de los dos radios, que es menos de 0,9 de su diámetro, y la prueba de curvatura falla. En diagonal se apoya más abierta. Como el nudo terminado se voltea para verlo por detrás, y entonces cada cruce queda al revés, esto vale para todos los cruces entre una gruesa y una delgada.
- En las imágenes, cada cuerda lleva su nombre junto a su firme («gruesa» se escribe «Gruesa») y «Chicote» va en la que se mueve en ese paso. En una imagen sin resaltado, como el nudo terminado, va en la última que se movió.

## Plantillas

Algunos nudos no se dibujan punto por punto: se generan a partir de unas pocas medidas, como los amarres. Un nudo así lleva `plantilla` y no lleva `segmentos`; sus pasos no llevan `trazado`, `secuencia` ni `resaltar`, sino `hasta`, que dice hasta dónde llega cada uno. La plantilla calcula la cuerda entera y cada paso es su comienzo hasta ese punto, así que cambiar una medida, por ejemplo de 3 a 4 vueltas, regenera todos los pasos.

Hay siete: el amarre cuadrado y el amarre diagonal, sobre una `cruz`; el amarre redondo y el trípode, sobre los `palos` paralelos; el refuerzo de cabo, sobre un `cabo`; el adujado, sin anfitrión, libre sobre la mesa, y el puño de mono, sin anfitrión. Una plantilla sin anfitrión no lleva `anfitrion`: si lo lleva, es un error al cargar. En el refuerzo de cabo, el seno y el tirar cambian el principio de la cuerda, que es el extremo corto, así que ahí cada paso no es el comienzo de una sola cuerda: la plantilla da la cuerda de cada paso entera, y dice qué tramo se resalta. En el adujado, igual, porque juntar la aduja cambia el principio de la cuerda, y en el puño de mono también, porque meter el nudo y apretar cambian el puño entero.

### Amarre cuadrado

```yaml
anfitrion: {tipo: cruz, radio: 2.5, largo: 40}
plantilla:
  tipo: amarre-cuadrado
  vueltas: 3
  ahorcados: 3
  inicio: {poste: abajo, lado: delante}
  cierre: {poste: arriba, lado: derecha}
pasos:
  - {titulo: Haz un ballestrinque en el palo de abajo, texto: …, hasta: inicio}
  - {titulo: Da la primera vuelta, texto: …, hasta: vuelta-1}
  - {titulo: Da las demás vueltas, texto: …, hasta: vueltas}
```

| Campo | Qué es |
|---|---|
| `tipo` | `amarre-cuadrado`. |
| `vueltas` | Vueltas alrededor de los dos palos, de 2 a 6. |
| `ahorcados` | Ahorcados entre los palos, alrededor de las vueltas, de 2 a 6. |
| `inicio` | Dónde va el ballestrinque de inicio: `poste` (`abajo` o `arriba`) y `lado`. Sobre el palo de abajo, el lado es `delante` (hacia quien ata) o `detras`; sobre el de arriba, `izquierda` o `derecha`. |
| `cierre` | Dónde va el ballestrinque de cierre, igual que `inicio`. |

Por ahora el inicio va en el palo de abajo y el cierre en el de arriba, que es el método del manual de la Tropa.

`hasta` puede ser, en este orden: `inicio-1` (el ballestrinque de inicio hasta antes de su diagonal, desde el chicote), `inicio`, `vuelta-1` … `vuelta-<n>`, `ahorcado-1` … `ahorcado-<n>`, `cierre-1` (el ballestrinque de cierre hasta que su diagonal cruza el firme) y `cierre`. `vueltas` es lo mismo que la última vuelta y `ahorcados` que el último ahorcado: así un paso que dice `hasta: vueltas` sigue valiendo si cambia el número de vueltas. Cada paso llega más lejos que el anterior y el último llega a `cierre`. Un `hasta` que no existe con esas medidas, como `vuelta-4` con 3 vueltas, es un error al cargar.

En todo el texto del nudo, `{vueltas}` y `{ahorcados}` se reemplazan por el número en letras («tres»). Otra palabra entre llaves es un error. En los nudos sin plantilla las llaves se dejan como están.

En las imágenes se ven los dos extremos de la cuerda, y los dos llevan remate. El paso del ballestrinque de inicio (`inicio-1` o `inicio`) lleva «Firme» en la parte larga y «Chicote» en el extremo corto, como el ballestrinque. Desde la primera vuelta se mueve la parte larga, y los pasos solo llevan «Chicote», en su punta.

### Amarre diagonal

```yaml
anfitrion: {tipo: cruz, radio: 3.0, largo: 44}
plantilla:
  tipo: amarre-diagonal
  vueltas: 3                              # en cada diagonal
  ahorcados: 3                            # entre los palos
  cierre: {poste: arriba, lado: derecha}  # ballestrinque de cierre
pasos:
  - {titulo: Haz una vuelta de braza alrededor de los dos palos, texto: …, hasta: inicio}
  - {titulo: Da la primera vuelta en diagonal, texto: …, hasta: vuelta-1}
  - {titulo: Completa las {vueltas} vueltas, texto: …, hasta: vueltas}
  - {titulo: Cambia a la otra diagonal, texto: …, hasta: segunda-1}
```

| Campo | Qué es |
|---|---|
| `tipo` | `amarre-diagonal`. |
| `vueltas` | Vueltas en cada diagonal, de 2 a 4. Las dos diagonales llevan las mismas. |
| `ahorcados` | Ahorcados entre los palos, alrededor de las vueltas, de 2 a 6. |
| `cierre` | Dónde va el ballestrinque de cierre, como en el amarre cuadrado. Por ahora va en el palo de arriba (`poste: arriba`), a la `derecha` o a la `izquierda`. |

No lleva `inicio`: empieza siempre con una vuelta de braza alrededor de los dos palos, que al tirar del firme los junta. Su chicote rodea el firme y se enrolla tres veces en su propio tramo, en la cara de delante del palo de arriba, como en la ficha de la vuelta de braza.

Cada vuelta va en diagonal, a 45° de los dos palos. Las de la primera diagonal van una junto a otra, junto a la vuelta de braza. Las de la segunda las cruzan por fuera, por encima del palo de arriba y por debajo del de abajo. Después vienen los ahorcados y el ballestrinque de cierre, como en el amarre cuadrado. Con el cierre a la derecha, la primera diagonal va de delante a la izquierda hacia atrás a la derecha; a la izquierda, todo el amarre es su reflejo, como en las fotos de la fuente.

Cada vuelta tiene que bajar entre los dos palos y no por encima de uno de ellos, así que las de una diagonal tienen que caber en el grosor de los palos. Con palos de radio 3 caben 3 vueltas en cada diagonal y con radio 4 caben 4. Si no caben, construir el nudo falla y lo dice.

`hasta` puede ser, en este orden: `inicio` (la vuelta de braza entera), `vuelta-1` … `vuelta-<n>` (la primera diagonal), `segunda-1` … `segunda-<n>` (la segunda), `ahorcado-1` … `ahorcado-<n>`, `cierre-1` y `cierre`. `vueltas`, `segundas` y `ahorcados` son lo mismo que el último de cada uno. No hay `inicio-1`: la cuerda se calcula desde el chicote, y la vuelta de braza sin las vueltas del chicote no es un comienzo de ella.

En todo el texto del nudo, `{vueltas}` y `{ahorcados}` se reemplazan por el número en letras, como en el amarre cuadrado.

En el paso de la vuelta de braza, la parte larga lleva «Firme» y el extremo corto «Chicote», como en la vuelta de braza. Desde la primera vuelta, los pasos solo llevan «Chicote», en la punta de la parte larga.

### Amarre redondo

```yaml
anfitrion: {tipo: palos, cantidad: 2, radio: 2.5, largo: 30}
plantilla:
  tipo: amarre-redondo
  vueltas: 6
  ahorcados: 2
pasos:
  - {titulo: Haz un ballestrinque en un palo, texto: …, hasta: inicio}
  - {titulo: Da la primera vuelta, texto: …, hasta: vuelta-1}
  - {titulo: Completa las {vueltas} vueltas, texto: …, hasta: vueltas}
  - {titulo: Da el primer ahorcado, texto: …, hasta: ahorcado-1}
  - {titulo: Completa los {ahorcados} ahorcados, texto: …, hasta: ahorcados}
  - {titulo: Empieza el ballestrinque de cierre, texto: …, hasta: cierre-1}
  - {titulo: Termina el ballestrinque, texto: …, hasta: cierre}
```

| Campo | Qué es |
|---|---|
| `tipo` | `amarre-redondo`. Va sobre dos `palos`. |
| `vueltas` | Vueltas alrededor de los dos palos, de 2 a 6. |
| `ahorcados` | Ahorcados en el hueco entre los palos, alrededor de las vueltas, 2 o 3. Van uno junto a otro por encima y por debajo de las vueltas; con más, se saldrían del hueco. |

El método: un ballestrinque en el palo de delante, a la izquierda; las vueltas alrededor de los dos palos, de izquierda a derecha y una junto a otra (por encima, por detrás del de atrás, por debajo y por delante del de delante); los ahorcados, que bajan por el hueco a la derecha de las vueltas, pasan por debajo, suben a la izquierda y pasan por encima, cada uno junto al anterior, y un ballestrinque de cierre en el palo de delante, a la derecha de los ahorcados. No lleva `inicio` ni `cierre`: el método los pone siempre ahí.

`hasta` puede ser, en este orden, lo mismo que en el amarre cuadrado: `inicio-1`, `inicio`, `vuelta-1` … `vuelta-<n>`, `ahorcado-1` … `ahorcado-<n>`, `cierre-1` y `cierre`, con `vueltas` y `ahorcados` como la última vuelta y el último ahorcado. En el texto, `{vueltas}` y `{ahorcados}` salen en letras, y los nombres en las imágenes son los del amarre cuadrado: «Firme» y «Chicote» en el paso del ballestrinque de inicio, y desde la primera vuelta solo «Chicote», en la punta de la parte larga.

Cada ahorcado pasa por encima de cada vuelta, por debajo y por encima de ellas, salvo por encima de la primera: ahí la vuelta es el firme que sale del ballestrinque, a la izquierda de los ahorcados. Con `n` vueltas y `m` ahorcados son `m × (2n − 1) + 4` cruces, 26 con 6 y 2.

### Amarre trípode

Es el amarre redondo con tres palos: `tipo: amarre-tripode`, sobre tres `palos`, con las mismas medidas. `ahorcados` es cuántos van en cada hueco. Las vueltas van alrededor de los tres palos. Primero se ahorca el hueco de atrás, entre el palo del medio y el de atrás, y después el de delante; la cuerda pasa de uno al otro por encima del palo del medio, a la derecha de los ahorcados, y el cierre va en el palo de delante, como en el redondo.

Los ahorcados se numeran a lo largo de la cuerda, de `ahorcado-1` hasta el doble de `ahorcados`: primero los del hueco de atrás. `hueco-1` es lo mismo que el último del hueco de atrás, y `ahorcados`, que el último de todos:

```yaml
pasos:
  - {titulo: Haz un ballestrinque en un palo de afuera, texto: …, hasta: inicio}
  - {titulo: Da la primera vuelta, texto: …, hasta: vuelta-1}
  - {titulo: Completa las {vueltas} vueltas, texto: …, hasta: vueltas}
  - {titulo: Ahorca el hueco de atrás, texto: …, hasta: hueco-1}
  - {titulo: Ahorca el hueco de delante, texto: …, hasta: ahorcados}
  - {titulo: Empieza el ballestrinque de cierre, texto: …, hasta: cierre-1}
  - {titulo: Termina el ballestrinque, texto: …, hasta: cierre}
```

En el hueco de delante, cada ahorcado pasa además por encima de la cuerda que va de la última vuelta al hueco de atrás. Con `n` vueltas y `m` ahorcados por hueco son `m × (4n − 1) + 4` cruces, 50 con 6 y 2. La ficha muestra el trípode cerrado, sobre la mesa, como se ata; cómo se abren las patas va en el texto.

### Refuerzo de cabo

```yaml
anfitrion: {tipo: cabo, radio: 3, largo: 30}
plantilla:
  tipo: refuerzo-de-cabo
  vueltas: 4
pasos:
  - {titulo: Da la primera vuelta, texto: …, hasta: vuelta-1}
  - {titulo: Completa las {vueltas} vueltas, texto: …, hasta: vueltas}
  - {titulo: Haz un seno con el extremo corto, texto: …, hasta: seno}
  - {titulo: Da {vueltas} vueltas sobre el seno, texto: …, hasta: seno-vueltas}
  - {titulo: Pasa el chicote por el seno, texto: …, hasta: por-el-seno}
  - {titulo: Tira del extremo corto, texto: …, hasta: tirar}
  - {titulo: Corta las puntas, texto: …, hasta: cortar}
```

| Campo | Qué es |
|---|---|
| `tipo` | `refuerzo-de-cabo`. |
| `vueltas` | Vueltas de cada mitad: las que se dan sobre el extremo corto y otras tantas sobre el seno. De 4 a 8. Hoy construyen sin fallas 4, la del libro, y 8; con 5, 6 y 7 se dobla la cuerda en el paso de cortar, y `construir` lo dice. |

El método es el de la fuente: el cordel va a lo largo del cabo con el extremo corto hacia la punta; con el largo se dan vueltas hacia la punta, sobre el extremo corto; ese extremo se dobla en un seno sobre las vueltas, con la curva hacia la punta; se dan otras tantas vueltas sobre las dos ramas del seno; el chicote pasa por el seno, y al tirar del extremo corto el seno lo arrastra bajo las vueltas. Al final se cortan las puntas.

`hasta` puede ser, en este orden: `colocar` (el cordel a lo largo del cabo, sin vueltas), `vuelta-1` … `vuelta-<n>`, `seno`, `seno-vuelta-1` … `seno-vuelta-<n>`, `por-el-seno`, `tirar` y `cortar`. `vueltas` es lo mismo que `vuelta-<n>` y `seno-vueltas` que `seno-vuelta-<n>`. Cada paso llega más lejos que el anterior y el último llega a `cortar`. En el texto, `{vueltas}` sale en letras.

Lo que hace la plantilla (`nudos/plantillas/refuerzo.py`; ver «El cabo y el refuerzo de cabo» en `tasks/historial.md`):

- **Las vueltas** van a 1,1 una de otra, hacia la punta, y por delante del cabo bajan. El seno va de frente a la cámara de los pasos: sus ramas a 7 diámetros de arco una de otra, el extremo corto a 106° y la rama que vuelve a −16°, con una curva plana de esquinas de radio 1,2.
- **Al pasar el chicote,** la última vuelta pasa otra vez sobre la rama que vuelve y el chicote gira hacia la punta en el medio del seno, pasa bajo su curva y cae a la mesa por delante del corte. Con `n` vueltas son 4n + 2 cruces.
- **Al tirar,** la curva queda apretada contra el borde de las vueltas, con el chicote enganchado y todavía a la vista; la rama que vuelve sale lo que se acortó el seno.
- **Al cortar,** el seno queda escondido bajo las vueltas de encima y el chicote, cortado, pasa bajo su curva y termina dentro de él. Es una simplificación, aprobada por Gabriel: en la cuerda real el chicote se dobla alrededor de la curva y vuelve a salir por el borde, donde se corta. Por fuera se ve igual: vueltas y la punta corta de la rama que vuelve.
- **La altura de cada tramo** sale de lo que tiene debajo: donde pasa sobre otro, va un diámetro más arriba, con subidas y bajadas suaves.
- **Los nombres:** «Chicote», en la punta del largo, desde el paso 1 hasta el de tirar; ninguno al cortar. Los dos extremos llevan remate.

### Adujado

```yaml
plantilla:
  tipo: adujado
  senos: 4
  vueltas: 4
pasos:
  - {titulo: Haz los dos primeros senos, texto: …, hasta: seno-2}
  - {titulo: Haz los demás senos, texto: …, hasta: senos}
  - {titulo: Junta la aduja y da la primera vuelta, texto: …, hasta: vuelta-1}
  - {titulo: Da las demás vueltas, texto: …, hasta: vueltas}
  - {titulo: Pasa un seno por el ojo, texto: …, hasta: por-el-ojo}
  - {titulo: Pasa el seno por encima de la punta, texto: …, hasta: por-encima}
  - {titulo: Tira del chicote, texto: …, hasta: tirar}

### Puño de mono

```yaml
plantilla:
  tipo: puno-de-mono
  vueltas: 3
pasos:
  - {titulo: Da {vueltas} vueltas alrededor de dos dedos, texto: …, hasta: juego-1}
  - {titulo: Pasa el chicote entre los dedos, texto: …, hasta: vuelta-2-1}
  - {titulo: Da {vueltas} vueltas alrededor de las primeras, texto: …, hasta: juego-2}
  - {titulo: Pasa el chicote por dentro de las primeras, texto: …, hasta: vuelta-3-1}
  - {titulo: Da {vueltas} vueltas alrededor de las segundas, texto: …, hasta: juego-3}
  - {titulo: Esconde el chicote y aprieta, texto: …, hasta: apretar}
```

| Campo | Qué es |
|---|---|
| `tipo` | `adujado`. |
| `senos` | Senos de la aduja, de 3 a 6. |
| `vueltas` | Vueltas alrededor de la mitad de la aduja, de 3 a 8. |

Es la única plantilla sin anfitrión: la aduja va libre sobre la mesa y la especificación no lleva `anfitrion`; si lo lleva, es un error al cargar. El método es el de la fuente, en espejo para leerlo de izquierda a derecha: los senos se cierran sobre el extremo, que sale por la izquierda, uno por encima y el siguiente por debajo; la aduja se junta por la mitad; las vueltas avanzan hacia la derecha; un seno de la cuerda pasa por el ojo de la derecha, de arriba abajo, se abre y se pasa por encima de la punta, y al tirar del chicote queda apretado junto a las vueltas.

`hasta` puede ser, en este orden: `seno-1` … `seno-<n>`, `juntar` (la aduja juntada, sin vueltas), `vuelta-1` … `vuelta-<m>`, `por-el-ojo`, `por-encima` y `tirar`. `senos` es lo mismo que `seno-<n>` y `vueltas` que `vuelta-<m>`. Cada paso llega más lejos que el anterior y el último llega a `tirar`. En el texto, `{senos}` y `{vueltas}` salen en letras.

Lo que hace la plantilla (`nudos/plantillas/adujado.py`; ver «El adujado» en `tasks/historial.md`):

- **La aduja juntada es una banda plana:** bajo las vueltas, los tramos de los senos van uno junto a otro sobre la mesa, así que todos los cruces se buscan desde arriba, como en un nudo libre. Por abajo, cada vuelta va media vuelta más a la derecha que por arriba, para que las dos no se junten en una sola línea vista desde arriba.
- **La cuerda de cada paso se traza entera,** porque juntar la aduja cambia el principio de la cuerda, y la plantilla dice qué tramo se resalta. La altura de cada tramo sale de lo que tiene debajo, con subidas y bajadas suaves. La cuerda no se relaja: ya va trazada sin que nada se toque ni se doble de más.
- **Los cruces:** con `n` senos y `m` vueltas, `seno-<k>` tiene k; `juntar`, n; `vuelta-<j>`, n + 4nj; `por-el-ojo`, 5n + 4nm, y `por-encima` y `tirar`, 7n + 4nm + 1.
- **Los nombres:** «Chicote», en la punta de la cuerda, en todos los pasos. Los dos extremos llevan remate.

| `tipo` | `puno-de-mono`. No lleva `anfitrion`. |
| `vueltas` | Vueltas de cada juego. 3 o 4. |

El método es el de la fuente, en los dedos y sin bola en el centro: con el chicote se dan las vueltas alrededor de dos dedos parados (el primer juego); el chicote pasa entre los dedos y da otras tantas alrededor de las primeras, por la mitad (el segundo); después pasa por dentro de las primeras y da otras tantas alrededor de las segundas (el tercero). Se sacan los dedos, se hace un nudo simple en el chicote, se mete en el centro y se aprieta. Hacer el nudo simple no tiene imagen: va en el texto del último paso, y su imagen es el puño apretado.

`hasta` puede ser, en este orden: `vuelta-1-1` … `vuelta-1-<n>`, `vuelta-2-1` … `vuelta-2-<n>`, `vuelta-3-1` … `vuelta-3-<n>` y `apretar`. `juego-<j>` es lo mismo que `vuelta-<j>-<n>`. Cada paso llega más lejos que el anterior y el último llega a `apretar`. En el texto, `{vueltas}` sale en letras.

Lo que hace la plantilla (`nudos/plantillas/puno.py`; ver «El puño de mono» en `tasks/historial.md`):

- **Los juegos** van alrededor de z (el primero, con las vueltas una sobre otra, acostado en la mesa), de x (el segundo) y de y (el tercero). Cada juego va encima de otro en dos caras opuestas y debajo del tercero en otras dos: el segundo sobre el primero en ±y, el tercero sobre el segundo en ±z y el primero sobre el tercero en ±x. Donde va encima, una vuelta va 1,05 más lejos del centro. Las vueltas de un juego van a 1,1 una de otra.
- **En los dedos.** En los pasos de las vueltas, el puño se ata en dos dedos parados sobre la mesa, que se dibujan: el primer juego los rodea a los dos; el segundo abraza al primero por la mitad, entre los dedos, y el tercero abraza al segundo por arriba y por abajo, entre los dedos y por dentro del primero. Cada juego es una vuelta de esquinas redondeadas alrededor de lo que rodea. Al apretar, los dedos ya no están y el puño es una esfera, con el nudo simple en el centro.
- **Los cambios de juego** van por las esquinas, donde no pasa ninguna vuelta, y no cruzan nada. Lo que sigue de cada paso sale del puño donde termina la vuelta y cae a la mesa: el del tercer juego, hacia atrás, porque junto a esa vuelta está un dedo. Al apretar, el chicote entra al centro donde termina la última vuelta, entre dos caras.
- **El nudo simple** es un trébol abierto, con sus dos puntas dobladas hacia afuera, y queda dentro del puño apretado.
- **Los cruces:** con `n` vueltas, `vuelta-1-<k>` no tiene; `vuelta-2-<k>`, 2nk; `vuelta-3-<k>`, 2n² + 4nk, y `apretar`, 6n² + 3.
- **Los nombres:** «Firme» en todos los pasos y «Chicote» hasta el tercer juego. Al apretar, el chicote está escondido en el centro y solo va «Firme». Los dos extremos llevan remate.
- **La escena** dibuja los dedos en los pasos que los llevan (`dedos` del paso, de la plantilla): dos cilindros color piel, con la punta redonda. El error y su paso bien hecho van sin dedos, porque en el error el tercer juego pasaría por ellos.

## Pasos

| Campo | Qué es |
|---|---|
| `titulo` | Título corto, en imperativo y tuteo. |
| `texto` | Instrucción del paso, en tuteo y con texto propio. |
| `voz` | Para el video. Lo que dice la voz en este paso: lo mismo que `texto`, dicho como lo diría quien enseña al lado (ver «Video»). |
| `trazado` | Segmentos o tramos en el orden de la cuerda. Cada segmento aparece una sola vez. Con varias cuerdas, un mapa por cuerda (ver arriba). |
| `secuencia` | La secuencia de cruces (ver abajo). Si el paso no tiene cruces, se escribe `""`. Con varias cuerdas, un mapa por cuerda. |
| `resaltar` | Opcional. Con `desde` y `hasta` marca el tramo que se mueve en este paso. Si son dos tramos de la misma cuerda, una lista de dos, en el orden de la cuerda (v2.3; ver abajo). |
| `numeros` | Opcional. Los números que van encima de la imagen, uno por vuelta (ver abajo). |
| `flecha` | Opcional. La flecha que rodea una cuerda en la imagen (ver abajo). |
| `anillo` | Solo en el último paso de un nudo que termina en un anillo, en lugar de `trazado`, `secuencia` y `resaltar`: `{radio: 4}` (ver «El anillo»). |
| `hasta` | Solo en un nudo de plantilla, en lugar de `trazado`, `secuencia` y `resaltar`: hasta dónde llega el paso (ver arriba). El tramo que se mueve es lo que agrega el paso. |

En un nudo de plantilla, el paso lleva `titulo`, `texto`, `voz` y `hasta`.

### El giro, los números y la flecha

Son para un nudo que no se entiende con la vista de siempre, como el prusik (v2.2). Cambian solo cómo se ve: la cuerda, los cruces, el `modelo.json`, la hoja de revisión y el atado del video son los mismos. Por ahora van solo en un nudo sin anfitrión, sin plantilla y sin anillo.

```yaml
giro: 90
pasos:
  - titulo: Da la vuelta 2
    …
    numeros:
      - {numero: 1, en: ["arriba-2[15]", "abajo-2[7]"]}
      - {numero: 2, en: ["arriba-1[8]", "abajo-1[7]"]}
    flecha: {alrededor: "gruesa[66]", hacia: izquierda}
    resaltar:
      - {desde: "llega[0]", hasta: "arriba-1[-1]"}
      - {desde: "abajo-1[0]", hasta: "sale[-1]"}
```

- **`giro`** gira el nudo, no la cámara: la luz, la mesa y la vista son las de todos. Los segmentos y los encuadres se escriben sin girar. Vale para todas las imágenes de la ficha: los pasos, el error común y el terminado. Por detrás, el nudo se voltea como una página tal como se ve por delante. El video lo mira desde el mismo lado: ahí gira la cámara alrededor del nudo (`video.az_de_la_ficha`), y en vertical, como en los demás nudos, puede elegir otro lado para acercarse. Por ahora, la revisión del video de un nudo girado no lleva `lado: detras`: `montaje._voltear` lo voltearía sobre el eje sin girar.
- **`numeros`** es una lista. Cada `numero`, de 1 a 9, lleva en `en` los puntos de la cuerda donde va, como `vuelta[3]`; puede ir en varios, si la vuelta queda a los dos lados. El que cae en lo que se mueve en el paso (`resaltar`) va en ámbar, y los demás en blanco. El punto dice a qué vuelta pertenece: el lugar exacto, cerca de él y sin tapar ninguna cuerda, lo busca la escena, como el de los nombres.
- **`flecha`** rodea una cuerda en el punto `alrededor`: pasa por encima de ella hacia su `derecha` o su `izquierda`, siguiéndola desde su comienzo, baja por detrás y vuelve por debajo. Lo que queda detrás va a trazos. Se dibuja abierta a lo largo de la cuerda y más arriba que ella, para que no tape lo que pasa por delante (`FLECHA_ABRE` y `FLECHA_SUBE`, en `render/escena.js`).
- **`resaltar` con dos tramos** (v2.3) es para lo que se mueve a la vez en dos partes de la cuerda, como los dos tramos del prusik: la vuelta nueva queda a cada lado de ellos y, entre las dos mitades, están las vueltas viejas y la gaza, que no se mueven. Va solo donde van los números y la flecha. Por ahora, el video usa el primero.
- Los números y la flecha van en la imagen de cada paso, no en las del error común ni en las del terminado. En el visor se apagan con «Nombres». Si algún paso lleva `numeros`, «Cómo leer las imágenes» los explica en la ficha.

### El anillo

El último paso de un nudo libre puede enrollar el anterior en un anillo parado sobre la mesa, como la cabeza de turco (`nudos/anillo.py`). Lleva `titulo`, `texto`, `voz` y `anillo`, con el `radio` del eje de la cuerda de adentro, en diámetros (1,5 o más): el hueco mide 2 × radio − 1. No tiene trazado ni secuencia propios: son los del paso anterior, que tiene que rodear el centro de la mesa, x = y = 0.

- **Cómo se enrolla.** Cada punto pasa de su distancia al centro a una altura, y conserva su ángulo. El centro sube, como si metieras los dedos por debajo: los senos de adentro quedan arriba, los de afuera abajo y lo que iba encima en la mesa, por fuera. Los cruces son los mismos, con sus etiquetas y su secuencia.
- **La cuerda se alisa** con rigidez, y las pasadas que en el plano van una junto a otra se juntan hasta tocarse. No usa `relajar()`, que aquí dejaría un escalón en cada cruce. Con el motor sale igual: el anillo no se asienta.
- **Los extremos** salen cortados a 1,5 diámetros de su último cruce, y los dos llevan remate. En las imágenes solo lleva nombre el extremo que se ve.
- **No se voltea ni se aprieta:** `terminado` lleva `apretar: false`, y por detrás es el mismo anillo girado media vuelta alrededor de su eje, con la misma secuencia. Se mira como los pasos y se encuadra entero y aparte de ellos, así que `terminado` no lleva `encuadre`.
- Es de una sola cuerda con chicote, sin anfitrión ni plantilla. El error común va en uno de los pasos planos.

## Secuencia de cruces

Para escribirla, recorre la cuerda desde el firme y anota cada vez que pasa por un cruce: la etiqueta del cruce más `O` si pasa por encima o `U` si pasa por debajo. Por ejemplo, `1U 2O 1O 2U` dice que, desde el firme, la cuerda pasa por debajo en el cruce 1, por encima en el 2, por encima en el 1 y por debajo en el 2. El ejemplo no es de ningún nudo del libro: así sirve también para las pruebas doradas de la skill `nudo-nuevo`, que no tienen que ver las secuencias de los nudos validados.

Con varias cuerdas, cada secuencia recorre su cuerda desde su firme. Un cruce entre las dos cuerdas tiene una pasada en cada secuencia, y un cruce de una cuerda consigo misma tiene las dos en la suya.

Reglas:

- En un paso, cada etiqueta aparece dos veces, una con `O` y otra con `U`. Con varias cuerdas, dos veces entre todas.
- Cada etiqueta nombra un solo cruce en todo el nudo. Un cruce que sigue en el paso siguiente conserva su etiqueta.
- Un cruce no cambia de encima a debajo entre pasos. Si cambia, es otro cruce y lleva otra etiqueta.
- El trazado tiene que formar exactamente esos cruces, en ese orden.

## Error común

Es un paso con algunos cruces al revés: el mismo trazado, pero con otra secuencia. En la ficha va junto al mismo paso bien hecho y con el mismo encuadre. Como no es un paso del nudo, es el único lugar donde un cruce cambia de encima a debajo.

En un nudo de plantilla, el error no son cruces al revés sino una variante del método (`variante`): la plantilla calcula la cuerda de esa variante y el error es su comienzo hasta el mismo `hasta` que el paso del error. Se construye y se comprueba como un paso más, con la secuencia de cruces que la plantilla escribe para la variante, y resalta lo mismo que el paso bien hecho.

| Campo | Qué es |
|---|---|
| `paso` | Número del paso que se muestra con el error. |
| `invierte` | Etiquetas de los cruces que quedan al revés, por ejemplo `[1]`. Tienen que estar en ese paso. |
| `titulo` | Nombre corto del error. |
| `texto` | Cómo reconocerlo y qué hacer, en tuteo y con texto propio. |
| `voz` | Para el video. Lo que dice la voz mientras se ve el error y, después, el paso correcto. |
| `falla` | Para el video. Lo que pasa cuando el nudo terminado con el error se usa: se tira del firme, se empuja el palo o se sube la carga, y falla. El video lo muestra animado antes del paso correcto, que aguanta lo mismo. Se comprueba con cuerda real. |
| `uso` | Para el video (T21e). Cómo se usa el nudo terminado en su falla, el mismo uso con el error y bien hecho. Es un nombre de una lista que crece con los nudos: `tirar-del-firme` (un poste parado pasa por la gaza y una mano tira del firme, alejándose de él; en un nudo que va en un poste, como el ballestrinque, el poste es el suyo; en la liberación rápida, cuando el bien hecho aguanta, se tira del chicote: `video.EN_EL_POSTE`), `empujar` (una mano empuja la punta del palo de arriba de un amarre, que gira alrededor del cruce y se corre a lo largo del de abajo; en el diagonal solo se empuja el flojo, y el bien hecho se ve quieto: `palos_en_uso.BIEN_QUIETO`; en el redondo se lleva el palo de atrás a lo largo y en el trípode, el pie de la pata del medio), `subir-la-tabla` (dos manos tiran hacia arriba de las dos puntas de una eslinga), `levantar-de-una-punta` (lo mismo, hasta levantar la tabla con una sola eslinga) y `ninguno` (v1.16: el error no lleva escena de falla: se ve quieto, se marca con la ✗ y, con la última frase de la voz, va el paso correcto; en el error con imagen es el paso con el error, como en la ficha, y sirve en cualquier nudo: con una cuerda, con varias y en una plantilla). Las fuerzas y las velocidades de cada uso van en `nudos/fisica/usar.py`, `nudos/en_su_poste.py` y `nudos/fallas.py`. Sin `uso`, el motor no anima la falla. |
| `terminado` | Para el video (T21e, v1.16), en un nudo con segmentos. El nudo terminado con el error, cuando no alcanza con los mismos cruces al revés en los pasos que siguen. Es una lista con todos los pasos que siguen al del error, cada uno con `paso`, su `trazado`, su `secuencia` y, si quiere, `resaltar`. Una etiqueta que ya está en el error conserva su encima o debajo. No entra al `modelo.json`. |
| `variante` | Solo en un nudo de plantilla, en lugar de `invierte`: el error del método que la plantilla sabe construir. Los cuatro amarres tienen `floja` (v1.16: todo lo atado con holgura, con los mismos cruces), que se ve desde `vuelta-1`. El amarre cuadrado y el diagonal tienen `ahorcados-por-fuera` (por encima del palo de arriba, en lugar de entre los palos), que se ve desde `ahorcado-1`. Sus ahorcados cruzan las mismas esquinas que los bien hechos, porque por donde pasan el palo de arriba no cruzan nada; lo que cambia es por qué lado del palo pasan. El amarre redondo y el trípode tienen `sin-ahorcados`: después de las vueltas, la cuerda va directo al ballestrinque de cierre. Se ve desde `cierre-1`; hasta las vueltas es la misma cuerda, y en el error los hitos de los ahorcados son lo mismo que la última vuelta. El refuerzo de cabo tiene `por-fuera-del-seno`: el chicote pasa por encima de la curva del seno en vez de por dentro, así que el seno sale sin arrastrarlo. Se ve desde `por-el-seno` y solo en ese paso. El adujado tiene `sin-alternar`: todos los senos se cierran por encima del extremo, así que el cruce del segundo queda al revés. Se ve desde `seno-2` y solo en los pasos de los senos. El puño de mono tiene `tercero-por-fuera`: el tercer juego pasa por fuera del primero, alrededor de todo el puño, en vez de por dentro, así que sus 2n² cruces con el primero quedan al revés. Se ve desde `vuelta-3-1` y solo en el tercer juego, sin los dedos. |
| `encuadre` | Opcional. Zona que se muestra del error y del paso correcto, como el `encuadre` del nudo. Conviene acercarse al cruce. |
| `otros` | Opcional. Errores comunes que no se ven en una imagen, como no mantener la cuerda tensa. Es una lista; cada uno lleva `titulo`, `texto` y, para el video, `voz`, `falla`, `uso`, `cambio` y, en un nudo de plantilla, `variante` (v1.16: la variante del método que se ve quieta, con la ✗). `cambio` dice qué cambia del nudo bien hecho para mostrar la falla: `floja` (lo atado con holgura), `lejos` (el nudo corrido a lo largo del anfitrión, lejos de la punta) o `sola` (sin el nudo de la otra punta). En la ficha van debajo del error con imagen, como «Otro error común»; en el video, solo los que tienen `voz`, con su tarjeta y su falla animada. |

Las dos imágenes usan el `resaltar` de ese paso. Para que el error se vea, el resaltado debe empezar o terminar fuera del cruce invertido: así un tramo llega azul y el otro resaltado, y se ve cuál va encima.

### Las formas de los otros errores

Un error de `otros` sin animación se ve quieto en el video, con la ✗ mientras la voz lo cuenta y, con su última frase, el paso correcto con la ✓. Su forma va en un archivo aparte, `specs/otros/<slug>.yaml`, que lee `nudos/otros.py`. La especificación manda: el título, el texto y la voz siguen en `otros`, y el archivo solo lleva la forma. Sin forma ni animación, el video deja su tarjeta de «Pendiente».

```yaml
formas:
  - titulo: El chicote muy corto   # el mismo de `otros`; si no existe, es un error
    paso: 3
    corta: 0.6
```

| Campo | Qué es |
|---|---|
| `titulo` | El título del error en `otros`, igual. |
| `paso` | El paso bien hecho con el que se compara. Su título es el de la tarjeta con la ✓. |
| `bien` | Opcional. `terminado`, si se compara con el nudo ya apretado y no con ese paso. `usado`, si se compara con el nudo bien hecho como queda al final del uso del error principal, con sus palos donde quedaron: va con `como`, y el error principal tiene que ir animado. Es la del trípode con las vueltas demasiado apretadas. |
| `letreros` | Opcional. Dos textos cortos, el de la tarjeta de la ✗ y el de la ✓, encima de su título: `[No abre, Abre]`. |
| `como` | La forma es la de otro paso: `paso` y, si es de otro nudo, `nudo`. La presilla de alondra con las dos vueltas en el mismo sentido es el ballestrinque terminado. |
| `corta` | La forma es la del paso, con cada chicote cortado a esos diámetros de su último cruce. Con `bien: terminado`, lo que se corta es el nudo ya apretado, y los dos se ven apretados: es la del pescador doble. |
| `trazado` | La forma tiene su trazado, con su `secuencia` y, si quiere, `resaltar`, como un paso. `segmentos` trae los que no están en la especificación. |
| `anfitrion` | Con `trazado`, si no va sobre el del nudo: por ahora, un `tablon` en vez del poste, para el constrictor apretado sobre algo plano. Los segmentos conservan sus `[x, ángulo]`, con x = 0 en la mitad de la tabla. |
| `cola` | Opcional, con `trazado`. `paso`, si el chicote suelto se dobla como en el paso bien hecho; sin ella va derecho. |
| `metodo` | En un nudo de plantilla, una sola de estas, y `hasta`, que por omisión es el del paso: `plantilla`, con otra plantilla sobre el mismo anfitrión (el diagonal que empieza con un ballestrinque es el `inicio` del amarre cuadrado); `juegos`, con las vueltas de cada juego del puño de mono; o `mal`, la misma plantilla con una sola cosa mal hecha, de las de `nudos/plantillas_mal.py`: `vueltas-separadas` y `seno-afuera` en el refuerzo de cabo, y `extremo-adentro` en el adujado. |
| `cuerda` | La forma es un nudo mal apretado, y la calculó el motor: el nombre de un archivo de `specs/otros/cuerdas/`, con un punto de la cuerda por renglón. Lleva `secuencia` si sus cruces se buscan desde arriba; el puño de mono y el anillo de la cabeza de turco van sin ella. Esos archivos no se editan a mano: los escribe `python -m nudos.otros_tirados [nombre …]`, que tira de la cuerda de un paso ya hecho con las manos de su receta, sin atar nada. |
| `encuadre` | Opcional. La zona que se ve en las dos tarjetas, la de la ✗ y la de la ✓, si con el nudo entero el error queda muy chico. |

Lleva una sola de `como`, `corta`, `trazado`, `metodo` y `cuerda`. Sin `encuadre`, se ve el nudo entero, con el `encuadre` del nudo y no con el del error principal. Con `trazado`, el video le pone a la cuerda lo que no está en él: el firme sigue como en el paso, y el chicote lleva la misma cola, así que solo se distingue lo que el error cambia. Con varias cuerdas es igual en cada una, y el anillo del prusik entra en su pescador doble.

El mismo archivo puede llevar `error`, con o sin `formas`: desde dónde se mira el error principal, si va quieto (`uso: ninguno`) y con el `encuadre` de la ficha no se entiende. Solo cambia el video, y las dos tarjetas llevan la misma cámara. Lleva `encuadre`, la zona que se ve, `giro`, los grados que gira la cámara alrededor del nudo (de −180 a 180), y `giro_vertical`, los del reel, si son otros; por lo menos uno. El tensor ajustable se ve más de cerca, y en el reel girado, porque la estaca tapaba la punta del chicote solo en el malo; y la vuelta de cornamusa, del otro lado (`giro: 180`), porque la diagonal tapaba el cruce que cambia.

Los cruces de cada `trazado` llevan las etiquetas del paso con el que se compara, y los de más, etiquetas nuevas. Los que van al revés, los de más y los que faltan son los que dice el texto del error: están escritos uno por uno en `CRUCES_MAL`, en `tests/test_otros.py`, y una forma nueva no pasa las pruebas si no está ahí. En una `cuerda` tirada por el motor, los que aparecen y los que se deshacen están en `TIRADAS`, y ninguno se invierte. Una forma no entra al sello del atado ni al `modelo.json`: cambiarla solo vuelve a dibujar la imagen de ese error.

## Nudo terminado

El último paso se muestra por delante y por detrás, apretado (ver «El nudo apretado», abajo). Sin anfitrión, la vista de detrás se obtiene volteando la cuerda sobre el eje y, como una página, y dejándola asentarse otra vez en la mesa. Al voltear, todos los cruces quedan al revés. Con el destorcedor es igual: se voltea con el nudo y, como está en x = 0, queda en el mismo lugar. Con la estaca también, como si la sacaras, voltearas el nudo y la volvieras a clavar. Sobre un poste el nudo no se voltea: se mira desde el otro lado de la mesa.

Sobre la cruz se voltea el amarre entero, palos y cuerda, como un marco sobre la mesa: media vuelta alrededor del eje y, como una página, hasta apoyarse en lo que queda más abajo. El palo de abajo queda encima y se ven las vueltas que pasaban por debajo de él. Es un giro rígido: la cuerda no se relaja otra vez y, como los cruces se miden respecto a los palos, la secuencia no cambia. Por delante y por detrás se mira como los pasos.

Sobre los palos paralelos es igual que sobre la cruz: los palos y la cuerda se voltean juntos como una página, con media vuelta alrededor del eje y, y se apoyan en lo más bajo. Siguen a lo largo de x y el de delante sigue delante; se ven los ahorcados bajo las vueltas y la parte de atrás de los ballestrinques. La ficha dice: «Por detrás es como lo ves si volteas los palos juntos como la página de un libro».

Sobre el tablón, el nudo se aprieta como sobre el poste, y por detrás se voltea con el tablón como sobre los palos: un giro rígido del nudo apretado, como una página alrededor del eje y, apoyado en lo más bajo. La punta queda en x = 0 y el tablón sigue hacia x positivo. Se ve la cara de abajo, la que en los pasos queda contra la mesa. La secuencia no cambia y por delante y por detrás se mira como los pasos. La ficha dice: «Por detrás es como lo ves si volteas el tablón como la página de un libro».

Sobre el cabo es igual: por delante, el refuerzo cortado, y por detrás el cabo y el cordel girados media vuelta alrededor del eje, como se gira el cabo en la mano, y apoyados otra vez en la mesa. Es un giro rígido y la secuencia no cambia. Por delante y por detrás se mira como los pasos.

El adujado, sin anfitrión, se voltea como una página, como los nudos libres, pero sin asentarse otra vez: es un giro rígido, porque su plantilla no relaja la cuerda. Todos los cruces quedan al revés.

En el puño de mono, que no tiene anfitrión, el nudo tampoco se voltea como un nudo libre: sus cruces se miden desde el centro del puño, así que voltearlo como una página, con media vuelta alrededor del eje y, es un giro rígido y la secuencia no cambia. El puño se apoya en lo más bajo, y el firme sale de él hacia afuera y cae a la mesa hacia atrás. Por delante y por detrás se mira como los pasos. La ficha dice la frase de los nudos sin anfitrión: «Por detrás es como lo ves si lo volteas como la página de un libro».

| Campo | Qué es |
|---|---|
| `encuadre` | Opcional. Zona que se muestra del nudo terminado, por delante. Por detrás se usa la misma zona volteada. |
| `apretar` | Opcional. `false`: el nudo terminado no se aprieta, y sus dos vistas son el último paso y su reverso tal cual (ver «El nudo apretado»). Un anillo lo lleva siempre. Sin él, `true`. |

### El nudo apretado

Cada tramo del último paso conserva el largo que le dio el trazado, así que el nudo queda flojo, como cuando se termina de pasar la cuerda y todavía no se tira de ella. Además del último paso, al construir sale el nudo terminado apretado (`nudos/apretar.py`), una geometría aparte solo para sus dos vistas. Los pasos no cambian. No hace falta ningún campo, salvo `apretar: false` para que no se apriete: qué se aprieta lo deciden los cruces del último paso y el tipo de nudo, y las medidas están en el código.

- **Cómo sale.** La cuerda se acorta dentro del nudo, como si se tirara de sus cabos, y después de cada poco se deshacen los choques, así que ningún tramo atraviesa a otro y ningún cruce cambia. Se acorta lo que está a menos de 6 diámetros, sobre la mesa, de algún cruce del último paso. El chicote después de su último cruce no se acorta: el nudo lo arrastra. El resto, como el firme o la gaza grande del as de guía, se queda donde está, como si lo sostuvieras con las manos. Con cuerdas de distinto grosor solo se acorta la más delgada: la gruesa, que es más rígida, conserva su forma y la delgada se ajusta alrededor.
- **Mientras se aprieta, los tramos chocan a 1,12 veces la suma de sus radios.** Una cuerda que abraza a otra del mismo grosor se dobla con radio 1, así que un nudo apretado del todo quedaría al borde del límite de curvatura. Con esa holgura las vueltas quedan con radio de 0,9 o más; en una cuerda de 8 mm es 1 mm de luz.
- **Se aprieta por rondas, 30 como máximo, y cada una se comprueba como un paso:** la secuencia del último paso y los mismos límites (con un anfitrión, también la penetración). El apretado es la ronda más apretada que los cumple. Si ninguna los cumple, es el último paso tal cual, así que el apretado nunca agrega fallas.
- **Por detrás** es el nudo por detrás de siempre, el último paso volteado y relajado, apretado igual y con la secuencia invertida. Sobre el poste no hay reverso: se mira el mismo nudo apretado desde el otro lado.
- **Con `apretar: false` no se aprieta:** `apretado` y `reverso_apretado` van en `null`, y el terminado es el último paso.
- **Un anillo que da vueltas a otra cuerda no se aprieta por rondas.** Es el del prusik: dos cuerdas, una de ellas con `dos_firmes` (ver «Varias cuerdas»). Con las rondas, sus vueltas quedaban separadas, como en el último paso. Su terminado es una forma ya calculada (`nudos/anillo_apretado.py`), con tres vueltas lado a lado a cada lado de los dos tramos y la gaza corta y derecha por encima de ellos, y por detrás, la misma volteada como una página. Las dos cuerdas llegan hasta donde llegan en el último paso. Se comprueba como un paso, y si no cumple, sus fallas se ven. Un nudo con otras vueltas saldría con la secuencia equivocada: le tocaría su propia forma.
- **Un nudo de plantilla no se aprieta,** porque su plantilla ya traza la cuerda tensa. El amarre terminado sigue siendo el último paso y su volteo rígido.

`modelo.json` lleva los dos aparte, en `apretado` y `reverso_apretado` (`null` donde no hay). Las dos vistas del terminado en la ficha salen del apretado (`TERMINADO_APRETADO` en `nudos/imprimir.py`): Gabriel lo eligió el 11 de noviembre de 2026 con la página de prueba, `build/mejoras/apretado.pdf` de `python -m nudos mejoras`, que compara el terminado sin apretar, a medias y apretado.

## Video

Lo que dice la voz en el video del nudo (T22). El video tiene ocho capítulos: la apertura, lo que necesitas, el paso a paso, cómo saber que quedó bien, los errores comunes, la práctica, la seguridad y el cierre. Lo que dice en cada paso va en su `voz`, y lo del error en la `voz` del error y de cada uno de `otros`. Lo demás va en el bloque `video`:

```yaml
video:
  apertura: >-
    El as de guía hace una gaza fija en la punta de la cuerda: no se cierra ni se corre, aunque
    cargue mucho peso, y después se desata fácil. Te lo enseño en siete pasos, y al final, cómo
    revisar que quedó bien.
  materiales: Solo necesitas una cuerda de unos dos metros, que no sea rígida.
  verificacion:
    - voz: Para revisarlo, tira del firme. La gaza no se cierra.
      mira: gaza
      etiqueta: La gaza no se cierra
    - voz: Por detrás, el chicote rodea el firme.
      mira: rodeo-detras
      lado: detras
      etiqueta: Por detrás, rodea el firme
  aplicacion:
    escena: toldo
    titulo: El cabo de un toldo
    voz:
      - idea: para
        dice: En el campamento, el as de guía sirve para tender un toldo.
      - idea: hace
        dice: >-
          La gaza rodea el árbol, y el firme cruza hasta el otro: es la cuerda que sostiene la lona.
      - idea: por-que
        dice: >-
          Al tensarla, la gaza pequeña se cierra sobre el chicote: entre más tira el firme, más lo
          aprieta. …
      - idea: uso
        dice: Ahora sopla el viento. Aunque tire del cabo, la gaza no se cierra ni se corre.
  seguridad: >-
    Un aviso importante: …
  cierre: >-
    Ya sabes hacer el as de guía. Y si necesitas dos gazas en vez de una, el que sigue es el as de
    guía español.
```

| Campo | Qué es |
|---|---|
| `apertura` | Lo primero que dice: el nombre del nudo y para qué sirve, y lo que vas a aprender («en siete pasos, y al final, cómo revisar que quedó bien»). |
| `materiales` | Opcional. Lo que dice sobre los materiales; la tarjeta muestra el `materiales` de la ficha. Sin él, el capítulo no va. |
| `verificacion` | Lo que se revisa al final, en orden. Cada cosa lleva `voz`; `mira`, dónde mira la cámara (un segmento, un punto como `chicote-baja[-1]` o, en un nudo de plantilla, un hito como `vueltas`; sin él, el nudo entero); `lado`, `delante` (sin él) o `detras` (el nudo se voltea o, con anfitrión, la cámara da la vuelta), y `etiqueta`, el texto corto que va junto a la ✓, de 32 letras o menos. |
| `aplicacion` | El nudo en uso: `escena`, una de las que arma el video (`guion.ESCENAS`: `toldo`, `mesa-de-campamento`, `repisa-colgante`…), `titulo`, el de su tarjeta, y `voz`, la lista de lo que dice, idea por idea (ver «La voz de «En la práctica»»). Sigue la postura de seguridad (D1): solo los amarres sostienen personas. |
| `seguridad` | Lo que dice sobre seguridad. Si la ficha tiene `seguridad`, va y dice todo lo que dice ella. Un nudo sin `seguridad` lo puede llevar igual, sacado de sus precauciones, como el amarre cuadrado. |
| `cierre` | Lo último que dice. Termina con el nudo que sigue, sacado de las alternativas, para la pantalla final de YouTube. |
| `reel` | Opcional. `gancho` y `cierre` del reel vertical, si no son la primera frase de la apertura (hasta los dos puntos) y la primera del cierre. El reel dura lo que necesita el nudo, desde 45 s; con más de 90, `video` lo avisa. |
| `intermedias` | Opcional (v2.1). Las posiciones por las que pasa la cuerda del video entre un paso y el siguiente. Ver «Las posiciones intermedias». |

### Las posiciones intermedias

`video.intermedias` es una lista de posiciones por las que pasa la cuerda del video antes de llegar a un paso, cuando de una ficha a la otra no hay cómo llevarla de una vez. No es un paso: no va en la ficha, ni en el libro, ni en el visor, y la voz no la nombra.

```yaml
video:
  intermedias:
    - paso: 4
      trazado: [firme, doble-ida, vuelta-abierta-ida, rodeo-ida, pasa-ida, gaza, …]
```

| Campo | Qué es |
|---|---|
| `paso` | El paso al que se llega por ella, desde el 2. Por ahora va una sola por paso. |
| `trazado` | El trazado de la cuerda en esa posición, con los segmentos del nudo, distinto del trazado del paso. |

No lleva `secuencia` ni `resaltar`: usa los del paso al que lleva, así que entre la posición intermedia y él no cambia ningún cruce. Tampoco lleva sus `numeros` ni su `flecha` (v2.2), que son de la imagen del paso. Se construye como un paso, y si tiene fallas, el video no se arma. Por ahora es solo de los nudos de una cuerda que no son de plantilla. En el ocho doble, el seno pasa por la vuelta todavía abierta de los pasos 2 y 3, y después la vuelta se cierra alrededor de él.

### La voz de «En la práctica»

`video.aplicacion.voz` es la lista de lo que dice la voz, en orden (v1.16; Gabriel la aprobó el 29 de noviembre de 2026, con más presencia para «En la práctica»). Cada elemento lleva su `idea` y lo que `dice`, y es una locución: el montaje la pone en su plano. Las ideas van en este orden, sin repetir ninguna:

| Idea | Qué dice |
|---|---|
| `para` | Obligatoria. Dónde y para qué sirve, en una sola oración que se entiende sola: es la que dice el reel. |
| `hace` | Obligatoria. Qué une, sostiene, rodea o traba el nudo en esa construcción. |
| `por-que` | Obligatoria. Por qué funciona: qué parte de la cuerda aprieta a cuál y qué impide, con las palabras de los pasos. |
| `arma` | Opcional. Cómo se llega del nudo a la construcción. |
| `uso` | Obligatoria. La carga que entra y lo que no pasa. |
| `cierre` | Opcional. Lo que se gana al desarmar, u otro uso de los que dice su ficha. |

`voz` puede ser también un solo texto, como antes: son los nudos cuyo texto por ideas todavía no se escribe. La regla entera, con los planos, está en `tasks/t/practica.md`.

Todo lo que dice la voz va en tuteo, es propio y no usa términos de sección, como la ficha. Además sigue el estilo del guion hablado que aprobó Gabriel (el plan, T22a): sin comparaciones («como un…»), sin diminutivos ni «así» y sin puntos suspensivos. Cada instrucción dice lo mismo que la ficha: los «por encima» y «por debajo» no cambian. `python -m nudos guion <slug>` arma la hoja de revisión del guion y dice qué falta; el video no se arma si falta algo. `voz` y `video` no entran al `modelo.json` ni a la ficha.

## Filtros

Cada vez que se prueba la ficha impresa se agrega una entrada, también si no pasa. El filtro 1 es Gabriel atando cada paso con cuerda real.

| Campo | Qué es |
|---|---|
| `filtro` | 1. |
| `fecha` | Día de la prueba, como `2026-11-07`. |
| `resultado` | `aprobado` o `no aprobado`. |
| `ficha` | Opcional. El commit de la ficha que se probó, para saber si un cambio posterior obliga a repetir la prueba. |

De quien prueba no se guarda nada más: un campo `nombre`, `rol` o `codigo` es un campo desconocido. El filtro 2, en que alguien que nunca había hecho el nudo lo ataba solo con la ficha, se eliminó el 30 de noviembre de 2026 (v2).

## Estado

Cada nudo avanza así: `borrador → modelado → cuerda-ok → publicado`. El estado lo escribe quien trabaja el nudo, y `python -m nudos estado` y las pruebas comprueban que no diga más de lo que muestran los hechos. Cada estado pide lo del anterior y algo más:

| Estado | Qué tiene el nudo |
|---|---|
| `borrador` | La especificación. Es el estado de un borrador recién escrito y el de una especificación sin `estado`. Pasa a `modelado` cuando Gabriel revisa el borrador, y `python -m nudos estado` lo dice cuando ya tiene todo el texto. |
| `modelado` | Construye todos sus pasos sin fallas y tiene lo que la ficha necesita de la especificación: `usos`, `materiales`, `verificacion`, `precauciones`, `alternativas` y `error`. |
| `cuerda-ok` | El último filtro 1 registrado está aprobado. |
| `publicado` | Está en `publicados.txt`, así que su visor está en el sitio. |

- Vale el último registro del filtro 1: si la prueba no pasa, se corrige la ficha y se repite.
- Estar en `publicados.txt` no basta para estar en `publicado`: hace falta el filtro 1 de la ficha que está en el sitio.
- Los 36 nudos de la edición 1 están en `config/edicion-1.yaml`, por tanda, con el slug que tiene o tendrá su especificación. Cada especificación de `specs/` tiene que estar en esa lista.

`python -m nudos estado` muestra los 36 nudos con su estado y lo que les falta para el siguiente. Falla si algún nudo dice un estado que no tiene. Que el nudo construya sin fallas no lo comprueba esa orden, porque construir todos tarda minutos: lo comprueban las pruebas (`tests/test_estado.py`).

## Qué se comprueba al construir

1. La especificación cumple este formato.
2. **Consistencia entre pasos:** cada cruce conserva su encima/debajo en todos los pasos donde aparece. Así se detecta un cruce invertido en un solo paso.
3. En cada paso, después de relajar la cuerda:
   - la secuencia de cruces es la declarada; con varias cuerdas, además, cada pasada cae en la cuerda donde se declaró;
   - ningún tramo queda a menos de 0,97 diámetros de otro; con varias cuerdas, a menos de 0,97 veces la suma de los radios de los dos tramos, que es la distancia a la que se tocan;
   - el radio de curvatura no baja de 0,9 diámetros, medidos en los diámetros de cada cuerda;
   - la cuerda no se estira más de 2 %.
   - con un anfitrión, la cuerda no entra en él más de 0,05 diámetros.
4. Un cruce con la misma etiqueta no aparece a más de 2,5 diámetros de donde estaba en el paso anterior. Es una heurística para detectar una etiqueta reutilizada para otro cruce.
5. El error común y el nudo terminado por detrás se construyen como un paso más y cumplen los mismos límites. Además:
   - la secuencia del error, después de relajar, difiere de la del paso correcto exactamente en los cruces de `invierte`; en un nudo de plantilla, es la que la plantilla escribe para la variante;
   - la secuencia del nudo por detrás es la del último paso con todos los cruces al revés. El amarre volteado con sus palos no se construye otra vez: es un giro rígido del último paso.
6. En un anillo, cada cruce gira hacia el mismo lado que en el paso anterior. Con los senos de adentro abajo saldría el nudo en espejo, que tiene la misma secuencia y cumple los demás límites.
7. El nudo terminado apretado, por delante y por detrás, tiene la secuencia del último paso (por detrás, invertida) y cumple los mismos límites. Lo garantiza cómo se elige: entre las rondas que los cumplen (ver «El nudo apretado»). El de un anillo que da vueltas a otra cuerda no se elige: se comprueba, y sus fallas son del nudo.

**Dónde se buscan los cruces.** Sobre la mesa, en la proyección vista desde arriba: encima es lo más alto. En el adujado también, aunque la aduja sea de varias capas: la plantilla la traza como una banda plana. Con el destorcedor y la estaca también, porque la cuerda no sale de la mesa. Con varias cuerdas, se buscan dentro de cada una y entre ellas, nunca en el salto entre el final de una cuerda y el comienzo de la siguiente. Sobre el poste, en su superficie desenrollada (x y el arco alrededor del eje, comparando cada par en la vuelta más cercana): encima es lo más lejos del eje. Sobre el cabo, igual, en la superficie desenrollada del cilindro. Sobre el tablón, igual, en su superficie desenrollada (x y el largo a lo largo del contorno), donde encima es lo más lejos de la superficie del tablón. Un tramo cuenta como «sobre el poste» si sale de un segmento sobre el poste. Los cruces entre un tramo del poste y uno de la mesa no se buscan; ahí solo se comprueba la separación. Sobre la cornamusa se buscan todos desde arriba (ver «Anfitrión»). Sobre el barril hay tres zonas: el costado, en su superficie desenrollada (la altura y el arco alrededor del eje), donde encima es lo más lejos de su superficie, y la tapa y la mesa, cada una desde arriba. Entre una zona y otra, y donde la cuerda rodea un borde, no se buscan.

Sobre los palos paralelos hay una zona por palo, otra por cada hueco entre dos palos, los costados de los ahorcados y la mesa. En cada palo los cruces se buscan en su superficie desenrollada, como en el poste: ahí van los ballestrinques y los arcos de las vueltas. En cada hueco, en la superficie de un cilindro acostado a lo largo de y, con el eje en el medio de las vueltas (x = 0) a la altura de los ejes de los palos, como la cintura de la cruz acostada: ahí van las rectas de las vueltas que pasan de un palo al otro por encima y por debajo del hueco, y las partes de los ahorcados que pasan sobre y bajo ellas. Encima es lo más lejos del eje. Donde los ahorcados bajan por el hueco, uno junto a otro a lo largo de x, no se buscan cruces: es una zona sin mapa, y ahí solo se comprueba la separación.

En el puño de mono, sin anfitrión, hay tres zonas. Las vueltas se buscan en el puño desenrollado: cada punto se mira desde el centro del puño, y su dirección se proyecta desde la esquina opuesta al polo (proyección estereográfica). El polo va por dos esquinas opuestas del puño por donde no pasa nada, así que el mapa no tiene costura. Encima es lo más lejos del centro. El nudo simple, dentro del puño, se busca mirándolo desde su cara de arriba, y la mesa, desde arriba, como siempre. Lo que va de una zona a otra, como el chicote que entra al centro o lo que sale del puño y cae, no entra en ningún mapa. Cada cruce de las vueltas guarda su lugar en la cara del puño más cercana, en diámetros, y los del nudo simple, en el marco del nudo, así que un cruce queda en el mismo lugar en los dedos y con el puño apretado.

En un anillo se buscan en su superficie desenrollada, la de un cilindro parado con el eje en x = y = 0 (la altura y el arco alrededor), donde encima es lo más lejos del eje. Cada uno guarda su lugar en el plano del paso anterior: así se ve si alguno se corrió de donde estaba, como entre dos pasos cualquiera.

**Lo que no se comprueba es si la secuencia corresponde al nudo correcto.** Un cruce mal leído que se repite igual en todos los pasos pasa todas las pruebas. Para eso está el filtro 1: atar cada paso con cuerda real antes de publicar.

## Versiones

Este es el formato v2. La versión 1 se congeló el 11 de noviembre de 2026, en el Punto de control B del plan, con los cuatro nudos publicados del piloto: el as de guía, el ballestrinque, la vuelta de escota y el amarre cuadrado. Desde entonces cambia solo de dos maneras:

- **Un cambio compatible** agrega algo que ninguna especificación usa todavía: un tipo de anfitrión, una plantilla, una variante de error, un campo opcional o un valor nuevo de un campo. Toda especificación anterior se carga igual y da el mismo `modelo.json`, byte a byte. No lleva migración: la versión sube a 1.1, 1.2…, y el cambio se anota abajo, en el registro.
- **Un cambio incompatible** cambia algo que ya existe: el nombre, los valores, las unidades o el significado de un campo. También lo es quitar algo o volver obligatorio un campo opcional. La versión sube a 2, y el cambio lleva un script de migración en `scripts/` que reescribe todas las especificaciones de `specs/` en el mismo commit. Después de migrar, los nudos publicados dan el mismo `modelo.json`, byte a byte.

Las especificaciones no llevan número de versión: todas viven en este repositorio y se migran juntas.

El formato es lo que se escribe en la especificación. Cómo se construye el nudo a partir de ella puede mejorar sin cambiar la versión, como las mejoras del render (T7b) o el nudo apretado (T7c). Pero si cambian los pasos de un nudo publicado, es decir, su cuerda o sus cruces, su filtro 1 ya no vale y hay que repetirlo.

### Lo que se agregará

Son cambios compatibles que ya se conocen:

- Los anfitriones que faltan (argolla, cuerda anfitriona), con el primer nudo que los use.
- Varias cuerdas sobre un anfitrión, y cruces entre un tramo sobre un anfitrión y uno sobre la mesa.
- Nudos que se voltean sobre la mesa: voltear invierte todos los cruces, y hoy eso obligaría a usar etiquetas nuevas.

Fuera del formato, la hoja de revisión (`python -m nudos hoja` y `revision`) dibuja la cuerda y el anfitrión: el destorcedor en gris; la estaca, el poste, la cruz, los palos paralelos y el tablón color madera, el barril amarillo, y el cabo color crema. El poste, los palos, el cabo y el tablón se cortan en el encuadre, más un margen. Del tablón dibuja además, en `revision`, el nudo apretado volteado con él, que muestra la cara de abajo. El anillo va en su propio encuadre, y además por detrás y desenrollado, visto desde fuera, con cada cruce. Del cabo del refuerzo dibuja además su superficie desenrollada, con cada cruce, del barril, su costado desenrollado, del adujado, la aduja vista desde abajo, y del puño de mono, el puño desenrollado mirado desde su centro. La vista inclinada se centra a la altura de la cuerda, la misma en todos los pasos, para que un nudo sobre el poste no salga del cuadro.

### Registro

- **v1** (11 de noviembre de 2026; Gabriel lo aprobó en el Punto de control B, con la cabeza de turco provisional): el formato de los cuatro nudos del piloto. Desde v0, que era el del as de guía en T1, se agregaron el error común y el nudo terminado (T3), el texto de la ficha y `filtros` (T4), el anfitrión y el poste (T5), las varias cuerdas (T6), `alternativas` y `precauciones` (T6b), y la cruz, las plantillas, `hasta` y el error con `variante` y `otros` (T7).
- **v1.1** (11 de noviembre de 2026): el campo `estado` (T10). Es un cambio compatible: sin él, una especificación está en `borrador`.
- **v1.2** (12 de noviembre de 2026): el campo `dos_firmes`, para un nudo en medio de la cuerda, como la mariposa alpina (fase 4, tanda 1). Es un cambio compatible: sin él, la cuerda termina en un chicote, como antes, y los nudos publicados dan el mismo `modelo.json` y las mismas imágenes.
- **v1.3** (14 de noviembre de 2026): el anfitrión `destorcedor`, un cilindro corto parado sobre la mesa, para el nudo aguja (fase 4, tanda 2). Es un cambio compatible: ninguna especificación anterior lo usa, y los nudos publicados dan el mismo `modelo.json` y las mismas imágenes.
- **v1.4** (15 de noviembre de 2026): el anfitrión `estaca`, el mismo cilindro parado que el destorcedor, de madera y más alto, para el tensor ajustable (fase 4, tanda 3). Es un cambio compatible: ninguna especificación anterior lo usa, y los nudos publicados dan el mismo `modelo.json` y las mismas imágenes.
- **v1.5** (16 de noviembre de 2026): la plantilla `amarre-diagonal`, con sus hitos y la variante `ahorcados-por-fuera`, y con ella la cruz con dos capas de cuerda bajo el palo de abajo (fase 4, tanda 4). Es un cambio compatible: ninguna especificación anterior la usa, y los nudos publicados dan el mismo `modelo.json` y las mismas imágenes.
- **v1.6** (16 de noviembre de 2026; entró a `main` el 17, después del amarre diagonal): el anfitrión `palos`, dos o tres palos paralelos, y las plantillas `amarre-redondo` y `amarre-tripode`, con la variante `sin-ahorcados` (fase 4, tanda 4). Es un cambio compatible: ninguna especificación anterior los usa, y los nudos publicados dan el mismo `modelo.json` y las mismas imágenes.
- **v1.7** (17 de noviembre de 2026; entró a `main` después de los palos paralelos): el anfitrión `cabo` y la plantilla `refuerzo-de-cabo`, con su variante de error `por-fuera-del-seno`, para el refuerzo de cabo (fase 4, tanda 4). Es un cambio compatible: ninguna especificación anterior lo usa, y los nudos publicados dan el mismo `modelo.json` y las mismas imágenes. Si otro anfitrión de la tanda 4 entra antes, este pasa a ser el número siguiente.
- **v1.8** (17 de noviembre de 2026): la plantilla `adujado`, la primera sin anfitrión, con su variante de error `sin-alternar`, para el adujado (fase 4, tanda 4). Una plantilla puede ir sin anfitrión (`ANFITRION = None`), libre sobre la mesa. Es un cambio compatible: ninguna especificación anterior la usa, y los nudos publicados dan el mismo `modelo.json` y las mismas imágenes.
- **v1.9** (17 de noviembre de 2026; entró a `main` después del adujado): la plantilla `puno-de-mono`, con su variante de error `tercero-por-fuera`, para el puño de mono (fase 4, tanda 4). Es un cambio compatible: ninguna especificación anterior la usa, y los nudos publicados dan el mismo `modelo.json` y las mismas imágenes.
- **v1.10** (23 de noviembre de 2026): `dos_firmes` en una cuerda de un nudo de varias, para el cordino del prusik, que no lleva «Chicote» en el tramo que va al pescador doble. Es un cambio compatible: sin él, todo sigue igual, y los demás nudos dan el mismo `modelo.json` y las mismas imágenes.
- **v1.14** (27 de noviembre de 2026; Gabriel la aprobó el 28 nov, con el diseño de T22a): `voz` en cada paso, en el error y en cada uno de `otros`, `falla` en el error y en cada uno de `otros` (28 nov), y el bloque `video`, con lo que dice la voz en el video (T22). Pasó ahí el guion hablado de los pilotos, que estaba en `config/guion/`. Es un cambio compatible: son campos opcionales que no entran al `modelo.json`, así que todos los nudos dan el mismo `modelo.json` y las mismas imágenes.
- **v1.15** (28 de noviembre de 2026; Gabriel la aprobó con el diseño de T21e): `uso` en el error y en cada uno de `otros`, y `cambio` en los de `otros`, para que el motor anime la falla (T21e). Es un cambio compatible: son campos opcionales que no entran al `modelo.json`.
- **v1.16** (29 de noviembre de 2026; Gabriel la aprobó con el diseño de «En la práctica» con más presencia): `video.aplicacion.voz` puede ser la lista de las ideas que dice la voz, cada una con `idea` y `dice`. Y, de T21e y el amarre flojo: `error.terminado`; los usos `empujar`, `levantar-de-una-punta` y `ninguno`; `variante` en cada uno de `otros`, y la variante `floja` de los cuatro amarres. `empujar` reemplaza a `empujar-el-palo` y `correr-el-palo`, que ninguna especificación llegó a usar. Es un cambio compatible: un texto solo se carga igual, y ninguno de estos campos entra al `modelo.json`. El de un amarre cambia porque cambia su error, no por el formato.
- **v1.17** (30 de noviembre de 2026, con el diseño del código de T8): `anillo` en el último paso, que enrolla el anterior en un anillo parado, y `apretar` en `terminado`, para la cabeza de turco. Es un cambio compatible: ninguna especificación anterior los usa, y los demás nudos dan el mismo `modelo.json` y las mismas imágenes.
- **v2** (30 de noviembre de 2026): se elimina el filtro 2 («Mejor eliminemos del todo el filtro 2 del proyecto», Gabriel): el valor 2 de `filtro`, sus campos `rol` y `codigo` y el estado `novato-ok`. Es un cambio incompatible, con su migración en `scripts/migrar_v2.py`. Ninguno de esos campos entra al `modelo.json`, así que los nudos dan el mismo. Los nudos con el filtro 1 y su visor en el sitio pasan a `publicado`, menos la cabeza de turco, que gana el anillo y repite el filtro 1.
- **v2.1** (21 de diciembre de 2026; Gabriel la aprobó para el ocho doble): `video.intermedias`, las posiciones por las que pasa la cuerda del video entre dos pasos. Es un cambio compatible: es un campo opcional que no entra al `modelo.json` ni a la ficha, y sin él, el video se ata igual que antes.
- **v2.2** (21 de diciembre de 2026; Gabriel aprobó la ficha del prusik que los usa): `giro`, y `numeros` y `flecha` en cada paso. Es un cambio compatible: son campos opcionales que no entran al `modelo.json`, y sin ellos las imágenes son las mismas.
- **v2.3** (22 de diciembre de 2026; Gabriel la aprobó con la ficha corregida del prusik: «Apruebo la ficha»): `resaltar` puede ser una lista de dos tramos. Es un cambio compatible: con un tramo, todo sigue igual, y los demás nudos dan el mismo `modelo.json` y las mismas imágenes.
- **Las formas de los otros errores** (23 de diciembre de 2026): los archivos de `specs/otros/`, aparte de la especificación, que no cambia de versión. Pueden llevar `error`, para mirar el principal de otra manera si va quieto.
- **El borrado de lo provisional** (30 de noviembre de 2026): salen la plantilla `cabeza-de-turco`, con su variante `empieza-por-encima`, y el anfitrión `tubo`, que nunca entraron a v1 y que ninguna especificación usa: la cabeza de turco se ata plana y termina en un anillo (v1.17). No lleva migración.
- **v1.13** (23 de noviembre de 2026): el anfitrión `barril`, una cubeta parada con los bordes redondeados, y sus segmentos `{barril: …}` por el costado y `{tapa: …}` por la tapa, para la eslinga de barril (fase 4, tanda 5). Es un cambio compatible.
- **v1.12** (23 de noviembre de 2026): el anfitrión `cornamusa`, una barra con dos cuernos sobre un pie, y sus segmentos `{cornamusa: …}`, para la vuelta de cornamusa (fase 4, tanda 5). Es un cambio compatible.
- **v1.11** (23 de noviembre de 2026): el anfitrión `tablon`, una tabla con los cantos redondeados, y sus segmentos `{tablon: …}`, para la eslinga de andamio (fase 4, tanda 5). Es un cambio compatible: ninguna especificación anterior lo usa, y los nudos hechos dan el mismo `modelo.json` y las mismas imágenes.
