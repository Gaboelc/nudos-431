# Historial: Libro de nudos del Grupo 431

Lo que ya se hizo, con sus diseños, decisiones, fechas, ramas y commits. Salió de `tasks/plan.md` y de `tasks/todo.md` el 22 de noviembre de 2026, sin cambios en el texto, para que las sesiones no lo lean entero en cada arranque. No hace falta leerlo: cuando una tarea nueva se parece a una cerrada (por ejemplo, una plantilla o un anfitrión nuevos), busca aquí su bloque con `grep` y lee solo ese.

Las secciones siguen el orden del plan: las fases 1 a 3, tarea por tarea; las tandas 1 a 4 de la fase 4, y al final la lista de tareas tal como estaba ese día.

## Del plan

### Fase 1: primer corte vertical, el as de guía de principio a fin

#### T1: Repositorio y especificación v0 con el as de guía

**Descripción:** crear la estructura del repositorio y portar a un paquete el generador libre del prototipo. Definir la especificación v0 con el as de guía: metadatos, cuerda, pasos (trazado y secuencia de cruces) y tramos resaltados.

**Criterios de aceptación:**
- [ ] `specs/as-de-guia.yaml` describe los 7 pasos, y `construir` genera sus 7 líneas centrales relajadas.
- [ ] En cada paso, la secuencia de cruces después de relajar coincide con la especificación y se cumplen los límites de separación, curvatura y estiramiento.
- [ ] Una copia de la especificación con un cruce invertido en un solo paso hace fallar la prueba de consistencia entre pasos. Ninguna prueba automática detecta un error que se repite igual en todos los pasos: para eso está el filtro 1.

**Verificación:**
- [ ] `pytest -k as_de_guia`
- [ ] `python -m nudos construir as-de-guia`
- [ ] Manual: la hoja de vista superior coincide con la del prototipo.

**Dependencias:** D5

**Archivos:** `specs/as-de-guia.yaml`, `nudos/spec.py`, `nudos/cruces.py`, `nudos/libre.py`, `tests/test_as_de_guia.py`

**Tamaño:** M. La mayor parte es código portado del prototipo.

#### T2: Escena 3D compartida y visor publicado

**Descripción:** separar la escena three.js del prototipo en un módulo único con la cuerda trenzada, el resaltado, el remate, las luces y el encuadre. Generar desde la especificación el visor del as de guía y publicarlo en su URL permanente.

**Criterios de aceptación:**
- [ ] El visor en `<base>/as-de-guia/` muestra los 7 pasos, con vista superior y 3D, y funciona en el celular.
- [ ] El sitio construido no contiene ninguna imagen de las fuentes.
- [ ] `publicados.txt` incluye el slug, y una prueba falla si su página no está en el sitio.

**Verificación:**
- [ ] `pytest tests/test_sitio.py`
- [ ] `python -m nudos sitio`
- [ ] Manual: abrir la URL en el celular.

**Dependencias:** T1, D4

**Archivos:** `render/escena.js`, `sitio/plantilla.html`, `sitio/visor.js`, `sitio/visor.css`, `sitio/vendor/`, `nudos/exportar.py`, `scripts/publicar.sh`, `publicados.txt`, `tests/test_sitio.py`

**Tamaño:** M

#### Punto de control 1: después de T1 y T2

- [ ] La especificación reproduce el prototipo.
- [ ] El visor está en su URL permanente.

#### T3: Imágenes de impresión, error común y vistas finales

**Descripción:** generar con Chrome sin interfaz las imágenes de cada paso a 300 ppp, desde la escena compartida. Agregar a la especificación el error común, que declara qué cruces se invierten y en qué paso, y las dos vistas del nudo terminado.

**Criterios de aceptación:**
- [ ] Para el as de guía se generan, a 300 ppp en su tamaño impreso:
  - Los 7 pasos.
  - El error (la gaza pequeña al revés) junto al paso correcto.
  - Las 2 vistas finales.
- [ ] La secuencia de cruces del error difiere de la correcta exactamente en los cruces declarados.
- [ ] Construir dos veces produce las mismas imágenes.

**Verificación:**
- [ ] `pytest tests/test_errores.py`
- [ ] `python -m nudos imprimir as-de-guia`
- [ ] Manual: imprimir una página de prueba en la Epson y revisar que se distinga qué tramo cruza por encima.

**Dependencias:** T2

**Archivos:** `nudos/errores.py`, `nudos/imprimir.py`, `render/escena.js`, `specs/as-de-guia.yaml`, `tests/test_errores.py`

**Tamaño:** M

#### T4: Ficha impresa del as de guía con QR

**Descripción:** crear la plantilla HTML/CSS de la ficha con todas sus secciones, que se llena desde la especificación. Incluye un QR al visor y se exporta a PDF con Chrome en tamaño carta, como un pliego de dos páginas con margen de resorte (D2). El texto va en tuteo y es propio.

**Criterios de aceptación:**
- [ ] El PDF tiene todas las secciones de la ficha y el QR abre el visor.
- [ ] La prueba de vocabulario pasa: ningún término propio de una sección aparece en la ficha.
- [ ] El nudo pasa los dos filtros y quedan registrados en la especificación.

**Verificación:**
- [ ] `pytest tests/test_ficha.py`
- [ ] `python -m nudos ficha as-de-guia`
- [ ] Manual: imprimir la ficha, escanear el QR y hacer los filtros 1 y 2.

**Dependencias:** T3, D1, D2

**Archivos:** `libro/ficha.html`, `libro/ficha.css`, `nudos/ficha.py`, `config/terminos_seccion.txt`, `tests/test_ficha.py`

**Tamaño:** M

#### Punto de control A: después de T3 y T4

- [ ] Toda la suite pasa y el proyecto se construye desde un clon limpio.
- [ ] La ficha impresa del as de guía pasó los dos filtros. Si el filtro 2 falla, se corrige la ficha antes de seguir: es la señal más importante del proyecto.
- [ ] Decidir si la impresión se queda con three.js o pasa a Blender, según cómo se ve la página impresa.
- [ ] Revisar contigo el diseño de la ficha y el formato de especificación.

**Resultado (9 de noviembre de 2026):** la impresión se queda con three.js: la prueba impresa y los dos filtros pasaron con esas imágenes, y el visor y la ficha salen de la misma escena. La ficha se queda como está, incluido el espacio libre al final de la página derecha. Cómo caben los nudos de más de 6 pasos se decide en T7, con el amarre cuadrado.

#### Lo que se reutilizó del prototipo

El prototipo del as de guía se portó completo y la carpeta `prototipo/` se borró al cerrar T3. Sigue en el historial de git:

- **`knot.py`:** el generador libre (trazado, cruces, elevación a 3D, relajación y validación). Pasó a `nudos/` en T1.
- **`render.py`:** el render de verificación en numpy. Pasó a `nudos/hoja.py` en T1.
- **`viewer.template.html` y `build_viewer.py`:** la escena three.js y el visor. Pasaron a `render/escena.js` y `sitio/` en T2.
- **`shoot.py`:** el render con Chrome sin interfaz. Pasó a `nudos/imprimir.py` en T3.

### Fase 2: piloto por tipo de nudo

#### T5: Objeto anfitrión con el ballestrinque sobre poste

**Descripción:** agregar a la especificación objetos anfitriones rígidos: poste, argolla, estaca, tablón, barril, cornamusa y cuerda anfitriona. Agregar a la relajación las colisiones contra ellos. Las vueltas se describen en coordenadas del anfitrión: posición a lo largo, ángulo y capa. Los cruces se verifican sobre la superficie desenrollada del anfitrión, no en la proyección.

**Criterios de aceptación:**
- [ ] El ballestrinque sobre un poste se construye en todos sus pasos sin que la cuerda atraviese el poste.
- [ ] Los cruces sobre el poste coinciden con la especificación.
- [ ] El nudo pasa los dos filtros.

**Verificación:**
- [ ] `pytest -k ballestrinque`
- [ ] `python -m nudos construir ballestrinque`
- [ ] Manual: filtros 1 y 2.

**Dependencias:** T4

**Archivos:** `nudos/anfitrion.py`, `nudos/libre.py`, `render/escena.js`, `specs/ballestrinque.yaml`, `tests/test_ballestrinque.py`

**Tamaño:** M. Es el mayor riesgo técnico del proyecto, por eso va primero en la fase.

**Cómo se hizo (9 de noviembre de 2026):** se implementó solo el poste. La argolla, la estaca, el tablón, el barril, la cornamusa y la cuerda anfitriona se agregan con el primer nudo que los necesite, para no dejar código sin un nudo que lo pruebe. Sobre el poste los puntos van como [x, ángulo], sin capa: qué tramo queda encima lo decide la secuencia, igual que en la mesa, y así el error común funciona sin cambios. Cerca del poste la cuerda se relaja sin gravedad ni suavizado, como si estuviera algo tensa, y con más correcciones de largo. El nudo terminado sobre un anfitrión no se voltea: se mira desde el otro lado (vista «detras»). Se usó el método con el chicote, que sirve en cualquier poste y es el que empieza los amarres.

#### T6: Dos cuerdas con la vuelta de escota

**Descripción:** permitir varias cuerdas por nudo, cada una con su grosor y su color según el rol. La vuelta de escota une cuerdas de distinto grosor. Los cruces entre cuerdas entran en la misma secuencia de cruces.

**Criterios de aceptación:**
- [ ] Dos cuerdas de distinto grosor y color se construyen y se ven bien en el visor y en la impresión.
- [ ] La secuencia de cruces es correcta en cada paso, y la separación usa la suma de los radios.
- [ ] El nudo pasa los dos filtros (el filtro 2, cuando se retome).

**Verificación:**
- [ ] `pytest -k vuelta_de_escota`
- [ ] `python -m nudos construir vuelta-de-escota`
- [ ] Manual: filtros 1 y 2.

**Dependencias:** T4. Puede hacerse en paralelo con T5.

**Archivos:** `nudos/spec.py`, `nudos/libre.py`, `nudos/cruces.py`, `specs/vuelta-de-escota.yaml`, `tests/test_vuelta_de_escota.py`

**Tamaño:** M

**Diseño (9 de noviembre de 2026, antes de implementar).** Referencia: `entradas/vuelta-de-escota/`, 7 imágenes. La cuerda gruesa forma un seno; la delgada sube por el seno, rodea por detrás sus dos ramas y se mete por debajo de sí misma.
- **Formato:** `cuerdas` es una lista con `nombre`, `grosor` (diámetro relativo a la cuerda de siempre, que mide 1) y `color`. Con más de una cuerda, `trazado` y `secuencia` de cada paso pasan a ser mapas por cuerda: `trazado: {gruesa: [...], delgada: [...]}`. Cada secuencia recorre su cuerda desde su firme; cada etiqueta aparece dos veces en total, una con O y otra con U, en la misma cuerda o en las dos. Un nudo de una sola cuerda se sigue escribiendo como hasta ahora.
- **Geometría:** las cuerdas se concatenan en una sola polilínea con cortes entre ellas, y cada punto lleva su cuerda y su radio. Ningún segmento, largo, suavizado ni salto de vecinos cruza un corte. Las colisiones y la separación usan la suma de los radios; el apoyo en la mesa, el radio de cada punto; la curvatura y el estiramiento se miden por cuerda, en sus diámetros. Los cruces se buscan con los segmentos válidos (`_cruces_2d`, que hoy está en `nudos/anfitrion.py`, pasa a `nudos/cruces.py`). Los primeros puntos de cada cuerda quedan fijos.
- **Color:** la gruesa en el azul de siempre y la delgada en un color claro (crema, con trazador rojo). En gris, el rojo de Animated Knots se confundiría con el azul; crema, ámbar y azul quedan claro, medio y oscuro.
- **Escena e impresión:** `datos_escena` lleva una lista de cuerdas por paso, cada una con sus puntos, radio, color y tramo resaltado; los nudos de una cuerda se exportan igual que ahora. Nombres en la imagen: el nombre de cada cuerda junto a su firme y «Chicote» solo en la que se mueve. Hay que revisar la hoja de revisión (`nudos/hoja.py`) y la ficha.
- **Riesgo:** los nudos de una cuerda tienen que seguir dando exactamente las mismas imágenes (comprobado píxel por píxel contra el as de guía y el ballestrinque).

**Cómo se hizo (9 de noviembre de 2026):** se implementó el diseño tal cual, con estos detalles que salieron al hacerlo.
- Todas las cuerdas comparten el mismo paso de muestreo, así que la posición a lo largo de la polilínea es índice × paso. Cada pasada tiene que caer en la cuerda donde se declaró, y las fallas escriben la secuencia de cada cuerda.
- Con varias cuerdas se corrige el largo 12 veces por vuelta, no 4: una gruesa empuja hacia arriba a la delgada que pasa encima, y la delgada se estiraba hasta su firme.
- Una cuerda gruesa que sube sobre otra lo hace en un largo proporcional a su grosor. Con grosor 1 el cálculo es el de siempre.
- Una gruesa que cruza en ángulo recto por encima de una delgada se apoya sobre ella con un radio igual a la suma de los radios (1,25 con grosores 1,5 y 1), que es 0,83 de su diámetro y no pasa la prueba de curvatura. No se cambió la prueba: en la vuelta de escota, la delgada cruza a la gruesa en diagonal en todos esos cruces, también los que quedan al revés en la vista de detrás. Está en `docs/formato-spec.md`.
- La vuelta de escota tiene 4 pasos, con la gruesa de grosor 1,5. El error común es el chicote por encima de sí misma (cruce 6). En el modelo, la delgada pasa por debajo de sí misma justo después de cruzar la rama del chicote de la gruesa, no dentro del seno: es el mismo nudo, porque esa rama queda debajo de las dos pasadas de la delgada.
- Esta computadora no tiene Chrome. Las comparaciones píxel por píxel (38 imágenes, antes y después del cambio) y las pruebas que dibujan se hicieron con Edge, poniendo `NUDOS_CHROME` en la ruta de `msedge.exe`. Las imágenes de un mismo navegador salen idénticas; entre Chrome y Edge pueden cambiar un poco.

#### T6b: Alternativas y precauciones en la página y la ficha

**Descripción:** pedido de Gabriel el 9 de noviembre de 2026. El visor y la ficha impresa muestran, además de los pasos, los detalles del nudo: para qué sirve, qué otros nudos convienen en su lugar y cuándo, y los cuidados y peligros de usarlo. Los `info.txt` de `entradas/` traen esos datos, pero son texto de Animated Knots: se usan como entrada y el texto del libro es propio, como el resto de la ficha.

**Criterios de aceptación:**
- [ ] La especificación lleva `alternativas` (otro nudo y cuándo conviene) y `precauciones` (cuidados y peligros), con texto propio. Sin ellos, la ficha no se genera.
- [ ] El visor muestra para qué sirve, también se llama, alternativas, precauciones y seguridad, debajo de los pasos.
- [ ] La ficha los muestra en la página 2 y sigue cabiendo en el pliego, en los tres nudos.
- [ ] Gabriel revisa el texto de cada nudo.

**Verificación:**
- [ ] `pytest`
- [ ] `python -m nudos ficha <slug>` para los tres nudos
- [ ] Manual: el visor en el celular y las fichas impresas.

**Dependencias:** T4. Va antes del Punto de control B, porque agrega campos al formato.

**Archivos:** `nudos/spec.py`, `nudos/ficha.py`, `libro/ficha.html`, `libro/ficha.css`, `nudos/exportar.py`, `sitio/plantilla.html`, `sitio/visor.css`, `specs/*.yaml`, `docs/formato-spec.md`, `tests/`

**Tamaño:** S

#### Punto de control 2: después de T5 y T6

- [x] El anfitrión y las dos cuerdas funcionan.
- [x] Si el anfitrión no da resultados confiables, los enganches de la tanda 3 pasan a plantillas y se replanifica la fase 4. No hizo falta.

**Aprobado por Gabriel el 9 de noviembre de 2026.** El ballestrinque sobre el poste y la vuelta de escota con dos cuerdas pasaron el filtro 1 con cuerda real, siguiendo la ficha impresa. Los enganches de la tanda 3 siguen con el anfitrión, y la fase 4 no se replanifica. Las revisiones de texto de T5, T6 y T6b siguen pendientes, pero no bloquean este punto.

#### T7: Plantilla del amarre cuadrado

**Descripción:** crear una plantilla que genere los pasos del amarre cuadrado a partir de medidas: diámetro de los postes, número de vueltas, número de ahorcados y los ballestrinques de inicio y de cierre.

**Criterios de aceptación:**
- [ ] Cambiar un parámetro, por ejemplo de 3 a 4 vueltas, regenera todos los pasos sin editar nada a mano.
- [ ] La cuerda no atraviesa los postes ni otras vueltas.
- [ ] El amarre pasa los dos filtros.

**Verificación:**
- [ ] `pytest -k amarre_cuadrado`
- [ ] `python -m nudos construir amarre-cuadrado`
- [ ] Manual: filtros 1 y 2.

**Dependencias:** T5

**Archivos:** `nudos/plantillas/amarre.py`, `specs/amarre-cuadrado.yaml`, `tests/test_amarre_cuadrado.py`, `render/escena.js`

**Tamaño:** M

**Diseño (9 de noviembre de 2026, antes de implementar; Gabriel lo aprobó el mismo día con las respuestas del final).** Referencias: `entradas/amarre-cuadrado/` (18 imágenes) y la página 27 del manual de la Tropa. Las dos usan el mismo método, que es el que sigue la plantilla.
- **Método:**
  - Empieza con un ballestrinque en el palo de abajo, del lado de quien ata y pegado al palo de arriba.
  - Siguen las vueltas alrededor de los dos palos. Cada una pasa por encima del palo de arriba, a los dos lados del de abajo, y por debajo del palo de abajo, a los dos lados del de arriba. Cada vuelta nueva va por dentro de la anterior sobre el palo de arriba y por fuera sobre el de abajo. Así, entre los palos, las vueltas quedan una junto a otra y no unas encima de otras.
  - Después vienen los ahorcados: vueltas entre los dos palos, por debajo del de arriba y por encima del de abajo, que rodean las vueltas por fuera y las aprietan.
  - Termina con un ballestrinque en el palo de arriba.
- **Los dos palos:** son un anfitrión nuevo, `tipo: cruz`, con `radio` (el mismo para los dos, en diámetros de cuerda) y `largo` (el de cada palo).
  - Están sobre la mesa y se cruzan en ángulo recto en x = y = 0. El de abajo va a lo largo de y, hacia el fondo de la mesa. Se apoya en la cuerda que pasa por debajo, así que su eje queda a la altura radio + 1, como el poste de T5. El de arriba va a lo largo de x y se apoya sobre el de abajo.
  - Propuesta: radio 2,5, que es un palo de 4 cm con una cuerda de 8 mm.
  - El ángulo queda fijo en 90°. El amarre diagonal agregará `angulo` cuando llegue. El poste de T5 no cambia.
- **Formato:** un nudo de plantilla no lleva `segmentos`, `trazado` ni `secuencia`. Lleva `plantilla` con sus medidas, y cada paso dice con `hasta` hasta dónde llega:

  ```yaml
  anfitrion: {tipo: cruz, radio: 2.5, largo: 40}
  plantilla:
    tipo: amarre-cuadrado
    vueltas: 3                              # alrededor de los dos palos
    ahorcados: 3                            # entre los palos
    inicio: {poste: abajo, lado: delante}   # ballestrinque de inicio
    cierre: {poste: arriba, lado: derecha}  # ballestrinque de cierre
  pasos:
    - {titulo: Haz un ballestrinque en el palo de abajo, texto: …, hasta: inicio}
    - {titulo: Da la primera vuelta, texto: …, hasta: vuelta-1}
    - {titulo: Da las demás vueltas, texto: …, hasta: vueltas}
    - {titulo: Da el primer ahorcado, texto: …, hasta: ahorcado-1}
    - {titulo: Da los demás ahorcados, texto: …, hasta: ahorcados}
    - {titulo: Empieza el ballestrinque de cierre, texto: …, hasta: cierre-1}
    - {titulo: Termina el ballestrinque, texto: …, hasta: cierre}
  ```

  - `hasta` puede ser `inicio-1`, `inicio`, `vuelta-<n>`, `vueltas`, `ahorcado-<n>`, `ahorcados`, `cierre-1` o `cierre`. Los pasos van en ese orden y el último llega a `cierre`. Un `hasta` que no existe con esas medidas, como `vuelta-4` con 3 vueltas, es un error al cargar.
  - El tramo resaltado es lo que agrega cada paso, así que no se escribe.
  - El texto puede decir `{vueltas}` o `{ahorcados}`, que salen en letras («tres»).
  - Así, pasar de 3 a 4 vueltas es cambiar un número: los pasos, las imágenes y el texto se regeneran solos.
  - Los 3 y 3 son los del manual de la Tropa, que pide «tres o cuatro» de cada uno.
- **Geometría:** la plantilla calcula una sola vez la cuerda entera, desde el chicote corto del ballestrinque de inicio hasta el chicote del cierre.
  - Cada paso es el comienzo de esa cuerda hasta su `hasta`, más el resto, que sale del amarre hacia afuera y cae a la mesa. Así un cruce es el mismo en todos los pasos y conserva su etiqueta.
  - Cada tramo va sobre una superficie, en una capa contada en diámetros desde ella. Las vueltas van sobre la cara de arriba del palo de arriba y la de abajo del palo de abajo, a un diámetro una de otra. Entre los palos, las esquinas de las vueltas bajan de un palo al otro, una junto a otra. Los ahorcados van por fuera de las esquinas, a la altura donde se tocan los palos. Los ballestrinques van sobre su palo, como en T5.
  - Después se pasa la curva suave, se muestrea cada 0,2 diámetros y se relaja como cerca del poste: sin gravedad, porque el amarre va apretado, con choques entre tramos y sin entrar en los palos ni estirarse.
- **Cruces:** como sobre el poste, cada tramo se compara en la superficie desenrollada del cilindro donde va, y encima es lo más lejos del eje.
  - Hay tres cilindros: el palo de abajo, el de arriba y, entre los palos, uno vertical alrededor del cruce (la «cintura» del amarre). En la cintura se cruzan los ahorcados con las esquinas de las vueltas.
  - La plantilla sabe en qué zona va cada tramo. Los cruces entre zonas no se buscan; ahí se comprueba solo la separación, como entre el poste y la mesa.
  - La plantilla escribe la secuencia que corresponde al método. Cada ahorcado pasa por encima de cada vuelta en las cuatro esquinas; las vueltas no se cruzan entre sí, porque van una junto a otra; y cada ballestrinque tiene sus dos cruces. Con 3 vueltas y 3 ahorcados son 40 cruces.
  - Esa secuencia se compara con la que se mide en la cuerda relajada, igual que en los nudos libres. La consistencia entre pasos y la heurística del cruce que salta se aplican igual.
- **Que la cuerda no atraviese nada:** no entra en ninguno de los dos palos más de 0,05 diámetros, como en el poste. Ningún tramo queda a menos de 0,97 diámetros de otro, así que tampoco atraviesa otras vueltas. La curvatura (0,9) y el estiramiento (2 %) se miden como siempre.
- **Error común:** en una plantilla, el error no es un cruce invertido, sino una variante del método que la plantilla sabe construir, por ejemplo `error: {paso: 5, variante: ahorcados-por-fuera, …}`.
  - El del amarre: los ahorcados por encima del palo de arriba, en lugar de entre los palos.
  - Se construye y se comprueba como un paso más, con el mismo encuadre que el paso bien hecho.
  - `invierte` sigue siendo el error de los nudos libres.
  - Hay errores comunes que no se ven en una imagen. El del amarre es no mantener la cuerda tensa mientras se ata, y el amarre queda flojo. Para eso, `error` acepta `otros`, una lista de errores con `titulo` y `texto` y sin imagen. En la ficha y en el visor van debajo del error con imagen. Sirve para cualquier nudo; si no hay `otros`, nada cambia. La tensión también se pide en el texto de los pasos y se comprueba en la verificación: los palos no se mueven ni giran uno respecto al otro.
- **Nudo terminado:** por delante, en la vista de los pasos. Por detrás, el amarre entero, palos y cuerda, se voltea como un marco sobre la mesa. Así queda arriba el palo que estaba abajo y se ven las vueltas que pasan por debajo de él.
  - Es un giro rígido. Como los cruces se miden respecto a los palos y no a la mesa, la secuencia no cambia.
  - Sobre un poste el nudo se mira desde el otro lado. En el amarre eso mostraría la misma cara, porque la de atrás queda contra la mesa.
- **Escena:**
  - Los dos palos son cilindros de madera, como el poste.
  - Nombres: en el paso 1 van «Firme» en la parte larga y «Chicote» en el extremo corto, como en el ballestrinque. Desde el paso 2 se mueve la parte larga, y solo lleva «Chicote», en su punta.
- **Ficha:**
  - 7 pasos: 6 en la página 1 y 1 en la 2.
  - El error, junto al paso 5 bien hecho.
  - El terminado, por delante y por detrás.
  - Materiales: dos palos y una cuerda de unos 3 m (por confirmar al atarlo).
  - La hoja de revisión sigue dibujando solo la cuerda vista desde arriba.
  - Seguridad: con los amarres se arman construcciones que sí sostienen personas, así que la ficha no dice lo contrario (excepción a D1). Los cuidados, como revisar cada amarre y los palos antes de subirse a una construcción, van en `precauciones`. Gabriel los revisa con el texto de la ficha.
- **Lo que no cambia:** el generador libre y el poste. El as de guía, el ballestrinque y la vuelta de escota tienen que dar los mismos `modelo.json`, byte a byte, y las mismas imágenes, píxel por píxel. Se comprueba como en T6.
- **Riesgo:** las esquinas entre los palos. Ahí tres o cuatro vueltas bajan de un palo al otro en poco espacio, y los ahorcados pasan por fuera de ellas. Si no caben a un diámetro con estas medidas, se agranda el radio de los palos o se cambia la forma de las esquinas, mirando las imágenes. Los límites no se aflojan.
- **Lo que decidió Gabriel (9 de noviembre):**
  1. El cierre va en el palo de arriba, como en la propuesta.
  2. El ballestrinque de inicio va en un solo paso, que remite a la ficha del Ballestrinque. Son 7 pasos.
  3. El error con imagen son los ahorcados por fuera de los palos. Además va, sin imagen, no mantener la tensión mientras se ata, porque es muy común que el amarre quede flojo (`error.otros`).
  4. Los amarres sí sostienen personas: para eso son. La ficha no dice que no, y D1 queda con esa excepción.

**Cómo se hizo la geometría (9 de noviembre de 2026; las esquinas y los ahorcados, rehechos el 10):** con el diseño, salvo lo que sigue. Gabriel lo revisó en las imágenes de la escena el 10 de noviembre: aprobó el orden de las vueltas, las vueltas que delante pasan por fuera del ballestrinque y el volteo del terminado, y pidió que la cuerda no se viera rígida («en el ballestrinque la cuerda gira alrededor de la circunferencia del palo, aquí no»). Por eso se rehicieron las esquinas y los ahorcados.
- **El orden de las vueltas es el de las referencias, al revés de lo que decía el diseño.** Cada vuelta nueva va por fuera de la anterior sobre el palo de arriba y por dentro sobre el de abajo (el palo del ballestrinque de inicio), como en las fotos y la descripción de `entradas/amarre-cuadrado/`. Así la última vuelta termina por fuera, junto al palo de arriba, y de ahí sale el primer ahorcado; los ahorcados terminan en el mismo lugar y el cierre empieza ahí mismo, en el palo de arriba a la derecha, sin cruzar nada más. Al revés, la última vuelta termina delante, bajo el palo de abajo, y para llegar al cierre en el palo de arriba la cuerda tendría que pasar por encima de las esquinas de ese lado, con cruces que el método no tiene.
- **Delante, las vueltas pasan por fuera del ballestrinque de inicio.** El ballestrinque va pegado al palo de arriba, como dice el método. En las fotos las vueltas pasan por encima de él, pero dos tramos apilados sobre la misma superficie no se pueden comparar en su mapa. Por eso, delante, las vueltas pasan bajo el palo de abajo más lejos del cruce que detrás: con 3 vueltas, entre 6,6 y 8,8 diámetros, frente a 3,05 y 5,25 detrás. Visto desde arriba, el amarre queda más largo hacia quien ata. Gabriel lo aprobó en las imágenes el 10 de noviembre; la otra salida era apilar las vueltas sobre el ballestrinque y contar esos cruces.
- **El ballestrinque de inicio queda con la cruz abajo a la derecha.** Así el firme sale por el costado del palo de abajo y sube recto a la primera vuelta. Si subiera desde arriba del palo, su esquina sería tan corta que los ahorcados no la cruzarían con seguridad en el mapa de la cintura.
- **Las piezas.** La cuerda se arma con rectas, arcos alrededor de un palo en su plano de corte, curvas suaves y puntos sueltos (`nudos/plantillas/trazo.py` y `amarre.py`), y las esquinas entre dos rectas se redondean con radio 1,3. Lo que va sobre un palo, como el arco de una vuelta o el paso de un ahorcado por debajo o por encima de un palo, va en la zona de ese palo. Las esquinas de las vueltas y los ahorcados, entre los palos, van en la cintura.
- **Las esquinas** (rehechas el 10 de noviembre). Antes eran postes verticales lejos de los palos, con tramos rectos y horizontales hasta cada palo: la cuerda se veía rígida, como una jaula, sobre todo delante. Ahora cada esquina deja un palo siguiendo su arco y llega al otro igual, así que baja pegada a las caras de los dos; entre uno y otro va en una curva suave (de Hermite). Dónde deja cada palo es lo de una cuerda tensa: cada punto es la tangente desde el otro.
  - Con las vueltas a 1,1 sobre los palos, las esquinas rectas de un lado quedarían a 0,78 a media altura, porque la banda que forman se angosta al girar de un palo al otro. Por eso, a media altura, cada esquina se aparta 0,4 de su vecina a lo largo de la banda (`ABRIR`), y las vueltas siguen a 1,1 sobre los palos.
  - Delante, las vueltas pasan bajo el palo de abajo por fuera del ballestrinque de inicio, así que cada esquina sube primero recta, pegada a la cara del palo de abajo, y pasa por encima del ballestrinque. Vistas desde arriba, las esquinas vecinas de delante se cruzan, y la de la vuelta anterior pasa por encima; por eso su tramo recto es un diámetro más alto que el de la siguiente (`ESCALON`). Con 3 vueltas, esos tramos llegan de 4,5 a 6,5 diámetros sobre la mesa; con 6, el más alto llega a la altura del palo de arriba.
  - Delante a la derecha, las esquinas que suben a la vuelta siguiente pasan por fuera del firme, que va pegado al cruce. Desde un poco más abajo de donde pasan, el firme va en la zona del palo de arriba, así que en la cintura solo lo cruzan los ahorcados. En la cuerda real esas vueltas pasan por fuera del firme sin cruzarlo sobre ningún palo; el método no cuenta ese paso, como antes.
- **Los ahorcados** (rehechos el 10 de noviembre) son vueltas tensas entre los palos. En cada cuadrante van por el camino más corto que deja por fuera, a 1,08, todo lo que ya está atado a su altura: las esquinas, los ahorcados anteriores, la salida de la última vuelta y el ballestrinque de inicio. Pasan bajo el palo de arriba y sobre el de abajo justo por fuera de las esquinas, cada uno 1,1 más afuera que el anterior. Su altura sube y baja suave: pasan bajo el palo de arriba cerca de su cara de abajo y sobre el de abajo cerca de su cara de arriba, y entre el primero y el último hay 0,8 de altura, así que en el mapa de la cintura no se cruzan.
- **La salida de la última vuelta** sube por la cara del palo de abajo y se aparta de él, en la zona de ese palo, sin acercarse al ballestrinque a lo largo del palo. Ya lejos del firme, pasa a la zona del palo de arriba y va a pasar bajo él, donde empieza el primer ahorcado. Así, como antes, no se mide como cruce con el firme ni con el ballestrinque.
- **Los cruces de los ballestrinques ya van separados al trazarlos.** La diagonal va un diámetro más lejos del palo donde cruza. Levantarla después, como sobre el poste, estiraba la cuerda un 3 %, porque tenía que correr alrededor del palo.
- **Sin gravedad.** La cuerda se relaja tensa y el resto de cada paso ya va trazado hasta la mesa. Si cae, tira del amarre y lo estira.
- **Resultado** (con las esquinas rehechas). Con 3 vueltas y 3 ahorcados, los 7 pasos salen sin fallas: los 40 cruces del método, separación de al menos 0,99, curvatura de al menos 1,00, estiramiento de hasta 1,3 % y penetración de 0,03 en los palos. También sin fallas con 2 y 2, 4 y 3, 3 y 4 y 6 y 6, con separación de al menos 0,99 y curvatura de al menos 0,95. Construir el amarre tarda cerca de un minuto.
- **Pendiente.** `inicio-1` es la cuerda hasta antes de la diagonal del inicio: es un comienzo de la cuerda, pero no un momento del atado, porque la cuerda empieza en el chicote y el ballestrinque se ata desde el firme. La especificación no lo usa. El error construido está en «Cómo se hizo el error y la especificación».

**Cómo se hizo la escena (10 de noviembre de 2026):** con el diseño, más estos detalles.
- **Los palos.** La escena dibuja la cruz con los datos de `Cruz.datos()`: el palo de abajo a lo largo de y y el de arriba a lo largo de x, de madera como el poste, con el alto de los dos en el encuadre. El visor y la impresión usan la misma escena.
- **Las vistas.** Los pasos y el nudo terminado, por delante y por detrás, van en la vista de los pasos (3D, desde donde se ata). Por detrás, `Cruz.voltear` gira el amarre entero, palos y cuerda, media vuelta alrededor del eje y, como una página, y lo apoya en lo que queda más abajo: el abultamiento del ballestrinque de cierre, así que el palo de arriba queda a dos diámetros de la mesa. No se relaja ni se vuelve a comprobar, porque es un giro rígido. No va en `Modelo.reverso`: la impresión lo calcula del último paso. La ficha dice «Por detrás es como lo ves si volteas los dos palos juntos como la página de un libro».
- **Los nombres.** En el paso del ballestrinque de inicio la cuerda se pasa a la escena al revés, desde la parte larga, para que «Firme» quede en ella y «Chicote» en el extremo corto. Desde la primera vuelta, el paso dice que solo lleva «Chicote» (`nombres`), en la punta de la parte larga. Los dos extremos de la cuerda llevan remate en todos los pasos, para que el extremo corto se vea igual en todos (`dos_remates`). Cuáles pasos tienen firme lo dice la plantilla (`CON_FIRME`).
- **Los errores sin imagen** (`error.otros`) van en la ficha debajo del error con imagen, como «Otro error común». El visor todavía no muestra el error común de ningún nudo, así que tampoco estos.
- **La hoja de revisión** sigue dibujando solo la cuerda, como decía el diseño.
- **El encuadre** lo pone la especificación definitiva. Sin él, la escena encuadra la cuerda de todos los pasos con sus restos, que salen unos 18 diámetros del amarre, y en los pasos el amarre se ve chico. Si con el encuadre el resto queda fuera de la imagen, el paso pierde el nombre «Chicote», que va en su punta.
- **Una ficha de prueba**, con texto de relleno y el paso 5 en lugar del error, cabe en el pliego: 6 pasos en la página 1 y, en la 2, el paso 7, el error con el otro error debajo, el terminado, la verificación, las precauciones y las alternativas, con espacio libre al final.
- **Nudos publicados:** iguales que antes, los 3 modelos byte a byte y las 49 imágenes píxel por píxel, con Edge.

**Cómo se hizo el error y la especificación (10 de noviembre de 2026):**
- **El error es una variante de la cuerda entera** (`cuerda(plantilla, cruz, variante)` en `nudos/plantillas/amarre.py`; `construir_error` en `pasos.py`). Hasta las vueltas es la misma cuerda, punto por punto. En cada ahorcado, donde el bien hecho pasa por debajo del palo de arriba, el error sube en diagonal desde un diámetro por fuera de su cara (`FUERA`), pasa por encima, por fuera de las vueltas, y baja en diagonal por la otra cara. Entre los palos y sobre el palo de abajo va como el bien hecho. Se construye y se comprueba como un paso más, hasta el `hasta` del paso 5, y resalta lo mismo que ese paso.
- **Cruza las mismas esquinas que el paso 5** (38 cruces con 3 y 3): por el lado del palo de arriba no cruza nada. Lo que sube y baja va en la zona de la cintura, y el arco sobre el palo en la del palo de arriba. Las esquinas de las vueltas llegan al palo más arriba de donde el ahorcado empieza a subir, así que cada una lo cruza una vez en el mapa de la cintura. La plantilla escribe esa secuencia para la variante y se compara con la cuerda relajada, como en los pasos.
- **Tres ajustes, para que se cumpla eso y la cuerda relaje bien:**
  1. Cada ahorcado va más bajo que el anterior, al revés que en el bien hecho. Si fuera más alto, pasaría por fuera de donde suben los anteriores y serían cruces que el método no tiene. Por eso, sobre cada esquina, los ahorcados del error pasan en el orden contrario.
  2. Sobre el palo de arriba van 1,6 diámetros más afuera cada uno, y el primero a 1,6 de la última vuelta (`SEPARA_ENCIMA`), no a 1,1.
  3. Cada uno empieza a subir 0,5 más lejos del palo que el anterior (`ABRE_FUERA`).
  Sin los dos últimos, donde un ahorcado baja del palo tiene que rodear enseguida el pie del anterior, y esa esquina quedaba con radio de 0,2 a 0,7. Al relajar, la cuerda la cortaba y lo que sobraba ondulaba la bajada, con radio 0,2. Subiendo recto junto a la cara del palo, la esquina era de 100° y pasaba lo mismo.
- **Resultado** (relajado): sin fallas con 3 y 3 (separación 0,99, curvatura 0,99, estiramiento 1,1 % y penetración 0,03), y también con 2 y 2, 4 y 3, 3 y 4 y 6 y 6. La variante también lleva el ballestrinque de cierre, aunque la especificación no lo muestra.
- **La imagen del error** va junto al paso 5 bien hecho, en la misma escena y con el mismo encuadre. Los ahorcados se ven sobre el palo de arriba, a los dos lados de las vueltas; los dos últimos, en ámbar. No lleva nombres: el error de los otros nudos lleva solo «Firme», y desde el paso 2 el amarre no lo lleva.
- **La especificación** (`specs/amarre-cuadrado.yaml`): 7 pasos con texto propio y `{vueltas}` y `{ahorcados}`, el error y, sin imagen, la cuerda floja mientras se ata (`error.otros`). La verificación pide la tensión: si empujas un palo, no se corre ni gira. Las precauciones piden revisar cada amarre y los palos antes de subirse, y revisarlos otra vez si la construcción queda armada varios días; no hay sección de seguridad ni nada que diga que el amarre no sostiene personas (excepción a D1). Los materiales dicen una cuerda de unos 4 m: la del modelo mide 3,7 m sin los extremos, y Gabriel confirmó al atarlo, el 10 de noviembre, que con 4 m alcanza.
- **El encuadre** es x de −11 a 14 e y de −14 a 10, para los pasos, el error y el terminado. Los restos salen unos 18 diámetros del amarre: en los pasos 5 y 6 su punta queda fuera y no se ve «Chicote».
- **La ficha cabe:** a la página 1 le sobran unos 6 mm (se acortaron los textos de los pasos 1, 2, 4 y 6 para que cada uno ocupe 4 o 5 líneas) y a la 2, unos 26 mm.
- **Nudos publicados:** iguales que en 6151f02, los 3 modelos byte a byte y las 49 imágenes píxel por píxel, con Edge.
- **Filtro 1 (10 de noviembre):** Gabriel revisó y aprobó el texto de la ficha, y ató el amarre con dos palos y cuerda real siguiendo la ficha impresa (e745c28): aprobado, y con 4 m de cuerda alcanza. Queda registrado en la especificación. El filtro 2 sigue en pausa.

#### T7b: Mejoras del render

**Descripción:** mejorar cómo se ven las cuerdas en el visor y en la impresión, empezando por lo que ayuda a leer qué tramo va encima en cada cruce. Pedido de Gabriel el 10 de noviembre de 2026. Las mejoras se deciden con una página de prueba impresa, no mirando la pantalla, y solo entran las que se notan en el papel. En orden de prioridad:

1. **Contorno:** un borde oscuro y fino en cada cuerda, como en los manuales técnicos dibujados. En un cruce, el contorno de la cuerda de encima corta a la de abajo, y eso se lee aun a 58 mm y en gris.
2. **Sombra de contacto:** oscurecer la cuerda de abajo justo donde otra la cruza. Se calcula desde la geometría, para que salga igual cada vez y no dependa de la luz ni del navegador.
3. **Supermuestreo en la impresión:** dibujar cada imagen al doble de resolución y reducirla a 300 ppp, para que los bordes salgan nítidos.
4. **Sombras más suaves:** menos oscuras y de borde más blando, sobre todo la del poste y la de los palos, que oscurecen la mesa.
5. **Nudo terminado apretado:** una geometría aparte, solo para las dos vistas del nudo terminado, con la cuerda ajustada como queda de verdad. Los pasos no cambian. El nudo apretado tiene que tener la misma secuencia de cruces que el último paso y cumplir los mismos límites, y las pruebas lo comprueban.

**Criterios de aceptación:**
- [x] Hay una página de prueba en color y en gris, con las imágenes a su tamaño impreso. Muestra el paso 7 del as de guía, el par del error del ballestrinque, un paso de la vuelta de escota y uno del amarre cuadrado, como están hoy y con cada mejora por separado (`python -m nudos mejoras`; el nudo apretado pasó a T7c).
- [x] Gabriel imprime la página de prueba y elige qué mejoras entran (10 de noviembre: todas menos el contorno).
- [x] La geometría y los cruces de los pasos no cambian, y las pruebas lo comprueban. Así, los filtros 1 ya hechos siguen valiendo (los modelos, byte a byte contra 563bed6).
- [x] Construir dos veces sigue dando las mismas imágenes. Las imágenes nuevas de los nudos ya aprobados quedan como la nueva referencia, y eso queda escrito en `tasks/todo.md`.
- [ ] El visor sigue cargando y girando con fluidez en un celular de gama baja. Medido en la computadora (ver «Cómo se implementaron»); falta abrirlo en el celular.
- [x] Si el nudo apretado necesita un campo en la especificación, queda documentado en `docs/formato-spec.md` antes del Punto de control B (pasó a T7c).

**Verificación:**
- [x] `python -m pytest`
- [x] `python -m nudos imprimir` y `python -m nudos ficha` de cada nudo ya aprobado
- [ ] Manual: imprimir la página de prueba en la Epson y abrir el visor en el celular (la página de prueba, revisada; falta el celular).

**Dependencias:** T7 terminada, porque las dos tocan `render/escena.js`. Va antes de T8 y del Punto de control B: cuantos menos nudos estén aprobados, menos imágenes cambian, y el formato se congela en B.

**Archivos:** `render/escena.js`, `render/impresion.js`, `nudos/imprimir.py`, `nudos/libre.py` o un módulo nuevo para apretar el nudo, `docs/formato-spec.md` si hace falta, y las pruebas correspondientes.

**Tamaño:** M. La mejora 5 es la más cara, porque toca la relajación. Si se complica, se separa en su propia tarea y las otras cuatro siguen. Se separó: es T7c.

**Riesgo:** pulir sin evidencia de un problema de lectura, porque el único filtro 2 hecho pasó con los renders actuales. Por eso la página de prueba decide qué entra.

**Cómo se hizo la página de prueba (10 de noviembre de 2026):** `python -m nudos mejoras` (`nudos/mejoras.py`) construye los cuatro nudos y deja en `build/mejoras/` las imágenes de cada variante y `prueba.pdf`. Son diez hojas carta, una en color y otra en gris por cada imagen, para imprimirlas por las dos caras. Cada hoja pone la misma imagen, a 58 × 64 mm, como sale hoy, con cada mejora sola y con las cuatro juntas. Las imágenes son el paso 7 del as de guía, el par del error del ballestrinque (el paso 5 bien y mal), el paso 4 de la vuelta de escota, donde la delgada pasa bajo sí misma, y el paso 5 del amarre, donde los ahorcados pasan sobre las vueltas.

- **La opción.** Cada imagen lleva sus mejoras en `Imagen.mejoras` (`nudos/imprimir.py`, con los nombres de `MEJORAS`), y la escena las recibe en la opción `mejoras` de `crearEscena` (`render/escena.js`). Las fichas usan `MEJORAS_ACTIVAS`, que hoy está vacía, y el visor no pasa ninguna. Con las mejoras apagadas, los cuatro nudos de `publicados.txt` salen idénticos a `main` (563bed6): los 4 modelos byte a byte y las 67 imágenes de impresión píxel por píxel, con Edge.
- **Contorno (no entró; se quitó del código y queda en da891eb).** Cada malla (cuerdas, tapas y palos) se dibuja otra vez por dentro, engordada a lo largo de sus normales lo justo para que asome un borde de tinta de 0,7 pt (0,25 mm). El borde se adelanta 0,3 diámetros hacia la cámara, para que no lo tape el poste que está justo detrás de la cuerda. Al principio se corría el borde en la pantalla, pero así salía más fino de un lado de la cuerda.
- **Sombra de contacto.** Va como color por vértice. Cada vértice se oscurece hasta un 60 % según lo cerca que tenga el eje de otra cuerda, de un tramo lejano de la misma o de un palo, y según cuánto lo mire. Llega hasta un diámetro. Se calcula en el navegador al armar cada paso, con una rejilla para no comparar todo con todo.
- **Supermuestreo.** El navegador dibuja la página al doble (factor de escala 2) y Pillow la reduce a 300 ppp con Lanczos. Lo hace `nudos/imprimir.py`; la escena no cambia.
- **Sombras suaves.** La mesa se oscurece 0,17 en vez de 0,26 y el sol usa un mapa de sombras de varianza, difuminado, con un borde de 0,45 diámetros en cualquier nudo. Al principio se repartió el sol en 8 luces, pero las sombras salían en copias escalonadas.
- **Para el visor, si se eligen.** El contorno dobla las mallas que hay que dibujar. Las sombras suaves difuminan el mapa de sombras cada vez que se dibuja, así que en el visor habría que actualizarlo solo al cambiar de paso (`shadowMap.autoUpdate = false`): mientras se gira, la escena no cambia. La sombra de contacto solo cuesta al armar cada paso.

**Elección (10 de noviembre de 2026):** Gabriel revisó la página de prueba y eligió la sombra de contacto, el supermuestreo y las sombras suaves. El contorno no entró («me gustaron todos los cambios menos el contorno negro»), así que se quitó del código.

**Cómo se implementaron:**
- **En la impresión.** `MEJORAS` son ahora las tres y `MEJORAS_ACTIVAS` las lleva todas (`nudos/imprimir.py`), así que las imágenes de las fichas salen con ellas. `python -m nudos mejoras` se queda, para volver a mirarlas o probar una nueva: compara las imágenes sin mejoras con cada una y con las tres juntas, que son las de las fichas.
- **En el visor.** `sitio/visor.js` pasa la sombra de contacto y las sombras suaves; el supermuestreo es solo de la impresión, porque en pantalla el lienzo ya sigue la densidad de px. La sombra de la mesa del visor baja como la de la impresión: 0,17 con el tema claro y 0,33 con el oscuro (`sitio/visor.css`).
- **El mapa de sombras se dibuja solo al cambiar de paso** (`shadowMap.autoUpdate = false`), con o sin mejoras: la luz y la cuerda no se mueven al girar la cámara. En el visor, el mapa de las sombras suaves mide 1024 en vez de 2048, para que un celular lo difumine rápido; difuminado, se ve igual.
- **La sombra de contacto se aceleró para el celular.** El eje que oscurece se toma cada 0,25 diámetros (`CONTACTO_MUESTREO`), y cada anillo del tubo junta primero los tramos y los palos que pueden alcanzarlo. En el paso 7 del amarre, el más largo, armar el paso pasó de 335 ms a 37 ms en la computadora de Gabriel; sin la sombra de contacto son 20 ms. Al cambiar de paso, el primer cuadro, que difumina la sombra, sube de unos 6 a unos 15 ms (con el mapa de 2048 de la impresión). Al girar, cada cuadro sigue costando alrededor de 1 ms, con o sin mejoras, porque ya no se redibuja el mapa de sombras.
- **Revisado en el visor** con el navegador de la app, en la computadora y como celular, con los temas claro y oscuro: gira, cambia de paso con las sombras al día y no da errores. Falta abrirlo en un celular de gama baja de verdad, después de publicar.
- **Nueva referencia.** Los modelos de los cuatro nudos aprobados no cambian (byte a byte contra 563bed6), así que los filtros 1 siguen valiendo. Sus imágenes sí cambian, y las que salen desde el commit «T7b: las mejoras elegidas en las fichas y el visor» son la nueva referencia: construir dos veces da las mismas 67 imágenes, píxel por píxel, con Edge. Las cuatro fichas se arman y caben.
- **El nudo terminado apretado se separó en su propia tarea, T7c,** como permitía el tamaño de esta. La relajación de hoy conserva el largo de cada tramo, y apretar el nudo pide tirar de los extremos sin que cambie ningún cruce, con su propia prueba de secuencia y de límites. No está en la página de prueba.

#### T7c: Nudo terminado apretado

**Descripción:** la mejora 5 de T7b, separada el 10 de noviembre de 2026 porque es la más cara. Una geometría aparte, solo para las dos vistas del nudo terminado, con la cuerda ajustada como queda de verdad. Los pasos no cambian. Hoy la relajación conserva el largo de cada tramo, así que hace falta una que tire de los extremos (o acorte la cuerda dentro del nudo) sin que ningún cruce cambie.

**Criterios de aceptación:**
- [x] El nudo apretado tiene la misma secuencia de cruces que el último paso y cumple los mismos límites, y las pruebas lo comprueban, también sobre el poste y en el amarre (que no se aprieta).
- [x] Las dos vistas del nudo terminado salen del nudo apretado; los pasos y sus imágenes no cambian (`TERMINADO_APRETADO = True` desde el 11 de noviembre).
- [x] Construir dos veces da el mismo nudo apretado.
- [x] Si necesita un campo en la especificación, queda documentado en `docs/formato-spec.md` antes del Punto de control B (no lo necesita; «El nudo apretado» explica cómo sale).
- [x] Gabriel compara en papel el terminado de hoy con el apretado y decide si entra (11 de noviembre: entra el apretado).

**Verificación:**
- [x] `python -m pytest`
- [x] `python -m nudos imprimir` de cada nudo ya aprobado
- [x] Manual: imprimir el terminado de hoy junto al apretado (`build/mejoras/apretado.pdf`).

**Dependencias:** T7b, porque toca las mismas imágenes del nudo terminado. Va antes del Punto de control B, porque puede cambiar el formato.

**Archivos:** `nudos/apretar.py` (nuevo), `nudos/construir.py`, `nudos/anfitrion.py`, `nudos/imprimir.py`, `nudos/mejoras.py`, `docs/formato-spec.md`, `tests/test_apretar.py`.

**Tamaño:** M.

**Diseño (10 de noviembre de 2026, antes de implementar; Gabriel lo aprobó el 11 de noviembre).** Se probó en un experimento fuera del repositorio con los tres nudos publicados que no son de plantilla. Los números de abajo salen de ahí.

- **Método: acortar la cuerda dentro del nudo, como si se tirara de sus cabos.** Es el método con que se calculan los nudos apretados (SONO, *shrink on no overlaps*): la cuerda se acorta poco a poco donde está el nudo y, después de cada poco, se deshacen los choques. Así ningún tramo atraviesa a otro y ningún cruce cambia. Se parte del último paso ya relajado.
  - Cada punto de la cuerda pertenece a una de tres partes, según dónde estaba en el último paso:
    - **El nudo:** lo que está a menos de 6 diámetros, sobre la mesa, de algún cruce. Es lo único que se acorta.
    - **La cola:** cada cuerda después de su último cruce, que es su chicote. No se acorta ni se sujeta: conserva el largo que le dio el trazado y el nudo la arrastra.
    - **Lo sujeto:** el resto, como el firme lejos del nudo o la gaza grande del as de guía. Se queda donde está, como si lo sostuvieras con las manos. La cuerda que se quita del nudo es la que sale por ahí, fuera de la imagen.
  - La primera prueba medía la distancia a los cruces a lo largo de la cuerda, no sobre la mesa. Así, en la vuelta de escota, quedaba sujeto el medio de la vuelta que da la delgada por debajo del seno, lejos de los cruces a lo largo de la cuerda pero cerca de ellos en la mesa, y la cuerda se doblaba contra ella con radio 0,53.
  - Se aprieta por rondas. En cada ronda:
    1. **Se acorta.** Cada punto del nudo se acerca al medio entre sus dos vecinos, que es lo que hace una cuerda al tensarla, mientras actúan los choques, la mesa, el poste y el límite de curva. En el nudo la cuerda no puede estirarse; fuera de él conserva su largo.
    2. **Se suelta.** Sin acortar y sin gravedad, se resuelven los choques y la curva. En el nudo la cuerda puede recuperar largo donde lo necesita para no chocar. Sin este paso, la tensión dejaba tramos encimados, a 0,94.
    3. **Se vuelve a muestrear** cada cuerda a paso parejo, como al construir un paso. Cada punto recuerda dónde estaba en el último paso, así que su parte y si va sobre el poste no cambian aunque la cuerda se acorte.
  - Después de cada ronda, la cuerda se comprueba como un paso: la secuencia de cruces del último paso y los mismos límites (sobre el poste, también la penetración). El apretado es la ronda más apretada que los cumple, de 30 como máximo. Si ninguna los cumple, es el último paso tal cual, así que el apretado nunca agrega fallas. No se para en la primera ronda que falla: la curvatura sube y baja unas centésimas de una ronda a otra.
  - Como la cuerda se vuelve a muestrear en cada ronda, la prueba de estiramiento comprueba aquí que los tramos quedaron parejos. El apretado acorta la cuerda a propósito.
  - **Mientras se aprieta, los choques son a 1,12 diámetros.** Una cuerda que abraza a otra del mismo grosor se dobla con radio 1,0, así que un nudo apretado del todo queda al borde del límite de 0,9: en el experimento bajaba a entre 0,78 y 0,86. Con esa holgura, las vueltas quedan con radio de 0,91 o más y el nudo se ve igual de apretado: en una cuerda de 8 mm es 1 mm de luz. La plantilla del amarre hace lo mismo, con 1,08 y 1,1.
  - Un nudo de plantilla no se aprieta: su plantilla ya traza la cuerda tensa.
- **Dónde vive:**
  - `nudos/apretar.py`, nuevo. `apretar(...)` recibe el último paso y devuelve un `Resultado` como el de un paso, sin resaltado y con su propio número de puntos y su propio h. Reusa `_colisiones` y `_limitar_curva` de `nudos/libre.py` sin cambiarlas, y tiene su propia corrección de largo, que en el nudo solo impide que la cuerda se estire o se encoja. `relajar` no cambia.
  - Sobre el poste, `nudos/anfitrion.py` le pasa a `apretar` lo mismo que a `relajar` y a `_resultado`: cómo sacar la cuerda del poste, dónde no cae (cerca del poste no hay gravedad) y cómo buscar los cruces en sus dos mapas.
  - `Modelo` (`nudos/construir.py`) suma `apretado`, el último paso apretado, y `reverso_apretado`, el apretado volteado con `voltear`, como el reverso de hoy. Sus fallas, si las hay, entran en las del nudo. `modelo.json` los lleva aparte, y `pasos` y `error` no cambian, byte a byte.
  - `imprimir.imagenes` saca las dos vistas del terminado del apretado cuando `TERMINADO_APRETADO` es verdadero. Mientras Gabriel decide queda en falso, como `MEJORAS_ACTIVAS` en T7b, así que las fichas no cambian. Si no entra, el código se quita y queda en el historial.
  - El visor no muestra el nudo terminado, así que no cambia y no hay que publicar el sitio.
- **El formato no cambia.** No hace falta ningún campo: qué se aprieta lo deciden los cruces del último paso y el tipo de nudo, y las medidas (6 diámetros, 1,12 y 30 rondas) están en el código. `docs/formato-spec.md` explica en «Nudo terminado» cómo sale el apretado. Si un nudo futuro no debiera apretarse, el campo se agrega con ese nudo: antes del Punto de control B, o después con su migración.
- **Pruebas** (`tests/test_apretar.py`):
  - En el as de guía, el ballestrinque sobre el poste y la vuelta de escota, el apretado tiene la secuencia del último paso y cumple los límites, y su reverso tiene la secuencia invertida.
  - En el as de guía, el nudo se aprieta de verdad: la cuerda mide al menos 5 diámetros menos que en el último paso.
  - Construir dos veces da el mismo apretado, punto por punto.
  - En el amarre, el terminado sigue siendo el último paso y su volteo rígido, como hoy.
  - No se usa una ronda que cambia un cruce: con un nudo pequeño de prueba y una ronda que se hace fallar a propósito, el apretado es la ronda anterior.
  - Los pasos y el error de los cuatro nudos publicados no cambian: sus modelos, byte a byte contra b3ff5ee, como en T7b.
- **Página de prueba:** `python -m nudos mejoras` arma además `build/mejoras/apretado.pdf`. Por cada nudo hay una hoja en color y otra en gris con el terminado, por delante y por detrás, en tres columnas: el de hoy, uno a medias (la mitad de las rondas) y el apretado. Van a su tamaño impreso (58 × 64 mm) y con las mejoras de T7b. La columna a medias está por si el apretado del todo esconde algún cruce. Gabriel elige una de las tres.
- **Qué pasa con cada nudo publicado** (según el experimento):
  - **As de guía:** se aprieta de verdad. Con 30 rondas, la cuerda pasa de 110 a 97 diámetros, la gaza pequeña se cierra sobre el chicote y el collar sobre el firme. Cumple los límites (separación 1,05, curvatura de 0,91 o más y estiramiento de 1,2 % o menos) con los mismos 7 cruces.
  - **Ballestrinque:** casi no cambia, porque cerca del poste la relajación ya deja la cuerda tensa. El firme queda un poco más recto.
  - **Vuelta de escota: es el riesgo.** Apretada del todo conserva los cruces, pero la gruesa queda doblada sobre la delgada con radio de 0,85 a 0,88. Es el caso que ya documenta `docs/formato-spec.md`: una gruesa de 1,5 apoyada sobre una delgada no pasa de 0,83. En el experimento, la curvatura bajaba de 0,9 desde la tercera ronda, así que con la regla de la ronda más apretada que cumple se acortaría solo unos 2 de sus 118 diámetros. Al implementar se prueba una corrección de curva más firme y que la gruesa, que es más rígida, conserve su forma mientras se ajusta la delgada. Si aun así no cumple, queda casi como hoy: los límites no se aflojan.
  - **Amarre cuadrado:** queda como está. La plantilla ya traza la cuerda tensa, con las vueltas y los ahorcados a 1,1 y 1,08 diámetros, más juntos que la holgura del apretado. Por delante sigue siendo el paso 7 y por detrás su volteo rígido.
  - Los filtros 1 siguen valiendo: los pasos no cambian, y el terminado es una vista, no un paso. Si el apretado entra, sus imágenes del terminado pasan a ser la nueva referencia.
- **Costo:** apretar tarda de 5 a 20 segundos por nudo, así que `construir` y las pruebas tardan un poco más.

**Cómo se hizo (11 de noviembre de 2026).** Está como en el diseño (`nudos/apretar.py`, `Modelo.apretado` y `Modelo.reverso_apretado`, el poste en `nudos/anfitrion.py` con `sobre` por coordenada material, `TERMINADO_APRETADO = False` y `tests/test_apretar.py`), con tres cambios que salieron al implementarlo. Los tres están en el docstring de `nudos/apretar.py` y en «El nudo apretado» de `docs/formato-spec.md`.

- **Al soltar, el nudo no tiene corrección de largo.** En el diseño, al soltar se impedía que la cuerda del nudo se encogiera. Así, la cuerda comprimida se pandeaba en dientes de sierra de dos tramos: después de volver a muestrear quedaban tramos de 0,7 h. La curvatura, que se mide cada dos tramos, no lo veía, y la prueba de estiramiento sí. Era el estiramiento de 15,9 % del experimento, no un error al restaurar el estado con dos cuerdas: aquí, en la vuelta de escota, llegó a 50 % entre las rondas 3 y 18. Sin esa corrección, el nudo recupera al soltar el largo que necesita para no chocar, y ninguna ronda de los tres nudos se estira más de 1 %. El as de guía, además, se aprieta más: 94,7 en vez de 96,9.
- **Con cuerdas de distinto grosor, la más gruesa conserva su forma:** lo que tiene en el nudo queda sujeto y solo se acorta la delgada. En la vuelta de escota, la curvatura que fallaba era siempre la de la gruesa al pasar sobre la delgada, de 0,76 a 0,89. Se probó una corrección de curva más firme solo para la gruesa (el radio mínimo por 1,1 y por 1,2, y la corrección tres veces por vuelta), y siguió entre 0,75 y 0,89 en la mayoría de las rondas: solo cumplían de 3 a 5 rondas sueltas. Con la gruesa quieta del todo, la delgada se doblaba demasiado (14 de 30 rondas cumplían). Sin sujetar la gruesa, la ronda 13 cumplía por poco (110,3), pero por detrás la gaza de la gruesa se deformaba. Con la gruesa sujeta, cumplen 23 de 30 rondas y la gaza queda como la de una vuelta de escota de verdad.
- **El nudo por detrás apretado es el reverso de hoy apretado**, con la secuencia invertida, y no el apretado volteado. Voltear el apretado lo relaja con la relajación de los pasos, que choca a 1,0: en el as de guía la cuerda se estiraba 6,9 %, y en la vuelta de escota la gruesa quedaba apoyada sobre la delgada con radio 0,83 (el caso que ya documentaba el formato). Apretar el reverso pasa por la misma guarda, así que tampoco agrega fallas: si ninguna ronda cumple, queda el reverso de hoy.
- **Las partes se deciden una sola vez,** en el último paso, como en el diseño. El experimento medía la distancia a los cruces desde donde estaba la cuerda en cada ronda; con las partes fijas, el as de guía se apretaba igual (110,0 → 96,9 con el soltar del diseño).
- **La guarda** se queda con la ronda más corta entre las que cumplen, de 30 como máximo, y no para en la primera que falla. Si ninguna cumple, `apretar` devuelve el último paso, el mismo objeto, y sus fallas no se cuentan dos veces.

Lo que da cada nudo publicado (largo de la cuerda en diámetros, de hoy al apretado; curvatura mínima del apretado):

| Nudo | Por delante | Por detrás | Rondas que cumplen | Curvatura |
|---|---|---|---|---|
| As de guía | 110,0 → 94,7 | 109,8 → 94,2 | 28 y 30 de 30 | 0,97 y 0,91 |
| Ballestrinque | 62,2 → 62,1 | el mismo nudo, desde el otro lado | 30 de 30 | 1,12 |
| Vuelta de escota | 118,5 → 112,4 | 118,0 → 114,1 | 23 y 27 de 30 | 0,91 y 0,90 |
| Amarre cuadrado | no se aprieta | | | |

En todos, la separación es de 1,05 o más, el estiramiento de 0,9 % o menos y la penetración en el poste de 0,0003. Las rondas que no cumplen fallan solo por curvatura, entre 0,84 y 0,899. Con 30 rondas, la elegida es siempre la última. A medias, con 15, el as de guía queda en 100,2 y 98,6, la vuelta de escota en 114,0 y 114,8, y el ballestrinque igual.

- **Nudos publicados idénticos.** Los cuatro `modelo.json`, sin `apretado` ni `reverso_apretado`, salen byte a byte iguales a los de 52cb117 (el código no cambió desde b3ff5ee). Las imágenes, ver «Elección». Una prueba guarda la huella de los pasos y el error de cada nudo publicado (`test_los_pasos_y_el_error_de_los_nudos_publicados_no_cambian`): si una cambia a propósito, hay que repetir el filtro 1 de ese nudo.
- **Pruebas** (`tests/test_apretar.py`, 19): las del diseño, la de que la gruesa conserva su forma y la de que la guarda no para en la primera ronda que falla. El nudo pequeño es un nudo simple: un trébol abierto con sus tres cruces alternados, que en tres rondas pasa de 69,0 a 68,1 diámetros. La ronda que se hace fallar invierte un cruce al buscarlo. La página de prueba tiene la suya en `tests/test_mejoras.py`.
- **Costo:** apretar tarda de 2 a 7 segundos por vista, así que `construir` tarda de 5 a 13 segundos más por nudo, y la suite, alrededor de un minuto más.
- **Página de prueba:** `python -m nudos mejoras` arma además `build/mejoras/apretado.pdf`: seis hojas, una en color y otra en gris por nudo (as de guía, ballestrinque y vuelta de escota), con el terminado por delante (arriba) y por detrás (abajo), hoy, a medias y apretado, a 58 × 64 mm y con las mejoras de T7b. Cada imagen es como saldría en la ficha, con el encuadre ajustado a su cuerda, y su pie dice cuánta cuerda se quitó del nudo.
**Elección (11 de noviembre de 2026):** Gabriel imprimió la página de prueba y eligió el apretado, con las 30 rondas («Apretado»).

**Cómo entró:**
- `TERMINADO_APRETADO = True` (`nudos/imprimir.py`): las dos vistas del terminado de las fichas salen del apretado. La página de prueba se queda, con la primera columna como «Sin apretar», para volver a mirarla. La prueba de que dos cuerdas se dibujan con su color (`tests/test_cuerdas.py`) dibuja ahora el último paso sin resaltado, como antes: en su nudo sintético, apretado, la vuelta de la delgada se cierra sobre la gruesa y quedaba menos crema que su mínimo.
- **Nueva referencia.** Desde el commit «T7c: las fichas llevan el nudo apretado», las imágenes del terminado del as de guía, el ballestrinque y la vuelta de escota son las nuevas. De las 67 imágenes de impresión de los cuatro nudos publicados (con las de su página de prueba), cambian solo las 6 del terminado y sus 6 copias en gris; las otras 55 salen iguales a las de 52cb117, píxel por píxel, con Edge. Construir dos veces da los mismos `modelo.json`, byte a byte, y las mismas imágenes del terminado. Las cuatro fichas se arman y caben. Los pasos, el error y el visor no cambian, así que no hubo que publicar el sitio ni repetir los filtros 1.
- **El script de comparación de imágenes no veía diferencias.** `comparar.py`, el de T7b (fuera del repositorio), comparaba las imágenes en RGBA, y con Pillow 13 `getbbox()` solo mira el canal alfa, que es opaco en todas. Así, decía «iguales» aunque no lo fueran. Las comparaciones «píxel por píxel» hechas con él, en T7b y en la primera de T7c, no comprobaban nada. Ahora se compara en RGB. Los modelos byte a byte sí valían, y también `test_dibujar_dos_veces_da_las_mismas_imagenes`, que compara los bytes de los archivos.
- **Una variación rara al dibujar.** En la primera de tres construcciones, `error.png` del ballestrinque salió con 25 píxeles distintos, en 1 nivel de 255. En las otras dos y en cuatro dibujos sueltos salió igual a la de 52cb117. No viene de la geometría, porque su modelo es idéntico: es del navegador.

#### T8: Plantilla de la cabeza de turco

**Descripción:** crear una plantilla de cabeza de turco alrededor de un cilindro, parametrizada por cabos y senos, con los pasos del método clásico.

**Criterios de aceptación:**
- [ ] El tejido alterna encima y debajo correctamente sobre el cilindro, según la prueba de cruces.
- [ ] Cambiar el número de cabos o senos regenera el modelo.
- [ ] El nudo pasa los dos filtros.

**Verificación:**
- [ ] `pytest -k cabeza_de_turco`
- [ ] `python -m nudos construir cabeza-de-turco`
- [ ] Manual: filtros 1 y 2.

**Dependencias:** T5

**Archivos:** `nudos/plantillas/cabeza_turco.py`, `specs/cabeza-de-turco.yaml`, `tests/test_cabeza_de_turco.py`. Con el diseño de abajo, además: `nudos/plantillas/pasos.py`, `nudos/anfitrion.py`, `nudos/spec.py`, `nudos/imprimir.py`, `nudos/hoja.py`, `render/escena.js` y `docs/formato-spec.md`.

**Tamaño:** M, no S. Son una plantilla y un anfitrión nuevos, como en T7.

**Diseño (11 de noviembre de 2026, antes de implementar; Gabriel lo aprobó el mismo día con las cuatro propuestas del final).** Las referencias son `entradas/cabeza-de-turco/` (27 imágenes: una de tres cabos tejida alrededor de una tabla, que se gira mientras se teje, y triplicada) y la página 26 del manual de la Tropa (una de tres cabos y cinco senos atada plana sobre la mesa, doblada y pasada después a un objeto cilíndrico). Los números salen de un experimento fuera del repositorio con la cuerda ideal sobre el tubo, sin relajar y sin los extremos.

- **El nudo, sobre el tubo desenrollado.** Si se mira la superficie del tubo desenrollada (a lo largo del eje y alrededor), la cuerda va de un borde al otro y vuelve, como una onda.
  - Da tantas vueltas al tubo como cabos, hace tantos senos en cada borde como senos y se cruza senos × (cabos − 1) veces. Con 3 cabos y 4 senos son 3 vueltas, 4 senos de cada lado y 8 cruces.
  - Los cruces alternan encima y debajo a lo largo de toda la cuerda.
  - Cabos y senos no pueden tener un divisor común aparte del 1. Si lo tienen, salen dos o más cuerdas cerradas y no un nudo de una sola cuerda: con 3 cabos no se puede hacer con 3 ni con 6 senos.
  - Con más pasadas, cada cabo lleva varias cuerdas paralelas que hacen lo mismo, y cada cruce de cabos pasa a ser pasadas × pasadas cruces: 32 con 3 × 4 y dos pasadas.
- **Método: cada vuelta va en su lugar definitivo.** La plantilla teje la cuerda vuelta por vuelta, y cada vuelta pasa por encima o por debajo de lo que ya está, como queda en el nudo terminado. Con 3 cabos, sean cuantos sean los senos, salen los pasos del método clásico de tres cabos:
  1. La primera vuelta no cruza nada.
  2. La segunda cruza la primera siempre por encima: 3 veces con 4 senos.
  3. La tercera teje por debajo, por encima, por debajo… (5 cruces con 4 senos) hasta llegar junto al comienzo.
  4. Cada pasada más sigue el mismo camino junto a la primera, siempre del mismo lado: por encima donde ella va por encima y por debajo donde va por debajo.
  5. Se esconden los chicotes.

  Así cada paso es el comienzo de la cuerda entera, como en el amarre, y un cruce conserva su etiqueta en todos los pasos.
  - En las fotos de `entradas/` se dan dos vueltas casi paralelas y después se cruzan entre sí al trenzar. El manual la ata plana y al final la pasa al tubo. En los dos casos, entre un paso y otro cambian cruces que ya estaban, o la forma entera, y aquí cada cambio sería un cruce nuevo con otra etiqueta. Tejiendo vuelta por vuelta sale el mismo nudo sin mover lo que ya está atado.
  - Con otro número de cabos se teje igual, alternando con lo que ya está, pero la segunda vuelta ya no va toda por encima: con 4 cabos y 5 senos, por ejemplo, pasa por encima y después por debajo. La plantilla lo construye igual. El texto de los pasos se escribe para las medidas de la especificación.
- **El tubo:** un anfitrión nuevo, `tipo: tubo`, con `radio` y `largo`. Es un cilindro horizontal a lo largo de x, centrado en x = 0 y con el eje en y = 0. Se parece al poste, con dos diferencias:
  - Se apoya sobre el nudo, que lo rodea entero. Debajo de cada cruce hay dos capas de cuerda, así que su eje queda a la altura radio + 2 (el del poste está a radio + 1).
  - Se gira en la mano: en cada paso, la plantilla gira el nudo alrededor del eje para que lo que agrega el paso quede de frente (ver «Escena»).
  - El poste y la cruz no cambian.
  - El radio mínimo depende de las medidas (ver «Geometría»). Propuesta: radio 4. Con un cordón de 4 mm es un tubo de 3,2 cm, y con uno de 3 mm, de 2,4 cm, el grosor de un anillo de pañoleta.
- **Formato:**

  ```yaml
  anfitrion: {tipo: tubo, radio: 4, largo: 24}
  plantilla:
    tipo: cabeza-de-turco
    cabos: 3
    senos: 4
    pasadas: 2
  pasos:
    - {titulo: Da la primera vuelta, texto: …, hasta: vuelta-1}
    - {titulo: Cruza por encima, texto: …, hasta: vuelta-2}
    - {titulo: Empieza a tejer, texto: …, hasta: vuelta-3-mitad}
    - {titulo: Termina de tejer, texto: …, hasta: vueltas}
    - {titulo: Sigue el mismo camino, texto: …, hasta: pasadas}
    - {titulo: Esconde los chicotes, texto: …, hasta: remate}
  ```

  - `cabos` va de 2 a 5, `senos` de 2 a 7, sin divisor común con `cabos` aparte del 1, y `pasadas` de 1 a 3. Otra cosa es un error al cargar.
  - `hasta` puede ser, en este orden: `vuelta-1-mitad`, `vuelta-1`, … `vuelta-<cabos>-mitad`, `vuelta-<cabos>` (la primera pasada, por medias vueltas), `pasada-2-mitad`, `pasada-2`, … `pasada-<pasadas>` y `remate`. `vueltas` es lo mismo que la última vuelta y `pasadas` que la última pasada, como `vueltas` y `ahorcados` en el amarre. Cada paso llega más lejos que el anterior y el último llega a `remate`.
  - En el texto, `{cabos}`, `{senos}` y `{pasadas}` salen en letras.
  - Ningún paso tiene firme: el extremo corto se sujeta contra el tubo y se trabaja con la parte larga, que lleva «Chicote» en su punta en todos los pasos. Los dos extremos llevan remate, como en el amarre.
  - Cambiar cabos, senos o pasadas es cambiar un número: la cuerda, los cruces, los pasos y las imágenes se regeneran. El texto sí puede tener que cambiar, porque «cruza por encima tres veces» depende de los senos.
- **Geometría:** la plantilla calcula una sola vez la parte de la cuerda que va sobre el tubo, desde donde entra el extremo corto hasta el chicote, en coordenadas del tubo: posición a lo largo, ángulo y distancia al eje.
  - **El camino** del centro de cada cabo es una onda hecha de arcos de circunferencia. Redondea los senos más que una sinusoide del mismo ancho: en el experimento, con un radio casi del doble. Las pasadas van paralelas, a 1,1 diámetros, del mismo lado de la primera.
  - **La altura.** En cada cruce, la cuerda de encima va 1 diámetro más lejos del eje que la de debajo, que va apoyada en el tubo. Sobre una banda de varias pasadas sigue arriba todo lo que dura la banda, más 0,6, y entre un cruce y el siguiente sube o baja con una curva suave.
  - **El ancho de la onda** lo elige la plantilla según el radio del tubo. A media altura entre los bordes, las cuerdas forman un ángulo con la dirección en que se rodea el tubo. Es el menor entre 45° y 70°, de 5 en 5, con el que la cuerda ideal queda a 1 diámetro de las demás y con un radio de curvatura de al menos 1,2. Con más ángulo, la onda es más ancha y hay más cuerda entre un cruce y el siguiente, así que cabe en un tubo más delgado, pero las cuerdas se cruzan más cerradas. Si no cabe ni con 70°, la falla dice el radio mínimo para esas medidas.

    | Cabos × senos y pasadas | Radio mínimo | Con radio | Ángulo | Ancho del nudo | Cuerda en el nudo | Cruces |
    |---|---|---|---|---|---|---|
    | 3 × 4, una | 2 | 4 | 45° | 5,4 | 105 | 8 |
    | 3 × 4, dos | 2,75 | 4 | 60° | 8,2 | 227 | 32 |
    | 3 × 4, tres | 4 | 5,5 | 60° | 11,4 | 443 | 72 |
    | 3 × 5, dos | 3,5 | 5 | 60° | 8,1 | 275 | 40 |
    | 3 × 5, tres | 5,25 | 6,5 | 65° | 11,6 | 531 | 90 |

    El ancho y la cuerda están en diámetros; la cuerda no incluye los extremos. Con el radio de la tercera columna, la curvatura mínima de la cuerda ideal es de 1,3 a 1,8. Con 4 cabos y 5 senos, con una pasada y radio 4, no cabe con ningún ángulo: con más cabos hay cruces cerca de los senos, más juntos a lo largo de la cuerda, y hace falta un tubo más grueso.
  - **Los extremos** salen del nudo por un mismo seno de un borde. El extremo corto llega desde fuera del nudo, a lo largo del tubo, y entra por la cuerda de más afuera de ese seno. Al final de cada pasada, antes de llegar a donde empezó la anterior, la cuerda se corre a la siguiente por dentro de ese seno, así que no cruza el extremo corto. Ahí es donde hay menos lugar: entre el último cruce y el seno tienen que caber el paso de una pasada a la siguiente y el final del chicote. Es lo que en el amarre fueron las esquinas.
  - **El remate:** cada extremo se mete por debajo de la banda de al lado, entre el nudo y el tubo, y queda escondido. La plantilla escribe esos cruces. Es el único paso en que cambia el extremo corto, que en los demás cuelga hasta la mesa.
  - **Cada paso** es el comienzo de esa cuerda hasta su `hasta`, girado para que quede de frente, más el extremo corto y el resto, que salen del nudo y caen a la mesa. Los dos se trazan en cada paso, porque por dónde caen depende del giro.
  - Después se pasa la curva suave, se muestrea cada 0,2 diámetros y se relaja como el amarre: sin gravedad, con choques entre tramos y sin entrar en el tubo más de 0,05 ni estirarse.
  - Un nudo de plantilla no se aprieta (T7c): la plantilla ya traza la cuerda tensa.
  - `nudos/plantillas/pasos.py` hoy sirve solo al amarre, porque usa la cruz y sus mapas. Pasa a pedirle a cada plantilla su sólido, su cuerda y sus mapas, sin que cambie lo que da el amarre.
- **Cruces sobre el tubo:** como sobre el poste, en la superficie desenrollada del tubo, comparando cada par en la vuelta más cercana; encima es lo más lejos del eje.
  - Hay dos zonas: el tubo, con la parte tejida, y la mesa, con el extremo corto y el resto hasta que llegan al nudo. Los cruces entre zonas no se buscan; ahí solo se comprueba la separación, como entre el poste y la mesa.
  - La plantilla escribe la secuencia del método. Alterna por cabos a lo largo de la cuerda, y cada pasada hace lo mismo que la primera. Las etiquetas se numeran en el orden en que se forma cada cruce, así que un cruce conserva la suya en todos los pasos.
  - Esa secuencia se compara con la que se mide en la cuerda relajada, como en los nudos libres. Es la prueba de que el tejido alterna bien sobre el tubo, el primer criterio de aceptación. Las pruebas comprueban además, para varias medidas, que la secuencia de la plantilla alterna por cabos y tiene senos × (cabos − 1) × pasadas² cruces, más los del remate.
  - Cada cruce guarda su lugar en el mapa del tubo, a lo largo y alrededor, y no en la mesa. Como el nudo se gira entre pasos, en la mesa un mismo cruce se movería, y la heurística del cruce que salta lo tomaría por otro.
- **Error común:** una variante del método, como en el amarre. Propuesta: `empieza-por-encima`.
  - En la tercera vuelta, la cuerda empieza a tejer por encima en vez de por debajo y sigue alternando. Es el error más fácil de cometer, porque la segunda vuelta fue toda por encima. Todos los cruces de la tercera vuelta quedan al revés y el nudo no se traba.
  - Se ve desde `vuelta-3-mitad`. Se construye y se comprueba como un paso más, con el mismo giro y el mismo encuadre que el paso bien hecho.
  - Sin imagen (`error.otros`) irían dos más: que la segunda pasada cambie de lado o se monte sobre la primera, y apretar de una vez tirando de un chicote, que deforma el nudo. Se aprieta de a poco, siguiendo la cuerda.
- **Nudo terminado:** por delante, el último paso. Por detrás, el tubo y el nudo girados media vuelta alrededor del eje. Es un giro rígido, como el volteo del amarre: la secuencia no cambia y no se relaja de nuevo. Entre las dos vistas se ve el nudo entero, también la parte que en la vista de los pasos queda contra la mesa.
- **Escena:**
  - El tubo es un cilindro de madera, como el poste.
  - **El giro de cada paso.** Lo que agrega el paso, o su última media vuelta si es más largo, queda centrado en la cara del tubo que mira la cámara. La cámara de los pasos mira desde arriba y algo por delante, a unos 40° de la vertical. Como el tubo se ve igual girado, en la imagen solo gira la cuerda. El texto dice cuándo girar el tubo: hacia ti, porque la cuerda pasa por encima del tubo hacia el fondo.
  - Nombres: solo «Chicote», en la punta de la parte larga.
- **Hoja de revisión:** sobre el tubo, la vista desde arriba no sirve para revisar 32 cruces. La hoja dibuja además el tubo desenrollado con cada cruce y su etiqueta, que es donde se ve si el tejido alterna.
- **Ficha** (con 3 cabos, 4 senos y dos pasadas):
  - 6 pasos, todos en la página 1. Con tres pasadas son 7, como en el amarre.
  - El error, junto al paso 3 bien hecho, y el terminado, por delante y girado.
  - Materiales, por confirmar al atarlo: un cordón de 3 o 4 mm y unos 1,5 m, y un tubo o un palo redondo de unos 3 cm de grosor. Cuanto más grueso el cordón, más grueso tiene que ser el tubo.
  - Familia nueva: Decorativos. Usos: anillo para sujetar la pañoleta, y adorno o agarre en un bastón o un mango.
  - No lleva sección de seguridad, porque no sostiene nada. En las precauciones: si sellas los chicotes con fuego, el nylon derretido quema.
- **Lo que no cambia:** el generador libre, el poste, la cruz y la plantilla del amarre. Los cuatro nudos de `publicados.txt` tienen que dar los mismos `modelo.json`, byte a byte, y las mismas imágenes, comparadas en RGB, que en 80e3619. Esa referencia ya está construida, fuera del repositorio.
- **Riesgos:**
  1. Los extremos, por lo apretado que queda el seno por donde salen. Si no caben, el extremo corto entra a media diagonal, lejos de los cruces, o se agranda el tubo, mirando las imágenes. Los límites no se aflojan.
  2. Sobre un tubo liso, los senos de las primeras vueltas pueden correrse hasta que la tercera vuelta los traba. El texto pide sujetarlos con el pulgar. El filtro 1 dirá si alcanza o si conviene un tubo que agarre más, como uno de cartón.
  3. Que se lean 32 cruces en una imagen de 58 × 64 mm. Por eso cada paso pone de frente lo que agrega. Con tres pasadas serían 72.
- **Lo que decidió Gabriel (11 de noviembre): las cuatro propuestas.**
  1. El método es tejer vuelta por vuelta. No se trenza como en las fotos ni se ata plana como en el manual, porque las dos cambian cruces entre pasos.
  2. Las medidas son 3 cabos, 4 senos y dos pasadas, sobre un tubo de radio 4 (unos 3 cm), con 6 pasos. No se usan 3 y 5, como en el manual, ni tres pasadas, como en las fotos.
  3. El error con imagen es empezar a tejer la tercera vuelta por encima (`empieza-por-encima`). Van también los dos errores sin imagen: que la segunda pasada cambie de lado o se monte sobre la primera, y apretar de una vez tirando de un chicote.
  4. El terminado va sobre el tubo: por delante, y por detrás girado media vuelta. No se muestra el anillo solo, sin el tubo.

**Cómo se hizo el formato (11 de noviembre de 2026):** como en el diseño, con estos detalles.
- **El tubo** (`anfitrion: {tipo: tubo, radio, largo}`) solo va con una plantilla, como la cruz: sin ella es un error al cargar. Su largo tiene que ser mayor que su grosor.
- **La plantilla** es `CabezaDeTurco`, en `nudos/plantillas/cabeza_turco.py`. Lee `cabos`, `senos` y `pasadas` con los límites del diseño. Si cabos y senos tienen un divisor común, el mensaje dice cuántas cuerdas cerradas saldrían. En el texto, `{pasadas}` con una sola pasada es «una».
- **La variante depende de las medidas.** `VARIANTES` es una propiedad: `empieza-por-encima` existe con tres cabos, y con otro número no hay ninguna, porque la segunda vuelta ya alterna. Si una especificación pide un error con esas medidas, el mensaje dice que la plantilla no sabe construir ningún error común.
- **La combinatoria del camino del centro** también está ahí (`cruces_del_centro`, `encima_del_centro` y `por_vuelta`), porque la variante la necesita. No depende del radio ni de la forma de la onda. Confirma lo del experimento: con 3 cabos y 2, 4, 5 o 7 senos, la segunda vuelta va toda por encima y la tercera empieza por debajo; con 4 cabos y 5 senos, la segunda va por encima y después por debajo.
- **Hay cruces justo al completar una vuelta**, donde la cuerda vuelve al lugar donde empezó: pasa cuando cabos divide a 2k + m, con k la vuelta y m las vueltas entre las dos pasadas. Con 3 × 4, el cruce de la segunda vuelta con la primera que está justo ahí es de la vuelta que termina. Por eso cada vuelta se cuenta hasta volver al comienzo, incluido, y el fin de una vuelta como hito no puede caer justo ahí (lo decide la geometría). Con la cuenta al revés, la segunda vuelta de 3 × 4 daba «OO» y la tercera «OUOUOU».
- **Nudos publicados:** iguales que en 80e3619, los 4 modelos byte a byte y las 67 imágenes en RGB, con Edge. En la primera impresión, `error-correcto.png` de la vuelta de escota salió con 15 píxeles distintos en 1 nivel, mientras la suite dibujaba a la vez; impresa otra vez, salió igual. Es la variación rara del navegador de T7c.

**Cómo se hizo la geometría (11 de noviembre de 2026):** con el diseño, salvo lo que sigue. Está en `nudos/plantillas/cabeza_turco.py` (`Cuerda`), el tubo en `nudos/anfitrion.py` (`Tubo`) y las pruebas en `tests/test_cabeza_de_turco.py`. Falta que Gabriel lo revise en las imágenes, con la escena.
- **El extremo corto entra a media diagonal, no en el ápice del seno A.** Es la salida que el diseño dejaba para el riesgo 1. Con radio 4, entre el último cruce antes de A y su ápice quedan unos 3,5 diámetros alrededor del tubo (P / 6), y la banda de ese cruce ocupa más de uno. Ahí no caben el paso de una pasada a la siguiente (que necesita unos 3 para correrse 1,1 sin doblarse de más), el final del chicote y la curva del extremo corto. Ahora el extremo corto llega desde fuera del nudo, a lo largo del tubo, y entra a la primera pasada en el brazo que sale de A, 2 diámetros antes de su primer cruce. Así el paso a la pasada siguiente pasa sobre el ápice: empieza 0,6 después del último cruce y termina 2,8 antes del primero. Con tres pasadas, la banda es más ancha y todo se corre 0,8 más lejos de los cruces.
- **El chicote** termina 1,1 después del último cruce antes de A. Con 3 × 4 ese cruce es por debajo, así que la punta queda bajo la banda que cruza. El paso de `pasadas` termina antes, a media diagonal, y el remate agrega ese último cruce: el paso 5 tiene 30 cruces y el remate 34.
- **El remate del extremo corto.** En vez de colgar, el extremo corto vuelve por encima del ápice de A, por fuera del borde, cruza la muesca entre A y el seno vecino y se mete por debajo de la banda que baja de ese seno, a media distancia entre su ápice y el cruce (a 1,5 d de A, con d = P / 6). Son dos cruces más, uno por pasada. Esa banda va levantada sobre él desde el primer paso, así que el extremo corto es lo único que cambia en el remate: el cuerpo, con sus alturas, es el mismo con el extremo que cuelga y con el metido. No encontré un lugar más cerca: junto al ápice todas las cuerdas van apoyadas en el tubo, entre dos cruces que no dejan lugar para levantar una banda sobre el extremo, y junto al primer cruce después de A el extremo tendría que volver sobre sí mismo. Queda a la vista el tramo que cruza la muesca, por fuera del borde del nudo. Es lo primero que conviene mirar en las imágenes.
- **Los hitos** caen entre dos pasadas por cruces, en el medio: en un ápice o a media diagonal, lejos de los cruces, porque ahí sale el resto. La vuelta se cuenta hasta volver al comienzo, incluido (ver «Cómo se hizo el formato»). La última vuelta de cada pasada, menos la última pasada, termina donde empieza el paso a la siguiente. Con 3 × 4 y dos pasadas, los pasos de la especificación forman 0, 3, 3, 2, 22 y 4 cruces.
- **Las alturas** van por cada cruce de dos carriles: la de encima sigue arriba 0,6 más allá del eje de la de abajo, a lo largo de la cuerda, y las mesetas de los carriles de una banda se juntan. Es lo mismo que el experimento, pero medido a lo largo de la cuerda y no alrededor del tubo. Por eso la cuerda ideal de 3 × 4 con dos pasadas en radio 4 ya cumple con 55° (curvatura 1,26) y no con 60°, como decía la tabla del diseño: el experimento medía las mesetas en arco alrededor del tubo, que en una diagonal es más largo, y le quedaban más cerca. La plantilla sigue la regla del diseño y elige 55°. Los pasos cumplen igual con 60°.
- **Lo que cae a la mesa** se traza en cada paso, con el giro. El extremo corto que cuelga, si sale por la mitad de arriba del tubo, gira suave por la superficie hacia el costado que baja y cae en un cuarto de circunferencia que se aleja del tubo; si sale por la de abajo, sigue a lo largo del tubo mientras baja. El resto se aleja 2,2 del tubo en 3 diámetros siguiendo la cuerda, lo rodea hacia atrás y cae detrás del tubo. Al principio caía derecho, y vista desde arriba esa caída es un punto: al relajar aparecían cruces falsos.
- **Los cruces del tubo** se buscan en su superficie desenrollada y guardan su lugar en el mapa del nudo. Ese lugar da la vuelta a C / (4 senos), entre dos cruces: los cruces caen siempre en múltiplos de C / (2 senos) alrededor del tubo, también justo debajo de A, y cortando ahí un cruce saltaba 28 diámetros. Dos pasadas a menos de 3 diámetros a lo largo de la cuerda no cuentan como cruce (`CRUCE_MIN`): no pueden serlo, y salían donde la cuerda cae casi vertical al costado del tubo.
- **`nudos/plantillas/pasos.py`** construye los pasos de las dos plantillas igual y le pide a cada una su sólido, su cuerda y cómo buscar sus cruces (`geometria`). El amarre da el mismo `modelo.json`, byte a byte. `Resultado` y `modelo.json` llevan además el giro de cada paso de la cabeza de turco.
- **Resultado** con 3 cabos, 4 senos y dos pasadas en radio 4 (55°): los 6 pasos sin fallas, con separación de al menos 1,00, curvatura de al menos 1,15, estiramiento de hasta 0,8 % y nada dentro del tubo. El error, igual (curvatura 1,15). Construir el nudo tarda unos 30 segundos. Sin fallas también con 3 × 4 con una pasada (45°) y con tres (radio 5,5), 2 × 3 y 3 × 2 con dos pasadas, y 2 × 5, 4 × 5 (radio 6) y 3 × 7 (radio 6) con una.
- **Pendiente: 3 × 5 con dos pasadas no sale**, ni con radio 5, 5,5 ni 6. Su último cruce antes de A es por encima, así que la banda del seno vecino pasa por debajo de él y no le queda lugar para levantarse sobre el extremo corto. Habría que meterlo más lejos, al otro lado del ápice del seno vecino. Se deja para después de que Gabriel revise el remate en las imágenes, porque puede cambiar.

**Cómo se hizo la escena, la impresión y la hoja (11 de noviembre de 2026):** con el diseño, más estos detalles. Falta que Gabriel lo revise en las imágenes.
- **El tubo.** La escena lo dibuja con los datos de `Tubo.datos()`, de madera como el poste, a lo largo de x y centrado en x = 0, y el alto del encuadre lo incluye. El visor y la impresión usan la misma escena.
- **Las vistas.** Los pasos, el error y el terminado van en la vista de los pasos. Por delante, el terminado es el remate, girado como ese paso; por detrás, `Tubo.voltear` gira el tubo y el nudo media vuelta alrededor del eje: un giro rígido, que no se relaja ni se comprueba otra vez y suma 180° al giro. La ficha dice «Por detrás es como lo ves si giras el tubo media vuelta».
- **Los nombres.** Solo «Chicote», en la punta de la parte larga, y los dos extremos con remate, como desde el paso 2 del amarre.
- **El encuadre** va en la especificación: x de −7 a 11 e y de −9 a 9, el nudo con el tubo y el comienzo de lo que cae a la mesa. Lo que cae detrás del tubo sigue 3 diámetros por la mesa, y su punta queda fuera del encuadre en casi todos los pasos. El terminado, sin nada que cuelgue, se ve más grande.
- **La hoja de revisión** (`python -m nudos hoja cabeza-de-turco`) lleva, debajo de la de siempre, el tubo desenrollado de cada paso (`mapa` en `nudos/hoja.py`), desde el seno A, con cada cruce y su etiqueta. Lo que va más lejos del eje se dibuja encima y más oscuro, y lo que agrega el paso, en ámbar.
- **La especificación** (`specs/cabeza-de-turco.yaml`) tiene los 6 pasos, el error y los dos errores sin imagen, con texto provisional: falta el de la ficha.
- **Visto en las imágenes:** en el remate se resalta solo lo que agrega el chicote. El extremo corto metido, que es lo que más cambia, va azul, porque cada paso resalta un solo tramo de la cuerda. Se arregla según lo que decida Gabriel del remate.
- **Nudos publicados:** iguales que en 80e3619, los 4 modelos byte a byte y las 67 imágenes en RGB, con Edge. Una vez, `paso-1.png` del amarre salió con 20 píxeles distintos en 1 nivel mientras se construía otro nudo a la vez; impresa sola, salió igual. Construir la cabeza de turco dos veces da el mismo `modelo.json`, byte a byte.

**Lo que dijo Gabriel al revisar (11 de noviembre de 2026):** no entendió el nudo tejido de esta manera, y duda que un tubo más grueso, con los dos extremos en el seno A, lo arregle. Ya presentó el avance en la junta del grupo. Decidió dejar la cabeza de turco para el final: se sigue con el resto del plan y se vuelve a ella cuando todo lo demás esté terminado. Al volver, conviene empezar por ver con él qué parte no se entiende en las imágenes, antes de tocar la geometría. Lo hecho queda en `main` (formato, geometría, escena, impresión y hoja, con sus pruebas), y la nota de traspaso está fuera del repositorio, con las demás notas de las sesiones. Mientras tanto, `specs/cabeza-de-turco.yaml` sigue en `specs/` con texto provisional, y `construir_sitio` construye todas las especificaciones de esa carpeta: antes de la próxima publicación del sitio hay que dejarla fuera.

#### Punto de control B: después de T7 y T8

- [x] Los nudos del piloto están publicados, sin la cabeza de turco. (11 nov: Gabriel la dejó para el final; los otros cuatro ya están publicados.)
- [x] El formato de especificación queda congelado como v1 en `docs/formato-spec.md`. A partir de aquí, un cambio incompatible necesita un script de migración (ver abajo).
- [x] Revisión contigo antes de automatizar. (11 nov: Gabriel aprobó las tres propuestas de abajo.)

**Cómo se preparó (11 de noviembre de 2026; Gabriel aprobó las tres propuestas el mismo día):** el punto de control se cierra con los cuatro nudos publicados, sin la cabeza de turco.
- **El formato v1** está en `docs/formato-spec.md`, en «Versiones». Precisa qué cambio necesita migración.
  - Un cambio compatible agrega algo que ninguna especificación usa todavía, como un anfitrión, una plantilla o un campo opcional. Las especificaciones anteriores dan el mismo `modelo.json`, byte a byte, así que no hay nada que migrar: la versión sube a 1.1, 1.2…
  - Un cambio incompatible cambia algo que ya existe. Lleva un script de migración que reescribe todas las especificaciones en el mismo commit, y la versión sube a 2.
  - Lo que traen T10 (`estado`), T12 (`secciones`) y las tandas 3 a 5 (anfitriones y plantillas nuevos) son cambios compatibles. Sin esta distinción, cada anfitrión nuevo de la fase 4 llevaría un script de migración sin nada que migrar.
- **La cabeza de turco queda provisional:** el tubo, la plantilla y su variante pueden cambiar sin migración hasta que se publique, porque solo los usa su especificación.
- **Para dejarla fuera del sitio**, el sitio lleva solo los nudos de `publicados.txt`. `construir_sitio` construye esas especificaciones, y no todas las de `specs/`.
  - Publicar un nudo ya es agregarlo a `publicados.txt`: es el último paso de cada nudo. Hoy, en cambio, un nudo nuevo de `specs/` sale en línea con la siguiente publicación del sitio, y su dirección no está protegida hasta que alguien lo agrega a la lista.
  - No espera a T10 ni cambia el formato. El estado de T10 no alcanza solo: el ballestrinque, la vuelta de escota y el amarre están en línea sin el filtro 2, así que no llegan a `publicado`, y el sitio tendría que llevar también estados anteriores, como el de la cabeza de turco.
  - Para ver un nudo nuevo en el sitio antes de publicarlo, `python -m nudos sitio --con <slug>` lo agrega al sitio local. `scripts/publicar.sh` no usa esa opción.
  - Cambian `nudos/exportar.py`, `nudos/__main__.py`, `tests/test_sitio.py`, `CLAUDE.md`, `README.md` y el comentario de `publicados.txt`. La geometría y las pruebas de la cabeza de turco no se tocan.
  - **Cómo se hizo (11 nov):** `nudos_del_sitio`, en `nudos/exportar.py`, dice qué nudos lleva el sitio. Falla si falta la especificación de un nudo de `publicados.txt`. Con `--con cabeza-de-turco`, el sitio sale idéntico al de 378e9d4, archivo por archivo. Sin la opción, solo falta la cabeza de turco: su carpeta y su línea en `index.html` y `404.html`. Los nudos publicados quedan iguales a 378e9d4: los 4 modelos byte a byte y las 67 imágenes en RGB, con Edge. En la primera impresión salieron unos píxeles distintos en 1 nivel en `error.png` de la vuelta de escota, y salieron iguales al imprimirla otra vez. En la referencia, `prueba/paso-7-arriba.png` del amarre tenía 2 píxeles distintos en 1 nivel: impresa otra vez desde 378e9d4, salió igual que ahora. Es la variación rara del navegador de T7c. En la suite, 341 pruebas: falló una vez `test_con_mejoras_dibujar_dos_veces_da_lo_mismo`, que dibuja la misma imagen dos veces, por esa misma variación, y pasó al correr sola.

### Fase 3: el paso de IA y la operación

#### T9: Skill nudo-nuevo

**Descripción:** crear una skill de Claude, guardada en la cuenta de Gabriel y con su fuente en el repositorio, que toma la carpeta de entrada de un nudo (imágenes, descripción y enlace a la fuente) y hace lo siguiente:
- Elige el tipo de generador.
- Escribe el borrador de la especificación.
- Construye el modelo.
- Produce una hoja de revisión privada, con la fuente junto a los renders y la secuencia de cruces de cada paso.

La skill no copia texto de la fuente ni publica imágenes de la fuente.

**Criterios de aceptación:**
- [x] Pruebas doradas: a partir de las entradas originales del as de guía y de la vuelta de escota, la skill produce especificaciones con las mismas secuencias de cruces ya validadas. (12 nov: con el criterio que decidió Gabriel; la vuelta de escota, con la lectura que Gabriel aceptó como el mismo nudo.)
- [x] Con un nudo nuevo, el ocho, el borrador construye y pasa la validación automática, y tus correcciones quedan registradas. (12 nov: sin correcciones.)
- [x] La hoja de revisión queda en `revision/`, fuera de git.

**Verificación:**
- [x] `pytest tests/test_dorados.py`
- [x] Manual: ejecutar la skill con las entradas del ocho y revisar la hoja.

**Dependencias:** Punto de control B

**Archivos:** `skills/nudo-nuevo/SKILL.md`, `docs/formato-spec.md`, `nudos/revision.py`, `tests/test_dorados.py`. Con el diseño de abajo, la skill va en `.claude/skills/nudo-nuevo/SKILL.md`, y además: `nudos/__main__.py` y `tests/dorados/`.

**Tamaño:** M

**Diseño (12 de noviembre de 2026, antes de implementar; Gabriel lo aprobó el mismo día con las cuatro propuestas del final).**

- **Dónde vive la skill:** en `.claude/skills/nudo-nuevo/SKILL.md`, dentro del repositorio. El plan decía `skills/nudo-nuevo/`, con una copia guardada en la cuenta de Claude. Claude Code carga solas las skills de `.claude/skills/` en cada sesión que trabaja en el repositorio, también en un worktree. Así no hay que subirla ni mantener dos copias, y cada cambio de la skill queda en git junto al código que usa.
- **Qué hace** `/nudo-nuevo <slug>`, en este orden:
  1. Lee `entradas/<slug>/`: las imágenes y `info.txt` o `fuente.md`. Son entrada: no copia su texto ni sus imágenes a ninguna parte del repositorio.
  2. Elige el generador: libre, con una cuerda o varias; sobre un anfitrión que ya existe (hoy, el poste), o con una plantilla que ya existe (hoy, la del amarre cuadrado). Si el nudo necesita un anfitrión o una plantilla que no existe, se detiene y lo dice, porque eso es una tarea de código, como T5 o T7, y no un borrador.
  3. Lee las imágenes paso a paso y escribe `specs/<slug>.yaml` con `estado: borrador`: los segmentos, los pasos con su secuencia, el error común, el terminado y el texto de la ficha, en tuteo, propio y sin términos de ninguna sección. Sigue `docs/formato-spec.md` y usa los nudos publicados como ejemplo.
  4. Construye con `python -m nudos construir <slug>` y corrige la geometría hasta que no queden fallas. Si la secuencia medida no coincide con la declarada, vuelve primero a la imagen y no ajusta la secuencia para que coincida: un cruce mal leído es el error que las pruebas no ven.
  5. Arma la hoja de revisión con `python -m nudos revision <slug>` y se detiene para que Gabriel la revise. El nudo sigue en `borrador`: pasa a `modelado` cuando Gabriel lo aprueba.
- **La hoja de revisión** (`nudos/revision.py`) es una página HTML en `revision/<slug>/`, que ya está fuera de git. Por cada paso pone, lado a lado, las imágenes de la fuente que le corresponden, el paso dibujado desde arriba y a 55°, y la secuencia declarada junto a la medida. La skill anota en `revision/<slug>/pasos.yaml` qué imágenes de la fuente usó en cada paso. La página enlaza las imágenes de `entradas/`, sin copiarlas.
- **Las pruebas doradas** (`tests/test_dorados.py`): la skill corre sobre las entradas del as de guía y de la vuelta de escota, y sus borradores se guardan en `tests/dorados/`. La prueba los carga, los construye sin fallas y compara la secuencia de cada paso con la de la especificación validada. No importa cómo se llaman los cruces: los dos se renumeran en el orden en que aparecen. También compara los cruces del error común.
  - La prueba no corre la skill, porque la skill es Claude leyendo imágenes. Comprueba lo que la skill produjo la última vez: cuando la skill cambia, se corre otra vez y se guardan los borradores nuevos.
  - Para que la corrida sea a ciegas, la hace una sesión nueva en un worktree sin `specs/as-de-guia.yaml` ni `specs/vuelta-de-escota.yaml`. Si no, la skill podría copiarlos.
  - Si la skill divide los pasos de otra manera que la especificación validada, la prueba falla, y Gabriel decide si la división nueva es mejor.
  - Los borradores dorados llevan el texto que escribió la skill, que es propio, como el de cualquier especificación.
- **El ocho** es el primer nudo nuevo. La skill escribe su borrador y Gabriel revisa la hoja. Sus correcciones se anotan aquí, en T9: qué cruce o qué texto cambió y por qué. Lo que se repita pasa a la skill como regla, para que el borrador siguiente no lo repita. El ocho sigue después con la tanda 1: su filtro 1 y su publicación son de esa tanda.
- **Lo que no cambia:** el formato, porque la skill escribe v1.1; los nudos publicados, y la cabeza de turco.
- **Preguntas para Gabriel:**
  1. ¿La skill va en `.claude/skills/nudo-nuevo/`, en vez de en `skills/` y subida a tu cuenta?
  2. ¿La corrida dorada la hace una sesión nueva en un worktree sin las dos especificaciones validadas? Es la manera que veo de que sea a ciegas.
  3. ¿Los borradores dorados se guardan en git, en `tests/dorados/`?
  4. ¿Tus correcciones del ocho se anotan en el plan, y las que se repitan pasan a la skill como reglas?
- **Lo que decidió Gabriel (12 de noviembre): las cuatro propuestas.** La skill va en `.claude/skills/nudo-nuevo/`; la corrida dorada la hace una sesión nueva en un worktree sin las dos especificaciones validadas; los borradores dorados van en git, en `tests/dorados/`, y sus correcciones del ocho se anotan aquí, y las que se repitan pasan a la skill.

**Cómo se hizo la hoja, la comparación y la skill (12 de noviembre de 2026):** con el diseño, más estos detalles. Faltan la corrida dorada y el ocho.
- **La hoja de revisión** (`python -m nudos revision <slug>`, `nudos/revision.py`) construye el nudo, guarda su `modelo.json` y arma `revision/<slug>/index.html`. Necesita el modelo en memoria y no solo `modelo.json`, porque ahí está la secuencia declarada además de la medida. Cada paso se dibuja con `nudos/hoja.py`, desde arriba y a 55°, y una secuencia distinta sale en rojo, como las fallas, arriba. Las imágenes de la fuente se enlazan con una ruta relativa, o con su dirección completa si están en otra unidad. En un worktree las entradas no están, y `NUDOS_ENTRADAS` dice dónde buscarlas. Sin `pasos.yaml`, la página muestra arriba todas las imágenes de la fuente. Probada con el as de guía y sus 8 imágenes de `entradas/`.
- **`datos_json`** (`nudos/construir.py`) es el contenido de `modelo.json`, aparte de `guardar`, que lo escribe. La hoja lo usa para dibujar cada paso como la hoja de siempre.
- **La comparación** de las pruebas doradas está en `nudos/dorados.py`: `renumerar` numera los cruces en el orden en que aparecen, y `diferencias` dice en qué difiere un borrador de la especificación validada: el número de pasos, las cuerdas, la secuencia de cada paso, cómo se reparten los cruces entre las cuerdas y el error común. `tests/test_dorados.py` la prueba con el as de guía y la vuelta de escota con otras etiquetas, un cruce al revés, un paso menos y otro error. Las pruebas de los borradores dorados se agregan con ellos.
- **La skill** (`.claude/skills/nudo-nuevo/SKILL.md`) sigue los pasos del diseño: leer la fuente, elegir el generador, decidir los pasos, leer los cruces, trazar, el error y el texto, construir y corregir, y la hoja con su informe. Tiene una sección para la corrida dorada y otra, vacía todavía, para las reglas que salgan de las correcciones de Gabriel.
- **Nudos publicados:** iguales a 378e9d4, los 4 modelos byte a byte (con `datos_json`) y las 67 imágenes en RGB, con Edge, y el sitio igual. Pasan las 371 pruebas.

**El ocho, el primer borrador de la skill (12 de noviembre de 2026):** `specs/ocho.yaml`, en `borrador`, con su hoja en `revision/ocho/`. Falta que Gabriel lo revise.
- **Lo que leí.** Tres pasos: una vuelta con el chicote por encima del firme (imágenes 1 y 2), el chicote por debajo del firme (imágenes 5 y 3, que van en otro orden que sus números) y el chicote por la vuelta, que entra por encima y sale por debajo (imagen 4, el nudo ya ajustado). No hay imagen del chicote entrando a la vuelta, así que los cruces 3 y 4 los leí en el nudo terminado. La secuencia del último paso, `2O 1U 4O 3U 1O 2U 3O 4U`, alterna, como el ocho. Fuera del repositorio comprobé con los 3-coloreos que es un ocho y no un nudo simple.
- **El error común** es el que advierte la fuente: meter el chicote por la vuelta de abajo hacia arriba, con los cruces 3 y 4 al revés. Con los 3-coloreos, sale un nudo simple. Ninguna imagen lo muestra.
- **Construir** salió sin fallas al primer intento: separación de al menos 0,99, curvatura de 1,13 y estiramiento de hasta 1,3 %. La ficha se arma y cabe, sin términos de ninguna sección.
- **Lo que cambió al usar la skill.** La hoja de revisión mostraba las secuencias como las numera la construcción, en el orden en que aparecen los cruces, y no con las etiquetas de la especificación. Ahora usa las de la especificación, que son las que se comparan de un paso a otro. A la skill le agregué que las imágenes se ordenan por lo que muestran y no por el nombre del archivo, que un paso sin imagen se lee en el nudo terminado y que un cruce se amplía en una copia fuera de `entradas/`. `python -m nudos estado` dice ahora que a un borrador con todo el texto le falta la revisión de Gabriel. Las pruebas de T10 ya no suponen qué nudos tienen especificación.
- **Nudos publicados:** los 4 modelos, iguales a 378e9d4 byte a byte. Pasan las 372 pruebas; se saltan las de construir la cabeza de turco y el ocho, que son borradores.

**La corrida dorada (12 de noviembre de 2026):** la hizo una sesión nueva, en un worktree sin las dos especificaciones validadas. Sus borradores están en su rama, `claude/competent-aryabhata-2dc24a` (commit 4aa97d2, `tests/dorados/`), y todavía no en `main`. Los dos construyen sin fallas. La comparación (`nudos/dorados.py`) la hizo después la sesión de `main`, leyendo los borradores desde ese worktree:
- **As de guía:** el nudo terminado y el error común son idénticos a los validados, y cada paso del borrador tiene la secuencia de un paso validado. Solo cambia la división: 5 pasos en vez de 7. El borrador no tiene «Acerca el chicote», que no forma cruces, ni el paso intermedio «Vuelve por encima».
- **Vuelta de escota:** 5 pasos en vez de 4, porque el borrador tiene dos pasos sin cruces al comienzo. La gruesa cruza igual, pero la delgada cruza las dos piernas del seno en el orden contrario. Es el lugar donde la sesión anotó su duda: ahí se tapan las tres cuerdas. Falta saber si es el mismo nudo dibujado de otra manera o uno equivocado. La comparación de los dos nudos terminados está en `revision/dorados/vuelta-de-escota-comparada.png`, fuera de git.
- **Una fuga:** un script de diagnóstico de esa sesión, corrido desde fuera de su worktree, importó el `nudos` de A: y cargó la vuelta de escota validada. Vio que tiene 4 pasos y el error en el 4, pero no sus secuencias. Su borrador ya tenía 5 pasos y el error en el 5, y después solo cambió la geometría.
- **Lo que le faltó a la skill,** según esa sesión: cómo separar una cuerda que pasa justo sobre un cruce (dos lecturas dan la misma cuerda real y secuencias distintas); que en un worktree un script que no corre con `-m` desde su raíz usa el `nudos` de A:; que las fallas digan dónde ocurren y que la hoja dibuje el reverso; de dónde sacar el error común si la fuente no lo trae, y si va un paso de preparar la cuerda, sin cruces.
- **Lo que decidió Gabriel (12 de noviembre):** las pruebas doradas no exigen la misma división de los pasos, porque esa es una decisión de cómo enseñar el nudo y no de cómo leer los cruces. Exigen que cada paso del borrador sea un paso validado, en el mismo orden; que cada cruce sea siempre el mismo cruce validado; el mismo nudo terminado y el mismo error común. Después dijo que la vuelta de escota del borrador es el mismo nudo que la validada y que los dos borradores vienen a `main`.
- **Cómo se hizo:** `diferencias` (`nudos/dorados.py`) compara así, con pruebas para otra división de los pasos, un paso de más sin cruces, pasos en otro orden, un cruce que cambia de nombre entre pasos y otro error. Con ese criterio, el borrador del as de guía no tiene diferencias. El de la vuelta de escota difiere en el último paso, y por eso también en el error común.
- **Lo que le faltó a la skill, corregido:** en `nudos/libre.py`, las fallas de separación y de estiramiento dicen cerca de qué punto ocurren, como ya lo decía la de curvatura. La hoja de revisión dibuja el nudo terminado por detrás. La skill avisa del `nudos` de A: en los scripts de un worktree, dice qué hacer con una cuerda que pasa justo sobre un cruce y de dónde sacar el error común cuando la fuente no lo trae. Queda para Gabriel si va un paso de preparar la cuerda, sin cruces.
- **Nudos publicados:** iguales a 378e9d4, los 4 modelos byte a byte y las 67 imágenes en RGB, con Edge, y el sitio igual. Pasan las 377 pruebas.
- **Los borradores en `main`** (12 nov, con permiso de Gabriel): el commit de la corrida, solo con `tests/dorados/`, entró con `cherry-pick` (8cdee59). `tests/test_dorados.py` comprueba que los dos construyen sin fallas y los compara con las especificaciones validadas. El as de guía no tiene diferencias. La vuelta de escota tiene las tres que Gabriel aceptó, porque es el mismo nudo, y se exigen tal cual (`ACEPTADAS`): cualquier otra, o que una de ellas desaparezca, hace fallar la prueba.
- **El paso de preparar la cuerda** (Gabriel, 12 nov): sí va. El primer paso prepara la cuerda, sin cruces. Está en la skill, en «Decide los pasos».
- **El ocho** (Gabriel, 12 nov): «todo bien», sin correcciones. Pasa a `modelado`. Su filtro 1 y su publicación son de la tanda 1.
- **La suite:** pasan 383 pruebas; se salta la de construir la cabeza de turco, que es un borrador. Desde la última comparación no cambió el código que construye e imprime los nudos publicados.

#### T10: Estado de producción y registro de pruebas

**Descripción:** agregar a la especificación el campo de estado y el registro de los dos filtros. Cada prueba guarda la fecha, el rol del probador y un código anónimo, para no repetir probador en un nudo que ya conoce. Generar una tabla con el estado de los 35 nudos.

**Criterios de aceptación:**
- [x] `python -m nudos estado` muestra los 35 nudos con su estado y qué los bloquea.
- [x] Una prueba impide marcar un nudo como `publicado` si no tiene los dos filtros registrados.
- [x] El registro solo acepta roles y códigos, no nombres.

**Verificación:**
- [x] `pytest tests/test_estado.py`
- [x] `python -m nudos estado`

**Dependencias:** T4

**Archivos:** `nudos/spec.py`, `nudos/estado.py`, `tests/test_estado.py`. Además, `config/edicion-1.yaml`, `nudos/ficha.py`, `nudos/__main__.py`, las cuatro especificaciones publicadas y `docs/formato-spec.md`.

**Tamaño:** S

**Cómo se hizo (11 de noviembre de 2026):**
- **El campo `estado`** es opcional, y sin él una especificación está en `borrador`. Así es un cambio compatible del formato, que pasa a v1.1 sin migración. El as de guía está en `publicado`; el ballestrinque, la vuelta de escota y el amarre, en `cuerda-ok`; la cabeza de turco no lo lleva, así que es un borrador, porque su texto es provisional.
- **Qué pide cada estado** está en `docs/formato-spec.md`, en «Estado». `modelado` pide lo que la ficha necesita de la especificación (`faltan_textos`, que ahora usa también `nudos/ficha.py`), y que construya sin fallas. `cuerda-ok` y `novato-ok` piden que el último registro de su filtro esté aprobado. `publicado` pide además estar en `publicados.txt`. Estar en el sitio no basta para estar en `publicado`: los tres nudos sin filtro 2 están en línea y siguen en `cuerda-ok`.
- **Lo comprueban `nudos/estado.py` y `tests/test_estado.py`,** no la carga de la especificación. Si una prueba no pasa, el nudo sigue construyendo y se puede corregir; lo que falla es la suite, y `python -m nudos estado` dice qué falta. Las pruebas construyen sin fallas los nudos de `modelado` o más, con los modelos de `conftest.py` cuando los hay. La orden no los construye, porque con 35 nudos tardaría minutos; hoy tarda menos de un segundo.
- **Los 35 nudos** están en `config/edicion-1.yaml`, por tanda, con el slug de su carpeta en `entradas/`. Una prueba comprueba que son 35, sin repetir, y que cada especificación y cada nudo publicado están en la lista.
- **Los probadores.** El registro ya aceptaba solo el rol y un código desde T4: no hay campo `nombre`, y el código es como P01. El rol es texto libre que describe a la persona sin nombrarla. La orden lista cada código con los nudos que ya probó, y el estado marca como problema que un mismo código repita el filtro 2 de un nudo: si no pasa, se repite con otra persona.
- **Nudos publicados:** iguales a 378e9d4, los 4 modelos byte a byte y las 67 imágenes en RGB, con Edge; el sitio, igual que sin T10. En la suite, 361 pruebas: falló una vez `test_dibujar_dos_veces_da_las_mismas_imagenes` y pasó al correr sola. Es la variación rara del navegador, que hoy salió en las dos corridas de la suite, cada vez en una prueba distinta de las que dibujan dos veces lo mismo.

#### Punto de control C: después de T9 y T10

- [x] Las pruebas doradas pasan, y un nudo nuevo salió de la skill con correcciones menores. (12 nov: el ocho, sin correcciones.)
- [x] Decidir si se usan subagentes en paralelo para los borradores de la tanda 1. (12 nov: Gabriel aprobó la propuesta de abajo.)

**Propuesta (12 de noviembre de 2026; Gabriel la aprobó el mismo día):** sí en paralelo, pero en sesiones aparte y no en subagentes, de dos o tres a la vez.
- **Una sesión por nudo,** cada una en su worktree, como la corrida dorada. Corre `/nudo-nuevo <slug>`, deja el borrador en su rama y la hoja de revisión en su worktree. A diferencia de un subagente, Gabriel puede abrirla, ver lo que hizo y corregirla ahí mismo.
- **De dos o tres a la vez:** los filtros humanos marcan el ritmo. No conviene tener más borradores esperando revisión que los que Gabriel alcanza a revisar y atar.
- **Cuando Gabriel aprueba la hoja,** el borrador entra a `main` y pasa a `modelado`. Después vienen el filtro 1 y la publicación, en la carpeta de A:, de a un nudo.
- **La tanda 1** son el simple, el ocho doble, el as de guía español, la mariposa alpina, la margarita, el arnés de hombre y la silla de bombero; el ocho ya está en `modelado`. La silla de bombero va con D1. El ocho, que Gabriel aprobó antes de la regla del paso de preparar la cuerda, sigue con sus 3 pasos.

### Fase 4: las tandas 1 a 4

**Las tandas y la carpeta de `entradas/` de cada nudo** (la propuesta de la fase 4; estuvo en el plan hasta el 29 nov):

Cada nudo es una tarea pequeña con la misma definición de terminado. Se trabaja por tandas agrupadas por tipo de generador, para reutilizar lo construido en el piloto.

| Tanda | Tipo | Nudos |
|---|---|---|
| 1 | Libres, una cuerda | simple, ocho, ocho doble, as de guía español, mariposa alpina, margarita, arnés de hombre, silla de bombero (requiere D1) |
| 2 | Libres, dos cuerdas o dos extremos | rizo, pescador, pescador doble, nudo aguja (el del manual de la Tropa) |
| 3 | Sobre anfitrión | ballestrinque doble (*rolling hitch*), leñador o vuelta de braza, media llave y dos cotes, fugitivo, tensor (*trucker's hitch*), tensor ajustable (*tautline hitch*, sobre una estaca), constrictor, nudo de liberación rápida (*mooring hitch*), presilla de alondra, prusik |
| 4 | Plantillas | amarre redondo, amarre diagonal, amarre trípode, refuerzo de cabo, adujado, puño de mono |
| 5 | Anfitriones especiales | eslinga de barril, eslinga de andamio (requiere D1), vuelta de cornamusa (*cleat hitch*, sobre una cornamusa) |

El ocho doble, el tensor ajustable y la vuelta de cornamusa se agregaron el 9 de noviembre de 2026: no estaban en la lista original y Gabriel los sumó a `entradas/`.

**Entradas de cada nudo.** Desde el 9 de noviembre de 2026, cada nudo tiene en `entradas/` una carpeta con el nombre de su especificación. Si hay varios métodos, cada uno va en una subcarpeta. Si la entrada es una página del manual de la Tropa, la carpeta solo tiene un `fuente.md` que dice cuál. `entradas/LEEME.md` lo explica.

| Nudo | Tanda | Carpeta en `entradas/` |
|---|---|---|
| As de guía | T1 | `as-de-guia` |
| Ballestrinque | T5 | `ballestrinque/con-el-chicote`; también `con-dos-gazas` y `con-dos-cotes`, otros métodos |
| Vuelta de escota | T6 | `vuelta-de-escota` |
| Amarre cuadrado | T7 | `amarre-cuadrado` |
| Cabeza de turco | T8 | `cabeza-de-turco` |
| Simple | 1 | `simple` |
| Ocho | 1 | `ocho` |
| Ocho doble | 1 | `ocho-doble` |
| As de guía español | 1 | `as-de-guia-espanol` |
| Mariposa alpina | 1 | `mariposa-alpina` |
| Margarita | 1 | `margarita` |
| Arnés de hombre | 1 | `arnes-de-hombre` |
| Silla de bombero | 1 | `silla-de-bombero` |
| Rizo | 2 | `rizo` |
| Pescador | 2 | `pescador` (apunta a la página 01 del manual de la Tropa) |
| Pescador doble | 2 | `pescador-doble` |
| Nudo aguja | 2 | `nudo-aguja` (apunta al manual de la Tropa) |
| Ballestrinque doble | 3 | `ballestrinque-doble` (apunta al manual de la Tropa) |
| Leñador o vuelta de braza | 3 | `vuelta-de-braza` |
| Media llave y dos cotes | 3 | `media-llave-y-dos-cotes` |
| Fugitivo | 3 | `fugitivo` |
| Tensor (*trucker's hitch*) | 3 | `tensor` |
| Tensor ajustable (*tautline hitch*) | 3 | `tensor-ajustable` |
| Constrictor | 3 | `constrictor/con-el-chicote`, `constrictor/torciendo` |
| Nudo de liberación rápida (*mooring hitch*) | 3 | `nudo-de-liberacion-rapida` |
| Presilla de alondra | 3 | `presilla-de-alondra/con-el-chicote`, `presilla-de-alondra/con-gazas` |
| Prusik | 3 | `prusik` |
| Amarre redondo | 4 | `amarre-redondo` |
| Amarre diagonal | 4 | `amarre-diagonal` |
| Amarre trípode | 4 | `amarre-tripode` |
| Refuerzo de cabo | 4 | `refuerzo-de-cabo` |
| Adujado | 4 | `adujado` |
| Puño de mono | 4 | `puno-de-mono` |
| Eslinga de barril | 5 | `eslinga-de-barril` |
| Eslinga de andamio | 5 | `eslinga-de-andamio` |
| Vuelta de cornamusa | 5 | `vuelta-de-cornamusa` |

Después de cada tanda hay un punto de control:
- Todos los nudos de la tanda están publicados.
- Toda la suite pasa, sin regresiones en los nudos anteriores.
- Revisión contigo.

**Qué se puede paralelizar:** los borradores de especificación, con subagentes. Los filtros humanos no se pueden paralelizar y marcan el ritmo real.

**Tanda 1 (12 de noviembre de 2026):** los borradores los hacen sesiones aparte con la skill, como se decidió en el Punto de control C. El ocho salió en T9, y el simple, el ocho doble y la mariposa alpina, de las tres primeras sesiones.
- **El ocho doble es la gaza en ocho** (Gabriel): una sola gaza fija en el extremo. Las imágenes R1 a R5 de `entradas/ocho-doble` la atan; desde la R6 siguen con el ocho de dos gazas, que no va.
- **Lo que pidió Gabriel al revisar el ocho doble y la mariposa: que el nudo quede más tallado.** Los borradores salen sueltos, con los lazos abiertos, y así confunden; la mariposa, sobre todo. El apretado de T7c no lo arregla, porque solo acorta la cuerda a menos de 6 diámetros de un cruce: en la mariposa, la cuerda del nudo bajó apenas de 172,6 a 155,7 diámetros, y los dos lazos grandes del cuerpo quedaron igual.
  - La skill dice ahora cómo dibujar el nudo tallado: donde la cuerda real se toca, los tramos van a 1,1 o 1,3 diámetros; las vueltas del cuerpo, cerradas, con radio de 1 a 2; solo la gaza, el firme y el chicote van grandes, y el último paso se parece a la foto del nudo armado.
  - La hoja de revisión muestra el terminado apretado, el de la ficha, con cuánto se acortó la cuerda, y las medidas de cada paso, para ver lo que se acerca al límite sin llegar a falla.
  - Los cuatro borradores (el ocho, el simple, el ocho doble y la mariposa) se vuelven a dibujar tallados, y Gabriel revisa otra vez sus hojas. Los nudos publicados no cambian.
  - **El ocho, redibujado:** el cuerpo del nudo, al 90 % alrededor de su centro, con el firme y el chicote igual de largos. Construye sin fallas, con un estiramiento de hasta 1,3 %; al 80 % la cuerda se estiraba más de 2 % en el lazo de abajo. Apretado, la cuerda del nudo baja ahora de 58,9 a 42,9 diámetros; antes bajaba de 67,9 a 48,6. Su terminado apretado ya se veía tallado antes, así que el cambio está sobre todo en los pasos.
- **Lo que dijeron las sesiones de la skill,** que ya está en ella: qué hacer si las imágenes son de otro nudo, con un nudo que la fuente ata en la mano, con uno sin chicote y con uno de cuerda doble; cómo unir los segmentos entre pasos, y una duda `general` en `pasos.yaml`.
- **Queda como tarea de código:** que un nudo sin chicote, como la mariposa, no lleve «Chicote» en su segundo firme. Hoy el formato recorre la cuerda desde un firme hasta un chicote. Ya está hecha: ver «Un nudo en medio de la cuerda», abajo.
- **Los borradores redibujados** (12 nov): el simple, el ocho doble y la mariposa alpina, tallados, y Gabriel aprobó sus hojas. Entraron a `main` con `cherry-pick` y están en `modelado`, como el ocho.
  - **La mariposa lleva un paso 7, «Saca la gaza».** En R9 la gaza queda encerrada bajo el cruce de los dos tramos de arriba, y el apretado se la comía. En R10 sus dos patas pasan por encima de esos tramos: son los cruces 11 a 14. Con ese paso, la gaza sale larga también en el terminado apretado.
  - **Las fichas no cabían** en el ocho doble y la mariposa. Se acortó el texto sin cambiar lo que dice, y la skill pide ahora armar la ficha antes del informe.
  - Pasan 388 pruebas.
- **Filtro 1 y publicación** (12 y 13 nov): Gabriel ató el simple, el ocho, el ocho doble y la mariposa alpina con las fichas de c2627a8, y los cuatro pasaron; están en `cuerda-ok`. Antes de publicar entró `dos_firmes` (formato v1.2, c51bea8): en la mariposa, los dos extremos llevan «Firme», sin cambiar su cuerda ni sus cruces. Los cuatro están en `publicados.txt` y en el sitio desde el 13 nov, construido desde f9cb4fc (`gh-pages` 7d01b76). Los cuatro visores cargan en línea con todos sus recursos; el único 404 de la consola es el ícono que el navegador pide en la raíz del dominio, fuera del sitio.
- **Los últimos cuatro** (13 nov): el as de guía español, la margarita, el arnés de hombre y la silla de bombero salieron de tres sesiones y de una cuarta después; Gabriel aprobó sus hojas, los ató con las fichas de eb656c7 y pidió publicarlos. Están en `cuerda-ok` y en el sitio, construido desde 337c763 (`gh-pages` 1a7e82e), con sus cuatro visores revisados en línea. La margarita estrena la familia «De acortamiento». Lo que encontraron sus sesiones está en la skill: el radio mínimo de 1,2 en las curvas del trazado, el espacio para una cuerda tejida, el límite de 2,5 diámetros para un cruce entre pasos, el borde del apretado en la punta de una gaza y el resaltado de un solo tramo.

**Punto de control de la tanda 1 (13 de noviembre de 2026; Gabriel lo cerró el mismo día y pidió arrancar la tanda 2):**
- **Los ocho nudos están en el sitio** y en `cuerda-ok`, con su filtro 1. Ninguno llega a `publicado`, porque el filtro 2 sigue en pausa desde el 9 de noviembre. `python -m nudos estado` lo muestra.
- **La suite pasa:** 398 pruebas, sin regresiones. Los cuatro nudos del piloto siguen iguales a la referencia de 378e9d4 en la última comparación (c51bea8, al entrar `dos_firmes`), y desde entonces no cambió el código que los construye.
- **Lo que conviene revisar:**
  - Tres números ABOK sin confirmar: el simple (46), el arnés de hombre (153) y la silla de bombero (1100).
  - El ocho sigue con 3 pasos, sin el paso de preparar la cuerda que pide la regla nueva.
  - En el as de guía español apretado, el tramo de abajo cuelga un poco; las imágenes de la silla de bombero salen chicas, porque el nudo es ancho.
  - El filtro 2: la propuesta pendiente es retomarlo al menos una vez por tipo de nudo antes de su tanda. La tanda 2 es la de dos cuerdas o dos extremos, así que su probador sería el de la vuelta de escota.
  - La tarea aparte de las pruebas de dibujo que fallan por el navegador: falló una vez en casi cada corrida de la suite.
- **Lo que viene, la tanda 2:** el rizo, el pescador y el nudo aguja, este último con la página del manual de la Tropa como entrada (D9). Con la misma forma de trabajar: una sesión por nudo, de a tres.
- **Un nudo en medio de la cuerda** (12 nov): que la mariposa no lleve «Chicote» en su segundo firme. Gabriel aprobó el diseño antes de implementarlo.
  - **Cómo se hizo:** con un campo opcional, `dos_firmes: true` (formato v1.2, un cambio compatible). Solo cambia los nombres: en las imágenes, el visor y la ficha, los dos extremos llevan «Firme» y ninguno «Chicote». El primero va donde la cuerda entra al encuadre y el otro, donde sale o, si no sale, junto a su final (`render/escena.js`). Las imágenes del error común también llevan los dos. La cuerda, los cruces, el remate del final y el apretado no cambian: después de su último cruce, el otro firme sigue siendo la cola, que el nudo arrastra. Por ahora solo un nudo de una sola cuerda y sin plantilla lleva `dos_firmes`: con varias cuerdas, cada una ya lleva su nombre, y en un nudo de plantilla la plantilla dice qué nombres lleva cada paso.
  - **La mariposa** lleva `dos_firmes: true`, y su texto dice «el otro firme» donde decía «el chicote». Su `modelo.json` solo cambia en el texto de los pasos, y la ficha sigue cabiendo. La skill `nudo-nuevo` dice ahora que un nudo en medio de la cuerda lleva `dos_firmes` y que su texto no dice «chicote».
  - **Los nudos publicados no cambian:** se construyeron e imprimieron desde `main` antes del cambio y después en la rama, y sus `modelo.json` son iguales byte a byte, igual que sus 67 imágenes en RGB, incluidas las de la página de prueba.
  - Pasan 394 pruebas. La que dibuja dos veces la misma imagen falló una vez en la suite, que corría junto con la impresión de los publicados, y pasó al correrla sola: es la variación conocida del navegador.

**El destorcedor del nudo aguja (tanda 2).** El nudo aguja de la página 25 del manual de la Tropa se ata al ojo de un destorcedor. En el dibujo, el destorcedor es un disco parado sobre la mesa: la cuerda le da media vuelta por fuera, a ras de la mesa, y el nudo se hace en el firme, a unos 10 diámetros de él. Ninguno de los anfitriones que había sirve: el poste es una barra horizontal de madera. El 13 de noviembre, Gabriel eligió un anfitrión nuevo, un cilindro corto parado sobre la mesa como ojo del destorcedor. Es una tarea de código, como T5.

**Diseño (14 de noviembre de 2026; Gabriel lo aprobó el mismo día):**
- **El tipo y sus medidas:** `anfitrion: {tipo: destorcedor, radio: 1.5, alto: 2}`. Es un cilindro de eje vertical en x = y = 0, apoyado en la mesa, de `radio` y `alto` en diámetros de cuerda. Está fijo en el origen, como el centro de la cruz y del tubo, para tener menos campos y para que al voltear el nudo quede en el mismo lugar (ver abajo).
  - `radio` es de medio diámetro de cuerda o más, como los demás anfitriones. En el dibujo del manual, el disco mide unas siete cuerdas de ancho, como un destorcedor de verdad junto a un sedal. El radio del nudo aguja se elige al dibujarlo: si conviene, más chico, para que el nudo no salga chico en la ficha.
  - `alto` tiene que ser mayor que 1, para que la cuerda que lo rodea, que va a ras de la mesa, no quede por encima de él. Solo cambia el dibujo; la cuerda nunca pasa por encima.
- **Los segmentos van sobre la mesa,** como `[x, y]`. Un segmento `{poste: …}` con el destorcedor es un error al cargar. La cuerda que lo rodea se traza con su eje a `radio + 0,5` del centro, o un poco más, con puntos cada medio diámetro, para que la curva suave no lo corte por dentro.
- **Cómo se construye:** como un nudo libre (`nudos/libre.py`), con la misma curva, la misma elevación en los cruces y la misma relajación, con gravedad y suavizado. La diferencia es que, en la relajación, la cuerda no puede entrar en el destorcedor: después de cada corrección de choques, lo que entró se empuja hacia afuera en el plano de la mesa, hasta tocarlo, a cualquier altura (`empujar`, como el del poste). La comprobación agrega la del poste: la cuerda no entra en él más de 0,05 diámetros (`penetracion`).
- **Los cruces** se buscan en la proyección desde arriba, como sin anfitrión: la cuerda no sale de la mesa, así que no hace falta ninguna superficie desenrollada.
- **El nudo terminado por detrás** se voltea como sin anfitrión (`libre.voltear`): la cuerda se voltea como una página, se vuelve a relajar con el destorcedor y todos los cruces quedan al revés. Como el destorcedor está en x = 0 y es simétrico, volteado queda en el mismo lugar. Se mira desde arriba, como los nudos sin anfitrión, y no desde el otro lado, como el poste: un nudo plano mirado desde el otro lado de la mesa sigue mostrando su cara de arriba. La ficha dice: «Por detrás es como lo ves si volteas el nudo con el destorcedor como la página de un libro».
- **El apretado** es el de un nudo libre, por delante y por detrás, con el destorcedor empujando la cuerda y la comprobación de penetración en cada ronda. Si la gaza que lo abraza queda a menos de 6 diámetros de un cruce, se acorta y se ajusta alrededor del destorcedor, sin entrar en él.
- **En la escena** (`render/escena.js`), un cilindro de metal, gris acero (metálico y algo brillante, para que no se confunda con la madera de los palos), parado en el origen, de la mesa hasta `alto`. Echa y recibe sombra, y su eje entra a la sombra de contacto como el de los palos. `altoDeEncuadre` cuenta su alto. Lo ve también el visor del sitio, que usa la misma escena. Si en las imágenes de prueba no se reconoce como un destorcedor, se le puede dar después la forma de una argolla gruesa sin cambiar el formato.
- **En la hoja de revisión** (`nudos/hoja.py`), el destorcedor se dibuja en gris, como un cilindro, en las dos vistas: desde arriba, un disco; a 55°, un cilindro corto. `hoja()` recibe el anfitrión aparte, como el mapa del tubo, porque `modelo.json` no lo lleva y no tiene por qué cambiar. Lo pasan `python -m nudos hoja` y `python -m nudos revision`.
- **La estaca del tensor ajustable,** que es de madera y más alta, es el mismo sólido con otro tipo (`tipo: estaca`), otro material en la escena y otras palabras en la ficha: en la imagen de la entrada, la cuerda le da la vuelta a ras del suelo y el nudo se hace en el firme, como en el nudo aguja. No se agrega ahora, sino con el tensor ajustable, como se decidió en T5: ningún anfitrión sin un nudo que lo pruebe. Queda por decidir cómo se mira por detrás, porque una estaca clavada no se voltea.
- **Formato v1.3, un cambio compatible:** el tipo `destorcedor` en «Anfitrión», con su tabla de medidas, lo que cambia en «Nudo terminado», «Dónde se buscan los cruces» y «Qué se comprueba», y su línea en el registro. Ninguna especificación usa el tipo nuevo, así que los nudos publicados se cargan igual y dan el mismo `modelo.json`.
- **Lo que no cambia:** el camino de los nudos sin anfitrión y el del poste. Para comprobarlo, se construyen e imprimen los 12 nudos de `publicados.txt` desde `main` antes de tocar el código y otra vez al final, y se comparan los `modelo.json` byte a byte y las imágenes en RGB.
- **Pruebas** (`tests/test_destorcedor.py`), con un nudo de prueba que no es del libro, una gaza alrededor del destorcedor cerrada con un cruce:
  - la carga: sin `alto` o con `alto` de 1 o menos es un error, igual que un segmento `{poste: …}`;
  - construye sin fallas y la cuerda no entra en el destorcedor, ni en los pasos ni en el reverso ni en los dos apretados;
  - el reverso tiene la secuencia invertida;
  - un trazado que pasa por dentro del destorcedor sale empujado hasta su borde;
  - la escena lleva el destorcedor, con su tipo, su radio y su alto.
- **Archivos:** `nudos/spec.py`, `nudos/anfitrion.py`, `nudos/libre.py`, `nudos/construir.py`, `nudos/apretar.py`, `nudos/imprimir.py`, `nudos/ficha.py`, `nudos/hoja.py`, `nudos/revision.py`, `nudos/__main__.py`, `render/escena.js`, `docs/formato-spec.md`, la tabla de «Elige el generador» de la skill `nudo-nuevo` y `tests/test_destorcedor.py`.
- **Después,** el nudo aguja se dibuja con la skill sobre el destorcedor, como un borrador más.

**Cómo se hizo (14 de noviembre de 2026).** Está como en el diseño.
- **El código:** `Anfitrion.en_la_mesa` (`nudos/spec.py`) marca los anfitriones con los que todo el nudo va sobre la mesa; hoy es solo el destorcedor. Con ellos, `libre.construir_paso`, `libre.voltear` y `apretar.apretado` siguen el camino de un nudo libre y le pasan a la relajación el sólido (`Destorcedor`, en `nudos/anfitrion.py`) y a la comprobación su penetración (`penetracion_destorcedor`). El camino sin anfitrión no cambió: con `anfitrion=None` y `medir=None`, la relajación y la comprobación son las de antes.
- **La escena** dibuja un cilindro gris acero. Sin un mapa de entorno, el metal muy metálico se veía negro, así que va con `metalness` 0,55. **La hoja de revisión** lo dibuja como esferas grises sobre su superficie.
- **Las pruebas** (`tests/test_destorcedor.py`) usan una gaza de prueba cerrada con un cruce.
- **Los nudos publicados no cambian:** se construyeron e imprimieron los 12 de `publicados.txt` desde `main` (6a0d249), antes de tocar el código, y otra vez en la rama. Los 12 `modelo.json` son iguales byte a byte, y 176 de las 180 imágenes son iguales en RGB. Las otras 4 son de la vuelta de escota, con 3 a 15 píxeles distintos en 1 nivel. Es la variación del navegador: impresa otra vez desde `main` en un worktree aparte, la vuelta de escota también difiere de la referencia en 4 imágenes, otras y con pocos píxeles.
- Pasan 412 pruebas y 2 se saltan. La que dibuja dos veces la misma imagen falló en la suite y pasó al correrla sola: es la variación conocida del navegador.
- **El nudo aguja:** cinco pasos y siete cruces. El chicote da dos vueltas al firme hacia el destorcedor y una y media al tramo que vuelve, alejándose de él. Rectos, el firme y el tramo que vuelve se estiraban más de 2 % al pasar por encima del chicote, y el reverso se comprimía 8 % entre los cruces 3 y 6. Con las vueltas de radio 1,75 y una onda de 0,5 en los dos tramos, como dos cuerdas torcidas, no queda ninguna falla. El terminado apretado se parece mucho al dibujo 3 del manual. Gabriel aprobó su hoja de revisión el mismo día, y el nudo pasó a `modelado`.

**Filtro 1 y publicación de la tanda 2 (15 de noviembre de 2026).** Gabriel ató el rizo, el pescador, el pescador doble y el nudo aguja con las fichas de 6005d98, y los cuatro pasaron. En el nudo aguja confirmó las vueltas y el cruce 1, y en el pescador, los encima/debajo que salieron de las fotos del doble. Están en `cuerda-ok` y en `publicados.txt` (2943ac8), y en el sitio, construido desde 2943ac8 (`gh-pages` 964a4f3). Los cuatro visores cargan en línea sin errores en la consola, y el del nudo aguja muestra el destorcedor.

**Punto de control de la tanda 2 (15 de noviembre de 2026; Gabriel lo cerró el mismo día y pidió arrancar la tanda 3 como se propone abajo):**
- **Los cuatro nudos están en el sitio** y en `cuerda-ok`, con su filtro 1. Ninguno llega a `publicado`, porque el filtro 2 sigue en pausa. El sitio tiene 16 nudos.
- **La suite pasa:** 416 pruebas, y 1 se salta. Los 12 nudos publicados antes siguen iguales a la referencia de a62f791: se compararon al entrar el destorcedor (6005d98), y desde entonces no cambió el código que los construye.
- **Lo que conviene revisar:**
  - Tres números ABOK sin confirmar de esta tanda: el rizo (1402), el pescador (1414) y el pescador doble (294). El nudo aguja no lleva. Siguen pendientes los del simple, el arnés de hombre y la silla de bombero.
  - El ocho sigue sin el paso de preparar la cuerda.
  - El filtro 2: la propuesta sigue siendo retomarlo al menos una vez por tipo de nudo antes de su tanda. La tanda 3 es sobre anfitrión, como el ballestrinque.
  - La tarea aparte de las pruebas de dibujo que fallan por el navegador. En las dos últimas corridas, la suite pasó entera.
- **Lo que viene, la tanda 3: sobre anfitrión.** Son diez nudos. Lo que proponen sus entradas:
  - **Sobre el poste, sin código nuevo:** el ballestrinque doble, porque la fuente dice que el esfuerzo tira a lo largo del mástil; la vuelta de braza, la media llave y dos cotes, el fugitivo, el constrictor, el nudo de liberación rápida y la presilla de alondra. El tensor también: en las fotos va en medio de la cuerda y su chicote da la vuelta a un gancho, que puede ser el poste, con el extremo fijo saliendo del encuadre por arriba.
  - **El prusik** se ata con un cordino cerrado alrededor de otra cuerda. La propuesta es dibujarlo como un nudo libre de dos cuerdas, sin anfitrión: la cuerda gruesa, recta, y el cordino como una gaza cuyos dos tramos salen del encuadre, donde lo cierra un pescador doble, que ya tiene su ficha. No necesita código. Sus usos de escalada y rescate van como conocimiento (D1), como en la silla de bombero.
  - **El tensor ajustable** va sobre una estaca, la tarea de código que quedó anotada con el destorcedor: el mismo sólido, con `tipo: estaca`, de madera y más alto. Falta decidir cómo se ve por detrás. La propuesta es como el destorcedor: se voltea el nudo como una página, como si sacaras la estaca.
  - **La forma de trabajar** es la misma: una sesión por nudo, de a tres, y la estaca como tarea aparte, con un diseño que Gabriel aprueba antes del código.

**Gastar menos tokens en los borradores (15 de noviembre de 2026; Gabriel aprobó las cuatro medidas el mismo día).** Se midieron cinco borradores de las tandas 1 y 2 en sus transcripciones: cada uno hizo de 70 a 120 llamadas al modelo, y su contexto creció de unos 84 mil tokens a entre 340 y 490 mil. Cada llamada vuelve a leer todo el contexto, así que cada borrador releyó de 17 a 38 millones de tokens. Lo que más pesaba era el razonamiento, unos 130 mil tokens del contexto final, porque las sesiones heredaban el esfuerzo máximo de la configuración; después venían lo fijo al arrancar, unos 82 mil, los resultados de las órdenes, las imágenes (de 30 a 40 lecturas) y de 15 a 38 scripts propios por borrador para medir radios, separaciones y cruces, o para ampliar las imágenes.
- **Esfuerzo medio** en las sesiones de borrador (`effort` al arrancarlas). La primera prueba es el siguiente nudo del poste de la tanda 3, que se compara con el ballestrinque doble y la vuelta de braza, arrancados antes con el esfuerzo de siempre. Si lee peor los cruces, se vuelve a subir.
- **`python -m nudos diagnostico <slug> [--pasos 2,4-5] [--todo]`** (`nudos/diagnostico.py`): construye solo esos pasos, en segundos, y dice en pocas líneas qué falla (`!!`) o no cumple la skill (`!`): el radio del trazado antes de relajar, sobre la mesa; la separación, la curvatura y el estiramiento de la cuerda relajada, con hasta tres lugares por medida; lo que mide el anfitrión, y dónde quedó cada cruce y cuánto se movió. Cada lugar se nombra con el punto de control más cercano a lo largo de la cuerda, como `gaza[3]`. Con `--todo` mide también el error común, el nudo por detrás y los dos apretados. Además, `python -m nudos ampliar <imagen> --zona x0,y0,x1,y1` deja en `revision/_ampliadas/` una copia ampliada con cuadrícula, y `hoja --pasos` dibuja solo los pasos que se piden. No cambia cómo se construye nada.
- **Menos contexto fijo:** `.claude/settings.json`, que leen también los worktrees, apaga en este proyecto los plugins que no usa: datos, diseño (taste-skill), gestión de plugins y agent-skills. Gabriel ya había apagado los conectores de Google y Spotify.
- **La skill lee lo justo:** del formato, solo las secciones que usa un borrador; una sola especificación de ejemplo; cada imagen una vez, y después solo la zona de un cruce dudoso con `ampliar`; `diagnostico` mientras corrige y `construir` al final, sin scripts propios.
- **Medido con esfuerzo medio (16 nov):** la media llave y dos cotes, el fugitivo y el nudo de liberación rápida hicieron de 29 a 35 llamadas, terminaron con 170 a 230 mil tokens de contexto y releyeron de 3,8 a 6,3 millones de caché. El ballestrinque doble y la vuelta de braza, con el esfuerzo de siempre, hicieron de 76 a 89 llamadas, terminaron con 360 a 430 mil y releyeron de 20 a 25 millones. Es de cuatro a seis veces menos. Falta que Gabriel compare la calidad de sus lecturas de cruces al revisar las hojas.
- **La hoja de revisión dibuja el poste y la cruz (16 nov; Gabriel lo pidió el mismo día).** Antes solo dibujaba la cuerda, el destorcedor y la estaca, y la vista a 55° se centraba en la mesa: un nudo sobre el poste, como el fugitivo, salía del cuadro. Ahora `nudos/hoja.py` dibuja el poste y los dos palos de la cruz color madera, cortados en el encuadre más un margen, y la vista inclinada se centra a la altura de la cuerda, la misma en todos los pasos (0141d12, de la sesión del fugitivo). La ficha, las imágenes de impresión y el visor no cambian: no usan la hoja. Pasan 450 pruebas y 1 se salta (`tests/test_hoja.py` es nueva).
- **Los tres borradores en `main` (16 nov).** Gabriel revisó las hojas de la media llave y dos cotes, el fugitivo y el nudo de liberación rápida, ya con el poste, y los aprobó. Pasaron a `modelado`, sus fichas caben y pasan 453 pruebas. Falta el filtro 1.
- **Los últimos cuatro en `main` (16 nov).** Gabriel aprobó las hojas del tensor, el constrictor, la presilla de alondra y el prusik tal como están, también la versión de liberación rápida del tensor. Pasaron a `modelado`, sus fichas caben y pasan 457 pruebas. Con esto, los diez nudos de la tanda 3 tienen especificación; les falta el filtro 1. Gastaron como los otros de esfuerzo medio: de 25 a 43 llamadas y de 3,2 a 8,9 millones de caché releída.
- **Filtro 1 y publicación (16 nov).** Gabriel ató los diez con cuerda real, con sus fichas, y todos salieron bien. Pasaron a `cuerda-ok`, con el filtro 1 anotado en cada especificación, y entraron a `publicados.txt`: el sitio tiene 26 nudos. Se publicó desde 272df85 (`gh-pages` 6f9d35a), y los visores cargan en línea sin errores en la consola.

**Punto de control de la tanda 3 (16 de noviembre de 2026; Gabriel lo cerró el mismo día):**
- **Los diez nudos están en el sitio** y en `cuerda-ok`, con su filtro 1. Ninguno llega a `publicado`, porque el filtro 2 sigue en pausa. El sitio tiene 26 nudos.
- **La suite pasa:** 457 pruebas, y 1 se salta. Los 16 nudos publicados antes siguen iguales a la referencia de 74e1b1b: se compararon al entrar la estaca, y desde entonces solo cambió la hoja de revisión, que no se usa para construir ni imprimir.
- **Lo que cambió en la forma de trabajar:** los borradores arrancan con esfuerzo medio y usan `diagnostico` y `ampliar`. Gastaron de cuatro a seis veces menos, y Gabriel no vio peores lecturas de cruces: los diez pasaron el filtro 1. La hoja de revisión dibuja el poste y la cruz.
- **Lo que conviene revisar:**
  - Números ABOK sin confirmar: el constrictor (la sesión puso 1249 y la fuente dice 1188), la presilla de alondra, que no lleva, y los de las tandas anteriores.
  - En el prusik, el otro tramo del cordino lleva «Chicote». Con dos cuerdas no se puede usar `dos_firmes`: es una tarea de código.
  - El tensor es el de liberación rápida, y su remate con dos cotes no se dibuja.
  - El ocho sigue sin el paso de preparar la cuerda, y el filtro 2 sigue en pausa.

**Propuesta de la tanda 4: plantillas (16 nov; Gabriel la aprobó el mismo día, también que el puño de mono no usa nada de la cabeza de turco, y pidió arrancar los tres primeros diseños).** Son seis nudos, y ninguno se dibuja punto por punto: todos necesitan código, como el amarre cuadrado en T7. Cada uno es una tarea de código con la forma de T5 y T7: su sesión propone el diseño, Gabriel lo aprueba, se programa, se comprueba que los 26 publicados no cambian y después se escribe la especificación.
- **Amarre diagonal, sobre la cruz que ya existe.** Una plantilla nueva, `amarre-diagonal`, que reusa lo del amarre cuadrado: una vuelta de braza alrededor de los dos palos, en diagonal; vueltas en una diagonal y después en la otra; ahorcados entre los palos, y un ballestrinque de cierre. Los palos siguen en ángulo recto: la fuente dice que el diagonal sirve para cualquier ángulo, y el recto es el más fácil de leer. No necesita anfitrión nuevo, así que es el primero.
- **Amarre redondo y amarre trípode, sobre palos paralelos.** Un anfitrión nuevo, `palos`, con dos o tres palos acostados uno junto al otro a lo largo de x. El redondo: un ballestrinque en un palo, vueltas alrededor de los dos y un ballestrinque de cierre, con o sin ahorcados (la fuente lleva dos o tres). El trípode: vueltas en ocho entre los tres palos, ahorcados en los dos huecos y un ballestrinque de cierre; la ficha lo muestra atado sobre la mesa y explica con texto cómo se abren las patas. Los dos son la misma tarea, porque comparten el anfitrión.
- **Refuerzo de cabo, sobre el extremo de una cuerda.** Un anfitrión nuevo, `cabo`: el mismo cilindro acostado que el poste, con su forma de buscar los cruces, pero dibujado como cuerda gruesa y con un extremo cortado. La cuerda del nudo es el cordel: unas vueltas sobre el cabo, un seno a lo largo de él, más vueltas encima y el extremo por el seno. Una plantilla, `refuerzo-de-cabo`, con el número de vueltas.
- **Adujado, libre sobre la mesa.** Una plantilla, `adujado`: senos que se alternan, unas vueltas alrededor de la aduja y un seno que pasa por ella y se abre por encima. Son muchos cruces, así que la plantilla escribe su secuencia, como el amarre cuadrado. Se propone con pocos senos (cuatro) para que se lea en la ficha.
- **Puño de mono.** Una plantilla, `puno-de-mono`: tres juegos de tres vueltas, cada uno alrededor del anterior, y el remate escondido en el centro. Se propone sin bola en el centro, como se ata en los dedos, y con su forma de buscar los cruces, que no es la del tubo. No usa nada de la cabeza de turco, que sigue provisional: ni el tubo ni su plantilla. Gabriel confirma si es así.
- **El orden:** primero el amarre diagonal, porque usa la cruz; después los palos paralelos, con el redondo y el trípode, y el cabo. El adujado y el puño de mono van al final, porque son los de más cruces. Los diseños se pueden pedir a la vez, en tres sesiones; el código va de a uno, porque los anfitriones nuevos tocan los mismos archivos (`nudos/spec.py`, `nudos/anfitrion.py`, `render/escena.js` y `nudos/hoja.py`).

**El adujado (tanda 4).** La entrada (`entradas/adujado/`) son 21 fotos de un mismo método y su descripción. Se empieza dejando el extremo más largo que la aduja, para que quede afuera. Se hacen senos que se cierran sobre el tramo que viene del extremo, uno por encima y el siguiente por debajo, para no torcer la cuerda. La aduja se junta por la mitad, de modo que queda larga y angosta, con un ojo en cada punta. Con lo que queda de cuerda se dan vueltas apretadas alrededor de la mitad, avanzando hacia una punta. Después se mete un seno de la cuerda por el ojo de esa punta, se abre, se pasa por encima de la punta y queda abrazando la aduja junto a las vueltas. Se tira del chicote para cerrarlo. La descripción dice además que, para usarla, se deja en el suelo con el extremo del principio abajo, y la cuerda sale sin enredarse.

**Diseño (17 de noviembre de 2026, antes de implementar; Gabriel lo aprobó el mismo día con las siete decisiones del final tal como están):**
- **Sin anfitrión.** Es la primera plantilla que va libre sobre la mesa: no hay sólido, y la aduja es la misma cuerda. Hoy `nudos/spec.py` pide que toda plantilla vaya sobre su anfitrión. Pasa a aceptar `ANFITRION = None`, que quiere decir sin anfitrión: entonces la especificación no lleva `anfitrion`, y si lo lleva es un error al cargar. Las demás plantillas siguen igual.
- **La aduja es plana, no un manojo redondo.** Bajo las vueltas, los tramos de la aduja van uno junto a otro sobre la mesa, en una banda. Con 4 senos son 8 tramos, 4 de cada lado del óvalo, y la banda mide unos 8,5 diámetros de ancho. Se pensó juntarlos en un manojo redondo, como en la mano. No conviene, por dos razones:
  - En un manojo, unos tramos quedan encima de otros en el mismo lugar visto desde arriba, y los cruces no se pueden buscar en la proyección. Haría falta un mapa desenrollado alrededor del manojo, como en el cabo. Pero aquí no hay cilindro: los tramos del manojo son la misma cuerda que se abre en los ojos, y no tienen un ángulo fijo alrededor de un eje.
  - En una banda plana, todo se busca en la proyección desde arriba, que es la de los nudos libres (zona `MESA`), sin mapas nuevos. La foto de la aduja ya juntada también se ve ancha y baja.
- **Medidas y límites:**

  ```yaml
  plantilla:
    tipo: adujado
    senos: 4       # de 3 a 6
    vueltas: 4     # de 3 a 8
  pasos:
    - {titulo: Haz los dos primeros senos, texto: …, hasta: seno-2}
    - {titulo: Haz los demás senos, texto: …, hasta: senos}
    - {titulo: Junta la aduja y da la primera vuelta, texto: …, hasta: vuelta-1}
    - {titulo: Da las demás vueltas, texto: …, hasta: vueltas}
    - {titulo: Pasa un seno por el ojo, texto: …, hasta: por-el-ojo}
    - {titulo: Pasa el seno por encima de la punta, texto: …, hasta: por-encima}
    - {titulo: Tira del chicote, texto: …, hasta: tirar}
  ```

  - `senos` va de 3 a 6, y se propone 4, como en la propuesta de la tanda 4. La fuente da unos 8, pero con más de 4 la banda pasa de 8 tramos y las vueltas no se leen en la ficha. `vueltas` va de 3 a 8; se propone 4. En el texto, `{senos}` y `{vueltas}` salen en letras.
  - `hasta` puede ser, en este orden: `seno-1` … `seno-<n>`, `juntar` (la aduja juntada, sin vueltas), `vuelta-1` … `vuelta-<m>`, `por-el-ojo`, `por-encima` y `tirar`. `senos` es lo mismo que `seno-<n>` y `vueltas` que `vuelta-<m>`. Los pasos van en ese orden y el último llega a `tirar`. Un `hasta` que no existe es un error al cargar, como en el amarre.
  - Son 7 pasos. El primero muestra dos senos, para que se vean juntos uno por encima y otro por debajo. Juntar la aduja va en el texto del paso 3, porque su imagen ya la muestra juntada; `juntar` queda disponible, como `colocar` en el refuerzo.
- **Al revés que la fuente, de izquierda a derecha.** En las fotos el extremo sale por la derecha y las vueltas avanzan hacia la izquierda. Aquí el extremo sale por la izquierda, las vueltas avanzan hacia la derecha y el seno pasa por el ojo de la derecha, en el sentido en que se lee, como el refuerzo de cabo. Es la imagen en un espejo: el adujado no tiene un lado que importe, y los encima/debajo de la secuencia son los del espejo.
- **Geometría.** La plantilla calcula la cuerda de cada hito entera, como el refuerzo de cabo, porque juntar la aduja y pasar el seno por encima cambian el principio de la cuerda. Todo va sobre la mesa, y cada tramo sube un diámetro donde pasa sobre otro.
  - **La aduja abierta** (pasos 1 y 2): óvalos uno dentro de otro, el primero de 24 × 12 diámetros, con el eje largo en x, y cada seno 1,1 más afuera que el anterior. El extremo entra por la izquierda, a lo largo de y = 0, hasta dentro del primer óvalo. Ahí la cuerda dobla y da la vuelta al óvalo en sentido contrario al reloj, visto desde arriba. Cada seno se cierra en la punta izquierda pasando sobre el extremo o bajo él, y sigue al óvalo siguiente. El seno 1 pasa por encima, el 2 por debajo y así. Fuera de la aduja, el extremo queda en la mesa, unos 4 diámetros más allá del último óvalo.
  - **La aduja juntada** (desde el paso 3): los mismos senos, aplastados por la mitad. Los dos lados de cada óvalo se juntan en la banda, en el mismo orden en que estaban: los senos de adentro, al medio. La banda va de x = −2 a x = 5,5, y fuera de ella cada lado se abre otra vez en los ojos, que conservan los 24 diámetros de largo. Sobre la banda, los tramos van a 1,05 uno de otro. Donde hay vueltas debajo, la banda se apoya en ellas, un diámetro sobre la mesa.
  - **Las vueltas** empiezan en x = −1,5 y avanzan 1,1 hacia la derecha. La cuerda llega por delante de la aduja, desde la punta izquierda, sube por delante, pasa sobre la banda hacia atrás, baja por detrás y vuelve por debajo. Por arriba cada vuelta va derecha, a lo ancho. Por debajo va corrida media vuelta, 0,55 más a la derecha: si fueran una sobre otra, la proyección desde arriba las juntaría en una sola línea y los cruces no se podrían buscar. En la cuerda real la vuelta va igual de recta por arriba y por abajo; la diferencia queda bajo la aduja y desde la cámara de los pasos no se ve.
  - **El seno por el ojo** (paso 5): la cuerda sale de la última vuelta por arriba y entra al ojo de la derecha, entre los tramos de delante y los de atrás. Ahí baja, pasa bajo la punta del ojo y sale a la mesa más allá de ella, en un seno de unos 6 diámetros. La otra rama del seno vuelve a subir por el ojo y va hacia la izquierda por encima de las vueltas, hasta el chicote, que cae a la mesa detrás de la aduja.
  - **El seno por encima** (paso 6): el seno, abierto, rodea la aduja entre la última vuelta y el ojo. Pasa por arriba sobre la banda y sobre sus dos ramas, que entran al ojo, y por debajo bajo la banda, corrido igual que las vueltas. Va suelto, a unos 2 diámetros de la última vuelta, para que se vea que todavía no está cerrado.
  - **Tirar** (paso 7): la misma cuerda, con el seno apretado contra la última vuelta y el chicote más largo. Los cruces son los mismos que en el paso 6, así que conservan sus etiquetas.
  - **En cada paso,** lo que sigue de la cuerda después del hito sale de la aduja hacia atrás y cae a la mesa sin cruzar nada, para que no tape lo que se está haciendo. En los pasos 1 y 2 sale de la punta izquierda; en los 3 y 4, de la última vuelta por detrás.
  - **Lo que se resalta** lo dice la plantilla, como en el refuerzo (`inicio` y `fin` de `TrazoDePaso`): en los senos y las vueltas, lo que agrega el paso; en el paso 5, el seno desde la última vuelta hasta el chicote; en el 6, el seno que rodea la aduja, y en el 7, el chicote.
- **Cruces.** Se buscan como en un nudo libre: en la proyección desde arriba, donde encima es lo más alto. La plantilla escribe la secuencia del método: cada seno pasa sobre el extremo o bajo él, alternando; cada vuelta pasa por arriba sobre los tramos de la banda y por abajo bajo ellos; el seno por el ojo pasa bajo la punta del ojo, y su rama que vuelve, sobre las vueltas; el seno por encima pasa sobre la banda y sobre sus dos ramas, y bajo la banda.
  - Con `n` senos y `m` vueltas, `seno-<k>` tiene k cruces y `juntar`, n. `vuelta-<j>` tiene n + 4nj: cada vuelta cruza los 2n tramos de la banda dos veces, una por arriba y otra por abajo. `por-el-ojo` tiene n + 4nm + 2n + m, y `por-encima` y `tirar`, n + 4nm + 4n + 2 + m. Con 4 y 4 son 1 a 4, 4, 20 a 68, 84 y 90. Si la geometría da alguno más, como en el refuerzo, la plantilla lo cuenta y el plan lo anota.
  - Las etiquetas son números y no cambian mientras el cruce sea el mismo. Al juntar la aduja, los cruces de los senos con el extremo se mueven pero son los mismos, y conservan su etiqueta. En el paso 6, los cruces del seno con la punta del ojo desaparecen y los del seno que rodea la aduja son nuevos, con etiquetas nuevas. Así la consistencia entre pasos y los cruces que saltan se comprueban sin cambiar `consistencia` ni `cruces_que_saltan`.
- **Que la cuerda no se atraviese:** ningún tramo queda a menos de 0,97 de otro, la curvatura mínima es 0,9 y el estiramiento máximo es 2 %. Son los límites de siempre, y no se aflojan. No hay medida de penetración, porque no hay anfitrión. La relajación es la de las plantillas: sin gravedad, con choques.
- **Error común** (`variante: sin-alternar`, desde `seno-2`): todos los senos pasan por encima del extremo. La cuerda se tuerce un poco en cada seno; al soltar la aduja, las torceduras salen como cocas y se enreda. Es la misma cuerda que el paso 1 con el cruce del seno 2 al revés. Se muestra junto al paso 1, con su encuadre, y el seno 2 va en ámbar, así que se ve si pasa por encima o por debajo.
  - **Sin imagen** (`error.otros`), dos errores. El primero es pasar el seno por el ojo y tirar sin pasarlo por encima de la punta: el seno sale por el ojo y las vueltas se sueltan. El segundo es empezar con el extremo dentro de la aduja: al soltarla, la cuerda sale enredada.
- **El nudo por detrás:** la aduja volteada como la página de un libro, como los nudos libres (`libre.voltear`). La frase de la ficha es la de los nudos sin anfitrión, que ya existe (`POR_DETRAS[None]`). Por detrás se ve la parte de abajo de las vueltas y del seno.
- **El apretado:** no hay, como en todo nudo de plantilla. El paso de tirar ya va con el seno apretado.
- **Los nombres.** El chicote es lo que se mueve, así que lleva «Chicote» en su punta en todos los pasos. Ningún paso tiene firme (`CON_FIRME` vacío). Los dos extremos llevan remate. El texto llama «extremo» al del principio, que no lleva nombre en la imagen.
- **En la escena y la impresión** no hay nada nuevo: es una cuerda sola, sin anfitrión, como los nudos libres. Se revisa que `nudos/exportar.py`, `nudos/imprimir.py` y `render/escena.js` no supongan que toda plantilla tiene anfitrión.
- **En la hoja de revisión,** las vueltas tienen 16 cruces cada una en una franja de 1,1 diámetros, y desde arriba no se leen. La hoja del adujado lleva además la aduja vista desde abajo. Cada etiqueta va en la vista donde se ve el tramo de encima: las de la cara de arriba de las vueltas y del seno, desde arriba; las de abajo, desde abajo.
- **Ficha:** 7 pasos, 6 en la página 1 y 1 en la 2, como el refuerzo de cabo. El error va junto al paso 1. El terminado, por delante y por detrás. Materiales: una cuerda de 5 a 10 m. No hay sección de seguridad: el adujado no sostiene nada. Las precauciones dicen cómo se suelta la aduja para usarla. La familia es «Cuidado de la cuerda», como el refuerzo de cabo, y el número ABOK de la fuente (3089) se confirma con los demás.
- **Formato v1.8, un cambio compatible** (la gestora lo renumera al integrar): «Plantillas» dice que una plantilla puede ir sin anfitrión, y lleva la del adujado con sus hitos y su variante en «Error común»; su línea en el registro. Ninguna especificación usa nada de esto, así que los nudos publicados se cargan igual. La tabla «Elige el generador» de la skill `nudo-nuevo` lleva la fila del adujado.
- **Lo que no cambia:** los anfitriones, el camino de los nudos libres y las demás plantillas. Para comprobarlo, como en el refuerzo de cabo: antes del código se construyen e imprimen desde `main` los 26 nudos de `publicados.txt`, en un worktree aparte; al final, lo mismo en la rama. Los `modelo.json` se comparan byte a byte y las imágenes en RGB. Si una imagen difiere en 1 nivel en pocos píxeles, ese nudo se imprime solo antes de concluir nada. Después corre la suite entera.
- **Pruebas** (`tests/test_adujado.py`, con una especificación de prueba que no es del libro):
  - la carga: el adujado con anfitrión; `senos` o `vueltas` fuera de rango; un `hasta` que no existe, pasos fuera de orden o un último paso que no es `tirar`; las demás plantillas siguen pidiendo su anfitrión;
  - construye sin fallas con 4 senos y 4 vueltas, y también con 3 y 3 y con 6 y 8;
  - el número de cruces de cada hito, el de las fórmulas de arriba;
  - los cruces de los senos con el extremo conservan su etiqueta al juntar la aduja, y los del paso 6 al tirar; la consistencia entre pasos pasa;
  - el error tiene los mismos cruces que el paso 1, con el del seno 2 al revés;
  - el giro por detrás invierte la secuencia;
  - la escena recibe una sola cuerda sin anfitrión, con «Chicote» en su punta.

  En `tests/test_hoja.py`, la hoja del adujado tiene la vista desde abajo.
- **Archivos:** `nudos/spec.py` (la plantilla sin anfitrión), `nudos/plantillas/adujado.py` (nuevo), `nudos/plantillas/__init__.py`, `nudos/plantillas/pasos.py` (`geometria()` y un paso sin sólido ni medida de penetración), `nudos/hoja.py` y `nudos/__main__.py` (la vista desde abajo), lo que haga falta en `nudos/exportar.py` y `nudos/imprimir.py` si suponen un anfitrión, `docs/formato-spec.md`, la tabla de la skill `nudo-nuevo`, `tests/test_adujado.py` y `tests/test_hoja.py`. Después, `specs/adujado.yaml`, con texto propio, en `borrador` hasta que Gabriel revise sus imágenes.
- **Riesgos.** El primero es el largo: la cuerda mide unos 380 diámetros, más del doble que el refuerzo, y construir cada paso puede tardar. Si tarda demasiado, se achica la aduja a 20 × 10, que es lo que más pesa. El segundo es el paso 6: el seno que rodea la aduja pasa sobre sus propias ramas justo donde entran al ojo, y puede no caber a un diámetro. Si no cabe, el seno se corre hacia la última vuelta o se agranda el ojo, mirando las imágenes. Los límites no se aflojan. El tercero es que 8 tramos con 4 vueltas no se lean en la ficha; eso se ve en las imágenes, y si pasa, se baja a 3 senos.
- **Lo que decide Gabriel:**
  1. La aduja juntada como una banda plana de tramos sobre la mesa, no un manojo redondo, para buscar los cruces desde arriba como en un nudo libre.
  2. Las medidas: 4 senos y 4 vueltas, con la aduja abierta de 24 × 12 diámetros.
  3. Al revés que la fuente: el extremo a la izquierda, las vueltas hacia la derecha y el seno por el ojo de la derecha.
  4. Los 7 pasos, con los dos primeros senos en el paso 1 y juntar la aduja en el texto del paso 3.
  5. El error con imagen: todos los senos por encima del extremo, junto al paso 1. Sin imagen: no pasar el seno por encima de la punta y empezar con el extremo dentro de la aduja.
  6. Las vueltas y el seno de la parte de abajo, corridos media vuelta respecto de los de arriba.
  7. Por detrás, la aduja volteada como una página, igual que los nudos libres.

**Cómo se hizo (17 de noviembre de 2026).** Con el diseño, salvo lo que sigue. Está en `nudos/plantillas/adujado.py` y `specs/adujado.yaml`.
- **La cuerda no se relaja.** Al relajar, las vueltas, apretadas alrededor de la banda, tiraban de la cuerda y la comprimían hasta los senos y el seno por el ojo, que se doblaban sobre sí mismos. Dejar quietas solo las vueltas no bastó. La plantilla traza ahora toda la cuerda sin que nada se toque ni se doble de más (`quietos` en todos los puntos, como la vuelta de braza del amarre diagonal), y `construir` ni siquiera llama a la relajación. Así cada paso tarda unos segundos.
- **La altura** se apila como en el refuerzo de cabo, pero en la planta: un punto va sobre lo que tiene debajo tanto como pide el contacto, √(1,03² − d²) a una distancia d, y no un diámetro entero. Las subidas y bajadas se suavizan, y entre dos pasadas por encima a menos de 3 diámetros la cuerda no baja, salvo el extremo, que alterna. Los costados de las vueltas son media vuelta alrededor del tramo de afuera, 0,3 más afuera que él, para que vistos desde arriba no toquen su línea.
- **Las medidas cambiaron un poco para que nada se doble:** las puntas de los senos van a 2,8 una de otra (no a 2,4), los ojos se abren en 12 diámetros, el primer seno abierto mide 30 × 13 y las curvas sobre la mesa tienen radio 1,2. Con más senos, la banda se abre más despacio, y con más vueltas la aduja se alarga. Construyen sin fallas 4 y 4, la del libro, y también 3 y 3, 3 y 8, 5 y 6, 6 y 3 y 6 y 8.
- **El seno que rodea la aduja** no puede ir derecho, como una vuelta: la cuerda que entra al ojo llega a la mesa recién donde los dos tramos del medio se separan, unos 7 diámetros después de las vueltas, y por ahí pasa el seno por debajo. Por arriba va junto a las vueltas, así que por los costados va en diagonal, por fuera de la aduja. En el paso 6 va en el mismo lugar que al tirar, pero 0,8 más alto y más afuera: correrlo lejos de las vueltas movía sus cruces más de lo que permite `cruces_que_saltan`.
- **Los cruces:** como en el diseño hasta las vueltas. Después cambian dos cosas. La cuerda que sale de la última vuelta pasa sobre los n tramos de delante antes de ir por el medio de la banda hacia el ojo, y el chicote sale del ojo hacia el fondo, sobre los n tramos de detrás, sin volver sobre las vueltas. Además, el seno que rodea la aduja pasa una sola vez sobre la cuerda que entra al ojo. Así, `por-el-ojo` tiene 5n + 4nm y no 3n + 4nm + m, y `por-encima` y `tirar`, 7n + 4nm + 1 y no 5n + 4nm + m + 2. Con 4 y 4 son 1 a 4, 4, 20 a 68, 84 y 93.
- **El nudo por detrás** se voltea como una página, rígido y sin relajar, con todos los cruces al revés (`voltear_sin_relajar` en `nudos/plantillas/pasos.py`).
- **La hoja de revisión** lleva debajo la aduja vista desde abajo (`desde_abajo` en `nudos/hoja.py`), solo en `python -m nudos hoja`: la hoja no dibuja etiquetas en sus vistas, así que es otro dibujo de los mismos pasos.
- **El error** lleva su propio encuadre, cerca de la punta izquierda: con el de los pasos casi no se veía el cruce del segundo seno.
- **Formato v1.8**, y la fila del adujado en la tabla «Elige el generador» de la skill. Las pruebas están en `tests/test_adujado.py`. Con ellas pasan 599 pruebas y 2 se saltan; las dos que listan los tipos de plantilla ahora incluyen el adujado.
- **Los nudos publicados no cambian:** se construyeron e imprimieron los 26 de `publicados.txt` desde `main` (e4daa3b), antes de tocar el código, y otra vez en la rama. Los 26 `modelo.json` son iguales byte a byte. De las imágenes, 8 de 6 nudos difirieron en 1 nivel en 1 a 8 píxeles. Impresas otra vez, desde la rama o desde `main`, salen iguales, así que es la variación conocida del navegador. Al final, todas son iguales a la referencia en RGB.
- **La especificación:** 7 pasos con texto propio, el error y sus dos errores sin imagen. La familia es «Cuidado de la cuerda» y el ABOK, 3089, como en la fuente; Gabriel los confirma. La alternativa, el adujado en ocho, viene de la fuente y no está en el libro. La ficha cabe: 6 pasos en la página 1 y, en la 2, el paso 7, el error, el terminado, la verificación, las precauciones y la alternativa.
- **Gabriel aprobó las imágenes y el texto el 17 de noviembre:** la especificación pasó a `modelado`. Falta el filtro 1, atarlo con cuerda real siguiendo la ficha. El código entra a `main` después de las otras plantillas de la tanda 4, si entran antes; entonces el formato pasa a la versión que siga y se vuelve a comparar con los publicados.

**El puño de mono (tanda 4).** La entrada (`entradas/puno-de-mono/`) son 24 fotos de un mismo método, su descripción y un dibujo con el método en la mano. En las fotos el molde es una pieza de metal en U con las dos puntas hacia arriba, en lugar de dos dedos. Con el extremo de trabajo se dan tres vueltas alrededor de los dos dedos (el primer juego). El extremo pasa entre los dedos y da tres vueltas alrededor de las primeras, por la mitad, entre los dedos (el segundo juego). Después pasa por dentro de las primeras vueltas y da tres vueltas alrededor de las segundas (el tercero). Se sacan los dedos, se hace un nudo simple en el extremo, se mete en el centro y se aprieta vuelta por vuelta, desde el centro hasta la otra punta de la cuerda. La descripción advierte dos cosas: que es fácil contar mal las vueltas de un juego, y que un puño con peso adentro, lanzado con una cuerda, puede herir a quien lo recibe. También aconseja atarlo con el extremo corto, para no pasar toda la cuerda por las vueltas.

**Diseño (17 de noviembre de 2026, antes de implementar; Gabriel lo aprobó el mismo día con las ocho decisiones del final tal como están):**
- **Sin anfitrión y sin bola.** Como lo confirmó Gabriel el 16 de noviembre: no usa nada de la cabeza de turco (ni el tubo ni su plantilla, que siguen provisionales y no se tocan), no lleva bola en el centro y no se dibujan los dedos. Es una plantilla sin anfitrión, como la que propone el adujado: `ANFITRION = None`, y la especificación no lleva `anfitrion`. Si el adujado entra antes, esta tarea usa lo suyo; si no, lo agrega igual que dice su diseño.
  - Sin los dedos, las vueltas de los primeros pasos no flotan: el primer juego queda acostado sobre la mesa, una vuelta sobre otra, y desde el segundo, el puño se apoya en las vueltas que pasan por debajo. En la relajación sin gravedad nada tira de las vueltas sueltas hacia el centro, así que conservan su forma, como en la mano.
  - Se pensó dibujar dos clavijas paradas, como el molde de las fotos. No se propone: en el grupo se ata en los dedos, y unas clavijas en la ficha harían pensar que hace falta un molde. Queda como salida si las imágenes no se leen (decisión 1).
- **Los tres juegos y sus ejes.** Cada juego es una banda de `vueltas` vueltas paralelas, a 1,1 una de otra, alrededor de su eje:
  - **El primero** rodea los dos dedos, que van parados: sus vueltas son horizontales, alrededor de z, y quedan una sobre otra. Así se ven en la cámara de los pasos como en las fotos, desde arriba y de frente. Si fueran verticales, desde quien ata se verían de canto.
  - **El segundo** rodea el primero por la mitad, alrededor de x: pasa sobre las vueltas del primero por delante y por detrás (en y), y entre los dedos por arriba y por abajo.
  - **El tercero** rodea el segundo, alrededor de y: pasa sobre el segundo por arriba y por abajo (en z), y por dentro del primero a la izquierda y a la derecha (en x), entre el segundo y los dedos.
  - Así cada juego queda encima de otro en dos caras opuestas del puño y debajo del tercero en otras dos: el segundo sobre el primero en ±y, el tercero sobre el segundo en ±z y el primero sobre el tercero en ±x. Es lo que traba el puño, y es la secuencia del método.
  - Las vueltas de un juego avanzan en hélice, sin cruzarse entre sí.
- **Suelto y apretado.** Hasta meter el nudo en el centro, el puño está suelto, con la forma que le dan los dedos: un óvalo aplastado de unos 13 diámetros de largo en x, 9 de ancho en y y 7 de alto. Los dedos, que no se dibujan, quedarían a unos 4 del centro en x. Apretado, es una esfera: la capa de adentro de las vueltas va a unos 3,5 del centro, y el puño mide unos 10 diámetros. No se aprieta más porque la cuerda tiene que pasar a un diámetro de todo, también donde el chicote entra al centro. En la cuerda real queda más chico, porque las vueltas se aplastan; la imagen muestra la forma, que es lo que se busca.
- **Las medidas y los pasos:**

  ```yaml
  plantilla:
    tipo: puno-de-mono
    vueltas: 3        # en cada juego
  pasos:
    - {titulo: Da tres vueltas alrededor de dos dedos, texto: …, hasta: juego-1}
    - {titulo: Pasa el chicote entre los dedos, texto: …, hasta: vuelta-2-1}
    - {titulo: Da las demás vueltas alrededor de las primeras, texto: …, hasta: juego-2}
    - {titulo: Pasa el chicote por dentro de las primeras vueltas, texto: …, hasta: vuelta-3-1}
    - {titulo: Da las demás vueltas alrededor de las segundas, texto: …, hasta: juego-3}
    - {titulo: Saca los dedos y haz un nudo simple, texto: …, hasta: nudo}
    - {titulo: Mete el nudo en el centro, texto: …, hasta: centro}
    - {titulo: Aprieta las vueltas, texto: …, hasta: apretar}
  ```

  - `vueltas` va de 3 a 4, y se propone 3, como en la fuente. Con 4 el puño es más redondo y más grande. En el texto, `{vueltas}` sale en letras.
  - `hasta` puede ser, en este orden: `vuelta-1-1` … `vuelta-1-<n>`, `vuelta-2-1` … `vuelta-2-<n>`, `vuelta-3-1` … `vuelta-3-<n>`, `nudo`, `centro` y `apretar`. `juego-<j>` es lo mismo que `vuelta-<j>-<n>`. Los pasos van en ese orden y el último llega a `apretar`. Un `hasta` que no existe es un error al cargar, como en el amarre.
  - Son 8 pasos, uno más que los otros nudos de plantilla. Los cambios de juego van en su propio paso, porque son donde más se equivoca quien empieza: en cada uno, la imagen muestra el paso entre los dedos o por dentro de las primeras vueltas y la primera vuelta del juego nuevo. Sacar los dedos va en el texto del paso 6, porque sin dedos la imagen no cambia.
- **Geometría.** La plantilla calcula la cuerda de cada hito entera, como el refuerzo de cabo, porque meter el nudo y apretar cambian la cuerda desde el chicote hacia atrás y el puño entero. Cada hito tiene su centro y los semiejes del puño, y todo se apoya en la mesa por lo que queda más abajo.
  - **Cada vuelta** se traza en el mapa del puño (abajo), como en el cabo: rodea su eje a la distancia que le toca, y sube un diámetro donde pasa sobre otro juego. Entre las caras, donde no cruza nada, baja y sube en rampas suaves.
  - **El firme** sale de la primera vuelta del primer juego, abajo, hacia atrás y a la izquierda, entre las caras del segundo y del tercero, y baja a la mesa. No cruza nada en ningún paso.
  - **Los cambios de juego** van por las esquinas del puño, donde se juntan tres caras y no pasa ninguna banda: del primer juego al segundo, por una esquina de arriba, entre los dedos; del segundo al tercero, por otra, entrando al primero. Así no cruzan nada.
  - **El nudo simple** (paso 6) va en el chicote, sobre la mesa, a la derecha del puño. Al meterlo (paso 7), el chicote entra al centro por una tercera esquina y el nudo queda en el centro, con la misma forma y sin girar: sus tres cruces son los mismos y conservan su etiqueta. Al apretar (paso 8), el puño se cierra alrededor de él.
  - **En cada paso,** lo que sigue de la cuerda después del hito sale del puño hacia afuera por donde la última vuelta no tiene nada encima, se aleja de las vueltas y cae a la mesa, a la derecha o hacia quien ata, como los restos del amarre. Así no tapa las vueltas ni las cruza.
  - **Lo que se resalta** lo dice la plantilla, como en el refuerzo (`inicio` y `fin` de `TrazoDePaso`): en las vueltas, lo que agrega el paso, con el cambio de juego; en el paso 6, el nudo simple; en el 7, el chicote desde la última vuelta, y en el 8, nada.
- **Cruces: la forma propia de buscarlos.** Desde arriba no se pueden buscar: las vueltas del primer juego quedan una sobre otra, y en el puño apretado todo se tapa. En el tubo y el cabo se buscan en un cilindro desenrollado; aquí, en el puño desenrollado como un globo terráqueo:
  - Cada punto de las vueltas se mira desde el centro del puño. Su dirección, con cada coordenada dividida por el semieje del puño en ese hito, da una longitud y una latitud. Encima es lo más lejos del centro, medido igual. Con los semiejes, el puño suelto y el apretado tienen el mismo mapa, así que un cruce no se mueve de lugar al apretar.
  - El polo va por dos esquinas opuestas del puño que no usan ni el firme ni los cambios de juego ni el chicote, donde no pasa nada. La longitud es periódica, como el ángulo en el tubo.
  - Las zonas son tres: las vueltas (en ese mapa), el nudo del centro (desde arriba, solo entre sus propios tramos) y la mesa (desde arriba, como siempre: el firme, el resto y el nudo simple antes de meterlo). Entre zonas no se buscan; ahí la comprobación es solo de separación. Lo que va de una zona a otra, como el chicote que entra al centro o el resto que sale, no entra en ningún mapa.
  - Es código nuevo. No usa `buscar_en_el_tubo` ni el mapa del cabo.
- **La secuencia la escribe la plantilla** con el método: cada vuelta del segundo juego pasa sobre cada vuelta del primero en sus dos caras; cada una del tercero, sobre cada una del segundo en las suyas y bajo cada una del primero en las suyas; y el nudo simple tiene sus tres cruces.
  - Con `n` vueltas por juego, `vuelta-1-<k>` no tiene cruces; `vuelta-2-<k>` tiene 2nk; `vuelta-3-<k>`, 2n² + 4nk, y `nudo`, `centro` y `apretar`, 6n² + 3. Con 3 son 0; 6, 12 y 18; 30, 42 y 54; y 57. Si la geometría da alguno más, como en el refuerzo, la plantilla lo cuenta y el plan lo anota.
  - Las etiquetas son números y no cambian de un paso a otro: los 54 cruces de las vueltas son los mismos sueltos y apretados, y los del nudo, en la mesa y en el centro. Así la consistencia entre pasos y los cruces que saltan se comprueban sin cambiar `consistencia` ni `cruces_que_saltan`.
- **Que la cuerda no se atraviese:** ningún tramo queda a menos de 0,97 de otro, la curvatura mínima es 0,9 y el estiramiento máximo es 2 %. Son los límites de siempre, y no se aflojan. No hay medida de penetración, porque no hay anfitrión. La relajación es la de las plantillas: sin gravedad, con choques.
- **Error común** (`variante: tercero-por-fuera`, desde `vuelta-3-1`): el tercer juego pasa por fuera del primero, no por dentro, y rodea el puño entero. Así nada traba al tercero: al sacar los dedos, sus vueltas se corren y el puño se deshace al apretarlo. Es la misma cuerda que el paso 5 con el primer juego por debajo del tercero en sus dos caras: 2n² cruces al revés. Se construye y se comprueba como un paso más y se muestra junto al paso 5, con su encuadre. El tercer juego va en ámbar, así que se ve si pasa por fuera o por dentro de las primeras vueltas.
  - **Sin imagen** (`error.otros`), dos errores. El primero es contar mal: un juego con una vuelta de más o de menos deja el puño chueco y con un lado flojo. El segundo es apretar tirando solo del firme: las vueltas de adentro quedan flojas y el puño se deforma; se aprieta vuelta por vuelta, siguiendo la cuerda desde el nudo del centro hasta el firme.
- **El nudo por detrás:** el puño volteado como la página de un libro, como dice la frase de los nudos sin anfitrión (`POR_DETRAS[None]`). Pero no con `libre.voltear`: ese voltea la cuerda, la relaja otra vez y espera los cruces al revés, porque se miden desde arriba. Aquí se miden desde el centro, así que voltear el puño es un giro rígido que no cambia la secuencia. La plantilla da su propio `voltear`, como `Cabo.voltear`: gira el último paso media vuelta alrededor de y y lo apoya en lo que queda más abajo, sin relajarlo. `nudos/imprimir.py` lo usa si la plantilla lo tiene. Por detrás se ven la cara de abajo del puño y el firme, que sale de ella.
- **El apretado:** no hay, como en todo nudo de plantilla. El paso de apretar ya es el puño apretado.
- **Los nombres.** El firme es la cuerda larga, que queda afuera, y en todos los pasos lleva «Firme». El chicote lleva «Chicote» en su punta hasta el paso 6. En los pasos 7 y 8 está escondido en el centro, así que solo va «Firme»: la plantilla lo dice en `SOLO_FIRME`, un atributo nuevo y opcional que `nudos/exportar.py` lee, como `SIN_NOMBRES`. Sin él, todo sigue igual. Los dos extremos llevan remate.
- **En la escena** no hay nada nuevo: es una cuerda sola, sin anfitrión, como los nudos libres y el adujado.
- **En la hoja de revisión** (`nudos/hoja.py`), la vista desde arriba no muestra la mitad de los cruces. La hoja del puño lleva además el puño desenrollado, en el mismo mapa con que se buscan los cruces, con cada etiqueta en su lugar, como el cabo desenrollado. `python -m nudos hoja` y `revision` lo piden para el puño.
- **Ficha:** 8 pasos, 6 en la página 1 y 2 en la 2. El error va junto al paso 5. El terminado, por delante y por detrás. Materiales: una cuerda de unos 2 m, que se confirma con el modelo y al atarlo. No hay sección de seguridad, porque el puño no sostiene a nadie; las precauciones dicen que no se le mete peso para lanzarlo y que nunca se lanza hacia una persona. La familia es «Decorativos», como la cabeza de turco, y el número ABOK de la fuente (2200) se confirma con los demás.
- **Formato v1.9, un cambio compatible** (renumerado al entrar a `main` después del adujado, que es la v1.8): la plantilla `puno-de-mono` en «Plantillas», con sus hitos y su variante en «Error común»; el puño desenrollado en «Dónde se buscan los cruces»; su volteo en «Nudo terminado», y su línea en el registro. Si el adujado no entró antes, también que una plantilla puede ir sin anfitrión. Ninguna especificación usa nada de esto, así que los nudos publicados se cargan igual. La tabla «Elige el generador» de la skill `nudo-nuevo` lleva la fila del puño.
- **Lo que no cambia:** los anfitriones, el camino de los nudos libres y las demás plantillas, también la cabeza de turco. Para comprobarlo, como en el refuerzo de cabo: antes del código se construyen e imprimen desde `main` los 26 nudos de `publicados.txt`, en un worktree aparte; al final, lo mismo en la rama. Los `modelo.json` se comparan byte a byte y las imágenes en RGB. Si una imagen difiere en 1 nivel en pocos píxeles, ese nudo se imprime solo antes de concluir nada. Después corre la suite entera.
- **Pruebas** (`tests/test_puno_de_mono.py`, con una especificación de prueba que no es del libro):
  - la carga: el puño con anfitrión; `vueltas` fuera de 3 a 4; un `hasta` que no existe, pasos fuera de orden o un último paso que no es `apretar`;
  - construye sin fallas con 3 vueltas y con 4;
  - el número de cruces de cada hito, el de las fórmulas de arriba;
  - los cruces de las vueltas conservan su etiqueta y su encima/debajo al apretar, y los del nudo simple al meterlo; la consistencia entre pasos pasa;
  - el mapa del puño: un cruce está en el mismo lugar suelto y apretado, y el polo no cae sobre la cuerda;
  - el error tiene los mismos cruces que el paso 5, con los del primero y el tercer juego al revés;
  - el volteo por detrás conserva la secuencia y no entra en la mesa;
  - la escena recibe una sola cuerda sin anfitrión, y los pasos 7 y 8 llevan solo «Firme».

  En `tests/test_hoja.py`, la hoja del puño dibuja el puño desenrollado.
- **Archivos:** `nudos/plantillas/puno.py` (nuevo: la plantilla, su geometría, su mapa y su volteo), `nudos/plantillas/__init__.py`, `nudos/plantillas/pasos.py` (`geometria()`), `nudos/spec.py` (la plantilla sin anfitrión, si el adujado no la trajo), `nudos/exportar.py` (`SOLO_FIRME`), `nudos/imprimir.py` (el volteo de la plantilla), `nudos/hoja.py` y `nudos/__main__.py` (el puño desenrollado), `docs/formato-spec.md`, la tabla de la skill `nudo-nuevo`, `tests/test_puno_de_mono.py` y `tests/test_hoja.py`. Después, `specs/puno-de-mono.yaml`, con texto propio, en `borrador` hasta que Gabriel revise sus imágenes.
- **Riesgos.** El primero es el puño apretado: donde se juntan tres caras, las bandas casi se tocan, y por una de esas esquinas tiene que entrar el chicote. Si no cabe a un diámetro, se agranda el puño apretado, mirando las imágenes; los límites no se aflojan. El segundo es el largo: la cuerda del puño suelto mide unos 300 diámetros, y construir cada paso puede tardar como en el adujado. El tercero es la ficha: con 8 pasos, la página 2 lleva dos pasos además del error y el terminado, y puede no caber. Si no cabe, se juntan los pasos 6 y 7 en uno («Haz un nudo simple y mételo en el centro»), con la imagen del nudo ya en el centro.
- **Lo que decidió Gabriel (17 de noviembre):** aprobó las ocho propuestas.
  1. Sin anfitrión y sin dibujar los dedos: el primer juego acostado en la mesa y el puño apoyado en sus propias vueltas. Si no se lee, dos clavijas paradas como el molde.
  2. Los ejes: el primer juego horizontal, como en las fotos; el segundo por la mitad, entre los dedos; el tercero por dentro del primero.
  3. Las medidas: 3 vueltas por juego (se acepta 4), el puño suelto de unos 13 × 9 × 7 diámetros y el apretado de unos 10.
  4. Los 8 pasos, con un paso para cada cambio de juego y otro para meter el nudo, y el chicote como extremo de trabajo, como aconseja la fuente.
  5. El error con imagen: el tercer juego por fuera del primero, junto al paso 5. Sin imagen: contar mal y apretar tirando solo del firme.
  6. Los cruces buscados en el puño desenrollado como un globo, mirados desde su centro.
  7. Por detrás, el puño volteado como una página, con un giro rígido.
  8. La familia «Decorativos».

**Cómo se hizo (17 de noviembre de 2026).** Con el diseño, salvo lo que sigue. Está en `nudos/plantillas/puno.py` (la plantilla, su geometría, sus mapas y su volteo) y `specs/puno-de-mono.yaml`, en `borrador`. Falta que Gabriel lo revise en las imágenes.
- **Son 7 pasos, no 8.** Con 8, la página 2 del pliego se pasaba 83 mm: le tocaba una fila más. Se juntaron hacer el nudo simple y meterlo en el centro en un paso, «Haz un nudo simple y mételo en el centro», como decía el riesgo del diseño. `nudo` (el nudo simple en la mesa) queda disponible y la especificación no lo usa. Para que la página 1 cupiera se acortaron los usos, los materiales y el texto de los pasos.
- **El puño es más grande que en el diseño.** Apretado, la capa de adentro va a 5,5 del centro (6,5 con 4 vueltas), no a 3,5: el puño mide unos 14 diámetros, y suelto, unos 20 × 18 × 15. Con menos, los cambios de juego del puño apretado quedan con radio de 1,05, y la relajación, que endereza todo lo que se dobla con radio menor que 1,1, los arrugaba hasta 0,1. En la cuerda real el puño queda más chico, porque las vueltas se aplastan.
- **Las vueltas de un juego son una hélice de n vueltas, cada una Δβ más allá** (Δβ es 1,1 dividido por el radio). En una cara, la vuelta de más afuera pasa a (n/2 − 1/8)·Δβ del medio de la banda, y la cara sigue entera 0,9 más allá: es lo que mide la rampa entre una cara y otra.
- **Los cambios de juego son una mezcla suave de los dos juegos,** prolongados 30° más allá de donde terminan y empiezan. Una curva de Hermite entre los dos se doblaba con radio de 0,4.
- **El chicote entra al centro donde termina la última vuelta, no por la esquina K3.** La esquina le queda de lado, y para llegar a ella se doblaba con radio de 0,2. Donde termina la vuelta, entre dos caras, no tiene nada encima ni debajo: se dobla hacia adentro en un arco de radio 1,5 y sigue derecho. Lo mismo para salir del puño: el resto de cada paso sale así, se aleja por encima del puño hasta pasar su costado y cae a la mesa. Al terminar el tercer juego, el chicote cruza el centro en una sola curva suave y sale por la esquina K0, junto al firme.
- **El firme llega por la mesa desde atrás, a la derecha,** y sube a la primera vuelta en la dirección en que ella sigue, bajando a la mesa a un diámetro del puño. Así no pasa junto a la cara de la derecha, donde en el error el tercer juego va por fuera.
- **El nudo simple** es un trébol (2, 3) sobre un toro de radios 1,6 y 0,6, abierto 0,7 rad a cada lado de su punta de afuera, con las dos patas en un arco de radio 1,4. Dentro del puño, la pata que entra es solo su arco (la recta es el chicote), el nudo se corre de lado para que la pata siga al chicote, y la punta es medio arco, para que no asome. En la mesa, el nudo se apoya en lo más bajo, con su pata y su punta: si la punta quedaba bajo la mesa, la relajación arrugaba el nudo.
- **Los mapas.** Los cruces de las vueltas se buscan en una proyección estereográfica desde la esquina opuesta al polo, que no tiene costura, y no en longitud y latitud. Pero esa proyección agranda mucho las caras cerca de esa esquina: con 4 vueltas, dos cruces aparecían a 3 diámetros de donde estaban al apretar. Por eso cada cruce guarda su lugar en la cara del puño más cercana, en diámetros sobre una esfera de radio 6 (`lugar_en_la_cara`), y no en el mapa. Los del nudo simple, en el marco del nudo.
- **Lo que se agregó fuera de la plantilla:** `nudos/spec.py` acepta `ANFITRION = None`; `TrazoDePaso` lleva `marco` (el centro del puño y el nudo simple); `construir_paso` no mide la penetración sin sólido; `nudos/exportar.py` usa `nombres(hito)` de la plantilla (en vez de `SOLO_FIRME`, que queda como dato), y `nudos/imprimir.py` y `nudos/ficha.py` usan su `voltear`. La hoja (`python -m nudos hoja`) dibuja el puño desenrollado alrededor del polo (proyección azimutal equidistante), con las etiquetas de los cruces de las vueltas; la hoja de revisión privada no dibuja mapas, como con el tubo y el cabo.
- **El error** lleva el encuadre del puño entero, sin lo que cae a la mesa. Más cerca de la cara de la izquierda se cortaba la parte de arriba, y el bien y el mal no se distinguían.
- **Resultado.** Con 3 vueltas, los 7 pasos y el error salen sin fallas: separación de al menos 1,03, curvatura de al menos 1,17 y nada estirado. Con 4, también. Construir el puño tarda unos 20 segundos.
- **La ficha cabe:** 6 pasos en la página 1 y, en la 2, el paso 7, el error con sus dos errores sin imagen, el terminado, la verificación, las precauciones y las alternativas. Los materiales dicen unos 2 m de cuerda: el puño del modelo usa más, porque es más grande que uno real; se confirma al atarlo.
- **Pruebas:** `tests/test_puno_de_mono.py` (la carga, la forma, los cruces del método, los pasos sin fallas con 3 y 4 vueltas, las etiquetas al apretar y al meter el nudo, el error, los nombres, el volteo, las imágenes y la hoja). En `tests/test_cabeza_de_turco.py`, la lista de tipos de plantilla lleva el puño. Pasan 607 pruebas y 2 se saltan.
- **Los nudos publicados no cambian:** se construyeron e imprimieron desde `main` (6a4028e), antes de tocar el código, los 26 de `publicados.txt` y los 4 de la tanda 4 que ya están en `main`, y otra vez en la rama. Los 30 `modelo.json` son iguales byte a byte. De las imágenes, 16 de 8 nudos diferían en 1 nivel en 1 a 30 píxeles. Impresos esos 8 nudos solos, desde `main` también diferían de la primera referencia, en las mismas imágenes, y la rama y `main` impresos solos dan las mismas 133 imágenes (una de la mariposa alpina, que difería en 16 píxeles, sale igual impresa otra vez). Es la variación conocida del navegador.

**Con los dedos y sin el paso del nudo simple (17 de noviembre de 2026; Gabriel lo pidió al ver la primera ficha: «Mejor hágalo con los dedos y no muestres el paso donde se hace el nudo que va como núcleo»).** Eligió dos dedos solos, sin mano, y el nudo simple solo en el texto. Cambia lo que sigue; lo demás queda como arriba.
- **Los dedos se dibujan** en los pasos de las vueltas: dos cilindros parados sobre la mesa, color piel y con la punta redonda, de radio 1,3, a ±6,45 del centro y más altos que el puño (`Dedos` en `nudos/plantillas/puno.py`). Son un sólido: la cuerda no entra en ellos (`penetracion_dedos`, con el máximo de 0,05). No son un anfitrión de la especificación: la plantilla dice en qué pasos van (`dedos(hito)`), cada paso los lleva a `render/escena.js` (`dedos`) y `construir_paso` los usa para relajar ese paso (`marco["solido"]`). La hoja de revisión no los dibuja.
- **El puño suelto cambió de forma.** Con los dedos, el tercer juego tiene que pasar entre ellos, y no junto a los extremos de las primeras vueltas, como en el óvalo de antes. Ahora cada juego es una vuelta redondeada en su plano (`FormaDedos`): el primero, un óvalo alrededor de los dos dedos; el segundo, un rectángulo de esquinas redondeadas que abraza al primero por la mitad, entre los dedos, y el tercero, otro que abraza al segundo por arriba y por abajo, entre los dedos y por dentro del primero. Las esquinas tienen radio 2,5 y el primer juego deja 3 de holgura a los costados del tercero: con menos, los cambios de juego se doblaban con radio de 0,6. Suelto, el puño mide unos 23 × 15 × 14 diámetros. Los cruces y sus etiquetas son los mismos que en el puño apretado, que no cambió.
- **Los cambios de juego, en los dedos,** prolongan 30° el juego que termina y 50° el que empieza. Con 60°, el cambio quedaba a 0,96 de la última vuelta del juego anterior.
- **Lo que sigue de cada paso** sale donde termina la vuelta. El del tercer juego sale hacia atrás, a lo largo de su eje, porque esa vuelta termina bajando junto a un dedo, y cae a la mesa atrás, a la izquierda. El firme sale de la primera vuelta hacia afuera, por delante a la derecha, y no hacia atrás, donde está un dedo.
- **Son 6 pasos.** Ya no están el paso del nudo simple ni los hitos `nudo` y `centro`. El último, «Esconde el chicote y aprieta», dice que se sacan los dedos, se hace el nudo simple, se mete al centro y se aprieta; su imagen es el puño apretado, con el nudo escondido. El tercer juego ya no cruza el centro para salir junto al firme.
- **El error y su paso bien hecho van sin dedos:** en el error, el tercer juego rodea todo el puño y pasaría por ellos. Así el error se distingue mucho mejor: el tercer juego, en ámbar, por fuera de todo.
- **Resultado.** Con 3 vueltas, los 6 pasos y el error salen sin fallas: separación de al menos 1,04, curvatura de al menos 1,07, estiramiento de hasta 1,1 % y la cuerda sin entrar en los dedos. Con 4, también. La ficha cabe: 6 pasos en la página 1 y, en la 2, el error, el terminado y los textos.
- **Los nudos publicados siguen sin cambiar,** también con los dedos en `render/escena.js`: comparados con la misma referencia de `main` (6a4028e), los 30 `modelo.json` son iguales byte a byte, y las 9 imágenes de 6 nudos que diferían en 1 nivel salen iguales a las de `main` impresas solas, las 99 de esos nudos. Pasan 609 pruebas y 2 se saltan.
- **Gabriel aprobó las imágenes y el texto el 17 de noviembre:** la especificación pasó a `modelado`. Falta el filtro 1, atarlo con cuerda real siguiendo la ficha, y con él confirmar el largo de cuerda (la ficha dice unos 2 m) y el número ABOK 2200. El código entra a `main` después del adujado, si entra antes; entonces el formato pasa a la versión que siga y se vuelve a comparar con los publicados.

**El amarre diagonal (tanda 4).** Una plantilla nueva, `amarre-diagonal`, sobre la cruz del amarre cuadrado. La referencia es `entradas/amarre-diagonal/` (15 fotos y `info.txt`): una vuelta de braza alrededor de los dos palos, tres o cuatro vueltas en una diagonal, tres o cuatro en la otra, tres o cuatro ahorcados y un ballestrinque de cierre. La fuente explica por qué empieza con la vuelta de braza y no con un ballestrinque: al tirar de ella, los dos palos se juntan aunque haya un hueco entre ellos.

**Diseño (16 de noviembre de 2026; Gabriel lo aprobó el mismo día con las cuatro propuestas del final):**
- **Los palos** son la cruz de T7, en ángulo recto: el plan de T7 decía que el diagonal agregaría `angulo`, pero la propuesta de la tanda 4 los deja rectos, que es como se lee mejor. Lo único que cambia es la altura: debajo del palo de abajo se cruzan las dos diagonales, así que ahí hay dos capas de cuerda y su eje queda a `radio + 2`, no a `radio + 1`. La especificación no lo escribe: lo dice la plantilla (`CAPAS_DEBAJO = 2`), la carga lo pasa a la cruz y el cuadrado sigue a `radio + 1`. El modelo no guarda la cruz; la escena y la hoja la leen de `Cruz.datos()`, que ya da `z_abajo`.
- **Medidas y límites:**

  ```yaml
  anfitrion: {tipo: cruz, radio: 2.5, largo: 40}
  plantilla:
    tipo: amarre-diagonal
    vueltas: 3                              # en cada diagonal
    ahorcados: 3                            # entre los palos
    cierre: {poste: arriba, lado: derecha}  # ballestrinque de cierre
  ```

  - `vueltas`, de 2 a 4, es el número de vueltas en cada diagonal. La fuente da el mismo número a las dos, así que es un solo campo. No pasa de 4 porque las vueltas de una diagonal tienen que caber, una junto a otra, en los dos huecos entre los palos donde van.
  - `ahorcados`, de 2 a 6, como en el cuadrado.
  - `cierre`, como en el cuadrado: por ahora en el palo de arriba, a la `derecha` o a la `izquierda`. Las fotos lo hacen a la izquierda; la izquierda es el reflejo de todo el amarre, como en el cuadrado. Se propone a la derecha, como en el cuadrado.
  - No hay `inicio`: la vuelta de braza siempre rodea los dos palos, en el mismo lugar. El chicote siempre da tres vueltas, como en la ficha de la vuelta de braza.
  - Los 3 y 3 son los de la fuente. Con radio 2,5, la primera diagonal (la vuelta de braza y 3 vueltas, a 1,1 una de otra) ocupa unos 3,3 diámetros de ancho, y todavía cabe en los huecos. Con 4 vueltas puede no caber. Entonces `construir` falla y dice que no caben, como el cuadrado cuando un ahorcado no cabe. No se aflojan los límites: se agranda el radio o se queda en 3.
- **El camino de la cuerda,** en el orden en que se ata. Como en el cuadrado, la plantilla calcula la cuerda entera una vez, desde el chicote corto, y cada paso es su comienzo hasta su `hasta`, con el resto que cae a la mesa. La primera diagonal va de delante a la derecha hacia atrás a la izquierda. Sus vueltas pasan entre los palos por esos dos huecos (cuadrantes 4 y 2). La segunda va de delante a la izquierda hacia atrás a la derecha (cuadrantes 3 y 1).
  1. **Vuelta de braza.** El chicote rodea los dos palos en la primera diagonal: por encima del palo de arriba, entre los palos atrás a la izquierda, por debajo del palo de abajo y entre los palos delante a la derecha. En la cara de delante del palo de arriba, a la derecha del de abajo, rodea el firme y se enrolla tres veces en su propio tramo, bajando hacia el hueco. Ahí la ve quien ata.
  2. **La primera diagonal.** El firme baja por la cara de delante, junto a la vuelta de braza, y da las vueltas en el mismo sentido: por debajo del palo de abajo, de derecha a izquierda; entre los palos atrás a la izquierda; por encima del de arriba, de atrás hacia delante; y entre los palos delante a la derecha. Cada vuelta va junto a la anterior, más hacia delante a la izquierda, sin montarse. Sobre la cara de delante, la primera vuelta se aparta de la vuelta de braza lo que ocupan las vueltas del chicote, y se junta otra vez antes de llegar a lo alto del palo, como las esquinas del cuadrado se apartan a media altura (`ABRIR`).
  3. **El cambio de diagonal.** La última vuelta llega por encima del palo de arriba a su cara de delante, no baja al hueco y cruza esa cara hacia la izquierda. Ahí empieza la segunda diagonal. Nada de la primera queda a la izquierda de ese tramo, así que no cruza nada.
  4. **La segunda diagonal.** Baja entre los palos delante a la izquierda, pasa por debajo del palo de abajo de izquierda a derecha, sube entre los palos atrás a la derecha y pasa por encima del palo de arriba, de atrás hacia delante. Cada vuelta nueva va más atrás a la izquierda que la anterior. Encima del palo de arriba y debajo del de abajo pasa por fuera de las vueltas de la primera, así que va un diámetro más lejos del palo donde las cruza, con rampas suaves, como la diagonal del ballestrinque. Fuera de ahí va pegada al palo.
  5. **Los ahorcados** son los del cuadrado: vueltas tensas entre los palos, por fuera de todas las esquinas, por debajo del palo de arriba y por encima del de abajo. La salida de la última vuelta baja al hueco de delante a la izquierda y empieza el primer ahorcado sin cruzar nada. Como en el cuadrado, va en la zona de un palo mientras pasa junto a las esquinas, y el sentido de los ahorcados es el que deja esa salida.
  6. **El ballestrinque de cierre** es el del cuadrado, en el palo de arriba, junto al último ahorcado.
- **Qué se reúsa del cuadrado,** sin cambiar lo que construye: los palos (`_Palos`, `_tangente`, `_hermite`), el trazo por zonas (`trazo.py`), los ahorcados (`cerca`, `extremos`, `_cadena`) con su variante por encima del palo, el ballestrinque de cierre (`_ballestrinque`), los restos que caen a la mesa (`_resto`), la búsqueda de cruces por zona (`pasos.py`), el volteo del terminado (`Cruz.voltear`) y los nombres de la escena (`CON_FIRME`). Hoy los ahorcados y el cierre están dentro de `cuerda()`, en `amarre.py`. Se sacan a funciones que reciben las esquinas, y las dos plantillas las usan. Es mover código sin cambiar el orden de las cuentas: si el `modelo.json` del cuadrado cambia aunque sea en un decimal, se vuelve atrás y el diagonal lleva su copia. Lo nuevo va en `nudos/plantillas/amarre_diagonal.py`: las vueltas en diagonal, la vuelta de braza y el cambio de diagonal.
- **Las vueltas en diagonal.** Cada una va en un plano vertical a 45° de los dos palos, separado del de su vecina 1,1 diámetros. Sobre cada palo sigue el corte de ese plano con el palo, que es una elipse. Entre los palos baja por la tangente común de las dos elipses, como una cuerda tensa, y después se suaviza como las esquinas del cuadrado (`_hermite`). Así baja pegada a la cara de los dos palos, que es lo que Gabriel pidió en T7.
- **Cómo se cuentan los cruces:** como en el cuadrado, cada zona tiene su mapa. El palo de abajo, el de arriba y la cintura entre los dos se desenrollan, y encima es lo más lejos del eje. Entre zonas solo se comprueba la separación.
  - **La vuelta de braza:** sus 7 cruces sobre el palo de arriba, como en la ficha publicada: 2 al rodear el firme y 5 de las tres vueltas del chicote.
  - **Las dos diagonales:** cada vuelta de la segunda pasa por encima de cada vuelta de la primera dos veces: sobre el palo de arriba y bajo el de abajo. La vuelta de braza cuenta como una vuelta más de la primera. Las dos diagonales no se tocan entre los palos, porque van en huecos distintos. Las vueltas del chicote van en la cara de delante, y ninguna vuelta de la segunda diagonal las cruza: cruza la vuelta de braza por la cara de atrás.
  - **Los ahorcados:** cada uno pasa por encima de cada esquina. Cada vuelta tiene dos esquinas, y son 2n + 1 vueltas: la vuelta de braza, n de la primera diagonal y n de la segunda.
  - **El ballestrinque de cierre** tiene sus 2.
  - En total son 7 + 2·n·(n + 1) + 2·m·(2n + 1) + 2. Con 3 y 3 son 75 cruces, contra los 40 del cuadrado. La plantilla escribe esa secuencia hasta cada hito, como `_secuencias`, y se compara con la que se mide en la cuerda relajada. La consistencia entre pasos y el cruce que salta se comprueban igual.
- **Los pasos** (`hasta`, en este orden): `inicio`, `vuelta-1` … `vuelta-<n>`, `segunda-1` … `segunda-<n>`, `ahorcado-1` … `ahorcado-<m>`, `cierre-1` y `cierre`. `vueltas`, `segundas` y `ahorcados` son alias del último de cada uno. No hay `inicio-1`: la cuerda empieza en el chicote, y la vuelta de braza sin las vueltas del chicote no es un comienzo de ella. El texto puede decir `{vueltas}` y `{ahorcados}`. Se proponen 9 pasos:

  ```yaml
  pasos:
    - {titulo: Haz una vuelta de braza alrededor de los dos palos, hasta: inicio}
    - {titulo: Da la primera vuelta en diagonal, hasta: vuelta-1}
    - {titulo: Completa las {vueltas} vueltas, hasta: vueltas}
    - {titulo: Cambia a la otra diagonal, hasta: segunda-1}
    - {titulo: Completa las {vueltas} vueltas de la otra diagonal, hasta: segundas}
    - {titulo: Da el primer ahorcado, hasta: ahorcado-1}
    - {titulo: Completa los {ahorcados} ahorcados, hasta: ahorcados}
    - {titulo: Empieza el ballestrinque de cierre, hasta: cierre-1}
    - {titulo: Termina el ballestrinque, hasta: cierre}
  ```

  El paso 1 remite a la ficha de la vuelta de braza, como el cuadrado remite a la del ballestrinque. En la ficha caben 9 pasos: la rejilla tiene tres columnas, así que son 6 en la página 1 y 3 en la 2, en la misma fila donde el cuadrado tiene uno solo. El paso 1 lleva «Firme» y «Chicote»; desde el 2, solo «Chicote» (`CON_FIRME = ("inicio",)`).
- **El error común,** con imagen: la variante `ahorcados-por-fuera` del cuadrado, con los ahorcados por encima del palo de arriba en lugar de entre los palos. Se ve desde `ahorcado-1` y va junto al paso 7. Sale casi gratis, porque los ahorcados son los mismos, y es igual de común en los dos amarres. Sin imagen (`error.otros`) van dos:
  - **Empezar con un ballestrinque en un solo palo.** Los palos no se juntan, y el amarre puede soltarse. Es lo que la fuente explica.
  - **La cuerda floja mientras atas**, como en el cuadrado.
  - La otra variante que se pensó, todas las vueltas en una sola diagonal, no se propone: no caben una junto a otra en los huecos, y montadas no se pueden comparar en el mapa.
- **Nudo terminado:** como en el cuadrado. Por delante, en la vista de los pasos. Por detrás, el amarre se voltea entero como un marco (`Cruz.voltear`), y se ven las dos diagonales cruzadas bajo el palo de abajo. Se aprieta como el cuadrado (T7c).
- **Lo que cambia en el formato (v1.5, compatible):** la plantilla `amarre-diagonal`, con sus campos, sus hitos, `{vueltas}` y `{ahorcados}`, y la variante `ahorcados-por-fuera`. Con ella, el palo de abajo de la cruz queda a `radio + 2`. Ninguna especificación anterior la usa. Se agrega a «Plantillas», a «Anfitrión» (la altura de la cruz) y a «Error común» de `docs/formato-spec.md`, y se anota en el registro. La skill lleva la fila del amarre diagonal en «Elige el generador».
- **Pruebas,** en `tests/test_amarre_diagonal.py`, con la forma de `test_amarre_cuadrado.py`:
  - Se lee bien, y las medidas fuera de rango o los campos desconocidos se detectan. No lleva `inicio`.
  - Los hitos siguen la cuerda. Al pasar de 3 a 4 vueltas, los mismos pasos siguen valiendo.
  - La secuencia del método tiene 7 + 2n(n + 1) + 2m(2n + 1) + 2 cruces con 2 y 2, 3 y 3, 3 y 4 y 4 y 3. Cada vuelta de la segunda diagonal pasa por encima de cada una de la primera en los dos palos.
  - Los cruces se buscan solo dentro de cada zona.
  - El palo de abajo queda a `radio + 2` con el diagonal y sigue a `radio + 1` con el cuadrado.
  - Los 9 pasos se construyen sin fallas, sin entrar en los palos ni en otras vueltas, con los cruces del método. El error se construye como un paso más y cruza las mismas esquinas.
  - Cada paso resalta lo que agrega, y un cruce conserva su etiqueta y su lugar.
  - La escena dibuja la cruz más alta. «Firme» va solo en el paso 1. Por detrás, el amarre se voltea con los palos.
  - Las pruebas del cuadrado no cambian.
- **Archivos:**
  - `nudos/plantillas/amarre_diagonal.py` (nuevo).
  - `nudos/plantillas/amarre.py`: los ahorcados y el cierre, sacados a funciones.
  - `nudos/plantillas/__init__.py`, en `TIPOS`.
  - `nudos/plantillas/pasos.py`: la geometría de los dos amarres.
  - `nudos/anfitrion.py`: `Cruz` con las capas debajo.
  - `nudos/spec.py`: un campo interno de `Anfitrion` con esas capas, que no se escribe en el YAML, y la carga, que lo toma de la plantilla.
  - `docs/formato-spec.md`, `.claude/skills/nudo-nuevo/SKILL.md` y `tests/test_amarre_diagonal.py`.
  - Después, `specs/amarre-diagonal.yaml`, en `modelado` cuando Gabriel apruebe las imágenes.
  - No cambian `render/escena.js` ni `nudos/hoja.py`, que ya leen la altura de cada palo, ni la frase de «por detrás» de `nudos/ficha.py`.
- **Que los 26 publicados no cambien:**
  1. Antes del código, desde `main` y en un worktree aparte, se construyen e imprimen con Edge los 26 nudos de `publicados.txt`. Esa referencia queda fuera de git, con el commit anotado.
  2. Después del código, se construyen e imprimen los mismos 26 desde la rama.
  3. Los 26 `modelo.json` tienen que ser iguales byte a byte, y las imágenes de impresión iguales en RGB, píxel por píxel. Se usa el `comparar.py` de las notas de T7c.
  4. Si una imagen difiere en un nivel, ese nudo se vuelve a imprimir solo desde el commit de referencia, como se hizo con la estaca, para ver si era de la corrida.
  5. El que más importa es el amarre cuadrado, porque es el único que pasa por el código que se mueve. Pasa toda la suite.
- **Riesgos:**
  - **El ancho de la primera diagonal,** con las vueltas del chicote en la cara de delante. Si no cabe en los huecos con radio 2,5, se ajusta el apartado junto a las vueltas del chicote o se agranda el radio, mirando las imágenes.
  - **Los 75 cruces,** que hacen el amarre más lento de construir que el cuadrado, que tarda cerca de un minuto. Puede llegar a dos o tres.
- **Lo que decidió Gabriel (16 de noviembre), como se proponía:**
  1. El error con imagen son los ahorcados por encima del palo de arriba, el mismo del cuadrado. Sin imagen van empezar con un ballestrinque en un solo palo y la cuerda floja.
  2. Un solo `vueltas` para las dos diagonales, con 3 y 3 ahorcados.
  3. Son 9 pasos, y la vuelta de braza va en uno solo que remite a su ficha.
  4. El cierre va a la derecha, como en el cuadrado, aunque las fotos lo hacen a la izquierda.

**Cómo se hizo (16 y 17 de noviembre de 2026).** Está como en el diseño, salvo lo que sigue. Falta que Gabriel lo revise en las imágenes. La plantilla está en `nudos/plantillas/amarre_diagonal.py`, y las pruebas en `tests/test_amarre_diagonal.py`.
- **Palos de radio 3, no 2,5.** Con radio 2,5, la última vuelta de la primera diagonal cruza la segunda a 6° de donde tiene que empezar la segunda diagonal, en la cara de delante del palo de arriba, y la vuelta de braza no cabe en esa cara. Con radio 3 (un palo de unos 5 cm con una cuerda de 8 mm) cabe todo. Con radio 3 caben 3 vueltas en cada diagonal; con 4, construir falla y dice que no caben, y hace falta radio 4.
- **Con el cierre a la derecha, la primera diagonal va de delante a la izquierda hacia atrás a la derecha.** Es el reflejo de lo que decía el diseño. La segunda diagonal termina en la cara de delante del palo de arriba, y solo si termina a la derecha sale de ahí al primer ahorcado sin cruzar nada, como en el cuadrado. Con el cierre a la izquierda todo se refleja y queda como en las fotos.
- **Cómo van las vueltas.** Cada una va en su plano a 45° de los palos y sigue el corte del plano con cada palo. Entre los palos baja por la tangente común de los dos cortes, suavizada como las esquinas del cuadrado, y pasa al plano de la vuelta siguiente en la esquina con que baja. La segunda diagonal deja por dentro, en su plano, cada cruce con la primera: así se aparta del palo solo donde cruza.
- **La vuelta de braza.** Su tramo con las vueltas del chicote va en la cara de delante del palo de arriba, a 3,4 diámetros del firme y apartado 1,2 del palo. El chicote lo rodea en hélice, a 1,2 de su eje, con 5 cruces, y le da media vuelta al firme, que se aparta 1,2 del palo donde el chicote pasa por debajo. Al final del tramo, después de las vueltas del chicote, el tramo ya baja entre los palos: cuenta como parte de esa esquina, porque el tercer ahorcado lo cruza ahí.
- **La vuelta de braza no se relaja.** La relajación no tiene tensión, y con ella el chicote se soltaba del firme. Se probó dejar sus curvas por encima de 1,1, que es donde la relajación empieza a alisar, pero se soltaba igual, por otro lado. Por eso la vuelta de braza y el firme donde el chicote lo rodea van trazados sin quiebres (curvatura de al menos 1,05) y quedan quietos. `relajar` acepta una máscara de puntos `quietos`; sin ella no cambia nada. Igual se comprueban los cruces, la separación, la curvatura y que no entre en los palos.
- **El palo de abajo queda a radio + 2,1, no + 2.** La décima de más es aire. Sin ella, la segunda diagonal quedaba apretada contra la mesa y, en el error, un cruce bajo el palo se perdía al relajar.
- **Lo que se comparte con el cuadrado.** Los ahorcados y el cierre pasaron de `cuerda()` a `ahorcados_y_cierre`, y las alturas de los ahorcados a `alturas_de_ahorcados`, en `nudos/plantillas/amarre.py`. La cuerda del cuadrado sale igual punto por punto, con 2 y 2, 3 y 3, 4 y 3, 3 y 4 y 6 y 6, bien y con el error.
- **El error.** Después de la segunda diagonal, la cuerda baja un poco por la cara de delante y vuelve a subir en medio círculo hasta pasar por encima del palo de arriba. Los ahorcados empiezan a subirlo a 0,7 de su cara, no a 1,0 como en el cuadrado. Con 1,0, uno cruza una esquina de la vuelta de braza justo donde llega al palo y al relajar deja de cruzarla.
- **El resto** que cae a la mesa en cada paso gira más despacio que en el cuadrado, porque aquí la cuerda suele llegar bajando por la cara de un palo. En el paso 1 sale recto hacia delante, para no pasar por encima de la vuelta de braza.
- **Resultado.** Con 3 vueltas y 3 ahorcados, los 9 pasos y el error salen sin fallas: los 75 cruces del método, separación de al menos 0,99, curvatura de al menos 0,98 y estiramiento de hasta 1 %. Construirlo tarda unos tres minutos. También sin fallas con 3 y 4 y con 3 y 6, y con el cierre a la izquierda. No salen todavía: con 2 y 2, el error se dobla con radio 0,72; con 2 y 6, en el paso 9 cambia un cruce al relajar; y con 4 vueltas y palos de radio 4, la vuelta de braza se dobla con radio 0,83.
- **Los nudos publicados no cambian.** Los 26 `modelo.json` son iguales byte a byte a la referencia, construida e impresa desde 3843a16 antes del código. De las imágenes, dos difirieron (el paso correcto junto al error del ballestrinque y de la vuelta de braza), en una corrida que compartía la máquina con las pruebas. Impresos otra vez solos, desde la referencia y desde la rama, dan las mismas imágenes.
- **Pruebas.** Pasan 489 y se saltan 2: la de siempre y la de `test_estado` para el amarre diagonal, que está en borrador. `tests/test_amarre_diagonal.py` es nueva. Falló una prueba de la cabeza de turco que esperaba la lista vieja de plantillas, y se corrigió.
- **La especificación** (`specs/amarre-diagonal.yaml`) está en `borrador`, con texto propio para que Gabriel lo revise. Pide una cuerda de unos 5 m: la del modelo mide 4,5 m. Se confirma al atarlo.
- **La ficha no cabe con 9 pasos.** En la página 2, los pasos 7, 8 y 9 llenan la fila, y el par del error baja a otra: sobran unos 91 mm. En el cuadrado cabe porque su único paso de esa página comparte fila con el error. El diseño decía mal que cabían.
- **Siete pasos (17 de noviembre).** Gabriel eligió pasar a 7 pasos, como el cuadrado, en vez de cambiar la plantilla de la ficha. Las vueltas de la primera diagonal van en un solo paso (`hasta: vueltas`), y el ballestrinque de cierre en otro que remite a su ficha (`hasta: cierre`). El error va junto al paso 6. Así la ficha cabe: 6 pasos en la página 1 y, en la 2, el paso 7 en la misma fila que el error.
- **Lo que aprobó Gabriel (17 de noviembre).** Las imágenes y el texto de la ficha, y los tres cambios al diseño: palos de radio 3, la primera diagonal reflejada con el cierre a la derecha y la vuelta de braza sin relajar. El amarre pasa a `modelado` y está listo para el filtro 1, con la ficha: falta confirmar con cuerda que alcanzan unos 5 m.

**Los palos paralelos: amarre redondo y trípode (tanda 4).** Un anfitrión nuevo, `palos`, con dos o tres palos acostados uno junto al otro a lo largo de x, y dos plantillas sobre él, `amarre-redondo` y `amarre-tripode`. Es una sola tarea de código, porque las dos comparten el anfitrión y casi toda la geometría.

**Diseño (16 de noviembre de 2026, antes de implementar; Gabriel lo aprobó el mismo día con las cuatro propuestas del final: el redondo con dos ahorcados, el trípode con las vueltas alrededor de los tres palos, el error `sin-ahorcados` y las medidas propuestas):** Referencias: `entradas/amarre-redondo/` (11 imágenes), `entradas/amarre-tripode/` (17 imágenes) y las páginas 29 y 30 del manual de la Tropa. Las cuatro hacen lo mismo en los dos amarres: un ballestrinque en un palo, las vueltas, los ahorcados entre los palos y un ballestrinque de cierre en el mismo palo del inicio, al otro lado de las vueltas. Lo que no coincide va en las decisiones del final.
- **El método del redondo:**
  - Un ballestrinque en el palo de delante, a la izquierda.
  - Las vueltas alrededor de los dos palos, de izquierda a derecha, una junto a otra: por encima de los dos, por detrás del de atrás, por debajo de los dos y por delante del de delante.
  - Los ahorcados entre los dos palos, alrededor de las vueltas: bajan por el hueco a la derecha de las vueltas, pasan por debajo de ellas, suben por el hueco a la izquierda y pasan por encima.
  - Termina con un ballestrinque en el palo de delante, a la derecha de los ahorcados.
- **El método del trípode:** el mismo, con tres palos: el ballestrinque de inicio en el palo de delante, a la izquierda; las vueltas alrededor de los tres palos (o en ocho, según la decisión 2); los ahorcados del hueco de atrás, entre el palo del medio y el de atrás; los del hueco de delante, y el ballestrinque de cierre en el palo de delante, a la derecha. El orden de los huecos es el de Animated Knots: primero el que queda lejos del palo del inicio, para terminar junto a él. La cuerda pasa de un hueco al otro por encima del palo del medio, a la derecha de los ahorcados, así que ahí no cruza nada.
- **Los palos:** `anfitrion: {tipo: palos, cantidad: 2, radio: 2.5, largo: 30}`.
  - `cantidad` es 2 o 3. `radio` es el de todos los palos, de al menos medio diámetro, como los demás anfitriones; la propuesta es 2,5, un palo de 4 cm con una cuerda de 8 mm, como la cruz. `largo` es el de cada palo, mayor que su grosor; la propuesta es 30. Los palos están centrados en x = 0.
  - Van uno junto al otro a lo largo de y, simétricos alrededor de y = 0, con un hueco de 1,1 diámetros entre sus caras (`HUECO`, en el código, no en la especificación): por ahí bajan los ahorcados, y en la cuerda real los ahorcados apartan los palos lo mismo. Con dos palos, los ejes van en y = ±(radio + 0,55); con tres, en y = 0 y ±(2 radio + 1,1). El de delante es el de y negativa, hacia quien ata.
  - Sus ejes van a la altura radio + 2, como el tubo: por debajo del hueco pasan dos capas, la vuelta y el ahorcado que la rodea. Así ninguna cuerda baja de la mesa, pero los palos quedan un diámetro sobre la mesa también en los pasos antes de los ahorcados. Se mira en las imágenes; si se nota, se ve con Gabriel.
  - Cada plantilla pide su número de palos: el redondo, 2, y el trípode, 3. Otro número es un error al cargar. Si el amarre no cabe en el largo de los palos, el paso no se construye y la falla dice cuánto mide el amarre.
- **Formato del redondo:**

  ```yaml
  anfitrion: {tipo: palos, cantidad: 2, radio: 2.5, largo: 30}
  plantilla:
    tipo: amarre-redondo
    vueltas: 6        # alrededor de los dos palos
    ahorcados: 2      # entre los palos
  pasos:
    - {titulo: Haz un ballestrinque en un palo, texto: …, hasta: inicio}
    - {titulo: Da la primera vuelta, texto: …, hasta: vuelta-1}
    - {titulo: Completa las {vueltas} vueltas, texto: …, hasta: vueltas}
    - {titulo: Da el primer ahorcado, texto: …, hasta: ahorcado-1}
    - {titulo: Completa los {ahorcados} ahorcados, texto: …, hasta: ahorcados}
    - {titulo: Empieza el ballestrinque de cierre, texto: …, hasta: cierre-1}
    - {titulo: Termina el ballestrinque, texto: …, hasta: cierre}
  ```

  - `vueltas` y `ahorcados` van de 2 a 6, como en el amarre cuadrado, y salen en letras en el texto. No llevan `inicio` ni `cierre`: el método los pone siempre en el palo de delante, el inicio a la izquierda y el cierre a la derecha. Si un nudo los necesita en otro lado, se agregan con él.
  - `hasta` puede ser, en este orden, lo mismo que en el amarre cuadrado: `inicio-1`, `inicio`, `vuelta-<n>`, `vueltas`, `ahorcado-<n>`, `ahorcados`, `cierre-1` y `cierre`. Son los mismos 7 pasos, así que la ficha se arma igual: 6 en la página 1 y 1 en la 2.
- **Formato del trípode:** como el redondo, con `tipo: amarre-tripode` y `cantidad: 3`. `ahorcados` es cuántos van en cada hueco, de 2 a 6. Los ahorcados se numeran a lo largo de la cuerda, de `ahorcado-1` hasta el doble de `ahorcados`: primero los del hueco de atrás y después los del de delante. `hueco-1` es lo mismo que el último del hueco de atrás y `ahorcados`, que el último de todos. Los pasos son 7:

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

  Cómo se abren las patas va en el texto del último paso y en la verificación: la ficha muestra el trípode cerrado, sobre la mesa, como se ata.
- **Geometría:** como en el amarre cuadrado, la plantilla calcula una sola vez la cuerda entera, desde el chicote corto del ballestrinque de inicio, y cada paso es su comienzo hasta su `hasta`, más el resto que sale y cae a la mesa (`nudos/plantillas/pasos.py`, sin cambios en cómo se construye un paso). Se arma con las piezas de `nudos/plantillas/trazo.py` y las de `amarre.py` (el ballestrinque en cuatro carriles, las tangentes, las curvas de Hermite y el resto), y se relaja tensa, sin gravedad.
  - **Los ballestrinques** van como en el amarre cuadrado, sobre el palo de delante, con su cruz arriba, de cara a quien ata. Por el lado del hueco pasa una sola cuerda: ahí no va la diagonal, que es la que se levanta un diámetro.
  - **Las vueltas** van a 1,1 diámetros una de otra, como una hélice que avanza 1,1 por vuelta. Cada una rodea el contorno de los palos: sigue el arco de cada palo de afuera y, de un palo al otro, va recta, tangente a los dos, por encima y por debajo del hueco. En el trípode, esas rectas pasan tangentes por encima y por debajo del palo del medio. La primera vuelta empieza más a la derecha que el ballestrinque: el firme pasa del palo de delante al de atrás por encima del hueco, a la altura del ballestrinque, y avanza hasta la primera vuelta por la cara de atrás de ese palo, donde no hay nada. Entre el ballestrinque y la primera vuelta quedan 2,2 diámetros, para que bajen los ahorcados; lo mismo entre la última vuelta y el ballestrinque de cierre.
  - **Los ahorcados** rodean las vueltas en el plano del hueco. Bajan y suben por el hueco junto a las vueltas, a 1,05 de ellas, y cada uno 1,1 más afuera que el anterior, porque en el hueco cabe una sola cuerda. Por encima y por debajo de las vueltas van uno junto a otro, a lo largo de y, como en las fotos, y no encima del anterior. La última vuelta termina sobre el palo de delante y baja por el hueco a la derecha, donde empieza el primer ahorcado; el último ahorcado sale por arriba hacia el ballestrinque de cierre.
- **Cruces:** como en la cruz, cada tramo va en una zona y cada zona tiene su mapa. Los cruces entre zonas no se buscan; ahí solo se comprueba la separación.
  - **Cada palo**, con su superficie desenrollada (x y el arco alrededor del eje), donde encima es lo más lejos del eje, como el poste. Ahí van los ballestrinques y los arcos de las vueltas.
  - **Cada hueco**, con la superficie desenrollada de un cilindro acostado a lo largo de y, cuyo eje pasa por el medio de las vueltas a la altura de los ejes de los palos. Es la cintura de la cruz, acostada. Ahí van las rectas de las vueltas sobre y bajo el hueco, que van a lo largo de y, y las partes de los ahorcados que pasan sobre y bajo ellas, que lo rodean. Encima es lo más lejos del eje, así que cada ahorcado pasa por encima de cada vuelta, arriba y abajo. Como los ahorcados van uno junto a otro a lo largo de y, ahí no se cruzan entre ellos.
  - **Donde los ahorcados bajan por el hueco**, a los lados de las vueltas, una zona sin mapa: ahí no se buscan cruces, solo la separación. En el hueco van uno junto a otro a lo largo de x; en el mapa del hueco quedarían uno sobre otro.
  - **La secuencia** la escribe la plantilla: los 2 cruces de cada ballestrinque y 2 de cada ahorcado con cada vuelta. En el redondo, con 6 vueltas y 2 ahorcados, son 2 · 6 · 2 + 4 = 28 cruces. En el trípode, cada ahorcado cruza las vueltas en su hueco: con 6 y 2 son 4 · 6 · 2 + 4 = 52. Si al implementarlo un ahorcado tiene que pasar sobre el final de la última vuelta, como en las fotos, ese cruce se agrega al método y se dice aquí.
  - Se compara con lo que se mide en la cuerda relajada, con la consistencia entre pasos y la heurística del cruce que salta, como en el amarre cuadrado.
- **Que la cuerda no atraviese nada:** no entra en ningún palo más de 0,05 diámetros (`penetracion_palos`, como en la cruz), no queda a menos de 0,97 de otro tramo, y la curvatura (0,9) y el estiramiento (2 %) se miden como siempre. Si no caben, se cambia la forma (más hueco, otras esquinas), mirando las imágenes; los límites no se aflojan.
- **Error común:** la variante `sin-ahorcados`, la misma en las dos plantillas: después de las vueltas, la cuerda va directo al ballestrinque de cierre. Las dos fuentes dicen que lo difícil del redondo es que quede apretado, y los ahorcados son lo que lo aprieta: sin ellos, el amarre queda flojo aunque las vueltas estén bien.
  - Va junto al paso 6, `cierre-1`, con el mismo encuadre: bien hecho, el cierre empieza junto a los ahorcados; en el error, junto a las vueltas sueltas. Se ve desde `cierre-1`.
  - En la variante, `ahorcado-<n>`, `hueco-1` y `ahorcados` son lo mismo que `vueltas`, para que el paso del error resalte lo mismo que el bien hecho.
  - Hasta las vueltas es la misma cuerda, punto por punto, y su secuencia es la del paso sin los cruces de los ahorcados.
  - `error.otros`, sin imagen: en el redondo, unir dos palos para alargarlos con un solo amarre, que los deja girar (las dos fuentes recomiendan dos, separados); en el trípode, apretarlo tanto que las patas no se abren, algo que Animated Knots advierte para este amarre. Los dos dicen además, en el texto de los pasos, que se tira fuerte en cada vuelta.
- **Nudo terminado:** por delante, en la vista de los pasos. Por detrás, los palos y la cuerda se voltean juntos como una página, con media vuelta alrededor del eje y, y se apoyan en lo más bajo, como la cruz (`Palos.voltear`). Los palos siguen a lo largo de x y el de delante sigue delante; se ven los ahorcados bajo las vueltas y la parte de atrás de los ballestrinques. Es un giro rígido: la cuerda no se relaja otra vez y la secuencia no cambia. No hay apretado, como en todo nudo de plantilla.
- **Escena** (`render/escena.js`): cada palo, un cilindro de madera a lo largo de x, como el palo de arriba de la cruz, en las `y` y a la altura `z` que manda `Palos.datos()` (`{tipo: palos, radio, largo, y: [...], z}`). Echan y reciben sombra, y sus ejes entran a la sombra de contacto. `altoDeEncuadre` cuenta `z + radio`. Volteados, cambia solo `z`. El visor del sitio los ve igual, porque usa la misma escena.
- **Nombres:** como en el amarre cuadrado: en el paso del ballestrinque de inicio, «Firme» en la parte larga y «Chicote» en el extremo corto; desde la primera vuelta, solo «Chicote», en la punta de la parte larga. Los dos extremos llevan remate (`CON_FIRME`, `dos_remates`).
- **Ficha** (`nudos/ficha.py`): `POR_DETRAS["palos"]`: «Por detrás es como lo ves si volteas los palos juntos como la página de un libro». La impresión voltea el último paso como la cruz (`nudos/imprimir.py`, `terminado`, que pasa a usar el `voltear` del sólido para los dos tipos). Los materiales (cuánta cuerda) salen del largo de la cuerda del modelo y Gabriel los confirma al atarlo. Seguridad: como en el amarre cuadrado, la excepción a D1. Con estos amarres se arman construcciones a las que la gente se sube, así que la ficha no dice lo contrario, y los cuidados van en `precauciones`: revisar cada amarre y los palos, y en el trípode, que las patas apoyen en suelo firme y no se abran solas.
- **Hoja de revisión** (`nudos/hoja.py`): los palos color madera, a lo largo de x, cortados en el encuadre más un margen, como el palo de arriba de la cruz (`_palos`).
- **Formato v1.5 (o la versión que toque cuando entre), un cambio compatible:** el tipo `palos` en «Anfitrión», con su tabla de medidas; dos secciones en «Plantillas», una por amarre; la variante `sin-ahorcados` en «Error común»; lo que cambia en «Nudo terminado» y «Dónde se buscan los cruces», y su línea en el registro. «Lo que se agregará» deja de nombrar los amarres redondo y trípode, y el párrafo de la hoja de revisión suma los palos. Ninguna especificación usa nada de esto, así que los nudos publicados se cargan igual.
- **Lo que no cambia:** el amarre cuadrado, la cruz, el poste y todo lo demás. Para comprobarlo, antes del código se construyen e imprimen los 26 nudos de `publicados.txt` desde el commit de `main` del que sale la rama, en un worktree aparte, y se guardan fuera del repositorio sus `modelo.json` y sus imágenes de `impresion/`. Al terminar, se hace lo mismo en la rama y se compara: los `modelo.json`, byte a byte, y las imágenes, en RGB. Si alguna imagen difiere, ese nudo se imprime otra vez desde `main`: si también difiere de la referencia, es la variación conocida del navegador.
- **Pruebas:**
  - `tests/test_palos.py`, el anfitrión: la carga (sin `cantidad`, con `cantidad` de 1 o 4, sin `largo` o con `largo` no mayor que el grosor; una plantilla con otro número de palos es un error); dónde quedan los ejes con 2 y 3 palos; que `empujar` saca de cada palo lo que entró y `penetracion` lo mide; los datos de la escena; que el volteo es rígido, conserva la secuencia y deja los palos en la altura que dice.
  - `tests/test_amarre_redondo.py` y `tests/test_amarre_tripode.py`: los 7 pasos construyen sin fallas; la secuencia tiene los cruces que dice el método; con otras medidas (2 y 2, 4 y 3, 6 y 6) también construyen, y cambiar las vueltas regenera los pasos sin tocar nada más; un `hasta` que no existe con esas medidas es un error al cargar; el error común construye sin fallas y tiene la secuencia de la variante. Como cada amarre tarda en construirse, cada archivo lo construye una sola vez.
  - La prueba de `POR_DETRAS`, que ya pide una frase por tipo, y la de la hoja, que dibuja los palos.
- **Archivos:** `nudos/spec.py`, `nudos/anfitrion.py` (`Palos`), `nudos/plantillas/__init__.py`, `nudos/plantillas/paralelos.py` (nuevo: las dos plantillas y su cuerda), `nudos/plantillas/trazo.py` (las zonas nuevas), `nudos/plantillas/pasos.py` (su geometría y sus mapas), `nudos/imprimir.py`, `nudos/ficha.py`, `nudos/hoja.py`, `render/escena.js`, `docs/formato-spec.md`, la tabla de «Elige el generador» de la skill `nudo-nuevo` y las tres pruebas. Las piezas de `amarre.py` se usan como están; si el diagonal ya las movió, se usan de donde queden.
- **Después,** las dos especificaciones, `specs/amarre-redondo.yaml` y `specs/amarre-tripode.yaml`, con texto propio, encuadre y su ficha, para que Gabriel revise el texto y los ate.
- **Riesgo:** los ahorcados junto a las vueltas. Bajan por un hueco donde cabe una sola cuerda, rodean la esquina de la última vuelta y, arriba, se separan uno del otro a lo largo de y. Si no caben a un diámetro, se agranda el hueco o se cambian las esquinas, mirando las imágenes. En el trípode, el hueco de atrás queda tapado por el palo del medio en la vista de los pasos; se ve desde arriba y en la vista por detrás.
- **Lo que decide Gabriel:**
  1. **El redondo lleva ahorcados.** La propuesta es que sí, dos: los llevan Animated Knots («dos o tres») y el manual de la Tropa («se ahorca el amarre»). Sin ellos, el amarre son vueltas entre dos ballestrinques, y el error común tendría que ser otro.
  2. **Las vueltas del trípode: alrededor de los tres palos o en ocho.** La propuesta de la tanda 4 decía en ocho, como Animated Knots. Al leer las entradas salió que el manual de la Tropa da como método principal «unas siete vueltas alrededor de las piezas», y el ocho («en forma de S») como otra forma. Propongo alrededor de los tres. Es la geometría del redondo con un palo más, así que casi no agrega código; la banda queda apretada, como en la cuerda real; y es más fácil de seguir con la ficha. En ocho, cada vuelta pasa por cada hueco dos veces, una en cada sentido, y en el hueco cabe una sola cuerda, así que cada vuelta ocupa 2,2 diámetros a lo largo de los palos. En la imagen, sobre cada palo, las vueltas quedarían separadas por más de un diámetro, cuando en la cuerda real se aprietan. Además, en ocho los ahorcados se cruzan con las vueltas sobre la superficie de los palos de afuera, y no en el hueco, así que necesita su propio mapa. Si eliges el ocho, el resto del diseño no cambia.
  3. **El error común de los dos:** `sin-ahorcados`, con imagen, junto al paso 6. Sin imagen, en el redondo, un solo amarre para alargar un palo, y en el trípode, apretarlo tanto que las patas no se abren.
  4. **Las medidas:** 6 vueltas y 2 ahorcados en el redondo (las fotos llevan unas siete vueltas y el manual no dice cuántas); 6 vueltas y 2 ahorcados por hueco en el trípode (Animated Knots dice unas seis, y el manual, unas siete); palos de radio 2,5 y 30 de largo en los dos. Si prefieres 7 vueltas, como el manual, la plantilla acepta hasta 8 y se agregan «siete» y «ocho» a los números en letras.

**Cómo se hizo el código (16 de noviembre de 2026).** Está como en el diseño, salvo lo que sigue. Los palos están en `nudos/anfitrion.py` (`Palos`) y las dos plantillas en `nudos/plantillas/paralelos.py`. El formato es v1.5. Las pruebas son dos archivos y no tres: `tests/test_palos.py`, el anfitrión, y `tests/test_amarres_paralelos.py`, las dos plantillas juntas, porque comparten casi todo.
- **Los ejes de los palos van a la altura radio + 2,1, no + 2.** La relajación abre a 1,1 de radio toda curva más cerrada, y los ahorcados que abrazan las vueltas a 1,0 se apretaban contra lo demás y se estiraban. Ahora pasan a 1,1 por encima y por debajo de las vueltas, y abajo hace falta ese 0,1 más para no bajar de la mesa.
- **Las esquinas de los ahorcados son redondas, de radio 1,6, y los ahorcados bajan por el hueco a 1,6 de las vueltas.** Con esquinas de 1,1, el segundo ahorcado, que en su plano no abraza nada, se encogía al relajar: la relajación le cortaba las esquinas y la cuerda que sobraba se ondulaba en los costados.
- **Los ahorcados son 2 o 3 por hueco, no de 2 a 6.** Van uno junto a otro a lo largo de y, por encima y por debajo de las vueltas. Con cuatro o más, ocupan más que el hueco, quedan sobre los palos y se tuercen tanto al bajar que pierden cruces y curvatura. Las dos fuentes llevan dos o tres.
- **Los cruces son 26 en el redondo y 50 en el trípode, no 28 y 52.** Por encima de las vueltas, la primera es el firme que sale del ballestrinque de inicio, a la izquierda de los ahorcados, así que ningún ahorcado la cruza. En el trípode, en el hueco de delante, cada ahorcado cruza además la cuerda que va de la última vuelta al hueco de atrás. Son `m × (2n − 1) + 4` y `m × (4n − 1) + 4`.
- **El mapa de un hueco no se desenrolla.** Lo que va en él siempre está por encima o por debajo de las vueltas, así que su ángulo nunca llega a 0 ni a ±180°.
- **El último ahorcado de cada hueco sigue un diámetro más por encima de las vueltas.** En el mapa del hueco, su cruce con la vuelta de más a la derecha cae casi al final de su tramo, y en el paso que termina ahí a veces no se medía.
- **En el trípode, la cuerda pasa al hueco de delante dos diámetros más allá del último ahorcado de atrás, y vuelve hacia la izquierda a lo largo de 90° alrededor del palo del medio.** Con uno, la esquina entre las dos rectas quedaba con radio 0,77; con 50°, la cuerda que baja al hueco de delante se comprimía y se doblaba con 4 vueltas y 3 ahorcados.
- **Lo que sigue de la cuerda en cada paso:** después del ballestrinque de inicio o de una vuelta, sigue por encima de los palos, como la vuelta siguiente, y cae a la mesa detrás del palo de atrás; en la imagen se aleja hacia el fondo. Después de un ahorcado, sigue a la derecha y, en una curva suave, sube y gira hasta pasar alto sobre el palo de atrás. En los ballestrinques a medio hacer cae delante, como en el amarre cuadrado.
- **Resultado:** con 6 vueltas y 2 ahorcados, los 7 pasos y el error salen sin fallas en los dos amarres, con los cruces del método. En el redondo: separación de al menos 1,0, curvatura de al menos 0,93 y estiramiento de hasta 1,6 %. En el trípode: separación de al menos 0,99, curvatura de al menos 0,94 y estiramiento de hasta 1,5 %. El redondo también sale sin fallas con 2 y 2, 4 y 3, 6 y 3 y 2 y 3, y el trípode con 2 y 2, 4 y 3 y 6 y 3. **El trípode con 2 vueltas y 3 ahorcados falla:** en los pasos 5 y 7, la cuerda se dobla junto al segundo ahorcado del hueco de delante (radio 0,3). Lo que lo arregla rompe otras medidas, así que queda así: ningún nudo del libro lo usa. Construir cada amarre tarda de uno a dos minutos. Las imágenes de prueba (sin especificación, con texto de relleno) se leen: los ahorcados se ven en la canaleta entre los palos, sobre las vueltas, y en el error el cierre queda junto a las vueltas sueltas.
- **Los nudos publicados no cambian:** se construyeron e imprimieron los 26 de `publicados.txt` desde `main` (3843a16), antes de tocar el código, y otra vez en la rama. Los 26 `modelo.json` son iguales byte a byte y 264 de las 265 imágenes son iguales en RGB. La otra, el error del ballestrinque, tenía 25 píxeles distintos en 1 nivel; impresa otra vez en la rama, es igual a la de `main`, así que era la variación del navegador.
- **Pasan 517 pruebas y 1 se salta** (`tests/test_palos.py` y `tests/test_amarres_paralelos.py` son nuevas). Una del amarre cuadrado usaba `amarre-redondo` como ejemplo de una plantilla que no existe; ahora usa otro nombre.

**Las dos especificaciones (17 de noviembre de 2026; Gabriel pidió escribirlas).** `specs/amarre-redondo.yaml` y `specs/amarre-tripode.yaml`, en `borrador`, con 6 vueltas y 2 ahorcados, 7 pasos con texto propio y el error `sin-ahorcados` junto al paso 6.
- **Los errores sin imagen** (`error.otros`): en el redondo, un solo amarre para alargar un palo, que deja girar los palos como una tijera; en el trípode, las vueltas demasiado apretadas, que no dejan abrir las patas.
- **El trípode abre las patas en el texto del último paso,** «Termina el ballestrinque y abre las patas»: se cruzan las dos de afuera y la del medio se abre hacia el otro lado, como en Animated Knots. La verificación pide que se pare solo y que los palos no resbalen en el amarre, y las precauciones, suelo firme y las puntas trabadas si es blando o liso.
- **Seguridad:** como en el amarre cuadrado, la excepción a D1. No hay sección de seguridad ni nada que diga que el amarre no sostiene personas, y las precauciones piden revisar los amarres y los palos.
- **Materiales:** la cuerda del modelo mide 2,9 m en el redondo y 4,1 m en el trípode, con una de 8 mm, sin lo que se deja para manejarla. La ficha dice unos 4 m y unos 5 m; se confirma al atarlos.
- **Sin número ABOK:** Animated Knots compara el redondo con el 2103 y el trípode con el 2111, pero dice que no son el mismo método. Queda para confirmar.
- **El encuadre** es x de −12 a 12,5 en los dos, e y de −9 a 8 en el redondo y de −12 a 11 en el trípode. Los extremos de la cuerda salen del cuadro en la mayoría de los pasos.
- **Las fichas caben** después de acortar los usos y los pasos que ocupaban 6 o 7 líneas. Las dos están en `build/<slug>/ficha.pdf`.
- **Gabriel aprobó las imágenes y el texto de los dos el 17 de noviembre** («Apruebo todo»), y pasaron a `modelado`. Falta el filtro 1.

**El cabo y el refuerzo de cabo (tanda 4).** La entrada (`entradas/refuerzo-de-cabo/`) son 18 fotos de un mismo método y su descripción. El cabo, de tres cordones, está parado con la punta arriba, sujeta con cinta. El cordel se pone a lo largo del cabo, con el extremo corto hacia la punta y más allá de ella. Con el largo se dan unas vueltas apretadas hacia la punta, sobre el extremo corto. Ese extremo, que sale por encima de las vueltas, se dobla hacia abajo en un seno que queda sobre ellas, con la curva hacia la punta y su extremo por debajo de las vueltas. Se dan otras tantas vueltas encima de las dos ramas del seno, también hacia la punta, hasta que solo queda fuera la curva. El largo se pasa por el seno y se tira del extremo corto: el seno se mete bajo las vueltas de encima y arrastra al largo con él. Al final se cortan las dos puntas al ras. La descripción advierte que no se tire de más: el seno tiene que quedar a medio camino.

**Diseño (16 de noviembre de 2026; Gabriel lo aprobó el mismo día, con las seis decisiones del final tal como están):**
- **El cabo es un cilindro rígido, no una segunda cuerda.** Se pensó dibujarlo como una cuerda gruesa de verdad, con dos cuerdas (T6). No conviene, por tres razones:
  - Los cruces de dos cuerdas se buscan en la proyección desde arriba. Ahí las vueltas, que rodean el cabo, se ven casi de canto a los costados, y las ramas que van bajo las vueltas quedan una encima de otra en el mismo lugar. Es lo que en T7 obligó a usar los mapas desenrollados.
  - Una cuerda gruesa relajada se dobla y cae a la mesa por su peso, y el refuerzo se ata sobre un tramo recto.
  - Hoy no hay plantillas con varias cuerdas, y las varias cuerdas sobre un anfitrión están en «Lo que se agregará».

  Por eso el cabo es un sólido, como el poste, que solo se dibuja como cuerda. El cordel es la cuerda del nudo: mide 1 diámetro, y todas las medidas van en diámetros del cordel.
- **El tipo y sus medidas:** `anfitrion: {tipo: cabo, radio: 3, largo: 30}`. Es un cilindro horizontal a lo largo de x, con el eje en y = 0, como el poste y el tubo. La punta, cortada, está en x = 0, y el cabo sigue hacia x negativo hasta `-largo`. La punta va a la derecha: las vueltas avanzan hacia ella de izquierda a derecha, en el sentido en que se lee.
  - `radio` va de 1,5 a 8. Con 3, el cabo mide 6 diámetros: es uno de 12 mm con un cordel de 2 mm. Un cordel de 1 mm sería radio 6, pero el cordel se vería muy delgado en la ficha. Por eso se propone 3, y el texto pide un cordel delgado sin decir su grosor.
  - `largo` es mayor que `2·radio`. La plantilla comprueba además que el refuerzo quepa: el cabo tiene que pasar al menos 3 diámetros más allá del extremo corto. Si no cabe, es un error al cargar.
  - El eje queda a la altura `radio + 1`: el cabo se apoya en la mesa sobre las vueltas de abajo, igual que el poste sobre la cuerda que pasa por debajo. Fuera del refuerzo queda a un diámetro de la mesa, como el poste.
  - Solo se usa con una plantilla, como la cruz y el tubo (`_SOLO_CON_PLANTILLA`).
- **El sólido** es la clase `Cabo` de `nudos/anfitrion.py`: `punto`, `cilindricas`, `empujar` y `penetracion` como los del tubo, pero entre `-largo` y 0. Más allá de la punta no empuja, así que el cordel puede pasar por delante del corte. La medida es `penetracion_cabo` («en el cabo»), con el mismo máximo de 0,05. La relajación es la de las plantillas: sin gravedad, con choques y sin entrar en el cabo.
- **La plantilla:**

  ```yaml
  anfitrion: {tipo: cabo, radio: 3, largo: 30}
  plantilla:
    tipo: refuerzo-de-cabo
    vueltas: 4        # antes del seno, y otras tantas encima de él
  pasos:
    - {titulo: Da la primera vuelta, texto: …, hasta: vuelta-1}
    - {titulo: Da las demás vueltas, texto: …, hasta: vueltas}
    - {titulo: Haz un seno con el extremo corto, texto: …, hasta: seno}
    - {titulo: Da las vueltas sobre el seno, texto: …, hasta: seno-vueltas}
    - {titulo: Pasa el chicote por el seno, texto: …, hasta: por-el-seno}
    - {titulo: Tira del extremo corto, texto: …, hasta: tirar}
    - {titulo: Corta las puntas, texto: …, hasta: cortar}
  ```

  - `vueltas` va de 3 a 8 y cuenta las vueltas de cada mitad: son las mismas antes y después del seno, como en la fuente. Se propone 4, es decir, 8 en total. La fuente da unas 8 por mitad con un cordel más delgado. Con radio 3 y 4 por mitad, el refuerzo mide 8,8 diámetros, una vez y media el grosor del cabo, que es lo que se suele pedir. En el texto, `{vueltas}` sale en letras.
  - `hasta` puede ser, en este orden: `colocar` (el cordel a lo largo del cabo, sin vueltas), `vuelta-1` … `vuelta-<n>`, `seno`, `seno-vuelta-1` … `seno-vuelta-<n>`, `por-el-seno`, `tirar` y `cortar`. `vueltas` es lo mismo que `vuelta-<n>` y `seno-vueltas` que `seno-vuelta-<n>`. Los pasos van en ese orden y el último llega a `cortar`. Un `hasta` que no existe es un error al cargar, como en el amarre.
  - Son 7 pasos. Poner el cordel a lo largo del cabo va en el texto del paso 1, porque su imagen ya muestra el extremo corto hacia la punta. `colocar` queda disponible, como `inicio-1` en el amarre, y la especificación no lo usa.
- **Geometría.** La plantilla calcula la cuerda de cada hito entera, con piezas sobre el cabo (en coordenadas [x, ángulo, capa]) y sobre la mesa, como el amarre. Un ángulo se mide como en el poste: 0 arriba, 90 hacia quien ata. Las vueltas avanzan hacia la punta, y por delante del cabo bajan. La cámara de los pasos mira desde unos 50°, así que todo lo que va a lo largo del cabo se pone alrededor de 50°, de frente.
  - **Las vueltas,** a 1,1 una de otra a lo largo del cabo y apretadas contra él. Cada una sube un diámetro donde pasa sobre algo, como los ballestrinques del amarre, que ya van separados al trazarlos. Con 4 por mitad, las de abajo van de x = −13,4 a −9 y las de encima, de −9 a −4,6. Quedan 4,6 diámetros hasta la punta para la curva del seno.
  - **El extremo corto** va a 84°, a lo largo del cabo, bajo las primeras vueltas. En los pasos 1 y 2 sigue hasta la punta, la pasa y cae a la mesa por delante del corte. Al principio, el cordel dobla 90° desde él para empezar la primera vuelta, con radio de al menos 0,9.
  - **El seno.** Sus dos ramas van a 4,2 diámetros de arco una de otra, a 84° (la que sale de debajo de las vueltas) y a 16° (la que vuelve). Su curva, de radio 2,1, queda más allá de las vueltas de encima, hacia la punta. La rama que vuelve pasa sobre las primeras vueltas y su extremo queda sobre el cabo, más allá de ellas, sin caer a la mesa. Se separan tanto para que, en el paso de tirar, quepa entre ellas la vuelta que da el largo alrededor de la curva (abajo). Con ramas a 2,2 de arco, como se pensó primero, no cabe a un diámetro.
  - **El chicote** pasa por el seno: sale de la última vuelta entre las dos ramas, a 50°, va hacia la punta por debajo de la curva y cae a la mesa.
  - **Tirar.** La curva del seno queda a la mitad de las vueltas de encima, y el largo la rodea por dentro del seno. Entra bajo las vueltas a 33°, junto al borde de la última, da media vuelta de radio 1,05 dentro del seno, vuelve a 67° por encima de la curva y sale por el borde, hacia la mesa. La rama que vuelve queda más larga hacia afuera. Todo eso queda bajo las vueltas: en la imagen se ven sus bultos y las dos puntas que salen.
  - **Cortar.** La misma cuerda, cortada a un diámetro de donde sale de las vueltas: la rama que vuelve, donde se une la primera mitad con la segunda, y el largo, en el borde de la punta.
  - **En cada paso,** lo que sigue del largo después del hito sale por delante del cabo, desde abajo, y cae a la mesa hacia quien ata, como los restos del amarre. Por eso la imagen no tapa las vueltas.
  - **No es el «comienzo de la cuerda entera».** En el amarre y en la cabeza de turco, cada paso es el comienzo de una sola cuerda y lo que se mueve está al final. Aquí el seno, el tirar y el corte cambian el principio de la cuerda, que es el extremo corto. Por eso la plantilla da la cuerda de cada hito (`trazo(hito, previo)`, que ya devuelve los puntos y las zonas del paso) y dice ella misma qué tramo se resalta (`inicio` y `fin` de `TrazoDePaso`). En las vueltas se resalta lo que agrega el paso; en `seno`, el extremo corto hasta donde sale de las vueltas; en `tirar`, el extremo corto hasta la curva, que es lo que se tira, y en `cortar`, nada. `nudos/plantillas/pasos.py` no cambia, salvo `geometria()`, que reconoce la plantilla nueva.
- **Cruces.** Como en el tubo: los tramos sobre el cabo se comparan en su superficie desenrollada (x y el arco alrededor del eje, con periodo de una vuelta), donde encima es lo más lejos del eje, y los de la mesa, en la proyección. Entre las dos zonas no se buscan. El corte del mapa va atrás y abajo, a 230°, donde no hay cruces.
  - La plantilla escribe la secuencia del método: cada vuelta pasa por encima de lo que va a lo largo del cabo bajo ella; la rama que vuelve pasa por encima de las primeras vueltas; la curva del seno, por encima del chicote. Las vueltas no se cruzan entre sí, porque van una junto a otra.
  - Con `n` vueltas por mitad, `vuelta-<k>` tiene k cruces; `seno`, 2n; `seno-vuelta-<k>`, 2n + 2k, y `por-el-seno`, 4n + 1. Con 4, son 4, 8, 16 y 17. En `tirar` y en `cortar`, la plantilla los cuenta con su geometría: con 4 son unos 20 y 14. En `cortar` faltan los de la rama que vuelve sobre las primeras vueltas, porque se cortó.
  - Las etiquetas son números, como siempre, y no cambian de un paso a otro mientras el cruce sea el mismo. En `tirar`, los cruces que se movieron llevan etiquetas nuevas: el de la curva con el chicote y los de las vueltas de encima, que ahora pasan sobre el largo y no sobre el seno. Así la consistencia entre pasos y los cruces que saltan se comprueban igual que en el amarre, sin cambiar `consistencia` ni `cruces_que_saltan`.
- **Que el cordel no atraviese nada:** no entra en el cabo más de 0,05, ningún tramo queda a menos de 0,97 de otro, la curvatura mínima es 0,9 y el estiramiento máximo es 2 %. Son los límites de siempre, y no se aflojan.
- **Error común** (`variante: por-fuera-del-seno`, desde `por-el-seno`): el chicote pasa por encima de la curva del seno, no por dentro. Al tirar del extremo corto, el seno sale sin arrastrarlo y el refuerzo se deshace. Es la misma cuerda que el paso 5 con ese cruce al revés: el chicote se levanta sobre la curva, en vez de pasar por debajo. Se construye y se comprueba como un paso más y se muestra junto al paso 5, con el mismo encuadre. El chicote va en ámbar, así que se ve si pasa por encima o por debajo de la curva azul.
  - **Sin imagen** (`error.otros`), dos errores. El primero es tirar de más: si el seno pasa más allá de las vueltas de encima, el largo queda suelto sobre las primeras y se sale. El segundo son las vueltas flojas o separadas: el refuerzo se corre hacia la punta y se sale por ella.
- **El nudo por detrás:** se gira el cabo media vuelta alrededor de su eje, como se gira en la mano, igual que el tubo. Es un giro rígido, así que la secuencia no cambia y no se relaja otra vez. Lo que estaba arriba y de frente queda abajo y atrás, así que el giro se apoya después en lo que queda más abajo, como la cruz al voltearse (`Cabo.voltear` devuelve el paso girado y los datos del cabo girado para la escena). Se mira con la vista de los pasos y con el encuadre girado del tubo (`girado_y`). En la ficha: «Por detrás es como lo ves si giras el cabo media vuelta» (`POR_DETRAS["cabo"]`). Por detrás se ven solo vueltas, que es lo que se busca: que el refuerzo no muestre puntas en ningún lado.
- **El apretado:** no hay, como en todo nudo de plantilla. El paso de cortar ya va con las vueltas apretadas.
- **Los nombres.** El largo es el que se mueve, así que lleva «Chicote» en su punta desde el paso 1 hasta el de tirar. Ningún paso tiene firme (`CON_FIRME` vacío). Los dos extremos llevan remate (`dos_remates`). En `cortar` no va ningún nombre: la plantilla dice en `NOMBRES` qué hitos no llevan «Chicote», y `nudos/exportar.py` le hace caso. Es un atributo nuevo y opcional de las plantillas: sin él, como en el amarre y la cabeza de turco, todo sigue igual. El texto llama «extremo corto» al otro extremo, que no lleva nombre en la imagen.
- **En la escena** (`render/escena.js`), el cabo es una cuerda crema, con la trenza de las cuerdas (`COLORES.crema`). Se dibuja como un `TubeGeometry` recto, para que la trenza vaya a lo largo como en las demás cuerdas, y se repite cada π · 2 · radio. La punta, en x = 0, es un disco plano del crema oscuro de la trenza, para que se vea el corte, y el otro extremo, en `-largo`, también. Echa y recibe sombra, y su eje entra a la sombra de contacto como el de los palos. `altoDeEncuadre` cuenta `z + radio`, como el tubo. En gris, el cabo crema queda claro, el cordel azul oscuro y el ámbar en medio. No lleva cinta: si la punta se deshilacha, el texto dice que le pongas cinta antes. La trenza no es la del cabo de tres cordones de la fuente; si en la página de prueba no se lee como cuerda, se le hace después una textura torcida, sin cambiar el formato.
- **En la hoja de revisión** (`nudos/hoja.py`), el cabo se dibuja color crema en las dos vistas, cortado en la punta y, hacia el otro lado, en el encuadre más un margen, como el poste. Como en la cabeza de turco, la hoja lleva además el cabo desenrollado: la vista desde arriba no muestra la mitad de las vueltas, ni lo que va bajo ellas. `mapa()` se generaliza: hoy recibe los `senos` del tubo para saber dónde cortar, y pasa a recibir el ángulo del corte (230° en el cabo). `python -m nudos hoja` y `revision` lo piden para el cabo como para el tubo.
- **Ficha:** 7 pasos, 6 en la página 1 y 1 en la 2, como el amarre. El error va junto al paso 5. El terminado, por delante y por detrás. Materiales: el cabo, unos 60 cm de cordel delgado (se confirma con el modelo y al atarlo) y algo para cortar. No hay sección de seguridad: el refuerzo no sostiene nada. El número ABOK de la fuente (3443) se confirma con los demás.
- **Formato v1.5, un cambio compatible** (o el número que siga, según el orden en que entren los anfitriones de la tanda 4): el tipo `cabo` en «Anfitrión», con su tabla de medidas; la plantilla `refuerzo-de-cabo` en «Plantillas», con sus hitos y su variante en «Error común»; el cabo en «Nudo terminado» y en «Dónde se buscan los cruces», y su línea en el registro. «Plantillas» deja de decir que cada paso es el comienzo de la cuerda entera: dice que en el refuerzo la plantilla da la cuerda de cada paso. Ninguna especificación usa nada de esto, así que los nudos publicados se cargan igual. La tabla «Elige el generador» de la skill `nudo-nuevo` lleva la fila del refuerzo de cabo, como la del amarre.
- **Lo que no cambia:** el poste, la cruz, el tubo, los cilindros parados, el camino de los nudos libres y las plantillas del amarre y la cabeza de turco. Para comprobarlo:
  1. Antes de tocar el código, en un worktree aparte desde la punta de `main` donde empieza el código (después de los anfitriones de la tanda 4 que entren antes), se construyen e imprimen con Edge los 26 nudos de `publicados.txt` (`construir` e `imprimir`). Sus `modelo.json` e imágenes se copian a una carpeta de referencia fuera de git.
  2. Al final, lo mismo en la rama.
  3. Los `modelo.json` se comparan byte a byte. Las imágenes se comparan en RGB, contando los píxeles distintos y cuánto difieren.
  4. Si alguna imagen difiere, ese nudo se imprime otra vez desde `main` en el worktree de referencia. Si también difiere de la primera referencia, en otros píxeles y por 1 nivel, es la variación conocida del navegador. Si no, hay que arreglar el código.
  5. Corre la suite entera.
- **Pruebas** (`tests/test_refuerzo_de_cabo.py`, con una especificación de prueba que no es del libro):
  - la carga: el cabo sin plantilla, sin `radio` o `largo`, o con `largo` muy corto para el refuerzo; `vueltas` fuera de 3 a 8; un `hasta` que no existe, pasos fuera de orden o un último paso que no es `cortar`;
  - construye sin fallas con 4 vueltas, y también con 3, 6 y 8. El cordel no entra en el cabo;
  - el número de cruces de cada hito, el de la fórmula de arriba;
  - las etiquetas que siguen en `tirar` están en el mismo lugar, y la consistencia entre pasos pasa;
  - el error tiene los mismos cruces que el paso 5, con el de la curva al revés;
  - el giro por detrás conserva la secuencia, no entra en la mesa y manda a la escena el cabo girado;
  - la escena recibe el cabo con su tipo, radio, largo y altura, y `cortar` no lleva nombres.

  En `tests/test_hoja.py`, la hoja dibuja el cabo y su mapa. La prueba de que cada tipo de anfitrión tiene su frase en `POR_DETRAS` ya existe y cubre el cabo.
- **Archivos:** `nudos/spec.py`, `nudos/anfitrion.py` (`Cabo`), `nudos/plantillas/refuerzo.py` (nuevo), `nudos/plantillas/__init__.py`, `nudos/plantillas/pasos.py` (`geometria()`), `nudos/plantillas/trazo.py` (la zona del cabo), `nudos/exportar.py` (`NOMBRES`), `nudos/imprimir.py` (el terminado sobre el cabo), `nudos/ficha.py` (`POR_DETRAS`), `nudos/hoja.py` y `nudos/__main__.py` (el mapa del cabo), `render/escena.js`, `docs/formato-spec.md`, la tabla de la skill `nudo-nuevo`, `tests/test_refuerzo_de_cabo.py` y `tests/test_hoja.py`. Después, `specs/refuerzo-de-cabo.yaml`, con texto propio, en `borrador` hasta que Gabriel revise sus imágenes.
- **Riesgo:** el paso de tirar. Bajo las vueltas de encima quedan la curva del seno y la vuelta que da el largo alrededor de ella, entre las dos ramas, con las vueltas encima. Es donde más tramos hay en menos espacio. Si no cabe a un diámetro con estas medidas, se separan más las ramas o se agranda el radio del cabo, mirando las imágenes. Los límites no se aflojan. El otro riesgo es que ocho vueltas de cordel no se lean en la ficha; eso se ve en la página de prueba, y si pasa, se baja `vueltas` a 3.
- **Lo que decidió Gabriel (16 de noviembre):** aprobó las seis propuestas.
  1. El cabo como cilindro rígido dibujado como cuerda crema, recto, con la punta cortada a la derecha y sin cinta, en vez de una segunda cuerda.
  2. Las medidas: radio 3 (un cabo de 12 mm con un cordel de 2 mm) y 4 vueltas por mitad.
  3. Los 7 pasos, con «Corta las puntas» al final: el terminado es el refuerzo cortado, sin puntas a la vista.
  4. El error con imagen: el chicote por encima del seno, no por dentro. Sin imagen: tirar de más y las vueltas flojas.
  5. Por detrás, el cabo girado media vuelta en la mano, como el tubo.
  6. En el paso de tirar, el seno se dibuja abierto bajo las vueltas, con el largo dando la vuelta por dentro de él. En la cuerda real se cierra al apretar, pero queda tapado por las vueltas, así que la imagen muestra lo mismo.

**Cómo se hizo (16 y 17 de noviembre de 2026).** Con el diseño, salvo lo que sigue. Está en `nudos/plantillas/refuerzo.py` (la plantilla y su geometría), `Cabo` en `nudos/anfitrion.py` y `specs/refuerzo-de-cabo.yaml`, en `borrador`.
- **La cuerda de cada hito se traza en el mapa del cabo,** x a lo largo y el arco alrededor, pieza por pieza: el extremo corto, cada vuelta, la rama que vuelve, la curva del seno y el chicote. Cada pieza tiene un nivel, y en un cruce va encima la de nivel más alto. La plantilla escribe la secuencia con los cruces de ese mapa y esos niveles. La etiqueta de un cruce es la de sus dos piezas en el mismo lugar alrededor del cabo, así que el de la curva con el chicote es el mismo al pasarlo y al tirar, aunque se corra a lo largo del cabo.
- **La altura sale de lo que hay debajo:** un punto que en el mapa queda a menos de 0,95 de un tramo más bajo va un diámetro sobre él, y toda la cuerda sube y baja en rampas de 2,4 (más largas donde sube dos capas). Entre dos subidas cercanas de un mismo tramo no baja. Las rampas no bajan a un tramo que tiene algo encima, salvo una vez al chicote que sale de la última vuelta: si no, la última vuelta, el chicote y lo que los cubre se levantaban unos a otros sin parar.
- **El seno es más ancho que en el diseño:** sus ramas van a 7 diámetros de arco una de otra (a 106° el extremo corto y a −16° la rama que vuelve) y no a 4,2, y su curva es plana, con esquinas de radio 1,2. Así la última vuelta pasa sobre la rama que vuelve lejos de donde el chicote gira hacia el seno.
- **Al pasar el chicote son 4n + 2 cruces, no 4n + 1:** antes de girar hacia el seno, la última vuelta pasa otra vez sobre la rama que vuelve. Con 4 vueltas son 18.
- **Tirar y cortar, simplificados (Gabriel lo eligió el 17 de noviembre).** El diseño ponía la curva del seno a la mitad de las vueltas de encima, con el chicote dando media vuelta alrededor de ella. No cabe: la media vuelta, la subida del chicote sobre la curva y la separación con las primeras vueltas piden unas 7 vueltas encima, y aun con 8 la relajación arrugaba las partes que bajo las vueltas van de costado, paralelas a ellas, porque sus cruces se forman y se deshacen. Ahora, al tirar, la curva queda apretada contra el borde de las vueltas, con el chicote enganchado y todavía a la vista, y la rama que vuelve sale lo que se acortó el seno. En el paso 5 la curva va más suelta, para que se note la diferencia. Al cortar, el seno queda escondido bajo las vueltas de encima, lo más cerca de las primeras que se puede, y el chicote pasa bajo su curva y termina dentro de él, sin el doblez que hace en la cuerda real. Por fuera se ve igual: vueltas y la punta corta de la rama que vuelve. El tramo recto de la curva escondida va justo entre dos vueltas, que pasan sobre él sin cruzarlo.
- **`vueltas` va de 4 a 8:** con 3, el seno no cabe escondido. Con 4, la del libro, y con 8 los siete pasos construyen sin fallas. Con 5, 6 y 7, los pasos 1 a 6 también, pero el de cortar se dobla bajo las vueltas (radio de 0,2 a 0,4): queda para cuando un nudo lo necesite. `construir` lo dice como falla.
- **Los nombres:** «Chicote» desde el paso 1 hasta el de tirar. Al cortar no va ningún nombre ni resaltado: la plantilla lo dice en `SIN_NOMBRES`, que `nudos/exportar.py` lee.
- **La especificación:** 7 pasos con texto propio, el error y sus dos errores sin imagen, el encuadre de los pasos y uno más cerca para el terminado. La familia es «Cuidado de la cuerda», que es nueva y la confirma Gabriel, como el número ABOK 3443.
- **La escena:** el cabo es una cuerda crema con la trenza de las demás, sin el hilo de color, que a ese grosor se veía como una raya. Los dos cortes son discos del tono medio de la trenza. **La hoja de revisión** lo dibuja color crema y además desenrollado, como el tubo, con cada cruce en el punto de la cuerda más cercano a su lugar en la mesa.
- **Formato v1.5** (`docs/formato-spec.md`), y la fila del refuerzo en la tabla «Elige el generador» de la skill.
- **Las pruebas** (`tests/test_refuerzo_de_cabo.py`): la carga, el cabo, los cruces del método, los siete pasos sin fallas, la etiqueta del cruce de la curva al tirar, el error, los nombres, el giro por detrás, las imágenes y la hoja. Pasan 480 pruebas y 2 se saltan.
- **Los nudos publicados no cambian:** se construyeron e imprimieron los 26 de `publicados.txt` desde `main` (3843a16), antes de tocar el código, y otra vez en la rama. Los 26 `modelo.json` son iguales byte a byte, y 233 de las 239 imágenes son iguales en RGB. Las otras 6, de 6 nudos, difieren en 1 nivel en 1 a 23 píxeles: impresas otra vez, desde `main` o desde la rama, salen iguales a la referencia, así que es la variación conocida del navegador.
- **La ficha cabe:** 6 pasos en la página 1 y, en la 2, el paso 7, el error con los dos errores sin imagen, el terminado, la verificación, las precauciones y las alternativas. Para que la página 1 cupiera se acortaron los usos, los materiales y los pasos 1, 4 y 6. El error lleva su propio encuadre, cerca del cruce de la curva con el chicote: con el de los pasos, el bien y el mal casi no se distinguían.
- **Gabriel aprobó las imágenes y el texto el 17 de noviembre:** la especificación pasó a `modelado`. Falta el filtro 1, atarlo con cuerda real siguiendo la ficha. El código entra a `main` después de los otros anfitriones de la tanda 4, si entran antes; entonces el formato pasa a la versión que siga y se vuelve a comparar con los publicados.

**La estaca del tensor ajustable (tanda 3).** La entrada (`entradas/tensor-ajustable`) es una sola imagen con cuatro dibujos: una estaca clavada, la cuerda que le da la vuelta a ras del suelo y el nudo sobre el firme, a unos diez diámetros de ella.

**Diseño (15 de noviembre de 2026; Gabriel lo aprobó el mismo día):**
- **El tipo y sus medidas:** `anfitrion: {tipo: estaca, radio: 1.5, alto: 5}`. Es el mismo cilindro parado en x = y = 0 que el destorcedor, con las mismas reglas (radio de al menos medio diámetro y alto mayor que 1), de madera y más alto. Es redondo, aunque el dibujo la muestra cuadrada: una cuadrada sería otro sólido, con otro empuje. El alto se elige al dibujar; con 5 se ve como estaca y casi no tapa la cuerda que pasa detrás de ella.
- **Cómo se construye:** como con el destorcedor. `EN_LA_MESA` lleva los dos, y en `nudos/anfitrion.py` comparten la clase `Parado`; `Estaca` solo cambia el nombre de su medida (`penetracion_estaca`) y lo que manda a la escena.
- **El nudo por detrás** se voltea como una página, como si sacaras la estaca y la volvieras a clavar. En el uso real la cuerda está tensa en el aire, y su otra cara es la que ves desde el otro lado de la cuerda, que es lo mismo. La estaca sigue en la imagen, en el mismo lugar. La ficha: «Por detrás es como lo ves si sacas la estaca, volteas el nudo como la página de un libro y la vuelves a clavar».
- **El apretado** es el del destorcedor.
- **En la escena,** de madera, como los palos. Al encuadrar, su alto no levanta toda la caja, como el del destorcedor: se encuadran solo las cuatro esquinas de su tapa, para que se vea entera sin achicar el nudo, que es largo. El destorcedor no cambia.
- **En la hoja de revisión,** color madera. **En la ficha,** las frases de «por detrás» están en `POR_DETRAS` (`nudos/ficha.py`), con una prueba de que cada tipo de anfitrión tiene la suya.
- **Formato v1.4, un cambio compatible.** La skill lleva la estaca en «Elige el generador».

**Cómo se hizo (15 y 16 de noviembre de 2026).** Está como en el diseño (7680606).
- **Los nudos publicados no cambian:** los 16 `modelo.json` son iguales byte a byte a la referencia, construida e impresa desde 74e1b1b antes del cambio. De las imágenes, 6 de 5 nudos diferían en 1 nivel en 4 a 20 píxeles; impresos otra vez desde 74e1b1b en un worktree aparte, esos 5 nudos dan las mismas imágenes que la rama, así que la variación era de la corrida de referencia.
- Pasan 432 pruebas y 1 se salta (`tests/test_estaca.py` es nueva).
- **El tensor ajustable:** cuatro pasos y ocho cruces. El chicote da dos vueltas al firme dentro de la gaza, hacia la estaca (cruces 1 a 4), pasa por debajo del tramo que sube a las vueltas (5) y da una vuelta más por fuera, más lejos de la estaca (6 y 7), y sale entre su propio tramo y el firme (8). Con vueltas de radio 1,3 a 1,5, el reverso y el error común se comprimían hasta 8 %. Con las del nudo aguja (radio 1,75 y una onda de 0,5 en el firme) no queda ninguna falla. La duda principal es el cruce 8: el dibujo es una perspectiva de la cuerda en el aire, y leído desde arriba deja el chicote por fuera de su tramo, sin nada que lo apriete. Se puso como lo pide un cote, y se revisa en el filtro 1.

**Los tres borradores en `main` (16 de noviembre de 2026).** Gabriel revisó las hojas del ballestrinque doble, la vuelta de braza y el tensor ajustable y los aprobó el 16 nov. Entraron a `main` con la estaca (formato v1.4) y la hoja de revisión que encuadra el reverso volteado, y pasaron a `modelado`. Los 16 `modelo.json` publicados son iguales byte a byte a la referencia de 74e1b1b, y sus imágenes también; dos de la vuelta de escota variaron en 1 nivel en la corrida con todos y salen iguales impresas solas. Pasan 446 pruebas y 1 se salta. Las tres fichas caben y están listas para el filtro 1. Las dudas que se revisan con cuerda: en la vuelta de braza, los cruces 1, 3, 4 y 6; en el tensor ajustable, el cruce 8.

**Las tres ramas de la tanda 4 en `main` (17 de noviembre de 2026; Gabriel pidió integrarlas).** Entraron de a una, con un merge cada una: el amarre diagonal (v1.5) sin conflictos, porque salía de `main`; los palos paralelos (v1.6, ed80a80) y el cabo (v1.7, bab9c59) con conflictos en las listas de anfitriones y plantillas, la hoja, la impresión del nudo por detrás, la escena, el formato y el plan, donde quedaron los dos lados. Cada rama decía ser la v1.5, así que los palos pasaron a v1.6 y el cabo a v1.7.
- **Los 26 publicados no cambian:** sus `modelo.json` son iguales byte a byte a la referencia (la de 74e1b1b para los 16 primeros y la de 3843a16 para los diez de la tanda 3), y sus imágenes, iguales en RGB. Dos difirieron en la corrida con todos: el prusik salió igual impreso solo, y el tensor ajustable, en 4 píxeles de 1 nivel, sale igual al de `main` impreso otra vez desde 3843a16 en un worktree aparte, así que la variación era de la referencia.
- **Pasan 577 pruebas y 1 se salta.** La de la cabeza de turco que lista las plantillas ahora las nombra todas.
- **Las cuatro fichas caben:** el amarre diagonal, el redondo, el trípode y el refuerzo de cabo, en `modelado`. Falta el filtro 1.

**Construir con todos los núcleos (17 de noviembre de 2026).** Construir relajaba cada paso en un solo núcleo, y la suite tardaba 45 minutos. Ahora `nudos/procesos.py` abre un grupo de procesos, uno por hilo de la computadora. `construir` relaja a la vez los pasos y el error común; el reverso y el apretado por delante esperan al último paso, y el apretado por detrás, al reverso. En un nudo de plantilla, la cuerda entera se calcula una vez y cada paso se relaja en su proceso. Lo usan `construir`, `diagnostico`, `imprimir`, `ficha`, `revision`, `sitio` (todos los nudos a la vez) y `mejoras`; `hoja` lee el `modelo.json` que deja `construir`. `NUDOS_PROCESOS=1` vuelve a un solo proceso, y un programa leído de stdin construye en uno solo, porque los procesos nuevos no pueden volver a importarlo. La física (`_largos`, `_colisiones`, `relajar`) no cambió.
- **Los procesos del grupo arrancan con `OPENBLAS_NUM_THREADS=1`.** Sin eso, cada proceso comprometía 1,5 GB al importar numpy (los búferes de OpenBLAS para 24 hilos), y 28 procesos agotaban la memoria de la computadora: la impresión que corría al lado falló.
- **Los resultados no cambian.** Antes del código se construyeron e imprimieron desde `main` (e4daa3b) los 26 nudos de `publicados.txt` y los 4 de la tanda 4. Con la rama, los 30 `modelo.json` son iguales byte a byte, y los 30 modelos, construidos en un solo proceso y con el grupo, son idénticos con todos los decimales, también en qué apretado es el mismo objeto que el último paso. De las imágenes, 6 de 3 nudos difirieron en 1 o 2 niveles en 1 a 27 píxeles. El ballestrinque doble sale igual a la referencia impreso solo, y el arnés de hombre y la media llave salen iguales desde `main` y desde la rama, así que la variación era del navegador en la corrida de referencia.
- **La suite** construye una sola vez, al empezar, todos los nudos de `modelado` o más, en hilos que mandan sus pasos al grupo mientras las demás pruebas siguen (`modelos` en `tests/conftest.py`). `test_sitio.py` y `test_estado.py` comparten esos modelos, en vez de construir otra vez los 22 publicados que no tenían fixture. Con pytest-xdist (`-n 4 --dist loadfile`), el primer proceso que llega construye los nudos y deja cada uno en la carpeta compartida de la corrida en cuanto está; los demás los leen de ahí. Las pruebas no escriben en `build/`: las que dibujan usan `tmp_path`. Con 8 procesos tarda lo mismo que con 4: el límite es el amarre cuadrado y las pruebas de su archivo. `tests/test_procesos.py` comprueba que con procesos y sin ellos da lo mismo.
- **Tiempos** (la sesión del adujado usaba la computadora al mismo tiempo):

| | Antes | Después |
|---|---|---|
| `construir amarre-diagonal` | 68 s | 16 s |
| `diagnostico as-de-guia --pasos 3` (un paso) | 1,7 s | 1,7 s |
| `diagnostico as-de-guia` (siete pasos) | 8,0 s | 2,7 s |
| Construir los 30 nudos de `modelado` o más | 1568 s en un núcleo; 115 s con un proceso por nudo | 90 s |
| La suite, `python -m pytest` | 45 min 29 s, con otras construcciones al lado | 6 min 47 s a 7 min 15 s |
| La suite con `-n 4 --dist loadfile` | | 3 min 27 s a 3 min 58 s |

Un paso solo no se reparte: para eso habría que tocar la física, y eso es otra tarea. Pasan 583 pruebas y 1 se salta.
- **Cómo entró (17 nov, 6a4028e).** Con `merge --no-ff`, sin conflictos. Los 26 publicados, impresos desde `main`, contra `ref-3843a16`: los `modelo.json` iguales byte a byte; tres imágenes difirieron en 1 nivel (16, 4 y 1 píxeles). La mariposa alpina y la media llave salen iguales impresas solas; el paso 2 del tensor ajustable sale igual impreso desde 3843a16 en un worktree aparte, así que la variación era de la referencia. La suite pasa en `main`: 583 pruebas y 1 se salta, en 13 min 28 s, con la sesión del adujado usando la computadora al mismo tiempo. Las cuatro fichas de la tanda 4 se arman y caben.

**El adujado y el puño de mono en `main`, y los seis de la tanda 4 en el sitio (17 y 18 de noviembre de 2026).** Las dos ramas salieron de `main` antes de construir con todos los núcleos; entraron con `merge --no-ff`, primero el adujado (7a5ccdb) y después el puño de mono (65f4fde).
- **Conflictos:** en `construir.py` y `plantillas/pasos.py` quedó el código en paralelo de `main` con lo que agrega cada plantilla: las dos clases (`_Adujado` y `_Puno`) y un solo `construir_paso`, que no relaja si todo está quieto (el adujado) y mide la penetración en los dedos si el paso los tiene (el puño). El nudo terminado por detrás se arma en el modelo solo para una plantilla sin anfitrión que no se voltea ella misma (el adujado); el puño de mono se voltea con su `voltear`, al imprimir, como en su rama. El mensaje de una plantilla sin anfitrión con `anfitrion` dice las dos cosas que esperan sus pruebas. En el formato, el adujado es la v1.8 y el puño de mono pasa a ser la v1.9; en el plan, la skill y las pruebas de tipos quedan los dos.
- **Comprobación:** el adujado y el puño de mono dan el mismo `modelo.json` que en sus ramas, y el adujado, el mismo con procesos y con uno solo. Los 26 publicados contra `ref-3843a16`: modelos iguales byte a byte; difirieron el paso 2 del tensor ajustable (la variación conocida de la referencia) y dos imágenes del arnés de hombre (5 y 4 píxeles, 1 o 2 niveles), que salen iguales impreso solo. Los cuatro de la tanda 4 que ya estaban, contra su impresión de d7b47f9: iguales, modelos e imágenes. Las dos fichas nuevas caben. La suite con `-n 4 --dist loadfile`: 632 pruebas pasan y 1 se salta, en 3 min 33 s; `test_con_mejoras_dibujar_dos_veces_da_lo_mismo` falló una vez con los cuatro procesos (el navegador, cargado, dibujó distinto la segunda vez) y pasa sola tres de tres.
- **Filtro 1 y publicación:** Gabriel ató los seis con cuerda real y los aprobó el 17 nov, con las fichas de los commits en que entraron a `modelado` (24d7d39, e8db8af, 413c3c8, eac11dd y 126d0ec). Pasaron a `cuerda-ok` y a `publicados.txt`; el sitio se publicó el 18 nov. El filtro 2 sigue en pausa.


**Punto de control de la tanda 4 (23 de noviembre de 2026; Gabriel lo cerró el mismo día):**
- **Los seis nudos están en el sitio** desde el 18 nov y en `cuerda-ok`, con su filtro 1. El sitio tiene 32 nudos; ninguno llega a `publicado`, porque el filtro 2 sigue en pausa.
- **La suite pasa** (639 pruebas el 22 nov, con `referencia` y `comparar`), y los modelos de los 26 anteriores siguen iguales byte a byte.
- **Lo que cambió en la forma de trabajar:** construir con todos los núcleos, el plan sin historia, `referencia` y `comparar`, y el modelo y el esfuerzo por tipo de sesión (ver la entrada siguiente).
- **Lo que sigue:** la tanda 5, con su propuesta escrita en la rama `claude/tanda-5-propuesta-7431fd` (e00dd78), que Gabriel revisa.

**El cordino del prusik sin «Chicote» (23 de noviembre de 2026; Gabriel pidió hacerlo en la sesión gestora).** El cordino es un anillo: sus dos tramos van al pescador doble que lo cierra, así que el extremo de su recorrido no es un chicote. `dos_firmes` solo valía para un nudo de una sola cuerda.
- **Cómo se hizo:** `dos_firmes: true` puede ir en una cuerda, dentro de `cuerdas` (formato v1.10, un cambio compatible). Esa cuerda lleva su nombre junto a su firme, como las demás, y el otro extremo no lleva nombre: los dos tramos van juntos y dos «Cordino» se pisarían. En los pasos donde se mueve esa cuerda, `chicote` es null (`cuerda_chicote` en `nudos/exportar.py`), y las imágenes no piden el nombre «Chicote» si ningún paso lo lleva (`nombres` en `nudos/imprimir.py`). El remate del final no cambia: queda en el borde de la imagen.
- **Comprobación:** con `referencia` y `comparar` contra la de 22 nov (Edge 158.0.4370.33), 31 de 32 nudos iguales, modelos e imágenes. Del prusik, el `modelo.json` es igual y solo cambian sus 11 imágenes, donde ya no va «Chicote». Los cruces no cambian, así que su filtro 1 sigue valiendo.

**Gastar menos tokens, segunda parte (22 de noviembre de 2026; Gabriel pidió las seis medidas).** El plan pesaba 292 KB y la lista 38 KB, casi todo historia de tareas cerradas, y cada sesión los leía enteros.
- **El plan y la lista, solo con lo vigente:** lo cerrado pasó, sin cambiar una línea, a este historial; el plan quedó en unos 25 KB y la lista en unos 4. Las referencias del código y del formato a los diseños apuntan aquí.
- **`python -m nudos referencia` y `comparar`** (`nudos/referencia.py`) reemplazan los scripts que cada sesión escribía para construir, imprimir y comparar los nudos hechos. Imprimen fuera de `build/`, borran aunque Drive deje archivos de solo lectura, comparan `modelo.json` en bytes y no pickles, y corren con `python -m`, así que los procesos pueden volver a importar el programa. Los 32 nudos: construir, 83 s; imprimir con 8 navegadores, 188 s.
- **Edge se actualizó solo el 18 nov a las 15:30, a la 158.0.4370.33,** y desde entonces todas las imágenes salen con cientos de píxeles distintos, de 2 a 4 niveles, aunque el código no cambie: 3843a16 impreso hoy da lo mismo que `main`, y los dos difieren de `ref-3843a16`. Los 26 `modelo.json` siguen iguales byte a byte. Por eso `referencia` anota la versión del navegador y `comparar` avisa si no coinciden, y las dos carpetas se arman el mismo día.
- **Sesiones:** se archivaron las de T7, T8 (con ellas, en cascada, «Resto del plan» y la corrida dorada de T9) y las de la tanda 4 y la tanda 1 que ya estaban en `main`. Los cambios sin commit del worktree de T9 quedaron como parche en la carpeta de notas de la gestora (`t9-sin-commit.patch`). En `CLAUDE.md` quedaron el modelo y el esfuerzo por tipo de sesión y la regla de no encadenar sesiones para tareas cortas.

### Fase 5: render en Blender, motor de física y videos

#### La propuesta de la fase 5 (23 nov)

**De dónde sale.** Gabriel vio los reels de elasthic y su paquete *Studio in a Folder* (Patreon), y pidió evaluar si sirve para el libro: mejores imágenes, una cuerda menos tiesa (sobre todo al ahorcar los amarres) y un video de cómo atar cada nudo.

**Qué es el paquete** (según `00_Start_Here.pdf` y `10_Cheat_Sheet.pdf`, la muestra gratis, v1.1):
- Un método de dirección de arte y un estudio de código: un agente como Claude Code escribe Python para Blender, Blender renderiza cada cuadro con Cycles y un comando arma cada película con ffmpeg. Nada es video generado con IA.
- Trae 11 volúmenes (unas 800 páginas), 15 skills, 8 películas de productos y 24 estilos. Su método pasa por puertas: el brief, un cuadro final aprobado (*hero frame*), una prueba de 10 segundos en movimiento y el máster. Una de sus revisiones es mirar el cuadro en gris, como las fichas.
- Pide Blender 5.2, Python 3.11 y ffmpeg con libx264, y está probado en Windows 11 con una NVIDIA RTX. Esta computadora tiene los tres (Blender 5.2.0 LTS, ffmpeg 9.1 y la RTX 4070).
- **Licencia:** lo que se hace con él es de quien lo compra, también para trabajo pagado; el paquete es solo para esa persona. Así que su código y su texto no entran a este repositorio, que es público. Si se compra, vive en una carpeta fuera de git y se usa como referencia.
- **Lo que no hace:** no simula cuerdas ni nudos. Sus películas son de productos rígidos.

**Qué resuelve y qué no.**
- **La cuerda tiesa no es del render, es de la geometría.** Un nudo de plantilla no se aprieta nunca (`nudos/apretar.py`): la plantilla traza las vueltas y los ahorcados con su forma ideal, y en `modelo.json` del amarre cuadrado `apretado` es `None`. En Blender se vería mejor iluminado, pero igual de tieso. Eso es T15, el motor de física de la cuerda, y mejora a la vez el visor, las fichas y los videos.

**Lo que mostraron las pruebas de concepto (23 nov).** Están en dos ramas que no entran a `main`, cada una con su `LEEME.md`:
- **`poc/blender`:** las imágenes de la ficha en Blender tardan unos 3 s cada una a 300 ppp en la RTX 4070, y en gris se leen tan bien como las de hoy. Un video de 10 s del amarre, en 1280 × 720, tarda 19 minutos.
- **`poc/cuerda-ajustada`:** apretar con `apretar()` llega a un 7 % y después cambia un cruce o pasa el límite de curvatura, porque acerca cada punto al medio de sus vecinos en vez de tirar de los extremos. Cambiar las medidas de la plantilla da un amarre menos tieso, con las mismas secuencias, pero no arregla el lazo de delante ni le da cintura a los ahorcados. Gabriel lo vio y pidió un motor de física (23 nov), lo mejor posible.
- **Las imágenes de las fichas** sí pueden mejorar mucho con Cycles: luz suave, sombras de contacto reales y la trenza con relieve. Es T16.
- **Los videos son lo nuevo y lo más difícil.** Hoy cada paso es una pose fija. Animar es calcular cómo se mueve la cuerda entre un paso y el siguiente sin atravesarse, y eso es nuestro, no del paquete. Es T17, y el video armado es T18.
- **El visor sigue en three.js.** Blender no corre en el navegador. Lo que el visor gana es la geometría de T15 y, en T18, el video.

#### T14a: Prueba de concepto del motor de física (rama `poc/motor`)

**Descripción:** el motor de T15 en su versión mínima, para ver si da la forma que se busca antes de comprometer la implementación.
- **La espiga:** instalar y probar las bibliotecas candidatas (`ipctk`, `numba` y Warp) en esta computadora, con Python 3.14 en Windows. Se mide la velocidad, si repiten el resultado y si la cuerda se atraviesa alguna vez. Es lo que decide D11.
- **El mínimo que hace falta para asentar y apretar:** la varilla (estiramiento, flexión y peso; la torsión, si alcanza), el contacto con barrera y CCD y el roce.
- **Los nudos:** el amarre cuadrado terminado y el paso de los ahorcados, que es lo que Gabriel ve tieso, y el as de guía terminado, como nudo libre. Cada uno parte de la plantilla o del trazado de hoy y se asienta tirando de los extremos.
- **La página de prueba:** cada nudo como sale hoy, con la v2 de `poc/cuerda-ajustada` y con el motor, en color y en gris, dibujado con la escena de `poc/blender`. Dice también la secuencia de cada uno, si cumple los límites y cuánto tardó.

**Criterios de aceptación:**
- [x] El amarre y el as de guía asentados con el motor tienen la secuencia declarada y cumplen los límites.
- [x] Una cuerda lanzada contra otra y contra un palo no los atraviesa.
- [x] El `LEEME.md` de la rama dice qué biblioteca se propone para D11, cuánto tardó cada nudo y qué falta para la implementación.
- [x] **Punto de control D:** Gabriel ve la página de prueba y aprueba seguir.

**Dependencias:** ninguna. **Tamaño:** L. **Sesión:** modelo grande.

#### T14b: Prueba de concepto del render y del video, con el motor (rama `poc/render-motor`)

**Descripción:** lo de `poc/blender` (la escena de Blender, la página de prueba y el video), ahora con la cuerda que da el motor.
- **Las imágenes de la ficha** de los nudos de T14a en Blender, a su tamaño impreso, en color y en gris, junto a las de hoy. Con la torsión del motor girando la trenza, si T14a la tiene.
- **Un video** del amarre cuadrado y otro del as de guía, con el modo «atar» mínimo: una mano lleva el chicote por su camino y la cuerda se mueve con el motor. En horizontal para el visor y en vertical, con su propia cámara, para redes.
- **Los nombres** «Firme» y «Chicote» sobre las imágenes, como en las fichas de hoy, que faltaban en `poc/blender`.

**Criterios de aceptación:**
- [x] La página de prueba impresa y los dos videos, en la rama, con cuánto tardó cada cosa.
- [x] En el video ningún cuadro tiene la cuerda atravesada, y cada paso termina en la pose de su imagen.
- [x] **Punto de control E:** Gabriel imprime la página y ve los videos. Decide D10 (el render en Blender), D11 (la pila del motor) y si compra el paquete, y aprueba que empiece la implementación.

**Dependencias:** el punto de control D. **Tamaño:** L. **Sesión:** modelo grande.

**Las exploraciones de antes** (23 nov), en las ramas `poc/blender` y `poc/cuerda-ajustada`, son la base de estas dos pruebas: la escena de Blender y la página de prueba, el video del amarre y lo que se aprendió al apretar y al cambiar la plantilla.

**Cómo se hizo (23 y 24 de noviembre de 2026):**
- **T14a** (rama `poc/motor`, c4253ef y 4304fbc; ver su `LEEME.md`): las tres bibliotecas instalan con Python 3.14 en Windows, en un venv fuera de A:. El motor usa `ipctk`, `numpy` y `scipy`: la varilla sin torsión, la barrera de IPC con `dmin` 0,95, el roce de Coulomb retrasado y pasos cuasiestáticos con Newton y la CCD aditiva. El cabrestante y el nudo simple apretado pasan. El as de guía asienta desde el apretado de hoy en 1 s, tallado. El amarre queda ceñido con la **tensión de atado** (el largo de reposo de cada tramo acortado T/EA: 60 N en las vueltas, 150 N en los ahorcados), de 4 a 14 s por paso; las manos en medio de la cuerda la pandeaban. En el cierre aparece un cruce de más, sin revisar. No se midió si repite el resultado bit a bit. Gabriel aprobó el punto de control D el 24 nov.
- **T14b** (rama `poc/render-motor`, 9d1cbe1; ver `poc/video/LEEME.md`): el video del amarre se ata solo (la mano avanza por el camino y el motor asienta cada cuadro; 270 cuadros en 744 s con 8 procesos). El del as de guía muestra los pasos asentados con fundidos, porque llevar la cuerda al paso siguiente con resortes deja el cruce al revés: atar un nudo libre pide planear la mano (T17). Blender tarda unos 7 s por cuadro a 1280 × 720 con 64 muestras y de 8 a 12 s por imagen de ficha a 256. Los nombres se ponen con PIL sobre la imagen de Blender. Gabriel aprobó el punto de control E el 24 nov.

#### T15: Motor de física de la cuerda (propuesta del 23 nov; cerrada el 28 nov)

Se implementa después del punto de control E, desde lo aprendido en T14a. Lo que sigue es el diseño completo; la prueba de concepto hace solo su mínimo.

**Para qué.** Que cada paso y cada nudo terminado tengan la forma que toma una cuerda real al atarla: tensa donde se tira, floja donde no, apoyada en los palos, deslizándose o trabada por el roce, y sin atravesarse nunca. Hoy la forma sale de la plantilla o del trazado, y la relajación y el apretado solo la corrigen. Con el motor, la plantilla y el trazado dan solo el punto de partida, con la topología correcta, y la forma final la da la física.

**El criterio (Gabriel, 23 nov: «lo más complejo para el mejor resultado»).** El motor modela todo lo que cambia cómo se ve una cuerda en un nudo: que no se estira, que se dobla y se tuerce con su propia rigidez, que pesa, que roza y que nunca se atraviesa. Cada fenómeno entra con una prueba que lo mide contra la física conocida o contra cuerda real. Lo que no se nota en el papel ni en el video no entra, como en T7b: complejidad que no se ve es costo sin resultado.

**El modelo físico.**
- **La cuerda es una varilla elástica discreta** (*Discrete Elastic Rods*, Bergou y otros, 2008 y 2010): nodos en la línea central y, en cada tramo entre dos nodos, un marco material que dice cuánto está torcida la cuerda. Su energía tiene cuatro partes:
  - **Estiramiento:** casi no se estira; la rigidez a la tracción es muy alta.
  - **Flexión:** la rigidez de doblarse (EI), con la curvatura discreta en cada nodo. Opcional: una curvatura natural, para la «memoria» de una cuerda que estuvo enrollada.
  - **Torsión:** la rigidez de torcerse (GJ). Hace que una vuelta se acueste distinto, y en el render gira la trenza y el hilo trazador.
  - **Peso:** la gravedad, con la densidad de la cuerda.
- **El contacto nunca se atraviesa** (*Incremental Potential Contact*, IPC: Li y otros, 2020; la versión para varillas y telas delgadas, 2021). Entre dos tramos de cuerda hay una barrera que crece sin límite cuando su distancia se acerca a la suma de los radios. Cada paso del integrador se recorta con detección continua de colisiones (CCD), así que ningún tramo atraviesa a otro, ni siquiera entre dos iteraciones. Es lo que garantiza que la topología no cambia, y es lo más importante para el libro.
- **El roce es el de Coulomb, estático y dinámico,** con el método suavizado de IPC: la cuerda se traba hasta que la fuerza supera el roce y después desliza. Hay un coeficiente para cada par: cuerda con cuerda, cuerda con madera y cuerda con metal (el destorcedor y la cornamusa).
- **Los anfitriones son cuerpos rígidos** descritos por su distancia con signo: los cilindros de los palos, el poste y el tubo, la mesa y las mallas del barril, la cornamusa y el destorcedor, con la misma barrera y el mismo roce.
- **Las manos son condiciones de borde:** puntos fijos (el firme que se sostiene), fuerzas (tirar del chicote con una tensión dada) y trayectorias (llevar el chicote por un camino, para animar).

**El integrador.** Newton implícito con búsqueda en línea filtrada por la CCD. En modo cuasiestático, para los pasos y el terminado, minimiza la energía total mientras la tensión de las manos sube de a poco. En modo dinámico, para los videos, usa Euler implícito con un paso de tiempo por cuadro y subpasos. El Hessiano es disperso (la varilla es una banda, más los pares en contacto), se proyecta a semidefinido positivo y se resuelve con Cholesky disperso. Todo en `float64`, en CPU y con un orden fijo, para que construir dos veces dé lo mismo byte a byte, como hoy.

**Lo que tiene que dar en cada modo.**
1. **Asentar un paso (reemplaza a `relajar()`).** Parte del trazado o de la plantilla, como hoy. El firme queda sostenido, el chicote con la tensión que diga el paso (por omisión, «ajustado»: lo que deja una mano al acomodar el nudo) y todo lo demás cae, se apoya y roza. Después se comprueba como hoy: la secuencia de cruces, la separación, la curvatura y la consistencia entre pasos.
2. **Apretar el terminado (reemplaza a `apretar()`).** El mismo paso, con los extremos tirados fuerte, hasta que la cuerda deja de moverse. Así se aprietan también los nudos de plantilla: los ahorcados tiran de las vueltas porque la tensión recorre la cuerda, y no porque se acorte un tramo.
3. **Atar (T17).** El chicote va por un camino hacia la pose del paso siguiente, el resto se mueve con la dinámica y cada cuadro se guarda para Blender. Al final de cada paso, la pose se asienta y tiene que ser la misma que la de la ficha.

**La secuencia declarada sigue mandando.** La IPC garantiza que la cuerda no se atraviesa, pero la secuencia es una vista desde arriba (o desde el palo), y un tramo puede correrse por encima de otro sin atravesarlo. Si al asentar cambia la secuencia, el paso falla como hoy, y se corrige con menos tensión, con otra mano que sostenga o con otro punto de partida. Nunca se cambia la secuencia para que coincida.

**Cómo se arma.**
- Un paquete nuevo, `nudos/fisica/`: `varilla.py` (energías, gradientes y Hessianos de la varilla), `contacto.py` (barrera, CCD y roce con la cuerda y los anfitriones), `integrador.py` (Newton y búsqueda en línea), `manos.py` (condiciones de borde), `asentar.py` y `atar.py` (los modos) y `materiales.py` (los parámetros de cada cuerda).
- **Las bibliotecas se eligen en T14a** con una prueba de velocidad. Las candidatas son `ipctk` (IPC Toolkit, en C++ con enlace a Python; barreras, CCD y roce para tramos y triángulos), `numba` (las energías de la varilla en CPU) y `warp-lang` (NVIDIA Warp, en la GPU). La preferida es `ipctk` con `numba`, porque garantiza el no atravesarse y repite el resultado. Warp sirve si la CPU es demasiado lenta para los videos.
- **Los parámetros de la cuerda** van en `config/cuerdas.yaml`, uno por tipo de cuerda (la de 8 mm de los nudos libres, el cordino del prusik, el cordón de la cabeza de turco), calibrados en T15f. Una especificación puede pedir la tensión de cada paso (`tension: suelta | ajustada | apretada`), con «ajustada» por omisión: es la v1.14 del formato.
- **`modelo.json` no cambia de forma:** sigue con los puntos de cada paso, y gana, opcional, la torsión de cada tramo y la presión de contacto en cada punto, para el render (T16). El visor los ignora.

**Lo que cuesta (medido en T14a y T14b).** Asentar un paso del amarre cuadrado (unos 2300 nodos) con la tensión de atado tarda de 4 a 14 s, y el as de guía, 1 s. Un video del amarre son 270 asentamientos cortos: 744 s con 8 procesos. El costo grande es el render (T16 y T18), no el motor.

**Las subtareas, en orden.** Cada una termina con sus pruebas pasando. Se prueban con los nudos piloto; todos los nudos se calculan juntos en T19.

- **T15a, la pila (S):** `ipctk` (D11) pasa a `pyproject.toml` y su instalación a `CLAUDE.md`, y lo que T14a aprendió de la biblioteca (la tabla de `poc/motor/LEEME.md`: el orden de `Hyperplane`, los filtros nativos, la CCD aditiva, la rigidez baja de la barrera) queda en `nudos/fisica/` con una prueba cada uno. Se decide si `ipctk` va en el venv de A: o en uno fuera de Drive, como en T14a.
- **T15b, la varilla (M):** estiramiento, flexión, torsión y peso, con gradientes y Hessianos comprobados contra diferencias finitas. Pruebas: la catenaria (una cuerda colgada entre dos puntos toma la forma del coseno hiperbólico) y la elástica (un voladizo cae lo que dice la fórmula).
- **T15c, el contacto y el roce (L):** la barrera y la CCD entre tramos y con los anfitriones, y el roce. Pruebas:
  - Dos cuerdas lanzadas una contra otra nunca se atraviesan.
  - La ecuación del cabrestante (Euler-Eytelwein): una cuerda sobre un palo sostiene un peso con una tensión del otro lado que crece como e^(μθ) con el ángulo abrazado θ.
  - Un bloque sobre una tabla inclinada desliza recién pasado el ángulo del roce.
- **T15d, asentar y apretar (L):** los modos 1 y 2 dentro de `construir`, detrás de una opción, primero con los pilotos de la fase 2: el as de guía, el ballestrinque, la vuelta de escota y el amarre cuadrado. Una página de prueba pone cada uno como está hoy y con el motor, en color y en gris, y Gabriel la aprueba en papel. El nudo simple apretado se compara con el largo de cuerda publicado para los nudos ideales apretados (Pieranski y otros).
- **T15e, calibrar con cuerda real (S, con Gabriel):** con la cuerda de los filtros, se mide el diámetro, el peso por metro, la flexión (cuánto cae un voladizo de 20 cm), el roce con madera (en una tabla inclinada) y, con un peso colgado de un palo, el roce en vuelta. Gabriel saca fotos de cuatro nudos apretados desde vistas marcadas, y el motor los asienta con esos parámetros para compararlos.
- **T15f, listo para todos los nudos (M):** `construir` usa el motor en cualquier nudo, libre o de plantilla, sobre cualquier anfitrión, y `referencia` y `comparar` sirven con él. Se comprueba con los pilotos; los demás nudos se calculan en T19.
- **T15g, lo que el motor le da al render (M, va con T16):** la presión de contacto aplana la sección de la cuerda donde aprieta, como una cuerda real, y la torsión gira la trenza y el hilo trazador. Entra solo lo que se note en la página de prueba impresa.

**Cómo se hizo T15a (24 de noviembre de 2026):**
- `ipctk==1.6.1` va en `pyproject.toml` y en el venv de A: (pesa 4,4 MB; `scipy` ya estaba). La versión queda fija porque lo aprendido depende de ella.
- `nudos/fisica/contacto.py` es la capa sobre `ipctk`: `MallaContacto` (la cuerda, los palos como cilindros de 64 lados y la mesa), con el filtro nativo de los vecinos, la distancia mínima sin el cuadrado y el paso sin atravesarse (CCD aditiva con LBVH). `tests/test_fisica_contacto.py` comprueba cada lección de T14a en menos de 1 s, y que calcular dos veces da lo mismo.
- **Lo nuevo: la mesa de T14a no hacía fuerza.** Un `Hyperplane` de `ipctk` solo ve los nodos a menos de (dmin + dhat)/2 = 0,525, y la cuerda apoyada quedaba a 1,0: sin contacto, la sostenía solo la CCD, que recorta el paso sin empujar (por eso Newton avanzaba con pasos cortos sobre la mesa). Ahora la mesa es una malla de dos triángulos, que sí ve hasta dmin + dhat. Una prueba fija el comportamiento del plano, por si cambia con otra versión.

**Cómo se hizo T15b (24 de noviembre de 2026):**
- `nudos/fisica/varilla.py` tiene la varilla: estiramiento (EA/2l · (|e| − l)²), flexión con la curvatura discreta de Bergou (EI·|κb|²/(l₀ + l₁), que es 4·tan²(φ/2) y crece sin límite si la cuerda se dobla sobre sí misma) y peso. Gradiente y Hessiano analíticos, comprobados contra diferencias finitas (1e-10). El Hessiano es un CSR de patrón fijo, armado con `np.add.at` en el orden de los bloques, así que sale simétrico y repetible bit a bit (el ordenamiento de scipy sumaba en otro orden). `proyectar=True` lo deja semidefinido bloque por bloque. Un Hessiano del amarre cuadrado terminado (2335 nodos) tarda 14 ms; proyectado, 24 ms.
- `nudos/fisica/materiales.py` tiene `CUERDA_8MM` con los valores de T14a, en SI y pasados a diámetros: EA = 20 000 N, EI = 31,25 N·d², 45 g/m (0,00353 N/d), roce 0,35 y 0,45. GJ queda como cota alta (EI/1,5) solo para medir. `config/cuerdas.yaml` llega en T15e.
- `nudos/fisica/integrador.py` tiene el Newton mínimo (nodos fijos, búsqueda en línea, el gancho `paso_maximo` para la CCD de T15d). **Lo aprendido:** proyectar siempre la flexión deja a Newton casi lineal (el voladizo de 25 d no llegaba en 300 iteraciones); con el Hessiano exacto primero y el proyectado solo si el exacto no baja, llega en 35. Y la energía de flexión con 1 − cos φ perdía casi todas sus cifras con la cuerda casi derecha (Newton se estancaba en 4·10⁻⁸ N): va con el producto cruz.
- **La tensión de atado de T14a tiraba de más:** acortar l·(1 − T/EA) da T/(1 − T/EA). Ahora es l/(1 + T/EA), y una prueba comprueba los 60 N justos.
- `tests/test_fisica_varilla.py` (1 s): diferencias finitas, la viga en un arco, el Hessiano proyectado semidefinido, la catenaria (4,8 m colgados a 3,2 m: la forma se aparta del coseno hiperbólico menos de 0,1 % de la flecha, con la rigidez real) y la elástica: 8 cm de voladizo caen lo que dice w L⁴/8EI y 20 cm (la medida de T15e, cae más del 20 % del largo) lo que dice la elástica sin linealizar, a 0,5 %. Los nodos 0 y 1 fijos empotran la cuerda medio tramo antes del nodo 1.
- **La torsión no entra en la energía, por las condiciones de borde y no por chica.** En una cuerda redonda sin curvatura natural, la torsión solo cambia la forma si las dos puntas se sostienen sin dejarlas girar: con una suelta, el marco material se acomoda hasta torsión cero y no hace fuerza. En asentar y apretar (T15d) el chicote va suelto o tirado con una fuerza, y la barrera de IPC no hace momento sobre el eje de la cuerda. El marco de equilibrio es entonces el marco paralelo, `marco_paralelo` (probado en un plano y en una hélice), que es lo que T15g usa para girar la trenza. **Medido:** si las dos puntas se sostuvieran sin girar desde la cuerda recta hasta el nudo terminado, la torsión guardada sería la escritura (*writhe*) del nudo, y su momento, GJ·2π·Wr/L, comparado con el de flexión típico del nudo, sería: simple 0,46 (Wr −3,4 en 39 d), ballestrinque 0,28, vuelta de escota 0,19, as de guía 0,16, mariposa 0,14, cabeza de turco 0,12, amarre cuadrado 0,09 y ocho 0 (es aquiral). No es despreciable: si T17 hace que una mano sostenga el chicote sin dejarlo girar, la torsión entra ahí, con GJ medido.
- **Fuera:** la curvatura natural (la «memoria» de la cuerda enrollada) y la flexión anisótropa, que piden el marco material en la energía.

**Cómo se hizo T15c (24 de noviembre de 2026):**
- `contacto.py` gana varias cuerdas en una malla (`nodos_por_cuerda`), la barrera (`barrera`), el roce retrasado (`roce_retrasado`, la fuerza normal y el plano tangente del comienzo del paso) y el roce de cada anfitrión (`Solido.mu`; ipctk promedia el de los dos vértices, así que un anfitrión lleva 2μ − μ_cuerda). `rigidez_barrera` da la rigidez para que un nodo que se apoya con una fuerza dada quede a media franja: la barrera de rigidez 1 empuja 0,51 N por nodo, con cualquier largo de tramo.
- `integrador.py` gana `Sistema.paso`: Euler implícito en la forma de potencial incremental de IPC (la masa de cada nodo sale de su peso), o cuasiestático sin `dt`, con la amortiguación de T14a. Cada iteración de Newton se recorta con la CCD.
- **ipctk corre en un solo hilo.** Con varios, las fuerzas de la barrera se suman en otro orden en cada corrida, y dos choques iguales daban resultados distintos. `construir` ya reparte los pasos en procesos.
- **Un palo lleva un anillo en cada punta, no 24:** un prisma es exacto a lo largo, y armar los contactos pasa de 20 a 0,8 ms. Con eso, el cabrestante bajó de 15 a 1,4 s.
- **Los contactos siguen siendo los de IPC, no los de OGC.** Un nodo sobre una arista de la malla empuja hasta 4 veces más (suma las dos caras, la arista y los vértices), pero eso solo reparte el apoyo: el nodo queda unos 0,03 d más alto y la fuerza total y el roce total son los de la física. OGC empuja parejo, pero su energía salta cuando dos cuerdas se cruzan justo en un nodo de cada una, y Newton se traba ahí.
- **Un solo μ, el estático.** En ipctk 1.6.1, con μ_s > μ_k la fuerza del roce crece con el corrimiento hasta μ_k y nunca llega a μ_s: a 22°, con 0,45 y 0,35, la cuerda desliza por la tabla. Un μ_k aparte solo debilitaría lo que sostiene un nudo; T15e mide el estático. Si los videos (T17) piden el dinámico, va con un roce propio.
- **Los pasos largos pueden llevar la cuerda por el costado de un obstáculo.** Con 1/60 s y una cuerda corta (8 d) que cae a 5 m/s sobre un palo, Newton la lleva por el costado, sin atravesarlo, hasta su meta inercial, 10 d más abajo, en un solo paso. Nada se atraviesa, pero el camino no es físico: T17 anima con subpasos.
- `tests/test_fisica_roce.py` (7 s):
  - La barrera y el roce contra diferencias finitas.
  - Dos cuerdas de 30 d lanzadas una contra otra a 0,5 y a 5 m/s (10 d por paso) no se atraviesan, y una que cae sobre un palo queda arriba.
  - El cabrestante, con 100 N, aguanta al 95 % de e^(μπ) y desliza al 105 %. Medido: aguanta al 97 % y desliza al 103 %.
  - La tabla inclinada sostiene a 20° y a 23° (el ángulo del roce es 24,2°) y deja deslizar a 28° y a 35° con la aceleración g (sen α − μ cos α), a menos de 3 % (medido, 1 %).
  - Dar pasos dos veces da lo mismo bit a bit.
- **Para T15e:** con 10 N, la cuerda de 8 mm desliza por el palo de 4 cm ya al 97 % de e^(μπ), porque con su rigidez no lo abraza del todo (su largo de flexión, √(EI/T) = 1,8 d, se acerca al radio). Con 100 N, o con una cuerda flexible, se cumple la fórmula. Al medir el roce en vuelta, conviene un peso de varios kilos.

**Cómo se hizo T15d (24 de noviembre de 2026):**
- **La opción:** `python -m nudos --motor <orden>` pone `NUDOS_MOTOR=1`, y `construir` asienta los pasos (`libre.asentar_o_relajar` en vez de `relajar()`, también el error común y el reverso) y aprieta el terminado con `nudos/fisica/asentar.py`. Sirve con la mesa, el poste y la cruz de los amarres; con otro anfitrión o plantilla (`SinMotor`), ese nudo sale como siempre (T15f). `nudos/procesos.py` abre un grupo de procesos por cada valor de la opción, porque la heredan al arrancar. **Sin la opción no cambia nada:** `referencia` y `comparar` dan los 36 nudos iguales byte a byte.
- **Los módulos:** `nudos/fisica/manos.py` (`sostener` y `para_apretar`), `nudos/fisica/asentar.py` (`separar`, `asentar`, `asentar_paso`, el modo 1, y `apretar`, el modo 2) y `nudos/prueba_motor.py`, la página (`python -m nudos prueba-motor`, `build/motor/prueba.pdf`).
- **Asentar un paso (modo 1):** el trazado elevado (o la curva del poste o de la plantilla) pasa por `separar`, y el motor lo asienta con el firme sostenido, la tensión de atado del paso, peso, mesa, anfitrión y roce, hasta que ningún nodo se mueve más de 0,001 d en un paso. **Lo nuevo: la cuerda tiene memoria** (`Varilla(curvatura=…)`: la curvatura de reposo es la de la forma de partida, en el marco del mundo; probada contra diferencias finitas). Sin memoria, una cuerda elástica de 8 mm abre cada lazo suelto: su rigidez empuja con newtons y su peso, con el roce, sostiene milésimas. Una cuerda trenzada conserva el lazo porque sus fibras rozan al doblarse. Así que la cuerda queda donde la dejó la mano y el motor solo la asienta: **los pasos con el motor se ven casi iguales a los de hoy** (de 0,05 a 0,15 d en promedio en el as de guía), sin ningún par a menos de dmin, en 1 a 4 s cada uno.
- **`separar`** deja la cuerda de partida sin pares a menos de 0,98 sumas de radios (la IPC necesita partir de más de dmin, 0,95), sin dobleces de radio menor que 1,1, con cada tramo de largo h y fuera del anfitrión, corrigiendo la curva en la misma vuelta que los choques: los choques doblaban el comienzo del amarre (entre la mesa y el palo de abajo, donde la cuerda cabe justo) con radio 0,21, y separando a 1,03 no cabía. Si no lo logra, el paso falla (`TrazadoError`).
- **Las manos al asentar:** el firme sostenido en sus tres primeros nodos y el chicote suelto: en un nudo libre la tensión «ajustada» no cambia un lazo suelto, y sostener el chicote dejaba tramos estirados. En un amarre las dos puntas se sostienen de un nodo (así la tensión de atado dura, y la punta puede girar: con tres nodos, la tensión doblaba la cuerda ahí con radio 0,29), y no hay mano en el hito: sostener la cuerda donde la deja la plantilla comprimía un tramo un 4 %.
- **El reverso con el motor** se arma como un trazado: el último paso volteado, remuestreado cada h sobre la mesa y con cada cruce elevado al revés. Volteado tal cual, lo que estaba en la mesa queda en el aire y la memoria lo dejaría ahí.
- **Apretar el terminado (modo 2):** el último paso asentado, sin roce y sin memoria, con manos que tiran con 60 N, hasta que deja de moverse. Sin roce, porque apretar un nudo es acomodarlo parte por parte, y las manos vencen el roce de cada una; lo que queda es el nudo tallado. **Las manos, medidas con los pilotos:** si la cuerda tiene una gaza, se sostiene la gaza y se tira del firme (60 N) y del chicote (20 N), como se asienta un as de guía; si no, se sostiene el firme en su punta y donde entra al nudo y se tira del chicote. Tirar de la gaza desde un punto la estiraba en una V; tirar solo del chicote del as de guía lo alargaba hasta cruzar la gaza; con el firme sostenido solo en su punta, el nudo viajaba fuera del encuadre; tirar del firme del ballestrinque hacía girar sus vueltas sobre el poste.
- **Apretado del todo, un nudo se para sobre la mesa y desde arriba muestra otro diagrama** (el simple pasa a 4 cruces: la IPC no deja que cambie la topología, pero la vista sí). Como `apretar()`, el terminado es lo más apretado que todavía cumple la secuencia declarada y los límites (`aceptar`, con 15 pasos de paciencia); a diferencia de `apretar()`, sus fallas sí cuentan.
- **En un amarre, el terminado apretado es el último paso asentado con la tensión «apretada»** (60 N en las vueltas, 150 en los ahorcados), con memoria. Sin memoria, como en la prueba de concepto, los ahorcados se corrían sobre las vueltas y el cierre cambiaba la secuencia en los mapas de los palos (42 cruces en vez de 40). **Con memoria, el amarre casi no cambia** (los nodos se mueven 0,1 d en promedio y 0,6 como mucho respecto de hoy; el terminado gasta 466,5 → 464,6 d de cuerda): la memoria guarda la forma de la plantilla, y la tensión de atado solo la asienta. Que se vea más apretado pide atarlo de verdad (T17), no asentarlo.
- **El nudo simple contra Pieranski:** el largo que gasta el nudo, Λ = (L − L′)/D con L′ la distancia entre las puntas tiradas hacia afuera, es 10,1 en el simple ideal (Pieranski, Przybyl y Stasiak, «Tight open knots», Eur. Phys. J. E 6, 2001) y 10,35 medido con cuerda real (Diao y otros). Con el motor, tirado con 60 N y sin roce: **10,68**. Una cuerda con rigidez no llega al ideal; la prueba pide de 0,95 a 1,1 veces el ideal.
- **Lo que T14a dejó abierto, decidido:**
  - **dmin 0,95 contra la separación de 0,97:** dmin se queda en 0,95 (una cuerda tirada sí se aplasta contra otra, y T15g dibuja la sección aplastada), y con el motor la comprobación pide 0,95 (`LIMITES_MOTOR`), que es lo que la IPC garantiza. El 0,97 sigue para la relajación, que no garantiza nada.
  - **Las zonas de las plantillas:** se quedan por nodo. El motor no vuelve a muestrear la cuerda, así que cada nodo conserva la zona donde lo puso la plantilla, y la cuerda del amarre se mueve a lo más 0,6 d. Las zonas geométricas entran cuando un nudo se mueva más (T17, al atar).
  - **La tensión por tramo:** sí, en los amarres, por los nombres de sus hitos (`tensiones_de_amarre`): la del paso en lo ya atado, 2,5 veces más en los ahorcados y nada en lo que sigue suelto sobre la mesa.
  - **La v1.14 (`tension:` por paso):** no entra todavía. A los pilotos les basta la tensión de cada modo; entra cuando un nudo la pida (T15f).
- **Varios grosores:** ipctk tiene una sola distancia mínima por malla, así que la vuelta de escota va con `ContactoCompuesto` (en `contacto.py`): una malla por grosor (con la mesa y el anfitrión a su escala) y una por cada par, solo entre nodos de grosores distintos (`make_vertex_patches_filter`). Una cuerda de grosor g tiene EA·g², EI·g⁴ y peso·g². La malla de un anfitrión va 0,06 d más adentro que la madera, como en T14a.
- **Lo que queda: la vuelta de escota con el motor tiene fallas de curvatura** en el último paso (radio 0,87, contra 0,9), en su error (0,85) y en el reverso (0,77), donde la delgada se apoya sobre la gruesa. Ninguna de las variantes de las manos y de `separar` que probé la sacó del límite. Va en T15f, con el cruce en diagonal de su especificación a la vista.
- **Tiempos (construir con todos los núcleos):** de 1 a 3 minutos cada piloto; la página de prueba, con los ocho modelos y sus imágenes, unos 6. Lo que más cuesta es apretar, que comprueba la secuencia en cada paso.
- **Pruebas:** `tests/test_fisica_asentar.py` (unos 20 s): el material por grosor, el contacto compuesto (a la suma de los radios, y su gradiente), las manos, la tensión del amarre, `separar`, un tramo que baja hasta apoyarse, apretar dos veces da lo mismo y el simple contra Pieranski. `test_fisica_varilla.py` gana la memoria contra diferencias finitas y una curva en S que solo con memoria se queda como estaba.

**Cómo se hicieron los ahorcados apilados del amarre cuadrado (24 de noviembre de 2026):** Gabriel pidió el amarre más apretado al revisar la página del motor. Como el motor conserva la forma de la plantilla, el cambio va en la plantilla. Gabriel aprobó la página de prueba (`build/ahorcados/prueba.pdf`: hoy, apilados y apilados con el motor, en color y en gris) el mismo día.
- **Detrás de una opción:** `alturas_de_ahorcados(..., apilados=True)` solo lo pide `cuerda()` del cuadrado bien hecho. El error (`ahorcados-por-fuera`) y el amarre diagonal, que usa las mismas funciones, salen iguales byte a byte; el diagonal podría apilarse después. Las plantillas de palos paralelos no usan este trazado.
- **La banda:** sobre el palo de abajo, el primero va pegado al palo y cada uno 1,1 más arriba (`APILA`), sobre el arco del anterior. Bajo el palo de arriba, el último pasa a 0,05 del palo y los anteriores escalonados, 0,7 más abajo (`APILA_ARRIBA`) y 0,9 más afuera (`CORRE`) cada uno. Entre los palos, cada uno va pegado a las esquinas a su altura, montado sobre el anterior. Cada ahorcado es más alto que el anterior en todos los ángulos, así que **la secuencia de cruces no cambia** (40 con 3 y 3).
- **El último cuadrante:** cada ahorcado sube suave a la altura del siguiente entre −75° y −20° (`alto` acepta j con decimales), y el último sube igual hacia el cierre: si se quedara a su altura, cruzaría al penúltimo, que ya subió a ella.
- **Por qué escalonados bajo el palo de arriba:** uno debajo de otro, el primero empezaba por debajo de donde termina la última vuelta, y la cuerda tensa se arrugaba en ese hito (radio 0,1 a 0,4, estiramiento 2,2 %). Cinco formas de la salida no lo arreglaron de manera estable. Escalonados, el primero empieza a 4,05 sobre la mesa y la salida de antes sirve sin cambios.
- **El firme en la cintura:** apilados, el primer ahorcado cruza el firme del ballestrinque de inicio más abajo, así que el firme va en la zona de la cintura desde zb + 0,5. Solo cambia la zona: los puntos y el hito `inicio` no, y los pasos 1 a 3 salen iguales byte a byte.
- **Si no caben, van como antes:** si el primero tocaría la mesa bajo el palo de arriba (8 ahorcados o más) o si la banda no cabe junto al firme (con 3 vueltas, de 4 ahorcados en adelante). Apilados sin fallas: 2 y 2, 3 y 3, 4 y 3. Con `CORRE` 0,3, los ahorcados casi coincidían en el mapa del palo y salían cruces de más; con 0,5, el motor doblaba a 0,86.
- **Resultado (3 y 3):** sin el motor, separación 0,99, curvatura de al menos 1,02 y estiramiento 1,1 %; con el motor, 1,04, 0,97 y 0,3 %. La ficha cabe. `comparar` contra 15a2b7d: solo cambian los pasos 4 a 7 del amarre cuadrado. Sus imágenes de los pasos 1 a 3 se ven un poco corridas porque la cámara encuadra la cuerda de todos los pasos juntos. La huella del amarre en `tests/test_apretar.py` es la nueva.
- **Filtro 1 (24 de noviembre):** Gabriel ató otra vez los pasos 4 a 7 y el terminado con la ficha de dd48d6e: aprobado, y el sitio se publicó con el amarre nuevo. El texto del paso 5 dice «cada uno por fuera del anterior», que se cumple sobre el palo de abajo y entre los palos; bajo el palo de arriba, cada uno nuevo va escalonado un poco más cerca del palo.

**Cómo se hizo T15e (25 de noviembre de 2026):** Gabriel midió la cuerda de los filtros y fotografió tres nudos apretados, desde arriba y con cinta métrica (`entradas/t15e/`, fuera de git: `medidas.txt` y dos fotos de cada uno). Falta la foto del amarre cuadrado.
- **`config/cuerdas.yaml`** tiene la cuerda de 8 mm medida, en unidades de catálogo y con de dónde sale cada número. `nudos/fisica/materiales.py` la lee (`cuerda("cuerda-8mm")`) y `CUERDA_8MM` ya es la medida. La de T14a queda como `CUERDA_T14A`, para comparar.
- **Lo medido, contra lo que suponía T14a:**
  - **El peso:** 20,4 g/m, del paquete (612,35 g los 30 m), contra 45.
  - **La flexión:** EI = 5,0·10⁻⁴ N·m² (7,8 N·d²), cuatro veces menos que los 2·10⁻³ de T14a. Sale de voladizos de 10, 15, 20, 30 y 40 cm, que caen 3,4, 8,2, 10,5, 27 y 37 cm. Con la elástica sin linealizar (la rehice con una varilla discreta, minimizando su energía), cada voladizo solo da una EI distinta: de 0,7 a 3,0·10⁻⁴. Una sola EI para los cinco falla hasta un 52 %. Con EI y un ángulo de caída de 18° en el borde donde se sujeta (la cuerda dobla ahí o trae curva del carrete), los errores quedan de −17 % a +13 %. El ángulo no entra al motor; la EI es incierta en un factor de 2 más o menos.
  - **El roce con la madera:** 0,27, de media vuelta sobre un palo: 1,8 kg se sostienen con 0,78 kg, tres veces igual (Euler-Eytelwein: ln(1,8/0,78)/π). Con vuelta y media, P baja solo al quitarle todo el peso a p; la fórmula pide apenas 0,14 kg, así que cuadra. La tabla inclinada fue sobre cartón y no madera (15° a 18°, μ ≈ 0,31), así que no entra. T14a suponía 0,45.
  - **Sin medir:** la tracción (EA), el roce de cuerda con cuerda (0,35) y el de metal (0,3), que se quedan como estaban.
- **Los pilotos con la cuerda medida, sin fallas** (`--motor referencia`), y casi iguales a los de la cuerda de T14a. Asentar un paso no cambia casi nada, porque la memoria guarda la forma de partida. Apretados, cambian un poco:
  - El as de guía queda algo más compacto: 8,1 d de largo en vez de 8,9, con el cuello más pegado al firme, como en las fotos. La curvatura baja de 1,08 a 0,94.
  - La vuelta de escota queda algo más ancha: 9,0 d en vez de 7,3.
  - El ballestrinque y el amarre casi no cambian. La curvatura del ballestrinque baja de 1,51 a 1,02.

  Una cuerda más blanda se dobla más donde se tira, así que las curvaturas bajan, pero ninguna sale del límite.
- **La página de comparación** está en `revision/t15e/` (fuera de git, porque lleva las fotos), en color y en gris: cada foto junto al nudo apretado con la cuerda de T14a y con la medida. En las fotos los nudos se ven más apretados que en el motor, sobre todo la vuelta de escota. Ahí la delgada es paracord de 4 mm, la mitad de la gruesa, y la especificación usa 1,5 a 1. Que el motor apriete más es T17 (atar de verdad), no la cuerda.
- **Pruebas:** las de la física leen el material, así que comprueban la cuerda medida (la catenaria, la elástica y el cabrestante). `test_el_peso_es_el_de_la_cuerda` pasa a 20,4 g/m. Sin la opción `--motor`, nada cambia: el material solo lo usa el motor.

**Cómo se hicieron los amarres tallados (28 de noviembre de 2026, en T15e):** Gabriel ató un amarre cuadrado con paracord y mandó cuatro fotos (`entradas/t15e/amarre-cuadrado-1.jpg` a `-4.jpg`). Pidió los amarres «así de tallados»: las vueltas en bandas pegadas a los palos, los ahorcados apretándolas contra el cruce y nada como lazo suelto. Lo pidió con subagentes en paralelo, cada uno en su worktree; todo junto está en la rama `claude/amarre-tallado`.
- **La página de prueba** (`python -m nudos prueba-tallado`, `nudos/prueba_tallado.py`) tiene una hoja por amarre con el de hoy y el tallado (los dos terminados y los pasos de las vueltas y de los ahorcados), y en la del cuadrado, las fotos. Va en `revision/tallado/`, fuera de git. Gabriel aprobó la del cuadrado el 28 nov («Así está bien, sigue»).
- **El trazado del cuadrado** (`nudos/plantillas/amarre.py`):
  - El ballestrinque de inicio queda a 6,9 d (5,5 cm) de la cara del palo de arriba (SEPARA_INICIO, o más si los ahorcados no caben). Las vueltas pasan entre él y el cruce, tan pegadas delante como detrás (3 a 5,25 d del eje; antes, 6,6 a 8,8 delante).
  - Las esquinas van tensas de un palo al otro (`_Palos.tensa`, sin ESCALON) y se apartan 1,4 a 1,6 d de los palos, como en la foto.
  - Los ahorcados van en una banda plana pegada a las esquinas (`alturas_de_ahorcados(banda=True)`, DZ_BANDA), sin CORRE.
  - El firme, del ballestrinque a la primera vuelta, va sobre el palo de abajo a SOBRE_FIRME y los ahorcados pasan por debajo de él. `_secuencias` lo sabe: siguen siendo 40 cruces.
  - El texto de la ficha cambió en los pasos 1 («a unos cinco centímetros del de arriba») y 2 («entre el ballestrinque y el palo de arriba»), y en la voz del paso 2.
- **El diagonal** (`nudos/plantillas/amarre_diagonal.py`): los ahorcados van junto a las esquinas (`junto=True`), uno a un diámetro del anterior. La vuelta de braza va apretada: el chicote rodea su tramo a 1,05 y da la media vuelta al firme en 14° (antes 22°), y el tramo baja tenso desde el palo. Ya no forma el lazo en corazón, aunque queda un ojo chico: quitarlo pediría rodear el firme en el otro sentido, y eso cambia la mano del nudo que Gabriel ató en el filtro 1. En el terminado con el motor, la cuerda suelta (a más de 0,3 d de un palo o de otra cuerda) baja de 40,2 a 19,6 d. `test_el_amarre_va_tallado` lo comprueba.
- **El redondo y el trípode** (`nudos/plantillas/paralelos.py`):
  - El primer ahorcado baja por el hueco a 1,3 de la vuelta de la punta (antes 1,6, entre ejes), con esquinas de radio 1,5 y el centro hacia dentro: pasan a 1,05 del puente.
  - Se corren a su lugar desde más abajo (`SIN_VUELTA` de 0,3 a 1,3): antes, con tres por hueco, doblaban con radio 0,85.
  - Los ballestrinques van cerrados (`_ballestrinque_cerrado`): sus dos vueltas, juntas por delante y por debajo del palo, y separadas solo bajo la diagonal. Por debajo del palo pasan de estar a 3,3 a estar a 1,1.
  - La cuerda llega al cierre bajando en curva hasta la altura de las vueltas.
  - En el trípode, pasa al hueco de delante cruzando en diagonal sobre el palo del medio, junto a las vueltas. Antes pasaba a 0,17 del segundo ahorcado de delante.
  - Con el motor, `tallar` saca 1,4 d en el redondo (antes 8,8), porque la traza ya no deja holgura, y 11 d en el trípode (antes 2,2).
  - **Lo que falta:** los ahorcados se ven como grapas sobre una banda plana, porque los puentes de las vueltas son rectos. Para que aprieten la banda entre los palos, los puentes tendrían que hundirse bajo ellos (caben unos 0,6 d). Se haría en la traza, y se vería también en los pasos 2 y 3 y en el error.
  - Tres pruebas nuevas en `tests/test_amarres_paralelos.py`: los ahorcados abrazan la banda, los ballestrinques van cerrados y el trípode pasa al hueco de delante a más de un diámetro de sus ahorcados.
- **El apretado con el motor** (`nudos/fisica/asentar.py: tallar`, `nudos/plantillas/pasos.py: apretado_con_motor`), solo en los amarres y solo con `--motor` (`NUDOS_TALLAR=0` lo apaga):
  - Saca la holgura por rondas: cada parte que no llega a su tensión acorta su largo de reposo, y se queda con la ronda más apretada que cumple (separación, curvatura, secuencia y madera).
  - No pierde cuerda: cada ronda se vuelve a muestrear con los N nodos del último paso, y lo que sobra sale por el chicote (`alargar_chicote`), derecho o acostado en la mesa, como al apretar un amarre real. En el cuadrado, el chicote se alarga 13,7 d; en el diagonal, 18,2; en el redondo, 8,6, y en el trípode, 2,2.
  - **Las fichas del sitio se arman sin el motor:** sin `--motor` sale el trazado nuevo, pero no el apretado tallado, que llega con T19. Las fichas del filtro 1 de los amarres se imprimen con `--motor` y Blender.
- **El apretado del video** (`animar.animar_apretado`): en una plantilla ya no va en línea recta del último paso al apretado. En un paso del motor la cuerda corre hasta 11 d, así que la recta la acortaba al 81 % y se atravesaba. Ahora sigue las cuerdas de cada ronda del tallado (`tallar(trayectoria=…)`): la forma va en línea recta entre dos cuerdas del motor, nodo a nodo, y cada cuadro se remuestrea sobre ella con largo fijo. El chicote dobla enseguida hacia su dirección final. En el cuadrado son 91 cuadros en 1,5 s, con 2169 nodos, 0 fallas de `comprobar`, el largo entre 0,997 y 0,999 y sin brincos ni frenadas de la punta.
- **El paso 4 del video del cuadrado** se caía con el trazado tallado («cuadro 93: … −0,018 de dmin»). El primer ahorcado sale de la mano pegado a la esquina de la primera vuelta, que al asentarse se corre 0,15 d hacia el cruce. La guía (`_tramo_plantilla`) la llevaba de la pose del paso 3 a la del 4 durante todo el paso, y cuando el ahorcado salió todavía estaba a 0,93 d, dentro de la barrera (0,95). Ahora `_llega_plantilla` adelanta la llegada de lo que ya se ve si estorbaría a la cuerda que sale: llega 0,2 s antes de que salga el primer nodo al que estorba, nunca en menos de 0,5 s. En el cuadrado cambian los pasos 4 (llega en el cuadro 78 de 277) y 5 (en el 30 de 488); los demás pasos y el video del as de guía salen igual.
- **`referencia` y `comparar`** (28 nov, three.js y Edge 158.0.4370.45, desde `main` 5b8a2fb y desde la rama, en `D:/nudos/ref/antes-tallado` y `despues-tallado`): sin el motor cambian solo los cuatro amarres. Los otros 32 nudos salen iguales: sus modelos, byte a byte, y en tres de ellos unos píxeles de 1 nivel que al reimprimirlos salen iguales. Con el motor (las mismas carpetas con `-motor`, solo los amarres), cambian los cuatro.
- **La página de los cuatro amarres:** `python -m nudos prueba-tallado --hoy D:/nudos/ref/antes-tallado-motor --tallado D:/nudos/ref/despues-tallado-motor`, con `NUDOS_ENTRADAS` en un worktree. **Las fichas del filtro 1:** `python -m nudos --motor ficha <slug>` de cada amarre, en Blender. **La suite:** pasan las 998 pruebas.
- **El video del cuadrado tallado** (`calidad amarre-cuadrado`, el atado entero con el motor): 49,0 s y 2940 cuadros con 2169 nodos, el largo a 0,2 %, 0 brincos, picos y temblores, 142 paradas en seco de la punta, que son las curvas (161 en T21d), 0 frenadas y el apretado de 1,5 s sin fallas. El resaltado no queda vacío ni corto en ningún cuadro.

**Cómo se hicieron los ahorcados del amarre cuadrado, por encima del firme y apilados (28 de noviembre de 2026, por T22b):** Gabriel vio la previa del video del amarre cuadrado tallado (el paso 4, hacia 1:08, con el primer ahorcado resaltado) y pidió, textual: «en el ahorcado, el pedazo de cuerda que marqué en rojo tiene que ir por encima del pedazo de cuerda que marqué con blanco y recordemos que en el ahorcado, la cuerda queda una encima de la otra, no al lado». Las dos cosas venían del trazado tallado de T15e, así que estaban también en las fichas: sobre el palo de abajo, el firme del ballestrinque de inicio pasaba por encima de los ahorcados, y los ahorcados iban en una banda plana, uno junto al otro. Se arregló en la plantilla (`nudos/plantillas/amarre.py`), en la rama `claude/reverent-noether-9fa4f9` (ba7fd0c, 3bf6c30 y 96e9d82), sin tocar el motor ni el video. Gabriel aprobó la página y el filtro 1 de los pasos 4 a 7 y del terminado, con la ficha impresa con el motor y Blender (3bf6c30), el mismo día.
- **El firme, debajo de los ahorcados.** Sube y pasa sobre la primera vuelta del ballestrinque como en el tallado (la zona sin mapa), 1,2 d por encima de ella (SOBRE_FIRME, antes 1,05), y desde ahí baja al palo de abajo en dos arcos de radio 1,1 (`_bajada`, ASIENTA) y va hacia el cruce pegado arriba del palo (ANG_FIRME_PALO, 90°). Sobre el palo, cada ahorcado pasa tenso por encima de lo que ya está ahí (`monta`, `_por_fuera`, con `abraza`): el firme y los ahorcados anteriores. En la secuencia, el firme va por debajo de los tres ahorcados (`5U 4U 3U`, el de más afuera primero): siguen siendo 40 cruces.
- **Los ahorcados apilados,** como el 24 nov (APILA 1,1, APILA_ARRIBA 0,7 y CORRE 0,9), sobre el trazado tallado: sobre el palo de abajo cada uno pasa 1,1 más lejos de su eje que el anterior, encima de él, y bajo el palo de arriba van escalonados. Por los palos, cada uno va pegado a las esquinas y al anterior (`junto_a`) y al menos CORRE más afuera. Si no caben (con seis, el último pasaría sobre el palo de abajo más alto que el de arriba), van en banda, como en el tallado.
- **El ballestrinque de inicio** queda donde el firme ya está asentado (a 0,1 del palo, ASENTADO) bajo el ahorcado más afuera: a 10,0 d del eje del palo de arriba, a 7,0 d (5,6 cm) de su cara, contra 9,91 en el tallado. El texto de los pasos 1 y 2 («a unos cinco centímetros») sigue valiendo.
- **El error** (`ahorcados-por-fuera`) monta el firme igual. Sus ahorcados volvieron a las alturas de antes del tallado junto al palo de abajo (sin BAJA_ERROR): con ella, el más afuera subía casi 3 d a montarlo y se doblaba con radio 0,8. Los primeros llegan al palo por arriba, donde va el firme, o al rincón que deja el firme al bajar: el punto donde llegan y salen se corre afuera hasta que suben a montarlo desde un costado (`llega_y_sale`).
- **Un respaldo para otras medidas:** con dos vueltas y de cuatro ahorcados en adelante, apilados no se trazan; entonces cada variante va como en el tallado (en banda, y el error con BAJA_ERROR). Así se trazan todas las medidas de 2 a 6, como antes.
- **El amarre diagonal** usa `ahorcados_y_cierre` sin `abraza` y sale igual. **El texto de la ficha** no cambió: el paso 4 ya dice «por encima del de abajo» y el 5, «cada uno por fuera del anterior».
- **La página de prueba:** `prueba-tallado` acepta `--pasos`, `--nuevo`, `--pregunta` y `--carpeta`, para comparar otro cambio de un amarre.
- **La pausa del paso 1 del video** (`animar.poses_plantilla`) mezcla la ficha del paso 1 con la del 2 en los 12 d antes del hito, y sigue con la cola en la mano por el camino del paso 2. Si el ballestrinque se asienta distinto en los dos pasos, se acerca a sí mismo: con el motor, su diagonal y el carril del firme; sin el motor (la suite, `test_las_poses_del_amarre_miden_lo_mismo`), su primera vuelta y el firme que pasa sobre ella en la cola. Con el firme bajando enseguida, abrazando la vuelta, quedaban a 0,912 y `prueba-atar` fallaba en los 365 cuadros del paso 2. Lo más cerca salta sin orden entre 0,80 y 1,0 d al mover SOBRE_FIRME (de 1,05 a 1,3) o ASIENTA (de 0,9 a 2,5), con el motor y sin él por separado; con 1,2 y 1,1 queda a 0,963 sin el motor (antes, 0,966) y a 0,987 con él (el mínimo es 0,95).
- **Montar necesita llegar desde afuera:** el camino tenso (`_cadena`) solo empieza y termina en puntos por fuera de lo que rodea. Un ahorcado que llegaba al palo encima del firme o en su rincón no lo podía montar y, sin aviso, pasaba a través de él (así fallaba la secuencia del error al relajar). Por eso `llega_y_sale` corre esos puntos afuera.
- **Con el motor, el firme parecía doblarse al salir de bajo el primer ahorcado,** con radio 0,90 en el paso 6 y 0,91 en el 5 (el límite es 0,9). Era un zigzag, que se arregló el 29 (abajo).
- **Resultado:** `construir amarre-cuadrado` sin fallas: sin el motor, separación de 0,99 o más, curvatura de 0,94 o más y estiramiento de 1,2 % como mucho, también en el error; con el motor, separación de 1,03 o más, curvatura de 0,90 (paso 6), el error en 0,91 y el apretado en 0,99. El atado del video (`--motor prueba-atar amarre-cuadrado --sin-video`): 2727 cuadros (45,5 s), sin fallas, y el largo entre 0,997 y 0,999. `referencia` y `comparar` (three.js y Edge 158.0.4370.45, `D:/nudos/ref/antes-ahorcados` desde 63d526b y `despues-ahorcados` desde la rama): sin el motor solo cambia el amarre cuadrado; los otros 35 modelos, iguales byte a byte, y las imágenes con unos píxeles de 1 nivel (el trípode), iguales al reimprimirlas. En el amarre cambian los 7 pasos: del 1 al 3 con los mismos cruces, y del 4 al 7, el error y el apretado, con el firme por debajo. Con el motor y Blender (`*-motor`), lo mismo. Todas las medidas de 2 a 6 se trazan, con su secuencia y cada ahorcado por encima del firme, y la plantilla del diagonal sale igual byte a byte. La página: `revision/ahorcados/tallado-color.pdf` y `tallado-gris.pdf` del worktree (fuera de git, lleva las fotos). La huella del amarre en `test_apretar.py` es la nueva; pasan las 1074 pruebas, con la rama rebasada sobre `main` 0959326.

**El 29 de noviembre, al atar el video otra vez (por T22b),** en la misma rama (c677346, 13a854e y 3c30e25):
- **El apretado del video** (`animar._cuadros_tallado`, de T15e): con los ahorcados nuevos, el atado fallaba en el apretado, porque el tercer ahorcado saltaba 0,355 d de un cuadro al siguiente (el máximo es 0,35). T21e, a cargo de `nudos/animar.py`, dijo que ese reparto era de T15e y que se arreglara aquí, con un peso que sube suave y sin tocar TALLADO_RESTO. El reparto sigue el paso de la punta del chicote, y ahora va además más despacio donde un nodo saltaría más de SALTO o daría un brinco de `calidad` (BRINCO), medido en los cuadros mismos (`_sin_saltos`): cada estado que lo pide sube su peso con una campana de 0,15 s (TALLADO_SUAVE), y el apretado dura unos cuadros más que 1,5 s si no, la punta frenaría en seco. El brinco venía de las rondas del tallado en que casi nada se mueve: el apretado las pasaba en dos cuadros, y en ellas el tercer ahorcado corría a otro paso que en las de antes y después (de 8,7 a 15,9 y a 2,3 d/s, 821 d/s²; con el reparto de antes, 912).
- **El firme en zigzag con el motor** (`amarre.SEPARA_TREPA`): al medir la calidad, la punta frenaba en seco seis veces en el paso 2, y era el firme. Con el motor, en los pasos 2 a 6, iba en zigzag (un nodo 0,26 d fuera de la recta de sus vecinos, cuando lo normal es menos de 0,08) y flotaba casi un diámetro sobre el palo de abajo, justo donde los ahorcados lo tienen que atrapar. Venía de la esquina donde deja el palo de abajo para subir por la cara del de arriba: llegaba a 0,4 de esa cara, la recta de subida medía 1,6 y la esquina quedaba de radio 0,67, menos de lo que `separar` deja doblarse a la cuerda de partida (RADIO_PARTIDA, 1,1). Separar la redondeaba cortando camino, la cuerda que sobraba quedaba en zigzag y la memoria la guardaba. La comprobación de la curvatura no lo veía (compara cada tramo con el que está dos más allá, y en un zigzag de dos nodos esos van paralelos), así que tampoco saltó el asentado de respaldo. Sin el motor no pasaba: relajar no arruga.
- **El arreglo:** el firme deja el palo de abajo a SEPARA_TREPA = 0,8 de la cara del de arriba, en y = −4,05 (antes −3,52), y la esquina va con radio 1,25. Ningún cruce cambia y los ahorcados pasan igual en todas las medidas de 2 a 6. Con el motor, el firme queda sobre el palo bajo el primer ahorcado (radio de 3,00 a 3,06, contra 4,07) y sin zigzag (0,075 d como mucho). El valor se eligió con la pausa del paso 1 del video, que salta sin orden al mover el firme: de 0,6 a 1,2 queda entre 0,92 y 1,0 d sin el motor, y con 0,9 se pasaba (0,916); con 1,1, el error con el motor tenía un cruce de más. Con 0,8, la pausa queda a 0,982 sin el motor y a 1,006 con él, y todo sale sin fallas, con el motor y sin él.
- **Las pruebas nuevas:** `test_el_firme_deja_el_palo_de_abajo_sin_doblarse_de_mas` (la esquina en la plantilla; con 0,4 falla), `test_el_amarre_cuadrado_con_el_motor_deja_el_firme_pegado_al_palo` (el paso 2 con el motor; con 0,4 falla) y `test_el_apretado_tallado_va_despacio_donde_otro_nodo_saltaria_o_brincaria` (el reparto, con un estado de tres nodos y un arrebato).
- **Resultado:** el atado del video del cuadrado (`video.atar`) da 2185 cuadros, sin fallas, y el apretado dura 1,85 s (112 cuadros) con saltos de 0,29 d como mucho. `calidad amarre-cuadrado`: 0 brincos, picos, temblores y frenadas, 119 paradas en seco de la punta (142 con el tallado de T15e), aceleración máxima de 281 d/s² (antes, 821) y el largo a 0,21 %. El paso a paso con la voz llega a 209 d/s² como mucho, y la cámara del video completo no se detiene ninguna vez. `referencia` y `comparar` de los cuatro amarres (three.js y Edge, `D:/nudos/ref/main-29` desde `main` bc518f5 y `trepa-29` desde la rama): el diagonal, el redondo y el trípode quedan iguales byte a byte; en el cuadrado cambian todas las imágenes, porque el firme es 0,4 d más corto y lo que sigue se corre dos nodos (el paso 1, hasta 0,1 d, en lo que cae a la mesa). Con el motor (`*-motor`), lo mismo, y el firme de los pasos 2 a 4 queda sobre el palo. La página: `revision/firme/tallado-color.pdf` y `tallado-gris.pdf` del worktree (pasos 2 a 4 con el motor), con el recorte ampliado del firme (`firme-ampliado.png`). Pasan las 1109 pruebas (1 omitida), con la rama rebasada sobre `main` bc518f5. Gabriel lo aprobó el mismo día, sin volver a atarlo, porque ningún cruce cambia.
- **El reparto en las medidas** (T21e lo sugirió al revisarlo, y Gabriel pidió hacerlo el mismo día): `_cuadros_tallado` da también cómo quedó el reparto, y `animar_apretado` lo deja en las medidas del apretado (`reparto`): lo que dura, si cabe (sin pasar de 0,95 de SALTO, BRINCO y SECO) y lo más que salta un nodo, acelera y frena la punta. Si ni en 2·APRETAR cabe, los cuadros son los del último intento, y la falla de un nodo que salta empieza con «no cabe ni en … s», en vez de solo «un nodo salta». En el amarre cuadrado: 1,85 s, cabe, salto de 0,29 d, 281 d/s² y frenada de 43 d/s², guardado y releído de `atado.json`. Los cuadros no cambian, pero la huella del atado sí, porque cambia `nudos/animar.py`: el atado se hace otra vez (en el amarre, unos 8 min). La prueba: `test_si_el_apretado_tallado_no_cabe_lo_dice`. Pasan las 1110 pruebas (1 omitida); `test_referencia_imprime_fuera_de_build_y_reimprimir_arregla` falló una vez por un píxel de Edge con el atado corriendo al lado, y sola pasa.

**Cómo se hizo T15f (24 de noviembre de 2026):**
- **Todos los anfitriones tienen malla** (`nudos/fisica/solidos.py`, `mallas`): cada uno pasa a triángulos `adentro` diámetros por dentro de la madera (g/2 + 0,06·g, como en T15d). El poste, la cruz, los palos, el tubo, el cabo, la estaca y el destorcedor son cilindros (`contacto.cilindro`); el tablón, un prisma de su corte desplazado (con cantos de 0,45 y la malla 0,56 adentro, queda de esquinas vivas); la cornamusa, la barra con las puntas redondas (de revolución) y el pie, un estadio parado; el barril, el sólido de revolución de su núcleo desplazado (`Barril._contorno`), sin las ranuras; y los dedos del puño de mono, dos cilindros parados con la punta redonda. El destorcedor roza como metal (`Material.mu_metal`, 0,3, de tabla, sin medir). `asentar.solidos` solo llama a `mallas`, y la del poste y la de la cruz son las mismas de antes.
- **Ya no hay `SinMotor`:** con la opción, ningún nudo sale como siempre en silencio. Un anfitrión nuevo sin malla falla (`SinMalla`), en vez de esconderse.
- **Las plantillas, todas por el motor** (`plantillas/pasos.py`, `construir_paso`): lo ya atado con la tensión del paso y las dos puntas sostenidas de un nodo, lo que sigue suelto sin tensión (`tensiones_de_amarre`; en los amarres, los ahorcados 2,5 veces más), como el amarre cuadrado de T15d. Los puntos `quietos` no se sostienen: la memoria ya guarda la forma de la plantilla. Una plantilla puede fijar su tensión (`TENSION`) y decir que no se aprieta (`APRETAR = False`): el adujado va «suelto» y no se aprieta. El terminado apretado (`apretado_con_motor`) sale en cualquier plantilla, no solo en los amarres.
- **`referencia` y `comparar` con el motor:** `python -m nudos --motor referencia <carpeta>` construye con él y lo anota en `<carpeta>/motor.txt`; `comparar` avisa si una carpeta se armó con el motor y la otra no, y `--reimprimir` construye cada nudo como se armó `<después>`. Así T19 compara el motor contra la referencia de hoy, y un cambio del motor contra el motor de antes.
- **La vuelta de escota: el doblez lo dejaba `separar`, no el motor.** Sus correcciones (choques, largo de cada tramo y curva) se peleaban sin llegar nunca a dejar todos los tramos a 0,5 % de su largo: a las 200 vueltas la cuerda quedaba sin choques ni dobleces y a 0,6 %, y a las 2000 la gruesa doblaba en el seno con radio 0,86, que la memoria guardaba. Ahora `separar` se queda con la vuelta sin choques ni dobleces de menor error de largo, si nunca llega a 0,5 % (el largo lo termina de dar el motor, que parte de los largos de reposo h). Donde sí llegaba, como en los demás pilotos, sale igual que antes. **Con el motor, la vuelta de escota sale sin fallas:** radio 1,16 en el último paso, 1,17 en el error y 0,93 en el reverso. `test_fisica_asentar.py` lo comprueba con el paso 4.
- **Los pilotos con `--motor construir`, sin fallas:** el as de guía (1 min), el ballestrinque (1,5 min), la vuelta de escota (45 s) y el amarre cuadrado (45 s).
- **Los demás nudos con el motor, solo para ver que corren** (se calculan en T19, y ahí se corrigen):
  - Sin ninguna falla: la eslinga de andamio (tablón, 20 s), el nudo aguja (destorcedor, 2 min) y el tensor ajustable (estaca, 1 min), con su reverso y sus apretados. La eslinga de barril, también sin fallas, pero en 16 minutos.
  - Las plantillas, con `--motor construir`: el puño de mono (dedos) y el amarre redondo (dos palos), sin fallas. El amarre trípode (tres palos), con una sola: radio 0,89 en el paso 6.
  - **Fallan donde la cuerda de partida va apretada** y `separar` no le hace lugar: la vuelta de cornamusa (pasos 4 a 6 y el error: la cuerda pasa entre un cuerno, el pie y ella misma), el amarre diagonal (cinco pasos y el error: dos capas de cuerda cruzadas bajo el palo de abajo) y el refuerzo de cabo (dos pasos: las vueltas van una junto a otra, sin holgura). Es la forma de partida de esos nudos y no la malla: la cuerda que toca la cornamusa queda a 1,07 de ella. El amarre diagonal ya fallaba así en `main`, desde T15d.
  - **El adujado se rinde en el paso 3:** ahí Newton no converge, y con la regla nueva (abajo) el paso falla en unos 3 minutos; del paso 4 en adelante, `separar` deja dos tramos a 0,91. Construirlo entero tarda 5 minutos (antes de la regla, un solo paso seguía después de 50).
- **Lo que hacía falta en el motor para que sirva con cualquier nudo** (sin cambiar los pilotos):
  - **La cuerda de partida tiene que quedar fuera de la barrera** (`MallaContacto.margen`, `asentar`). Si `separar` no llega a una cuerda válida, la IPC partía dentro de la barrera: en la vuelta de cornamusa ipctk solo avisaba («Initial distance ≤ d_min») y el paso salía con nodos de la misma cuerda a 0,77; en el amarre diagonal, ipctk no podía proyectar el Hessiano de la barrera y la construcción entera se caía. Ahora el paso falla y dice cuánto queda dentro.
  - **Si Newton no converge dos pasos seguidos, el paso falla** (`MAX_SIN_CONVERGER`). En el paso 3 del adujado gastaba sus 500 iteraciones en cada paso, 90 s cada uno, y con 300 pasos habría tardado horas. Al apretar (con `aceptar`) se queda con lo más apretado que cumplía. Medido: en los cuatro pilotos ningún paso deja de converger ni una vez.
  - **El reverso que no se puede construir es una falla** (`errores.construir_reverso`), no un error que tumba `construir`.
- **Para T19:** `separar` no avisa cuando termina sin llegar; ahora lo dice la barrera, y la cuerda de partida de los nudos apretados (la cornamusa, el diagonal y el refuerzo) se corrige ahí. El filtro de vecinos de ipctk (1,5 d a lo largo de la cuerda, con el largo medio de los tramos) y el de `separar` (1,6 d) no son el mismo: en una cuerda muy doblada, ipctk ve pares que `separar` no separa. Igualarlos cambia los pilotos, así que queda para T19, que los recalcula todos. El barril tarda 16 minutos; su malla, de 5314 vértices, puede ser la causa (no lo medí).
- **Pruebas:** `tests/test_fisica_solidos.py` (1 s): en cada anfitrión, la cuerda que la geometría de siempre apoya en la madera (`empujar`) queda a dmin + dhat/2 + holgura de la malla (1,06), también con una cuerda más gruesa; y el destorcedor es de metal. `test_fisica_asentar.py` gana el paso 4 de la vuelta de escota con el motor (unos 16 s). La suite entera pasa (774, en 4 min 20 s con `-n 4`). **Sin la opción no cambia nada:** `referencia` desde un worktree de 4a6df42 y con el código nuevo, el mismo día, y `comparar --reimprimir`: los 36 `modelo.json` iguales byte a byte. Las imágenes también, salvo el paso 4 del rizo (7 píxeles, 1 nivel), que impreso otra vez desde 4a6df42 sale igual al nuevo: era el navegador.
- **Lo que no entró:** la v1.14 (`tension:` por paso) y `config/cuerdas.yaml`. Ningún piloto pide otra tensión, y los parámetros de la cuerda dependen de T15e.

**Fuera, salvo que una prueba en papel diga lo contrario:** simular los 16 hilos de la trenza (a 58 mm de ancho no se ven; la textura con relieve ya los dibuja) y la pelusa de las fibras.

**Criterios de aceptación de T15:**
- [ ] Las pruebas de física (la catenaria, la elástica, el cabrestante, la tabla inclinada y las cuerdas que no se atraviesan) pasan.
- [ ] Construir dos veces da los mismos `modelo.json` byte a byte.
- [ ] Los pilotos construyen sin fallas con el motor, con la secuencia declarada en cada paso.
- [ ] Gabriel aprueba en papel la página de prueba de los pilotos.

**Dependencias:** el punto de control E. **Tamaño:** XL, en siete subtareas. **Sesión:** modelo grande.

**En la lista de tareas** (hasta el 29 nov):
- [x] T15 Motor de física de la cuerda (XL) (28 nov; el diseño y su «Cómo se hizo», en el historial)
  - [x] T15a La pila elegida en `nudos/fisica/` y `pyproject.toml` (S) (24 nov)
  - [x] T15b La varilla: estiramiento, flexión y peso (la torsión, medida y fuera), con la catenaria y la elástica (M) (24 nov)
  - [x] T15c El contacto y el roce sin atravesarse (IPC y CCD), con el cabrestante y la tabla inclinada (L) (24 nov)
  - [x] T15d Asentar y apretar dentro de `construir` (`--motor`), con los pilotos de la fase 2 y su página de prueba (L) (24 nov)
    - [x] Gabriel revisa en papel `build/motor/prueba.pdf` (24 nov): le gustan los terminados del as de guía y del ballestrinque, los pasos casi iguales a los de hoy se ven bien y en gris se distingue. El amarre lo quiere más apretado
    - [x] Amarre cuadrado más apretado: los ahorcados apilados uno sobre otro, en una sola banda, en vez de uno al lado del otro. Gabriel aprobó la página de prueba (`build/ahorcados/prueba.pdf`) el 24 nov
    - [x] Filtro 1 del amarre cuadrado otra vez, de los pasos 4 a 7 y del terminado, con la ficha nueva: aprobado por Gabriel el 24 nov (dd48d6e), y el sitio publicado con el amarre nuevo
    - [x] Las fallas de curvatura de la vuelta de escota con el motor (radio 0,87 en el último paso, 0,85 en el error y 0,77 en el reverso), en T15f (24 nov)
  - [x] T15e Calibrar con cuerda real: Gabriel mide la cuerda y fotografía cuatro nudos apretados (S) (28 nov)
    - [x] Gabriel midió la cuerda y fotografió tres nudos (25 nov); `config/cuerdas.yaml` con la cuerda medida y los pilotos con ella, sin fallas
    - [x] Punto de control: Gabriel aprobó la cuerda medida con `revision/t15e/t15e-color.pdf` (25 nov)
    - [x] La foto del amarre cuadrado apretado: Gabriel lo ató con paracord y mandó cuatro fotos (28 nov, `entradas/t15e/amarre-cuadrado-1.jpg` a `-4.jpg`)
    - [x] Los amarres tallados, como la foto (Gabriel, 28 nov): las vueltas en bandas pegadas a los palos, los ahorcados apretándolas contra el cruce y los ballestrinques separados del cruce. Con subagentes en paralelo (a pedido de Gabriel), en la rama `claude/amarre-tallado`
      - [x] La página de prueba del cuadrado (`prueba-tallado`), con la foto, el de hoy y el tallado: Gabriel la aprobó el 28 nov
      - [x] Los cuatro amarres tallados (el trazado y `tallar` con el motor, sin perder cuerda), el texto de los pasos 1 y 2 del cuadrado y su voz, y el video del cuadrado con el apretado tallado (28 nov)
      - [x] Punto de control: Gabriel aprobó la página de los cuatro amarres y su filtro 1, con las fichas impresas con el motor (28 nov, 1bab87f). Integrados a `main` y con el sitio publicado
  - [x] T15f `construir` usa el motor en cualquier nudo y anfitrión, comprobado con los pilotos (M) (24 nov)
    - [x] Las mallas de todos los anfitriones, las plantillas por el motor, `referencia` y `comparar` con él, y los cuatro pilotos sin fallas (24 nov)
    - [x] Punto de control: Gabriel revisó «Cómo se hizo T15f» en el plan (24 nov)
  - [x] T15g La sección aplastada y la torsión en el render, con T16 (M) (25 nov)
    - [x] El aplastado contra la madera y entre cuerdas, y la trenza con el marco sin torsión, medidos en los pilotos (25 nov)
    - [x] Punto de control: Gabriel aprobó la página de prueba y dejó el aplastado activo (25 nov)

#### T16: Las fichas se renderizan en Blender

**Descripción:** D10 salió a favor (24 nov). `python -m nudos imprimir` dibuja con Blender los pasos, el error junto al paso correcto y el nudo terminado por delante y por detrás, y `ficha` las sigue armando con Edge. Se prueba con los nudos piloto; las fichas de todos los nudos se rehacen en T19.
- **Los nombres** («Firme», «Chicote» y los de cada cuerda) salen de la misma regla que hoy (`nombresDe` en `render/escena.js`), no del primer punto que se ve, como en T14b: en el amarre, hoy va solo «Chicote».

**Criterios de aceptación:**
- [ ] Imprimir dos veces da las mismas imágenes, o diferencias que `comparar` declara ruido. Cycles con semilla fija y un solo denoiser; si la GPU no repite el resultado bit a bit, `comparar` gana una tolerancia documentada.
- [ ] Las fichas siguen cabiendo y se leen en gris.
- [ ] Gabriel revisa en papel las fichas de los pilotos.

**Dependencias:** el punto de control E (D10) y T15; T15g se hace junto con esta. **Tamaño:** M, más el tiempo de render de unos 40 nudos: de 8 a 12 s por imagen a 256 muestras (T14b).

**Cómo se hizo T16 y T15g (25 de noviembre de 2026; Gabriel aprobó la página de prueba el mismo día):**
- **three.js arma, Blender dibuja.** La escena sigue saliendo de `render/escena.js`: Edge la arma como siempre (la cámara, el encuadre de `pose()` y los nombres de `nombresDe` y `colocarNombres`), y la función nueva `exportar()` la devuelve como datos: la matriz de la cámara, el eje de cada cuerda (los puntos de la curva de Catmull-Rom que usa el tubo) con sus tramos (base, resaltado y remate) y las demás mallas (el anfitrión, las tapas y los dedos), ya en coordenadas del mundo y con el papel de su material (`userData.rol`: madera, testa, metal, plástico…). Edge saca además una captura con solo los nombres, sobre fondo transparente (`window.soloNombres()`). Así los nombres, el encuadre y todos los anfitriones son los mismos que hoy sin escribir nada dos veces, y el visor no cambia (solo gana los `userData` y `exportar`; el sitio no se republicó).
- `nudos/blender.py` arma la malla de cada cuerda desde su eje (32 lados, la UV de la trenza un mosaico cada π diámetros, el material de cada tramo) y llama a Blender una vez por nudo con todas sus imágenes (`render/blender/escena.py`, la escena de T14b: Cycles con OptiX, 256 muestras, la trenza de escena.js con relieve, luces de área, la mesa como receptor de sombras, vista «Standard» con exposición −0,55). Después pone el render sobre blanco y los nombres encima. `imprimir` dibuja así por omisión; `NUDOS_RENDER=threejs` vuelve a three.js, y la suite lo usa salvo `tests/test_blender.py`. Blender se encuentra solo en su carpeta de Windows o con `NUDOS_BLENDER`.
- **Tiempos (RTX 4070):** de 33 a 53 s por nudo piloto, con Edge y el arranque de Blender: unos 4 s por imagen. Los 36 nudos, unos 25 minutos.
- **Imprimir dos veces:** con la semilla fija y el denoiser (OpenImageDenoise) en la CPU, quedan unos 80 píxeles sueltos del fondo con 1 nivel de diferencia: la tarjeta no repite bit a bit. `referencia` anota el render en `render.txt`, y `comparar` cuenta como igual, y lo dice aparte, una imagen que difiere en hasta 2 niveles y en no más del 0,5 % de sus píxeles, si las dos carpetas se dibujaron con Blender (`RUIDO_NIVELES`, `RUIDO_PIXELES`). Avisa si una se dibujó con Blender y la otra con three.js.
- **T15g, la sección aplastada:** donde el eje de una cuerda queda a menos de un diámetro de otra, o a menos de un radio de la madera, la sección se aplana contra el plano de contacto y se ensancha de lado, con la misma área (`APLASTAR`). **Medido en los pilotos con el motor:** entre cuerdas nunca pasa, porque el motor las deja a 1,02 diámetros como mínimo (la barrera las separa antes de 0,95); contra la madera se aplasta hasta un 7 % del radio (el ballestrinque y el amarre, por la diferencia entre el palo de 64 lados de three.js y el del motor). En la hoja de T15g de la página de prueba, ni ampliado tres veces se distingue de la cuerda redonda.
- **T15g, la torsión:** la trenza sigue el marco sin torsión del motor (`marco_paralelo`, que empieza lo más cerca de +z). Con el chicote suelto la cuerda no guarda torsión (T15b), así que es el mismo transporte paralelo que ya hacía three.js: no hay nada nuevo que se vea.
- **Las fichas:** `python -m nudos --motor ficha <slug>` de los cuatro pilotos arma su pliego con las imágenes de Blender.
- **La página de prueba:** `python -m nudos prueba-blender` deja `build/blender/prueba.pdf`: cada imagen de la ficha de los cuatro pilotos con three.js junto a la de Blender, las dos con la cuerda del motor, en color y en gris, al 76 %, y la hoja de T15g.
- **Punto de control (Gabriel, 25 nov):** Blender se ve mejor que three.js en todos los casos, y el aplastado queda activo (`APLASTAR = True`).

**Ramas y commits:** cb1c92a (T16 y T15g), en `main`.

**En la lista de tareas** (hasta el 29 nov):
- [x] T16 Las fichas se renderizan en Blender, probado con los pilotos (M) (25 nov)
  - [x] `imprimir` dibuja con Blender, con la escena, la cámara y los nombres de three.js; `comparar` tolera el ruido de Cycles (25 nov)
  - [x] Punto de control: Gabriel aprobó `build/blender/prueba.pdf`: Blender se ve mejor en todos los casos (25 nov)

#### T17: Animación entre pasos

**Descripción:** calcular el movimiento continuo de la cuerda de un paso al siguiente con el modo «atar» del motor (T15). Una mano lleva el chicote por un camino que sigue, con un margen, la cuerda del paso siguiente, desde su punta, como al pasarla por un lazo. El resto de la cuerda se mueve con la dinámica, el peso y el roce, y al final se asienta en la pose de la ficha. Como el motor nunca deja que la cuerda se atraviese, tampoco entre dos cuadros, la animación hereda esa garantía.
- En una plantilla, cada paso es un comienzo más largo de la misma cuerda: la mano lleva el chicote por el camino final (como el video de `poc/blender`), pero ahora la cuerda que ya está se aprieta con cada vuelta nueva.
- En un nudo libre, la cola cambia de forma entre pasos: la mano la lleva por fuera de todo y la hace entrar por donde dice el paso.

Lo que mostró T14b:
- **En un nudo libre, la mano tiene que planear por encima y por debajo.** Llevar la cuerda al paso siguiente con resortes, sin atravesarse, deja el chicote encima del tramo por el que debía pasar por debajo, y el cruce sale al revés. La mano tiene que levantar el tramo o meter el chicote por debajo, a una altura que sale de la secuencia declarada del paso siguiente.
- **En una plantilla, avanzar la mano por el camino y asentar cada cuadro funciona** (el video del amarre de T14b), con la tensión de atado de T14a. Pero cada cuadro se asentaba por separado desde la plantilla cortada: no era un movimiento continuo, y la CCD no miraba lo que pasa entre dos cuadros.
- **La cámara va por tramos:** desde una sola vista, el ballestrinque inicial del amarre queda detrás del palo. Y el video necesita una pausa al final de cada paso: el amarre en 9 s va demasiado rápido.

**Diseño (propuesta, 25 nov; falta que Gabriel lo revise).**

*La idea.* Entre dos pasos hay una **guía**: la cuerda movida a mano, sin física, cuadro a cuadro, planeada para que cada cruce se forme por el lado que dice la secuencia del paso siguiente. La guía sola podría atravesarse o verse de palo; el motor la sigue con las manos y la convierte en cuerda real, que pesa, roza y nunca se atraviesa. Lo que planea los cruces es la guía; lo que garantiza que nada se atraviesa es el motor. Es la falla de T14b al revés: allí los resortes tiraban hacia la pose final sin plan, y el chicote quedaba encima.

*1. Una sola cuerda para todo el video.* Cada paso de la ficha tiene su largo: un nudo libre dibuja el chicote del largo que conviene a cada paso (en el as de guía, de 71 a 110 d), y una plantilla dibuja la cuerda hasta el hito del paso (en el amarre, de 69 a 463 d). La animación usa los nodos de la ficha tal cual, sin remuestrear, y alinea cada paso con el siguiente así:
- **Se alinea desde el firme** lo que no cambia al comienzo de la cuerda y **desde la punta** lo que no cambia al final, comparando las dos poses nodo a nodo. Lo que queda entre las dos partes es lo que se mueve. En el as de guía, del paso 1 al 2 la cuerda coincide en los primeros 25,6 d y en los últimos 41,8 (la gaza pequeña se forma en el medio); en los demás pasos coincide desde el firme y cambia la punta.
- **El largo que sobra o falta entra o sale por una punta:** por el chicote, la mano da cuerda o la recoge (la cuerda sale de la mano, como en el video de T14b, y la punta que se ve es la de la mano); por el firme, entra cuerda por su extremo, que en el as de guía está fuera del encuadre (y = 30, con el encuadre hasta 12,4). Se elige la punta que deja quieta la mayor parte de la cuerda: en el as de guía, el firme del paso 1 al 2 y la mano en los demás; en las plantillas, siempre la mano.
- Así, **en cada pausa se ve exactamente la pose de la ficha**, nodo por nodo. Los largos de los pasos no son los de una cuerda real; el video no lo oculta ni lo arregla, y si Gabriel lo nota en la prueba, se corrige en la especificación del nudo.

*2. La guía en un nudo libre.* Tiene hasta tres movimientos, en este orden, y cada uno puede faltar:
- **Acomodar:** lo que cambia de forma sin cruzar nada se lleva derecho de su pose a la nueva, como la gaza grande del as de guía, que se achica del paso 3 al 4. Si al llevarlo derecho aparece o desaparece algún cruce, no es acomodar: es formar un cruce (abajo).
- **Enhebrar:** la mano lleva la punta por la cuerda nueva del paso siguiente, la que la ficha resalta (por ejemplo, `chicote-sube` y `chicote-sale` en el paso 4), y cada nodo nuevo sale de la mano justo sobre ese camino. Antes, si la punta del paso de antes no está donde empieza el camino nuevo, la mano recoge la cuerda hasta ahí (del paso 3 al 4, los 7,6 d de `chicote-acerca`).
- **Formar un cruce en medio de la cuerda:** como la gaza pequeña del paso 2, donde la cuerda pasa sobre sí misma sin que la punta se mueva. La mano toma el tramo que tiene que quedar encima, en el nodo del cruce, y lo lleva de su lugar al nuevo pasando por arriba; lo que está entre las partes alineadas se acomoda detrás.

**La altura sale de la secuencia declarada del paso siguiente.** La guía se planea en planta (x, y) y después se le da altura con la misma regla de `elevar()`: en cada cuadro de la guía se buscan los cruces en su proyección, cada cruce se sigue de cuadro en cuadro y, para cada uno, se decide qué tramo va encima:
- Si el cruce está en la secuencia del paso siguiente, el de la secuencia.
- Si solo está en la del paso de antes y desaparece, el de esa secuencia.
- Si aparece y desaparece dentro del movimiento, el tramo que lleva la mano.

Un cruce guarda su encima y su debajo todo el tiempo que existe: si la secuencia de los dos pasos lo pide al revés, la cuerda tendría que atravesarse, y la guía falla antes de simular. Es la regla de las etiquetas («si un cruce cambia, es otro cruce»), ahora comprobada en el movimiento.

**Por encima, la mano pasa alta; por debajo, otra mano levanta el tramo.**
- **Si la cuerda nueva va por encima,** la mano pasa a 1 d sobre el tramo de abajo (holgura) y baja después de cruzarlo, en unos 3 d. Lo que deja detrás baja a la altura del trazado del paso siguiente: una mano real lleva el chicote un poco levantado y la cuerda se apoya detrás.
- **Si va por debajo,** no puede meterse bajo un tramo que está en la mesa. Una segunda mano toma el tramo de arriba en el nodo del cruce y lo levanta antes de que llegue la punta. Empieza cuando la punta está a 4 d del cruce, en 0,3 s, hasta que su cara de abajo queda 1 d sobre la cuerda que pasa (unos 2,5 d de altura). La punta pasa por la mesa, y la mano lo baja a su altura del paso siguiente cuando la punta va 3 d más allá. Es lo que hace una persona con un dedo, y lo que el paso 4 del as de guía dice: «entra por debajo y sale por encima».
- **La mano del firme** sostiene sus primeros nodos todo el tiempo, como al asentar.

*3. La guía en una plantilla.* La plantilla ya trae su camino en 3D, con cada cruce a su altura, así que no hay nada que planear: la mano avanza por el camino de la plantilla (el del último paso, que contiene a todos) a 0,5 d hacia afuera de la madera y de la cuerda que ya está, para no arrastrarse sobre ella. Cada nodo nuevo sale de la mano. Lo ya atado lleva la tensión de atado del paso (`tensiones_de_amarre`, con «hasta» donde va la mano: en el amarre, 20 N y 2,5 veces más en los ahorcados), entre la mano del firme y la que da cuerda, así que **cada vuelta nueva aprieta a las de antes** y los ahorcados juntan las vueltas mientras se dan. En el cierre del amarre, el paso 7 es 2,2 d más corto que el 6: la mano recoge eso.

*4. Cómo sigue el motor a la guía (`nudos/fisica/atar.py`, el modo 3).*
- **Euler implícito** (`Sistema.paso` con `dt`), con 2 subpasos por cuadro a 60 cuadros por segundo, los de T18: dt = 1/120 s. T15c mostró que un paso largo puede llevar la cuerda por el costado de un obstáculo; con las velocidades de abajo, ningún nodo se mueve más de 0,1 d por subpaso.
- **Las manos son nodos que se mueven solos**, con la guía (`Manos.fijos`, que se mueven entre subpasos): la que da cuerda, la que levanta un tramo y la del firme. El resto de la cuerda no tiene resortes: la llevan las manos, el peso, la mesa, el roce y su memoria.
- **La memoria sigue a la guía:** la curvatura de reposo de cada nodo es la de la guía en ese cuadro, no la de la pose de partida (con esa, la cuerda volvería al paso de antes). Así la cuerda tiende a tomar sola la forma planeada, como la deja la mano, sin resortes hacia una pose que no ve los cruces. La tensión de atado, el roce (uno solo, el estático, como en T15c) y la cuerda medida de T15e son los de asentar.
- **Dar y recoger cuerda:** un nodo nuevo nace en la mano, a h del anterior y en la dirección del camino. Antes de agregarlo se comprueba que su tramo no queda a menos de dmin de ningún otro; si queda, la mano espera un subpaso. Recoger quita el último nodo cuando la mano llega a él.
- **El encaje, al final de cada paso:** la cuerda se asienta (pasos cuasiestáticos, como `asentar`) con la memoria de la ficha y resortes hacia la pose de la ficha que suben de a poco, durante 0,4 s de video. Después se comprueba: la secuencia es la declarada, ningún nodo queda a más de 0,3 d de la ficha y el paso en línea recta hasta la ficha está libre según la CCD (`paso_libre` = 1). Con eso, los últimos cuadros van en línea recta a la pose exacta de la ficha, en 0,2 s. Si algo no se cumple, el paso falla con su número y lo que faltó; no se tapa con un fundido.
- **Cada paso parte de la pose exacta de la ficha,** así que los pasos no dependen uno del otro y se calculan a la vez, uno por proceso (`nudos/procesos.py`). Construir dos veces da los mismos cuadros byte a byte, como hoy.

*5. La comprobación de cada cuadro (el primer criterio).* Además de la CCD dentro del motor, una pasada aparte revisa los cuadros guardados: en cada cuadro, ningún par de tramos ni la cuerda con la madera o la mesa a menos de dmin (`distancia_minima`); y entre cada cuadro y el siguiente, el movimiento en línea recta libre según la CCD. Es lo que hará Blender al dibujar uno tras otro, así que lo que se ve es lo que se comprobó. Donde se da o se recoge cuerda, el tramo nuevo se comprueba aparte.

*6. El nudo terminado.* Después del último paso, el apretado: en un nudo libre, los pasos de `apretar` (el modo 2: las manos tiran del firme y del chicote, sin roce) hasta el que eligió `aceptar`, que es el de la ficha. En una plantilla, la tensión pasa de «ajustada» a «apretada» en 1 s. Son pasos que el motor ya da; se guardan como cuadros, con la misma comprobación.

*7. Los tiempos del video.*
- **La mano va a 5 d/s** (4 cm/s con la cuerda de 8 mm), arranca y frena suave y baja a 2,5 d/s a menos de 2 d de un cruce de la cuerda nueva, que es lo que hay que mirar. Levantar un tramo, 0,3 s.
- **En una plantilla, lo que se repite va más rápido:** la primera vuelta y el primer ahorcado a 5 d/s, las demás vueltas y ahorcados a 15 d/s. A 5 d/s, los 463 d del amarre serían 93 s.
- **La pausa al final de cada paso: 1,5 s** quieta en la pose de la ficha, con el título del paso (que T18 pone en pantalla), y otros 1,5 s al final, con el nudo apretado.
- **Lo que dura cada nudo, estimado:** el as de guía, unos 30 s (de 0,5 a 3 s de movimiento en cada paso, más el encaje y la pausa); el amarre, unos 40 s.

*8. La cámara por tramos.*
- Cada paso tiene su toma: la vista «3d» de la ficha (`pose()` de `render/escena.js`), encuadrada con la cuerda de ese tramo (la pose de antes, la de después y la guía, dentro del encuadre del nudo, sin el firme lejano).
- **En una plantilla, el ángulo alrededor del eje vertical se elige en cada tramo** entre los de 30° en 30° para que el palo tape lo menos posible de la cuerda nueva, contando qué parte de ella queda detrás de los palos desde la cámara. Así el ballestrinque de inicio se ve, desde el otro lado.
- La cámara solo se mueve durante una pausa, después de 0,5 s quieta, en 0,8 s con arranque y frenado suaves; nunca mientras la mano cruza.
- Dentro de un tramo, un giro lento de no más de 8°, para que se lea el relieve.
- El vertical de redes (T18) arma sus tomas con la misma regla y su propio encuadre.

*9. La prueba (el segundo punto de control) y su costo.*
- `python -m nudos prueba-atar` construye el as de guía y el amarre con el motor, calcula todos sus pasos animados con la comprobación de cada cuadro, y deja en `build/atar/` sus cuadros (`<slug>.npz`).
- **El video de prueba de 10 s en movimiento de cada uno** se dibuja en Blender con la escena de T16 (Cycles, la trenza, las luces, los nombres de `nombresDe`), en 1280 × 720 a 30 cuadros por segundo (uno de cada dos), y se arma con ffmpeg. Los 10 s son lo más difícil de cada nudo: en el as de guía, los pasos 3 a 5 (sube por la gaza por debajo y por encima, y pasa por detrás del firme); en el amarre, el último paso de las vueltas y los ahorcados (pasos 3 a 5), donde la cuerda aprieta lo que ya está.
- **Una previa entera de cada nudo** en baja calidad (960 × 540, 16 muestras), para ver todos los pasos.
- **Costo, estimado:**
  - Motor. El as de guía tiene 550 nodos; con unas 50 ms por subpaso, son 2 × 60 × 30 s, unos 3 minutos, repartidos en 6 procesos: menos de 1 minuto. El amarre, con 2300 nodos y de 0,2 a 0,5 s por subpaso, de 15 a 40 minutos en 7 procesos. Se mide en la prueba.
  - Blender. La prueba, 300 cuadros por nudo a unos 6 s: 30 minutos cada uno. La previa, unos 2 s por cuadro: de 30 a 40 minutos cada una. T18, con 4K y 60 cuadros por segundo, es otra cosa y se mide allí.

*10. Lo que no cambia.* La especificación no gana campos: la guía sale de las poses de la ficha, de su resaltado y de sus secuencias. Si un nudo de T19 necesita otra mano (otro agarre, otro orden), entra entonces como un campo opcional del paso, con ese nudo. Sin la orden de atar, `construir`, las fichas y el sitio no cambian. El visor sigue sin video hasta T18.

*Los módulos.*
- `nudos/animar.py`: alinea los pasos, arma la guía (acomodar, enhebrar, formar un cruce y las alturas), los tiempos y las tomas.
- `nudos/fisica/atar.py`: sigue la guía, da y recoge cuerda, hace el encaje y comprueba los cuadros.
- `nudos/prueba_atar.py`: la orden y la página.
- `render/blender/escena.py` gana el modo video: una llamada a Blender por paso, con todos sus cuadros.
- Pruebas (`tests/test_atar.py`, pocos segundos, con cuerdas cortas):
  - una punta que pasa sobre una cuerda tendida y otra que pasa por debajo, levantándola, con el cruce del lado declarado;
  - una guía que pide invertir un cruce falla antes de simular;
  - dar y recoger cuerda no deja tramos a menos de dmin;
  - el encaje llega a la pose;
  - calcular dos veces da lo mismo;
  - la comprobación de cuadros detecta dos cuadros entre los que una cuerda atraviesa a otra.

**Los riesgos que veo.**
- **Que la cuerda no siga a la guía donde la mano no la toca.** Por ejemplo, que al achicar la gaza grande el roce la deje lejos y el encaje no llegue a 0,3 d. Si pasa, se agregan resortes suaves hacia la guía en lo que acomoda, no en lo que enhebra.
- **El tiempo del amarre:** si pasa de una hora, el amarre se simula cuasiestático (como T14b, pero continuo), que en una plantilla tensa casi no se distingue.
- **Que una pausa con la pose exacta de la ficha se vea como un salto** después del encaje. Por eso el encaje exige 0,3 d y la recta final dura 0,2 s.

**Criterios de aceptación:**
- [x] Ningún cuadro tiene una cuerda atravesando otra (la CCD del motor), y la pose final de cada paso es la de la ficha, con su secuencia declarada.
- [x] Gabriel aprueba la prueba de 10 segundos en movimiento del as de guía y del amarre (la puerta del método de elasthic).

**Dependencias:** T15 y T16. **Tamaño:** L. Es la tarea de más riesgo de la fase. **Sesión:** modelo grande.

**Cómo se hizo T17 (25 de noviembre de 2026; Gabriel aprobó los videos de prueba el mismo día):**
- **Los módulos:**
  - `nudos/animar.py` tiene la guía: alinear, recoger, acomodar, enhebrar, las alturas, los tiempos y `animar_tramo`, que deja cada paso comprobado.
  - `nudos/fisica/atar.py` tiene el modo 3: `seguir`, `encajar`, `recta` y `comprobar`.
  - `nudos/prueba_atar.py` tiene la orden: `python -m nudos prueba-atar [--sin-video | --solo-video]`.
  - `render/blender/escena.py` acepta una cámara y una luz por cuadro, con la misma escena.
  - `Sistema` (`integrador.py`) gana resortes hacia una meta (`resortes`) y un roce viscoso en el paso dinámico (`viscosidad`). `MallaContacto.paso_libre` acepta otra distancia mínima.
- **Los pilotos atados, sin fallas:**
  - El as de guía: 2434 cuadros (40,6 s a 60 por segundo), en 5 minutos con 6 procesos.
  - El amarre: 5623 cuadros (93,7 s), en 23 minutos con 6 procesos. El paso más largo, los ahorcados, tarda 22 minutos.
  - En los dos, cada paso termina a 0,03 d o menos de la ficha antes de la recta, con la secuencia declarada.
  - Ningún cuadro tiene un par a menos de dmin, y de un estado guardado al siguiente ningún par pasa a menos de 0,9 d (abajo).
- **Lo que cambió del diseño, medido:**
  - **Cada cruce se sigue de cuadro a cuadro.** Decidir el encima cuadro por cuadro, por cercanía a los cruces de A y de B, daba vuelta el cruce de la gaza pequeña: aparece lejos de su lugar final y cambiaba de dueño a mitad de camino. Ahora cada cruce guarda el encima de toda su vida (de B si llega al final, de A si está desde el principio, del tramo que más se mueve si no). Un cruce de A que llega a B al revés hace fallar la guía.
  - **Lo que sube, sube de a poco.** Un cruce que aparece se prepara 15 cuadros antes, y uno que desaparece baja en 15 cuadros. La holgura sube y baja en 1,5 d a lo largo de la cuerda, y el levante de la mano tiene rampa al empezar y al terminar. Antes, la guía subía un tramo 1 o 2 d de un cuadro al siguiente y la cuerda saltaba.
  - **Al formar un lazo, la subida no alcanza al tramo de abajo.** En la gaza pequeña, las dos pasadas del cruce nacen a 1,6 d a lo largo de la cuerda; la subida del de encima alcanzaba al de abajo y los dos subían juntos, hasta 8,6 d.
  - **Resortes hacia la guía en toda la cuerda (5 N/d por nodo),** no solo donde acomoda. El diseño los dejaba como plan B; con solo las manos y la memoria, lo que no toca la mano no seguía a la guía.
  - **La mano que da cuerda tira con un resorte fuerte (200 N/d),** no es un nodo fijo. Fija, se trababa contra las vueltas del amarre: la recta de un cuadro al siguiente pasaba a menos de dmin, y la mano esperaba hasta quedarse atrás. La mano del firme sí es fija.
  - **El tramo que sale de la mano mide lo que mide en cada cuadro.** Con el largo de la guía quedaba estirado y el nodo de al lado saltaba.
  - **En una plantilla, la mano no levanta la punta,** porque la empuja contra las vueltas. Va 0,5 d hacia afuera de la madera, salvo donde eso la acerca a menos de 1,1 d de la cuerda que ya está, como entre los dos palos.
  - **Más de un nodo nuevo por cuadro amontonaba la cuerda en la punta hasta doblarla** (el amarre a 30 d/s). La mano va como mucho a 10 d/s, que es menos de un nodo por cuadro. Lo lento son los primeros 10 d de cada paso, a 5 d/s.
  - **Un roce viscoso de 0,2 N·s/d por nodo,** para que nada salte. La cuerda de 8 mm pesa tan poco que, sin él, cualquier tramo que se suelta sale a decenas de diámetros por segundo.
  - **La comprobación entre cuadros va de subpaso en subpaso.** Si la recta de un subpaso acerca dos tramos a menos de 0,9 d (con la cuerda apretada contra otra a 0,001 de dmin, la recta entre dos estados baja unas milésimas), el subpaso se parte en dos, con las metas de las manos a mitad de camino, hasta 4 veces. Así lo que se guarda va en línea recta y libre de un estado al siguiente, y `comprobar` lo verifica sin confiar en el motor. Cruzarse sería llegar a cero.
- **Lo que queda abierto para T18:**
  - **El amarre dura 94 s,** no 40. La mano recoge y vuelve a dar en cada paso los 20 d de cola que la ficha deja sobre la mesa, y no puede ir a más de 10 d/s. Para acortarlo, la mano puede llevar la cola en vez de recogerla, o dar dos nodos por cuadro con otra forma de partir el tramo.
  - **Quedan saltos de un cuadro:**
    - En la gaza pequeña del as de guía, 0,6 d: el lazo se forma apretado y se abre de golpe.
    - En la punta del amarre, de 0,3 a 0,8 d: la mano se zafa de un contacto.
    - En lo demás, menos de 0,32 d por cuadro.
  - **El encuadre:** la toma incluye el firme hasta el borde del encuadre de la ficha, así que en el as de guía el nudo queda chico y a un lado.
  - **El nudo terminado** (el apretado, punto 6 del diseño) todavía no entra en el video.
- **Pruebas:** `tests/test_atar.py` (1 minuto), con el gancho:
  - la punta cruza por encima y por debajo, levantando el tramo, con el cruce del lado declarado;
  - una guía que pide invertir un cruce falla;
  - atar dos veces da lo mismo;
  - `comprobar` ve una cuerda que atraviesa a otra entre dos cuadros que están bien.

**Ramas y commits:** 20939a4 (el diseño) y c803d41 (la animación y `prueba-atar`), en `main`.

**Lo que dejó abierto para T18, en el plan** (hasta el 29 nov; T18 lo resolvió todo: ver «Lo que cambió del diseño, medido» en «Cómo se hizo T18»):

Cerrada el 25 nov: Gabriel aprobó los 10 s de prueba del as de guía y del amarre. El diseño y su «Cómo se hizo» están en el historial. La orden es `python -m nudos prueba-atar`. Lo que dejó abierto para T18:
- **El amarre dura 94 s,** no 40. La mano recoge y vuelve a dar en cada paso los 20 d de cola que la ficha deja sobre la mesa, y no puede ir a más de 10 d/s, que es un nodo por cuadro. Para acortarlo, la mano puede llevar la cola o dar dos nodos por cuadro.
- **Quedan saltos de un cuadro:**
  - 0,6 d en la gaza pequeña del as de guía, porque el lazo nace apretado.
  - De 0,3 a 0,8 d en la punta del amarre, cuando la mano se zafa de un contacto.
- **El encuadre del as de guía** incluye el firme hasta el borde, así que el nudo queda chico y a un lado.
- **Falta el nudo terminado apretado** al final del video (punto 6 del diseño).
- **Una marca oscura chica sobre la mesa** en el video del amarre, sin revisar: puede ser una malla de la escena exportada.

**En la lista de tareas** (hasta el 29 nov):
- [x] T17 Animación entre pasos con el modo «atar» del motor, con el as de guía y el amarre cuadrado de piloto (L) (25 nov)
  - [x] Diseño de los caminos de la mano, aprobado por Gabriel (25 nov)
  - [x] `prueba-atar`: los dos pilotos atados sin fallas y los 10 s en Blender (25 nov)
  - [x] Punto de control: Gabriel aprobó los videos de prueba (25 nov)

#### T20: El aspecto: material, escena, luz y cámara

**T20a, el cuadro final (*hero frame*), con su costo medido (M).** Una orden nueva, `python -m nudos prueba-aspecto`, dibuja en 4K tres tomas: el as de guía a mitad del paso 4, el amarre cuadrado terminado y un primer plano de la trenza. Cada toma va en cuatro aspectos, con Cycles y con EEVEE, y la orden arma `build/aspecto/prueba.pdf` con el tiempo por cuadro y la proyección para los 36 nudos (video largo más reel) contra la meta de 2 semanas, que son unos 4 s por cuadro de 4K en promedio.
- **Aspecto 0:** el de hoy.
- **Aspecto 1, estudio:**
  - La trenza con geometría: 16 hilos, 2 sobre 2, con relieve real en el contorno.
  - Brillo de filamento (anisotropía a lo largo de cada hilo), una pelusa suave (*sheen*) y un poco de variación de color entre hilos.
  - Una mesa de madera que se ve, con textura y cantos, y un fondo curvo de estudio con degradado.
  - Una luz grande de ventana, un contraluz y rebote.
  - Profundidad de campo con el foco en la punta, y viñeta y grano suaves en el compositor.
  - La vista AgX o «Khronos PBR Neutral», la que no lave el azul.
- **Aspecto 2, estudio con la cuerda real:** como el 1, pero con la cuerda de los filtros (negra con trazador amarillo, como en las fotos de T15e) y el chicote con una cinta de color.
- **Aspecto 3, campamento:** la mesa al aire libre, el fondo de árboles desenfocado (el cielo de Blender y un HDRI CC0 de Poly Haven) y sol suave.
- **Los colores de la ficha** (azul, crema, ámbar y remate) quedan en los aspectos 1 y 3.
- **En la misma prueba:**
  - El desenfoque de movimiento, con la velocidad de cada vértice (el atributo `velocity`; si Blender no lo toma bien, un desenfoque vectorial en el compositor).
  - El chicote con una cinta que siempre se ve.

**Cómo se hizo T20a (26 nov):**
- **La orden** `python -m nudos prueba-aspecto` (`nudos/aspecto.py` y `render/blender/aspecto.py`):
  - Saca las tomas del atado guardado de los pilotos (`video.atar` y `video.cuadros_de`) y las guarda en `build/aspecto/tomas.npz`; la segunda vez no hace falta el motor.
  - **Paso 4:** el cuadro más cerca de la mitad del paso con el resaltado entero a la vista, con la cámara del video. (Hoy el resaltado va por índice de nodo y en la mitad del paso queda vacío; lo arregla T21b.)
  - **Amarre:** el último cuadro del video, con una cámara de apertura más baja (1,2 rad desde la vertical) que deja ver el fondo.
  - **Trenza:** el cuello del as de guía terminado, de cerca (7,5 d de alto), con el foco en el centro de sus cruces.
  - **Movimiento:** el cuadro más rápido del paso 4 con un movimiento parejo (la punta a 7,6 d/s, en el acomodar), sin y con desenfoque.
  - Mide cada cuadro con la escena ya en la tarjeta: los «seguidos» cambian solo la malla de la cuerda, como `render/blender/video.py`. Mide también el vertical y el desenfoque, y arma `build/aspecto/prueba.pdf`. `--motores cycles:16,eevee:32` mide con otras muestras, y `--tomas` dibuja solo algunas tomas y deja las demás como estaban.
- **La trenza con geometría** (`nudos/trenza.py` y `malla_trenza` en `nudos/blender.py`):
  - Un anillo cada 0,04 d sobre la Catmull-Rom centrípeta de los nodos (5 por tramo; 10 en el primer plano) y 96 lados (160 en el primer plano).
  - El relieve de los 16 hilos va en el contorno (0,07 d de lo hondo de un surco a lo alto de un hilo), con la sección aplastada de T15g. En el remate, una cinta lisa 0,035 d más gruesa, cerrada en la punta.
  - La trenza sale de la coordenada `s` de cada nodo: hoy, el largo desde el nodo 0; con T21b, σ. El relieve se repite cada π/8 d.
  - Con la misma cantidad de nodos, la misma malla vértice a vértice, que es lo que pide la velocidad del desenfoque.
  - Los atributos `fibra_a` y `fibra_b` dan la dirección de los hilos para el brillo de filamento (la anisotropía de Cycles), y una textura dice qué hilo hay en cada punto.
  - La cuerda real: negra, con dos hilos A vecinos amarillos y la trenza a unos 26° del eje (`mosaico` 2), como en las fotos de T15e.
- **La escena** (`render/blender/aspecto.py`):
  - **Estudio:** una mesa de tablas de 18 d con los cantos biselados sobre un fondo de papel en forma de taza, que se ve igual desde cualquier lado de la mesa. Una ventana grande atrás a la izquierda, un contraluz y un relleno. La madera es toda procedural: anillos, fibras, manchas, juntas y un barniz suave.
  - **Campamento:** el HDRI da la luz y el fondo, girado para que su sol quede atrás a la izquierda de la cámara (el sol de cada HDRI está anotado en `config/recursos.yaml`). En las tomas bajas, lo que ve la cámara se baja unos grados para que entren los árboles; la luz sigue siendo la del HDRI sin bajar. EEVEE saca del HDRI un sol con sombra.
  - **La vista:** AgX con «AgX - Base Contrast», que no lava el azul.
  - **La profundidad de campo:** f/11 de un lente real a la escala de la cuerda de 8 mm (el número f, por 0,008).
  - **Viñeta y grano:** después de Blender, en Python (`vineta_y_grano`), con la semilla del cuadro; en el video irán en `_componer`.
- **El desenfoque de movimiento:** ni Cycles ni EEVEE toman el atributo `velocity` de una malla común (el cuadro sale igual, medido). Funciona con un modificador de Geometry Nodes que corre cada vértice su velocidad por el tiempo de la escena: los dos motores miran la escena al abrir y al cerrar el obturador, y ahí la cuerda ya se movió.
- **Recursos de terceros:** los dos HDRI de Poly Haven (CC0, 57 MB), bajados con permiso de Gabriel, en `recursos/hdri/` de la carpeta de A:. Están fuera de git y en `.git/info/exclude`, registrados con su huella en `config/recursos.yaml`. `nudos/recursos.py` los busca y los comprueba (desde un worktree, con `NUDOS_RECURSOS`).
- **El costo, medido en la RTX 4070** (segundos por cuadro de 4K, el promedio del paso 4 y del amarre; y días para los 36 nudos, con 7200 cuadros de 4K y 3000 del reel cada uno; la meta es 14):

  | Motor | 0 hoy | 1 estudio | 2 cuerda real | 3a Meadow | 3b J&E Gray 02 |
  |---|---|---|---|---|---|
  | Cycles, 64 muestras | 9,9 s, 32 días | 10,3 s, 34 | 10,3 s, 34 | 7,1 s, 24 | 6,6 s, 22 |
  | Cycles, 32 | 7,8 s, 25 (el de T18) | 7,4 s, 24 | 7,1 s, 23 | 4,9 s, 16 | 4,7 s, 15 |
  | Cycles, 16 | | 4,7 s, 15 | 4,6 s, 15 | 3,5 s, 11 | 3,4 s, 11 |
  | EEVEE, 64 | 2,9 s, 10 | 5,8 s, 19 | 5,8 s, 19 | 3,1 s, 10 | 3,0 s, 10 |
  | EEVEE, 32 | | 2,6 s, 9 | 2,6 s, 9 | 1,6 s, 5 | 1,6 s, 5 |
  | EEVEE, 16 | | 1,6 s, 5 | 1,6 s, 5 | 1,1 s, 4 | 1,1 s, 4 |

  - A tamaño real, Cycles con 16 muestras y EEVEE con 16, 32 y 64 se ven casi iguales: el denoiser de Cycles suaviza un poco la trenza, y EEVEE marca más los surcos y no tiene brillo de filamento.
  - El estudio cuesta más que el campamento en los dos motores: las tres luces de área con sombras suaves contra el HDRI.
  - Algunas medidas de una corrida salieron hasta el doble de lentas mientras corría a la vez otro Blender; la tabla es de una corrida con la tarjeta libre, y repite las medidas de la primera.
- **Lo que propuso Claude:** el estudio (1), con EEVEE a 32 muestras: 2,6 s por cuadro de 4K y 9 días para los 36 nudos, con margen para volver a dibujar. Se ve casi igual que Cycles a 64 muestras, que cuesta 4 veces más, y no parpadea, como podría el denoiser de Cycles con pocas muestras. Las fichas siguen en Cycles.

**Lo que eligió Gabriel (26 nov):** la cuerda real en las dos escenas que le gustaron: el estudio (2) para el paso a paso y los errores, y el campamento J&E Gray 02 (3b) para la apertura, la aplicación y el cierre (T22). La prueba de 10 s de T20b va en el estudio. El motor: Cycles con 16 muestras (de 11 a 15 días para los 36, según cuánto sea estudio y cuánto campamento).

**Punto de control:** Gabriel elige el aspecto y el motor de render, con los números a la vista.

**T20b, el aspecto elegido en los videos (M).**
- **`nudos/blender.py`:**
  - La malla de la trenza (o el tubo con desplazamiento, según lo que gane en T20a), con un anillo cada 0,08 d sobre la curva de Catmull-Rom, como en las fichas.
  - La UV, el resaltado, el remate y la cinta van por la coordenada de material σ de cada nodo, que da T21b.
  - El color de cada cuerda sale de la especificación.
- **`render/blender/video.py`:** la escena, los materiales, el foco que sigue la acción, el desenfoque de movimiento, el compositor y la vista de color, con EEVEE o con Cycles.
- **Se quita el modo video viejo** de `render/blender/escena.py`: ya no queda ningún render que lo use.
- **Prueba de 10 s en 4K** del as de guía. Punto de control.

**Cómo se hizo T20b (26 nov):**
- **La escena del video** (`nudos/aspecto.py`, sección «El aspecto de los videos»): `VIDEO` tiene las dos escenas que eligió Gabriel, con la cuerda real; `ESCENA_VIDEO` es la del paso a paso (el estudio; hasta que T22 arme los capítulos, la de todo el video) y `MOTOR_VIDEO`, Cycles con 16 muestras. Los ajustes van en dos partes, la escena y la cuerda (`AJUSTES_ESCENA` y `AJUSTES_CUERDA`), así que el campamento lleva la cuerda real; los de T20a quedan iguales.
- **Lo que se dibuja una vez por video:** la mesa cubre la cuerda de todos los cuadros y el anfitrión (`escenario_video`), y la luz (y el sol del HDRI) se orienta según la cámara del primer cuadro.
- **Lo que cambia en cada cuadro** (`nudos/video.py`, en `dibujar` y `_preparar_malla`, sin tocar la línea de tiempo de T21):
  - La malla de la trenza (`malla_trenza`, un anillo cada 0,04 d sobre la Catmull-Rom), con la velocidad de cada vértice: la de los nodos entre el cuadro anterior y el siguiente, si tienen la misma cantidad de nodos; si no, sin desenfoque en ese cuadro (hasta T21b).
  - El foco, en la punta de la cuerda, con el promedio de medio segundo para que no salte (`focos`).
  - La huella de cada cuadro lleva también el foco, la velocidad, el aspecto y el código de `render/blender/aspecto.py`, `video.py` y `nudos/trenza.py`.
- **`render/blender/video.py`:** arma la escena con las funciones de `render/blender/aspecto.py` (`entorno` y `materiales`) y, en cada cuadro, cambia la malla, la cámara y el foco; el desenfoque, con el modificador de Geometry Nodes, en todos los cuadros.
- **Al armar** (`_componer`): la viñeta y un grano de un píxel, distinto en cada cuadro (`posproceso_video`, unos 0,4 s por cuadro de 4K, en paralelo). `ARMADO` sube a «2».
- **Se quitó el modo video viejo** de `render/blender/escena.py`.
- **Los colores de la ficha pasan a la cuerda del video** (`ESTILO_VIDEO`): el azul, a la cuerda real; la crema de un nudo de dos cuerdas, a una cuerda clara con dos hilos rojos (`real-claro`). Hoy el video arma una sola cuerda por cuadro: el reparto entre dos cuerdas llega con T21b.
- **La prueba de 10 s:** `python -m nudos video <slug> --prueba` dibuja 10 s del medio del paso 4 en 4K, sin audio, en `<slug>-prueba-4k.mp4`. La escena, el foco y la huella de cada cuadro son los del video entero (`dibujar(..., solo=)`), así que el video entero vuelve a usar esos cuadros.
- **Un atasco, arreglado:** la primera prueba se trabó al 41 % mientras otro Blender (un `referencia`) llenaba la memoria de la tarjeta y la máquina estaba muy cargada: Python dejó de guardar los cuadros que Blender terminaba, y Blender se quedó esperando mallas. Ahora el renombre de cada cuadro reintenta (el antivirus puede tener abierto un PNG recién escrito) y, si igual falla, la orden lo dice al momento.
- **Armar sin la tubería:** al armar la prueba, Windows falló con «recursos insuficientes»: cada proceso devolvía 8 cuadros de 4K juntos (unos 200 MB) por la tubería. Ahora cada proceso escribe su cuadro compuesto a un archivo crudo y Python se lo pasa a ffmpeg en orden, con a lo más 2 cuadros por proceso esperando (`EN_VUELO`), así que el disco no se llena aunque ffmpeg vaya más lento.
- **El costo en el video, medido con la prueba:** 585 cuadros de 4K en unos 75 min, 7,7 s por cuadro en promedio, y unos 6 s en los tramos sin otras cosas corriendo en la máquina; T20a medía 4,6 s con la cámara quieta y sin desenfoque. Con 6 s, los 36 nudos (7200 cuadros de 4K y 3000 del reel cada uno) son unos 20 días; con 7,7 s, unos 25. Lo decide Gabriel antes de T19.
- **El motor del video, otra vez (27 nov):** Gabriel quiere los videos a 60 fps y pidió volver a mirar EEVEE.
  - Se dibujaron los mismos 30 cuadros del video (el medio del paso 4 del as de guía, en 4K, con el desenfoque y el foco) con los tres motores. Fue con otra sesión usando todo el procesador:
    - Cycles 16, 11,6 s por cuadro (6 s con la máquina libre);
    - EEVEE 16, 1,9 s;
    - EEVEE 32, 3,3 s.
  - EEVEE casi no se frena con el procesador ocupado: dibuja en la tarjeta, mientras que a Cycles se le suma lo que hace en el procesador en cada cuadro.
  - Se ven distintos en la luz. EEVEE tiene más contraste, la mesa más oscura, sombras más marcadas bajo la cuerda, los surcos de la trenza más nítidos y no tiene el brillo de las fibras. Cycles se ve más suave, con la luz que rebota en la mesa. EEVEE 16 y 32 se ven casi iguales.
  - **Gabriel eligió EEVEE con 32 muestras a 60 fps** (`aspecto.MOTOR_VIDEO`): unos 11 días para los 36 nudos, contra 19 a 25 con Cycles 16. Las fichas siguen en Cycles, y las previas, con EEVEE a 16.
- **Las fichas no cambian:** `referencia` desde `main` (d358b3a) y con el código nuevo, y `comparar`. Los 36 `modelo.json`, iguales byte a byte; las imágenes de los 36 nudos con three.js, iguales (dos nudos salieron con unos píxeles en 1 o 2 niveles al imprimir dos corridas a la vez, e iguales al reimprimirlos); y las de Blender de los cuatro pilotos, iguales. El código de Blender que dibuja las fichas es el mismo para todos los nudos.

**Punto de control de T20b:** Gabriel aprobó la prueba de 10 s en 4K del as de guía (26 nov). Preguntó si la cuerda puede tener un largo fijo y solo cruzarse y moverse, en vez de encogerse o estirarse en cada paso: es el diseño de T21 (abajo), que Gabriel aprobó el 27 nov.

**T20c, las fichas (S, solo si se nota en papel).** La trenza nueva entra a las imágenes de impresión solo si la página de prueba impresa, en color y en gris, se ve mejor (la regla de T7b). Si no, las fichas no cambian. `referencia` y `comparar` muestran qué se movió.

**T20c no se hace:** Gabriel decidió que no hace falta (26 nov). Las fichas quedan como están, con la cuerda de siempre.

**El motor del video, aprobado en movimiento (28 nov):** la prueba de 10 s en 4K del paso 4 con EEVEE 32, lado a lado con la de Cycles 16. Se dibujó a 3,4 s por cuadro con otras dos sesiones corriendo. Al armarla, los 8 procesos que componen los cuadros dejaron la computadora sin memoria (`MemoryError`, y ffmpeg sin cuadros); se armó con 2, y el video ahora usa menos procesos si `NUDOS_PROCESOS` lo pide. Gabriel la aprobó y cerró T20.

**Ramas y commits:** la sesión «el aspecto» (T20a y T20b), a `main`: 8340e50, fbe5fec y 908e130 (T20a), f88f5fb (T20b y T24), 36c7ad1, 87f9e23, 2ed5636 y 23a88ae (T20b) y d3bfa66 (T20c). El motor del video, en la sesión del plan: acf343b (EEVEE 32) y f4746e6 (la prueba y los procesos).

#### T21e: el error, la falla y la aplicación (lo cerrado, 28 y 29 nov)

El diseño (aprobado el 28 nov) y lo que falta siguen en el plan, en T21e, con el apunte para la próxima sesión. Aquí, lo cerrado: el punto de control del diseño, la primera tanda (el as de guía entero), «En la práctica» del as de guía en el árbol y la mesa del amarre cuadrado, y el paso a paso de la eslinga con el largo fijo. La rama de T21e fue `claude/t21e-error-aplicacion-e7b22b`; todo esto entró a `main` el 28 y el 29 nov.

**Lo que decide Gabriel en este punto de control:**
1. El diseño.
2. Los tres campos nuevos de la especificación (formato v1.15): `uso` en el error y en cada uno de `otros`, `cambio` en los de `otros`, y `error.terminado`.
3. La falla del amarre, cuando entre el tallado: con la física si la da y, si no, con el plan B (el giro que se vea en su prueba).
4. Cuándo hace las pruebas con cuerda real del punto 7. Las fotos de la eslinga y la prueba del amarre hacen falta para sus fallas; la del as de guía, antes de que T22b dibuje la suya.

Gabriel aprobó el diseño el 28 nov, con la primera tanda en el as de guía (el amarre espera al tallado).

**Cómo va la primera tanda (28 nov, el as de guía):**
- **El formato v1.15** (`nudos/spec.py`, `docs/formato-spec.md`): `uso` en el error y en cada uno de `otros` (uno de `USOS`) y `cambio` en los de `otros` (uno de `CAMBIOS`). No entran al `modelo.json`. El as de guía lleva `uso: tirar-del-firme`. `error.terminado` entra con la eslinga.
- **El error** (`animar.pose_error`, `animar_error`): la pose del paso 2 con la ficha del error (`pose_con_ficha`: los mismos nodos, el mismo depósito y la bolsa de la gaza grande inflada otra vez sobre la ficha del error). El motor lo ata con la gaza pequeña volteada al revés, en 252 cuadros (4,2 s), sin fallas y sin brincos, picos ni temblores, también al revés, con el largo a ±0,1 %.
- **El terminado con el error** (`pasos_con_error`, `poses_con_error`, `terminar_con_error`): los pasos 3 a 7 con el cruce 1 al revés, construidos como cualquier paso y atados con las mismas maneras que el bien hecho (la mano, la cinta, el barrido, el lazo y la cinta), sin fallas y con el largo a ±0,15 %, en 136 s.
- **El uso** (`nudos/fisica/usar.py`, `animar.falla`):
  - La mano es un resorte hacia su meta que se satura en su fuerza máxima (la energía de Huber): tira con esa fuerza y nada más si la cuerda no la sigue, y la meta no se le adelanta más de 1 d. Con el tope medido al empezar cada subpaso, la mano no pasaba de 4 d/s aunque nada la retuviera.
  - La cuerda casi sin aire (0,003 N·s/d por nodo) y con la amortiguación de Rayleigh. Newton termina en 1·10⁻⁵ N: con 1·10⁻⁶ y tan poca amortiguación, la búsqueda en línea se quedaba partiendo el paso por debajo del redondeo (28 veces más evaluaciones para lo mismo).
  - Termina cuando la mano se detiene 1 s (aguantó), cuando el nudo se deshizo (0,5 s sin cruces) o al final del recorrido de la mano.
  - `tirar-del-firme`: el poste (radio 2,3 d, el que cabe en la gaza de la ficha) en el centro del lazo más grande y la mano en la punta del firme, a 10 d/s y con 20 N como mucho. El bien hecho se aprieta 11,2 d y aguanta con sus 7 cruces (3,3 s). El del error se vuelca, queda corredizo, se le sale el chicote y se deshace: de 7 cruces a 0. Sin fallas de `comprobar`, brincos, picos ni temblores, con el largo a ±0,06 %.
- **El toldo** (`toldo`, `animar.aplicacion`): el nudo apretado con un poste clavado de radio 3,5 d en la gaza y el cabo alargado 40 d, flojo en una comba sobre la tierra. La mano del toldo tira hacia arriba, a 35°, hasta los 30 N: el cabo se tensa, la mano se detiene y la gaza sigue alrededor del poste (7,3 s), sin fallas ni brincos, con el largo a ±0,14 %.
- **Para T22b:** los cuadros van como `Animado` (los de `animar_error` y `terminar_con_error`) o como `Usado`, con la utilería en mallas con nombre (`utileria`, como las de `mallas_anfitrion`) y sus `movimientos` por cuadro; la aplicación dice cuántos nodos se agregan al cabo (`alargado`). La vuelta atrás del error la arma T22b con los mismos cuadros al revés.
- **`prueba-falla`** (`nudos/prueba_falla.py`) y **`tests/test_falla.py`**.
- **Las previas** (`build/falla/as-de-guia/` del worktree): `error.mp4`, `terminar.mp4`, `falla-bien.mp4`, `falla-mal.mp4` y `aplicacion.mp4`, sin fallas de `comprobar`. La cámara encuadra el `encuadre` del error, el nudo terminado o la cuerda a menos de 11 d del poste. **Gabriel aprobó las previas del as de guía el 28 nov.**
- **La suite entera pasa** (986 pruebas, con `-n 4 --dist loadfile`), y con `main` encima (los amarres tallados, la primera parte de T22b y los guiones de los 33), 1069 pruebas en 18 min. La primera tanda entró a `main` el 28 nov.
- **Lo que hay que mirar en la segunda tanda:** el motor no da exactamente lo mismo dos veces en los tramos largos. Dos corridas del terminado con el error parten de las mismas poses y se separan de a poco (3·10⁻⁶ d en el primer cuadro, 1 d al final). En una, el paso 7 no pasa de 140 d/s²; en la otra, la punta del chicote, que lleva la mano, frena de 7,7 a 4,2 d/s en un cuadro, con 388 d/s²: un brinco, apenas sobre el umbral (360).
- **Las fichas no cambian.** `referencia` con el motor y three.js desde un worktree de `main` (5b8a2fb) y desde la rama (bbc296e), el mismo día, una a la vez y con `NUDOS_PROCESOS=3` (las dos primeras veces, la de `main` se cayó por falta de memoria: la máquina estaba llena con los procesos de otras sesiones), y `comparar --reimprimir`:
  - Los 36 `modelo.json`, iguales byte a byte.
  - Las imágenes, iguales en 35 nudos. Tres nudos salieron con unos píxeles distintos; el trípode y la mariposa alpina salen iguales impresos otra vez. El amarre cuadrado sigue con dos imágenes en 1 nivel (`terminado-frente.png`, 29 píxeles, y su copia en gris, 10).
  - Impreso solo otra vez, desde `main` y desde la rama, uno detrás del otro, el amarre sale igual con los dos códigos, y también igual a la primera impresión de `main`. Es la variación conocida del navegador, que con la computadora cargada dibuja unos píxeles distintos.

**«En la práctica», como la pidió Gabriel al ver las previas de T22b (28 nov, por la sesión de T22b):** «en las partes de "En practica" me imaginaba en el as de guía una animación de como se montaba el as de guía en un arbol y se colocaba el toldo, y en el amarre cuadrado, armar una mesa, explicar con una pata y el resto armarlo en camara rápida». Cambia dos escenas del diseño aprobado, y las dos van en la segunda tanda:
- **El as de guía, en un árbol:** se ata alrededor del tronco (la gaza lo rodea) y en el cabo se coloca el toldo. Lo nuevo es atarlo en el aire alrededor del tronco. La gaza de la ficha es para un poste de 3,5 d de radio (unos 25 d de vuelta), y un tronco de 20 cm (25 d de diámetro) pide más de 80 d. Hacen falta poses nuevas, con la gaza alrededor del tronco, y manos que sostengan la cuerda en el aire, porque ya no descansa en la mesa. El toldo es una tela que simula el mismo motor, colgada de la punta del cabo, que se tensa hasta 30 N como hoy. Lo pidió T22b (28 nov): su render dibuja cada cuadro por separado, por lotes, y una tela de Blender depende de los cuadros anteriores; además, el toldo tira del cabo. Va a T22b como `deformables`, `{nombre: {"idx": (m, 3) enteros, "uv": (v, 2), "pos": (cuadros, v, 3) float32}}`, en d y con los mismos cuadros de 60 por segundo que la cuerda. La topología no cambia de un cuadro a otro, y las normales y el material (tela de dos caras) los pone T22b. Va con su diseño, que Gabriel aprueba antes de programarlo.
- **El amarre, armando la mesa:** el amarre de una pata se ve a velocidad normal, con la voz, y los demás en cámara rápida (la cámara rápida, el tiempo de la voz y la cámara los pone T22b en el montaje). El motor ata el amarre una vez, en una junta, y en las demás repite sus cuadros con su transformación rígida, si las juntas son iguales. Los palos llegan a su lugar con sus movimientos. Espera al tallado, como el resto del amarre.
- **Para T22b:** las partes separadas o marcadas en `fases`, al ritmo del motor, y la utilería (el árbol, el toldo y los palos de la mesa) en `utileria` y `movimientos`. T22b dibuja la utilería en el video (`armado` y `render/blender/video.py`), así que T21e no toca el render; si cambia el formato de `Usado` o de `prueba_falla.cargar`, se le avisa. La voz del as de guía decía «La gaza rodea el poste»; Gabriel eligió «La gaza rodea el árbol» (T22b, en `main` desde 0959326; la locución nueva dura 8,8 s, 0,24 s más que la vieja).

**El diseño de «En la práctica» (28 nov; Gabriel lo aprobó ese día, con el as de guía en la cumbrera).** Gabriel pidió empezar la segunda tanda el 28 nov. Las medidas son las de la utilería (T22c, la sesión que abrió T22b; su diseño está en su rama y Gabriel todavía no lo revisa), todas en d, con la tierra en z = 0, la mesa del motor. El reparto, acordado con T22c el 28 nov: el motor fija lo que toca la cuerda (el tronco en la franja del nudo, el toldo con sus ojales, las anclas y los palos de la mesa con sus juntas), y T22c, la forma y el material de lo demás. La corteza no se sale más de 0,3 d del cilindro donde pasa la cuerda.

1. **El as de guía, en el comedor de T22c.**
   - **El lugar:** el árbol A (20 cm, radio 12,5 d) en (−344, 0) y el árbol B (35 cm) en (+344, 0), con la cumbrera entre los dos a z = 237 (1,9 m). El toldo es de 3 × 3 m (375 d de lado) y va en rombo sobre la cumbrera:
     - las esquinas de la cumbrera en (±265, 0, 238,2), cada una con un prusik;
     - las de los lados en (0, ±240, 140): una con su cuerda a un poste de 7 cm en (0, −430) y la otra al árbol C (T22c, 28 nov: con 190 le sobraban 40 cm a la tela y colgaba como una vela; con 240 queda tensa en rombo, con un 1 % de holgura por borde);
     - ocho ojales (las esquinas y el medio de cada borde, a 3,5 d del borde).
   - **En la cumbrera** (la eligió Gabriel el 28 nov; la propuso T22c, porque así se arma un toldo en el campamento): el as de guía ata la cumbrera al árbol A, a 1,9 m, y después se coloca el toldo sobre ella. El motor simula el nudo y el primer tramo de la cumbrera, hasta pasar el prusik de la esquina (unos 130 d); desde ahí sigue la cuerda quieta de T22c, hacia B. Una mano tira de la punta del tramo simulado con la tensión de la cumbrera (unos 100 N), y el nudo la aguanta.
   - **Atarlo alrededor del tronco:** como no se ven manos, el nudo se ata en el aire junto al tronco, sobre un apoyo que no se dibuja: un disco a la altura del nudo, del tamaño del nudo y la gaza, que hace lo que harían las manos que lo sostienen. Lo demás cuelga con su peso. Primero, un paso nuevo: la mano lleva el chicote alrededor del tronco y lo trae de vuelta. Después, los pasos de la ficha con sus mismas maneras de atar (la mano, la cinta, el barrido, el lazo y la cinta).
   - **Las poses:** la de cada paso es la de la ficha con la gaza desviada alrededor del tronco. El cuerpo del nudo queda igual, y la gaza, que fuera del cuerpo no cruza nada, va en dos tramos hasta el tronco y lo rodea a 0,6 d de la corteza (unos 82 d de vuelta). Se remuestrea cada h y se comprueba con la secuencia de la ficha. La cuerda es una sola en toda la escena (largo fijo): la gaza más larga sale del cabo.
   - **El toldo:** una tela que simula el motor (`nudos/fisica/tela.py`, nuevo): una malla del cuadrado de 3 m (unos 30 × 30 vértices, con la uv de 0 a 1 que usa el material de T22c), con resortes de estirar y de doblar, su peso, el suelo y el viento. Se apoya en la cumbrera: contra la cuerda quieta, como un cilindro, y contra el tramo simulado, sin que la cuerda sienta la tela. Las esquinas van pegadas con resortes rígidos: las de la cumbrera, a su prusik (la de −x, al nodo de la cuerda donde va), y las de los lados, a sus cuerdas, llevadas por manos que se detienen en una fuerza máxima.
   - **Cómo sigue:** atado el nudo, la mano tensa la cumbrera. El toldo empieza doblado en el suelo, se coloca (las manos llevan sus esquinas a su lugar) y se tensa. Entonces el apoyo del nudo se va, y la gaza queda contra el tronco y aguanta. Después, unas ráfagas de viento que suben de a poco mueven el toldo y la cuerda, y el nudo sigue aguantando.
   - **Para T22b y T22c:** la cuerda como `Usado`, con `fases` (rodear el tronco, cada paso, tensar la cumbrera, colocar el toldo, tensarlo y el viento). El árbol y el poste van en `utileria`, con los nombres de T22c (`arbol-a`, `poste`…) y un rol que no es «madera»: los árboles van como «arbol» y el poste, como «poste-clavado», porque llevan la corteza de T22c. Desde el 28 nov (8d5ccdd), el render de T22b dibuja todo lo de «madera» como un rollizo pelado gris (lo eligió Gabriel); T22b les pone su material y los suma a los sólidos que aplastan la cuerda (`blender.SOLIDOS`). Los palos de la mesa sí son «madera», como los del amarre. La tela va en `deformables` como `toldo`, con su uv y con `ojales`, los índices de los vértices de cada ojal, de `ojal-0` a `ojal-7`. El foco de cada escena, sus anclas y su carga quedan en `nudos/escenas.py`, sobre los objetos del catálogo de T22c (`nudos/utileria.py`).
   - **Lo acordado con T22c (28 nov):**
     - con los cuadros van cuántos nodos simula el motor y la dirección en que sigue la cuerda (`Aplicacion.hacia`): la cuerda quieta de T22c sale del último nodo con esa dirección y llega a B, recta si está tensa y con una comba chica si no;
     - en B, T22c pone una copia quieta del tensor, o una vuelta con dos cotes mientras no exista;
     - el motor da el índice del nodo del prusik de la esquina en −x. T22c lo pone en cada cuadro sobre la cuerda, alineado con la tangente y a 2/3 de escala (el cordino de 5,3 mm abraza la cuerda de 8 mm). La esquina del toldo sigue ese nodo;
     - el roce de la tierra es el de la madera por ahora: en el comedor, el toldo armado no toca la tierra;
     - la uv de la tela (`fisica/tela.py`): (0, 0) en la esquina del ojal 0, (1, 0) en la del 1, (1, 1) en la del 2 y (0, 1) en la del 3, con u del ojal 0 al 1 y la costura del medio (u = ½) del ojal 4 al 6. Los ojales van a 3,5 d de los bordes (u o v = 0,0093), así que con las esquinas de la tela a ±265 los ojales de la cumbrera quedan a ±260. La tela va de una sola cara y sin grosor: T22c la suaviza y le pone el tejido, el dobladillo, los refuerzos y las arrugas en el sombreado;
     - las manos llevan las esquinas de los lados hacia (0, ±240, 140) y se detienen en su fuerza, así que quedan donde la tela tira con esa fuerza;
     - en la franja del nudo, el tronco es el cilindro del motor (±0,3 d); las tiras de corteza que cuelgan dejan libre desde 45 d abajo hasta 25 d arriba del nudo.
2. **El amarre cuadrado, armando la mesa de T22c.**
   - **La mesa:**
     - todos los palos son de 4 cm, los de la cruz de la ficha (radio 2,5 d);
     - las patas en (±69, ±44), de z = 0 a 102;
     - los travesaños largos a lo largo de x, a z = 87,5, por la cara de fuera (y = ±49);
     - los cortos a lo largo de y, a z = 60, por fuera (x = ±74): más abajo, porque el amarre tallado ocupa de −13,7 a +8,1 d de la pata, y a la misma altura los dos amarres de una pata chocarían;
     - cada junta es la cruz de la ficha con un giro, nunca con un espejo.
   - **Cómo se arma, como en el campamento:** los dos costados (dos patas y un travesaño largo cada uno) se amarran acostados en el suelo, se paran y se unen con los travesaños cortos; encima va el tablero. Acostados, la pata y el travesaño quedan como los palos de la ficha sobre la mesa.
   - **El orden** (con `pata-1` en (−69, −44), `pata-2` en (69, −44), `pata-3` en (−69, 44) y `pata-4` en (69, 44); `travesano-largo-1` en y = −49 y `-2` en y = 49; `travesano-corto-1` en x = −74 y `-2` en x = 74):
     1. `pata-1` con `travesano-largo-1`: la pata explicada, a velocidad normal y con la voz.
     2. `pata-2` con `travesano-largo-1`, y el costado se para.
     3. `pata-3` y `pata-4` con `travesano-largo-2`, y el otro costado se para.
     4. `travesano-corto-1` con `pata-1` y `pata-3`, y `travesano-corto-2` con `pata-2` y `pata-4`.
     5. El tablero (`tablero-1` a `-31`) y la olla, que no mueve nada (la escena de T22a).
   - **La pata explicada:** se ata con el motor como en el video de los pasos (T21d: el largo fijo y el apretado tallado), con los palos largos de la mesa.
   - **El resto, en cámara rápida:** cada palo llega a su lugar con su movimiento (un giro rígido, como si lo trajera una mano), y en cada junta se repite el mismo amarre apretado con su transformación: no se vuelve a calcular. Los costados se paran con un giro rígido de sus palos y sus amarres.
   - **Las juntas, confirmadas con T22c (28 nov):** el primer costado, acostado como la cruz de la ficha y parado con Rx(90°), da su junta con giro 0 (el travesaño por fuera, en −y). El otro costado se para con Rz(π)·Rx(90°), y su travesaño queda en +y sin espejo. Los cortos se atan con la mesa parada, con giro ±π/2 y a z = 60.
   - **Para T22b:** la pata explicada como `Animado`; cada junta del resto, con su matriz por cuadro; y los palos en `utileria` con `movimientos`, con los nombres de T22c. Van en piezas separadas.
   - **Cómo va la mesa (29 nov, `practica.mesa_de_campamento`; Gabriel pidió empezarla después de integrar el árbol):**
     - El motor ata solo la pata explicada, como en el video de los pasos y con la plantilla de los ahorcados apilados (`atar_pata`): 2179 cuadros (36 s), sin fallas, brincos, picos ni temblores, en 13 min. Las otras siete juntas repiten sus cuadros RAPIDO (6) veces más rápido, con la matriz de cada junta de T22c (`utileria.matriz_junta`: solo giros).
     - Para que nada se atraviese, cambian dos cosas del diseño. El segundo costado se ata acostado MESA_LADO_2 (260 d) más allá en x, fuera de la mesa: acostado sobre ella, como el primero, sus patas (102 d) chocaban con el primero, ya parado; se para sobre sus pies y corre a su lugar. Los travesaños cortos suben a su altura (60 d) afuera de la mesa y entran de costado, por debajo de los largos: bajando desde arriba, chocaban con ellos. Las tablas llegan de una pila delante de la mesa (capas de 8, de arriba abajo), por encima de los travesaños largos, y después las ollas y la taza.
     - Gabriel vio la previa el 29 nov: «Me gusta mucho», con un cambio: que los dos amarres del segundo costado se aten a la vez, y también los de cada travesaño corto (el palo que le da estabilidad a la mesa). Ahora es así.
     - Después vio una olla dentro de la pila de tablas (la olla 2 y la taza esperaban en x = −20 y 20, y la pila va de −16 a 16). Ahora esperan a la izquierda de la pila, en el orden en que quedan en la mesa, y la mesa mide en cada cuadro si dos objetos se atraviesan (`choques_de_mesa`: los palos como cápsulas, las ollas como cilindros de fondo plano): ninguno. T22c la dibujó así con su utilería, sin cambiar su código.
     - Gabriel aprobó la previa el 29 nov («I approve it»).
     - **En `main` el 29 nov** (Gabriel: «Yes, merge it»), rebasada sobre el plan más corto y el lector de T22c. La suite entera pasa (1133 pruebas, en 7 min). Las fichas no cambian: ni `construir` ni `animar` importan los módulos que cambian (`practica` y `prueba_falla`), así que los 36 `modelo.json` y la huella del atado del video (T22b) siguen iguales.
     - La escena dura 4789 cuadros (80 s): el amarre explicado, 36 s, y lo demás en cámara rápida (T22b lo acelera en el montaje). La previa dura 62 s (el amarre explicado, al doble).
     - Para T22b y T22c, la pieza `aplicacion` de `prueba-falla amarre-cuadrado`: `X` (los cuadros del amarre en el marco de la ficha) con `visible`; `juntas`, cada una con su nombre, su matriz en cada cuadro de la escena (F, 4, 4) y el cuadro del amarre que muestra (`atado`, −1 si todavía no se ata); `movimientos` (la matriz de cada objeto de `utileria.cocina` sobre su lugar, la identidad al final); `fases` y `cuadros_escena`. En una plantilla, el error y su falla todavía esperan: `prueba-falla` arma la aplicación sola.
     - La previa (`render/blender/previa_mesa.py`): los palos, el tablero, las ollas y el amarre de cada junta, con la cámara de cerca en la pata explicada.
3. **Lo que cuesta.** El as de guía: la gaza desviada y el paso de rodear el tronco (M), el apoyo que se va (S), el tramo de la cumbrera y su prusik (S) y la tela (M: la membrana, el suelo, el viento y el apoyo en la cumbrera son lo nuevo del motor). La mesa, menos (M), porque el amarre explicado es el del video y lo demás son movimientos rígidos. Para el motor, unos 20 min la escena del as de guía y 5 la mesa, sin contar el amarre.
4. **Riesgos.**
   - **Que el nudo se vea flotar mientras se ata.** El apoyo no se dibuja y la cámara va de cerca. Si no convence, T22b acelera el atado, o el nudo se ata fuera de cuadro y se ve desde que se coloca el toldo.
   - **Que la gaza se corra tronco abajo al quitar el apoyo.** Se quita cuando la cuerda ya tira: con la tensión y el roce de la corteza, aguanta.
   - **Que la tela con viento sacuda la cuerda.** El viento sube de a poco, y `calidad` lo mide.
   - **Que las copias de los amarres de la mesa se vean raras paradas.** El amarre se ata acostado, como en la ficha, así que su chicote alargado queda en el plano de los palos. Si al pararse se ve raro, se corta o se mete.
5. **Lo que decidió Gabriel (28 nov):** aprobó el diseño con el as de guía en la cumbrera («Sí, me gusta»), con el dibujo de `revision/t21e/practica-cumbrera.png` (fuera de git). Lo demás va como está escrito: el nudo se ata en el aire, sobre el apoyo que no se ve, y la mesa se arma con los costados acostados en el suelo, en ese orden. Del render de prueba del comedor que hizo la utilería dijo que «la calidad y textura de los árboles y de la lona está muy de baja calidad»; se lo pasé a T22c, que hace su forma y su material.
6. **Cómo va el as de guía en el árbol (28 nov, `nudos/practica.py`; Gabriel eligió empezar por él):**
   - **Las fichas con la gaza alrededor del tronco** (`fichas_arbol`): el cuerpo del nudo es el de cada ficha, y la gaza la deja donde baja de y = −2 y vuelve donde sube de y = −6 (la gaza grande, de y = −5, ya en el chicote): en dos tramos rectos y un arco por detrás del tronco, juntados con la ficha por cúbicas de Hermite. Desde el paso 4 rodea el tronco con el eje a 0,6 d de la corteza (por el camino de la gaza del paso 7). En los pasos 1 a 3 va floja, unos 3 d más afuera, y guarda justo la cuerda de más que en el video del as de guía guarda la bolsa de la gaza grande: inflada como esa bolsa, la gaza se metía en el tronco. La cinta del paso 4 la achica, como a la bolsa. Las secuencias de los siete pasos son las de la ficha, y cada ficha va remuestreada una vez, cada h del video, así que las poses (`poses_video`, con el primer tramo de la cumbrera, 80 d, en el depósito) caen justo en ella: pasan `comprobar_poses`, con el motor y sin él.
   - **El apoyo que no se ve y el mundo** (`Escena`, `Arbol`): las guías se planean en el plano de la ficha, con las mismas maneras de atar del video, y se llevan al mundo girando −90° (el firme hacia el árbol B). El apoyo es una losa de x ±24 y de y −57 a 33 (el nudo, la gaza floja y las colas acostadas); lo que sale de él va sin resorte y cuelga. La mano del firme sostiene su punta quieta (el ancla, 12 d más cerca que derecho): la cuerda que pide el nudo sube de lo que cuelga. Al rodear el tronco con la mano moviéndose hacia el nudo, la empujaba: la punta se adelantaba a la cuerda de al lado, hacía un gancho y estiraba la cuerda un 1,3 %. Al empezar, lo que cuelga va en una catenaria del borde del apoyo al ancla (90 d de hondo; al final, 18).
   - **Rodear el tronco** (`rodear`): la punta empieza donde la gaza llega al tronco y la mano la lleva alrededor y de vuelta al nudo, a 15 d/s, por el camino de la pose del paso 1; la cuerda corre detrás, desde el firme. Llega a la pose (0,024 d).
   - **Tensar la cumbrera, quitar el apoyo y el prusik** (`tensar`, `quitar_apoyo`, `nodo_prusik`): la mano tira de la punta de lo simulado hacia B hasta 100 N; después del toldo se quita el apoyo y la mano aguanta; el prusik va en el nodo más cerca de x = −260 con la cumbrera tensa.
   - **El toldo** (`toldo`, con `fisica/tela.py`): doblado por la diagonal de la cumbrera en la tierra, junto a ella; las manos lo levantan por las puntas del doblez y por la punta del triángulo a 300 d, lo llevan sobre la cumbrera, la mano del ojal 1 pasa su mitad por encima del doblez, bajan las esquinas de la cumbrera a sus prusiks y las de los lados hacia (0, ±240, 140), con 30 N como mucho; ahí las cuerdas de los lados las dejan quietas, y después soplan unas ráfagas de hasta 12 Pa. Con una cumbrera quieta, ningún vértice de la tela pasa a menos de 0,648 d de ella (1121 cuadros, 2,1 s por cuadro con la máquina cargada).
   - **Para T22b y T22c:** la pieza `aplicacion` de `prueba-falla` lleva la cuerda simulada en cada cuadro, sus fases (colgar, rodear el tronco, los pasos 2 a 7, tensar la cumbrera, colocar el toldo, tensar el toldo, quitar el apoyo y el viento), el tronco (`solido`), `prusik`, `nodos`, `hacia` (+x) y el toldo en `deformables` (en el npz, `aplicacion-toldo-pos`; en el json, `idx`, `uv` y `ojales`). `animar.aplicacion` da esta escena para el toldo (`practica.PRACTICAS`).
   - **La previa** (`render/blender/previa_practica.py`, solo para revisar el movimiento): el render del video todavía no dibuja telas, así que esta dibuja la cuerda como un tubo, el toldo, los troncos, el poste y las cuerdas de los lados, con una cámara que corta del nudo al toldo (al pasar de una toma a otra, cruzaba el toldo).
   - **Lo que se encontró con el motor (29 nov):**
     - El paso 4 se ataba mal (el chicote pasaba por la gaza pequeña al revés): en la cinta (`_tramo_largo_punta`), el final de la curva que se achica sumaba el depósito. Sin depósito no cambia nada (las guías de los pasos 4 a 7 del video del as de guía, iguales byte a byte); con el primer tramo de la cumbrera, la guía arrancaba a 45 d de la pose. Arreglado en `animar.py`.
     - Al rodear el tronco, la mano del firme iba hacia el nudo y empujaba la cuerda (un gancho junto a la mano, la cuerda un 1,3 % más larga): ahora se queda quieta en su ancla.
     - Los pasos se atan en un solo tramo del motor (`atar_seguido`): con un acercamiento a la pose entre dos pasos, lo que cuelga quedaba quieto y arrancaba de golpe al empezar el paso siguiente (un brinco al empezar los pasos 3 a 7).
     - Al quitar el apoyo, el uso toma el largo de reposo de la cuerda tensa (`fisica.usar`), así que la cumbrera olvida los 100 N y aguanta con lo que tira el nudo al colgar (15 N); volver a tirarla la estiraba otra vez (un 0,7 % en total). La gaza baja 0,17 d por el tronco y aguanta.
     - El doblez del toldo se apoya en la cumbrera como en un riel (`tela.Riel`): con los cilindros solos, la fila del doblez (un vértice cada 19 d sobre una cuerda de un diámetro) resbalaba por el costado de la cuerda antes de que se tensaran los lados, y la lona quedaba 10 d por debajo de la cumbrera en el medio, atravesada por ella (lo vio T22c al dibujarla). Ahora queda de 0,65 a 0,96 d sobre el eje de la cuerda y centrada a 0,16 d, también con el viento.
   - **Gabriel aprobó la previa el 29 nov** («I like it»), con el doblez del toldo sobre la cumbrera.
   - **En `main` el 29 nov** (Gabriel: «Yes, merge it»), rebasada sobre los cambios de T22b, T22c y los ahorcados. Las fichas no cambian: `construir` no importa ninguno de los módulos que cambian (`animar`, `practica`, `fisica/tela` y `prueba_falla`), así que los 36 `modelo.json` son los mismos. Cambiar `animar.py` cambia la huella del atado del video (T22b): el video vuelve a atar los nudos la próxima vez.
   - **La escena entera (29 nov, con la máquina cargada):** 3549 cuadros (59 s), sin fallas, con el largo a ±0,4 % y sin brincos, picos ni temblores en toda la escena (la aceleración más alta, 224 d/s²; el brinco es 360). Con el acercamiento entre pasos quedaban cinco brincos, uno al empezar cada paso del 3 al 7; atados en un solo tramo, se fueron. El prusik va en el nodo 316 (x = −260,0). Tarda una hora: el atado, 29 min; tensar y quitar el apoyo, 8; el toldo, 25. La previa dura 41 s (el atado, al doble).

**El paso a paso de la eslinga con el largo fijo (28 y 29 nov):**
- **Lo que se midió el 28 nov** (`poses_video` de la eslinga con el motor): 660 nodos y h = 0,1999; el depósito es de 28,8 d en el paso 1, 28,2 en el 2 y 0 en el 3 y el 4, y la cola de más, 16,4 d en el 4. Además de la cola, `comprobar_poses` falla en los pasos 1 a 3: el tramo de la ficha queda a 0,045 d de ella (la ficha se remuestrea corrida, con el depósito, sobre los cantos del tablón, que doblan con radio 0,95) y en el paso 1 salen 12 cruces en vez de 14. Los cruces y la secuencia al terminar cada paso se miran desde arriba, y sobre un anfitrión van en su mapa (`anfitrion._cruces`): hay que medirlos ahí.
- **Lo que se encontró al atarla (28 nov).** El control de `video.atar` no era lo único:
  - **La cuerda no alcanzaba:** sus pasos tienen otro h que el último, y el largo se redondeaba hacia abajo, así que le cortaba 0,045 d a la punta de la ficha en los pasos 1 a 3. Ahora, si redondear corta más de TOL_FICHA, va un nodo más (661). Los demás nudos no cambian: en el as de guía el paso más largo es el último, y sigue con 550 nodos.
  - **Los cruces sobre el tablón van en su mapa** (`_mapa_pose`), como en la ficha: desde arriba, la cuerda que baja por un costado se cruza consigo misma, y el paso 1 tenía 14 cruces y ninguno en el mapa. `comprobar_poses` (con `spec`) y la secuencia al terminar cada paso (`animar_largo`, con `buscar`) los buscan así. Las cuatro poses pasan, y la secuencia de cada una es la declarada.
  - **La cola no necesita apretado:** con el motor, la eslinga no se aprieta (su apretado es el paso 4: `apretado_quieto`), así que los 16,6 d de cola acostada se quedan como están. T22b solo tiene que dejarla pasar en `video.atar` cuando el apretado no se mueve.
  - **Lo grande: el motor no la sabe atar.** Las guías llevan cada nodo en línea recta de una pose a la otra, y sobre el tablón esa recta atraviesa la madera: la cuerda se traba y termina a 1,8, 11,8 y 4,4 d de las poses de los pasos 2, 3 y 4 (el máximo es 0,3), y al acercarse a la pose se atraviesa. Con los arreglos de arriba da lo mismo, y `calidad` cuenta 36 brincos, 7 picos y 14 temblores, con el largo de la cuerda variando un 15 %. Hace falta guiarla por el tablón: los nodos que van sobre él, en su mapa (a lo largo y alrededor), y el seno del paso 4 por encima de la punta. Es trabajo de diseño (L), con corridas del motor de 10 a 30 min por paso.
- **La guía en el mapa del tablón (29 nov, `nudos/guia_mapa.py`; Gabriel pidió empezarla después de integrar la mesa).** `animar_largo` la usa cuando el anfitrión es el tablón; los demás nudos siguen con sus guías, iguales.
  - **Tres partes:** lo que se queda (desde la punta en un paso «firme», desde el firme en uno «punta»), lo que cambia de forma y lo que corre del otro lado (el firme que entra, la cola que sale). En cada cuadro, la cuerda se reparte por la forma desde lo que se queda, así que mide siempre lo mismo, y lo que corre sigue su camino, del de A al de B. Cada paso de la ficha se asienta por su lado, y lo que no cambia queda hasta 0,5 d corrido: hasta 0,6 d se toma por igual (con 0,35, la 2 que baja por detrás en el paso 4 se rehacía en vez de correr).
  - **Lo que cambia pasa por formas clave**, según lo que haga el paso: en el 2, «levantar» (la 1 sube 1,3 d, pasa por encima de la 2 y baja); en el 3, «salir» (la 2 sube, se estira por encima de la 1 y la 3 hasta más allá de la punta, a la altura de la cara de arriba, y baja a la mesa); en el 4, «entrar» (el anillo flojo, 0,6 d más afuera, se forma 1,2 d más allá de la punta con las dos pasadas a lo largo de las caras, entra por ella deslizándose bajo el tablón y se aprieta). Lo que pasa por debajo de otra cuerda no se levanta (la 2 bajo la 1, en el paso 4), ni lo que va bajo el tablón o junto a la mesa.
  - **Cada punto va de una forma clave a la siguiente en el mapa del tablón** (`Tablon.cilindricas`: a lo largo, alrededor y hacia afuera), así que no lo atraviesa; más allá de la punta, en línea recta, abriéndose hacia afuera para no rozar su canto. El camino de cada punto se suaviza en las formas clave (no se para ni da un tirón), la forma de cada cuadro también (donde lo del mapa se junta con lo del aire doblaba 36° en un nodo, y ahí la guía aflojaba sus resortes), y lo que entraría en el tablón sale con un tope blando.
  - **El tiempo:** un solo arranque y un solo frenado por paso; ninguna parte de la forma pasa de 5 d/s, y la cuerda no corre a lo largo de sí misma más rápido que 5 d/s (con 8 de promedio, la cola del paso 4 salía a 22 d/s y frenaba en seco). Los pasos duran 3,6, 8,7 y 5,3 s.
  - **Atada con el motor (29 nov):** los tres pasos sin fallas (al final, a 0,025, 0,015 y 0,013 d de la pose, con la secuencia declarada) y sin brincos, picos ni temblores; el largo, a ±0,14 %, y la cola, a 5 d/s como mucho, sin paradas en seco. El motor tarda 110 s en los tres (el 28 nov, 23 min con fallas). Las fichas no cambian: `construir` no importa `animar` ni `guia_mapa`.
  - **Gabriel aprobó la previa el 29 nov** («I approve it»: la de `prueba_atar`, 24 s), y entró a `main` ese día. Cambia la huella del atado del video (T22b), porque `animar` importa `guia_mapa`; el as de guía y el amarre se atan igual.

#### T22b: El video completo (lo cerrado, 28 y 29 nov)

El diseño de T22b y lo que falta siguen en el plan, en T22, con el apunte para la próxima sesión. Aquí, lo cerrado: la primera parte (con la cámara más quieta, los palos de rollizo y los ahorcados que pidió Gabriel al ver sus previas), el capítulo de errores del as de guía y «En la práctica» del as de guía. Salió del plan el 29 nov, al cerrar la sesión de T22b.

**Cómo se hizo la primera parte de T22b (28 nov).** Todo lo que no espera a T21e: los capítulos sin los errores ni la aplicación, el reel, los subtítulos, los capítulos para YouTube, la pista y el armado por tramos. Rama `claude/amazing-sammet-1fc865`.
- **Los módulos.** `nudos/video.py` no se partió en un paquete, porque la orden de prueba de T21e lo llama. Ganó tres módulos, que llama `video()`:
  - `nudos/montaje.py`: el horario que marca la voz y los planos de cada capítulo, con sus cuadros, su cámara, sus tarjetas, sus locuciones y los eventos del sonido (`montar`, `montar_reel`), los subtítulos (`srt`), la descripción para YouTube (`youtube`) y la calidad del video completo (`calidad`).
  - `nudos/camara.py`: la ruta continua de la cámara.
  - `nudos/armado.py`: Blender por escena, las tarjetas de Edge, la composición, ffmpeg por tramos (`armar`), la pista (`pista`), la copia del visor (`visor`) y la orden de punta a punta (`hacer`).
  - Los videos de T18, solo con los pasos, quedaron en `video.video_pasos()`, y `--prueba` sigue como en T20b.
- **La voz manda el tiempo.** Cada locución se genera como en `prueba-guion`: sin titubeos y con el reconocimiento de voz revisando que diga su texto. Quedan en el caché de la voz. El as de guía tiene 28 (17 del video y 11 del reel), y tres salieron con otra semilla.
  - La tarjeta de cada paso aparece 0,25 s antes de su voz, con el clic, y sale 0,55 s antes de la voz siguiente.
  - El movimiento empieza 0,3 s después de la voz y se estira o se encoge entre 0,75 y 1,35 veces su tiempo del motor para terminar 0,8 s después de ella. Después, 1 s quieto (2 s después del nudo apretado, que va con el último paso).
  - Cada capítulo empieza en el pulso de su canción: el más cercano que no cae antes de que termine la voz anterior.
  - En un capítulo con tarjeta, la voz entra 0,8 s después de ella, la tarjeta de lo que dice no aparece antes de 1,75 s, y el cambio de escena va 0,35 s después de que la tarjeta empieza a abrirse.
- **La cámara** (`camara.py`). Cada cuadro tiene sus metas: el blanco, la distancia (en el logaritmo), el ángulo desde la vertical y el acimut. Las metas se filtran (0,25 s), las sigue un resorte críticamente amortiguado (0,25 s de retraso) y se filtran otra vez (0,15 s), las dos veces en los dos sentidos.
  - **El paso a paso:** dentro de cada paso, de la toma de partida a la de llegada de T18, con el blanco corrido hacia la mano (un 35 %, y un 15 % en una plantilla, donde la mano da vueltas rápido) y un acercamiento del 15 % durante 1,5 s a cada cruce nuevo, cuando la mano pasa junto a él (dos por paso como mucho). En las pausas, el acimut gira 0,6° por segundo, lo girado se queda, y desde 1,2 s de pausa la cámara se aleja hasta un 15 %. 0,7 s antes de que se mueva el paso siguiente, va a su toma.
  - **En una plantilla, el ángulo no da media vuelta:** con `tomas(continuo=60°)`, cada paso elige su ángulo a no más de 60° del anterior. En el amarre, la cámara saltaba hasta 158° de un paso al siguiente: 545 d/s² en el video y 720 en el reel, y ahora 126 y 231.
  - **La revisión:** el plano cenital (24° desde la vertical), cerca del tramo que mira cada cosa (`montaje.region_mira`: el de su segmento o su punto en la cuerda del video, o el de los pasos que llegan a un hito de la plantilla). Para lo que se mira por detrás, el nudo se voltea como una página, levantado para no tocar la mesa (1,4 s). La ✓ va sobre su punto, proyectado con la cámara de cada cuadro (la `ruta` de su tarjeta).
    - **Mientras el nudo se voltea,** la cámara sube con él y se aleja lo que haga falta para que ningún punto de la cuerda le quede a menos de la mitad de su distancia (`montaje.distancia_libre`). En la primera previa, la gaza del as de guía pasaba a 9 d del lente, con la cámara a 24 d, y se veía enorme y borrosa medio segundo. Ahora la cámara va a 32 d y la cuerda queda a 20 d o más.
  - **El campamento:** la apertura gira 17° alrededor del nudo y el cierre se aleja un 4 % por segundo, con la cámara baja (1,2 rad desde la vertical, como la toma baja de T20a) para que se vean los árboles.
    - **En el cierre, el nudo va abajo** (`AREA_CIERRE`), lejos del nombre, que ocupa la izquierda a media altura, y de los elementos de YouTube de la pantalla final, a la derecha. En el reel va entre el nombre y los subtítulos. La cámara gira alrededor del nudo y retrocede por la recta que la une con él (`camara.girar_alrededor` y `camara.retroceder`), así que el nudo no se mueve del cuadro y lo de atrás se abre a su alrededor. Mira desde el lado en que el nudo se ve más grande en esa franja (`montaje._toma_mas_cerca`, cada 22,5°). En la primera previa, con el nudo al centro, el nombre lo tapaba en el cierre y en toda la pantalla final, también en el reel; en la segunda, abajo pero visto de punta, el nudo se veía diminuto.
  - **Más quieta** (Gabriel, 28 nov, al ver las previas: «la cámara se mueve demasiado»): el resorte y el filtro de las metas, de 0,25 a 0,4 s; la deriva de las pausas, de 0,6 a 0,3° por segundo, y su alejamiento, de 15 % a 7 % como mucho; el blanco, corrido hacia la mano un 15 % y no un 35 % (en una plantilla, 7 % y no 15 %); el acercamiento a cada cruce nuevo, de 15 % a 7 %; la apertura gira 17° y no 29°, y el cierre, 6° y no 10°, alejándose un 4 % por segundo y no un 5 %. En el as de guía (`movimiento_camara`, con las voces del caché), la cámara se desplaza en el paso a paso un 4,6 % de su distancia por segundo, y no un 6,9; en la apertura, un 2,1 y no un 3,5; en la revisión, un 11,5 y no un 13,3; y en el cierre, un 5 y no un 6,8. Lo que más la mueve ahora en el paso a paso es el cambio de toma de un paso a otro.
  - **Lo que se arregló al medir:** el resorte arranca como si ya viniera siguiendo su meta, sin tirón al empezar cada capítulo, y la velocidad con que arranca es la mediana de las diferencias de la meta. Con la diferencia de punta a punta, el cambio de toma de los primeros cuadros de la revisión hacía que empezara a 190 d del nudo, con 1693 d/s².
  - **La medida** (`calidad`, con las voces de verdad; antes, la cámara de T18 tenía 14 paradas y quedaba quieta el 16 % del tiempo en el as de guía):

    | | As de guía | Amarre cuadrado |
    |---|---|---|
    | El video | 2:57 | 3:21 |
    | Cámara: paradas y tiempo quieta | 0 y 0 % | 0 y 0 % |
    | Cámara: aceleración máxima | 189 d/s² (al acercarse a lo primero que se revisa) | 127 d/s² |
    | El paso a paso, al tiempo de la voz | 60,6 s | 78,9 s |
    | La cuerda: aceleración p99 y máxima | 113 y 247 d/s² | 145 y 233 d/s² |
    | Brincos, picos y temblores | 0, 0 y 0 | 0, 0 y 0 |
    | Paradas y frenadas en seco de la punta | 13 y 8 | 201 (las curvas, como en T21d) y 2 |
    | El largo de la cuerda | ±0,28 % | ±0,36 % |
    | El reel y su cámara | 45,4 s; 0 paradas | 52 s; 0 paradas |
- **Los cuadros quietos** (lo que necesitas, la seguridad, la pantalla final y los huecos): un render por plano, un poco más grande que el cuadro, que la composición acerca un 6 % (`armado.recorte`). Lo que necesitas termina justo en el primer cuadro del paso a paso: es el mismo render, con el campo de visión más abierto, y un render más abierto y recortado ve lo mismo que la toma. La pantalla final sigue alejándose desde el último cuadro del cierre, un 3 % por segundo.
- **Las tarjetas** las dibuja Edge cuadro por cuadro, con el mismo `tarjetas.js` de la maqueta (`tarjetas.dibujar_video`, con tres o cuatro Edge a la vez). Edge recorta lo que se ve y, aparte, dibuja la forma del vidrio en blanco (`.solo-vidrio`). Pillow desenfoca el cuadro bajo esa forma (22 px de CSS y 1,5 de saturación, como el `backdrop-filter`) y pone la tarjeta encima. `tarjetas.js` ganó la ✓ que sigue su punto y el aviso de imagen pendiente (`pendiente`); la maqueta no cambia.
- **Los huecos,** hasta T21e: los errores van sobre el error quieto de la ficha (`modelo.error`), el paso correcto y el nudo terminado, y la aplicación, sobre el nudo en el campamento. Llevan su tarjeta, su voz y un aviso arriba a la derecha («Pendiente: la animación de cada error y de lo que pasa al usarlo»). T21e los llena con `pose_error`, `animar_error`, `terminar_con_error`, `usar` y `aplicar`, y cada hueco va a durar lo que duren sus cuadros.
- **El reel** (`montar_reel`): el gancho girando en el campamento, el título de cada paso mientras se ata a unas dos veces la velocidad (de 0,55 a 0,75 veces el tiempo del motor), el error y el correcto, la aplicación y el cierre, con los subtítulos de las palabras alineadas, de a cuatro. El nudo va entre el 22 % y el 62 % del alto (`FORMATOS["vertical"]`), y hay una previa vertical (`previa-vertical`, 540 × 960).
  - **Su largo, con las voces de verdad:** los títulos dichos duran de 1,3 a 2,2 s, y con el tiempo del motor entre 0,35 y 0,65 veces los pasos iban casi al triple y el reel del as de guía duraba 39 s. Con 0,55 a 0,75, medio segundo entre pasos, 1 s después del gancho y 2,8 s de cierre, dura 45,4 s el del as de guía y 52 el del amarre.
  - **El fondo del estudio encierra todas las cámaras:** con la gaza grande de los pasos 1 y 2 del as de guía, la cámara del reel quedaba fuera del fondo de papel, y por fuera es negro.
- **El armado por tramos:** cada 10 s se codifican en FFV1 (YUV 4:2:0 BT.709, sin pérdida respecto de lo que ve el codificador final). Un hilo arma cada tramo en cuanto Blender termina sus cuadros y, en 4K, borra los que ya no usa ningún tramo que falte. `NUDOS_CUADROS` pasó a `D:\nudos\cuadros`. Blender dibuja primero los quietos, un lote por escena, y después los que se mueven: un lote por cada tramo seguido de una misma escena (la apertura en el campamento; lo que necesitas, el paso a paso y la revisión en el estudio; el cierre en el campamento).
- **Lo que sale:** el video, el reel, `<slug>.srt` (hasta dos líneas de 42 letras, cortadas en la puntuación, de 1 a 6 s), `<slug>-youtube.txt` (los capítulos, el visor y el nudo que sigue) y, en 4K, la copia del visor solo con el paso a paso, en 1080p a 30 fps, en dos pasadas y de 20 MB o menos (`armado.visor`).
- **La eslinga de andamio no se pudo atar** con el largo fijo, y no se tocó, como pidió la sesión del plan. Su cuerda mide lo que pide el paso 3 (131,8 d, 660 nodos), pero el paso 4 dibuja solo 115,4 d, así que en el último paso sobran 16,4 d de cola después de la punta. El apretado del video parte del apretado de la ficha (578 nodos) y no sabe llevar esa cola (`video.atar` lo rechaza). Gabriel decidió que se arregla en el motor, sin tocar la especificación (28 nov): lo hace T21e en su tanda de la eslinga, y la previa de la eslinga espera ese aviso.
- **Las voces de los dos pilotos** quedaron en el caché: el as de guía, 132 s de voz en el video y 24 en el reel (28 locuciones, tres repetidas), y el amarre, 161 y 28 (29 locuciones). Generarlas tardó 14 y 26 min con la tarjeta compartida.
  - **Un choque, arreglado:** dos corridas a la vez (la previa de un nudo y las voces de otro) revisaban sus locuciones en la misma carpeta y con los mismos nombres (`revision/guion/_oir/oir-<k>.wav`), y una borraba los archivos de la otra. Ahora `prueba_sonido._se_entiende` usa una carpeta propia en cada llamada.
- **La memoria, arreglada:** la primera previa del as de guía se quedó sin memoria a la mitad del estudio, con otras sesiones corriendo la suite y construyendo el amarre trípode. Los grupos de procesos del video (las mallas, la composición, las tarjetas y los dos de `video.py`) arrancaban sin `OPENBLAS_NUM_THREADS=1`, y cada proceso comprometía 1,5 GB al importar numpy: 1528 MB medidos, y 50 MB con el arreglo. Ahora arrancan con `procesos._Contexto()`, como los de construir y `referencia`. La previa volvió a correr desde el cuadro donde quedó.
- **Las fichas no cambian:** con `referencia` desde un worktree de `main` (5b8a2fb) y con el código nuevo, las dos con three.js el mismo día, `comparar` da los 36 nudos iguales.
- **Pruebas:** `tests/test_montaje.py` (la cámara sin paradas y con su retraso, el horario de la voz, el pulso, las frases de la seguridad, los subtítulos, el recorte de los cuadros quietos, el vidrio y la cámara equivalente) y, en `tests/test_tarjetas.py`, la página del video y Edge dibujando las tarjetas con su vidrio y la ✓ que sigue su punto. La suite entera pasa: 1002 pruebas, con las del volteo y del cierre.
- **Las previas del punto de control** (28 nov), en `build/videos/<slug>/` del worktree:
  - El as de guía: el video de 2:57 (24 MB) y el reel de 45 s (8 MB). El amarre: el video de 3:21 (28 MB) y el reel de 52 s (9 MB).
  - En 960 × 540 y 540 × 960 a 30 fps, con EEVEE a 16 muestras y la 4070 compartida con otras sesiones: de 0,6 a 1,4 s por cuadro en el estudio y de 1 a 3,8 s en el campamento. Las tarjetas, de 7 a 15 min por video, con tres o cuatro Edge a la vez.
  - El audio, a −14,3 LUFS (los reels, −14,6 y −14,5) y con el pico en −1,3 dBFS o menos.
  - Al verlas se arreglaron tres cosas: la memoria de los procesos, el volteo de la revisión y el cierre (arriba). Cada arreglo volvió a dibujar solo los cuadros que cambiaron.
- **Al ver la previa del amarre tallado con la cámara quieta** (28 nov), Gabriel pidió dos cosas:
  - **Los palos, de rollizo gris.** En la revisión y en el reel, el palo de arriba parecía transparente cuando corría paralelo a las tablas. Su madera, la de `escena.js` (#c8a27a), tiene el tono cálido de la mesa del estudio y casi su luminancia (contraste 1,01), y las rayas de `material_palo` (anillos centrados en el eje del mundo, que cortan el palo a lo largo) parecían sus juntas. No era la profundidad de campo, el desenfoque de movimiento, el fondo ni el trazado de rayos: con palos rojos o con la mesa gris se veía macizo.
    - Gabriel vio primero tres cafés oscuros (#8a5a36, #6b4429 y #4f3a2b) y no le gustó ninguno. Propuso cambiar la textura y apenas el tono.
    - `material_rollizo` (en `render/blender/aspecto.py`) es un rollizo pelado y mate. Por el costado tiene vetas finas, largas e irregulares, manchas largas, unas grietas y algún nudo de la madera, que se pierde hacia afuera: oscuros del todo y con relieve parecían agujeros. En las puntas tiene los anillos alrededor del centro del palo. Las tablas de la mesa siguen aserradas y barnizadas.
    - Gabriel vio tres tonos con esa madera (el de hoy, uno más claro y uno más gris), pidió seguir por la gama de los grises y eligió el gris oscuro, (146, 140, 130), entre un gris neutro, uno plata y ese.
    - Lo usan los palos y todo anfitrión de madera del video, también la utilería de T21e (`aspecto.PALO` y `"palo_textura": "rollizo"` en los ajustes del estudio y del campamento, que lee `anfitrion`). `test_los_palos_del_video_no_se_confunden_con_la_mesa` comprueba que el palo es menos de la mitad de saturado que la mesa, y `test_blender_dibuja_los_cuadros_del_video` dibuja ahora un palo, así que falla si un nodo del material no existe. Las fichas no cambian, porque las dibuja `render/blender/escena.py`.
  - **Los ahorcados, apilados y por encima del firme.** El primer ahorcado pasaba por debajo del firme del ballestrinque de inicio, y los tres iban en una banda plana, uno junto al otro. Eso viene de la plantilla (el tallado de T15e), así que también está en la ficha. Se arregla en su propia sesión, con el filtro 1, y después se vuelve a dibujar la previa del amarre.
- **La segunda parte: el capítulo de errores con el error atado** (28 nov, el as de guía; Gabriel: «Sí, empieza»):
  - `video.errores(modelo)` ata y guarda en `NUDOS_CUADROS` (`errores.npz` y `.json`, con la huella de las poses, del error y del código del motor) lo que entrega T21e: `animar_error`, `terminar_con_error` y `falla`. Sin error con imagen, en una plantilla o con un `uso` que el motor todavía no arma (`USOS_DEL_MOTOR`), da None y el video deja el hueco. En el as de guía tarda 20 min la primera vez: el error dura 4,2 s; el nudo terminado con el error, 21,4; el uso con el error, 7,4 (se deshace: de 7 cruces a 0), y el bien hecho, 3,3 (aguanta con sus 7). Sin fallas de `comprobar`, y el error parte de la pose del paso 1 (a 2·10⁻⁶ d).
  - Cuatro planos, con un corte entre cada uno (`_horario_errores` y `_cuadros_errores`), y la voz partida por frases (`frases`: el audio y las palabras de cada una, cortados en medio del silencio que las separa):
    1. «error»: el error se ata desde el paso 1 mientras la primera frase lo nombra, y se queda con la ✗. Cuando ella termina, el nudo se termina con el error en cámara rápida (4 s, unas 5 veces, más lenta al empezar y al terminar). La cámara va del `encuadre` del error al del terminado.
    2. «mal»: el uso con el poste, a 1,5 veces. Lo que sigue a la última coma de la segunda frase («y al tirar del firme se deshace») empieza con él.
    3. «correcto»: con la tercera frase, el error vuelve atrás (sus cuadros al revés y al doble: «deshaz la gaza») y se ata el paso correcto, el del paso a paso, que se queda con la ✓.
    4. «bien»: el nudo bien hecho aguanta el mismo uso, con la misma toma que la falla.
  - En el as de guía, el capítulo dura 25,8 s (el diseño decía 24) y el video, 3:02. La cámara de los cuatro planos no se para, y la cuerda no salta más de 0,7 d entre dos cuadros de la previa.
  - La utilería va por plano (`Plano.utileria`): el poste se dibuja solo en la falla y en el bien hecho, con la madera del video. La cuerda se aplasta contra él, la mesa de la escena lo cubre y la huella de esos cuadros lleva su nombre. Lo que encuadra cada parte lleva un margen (2,5 d en el uso): sin él, al tirar del firme, el nudo bien hecho tocaba el borde de arriba.
  - El foley del motor suena también en estos planos, salvo en la cámara rápida, donde queda la música sola.
  - El reel lleva el error (a 1,5 veces, con su frase y la ✗) y, después de un corte, la vuelta atrás y el paso correcto con la ✓.
  - `calidad` mide también estos planos con el error guardado, sin atarlo: la cámara y la cuerda, salvo la cámara rápida.
  - Pruebas en `tests/test_montaje.py`: la voz partida en frases (también la estimada), el horario de las tres frases, la cámara rápida y la cuerda entre dos cuadros de una pieza.
- **«En la práctica» del as de guía, con el árbol y el toldo** (29 nov; Gabriel: «Sí, empieza»), con lo que entregan T21e (`practica.aplicacion`) y T22c (`render/blender/utileria.py`):
  - `video.practica(modelo)` ata y guarda en `NUDOS_CUADROS/<slug>/practica` los cuadros del motor, como los lee la utilería (`utileria.cargar_aplicacion`), con la huella del cierre de `nudos/practica.py`. En el as de guía, 51 min la primera vez y sin fallas: 3549 cuadros de 1303 nodos y el toldo de 961 vértices, con sus 8 ojales. Si la escena del nudo no tiene «En la práctica» con la utilería (`practica.PRACTICAS` y `utileria.LUGAR_DE`), da None y el video deja el hueco.
  - Dos planos, con un corte entre los dos (`_horario_practica` y `_cuadros_practica`):
    1. «atar», con la toma del nudo de la utilería, más cerca (a 68 d y no a 95: el nudo se veía chico). La punta rodea el tronco a 4 veces y los pasos de la ficha van en cámara rápida (6 veces), mientras la primera frase dice para qué sirve. La cumbrera se tensa al doble, y la cámara se abre hacia la toma de la cumbrera en 3,2 s, desde 1,2 s antes de que empiece a tensarse. De golpe, la cámara aceleraba 153 d/s²; así, 71.
    2. «toldo», con la toma del toldo, que se aleja despacio. El toldo se coloca y se tensa (a 2,5 y 1,5 veces), se quita el apoyo y sopla el viento. Lo que sigue a la primera coma de la segunda frase («y aunque el viento tire del cabo») empieza con él.
  - En el as de guía, el capítulo dura 22,8 s (era un hueco de 11,4) y el video, con los errores, 3:14. La cámara no se para. En la previa se dibujaron solo sus 684 cuadros, en 46 min: lo demás salió del caché.
  - Esos cuadros los dibuja `render/blender/utileria.py` de T22c en una sola llamada (`armado._dibujar_practica`): el lugar se arma una vez y en cada cuadro cambian la cuerda, la cumbrera quieta, el toldo con sus ojales y las cuerdas de las esquinas, con la cámara del video. Su huella lleva el código que los dibuja y la de los cuadros del motor. Lo que se prepara va en `NUDOS_CUADROS` y se borra al terminar. En la previa, 2,3 s por cuadro.
- **«En la práctica» del amarre cuadrado, la mesa que se arma** (29 nov; Gabriel: «Sí, sigue»), con la mesa de T21e (`practica.Mesa`, en 7caa2c0) y la utilería de T22c, que ya la dibuja (e0a2a4c):
  - `video.practica` guarda también la mesa, como prueba-falla: los cuadros del amarre de la pata explicada (`X` y `visible`), las 8 juntas (su matriz y el cuadro del amarre que muestra en cada cuadro de la escena), los movimientos de la cocina y los cuadros de la escena. En el amarre, 8 min y sin fallas: 2179 cuadros del amarre y 4789 de la escena.
  - Dos planos, con un corte entre los dos (`_horario_mesa`): «pata», con la toma de cerca de su junta, y el amarre de la pata explicada a 3 veces (el paso a paso ya lo explicó a su velocidad), con la primera frase; y «mesa», con la toma de la mesa, que se aleja despacio, y lo demás en cámara rápida (5 veces sobre la escena, donde las otras juntas ya van 6 veces más rápido): la otra pata, los costados que se paran, los travesaños, el tablero y las ollas, con la segunda frase. En el amarre, 22,8 s; la cámara no se para.
  - **La huella de «En la práctica»** es la del atado más `nudos/practica.py`, la tela, los lugares de la utilería y el diagnóstico (`video.codigo_practica`), y no la del cierre entero de `nudos/practica.py`: por sus importaciones, ese cierre llega al video y al montaje (63 módulos) y a las variables de los recursos y de las entradas, y cada cambio del montaje volvía a atarla (51 min en el as de guía).
  - La previa del amarre con la mesa (29 nov, 3:33, con los ahorcados nuevos): solo se dibujaron sus 685 cuadros nuevos, en 24 min. En ella, Gabriel vio el cambio de luz de la toma de la mesa, que sigue en el plan con su arreglo.

#### T22c: La utilería de «En la práctica», lo hecho hasta el 29 nov (sigue en el plan)

Lo que sigue de T22c (los demás lugares, la repisa, lo que espera a Gabriel y a T22b) y su diseño están en el plan. Aquí va lo cerrado hasta el 29 nov, como estaba en el plan.

**De dónde sale.** Al ver las previas de T22b (28 nov), Gabriel pidió que el as de guía se monte en un árbol y se coloque el toldo, y que el amarre cuadrado arme una mesa, con una pata explicada y el resto en cámara rápida. Preguntó también si no habría que diseñar muchos modelos, como el toldo o el árbol: sí hacen falta, y nadie los tenía asignados. T21e anima la cuerda con su utilería en el motor, donde son sólidos simples, y T22b la monta en el video. Este diseño dice cómo se ve cada objeto de los 9 lugares, cómo se hace, su escala, su forma para el motor y el orden. No hay código: Gabriel lo aprueba antes. La página de prueba de los pilotos está abajo.

**El as de guía: dos maneras de «montarlo en un árbol y colocar el toldo».** Las dos caben en el comedor:
- **(a) La cumbrera (la que propongo):** el as de guía ata la cumbrera al árbol A, y después el toldo se coloca sobre ella y se tensa. Es el orden que dijo Gabriel (primero el nudo en el árbol, después el toldo) y el uso clásico: la cumbrera, con el as de guía en un árbol y el tensor en el otro. A T21e le pide que la tela se apoye en la cuerda.
- **(b) La esquina** (como lo entendió T21e): el as de guía ata al árbol la cuerda de una esquina del toldo, y el toldo se coloca al tensarla, colgado de la punta del cabo. Le pide menos al motor. Con (b), la esquina va a un árbol de 20 cm y la vuelta de escota pasa a la otra esquina.
- En las dos, la gaza rodea un tronco de 20 cm, y la voz cambia «poste» por «árbol».

**La página de prueba de los pilotos** (28 nov), en `revision/utileria/prueba.pdf` del worktree (fuera de git): seis tomas en 1920 × 1080, con EEVEE a 32 muestras y el aspecto del campamento del video.
- **Lo que muestra:** el comedor de lejos (los árboles A y B, la cumbrera y el toldo en rombo sobre ella, con su esquina a un poste), el árbol A de cerca y la esquina del toldo con su ojal; la cocina de lejos (la mesa con sus 8 amarres y la repisa), una junta de la mesa de cerca y la repisa de cerca.
- **Las juntas de la mesa** llevan la copia del amarre cuadrado tallado, del último cuadro de su video, girada a cada junta: se ven como el nudo de verdad.
- **Lo provisional:** va sin descargas, así que la corteza, las ollas, las tazas y el detalle de la tierra están en código. El as de guía en el árbol y las eslingas en la repisa los pone T21e; en la prueba, la cuerda solo da una vuelta al tronco y pasa por debajo de la tabla.
- **El toldo** se relajó una vez con resortes en numpy, empezando como un techo de dos aguas sobre la cumbrera: si empieza por debajo, cuelga como una hamaca.
- **Lo que cuesta:** cada toma tardó un segundo, con la tarjeta libre.
- **El script** (`preparar.py`, `blender_utileria.py` y `pagina.py`) está en `revision/utileria/proto/` y en la carpeta de notas de la sesión. Es un prototipo fuera del repositorio: `prueba-utileria` llega con T22c.

**El comedor otra vez** (28 nov). T21e le mostró a Gabriel la toma del comedor de lejos, y él dijo que «la calidad y textura de los árboles y de la lona está muy de baja calidad». La página «antes y ahora», con las tres tomas del comedor, está en `revision/utileria/v2/prueba.pdf` del worktree (fuera de git; el script, `pagina_comedor.py`, junto al prototipo).
- **Lo que estaba mal:**
  - las esquinas de los lados del toldo estaban a 1,5 m de la cumbrera, y a la tela le sobraban 40 cm: colgaba como una vela;
  - los troncos eran cilindros rectos, con una veta gris estirada y borrosa;
  - la lona era lisa y de un solo color, sin dobladillo ni costuras.
- **Lo que cambió, sin descargas:**
  - las esquinas, a 1,9 m (240 d): la lona queda tensa, en rombo;
  - el tronco, apenas inclinado y curvo, no es redondo y se abre en raíces al pie. En la franja del nudo sigue siendo el cilindro del motor (±0,3 d). Lleva tiras de corteza que cuelgan, lejos del nudo, y otras caídas al pie;
  - la corteza en código, como la del eucalipto blanco: placas de borde roto (crema, gris, gris azulado y pardo claro), el labio de las que se pelan, vetas, motas de líquen, restos de corteza vieja y, abajo, la corteza vieja agrietada;
  - la lona: el dobladillo con sus dos costuras, los refuerzos de las esquinas y de los ojales del medio, la costura del medio, arrugas que salen de cada ojal, los dobleces de cuando estuvo guardada, la cara de arriba gastada, tierra cerca de las esquinas de los lados y la luz que pasa por la tela. La malla es de 31 × 31, como la de T21e, suavizada en el render;
  - los ojales, de latón, con el cañón y una arandela de cada lado.
- **Con las texturas** (28 nov, con permiso de Gabriel): la página es ahora `revision/utileria/v3/prueba.pdf`, con las tres tomas «antes y ahora» y los colores de la lona.
  - **La corteza** es la foto de `bark_bluegum`, un 70 % más clara y menos saturada, para que se parezca a los árboles del fondo. Va en la uv del tronco: u da la vuelta de 0 a 1 (en las caras que cierran el anillo, la columna 0 va con u = 1, sin costura), y v es la altura medida en vueltas. Así cada tronco lleva la foto a su escala (en el de 20 cm, a un tercio). Se toma dos veces, corrida, y se mezcla con un ruido grande, para que no se note que se repite; el relieve va con su mapa de normales y su altura, solo en el sombreado.
  - **La lona** lleva el relieve y la aspereza de `book_pattern`, diez cuadros por lado (cada uno de 30 cm), debajo del relieve en código. A un metro casi no se ve, como en una lona de verdad.
- **Lo que se aprendió:**
  - El tejido de la lona en código, como relieve de 1 mm, hacía moiré de lejos. Va mejor en una textura de imagen, que el render filtra según la distancia (con el filtrado anisótropo en 16).
  - **Para T22b:** en una tela lisa, la penumbra ancha del sol (la sombra de un tronco a 2 m) sale en escalones con las 32 muestras del video. Más rayos y pasos de sombra, el filtro del sol o el «overblur» no lo arreglan, y sin el «jitter» la sombra sale dura y dentada. Con 128 muestras sale lisa, pero el cuadro tarda 2,5 veces más.

**Con las cinco descargas** (28 nov, noche). La página de los pilotos con todo lo que cambió, «antes y ahora» en las seis tomas y los colores de la lona, está en `revision/utileria/v4/prueba.pdf` del worktree (fuera de git; el script, `pagina_pilotos.py`, junto al prototipo).
- **La tierra de cerca** es la foto de `leafy_grass` (un cuadro de 2 m), tomada dos veces (la segunda girada y corrida) y mezclada con un ruido grande.
  - Va dividida por su color medio en lineal (0,32; 0,24; 0,11) y multiplica el color del HDRI proyectado, con un 85 % de contraste: el color lo sigue dando el HDRI y la foto pone el detalle.
  - De lejos, la foto filtrada tiende a su media y el detalle se apaga solo. Su relieve va con el mapa de normales y la altura, y la tierra necesita uv para el mapa de normales.
- **Las matas** son las 21 de `grass_bermuda_01` (de 5 a 15 cm), en una sola malla: unas 3800 matas y 170 000 vértices por lugar, a escala de 0,45 a 0,8, en 1,4 m alrededor de cada foco y más ralas hacia afuera.
  - El glTF trae el color sobre fondo negro y sin canal alfa (Poly Haven da el alfa aparte), así que el alfa sale del mismo color, con el render «Dithered» y con sombras transparentes.
  - Van un 30 % más claras, como el pasto del HDRI al sol.
- **Las ollas** son el modelo `pot_enamel_01`: cuerpo de 18 cm con tapa, peltre café con llamas naranja y blanco por dentro. Se escala a cada olla (su radio entre 11,25 d) y se gira al azar. Las tazas siguen en código.
- **Lo que cuesta:** de uno a dos segundos y medio por cuadro de 1080p con EEVEE a 32 muestras.

**Lo que decidió Gabriel en el punto de control (28 nov):**
1. El diseño: el catálogo, la tierra, las tres maneras de hacer cada objeto y el orden. **Aprobado el 28 nov** («Sí, lo apruebo»), con la página de los pilotos, cuando ya estaba todo cambiado: había pedido «primero terminemos de cambiar todo y luego lo apruebo».
2. El as de guía: **decidido el 28 nov,** la cumbrera (a). T21e lo anotó en su plan (commit 0afeeb7).
3. Los nueve nudos cuya escena pide otra medida que su ficha: **decidido el 28 nov,** la medida de la escena en los nueve, como se propuso («Como lo propusiste está perfecto»).
4. Las descargas de los pilotos: **las cinco, bajadas el 28 nov.**
5. La bandera del asta: **decidido el 28 nov,** la de Costa Rica (la civil, con sus cinco franjas y sin el escudo).
6. La pañoleta del grupo: **la escaneó Gabriel el 28 nov** (`entradas/_utileria/panoleta-431.jpg`, fuera de git).
   - Es roja, con un ribete azul de unos 2 cm y, en la punta de atrás, un cuadro blanco con el emblema bordado del grupo.
   - Los colores del escaneo (sRGB) son el rojo (175, 29, 32), el azul (33, 65, 129) y el blanco.
   - El emblema bordado (la flor de lis azul con el 431) no es el logo del libro (`libro/logo-431.svg`). Cuál va se decide al modelar la pañoleta (en la tienda), y la imagen escaneada no se copia: es entrada.
7. Los colores de las lonas: **los dejó a mi criterio** (28 nov). Se probaron cuatro en el toldo (verde oliva, arena, terracota y azul).
   - Va el toldo **arena** (172, 152, 112), la lona cruda: es el que mejor se lee contra el pasto y los árboles, se ve natural, y la cuerda oscura del video resalta sobre él. La verde oliva se perdía en el pasto, la terracota se veía menos natural y la azul, de plástico.
   - La tienda sigue caqui y la lona de la leña, café.

**La base** (28 nov, noche): el código de la utilería, hecho desde el prototipo.
- **`nudos/utileria.py`** (numpy, sin Blender):
  - el catálogo (`TIPOS`) y sus constructores (`arbol`, `palo`, `poste`, `tabla`, `olla`, `taza` y `ojal`): cada objeto con su nombre, sus datos en d y, si lo toca la cuerda, su forma de choque;
  - las formas de choque como datos (`Choque`: cilindro, revolución, toro, barrido y extrusión), con `Choque.solido(adentro)`, que da el `Solido` del motor metido `adentro` d (el toro y el barrido, con su malla propia), y `Lugar.choques()`, las de un lugar por nombre, para T21e;
  - los lugares de los pilotos (`comedor` y `cocina`), con el foco de sus escenas, dónde van las matas, la toma de referencia que fija el sol del lugar y las tomas de la prueba. La mesa lleva los nombres y el orden de T21e (de `pata-1` a `travesano-corto-2`);
  - el tronco (`Tronco`): en la franja del nudo (±15 d) es justo el cilindro del motor, con el eje vertical por su pie. Fuera de ella vuelven de a poco la inclinación, la curva, lo disparejo y las raíces. Lo usa Blender, y la suite comprueba la franja;
  - el toldo quieto (`toldo`, la relajación en numpy, que con `bincount` tarda 2 s y no 20) y la uv de sus ojales (`uv_ojales`, como los pone T21e);
  - `apretado(slug)`: el nudo apretado de la ficha, construido con el motor y guardado en `build/utileria/apretados/` con una huella de la especificación y del código. El amarre cuadrado tarda unos 2 min la primera vez. El `modelo.json` de `build/` puede ser viejo: el de A: (24 nov) tenía 2314 nodos, y el de hoy, con el tallado, 2169;
  - `preparar(lugar, carpeta)`: comprueba las cinco descargas (`recurso`, que dice de dónde bajar la que falte), hace las mallas de numpy (las cuerdas con la trenza, la lona y las copias) y da el lugar para Blender, con el aspecto del campamento con el sol del lugar (`aspecto_de`).
- **`render/blender/utileria.py`**: `armar(escena, a, lugar, carpeta)` arma el lugar en una escena vacía: el mundo del campamento, la tierra calibrada con `leafy_grass`, los objetos, las cuerdas de utilería, las matas y las hojas. Los palos llevan el `material_rollizo` gris de los palos del video. `main()` dibuja las tomas de la prueba.
- **`python -m nudos prueba-utileria [lugar ...] [--rapido]`** arma la página en `build/utileria/prueba.pdf` (está en CLAUDE.md).
- **Las pruebas** (`tests/test_utileria.py`, 10, en 26 s):
  - el catálogo y los nombres de la mesa;
  - las juntas, solo con giros;
  - el tronco en la franja del nudo;
  - el toldo tenso sobre la cumbrera;
  - los ojales y las formas de choque;
  - con Blender, el comedor armado.
- **Para T22b:** en las escenas del campamento, el video llama `utileria.armar` en vez de `mesa_madera` y `mundo_campamento`, con el aspecto del lugar (su `hdri_giro`), así que el sol queda igual en todas las escenas del lugar. `carpeta` es donde se escribe un momento el cuadro de la calibración.
- **Lo que cuesta:**
  - las mallas, 11 s con la copia ya guardada;
  - en Blender, el comedor se arma en 10 s y la cocina en 4;
  - cada toma de 1080p con EEVEE a 32 muestras, de 1 a 2,5 s.

**El comedor con los cuadros del motor** (29 nov, el primer piloto): el as de guía en el árbol que entregó T21e (3549 cuadros, la pieza «aplicacion» de su `prueba-falla`), dibujado con la utilería.
- **Cómo se arma:**
  - `python -m nudos prueba-utileria --aplicacion <carpeta>` (la de `prueba-falla`, `build/falla/as-de-guia`) dibuja sus ocho cuadros clave en `build/utileria/as-de-guia/prueba.pdf`: el final de rodear el tronco, el paso 4, el nudo atado, la cumbrera tensa, el toldo a medio colocar y tenso, el nudo con el toldo puesto y el viento;
  - el lugar se arma una vez sin lo que mueve el motor (`preparar(..., dinamico=True)`), y Blender (`cuadros`) cambia en cada cuadro la cuerda, la cumbrera quieta, los vértices de la lona (con la cumbrera como pliegue), sus ojales y las cuerdas de sus esquinas.
- **La cumbrera quieta** sigue a la cuerda del motor desde su nodo 0 hasta el árbol B (`tramo_quieto`):
  - empieza 0,4 d adentro de su punta, para que no se vea la unión;
  - mientras se ata el nudo, sigue la dirección de esa punta 6 d, para que no se vea un quiebre donde la sostiene la mano. La punta sube hasta 70°, así que seguirla un tercio del largo levantaba la cuerda en el aire;
  - tensa, va recta, y queda por debajo de la lona;
  - cuelga 25 d mientras se ata y queda tensa (1,5 d) al final de «tensar la cumbrera» (`comba_cumbrera`).
- **Las cuerdas de las esquinas de los lados** salen de los ojales 1 y 3 desde «tensar el toldo».
- **Lo que mostró:**
  - **la lona de T21e no descansaba sobre la cumbrera entre su nodo 0 y B:** con el toldo tenso, la fila de la cumbrera bajaba hasta z = 227, 10 d por debajo de la cuerda, y la cuerda se veía por encima de la tela.
    - La fila del doblez, un vértice cada 19 d, resbalaba por el costado de la cuerda antes de que se tensaran los lados.
    - T21e la apoyó en la cumbrera como en un riel (`tela.Riel`, su commit bba1864): ahora queda de 0,65 a 0,96 d sobre el eje de la cuerda en todo el tramo, y centrada a 0,16 d como mucho, también con el viento.
    - Con la cumbrera quieta recta, la tela queda al menos 0,93 d sobre su eje, y la cuerda ya no se ve;
  - la lona doblada en la tierra queda bien (dos capas a 0,3 d), pero su borde se ve ondulado al suavizarla. Es menor y es del render.
- **Lo que faltaba del comedor del as de guía:** los prusiks de la cumbrera y el tensor en B. La ficha dibuja el prusik sin anfitrión, con las puntas del cordino saliendo 25 diámetros hacia un lado, y el ojal 0 va 1,2 d sobre la cuerda: una copia tiesa atravesaría la lona. Los dos están hechos (abajo).

**El tensor en B y los prusiks** (29 nov). Gabriel decidió dos cosas:
- **B se corre 75 cm:** los árboles quedan a 6,25 m (A en x = −344 y B en x = 437,25).
  - Entre la esquina del toldo (x = 260) y la corteza de B quedaban 50 cm, y el tensor iba a 60 cm del tronco: el nudo quedaba sobre el toldo.
  - T21e no cambia nada, porque esa punta de la cumbrera es de la utilería.
- **Cada prusik va a 25 cm de su esquina, hacia el árbol, y su anillo pasa por el ojal con una presilla de alondra** (no con un mosquetón).
  - A 30 cm, el de A tocaría el as de guía, que termina en x = −304.
  - En el as de guía los dibuja la utilería: la tela de T21e sigue sujeta a su nodo 316.

**El tensor, hecho** (`tensor_en_arbol`, con la toma `comedor-tensor` de cerca):
- Es el apretado de su ficha con el motor, con el fondo del seno que hace de polea a 60 cm del tronco y el firme a la altura de la cumbrera.
- Lo que en la ficha va al poste es el mismo trazado con el radio del árbol:
  - la cuerda baja del nudo, rodea el tronco por detrás y sube por el seno;
  - vuelve a bajar, da vuelta y media al tronco y el chicote cuelga pegado a la corteza (35 d).
- Se corta donde la cuerda de la ficha pasa por y = 7,5 (a esa distancia del poste): baja al poste, sube por el seno, vuelve a bajar y sube el chicote.
- La cumbrera llega derecha a su firme (`punta_tensor`):
  - la cumbrera quieta sigue en el tensor, con una sola malla;
  - con los cuadros del motor, la de cada cuadro llega sin cinta en esa punta, y el tensor va aparte, quieto.
- Las pruebas usan un tensor con la misma forma, sin el motor: construirlo tarda de 1,5 a 7 minutos.

**Los prusiks, hechos** (`prusik_en_cumbrera`, con la toma `comedor-prusik`; en el as de guía, al final de «tensar la cumbrera» y en el último cuadro):
- **El prusik apretado** (`prusik_apretado`):
  - El apretado de su ficha está suelto a propósito, con las vueltas a 9 d para que se lean: a 2/3 mediría 26 cm. Por eso se arma apretado con el mismo trazado:
    - tres vueltas arriba y tres abajo de los tramos, una el espejo de la otra, lado a lado (unos 4 cm);
    - la gaza del lado de los tramos, y los tramos por encima de ella.
  - El cordino es de 5,3 mm (`CORDINO`), claro con hilo rojo (`real-claro`).
- **El anillo,** cerrado con un pescador doble (dos barriles de dos vueltas, cada uno con su punta):
  - cuelga del prusik (24 d) hasta que el ojal llega a la cumbrera;
  - desde ahí, los dos tramos doblan juntos hacia el ojal, como una cinta, y van apoyados en la cumbrera hasta la punta de la tela;
  - pasa por el ojal con una presilla de alondra: la vuelta del anillo baja por el ojal, pasa bajo la tela hasta el borde del lado al que doblan los tramos, lo rodea y vuelve encima;
  - donde va el pescador doble, su tramo se aparta del otro y de la cumbrera.
- **Dónde va:**
  - en el as de guía, el de A va en la cuerda del motor, `PRUSIK_DIST` más allá del nodo 316 de T21e (unos 156 nodos), y el de B, en la cumbrera quieta. La tela de T21e no cambia: su ojal 0 sigue sujeto al nodo 316;
  - en el comedor quieto, los ojales de las esquinas de la cumbrera van sobre ella. La malla quieta, de 12,5 d, los hundía.
- Las pruebas comprueban que el anillo no se atraviesa, ni atraviesa la cumbrera ni el aro del ojal, y que pasa por el agujero.
- **Lo que falta:** en el video, el anillo pasa de colgar a estar en el ojal de un cuadro al otro, cuando el ojal llega a 3 d de la cumbrera. Las escenas del prusik y del pescador doble, que arma el motor, dirán cómo se pasa.

**La mesa con los cuadros del motor** (29 nov, el segundo piloto): la mesa del amarre cuadrado en la cámara rápida, como la entregó T21e (4789 cuadros de la escena, la pieza «aplicacion» de su `prueba-falla` en `build/falla/amarre-cuadrado`). Desde el 29 nov, como lo pidió Gabriel, los dos amarres del segundo costado se atan a la vez, y también los dos de cada travesaño corto (antes eran 5878 cuadros). Los cuadros clave salen de las fases, así que bastó volver a dibujarlos.
- **Lo que trae:**
  - `X`: los cuadros del amarre de la pata explicada en el marco de la ficha (2179), con `visible`, hasta dónde sale la cuerda de la mano;
  - `juntas`: las 8, en el orden de `cocina()`, cada una con su matriz en cada cuadro de la escena y el cuadro de `X` que muestra (−1 antes de atarse);
  - `movimientos`: la matriz de cada palo, tabla, olla y taza sobre su lugar (la identidad al final).
  - Las lee `prueba_falla.cargar`, el lector de T21e, en `main` desde el 29 nov (7caa2c0). `cargar_aplicacion` ya no las lee por su cuenta.
- **Cómo se dibuja** (`prueba-utileria --aplicacion build/falla/amarre-cuadrado`, en `build/utileria/amarre-cuadrado/`):
  - cada objeto se mueve con su matriz desde su lugar. `armar` recuerda los objetos de Blender de cada nombre del catálogo, porque una olla es su cuerpo y su tapa;
  - cada junta muestra su cuadro del amarre, cortado donde sale de la mano con `animar.cuerda_visible` (como en el video, con la cinta solo en la punta de partida hasta que sale entera), con su matriz. La malla de cada cuadro del amarre se arma una sola vez;
  - sin las copias quietas del amarre, que en la escena las da el motor.
- **Los nueve cuadros clave:**
  - de cerca: la pata explicada atándose y atada, y la otra pata en la cámara rápida. Cada toma de cerca dice qué junta mira; si no, miraba la que empezaba a atarse;
  - de lejos: un costado parado, el otro atado acostado 260 d más allá, los dos parados, los travesaños cortos, el tablero que se pone y la mesa armada con las ollas.
- **Lo que falta:** la repisa con sus eslingas, cuando T21e la entregue (en la escena de la mesa, la repisa no se mueve).

#### T23: El sonido: voz, música, diseño sonoro y mezcla

**T23a, la voz (M).**
- **Los candidatos:** primero, una búsqueda corta de los mejores modelos locales en español a la fecha. Hoy son, por ejemplo, Qwen3-TTS (Apache-2.0, enero de 2026, 10 idiomas, clona con 3 s de muestra) y Chatterbox multilingüe (MIT), más los que aparezcan, siempre con una licencia que permita este uso.
- **La instalación:** cada modelo en su propio entorno fuera de A: (piden PyTorch con CUDA y quizá otro Python), llamado como un programa aparte, como Blender.
- **La prueba de escucha a ciegas** (`python -m nudos prueba-voz`):
  - La apertura y dos pasos del as de guía, con 3 o 4 voces latinoamericanas por modelo, y la de Gabriel clonada si da una muestra de 30 s.
  - Todas al mismo volumen, en una página en `revision/voz/` (fuera de git). Gabriel elige.
  - Si ninguna convence, ElevenLabs: Gabriel crea la cuenta y pone `ELEVENLABS_API_KEY`, y el módulo ya lo sabe usar.
- **`nudos/voz.py`:**
  - El proveedor.
  - Un caché por huella (texto, voz, modelo y ajustes): nada se genera dos veces.
  - La pronunciación: «chicote», «ballestrinque», «Paso 4 de 7».
  - El tiempo de cada palabra, con un alineador forzado (los modelos locales no lo dan; ElevenLabs sí), para los subtítulos y la sincronía.

**T23b, la música (M).**
- **El estilo:** folk acústico de campamento, cálido y alegre sin apuro, a unos 100 pulsos por minuto y en tono mayor. Guitarra acústica punteada, bajo suave y percusión liviana (shaker, palmas y un bombo apagado). Un motivo corto en kalimba o glockenspiel es la firma sonora de la serie: abre y cierra cada video.
- **El arreglo cambia en cada capítulo:** constante y despejado bajo la voz en los pasos, más ralo en los errores, más lleno en la aplicación. En el cierre suenan el motivo y el acorde final con el golpe del nudo.
- **Dos candidatas, y Gabriel elige por oído** (`python -m nudos prueba-musica`):
  - **(A) Compuesta en código:** `nudos/musica.py` escribe las notas, los acordes y el arreglo por capítulos, con humanización, y los toca con instrumentos muestreados de licencia libre mediante sfizz o FluidSynth. La sincronía es exacta.
  - **(B) Generada en la tarjeta con ACE-Step 1.5** (MIT, enero de 2026, local) y cortada a compás con librosa (el pulso y los compases).

  Las dos son propias y no tienen licencia de nadie más.
- **Demos de 30 s** sobre la línea de tiempo del as de guía. El punto de control va junto con el de la voz.

**T23c, el diseño sonoro y la mezcla (M).** Parte de los tres efectos que Gabriel aprobó en T18.
- **Estéreo:** cada sonido se ubica según dónde pasa en el cuadro, en una sala chica (reverberación por convolución con una respuesta sintetizada).
- **Un foley más fino, que sale del motor:**
  - El roce sigue la presión de contacto y la velocidad de deslizamiento.
  - Suena un «tac» cuando la cuerda se apoya en la mesa y un crujido al apretar.
  - Soplidos suaves en los movimientos de cámara y en las entradas de tarjeta.
  - Para probar: un tic por cada cruce nuevo, agudo si pasa por encima y grave si pasa por debajo, para reforzar la lectura de los cruces. Gabriel no los quiso al oírlos, y se quitaron.
- **Opcional:** si Gabriel graba 2 o 3 minutos de su cuerda con el celular (rozarla, apretarla, dejarla caer), los granos salen de esa grabación.
- **La mezcla:** la música baja sola cuando habla la voz (*sidechain*). Todo queda a −14 LUFS y −1 dBTP (con pyloudnorm), en estéreo y en AAC de 256 kbps.
- **Las pruebas:**
  - Los golpes caen donde aparecen las tarjetas, con un margen de ±20 ms (con librosa si instala en Python 3.14; si no, con scipy).
  - La sonoridad y el pico.
  - La voz siempre se entiende: mientras hay voz, la música queda 15 dB abajo.

**Cómo se hicieron T23a y T23b (26 nov de 2026):**
- **La búsqueda de voces (26 nov).** Las licencias se comprobaron en la ficha de cada modelo en Hugging Face.
  - **Los candidatos que caben en la RTX 4070, con licencia libre:**
    - Qwen3-TTS 1.7B (Apache-2.0).
    - Chatterbox Multilingual V3, con un ajuste para el español de Latinoamérica (`es-mx-latam`, MIT, junio).
    - VoxCPM2 (Apache-2.0, 30 idiomas, 48 kHz).
    - Ming-3.0-tts 0.5B (MIT, 19 nov). En el test de español de MiniMax pronuncia mal el 1,1 % de las palabras; VoxCPM2, el 1,3 %.
  - **Los descartados:**
    - Fish Audio S2 Pro: licencia de investigación no comercial y 10 GB.
    - Voxtral TTS: CC BY-NC y no clona.
    - FireRedTTS3: 11,7 GB, no cabe, y su versión oficial pide Linux.
    - dots.tts: pronuncia mal el 2,6 % de las palabras en español.
    - OmniVoice: no queda claro si sus pesos son no comerciales.
    - Ming-3.0-tts tiny: 16,8 GB.
  - **Lo que autorizó Gabriel:** de la voz, solo Qwen3-TTS. Tampoco autorizó el alineador forzado (Qwen3-ForcedAligner, 1,7 GB) ni pyloudnorm. Su voz clonada queda para después, si las voces de la prueba no lo convencen. El alineador lo autorizó después, el mismo 26 nov (ver T23c).
- **La instalación (con permiso de cada descarga), en `D:\nudos\ia` (`NUDOS_IA`), fuera de A:.**
  - **Los entornos:** uv 0.13.10 (con el hash verificado), Python 3.12 y torch 2.7.1+cu128, compartido en el caché de uv.
  - **Qwen3-TTS:** `qwen-tts` 0.1.1, con VoiceDesign y Base de 1.7B (8,4 GB).
  - **ACE-Step 1.5:** commit ca1e85f, con su `uv sync`, librosa y `checkpoints/` (9,4 GB).
  - **La música compuesta:**
    - FluidSynth 2.6.3.
    - GeneralUser GS 2.0 (commit 684543d, su licencia permite cualquier uso en música).
    - Siete carpetas del VCSL (CC0, 52 MB): kalimba de Tanzania, glockenspiel, dos shakers, palmas, bombo y cajón.
  - **Cómo se describe:** `nudos/ia.py` dice todo esto, encuentra los entornos y corre los scripts de `sonido/` como a Blender: con `python -I -X utf8`, un trabajo en JSON y `HF_HUB_OFFLINE=1`, así que al correr nada se baja.
  - **Dos tropiezos:**
    - transformers 4.57 consulta la red al cargar el tokenizador si se le da el nombre del repositorio, y por eso el script carga desde la carpeta local.
    - Una descarga de Hugging Face parecía colgada porque Windows no actualiza el tamaño de un archivo abierto.
- **`nudos/voz.py`:**
  - **Los proveedores:**
    - `QwenTTS`: VoiceDesign crea la voz una vez, diciendo `TEXTO_REFERENCIA`, y Base la clona en cada texto, así que suena igual en todo el video.
    - `ElevenLabs`: por su API, con la clave en `ELEVENLABS_API_KEY` y el tiempo de cada letra.
    - `Falso`: para las pruebas.
  - **El caché por huella:** guarda el texto dicho, la voz con la huella de su muestra, el modelo y los ajustes, en `NUDOS_VOZ` (`%LOCALAPPDATA%\nudos\voz`). Las locuciones que faltan se piden juntas, para que Qwen cargue sus modelos una sola vez.
  - **La pronunciación (`para_decir`):** los números y las medidas en letras («1,5 m» → «un metro y medio», «Paso 4 de 7» → «Paso cuatro de siete»), sin comillas ni paréntesis. `PRONUNCIACION` lleva lo que se oiga mal. Cada palabra recuerda cómo se ve, para los subtítulos.
  - **El tiempo de cada palabra:** sin alineador, `estimar_tiempos` empareja las pausas del audio con la puntuación, por programación dinámica, y reparte cada tramo por sílabas. Con el proveedor falso, el error medio es de 18 ms y el máximo de 33. Cada locución dice si sus tiempos son «estimados» o del «proveedor».
- **`nudos/sonoridad.py`** mide como pide UIT-R BS.1770-4 (la ponderación K y las dos compuertas), en vez de pyloudnorm.
  - Un tono de 1 kHz a 0 dBFS da −3,00 LUFS, como pide la norma.
  - También tiene el pico real con sobremuestreo ×4 y un limitador con anticipación.
- **`nudos/musica.py`:** folk de campamento a 100 pulsos por minuto, en sol mayor y en 4/4. Cada capítulo empieza en un pulso, con su propio compás (`en_pulso`).
  - **Candidata A, compuesta en código (`componer`):**
    - La guitarra punteada (Travis), el bajo, el shaker con acento en el contratiempo, las palmas, el bombo apagado y el glockenspiel.
    - El motivo de la serie en kalimba: re, sol, si, la-sol, y la respuesta. En la apertura termina abierto, en re, y en el cierre se resuelve en sol.
    - **El arreglo de cada capítulo:**
      - Los pasos van parejos y sin melodía.
      - La verificación lleva una pregunta de glockenspiel.
      - Los errores van en la menor, sin percusión.
      - La práctica es la más llena, con palmas, bombo y contracanto.
      - En el cierre, el motivo llega al golpe del nudo y ahí suena el acorde final rasgueado, con el bajo y la kalimba.
    - **Cómo suena:**
      - Todo va humanizado con una semilla fija.
      - FluidSynth toca la guitarra y el bajo con GeneralUser GS, por MIDI escrito aquí.
      - Lo demás lo toca el muestreador propio (`Banco`) con las muestras del VCSL.
  - **Lo medido en las muestras:**
    - Los nombres del VCSL van una octava abajo de lo que suena.
    - La kalimba es una mbira y está hasta 60 centésimas fuera de 440 Hz.
    - Por eso `altura()` mide cada muestra y la transposición la corrige: medida otra vez, cada nota queda a menos de una centésima. Cada banco se normaliza y cada instrumento se equilibra por su sonoridad medida (`MEZCLA`).
    - En la demo, los errores quedan 5 LU abajo y el cierre sube con el acorde final.
  - **Candidata B, ACE-Step 1.5 (`armar_ace`):**
    - Genera una pieza por arreglo (abre, pasos, ralo, lleno y cierra), a 100 pulsos por minuto y en sol mayor, en unos 30 s cada una.
    - `sonido/ace_step.py` mide sus pulsos con librosa: de 99,6 a 100,4 por minuto. La pieza de los pasos iba a medio tiempo y librosa daba 49,8; el pulso se corrige al pedido.
    - Cada capítulo toma su pieza desde un compás, con su nivel (`NIVEL_ACE`). El cierre pone el último compás fuerte en el golpe.
- **`nudos/mezcla.py` (el comienzo de T23c):** `bajo_la_voz` baja la música lo justo para quedar 15 dB bajo la voz. Empieza 0,15 s antes de que entre la voz y no sube en pausas de menos de 0,45 s.
- **Las pruebas de escucha:**
  - `python -m nudos prueba-voz` deja en `revision/voz/` cuatro voces (dos hombres y dos mujeres, creadas por descripción y por eso no son de nadie), cada una con la apertura y los pasos 2 y 4 del as de guía, a −20 LUFS y en un orden al azar.
  - **Lo medido:** dicen de 4,8 a 6,2 sílabas por segundo y ninguna termina cortada. La pedida como «hombre joven» salió aguda: 185 Hz de mediana, contra 94 del otro hombre.
  - `python -m nudos prueba-musica` deja en `revision/musica/` las dos candidatas (34 s) y cada una con la voz encima.
  - Las dos pruebas están también en una página privada para el celular: https://claude.ai/artifact/GqEhKz4kp3jCH5QhXruDjk.
- **Lo que eligió Gabriel (26 nov).**
  - **La voz:** la D, «joven» (hombre de unos 25 años, alegre y conversador). Su muestra quedó en el repositorio, en `sonido/voces/joven.wav` (`voz.VOZ`), para que las 36 locuciones la clonen igual aunque se borre el caché.
  - **La música:** la candidata compuesta en código. ACE-Step salió del código; su versión queda en el commit b4583a0. Su entorno se borró el mismo día, a pedido de Gabriel (ver T23c).
  - **El motivo:** no le gustó el «tuc tuc tuc» de la apertura y el cierre. Era la kalimba del VCSL, una mbira de sonido seco, lo único que suena solo en esos dos capítulos. `prueba-musica` lo pone en glockenspiel, celesta, caja de música y vibráfono, para que elija.
  - **Más canciones:** pidió varias, parecidas a la elegida y distintas entre sí, una por familia o cinco repartidas al azar.
- **Las cinco canciones (26 nov).** `musica.py` pasó a componer cualquier `Cancion`.
  - **Lo que tiene cada una:** tono, pulso, compás, guitarra de acero o de nailon y cómo se toca, bajo, percusión, el instrumento de la pregunta y el del contracanto, y la progresión de cada capítulo en grados.
  - **Las voces de la guitarra** salen de cada acorde, con la menor distancia a las anteriores.
  - **El motivo** es el mismo en todas, transportado a su tono, y cabe en el rango de cada instrumento.
  - **Las canciones:**
    - **Fogata:** sol, 100, Travis de acero, shaker y palmas; es la elegida.
    - **Sendero:** re, 104, arpegio rodado, bajo sincopado, cajón y banjo en la práctica, con un acorde prestado (bVII).
    - **Rocío:** do, 92, un vals en 3/4 de nailon, con vibráfono y marimba.
    - **Lumbre:** la, 96, rasgueo suave de acero, shaker grande y vibráfono.
    - **Amanecer:** fa, 94, nailon a medio tiempo, cajón muy suave, marimba y glockenspiel.
  - **Por qué cinco y no una por familia:** «De sujeción» tiene 14 nudos y «De acortamiento», uno.
  - **El reparto** está en `config/musica.yaml`: al azar con la semilla 431, 8, 7, 7, 7 y 7 nudos por canción, alternando dentro de cada familia, con el as de guía en «fogata». Se puede cambiar a mano. `cancion_de(slug)` la da, y un nudo que no esté ahí toma una fija por su nombre. T22 llama a `musica(capitulos, golpe, slug=...)`.
  - **Lo medido en las demos:** en las cinco, los errores quedan de 3 a 6 LU abajo y la práctica y el cierre, arriba.
- **Pruebas rápidas:**
  - `tests/test_voz.py`: los números, la pronunciación, las sílabas, el caché, los tiempos estimados contra los reales, ElevenLabs con una API falsa, Qwen con el script falso y la voz elegida en el repositorio.
  - `tests/test_musica.py`, además: los grados y las voces de la guitarra en los doce tonos, que las cinco canciones sean distintas y compartan el motivo, el vals en tres y el reparto de los 36 nudos.
  - `tests/test_musica.py`:
    - La sonoridad contra la norma, el pico real y el limitador.
    - El pulso, que los compases caigan en los capítulos, que la semilla repita y que el arreglo cambie en cada capítulo.
    - El MIDI, la altura medida, la música con instrumentos sintéticos y los 15 dB bajo la voz.
  - Ninguna usa red, tarjeta ni bancos.

**Cómo se hizo T23c (26 nov de 2026):**
- **Lo que decidió Gabriel antes de empezar (26 nov).**
  - **El motivo:** la celesta (`musica.MOTIVO = "gm:8"`). Odió que las otras opciones empezaran el video como campanas.
  - **ACE-Step:** que se borre. Se borraron `D:\nudos\ia\ace-step` (15,6 GB, con sus modelos y su entorno), su entrada vacía en `hf/` y 150 MB de paquetes del caché de uv que solo usaba él.
  - **El alineador:** que se baje.
- **El alineador forzado (cierra lo que faltaba de T23a).**
  - **La instalación:** Qwen3-ForcedAligner-0.6B (Apache-2.0, 1,7 GB, revisión c7cbfc2, con el SHA-256 comparado con el de Hugging Face). Va en su propio entorno, `qwen-asr` (qwen-asr 0.0.6, que fija transformers 4.57.6, y la voz fija la 4.57.3). Bajó 60 MB de paquetes nuevos; torch salió del caché de uv.
  - **Un tropiezo:** en Windows sin modo de desarrollador, Hugging Face copia los archivos en vez de enlazarlos. Con varias descargas a la vez intentó un enlace igual y falló, así que se bajó con `max_workers=1`.
  - **Cómo se usa:** `sonido/alinear.py` lo corre, y `voz.QwenAlineador` le manda en una sola llamada todo lo que falta alinear. Carga en 6 s y alinea cada locución en un instante.
  - **Lo que da:** los tiempos van en pasos de 80 ms, y a veces la última palabra queda sin duración, pegada al final. Esa palabra comparte el tramo de su vecina, repartido por sílabas (`palabras_alineadas`). En las tres locuciones de la voz D, difiere de la estimación entre 46 y 66 ms de media.
  - **Si no está, falla o no calza:** quedan los tiempos estimados. Una locución del caché con tiempos estimados se alinea en cuanto hay alineador, sin volver a generarla.
- **`nudos/foley.py`: qué suena, cuándo y dónde.** Cada sonido es un `Sonido`: su audio mono ya a su nivel (`NIVELES`), cuándo empieza, su bus y dónde se ve, con una x de −1 a 1 que puede moverse muestra a muestra. La x sale de proyectar con la cámara de cada cuadro, como `video.toma`.
  - **El roce** (`medir`): por cuadro y por canal (cuerda, anfitrión y mesa), la rapidez de deslizamiento por el largo que roza da cuántos granos suenan. La presión da su fuerza: sale de cuánto se acercan los ejes, como empuja el contacto IPC del motor. Cada canal suena donde está lo que roza.
  - **El «tac»:** cuando un tramo cae sobre la mesa a más de 1,5 d/s, más fuerte cuanto más rápido y más largo. En el as de guía suena 4 veces.
  - **El crujido:** granos graves y resonantes mientras se aprieta, según la presión al cuadrado por el deslizamiento de la cuerda contra sí misma o contra el anfitrión. En el as de guía, al apretar mide 29 de mediana, contra 0,4 en el resto del video.
  - **Los soplidos:** de ruido que se funde entre siete bandas, para que el color siga la rapidez sin filtros que cambien en cada muestra.
    - En la cámara: cuando la imagen se mueve rápido, va de un lado al otro como se mueve. Uno en el as de guía y cinco en el amarre.
    - En cada tarjeta: sube hasta que la tarjeta aparece.
  - **El clic y el golpe** son los de T18. El clic suena justo cuando aparece la tarjeta.
  - **Los tics de los cruces, que se probaron y se quitaron:** sonaba uno por cada cruce nuevo visto desde arriba, como los del libro, que durara 3 cuadros: agudo (1,75 kHz) si la parte que se mueve pasaba por encima y grave (620 Hz) si pasaba por debajo.
    - En el as de guía salían 7. En el amarre cuadrado, 42 en 48 s, porque la cuerda da vueltas a los palos, así que no iban en los nudos con anfitrión.
    - Gabriel oyó la prueba y no los quiso (26 nov): salieron del código y de la prueba. Buscar los cruces era lo más lento de la pista.
  - **De dónde salen:** `del_motor(cuadros, fps, h, mallas)`, `de_la_camara(cuadros, fps)` y `de_eventos(eventos)`. `eventos_de_cuadros` saca las tarjetas y el golpe de los cuadros de hoy.
- **`nudos/mezcla.py`: la pista.** `pista(duracion, capitulos=, golpe=, slug=, dichos=, eventos=, sonidos=)` es lo que usa T22.
  - **La voz:** cada locución a −16 LUFS, medida como suena en el centro del estéreo, casi seca.
  - **La música:** la canción del nudo para esos capítulos, sola a −22 LUFS.
  - **Bajo la voz (`ganancia_bajo_voz`):** en cada frase, la música baja lo justo para que su sonoridad de corto plazo (0,4 s) quede 15 dB y 1 de margen bajo la de esa frase. Antes bajaba una cantidad fija para todo el video. La bajada empieza 0,15 s antes, y las rampas de 0,2 s van por fuera de la frase, sin saltos.
  - **Los efectos y el foley:** cada uno donde se ve (con potencia constante y el estéreo a 0,8), en una sala chica sintetizada de 0,35 s.
  - **El máster:** −14 LUFS con `sonoridad.py` y el pico real a −1,5 dBTP, con una vuelta más si el limitador le quita sonoridad, y el ruido a −80 dB que necesita el AAC. El pico va medio dB más abajo de lo que pide el plan porque el AAC lo sube: con −1 en el máster, el as de guía quedaba justo en −1,0 ya en AAC.
  - **El video:** `pegar()` lo pone en AAC estéreo de 256 kbps, sin tocar la imagen.
  - **Los cuadros de hoy:** `pista_de_cuadros` arma todo desde los cuadros de T18.
- **La prueba (`python -m nudos prueba-mezcla`).** Deja en `revision/sonido/` la previa de los dos pilotos, el as de guía y el amarre cuadrado, con la pista pegada. Lleva su canción y la voz de los pasos 2 y 4 donde aparecen sus tarjetas. La página privada de escucha la tiene también.
  - **Lo medido:**
    - Los tres videos quedan a −14,2 LUFS y −1,6 dBTP; ya en AAC, a −14,3 y −1,5.
    - La voz queda de 19 a 21 dB sobre la música en cada frase.
    - En el as de guía suenan 7 tarjetas, el golpe, 4 tacs, el crujido y un soplido de cámara.
    - En el amarre cuadrado suenan también el crujido, contra los palos, y 5 soplidos de cámara.
    - La pista de 45 s se arma en unos 5 s.
  - **Los niveles de `foley.NIVELES` se midieron, no se oyeron.** Con la música, el roce de T18 quedaba unos 17 dB bajo ella, así que subió 5 dB.
  - **Un tropiezo:** en el worktree no hay `build/videos`, así que la prueba empezó a dibujar la previa. `NUDOS_VIDEOS` apunta a las de A:.
- **Las pruebas (`tests/test_mezcla.py`, 11, sin red ni tarjeta):**
  - La pista a −14 LUFS y bajo −1,5 dBTP, y bajo −1 ya en AAC.
  - La música por lo menos 15 dB bajo cada frase, y de vuelta entre frases.
  - El clic de cada tarjeta a ±20 ms de cuando aparece, medido en la mezcla entre 2 y 6 kHz con un filtro sin desfase.
  - Cada cosa del lado donde se ve, y la sala chica.
  - El AAC estéreo de 256 kbps.
  - El roce según la rapidez y la presión, y solo cuando algo se desliza.
  - El tac al caer, y nada al bajar lento.
  - El soplido cuando la cámara se mueve, y del lado hacia donde va la imagen.
  - Los eventos de los cuadros de hoy.
  - En `tests/test_voz.py`, además: las palabras alineadas con sus trozos, el alineador que pone los tiempos sin volver a generar, y Qwen alineando en su entorno con el script falso.

**La prueba con la voz de Gabriel (26 nov de 2026; falta que la oiga):**
- **Lo que pidió (26 nov):** sin tics (ver T23c), y probar con su voz. Grabó con el celular la ficha de seis nudos: el nombre, los usos, los materiales, la verificación, las precauciones y las alternativas, de 80 a 101 s cada una.
- **Las grabaciones:** AAC a 48 kHz, en mono (el canal derecho es el izquierdo a la mitad), con unos 31 dB entre la voz y el ruido de fondo y sin recortes. Leyó con algunos tropiezos («no se cierra ni se, ni se corre»). Quedan fuera de git.
- **El reconocimiento de voz:** Qwen3-ASR-1.7B (Apache-2.0, 4,7 GB, revisión 7278e1e, con el SHA-256 comparado con el de Hugging Face), en el entorno `qwen-asr`, sin paquetes nuevos.
  - `sonido/transcribir.py` escribe el texto, en unos 25 s por grabación. Después el alineador pone cada palabra en el tiempo, y `voz.transcribir()` guarda las dos cosas en el caché por la huella del audio.
  - Aun con un contexto de nombres de nudos, escribe «gasa» por «gaza» (con seseo suenan igual), «arcaos» por «ahorcados» y «abug mil diez» por ABOK 1010. Para los subtítulos de su voz grabada convendría alinear el texto de la ficha con su audio, no el del reconocimiento.
  - **Un tropiezo:** otra sesión dibujaba en Blender la prueba de T20b. La primera transcripción, con el reconocimiento y el alineador juntos en la tarjeta, frenó ese render 11 minutos, y se detuvo. Ahora van por separado: junto a los 4,4 GB del render cabe cada uno, y el render siguió a un cuadro cada 6 s.
- **`voz.limpiar()`:** un pasa altos de 70 Hz y una compuerta espectral suave, que baja el ruido de fondo hasta 12 dB sin tocar la voz. En el as de guía, el ruido bajó 8 dB y la voz quedó igual.
- **La muestra para clonar (`voz.tramos_limpios`):** el mejor tramo de 8 a 14 s entre pausas, sin muletillas ni palabras repetidas a menos de tres, que diga palabra por palabra un pedazo de la especificación de su nudo.
  - Sin esa última condición se colaba un tropiezo que no repite palabras («de distinto todo grosor»), y el texto de la muestra no habría sido lo que se oye.
  - Salió la de los materiales del pescador (10 s).
- **La voz clonada (`Voz(referencia=..., limpiar=True)`):** Qwen3-TTS Base la clona como a la D.
  - El clon copiaba el ruido de fondo de la muestra: de 23 a 42 dB entre la voz y los silencios, contra 52 a 67 de la D. Con `limpiar`, cada locución pasa por `limpiar()` y queda en 52 a 55.
  - Su tono: unos 106 Hz de mediana, cerca de los 117 de las grabaciones; la muestra la leyó más grave. La D anda por los 200 Hz.
  - Dice 6,0 sílabas por segundo; Gabriel lee a entre 4,8 y 5,5.
- **La prueba (`python -m nudos prueba-voz-propia <carpeta>`)** deja en `revision/voz-propia/`:
  - la muestra;
  - una frase del ballestrinque y otra del ocho, grabadas, clonadas y en la voz D;
  - los textos de `prueba-voz` en las dos voces;
  - su lectura del as de guía con la canción, con la voz 19 dB sobre la música;
  - la previa del as de guía con los pasos 2 y 4 en cada voz.
  Los seis archivos clave se le mandaron al celular. Su voz no va a la página privada de escucha si él no lo pide.
- **Las pruebas (`tests/test_voz.py`, sin red ni tarjeta):**
  - La limpieza baja el ruido y deja la voz.
  - Cualquier formato se lee con ffmpeg.
  - Los tramos limpios esquivan los tropiezos y, con la ficha, lo que no la dice.
  - El recorte, y la transcripción con los modelos falsos y desde el caché.
  - Una voz que se limpia cambia su huella, y las de antes no.
  - El nudo de cada grabación sale de su nombre.

**La voz clonada como de estudio (27 nov de 2026; falta que Gabriel la oiga):**
- **Lo que pidió:** le gustan las dos voces y prefiere su voz clonada, pero quiere que suene como de estudio, sin volver a grabar si se puede.
- **Lo que hacía falta:** el clon copia cómo suena la muestra. La de su celular tiene el eco del cuarto: la caída al final de las frases equivale a un T60 de unos 1,1 s en la grabación y en el clon, contra 0,6 s en la voz D. Además, Qwen3-TTS genera a 24 kHz, así que nada pasa de 12 kHz.
- **Por cómo vienen, parecen del DJI Mic Mini en modo Ms** (mono con pista de seguridad): el canal derecho es justo el izquierdo a −6 dB. El izquierdo rozaba 0 dBFS, y la grabadora del celular las guardó en AAC de 130 kbps.
- **La búsqueda:** Sidon v0.1 (laboratorio Saruwatari de la Universidad de Tokio, MIT; el artículo es de septiembre de 2025 y los pesos de diciembre) rehace la voz con un w2v-BERT 2.0 afinado y un vocoder, a 48 kHz. Según su artículo, restaura tan bien como Miipher, el restaurador interno de Google, y funciona en decenas de idiomas. VoiceRestore (MIT) pesaba más (1,2 GB por punto de control, con BigVGAN aparte). DBP-Net y VoiceBridge quedaron sin probar.
- **La instalación (con permiso de Gabriel):** de `sarulab-speech/sidon-v0.1` solo los dos archivos para la tarjeta (1,0 GB, TorchScript, con el SHA-256 comparado), más la configuración del preprocesador de `facebook/w2v-bert-2.0`. Corre en el entorno `qwen-asr`, sin paquetes nuevos. `sonido/restaurar.py` sigue la demo oficial: unos 10 s de voz en menos de 4 s.
- **Lo medido en la muestra** (con pocas pausas para medir la cola): entre la voz y los silencios pasó de 42 a 54 dB, y la cola de eco de 1,8 a 0,6 s, como la voz D. Los agudos de 4 a 20 kHz subieron unos 5 dB, y el tono no cambió (104 Hz contra 105). En los espectrogramas, el fondo queda limpio entre palabras y los armónicos, más nítidos.
- **La cadena de estudio:** la muestra pasa por Sidon, Qwen3-TTS clona la voz desde ella y cada locución vuelve a pasar por Sidon (`Voz(restaurar=True)`), que le devuelve los agudos hasta 20 kHz. Todas las locuciones de un pedido van juntas a Sidon, y la huella de las voces de antes no cambia.
- **La prueba (`prueba-voz-propia`)** suma la muestra con Sidon, su grabación con Sidon en las dos frases y en la lectura con la música, y la voz clonada de estudio en los textos y en el video.
- **Las pruebas:** `restaurar()` con un Sidon falso (y desde el caché), y una voz de estudio que pasa por Sidon en una sola llamada.
- **La muestra nueva (27 nov):** Gabriel volvió a grabar con el DJI en Audacity, en WAV de 24 bits a 48 kHz, la ficha del ballestrinque y la del nudo simple.
  - **Contra las del celular:** la voz queda 57 dB sobre el silencio (antes, 40), la cola de eco baja de 1,1–1,4 s a 0,4–0,65 s y hay unos 5 dB más de agudos.
  - **Quedaron bajas:** −39 LUFS, con picos en −20 dBFS. En 24 bits no pierden nada, pero para grabar más conviene que los picos lleguen a unos −10 dBFS.
  - **La muestra** salió del nudo simple (9 s). La voz clonada desde ella queda seca y limpia; con Sidon, además, llega a 20 kHz.
  - **Para que la muestra se compare con la ficha,** cada archivo lleva el nombre de su nudo (`ballestrinque.wav`, `nudo simple.wav`).
- **Lo que eligió Gabriel (27 nov):** su voz clonada de estudio desde la muestra del DJI es la de los videos (`voz.VOZ`); la D queda como `voz.VOZ_D`.
  - **La muestra va fuera de git,** en `entradas/_voz/gabriel-estudio.wav`, con sus grabaciones y un LEEME, porque el repositorio es público y con ella cualquiera podría clonar su voz. `Voz.ruta_referencia()` busca las muestras de `entradas/` donde diga `NUDOS_ENTRADAS`, como en un worktree.
  - **La voz tiene la misma huella que la de la prueba,** así que las locuciones que ya oyó no se vuelven a generar.
  - **Un error que apareció al probar:** `decir` juntaba en el caché las voces con el mismo nombre, así que la misma voz con otra semilla salía idéntica. Ahora cada voz distinta cuenta aparte, y las huellas de antes no cambian.
  - **«Paso 2 de 7»:** el «dos» le sonó mal en el video. El reconocimiento lo entiende y la «s» se ve en el espectrograma, así que es algo de cómo suena. Se le mandaron seis versiones del inicio del paso 2: como estaba, dos tomas con otra semilla, con una pausa («Paso dos, de siete»), «Paso número dos de siete» y «Segundo paso de siete».
  - **Eligió «Paso número dos de siete»** (la E). `voz._paso_numero` lo aplica a todo encabezado «Paso N de M», para que los pasos suenen parejos; la tarjeta y los subtítulos siguen diciendo «Paso 2 de 7», y el «2» visto cubre las dos palabras dichas. La locución que oyó se reutilizó: la regla da justo ese texto.
- **La prueba de la mezcla, con su voz (27 nov):** los dos pilotos quedan a −14,5 LUFS y −1,6 dBTP (ya en AAC, −14,5 y −1,5), con la voz 19 dB sobre la música. Medio LU bajo la meta: su voz restaurada tiene los picos más marcados que la D, y el limitador le quita ese medio LU. Queda dentro del margen de ±0,5; si T22 quiere el −14 justo, un compresor suave en el bus de la voz lo da.
- **El tono, medido contra una reunión suya (27 nov, tarde):** Gabriel grabó con el DJI una reunión con otros dirigentes, para ver si servía. Sus turnos se separaron por el nivel (su voz llega unos 25 dB sobre las demás) y se transcribieron en local. El contenido no se guardó.
  - **Como muestra no sirve:** casi no hay tramos limpios de 8 a 14 s, los que hay traen nombres de chicos y dirigentes, y el reconocimiento se equivoca más con el habla suelta.
  - **Lo medido:** la voz clonada habla a su ritmo (6,8 sílabas por segundo, como en la reunión) y sube y baja el tono lo mismo que él (3,1 semitonos por frase). Pero sale 1,4 semitonos más grave (mediana de 99 Hz contra 108 a 112 Hz). No es Sidon: viene de la muestra.
  - **Eligió a ciegas la voz de hoy** frente a la misma subida 1,4 semitonos (ffmpeg y Sidon) y a otra clonada desde un tramo de su lectura del ballestrinque, las dos a su altura. La voz de los videos no cambia.
- **Ramas y commits:** la sesión «el sonido», en `claude/charming-engelbart-a77e97`, a `main` por rebase: b4583a0, 35fd171 y 3d5c02a (T23a y T23b), 6c1352a (T23c), e977b1c y bea1503 (sin tics y la voz de Gabriel), 07d4aed (Sidon), 8e7249e (la muestra del DJI), 9e6d893 (su voz en los videos) y el cierre.

#### T24: El visor

- **La trenza:** material físico con anisotropía y *sheen* (ya están en three.js 0.160) y un relieve más fino, con ruido de lygia.
- **La luz:** un entorno para los reflejos (RoomEnvironment) y el tonemap AgX, que también trae la 0.160.
- **El postprocesado:** oclusión ambiental (GTAOPass) y SMAA, solo si el equipo aguanta y con la vista quieta.
- **Lo que se copia:** esos complementos de three@0.160.0 y los archivos de lygia que se usen, con sus licencias, van a `sitio/vendor/`, y `sitio/vendor/LEEME.txt` los anota.
- **Opcional, después de T21:** la animación en 3D entre pasos dentro del visor, con los cuadros del motor comprimidos (unos MB por nudo), para girar el nudo mientras se ata. Cambia la lista de tipos del sitio (decisión 7), así que lo decide Gabriel; quedó en sus pendientes de `tasks/todo.md`.
- **`exportar()`,** que arma la escena de las fichas, no cambia, y `comparar` lo comprueba.
- **Punto de control:** Gabriel abre el visor en la computadora y en un celular de gama baja (el pendiente de T7b).

**Cómo se hizo T24 (26 nov):**
- **`sitio/fisico.js`,** un módulo nuevo que solo importa el visor (`visor.js`). `render/escena.js` gana unos ganchos (`fisico`) que, sin él, dejan todo como antes: la impresión sigue igual y `exportar()` no cambia. Con `?simple` en la dirección, el visor de antes, para comparar.
- **La trenza:** `MeshPhysicalMaterial` con pelusa (*sheen*, del tono medio de la cuerda), anisotropía con un mapa de la dirección de cada hilo y un relieve fino de fibras con el ruido simplex de lygia; el tramado de lygia, al dibujar directo.
- **La luz:** `RoomEnvironment` para los reflejos y AgX. Solo, el AgX de three.js aplanaba el azul (se veía gris): se le agregó un *look* de contraste y saturación (potencia 1,22 y saturación 1,3), como el «AgX - Base Contrast» de T20a, cambiando el código del tonemap al cargar `fisico.js`.
- **El postprocesado, solo con la cámara quieta:** `GTAOPass` con MSAA ×4. Se mide un cuadro (después del primero, que compila); si tarda más de 90 ms, o no hay WebGL 2, el visor sigue sin postprocesado. En la RTX 4070, unos 2 ms.
- **Sin SMAA:** dejaba un filo claro en el borde de la cuerda y de los palos, porque el fondo del visor es transparente. Por lo mismo, el `OutputPass` divide por el alfa antes del tonemap y vuelve a multiplicar después.
- **Lo copiado** a `sitio/vendor/` (con permiso de Gabriel; anotado en `LEEME.txt`): 13 complementos de three@0.160.0 (el paquete, comprobado contra el hash de npm; el `three.module.min.js` del sitio es idéntico al del paquete) y 7 archivos de lygia del commit aa7580b, como texto dentro de `lygia/lygia.js` (el sitio no publica `.glsl`), con `LICENCIA.txt`.
- **Pruebas:** `tests/test_visor.py`: cada módulo encuentra lo que importa, la impresión no carga el visor físico, lygia va con su licencia y el visor carga sin errores con y sin `?simple`.
- **Publicado** (27 nov, a pedido de Gabriel): el sitio, construido desde 23a88ae (`gh-pages` ac05c20). Como la carpeta de A: era de otra sesión, `scripts/publicar.sh` corrió desde un clon nuevo de GitHub en `main`, con el venv de A:. En línea, los visores del as de guía, el amarre cuadrado y la cabeza de turco cargan sin errores en la consola, con el postprocesado (de 2 a 8 ms por cuadro en la RTX 4070), y con `?simple`, sin él.
- **Punto de control:** Gabriel abrió el visor en la computadora y en un celular de gama baja, y todo anduvo bien (27 nov). Cierra también el pendiente de T7b.
- **Ramas y commits:** la sesión «el aspecto», con T20b, a `main`: f88f5fb.

#### Antes de T19: los nudos que fallaban con el motor

Antes de la corrida de T19, todos los nudos tienen que construir sin fallas con el motor (`python -m nudos --motor construir <slug>`), sin cambiar la secuencia declarada ni el texto de las fichas.

**Cómo se hizo (27 y 28 nov):**
- **Cuáles fallaban:** `--motor referencia` de los 36 desde `main` (f1c6fef) dio fallas en 15, no en 5. A los que se conocían desde T15f (el amarre diagonal, el trípode, la cornamusa, el refuerzo de cabo y el adujado) se sumaron el simple, el tensor, la vuelta de braza, el ballestrinque doble, el fugitivo, la margarita (su error), el nudo de liberación rápida, el pescador doble, la presilla de alondra y la cabeza de turco (su reverso). Hasta entonces, con el motor solo se habían construido los pilotos y algunos nudos de plantilla y de anfitrión.
- **Por qué:** casi todo venía de `separar`, que arma la cuerda de partida del motor. Donde la cuerda va apretada no llegaba nunca a una cuerda sin choques: sus 16 pasadas de largo por vuelta, sin nada que alise, la arrugaban en zigzag (en la cornamusa, hasta 118° entre dos tramos seguidos y nodos a siete tramos uno de otro a 0,77, aun partiendo de la cuerda relajada, que estaba bien). Entonces la IPC no podía partir (un par dentro de la barrera), separar se rendía (dos tramos a 0,91 a 0,96) o dejaba dobleces de radio 0,79 a 0,89, que la memoria del motor guardaba. En el diagonal y el adujado, además, separar movía lo que la plantilla traza quieto, y doblaba la vuelta de braza del diagonal con radio 0,47. Y en la cornamusa, bajo cada cuerno cabe justo una cuerda: con la holgura de la malla, la tensión de atado la subía 0,056 dentro del cuerno, y el máximo es 0,05.
- **El arreglo, en el motor y sin tocar lo que ya construía:**
  1. `separar` no mueve los puntos `quietos` de la plantilla, igual que `relajar()`. Solo los tienen el amarre diagonal y el adujado.
  2. `libre.asentar_o_relajar`: si el primer intento falla (separar no llega, la IPC no puede partir o Newton no converge) o deja el paso fuera de los límites (`cumple_limites`: separación, curvatura y estiramiento), el paso se asienta otra vez desde la cuerda relajada, la de las fichas sin el motor (`relajar()`, con lo mismo que le pasa cada constructor), sin separarla: `relajar()` ya la deja sin choques ni dobleces. Si tampoco así se puede, queda el primer intento. Vale para los pasos, el error, el reverso y el apretado de las plantillas.
  3. La malla de la cornamusa va sin holgura (`asentar.HOLGURA_CORNAMUSA`): la barrera no deja que la cuerda entre en la madera más de 1 − dmin = 0,05, lo que acepta la comprobación.
- **Resultado:**
  - **Los 36 construyen sin fallas con el motor** (`--motor referencia` de la rama: 36 nudos en 44 min con 10 procesos, todos impresos). Cada uno de los 15 arreglados tarda de 30 s a 5 min con `--motor construir`, con 6 a 12 procesos y la computadora cargada.
  - **Los 21 que ya construían dan el mismo `modelo.json` byte a byte**, y las mismas imágenes. Cuatro imágenes difirieron en 1 a 7 píxeles de un nivel; impresos otra vez desde `main`, esos nudos salen iguales a los de la rama: era el navegador.
  - **Sin la opción no cambia nada:** los 36 `modelo.json` iguales y las imágenes también (dos con 5 y 7 píxeles de un nivel, que impresas otra vez desde `main` salen iguales a las de la rama).
  - **Construir dos veces da lo mismo:** las dos corridas de `main` con el motor (con 28 y con 10 procesos) dan los 36 `modelo.json` iguales byte a byte, y los 15 arreglados salen iguales en `build/` y en la referencia.
  - **Cómo se ven:** casi iguales a las fichas sin el motor, porque la memoria guarda la forma de partida y el motor solo la asienta. `revision/antes-de-t19/quince-con-el-motor.pdf`, en el worktree `epic-stonebraker-96724f` (fuera de git), pone cada imagen de los 15 sin el motor y con él.
  - **Las referencias** se imprimieron con three.js (`NUDOS_RENDER=threejs`), las dos de cada par igual. Con Blender, los 8 impresores no terminaron ni una imagen en 30 minutos, con la tarjeta compartida con el render de video de otra sesión. Las carpetas quedan en `%LOCALAPPDATA%\nudos\ref\` (desde la app, `…\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Local\nudos\ref\`): `antes` y `despues` sin el motor, `antes-motor-tj` y `despues-motor-tj` con él.
  - **Pruebas:** `test_fisica_asentar.py` gana tres (separar no mueve los quietos, el paso 2 del diagonal sin fallas y el respaldo con la cuerda relajada) y `test_fisica_solidos.py`, la cornamusa sin holgura. La suite pasa: 932 pruebas, en 11 min con `-n 4` y la computadora cargada.
- **Lo que vi de la IPC:** sus pares no son los de `separar`. ipctk deja chocar dos tramos si alguno de los cuatro pares de sus nodos está a más de ⌈1,5/h⌉ = 8 nodos a lo largo de la cuerda, así que ve nodos a siete tramos (1,4 d), y `separar` y la comprobación miran desde nueve. Con la cuerda sin dobleces no importa (con radio 0,9, dos nodos a siete tramos quedan a 1,26), pero un zigzag de `separar` los dejaba a 0,77 y la IPC no podía partir. Es lo que T15f había dejado para T19 (los filtros de vecinos): con el arreglo no hizo falta igualarlos.
- **Cuidado con la memoria:** dos `referencia` a la vez imprimen con 16 Blender (unos 40 GB comprometidos) y agotaron la memoria de la computadora, también la de otras sesiones. Una referencia a la vez.
- **Punto de control:** Gabriel aprobó el arreglo y pidió integrarlo (28 nov). Queda su decisión sobre `relajar()` en el paso 5 de T19 (en el plan).
- **Ramas y commits:** la sesión `epic-stonebraker-96724f`, en `claude/epic-stonebraker-96724f`, a `main` por avance directo: 18f72c0 y el cierre.

#### Antes de T19: los guiones de los 33 nudos

Antes de T19, cada nudo tiene su guion hablado en la especificación (formato v1.14), como los tres pilotos: la `voz` de cada paso (`guion.problemas` la pide en todos), la `voz` y la `falla` del error y de cada uno de `otros`, y el bloque `video`, con la aplicación de «En la práctica» de T22a. La escena de cada nudo va en `guion.ESCENAS` y empieza con su lugar («En la tienda.»), porque las de un mismo lugar comparten la utilería. Siguen el estilo de T22a, y los pilotos no cambian.

**Cómo se hizo (28 nov):**
- **Por tandas,** las de la fase 4, con los pilotos que faltaban primero, y Gabriel revisó cada una antes de la siguiente:
  - la 0, el ballestrinque, la vuelta de escota y la cabeza de turco (7b19081). Gabriel la oyó con su voz (`guion --oir`) antes de aprobarla;
  - la 1, los ocho libres de una cuerda (a3115bd);
  - la 2, el rizo, el pescador, el pescador doble y el nudo aguja (0ea3a25);
  - la 3, los diez sobre un anfitrión (6cbe55c);
  - la 4, las seis plantillas (3ed00ed). En los amarres redondo, diagonal y trípode solo se agregaron campos del guion: T21d los está tallando, y el `texto` de sus pasos es suyo;
  - la 5, la eslinga de barril y la vuelta de cornamusa, y el cierre.
- **Cómo:** un script fuera del repositorio agregó cada campo junto al suyo, sin tocar ninguna línea de las fichas (`git diff` de las especificaciones: cero líneas quitadas). Cada tanda pasó `guion <slug>` sin quejas, y antes de escribirlas en las fichas se revisaron contra `estilo_del_guion` y los términos de sección.
- **Lo que se decidió, que Gabriel puede cambiar:**
  - Un nudo cuya ficha no tiene `seguridad` lleva igual `video.seguridad` si alguna precaución habla de que el nudo se suelte o de algo que lastima, como el amarre cuadrado. La de los nudos de rescate y la del arnés de hombre siguen la del as de guía: todo lo que dice su ficha y, al final, la precaución que más importa.
  - El cierre nombra una alternativa que esté entre los 36, porque es el video que sigue en la pantalla final. El adujado no tiene ninguna: nombra el refuerzo de cabo, de su misma familia.
  - Lo que la ficha dice con una comparación («como el número 8», «como la página de un libro») la voz lo dice sin ella, con la misma instrucción.
  - Cuando el error no deshace el nudo, la falla muestra lo que sí pasa: en el ocho sale un simple que se pasa por un ojal en que el ocho se traba; en el ocho doble, el simple doble queda trabado después de cargarlo. Dos errores no fallan al usarlos (las dos vueltas de la presilla de alondra en el mismo sentido y la vuelta de cornamusa empezada por el cuerno cercano): si su falla no sirve en el video, van sin falla animada.
  - Los reels de los nudos con pocos pasos duran menos de 45 s (el simple, 35; el ocho, 36; el ocho doble, 39; el tensor ajustable, 43, y la vuelta de escota, 44) y no se rellenan. Los de siete pasos llegan al límite con los títulos de su ficha: los amarres empiezan con una frase corta, que es el gancho, y el amarre diagonal lleva su aplicación en dos oraciones, con el amarre primero, para que su reel dure unos 58 s y no 65 (Gabriel aprobó ese cambio a su texto).
- **Pruebas:** `test_los_nudos_con_guion_lo_tienen_completo` (todo nudo con `video` está completo, con una escena suya, y ninguna escena se repite) y `test_el_guion_no_cambia_el_modelo` (con el guion o sin él, el mismo `modelo.json` en los 36). La suite pasó entera en las tandas 0, 1 y 3 (1014 pruebas). Con la computadora cargada por otras sesiones fallaron, una vez cada una, una prueba sin memoria y la de `referencia` al reimprimir, que pasaron solas. `test_el_visor_carga_sin_errores[?simple]` falló cinco veces en la rama, de 150 a 250 s, mientras T22b dibujaba sus previas en Blender y otras sesiones corrían `referencia`. Con la computadora libre pasó en 22 s en 7a7141d, igual que en una copia de 6cbe55c: era la máquina cargada, y su sitio solo lleva el as de guía. Abierto fuera de pytest, el visor sencillo de la rama llegaba a listo en 1,5 s.
- **La voz de la tanda 0** (`guion --oir`, unos 12 a 25 min por nudo con la tarjeta libre): con Blender de T21e y una transcripción de otra sesión en la tarjeta (11,5 de 12 GB), una locución tardó 50 min en vez de 40 s. Conviene correrlo con la tarjeta libre. Después de tres tomas, el reconocimiento de voz siguió oyendo distinto 4 de las 46 partes («pásalo» como «pasarlo» en dos pasos del ballestrinque, «no lo dejes» como «no lo deje» y «lo subes» como «los subes»); Gabriel las oyó y aprobó la tanda así.
- **Rama:** la sesión `charming-engelbart-a77e97`, en `claude/gifted-gagarin-4fd928`.

#### El caché de los modelos

Gabriel preguntó el 28 nov cómo hacer que el desarrollo tarde menos. La suite esperaba sobre todo a que se construyeran los 36 nudos en cada corrida, aunque casi todo el trabajo de ahora (el video, el guion, la voz, las tarjetas) no toca el código que construye. Con el motor, que después de T19 es lo de siempre (de 30 s a 5 min por nudo), cada corrida tardaría decenas de minutos.

**Cómo se hizo (28 nov):**
- **`nudos/cache.py`:** `construir(spec)` busca el modelo guardado con su huella y, si no está, lo construye y lo guarda (un pickle de unos 140 KB por nudo) fuera de A:, en `NUDOS_MODELOS` (por omisión `%LOCALAPPDATA%\nudos\modelos`). Ocupa como mucho 2 GB: lo que lleva más tiempo sin usarse se borra primero. Con `NUDOS_SIN_CACHE=1` no se usa. Lo usan todas las órdenes que construyen y la suite, sin cambiar a quien llama.
- **La huella** junta:
  - los datos de la especificación (`Spec.huella`, que pone `desde_datos` con `huella_datos`): todo lo que trae el YAML, también el texto y la voz, pero no los comentarios. `dataclasses.replace()` la pierde, porque no sabe si cambió algo que importa, y esa especificación no usa el caché;
  - el código del cierre de importaciones de `nudos.construir`, sacado de sus importaciones con `ast` (también las de dentro de las funciones): 28 módulos (32 los del atado), con `nudos/fisica/` y las plantillas enteras;
  - los datos que lee ese código (`cache.DATOS`, hoy `config/cuerdas.yaml`);
  - las versiones de Python y de los paquetes que importa (numpy, scipy, ipctk y PyYAML) y la plataforma;
  - las variables `NUDOS_*` que nombra ese código, salvo las que no cambian el resultado (`NUDOS_PROCESOS` y las del caché). Quedan `NUDOS_MOTOR` y, desde T15e, `NUDOS_TALLAR` (con `=0`, los amarres se aprietan con el motor como antes del tallado), que entró sola.
  No depende de la carpeta: los worktrees con el mismo código comparten lo guardado.
- **Lo que está en memoria:** si un archivo del cierre cambió después de que arrancó el proceso (`nudos.INICIO`), ese proceso no lee ni guarda nada. Y no se guarda si la huella cambió mientras se construía.
- **La suite:** el proceso que construye los modelos no empieza sus pruebas hasta tenerlos, así que ninguna prueba que cambie el entorno o parche una función se cuela en un modelo guardado. Las pruebas que parchan (`monkeypatch`) no usan el caché.
- **El atado del video:** `video.codigo_atar()` da la huella del cierre de `nudos/animar.py` en vez de `CODIGO_ATAR`, la lista a mano de seis archivos, que no tenía la varilla, las manos, los materiales, los sólidos ni `libre.py`. Si el código cambia mientras corre la orden, el atado no se guarda con una huella que no es la suya. Los atados guardados se vuelven a atar una vez; los cuadros no, porque su huella es la de la cuerda.
- **De paso, en la suite:** un proceso que lee un modelo justo cuando el que construye lo reemplaza reintenta (en Windows daba `PermissionError`; le pasó al as de guía en la corrida de antes).
- **Pruebas:** `tests/test_cache.py`: el cierre (con lo de dentro de las funciones y sin `voz.py`), una importación nueva entra al cierre, un cambio en el cierre o en `config/cuerdas.yaml` cambia la huella y uno en `voz.py`, `video.py` o `config/musica.yaml` no, la especificación, `NUDOS_MOTOR` y `NUDOS_TALLAR` cambian la clave y `NUDOS_PROCESOS` no, un acierto da el mismo `modelo.json` byte a byte, lo dañado no sirve, la poda, y que construir, en un proceso nuevo, no abre del repositorio más que el código del cierre, la especificación y `DATOS`.
- **Medido (28 nov),** con la computadora cargada por otras sesiones (renders en Blender), `-n 4 --dist loadfile`, `NUDOS_PROCESOS=4` y `OPENBLAS_NUM_THREADS=1` en las cuatro corridas (con 8 procesos y sin limitar OpenBLAS, la primera corrida se quedó sin memoria comprometida y no cuenta):
  - **Sin el caché** (5b8a2fb): 47 min 11 s; 975 pasan y 2 fallan, las dos ajenas al caché (la carrera del pickle de arriba y 1 píxel de Edge en `test_referencia`).
  - **Con el caché vacío** (la primera corrida después de cambiar el código que construye): 34 min 35 s, pasan las 993. Guarda 66 modelos, 12 MB.
  - **Otra vez, sin cambios:** 7 min 24 s, pasan las 993, todo del caché.
  - **Con un cambio en `nudos/voz.py`:** 8 min 21 s, todo del caché; falló solo `test_visor` por tiempo en Edge, que pasó al correrlo otra vez.
  - Lo que queda lento con el caché es lo que no construye: la animación (`test_largo_fijo`, `test_atar`), Blender y `test_procesos`, que construye dos veces a propósito.
- **Los nudos hechos no cambian:** `referencia` con `NUDOS_RENDER=threejs` desde 5b8a2fb (36 nudos construidos en 310 s), con la rama y el caché vacío (en 275 s) y otra vez con el caché (en 1 s): los 36 `modelo.json` iguales byte a byte en las tres. Las imágenes de lo construido y de lo leído del caché, iguales (36 de 36). Contra la de 5b8a2fb, dos imágenes con 5 y 39 píxeles de un nivel (el amarre cuadrado y el nudo de liberación rápida); impresos otra vez desde 5b8a2fb salen iguales a los de la rama: era el navegador. Las carpetas quedan en el scratchpad de la sesión.
- **Con `main` al día (28 nov, en la noche):** Gabriel pidió traer `main`, y la rama se rebasó sobre 63d526b (la primera tanda de T21e, la primera parte de T22b, los amarres tallados y los guiones de los 33). El código no chocó: el `nudos/video.py` de `main` no tocaba `CODIGO_ATAR`, y el armado de T22b ata con `video.atar()`, así que usa `codigo_atar()`. Lo nuevo entró solo a la huella: `NUDOS_TALLAR`, que lee `plantillas/pasos.py`, y en la del atado, `fisica/usar.py` y `fisica/calidad.py`, que importa `animar.py`. El cierre de `construir` sigue en los mismos 28 módulos: el video completo (`montaje.py`, `armado.py`, `camara.py`) y la falla no lo tocan. Medido con la computadora libre, con las mismas opciones de arriba:
  - **`main` sin el caché** (63d526b): 18 min 53 s, pasan las 1069.
  - **La rama con el caché vacío:** 8 min 05 s; pasan 1084 y falla `test_referencia` al reimprimir (un píxel de Edge, como en la corrida de antes), que pasó sola y en la corrida siguiente. Con la computadora libre, construir no alarga la corrida: el proceso que construye lo hace mientras los otros corren sus pruebas.
  - **Otra vez, con el caché lleno:** 7 min 50 s, pasan las 1085. El resto es lo que no construye: la animación, Blender, Edge, la música y `test_procesos`.
  - **`referencia` de 63d526b** (36 nudos construidos en 190 s) **y de la rama,** que leyó del caché los 36 que guardó la suite (en 1 s): los 36 `modelo.json` iguales byte a byte, aunque la suite construyó con `OPENBLAS_NUM_THREADS=1` y `referencia`, con los hilos de omisión. Tres nudos con 5 a 9 píxeles de un nivel en una imagen; impresos otra vez, el pescador doble y la vuelta de braza salen iguales, y en la eslinga de barril la diferencia salta a otra imagen en cada impresión: es el navegador. `comparar --reimprimir` volvió a construir esos tres en otro proceso (con `NUDOS_MOTOR` vacío, que es otra clave) y dio el mismo `modelo.json`.
  - **Mientras se medía, `main` avanzó dos veces,** a 0959326 (cuatro commits de T22b y del as de guía) y a 5bd06d4 (la base de la utilería de T22c), sin tocar el cierre ni los archivos del caché, y la rama se rebasó sobre cada uno sin choques. Sobre 0959326 la suite pasó entera (1086 pruebas, en 11 min 23 s con la computadora más cargada); sobre 5bd06d4, las pruebas de la utilería y las del caché.
- **Los procesos y `NUDOS_TALLAR`** (Gabriel pidió arreglarlo en el punto de control): los procesos de `nudos/procesos.py` heredan el entorno al arrancar, y el grupo se abría otra vez si cambiaba `NUDOS_MOTOR`, pero no si cambiaba `NUDOS_TALLAR`. Si una orden la hubiera cambiado a medio correr, sus procesos habrían seguido con el valor de antes, y el caché habría guardado lo que dieran con la clave nueva (ninguna orden lo hacía). Ahora hay un grupo para cada valor de las variables que cambian el modelo (`procesos.heredan()`, sacadas del código de `construir` y del atado con `cache.variables`, igual que la clave): una variable nueva que cambie el modelo abre también su grupo. `test_cada_valor_de_las_variables_que_cambian_el_modelo_tiene_su_grupo` pone cada una y comprueba que un proceso del grupo nuevo la ve; con la clave de antes, falla en `NUDOS_TALLAR`. La suite pasó entera (1096 pruebas y una saltada, la de Blender de la utilería, que pide `NUDOS_RECURSOS`; 15 min 50 s con el caché vacío y Blender de otra sesión en la computadora). Después, `main` avanzó a 16cb764 (los ahorcados del amarre cuadrado, que cambian `plantillas/amarre.py`, del cierre: esos modelos se construyen otra vez), la rama se rebasó sin choques y pasaron las pruebas de lo que cambió, las del caché y las de los procesos (129).
- **El error atado del video, al integrar (29 nov):** la segunda parte de T22b (7433dc1) guardaba el error atado y usado (`video.errores`) con `CODIGO_ERRORES`, la lista a mano de `CODIGO_ATAR` más el uso del motor, las manos y los sólidos, y con la rama encima `video.py` ya no se importaba. Ahora lleva también la huella de `codigo_atar()`, que tiene esos tres y lo que le faltaba a la lista. El error guardado del as de guía se vuelve a atar una vez (unos 20 min); sus cuadros dibujados llevan la huella de la cuerda, así que no se dibujan otra vez si sale igual. Lo comprueba `test_la_huella_del_error_atado_sale_del_mismo_cierre`.
- **Ramas y commits:** la sesión del caché, en `claude/zen-jemison-5f0fd4`, sobre a4e11e4: bf0fa60 (el caché), 16bc26f (el reintento de la suite), e8ab98a (los tiempos y el historial), 6c32e00 (`main` al día), 2d89bf8 (los rebases, en el historial), b8abc83 (los procesos con `NUDOS_TALLAR`), 0dea5fb (los commits después de rebasar) y el del error atado, con el que entró a `main`.
- **Punto de control:** Gabriel aprobó integrarlo (29 nov), con la rama rebasada sobre a4e11e4 y la suite entera pasando (1107 pruebas, en 16 min 19 s con el caché vacío y la computadora cargada); entró a `main` por avance directo.

#### Gastar menos tokens, tercera parte: el plan y `CLAUDE.md` más cortos

Gabriel preguntó el 28 nov cómo hacer que el desarrollo tarde menos y gaste menos tokens: llevaba el 56 % del límite semanal. Una sesión midió lo que lee cada sesión nueva al arrancar. El plan pesaba unos 207 KB (unos 50 000 tokens), y unos 70 KB eran «Cómo se hizo» de tareas cerradas que, según la regla de `CLAUDE.md`, ya tenían que estar en este historial. `CLAUDE.md`, que se carga en cada sesión y en cada subagente, pesaba unos 21 KB, casi todo la explicación de cada orden.

**Cómo se hizo (29 nov),** sin tocar código, en la rama `claude/vigorous-hamilton-202f06`, sobre 8ee6101. Al empezar, el plan pesaba ya 261,6 KB, porque en un día habían entrado los diseños de T21e, T22b y T22c, y `CLAUDE.md`, 28,0 KB.
- **Lo que esperó:** T21e y T22b seguían abiertas en sus worktrees, y al cerrar van a tocar el plan, la lista y el historial. Por eso se quedaron en el plan, hasta que entren, T18 (28 KB, que T22 reemplazó), T21 (32 KB, con el «Cómo se hizo» de T21b, T21c y T21d, unos 22 KB) y T22 (62 KB, con el diseño de T22a, su «Cómo se hizo» y el de la primera parte de T22b). T15 ya estaba resumida desde su cierre (28 nov), y la sesión del apretado del amarre tallado tenía cambios sin commit en ese resumen, así que tampoco se tocó.
- **Del plan al historial, sin cambiar el texto:** la propuesta de la fase 4 (las tablas de las tandas y de la carpeta de `entradas/` de cada nudo, y el punto de control de cada tanda), la de la fase 5 (de dónde salió, el paquete de elasthic y lo que mostraron las pruebas de concepto del 23 nov; las decisiones de la fase siguen en el plan), T16 entera con su «Cómo se hizo» y el de T15g, lo que T17 dejó abierto para T18 (T18 lo resolvió) y lo que se reutilizó del prototipo. De cada una queda en el plan una línea con lo que importa hoy.
- **De la lista al historial:** las subtareas cerradas de T15, T16 y T17, al final del bloque de cada una («En la lista de tareas»). En la lista queda una línea por tarea, como las de T20, T23 y T24.
- **De `CLAUDE.md` a `docs/comandos.md`:** la explicación de cada orden, tal cual, agrupada en construir y revisar un nudo, las fichas y el sitio, comprobar un cambio, el video y las páginas de prueba de cada tarea. En `CLAUDE.md` queda una línea por orden y el aviso de leer su entrada antes de usar una orden que no se conoce. En `docs/comandos.md` solo cambiaron los dos «(abajo)» que apuntaban al caché de los modelos, que sigue en `CLAUDE.md`.
- **Dos reglas nuevas en `CLAUDE.md`, que Gabriel aprobó (29 nov):** mientras se itera, solo las pruebas de lo que cambia, y la suite entera una vez antes de integrar; y una sola sesión pesada a la vez (el motor, Blender o la suite), porque comparten la CPU, la tarjeta y la memoria.
- **No se perdió texto:** un script comparó cada archivo con su versión de 8ee6101, y otra vez con la de aec7aa2 después de rebasar (abajo). Las 99 líneas que salieron del plan y las 30 de la lista están en este historial (la del prototipo, con su encabezado de `##` a `####`), las 33 de `CLAUDE.md` están en `docs/comandos.md`, y del historial no salió ninguna.
- **Los tamaños,** antes (aec7aa2, la base con la que entró) y después: `tasks/plan.md`, de 281,9 a 270,3 KB; `tasks/todo.md`, de 35,4 a 32,2 KB; `CLAUDE.md`, de 28,3 a 15,4 KB; `docs/comandos.md`, nuevo, 19,5 KB, que se lee solo cuando hace falta una orden. Sobre 8ee6101 habían sido de 261,6 a 250,0 KB el plan y de 28,0 a 15,4 KB `CLAUDE.md`: mientras se recortaba, la segunda parte de T21e le sumó 20 KB al plan. En cuanto entren T21e y T22b pueden salir del plan unos 53 KB más (T18 y el «Cómo se hizo» de T21b, T21c, T21d y T22a), y cuando cierren T21 y T22, unos 160 KB más (T21 con T21e, que ya pesa 45 KB, y T22 con T22c).
- **Punto de control:** Gabriel aprobó integrarlo con las dos reglas (29 nov). Mientras tanto, `origin/main` había avanzado de 8ee6101 a c55774c (la segunda parte de T21e y el apretado del amarre tallado), subido sin pasar por el `main` de A:, y la rama se rebasó encima. Solo chocó la línea de `prueba-falla` en `CLAUDE.md`: su explicación nueva (el as de guía en el árbol, con `nudos/practica.py` y la tela) quedó en `docs/comandos.md`, y en `CLAUDE.md`, la línea corta. Al integrar, la sesión de T22c subió aec7aa2 (solo `nudos/utileria.py`) por la carpeta de A:, y la rama se rebasó otra vez. Entró a `main` por avance directo: se subió desde su worktree, y después se adelantó el `main` de la carpeta de A:.
- **Ramas y commits:** en `claude/vigorous-hamilton-202f06`, 5270a59 (el recorte, sobre aec7aa2; antes fue 55aab2e sobre 8ee6101 y abd9d55 sobre c55774c) y el de la aprobación, con el que entró a `main`.

## La lista de tareas hasta el 22 de noviembre de 2026

## Tareas: Libro de nudos del Grupo 431

El detalle de cada tarea (criterios, verificación y archivos) está en `tasks/plan.md`.

### Decisiones previas

- [x] D1 Postura de seguridad: ningún nudo sostiene, sube ni baja personas en actividades; la práctica con personas solo con instructor y equipo certificados
- [x] D2 Carta, resorte e imprenta (consecuencias en el plan)
- [ ] D3 Leyenda de los símbolos ✓, + y ★ de la Tropa (antes de T12)
- [x] D4 GitHub Pages en la cuenta personal (`Gaboelc`), repositorio público
- [x] D5 Se trabaja desde la app de Claude con la computadora vinculada
- [ ] D8 Especificaciones de la imprenta: sangrado, color y formato (antes de T13)

### Fase 1: el as de guía de principio a fin

- [x] T1 Repositorio y especificación v0 con el as de guía
- [x] Repositorio público `Gaboelc/nudos-431` creado y T1 subida
- [x] T2 Escena 3D compartida y visor publicado en su URL permanente (M, depende de T1 y del repositorio)
  - [x] Escena compartida, página del visor, `python -m nudos sitio`, `publicados.txt` y pruebas
  - [x] Revisado en Chrome de escritorio y en celular emulado, sin errores ni pedidos fuera del sitio
  - [x] Sitio subido a la rama `gh-pages`
  - [x] Gabriel activa GitHub Pages: Settings → Pages → Deploy from a branch → `gh-pages` / `(root)`
  - [x] La dirección responde y el visor carga en Chrome como celular, sin errores
  - [x] Gabriel abre https://gaboelc.github.io/nudos-431/as-de-guia/ en su celular y revisa los 7 pasos
- [x] Punto de control 1: la especificación reproduce el prototipo y el visor está en línea
- [x] T3 Imágenes de impresión, error común y vistas finales (M, depende de T2)
  - [x] Error común y nudo terminado en la especificación, con sus pruebas (`tests/test_errores.py`)
  - [x] `python -m nudos imprimir`: 11 imágenes a 300 ppp desde la escena del visor, idénticas al construir dos veces
  - [x] Resaltado del paso 2 movido para que el error se vea: el firme llega azul al cruce
  - [x] `prueba.pdf`: página de prueba en color y en escala de grises
  - [x] Gabriel imprime `prueba.pdf` en la Epson a tamaño real y revisa que se distinga qué tramo va encima (aprobada, con los pasos en 3D)
  - [x] Publicar el sitio: el resaltado del paso 2 cambió
  - [x] Borrar `prototipo/` (queda en el historial de git)
- [x] T4 Ficha impresa del as de guía con QR (M, depende de T3, D1 y D2)
  - [x] Texto de la ficha en la especificación: para qué sirve, materiales, verificación y seguridad
  - [x] Plantilla `libro/`, `python -m nudos ficha` y QR vectorial al visor; pliego de dos páginas carta con margen de resorte
  - [x] Prueba de vocabulario (`config/terminos_seccion.txt`) y pruebas de la ficha
  - [x] Gabriel revisa el texto de la ficha: aprobado, sin la frase del 9-1-1 en seguridad (va solo en el material inicial)
  - [x] Gabriel imprime la ficha y escanea el QR
  - [x] Filtro 1: Gabriel ata el as de guía paso a paso con cuerda real, siguiendo la ficha impresa (7 nov)
  - [x] Filtro 2: alguien que nunca lo ha hecho lo ata solo con la ficha impresa (7 nov, P01)
  - [x] Registrar los dos filtros en la especificación (campo `filtros`)
- [x] Punto de control A:
  - [x] La suite pasa, también desde un clon limpio en un entorno nuevo (76 pruebas)
  - [x] El as de guía pasó los dos filtros
  - [x] Decisión entre three.js y Blender para la impresión: se queda three.js
  - [x] Revisión contigo: la ficha se queda como está, con el espacio libre de la página derecha; los nudos de más de 6 pasos se resuelven en T7

### Fase 2: piloto por tipo de nudo

- [ ] T5 Objeto anfitrión con el ballestrinque sobre poste (M, depende de T4; es el mayor riesgo técnico)
  - [x] El poste en la especificación (`anfitrion`, segmentos `{poste: [[x, ángulo], ...]}`) y en la relajación, sin que la cuerda lo atraviese
  - [x] Cruces sobre la superficie desenrollada del poste (`nudos/anfitrion.py`)
  - [x] `specs/ballestrinque.yaml`: 5 pasos con el chicote, error común y texto de la ficha; pruebas en `tests/test_ballestrinque.py`
  - [x] El poste en la escena, el visor y la ficha; el nudo terminado se mira desde el otro lado
  - [ ] Gabriel revisa el texto de la ficha
  - [x] Filtro 1: Gabriel lo ata paso a paso con cuerda real y un palo, siguiendo la ficha impresa (9 nov)
  - [ ] Filtro 2: alguien que nunca lo ha hecho lo ata solo con la ficha impresa (en pausa desde el 9 nov)
  - [ ] Registrar los filtros en la especificación
- [ ] T6 Dos cuerdas con la vuelta de escota (M, depende de T4; puede ir en paralelo con T5)
  - [x] Diseño escrito en el plan (formato, geometría, color, escena); falta implementarlo
  - [x] Formato con `cuerdas` y trazado y secuencia por cuerda, con sus pruebas (`tests/test_spec.py`)
  - [x] Geometría de varias cuerdas: cortes, radio por punto, separación por suma de radios (`tests/test_cuerdas.py`)
  - [x] Escena, impresión, hoja y ficha con dos cuerdas; nudos de una cuerda idénticos píxel por píxel (38 imágenes del as de guía y del ballestrinque, con Edge)
  - [x] `specs/vuelta-de-escota.yaml` y `tests/test_vuelta_de_escota.py`: 4 pasos, error común (el chicote por encima de sí misma) y texto de la ficha; la ficha cabe en el pliego
  - [ ] Gabriel revisa el texto de la ficha
  - [x] Gabriel imprime la ficha (`python -m nudos ficha vuelta-de-escota`) y la revisa (9 nov, ficha 9ec2271)
  - [x] Filtro 1: Gabriel la ata paso a paso con dos cuerdas reales de distinto grosor, siguiendo la ficha impresa (9 nov)
  - [ ] Filtro 2: alguien que nunca lo ha hecho lo ata solo con la ficha impresa (en pausa desde el 9 nov)
  - [x] Registrar el filtro 1 en la especificación
  - [x] Publicar el sitio: la vuelta de escota es nueva y el visor cambió (9 nov, construido desde d352483; revisado en línea)
- [ ] T6b Alternativas y precauciones en la página y la ficha (S, pedido de Gabriel el 9 nov; antes del Punto de control B)
  - [x] Campos `alternativas` y `precauciones` en el formato, con sus pruebas; sin ellos no hay ficha
  - [x] En la ficha (página 2, las tres caben) y en el visor, debajo de los pasos, con para qué sirve, materiales y seguridad
  - [x] Texto propio del as de guía, el ballestrinque y la vuelta de escota (en los dos últimos, el aviso de que se afloja pasó de «usos» a «precauciones»)
  - [ ] Gabriel revisa el texto de los tres nudos
  - [x] Publicar el sitio con «Sobre el nudo» (9 nov, construido desde 9ec2271, a pedido de Gabriel antes de su revisión)
- [x] Punto de control 2: el anfitrión funciona; si no, los enganches pasan a plantillas (aprobado el 9 nov: el ballestrinque y la vuelta de escota pasaron el filtro 1; los enganches siguen con el anfitrión)
- [ ] T7 Plantilla del amarre cuadrado (M, depende de T5)
  - [x] Diseño escrito en el plan (palos, formato, geometría, cruces, escena y ficha)
  - [x] Gabriel aprueba el diseño y responde las cuatro preguntas del final (9 nov: cierre arriba, inicio en un paso, error sin imagen por la tensión, los amarres sí sostienen personas)
  - [x] Formato: anfitrión `cruz`, `plantilla`, pasos con `hasta` y `error` con `variante` y `otros`, con sus pruebas (`nudos/plantillas/`, `tests/test_amarre_cuadrado.py` y `tests/test_spec.py`; nudos publicados idénticos: 3 modelos byte a byte y 49 imágenes píxel por píxel, con Edge)
  - [x] Geometría: la cuerda entera, los pasos como prefijos, la relajación con los dos palos y los cruces por zonas (`nudos/plantillas/amarre.py`, `trazo.py` y `pasos.py`, `tests/test_amarre_cuadrado.py`; 7 pasos sin fallas y 40 cruces con 3 y 3, también con 2 y 2, 4 y 3, 3 y 4 y 6 y 6; las vueltas van en el orden de las referencias y, delante, por fuera del ballestrinque: ver «Cómo se hizo la geometría» en el plan)
  - [x] Gabriel revisa en las imágenes el orden de las vueltas y las vueltas por fuera del ballestrinque de inicio (con la escena) (10 nov: aprobados, con el volteo del terminado; pidió que la cuerda no se viera rígida)
  - [x] Escena, impresión y ficha con los dos palos y el reverso volteado; nudos publicados idénticos (modelos byte a byte, imágenes píxel por píxel) (10 nov: `Cruz.voltear`, la cruz en `render/escena.js`, «Firme» solo en el ballestrinque de inicio, remate en los dos extremos y `error.otros` en la ficha; 3 modelos y 49 imágenes iguales, con Edge; ver «Cómo se hizo la escena» en el plan. La ficha del amarre se arma cuando estén el error construido y el texto)
  - [x] La cuerda abraza los palos: esquinas y ahorcados rehechos (10 nov, a pedido de Gabriel: las esquinas bajan pegadas a las caras de los dos palos y los ahorcados son vueltas tensas; el mismo método y los mismos 40 cruces; sin fallas con 3 y 3, 2 y 2, 4 y 3, 3 y 4 y 6 y 6; nudos publicados idénticos; ver «Cómo se hizo la geometría» en el plan)
  - [x] Gabriel revisa el antes y el después de la cuerda que abraza los palos (10 nov: aprobado)
  - [x] Error común construido: los ahorcados por encima del palo de arriba, como variante de la cuerda, construidos y comprobados como un paso más, junto al paso 5 en la impresión (10 nov: los mismos 38 cruces que el paso 5; sin fallas con 3 y 3, 2 y 2, 4 y 3, 3 y 4 y 6 y 6; ver «Cómo se hizo el error y la especificación» en el plan)
  - [x] `specs/amarre-cuadrado.yaml`: pasos, error común y texto de la ficha; la ficha cabe; de 3 a 4 vueltas regenera los pasos (10 nov: 7 pasos, error y la cuerda floja sin imagen, encuadre; ficha de dos páginas que cabe; nudos publicados idénticos contra 6151f02)
  - [x] Gabriel revisa el texto de la ficha (10 nov: aprobado; al atarlo, Gabriel confirmó que con 4 m de cuerda alcanza)
  - [x] Filtro 1: Gabriel lo ata con dos palos y cuerda real, siguiendo la ficha impresa (10 nov, ficha e745c28; con 4 m de cuerda alcanza)
  - [x] Registrar el filtro 1 en la especificación
  - [x] Publicar el sitio con el amarre cuadrado (10 nov, construido desde 7bcb14c, con el amarre en `publicados.txt`; revisado en línea)
- [ ] T7b Mejoras del render (M, pedido de Gabriel el 10 nov; después de T7 y antes de T8)
  - [x] Página de prueba en color y en gris: hoy contra cada mejora por separado y las cuatro juntas (10 nov: `python -m nudos mejoras`, `build/mejoras/prueba.pdf`, diez hojas; contorno, sombra de contacto, supermuestreo y sombras suaves, detrás de `Imagen.mejoras` y de la opción `mejoras` de la escena, apagadas; nudos publicados idénticos a 563bed6: 4 modelos byte a byte y 67 imágenes píxel por píxel, con Edge; 244 pruebas pasan; ver «Cómo se hizo la página de prueba» en el plan. El nudo terminado apretado pasó a T7c)
  - [x] Gabriel revisa la página de prueba y elige qué mejoras entran (10 nov: la sombra de contacto, el supermuestreo y las sombras suaves; el contorno no, y se quitó del código)
  - [x] Implementar las elegidas en el visor y la impresión, sin cambiar la geometría ni los cruces de los pasos (10 nov: `MEJORAS_ACTIVAS` en las fichas; el visor pasa la sombra de contacto y las sombras suaves; el mapa de sombras se dibuja solo al cambiar de paso; la sombra de contacto, 10 veces más rápida; ver «Cómo se implementaron» en el plan)
  - [x] Nueva referencia de imágenes de los nudos ya aprobados, anotada aquí: desde el commit «T7b: las mejoras elegidas en las fichas y el visor», las imágenes de impresión del as de guía, el ballestrinque, la vuelta de escota y el amarre cuadrado son las nuevas; sus modelos no cambian (byte a byte contra 563bed6), así que los filtros 1 siguen valiendo. Construir dos veces da las mismas 67 imágenes, con Edge; las cuatro fichas se arman y caben; 244 pruebas pasan. Las comparaciones de «nudos publicados idénticos» se hacen desde ese commit
  - [x] Publicar el sitio: el visor cambió (sombra de contacto y sombras suaves) (10 nov, a pedido de Gabriel: construido desde b3ff5ee, gh-pages d4065c8; los cuatro visores cargan en línea sin errores)
  - [ ] Gabriel abre el visor en un celular de gama baja y revisa que cargue y gire con fluidez (en la computadora, armar el paso más largo del amarre tarda 37 ms en vez de 20 y girar cuesta lo mismo)
- [x] T7c Nudo terminado apretado, con la misma secuencia de cruces que el último paso (M, separada de T7b el 10 nov; antes del Punto de control B)
  - [x] Diseño escrito en el plan (método, dónde vive, pruebas, formato y cada nudo publicado), probado en un experimento fuera del repositorio (10 nov: el as de guía se aprieta dentro de los límites, el ballestrinque casi no cambia, la vuelta de escota es el riesgo y el amarre queda como está)
  - [x] Gabriel aprueba el diseño (11 nov)
  - [x] Referencia: los cuatro nudos publicados construidos e impresos desde `main` antes de tocar el código (11 nov, desde 52cb117, fuera del repositorio)
  - [x] `nudos/apretar.py`, `Modelo.apretado` y `Modelo.reverso_apretado`, con sus pruebas; pasos y error idénticos byte a byte (11 nov: los 4 `modelo.json` sin las claves nuevas, byte a byte, y las 67 imágenes, píxel por píxel, con Edge; `TERMINADO_APRETADO = False`. As de guía 110,0 → 94,7, ballestrinque casi igual, vuelta de escota 118,5 → 112,4 con la gruesa que conserva su forma, amarre sin apretar. Tres cambios al diseño: al soltar no hay corrección de largo, la gruesa queda sujeta y el reverso apretado es el reverso de hoy apretado; ver «Cómo se hizo» de T7c en el plan)
  - [x] Página de prueba `build/mejoras/apretado.pdf`: hoy, a medias y apretado, en color y en gris (11 nov: seis hojas, as de guía, ballestrinque y vuelta de escota)
  - [x] Gabriel compara en papel y decide si entra (y cuál de las tres) (11 nov: «Apretado», con las 30 rondas)
  - [x] `TERMINADO_APRETADO = True` y nueva referencia, anotada aquí: desde el commit «T7c: las fichas llevan el nudo apretado», las imágenes del terminado del as de guía, el ballestrinque y la vuelta de escota son las nuevas; las demás imágenes y los modelos no cambian (55 imágenes píxel por píxel y los modelos byte a byte contra 52cb117), así que los filtros 1 siguen valiendo y no hubo que publicar el sitio. Construir dos veces da lo mismo; las cuatro fichas se arman y caben. Las comparaciones de «nudos publicados idénticos» se hacen desde ese commit, y las imágenes se comparan en RGB: el script de T7b no veía diferencias (ver «Cómo entró» de T7c en el plan)
- [ ] T8 Plantilla de la cabeza de turco (M, no S: plantilla y anfitrión nuevos, como T7; depende de T5) (11 nov: Gabriel la deja para el final, después de todo el resto del plan; ver «Lo que dijo Gabriel al revisar» de T8 en el plan)
  - [x] Diseño escrito en el plan (método, tubo, formato, geometría, cruces sobre el tubo, error, terminado, escena, hoja y ficha), con los números de un experimento fuera del repositorio (11 nov: se teje vuelta por vuelta sobre un tubo que se gira; con 3 cabos y 4 senos, la segunda vuelta va toda por encima y la tercera teje; dos pasadas en un tubo de radio 4 dan 32 cruces)
  - [x] Referencia de los cuatro nudos publicados construida e impresa desde 80e3619, fuera del repositorio
  - [x] Gabriel aprueba el diseño y responde las cuatro preguntas del final (11 nov: las cuatro propuestas; se teje vuelta por vuelta, 3 cabos, 4 senos y dos pasadas en un tubo de radio 4, el error es empezar a tejer por encima, con los dos errores sin imagen, y el terminado va sobre el tubo, por delante y girado media vuelta)
  - [x] Formato: anfitrión `tubo`, plantilla `cabeza-de-turco` con `cabos`, `senos` y `pasadas`, sus hitos, `{cabos}`, `{senos}` y `{pasadas}` en el texto y la variante `empieza-por-encima`, con sus pruebas; `docs/formato-spec.md`; nudos publicados idénticos a 80e3619 (11 nov: `nudos/plantillas/cabeza_turco.py` y `tests/test_cabeza_de_turco.py`; la variante solo existe con tres cabos; la combinatoria del centro confirma que con 3 cabos la segunda vuelta va toda por encima; 4 modelos byte a byte y 67 imágenes en RGB iguales a 80e3619; ver «Cómo se hizo el formato» en el plan)
  - [x] Geometría: la cuerda entera sobre el tubo, los pasos como prefijos girados, los extremos y el remate, la relajación y los cruces en el mapa del tubo (`nudos/plantillas/cabeza_turco.py`, `pasos.py` generalizado); sin fallas con 3 × 4 y dos pasadas, y con otras medidas; nudos publicados idénticos (11 nov: el extremo corto entra a media diagonal, la salida del riesgo 1, porque en el seno no cabían el paso de pasada y el chicote; en el remate se mete bajo la banda del seno vecino; 55° y no 60°; 6 pasos y el error sin fallas, 34 cruces; también 3 × 4 con una y tres pasadas, 2 × 3, 3 × 2, 2 × 5, 4 × 5 y 3 × 7; 3 × 5 con dos pasadas no sale todavía; ver «Cómo se hizo la geometría» de T8 en el plan)
  - [x] Escena, impresión (el terminado girado media vuelta) y hoja con el tubo desenrollado; nudos publicados idénticos (11 nov: el tubo en `render/escena.js`, `Tubo.voltear` para el terminado por detrás, `mapa` en `nudos/hoja.py`, encuadre y texto provisional en `specs/cabeza-de-turco.yaml`; en el remate el extremo corto metido todavía no se resalta; ver «Cómo se hizo la escena, la impresión y la hoja» de T8 en el plan)
  - [x] Gabriel revisa en las imágenes el extremo corto a media diagonal y su remate bajo la banda del seno vecino (con la escena) (11 nov: no entendió el nudo de esta manera y duda que un tubo más grueso lo arregle; la deja para el final)
  - [x] Mientras tanto, la cabeza de turco no sale en el sitio: `construir_sitio` construía todas las especificaciones de `specs/`, y la suya tiene texto provisional (11 nov, aprobado por Gabriel: el sitio lleva solo los nudos de `publicados.txt`, y `python -m nudos sitio --con <slug>` agrega uno al sitio local; ver el Punto de control B en el plan)
  - [ ] Al volver: ver con Gabriel qué no se entiende en las imágenes, antes de tocar la geometría
  - [ ] Error construido y `specs/cabeza-de-turco.yaml` con el texto de la ficha; la ficha cabe
  - [ ] Gabriel revisa el texto de la ficha
  - [ ] Filtro 1: Gabriel la ata con un cordón y un tubo, siguiendo la ficha impresa
  - [ ] Registrar el filtro 1 y publicar el sitio con la cabeza de turco en `publicados.txt`
- [x] Punto de control B (11 nov, con los cuatro nudos publicados; la cabeza de turco, al final):
  - [x] Los nudos del piloto están publicados, sin la cabeza de turco (11 nov: Gabriel la dejó para el final; los otros cuatro ya están publicados)
  - [x] El formato de especificación v1 está congelado
    - [x] Propuesta en `docs/formato-spec.md`, en «Versiones»: los cambios compatibles no llevan migración y los incompatibles sí; la cabeza de turco queda provisional (11 nov; ver «Cómo se preparó» en el plan)
    - [x] Gabriel aprueba la propuesta y decide si la cabeza de turco entra en v1 o queda provisional (11 nov: aprobada, con la cabeza de turco provisional)
  - [x] Revisión contigo (11 nov: Gabriel aprobó las tres propuestas: el formato v1, la cabeza de turco provisional y el sitio solo con los nudos de `publicados.txt`)

### Fase 3: el paso de IA y la operación

- [x] T9 Skill nudo-nuevo, con pruebas doradas sobre el as de guía y la escota (M, depende del Punto de control B) (12 nov: ver T9 en el plan)
  - [x] Diseño escrito en el plan (dónde vive la skill, qué hace, la hoja de revisión, las pruebas doradas a ciegas y el ocho) (12 nov)
  - [x] Gabriel aprueba el diseño y responde las cuatro preguntas del final (12 nov: las cuatro propuestas)
  - [x] Hoja de revisión (`python -m nudos revision`), comparación de las pruebas doradas (`nudos/dorados.py`) y la skill en `.claude/skills/nudo-nuevo/` (12 nov; ver «Cómo se hizo la hoja, la comparación y la skill» en el plan)
  - [x] Corrida dorada a ciegas, en una sesión nueva con un worktree sin las especificaciones del as de guía y de la vuelta de escota (12 nov: borradores en la rama `claude/competent-aryabhata-2dc24a`, 4aa97d2; el as de guía da el mismo nudo y el mismo error con otra división de pasos; en la vuelta de escota la delgada cruza el seno en otro orden; ver «La corrida dorada» en T9 del plan)
  - [x] Gabriel decide qué exigen las pruebas doradas (12 nov: el mismo nudo terminado, el mismo error y que cada paso sea un paso validado, sin la misma división; `nudos/dorados.py`)
  - [x] Gabriel mira si la vuelta de escota del borrador es el mismo nudo (12 nov: sí; se acepta con sus tres diferencias exactas)
  - [x] Borradores en `main`, en `tests/dorados/`, y sus pruebas en `tests/test_dorados.py`; la skill corregida con lo que le faltó (12 nov: 8cdee59 y a2148a3; el paso de preparar la cuerda, sin cruces, sí va)
  - [x] Borrador del ocho con la skill y su hoja de revisión (12 nov: `specs/ocho.yaml` en `borrador`, 3 pasos y 4 cruces, sin fallas; la ficha cabe; hoja en `revision/ocho/index.html`; ver «El ocho» en T9 del plan)
  - [x] Gabriel revisa la hoja del ocho; sus correcciones, anotadas en T9 del plan (12 nov: «todo bien», sin correcciones; el ocho pasa a `modelado`)
- [x] T10 Estado de producción y registro de pruebas sin nombres (S, depende de T4) (11 nov: campo `estado` en el formato v1.1, `python -m nudos estado` con los 35 nudos de `config/edicion-1.yaml` y `tests/test_estado.py`; el as de guía en `publicado`, los otros tres publicados en `cuerda-ok` y la cabeza de turco en `borrador`; ver «Cómo se hizo» de T10 en el plan)
- [x] Punto de control C (12 nov):
  - [x] Un nudo nuevo salió de la skill con correcciones menores (12 nov: el ocho, sin correcciones; las pruebas doradas pasan)
  - [x] Decisión sobre usar subagentes (12 nov: Gabriel aprobó sesiones aparte, una por nudo y cada una en su worktree, de dos o tres a la vez; el borrador entra a `main` cuando Gabriel aprueba su hoja)

### Fase 4: producción de los 30 nudos restantes

Cada nudo cumple la definición de terminado: pruebas automáticas, error común, imágenes, visor, ficha, filtro 1, filtro 2 y estado `publicado`. El filtro 2 está en pausa desde el 9 de noviembre (ver la definición de terminado en el plan).

#### Tanda 1: libres, una cuerda
- [ ] Simple (12 nov: Gabriel aprobó su hoja; en `main` y en `modelado`, 3 pasos sin fallas, la ficha cabe; filtro 1 aprobado el 12 nov, ficha c2627a8; está en `cuerda-ok`. En el sitio desde el 13 nov, en `publicados.txt`. Falta el filtro 2, en pausa. Por revisar en el texto: si ABOK 46 es su único número. Redibujado tallado en la rama `claude/tanda1-simple-327c2b`, b27513c: apretado, la cuerda del nudo baja de 47,9 a 38,9 diámetros; Gabriel aprobó la hoja nueva: en `main` (bd97a82); la ficha cabe)
- [ ] Ocho (12 nov: en `modelado`, salió de la skill en T9; filtro 1 aprobado el 12 nov, ficha c2627a8; está en `cuerda-ok`. En el sitio desde el 13 nov, en `publicados.txt`. Falta el filtro 2, en pausa)
- [ ] Ocho doble (12 nov: Gabriel dice que es la gaza en ocho, de una sola gaza; las imágenes R1 a R5 de `entradas/ocho-doble` la atan, y desde la R6 siguen con el de dos gazas, que no va. Borrador en la rama `claude/tanda1-ocho-doble-ac4c81`, 8fe248a: 4 pasos sin fallas; los cruces 9 a 16, del seno por la vuelta, no se ven en las fotos. Redibujado tallado: apretado, baja de 160,6 a 145,0 diámetros. Gabriel aprobó la hoja: en `main` y en `modelado`; para que la ficha cupiera se acortaron los pasos 1 y 4, dos criterios de verificación, una precaución y una alternativa, y se quitó el error sin imagen del chicote corto, que ya dice la verificación. Filtro 1 aprobado el 12 nov, ficha c2627a8, con los cruces 9 a 16 confirmados; está en `cuerda-ok`. En el sitio desde el 13 nov, en `publicados.txt`. Falta el filtro 2, en pausa)
- [ ] As de guía español (13 nov: borrador en la rama `claude/dreamy-wozniak-5561ff`, 74bff22: 7 pasos y 15 cruces, sin fallas, con `dos_firmes`; la ficha cabe; apretado, baja de 164,8 a 143,9 diámetros. El error común, subir los lados al revés, no está comprobado con cuerda. Gabriel aprobó la hoja: en `main` y en `modelado`, la ficha cabe. Filtro 1 aprobado el 13 nov, ficha eb656c7, con el error confirmado; en `cuerda-ok` y en el sitio desde el 13 nov. Falta el filtro 2, en pausa)
- [ ] Mariposa alpina (12 nov: borrador en la rama `claude/tanda1-mariposa-ed24c1`, atada sobre la mesa. Redibujada tallada y con un paso 7, «Saca la gaza», con los cruces 11 a 14 que se leen en R10: sin él, la gaza quedaba encerrada bajo el cruce 1 y el apretado se la comía. 7 pasos y 14 cruces sin fallas, 7333d26; apretado, la cuerda del nudo baja de 167,0 a 142,5 diámetros y la gaza queda larga. Gabriel aprobó la hoja: en `main` y en `modelado`; para que la ficha cupiera se acortaron «para qué sirve» y el paso 1. Con `dos_firmes` (formato v1.2), sus dos extremos llevan «Firme» y no «Chicote», y el texto dice «el otro firme»; la cuerda y los cruces no cambian. Filtro 1 aprobado el 12 nov, ficha c2627a8; está en `cuerda-ok`. En el sitio desde el 13 nov, en `publicados.txt`. Falta el filtro 2, en pausa)
- [ ] Margarita (13 nov: borrador en la rama `claude/elegant-elion-0084bf`, b0b9629: 6 pasos y 10 cruces, sin fallas, con `dos_firmes`; la ficha cabe. Gabriel aprobó la hoja con su familia nueva, «De acortamiento», y su seguridad corta por lo que puede caer: en `main` y en `modelado`, la ficha cabe. Filtro 1 aprobado el 13 nov, ficha eb656c7; en `cuerda-ok` y en el sitio desde el 13 nov. Falta el filtro 2, en pausa)
- [ ] Arnés de hombre (13 nov: borrador en la rama `claude/suspicious-boyd-67faff`, d73fcf5: 5 pasos y 7 cruces, sin fallas, con `dos_firmes`; la ficha cabe. La fuente es una sola imagen con cinco dibujos, así que el filtro 1 importa más; ABOK 153 sin confirmar. Gabriel aprobó la hoja: en `main` y en `modelado`, la ficha cabe. Filtro 1 aprobado el 13 nov, ficha eb656c7; en `cuerda-ok` y en el sitio desde el 13 nov. Falta el filtro 2, en pausa)
- [ ] Silla de bombero (requiere D1) (13 nov: borrador en la rama `claude/tanda1-silla-c99584`, 36e68d4: 7 pasos y 18 cruces, sin fallas, con `dos_firmes`; la ficha cabe; apretado, baja de 187,3 a 174,5 diámetros. Son 7 pasos y no 6, porque cada paso resalta un solo tramo; el 5 y el 6 se pueden juntar. ABOK 1100 sin confirmar. Gabriel aprobó la hoja: en `main` y en `modelado`, la ficha cabe, y su seguridad dice que se practica sin carga o con un objeto (D1). Filtro 1 aprobado el 13 nov, ficha eb656c7; en `cuerda-ok` y en el sitio desde el 13 nov. Falta el filtro 2, en pausa)
- [x] Punto de control de la tanda 1 (13 nov)
  - [x] Todos los nudos de la tanda están en el sitio, con filtro 1 (13 nov; el filtro 2 sigue en pausa)
  - [x] Toda la suite pasa, sin regresiones en los nudos anteriores (13 nov: 398 pruebas)
  - [x] Revisión con Gabriel (13 nov: cerró el punto de control y pidió arrancar la tanda 2; siguen abiertos los números ABOK sin confirmar del simple, el arnés de hombre y la silla, el paso de preparar del ocho y el filtro 2)

#### Tanda 2: libres, dos cuerdas o dos extremos
- [ ] Rizo (14 nov: borrador en la rama `claude/friendly-ishizaka-2fd396`, ab4fe90: 5 pasos y 6 cruces sin fallas, con dos cuerdas, una por cada punta; la ficha cabe. Familia «De ligadura»; error, el nudo de vaca. Gabriel aprobó la hoja: en `main` y en `modelado`. Filtro 1 aprobado el 15 nov, ficha 6005d98; en `cuerda-ok` y en el sitio desde el 15 nov. Falta el filtro 2, en pausa)
- [ ] Pescador (el sencillo, como el manual de la Tropa; Gabriel, 13 nov) (14 nov: borrador en la rama `claude/lucid-poincare-388d17`, d0215af: 6 pasos sin fallas; la ficha cabe. Los encima/debajo salen de las fotos del doble, porque los dibujos del manual son muy chicos. Gabriel aprobó la hoja: en `main` y en `modelado`. Filtro 1 aprobado el 15 nov, ficha 6005d98, con los encima/debajo confirmados; en `cuerda-ok` y en el sitio desde el 15 nov. Falta el filtro 2, en pausa)
- [ ] Pescador doble (el de las imágenes de Animated Knots, después del sencillo; Gabriel, 13 nov) (14 nov: borrador en la misma rama, d8d7201: 6 pasos sin fallas; la ficha cabe, con imágenes chicas porque el nudo es ancho. Gabriel aprobó la hoja: en `main` y en `modelado`. Filtro 1 aprobado el 15 nov, ficha 6005d98; en `cuerda-ok` y en el sitio desde el 15 nov. Falta el filtro 2, en pausa)
- [ ] Nudo aguja (el del manual de la Tropa) (13 nov: Gabriel eligió un anfitrión nuevo para el destorcedor, un cilindro corto parado sobre la mesa, que puede servir también para la estaca del tensor ajustable. Es una tarea de código, como T5: su sesión propone el diseño, Gabriel lo aprueba y después se dibuja el nudo. 14 nov: Gabriel aprobó el diseño, `anfitrion: {tipo: destorcedor}` (formato v1.3); anfitrión y borrador en la rama `claude/nice-kepler-d00550`, 693d369 y 81d68f0; los 12 publicados quedan iguales. Falta que Gabriel revise la hoja. 15 nov: en `main` y en `modelado`, con el destorcedor (formato v1.3); los 12 publicados quedan iguales. Filtro 1 aprobado el 15 nov, ficha 6005d98, con las vueltas y el cruce 1 confirmados; en `cuerda-ok` y en el sitio desde el 15 nov. Falta el filtro 2, en pausa)
- [x] Punto de control de la tanda 2 (15 nov)
  - [x] Todos los nudos de la tanda están en el sitio, con filtro 1 (15 nov; el filtro 2 sigue en pausa)
  - [x] Toda la suite pasa, sin regresiones en los nudos anteriores (15 nov: 416 pruebas)
  - [x] Revisión con Gabriel (15 nov: cerró el punto de control y pidió arrancar la tanda 3 como se propuso; siguen abiertos los números ABOK sin confirmar, el paso de preparar del ocho y el filtro 2)

#### Tanda 3: sobre anfitrión
- [x] Menos tokens por borrador (15 nov: Gabriel aprobó las cuatro medidas; ver «Gastar menos tokens en los borradores» en el plan)
- [ ] Ballestrinque doble (*rolling hitch*, entrada en el manual de la Tropa) (15 nov: sobre el poste, decidido en el punto de control de la tanda 2; borrador en su propia sesión. 16 nov: Gabriel aprobó la hoja; en `main` y en `modelado`, con la versión del palo sobre el poste. Falta el filtro 1, con la ficha. Filtro 1 aprobado el 16 nov; en `cuerda-ok` y en el sitio desde el 16 nov. Falta el filtro 2, en pausa)
- [ ] Leñador o vuelta de braza (15 nov: sobre el poste; borrador en su propia sesión. 16 nov: Gabriel aprobó la hoja; en `main` y en `modelado`. Falta el filtro 1, con la ficha; las dudas son los cruces 1, 3, 4 y 6. Filtro 1 aprobado el 16 nov; en `cuerda-ok` y en el sitio desde el 16 nov. Falta el filtro 2, en pausa)
- [ ] Media llave y dos cotes (16 nov: sobre el poste; borrador en la rama `claude/tanda3-media-llave-c941f4`, 3c5b8dd, sin fallas y con la ficha que cabe. 16 nov: Gabriel aprobó la hoja; en `main` y en `modelado`. Falta el filtro 1, con la ficha; las dudas son el sentido de las vueltas al poste y el cruce 3. Filtro 1 aprobado el 16 nov; en `cuerda-ok` y en el sitio desde el 16 nov. Falta el filtro 2, en pausa)
- [ ] Fugitivo (16 nov: sobre el poste, de radio 4,5; borrador en la rama `claude/tanda3-fugitivo-44b52d`, 7acec93, sin fallas y con la ficha que cabe. 16 nov: Gabriel aprobó la hoja; en `main` y en `modelado`. Falta el filtro 1, con la ficha; las dudas son los cruces 3 a 7. Filtro 1 aprobado el 16 nov; en `cuerda-ok` y en el sitio desde el 16 nov. Falta el filtro 2, en pausa)
- [ ] Tensor (*trucker's hitch*) (16 nov: sobre el poste; borrador en la rama `claude/tanda3-tensor-6dc616`, 1063a4a, sin fallas y con la ficha que cabe. 16 nov: Gabriel aprobó la hoja, también esa versión; en `main` y en `modelado`. Falta el filtro 1, con la ficha. La fuente es el tensor de liberación rápida; las dudas son los cruces 3 a 6 y el remate, que no se dibuja. Filtro 1 aprobado el 16 nov; en `cuerda-ok` y en el sitio desde el 16 nov. Falta el filtro 2, en pausa)
- [ ] Tensor ajustable (*tautline hitch*, sobre una estaca) (15 nov: Gabriel aprobó el diseño de la estaca, `anfitrion: {tipo: estaca}` (formato v1.4); anfitrión y borrador en la rama `claude/tanda3-estaca-45866b`; los 16 publicados quedan iguales. 16 nov: Gabriel aprobó la hoja; en `main` y en `modelado`, con la estaca. Falta el filtro 1, con la ficha; la duda principal es el cruce 8, el remate. Filtro 1 aprobado el 16 nov; en `cuerda-ok` y en el sitio desde el 16 nov. Falta el filtro 2, en pausa)
- [ ] Constrictor (16 nov: sobre el poste, con el chicote; borrador en la rama `claude/tanda3-constrictor-0cc820`, 556c649, sin fallas y con la ficha que cabe. 16 nov: Gabriel aprobó la hoja; en `main` y en `modelado`. Falta el filtro 1, con la ficha; la duda es el cruce 3, la familia y el número ABOK. Filtro 1 aprobado el 16 nov; en `cuerda-ok` y en el sitio desde el 16 nov. Falta el filtro 2, en pausa)
- [ ] Nudo de liberación rápida (*mooring hitch*) (16 nov: sobre el poste; borrador en la rama `claude/tanda3-liberacion-rapida-a8d91f`, 2f2a044, sin fallas y con la ficha que cabe. 16 nov: Gabriel aprobó la hoja; en `main` y en `modelado`. Falta el filtro 1, con la ficha; la duda principal es el cruce 2, y después el 7 y el 9. Filtro 1 aprobado el 16 nov; en `cuerda-ok` y en el sitio desde el 16 nov. Falta el filtro 2, en pausa)
- [ ] Presilla de alondra (16 nov: sobre el poste, con el chicote; borrador en la rama `claude/tanda3-presilla-alondra-d2d429`, fd0adff, sin fallas y con la ficha que cabe. 16 nov: Gabriel aprobó la hoja; en `main` y en `modelado`. Falta el filtro 1, con la ficha; las dudas son el cruce 1 y el error común. Filtro 1 aprobado el 16 nov; en `cuerda-ok` y en el sitio desde el 16 nov. Falta el filtro 2, en pausa)
- [ ] Prusik (16 nov: libre, con dos cuerdas; borrador en la rama `claude/tanda3-prusik-c4499a`, 45368be, sin fallas y con la ficha que cabe. 16 nov: Gabriel aprobó la hoja; en `main` y en `modelado`. Falta el filtro 1, con la ficha; las dudas son los cruces 1 y 4, que traban el nudo, y los de la primera pasada. Filtro 1 aprobado el 16 nov; en `cuerda-ok` y en el sitio desde el 16 nov. Falta el filtro 2, en pausa)
- [x] Punto de control de la tanda 3 (16 nov)
  - [x] Todos los nudos de la tanda están en el sitio, con filtro 1 (16 nov; el filtro 2 sigue en pausa)
  - [x] Toda la suite pasa, sin regresiones en los nudos anteriores (16 nov: 457 pruebas)
  - [x] Revisión con Gabriel (16 nov: cerró el punto de control y aprobó la propuesta de la tanda 4, que está en el plan)

#### Tanda 4: plantillas
- [ ] Amarre redondo (17 nov: anfitrión `palos` y plantilla `amarre-redondo`, formato v1.6; 6 vueltas y 2 ahorcados, 7 pasos sin fallas. Gabriel aprobó imágenes y texto; en `modelado`. 17 nov: en `main` (bab9c59); los 26 publicados iguales y la suite pasa. Falta el filtro 1, con la ficha. 18 nov: filtro 1 aprobado (con fecha del 17 nov); en `cuerda-ok` y en el sitio desde el 18 nov. Falta el filtro 2, en pausa)
- [ ] Amarre diagonal (17 nov: plantilla `amarre-diagonal` y formato v1.5 en la rama `claude/tanda4-amarre-diagonal-065be5`; 9 pasos y el error sin fallas, 75 cruces; los 26 publicados iguales. 17 nov: Gabriel eligió 7 pasos y la ficha cabe. 17 nov: Gabriel aprobó imágenes, texto y los cambios al diseño; en `modelado`. Falta el filtro 1, con la ficha; ver «Cómo se hizo» del amarre diagonal en el plan. 17 nov: en `main` (bab9c59); los 26 publicados iguales y la suite pasa. 18 nov: filtro 1 aprobado (con fecha del 17 nov); en `cuerda-ok` y en el sitio desde el 18 nov. Falta el filtro 2, en pausa)
- [ ] Amarre trípode (17 nov: plantilla `amarre-tripode` sobre tres `palos`, formato v1.6; 6 vueltas y 2 ahorcados por hueco, 7 pasos sin fallas. Gabriel aprobó imágenes y texto; en `modelado`. 17 nov: en `main` (bab9c59); los 26 publicados iguales y la suite pasa. Falta el filtro 1, con la ficha. 18 nov: filtro 1 aprobado (con fecha del 17 nov); en `cuerda-ok` y en el sitio desde el 18 nov. Falta el filtro 2, en pausa)
- [ ] Refuerzo de cabo (17 nov: anfitrión `cabo` y plantilla `refuerzo-de-cabo`, formato v1.7; 7 pasos sin fallas. Gabriel aprobó imágenes y texto; en `modelado`. 17 nov: en `main` (bab9c59); los 26 publicados iguales y la suite pasa. Falta el filtro 1, con la ficha. 18 nov: filtro 1 aprobado (con fecha del 17 nov); en `cuerda-ok` y en el sitio desde el 18 nov. Falta el filtro 2, en pausa)
- [x] Construir con todos los núcleos (17 nov: `nudos/procesos.py` relaja a la vez los pasos, el error, el reverso y el apretado, y la suite construye una sola vez todos los nudos de `modelado` o más; con pytest-xdist, `-n 4 --dist loadfile`. En `main` (6a4028e): los 26 `modelo.json` publicados iguales byte a byte; tres imágenes difirieron en 1 nivel, dos salen iguales impresas solas y la del tensor ajustable sale igual desde 3843a16, así que la variación era de la referencia. La suite pasa: 583 pruebas y 1 se salta, en 13 min 28 s con otra sesión usando la computadora; las cuatro fichas de la tanda 4 se arman. Ver «Construir con todos los núcleos» en el plan)
- [ ] Adujado (17 nov: Gabriel aprobó el diseño. Plantilla `adujado`, la primera sin anfitrión, formato v1.8, en la rama `claude/adujado-8fbe75`; 4 senos y 4 vueltas, sin relajar, 7 pasos y el error sin fallas. Gabriel aprobó imágenes y texto; en `modelado` (eac11dd). 17 nov: en `main` (7a5ccdb), con el código en paralelo; los publicados iguales y la ficha cabe; ver «Cómo se hizo» del adujado en el plan. 18 nov: filtro 1 aprobado (con fecha del 17 nov); en `cuerda-ok` y en el sitio desde el 18 nov. Falta el filtro 2, en pausa)
- [ ] Puño de mono (17 nov: Gabriel aprobó el diseño. Plantilla `puno-de-mono` sin anfitrión, formato v1.9 (v1.8 en su rama), en la rama `claude/puno-de-mono-368ca9`; 3 vueltas por juego, 7 pasos y el error sin fallas, 57 cruces; los 30 publicados y de la tanda 4 iguales; la ficha cabe. 17 nov: Gabriel pidió los dedos dibujados y sin el paso del nudo simple: 6 pasos en dos dedos, sin fallas. Gabriel aprobó imágenes y texto; en `modelado` (126d0ec). 17 nov: en `main` (65f4fde), después del adujado, con el formato renumerado a v1.9; ver «Cómo se hizo» del puño de mono en el plan. 18 nov: filtro 1 aprobado (con fecha del 17 nov); en `cuerda-ok` y en el sitio desde el 18 nov. Falta el filtro 2, en pausa)
- [ ] Punto de control de la tanda 4

#### Tanda 5: anfitriones especiales
- [ ] Eslinga de barril
- [ ] Eslinga de andamio (requiere D1)
- [ ] Vuelta de cornamusa (*cleat hitch*, sobre una cornamusa)
- [ ] Punto de control de la tanda 5

### Fase 5: libro y primera edición

- [ ] T11 Material inicial: portada, "cómo leer una ficha", glosario, seguridad e índice (S, depende de D1 y la tanda 1)
- [ ] T12 Anexos de la Wak y de la Tropa (S, depende de D3 y T11)
- [ ] T13 Edición 1: PDF completo, colofón, registro de cambios, etiqueta en git e impresión (S, depende de la fase 4, T11 y T12)
- [ ] Punto de control final: edición 1 impresa y todos sus QR responden

**Propuesta de la tanda 5: anfitriones especiales (23 nov; Gabriel la aprobó el mismo día, con las respuestas que están al final).** Son tres nudos, y cada uno necesita un anfitrión nuevo: el barril, el tablón y la cornamusa. Ninguno necesita plantilla: los tres se dibujan con segmentos, como el ballestrinque sobre el poste, y su borrador lo escribe la skill `nudo-nuevo` cuando su anfitrión esté en `main`. Cada anfitrión es una tarea de código con la forma de T5 y del destorcedor: Gabriel aprueba su diseño, se programa, se comprueba con `referencia` y `comparar` que los 32 nudos hechos no cambian, y después se dibuja el nudo. Las medidas van en diámetros de cuerda y se ajustan al dibujar, como el radio del destorcedor.

Lo común a los tres:
- **La cuerda va pegada al sólido, no solo sobre la mesa.** El poste ya lo resuelve para un cilindro acostado: puntos `[x, ángulo]` que se densifican sobre su superficie, relajación sin gravedad a menos de 2,5 diámetros de él, cruces en su superficie desenrollada y el apretado con la penetración en cada ronda. El tablón es ese mismo camino con otro perfil, y la cornamusa y el barril lo reusan con otra forma. Por eso el primero que se programe separa del poste lo que depende de la forma (`punto`, la superficie desenrollada, `empujar` y `penetracion`) de lo que no (densificar, elevar en los cruces, relajar y comprobar), y los otros dos se apoyan en eso. Los nudos del poste tienen que quedar iguales byte a byte.
- **Los cantos se redondean.** En un canto vivo, la cuerda se dobla con radio 0,5 y el mínimo es 0,9. Los cantos del tablón y los bordes de la tapa y de la base del barril llevan un radio de 0,6, fijo en el código: la cuerda que los rodea se dobla con radio 1,1.
- **El as de guía de las eslingas no se dibuja.** Las dos eslingas terminan uniendo los extremos con un as de guía, por encima de la carga, para colgarla. Ese nudo va en el aire, y la escena no puede sostener cuerda en el aire. Pasa lo mismo que con el pescador doble que cierra el prusik: el último paso lo nombra en el texto y remite a su ficha, y los extremos quedan sobre la mesa, saliendo del encuadre.
- **Por detrás, cada anfitrión sigue a uno que ya existe:** el barril y la cornamusa, que no se voltean, se miran desde el otro lado, como el poste; el tablón se voltea como los palos.

**Eslinga de barril.** La entrada son 13 fotos de Animated Knots (*barrel hitch*: R1 a R8 son el primer método, y R9 a R13, el segundo) y la página 25 del manual de la Tropa. Las dos fuentes atan lo mismo:
- El barril se para sobre la cuerda, y los dos extremos suben por los costados y se cruzan sobre la tapa en un medio nudo.
- El medio nudo se abre, y sus dos asas bajan por el borde hasta abrazar el barril cerca de arriba.
- Los extremos se unen con un as de guía, y el barril se levanta.

Sobre el nombre: lo que Animated Knots llama *barrel sling* es otro nudo (el barril acostado, con una presilla de alondra; ABOK 2163), y la entrada no tiene fotos suyas. El del manual es el *barrel hitch* (ABOK 2176), y es el que se propone.
- **El anfitrión:** `anfitrion: {tipo: barril, radio: 6, alto: 10}`. Es un cilindro de eje vertical en x = y = 0, como el destorcedor y la estaca, pero aquí la cuerda le pasa por debajo, por el costado y por encima. Ninguno de los anfitriones que hay sirve: `Parado` empuja la cuerda solo hacia los lados, porque con él nunca pasa por encima.
  - Se apoya sobre la cuerda que pasa por debajo, así que su base queda a la altura 1, como el poste.
  - `radio` va de 3 a 12, y `alto` es de 4 o más. Con 6 y 10, y una cuerda de 8 mm, es una lata de 10 cm de ancho: más chica que un barril, pero con uno de verdad la cuerda se vería como un hilo en la ficha. El texto dice «un barril, un balde o una lata».
- **Los segmentos** son de tres clases:
  - Sobre la mesa, `[x, y]`, como siempre, también bajo el barril.
  - Sobre el costado, `{barril: [[ángulo, altura], ...]}`. El ángulo se mide alrededor del eje vertical: 0 hacia quien ata, 90 a la derecha, 180 al fondo y 270 a la izquierda. Como en el poste, no vuelve a 0, así que el sentido de cada vuelta queda escrito en los números. La altura se mide desde la mesa.
  - Sobre la tapa, `{tapa: [[x, y], ...]}`.
  - Se densifican sobre la superficie, como en el poste, y al pasar de una cara a otra la cuerda rodea el canto redondeado.
- **Cómo se construye:** por el camino del poste. Cerca del barril va sin gravedad (si no, el anillo resbalaría hasta la mesa), y con gravedad en los extremos que van sobre la mesa. Lo que entra en el barril sale por la cara más cercana: el costado, la tapa o la base. La medida es `penetracion_barril`, con el máximo de siempre, 0,05.
- **Los cruces** se buscan en tres zonas: el costado, en su superficie desenrollada (el arco alrededor del eje y la altura), donde encima es lo más lejos del eje, y la tapa y la mesa, desde arriba. Entre una zona y otra no se buscan, así que ningún cruce va justo en un canto.
- **Los pasos** son tres:
  1. «Pon el barril sobre la cuerda»: la cuerda va a lo largo de x por debajo del centro de la base, con los extremos hacia los lados. No tiene cruces.
  2. «Cruza los extremos sobre la tapa»: los extremos suben por los costados izquierdo y derecho y se cruzan sobre la tapa en un medio nudo flojo, con sus dos cruces cerca del borde, como en el primer dibujo del manual. Son los cruces 1 y 2: en uno, el extremo izquierdo va por encima, y en el otro, por debajo.
  3. «Baja las asas por el borde»: las dos asas bajan por el borde y abrazan el costado, a un diámetro y medio de la tapa. Los cruces quedan en el costado, a la izquierda y a la derecha, donde el extremo que sube se engancha con el asa que llega. Son los mismos dos cruces, pero bajan más de 2,5 diámetros, así que llevan etiquetas nuevas, 3 y 4, como los que se mueven en el paso de tirar del refuerzo de cabo. El texto termina: une los extremos con un as de guía por encima del barril y levanta despacio.
- **Los nombres:** «Firme» en el extremo izquierdo y «Chicote» en el derecho. Los dos extremos trabajan igual y al final los dos cargan. Se proponen así para no tocar el formato: con `dos_firmes`, los dos dirían «Firme».
- **El error común** (`invierte: [3]`, en el paso 3) es «Las asas sin enganchar». Con un cruce al revés, los extremos no se enganchan: solo se apoyan uno sobre otro. Al levantar, el anillo se abre y el barril se cae. En `otros` van dos: el anillo muy abajo (por debajo del centro, el barril se voltea) o muy arriba (se sale por el borde), y la cuerda que no pasa por el centro de la base.
- **Encuadre y terminado:** los pasos se miran a 40°, como siempre, y el encuadre abarca el barril y unos 8 diámetros de cuerda a cada lado. Un barril parado no se voltea: el nudo terminado se aprieta como sobre el poste y se mira por delante y desde el otro lado («Por detrás es como lo ves desde el otro lado del barril»). Los enganches quedan en los costados, de perfil. Si no se leen bien, se gira todo el nudo unos 30° en la especificación, sin tocar el código.
- **Escena y hoja:** de madera, como la estaca. La hoja de revisión lo dibuja color madera, con el costado desenrollado, como el tubo.
- **Seguridad (D1):** la eslinga levanta objetos, no personas. En `precauciones`: nadie se pone debajo de la carga, y se levanta despacio y parejo. No lleva `seguridad`.
- **El formato** suma el tipo `barril` y los segmentos `{barril: …}` y `{tapa: …}`. Es un cambio compatible, y su versión depende de cuándo entre (ver «El orden y las sesiones», abajo).

**Eslinga de andamio.** La entrada es una sola imagen con cuatro dibujos, su `info.txt` y la página 25 del manual de la Tropa. Los «usos comunes» del `info.txt` son de otro nudo (un mosquetón, un anzuelo) y no se usan. Las dos fuentes atan lo mismo:
- Se dan dos vueltas y media al tablón, de modo que la cuerda pasa tres veces por la cara de arriba: la 1, la 2 y la 3, desde el firme hacia la punta del tablón.
- La 1 pasa por encima de la 2 y queda entre la 2 y la 3.
- La 2 pasa por encima de la 1 y de la 3, por la punta del tablón y por debajo de él.
- Se tira de los dos extremos, que suben uno por delante y otro por detrás del tablón y se unen arriba con un as de guía.

Para colgar un tablón se ata una eslinga en cada punta.
- **El anfitrión:** `anfitrion: {tipo: tablon, ancho: 12, grueso: 3, largo: 30}`. Es una tabla acostada a lo largo de x, con los cantos redondeados. La punta está en x = 0, a la derecha, hacia donde avanzan las vueltas, y el resto sigue hacia x negativo hasta `-largo`, como el cabo.
  - Va centrada en y = 0. Se apoya sobre la cuerda que pasa por debajo, así que su cara de abajo queda a la altura 1, como el poste.
  - `ancho` y `grueso` son de 2 o más. Con una cuerda de 8 mm es una tabla de 10 × 2,4 cm.
  - Reusa el poste: es el mismo camino con otro perfil. Los segmentos sobre el tablón se escriben `{tablon: [[x, ángulo], ...]}`, como en el poste: 0 arriba, 90 hacia quien ata, 180 abajo y 270 atrás, sin volver a 0. El ángulo se reparte parejo a lo largo del contorno, así que 0, 90, 180 y 270 caen en el medio de cada cara.
- **Construcción y cruces:** como en el poste. La medida es `penetracion_tablon`. Los cruces se buscan en la superficie desenrollada (x y el largo a lo largo del contorno), donde encima es lo más lejos de la superficie del tablón, no del eje. Los de la mesa se buscan desde arriba.
- **Los pasos** son cuatro:
  1. «Da dos vueltas y media al tablón»: el firme llega por delante, sobre la mesa, y sube por la cara de delante. Las tres pasadas por arriba van a unos 2,5 diámetros una de otra, cerca de la punta, y el chicote cae por detrás. No tiene cruces: las vueltas van una junto a otra.
  2. «Pasa la 1 por encima de la 2»: la 1 sube sobre la 2 y queda entre la 2 y la 3. Tiene el cruce 1, arriba, con la 1 sobre la 2, y probablemente el 2, debajo del tablón, donde se cruzan los tramos de abajo de la 1 y la 2. El borrador los cuenta.
  3. «Pasa la 2 por encima de la 1 y de la 3»: el seno de la 2 sale hacia la punta, por encima de la 1 y la 3, y queda sobre la mesa, más allá de la punta del tablón, como en el tercer dibujo de la entrada. Son los cruces 3 a 6: cada rama del seno pasa sobre la 1 y sobre la 3.
  4. «Mete el seno por debajo y tira de los extremos»: el seno da la vuelta a la punta y queda debajo del tablón, abrazando la 1 y la 3. Sus cruces bajan de la cara de arriba a la de abajo, más de 2,5 diámetros, así que llevan etiquetas nuevas, de la 7 a la 10, como en el barril. El texto termina: une los extremos con un as de guía por encima del tablón, y ata otra eslinga igual en la otra punta.
- **Los nombres:** «Firme» en el extremo de delante y «Chicote» en el de detrás.
- **El error común** (`invierte: [3, 4, 5, 6]`, en el paso 3) es «La 2 por debajo»: el seno pasa por debajo de la 1 y la 3, no las aprieta, y el tablón resbala o se voltea. Se ve desde arriba, porque en ese paso el seno todavía va sobre la cara de arriba. En `otros` van dos: las vueltas muy separadas o lejos de la punta, y colgar el tablón de una sola eslinga.
- **Encuadre y terminado:** el encuadre abarca la punta del tablón y unos 12 diámetros hacia dentro. El nudo terminado se aprieta como sobre el poste y se voltea con el tablón como la página de un libro, como sobre los palos: es un giro rígido, así que la secuencia no cambia. Por detrás se ve la cara de abajo, la que en los pasos queda contra la mesa, donde el seno abraza las vueltas. La ficha dice: «Por detrás es como lo ves si volteas el tablón como la página de un libro».
- **Escena y hoja:** de madera. Se corta en el encuadre, como el cabo, y la hoja lo dibuja color madera.
- **Seguridad (D1):** D1 dice que la eslinga de andamio se practica sin carga o con un objeto. La ficha lleva `seguridad`: en las actividades del grupo no sostiene personas, ni como andamio ni como columpio. Sirve para colgar un tablón como repisa o para subir materiales. Los andamios colgantes de trabajo los arma gente capacitada, con equipo certificado. El manual de la Tropa dice que sirve para subir «hasta personas»: eso no va en la ficha ni en el anexo.
- **El formato** suma el tipo `tablon` y los segmentos `{tablon: …}`.

**Vuelta de cornamusa.** La entrada son 9 fotos (R1 a R9), una vuelta sobre una cornamusa de driza, y su `info.txt`:
- El firme llega a lo largo de la cornamusa y pasa por debajo del cuerno lejano.
- Da la vuelta al pie por debajo del otro cuerno.
- Cruza por encima en diagonal hacia el cuerno lejano y pasa por debajo de él.
- Vuelve en otra diagonal, que cruza a la primera: es el ocho.
- Termina con un cote: una gaza torcida que se engancha en el cuerno cercano, con el chicote por debajo.

El `info.txt` dice que se suelen dar más diagonales que una y que lo esencial es poder soltarla rápido.
- **El anfitrión:** `anfitrion: {tipo: cornamusa, largo: 16, radio: 1}`. Va fija a la mesa, a lo largo de x y centrada en x = y = 0. Con una cuerda de 10 mm es una cornamusa de 16 cm.
  - Los cuernos son una barra de radio `radio`, con las puntas redondeadas. Su eje queda a la altura 1,6 + `radio`, así que bajo cada cuerno queda un hueco de 1,6 diámetros por donde pasa la cuerda.
  - El pie es un bloque en el medio, de 5 diámetros de largo (fijo en el código) y del ancho de la barra, que va de la mesa a la barra. Por ahí no pasa la cuerda.
  - Reusa del poste la forma de escribir lo que pasa sobre la barra, y del destorcedor, la de buscar los cruces desde arriba.
- **Los segmentos:** lo que va bajo los cuernos y alrededor del pie va sobre la mesa, `[x, y]`, y lo que pasa por encima de la barra, `{cornamusa: [[x, ángulo], ...]}`, como en el poste, con el ángulo solo por arriba, entre 90 y −90. Un punto de la mesa bajo el pie es un error al cargar.
- **Construcción:** por el camino del poste, sin gravedad cerca de la cornamusa. Lo que entra en la barra o en el pie sale por la cara más cercana. La medida es `penetracion_cornamusa`.
- **Los cruces se buscan todos desde arriba,** como sobre la mesa: la cornamusa es baja, y donde un tramo pasa sobre un cuerno y otro por debajo de él, hay un cruce de verdad, con encima el de arriba. Es el primer nudo sobre un anfitrión con cruces entre un tramo sobre el anfitrión y uno sobre la mesa, que está en «Lo que se agregará». Donde la cuerda baja casi vertical por el costado de la barra, dos pasadas a menos de 3 diámetros a lo largo de la cuerda no cuentan como cruce, como en el tubo. Si desde arriba no alcanza, lo que va sobre la barra se busca en su superficie desenrollada, como en el poste, y se ve con Gabriel.
- **La orientación:** en las fotos, la cornamusa está a lo largo de y y la driza baja desde el fondo. Así, el cuerno de delante taparía el hueco del de atrás. Se propone ponerla a lo largo de x, con el firme desde la izquierda, por delante de ella, como una driza que baja paralela; el cuerno lejano es el derecho.
- **Los pasos** son cinco. El borrador cuenta los cruces con las fotos: son unos diez.
  1. «Pasa la cuerda por debajo del cuerno lejano»: el firme pasa bajo el cuerno derecho, de delante hacia atrás. No tiene cruces.
  2. «Rodea el pie por debajo del otro cuerno»: la cuerda va por detrás hasta el cuerno izquierdo, pasa por debajo de él hacia delante y cruza sobre el firme (cruce 1).
  3. «Cruza por encima hacia el cuerno lejano»: va en diagonal por encima de la barra, desde delante a la izquierda hasta detrás a la derecha, y pasa bajo el cuerno derecho, más cerca de la punta que la primera vez. Cruza sobre el tramo de detrás.
  4. «Vuelve a cruzar por encima»: va en diagonal hacia el cuerno izquierdo, cruza sobre la primera diagonal en el medio de la barra y pasa bajo el cuerno izquierdo.
  5. «Engancha un cote en el cuerno»: tuerce una gaza de modo que el chicote quede por debajo y engánchala en el cuerno izquierdo. La gaza pasa sobre el cuerno, encima de lo que va debajo de él.
- **Los nombres:** «Firme» en el que viene de la carga (la driza o el cabo del bote) y «Chicote» en el que queda suelto.
- **El error común** (`invierte`, los cruces del cote, en el paso 5) es «El cote al revés»: si la gaza se tuerce hacia el otro lado, el chicote queda encima, no se traba y la vuelta se suelta. En `otros` van dos: empezar por el cuerno cercano, y llenarla de cotes o de vueltas, que se atasca y no se suelta rápido.
- **Encuadre y terminado:** el encuadre abarca la cornamusa y unos 6 diámetros alrededor. El nudo terminado se aprieta y se mira como sobre el poste: por delante y desde el otro lado («Por detrás es como lo ves desde el otro lado de la cornamusa»).
- **Escena y hoja:** de metal gris, como el destorcedor.
- **Seguridad:** D1 no aplica. En `precauciones`: con carga, los dedos no van entre la cuerda y la cornamusa.
- **El formato** suma el tipo `cornamusa` y los segmentos `{cornamusa: …}`.

**El orden y las sesiones.** Se propone una sola sesión para los tres anfitriones, uno detrás de otro, y no tres en paralelo:
- **Los tres tocan el mismo código, no solo las mismas listas.** Los tres extienden el camino del poste (`construir_paso`, `_curva` y `_cruces` de `nudos/anfitrion.py`, la relajación y el apretado). En la tanda 4, los palos y el cabo se programaron en paralelo y al integrar chocaron solo en listas (los anfitriones, la escena, la hoja, el formato), porque cada uno tenía su propio camino. Aquí, tres sesiones separarían del poste lo que depende de la forma tres veces y de tres maneras, y al integrar habría que rehacer el diseño, no juntar listas.
- **Cada cambio al camino del poste toca los nudos ya hechos sobre él,** como el ballestrinque. Con una sesión, se comprueba con `referencia` y `comparar` una vez por anfitrión, sobre lo mismo.
- **El paralelo casi no acorta la tanda:** lo que marca el ritmo es el filtro 1, que Gabriel hace de a un nudo, y una sesión que ya tiene el poste en contexto hace el segundo y el tercer anfitrión más rápido.

El orden: primero el tablón, que es el poste con otro perfil (ahí se separa lo que depende de la forma); después la cornamusa, que reusa la barra del poste y busca los cruces desde arriba, y al final el barril, el más distinto, con su eje vertical y su tapa. Cada anfitrión sube el formato una versión: el tablón, la v1.11; la cornamusa, la v1.12, y el barril, la v1.13. La v1.10 es `dos_firmes` por cuerda, para el prusik. La sesión de código va con el modelo grande y el esfuerzo de siempre, y se detiene después de cada anfitrión para que Gabriel lo vea. El borrador de cada nudo puede ir en una sesión aparte, con esfuerzo medio, apenas su anfitrión entra a `main`: solo toca su especificación, así que no choca con el código del siguiente.

**Preguntas para Gabriel:**
1. **Barril, el método:** ¿el del manual, con el medio nudo abierto sobre la tapa, o el segundo de Animated Knots, con el medio nudo tendido en el suelo y el barril encima? Se propone el del manual.
2. **Barril, el nombre:** ¿va «Eslinga de barril», como en el manual, con el ABOK 2176 del *barrel hitch*? El *barrel sling* de Animated Knots es otro nudo.
3. **Las dos eslingas, el as de guía:** ¿está bien que no se dibuje y que el último paso remita a su ficha?
4. **Las dos eslingas, los nombres:** ¿«Firme» y «Chicote», o los dos extremos como firmes?
5. **Andamio, la cara de abajo:** la entrada no muestra cómo queda el seno 2 bajo el tablón, y de eso dependen el paso 4 y el terminado por detrás. ¿Puedes atarla en una tabla y dejar en `entradas/eslinga-de-andamio/` unas fotos de arriba y de abajo?
6. **Andamio, D1:** ¿confirmas que la ficha dice que no se usa ni como andamio ni como columpio para personas, y que se practica sin carga o con un objeto?
7. **Cornamusa:** ¿a lo largo de x, con el firme desde la izquierda, y con dos diagonales antes del cote, como en las fotos?
8. **Sesiones:** ¿una sola sesión de código para los tres anfitriones, en el orden de arriba?

**Las respuestas de Gabriel (23 nov):**
- Las preguntas 1, 2, 3, 6, 7 y 8 van como se recomienda: el método del manual, «Eslinga de barril» con el ABOK 2176, el as de guía sin dibujar, la seguridad del andamio tal como está, la cornamusa a lo largo de x con dos diagonales antes del cote, y una sola sesión de código, empezando por el tablón.
- Pregunta 4: las dos eslingas llevan «Firme» y «Chicote».
- Pregunta 5: no habrá fotos de la eslinga de andamio. La sesión deduce la cara de abajo del tablón, y Gabriel la revisa en la hoja y en el filtro 1.
- La v1.10 del formato ya es `dos_firmes` por cuerda, para el prusik, así que los anfitriones son la v1.11 (el tablón), la v1.12 (la cornamusa) y la v1.13 (el barril).

**Cómo se hizo el tablón (23 nov; falta que Gabriel lo vea).** Está como en la propuesta, en la rama `claude/tanda-5-propuesta-7431fd`, salvo lo que sigue.
- **El camino del poste no se partió en dos:** bastó con que el tablón (`Tablon`, en `nudos/anfitrion.py`) tenga la misma cara que el poste. Su `rb` es el radio de un círculo del mismo perímetro que el contorno que sigue el eje de una cuerda que lo toca, y `cilindricas` da como «distancia al eje» rb más lo que el punto se aleja de ese contorno. Con eso, `_curva`, `_cruces`, `construir_paso` y `apretar_paso` sirven igual, sin cambiar: solo eligen el sólido con `sobre_superficie`. La cornamusa y el barril no podrán hacer lo mismo del todo (la cornamusa busca los cruces desde arriba y el barril tiene tres zonas), así que lo que dependa de la forma se separa cuando llegue su turno.
- **El sólido:** empuja y mide la penetración en 3D, con los cantos redondeados también en la punta. `Anfitrion` lleva ahora `ancho` y `grueso`, y `radio` es opcional, porque el tablón no lo tiene. Los segmentos sobre él se escriben `{tablon: …}` (`CLAVE_SOBRE`, en `nudos/spec.py`).
- **Por detrás** se voltea el nudo apretado con el tablón, como los palos (`Tablon.voltear`). La hoja de revisión lo dibuja además en `revision`, porque ahí es donde Gabriel revisa la cara de abajo de la eslinga.
- **El nudo de prueba** (`tests/test_tablon.py`) es el ballestrinque de `specs/` sobre un listón de 4 × 2,4, corrido 8 diámetros hacia dentro: los mismos segmentos, con `{tablon: …}`. Construye sin fallas. Con un listón de 4 × 2, el error común quedaba en el límite de separación (0,97).
- **Los nudos hechos no cambian.** La referencia se armó desde `main` (9898f79) en un worktree aparte. Los 32 `modelo.json` son iguales byte a byte. Tres nudos (el pescador, el pescador doble y el prusik) diferían en 1 nivel en 1 a 12 píxeles, también con `--reimprimir`. Impresos otra vez desde 9898f79, salen iguales a la rama, así que la variación era de la primera corrida de referencia.
- **Pasan 658 pruebas y 1 se salta** (`tests/test_tablon.py` es nueva).
- **Gabriel, al ver las imágenes (23 nov): «el tablón se confunde con un poste».** Las imágenes eran las del ballestrinque sobre el listón angosto, y los cantos iban redondeados con radio 0,6. Pidió quitarlos. Vivos del todo no pueden ir: la cuerda que pasa por un canto vivo se dobla con radio 0,5, y el mínimo es 0,9. `CANTO` bajó a 0,45, lo menos que se puede con algo de holgura (la cuerda se dobla con 0,95), y la escena dibuja las testas más oscuras, como madera cortada a través de la veta. Para verlo con las medidas de la propuesta, `tests/test_tablon.py` lleva otro nudo de prueba: las dos vueltas y media del primer paso de la eslinga sobre un tablón de 12 × 3, sin fallas.
- **Gabriel aprobó el tablón el 23 nov** y pidió seguir con la cornamusa. El borrador de la eslinga de andamio puede ir en su sesión apenas el tablón esté en `main`.

**Cómo se hizo la cornamusa (23 nov; falta que Gabriel la vea).** En la misma rama, como en la propuesta, salvo lo que sigue.
- **La barra se apoya en la cuerda, como el poste.** La propuesta dejaba bajo cada cuerno un hueco de 1,6 diámetros. Así, la cuerda que baja de la barra para pasar bajo un cuerno se doblaba con radio 0,13, porque tenía que bajar y meterse debajo en muy poco espacio. Con el hueco de una cuerda (`HUECO_CORNAMUSA` = 1, en `nudos/spec.py`), el eje de la barra queda a `radio + 1`, como el del poste. Entonces la cuerda puede rodear un cuerno como a un poste: `{cornamusa: [[x, ángulo], ...]}` vale para cualquier ángulo, no solo por encima de la barra. Solo no puede rodearla por debajo donde está el pie, ni pasar por el pie sobre la mesa: los dos son errores al cargar.
- **El sólido** (`Cornamusa`, en `nudos/anfitrion.py`) tiene el `punto` del poste y una `cilindricas` que mide la distancia a la barra con sus puntas redondas. Así, más allá de un cuerno hay gravedad: con la del poste, que es un cilindro infinito, la cuerda que daba la vuelta junto a la punta quedaba sin gravedad y se arrugaba. Empuja fuera de la barra y del pie, que visto desde arriba tiene las puntas redondas.
- **Los cruces se buscan desde arriba** (`Cornamusa.cruces`), sin contar dos pasadas a menos de 3 diámetros a lo largo de la cuerda. `construir_paso` y `apretar_paso` los piden con `_buscar`, que para el poste y el tablón sigue usando `_cruces`. Al construir no se eleva un cruce cuyas dos pasadas ya están separadas en altura, como una sobre un cuerno y otra por debajo (`Cornamusa.separados`). Esto vale solo para la cornamusa.
- **Al dibujar:** la cuerda que sube de la mesa a la barra necesita llegar con espacio, unos 2,5 diámetros. Al bajar, tiene que salir por debajo del cuerno, no por su frente: rodeando el frente, la relajación la dejaba caer a la mesa y el sobrante se arrugaba. Está en el formato, para el borrador.
- **El nudo de prueba** (`tests/test_cornamusa.py`) no es del libro: el firme sube a la barra y la cruza en diagonal, rodea el cuerno derecho por debajo y, en el paso 2, vuelve por delante y pasa bajo el cuerno izquierdo, por debajo de la diagonal. Construye sin fallas. Sus imágenes están en `revision/cornamusa/`, fuera de git.
- **Los nudos hechos no cambian:** los 32 `modelo.json` son iguales byte a byte a la referencia de 9898f79. Seis nudos diferían en 1 o 2 niveles en 1 a 12 píxeles al imprimir los 32 juntos. Reimpresos, o impresos desde 9898f79 o solos, salen iguales: es la variación del navegador.
- **Pasan 675 pruebas y 1 se salta** (`tests/test_cornamusa.py` es nueva).
- **Gabriel aprobó la cornamusa el 23 nov** y pidió seguir con el barril.

**Cómo se hizo el barril (23 nov).** En la misma rama, como en la propuesta, salvo lo que sigue.
- **El sólido** (`Barril`, en `nudos/anfitrion.py`) es un cilindro parado con la base a la altura 1 y los bordes de la tapa y de la base redondeados con radio 0,6 (`CANTO_BARRIL`, en `nudos/spec.py`). Empuja la cuerda fuera de él por la cara o el borde más cercano, y su «distancia al eje» es la de la superficie más rb, así que cerca del barril no hay gravedad, también sobre la tapa y bajo la base.
- **Lo que depende de la forma va en el barril:** su curva (`Barril.curva`), cómo se separa el tramo de encima en un cruce (`separar`: hacia arriba en la mesa, hacia afuera de la superficie en el barril) y los cruces (`cruces`). `_curva` y `construir_paso` los usan si el sólido los tiene; el poste, el tablón y la cornamusa siguen por su camino de siempre.
- **Al pasar de una cara a otra, la cuerda rodea el borde sola,** en el ángulo del punto del costado más cercano: sube por el costado hasta el borde, lo rodea y sigue por la tapa, o sale por el borde de la base si el punto de la mesa está debajo del barril. Desde la mesa, fuera del barril, sube sola. De la tapa a la mesa sin pasar por el costado es un error al cargar, y también un punto del costado fuera de los bordes o de la tapa fuera de su parte plana.
- **Las zonas** de cada punto son la mesa, el costado, la tapa o un borde. Los cruces se buscan en las tres primeras, como en la propuesta; en los bordes, no.
- **En la especificación,** el costado se escribe `[ángulo, altura]`: los grados van primero, al revés que en el poste. Los segmentos `{tapa: …}` llevan `tapa` en `Segmento` y en `Paso`.
- **La hoja** lo dibuja color madera y, como el tubo, lleva su costado desenrollado, con el frente en el medio (`python -m nudos hoja` y `revision`).
- **El nudo de prueba** (`tests/test_barril.py`) no es del libro: el firme pasa por debajo del barril, sube, cruza la tapa dos veces (un cruce en la tapa) y rodea el costado sobre la subida (un cruce en el costado). Construye sin fallas a la primera. Sus imágenes están en `revision/barril/`, fuera de git, con la hoja y el costado desenrollado.
- **Los nudos hechos no cambian:** los 32 `modelo.json` son iguales byte a byte a la referencia de 9898f79. Las imágenes que diferían en 1 nivel en 1 a 4 píxeles salen iguales impresas desde 9898f79 (el pescador, el pescador doble, el prusik y la presilla de alondra) o reimpresas: es la variación del navegador.
- **Pasan 692 pruebas y 1 se salta** (`tests/test_barril.py` es nueva).
- **Gabriel, al ver las imágenes (23 nov): «¿puedes hacerlo más estilo cubeta?»,** con la foto de una cubeta de plástico roja con la tapa blanca. Ahora el barril tiene forma de cubeta, también para la cuerda: se angosta hacia la base (`FONDO_CUBETA`, el 86 %), arriba tiene una banda que sobresale (`BANDA_CUBETA`, `ESCALON_CUBETA`) con dos ranuras, que solo se dibujan y van hacia dentro, y la tapa, crema. Su forma es un perfil en el plano (distancia al eje, altura) que se gira alrededor del eje (`Barril._perfil`): el sólido mide la distancia a ese perfil, y la cuerda va por el meridiano a 1,1 de él (`Barril._contorno`), tanto en el costado como al rodear los bordes. Roja, en gris la cubeta se oscurecía tanto como la cuerda azul, y los anillos del costado no se veían; naranja y rojo claro, igual. Amarilla y blanca quedan claras en gris, y Gabriel eligió amarilla el 23 nov (las pruebas están en `revision/barril/_colores*.png`). El asa no va: la cuerda pasaría por ella. Este cambio toca solo el barril (su clase, su parte de la escena y de la hoja), así que no se volvió a armar `referencia`; pasan otra vez 692 pruebas y 1 se salta.
- **Gabriel aprobó el barril como cubeta amarilla el 23 nov.** El código de la tanda 5 está hecho: el tablón, la cornamusa y el barril, en la rama `claude/tanda-5-propuesta-7431fd`. Falta que la gestora la integre en `main`; después, los tres borradores pueden ir cada uno en su sesión, con esfuerzo medio.

**Los tres borradores de la tanda 5 (23 de noviembre de 2026).** El código entró a `main` con un merge (4e85c64): los 32 nudos hechos salieron iguales con `referencia` y `comparar` (tres imágenes con variación del navegador salieron iguales al reimprimirlas) y pasaron 692 pruebas. Los borradores se escribieron en tres sesiones con esfuerzo medio. La eslinga de andamio se corrigió con fotos de Gabriel, y la de barril se rehizo siguiendo una animación. Gabriel aprobó los tres y pasaron a `modelado` (a466e91); con ellos, los 36 nudos de la edición 1 tienen especificación. Ese mismo día los ató con las fichas, pasaron el filtro 1 y se publicaron (c10d55a, `gh-pages` 12328d5).

**Punto de control de la tanda 5 (23 de noviembre de 2026; Gabriel lo cerró el mismo día):**
- **Los tres nudos están en el sitio** y en `cuerda-ok`, con su filtro 1. El sitio tiene 35 nudos; ninguno llega a `publicado`, porque el filtro 2 sigue en pausa.
- **La suite pasa:** 695 pruebas, y 1 se salta.
- **Lo que queda de la fase 4:** T8, la cabeza de turco, que Gabriel retoma con otro método de entrada (`nudo_cabeza_de_turco.pdf` e `images.webp`).
