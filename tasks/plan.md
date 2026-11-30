# Plan de implementación: Libro de nudos del Grupo 431

El mapa del proyecto. Lo edita solo la gestora. Lo demás, cada cosa en su archivo:
- dónde estamos: `tasks/estado.md`; lo que espera de Gabriel: `tasks/gabriel.md`;
- las tareas, una línea cada una: `tasks/todo.md`; cada tarea abierta, entera: `tasks/t/<tarea>.md`;
- las decisiones de Gabriel: `docs/decisiones.md`;
- lo cerrado: `tasks/historial/` (su índice, en `tasks/historial.md`).

## Resumen

Un solo libro de nudos para la Wak y la Tropa del Grupo 431, impreso por ediciones, que reemplaza al manual v1.2. Cada nudo es una especificación de datos. De ella salen la geometría 3D, las imágenes de impresión, el visor web y la ficha del PDF. La IA interviene en un solo paso, que es convertir las imágenes de referencia en un borrador de especificación. Cada ficha pasa dos filtros humanos antes de publicarse. La primera edición lleva 36 nudos: eran 35 hasta que el pescador pasó a dos fichas, el 13 de noviembre de 2026.

**Ubicación:** el repositorio es [`Gaboelc/nudos-431`](https://github.com/Gaboelc/nudos-431). La carpeta `A:\Scouts\06 Identidad\Diseños Propios\Libro Nudos` es su copia de trabajo, en `main`, y el único lugar donde viven las imágenes de `entradas/` (el detalle, en `docs/entorno.md`).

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

La 5 cambió con D10 (24 nov): las imágenes de las fichas y los videos los dibuja Blender, y el visor sigue en three.js (`docs/decisiones.md`).

**De la fase 5** (las demás decisiones de esa fase, en `tasks/historial/plan.md`):

11. **La geometría se sigue calculando en `nudos`.** Blender solo lee `build/<slug>/modelo.json` y dibuja. La especificación sigue siendo la fuente de verdad y las comprobaciones de cruces no cambian.
12. **Blender corre sin interfaz desde Python**, como hoy Edge: `blender --background --python render/blender/escena.py -- <argumentos>`. La ruta sale de `NUDOS_BLENDER`, como la de Edge sale de `NUDOS_CHROME`, y la versión queda fija (5.2 LTS), como three.js en `sitio/vendor/`.
13. **Edge se queda para armar los PDF** (`ficha.html` y el libro); Blender reemplaza solo a las imágenes.
14. **La forma de la cuerda la da un motor de física propio, en Python** (T15), no la física de Blender. Blender no tiene un simulador de cuerda: se arma con *cloth* o con cadenas de cuerpos rígidos, y una cuerda delgada que choca consigo misma se atraviesa, y en un nudo eso cambia los cruces sin avisar. Además, el visor, las fichas y la comprobación de cruces viven en Python. El motor reemplaza a la relajación y al apretado, y también sirve para animar (T17).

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

### Cómo entra un nudo nuevo

**Entradas de cada nudo.** Desde el 9 de noviembre de 2026, cada nudo tiene en `entradas/` una carpeta con el nombre de su especificación. Si hay varios métodos, cada uno va en una subcarpeta. Si la entrada es una página del manual de la Tropa, la carpeta solo tiene un `fuente.md` que dice cuál. `entradas/LEEME.md` lo explica.

Las páginas de `_manual-tropa/` sirven de entrada adicional para los nudos que pide la Tropa. Lo que llegó y no se usa está en `_descartadas/`.

- **Sin código nuevo:** su sesión escribe el borrador con la skill `nudo-nuevo` (esfuerzo medio), Gabriel revisa la hoja, el nudo pasa a `modelado` y entra a `main`.
- **Con código nuevo** (una plantilla o un anfitrión): su sesión propone el diseño como un bloque de este plan, después de la propuesta de su tanda, y se detiene. Gabriel lo aprueba, se programa y se comprueba con `referencia` y `comparar` que los nudos hechos no cambian. Después se escribe la especificación. Cada anfitrión o plantilla nueva sube el formato una versión; si dos ramas suben a la misma, la gestora renumera al integrar.
- **Después, en los dos casos:** Gabriel hace el filtro 1 con la ficha impresa. El nudo pasa a `cuerda-ok`, con su bloque `filtros` (como en `specs/rizo.yaml`), entra a `publicados.txt` y se publica el sitio. Al cerrar el diseño y el «Cómo se hizo» de una tarea, su bloque pasa a `tasks/historial.md`.

## El mapa de fases

| Fase | Qué es | Estado | Lo que pide su punto de control |
|---|---|---|---|
| 1 | El as de guía de principio a fin (T1 a T4) | Cerrada | Cumplido (puntos de control 1 y A) |
| 2 | Un piloto por tipo de nudo (T5 a T7c) | Cerrada; T8 sigue abierta | Cumplido (puntos de control 2 y B) |
| 3 | El paso de IA y la operación (T9 y T10) | Cerrada | Cumplido (punto de control C) |
| 4 | Los 30 nudos restantes, en cinco tandas | Los 36 en el sitio, en `cuerda-ok`; falta el anillo de la cabeza de turco (T8) | Cumplido, tanda por tanda |
| 5 | Blender, el motor de física y los videos (T14 a T24) | En curso: T21e, T22b y T22c con los tres pilotos | Todos los nudos calculados con el motor, todas las fichas rehechas en Blender y un video por nudo en el visor (T19) |
| 6 | El libro y la primera edición (T11 a T13) | Espera a que cierre la fase 5 | La edición 1 impresa, y todos sus QR responden |

Dentro de la fase 5, en orden: T21e entrega al motor lo que falta de los tres pilotos; T22c lo viste y T22b lo lleva al video; la previa entera de los tres pilotos es un punto de control, y los tres en 4K y en vertical, otro; después va T19, con los 36 a la vez.

## Riesgos vigentes

| Riesgo | Impacto | Mitigación |
|---|---|---|
| La IA lee mal un cruce de las fotos y el error pasa todas las pruebas automáticas | Alto | Revisar cada especificación nudo por nudo; filtro 1 con cuerda real; pruebas doradas antes de usar subagentes |
| Un slug cambia y rompe los QR impresos | Alto | Slugs que no cambian nunca; prueba contra `publicados.txt` |
| La dirección base cambia y rompe todos los QR: un cambio de usuario de GitHub, un repositorio renombrado o el paso a otra cuenta | Alto | No renombrar el usuario ni el repositorio; si el sitio cambia de dueño, dejar páginas de redirección en las direcciones viejas |
| Material de las fuentes se filtra al libro o al sitio | Alto | `entradas/` fuera de git; el sitio y el libro se construyen solo desde las especificaciones; revisión de que el texto es propio |
| Contenido de seguridad mal planteado en nudos usados con personas | Alto | Resolver D1 antes de escribir esas fichas |
| El puño de mono y la cabeza de turco son demasiado complejos | Medio | Plantillas con medidas; si fallan, pasan a una edición posterior sin bloquear la primera |
| Hay pocos probadores novatos, porque cada prueba gasta un probador por nudo | Medio | Repartir nudos entre Wak, Tropa y gente de fuera; registrar por código qué nudos conoce cada probador |
| Solo tú haces el filtro 1 y se vuelve un cuello de botella | Medio | Sesiones de atado por tandas; otro dirigente con experiencia también puede hacer el filtro 1 |
| El formato de especificación cambia después de modelar muchos nudos | Medio | Formato congelado en el Punto de control B; cualquier cambio posterior lleva un script de migración |
| Aparecen términos de una sola sección en las fichas | Medio | Prueba automática de vocabulario por sección; esos términos solo van en los anexos |
| El proyecto no cierra porque no hay fecha | Medio | La edición 1 se define como los 36 nudos; tabla de estado; puntos de control con revisión |
| Al asentar con el motor, la secuencia de un paso cambia (un tramo se corre por encima de otro sin atravesarlo) | Medio | La secuencia declarada sigue mandando: el paso falla y se corrige con la tensión o las manos, nunca cambiando la secuencia; donde cambia, Gabriel decide si repite el filtro 1 |
| Complejidad que no se ve en el papel | Medio | Cada fenómeno entra con su prueba física y, si cambia la imagen, con la página de prueba impresa (la regla de T7b) |
| Código o texto de un paquete de pago entra al repositorio público | Alto | El paquete vive fuera de git y solo se usa como referencia; los scripts de Blender del libro son propios |
| El render de los videos ocupa la computadora por días | Bajo | Gabriel acepta el costo; se renderiza por tandas, de noche, empezando por una vista previa a media resolución |
| Una aplicación muestra un nudo sosteniendo a una persona | Alto | Solo objetos, salvo los amarres (D1); la sección de seguridad de la ficha entra al video |

Los que ya pasaron están en `tasks/historial/plan.md`.

## Preguntas abiertas

- **D3 y D8:** las decisiones previas que siguen abiertas.
- **D7:** si la dirigencia de la Tropa participa en la revisión de su anexo y en conseguir probadores (en `tasks/t/fase-6.md`).

## Dónde quedó cada sección

Lo que tenía el plan hasta el 29 nov, para seguir una referencia vieja. Si un comentario del código o de una especificación cita `tasks/plan.md`, busca aquí su título; si no está, `grep -rn "<título>" tasks/ docs/`.

| Título viejo | Dónde está |
|---|---|
| Resumen, Intención confirmada, Decisiones de arquitectura, Estructura propuesta del repositorio, Grafo de dependencias, Definición de terminado | este archivo |
| Decisiones previas (D1, D2, D4, D5, D9, D10 y D11) | `docs/decisiones.md` |
| Decisiones previas abiertas (D3, D7 y D8) | `tasks/t/fase-6.md` |
| Lo hecho; Fase 4: producción de los 30 nudos restantes; Fase 5: render en Blender, motor de física y videos | `tasks/historial/plan.md` |
| Entradas de cada nudo; Cómo entra un nudo nuevo | este archivo, en «Definición de terminado» |
| T8 con el método plano («la tarea siguiente de T8») | `tasks/t/t8.md`; la versión sobre el tubo, `tasks/historial/t8.md` |
| El diseño de la tanda 4: «El adujado» | `tasks/historial/adujado.md` |
| El diseño de la tanda 4: «El puño de mono» | `tasks/historial/puno-de-mono.md` |
| El diseño de la tanda 4: «El amarre diagonal (tanda 4)» | `tasks/historial/amarre-diagonal.md` |
| El diseño de la tanda 4: «Los palos paralelos» (el amarre redondo y el trípode) | `tasks/historial/palos-paralelos.md` |
| El diseño de la tanda 4: «El cabo y el refuerzo de cabo» | `tasks/historial/refuerzo-de-cabo.md` |
| T7: la plantilla del amarre cuadrado | `tasks/historial/t7.md` |
| T14a y T14b: las pruebas de concepto | `tasks/historial/t14.md`; su resumen, `tasks/historial/plan.md` |
| T15: Motor de física de la cuerda; el amarre tallado de T15e («Cómo se hicieron los amarres tallados») | `tasks/historial/t15.md`; su resumen, `tasks/historial/plan.md`; «lo que quedó justo», `tasks/t/t21e.md` |
| T16: Las fichas se renderizan en Blender | `tasks/historial/t16.md` |
| T17: Animación entre pasos | `tasks/historial/t17.md` |
| T18: Videos; «Cómo se hizo T18» | `tasks/historial/t18.md` |
| El pulido a fondo: T20 a T24; Los repositorios sugeridos; Costos, orden y verificación del pulido | `tasks/historial/pulido.md` |
| T20: El aspecto | `tasks/historial/t20.md` |
| T21: El motor al atar; «Cómo se hizo T21b y T21c»; «Cómo se hizo T21d» | `tasks/historial/t21.md` |
| T21e: el error, la falla y la aplicación; La repisa de la eslinga; El giro del palo con el amarre tallado | `tasks/t/t21e.md`; lo cerrado, `tasks/historial/t21e.md` |
| T22: El video completo; T22a, el diseño; «En la práctica» de los 36 nudos; «Cómo se hizo T22a» | `tasks/historial/t22a.md` |
| T22b, la implementación; T22b, para la próxima sesión | `tasks/t/t22b.md`; lo cerrado, `tasks/historial/t22b.md` |
| T22c: La utilería de «En la práctica»; En qué quedó; Las bases; Los lugares; Las descargas | `tasks/t/t22c.md`; lo cerrado, `tasks/historial/t22c.md` |
| T23: El sonido | `tasks/historial/t23.md` |
| T24: El visor | `tasks/historial/t24.md`; lo opcional, `tasks/t/t24.md` |
| T19: Todos los nudos a la vez; Punto de control de la fase 5 | `tasks/t/t19.md` |
| «Antes de T19» | `tasks/historial/antes-de-t19.md`; lo que queda, `tasks/t/t19.md` |
| El caché de los modelos | `docs/entorno.md`; cómo se hizo, `tasks/historial/cache.md` |
| Fase 6: libro y primera edición; T11: Material inicial del libro; T12: Anexos por sección; T13: Edición 1; Punto de control final | `tasks/t/fase-6.md` |
| Riesgos y mitigaciones | los vigentes, este archivo; los que ya pasaron, `tasks/historial/plan.md` |
| Preguntas abiertas | este archivo |
| La lista de tareas (`tasks/todo.md`) con su detalle | `tasks/historial/lista-hasta-29-nov.md` |
