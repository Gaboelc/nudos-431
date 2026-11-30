# Plan de implementación: Libro de nudos del Grupo 431

## Resumen

Un solo libro de nudos para la Wak y la Tropa del Grupo 431, impreso por ediciones, que reemplaza al manual v1.2. Cada nudo es una especificación de datos. De ella salen la geometría 3D, las imágenes de impresión, el visor web y la ficha del PDF. La IA interviene en un solo paso, que es convertir las imágenes de referencia en un borrador de especificación. Cada ficha pasa dos filtros humanos antes de publicarse. La primera edición lleva 36 nudos: eran 35 hasta que el pescador pasó a dos fichas, el 13 de noviembre de 2026.

**Ubicación:** el repositorio es [`Gaboelc/nudos-431`](https://github.com/Gaboelc/nudos-431). La carpeta `A:\Scouts\06 Identidad\Diseños Propios\Libro Nudos` es una copia que se actualiza al final de cada sesión, y es el único lugar donde viven las imágenes de `entradas/`.

## Intención confirmada

- **Éxito:** alguien que nunca ha hecho un nudo lo ata bien solo con la ficha impresa, sin que un dirigente le explique.
- **Para quién:** Tsurís y scouts de Tropa, con el mismo texto para ambos y sin simplificar.
- **Ficha:**
  - Nombre, con los dos nombres cuando las secciones lo llaman distinto.
  - Familia, para qué sirve y materiales.
  - Pasos en 3D.
  - El error más común junto al correcto.
  - El nudo terminado desde dos ángulos.
  - Verificación, escrita como criterios observables.
  - Seguridad, cuando aplique.
- **Anexos:** uno por sección, con los nudos de su progresión y quién los valora.
- **Formatos:** el impreso por ediciones es el principal. El digital es el PDF más un visor 3D por nudo, enlazado con QR desde la ficha. Desde el 23 de noviembre de 2026, cada nudo tendrá también un video de cómo atarlo, en su visor y en redes (fase 5).
- **Fuentes:** Animated Knots y el manual de la Tropa son entrada, nunca contenido.
- **Restricciones:**
  - No hay fecha límite.
  - Los QR se mantienen estables entre ediciones.
  - Las fichas no usan términos propios de ninguna sección.
  - Una fuente nueva no obliga a cambiar el flujo.
- **Fuera de alcance:**
  - Material de las fuentes dentro del libro.
  - Una app con 3D que funcione sin conexión.
  - Venta o distribución fuera del grupo.
  - Versiones simplificadas por edad.

## Decisiones de arquitectura

1. **La especificación de cada nudo es la fuente de verdad.** Hay un archivo YAML por nudo en `specs/`, y todo lo demás se deriva de ahí. Una edición nueva es volver a construir el libro. Una fuente nueva solo cambia cómo se escribe la especificación.
2. **La topología se declara y se prueba.** Cada paso declara su secuencia de cruces, es decir, qué tramo pasa por encima en cada cruce. Después de relajar la geometría, una prueba recalcula esa secuencia y la compara con la declarada. Es la única prueba que detecta un encima/debajo equivocado.
3. **Hay dos tipos de generadores.**
   - **Libre:** del trazado y la secuencia de cruces sale el modelo 3D, que luego se relaja con física simple. Así funciona el prototipo del as de guía, y se amplía a varias cuerdas y a objetos anfitriones.
   - **Plantilla:** genera vueltas regulares a partir de medidas. Sirve para los amarres, la cabeza de turco, el puño de mono, el adujado y el refuerzo de cabo.
4. **La IA trabaja en un solo paso y con revisión.** Convierte imágenes y descripción en un borrador de especificación. Nada se procesa en lote sin revisión antes del Punto de control C.
5. **Una sola escena 3D sirve para el visor y para la impresión.** La escena three.js del prototipo genera también las imágenes de impresión con Chrome sin interfaz. Si la página impresa no se lee bien, la alternativa es Blender con la misma geometría. Se decide en el Punto de control A.
6. **El libro se arma en HTML/CSS y se exporta a PDF con Chrome.** Reemplaza el armado con `docx` del v1.2. Usa las mismas herramientas que el visor y da control fino del diseño impreso. A cambio, ya no se edita en Word: los cambios se hacen en las especificaciones y las plantillas.
7. **Los visores viven en direcciones permanentes.** El sitio se publica en GitHub Pages bajo `/<slug>/`. Un slug que ya tiene un QR impreso no cambia nunca, y una prueba lo vigila contra `publicados.txt`.
   - El sitio se construye en la sesión y `scripts/publicar.sh` lo sube a la rama `gh-pages`, siempre desde un `main` ya subido. Así lo publicado es exactamente lo que se revisó, y no hace falta GitHub Actions.
   - three.js y las fuentes van dentro del sitio, con versión fija. El visor no depende de ningún servicio externo mientras existan los QR impresos.
   - El sitio no acepta imágenes ni archivos fuera de una lista corta de tipos, y no se publica si algún nudo tiene fallas.
   - Desde el 11 de noviembre de 2026, el sitio lleva solo los nudos de `publicados.txt`: publicar un nudo es agregarlo a esa lista, así que ninguna dirección queda en línea sin estar protegida.
8. **El flujo se opera desde la app de Claude,** en conversaciones del proyecto Scouts y con la computadora de Gabriel vinculada.
   - GitHub es la fuente de verdad. Desde el 10 de noviembre de 2026, la carpeta del libro en `A:\` es un clon de git y tiene todo, también el venv (`.venv/`): cada sesión empieza con `git pull` ahí y termina subiendo los cambios (detalles en `CLAUDE.md`). Antes cada sesión clonaba el repositorio, armaba su venv y al final copiaba los cambios a `A:\`, y eso le costaba varios minutos.
   - Una skill de Claude, `nudo-nuevo`, contiene el procedimiento. Vive en el repositorio, en `.claude/skills/nudo-nuevo/`, y Claude Code la carga en cada sesión que trabaja en él.
   - Se trabaja desde la pestaña Code de la app de Claude.
   - Los subagentes en paralelo entran solo en la fase 4.
9. **Cada nudo tiene estado y registro de pruebas, sin nombres.** El estado avanza así: `borrador → modelado → cuerda-ok → novato-ok → publicado`. Cada filtro se registra con fecha, rol del probador y un código anónimo, nunca con su nombre.
10. **Las fuentes nunca entran al repositorio publicado.** La carpeta `entradas/` queda fuera de git, y el sitio y el libro se construyen solo desde las especificaciones.

## Estructura propuesta del repositorio

```
nudos-431/
  specs/            una especificación YAML por nudo (fuente de verdad)
  entradas/         imágenes de referencia por nudo (fuera de git)
  nudos/            paquete Python: especificación, cruces, generador libre,
                    anfitriones, plantillas, exportación, ficha, libro
  render/           escena three.js compartida (visor e impresión)
  sitio/            plantillas y página del visor; three.js y fuentes en sitio/vendor/
  scripts/          publicar.sh: sube el sitio a la rama gh-pages
  libro/            plantillas HTML/CSS de ficha, inicio, glosario y anexos
  config/           vocabulario controlado y términos propios de cada sección
  tests/            pruebas por nudo y del sistema
  docs/             formato de especificación y decisiones
  .claude/skills/   la skill nudo-nuevo (Claude Code la carga sola)
  publicados.txt    slugs con QR impreso (no cambian nunca)
```

Comando único: `python -m nudos <construir|imprimir|ficha|sitio|estado|libro> [slug]`.

## Grafo de dependencias

```
D5 entorno ──► T1 spec v0 + generador libre (as de guía)
                 │
  D4 hosting ──► T2 escena 3D compartida + visor publicado
                 │
                 ▼
              T3 imágenes de impresión + error común + 2 vistas
                 │
  D1, D2 ──────► T4 ficha PDF con QR
                 │
          [Punto de control A]
                 │
       ┌─────────┴──────────┐
  T5 anfitrión           T6 dos cuerdas
  (ballestrinque)        (vuelta de escota)
       │                    │
       ├─► T7 amarre cuadrado
       └─► T8 cabeza de turco
                 │
          [Punto de control B: formato de especificación v1 congelado]
                 │
  T9 skill nudo-nuevo      T10 estado y registro de pruebas
                 │
          [Punto de control C]
                 │
  Fase 4: tandas 1 a 5 (30 nudos)
                 │
  Fase 5: T14a prueba del motor ──► [D] ──► T14b prueba del render y del video ──► [E]
                 │
          T15 motor, T16 fichas en Blender, T17 animación, T18 videos (con los pilotos)
                 │
          T20 a T24, el pulido a fondo: el aspecto, el motor al atar, el video completo,
          el sonido y el visor (con los pilotos)
                 │
          T19 todos los nudos a la vez
                 │
  Fase 6:
  T11 material inicial     T12 anexos ◄── D3
                 │
  T13 edición 1
```

## Definición de terminado

### Para cualquier cambio de código

- Las pruebas nuevas fallan sin el cambio y pasan con él, y toda la suite pasa.
- El proyecto se construye desde un clon limpio con un solo comando.
- No queda código muerto ni salidas de depuración.
- La documentación de `docs/` describe el estado actual.

### Para cada nudo

- [ ] La especificación pasa el esquema y construye todos sus pasos.
- [ ] Cada paso cumple las pruebas automáticas:
  - La secuencia de cruces coincide con la declarada.
  - La separación entre tramos es de al menos 0,97 diámetros.
  - El radio de curvatura es de al menos 0,9 diámetros, salvo una excepción documentada.
  - El estiramiento no pasa del 2 %.
- [ ] El error común difiere del correcto exactamente en los cruces declarados.
- [ ] Están completas las imágenes de impresión, el visor en su URL permanente y la ficha PDF.
- [ ] La ficha está en tuteo, con texto propio y sin términos de ninguna sección.
- [ ] **Filtro 1:** tú lo ataste paso a paso con cuerda real siguiendo la ficha impresa. Queda registrada la fecha.
- [ ] **Filtro 2:** alguien que nunca lo había hecho lo ató solo con la ficha impresa. Quedan registrados la fecha, el rol y el código del probador. Si falla, se corrige la ficha y se repite con otra persona.
  - **En pausa desde el 9 de noviembre de 2026, por decisión de Gabriel.** Los nudos avanzan con el filtro 1. Mientras tanto esta definición no cambia: un nudo sin filtro 2 no llega a `publicado`. Propuesta pendiente de confirmar: retomarlo al menos una vez por tipo de nudo antes de su tanda (el ballestrinque por los nudos con anfitrión y la vuelta de escota por los de dos cuerdas), porque un problema de diseño de la ficha que solo ve un principiante se repetiría en todas.
- [ ] El estado queda en `publicado`.

## Tareas

### Decisiones previas

- **D1 Postura de seguridad (resuelta, la decidió Gabriel):**
  - Ningún nudo de este libro se usa para sostener, subir o bajar a una persona en actividades del grupo.
  - Los usos de rescate se explican para conocerlos, no para practicarlos.
  - La práctica con personas solo se hace con instructor y equipo certificados.
  - En una emergencia real, primero se llama al 9-1-1. Esto va solo en el material inicial (T11), no en cada ficha: Gabriel lo quitó de la ficha del as de guía porque sobraba.
  - La silla de bombero y la eslinga de andamio se practican sin carga o con un objeto.
  - Excepción (Gabriel, 9 de noviembre de 2026): los amarres sí sostienen personas, porque con ellos se arman torres, puentes y mesas a los que la gente se sube. Sus fichas no dicen lo contrario; sus cuidados van en `precauciones`.
  - Esta postura va en el material inicial (T11) y en la sección de seguridad de cada ficha que la necesite.
- **D2 Formato impreso (resuelta):** tamaño carta (216 × 279 mm), encuadernación de resorte e impresión en imprenta. Consecuencias:
  - El libro abierto queda plano sobre la mesa mientras se ata. Por eso cada ficha se diseña como un pliego de dos páginas, para no pasar página a mitad del nudo. Se valida en el Punto de control A.
  - Impresión a doble cara, con un margen de al menos 19 mm del lado del resorte.
  - La imprenta recibe un PDF con las fuentes incrustadas y las imágenes a 300 ppp. Las pruebas de los filtros se imprimen en casa.
- **D3 Leyenda de los símbolos ✓, + y ★** de las páginas de la Tropa, y confirmación de que son material oficial de la AGSCR. Se resuelve antes de T12.
- **D4 Hosting (resuelta):** GitHub Pages en la cuenta personal de Gabriel, con el repositorio público [`Gaboelc/nudos-431`](https://github.com/Gaboelc/nudos-431).
  - La URL de cada visor es `https://gaboelc.github.io/nudos-431/<slug>/`.
  - El nombre del repositorio queda en todos los QR, así que no se cambia.
  - Que el repositorio sea público está bien mientras `entradas/` nunca entre a git (ya está excluida) y la tabla de probadores viva fuera del repositorio.
- **D5 Entorno (resuelta):** se trabaja desde la app de Claude con la computadora vinculada (ver la decisión de arquitectura 8).
- **D8 Especificaciones de la imprenta:** sangrado, perfil de color y formato del archivo. Se resuelve antes de T13.
- **D9 Nudos por identificar y nombrar (resuelta, 9 de noviembre de 2026; incluye la que era la pregunta abierta D6):**
  - **Nudo aguja:** va el de la página 25 del manual de la Tropa, el que se ata a un destorcedor. El *needle knot* de pesca con mosca que había llegado a `entradas/` no se usa.
  - **Pescador (Gabriel, 13 de noviembre de 2026):** van dos fichas, una detrás de la otra. «Pescador» enseña el sencillo, con un nudo simple de cada cuerda alrededor de la otra, como la página 01 del manual de la Tropa. «Pescador doble» enseña el de dos vueltas, como las imágenes de Animated Knots. Lo pedía la nota de `entradas/pescador/info.txt`: primero el simple y después el doble. Una ficha no alcanza para los dos, porque el sencillo no es un paso del doble: sus cruces son otros. La edición 1 pasa a 36 nudos.
  - **Ballestrinque doble:** su entrada es la página del manual de la Tropa. Por lo que describe (la cuerda tira a lo largo del mástil), es el *rolling hitch*.
  - **El *tautline hitch* se llama «tensor ajustable»**, para no confundirlo con el tensor (*trucker's hitch*).
  - **El *mooring hitch* se llama «nudo de liberación rápida».** En el manual v0.1 era «nudo de amarre de liberación rápida»; se quitó «amarre» para no confundirlo con los amarres.
- **D10 Render en Blender (resuelta, 24 de noviembre de 2026):** las imágenes de las fichas pasan de three.js con Edge a Blender (T16), y los videos se renderizan en Blender (T18). Reemplaza la decisión de arquitectura 5 en lo que toca a la impresión; el visor sigue en three.js. La compra de Studio in a Folder no hace falta para la implementación, porque las pruebas de concepto no usaron nada del paquete: queda a criterio de Gabriel, y si lo compra, su código nunca entra al repositorio.
- **D11 Pila del motor de física (resuelta, 24 de noviembre de 2026):** `ipctk` (la barrera, la CCD aditiva con LBVH y el roce de IPC) con `numpy` y `scipy`, como en T14a. `numba` entra solo si la varilla resulta lenta, y Warp no se usa.

### Lo hecho

El detalle de cada tarea cerrada (diseño, «Cómo se hizo», ramas y commits) está en `tasks/historial.md`. No hace falta leerlo entero: busca con `grep` el bloque de la tarea que se parece a la tuya.

- **Fase 1, el as de guía de principio a fin (T1 a T4; puntos de control 1 y A):** la especificación v0, la escena 3D compartida y el visor publicado, las imágenes de impresión con el error común y las vistas finales, y la ficha con QR. El prototipo del as de guía se portó entero a `nudos/`, `render/` y `sitio/`; lo que pasó adónde, en el historial.
- **Fase 2, piloto por tipo de nudo (T5 a T7c; puntos de control 2 y B, 11 nov):** el anfitrión con el ballestrinque sobre el poste (T5), dos cuerdas con la vuelta de escota (T6), alternativas y precauciones (T6b), la plantilla del amarre cuadrado sobre la cruz (T7), las mejoras del render (T7b) y el nudo terminado apretado (T7c). T8, la cabeza de turco sobre el tubo, quedó provisional: Gabriel la deja para el final, y nada nuevo usa su tubo ni su plantilla.
- **Fase 3 (T9 y T10; punto de control C):** la skill `nudo-nuevo`, con su corrida dorada a ciegas, y `python -m nudos estado`, con el registro de filtros.
- **Fase 4, tandas 1 a 4 (12 a 18 nov):** 32 nudos en el sitio, en `cuerda-ok` y con el filtro 1. Entraron los anfitriones destorcedor, estaca, palos y cabo, las plantillas del amarre diagonal, el redondo, el trípode, el refuerzo de cabo, el adujado y el puño de mono, y el formato llegó a la v1.9 (la v1.10, el 23 nov, es `dos_firmes` en una cuerda, para el cordino del prusik). Gabriel cerró el punto de control de la tanda 4 el 23 nov. Desde el 17 nov, construir usa todos los núcleos (`nudos/procesos.py`), y desde el 22 nov `referencia` y `comparar` comprueban en una línea que un cambio no mueve los nudos hechos.
- **Gastar menos tokens (15 y 22 nov):** los borradores van con esfuerzo medio y usan `diagnostico` y `ampliar` en vez de scripts propios; el plan se separó del historial. Las reglas que siguen vigentes están en `CLAUDE.md`.
- **El plan y `CLAUDE.md` más cortos (29 nov):** lo cerrado que quedaba en el plan y en la lista pasó al historial, salvo T18, T21 y T22, que esperan a que cierren T21e y T22b; el detalle de las órdenes pasó de `CLAUDE.md` a `docs/comandos.md`.

### Fase 4: producción de los 30 nudos restantes

Las cinco tandas están cerradas. Sus tablas (los nudos de cada tanda y la carpeta de `entradas/` de cada uno) y lo que pedía el punto de control de cada tanda están en el historial.

**Entradas de cada nudo.** Desde el 9 de noviembre de 2026, cada nudo tiene en `entradas/` una carpeta con el nombre de su especificación. Si hay varios métodos, cada uno va en una subcarpeta. Si la entrada es una página del manual de la Tropa, la carpeta solo tiene un `fuente.md` que dice cuál. `entradas/LEEME.md` lo explica.

Las páginas de `_manual-tropa/` sirven de entrada adicional para los nudos que pide la Tropa. Lo que llegó y no se usa está en `_descartadas/`.

**Cómo entra un nudo nuevo.**
- **Sin código nuevo:** su sesión escribe el borrador con la skill `nudo-nuevo` (esfuerzo medio), Gabriel revisa la hoja, el nudo pasa a `modelado` y entra a `main`.
- **Con código nuevo** (una plantilla o un anfitrión): su sesión propone el diseño como un bloque de este plan, después de la propuesta de su tanda, y se detiene. Gabriel lo aprueba, se programa y se comprueba con `referencia` y `comparar` que los nudos hechos no cambian. Después se escribe la especificación. Cada anfitrión o plantilla nueva sube el formato una versión; si dos ramas suben a la misma, la gestora renumera al integrar.
- **Después, en los dos casos:** Gabriel hace el filtro 1 con la ficha impresa. El nudo pasa a `cuerda-ok`, con su bloque `filtros` (como en `specs/rizo.yaml`), entra a `publicados.txt` y se publica el sitio. Al cerrar el diseño y el «Cómo se hizo» de una tarea, su bloque pasa a `tasks/historial.md`.

**Lo pendiente de la fase 4.** Las tandas 1 a 5 están en el sitio (35 nudos); la propuesta y el «Cómo se hizo» de la tanda 5 están en el historial.
- **T8, la cabeza de turco,** al final del plan, con el método plano de abajo. La versión sobre el tubo, que Gabriel no entendió, está en el historial (T8).

#### T8 con el método plano (propuesta, 23 nov de 2026; Gabriel la aprobó el mismo día, ver «Lo que decidió Gabriel» al final)

**Por qué otro método.** El 11 nov Gabriel no entendió el nudo tejido vuelta por vuelta sobre el tubo. Ahora trajo un método que se ata plano sobre la mesa (`entradas/cabeza-de-turco/nudo_cabeza_de_turco.pdf`, 5 dibujos, e `images.webp`, los mismos dibujos en color): dos gazas, el chicote rodea el firme, se teje, se sigue la cuerda para doblarla y al final se agranda el centro para darle forma de anillo. Es la misma cabeza de turco de 3 cabos y 4 senos, atada plana: el nudo del dibujo 3 tiene 8 cruces que alternan, y su secuencia es la de la cabeza de turco 3 × 4 (comprobado fuera del repositorio, comparando sus secuencias de cruces). Lo plano tiene dos ventajas sobre el tubo: cada paso se ve entero desde arriba, sin girar nada, y es un nudo libre como los que ya salen bien.

**Los cruces de los dibujos.** Los leí en los dibujos ampliados. Los del dibujo 2 se confirman entre sí: con ellos y el tejido del dibujo 3, la cuerda entera alterna encima y debajo, y si uno estuviera mal leído no alternaría.
- **Dibujo 1, dos gazas.** El firme (el extremo largo, abajo a la izquierda) sube y hace la gaza izquierda; la cuerda cruza por abajo hacia la derecha, hace la gaza derecha y baja hasta el chicote (el extremo corto, a la derecha). Las dos gazas van en el mismo sentido, contrario a las agujas del reloj. Hay dos cruces en la línea que une las gazas: el firme, al subir, pasa por encima de ella, y la bajada de la gaza derecha pasa por debajo.
- **Dibujo 2, el chicote rodea el firme.** La flecha del dibujo 1 lleva el chicote por detrás del firme y lo trae por delante. Al hacerlo, la gaza derecha se mete bajo la izquierda: su bajada queda dentro de la gaza izquierda, a la izquierda del firme. Agrega dos cruces: la parte de arriba de la gaza izquierda pasa sobre la bajada de la gaza derecha, y abajo el chicote pasa sobre el firme. Los dos cruces del dibujo 1 siguen, con su encima y su debajo, aunque la forma cambia.
- **Dibujo 3, el tejido.** La línea punteada del dibujo 2 lleva el chicote hacia la derecha, alrededor de la gaza derecha por fuera, y lo hace volver hacia la izquierda por el medio, cruzando cuatro tramos: por debajo de la parte de abajo de la gaza derecha, por encima del firme que sube, por debajo de la bajada de la gaza derecha y por encima del lado izquierdo de la gaza izquierda. Sale por la izquierda. Son los 8 cruces de la cabeza de turco.
- **Dibujo 4, seguir la cuerda.** El chicote vuelve junto al firme donde este entra al nudo y sigue su camino, siempre del mismo lado, sin cruzarlo. Cada cruce pasa a ser cuatro.
- **Dibujo 5, la forma.** Con el nudo doblado, se agranda el agujero del centro y se acomodan las cuerdas una junto a otra. Los senos de adentro quedan en un borde del anillo y los de afuera en el otro.

**Cómo se dibuja.** Los pasos 1 a 5 son un nudo libre sobre la mesa, escrito con segmentos por la skill `nudo-nuevo`, sin código nuevo. Las dos pasadas a mano son 32 cruces, como el ocho doble, que ya se hizo así. Solo si el borrador se traba en las pasadas paralelas, propondría un segmento que sigue a otro a un lado (código nuevo y chico). El último paso, el anillo, no cabe en un nudo libre, porque sus puntos son `[x, y]` sobre la mesa y el anillo se levanta (ver abajo).

**Los pasos** (6, todos en la página 1, como antes). Las etiquetas se numeran en el orden en que se forma cada cruce. Las secuencias van desde el firme.

| Paso | Título | Cruces nuevos | Secuencia |
|---|---|---|---|
| 1 | Haz dos gazas | 1: el firme sobre la línea entre las gazas. 2: esa línea sobre la bajada de la gaza derecha | `1O 1U 2O 2U` |
| 2 | Rodea el firme | 3: la gaza izquierda, arriba, sobre la bajada de la derecha. 4: el chicote sobre el firme | `4U 1O 3O 2O 1U 3U 2U 4O` |
| 3 | Teje el chicote | 5 a 8: el chicote pasa por debajo, por encima, por debajo y por encima | `4U 1O 6U 3O 8U 2O 1U 5O 3U 7O 2U 4O 5U 6O 7U 8O` |
| 4 | Empieza a seguir la cuerda | La mitad de la segunda pasada, junto al firme | La escribe el borrador |
| 5 | Termina de seguirla | La segunda pasada entera: 9 a 32 | La escribe el borrador |
| 6 | Dale forma de anillo | Ninguno: los mismos 32 | La del paso 5 |

- En el paso 2, a lo largo de la línea entre las gazas, los cruces 1 y 2 cambian de orden, porque la bajada de la gaza derecha pasa al otro lado del firme. Es lo que hace el dibujo, y cada cruce conserva su etiqueta y su encima o debajo.
- En el paso 3 la ficha puede dibujar, como el dibujo 2, por dónde va el chicote. Si cuatro cruces en un paso son muchos, se parte en dos (5 y 6, luego 7 y 8) y la ficha pasa a 7 pasos, que todavía caben.
- Pasos 4 y 5: con cada cruce del paso 3, la segunda pasada forma tres más, 24 en total. El chicote no cruza nunca su primera pasada.
- Nombres: «Firme» en el extremo largo y «Chicote» en el corto, en todos los pasos.

**El último paso, el anillo.** Propongo un código nuevo, de tamaño M: un paso que enrolla el nudo plano del paso anterior en un anillo parado sobre la mesa. Cada punto del nudo plano pasa de su distancia al centro a una altura del anillo (los senos de adentro abajo, los de afuera arriba) y de su ángulo alrededor del centro a un ángulo alrededor del anillo. Lo que iba encima en la mesa queda por fuera del anillo, así que los 32 cruces conservan su etiqueta y la secuencia es la misma. Después se relaja con la misma separación y curvatura de siempre, y los cruces se buscan en la superficie del anillo desenrollada, como ya se hace en el tubo. Las cuerdas quedan una junto a otra, como pide el dibujo 5.
- Sin anfitrión: el anillo solo, como se usa en la pañoleta.
- Es una versión nueva del formato, la que siga cuando entre (la v1.14 está reservada para la tensión de la fase 5).
- La alternativa sin código es dejar el paso 6 plano, con el centro agrandado, y explicar con el texto cómo se levanta. Es más barata, pero ninguna imagen mostraría el anillo, y es la forma que más le cuesta imaginar a quien no lo ha hecho.

**Los extremos.** Al terminar, el firme y el chicote salen por el borde de afuera. En el anillo se cortan cortos y se esconden por dentro, bajo la cuerda de al lado. Propuesta: en el paso 6 se ven cortados, a 1,5 diámetros de su último cruce, y el texto dice cómo esconderlos.

**Error común** (lo eligió Gabriel). Con imagen, en el paso 2: el chicote rodea el firme al revés, primero por delante y después por detrás (`invierte: [3, 4]`). La secuencia del error es `4O 1O 3U 2O 1U 3O 2U 4U`: la gaza derecha queda encima de la izquierda y el chicote, bajo el firme. Desde ahí ningún tejido sale bien. El resaltado es el del paso 2, el chicote desde antes del cruce 3, así que llega azul. Sin imagen (`error.otros`): empezar a tejer por encima en el paso 3 (dos «por encima» seguidos, y el nudo no se traba); que la segunda pasada cruce la primera o cambie de lado, y apretar de una vez tirando de un extremo, que deforma el anillo (se ajusta de a poco, siguiendo la cuerda).

**Encuadre y terminado.**
- Pasos 1 a 5: la vista de los nudos libres, desde arriba, con un mismo encuadre que el borrador elige para que quepa el nudo doblado y el comienzo del firme. El error, más cerca del cruce 5.
- Paso 6 y terminado: el anillo parado, en la vista de 55°, con su propio encuadre. Por delante, el anillo; por detrás, el mismo girado media vuelta alrededor de su eje vertical. Es un giro rígido, como el volteo del amarre: no se relaja otra vez y la secuencia no cambia.
- No se aprieta: el anillo ya sale con las cuerdas juntas. Sería el campo que «El nudo apretado» del formato deja para cuando un nudo no deba apretarse.

**Uso y texto de la ficha.** Familia Decorativos. Usos, con texto propio: un anillo tejido para sujetar la pañoleta al cuello; pasas las dos puntas por dentro y lo subes hasta donde quieras. También sirve de adorno o para forrar un mango. Materiales, por confirmar al atarlo: un cordón de 3 o 4 mm y alrededor de 1 m. No lleva sección de seguridad, porque no sostiene nada. Precaución: si sellas las puntas con fuego, el nylon derretido quema. Nada de los PDF se copia, y el texto no lleva términos de sección.

**La plantilla y el tubo actuales.** Nada publicado los usa. Propongo borrar la plantilla `cabeza-de-turco` (`nudos/plantillas/cabeza_turco.py`, `tests/test_cabeza_de_turco.py` y su sección del formato), que queda en la historia de git, y reescribir `specs/cabeza-de-turco.yaml` desde cero con la skill. Del tubo se aprovecha la búsqueda de cruces en la superficie desenrollada y el `mapa` de la hoja de revisión, para el anillo. El anfitrión `tubo` se borra si el anillo va solo. `nudos/plantillas/pasos.py` se queda como está, porque sirve a las demás plantillas. `referencia` y `comparar` comprueban que los 35 nudos hechos no cambian.

**Orden del trabajo, si Gabriel lo aprueba:**
1. El borrador de los pasos 1 a 5, con la skill `nudo-nuevo` y esfuerzo medio. Gabriel revisa la hoja.
2. El paso del anillo, el terminado sin apretar y el borrado de la plantilla: modelo grande, en su worktree, con `referencia` y `comparar`.
3. El texto de la ficha y la ficha. Filtro 1 con un cordón, la ficha impresa y una pañoleta.

**El borrador (23 nov de 2026).** Gabriel aprobó la hoja de revisión de los pasos 1 a 5 y el nudo pasó a `modelado`. Ya trae el error y el texto de la ficha, y la ficha de 5 pasos cabe. Para el código del anillo: la sombra del nudo es r = 4 + 2 cos(4t/3), con t como ángulo y el centro en (0, 0), girada 225°; la primera pasada va a 0,6 diámetros a la derecha del avance y la segunda, a 0,6 a la izquierda. El chicote termina dentro del seno de afuera por donde entra el firme.

**Lo que decidió Gabriel (23 nov de 2026):**
1. El método es el plano, con estos 6 pasos y estos cruces.
2. El último paso es el anillo en 3D, con el código nuevo.
3. El anillo va solo, parado en la mesa, sin el tubo.
4. Dos pasadas, 32 cruces.
5. El error con imagen es rodear el firme al revés en el paso 2 (`invierte: [3, 4]`); empezar a tejer por encima pasa a los errores sin imagen.
6. Se borran la plantilla `cabeza-de-turco` y el anfitrión `tubo`; del tubo se aprovecha el código de los cruces en la superficie desenrollada y el `mapa` de la hoja, para el anillo.

### Fase 5: render en Blender, motor de física y videos (propuesta, 23 nov)

De dónde salió esta fase (los reels de elasthic y su paquete *Studio in a Folder*), qué es ese paquete y lo que mostraron las primeras pruebas de concepto (23 nov) están en el historial.

**Decisiones de esta fase.**
1. **La geometría se sigue calculando en `nudos`.** Blender solo lee `build/<slug>/modelo.json` y dibuja. La especificación sigue siendo la fuente de verdad y las comprobaciones de cruces no cambian.
2. **Blender corre sin interfaz desde Python**, como hoy Edge: `blender --background --python render/blender/escena.py -- <argumentos>`. La ruta sale de `NUDOS_BLENDER`, como la de Edge sale de `NUDOS_CHROME`, y la versión queda fija (5.2 LTS), como three.js en `sitio/vendor/`.
3. **Edge se queda para armar los PDF** (`ficha.html` y el libro); Blender reemplaza solo a las imágenes.
4. **El orden (Gabriel, 23 nov):**
   1. **Prueba de concepto del motor** (T14a), en la rama `poc/motor`. Punto de control D.
   2. **Prueba de concepto del render en Blender y del video, con la cuerda del motor** (T14b), en la rama `poc/render-motor`. Punto de control E: Gabriel decide D10 y D11, y si compra el paquete.
   3. **Recién con las dos aprobadas se implementa:** el motor (T15), las fichas en Blender (T16), la animación (T17) y los videos (T18), probados con los nudos piloto.
   4. **Al final, todos los nudos a la vez** (T19): se calculan, se dibujan sus fichas y se arman sus videos en una sola corrida. No hay tandas ni etapas.

   Las pruebas de concepto viven en sus ramas y no entran a `main`. Lo que se implementa se escribe de nuevo en `nudos/` y `render/`, con sus pruebas. Esta fase va antes del libro y la edición 1 (la fase 6).
5. **Todas las fichas se rehacen** con el render nuevo (Gabriel, 23 nov), también las de los nudos aprobados y publicados.
6. **La forma de la cuerda la da un motor de física propio, en Python** (T15), no la física de Blender. Blender no tiene un simulador de cuerda: se arma con *cloth* o con cadenas de cuerpos rígidos, y una cuerda delgada que choca consigo misma se atraviesa, y en un nudo eso cambia los cruces sin avisar. Además, el visor, las fichas y la comprobación de cruces viven en Python. El motor reemplaza a la relajación y al apretado, y también sirve para animar (T17).

#### T14a y T14b: las pruebas de concepto (cerradas)

Las dos pruebas de concepto y los puntos de control D y E están cerrados (24 nov). Su detalle está en el historial, y el código, en las ramas `poc/motor` y `poc/render-motor`, con su `LEEME.md`. Lo que aprendieron va abajo, en cada tarea.

#### T15: Motor de física de la cuerda (cerrada)

Cerrada el 28 nov, con los amarres tallados de T15e: Gabriel aprobó el filtro 1 de los cuatro amarres con sus fichas impresas con el motor. El diseño y el «Cómo se hizo» de T15a a T15f, con los ahorcados apilados y los amarres tallados, están en el historial (el de T15g va con T16, abajo). Lo que dejó abierto:
- **Para T21e:** volver a medir el giro del palo con el amarre tallado. Con el de antes, el error («ahorcados por fuera») aguantaba 2 veces más que el bien hecho.
- **El redondo y el trípode:** los ahorcados se ven como grapas sobre una banda plana. Para que aprieten la banda entre los palos, los puentes de las vueltas tendrían que hundirse bajo ellos (caben unos 0,6 d), en la traza, y eso cambia también los pasos 2 y 3 y el error.
- **Las fichas del sitio se arman sin el motor:** el sitio ya muestra el trazado tallado, y el apretado tallado (`tallar`) llega con T19.
- **Los ahorcados del amarre cuadrado, por encima del firme y apilados** (28 nov, por T22b; el 29, el apretado del video y el firme sin zigzag): en `main`, con el filtro 1 de Gabriel; el detalle, en el historial. **Para T21e y T22b,** lo que quedó justo:
  - La pausa del paso 1 del video (`animar.poses_plantilla`) mezcla las fichas de los pasos 1 y 2, y el ballestrinque de inicio se acerca a sí mismo: queda a 0,982 d sin el motor (`test_las_poses_del_amarre_miden_lo_mismo`) y a 1,006 con él (el mínimo es 0,95), y eso salta sin orden con cualquier cambio del firme o del motor: con `SEPARA_TREPA` 0,9, quedaba a 0,916. Si cambia el motor, el firme o la pausa, hay que volver a medirla (`prueba-atar` y esa prueba). La mezcla podría empezar después del ballestrinque.
  - El error con el motor también salta sin orden: con `SEPARA_TREPA` 1,1 tenía un cruce de más en el paso 5. Si cambia el firme, hay que construirlo con el motor (`--motor construir amarre-cuadrado`).
  - La curvatura de la comprobación (`curvatura_min` con `ventana=1`) compara cada tramo con el que está dos más allá, así que no ve un zigzag de dos nodos, que deja esos dos tramos paralelos. Por eso el asentado de respaldo (`libre.asentar_o_relajar`) no saltó con el firme en zigzag (28 nov): un nodo quedaba 0,26 d fuera de la recta de sus vecinos, cuando lo normal con el motor es menos de 0,08. Una medida nodo a nodo lo vería.

#### T16: Las fichas se renderizan en Blender (cerrada)

Cerrada el 25 nov, con T15g: `imprimir` dibuja con Blender (Cycles) la escena, la cámara y los nombres que arma three.js en Edge, con la sección aplastada activa (`APLASTAR = True`), y `comparar` tolera el ruido de Cycles. Gabriel aprobó la página de prueba (`prueba-blender`). Tarda unos 4 s por imagen (los 36 nudos, unos 25 min), y las fichas de todos los nudos se rehacen en T19. El diseño y su «Cómo se hizo», con el de T15g, están en el historial.

#### T17: Animación entre pasos (cerrada)

Cerrada el 25 nov: Gabriel aprobó los 10 s de prueba del as de guía y del amarre. La orden es `python -m nudos prueba-atar`. El diseño, su «Cómo se hizo» y lo que dejó abierto para T18 (que T18 resolvió) están en el historial.

#### T18: Videos

**Descripción:** un video por nudo, renderizado en Blender y armado con ffmpeg, con el título de cada paso en pantalla (el texto propio de la especificación, en tuteo y sin términos de sección).
- **El formato (Gabriel, 24 nov): lo mejor que acepta cada plataforma.**
  - **Horizontal, para YouTube:** 3840 × 2160 a 60 cuadros por segundo y 68 Mbps, el tope de lo que YouTube recomienda para 4K a 60 fps en SDR (de 53 a 68 Mbps). H.264 en `.mp4` con el índice al principio (`-movflags +faststart`), color 4:2:0, tasa variable y la misma tasa de cuadros de punta a punta.
  - **Vertical, para los reels de Instagram:** 1080 × 1920 a 60 fps, con una tasa alta (unos 20 Mbps) para que la recompresión de Instagram pierda poco. Instagram muestra los reels a 1080 × 1920 y baja a eso lo que se sube en 4K, así que renderizarlo en 4K costaría cuatro veces más sin que se vea.
  - **En el visor:** una copia del horizontal en 1920 × 1080 a 60 fps y unos 8 Mbps, sacada del original en 4K con ffmpeg (unos 30 MB por cada 30 s). El original no cabe: 30 s a 68 Mbps son unos 255 MB, y GitHub no acepta archivos de más de 100 MB.
- **En el visor:** horizontal, en la página del QR. El sitio hoy no acepta imágenes ni video, así que la lista de tipos de la decisión de arquitectura 7 gana `.mp4`, con un tope de tamaño. El video vive dentro del sitio, sin YouTube, para que el visor no dependa de servicios externos.
- **En redes:** el horizontal en YouTube y el vertical en Instagram. Dónde y cuándo se publica lo decide Gabriel.

**Diseño (25 nov; Gabriel lo aprobó el mismo día).**

*1. La orden.* `python -m nudos video <slug> [--previa] [--solo horizontal|vertical]` siempre usa el motor (pone `NUDOS_MOTOR=1`) y hace esto, en orden:
1. Construye el nudo. Si tiene fallas, no sigue.
2. Lo ata con el modo «atar» de T17 y guarda los cuadros en `build/<slug>/video/cuadros.npz`, con la huella del `modelo.json` y de la versión de `animar.py` y `fisica/atar.py`. Si la huella no cambió, no lo vuelve a atar: así, cambiar un título o la cámara no cuesta los 20 minutos del motor.
3. Arma la línea de tiempo: la velocidad de cada parte (punto 3), el apretado (punto 6), las pausas, los títulos y las cámaras de los dos formatos.
4. Dibuja cada formato en Blender, cuadro por cuadro, en una carpeta fuera de A: (`NUDOS_CUADROS`; por omisión, `%LOCALAPPDATA%\nudos\cuadros\<slug>\<formato>\`). Un cuadro en 4K pesa unos 12 MB y un nudo tiene unos 2700: son 30 GB que Drive no tiene que respaldar. Se puede retomar: si el render se corta, el cuadro que ya está con la misma huella no se vuelve a dibujar.
5. Arma los videos con ffmpeg en `%USERPROFILE%\Videos\nudos-431\<slug>\` (`NUDOS_VIDEOS`): `<slug>-4k.mp4`, `<slug>-vertical.mp4` y `<slug>-visor.mp4`. Los dos primeros pesan unos 400 y 120 MB, así que tampoco van a A:. La copia del visor se copia además a `videos/<slug>.mp4`, en el repositorio (punto 8).

Con `--previa`, el nudo entero en 960 × 540, 30 fps y 16 muestras, en unos minutos, para ver los tiempos, la cámara y los títulos antes del render largo.

*2. El formato, en ffmpeg.* Los tres videos van sin audio (pregunta 1, abajo), en H.264 4:2:0 y con el índice al principio. El color se pasa a YUV con la matriz BT.709 y se marca como BT.709. Sin eso, el azul de la marca cambia de tono en el reproductor.
- **4K:** `-b:v 68M -maxrate 68M -bufsize 136M`, perfil High y nivel 5.2. Un cuadro clave cada 30 cuadros y dos cuadros B, como pide YouTube.
- **Vertical:** `-b:v 20M -maxrate 25M`.
- **Visor:** sale del 4K, bajado a 1920 × 1080 con Lanczos, con `-crf 20 -maxrate 4M`. Tiene un tope de **20 MB**. Bajé los 8 Mbps de la descripción porque GitHub Pages no publica un sitio de más de 1 GB, y 36 videos de 30 MB ya pasan de ahí. Un fondo blanco con poco movimiento se comprime bien a 4 Mbps, pero eso se revisa en el punto de control. Si un video pasa el tope, la orden falla y dice cuánto pesa.

*3. La duración.* El amarre dura 94 s; la meta es unos 45.
- **En una plantilla, la cola va en la mano.** Hoy, en cada paso, la mano recoge los 20 d de cola que la ficha deja sobre la mesa y los vuelve a dar: en el amarre son 27 s de los 94. En el video, la pausa de cada paso intermedio muestra la cuerda de la ficha hasta el hito del paso, más 4 d de cola en la mano, así que no hay nada que recoger. La pausa del último paso sí es la ficha entera. Esto cambia una regla de T17 («en cada pausa se ve exactamente la pose de la ficha»): en una plantilla, se ve hasta el hito.
- **Lo que se repite va en cámara rápida.** El video recorre la simulación a otra velocidad, sin cambiar la del motor (que se queda en 10 d/s como máximo, sin amontonar nodos). En un paso de plantilla, los primeros 10 d de cuerda nueva van a velocidad normal y lo demás va al doble. En los pasos que terminan una serie (`hasta: vueltas` o `ahorcados`), lo demás va al triple. Cada cambio de velocidad tarda 0,5 s. Un cuadro del video que cae entre dos de la simulación se interpola en línea recta, que es justo lo que `comprobar` verificó como libre entre esos dos cuadros. Donde cambia la cantidad de nodos, se toma el cuadro más cercano.
- **Estimado:** el amarre, unos 45 s, y el as de guía, unos 44 (los 40,6 de hoy más el apretado y la pausa final). El motor tarda lo mismo o menos que en T17, porque ya no recoge ni vuelve a dar la cola.

*4. Los saltos de un cuadro.* La medida `salto_max` pasa a ser una falla: entre dos cuadros de la simulación, ningún nodo se mueve más de **0,35 d**. La mano más rápida mueve 0,17.
- **La gaza pequeña del as de guía (0,6 d).** `_tramo_firme` lleva cada nodo en línea recta de A a B. Por eso, en los primeros cuadros el lazo es una copia chica del final, con mucha curvatura, y el motor lo abre de golpe. La guía de ese tramo pasa a interpolar el ángulo de la tangente a lo largo de la cuerda, y no las posiciones. Con eso, la curvatura en cada cuadro es una fracción de la de B y el radio nunca es menor que el de la ficha: el lazo nace grande y se cierra, como cuando lo hace una mano. Lo que falta para que la punta llegue a su lugar se reparte en línea recta a lo largo del tramo, lo que no agrega curvatura. Las alturas siguen saliendo de `alturas()`. Lo mismo vale para «acomodar».
- **La punta del amarre (de 0,3 a 0,8 d).** La mano tira con un resorte de 200 N/d. Cuando la punta se traba en una vuelta, el resorte se carga y, al zafarse, la punta salta. La mano pasa a esperar a la punta: si la punta queda más de 0,15 d atrás de su meta, la guía no avanza en ese cuadro y repite la meta, así que el resorte nunca guarda más de 30 N. En el video se ve como una mano que se detiene un instante. El tiempo de más se mide; T17 ya cuenta las «esperas».

*5. El encuadre.* Hoy cada toma encierra toda la cuerda que cabe en el encuadre de la ficha, más un margen de 3 d, y eso incluye el firme hasta el borde. Pasa a encerrar solo el nudo: la cuerda desde 6 d antes del primer cruce de A o de B (sin cruces, desde 6 d antes del tramo resaltado) hasta la punta, más lo que mueve la guía. El firme sale del cuadro por el borde, como en una foto de cerca. Si el nudo es muy chico, la toma tiene un mínimo de 8 d de semiancho, para que en los primeros pasos no salga demasiado cerca.

*6. El nudo terminado, al final.*
- **En un nudo libre**, `apretar()` del motor (el modo 2) guarda cada paso cuasiestático hasta el que `aceptar` elige, que es el de `modelo.apretado`. Esos estados se reparten en 1,5 s con arranque y frenado suaves. `comprobar` revisa los cuadros como en T17, y si la recta entre dos pasos no queda libre, se guardan también las iteraciones de Newton de ese paso.
- **En una plantilla**, la tensión pasa de «ajustada» a «apretada» en 1 s, con el mismo registro.
- **Al final**, 2,5 s quieta en el nudo apretado, con la cámara acercándose un 10 %.

*7. El título de cada paso en pantalla.*
- Dice «Paso 4 de 7» en letra chica y, debajo, el título de la especificación («Sube por la gaza»), con `{vueltas}` y `{ahorcados}` ya en letras. Durante la pausa del paso 1 aparece además el nombre del nudo. Antes de dibujar, el texto pasa por la misma comprobación de términos de sección que la ficha.
- Aparece cuando empieza el movimiento del paso y se queda durante su pausa, con fundidos de 0,25 s.
- **Lo dibuja Edge**, en HTML con las fuentes del sitio (`sitio/vendor/fuentes`), sobre fondo transparente, como ya se hace con los nombres de las fichas: una imagen por paso y formato. Pillow la pone sobre cada cuadro, así que el tipo es el mismo de la ficha y del visor. Si un título no cabe en dos líneas, la orden falla.
- **Dónde va:**
  - En el horizontal, abajo a la izquierda, dentro del 90 % seguro del cuadro.
  - En el vertical, arriba, entre el 12 % y el 22 % del alto. Instagram tapa el 25 % de abajo con el texto del reel y los botones, y el borde de la derecha con los íconos.
- Los nombres «Firme» y «Chicote» de las fichas no entran al video: con la cuerda moviéndose, saltarían.

*8. El video en el sitio.*
- **Los archivos.** El sitio se construye desde `main` (`scripts/publicar.sh`), así que la copia del visor vive en git, en `videos/<slug>.mp4`, con una línea por video en `videos/LEEME.txt` que dice de qué commit y de qué fecha es. `python -m nudos sitio` la copia a `build/sitio/<slug>/video.mp4` si el nudo está en `publicados.txt`. La URL del visor (`/<slug>/`) no cambia: el video es un archivo más dentro de esa carpeta, sin QR propio.
- **Las reglas.** `EXTENSIONES` gana `.mp4`, y el sitio falla si un video pasa los 20 MB o si el sitio entero pasa los 900 MB, para quedar bajo el límite de 1 GB de GitHub Pages.
- **En la página.** El visor gana un botón «Ver el video», debajo del modelo 3D. Al tocarlo aparece un `<video controls playsinline preload="none">` horizontal, sin reproducción automática, para no gastar los datos de un celular que solo quería el modelo. Sin video, la página queda igual que hoy. La página no usa póster, porque el sitio sigue sin aceptar imágenes.
- **El costo en el repositorio (pregunta 3).** Son 36 videos de hasta 20 MB: unos 700 MB en `main`, y otro tanto en `gh-pages` cada vez que cambian todos, porque `publicar.sh` agrega un commit encima del anterior. GitHub recomienda repositorios de menos de 1 GB y avisa desde los 5.

*9. La cámara del vertical.* Usa las mismas tomas por paso, con su propio encuadre. `toma()` pasa a encuadrar la caja del nudo dentro de un área útil del cuadro, y no del cuadro entero:
- en el horizontal, el 80 % de arriba, para no tapar el título;
- en el vertical, la franja entre el 22 % y el 75 % del alto.

Como el as de guía es más ancho que alto, en el vertical el ángulo alrededor de la mesa se elige, de 30° en 30° y a no más de 90° del horizontal, para que el nudo salga lo más grande posible (pregunta 2). En una plantilla, sigue mandando que los palos tapen lo menos posible de la cuerda nueva.

*10. La marca oscura sobre la mesa del amarre.* Es la tapa de la punta (`rol: "punta"`) que `escena.js` exporta con la cuerda del paso 1. `mallas_anfitrion` solo saca las mallas con rol «cuerda», así que la tapa se queda fija sobre la mesa en todo el video. Se ve en la prueba de T17, abajo a la izquierda. El arreglo es sacar también «punta» y «dedo». Se confirma listando los roles que exporta.

*11. El costo de render, medido (25 nov, RTX 4070).* Medí 6 cuadros del enhebrado de cada piloto, con la escena de T16:

| Tamaño | Muestras | Denoiser | s por cuadro |
|---|---|---|---|
| 1280 × 720 | 64 | CPU | 3,5 (amarre) y 6,8 (as de guía) |
| 3840 × 2160 | 64 | CPU | 31 |
| 3840 × 2160 | 64 | tarjeta | 12,8 |
| 3840 × 2160 | 32 | tarjeta | 8,5 |
| 3840 × 2160 | 16 | tarjeta | 6,5 |
| 1080 × 1920 | 32 | tarjeta | 2,0 |

- **El denoiser en la CPU es lo que más cuesta en 4K.** En la tarjeta, el cuadro baja de 31 a 13 s. Las fichas lo dejan en la CPU para que imprimir dos veces dé lo mismo. En un video eso no hace falta, así que `video` lo pone en la tarjeta.
- **32 muestras alcanzan.** En el as de guía, 32 y 64 muestras difieren en 0,3 niveles de 255 en promedio, y solo el 0,08 % de los píxeles en más de 8 niveles. La comparación del amarre no vale: el cuadro de 32 muestras salió sin el tramo resaltado. Lo reviso al implementar, porque puede ser un error de la escena.
- **Queda un costo fijo de unos 4 s por cuadro en 4K**, el mismo con 16 que con 64 muestras. Es armar toda la escena en cada cuadro (`vaciar()`, los materiales, las texturas de la trenza de 1024 px, la mesa y el anfitrión), el denoiser y escribir el PNG. `use_persistent_data` casi no lo baja (de 8,5 a 8,0 s). La escena pasa a armarse una vez por llamada a Blender: en cada cuadro solo se cambia la malla de la cuerda, la cámara y, si cambian, las luces. Los PNG se escriben con compresión baja. **Meta: unos 6 s por cuadro en 4K.**
- **Los cuadros repetidos se dibujan una vez.** En las pausas, con la misma pose y la misma cámara, se dibuja un cuadro y se copia. Es cerca del 10 %.
- **Por nudo (unos 45 s, 2700 cuadros):**
  - el horizontal, de 4 a 6 horas (de 6 a 8,5 s por cuadro);
  - el vertical, 1,5 horas;
  - el motor, de 5 a 20 minutos.
- **Los dos pilotos:** de 11 a 15 horas, de noche.
- **Los 36 nudos de T19:** de 200 a 270 horas, de 8 a 11 días de render seguido. Es menos que las 340 a 560 horas que estimaba la descripción, pero sigue siendo mucho (pregunta 4).

*12. Los módulos.*
- `nudos/video.py`: la orden, la línea de tiempo con la velocidad, los títulos, el armado y ffmpeg. Toma de `prueba_atar.py` la línea de tiempo y la cámara, que pasan a este módulo, y `prueba-atar` las importa de aquí.
- `nudos/animar.py`: la cola en la mano, la interpolación por ángulo, el encuadre del nudo y el apretado.
- `nudos/fisica/atar.py`: la mano que espera y la falla por salto.
- `render/blender/escena.py`: el modo video, con la escena armada una sola vez y el denoiser en la tarjeta.
- `render/titulo.html`: el título de cada paso.
- `nudos/exportar.py`, `sitio/plantilla.html` y `sitio/visor.js`: el video en el visor.
- **Pruebas, rápidas:**
  - la velocidad interpola bien y no saca cuadros fuera de la simulación;
  - la interpolación por ángulo no baja del radio de B;
  - la mano que espera no deja saltos de más de 0,35 d con el gancho de T17;
  - los títulos caben;
  - el sitio acepta `.mp4` con el tope y rechaza uno de más;
  - el visor sin video queda igual.

*Lo que decidió Gabriel (25 nov, al aprobar el diseño).*
1. **Sin audio** por ahora. Puede que más adelante quiera agregarle. *(Cambió el 26 nov: los tres videos llevan efectos de sonido sintetizados; ver «Cómo se hizo T18», punto 7.)*
2. **El vertical puede girar el nudo** hasta 90° respecto de la ficha.
3. **Los videos del visor van en `main`.** `publicar.sh` no cambia.
4. **T19 en 4K a 60 fps, sin reescalar, y lo corre Gabriel.** Una sola orden pone todos los nudos en cola y los va haciendo uno tras otro, para dejarla corriendo de noche: `python -m nudos video --todos` (o con varios slugs). Si se corta, al volver a correrla sigue donde quedó: no vuelve a atar los nudos con la misma huella, no vuelve a dibujar los cuadros que ya están y no vuelve a armar los videos que ya están completos. Al terminar cada nudo anota en `NUDOS_VIDEOS/cola.txt` lo hecho, lo que falló y cuánto tardó. Un nudo que falla no detiene la cola. Esto se implementa en T18 y se prueba con los dos pilotos.

**Criterios de aceptación:**
- [ ] `python -m nudos video <slug>` arma los dos formatos.
- [ ] Los dos pilotos se atan sin fallas, sin saltos de más de 0,35 d entre cuadros y terminan con el nudo apretado. El amarre dura 50 s o menos.
- [ ] El visor del as de guía muestra su video, de 20 MB o menos, y la URL del QR no cambia.
- [ ] Gabriel aprueba los videos de los pilotos; los de los demás nudos se arman en T19.

**Dependencias:** T17. **Tamaño:** M, más el tiempo de render. T14b midió unos 7 s por cuadro a 1280 × 720 con 64 muestras, a 30 fps: los 36 nudos en dos formatos, de 30 a 50 horas. Con el formato de arriba, si el tiempo crece con los píxeles y los cuadros, el horizontal cuesta 18 veces eso (9 veces los píxeles y el doble de cuadros) y el vertical, 4,5 veces: de 340 a 560 horas, de dos a tres semanas de render seguido. (El 25 nov se midió el tiempo real: está en el punto 11 del diseño.) T16 mide el tiempo real por cuadro en 4K y busca bajarlo (la GPU, menos muestras con el denoiser) antes de comprometer los 36 videos. El vertical se renderiza con su propia cámara: recortar el horizontal corta el nudo.

**Cómo se hizo T18 (25 y 26 de noviembre de 2026; Gabriel aprobó las previas y el audio el 26 nov; faltan los videos en 4K, que renderiza él):**
- **Los módulos:**
  - `nudos/video.py` tiene la orden (`python -m nudos video <slug> [...] [--todos] [--previa] [--solo …]`), el atado guardado con su huella, la línea de tiempo con la velocidad, la cámara de cada formato, los títulos, Blender, ffmpeg y la cola.
  - Toma de `prueba_atar.py` algunas piezas chicas (`_mirar`, `_tapado`, `_mezclar`, `_tramos` y `mallas_anfitrion`), en vez de moverlas: `prueba-atar` sigue igual.
  - `render/blender/escena.py` gana el modo video: la escena se arma una vez por llamada, cada cuadro cambia solo la cuerda, la cámara y las luces, y el denoiser va en la tarjeta.
  - `nudos/exportar.py`, `sitio/plantilla.html` y `sitio/visor.css` muestran el video en el visor.
- **Dónde quedan las cosas:**
  - El atado y los cuadros, en `NUDOS_CUADROS/<slug>/` (`%LOCALAPPDATA%\nudos\cuadros`). El diseño ponía el atado en `build/<slug>/video/`, pero el del amarre pesa unos 80 MB y queda mejor junto a sus cuadros, fuera de Drive.
  - Los videos, en `build/videos/<slug>/` (Gabriel, 25 nov: los quiere en la carpeta del libro; `NUDOS_VIDEOS` da otra), con un `.json` al lado de cada uno con la firma de sus cuadros. La cola anota cada nudo en `build/videos/cola.txt`.
  - **Los cuadros se borran en cuanto su video queda armado.** Un cuadro en 4K pesa unos 33 MB, no 12, así que el horizontal de un nudo ocupa unos 78 GB mientras se dibuja, y C: tiene 95 GB libres. Volver a correr la orden con un video ya armado no los necesita: lo reconoce por su firma.
  - **Dos renders a la vez en la misma tarjeta** (medido, 25 nov): cada cuadro en 4K tarda 14,6 s en vez de 8,5. Son 7,3 s por cuadro, solo un 15 % más rápido, así que la cola dibuja uno a la vez.
- **Lo que cambió del diseño, medido:**
  - **La gaza pequeña (punto 4).** Interpolar el ángulo de la tangente no sirve: con las colas alineadas, el ángulo de la cola gira 2πu, y corregir la punta estira la cuerda hasta un 30 %. Suavizar la recta tampoco: de A a B la cuerda pasa por una cúspide (doblada sobre sí misma), y llevar cada nodo al medio de sus vecinos no la abre. Lo que funcionó es que la cuerda no siga a la guía donde la guía dobla más cerrado que `RADIO_GUIA` (1,5 d, el radio de la gaza pequeña de la ficha): ahí el resorte hacia la guía se afloja (con el cuadrado del radio sobre 1,5, también 1,5 d a cada lado) y la memoria no pide más curva que esa (`_aflojar`). La cuerda forma el lazo sola, con su rigidez. El salto baja de 0,6 a 0,34 d, y el motor tarda 35 s en ese paso en vez de 300.
  - **La punta del amarre (punto 4).** Que la mano espere a la punta costaba demasiado: la mano siempre queda algo atrás cuando arrastra cuerda con roce, así que el paso 3 repetía 2803 cuadros (47 s). Y al pasar los 30 cuadros de espera, la punta se soltaba igual (0,48 d). Se quitó. En su lugar, `repartir_saltos` reparte un cuadro que salta más de 0,35 d en los subpasos del motor que llevan a él, que son estados reales y ya comprobados. Si un subpaso todavía salta de más, lo reparte en línea recta, que es la que `comprobar` verifica libre entre dos estados. El salto queda en dos a cinco cuadros. En el amarre se agregaron 10 cuadros así (4 en el paso 2 y 6 en el 3), y el salto más grande queda en 0,34 d. En el as de guía no hizo falta.
  - **El apretado (punto 6).** En el as de guía son los pasos del modo 2 del motor, guardados con `trayectoria` (en `asentar` y `apretado_delante`). En el amarre, la recta del último paso al apretado de la ficha queda libre según `comprobar`, así que no hizo falta asentar otra vez. `video` pone `NUDOS_MOTOR=1`: sin eso, el apretado no tomaba el motor, iba en línea recta y la cuerda se atravesaba.
  - **La velocidad (punto 3).** Al doble y al triple, el amarre duraba 55,7 s. Con el triple en lo nuevo después de los primeros 6 d de cada paso, y el quíntuple en los pasos que terminan una serie, dura 48,1 s. El as de guía dura 45,1 s.
  - **Los títulos** se agrandaron en el vertical (×1,6), porque se leen en un celular. El nudo va entre el 29 % y el 76 % del alto.
  - **El encuadre del as de guía (punto 5).** Un paso sin cruces (el 1) se corta desde el primer cruce del paso siguiente.
  - **La marca oscura (punto 10)** era la tapa de la punta del paso 1 (rol «punta»). `mallas_anfitrion` ya no la exporta, y en la previa del amarre no aparece.
- **Pruebas:** `tests/test_video.py` (la velocidad, los fundidos, la cúspide, el reparto de los saltos, la toma dentro del área útil, las series, y el sitio con video, sin video y con un video de más). `tests/test_audio.py` (dónde roza la cuerda, el clic y el golpe en su lugar y su nivel, la pista sin ceros seguidos, pegar el audio sin tocar la imagen y el sello viejo). La suite entera: 800 pruebas en 5 minutos, antes del audio.
- **Las previas** de los dos pilotos se armaron sin fallas (`--previa`, 0,6 s por cuadro).
- **El render, más rápido (Gabriel, 26 nov: «el CPU está casi sin usar»).** Medido durante el render del amarre: en cada cuadro la tarjeta trabaja cerca de 1,5 s y queda sin uso unos 2 s, con un solo núcleo ocupado. Se cambiaron cinco cosas:
  1. **Escena persistente:** el modo video pasó a `render/blender/video.py`, con `use_persistent_data`. La cuerda es siempre el mismo objeto con otra malla, y las luces solo se mueven cuando cambia la toma. Cycles ya no vuelve a subir las texturas ni el anfitrión en cada cuadro.
  2. **El PNG sin comprimir:** en 4K pesa casi lo mismo y no ocupa un núcleo.
  3. **Una sola llamada a Blender por formato,** en vez de una cada 120 cuadros. Mientras dibuja, hasta 8 procesos le preparan las mallas, a lo más 48 cuadros por delante, y Blender espera cada npz. Cada cuadro se guarda en cuanto Blender lo termina, así que si la orden se corta se pierde a lo más uno.
  4. **Armar el video** compone los cuadros sobre blanco, con sus títulos, en hasta 8 procesos y en orden.
  5. **La cola** construye y ata el nudo siguiente en otro hilo mientras Blender dibuja el actual.
  6. **El cuadro entero de una vez** (sin las teselas de 2048 px que Cycles usa por omisión) y **un muestreo adaptativo más permisivo**: umbral de ruido 0,03 en vez de 0,01 (Gabriel, 26 nov). Están en `CYCLES`, en `nudos/video.py`, y van en la huella de cada cuadro, porque el adaptativo puede cambiar un poco el dibujo. Gabriel descartó reescalar y bajar las muestras hasta ver la medición.
  7. **El audio (Gabriel, 26 nov).** Tres efectos sintetizados en `nudos/audio.py`, sin grabaciones ni bancos de sonido, así que no tienen licencia de nadie:
     - **El clic,** al aparecer el título de cada paso: un tono de 2,6 kHz con otro una octava arriba y otro una abajo, con pico a −8 dB.
     - **El golpe,** al terminar de apretar el nudo: un tono grave que baja de 150 a 55 Hz y un chasquido, con pico a −5,5 dB.
     - **El roce:** granos cortos, un impulso o un soplo de ruido por un resonador, como los tirones de la trenza al deslizar. Suena solo donde la cuerda roza, medido en cada cuadro: contra otra parte de la cuerda (el vecino más cercano a menos de 1,12 d que no es la misma parte), contra el anfitrión (sus muestras de superficie, las del aplastado de T15g, así que sirve con cualquier anfitrión) o al arrastrarse por la mesa. Cuanto más largo el roce y más rápido, más granos por segundo, que crecen con la potencia 0,6 del roce para que los grandes no tapen a los chicos. Cada grano tiene su pico (−16 dB), y el volumen sale de cuántos hay.
     - **Cómo se llegó, con dos pruebas sobre las previas:** el primer roce, ruido filtrado con el volumen de la velocidad, «suena más a ruido» (Gabriel). Al roce granular, subirle el volumen y limitarlo aplanaba todos los granos al mismo techo. El clic de la primera prueba le gustó, pero lo quería con más presencia: subió 4,7 dB frente al golpe, que no cambió.
     - **ffmpeg 9.1** deja de entregar el AAC cuando hay segundos de ceros exactos (las pausas) y el video no se arma, así que la pista lleva un ruido a −80 dB. Su `loudnorm` también devolvía una pista vacía con estos audios, así que no se usa.
     - **El audio se pega aparte** (`audio.pegar`, que copia la imagen sin volver a codificarla) y tiene su propio sello: si cambia, se vuelve a pegar en segundos, sin dibujar. La copia del visor lleva el mismo audio.
  8. **El sello de un video ya no depende del código de `nudos/video.py`,** sino de lo que decide su imagen (`firma_imagen`: los cuadros, los títulos, `ARMADO` y la codificación). Como los cuadros se borran al armar el video, antes cualquier cambio a ese archivo obligaba a dibujar todo otra vez. Un video armado con el sello anterior se reconoce por su cantidad de cuadros (`ya_armado`).
  9. **La revisión de Gabriel de las previas (26 nov):** «la cuerda se ve rara en ciertos movimientos», «parece que toda la cuerda brinca» y «se nota que la punta está hueca». Medido en los cuadros del video a 60 fps:
     - **Los brincos venían de recoger cuerda.** El último tramo tomaba en cada cuadro el largo que medía. Al acercarse la mano, quedaba comprimido, y como la cuerda casi no se encoge, empujaba al nodo de al lado: la mano nunca lo alcanzaba, la cuerda de adelante se arrugaba, el último tramo llegaba a 2,3 d y la punta saltaba hasta 2,3 d de un cuadro al siguiente. `salto_max` no lo veía porque solo comparaba cuadros con la misma cantidad de nodos. Ahora, al recoger, el tramo de la mano toma el largo de la guía (`CuadroGuia.recoge`). `saltos` y `repartir_saltos` alinean también los cuadros en que se da o se quita cuerda (`_ajustar`, como `comprobar`), y los de más de 0,35 d al dar cuerda (hasta 0,45) se reparten en los subpasos del motor. Queda en 0,34 d como mucho en el motor. En el video, el amarre llega a 0,40 d por cuadro solo en la punta durante la cámara rápida, que es movimiento y no un salto.
     - **El remate en codo** (de 112° a 133° entre el último tramo y el diámetro de antes) era sobre todo eso mismo. Además, `punta_suave` dibuja el último diámetro y medio sobre una curva suave cuando la cuerda dobla más de 25° en un nodo: queda en 26° como mucho, repartido.
     - **La punta hueca:** en el video la malla de la cuerda no tenía tapas (las de las fichas las pone `escena.js`). `malla_cuerda(..., tapas=True)` cierra cada punta con una cúpula baja, con el material del tramo de esa punta.
     - Pruebas: recoger la cola del gancho sin empujar la cuerda (falla sin el arreglo, con un salto de 1,85 d), los saltos al quitar un nodo, el reparto al dar cuerda, la punta sin codo y la malla cerrada.

  La huella de cada cuadro no cambió, porque el dibujo es el mismo. Probado con 8 cuadros de la previa de cada piloto: cada uno muestra su cuerda, que avanza de un cuadro al siguiente, con el resaltado. Falta medir el 4K cuando termine el render de Gabriel. El modo video viejo de `escena.py` se queda hasta entonces, porque ese render todavía lo usa.
- **El render en 4K, medido:** 8,0 s por cuadro con todo incluido: armar la malla de cada cuadro en Python, Blender con la escena armada una vez y el denoiser en la tarjeta, y escribir el PNG. No llega a la meta de 6 s. Las pausas ahorran el 14 % de los cuadros del as de guía (2338 distintos de 2704). Así, cada piloto en 4K tarda unas 5 horas, y con el vertical (unos 2,5 s por cuadro), unas 7 horas por nudo: los 36 nudos de T19, unos 10 u 11 días de render seguido.

#### El pulido a fondo: T20 a T24 (propuesta del 26 nov; Gabriel la aprobó el mismo día)

**De dónde sale.** Gabriel (26 nov) sintió que el render de Blender, el motor de física y el sonido no tuvieron la profundidad necesaria. Era el pendiente de T18 «Pulir a fondo el render en Blender y el motor de física». Pidió:
- **Render:** más elaborado, un material de cuerda con textura y relieve de verdad, una escena menos plana, videos más fluidos y videos más largos y útiles (paso a paso, errores comunes y una aplicación). Se pueden instalar complementos y programas.
- **Motor:** una cuerda que se mueva con fluidez y que no se encoja en cada paso.
- **Sonido:** más dinámico, con música (la elige o la crea Claude) y con voz.
- **Varios:** la marca naranja del chicote a veces deja de verse cuando la cuerda se encoge, y la tarjeta de los pasos puede ser más llamativa.
- **Repositorios para revisar:** lygia, react-three-rapier, react-postprocessing, librosa y video-shotcraft (abajo, qué se usa).

Va antes de T19: si T19 corriera hoy, gastaría 10 u 11 días de render en un aspecto que se va a cambiar. **El resultado esperado:** un video por nudo que enseña (el paso a paso con voz), corrige (los errores), muestra para qué sirve (la aplicación) y se ve y suena como un producto profesional, con una cuerda que se mueve como cuerda. Las fichas impresas solo cambian si se leen mejor en papel.

**Lo que decidió Gabriel (26 nov):**
1. **Video completo y reel.** Cada nudo tiene un horizontal de unos 2 min con apertura, paso a paso con voz, cómo revisar que quedó bien, errores comunes, aplicación y cierre, y capítulos para YouTube. El visor lleva el capítulo del paso a paso, por el límite de 1 GB del sitio. Además, un reel vertical de 45 a 60 s.
2. **La voz:** primero el mejor modelo local gratis, sin importar cuánto tarde en generarse. Si ninguno convence, ElevenLabs.
3. **Las aplicaciones son con objetos,** y D1 no cambia: solo los amarres sostienen personas. La propia ficha de la eslinga de andamio dice «no la uses como andamio ni como columpio», así que su aplicación es una repisa colgante. Si la ficha tiene sección de seguridad, entra también al video.
4. **Render: unas 2 semanas para los 36 nudos.** La prueba del cuadro final mide Cycles contra EEVEE, y el video usa el que se vea mejor dentro de ese tiempo. Las fichas siguen en Cycles.
5. **La música la elige y la crea Claude** (T23).

**Lo que había (medido el 26 nov):**
- **La cuerda en Blender** es un tubo de 32 lados, con la trenza como textura y relieve (bump), sin geometría, con rugosidad 0,8 y sin brillo de tela (dejaba un halo en el borde de los cruces). En el video hay un anillo cada 0,2 d sin suavizar (las fichas usan 0,08 d con Catmull-Rom), y todas las cuerdas son azules, así que los nudos de dos cuerdas saldrían mal.
- **La escena:** el render va sobre blanco. La mesa solo recibe sombras y nunca se ve, el fondo es de un color plano y hay dos luces de área. La vista es «Standard» con exposición −0,55, porque AgX lavaba el azul. No hay profundidad de campo, ni desenfoque de movimiento, ni compositor.
- **«Encogerse».** Cada paso de la ficha es un dibujo aparte, con su propio largo (el as de guía: 71,0, 87,6, 84,6, 86,8, 94,9, 102,6 y 109,7 d). El video conserva cada pose exacta, así que la mano *recoge* la punta (quita nodos: 2,2 s en los pasos 3 y 4 del as de guía) y después *enhebra* (`_partir` agrega nodos, y la cuerda le sale de la mano).
- **La «marca naranja»** es el resaltado ámbar del tramo que se mueve. Va por índice de nodo (`_tramos` en `prueba_atar.py`), así que desaparece cuando la cuerda se acorta por debajo de su comienzo, o cuando la pausa de una plantilla corta la cuerda en el hito. El remate del chicote (granate oscuro, 0,8 d) casi no se ve con la exposición −0,55.
- **El movimiento:**
  - Cada nodo tiene un resorte de 5 N/d hacia la guía, y la viscosidad (0,2 N·s/d) pesa unas 6000 veces más que la inercia. La cuerda no se mueve como cuerda: se deforma hacia la guía como una masa espesa.
  - «Acomodar» lleva cada nodo en línea recta, que es un morph.
  - Las velocidades de la mano cambian en seco (de 5 a 2,5 d/s cerca de un cruce).
  - Las plantillas van en cámara rápida (×3 y ×5), y `retiempo` toma el cuadro más cercano cuando cambia la cantidad de nodos, que al enhebrar es casi siempre.
- **El video:** dura unos 45 s y solo trae los pasos. El paso 1 no se anima. La cámara mezcla dos tomas en línea recta, se queda quieta 0,5 s y se mueve 0,8 s. La tarjeta es HTML de Edge, con un fundido lineal de 0,25 s.
- **El sonido:** mono, con los tres efectos de T18 (el clic, el golpe y el roce granular, que Gabriel aprobó). No tiene música ni voz, y la sonoridad no está normalizada.
- **El costo:** 8 s por cuadro en 4K, unas 7 h por nudo con el vertical. El motor tarda unos 15 min por piloto.
- **El visor:** three.js 0.160.0 con ACES, sombras VSM y la trenza en un canvas de 512 px. No tiene postprocesado ni mapa de entorno, y el cambio de paso es instantáneo. La versión 0.160 ya trae AgX y la anisotropía del material físico.

**Las tareas:**

| Tarea | Qué | Tamaño | Sesión |
|---|---|---|---|
| T20 | El aspecto: material, escena, luz, cámara; Cycles o EEVEE | L | «El aspecto», en su worktree |
| T21 | El motor al atar: largo fijo, manos que agarran, gravedad en lo que cuelga | XL | La del plan (modelo grande) |
| T22 | El video completo: capítulos, guion, cámara, tarjetas, errores, aplicación, reel | L | La del plan, después de T21 |
| T23 | El sonido: voz, música, diseño sonoro y mezcla | L | «El sonido», en su worktree |
| T24 | El visor: material, luz y postprocesado (lygia y three.js 0.160) | M | «El aspecto» |

Los pilotos son tres: el as de guía (libre), el amarre cuadrado (plantilla) y la eslinga de andamio (anfitrión, y la aplicación que pidió Gabriel).

#### T21: El motor al atar: largo fijo, manos que agarran y gravedad en lo que cuelga

**Solo cambia el modo «atar».** Asentar y apretar no se tocan: todo cambio en `nudos/fisica/` entra con valores por omisión que dejan todo como hoy. `referencia` y `comparar --reimprimir` comprueban que los 36 `modelo.json` y las imágenes no cambian, como en T15f, y la huella de `tests/test_apretar.py` tampoco.

**Lo que hoy lo hace tosco** (medido por la revisión de diseño del 26 nov):
- **La cuerda cambia de largo.** Recoger quita nodos y `_partir` los agrega. Por `_partir`, la mano no puede pasar de 10 d/s, y por eso las plantillas necesitan la cámara rápida.
- **`retiempo` toma el cuadro más cercano** cuando cambia la cantidad de nodos, así que la cámara rápida da saltitos.
- **El resaltado y el remate van por índice de nodo,** y la UV de la trenza sale del largo de cada cuadro: en el modo «firme», la textura camina por la cuerda.
- **La gravedad está apagada en la práctica.** Con 0,2 N·s/d, un nodo suelto cae a 0,0016 d/s, y con el resorte de 5 N/d cuelga 0,00006 d. Nada cuelga ni cae.
- **Las velocidades cambian en seco,** y «acomodar» es un morph.

**Lo que no se vería aunque se agregara: la inercia.** La mano llega a 5 d/s en 0,3 s, y una cola colgando se inclina menos de 1°. El roce cuadrático del aire es 10⁻⁴ del peso. Lo que sí se ve es la gravedad sobre la cuerda libre: que cuelgue, que se acueste y que caiga sobre la mesa.

**La medida de hoy (T21a, 26 nov).** `python -m nudos calidad` mide los cuadros del video tal como se ven (60 por segundo) y deja `build/calidad/<slug>.json`. Un brinco es una aceleración de más de 360 d/s² (0,1 d de diferencia segunda en un cuadro). Una parada en seco es la punta acelerando a más de 50 d/s²: la mano de T17 arranca a unos 17.

| | As de guía | Amarre cuadrado |
|---|---|---|
| Duración | 45,2 s (2710 cuadros) | 48,1 s (2884 cuadros) |
| Nodos | de 357 a 550; cambian 281 veces | de 242 a 2314; cambian 1003 veces |
| Largo de la cuerda | de 71,0 a 109,8 d (35 %) | de 48,2 a 461,8 d (crece con los pasos) |
| Recoger, acomodar (el morph) y encaje | 4,8, 6,6 y 3,6 s | 3,7, 3,0 y 3,1 s |
| Aceleración p99 y máxima | 340 y 906 d/s² | 217 y 868 d/s² |
| Brincos | 7 | 6 |
| Paradas en seco de la punta | 74 | 34 |
| Resaltado vacío o a medias | 144 + 578 de 2351 cuadros (31 %) | 331 + 1080 de 2645 cuadros (53 %) |
| Cámara: paradas, tiempo quieta y aceleración máxima | 14, 14 % y 222 d/s² | 14, 14 % y 852 d/s² |

**La meta de T21:**
- La cantidad de nodos no cambia, y el largo varía ±0,5 %.
- Cero segundos de recoger y de morph.
- Cero brincos y ninguna parada en seco de la punta.
- El resaltado nunca queda vacío ni a medias.

La cámara (las paradas y la aceleración) es de T22.

**El diseño (Gabriel lo aprobó el 27 nov):**
1. **Largo fijo y coordenada de material.**
   - Una sola cuerda para todo el video, en una sola grilla (la h del último paso).
   - El nodo j es siempre el mismo punto de la cuerda, σ_j, medido desde el extremo lejano del firme en un nudo libre o desde el nodo 0 en una plantilla. Así, el resaltado, el remate, la cinta del chicote y la trenza quedan pegados a la cuerda.
   - Desaparecen recoger, `_partir`, `cambio`, `recoge` y `_ajustar`.
2. **Las poses de video, que son las pausas.**
   - **En un nudo libre:**
     - Hay un depósito R de firme fuera del encuadre (lo que el firme gana en todo el nudo), y la cuerda mide L, el largo del último paso.
     - Cada pausa tiene el depósito, el tramo que dibuja la ficha (exacto, a 0,02 d, con su secuencia) y una cola de más, T_k = L − o_k − L_k.
     - En el as de guía, R = 16,6 d y L ≈ 126 d (632 nodos), y las colas de más miden 22,1, 22,1, 25,1, 22,9, 14,8, 7,1 y 0 d.
   - **La cola de más:**
     - Se acuesta en la mesa en la primera dirección, vista desde arriba, que no cruza nada.
     - Si no hay ninguna, queda en un arco levantado por fuera del nudo y fuera de la toma. *Cambió en T21c (Gabriel, 27 nov): el arco del paso 3 del as de guía subía 25 d en diagonal sobre el nudo. Ahora la cuerda de más espera en una bolsa dentro del nudo (ver «Cómo se hizo»).*
     - Un campo opcional del video (`video: {cola: …}`) la corrige donde la regla falle; las fichas lo ignoran.
   - **En una plantilla:** la pausa es la cuerda hasta el hito, más la cola en la mano, como hoy, y el resto va en la madeja. *Cambió en T21d (Gabriel, 27 nov): la madeja no pasa por debajo del palo de abajo, que descansa sobre la cuerda en la mesa, y el plan B tampoco. La cuerda sale de la mano (ver «Cómo se hizo T21d»).*
   - **La regla de la pausa se mantiene, precisada:** el tramo que dibuja la ficha es la pose de la ficha, con su secuencia, y el depósito, la cola y la madeja solo pasan por encima. Así cada transición sigue corriendo en paralelo con las demás. Si cada una partiera del final de la anterior, atar un nudo tardaría de 5 a 6 veces más.
3. **Manos que agarran.**
   - Una pinza sostiene 2 o 3 nodos (su posición y, si hace falta, su dirección), y puede soltar y volver a agarrar.
   - La que lleva el chicote lo toma a 1,5 d de la punta, así que la punta y su cinta siempre se ven.
4. **La guía nueva.**
   - Toma la punta, la lleva por encima de todo, la enhebra por el camino del paso siguiente (los tramos de encima suben con `alturas`, como hoy) y tira de la cola hasta su arco.
   - La cuerda que todavía no pasó cuelga como un seno, así que se recoge sola, sin cúspide.
   - Lo que cuelga flojo pasa siempre por encima, y se comprueba: si quedara debajo de un borde al tirar, se enrollaría en él.
5. **El tiempo.**
   - Arranques y frenadas de tirón mínimo, velocidades suavizadas y fases que se solapan.
   - La velocidad del video es C1, y `retiempo` siempre interpola.
   - Lo repetitivo de las plantillas se simula a 20 o 30 d/s con 3 o 4 subpasos, en vez de la cámara rápida: sin `_partir`, ya se puede.
6. **La gravedad en lo que cuelga.**
   - En los tramos libres (lo flojo y lo levantado), poca amortiguación y sin resorte, para que cuelguen y caigan.
   - Con **memoria plástica:** la curvatura de reposo se relaja hacia la actual, y así un lazo que se suelta no salta (un lazo de 10 d guarda unos 10 N·d de flexión, y un nodo tiene una masa de 2,6·10⁻⁷).
   - Los resortes hacia la guía se quedan, pero entran de a poco en el último 30 % de cada transición y reemplazan a `encajar`. La amortiguación de Rayleigh queda como opción.
7. **Las comprobaciones de cada cuadro:**
   - La cantidad de nodos fija y el largo con ±0,5 %.
   - Ningún par a menos de dmin y la CCD entre cuadros, como hoy.
   - El tope de 0,35 d de desplazamiento pasa a ser un tope a la aceleración (la diferencia segunda), porque un movimiento rápido y un brinco se distinguen por la aceleración. Si la gravedad se ve, el tope deja pasar g (1225 d/s²).

**Las subtareas, cada una con su prueba:**
- **T21a, medir y diseñar (M).** `nudos/fisica/calidad.py` mide en los cuadros guardados:
  - la velocidad, la aceleración y el tirón de cada nodo;
  - los brincos;
  - cuánto cambia el largo;
  - las paradas en seco;
  - cuántos cuadros salen del más cercano.

  La medida de los dos pilotos de hoy queda en este bloque. **Punto de control:** Gabriel aprueba el diseño.
- **T21b, las poses de video y el largo fijo (M).**
  - `animar.poses_video` arma σ, el depósito y la cola de más, validados.
  - `seguir` queda sin `_partir` ni recoger, y con pinzas.
  - Prueba: la misma cantidad de nodos en todo el video; las colas del as de guía a ±0,2 d de las de arriba; solo cruces por encima en lo agregado; y lo mismo dos veces.
- **T21c, la guía nueva, el tiempo y la gravedad (L),** con el as de guía. Prueba de 10 s y punto de control.
- **T21d, la madeja (L),** con el amarre cuadrado. Prueba de 10 s y punto de control.
- **T21e, el error, la falla y la aplicación (L, con la falla que pidió T22a).** Su diseño está abajo, en «T21e: el error, la falla y la aplicación».
  - **El error:** va del paso anterior a su pose, hace una pausa y vuelve atrás (los mismos cuadros al revés, que `comprobar` acepta mientras el movimiento sea casi estático). Después sigue con el paso correcto.
  - **La falla:** el nudo terminado con el error se usa y falla, y el bien hecho aguanta el mismo uso (nudos que se deshacen o se corren con carga, y anfitriones que se mueven).
  - **La aplicación:** el nudo apretado se coloca sobre la utilería, con la madera pasando por su lazo, y sus puntas se estiran hasta las anclas con la cuerda del depósito y se asientan con el motor. Ahí no se comprueba la secuencia vista desde arriba (con carga, el nudo se para), sino que nada se atraviese y que el lazo abrace la utilería.

**La prueba de punta a punta (lenta):** el as de guía atado entero, sin dibujar.
- Cero fallas de `comprobar` y la cantidad de nodos fija.
- El largo a ±0,5 %, cero brincos y ningún cuadro tomado del más cercano.
- Cada pausa con la ficha a 0,02 d y con su secuencia.
- No más del doble del tiempo de hoy.

**Lo que cuesta:** hoy, unos 15 min de motor por piloto; con todo, de 20 a 35. El riesgo alto es la gravedad en lo que cuelga, porque Newton pierde la viscosidad que hoy lo estabiliza. El riesgo medio es la guía nueva.

**Planes B:**
- Si la cola de más no se puede acomodar, queda en la madeja («en la mano») o se corrige con el campo del video.
- Si la gravedad no se estabiliza, los resortes se quedan y lo flojo cuelga como una catenaria dentro de la guía.
- Si la madeja no convence a la vista, la cuerda sale del cuadro por la mano. *Tampoco sirve en un amarre: lo que sale del cuadro también tendría que pasar por debajo del palo de abajo (T21d).*

**Cómo se hizo T21b y T21c (27 nov, con el as de guía):**
- **Las poses de video** (`animar.poses_video`): el nodo j es siempre σ = j·h.
  - El depósito es lo que el firme gana en el nudo (16,6 d en el as de guía, al formar la gaza pequeña), y entra por el firme.
  - La cuerda mide lo que pide el paso más largo con lo que todavía le falta al firme. En el as de guía es el último paso: 109,8 d y 550 nodos. No hizo falta el depósito de más del diseño (`DEPOSITO_FINAL` = 0).
  - Las colas de más miden 22,1, 22,1, 25,1, 22,9, 14,9, 7,1 y 0 d.
- **La cola de más:**
  - Se acuesta en la primera dirección que, vista desde arriba, no pasa a menos de 1,5 d de la cuerda, y sale con la dirección y la pendiente de la punta. Con una dirección promedio, el tramo de la ficha se separaba 0,025 d de ella en la punta.
  - En los pasos 3 y 6, la punta está dentro del nudo y ninguna dirección cabe. Primero la cola subía a 60° y salía del cuadro; Gabriel vio en la previa que en el paso 3 subía 25 d en diagonal sobre el nudo (27 nov), y ahora va en una bolsa (abajo).
  - `comprobar_poses` revisa la cantidad de nodos, el tramo de la ficha a 0,02 d (fuera de la bolsa), que tenga en el video los mismos cruces que en la ficha, que lo agregado pase solo por encima, y dmin.
- **La bolsa** (`_bolsas`, `_inflar`; Gabriel, 27 nov):
  - Los 25 d del paso 3 no son un error de cálculo: los cruces del as de guía quedan en el mismo punto de la cuerda en todos los pasos (se corren 0,3 d como mucho), y el chicote crece 2,2, 8,0, 7,8 y 7,1 d en los pasos 4 a 7. Con largo fijo, esa cuerda tiene que estar en algún lado.
  - Si la cola no cabe acostada, la cuerda de más espera en un tramo libre de la ficha (entre dos cruces, o del último cruce a la punta, a 0,75 d de los cruces y a 3 d de la punta) que se infla hasta medir lo que sobra. Toma la forma de una cuerda floja: gira lo mismo que en la ficha pero más despacio, y un giro de más, ψ(t) = Σ a_k sen(kπt), la cierra en sus puntas doblando lo menos posible (una elástica, con Newton y la condición de la punta). No dobla más cerrado que la ficha ni que 1,5 d, ni se acerca a la cuerda más de 1,5 d.
  - Antes, la bolsa se empujaba hacia afuera por la normal, pero con rampas de 3 d hacía codos de radio 0,3. También se probó tirarla hacia el nudo para que saliera más ancha y la cámara abriera menos, y las formas salían raras. El giro de la ficha se reparte en un tramo antes de estirarlo: dobla solo en los nodos, y estirada quedaba con codos.
  - La cuerda de más no vuelve para atrás por un cruce. Los pasos a los que se llega sin que la punta pase por un cruce nuevo comparten la bolsa (la gaza grande de los pasos 1 a 3, también en los que la cola cabía), y la del primer paso de un grupo va en la cuerda que ese paso tiende (la vuelta del collar del paso 6, y no la gaza).
  - En el as de guía, la gaza grande guarda 22,1 d en los pasos 1 y 2 y 25,1 en el 3: sale como una gota de unos 19 × 25 d, contra 14 × 15 en la ficha, y la cámara abre más en esos pasos. La vuelta del collar del paso 6 guarda 7,1 d y sale como una lengua hacia la derecha. Los pasos 4 y 5 llevan la cola acostada (22,9 y 14,9 d).
  - En los pasos con bolsa, la punta de la cuerda es la del chicote de la ficha: se ve, y nada sube fuera del cuadro.
- **La cinta** (`_Cinta`): si la punta de A ya está en el camino de B (a 0,3 d desde arriba y a 1 d de alto) y A tiene bolsa, la mano no la lleva por el aire: la levanta ahí y tira.
  - Lo que pasó por p* sigue el camino, como al enhebrar. La bolsa, desde su comienzo hasta p*, es una mezcla de la forma de A y la de B que mide lo que queda de ese lado, con resortes en toda la cuerda.
  - En el as de guía, el chicote sube por la gaza pequeña mientras la gaza grande se achica hasta su tamaño (paso 4), y baja por ella mientras la vuelta del collar se aprieta (paso 7).
  - La curva empieza en la bolsa y no donde A y B se separan: las fichas de dos pasos, asentadas cada una por su lado, difieren en todo el nudo (el chicote que sube empuja la gaza pequeña más de 0,5 d), y con eso la curva se tragaba los cruces.
- **La mano que acerca el chicote** (`_tramo_largo_firme(mano=True)`): en un paso «punta» en que la punta no pasa por ningún cruce nuevo (el paso 3 del as de guía), la mano toma la cuerda a 1,5 d de la punta y la lleva levantada hasta 1 d a mitad de camino, y todo va guiado nodo a nodo de A a B, con arranque y frenado de quinto grado. Con la punta por el aire y el resto suelto, el chicote se doblaba en un gancho. Con un anfitrión sigue yendo por el aire, porque la recta podría atravesarlo.
- **El barrido y el lazo** (Gabriel, 27 nov: en el paso 5 la cola se enrollaba):
  - En el paso 5 la mano traía la punta, 23 d lejos al final de la cola acostada, hasta junto al nudo para pasarla bajo el firme, y la cola suelta se amontonaba en un rollo.
  - **El barrido** (`_tramo_largo_barrido`, `_mezcla_angular`): la cola gira entera, como un limpiaparabrisas, desde donde el paso se separa del anterior. Cada tramo va de su ángulo en A al de B y la cuerda se arma tramo a tramo, así que no se estira ni se encoge, y pasa por debajo del firme, que sube donde la cruza.
    - Con la cola casi paralela al firme, el cruce corre hasta 1,7 d por cuadro: se sigue con 5 d de tolerancia (`_seguir_cruces(salto=)`), porque con 1 d cada cuadro era un cruce nuevo, con la cola encima, y la guía la subía 8 d.
    - Lo que sube cada tramo se empareja en 9 cuadros (el máximo y después el promedio): el cruce aparecía y desaparecía junto a la punta del firme, que saltaba a 3300 d/s².
    - Dura lo que tarda en girar, a 10 d/s, la cuerda a 15 d de donde empieza: unos 3 s.
  - **El lazo** (`_lazo`, `_tramo_largo_lazo`): en el paso 6, la cola acostada se dobla, con la misma mezcla de ángulos, en una bolsa junto al firme: el camino de B hasta la entrada, inflado con toda la cuerda que sigue. Después la punta cruza el firme por encima y la bolsa se achica con la cinta. Doblarla mezclando los lugares nodo a nodo la dejaba un 1 % más corta a mitad de camino, y el motor la arrugaba.
  - En el paso 5 el lazo no cabe: las dos puntas de la bolsa van casi paralelas junto al nudo, y 21 d de cuerda entre ellas se cruzan a sí mismos, en un ocho.
  - El orden (`_tramo_largo_enhebrar`): la cinta si la punta ya está en el camino; si no, el lazo, el barrido y, si nada cabe o hay un anfitrión, el aire con lo de detrás suelto. En el as de guía: 4 cinta, 5 barrido, 6 lazo y 7 cinta; ninguno va por el aire.
- **El resaltado, hasta la punta de la cuerda:** si la ficha resalta hasta su punta, el video resalta hasta la de la cuerda, con la cola acostada. Es el mismo chicote, y al enhebrar va adelante. En el paso 4 del as de guía, la punta subía por la gaza pequeña sin resaltar, y lo resaltado iba detrás, por el fondo de la gaza grande.
- **La guía** (`_tramo_largo_punta`):
  - La mano toma la cuerda a 1,5 d de la punta: tres nodos, con 200 N/d.
  - La trae por el aire a 10 d/s hasta la entrada, que queda 2,5 d antes del primer cruce nuevo.
  - La enhebra por el camino del paso siguiente a 5 d/s, o a 2,5 cerca de los cruces, con las alturas de T17. Después tira de la cola a 10 d/s.
  - Lo que ya pasó la entrada sigue el camino de la punta.
  - Lo que todavía no pasó va suelto: sin resorte ni viscosidad y con su peso. Su memoria es la forma que tenía al soltarse, que se endereza en 0,5 s (`ENDEREZAR`). Así cuelga, se arrastra y se recoge solo.
  - La pierna que va del nudo a la entrada vuelve a su lugar en los últimos 3 d del recorrido de la mano.
  - Las velocidades se suavizan con dos promedios de 1 d, y el arranque y el frenado son de quinto grado (0,5 s).
  - Al final, 0,4 s con los resortes subiendo hasta 50 N/d, en vez de `encajar`, y 0,15 s hasta la pose exacta: la cuerda queda a menos de 0,03 d.
- **La gaza pequeña** (`_tramo_largo_gaza`, el paso «firme» del as de guía):
  - En línea recta, nodo a nodo, el firme se ondulaba al correr y la gaza nacía de un gancho cerrado. Rizarla interpolando el ángulo de cada tramo dejaba su extremo a 14-17 d de donde llega el firme.
  - Un lazo no sale de una cuerda acostada sin levantarla: visto desde arriba, la cuerda gira una vuelta entera más, y eso pide una cúspide o un tramo que se levante.
  - Se probó que la gaza naciera chica y parada en el cruce y se acostara mientras crecía. Una gaza de menos de unos 7 d no cabe: el motor la arrugaba en la mesa y después la volteaba de golpe.
  - Ahora la cuerda que entra por el firme sale en una bolsa acostada junto al cruce (`_inflar`, hasta 8 d). La bolsa se voltea sobre su eje (`_voltear`): el tramo del chicote pasa por arriba del firme, que se corre por la mesa, como se forma un ojo con la mano, y en su cuello queda el cruce. Después crece hasta la gaza de la ficha mientras el firme sigue corriendo.
  - Los nodos van cada h a lo largo de esa curva, desde un punto fijo del otro lado del cruce, así que el firme corre a lo largo de sí mismo. Lo de más allá va de A a B nodo a nodo (se mueve 0,7 d como mucho), y un ajuste suave deja el primer cuadro en A y el último en B.
  - Los cruces que la bolsa levantada hace vistos desde arriba ya van separados: solo suben los que lo piden, con 0,3 d de holgura. Con la de siempre (1 d), el tramo de encima subía de más sobre el que ya se levantaba y se estiraba un 45 %.
  - Sirve cuando la cuerda que entra por el firme suma una sola gaza, del lado de la bolsa; si no, el paso sigue en línea recta.
  - En el as de guía, el paso dura 3,6 s, y su aceleración más alta bajó de 970 a 146 d/s².
- **El motor** (`atar.seguir`, con `CuadroGuia.largo_fijo`, `viscosidad` y `suelto`):
  - Los largos de reposo son los de la guía.
  - La viscosidad va por nodo (`Sistema.paso` la acepta así, y con una sola da lo mismo bit a bit).
  - Lo suelto lleva la memoria de cuando se soltó. Con la memoria plástica que decía el diseño (la forma de cada cuadro), la cuerda se quebraba en un codo de 66° detrás de la mano.
- **Lo que hubo que arreglar al probar:**
  - Una curvatura NaN en la guía cuando dos de sus puntos quedaban juntos (`_curvatura_segura`).
  - Un cruce de la cola en arco tomado por uno del camino nuevo: los cruces de A solo cuentan en el tramo que ya está en su lugar.
  - La punta se trababa bajo un tramo en el paso 7 porque la altura de la mano entraba después de las alturas de los cruces. En T17 entraba antes, y ahora también.
- **El video:**
  - Las pausas son las poses de video.
  - El resaltado va en σ y la trenza también (`malla_trenza(s=)`), así que no se achican ni caminan.
  - La cámara encuadra solo el tramo de la ficha.
  - El foco va a la punta del paso y pasa a la mano cuando esta se acerca (`Cuadro.foco`).
- **Lo suelto se reacomoda en unos cuadros, no en uno.**
  - Sin roce con el aire y con tan poca masa, la cuerda suelta que se zafaba de otro tramo cambiaba de lugar en un solo cuadro, con hasta 10 875 d/s².
  - Ahora la frena una amortiguación proporcional a su rigidez (de Rayleigh: `atar.RAYLEIGH`, 0,03 s, con `Sistema.paso(rayleigh=)`), que no frena la caída por su peso.
  - Solo va en los cuadros con cuerda suelta: con la cuerda toda guiada, estiraba el firme un 1,5 %.
- **La guía, sin escalones** (los picos que quedaban venían de la guía, no del motor):
  - La mano levantaba el camino solo hasta la punta, y la punta caía entre un nodo levantado y otro no. Su altura iba y venía 1 d cada vez que pasaba un nodo, con hasta 4800 d/s² en la guía, y los tramos que se levantaban sobre ella la seguían. Ahora lo que viene por delante también va levantado.
  - El aire llegaba a la entrada sin las alturas de los cruces del camino. Ahora los últimos 2 d del aire se juntan con el camino en cada cuadro (`MEZCLA`).
  - Los cambios de velocidad de la mano se reparten en 2,5 d, porque con 1 d la punta frenaba en seco al pasar de 10 a 2,5 d/s.
  - Se probó una punta más rígida (20 N/d de la mano al extremo) y empeoró: chocaba más con lo que roza.
- **Sin sacudón al soltar la cola** (el primer cuadro de cada tramo la movía 0,33 d):
  - Los largos de reposo van de los de la pose de partida a los de la de llegada (`_largos_de`). En las fichas del motor, la cuerda asentada queda un 0,1 % más corta que h, y la cola de más medía h. Al soltarse, lo guiado la empujaba a lo largo.
  - La cola se apoya donde descansa la cuerda suelta, a unos 0,55 d, y no a 0,5: el contacto con la mesa la subía 0,1 d de golpe.
  - Ahora el primer cuadro se mueve 0,02-0,04 d.
- **El video:** la velocidad de la línea de tiempo valía 0,9999999999999999 en vez de 1 (el promedio de unos), y `retiempo` corría un cuadro cada tanto.
- **La medida del as de guía, antes y después** (`calidad`, el video entero):

| | T21a (26 nov) | T21c (27 nov) | T21c con la bolsa, el barrido y el lazo (27 nov) | Y la gaza pequeña volteada (27 nov) |
|---|---|---|---|---|
| Duración | 45,2 s | 51,3 s | 40,2 s | 40,5 s |
| Nodos | de 357 a 550; cambian 281 veces | 550; no cambian | 550; no cambian | 550; no cambian |
| Largo de la cuerda | de 71,0 a 109,8 d (35 %) | de 109,64 a 110,12 d (0,44 %) | de 109,63 a 109,97 d (0,31 %) | de 109,67 a 109,97 d (0,28 %) |
| Recoger y morph | 4,8 y 6,6 s | 0 y 3,3 s (la gaza pequeña) | 0 y 3,3 s (y 1,2 s de la mano que acerca el chicote) | 0 y 1,2 s (la mano que acerca el chicote) |
| Aceleración p99 y máxima | 340 y 906 d/s² | 271 y 2192 d/s² (la cuerda que cae y se apoya) | 194 y 970 d/s² (la gaza pequeña) | 156 y 328 d/s² |
| Brincos (más de 360 d/s²) | 7 | 6 | 2 | 0 |
| Picos y temblores | sin medir | 0 y 0 | 0 y 0 | 0 y 0 |
| Paradas en seco de la punta | 74 | 45 (28 frenadas: cambios de rapidez) | 12 (11 frenadas) | 12 (11 frenadas) |
| Resaltado vacío o a medias | 31 % de los cuadros | ninguno | ninguno | ninguno |

  Las fases del nudo, antes de la bolsa: 13,2 s en el aire, 8,3 enhebrando, 8,2 tirando de la cola, 3,3 la gaza pequeña, 2,4 asentando, 0,9 acercando, 1,5 apretando y 13,5 de pausas. Lo que más duraba era traer la punta por el aire, que no enseña nada. Con la bolsa, el barrido y el lazo ya nada va por el aire con la cola suelta. Con la gaza volteada: 3,6 s formando la gaza pequeña (1,1 la bolsa, 0,9 el volteo y 1,7 creciendo), 1,2 acercando el chicote con la mano, 3,2 doblando la cola en el lazo del paso 6, 2,9 barriendo en el 5, 8,6 enhebrando, 2,6 tirando, 2,4 asentando, 0,9 acercando, 1,5 apretando y 13,5 de pausas. La cámara (14 paradas, quieta el 16 % del tiempo) es de T22.
- **Los seis tramos del as de guía:** sin fallas, con el largo entre 0,9984 y 1,0018 del nominal y sin ningún pico ni temblor; unos 3 min de motor los seis a la vez.

**Cómo se hizo T21d (27 y 28 nov, con el amarre cuadrado):**
- **Por qué no hay madeja:**
  - El palo de abajo descansa sobre la cuerda en la mesa. Su eje va a radio + 1 = 3,5 d y su cara de abajo, a 1 d de la mesa, así que debajo cabe una sola cuerda.
  - En las vueltas (pasos 2 y 3) la cuerda pasa seis veces por ahí, con 2,8 a 3,3 m por atar. Por debajo solo puede pasar la punta, con toda la cuerda que la sigue, así que una madeja en la mano no cabe.
  - El plan B tampoco sirve. Una cuerda entre dos puntos fijos no cambia las vueltas que da alrededor de un palo, así que lo que sale del cuadro por la mano también tendría que pasar por debajo.
  - En los ahorcados y en el cierre sí hay lugar, pero la madeja sería más grande que el amarre: 220 d por atar al empezar los ahorcados.
  - Gabriel eligió que la cuerda salga de la mano (27 nov). La otra opción era levantar los palos solo en el video.
- **La cuerda sale de la mano** (`poses_plantilla`, `_tramo_plantilla`, `animar_plantilla`):
  - La mano lleva lo que falta sin que se vea, y la cuerda nueva sale de ella y queda quieta donde la dibuja el paso, como un cable que se tiende desde un carrete.
  - La cuerda tiene siempre los mismos nodos: es la del último paso, con 462,5 d y 2314 nodos.
  - Lo que la mano todavía lleva espera donde va a quedar, sin dibujarse ni chocar. Así nada salta al aparecer, el largo de toda la cuerda no cambia, y la trenza y el resaltado van pegados a ella.
  - Nada se recoge ni se acomoda.
- **Las pausas:**
  - Se ve la ficha hasta el hito y 4 d de cola en la mano, por el camino del paso siguiente, para no moverla al arrancar.
  - Desde 12 d antes del hito, la pose pasa en 10 d de la ficha a ese camino. Junto al hito, la ficha dobla hacia lo que cae a la mesa (hasta 1 d y 39°), y lo atado se corre a lo largo de la cuerda de un paso al siguiente, porque se aprieta (hasta 0,7 d en los 40 d antes del hito).
  - Mezclado en 2,5 d, los tramos de la unión iban de 0,5 a 1,4·h y la trenza se apretaba y se estiraba. En 10 d y repartidos iguales, van de 0,9 a 1,1·h.
  - Lo que no se ve de una pose es lo mismo en la siguiente (`comprobar_poses_plantilla`).
- **La mano:**
  - Va a 5 d/s en los primeros 6 d de cuerda nueva, para que se vean. Después va a 20 d/s, o a 30 en los pasos que repiten (las vueltas y los ahorcados), en vez de la cámara rápida.
  - Va más despacio en las curvas, para que la punta no pase de 200 d/s² (un brinco son 360), y cambia de rapidez a 35 d/s² como mucho (una frenada en seco son 50).
  - Las rapideces se miden a lo largo del largo de verdad del camino, y no de σ. En los bordes de la unión los tramos pasan de h a 1,06·h, y la punta cambiaba de rapidez de golpe.
  - Arranca y frena con el quinto grado de T21c, y llega a 5 d/s. Con el frenado montado sobre la desaceleración, la rapidez cambiaba hasta 46 d/s².
- **Lo que ya se veía** va de la pose A a la B nodo a nodo en todo el paso, porque lo atado se aprieta.
- **El motor** (`seguir`) mueve solo lo que se ve. En cada cuadro agrega, quietos y donde esperaban, los nodos que salieron de la mano (`Cuadros.anadido`), y `comprobar` y `saltos` los conocen.
  - Los resortes van firmes desde el principio (50 N/d, `RESORTE_FIN`). Con los de siempre, al arrancar cada paso el motor acomodaba la cuerda unos 0,04 d en un cuadro, y la punta frenaba en seco.
  - Con los resortes firmes ya no hace falta asentar al final de cada paso.
- **El video:**
  - Cada cuadro sabe hasta dónde se ve la cuerda (`Cuadro.visible`), y se dibuja solo eso, con la punta entre dos nodos (`cuerda_visible`). La punta lleva su σ para la trenza y su velocidad para el desenfoque.
  - La punta va por una curva suave (de Catmull-Rom) entre los nodos de alrededor. En línea recta doblaba de golpe en cada nodo, y en una curva rápida temblaba.
  - La cámara encuadra solo lo que se ve y el foco sigue a la mano.
  - Ya no hay cámara rápida: `retiempo` siempre interpola.
  - `prueba-atar` también dibuja solo lo que se ve.
- **La medida de los dos pilotos** (`calidad`, el video entero; la punta del amarre es la que se ve, donde sale la cuerda de la mano):

| | As de guía, T21c (27 nov) | Amarre cuadrado, T21a (26 nov) | Amarre cuadrado, T21d (27 nov) |
|---|---|---|---|
| Duración | 40,5 s | 48,1 s | 50,0 s |
| Nodos | 550; no cambian | de 242 a 2314; cambian 1003 veces | 2314; no cambian |
| Largo de la cuerda | de 109,67 a 109,97 d (0,28 %) | de 48,2 a 461,8 d (crece con los pasos) | de 460,41 a 462,07 d (0,36 %) |
| Recoger y morph | 0 y 1,2 s (la mano que acerca el chicote) | 3,7 y 3,0 s (y 3,1 de encaje) | 0 y 0 |
| Aceleración p99 y máxima | 156 y 328 d/s² | 217 y 868 d/s² | 200 y 260 d/s² |
| Brincos (más de 360 d/s²) | 0 | 6 | 0 |
| Picos y temblores | 0 y 0 | sin medir | 0 y 0 |
| Paradas en seco de la punta | 12 (11 frenadas) | 34 | 161 (2 frenadas) |
| Resaltado vacío o a medias | ninguno | 53 % de los cuadros | ninguno |

  - **Las paradas en seco del amarre son las curvas:** la mano rodea los palos a 20 o 30 d/s, con hasta 200 d/s² hacia el centro, y la medida cuenta toda aceleración de la punta de más de 50. Lo que se ve como un frenazo son las frenadas, cuando cambia la rapidez.
  - **Las dos frenadas** son casi quietas (de 0,4 a 1,7 d/s), al arrancar el paso 5. La cola del paso 4, que va por el camino del 5, queda junto a lo atado a la distancia en que la barrera empuja, y el motor la aparta 0,04 d en un cuadro. No llega a brinco ni a pico.
  - **Las fases del amarre:** 34,1 s tendiendo la cuerda, 13,5 de pausas, 1,5 apretando y 0,9 acercando a cada pose.
  - **El motor:** de 75 a 811 s por paso, con la máquina ocupada; los seis pasos, en 17 min con tres procesos (`NUDOS_PROCESOS=3`). Con seis a la vez, la máquina se quedó sin memoria mientras otra sesión corría `referencia` con Blender (92 de 94 GB comprometidos).
- **Con EEVEE.** Mientras tanto, los videos pasaron a EEVEE con 32 muestras (T20, 27 y 28 nov). Con `main` encima, la medida del amarre sale igual, y la previa y la prueba en 4K se volvieron a dibujar con EEVEE.
- **La previa** (`build/videos/amarre-cuadrado/amarre-cuadrado-previa.mp4`): 50,0 s y 6,9 MB, dibujada en 23 min (1434 cuadros distintos). Con Cycles había tardado 46 min, con la máquina ocupada.
- **La prueba de 10 s en 4K** (`build/videos/amarre-cuadrado/amarre-cuadrado-prueba-4k.mp4`): el paso 4, el primer ahorcado, con 600 cuadros a 60 fps y 90 MB, dibujada con EEVEE en 39 min (unos 4 s por cuadro, con la suite corriendo al lado una parte). Con Cycles había tardado 67 min.
- **Las fichas, otra vez:** la comparación se hizo contra f1c6fef, antes de llevar los commits encima de `main`. Construir e imprimir siguen sin usar ninguno de los archivos que cambió T21d. La suite pasa entera con `main` encima (98dbfb9): 977 pruebas.
- **Las fichas no cambian.** Construir e imprimir no usan nada de lo que cambió (`animar.py`, `fisica/atar.py`, `fisica/calidad.py`, `video.py` y `prueba_atar.py`). Para comprobarlo, `referencia` con three.js desde un worktree de `main` (f1c6fef) y con el código nuevo, el mismo día, y `comparar`:
  - Los 36 `modelo.json`, iguales byte a byte.
  - Las imágenes, iguales. Tres nudos salieron con unos píxeles en 1 nivel (de 3 a 16) por imprimir mientras se dibujaba la previa, e iguales al imprimirlos otra vez con los dos códigos.
- **Pruebas** (`tests/test_plantilla_largo_fijo.py`):
  - las poses del amarre;
  - lo que se ve de la cuerda;
  - la guía de las vueltas, con la cuerda quieta donde la deja la mano y la punta sin frenadas en seco ni brincos;
  - una cuerda recta atada con el motor;
  - `comprobar` con los nodos que salen;
  - la calidad con la punta que se ve.

#### T21e: el error, la falla y la aplicación (diseño del 28 nov, para que Gabriel lo apruebe)

**Lo que pide T22a** (Gabriel, 28 nov). En el capítulo de errores, el error se ata, se marca y se termina rápido, y el nudo se usa hasta que falla. Después se vuelve al paso anterior, se ata el paso correcto y el nudo bien hecho aguanta el mismo uso. Cada uno de los demás errores muestra su falla. En la aplicación, la cuerda empieza floja, se tensa con la carga y el nudo aguanta. Al motor le pide dos cosas que hoy no hace: que un nudo se deshaga o se corra con carga, y que un anfitrión se mueva. La utilería con su aspecto es de T22b; para el motor son sólidos simples.

**Lo que se probó antes de diseñar** (28 nov, con el motor de hoy, en scripts fuera del repositorio; las imágenes, en `revision/t21e/`):
- **As de guía.** El paso 7 con el cruce 1 al revés y el bien hecho, con roce y sin memoria. Un poste parado (de radio 3 d) pasa por la gaza, y el firme se tira con 20 N, en pasos cuasiestáticos.
  - El bien hecho se aprieta: el firme corre 9,9 d (lo flojo de la ficha), se detiene y conserva sus 7 cruces.
  - El de la gaza al revés se vuelca. La gaza pequeña desaparece y el chicote queda dando una vuelta al firme, que es un nudo corredizo. La gaza se cierra contra el poste, el chicote se sale, y la cuerda queda corriendo alrededor del poste: de 7 cruces a 1, con el firme 41 d más lejos y todavía corriendo. Es la falla de la especificación: «no traba y se deshace».
  - Sin el poste, con la gaza sostenida en un punto, el del error se vuelca igual, pero el chicote queda trabado con su vuelta al firme. Por eso el uso lleva el poste, que además es el de la aplicación.
- **Amarre cuadrado.** El terminado, bien y con los ahorcados por encima, con el palo de arriba girado de a poco alrededor del eje vertical del cruce, midiendo el par que hace la cuerda.
  - Con la tensión de atado de las fichas (60 N en todo lo atado y 150 en los ahorcados, por el lugar en la cuerda), el del error resiste más: 83 N·d a 1°, 326 a 3° y 1564 a 8°, contra 38, 110 y 706 el bien hecho.
  - Tampoco sale con lo que podría hacerlo flojo. Con las vueltas a 20 N, resiste 78 N·d a 1° contra 37; con los ahorcados por encima sin apretar (20 N), 77; con las vueltas un 3 % más largas al asentar, para que los ahorcados se lleven la holgura, 71 contra 36.
  - La plantilla traza las vueltas pegadas a los palos y el motor las asienta tensas, así que nunca quedan flojas, y los ahorcados por encima rodean el palo de arriba y lo sujetan más. Con cuerda real, lo que hace flojo al error es la holgura con que se dan las vueltas a mano, que solo se llevan los ahorcados entre los palos. Eso el motor no lo tiene.
  - Es el amarre de hoy. El amarre tallado (T15e, como la foto de Gabriel) cambia la geometría de las fichas, del error y del terminado apretado, así que se vuelve a medir cuando entre.
- **Eslinga de andamio.** El paso 4 con el seno por debajo no sale invirtiendo cruces. Con el seno por debajo de la 1 y la 3, el anillo no queda sobre las caras de delante y de atrás (los cruces 6 a 9), sino atrapado bajo las vueltas, en la cara de arriba, y el motor no puede partir de esa cuerda. El terminado con el error necesita un trazado propio.

**1. El error, sin física nueva.**
- **La pose del error** es la del paso que reemplaza, con la misma cuerda del video: los mismos nodos, el mismo depósito y la misma cola o bolsa. Solo cambia el tramo de la ficha, que es el de `modelo.error`. En una plantilla, es la de `poses_plantilla` con la cuerda de la variante.
- **De dónde parte:** de la última pose en que el error y el nudo bien hecho son iguales.
  - En un nudo libre, del paso anterior: en el as de guía, el 1, y en la eslinga, el 2.
  - En el amarre, la variante cambia desde el primer ahorcado (`VARIANTES`), así que parte del paso 3 (las vueltas) y ata los tres ahorcados por encima. Lo correcto son los pasos 4 y 5.
- **El motor lo ata** con la misma manera que el paso correcto (`animar_largo` o `animar_plantilla`) y las mismas comprobaciones: la secuencia, el largo, `comprobar` y `calidad`.
- **La vuelta atrás** son los mismos cuadros al revés: `comprobar` y `calidad` miden lo mismo en los dos sentidos.

**2. El nudo terminado con el error.** Se ata con el motor desde la pose del error hasta el final, igual que los pasos; T22b lo pasa rápido.
- **As de guía:** los pasos 3 a 7 con el cruce 1 al revés. Cada etiqueta conserva su encima o debajo entre pasos, así que el error sigue igual hasta el final.
- **Amarre:** la variante hasta el cierre (los pasos 6 y 7).
- **Eslinga:** el paso 4 con el error necesita su trazado. Va en la especificación, en `error.terminado` (formato v1.15): los segmentos y la secuencia de cada paso que sigue, cuando invertir los mismos cruces no alcanza. Para trazarlo hace falta una foto de Gabriel de la eslinga atada con el error hasta el final, por arriba y de lado.

**3. Los anfitriones que se mueven** (física nueva, `nudos/fisica/cuerpos.py`).
- **Un cuerpo** es un anfitrión rígido, como el palo de arriba o la tabla, con los grados de libertad que pide su uso: girar alrededor de un eje, correrse a lo largo de otro, o subir, inclinarse y voltearse. Tiene la masa, el peso y la inercia de su madera.
- **Va en el mismo Newton que la cuerda:** las incógnitas son la cuerda y los grados de libertad de cada cuerpo.
  - ipctk ya da la fuerza de la barrera y del roce sobre cada vértice del anfitrión, que hoy se descarta (`_recortar`). Con la derivada de los vértices respecto a cada grado de libertad, esa fuerza da la fuerza y el par sobre el cuerpo, y su rigidez.
  - El roce sale del movimiento relativo, así que la cuerda que toca un palo que gira es arrastrada por él.
- **La CCD no cambia:** entre dos iteraciones, cada vértice del cuerpo va en línea recta. Un giro se limita a 0,5° por iteración: entre esa recta y el arco que recorre el vértice quedan menos de 0,001 d, que la CCD no ve.
- **Los cuerpos no chocan con la mesa ni con otros anfitriones,** como hoy (el filtro de ipctk), y cada uso se arma para que no haga falta. El palo de arriba gira apoyado en el de abajo, sin separarse de él.
- **Todo va en clases nuevas:** `Sistema`, `MallaContacto` y `seguir` no cambian, así que asentar, apretar y atar dan lo mismo bit a bit.
- **Cada cuadro guarda dónde está cada cuerpo** (su giro y su lugar). `comprobar` arma el contacto con los cuerpos de cada cuadro, y entre dos cuadros la CCD mueve en línea recta la cuerda y los cuerpos.
- **El render:** `render/blender/video.py` acepta la matriz de cada anfitrión en cada cuadro. T22b le pone el aspecto a la utilería.

**4. La falla: el uso, con física.**
- **Las manos que usan el nudo.** Una mano sostiene nodos (la gaza), tira de ellos (el firme) o empuja un punto de un cuerpo (la punta del palo).
  - La que tira o empuja va a una velocidad, pero con una fuerza máxima: es un resorte hacia su meta, y la meta no se adelanta más de lo que da esa fuerza. Si el nudo aguanta, la mano se detiene; si se corre, la mano sigue.
  - Una carga, como el peso de las ollas, entra de a poco.
- **La cuerda** lleva su peso, el roce y una memoria que se va olvidando (`ENDEREZAR`), sin resortes hacia ninguna guía: lo que pasa lo decide el motor. Va en el tiempo del video (60 cuadros por segundo), con la amortiguación de Rayleigh de T21c para lo que se zafa.
- **El mismo uso en los dos nudos:** el terminado con el error y el bien hecho (la última pose del video), con la misma mano, la misma fuerza y el mismo tiempo.
- **Cada uso** tiene un nombre, que el error elige (`uso`, en el error y en cada uno de `otros`, formato v1.15). La lista empieza con los pilotos y crece con los 36. Las fuerzas y las velocidades van en el código, una sola vez por uso.
  - `tirar-del-firme` (as de guía): un poste parado pasa por la gaza, y una mano tira del firme alejándose del poste, a 10 d/s y con 20 N como mucho.
  - `empujar-el-palo` (amarre): el palo de arriba gira alrededor del eje vertical del cruce, y una mano empuja su punta.
  - `correr-el-palo` (amarre, la cuerda floja): el mismo empujón, con el palo de arriba corriéndose a lo largo del de abajo.
  - `subir-la-tabla` (eslinga): la otra punta de la tabla descansa en la mesa, y dos manos tiran hacia arriba del firme y del chicote; la tabla puede subir, inclinarse y girar.
- **Los errores sin imagen** (`otros`) parten del nudo bien hecho con un cambio, que va en `cambio` (formato v1.15):
  - `floja`: lo atado con holgura, sus tramos un 3 % más largos al asentar;
  - `lejos`: el nudo corrido a lo largo de la tabla, lejos de la punta;
  - `sola`: la tabla sin la eslinga de la otra punta.
- **El amarre espera al tallado** (Gabriel, 28 nov: que T21e pruebe primero con el as de guía). Con el amarre de hoy, el motor no da su falla (arriba). Con el tallado se vuelve a medir, y si sigue sin darla, va con el plan B:
  - El palo de arriba sigue el giro que se vea en la prueba de Gabriel (cuánto y en cuánto tiempo), con una mano fuerte, y la cuerda lo sigue con su física.
  - El bien hecho recibe el mismo empujón con la física de siempre: gira unos grados y vuelve al soltarlo (con 20 N en la punta, unos 5°). La fuerza del empujón se elige con la prueba.
  - La cuerda floja (`floja`) puede ir con física, porque ahí la holgura está en todo lo atado y nada se la lleva. Si el palo no se corre como en la prueba, también va con el plan B.
- **Lo que se comprueba:** `comprobar` con los cuerpos en cada cuadro; la cantidad de nodos fija y el largo a ±0,5 %; ni brincos, ni picos, ni temblores (`calidad`); y que el uso dé lo que dice la falla, con un umbral por uso. En el bien hecho, la mano se detiene, el palo vuelve a su lugar al soltarlo y la tabla no se inclina más de 5°; en el error, lo contrario.

**5. La aplicación.**
- **La escena** da la utilería como sólidos simples (fijos o cuerpos), las anclas y la carga, una por escena de `guion.ESCENAS` (`nudos/escenas.py`).
- **El nudo apretado se coloca con un giro rígido,** con su anfitrión si tiene, y con la madera pasando por su lazo. Sus puntas se alargan en línea recta hasta las anclas, con la holgura de la cuerda floja. Lo que queda fuera del cuadro lo dibuja T22b.
- **`toldo`:** el poste clavado (un cilindro parado) con la gaza a su alrededor, cerca del suelo, y el cabo hacia la esquina del toldo. La mano del toldo lleva el cabo de flojo a tenso, con 30 N como mucho.
- **`mesa-de-campamento`:** la cruz con el amarre, girada para que un palo quede parado (la pata) y el otro acostado (el travesaño). El travesaño es un cuerpo que puede bajar a lo largo de la pata; una olla lo carga con 20 N, y nada se mueve.
- **`repisa-colgante`:** la tabla, un cuerpo libre, con la eslinga en una punta y su espejo en la otra, y las cuatro puntas de la cuerda hasta el palo de arriba. La tabla empieza sostenida, se suelta y las ollas la cargan: las eslingas se tensan y la tabla queda horizontal.
- **Lo que se comprueba:** que nada se atraviese y que cada lazo abrace su madera (la cuerda da una vuelta alrededor de su eje), no la secuencia vista desde arriba.

**6. Para T22b, y la orden de prueba.**
- En `nudos/animar.py`: `pose_error`, `animar_error` (de la pose anterior al error) y `terminar_con_error` (del error al final).
- En `nudos/fisica/`: `usar` (el uso de un nudo terminado, con sus manos y sus cuerpos) y `aplicar` (la aplicación de una escena). Dan los cuadros de la cuerda, el lugar de cada cuerpo en cada cuadro, las mallas de la utilería, las fases, las fallas y las medidas, como `Animado`.
- `python -m nudos prueba-falla [slug ...]` deja en `build/falla/<slug>/` los cuadros y una previa corta en 960 × 540 de cada pieza: el error y su vuelta atrás, el terminado con el error, el uso con el error, el uso con el bien hecho, cada uno de los demás errores y la aplicación. Va en `CLAUDE.md`.

**7. Lo que Gabriel prueba con cuerda real.** El motor no puede mostrar una falla que no pasa, y cómo se monta cada uso sale de estas pruebas. Cada una, con una foto o un video corto en `entradas/<slug>/fallas/`:
- **As de guía con la gaza al revés:** atado hasta el final, con la gaza alrededor de un poste (o de la pata de una silla), tirando del firme. El motor dice: se vuelca, el chicote da una vuelta al firme, la gaza se cierra contra el poste y el nudo se deshace. El bien hecho se aprieta y aguanta.
- **Amarre con los ahorcados por encima,** terminado: empujar el palo de arriba por una punta. ¿Cuánto gira, con cuánta fuerza y vuelve al soltarlo? Y lo mismo con el bien hecho.
- **Amarre con la cuerda floja:** atado sin mantener la cuerda tensa. ¿El palo se corre o gira?
- **Eslinga con el seno por debajo,** terminada: la foto para su trazado, y qué hace la tabla al tirar de los dos extremos hacia arriba con su otra punta en la mesa.
- **Eslinga sola, y con las vueltas lejos de la punta:** cómo se sube y qué hace la tabla.

**8. Riesgos y planes B.**
- **Que la física no dé la falla que se ve con cuerda real,** como pasó con el amarre. Primero se corrige lo que falta en el modelo (la holgura de lo flojo, el roce de cuerda con cuerda, que está sin medir), comparando con la prueba de Gabriel. Si aun así no da, el cuerpo sigue el movimiento que se vio (el ángulo o la vuelta de la tabla en el tiempo), con una mano fuerte y su camino, y la cuerda lo sigue con su física. Para el bien hecho, la física de siempre, que ya aguanta.
- **Un nudo que se deshace puede dar sacudones:** la mano va a una velocidad y lo que se zafa lleva la amortiguación de Rayleigh. Lo mide `calidad`.
- **La tabla que se voltea** puede pasar cerca de la mesa: sube primero lo que haga falta para que no la toque.

**9. Lo que no cambia.**
- **Las fichas:** construir, asentar y apretar no usan nada nuevo. `referencia` antes y después, el mismo día, y `comparar`: los 36 `modelo.json` iguales byte a byte.
- **El atado de los pasos:** los cuadros de T21 no cambian, y `calidad` da lo mismo (cero brincos, picos y temblores, el largo a ±0,5 %).
- **`asentar.py`:** T21e no lo toca; lo nuevo va en módulos nuevos (`fisica/cuerpos.py` y `fisica/usar.py`). La sesión de los amarres tallados (T15e) cambia su apretado, la plantilla del amarre y quizás `plantillas/pasos.py`.

**10. Lo que cuesta.** El motor: unos 2 min para el error, de 10 a 15 para terminar el as de guía con el error, y de 1 a 5 min por uso y por aplicación. Las previas: unos 10 min por nudo. El trabajo, en dos tandas (Gabriel, 28 nov: primero el as de guía, y el amarre cuando entre el tallado):
- **El as de guía entero:** su error y su vuelta atrás, su terminado con el error, su falla (`tirar-del-firme`: las manos y el poste fijo, sin cuerpos) y su aplicación (`toldo`), con `prueba-falla`. Punto de control con sus previas.
- **Los cuerpos,** con la eslinga (cuando estén sus fotos: su terminado con el error, sus tres fallas y la repisa) y con el amarre tallado (su error, sus dos fallas y la mesa). El tallado entró a `main` el 28 nov, con T15 cerrada: lo primero es volver a medir el giro del palo, porque con el amarre de antes el error aguantaba 2 veces más que el bien hecho.
  - **Antes, el paso a paso de la eslinga con el largo fijo** (Gabriel, 28 nov: «En el motor»). La cuerda del video mide lo que pide el paso 3 (131,8 d: el seno pasa la punta y se acuesta en la mesa), pero el paso 4 dibuja 115,4 d, así que en el último paso sobran 16,4 d de cola después del chicote, y el apretado del video no los sabe llevar. Se arregla solo en el modo «atar», con el apretado llevando la cola de más. La ficha está publicada y no cambia, y `video.py` es de T22b: se le avisa cuando la eslinga se ate sin fallas en `comprobar` ni en `calidad`.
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
7. **La eslinga de andamio, en la repisa de T22c (diseño del 29 nov, para que Gabriel lo apruebe; pidió empezarlo después de integrar la eslinga).** Lo que pide el guion de T22a (unos 11 s): una eslinga de cerca, en la punta de la tabla que cuelga del palo entre los dos postes; se ponen las ollas, las eslingas se tensan y la tabla sigue horizontal; la cámara se aleja hasta la repisa. La eslinga ya está atada (lo enseñan los pasos): esta escena es su uso, el de la ficha: «al tirar de los dos extremos hacia arriba, el tablón queda horizontal y no gira».
   - **El lugar (T22c, `utileria.cocina`):** el palo de 4 cm (radio 2,5 d) a lo largo de x, entre los postes (x = ±87,5, y = 235), con su eje a z = 176; la tabla de la ficha (12 × 3 d, de 125 d de largo), con su centro a z = 131, 45 d debajo del eje del palo; una eslinga en cada punta, a x = ±54 (sus vueltas quedan entre 3,5 y 9,5 d de la punta, como en la ficha); encima, dos tazas y una olla.
   - **Lo que hace el motor:** una sola eslinga, la de la izquierda, en el marco de la ficha (la tabla quieta como en la ficha, con la punta en x = 0). Parte del nudo terminado del video (la pose del paso 4) con los dos extremos más largos (unos 45 d el firme y 30 la cola), acostados en la mesa. Dos manos toman cada extremo por la punta y lo suben hasta el palo, el firme por delante de la tabla y el chicote por detrás, y la cuerda se acomoda sola alrededor del tablón al tensarse. Cada punta queda en un ancla, justo bajo el palo; las vueltas de cada extremo alrededor del palo las dibuja T22c, quietas, como las vueltas de los vientos del comedor.
   - **La carga, sin cuerpos:** la tabla no es un cuerpo libre (eso queda para las fallas de la eslinga, donde la tabla gira con el error). El motor la tiene quieta, y en su marco lo que sube son las anclas: las manos de `fisica.usar`, que tiran hacia arriba con una fuerza que no pasa de un tope, primero el peso de la tabla (se suelta) y después el de las ollas. Suben hasta que la cuerda las aguanta. En el mundo, eso es la tabla que baja un poco y las eslingas que se tensan; queda horizontal porque las dos son iguales.
   - **La otra eslinga** repite los mismos cuadros, girada media vuelta alrededor del centro de la tabla (como las juntas de la mesa: solo giros, sin espejo, así que queda atada al revés que la primera, como se ata en la otra punta).
   - **En el mundo:** un giro y una traslación llevan el marco de la ficha a la punta izquierda de la tabla de T22c, y la tabla baja lo que subieron las anclas, así que el palo y las vueltas quedan quietos. La mesa del motor (z = 0 en el marco de la ficha) no está en el mundo: la escena empieza con la tabla ya colgada, y subir los extremos se hace antes, sin verse. Las tazas y la olla llegan con movimientos rígidos (como en la mesa) y bajan con la tabla.
   - **Para T22b y T22c:** la pieza `aplicacion` de `prueba-falla eslinga-de-andamio`, como la de la mesa: `X` (la cuerda en el marco de la ficha), `juntas` (las dos eslingas, con su matriz en cada cuadro), `movimientos` (la tabla, las tazas y la olla) y `fases` («soltar», «ollas», «tensar»).
   - **Lo que cuesta:** M, como la mesa. Lo nuevo son los extremos más largos, las manos que los suben y las anclas que tiran; las juntas y los movimientos son los de la mesa. Para el motor, unos 10 min.
   - **Lo que decide Gabriel:**
     1. Si la escena empieza con la tabla colgada (como dice el guion) o si se ve cómo se cuelga, como la mesa que se arma: las manos suben los extremos hasta el palo en cámara rápida y después se suelta la tabla. Recomiendo como dice el guion: los pasos ya enseñan el nudo, y así la escena dura 11 s.
     2. Cómo quedan los extremos en el palo: cada uno con unas vueltas, quietas, dibujadas por T22c (lo que recomiendo, porque la cámara los ve de lejos), o unidos con un as de guía con su gaza alrededor del palo, como dice la ficha («únelos con un as de guía»), que es otro nudo que atar.
     3. De dónde llegan las tazas y la olla: recomiendo que bajen de arriba, de fuera del cuadro, una tras otra, como si las pusiera una mano que no se ve.

**El giro del palo con el amarre tallado (28 nov, lo que pidió T21d).** Como en las pruebas del diseño: el palo de arriba gira de a poco alrededor del eje vertical del cruce, con las puntas sostenidas, roce y memoria, y se mide el par de la cuerda sobre el palo. Ahora cada terminado se talla como en la ficha (`pasos.tallado`), y la medida parte del estado del motor de la ronda que queda: la cuerda y sus largos de reposo acortados. El par va como lo que crece desde el palo quieto, en N·d:

| Giro | Bien hecho (tallado, ronda 2) | Ahorcados por fuera (tallado, ronda 1) | Ahorcados por fuera, apretado sin comprobar |
|---|---|---|---|
| 1° | 243 | 81 | 1713 |
| 2° | 514 | 144 | 2322 |
| 3° | 731 | 235 | 2835 |
| 4° | 812 | 458 | 3127 |
| 8° | 1575 | 1426 | — |

- **El bien hecho queda tenso:** 98 N en las vueltas, 41 N en el cierre y casi nada en los ahorcados (0,4 N). Ya quieto, la cuerda empuja al palo con 670 N·d.
- **El del error queda flojo** (unos 0 N): en la ronda 2, con las partes un 3 % más cortas, ya no tiene la secuencia de su método. Así que resiste 3 veces menos que el bien hecho hasta los 3°. Después se endurece, porque el palo aprieta la cuerda contra la madera, y a los 8° casi lo alcanza.
- **Apretado a la fuerza** (las rondas sin comprobar, hasta 64, 162 y 70 N), el error cambia de forma: los ahorcados por fuera se corren y pasa de 40 cruces a 33. Así resiste de 4 a 7 veces más que el bien hecho, como el amarre de antes.
- **Lo que dice:** con el tallado, la física ya da el orden correcto, y el error no se puede apretar sin que se le corran los ahorcados. Pero la diferencia es de 2 a 3 veces en los primeros grados y se borra hacia los 8°: con la misma fuerza, el bien hecho giraría unos 2° y el error unos 4°, poco para verse. La prueba de Gabriel con cuerda real (cuánto gira cada uno con la misma fuerza, y si al error se le corren los ahorcados al apretarlo) decide entre la física y el plan B.

#### T22: El video completo

**T22a, el diseño (M), que Gabriel aprueba antes de programar.** Gabriel lo aprobó entero el 28 nov. Escrito el 27 nov, con el guion de los tres pilotos, su hoja de revisión (`python -m nudos guion <slug>`) y la maqueta de las tarjetas (`python -m nudos prueba-tarjetas`). Lo de abajo cumple lo que pidió Gabriel el 26 nov (los capítulos, el reel, la voz que manda el tiempo, las tarjetas, la cámara y las aplicaciones) y agrega las decisiones que faltaban.

- **Los capítulos.** Las duraciones son las estimadas del as de guía (`guion as-de-guia`): 2:53 en total.

  | Capítulo | Escena | Lo que se ve | La voz | La tarjeta | Dura |
  |---|---|---|---|---|---|
  | Apertura | campamento | El nudo terminado y apretado gira despacio sobre la mesa. | `video.apertura` | El nombre, la familia y el ABOK | 14 s |
  | Lo que necesitas | estudio | La cuerda estirada (y los palos o la tabla, si van), que es de donde parte el paso 1. | `video.materiales` | El `materiales` de la ficha | 6 s |
  | Paso a paso | estudio | Cada paso con su movimiento, desde la cuerda estirada. | `voz` de cada paso | La del paso | 63 s |
  | Cómo saber que quedó bien | estudio | El nudo apretado de cerca: la cámara va a cada cosa (`mira`) y, por detrás, el nudo se voltea. | `video.verificacion` | Una ✓ con su etiqueta sobre cada cosa | 23 s |
  | Errores comunes | estudio | El error atado con el motor (T21e) y la ✗; el nudo terminado con el error falla al usarlo; el paso correcto, la ✓, y el nudo bien hecho aguanta. Después, cada uno de los demás errores con su falla. | `voz` del error y de `otros` | ✗ y ✓, con el cuadro teñido | 24 s |
  | En la práctica | campamento | La aplicación (abajo). | `video.aplicacion.voz` | De capítulo, con el título | 12 s |
  | Seguridad | campamento | La aplicación, de lejos. | `video.seguridad` | El escudo y la voz frase por frase | 22 s |
  | Cierre | campamento | La cámara se aleja; en el golpe entra el nombre. | `video.cierre` | El nombre, la dirección del visor y el grupo | 8 s + 10 s |

  - Cada capítulo empieza con su tarjeta de capítulo, salvo la apertura y el cierre (el nombre) y el paso a paso (la tarjeta del paso 1). El cambio de escena va detrás de esa tarjeta.
  - **La promesa de la apertura** («y al final, cómo revisar que quedó bien») se cumple al terminar los pasos, que es el final de lo que se aprende; en el amarre, «la prueba para saber si aguanta» es la última cosa que se revisa («empuja un palo»). El orden de los capítulos es el del 26 nov.
  - **El golpe** va en el cierre: el acorde final de la música, el golpe del foley y el nombre que entra de golpe caen juntos. El crujido del apretado sigue al final del último paso, con el foley del motor.
  - **La pantalla final:** los últimos 10 s quedan libres a la derecha para los elementos de YouTube (el video que sigue, que nombra el cierre, y suscribirse).
- **La voz manda el tiempo.**
  - Cada parte dura su voz más lo que la imagen necesita: en un paso, el movimiento empieza 0,3 s después de la voz y se estira o se acorta entre 0,75 y 1,35 veces su tiempo del motor para terminar unos 0,8 s después de la voz. Si aun así no cabe, el paso dura más y la música llena; si sobra, la pose final se queda con la cámara deslizándose despacio.
  - La tarjeta de cada paso aparece 0,25 s antes de su voz, con el clic.
  - Los cortes de capítulo caen en el pulso de la música (`musica.al_pulso`): el comienzo de cada capítulo se corre hasta medio pulso (unos 0,3 s), nunca la voz.
  - Cada locución se genera como en `prueba-guion`: sin titubeos y con el reconocimiento de voz revisando que diga su texto (`voz.locuciones_sin_titubeos`). La pista sale de `mezcla.pista()` con todas las voces, las tarjetas, el golpe, el foley del motor y la canción del nudo.
- **El guion pasa a la especificación (formato v1.14).** Era la decisión que faltaba. Cada paso lleva su `voz`, el error y cada uno de `otros` también, y un bloque `video` lleva lo demás: `apertura`, `materiales`, `verificacion` (cada cosa con `voz`, `mira`, `lado` y `etiqueta`), `aplicacion` (`escena`, `titulo` y `voz`), `seguridad`, `cierre` y, si hace falta, `reel`. El detalle está en `docs/formato-spec.md`, en «Video».
  - **Por qué ahí:** la especificación es la fuente de verdad, y la voz de cada paso queda junto a su texto y su secuencia, así que un cambio en uno se ve al lado del otro. Hace falta en todos los pasos de los 36 nudos, no solo «cuando el texto escrito no suena bien dicho», porque el texto de la ficha dicho tal cual suena a lista.
  - Es un cambio compatible: `voz` y `video` no entran al `modelo.json` ni a la ficha, y todos los nudos dan lo mismo. El guion de los dos pilotos dejó `config/guion/`, y `prueba-guion` lo lee de la especificación.
  - `nudos/guion.py` arma el video parte por parte (`partes`, `reel`), revisa lo que falta y el estilo (`problemas`: términos de sección, comparaciones, diminutivos, «así», puntos suspensivos, etiquetas largas y la escena), estima los tiempos y arma la hoja `guion <slug>`. El video no se arma con problemas.
  - **La hoja de revisión** (`build/<slug>/guion/index.html`) muestra cada capítulo con lo que dice la voz, lo que muestra su tarjeta y lo que dura: la voz medida si la locución ya está en el caché, o estimada con lo que T23 midió en la voz de Gabriel (1,44 s más 0,134 s por sílaba, 0,086 por coma y 0,246 por punto; medio segundo de error). Muestra también los capítulos para YouTube, el reel y el costo del render. Con `--oir` genera lo que falte con la voz de los videos y pone cada parte y la narración entera con la música.
- **El guion de los pilotos.** El del as de guía es el que Gabriel revisa en el punto de control; el del amarre cuadrado y el de la eslinga de andamio siguen el mismo estilo.
  - Los pasos, la apertura y la seguridad del as de guía y del amarre son los que Gabriel aprobó el 27 nov. El cierre de los dos cambió: la revisión pasó a su capítulo, y el cierre dice «Ya sabes hacer el…» y el nudo que sigue.
  - Lo nuevo de cada uno: lo que necesitas, cada cosa que se revisa, el error y los otros errores, la aplicación y, en el amarre, la seguridad sacada de sus precauciones (no tiene `seguridad`). La eslinga de andamio tiene todo su guion nuevo.
  - Estimado: el as de guía 2:53, el amarre 3:26 y la eslinga 2:43.
- **Cómo se escribe para la voz** (sin cambios). Gabriel aprobó este estilo el 27 nov, con la tercera versión de los guiones de los pilotos, y vale para los 36:
  - El anuncio del paso varía: «Primero», «Paso número dos de siete», «Ahora», «Paso cuatro», nada, «Último paso».
  - Frases cortas y largas mezcladas, en segunda persona y con conectores de quien enseña al lado: «ahora», «fíjate», «listo».
  - **Sin comparaciones** (Gabriel, 27 nov): «forma una gaza, como un ojo» o «es como un conejo que sale de su pozo» no le gustan. Las instrucciones van dichas tal cual; lo que evita que suenen a lista es el ritmo (frases cortas y largas, un anuncio de paso distinto cada vez), no las imágenes. `estilo_del_guion` marca «como un…», «como una…» y «como si…».
  - **La apertura va directa, sin tono de youtuber** (Gabriel, 27 nov: «¿Necesitas una gaza que no se cierre…?» le sonó a video de Yuya): el nombre del nudo y para qué sirve en la primera frase, y lo que vas a aprender «en siete pasos, y al final, cómo revisar que quedó bien».
  - **Pensado para YouTube,** para que lo vean completo: el nombre del nudo al empezar, una promesa que se cumple al final (la revisión o la prueba, como «empuja un palo»), y el cierre termina con el nudo que sigue, sacado de sus alternativas, para la pantalla final. La seguridad va antes del cierre.
  - **Sin diminutivos ni «así»** («cortito», «pequeñito»): no van con la manera de hablar de Gabriel. **Sin puntos suspensivos:** la voz los dice estirando la palabra de antes («deeel»). `estilo_del_guion` revisa las dos cosas, con la lista `PALABRAS_EVITAR`.
  - Nada de muletillas de video de IA («en el video de hoy», «¡increíble!», «sin más preámbulos»).
  - Cada instrucción dice lo mismo que la ficha: los «por encima» y «por debajo» no cambian, y la seguridad conserva todo lo que dice la especificación.
  - El reconocimiento de voz revisa que cada locución diga su texto, sin contar las letras que suenan igual ni la vocal que se pierde al juntar dos palabras («rodea el» y «rodeal»). Si no lo entiende («forma» que se oye «formo»), esa locución se vuelve a decir con otra semilla, como la que titubea (`revisar` en `voz.locuciones_sin_titubeos`).
  - **Sin titubeos:** `voz.titubeos` marca la palabra estirada (más de 0,35 s por sílaba; 0,60 al final de una frase) o la pausa de duda (más de 0,45 s donde el texto no tiene puntuación), y `voz.locuciones_sin_titubeos` vuelve a decir esa locución con la semilla siguiente, hasta tres tomas. Con la voz de Gabriel, el «del» de «el trabajo del as de guía» duró 0,40 s, y las palabras dichas bien, de 0,08 a 0,32 s por sílaba.
- **Las tarjetas** (la maqueta: `build/tarjetas/maqueta.html`, con los textos del as de guía sobre un cuadro de la prueba en 4K). El código es `render/tarjetas/` (`tarjetas.css` y `tarjetas.js`): cada tarjeta es función del tiempo (`pintar(t)`), así que el mismo código sirve para la maqueta y para dibujar cada cuadro en Edge.
  - **El paso:** el número grande en un distintivo ámbar (el mismo ámbar del tramo resaltado que se mueve), «Paso 4 de 7», el título y una barra de avance con un punto por paso: los hechos llenos, el de ahora con un pulso. Entra con un rebote suave (un resorte con un 5 % de sobrepaso, que se asienta en 0,6 s) y sale en 0,22 s: sale al terminar cada paso y vuelve a entrar con el siguiente (Gabriel lo eligió el 28 nov, frente a la tarjeta que se queda y solo cambia el número).
  - **El capítulo:** un panel que se abre desde la izquierda con rebote, con un ícono, el nombre en Big Shoulders y un fondo que se mueve: ruido simplex de lygia en WebGL, con unas formas que crecen al entrar. Verde la revisión, rojo los errores, verde bosque la práctica, turquesa lo que necesitas y amarillo la seguridad.
  - **La ✓ y la ✗:** un cuadro verde o rojo que rebota, la marca que se dibuja de un trazo y una onda que se abre. En la revisión, la ✓ va sobre lo que se revisa (el punto de `mira`, proyectado con la cámara de cada cuadro) con su etiqueta. En el error, la tarjeta va abajo con el título y el cuadro se tiñe de rojo en los bordes; el correcto, de verde.
  - **La seguridad** lleva lo que dice la voz, frase por frase, para que se entienda también sin sonido.
  - **El nombre y el cierre, con el grupo** (Gabriel, 28 nov: que el nombre «Grupo Guías y Scouts Huetares 431» y el logo del grupo salgan más). En la apertura, el logo junto al nombre del nudo, con una raya que se dibuja y el nombre del grupo debajo. En el cierre, el logo grande y el nombre del nudo entran de golpe con el acorde final, y después el nombre del grupo y la dirección del visor. El logo es `libro/logo-431.svg`, el mismo de la ficha (el vectorial de `A:/Scouts/06 Identidad/431/`, con el recuadro ajustado al emblema).
  - **Sin logo en la esquina** (Gabriel, 28 nov): se probó chico, arriba a la derecha durante todo el video, y Gabriel no lo quiso. El logo sale en la apertura y en el cierre.
  - **La paleta es «Huetares»** (Gabriel la eligió el 28 nov, entre seis que pidió ver): la del logo del grupo, con el azul de la flor de lis, el amarillo del borde y el verde de las cintas; el número del paso va azul sobre el amarillo. Las seis opciones quedan en `render/tarjetas/paletas.json`, con todos los colores de las tarjetas como variables de CSS y los de cada capítulo para el fondo de lygia. «Sitio» (la de hoy), «Huetares» (los colores del logo: el azul, el amarillo y el verde), «Guías y Scouts CR» (el índigo y el rojo de la marca nacional), «Wak y Tropa» (el turquesa y el verde de las dos secciones del libro), «Fogata» (oscura, con letra crema y naranja) y «Campamento» (café, verde bosque y mostaza). Las seis pasan una revisión de contraste (`tarjetas.problemas_de_paleta`): la letra sobre el vidrio con 4,5 sobre un fondo claro, sobre la madera y sobre uno oscuro, y la de los capítulos, las insignias y los subtítulos con 3. La maqueta cambia de paleta con un botón, y `build/tarjetas/paletas.png` las compara lado a lado.
  - **Sobre vidrio esmerilado:** blanco al 66 % sobre el cuadro de atrás desenfocado. Edge dibuja sobre fondo transparente, así que el desenfoque lo hace Pillow con la forma de cada tarjeta (Edge dibuja aparte, en blanco, la forma del vidrio).
  - **Las fuentes** son las del sitio y de la ficha: Big Shoulders Display, IBM Plex Mono y Literata.
  - **De lygia** se usa solo `generative/snoise.glsl` y sus funciones de math/, que tienen licencia MIT y ya están en `sitio/vendor/lygia` (T24). El tramado de lygia (Prosperity, uso no comercial) no va en el video: si el canal de YouTube se monetiza algún día, el video no queda atado a esa licencia.
- **La cámara.**
  - Una sola ruta por capítulo, calculada sobre todos los cuadros antes de dibujar. El blanco, la distancia, el acimut y la altura siguen cada uno a su meta con un resorte críticamente amortiguado (como 0,25 s de retraso), y al final pasan por un filtro suave en los dos sentidos. Así no hay tramos en línea recta ni paradas en seco.
  - **Las metas:** el blanco es la mano (la punta que se mueve) mientras se ata, el cruce nuevo mientras se forma y el centro del nudo en la pausa. La distancia encierra el nudo y la mano; cuando se forma un cruce nuevo, se acerca un 15 % durante 1,5 s y vuelve.
  - **Nunca se congela:** en las pausas, el acimut sigue a 0,6° por segundo. La cámara que se aleja del paso 4 del as de guía, que le encantó a Gabriel, queda como el movimiento de cada final de paso con pausa larga.
  - **La medida:** `calidad` cuenta las paradas de la cámara y el tiempo quieta: hoy 14 paradas y el 16 % quieta en el as de guía; la meta es cero y cero.
  - Las tomas salen del catálogo de video-shotcraft: el giro lento (apertura), el acercamiento al detalle (cruce nuevo), el alejamiento que revela (fin de paso, aplicación y cierre) y el plano cenital (revisión).
- **Los errores, con lo que pasa cuando se hace mal** (Gabriel, 28 nov: que una animación muestre qué pasa si el nudo se hace mal).
  - **El error con imagen:** va del paso anterior a la pose del error (el motor lo ata, T21e) y se queda con la ✗. Después se termina el nudo con el error, rápido, y se usa: se tira del firme, se empuja el palo o se sube la tabla, y falla. Vuelve al paso anterior, ata el paso correcto, que se queda con la ✓, y el nudo bien hecho aguanta el mismo uso. La cámara se acerca al `encuadre` del error y se aleja para la falla.
  - **Los demás errores** van con la ✗ y su título, y cada uno con su falla animada: ya no van sobre el nudo quieto. Solo entran los que tienen `voz`.
  - **Lo que pasa** va en la especificación, en `falla` (del error y de cada uno de `otros`, formato v1.14), y la voz lo dice. En los pilotos: el as de guía con la gaza al revés no traba y se deshace al tirar del firme; en el amarre cuadrado con los ahorcados por encima, y con la cuerda floja, el palo de arriba gira o se corre al empujarlo; en la eslinga de andamio con el seno por debajo, y con una sola eslinga, la tabla se voltea al subirla, y con las vueltas lejos de la punta queda inclinada.
  - **Gabriel comprueba cada falla con cuerda real** antes de dibujarla, como el filtro 1: el video no puede mostrar una falla que no pasa.
  - **Lo que pide al motor:** nudos que se deshacen o se corren con carga, y anfitriones que se mueven (el palo que gira, la tabla que se voltea), que hoy son fijos. Es una parte nueva de T21e.
- **Las aplicaciones de los pilotos** (Gabriel las eligió el 27 nov; dentro de D1: solo los amarres sostienen personas). Las escenas van en `guion.ESCENAS`; la utilería es propia, hecha en Blender, sobre el campamento J&E Gray 02, que ya trae los árboles de fondo, así que Sapling Tree Gen no hace falta para los pilotos.
  - **El nudo trabaja** (Gabriel, 27 nov): en las tres, la cuerda empieza floja, se tensa cuando entra la carga y el nudo aguanta; después la cámara se aleja hasta mostrar el uso. El nudo apretado se coloca con un giro rígido, y la carga es el motor llevando sus puntas hasta sus anclas y asentándolas (T21e), con el crujido del foley. Ahí se comprueba que nada se atraviese y que el lazo abrace la utilería, no la secuencia vista desde arriba.
  - **El as de guía, el cabo de un toldo (`toldo`, unos 11 s):**
    - De 0 a 3 s, el nudo de cerca: la gaza rodea un poste de madera clavado en la tierra, cerca del suelo, y el cabo está flojo.
    - De 3 a 6 s, el toldo jala el cabo: se tensa y la gaza no se cierra.
    - De 6 a 11 s, la cámara se aleja y sube hasta mostrar el toldo armado, movido por el viento.
    - Dice: «En el campamento, el as de guía sirve para tender un toldo. La gaza rodea el árbol, y aunque el viento tire del cabo, no se cierra ni se corre.» Decía «el poste»: con el diseño del árbol de T21e, Gabriel eligió «el árbol» (28 nov).
  - **El amarre cuadrado, la mesa del campamento (`mesa-de-campamento`, unos 12 s):**
    - De 0 a 3 s, el amarre de una esquina de cerca, en una mesa de palos de 4 cm (cada cruce lleva una copia del mismo nudo).
    - De 3 a 6 s, una olla se apoya en la mesa y nada se mueve.
    - De 6 a 12 s, la cámara se aleja hasta mostrar la mesa entera, con un amarre en cada cruce y ollas encima.
    - Dice: «Con amarres cuadrados se arma la mesa del campamento, uno en cada cruce. Con los mismos amarres se hacen torres y puentes, donde sí se sube la gente: por eso cada amarre tiene que quedar firme.»
  - **La eslinga de andamio, una repisa en la cocina (`repisa-colgante`, unos 11 s):**
    - De 0 a 3 s, una eslinga de cerca, en la punta de la tabla. La tabla cuelga de un palo atravesado entre dos postes, a la altura del pecho, con una eslinga en cada punta (el nudo y su espejo).
    - De 3 a 6 s, se ponen las ollas encima: las eslingas se tensan y la tabla sigue horizontal.
    - De 6 a 11 s, la cámara se aleja hasta mostrar la repisa colgada entre los dos postes, con ollas y tazas.
    - Dice: «En la cocina del campamento, dos eslingas de andamio cuelgan una tabla de un palo, y queda una repisa para las ollas, lejos del suelo.» Su seguridad dice que no sostiene personas.
- **«En la práctica» de los 36 nudos** (Gabriel la aprobó el 27 nov, después de cambiar siete: el ballestrinque, la media llave y dos cotes, el nudo de liberación rápida, el tensor ajustable (el mismo viento, con el nudo de liberación rápida ya hecho en la anilla), el nudo aguja, el pescador y la mariposa alpina, y la palabra «tienda de campaña», que dice la voz la primera vez, y «tienda» después). Cada nudo hace en el campamento lo que dice su ficha, con objetos y dentro de D1: solo los amarres sostienen personas, y aquí ni ellos las muestran. Como en los pilotos, el nudo trabaja (la cuerda floja que se tensa con la carga y el nudo que aguanta, o lo que distingue a ese nudo: el tope que se traba, el nudo que se suelta de un tirón) y después la cámara se aleja hasta mostrar el uso; la escena dura lo que necesite. Las tres de los pilotos son las que eligió Gabriel. Cada nudo tiene su escena en `guion.ESCENAS`, y las de un mismo lugar comparten la utilería, propia y hecha en Blender.
  - **Los lugares**, con su utilería (su diseño, con el catálogo de cada lugar, está en T22c):
    - `comedor`: un toldo entre dos árboles, con su cumbrera, postes clavados en la tierra y un farol.
    - `tienda`: la tienda de campaña, con sus vientos, sus anillas y sus estacas, un árbol cerca, el perímetro de estacas, el palo de la entrada, una mochila y una colchoneta.
    - `cocina`: la mesa de palos, la repisa colgante, un poste, baldes, sacos y ollas.
    - `fogon`: el fuego, con su trípode y una olla.
    - `asta`: dos palos unidos, la roldana arriba, la cornamusa, el destorcedor y la bandera.
    - `lena`: la pila de leña bajo una lona, troncos sueltos y atados.
    - `arboles`: un tendedero entre dos árboles, con ropa y cosas colgadas, y una rama alta.
    - `arroyo`: un puente de palos sobre un arroyo.
    - `almacen`: cuerdas adujadas colgadas de ganchos.

  | Nudo | Lugar | Lo que pasa | Lo que dice la voz |
  |---|---|---|---|
  | As de guía | comedor | La gaza rodea un poste clavado en la tierra y el cabo, flojo, sube a una esquina del toldo. El toldo jala: el cabo se tensa y la gaza no se cierra. La cámara se aleja y sube hasta el toldo armado, movido por el viento. (Elegida por Gabriel.) | «En el campamento, el as de guía sirve para tender un toldo. La gaza rodea el árbol, y aunque el viento tire del cabo, no se cierra ni se corre.» (8 s) |
  | Ballestrinque | tienda | El perímetro del campamento: una cuerda alrededor de la tienda de campaña, atada a cada estaca con un ballestrinque. La cuerda llega floja a una estaca, se tensa hacia la siguiente y el ballestrinque no se corre. La cámara sigue la cuerda de estaca en estaca hasta mostrar el perímetro entero alrededor de la tienda. (Pedida por Gabriel.) | «Con ballestrinques se arma el perímetro del campamento alrededor de la tienda de campaña, uno en cada estaca. Se hace rápido, y si hace falta correrlo, se afloja fácil.» (10 s) |
  | Vuelta de escota | comedor | La cuerda gruesa de una esquina del toldo no alcanza el árbol: está unida a un cordel más delgado con una vuelta de escota. El toldo jala, la unión se tensa y no se suelta. La cámara sigue la cuerda desde el nudo hasta el árbol. | «Cuando la cuerda del toldo no alcanza, le unes un cordel con una vuelta de escota. Aunque uno sea más grueso que el otro, la unión aguanta.» (8 s) |
  | Amarre cuadrado | cocina | El amarre de una esquina de la mesa, de cerca. Una olla se apoya en la mesa y nada se mueve. La cámara se aleja hasta la mesa entera, con un amarre en cada cruce y ollas encima. (Elegida por Gabriel.) | «Con amarres cuadrados se arma la mesa del campamento, uno en cada cruce. Con los mismos amarres se hacen torres y puentes, donde sí se sube la gente: por eso cada amarre tiene que quedar firme.» (11 s) |
  | Cabeza de turco | tienda | Una pañoleta cuelga de un gancho en el palo de la tienda, con las dos puntas pasadas por la cabeza de turco. El anillo sube por las puntas hasta donde se quiere y se queda ahí. La cámara gira despacio alrededor del anillo. | «La cabeza de turco es el anillo de la pañoleta: pasas las dos puntas por dentro y lo subes hasta donde quieras.» (7 s) |
  | Simple | comedor | La cuerda de una esquina del toldo pasa por el ojal de la lona y lleva un nudo simple en la punta. El toldo jala, la cuerda corre por el ojal y el nudo se traba contra él. La cámara se aleja hasta la esquina del toldo. | «Con un nudo simple en la punta, la cuerda ya no se sale del ojal. Es el tope más chico, y queda justo contra la lona.» (7 s) |
  | Ocho | asta | La driza de la bandera pasa por la roldana de arriba del asta y lleva un ocho en la punta. La driza se suelta, corre hacia arriba y el ocho se traba en la roldana: no se escapa. La cámara sube por el asta hasta la roldana. | «El ocho en la punta de la driza no la deja escapar por la roldana del asta. Es más grueso que el nudo simple, y después se desata fácil.» (8 s) |
  | Ocho doble | comedor | Un farol cuelga de un mosquetón enganchado en la gaza de un ocho doble, en la punta de una cuerda que baja de la cumbrera. El farol queda colgando: la cuerda se tensa con su peso, el farol se mece y la gaza no se corre. La cámara se aleja hasta el comedor. | «Con un ocho doble cuelgas el farol del comedor de un mosquetón. La gaza no se corre, aguanta el peso y se revisa fácil a la vista.» (8 s) |
  | As de guía español | lena | Un tronco en el suelo, con una de las dos gazas en cada punta. La cuerda de arriba se tensa, las gazas toman el peso y el tronco sube horizontal, sin que se cierren. La cámara se aleja con el tronco colgado. | «Con las dos gazas del as de guía español levantas un tronco, una gaza en cada punta: sube horizontal y las gazas no se cierran.» (7 s) |
  | Mariposa alpina | arboles | Un tendedero entre dos árboles, con varias mariposas a lo largo de la cuerda que hacen de argollas. De ellas se cuelgan cosas: una bolsa, una taza, un farol. La cuerda baja con el peso, el viento mueve lo colgado y las mariposas aguantan. La cámara recorre el tendedero. (Pedida por Gabriel.) | «En la cuerda del tendedero, cada mariposa alpina hace una argolla fija para colgar cosas, y aguanta aunque tire para cualquier lado.» (8 s) |
  | Margarita | arboles | Un tendedero entre dos árboles quedó largo y cuelga. Con una margarita en medio, se le quita lo que sobra: la cuerda queda tensa y se cuelga la ropa. La cámara se aleja hasta el tendedero con la ropa. | «Si el tendedero quedó largo y no alcanzas sus puntas, lo acortas en medio con una margarita, y vuelve a quedar tenso.» (7 s) |
  | Arnés de hombre | lena | Un tronco atado a una cuerda que tiene tres gazas de arnés de hombre, una detrás de otra. Las tres gazas se tensan a la vez hacia fuera del cuadro y el tronco se arrastra por la tierra; ninguna se corre. La cámara acompaña al tronco. | «Para arrastrar un tronco entre varios, haces una gaza de arnés de hombre para cada uno, a lo largo de la misma cuerda: cada gaza es un asa para tirar.» (9 s) |
  | Silla de bombero | lena | Un tronco más grueso de una punta que de la otra, con una gaza en cada punta: una más grande y otra más chica, ajustadas antes de trabarlas. La cuerda se tensa y el tronco se arrastra parejo; los cotes no dejan que las gazas se corran. La cámara acompaña al tronco. | «Con la silla de bombero arrastras un tronco con una gaza en cada punta. Antes de trabarlas, ajustas cada gaza a su grosor.» (7 s) |
  | Rizo | tienda | Una colchoneta enrollada junto a la tienda, atada con una cuerda y un rizo encima. La colchoneta empuja para desenrollarse, la cuerda se tensa y el rizo no se suelta. La cámara se aleja hasta la mochila y la tienda. | «Con un rizo atas la colchoneta enrollada. Queda apretada, el nudo es plano y no molesta, y después se desata fácil.» (7 s) |
  | Pescador | tienda | Un viento de nylon de la tienda se rompió, y sus dos partes están unidas con un pescador. Una ráfaga tensa el viento y la unión no se suelta. La cámara sigue el viento hasta la tienda. | «Si se rompe un viento de la tienda de campaña, unes las dos partes con un pescador. En cuerdas delgadas o resbalosas, donde un rizo se soltaría, el pescador aguanta.» (9 s) |
  | Pescador doble | comedor | Un cordino cerrado en anillo con un pescador doble: es el anillo del prusik, puesto en la cumbrera del toldo. La esquina del toldo tira, el anillo se tensa y la unión no se mueve. La cámara se aleja hasta el toldo. | «Con un pescador doble cierras un cordino en anillo, firme aunque sea resbaloso. Ese anillo es el que se usa en el prusik.» (7 s) |
  | Nudo aguja | asta | En el asta, la driza lleva un destorcedor atado con un nudo aguja, y en él se engancha la bandera. La bandera sube; el viento la hace girar y el destorcedor gira con ella, sin torcer la driza. La cámara sube hasta la bandera en lo alto. | «Con un nudo aguja atas la driza al destorcedor de la bandera: con el viento la bandera gira, y la driza no se tuerce.» (7 s) |
  | Ballestrinque doble | cocina | En el poste de la cocina, una cuerda atada con un ballestrinque doble sostiene un balde que cuelga junto al poste. El balde se llena, la cuerda tira hacia abajo, a lo largo del poste, y el nudo no resbala. La cámara se aleja hasta la cocina. | «Cuando la carga tira a lo largo del palo, el ballestrinque doble no resbala: con él cuelgas un balde de un poste parado.» (7 s) |
  | Vuelta de braza | lena | Un atado de leña con una vuelta de braza. La cuerda se tensa y el atado sube del suelo; cuando se baja y la cuerda se afloja, la vuelta se deshace casi sola. La cámara se aleja hasta la pila de leña. | «Con una vuelta de braza levantas un atado de leña: mientras tiras, aguanta, y cuando dejas de tirar, se deshace casi sola.» (7 s) |
  | Media llave y dos cotes | tienda | Un viento de la tienda va a un árbol, amarrado con una media llave y dos cotes. Una ráfaga mueve la tienda y la cuerda tira hacia un lado y hacia el otro; el nudo aguanta. La cámara se aleja hasta la tienda. | «Cuando un viento de la tienda de campaña va a un árbol, lo amarras con una media llave y dos cotes: aguanta aunque las ráfagas tiren para todos lados, y después se desata fácil.» (10 s) |
  | Fugitivo | lena | Una lona cubre la leña, amarrada a un poste con un fugitivo; el viento la levanta y la cuerda tira. Un tirón del chicote y el nudo se suelta, aunque la lona siga tirando. La cámara se aleja hasta la pila de leña. | «El fugitivo deja algo amarrado por un rato: aunque la cuerda tire, con un tirón del chicote se suelta.» (6 s) |
  | Tensor | comedor | La cumbrera del toldo, una cuerda entre dos árboles, cuelga floja. El tensor se tira desde abajo: el seno trabaja de polea, la cuerda se tensa y el toldo queda firme. La cámara se aleja hasta el toldo armado. | «Con un tensor tensas la cuerda del toldo entre dos árboles. El seno del nudo trabaja de polea: tiras con menos fuerza, y la cuerda queda firme.» (8 s) |
  | Tensor ajustable | tienda | Un viento de la tienda: en la anilla de la tienda ya está hecho el nudo de liberación rápida, y en la otra punta, el tensor ajustable rodea su estaca. El viento está flojo: el tensor se corre por la cuerda, el viento se tensa y la tela de la tienda queda firme; cuando la tienda tira, el nudo se traba. La cámara va de la estaca a la anilla y se aleja hasta la tienda entera. (Pedida por Gabriel.) | «En la tienda de campaña, el viento ya está anclado a la anilla con un nudo de liberación rápida. En la estaca, lo tensas con un tensor ajustable: lo corres por la cuerda para tensar o aflojar, y cuando la cuerda tira, se traba.» (12 s) |
  | Constrictor | cocina | La boca de un saco de arroz, cerrada con un constrictor. El saco se levanta y el peso tira de la boca; el constrictor aprieta y no la suelta. La cámara se aleja hasta la cocina. | «El constrictor aprieta y no suelta: con él cierras la boca de un saco, y aunque lo levantes, no se abre.» (6 s) |
  | Nudo de liberación rápida | tienda | Un viento se ancla a la anilla de la tienda con un nudo de liberación rápida, y en la otra punta se tensa hacia una estaca con un tensor ajustable. La cuerda tira y el nudo aguanta; al desarmar la tienda, un tirón del chicote y se suelta al instante. La cámara va de la anilla a la estaca. (Pedida por Gabriel.) | «En la tienda de campaña, el viento se ancla a la anilla con un nudo de liberación rápida, y en la estaca se tensa con un tensor ajustable. Al desarmar la tienda, un tirón del chicote y se suelta al instante.» (11 s) |
  | Presilla de alondra | tienda | En el palo de la entrada de la tienda, una presilla de alondra con un cordón del que cuelga una linterna. La linterna queda colgando, el cordón se tensa y la presilla no se corre. La cámara se aleja hasta la tienda. | «Con una presilla de alondra cuelgas la linterna del palo de la tienda de campaña. Se hace rápido, y aunque quede tirante, se desata fácil.» (8 s) |
  | Prusik | comedor | En la cumbrera del toldo, un prusik sujeta una esquina. Sin carga, se corre por la cumbrera hasta su lugar; cuando la esquina tira, se aprieta y no se mueve. La cámara se aleja hasta el toldo. | «El prusik se corre por la cuerda cuando está suelto, y con carga se aprieta y no se mueve: con él ajustas la esquina del toldo en la cumbrera.» (8 s) |
  | Amarre redondo | asta | El asta de la bandera, hecha con dos palos unidos a lo largo con dos amarres redondos. La bandera sube, el viento mueve el asta y los palos no se corren. La cámara sube por el asta desde los amarres hasta la bandera. | «Con amarres redondos unes dos palos a lo largo para alargarlos: con ellos se arma el asta de la bandera, y los palos no se corren.» (8 s) |
  | Amarre diagonal | cocina | Las patas de la mesa, reforzadas con dos diagonales que se cruzan; en el cruce, un amarre diagonal. La mesa se carga con ollas, las diagonales tienden a separarse y el amarre las junta: nada se mueve. La cámara se aleja hasta la mesa. | «Las diagonales que refuerzan las patas de la mesa se unen con un amarre diagonal. No se cruzan en ángulo recto, y tienden a separarse.» (8 s; en dos oraciones desde el 28 nov, con el visto bueno de Gabriel, para que el reel quepa en 60 s) |
  | Amarre trípode | fogon | Tres palos unidos por una punta con un amarre trípode, abiertos sobre el fogón; de arriba cuelga una olla. La olla se llena, el peso empuja las patas a abrirse y el amarre las sostiene. La cámara se aleja hasta el fogón. | «Con el amarre trípode unes tres palos por una punta y los paras abiertos: es la base de un fogón, y de arriba puedes colgar la olla.» (8 s) |
  | Refuerzo de cabo | comedor | La punta de una cuerda de algodón, con su refuerzo, pasa una y otra vez por el ojal de la lona sin deshilacharse. La cámara se acerca a la punta. | «Con el refuerzo de cabo, la punta de la cuerda no se deshilacha, aunque pase muchas veces por el ojal. Sirve en las cuerdas que no se pueden fundir, las de algodón.» (9 s) |
  | Adujado | almacen | Una cuerda adujada cuelga de un gancho del almacén. Se suelta y cae, y se desenrolla sin enredarse. La cámara sigue la cuerda hasta el suelo. | «Con el adujado guardas la cuerda sin que se enrede, y cuando la necesitas, la sueltas rápido.» (6 s) |
  | Puño de mono | arboles | La punta de una cuerda con un puño de mono vuela por encima de una rama alta y baja del otro lado, llevada por su peso. La cuerda queda colgada de la rama, lista para subir algo. La cámara sigue el puño. Es la escena más difícil para el motor; si no sale, el puño va de tirador en la cuerda de la campana. | «El peso del puño de mono lleva la cuerda más lejos: con él la lanzas por encima de una rama alta.» (6 s) |
  | Eslinga de barril | arroyo | Un balde lleno de agua, en la orilla del arroyo, con una eslinga de barril. La cuerda se tensa desde el puente y el balde sube parado, sin inclinarse ni derramar. La cámara sube con el balde hasta el puente. | «La eslinga de barril sube un balde lleno de agua sin inclinarlo: aunque esté abierto, no se derrama.» (6 s) |
  | Eslinga de andamio | cocina | Una eslinga de cerca, en la punta de una tabla que cuelga de un palo entre dos postes, con una eslinga en cada punta. Se ponen las ollas encima: las eslingas se tensan y la tabla sigue horizontal. La cámara se aleja hasta la repisa. (Elegida por Gabriel.) | «En la cocina del campamento, dos eslingas de andamio cuelgan una tabla de un palo, y queda una repisa para las ollas, lejos del suelo.» (8 s) |
  | Vuelta de cornamusa | asta | La driza sube la bandera y se asegura en la cornamusa del asta. El viento tira de la bandera, la driza se tensa y la vuelta aguanta; después se suelta en un momento y la bandera baja. La cámara se aleja hasta el asta. | «La driza que sube la bandera se asegura en la cornamusa del asta: aguanta los tirones del viento, y se suelta en un momento, aunque esté tensa.» (8 s) |

  - **Lo que pide al motor:** casi todas son el nudo apretado puesto con un giro rígido y sus puntas llevadas hasta sus anclas (T21e). Piden algo más: la anilla de la tienda, donde se ancla el nudo de liberación rápida (un anfitrión nuevo para el motor, más delgado que el poste de su ficha), los nudos que se sueltan de un tirón (el fugitivo, el de liberación rápida y la vuelta de braza, que se deshace al aflojar), la cuerda adujada que cae y se desenrolla, y el puño de mono que vuela por encima de la rama, que es la más difícil.
  - **Las voces** siguen el estilo del guion (las 36 pasan `estilo_del_guion` y la comprobación de términos de sección) y dicen lo mismo que el `usos` de su ficha. Cada una pasa al `video.aplicacion` de su especificación, con su escena en `guion.ESCENAS`, cuando se escriba el guion de ese nudo, antes de T19.
- **El reel vertical** (45 a 60 s; estimados: el as de guía 54 s, el amarre 58 y la eslinga 46).
  - El gancho (la primera frase de la apertura, hasta los dos puntos: «El as de guía hace una gaza fija en la punta de la cuerda.») sobre el nudo terminado en el campamento, de cerca y girando; el título de cada paso dicho mientras se ata a unas dos veces la velocidad; «El error más común: la gaza pequeña al revés.», con la ✗ y la ✓; la primera frase de la aplicación, y la primera del cierre («Ya sabes hacer el as de guía.»). `video.reel` cambia el gancho o el cierre si hace falta.
  - Su propia cámara, más cerca. El nudo va entre el 22 % y el 62 % del alto (no entre el 29 % y el 76 % de T18), las tarjetas arriba, desde el 12 %, y los subtítulos palabra por palabra, quemados, entre el 65 % y el 75 %: por encima de donde Instagram pone la descripción y los botones.
  - Los subtítulos: de a cuatro palabras, en Literata blanca con sombra, y la palabra que se dice sobre un fondo ámbar. Los tiempos de cada palabra son los del alineador.
- **Lo que sale de cada video:**
  - `<slug>-4k.mp4`, el video completo, y `<slug>-vertical.mp4`, el reel, con su audio, como en T18.
  - `<slug>.srt`, los subtítulos de la voz para YouTube, de las palabras alineadas: hasta dos líneas de 42 letras, cortadas en la puntuación, de 1 a 6 s cada uno.
  - `<slug>-youtube.txt`: los capítulos para la descripción (el primero en 0:00 y cada uno de 10 s o más, como pide YouTube: la apertura va junta con lo que necesitas), la dirección del visor y el nudo que sigue.
  - `<slug>-visor.mp4`: solo el capítulo del paso a paso, en 1080p y de 20 MB o menos. Como el paso a paso dura más que el video de T18 (63 s el as de guía, 83 el amarre), va a 30 cuadros por segundo y en dos pasadas, para que quepa sin perder detalle.
  - El nombre del grupo, «Grupo Guías y Scouts Huetares 431», y su logo van en la apertura y en el cierre (Gabriel, 28 nov).
- **La duración no limita** (Gabriel, 27 nov): el video dura lo que haga falta para explicar bien y que quede claro, y no se recorta ninguna escena ni ninguna explicación para que dure menos. Ya no hay una meta de 2 min. Con el guion completo, los pilotos duran de 2:45 a 3:30, y cada escena puede alargarse si lo necesita. El reel sigue en 45 a 60 s.
- **Lo que cuesta.** Los videos van con EEVEE a 32 muestras (Gabriel, 27 nov; `aspecto.MOTOR_VIDEO`), a unos 3,3 s por cuadro de 4K. El render crece con la duración: el as de guía son unas 9,5 h, y los 36 con sus reels, unos 16 días si duran como los pilotos (3 min en promedio, y 52 s el reel). Los 11 días de la elección de EEVEE suponían videos de 2 min.
  - **El cuadro quieto** (Gabriel, 28 nov): lo que necesitas, la seguridad y la pantalla final van sobre un cuadro quieto del render, con un acercamiento lento hecho en la composición, sin Blender. Los errores no, porque llevan su falla animada. Con eso y las fallas, los 36 con sus reels son unos 14 días de render.
- **Lo que decide Gabriel en el punto de control:**
  1. El diseño, con el guion en la especificación (v1.14): aprobado entero el 28 nov.
  2. El guion del as de guía (`guion as-de-guia`): aprobado el 28 nov.
  3. Las tarjetas de la maqueta: decididas el 28 nov (la del paso sale y vuelve a entrar, la paleta es «Huetares» y el logo no va en la esquina).
  4. Las tres aplicaciones: decididas el 27 nov (el toldo, la mesa y la repisa, con el nudo que se tensa y aguanta).
  5. La duración, el motor y el cuadro quieto: decididos (la duración no limita y EEVEE a 32 muestras, el 27 nov; el cuadro quieto para lo que necesitas, la seguridad y la pantalla final, y los errores con su falla animada, el 28 nov): unos 14 días de render para los 36. El nombre y el logo del grupo van en la apertura y el cierre (decidido el 28 nov).
  6. «En la práctica» de los 36 nudos: aprobada el 27 nov, con siete cambios suyos (abajo).

**Cómo se hizo T22a (27 nov):**
- **El formato v1.14** (`nudos/spec.py`, `docs/formato-spec.md`): `voz` en los pasos (de segmentos y de plantilla), en el error y en `otros`, y el bloque `video` con sus clases (`Video`, `Revisa`, `Aplicacion` y `Reel`). `mira` se comprueba al cargar contra los segmentos o los hitos de la plantilla, y las medidas de la plantilla (`{vueltas}`) se reemplazan también en lo que dice la voz. Las 36 especificaciones cargan igual.
- **El guion de los tres pilotos** está en sus especificaciones. El de los dos de T23 salió de `config/guion/`, que se borró.
- **`nudos/guion.py`** y la orden `guion <slug> [--oir]`. `PALABRAS_EVITAR` y `estilo_del_guion` pasaron de `prueba_sonido.py` a `guion.py`; `prueba_sonido.lineas_del_guion` lee el guion de la especificación, y `narracion` pone la tarjeta de cada capítulo y el golpe en el cierre. `voz.en_cache()` da las locuciones ya generadas sin generar nada, para medir sin la tarjeta.
- **La maqueta:** `render/tarjetas/` (`tarjetas.css`, `tarjetas.js` y `maqueta.html`) y `nudos/tarjetas.py`, con la orden `prueba-tarjetas [--fondo …] [--fondo-vertical …]`. La página lleva dentro las fuentes, lygia y los dos fondos: un cuadro de la prueba en 4K del as de guía, con la tarjeta de hoy borrada, y un recorte vertical del mismo.
- **Pruebas:** `tests/test_guion.py` y `tests/test_tarjetas.py`.
- **El grupo en la ficha** (Gabriel, 28 nov): el logo (`libro/logo-431.svg`) a la izquierda de «Libro de nudos · Grupo Guías y Scouts Huetares 431», arriba de la primera página, y con el nombre del grupo en el pie de las dos (`libro/ficha.html` y `ficha.css`; `html_ficha` lo pone en la página). Antes decía «Grupo Guía y Scout 431».
  - **Sin ocupar alto:** con el logo dentro del flujo (11 mm arriba y 7 mm en el pie), 30 de las 36 fichas dejaban de caber: están justas. Por eso los dos logos van fuera del flujo. El de arriba (8,6 mm) se apoya en la línea y sube hacia el margen, hasta unos 6 mm del borde del papel, y el del pie (6,8 mm) va centrado en su línea, en el hueco que ya había. Las páginas no crecen nada. Los 6 mm del borde se revisan con las especificaciones de la imprenta (D8).
  - El sitio y el README dicen también el nombre completo desde el 28 nov (las cejas, los títulos, los pies y la descripción del índice); el título del proyecto sigue siendo «Libro de nudos del Grupo 431».

**Punto de control:** Gabriel aprueba el diseño, el guion de un piloto y la maqueta de las tarjetas. Cumplido el 28 nov: Gabriel aprobó el diseño completo.

**T22b, la implementación (L).**
- `nudos/video.py` gana los capítulos, el guion (`guion.revisado`), la cámara nueva, las tarjetas (`render/tarjetas/` en Edge, cuadro por cuadro, con el vidrio desenfocado en Pillow), los errores, la aplicación (las escenas de `guion.ESCENAS`) y el reel. Si crece demasiado, se parte en un paquete `nudos/video/`.
- Los subtítulos (`.srt`), la descripción con los capítulos (`-youtube.txt`) y la copia del visor del paso a paso, a 30 fps.
- **El disco:** un video de 3 min en 4K son unos 350 GB de cuadros. Por eso se arma por tramos: cada unos 10 s se codifican en un intermedio sin pérdida y los PNG se borran. `NUDOS_CUADROS` pasa a D:, que tiene 625 GB libres; C: tiene 164.
- **La previa entera** (960 × 540) de los tres pilotos, con voz, música y tarjetas. Punto de control.
- **Los tres pilotos en 4K y en vertical,** de noche. Punto de control.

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
  - Falta: el reel sigue con el hueco de la aplicación, y la mesa del amarre (T21e la entregó el 29 nov, en 7caa2c0) espera que la utilería dibuje sus juntas y sus movimientos, y su montaje con la cámara rápida.

#### T22c: La utilería de «En la práctica» (diseño del 28 nov; Gabriel lo aprobó ese día)

**De dónde sale.** Al ver las previas de T22b (28 nov), Gabriel pidió que el as de guía se monte en un árbol y se coloque el toldo, y que el amarre cuadrado arme una mesa, con una pata explicada y el resto en cámara rápida. Preguntó también si no habría que diseñar muchos modelos, como el toldo o el árbol: sí hacen falta, y nadie los tenía asignados. T21e anima la cuerda con su utilería en el motor, donde son sólidos simples, y T22b la monta en el video. Este diseño dice cómo se ve cada objeto de los 9 lugares, cómo se hace, su escala, su forma para el motor y el orden. No hay código: Gabriel lo aprueba antes. La página de prueba de los pilotos está abajo.

**Las bases.**
- **La escala.** La escena va en diámetros de la cuerda (1 d = 8 mm): 1 cm son 1,25 d y 1 m son 125 d. Un árbol de 12 m mide 1500 d, y la toma de lejos de un lugar queda a unos 600 d del nudo.
- **La tierra es el plano z = 0,** la mesa del motor.
  - De lejos, el suelo es el del HDRI J&E Gray 02 proyectado sobre la tierra desde donde se tomó la foto, a unos 1,7 m de alto (se ajusta con la prueba). Cada punto de la tierra toma el color del HDRI en su dirección desde ese punto. Así el pasto, con las sombras largas de los eucaliptos, sigue sin costura hasta el fondo, y se mueve como suelo cuando la cámara se mueve: el HDRI solo, al infinito, se correría con la cámara.
  - Hasta unos 25 m, la tierra recibe la luz y las sombras de la utilería. Su color es el del HDRI dividido por la luz que le llega donde nada la tapa, que se mide con un cuadro chico de la tierra blanca: donde nada la tapa se ve como en la foto, y donde la tapa un objeto, más oscura. (EEVEE le da el 63 % de la luz que se calcula del HDRI, así que no sirve calcularla.)
  - Más allá de 50 m es el HDRI tal cual, sin luz, y entre 25 y 50 m se mezclan. Con luz hasta el fondo, la tierra lejana salía más oscura y en el horizonte quedaba una costura.
  - De cerca, encima del color proyectado va un detalle fino (de media 1), sin otra tierra que se funda con ella: así no hay costura. En el metro que ve la toma de cerca van briznas de pasto en 3D y hojas secas de eucalipto, pocas y apagadas.
  - Cada lugar se arma alrededor del punto desde donde se tomó el HDRI, que es donde la proyección se ve bien.
- **El sol queda fijo en cada lugar.** El giro del HDRI pone su sol (21° de alto, entre los árboles) atrás a la izquierda de la toma de lejos, como el campamento de hoy (−125°). Las escenas de un mismo lugar comparten el giro, así que las sombras caen igual en todas.
- **Tres maneras de hacer un objeto:**
  1. **En código, en Blender** (`render/blender/utileria.py`): la forma con mallas y modificadores, y el material con nodos, como la madera y los palos de hoy (`material_madera`, `material_rollizo`). Así va todo lo que toca la cuerda, porque su forma tiene que ser la misma que la del motor: los palos, los postes, las estacas, los aros de metal, la mesa, la repisa, el trípode, el asta, la tienda y la lona.
  2. **En código, con una textura CC0 de Poly Haven:** la corteza de los árboles, la tierra de cerca y los troncos. Hechas en código se ven falsas de cerca.
  3. **Un modelo CC0 de Poly Haven:** lo que no toca la cuerda y es difícil de hacer bien en código. Son las ollas de peltre, el farol, el fogón de piedras, las matas de pasto y los objetos que visten cada lugar.
  - Cada descarga se le pide a Gabriel antes, y queda en `config/recursos.yaml` con su fuente, su licencia y su huella, en `recursos/` (fuera de git). La lista está abajo, por etapas. Si Gabriel no quiere alguna, ese objeto va en código.
- **De cerca y de lejos.** En los primeros 3 s, la cámara está a 20 u 80 cm del nudo; después se aleja hasta 4 u 8 m.
  - Cada escena dice su foco, el lugar del nudo. Lo que está a menos de 1 m de él va con todo el detalle: la corteza con relieve de verdad (la malla subdividida en la banda del nudo, unos 2 mm por lado), la veta y las astillas de la madera, el metal de un ojal, el tejido de la lona y el pasto en 3D.
  - Lo demás va de lejos: la forma simple y la textura, con el relieve solo en el sombreado y sin briznas.
- **El campamento está armado con los nudos del libro.** La mesa lleva un amarre cuadrado en cada junta, los vientos de la tienda llevan el nudo de liberación rápida en la anilla y el tensor ajustable en la estaca, el perímetro lleva un ballestrinque en cada estaca y el asta sus dos amarres redondos.
  - Son copias quietas del nudo apretado de cada ficha (con el motor), con la trenza. Una copia se coloca con un giro, nunca con un espejo, que cambiaría el nudo.
  - Solo se mueve el nudo del video, y en cada escena va en la cuerda del video. Las otras cuerdas van en otros colores (crema, naranja, verde), para que el nudo del video se distinga.
- **Las cuerdas de utilería** (la cumbrera, los vientos, el tendedero, la driza, el perímetro) son cuerdas quietas a lo largo de una curva: una recta si están tensas, una catenaria si cuelgan. Se dibujan con la trenza (`malla_trenza`), y de lejos con un tubo y la trenza en la textura. Fuera de lo que simula el motor, la cuerda del nudo sigue por una de ellas, hacia `Aplicacion.hacia`.
- **Lo que se mueve:**
  - **Lo que mueve el motor (T21e):** los cuerpos rígidos van en `movimientos` (los troncos, el balde, el saco, la tabla, la olla que se apoya, los palos que llegan a la mesa y el farol que se mece) y las telas en `deformables` (el toldo que se coloca).
  - **Lo que mueve el viento,** sin física: la bandera, la ropa del tendedero, el toldo ya armado de lejos, el fuego y el agua. Cada uno es una onda que es función del tiempo del cuadro, como las tarjetas. T22b dibuja cada cuadro por separado, así que nada puede depender del cuadro anterior.
- **Cómo pasa a T21e y a T22b:**
  - `nudos/utileria.py` (nuevo): el catálogo, con cada objeto y sus medidas en d, y su forma de choque como datos; y los lugares, con dónde va cada objeto.
  - `nudos/escenas.py` (de T21e, en su diseño): el foco de cada escena, las anclas y la carga, sobre los objetos de su lugar.
  - `render/blender/utileria.py` (nuevo): arma cada objeto en Blender desde sus datos, con su material, y la tierra. Lo llama `render/blender/video.py` (T22b) en las escenas del campamento.
  - El nombre de cada objeto es el mismo en `utileria`, `movimientos` y `deformables`.
  - **El reparto con T21e** (28 nov, a pedido suyo):
    - El motor fija lo que toca la cuerda: el tronco en la franja del nudo (un cilindro), el toldo como tela con sus ojales (en `deformables`, con los índices de los vértices de cada ojal), las anclas de las otras esquinas y los palos de la mesa con sus juntas.
    - La utilería hace lo demás. La corteza no se sale más de 0,3 d de ese cilindro, y el tronco mide ahí su radio.
    - T21e adoptó las medidas de este bloque tal cual (su diseño, commit 6b56d5e de su rama), y también recomienda la manera (a).
    - **La mesa en cámara rápida** (el orden de T21e):
      1. `pata-1` (−69, −44) con `travesano-largo-1` (y = −49), acostados como la cruz de la ficha: es la pata que se explica.
      2. `pata-2` (69, −44) con el mismo travesaño, y ese costado se para con Rx(90°).
      3. `pata-3` (−69, 44) y `pata-4` (69, 44) con `travesano-largo-2` (y = 49), y ese costado se para con Rz(π)·Rx(90°).
      4. `travesano-corto-1` (x = −74) y `travesano-corto-2` (x = 74), con la mesa parada.
      5. El tablero y la olla.
    - **Los ojales del toldo** van en `deformables["toldo"]["ojales"]`, con una lista de índices de vértices por ojal:
      - de `ojal-0` a `ojal-3`, las esquinas: la de la cumbrera en −x, la del lado en −y, la de la cumbrera en +x y la del lado en +y;
      - de `ojal-4` a `ojal-7`, el medio de los bordes 0-1, 1-2, 2-3 y 3-0.
    - **El toldo armado y su uv** (28 nov, al rehacer el comedor; T21e lo confirmó en los commits 62a79df y 7d206ed de su rama):
      - Las manos llevan las esquinas de los lados hacia (0, ±240, 140), a 1,9 m de la cumbrera, y se detienen en su fuerza máxima, así que quedan cerca de ahí. Primero se había acordado (0, ±190, 140), pero con 190 le sobraban 40 cm a la tela y colgaba como una vela.
      - La uv va de 0 a 1 en las esquinas de la tela: (0, 0) en la del ojal 0, (1, 0) en la del 1, (1, 1) en la del 2 y (0, 1) en la del 3. u = ½ va del ojal 4 al 6.
      - Los ojales quedan a 3,5 d de cada borde (u o v = 0,0093), cada uno en un vértice; los de la cumbrera, en x = ±260.
      - El material pone en la uv el dobladillo, los refuerzos, la costura del medio y las arrugas, que salen de cada ojal.
      - `ojales` da cinco índices por ojal: su vértice y después sus vecinos, para orientarlo. El render pone cada ojal en el punto de la tela suavizada más cercano a su vértice, porque Catmull-Clark mueve un poco los vértices.
      - Las cuerdas del poste y del árbol C salen, en cada cuadro, de los vértices de los ojales 1 y 3.
      - La tela no tiene grosor: los 0,15 d del motor son solo la distancia a lo que toca. Tiene 31 × 31 vértices y 1800 triángulos, con la misma topología en todos los cuadros.
      - Esa malla alcanza: el render la suaviza (Catmull-Clark, sin redondear las esquinas), y las arrugas finas y el tejido van en el sombreado.
    - **Lo que entrega T21e del as de guía en el árbol** (28 nov; en su rama, `nudos/practica.py`; la corrida entera del motor tarda unas 2 h). Es la pieza «aplicacion» de `prueba-falla` (`build/falla/as-de-guia`, `prueba_falla.cargar`):
      - `X`: la cuerda simulada, 1303 nodos a 60 cuadros por segundo, en el mundo (en d, con la tierra en z = 0). El nodo 0 es la punta hacia el árbol B: está en x ≈ −217 mientras se ata, y al tensar la cumbrera se tira hacia +x con hasta 100 N. `hacia` es (1, 0, 0): la cuerda quieta de la utilería sale del nodo 0 hacia B;
      - `prusik`: el nodo más cercano a x = −260 con la cumbrera tensa. `ojal-0` lo sigue en cada cuadro, 1,2 d más arriba;
      - `deformables["toldo"]`: `pos` (cuadros, 961, 3) en el npz (`aplicacion-toldo-pos`), e `idx`, `uv` y `ojales` en el json, con la uv y el orden acordados. Antes de «colocar el toldo», la lona está doblada a lo largo de la diagonal de la cumbrera, en la tierra, de y = 40 a y = 300;
      - las fases: colgar (no se muestra: la cuerda se asienta), rodear el tronco (termina en la pose del paso 1), del paso 2 al 7, tensar la cumbrera, colocar el toldo, tensar el toldo, quitar el apoyo y el viento;
      - el foco: (−344, 0, 237) es el eje del tronco. El cuerpo del nudo queda en (−318, 0, 237), con la gaza alrededor del tronco a z ≈ 237.
    - **La cumbrera de la tela, como pliegue** (lo avisó T21e). La fila de la cumbrera (la diagonal de `ojal-0` a `ojal-2`) queda 0,65 d sobre el eje de la cuerda, y el suavizado la bajaba: la cuerda se veía a través de la lona a todo lo largo, y pasaba en la página de prueba.
      - `cumbrera_como_arista` hace de la diagonal una cadena de aristas: parte los cuadriláteros que la cruzan, o voltea la arista común de dos triángulos.
      - `render/blender/utileria.py` marca esa cadena como pliegue (`crease_edge`), y Catmull-Clark no la redondea.
    - **En (a), la punta de la cumbrera en B la pone la utilería:** una cuerda quieta desde el último nodo que simula el motor (unos 130 d después del nudo), recta si está tensa, hasta una copia del tensor en el árbol B. Mientras no exista el tensor con el radio del árbol, va una vuelta con dos cotes simples.
    - **El prusik de la esquina en −x** queda sobre la cuerda que simula el motor: T21e da el índice de su nodo, y la utilería pone ahí, en cada cuadro, la copia del prusik a 2/3 de escala. La gruesa de su ficha es de 12 mm y la cumbrera del as de guía de 8 mm, así que el cordino queda de 5,3 mm.
    - **El roce con la tierra** es, por ahora, el de la madera.

**Las formas de choque.** Es lo que el motor necesita de cada objeto que toca la cuerda: primitivas en d, abiertas en las puntas como las de hoy, que el motor mete `adentro` diámetros.
- **Cilindro** (`contacto.cilindro`, ya existe): palos, postes, estacas, troncos, ramas, la cumbrera tensa, las puntas de la pañoleta y la boca del saco.
- **Sólido de revolución** (`solidos.revolucion`, ya existe): el tronco del árbol con su radio a lo largo, el tronco disparejo, el balde, la roldana con su ranura y el destorcedor.
- **Toro,** una revolución de un círculo (hace falta cerrar el perfil): el ojal del toldo, la anilla de la tienda y los ojos del destorcedor.
- **Barrido,** un tubo a lo largo de una curva (nuevo, en `solidos`): el mosquetón, los ganchos y el asa del balde.
- **Extrusión** (`solidos.extrusion`, ya existe): el tablón, las mejillas de la roldana y la cornamusa de hoy.
- **La tierra:** el plano z = 0 de siempre. T21e decide si lleva el roce de la tierra en vez del de la madera.
- Lo que no toca la cuerda no tiene forma de choque: las ollas, la tienda, la mochila, la ropa y el fuego.

**Lo que se repite entre lugares.**

| Objeto | Medidas | Cómo se hace | De cerca | Choque | Dónde |
|---|---|---|---|---|---|
| Árbol (eucalipto) | tronco de 20 a 40 cm (25 a 50 d) y 12 m; ramas desde 5 m | código: el tronco apenas inclinado y curvo, que no es redondo, con raíces que se abren al pie, tiras de corteza que cuelgan y otras caídas al pie, con la textura `bark_bluegum` (el eucalipto blanco, de placas lisas, como los árboles del fondo; `eucalyptus_bark` es una corteza fibrosa que no se les parece). La copa, con hojas en tarjetas, solo en el lugar de los árboles; en los demás, el tronco sale del cuadro | la corteza con relieve en la banda del nudo | revolución, en el tramo del nudo | comedor, tienda, leña, árboles |
| Palo (rollizo pelado) | 3, 4 y 4,8 cm (r 1,875, 2,5 y 3 d), de 0,8 a 3 m | código: un cilindro apenas irregular, con el rollizo pelado gris oscuro de los palos del video (`material_rollizo` y `aspecto.PALO`, que Gabriel eligió con T22b el 28 nov) y testas con anillos. La mesa se arma con esos palos, así que la pata explicada y las demás son iguales | la veta, astillas en las testas | cilindro | cocina, comedor, fogón, asta, arroyo, almacén |
| Poste clavado | 7 a 8 cm (8,75 a 10 d), de 1,2 a 2 m afuera | código: el palo con corteza a medias y la tierra removida al pie | la tierra al pie | cilindro | comedor, cocina, leña, almacén |
| Estaca | 2,4 cm (r 1,5 d), de 25 a 50 cm afuera | código: la cabeza aplastada por los golpes y la tierra al pie | la cabeza | cilindro inclinado | tienda, comedor, asta |
| Tronco con corteza | de 7 a 25 cm, de 0,4 a 1,5 m | código, con la textura `bark_brown_02` y las testas con anillos | la corteza | cilindro o revolución | leña, fogón |
| Cuerda de utilería | 8 y 12 mm (1 y 1,5 d) | código: la trenza de hoy a lo largo de una recta o una catenaria | — | cilindro, si la toca el nudo | todos |
| Copia de un nudo | la de su ficha | el nudo apretado de la ficha (motor), quieto | — | — | todos |
| Lona (el toldo y la lona de la leña) | 3 × 3 m y 2 × 1,5 m | código: una tela de una sola cara, por la que pasa la luz, con el relieve del tejido de `book_pattern`, el dobladillo de 2,5 cm con sus dos costuras, la costura del medio (es de dos paños), los refuerzos de las esquinas y de los ojales, las arrugas de cada ojal, los dobleces de cuando estuvo guardada y la cara de arriba gastada por el sol. Su forma la da T21e si se mueve; si está quieta, se calcula una vez (una malla de resortes en numpy) | el tejido | la tela es de T21e; los ojales, toro | comedor, leña, almacén |
| Ojal | 2,6 cm por fuera, 1,6 cm por dentro (2 d), 3 mm | código: latón, el cañón y una arandela de cada lado | el metal | toro | comedor, leña |
| Anilla | 3 cm, de alambre de 4 mm (r 0,25 d), en una cinta cosida | código: acero | el metal | toro | tienda |
| Gancho | alambre de 5 mm (r 0,3 d), 8 cm, en S o en J | código: acero | — | barrido | tienda, árboles, almacén, fogón |
| Olla de peltre | de 16 a 24 cm (20 a 30 d) | modelo `pot_enamel_01`, en varios tamaños y colores | — | — | cocina, fogón, comedor |
| Taza de peltre | 8 cm | código (una revolución con su asa), con el peltre de la olla | — | barrido, el asa, si cuelga | cocina, comedor, árboles |
| Farol | 26 cm | modelo `Lantern_01` | — | barrido, el asa | comedor, árboles |
| Balde | 28 cm de ancho y 26 de alto | código: plástico, con el asa de alambre | — | revolución y barrido | cocina, arroyo |
| Piedras | de 10 a 40 cm | modelo `rock_moss_set_01` | — | — | fogón, arroyo |
| Matas de pasto | — | modelo `grass_bermuda_01`, esparcido con nodos de geometría | en el metro del foco | — | todos |

**Los lugares.** En cada uno, cómo se arma, dónde va el nudo de cada escena (el foco) y sus objetos propios.

- **Comedor** (8 escenas). Dos árboles, A (20 cm) y B (35 cm), a 5,5 m (687 d), con la cumbrera a 1,9 m (237 d). Los del fondo del HDRI son de 30 a 50 cm: uno más delgado se ve como un palo.
  - **El toldo,** de 3 × 3 m (375 d de lado) y color arena, como la lona cruda, va en rombo sobre la cumbrera: su diagonal (4,24 m) a lo largo de ella, con las dos esquinas de la cumbrera sujetas con un prusik cada una. Las otras dos esquinas bajan a 1,1 m (140 d), una a cada lado, a 1,9 m (240 d) de la cumbrera, con la tela tensa:
    - la de un lado va a un poste clavado de 7 cm, con su cuerda pasada por el ojal y el simple en la punta;
    - la del otro lado lleva una cuerda gruesa (12 mm) que no alcanza al árbol C (40 cm), y la une la vuelta de escota con un cordel de 8 mm;
    - un ojal en medio de un borde lleva la cuerda de algodón con su refuerzo.
  - **Bajo el toldo,** una mesa de palos como la de la cocina, con tazas y un termo, y el farol colgado de la cumbrera sobre ella, con su cordel, el ocho doble y un mosquetón (10 × 6 cm, aluminio).
  - **Los focos:**
    - as de guía: en el árbol A, a 1,9 m; la gaza rodea el tronco y la cumbrera sale hacia B (la manera (a), abajo);
    - tensor: en el árbol B; el tensor queda a 60 cm del tronco, y el chicote rodea el tronco y baja;
    - prusik: en la cumbrera, a 30 cm de la esquina cercana a A;
    - pescador doble: en el anillo de ese mismo prusik;
    - ocho doble: en el cordel del farol, a 1,2 m;
    - simple: en el ojal de la esquina del poste;
    - vuelta de escota: a medio camino entre la otra esquina y el árbol C;
    - refuerzo de cabo: en el ojal de en medio del borde.
  - La cumbrera mide lo que la cuerda del nudo de cada video: 8 mm, salvo en el prusik y el pescador doble, que llevan la gruesa de la ficha del prusik (12 mm).
- **Tienda** (8 escenas). Una tienda canadiense de lona caqui, la que piden las escenas, con un palo en la entrada: 2,2 × 1,8 m y 1,5 m de alto (275 × 225 × 188 d), con paredes de 30 cm.
  - **Su armazón:** dos palos parados de 2,4 cm (r 1,5 d), el de la entrada y el de atrás, y una cumbrera de lona. La puerta va con sus dos hojas recogidas y atadas.
  - **Ocho vientos de 8 mm,** dos de lo alto de los palos y seis de los aleros. Cada uno lleva su anilla en la tienda, con el nudo de liberación rápida, y su estaca a 1,2 m, con el tensor ajustable. Hay dos que no: uno de atrás va al árbol cercano (20 cm, a 2 m de la tienda), con la media llave y dos cotes, y uno de un lado se rompió y está unido con el pescador.
  - **El perímetro:** 8 estacas de 2,4 cm y 50 cm afuera, a 2,5 m de la tienda, con la cuerda a 40 cm de alto y un ballestrinque en cada estaca.
  - **En el palo de la entrada:** un gancho a 1,3 m con la pañoleta, que lleva la cabeza de turco en sus dos puntas; del otro lado, a 1,1 m, la presilla de alondra con el cordón y la linterna (una linterna de 6 V con asa). Junto a la entrada están la mochila (35 × 25 × 60 cm, en código) y la colchoneta enrollada (60 cm, de 15 de grueso, de espuma con relieve), con su rizo.
  - **Los focos:**
    - ballestrinque: en una estaca del perímetro;
    - cabeza de turco: en las puntas de la pañoleta, bajo el gancho;
    - rizo: encima de la colchoneta;
    - pescador: en medio del viento roto;
    - media llave y dos cotes: en el árbol, a 1 m;
    - nudo de liberación rápida: en la anilla de un alero;
    - tensor ajustable: en la estaca del mismo viento;
    - presilla de alondra: en el palo de la entrada, a 1,1 m.
- **Cocina** (5 escenas).
  - **La mesa de palos** (1,2 × 0,8 m y 75 cm de alto):
    - cuatro patas y cuatro travesaños de 4 cm (r 2,5 d, la cruz de la ficha), con un amarre cuadrado en cada una de las 8 juntas;
    - las 8 juntas son iguales: la pata parada, el travesaño acostado por fuera y el amarre en el mismo sentido, de modo que cada una es la primera girada alrededor de la vertical. Así T21e ata una y repite sus cuadros en las demás. Los travesaños largos van a 70 cm y los cortos a 65 cm, para que no choquen en la esquina;
    - el tablero, de palos de 3 cm sobre los travesaños largos, atados con un cordel quieto;
    - en un lado largo, dos diagonales de 4,8 cm (r 3 d, la cruz de su ficha), cruzadas con el amarre diagonal;
    - encima, ollas, una tabla de picar y verduras.
  - **La repisa:** dos postes de 8 cm a 1,4 m uno del otro, con un palo de 4 cm atravesado a 1,4 m (a la altura del pecho), en una muesca de cada poste y atado con unas vueltas de cordel. La tabla de la ficha (9,6 × 2,4 cm, de 1 m de largo) cuelga 35 cm más abajo, con una eslinga en cada punta (el nudo y su espejo) y sus cuerdas hasta el palo. Encima van tazas y ollas chicas.
  - Sacos, baldes y un bidón de agua.
  - **Los focos:**
    - amarre cuadrado: en la junta de una pata con su travesaño largo, a 70 cm;
    - amarre diagonal: en el cruce de las diagonales;
    - eslinga de andamio: en una punta de la tabla;
    - ballestrinque doble: en un poste de la repisa, a 1,2 m, con el balde abajo;
    - constrictor: en la boca del saco (30 × 45 cm, de manta), que sube colgado del palo de la repisa.
- **Fogón** (el amarre trípode).
  - Un círculo de piedras de 90 cm (el modelo `stone_fire_pit`) con leña cruzada, brasas y llamas. Las llamas son tarjetas con un ruido que cambia con el tiempo y brillo propio, y alumbran poco de día.
  - El trípode: tres palos de 4 cm y 1,8 m, abiertos, con el amarre trípode a 1,5 m. De su centro cuelga una cadena con un gancho y la olla de 24 cm.
  - Tres troncos alrededor para sentarse.
  - El foco va en el amarre.
- **Asta** (4 escenas).
  - **El asta:** dos palos de 4 cm y 3 m, traslapados 60 cm y unidos con dos amarres redondos, que dan 5,4 m (675 d). Va clavada en la tierra, con tres vientos a estacas que llevan copias del tensor ajustable.
  - **Arriba,** la roldana: una polea de 5 cm en su caja, colgada de un cáncamo, con una abertura de 1,2 cm, por la que no pasa el ocho (unos 2,5 cm). La driza de 8 mm sube por ella y baja.
  - **Abajo,** la cornamusa de la ficha (12,8 cm) a 1,2 m, y el destorcedor de la ficha (3,2 cm) en la driza, con la bandera de Costa Rica (la civil, sin el escudo; 0,9 × 1,5 m) enganchada. La bandera ondea con la onda del viento.
  - **Los focos:**
    - ocho: en la punta de la driza; la cámara sube hasta la roldana;
    - nudo aguja: en el destorcedor;
    - amarre redondo: los dos amarres, en los 60 cm en que se traslapan los palos (a 2,5 y 2,9 m);
    - vuelta de cornamusa: en la cornamusa.
- **Leña** (5 escenas).
  - La pila de leña partida (1,5 × 0,6 × 0,8 m) va bajo una lona café de 2 × 1,5 m. Tres esquinas de la lona llevan piedras encima, y la cuarta va a un poste de 7,2 cm (r 4,5 d, el de la ficha del fugitivo).
  - Un tocón con el hacha, troncos sueltos y un atado de leña menuda.
  - Una rama de un árbol cercano, a 3 m de alto, por donde pasa la cuerda que levanta el tronco y el atado.
  - **Los focos:**
    - as de guía español: en un tronco de 10 cm que está en el suelo, con una gaza en cada punta; la cuerda sube a la rama;
    - arnés de hombre: en la cuerda atada a un tronco de 15 cm (con una copia de la vuelta de braza), con tres gazas;
    - silla de bombero: en un tronco disparejo, de 12 cm en una punta y 7 en la otra;
    - vuelta de braza: en el atado de leña (7,2 cm, el poste de su ficha, de 42 cm de largo);
    - fugitivo: en el poste de la lona.
  - Los troncos se eligen para que quepan en las gazas de la ficha. Si una no alcanza, T21e la agranda, como la del as de guía.
- **Árboles** (3 escenas).
  - Dos árboles de 30 cm, a 4 m uno del otro, con el tendedero a 1,7 m.
  - En el tendedero, ropa con sus prensas: una camisa, una toalla, medias y una pañoleta. La ropa es una tela quieta con su caída, que se mece con la onda del viento. También cuelgan una bolsa de tela, una taza y el farol, cada uno de un gancho.
  - En uno de los árboles, una rama de 10 cm a 3,5 m, con la copa encima.
  - **Los focos:**
    - mariposa alpina: en las gazas del tendedero;
    - margarita: en medio del tendedero largo;
    - puño de mono: en la punta de la cuerda, que vuela por encima de la rama.
- **Arroyo** (la eslinga de barril).
  - Un cauce de 1,5 m de ancho y 40 cm de hondo cruza la escena, con agua que corre (una superficie con una onda que avanza, transparente y con reflejos), piedras y orillas de tierra y pasto. El lecho lleva la textura `river_small_rocks`.
  - Un puente de dos palos de 10 cm y 3 m, con un piso de palos de 4 cm atados con un cordel quieto y una baranda.
  - El balde está en la orilla, bajo el puente, y la cuerda sube hasta el puente.
- **Almacén** (el adujado).
  - Un perchero: dos postes de 8 cm y una viga de 6 cm a 1,8 m, con cinco ganchos y cuerdas adujadas colgadas (copias del adujado, de colores), bajo un toldo chico.
  - Cajas de madera y herramientas.
  - El foco va en la cuerda adujada de un gancho, que cae a la tierra.

**El as de guía: dos maneras de «montarlo en un árbol y colocar el toldo».** Las dos caben en el comedor:
- **(a) La cumbrera (la que propongo):** el as de guía ata la cumbrera al árbol A, y después el toldo se coloca sobre ella y se tensa. Es el orden que dijo Gabriel (primero el nudo en el árbol, después el toldo) y el uso clásico: la cumbrera, con el as de guía en un árbol y el tensor en el otro. A T21e le pide que la tela se apoye en la cuerda.
- **(b) La esquina** (como lo entendió T21e): el as de guía ata al árbol la cuerda de una esquina del toldo, y el toldo se coloca al tensarla, colgado de la punta del cabo. Le pide menos al motor. Con (b), la esquina va a un árbol de 20 cm y la vuelta de escota pasa a la otra esquina.
- En las dos, la gaza rodea un tronco de 20 cm, y la voz cambia «poste» por «árbol».

**Los anfitriones de la ficha y los de la escena.** En 27 de los 36, la escena tiene la misma medida que la ficha, o el nudo no lleva anfitrión, así que el nudo apretado de la ficha se coloca tal cual. En nueve, la escena pide otra cosa:

| Nudo | En la ficha | En la escena | Qué hace falta |
|---|---|---|---|
| As de guía | la gaza para un poste de 3,5 d | un tronco de 20 cm (25 d) | poses nuevas, ya en T21e |
| Media llave y dos cotes | poste de 4 cm (r 2,5 d) | árbol de 20 cm (r 12,5 d) | el mismo trazado con otro radio |
| Tensor | poste de 3,2 cm (r 2 d) | árbol B, de 35 cm (r 21,9 d) | el mismo trazado con otro radio |
| Ballestrinque doble | poste de 2,4 cm (r 1,5 d) | poste de 8 cm de la repisa (r 5 d) | el mismo trazado con otro radio; o un palo de 2,4 cm, que se ve como un palo de escoba |
| Nudo de liberación rápida | poste de 3,2 cm (r 2 d) | anilla de alambre de 4 mm (r 0,25 d) | anfitrión nuevo, ya en el plan de T22a |
| Eslinga de barril | barril de 9,6 × 8 cm (r 6 d) | balde de 28 × 26 cm (r 17,5 d) | la misma plantilla con otro barril; o un tarro de 9,6 cm, que no es un balde |
| Refuerzo de cabo | cabo de 4,8 cm (r 3 d) | cuerda de algodón de 1,2 cm | la ficha a ¼ de escala: el cordel queda de 2 mm. No hay carga, así que no hace falta el motor |
| Rizo | las dos puntas sobre la mesa | alrededor de una colchoneta de 15 cm | la cuerda que rodea la colchoneta, con el mismo rizo encima (T21e) |
| Cabeza de turco | el anillo de la ficha | sobre las dos puntas de la pañoleta | que las puntas quepan en el anillo (se mide cuando entre el paso del anillo, T8) |

Recomiendo la medida de la escena en todos: con la de la ficha se ven falsos.

**El orden.**
1. **La base:**
   - `nudos/utileria.py` y `render/blender/utileria.py`;
   - la tierra (la proyectada y calibrada, con su detalle de cerca y el pasto) y el sol de cada lugar;
   - las cuerdas de utilería y las copias de los nudos;
   - `python -m nudos prueba-utileria [lugar ...]`, con una página de prueba por lugar, de cerca y de lejos, en el campamento.
2. **Los pilotos,** con lo que pidió Gabriel el 28 nov:
   - **el comedor del as de guía:** los árboles A, B y C, la cumbrera, el toldo armado con sus ojales, el poste y los dos prusiks. El toldo que se coloca lo simula T21e (`deformables`), y la utilería le da sus ojales y su forma armada de lejos;
   - **la mesa del amarre cuadrado,** en la cocina: las patas, los travesaños, el tablero, las diagonales y las ollas. Los palos tienen nombre (`pata-1`, `travesano-largo-1`…), para que lleguen a su lugar con sus `movimientos` en la cámara rápida;
   - **la repisa de la eslinga de andamio,** en la cocina: los postes, el palo, la tabla, las ollas y las tazas.
   - Punto de control: la página de prueba de los pilotos, con las texturas y los modelos que Gabriel apruebe.
3. **Los demás lugares,** por cuántas escenas tienen: la tienda (8), el resto del comedor (6), la leña (5), el asta (4), los árboles (3), el resto de la cocina (2: el balde en el poste y el saco), y el fogón, el arroyo y el almacén (1 cada uno). Cada lugar con su página de prueba.

**Las descargas** (Poly Haven, CC0), por etapa. Las medidas son las de 2K, salvo la corteza, en 4K:
- **Para los pilotos** (unos 70 MB):
  - `bark_bluegum`, la corteza de los árboles: el eucalipto blanco de los árboles del fondo, en 4K por las tomas de cerca del nudo (39 MB: el color, el relieve, la aspereza y la altura). Reemplaza a `eucalyptus_bark`, que es una corteza fibrosa. **Bajada el 28 nov,** con permiso de Gabriel, en `config/recursos.yaml`;
  - `book_pattern`, el tejido de las lonas: una lona de algodón de trama gruesa, solo su relieve, su aspereza y su altura (4 MB). El color lo pone el material, así que sirve para el toldo, la tienda y la lona de la leña. **Bajada el 28 nov,** como la corteza;
  - `leafy_grass`, la tierra de cerca: el color, el relieve, la aspereza y la altura en 2K (16 MB);
  - `grass_bermuda_01`, las matas de pasto: el modelo en glTF, con sus texturas en 2K (5 MB);
  - `pot_enamel_01`, las ollas de peltre: el modelo en glTF, con sus texturas en 2K (6 MB).
  - Las tres, **bajadas el 28 nov** con permiso de Gabriel, como las otras dos: las cinco de los pilotos están en `recursos/` y en `config/recursos.yaml`.
- **Para los demás** (unos 140 MB):
  - `Lantern_01`, el farol (3 MB);
  - `stone_fire_pit`, el fogón (10 MB);
  - `rock_moss_set_01`, las piedras (3 MB);
  - `river_small_rocks`, el lecho del arroyo (23 MB);
  - `bark_brown_02`, los troncos (17 MB);
  - `pastic_torch_6v`, la linterna (5 MB);
  - `hessian_230`, el saco (45 MB);
  - para vestir los lugares: `hatchet`, `tree_stump_01`, `wooden_crate_02` y `folding_wooden_stool` (de 7 a 11 MB cada uno).

**Lo que cuesta.**
- **El render:** con la utilería, un cuadro del campamento cuesta más que hoy (3,3 s en 4K con EEVEE): unos 5 s, por medir. Llevan utilería la aplicación (unos 12 s) y quizás el cierre, que hoy es la mesa en el campamento y decide T22b. Son de 1 a 2 h más por nudo, y unos 2 días más para los 36.
- **El trabajo:** la base y los pilotos son una tarea L, con el modelo grande, porque es diseño. Los demás lugares son de S a M cada uno, y pueden ir en paralelo, en sus worktrees, uno por lugar.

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
- **Lo que falta del comedor del as de guía:**
  - **La copia del prusik en su nodo** (el 316). La ficha dibuja el prusik sin anfitrión, con las puntas del cordino saliendo 25 diámetros hacia un lado, y el ojal 0 va 1,2 d sobre la cuerda: una copia tiesa atravesaría la lona. Hay que decidir cómo llega su anillo al ojal (pasado por él o con un mosquetón). Queda para el resto del comedor, donde el prusik es foco de su escena.
  - **La copia del tensor en B.** Por ahora va una vuelta.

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

#### Los repositorios sugeridos: qué se usa y por qué

- **lygia (sí, en la web):** va en el visor (el relieve de la trenza en GLSL, el ruido y el tramado) y en las tarjetas animadas del video, que dibuja Edge.
  - En Blender no sirve: Cycles no corre GLSL y lygia no trae OSL.
  - Su licencia, Prosperity 3.0.0, permite el uso no comercial, y el grupo lo es.
  - Se copian solo los archivos que se usan, con el texto de la licencia, como three.js en `sitio/vendor/`.
- **react-three-rapier (no):** Rapier simula cuerpos rígidos unidos con articulaciones. Una cuerda hecha de eslabones se atraviesa en un nudo apretado y cambia los cruces sin avisar, que es justo lo que impide la IPC con CCD del motor.
- **react-postprocessing (no, pero sí la idea):** el visor no usa React, y `postprocessing` de pmndrs pide three ≥ 0.168. Los pases que hacen falta ya vienen con three.js 0.160 (GTAOPass, SMAAPass y OutputPass), así que se usan esos sin cambiar de versión, y `exportar()` no se mueve.
- **librosa (sí, en el audio):** corta a compás la música generada (la candidata B) y comprueba la sincronía del audio armado. Pide Python ≥ 3.13 y numba: primero se prueba que instale en el 3.14 del venv, y si no, va en el entorno de la música.
- **video-shotcraft (como referencia):** una skill de Remotion con 124 fichas de tomas y notas sobre ritmo, sincronía con el pulso y sonido (Apache-2.0). Sirve de catálogo de ideas para la cámara, las transiciones y las tarjetas; su código no se usa.

#### Costos, orden y verificación del pulido

**Costos:**
- **Render:** 2 semanas para los 36. Cada nudo tiene unos 7200 cuadros del video largo y unos 3000 del reel (que cuestan la cuarta parte), así que hacen falta unos 4 s por cuadro de 4K en promedio. T20a mide si Cycles cabe; si no, va EEVEE.
- **Disco:** los cuadros van por tramos a D:. Con permiso de Gabriel, se borran los 36 GB de cuadros viejos del as de guía en `%LOCALAPPDATA%\nudos\cuadros`.
- **Dinero:** cero con la voz y la música locales. ElevenLabs entra solo si la voz local no convence: un plan mensual, durante uno o dos meses.
- **Instalaciones,** con permiso de Gabriel al momento de bajar cada una:
  - Los modelos de voz y ACE-Step, en entornos fuera de A:.
  - sfizz o FluidSynth, con un banco de instrumentos libre.
  - pyloudnorm y librosa.
  - La extensión Sapling Tree Gen de Blender.
  - Texturas y HDRI CC0 de Poly Haven.
  - Los complementos de three@0.160.0.
  - Los archivos de lygia.

**Orden.** Van en paralelo T20a y T24 (sesión «el aspecto»), T21 (la sesión del plan) y T23a y T23b (sesión «el sonido»). T22 integra todo, y después viene T19. Los puntos de control de Gabriel, cada uno con algo que ver u oír, son estos:
1. El cuadro final con sus costos (T20a).
2. El diseño del motor (T21a) y sus pruebas de 10 s (T21c y T21d).
3. La escucha de voces y músicas (T23).
4. El diseño del video, el guion y la maqueta de las tarjetas (T22a).
5. La previa entera de los tres pilotos (T22b).
6. Los pilotos en 4K.
7. El visor (T24).

**Verificación:**
- **Pruebas rápidas de cada módulo nuevo:**
  - El guion: términos de sección, tuteo y campos.
  - La voz, con un proveedor falso: el caché y los tiempos.
  - La música: los compases caen en los capítulos, y repite con la misma semilla.
  - La mezcla: LUFS, pico y *ducking*.
  - Las tarjetas caben.
  - La velocidad de la cámara es continua.
  - El motor, según T21.
  - La aplicación: la cuerda queda fuera de la utilería y las puntas llegan a sus anclas.
- **Las fichas no cambian** (salvo con T20c): con `referencia` antes y después, `comparar` da los 36 `modelo.json` iguales byte a byte.
- **La suite entera:** `.venv/Scripts/python -m pytest -n 4 --dist loadfile`.
- **De punta a punta:** `python -m nudos video <piloto> --previa` de los tres pilotos, con todo, y después en 4K.

#### T19: Todos los nudos a la vez

**Descripción:** con todo implementado y probado en los pilotos, una sola corrida calcula todos los nudos con el motor, dibuja todas sus fichas en Blender y arma todos sus videos. No hay tandas (Gabriel, 23 nov).
- **Antes, desde el pulido a fondo (26 nov):** la tabla de aplicaciones de los 36 nudos en texto, que Gabriel aprueba (aprobada el 27 nov; está en T22a, «En la práctica» de los 36 nudos); la falla de cada error de los 36, comprobada con cuerda real; sus escenas, armadas por familias (en poste, amarres, dos cuerdas…); los guiones revisados, y las voces y la música generadas. El render de los videos es de unas 2 semanas.
1. `referencia` de todos los nudos con el código de antes de la fase, para comparar.
2. Todos los nudos construidos con el motor, a la vez y con todos los núcleos (`nudos/procesos.py`), de noche si hace falta.
3. `comparar` dice qué cambió en cada nudo. Donde la secuencia de algún paso no es la declarada, el paso se corrige (ver «La secuencia declarada sigue mandando» en T15) y se vuelve a correr.
4. Las fichas y los videos de todos, y una página de prueba con todas las fichas, en color y en gris.
5. `relajar()` y `apretar()` se borran: ya ningún nudo los usa. (Ojo, 27 nov: `relajar()` es ahora la partida de respaldo del motor; ver abajo.)
6. Se publica el sitio, con la misma dirección para cada nudo.

**Antes de T19 (27 y 28 nov):** los 36 nudos construyen sin fallas con el motor; su «Cómo se hizo» está en el historial. Queda una decisión de Gabriel para el paso 5: `relajar()` es ahora la partida de respaldo del motor (cuando `separar` no logra la cuerda de partida de un paso, o el paso queda fuera de los límites), así que no se puede borrar tal cual. Puede quedarse en `nudos/libre.py` o pasar a `nudos/fisica/`. `apretar()` sí se puede borrar.

**Los guiones de los 33 nudos (28 nov):** los 36 tienen su guion hablado en la especificación, revisado por Gabriel tanda por tanda; el diseño, lo que se decidió y su «Cómo se hizo» están en el historial. Quedan en `tasks/todo.md`: que Gabriel compruebe con cuerda real cada `falla` (el video no puede mostrar una falla que no pasa), su decisión sobre el reel del tensor ajustable y sobre los dos errores que no fallan al usarlos, y la voz de los pasos de los amarres redondo, diagonal y trípode si el tallado de T21d los cambia.

**Criterios de aceptación:**
- [ ] Todos los nudos construyen sin fallas con el motor, con la secuencia declarada en cada paso, y construir dos veces da lo mismo byte a byte.
- [ ] Todas las fichas caben y se leen en gris, y cada nudo tiene su video en el visor y en vertical para redes.
- [ ] Gabriel revisa en papel todas las fichas y decide en qué nudos se repite el filtro 1 (los que cambiaron de secuencia, si hubo alguno).

**Dependencias:** T15 a T18 y T20 a T24. **Tamaño:** L, casi todo tiempo de cálculo y de render.

#### Punto de control de la fase 5

- [ ] Todos los nudos calculados con el motor en T19, todas las fichas rehechas en Blender y un video por nudo en el visor.

### Fase 6: libro y primera edición

Va después de la fase 5 (Gabriel, 23 nov): las fichas del libro salen con la cuerda del motor y con el render de Blender.

#### T11: Material inicial del libro

**Descripción:** armar la portada, la sección "cómo leer una ficha", el glosario (firme, chicote, seno, gaza, cote, vuelta, mena…), la postura de seguridad que fije D1 y el índice por familia.

**Criterios de aceptación:**
- [ ] Todo término del vocabulario controlado que aparece en las fichas está en el glosario, según una prueba automática.
- [ ] Un probador del filtro 2 usa "cómo leer una ficha" sin ayuda.

**Verificación:**
- [ ] `pytest tests/test_glosario.py`
- [ ] Manual: incluir "cómo leer una ficha" en la siguiente prueba del filtro 2.

**Dependencias:** D1 y al menos la tanda 1

**Archivos:** `libro/inicio.html`, `libro/glosario.yaml`, `tests/test_glosario.py`

**Tamaño:** S

#### T12: Anexos por sección

**Descripción:** generar los anexos de la Wak (U-suré y Sênuk) y de la Tropa (según D3) desde el campo `secciones` de cada especificación.

**Criterios de aceptación:**
- [ ] Cada nudo del PPP y de la lista de la Tropa aparece en su anexo, junto con quién lo valora.
- [ ] Los términos propios de cada sección solo aparecen en su anexo.

**Verificación:**
- [ ] `pytest tests/test_anexos.py`
- [ ] `python -m nudos libro`

**Dependencias:** D3, T11

**Archivos:** `libro/anexos.html`, `nudos/anexos.py`, `tests/test_anexos.py`

**Tamaño:** S

#### T13: Edición 1

**Descripción:** generar el PDF completo con un colofón que indique número de edición y fecha, el registro de cambios y el sitio publicado. Marcar la versión con la etiqueta `edicion-1` en git e imprimir.

**Criterios de aceptación:**
- [ ] Un solo comando construye el libro completo desde un clon limpio.
- [ ] Los 36 nudos están en `publicado` y todos sus QR responden.
- [ ] Revisaste una prueba de la imprenta antes del tiraje.

**Verificación:**
- [ ] `pytest`
- [ ] `python -m nudos libro`
- [ ] Manual: escanear todos los QR del ejemplar impreso.

**Dependencias:** fase 4, la fase 5 (T19: todos los nudos con el motor y con el render de Blender), T11, T12 y D8. La edición 1 se imprime con las imágenes nuevas.

**Archivos:** `nudos/libro.py`, `libro/colofon.html`, `CHANGELOG.md`

**Tamaño:** S

#### Punto de control final

- [ ] Se cumplen todos los criterios y la edición 1 está impresa.

## Riesgos y mitigaciones

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Pulir los renders sin evidencia de un problema de lectura | Bajo | T7b decide con una página de prueba impresa; solo entra lo que se nota en el papel |
| La IA lee mal un cruce de las fotos y el error pasa todas las pruebas automáticas | Alto | Revisar cada especificación nudo por nudo; filtro 1 con cuerda real; pruebas doradas antes de usar subagentes |
| Los nudos sobre poste y los amarres no caben en el modelo plano del prototipo | Alto | Se atacan primero en la fase 2 (T5 y T7); si el anfitrión falla, los enganches pasan a plantillas |
| Un slug cambia y rompe los QR impresos | Alto | Slugs que no cambian nunca; prueba contra `publicados.txt` |
| La dirección base cambia y rompe todos los QR: un cambio de usuario de GitHub, un repositorio renombrado o el paso a otra cuenta | Alto | No renombrar el usuario ni el repositorio; si el sitio cambia de dueño, dejar páginas de redirección en las direcciones viejas |
| Material de las fuentes se filtra al libro o al sitio | Alto | `entradas/` fuera de git; el sitio y el libro se construyen solo desde las especificaciones; revisión de que el texto es propio |
| Contenido de seguridad mal planteado en nudos usados con personas | Alto | Resolver D1 antes de escribir esas fichas |
| El puño de mono y la cabeza de turco son demasiado complejos | Medio | Plantillas con medidas; si fallan, pasan a una edición posterior sin bloquear la primera |
| Los renders de three.js no se leen bien impresos | Medio | Página de prueba en el Punto de control A; alternativa con Blender usando la misma geometría |
| Hay pocos probadores novatos, porque cada prueba gasta un probador por nudo | Medio | Repartir nudos entre Wak, Tropa y gente de fuera; registrar por código qué nudos conoce cada probador |
| Solo tú haces el filtro 1 y se vuelve un cuello de botella | Medio | Sesiones de atado por tandas; otro dirigente con experiencia también puede hacer el filtro 1 |
| El formato de especificación cambia después de modelar muchos nudos | Medio | Formato congelado en el Punto de control B; cualquier cambio posterior lleva un script de migración |
| Aparecen términos de una sola sección en las fichas | Medio | Prueba automática de vocabulario por sección; esos términos solo van en los anexos |
| El proyecto no cierra porque no hay fecha | Medio | La edición 1 se define como los 36 nudos; tabla de estado; puntos de control con revisión |
| El render de Blender no repite la misma imagen y `comparar` deja de servir | Medio | Semilla fija y un solo denoiser; si aun así cambia, una tolerancia documentada en `comparar` (T16) |
| Animar los nudos libres resulta más difícil de lo previsto (la cuerda se atraviesa entre cuadros) | Alto | El motor de T15 no deja que la cuerda se atraviese (IPC con CCD); pilotos con el as de guía y el amarre cuadrado en T17 antes de comprometer los 36 videos; las fichas y el visor no dependen de los videos |
| El motor de física es lento, no converge o no repite el resultado | Alto | La prueba de concepto (T14a) mide las bibliotecas antes de comprometerse; Newton con búsqueda en línea y CCD, en `float64` y en CPU; si es lento para los videos, Warp en la GPU solo para animar |
| Al asentar con el motor, la secuencia de un paso cambia (un tramo se corre por encima de otro sin atravesarlo) | Medio | La secuencia declarada sigue mandando: el paso falla y se corrige con la tensión o las manos, nunca cambiando la secuencia; donde cambia, Gabriel decide si repite el filtro 1 |
| Las bibliotecas del motor no tienen versión para Python 3.14 en Windows | Medio | La prueba de concepto (T14a) lo comprueba primero; las alternativas son compilar `ipctk`, usar Warp o escribir la barrera y la CCD de tramo con tramo en `numba` |
| Complejidad que no se ve en el papel | Medio | Cada fenómeno entra con su prueba física y, si cambia la imagen, con la página de prueba impresa (la regla de T7b) |
| Código o texto de un paquete de pago entra al repositorio público | Alto | El paquete vive fuera de git y solo se usa como referencia; los scripts de Blender del libro son propios |
| El render de los videos ocupa la computadora por días | Bajo | Gabriel acepta el costo; se renderiza por tandas, de noche, empezando por una vista previa a media resolución |
| Los videos largos no caben en las 2 semanas de render | Medio | T20a mide Cycles y EEVEE en 4K antes de elegir el aspecto; los cuadros repetidos se dibujan una vez |
| Un video de 2 min en 4K llena el disco (unos 240 GB de cuadros) | Medio | Se arma por tramos en un intermedio sin pérdida, y los cuadros van a D: |
| La gravedad en lo que cuelga desestabiliza al motor (Newton sin la viscosidad) | Alto | T21c con el as de guía antes que nada; plan B: los resortes se quedan y lo flojo cuelga como una catenaria dentro de la guía |
| Ninguna voz local suena natural en español | Medio | Prueba de escucha a ciegas; si ninguna convence, ElevenLabs (Gabriel, 26 nov) |
| Una aplicación muestra un nudo sosteniendo a una persona | Alto | Solo objetos, salvo los amarres (D1); la sección de seguridad de la ficha entra al video |

## Preguntas abiertas

- **D3 y D8:** las decisiones previas que siguen abiertas.
- **D7:** si la dirigencia de la Tropa participa en la revisión de su anexo y en conseguir probadores.
