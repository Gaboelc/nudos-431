# La fila de Gabriel

Lo que espera de Gabriel, en orden: qué tiene que ver o hacer, dónde está y qué destraba. Lo edita solo la gestora. Con más de 5 pendientes en «Ahora», la gestora no abre sesiones nuevas y se lo dice.

## Ahora

Al volver, de a una («muestrame uno a la vez», 1 dic):
1. Los cuadros de las escenas en el código (`claude/escenas-codigo`): los planos, el reel de lejos y los cortes de luz. Recomendación: que entren.
2. La prueba a ciegas de los ajustes de Blender (la 28): 29 pares en `D:
udos\previasjustes-eevee`.
3. Los núcleos rápidos: si se programa (`claude/nucleos-medidos`). Recomendación: no, con la máquina sola no gana nada.
4. La comparación del viento (terminó, 1 dic): ninguna de las tres librerías vale la pena; el motor queda como está y D11 sigue. Un aviso del criterio 3: en la escena simplificada, nuestra lona tiene 4 picos y 6 temblores y le queda el 10,03 % de la energía (el límite era 10); en el toldo aprobado, 0 y 0. Recomendación: no tocar nada.
5. La 33: las tarjetas del nudo siguiente no se adelantan, porque piden las voces, que se revisan cada vez con Qwen3-ASR. Ya se dibujan mientras Blender empieza. Adelantarlas pide guardar esa revisión. Recomendación: dejarlo así.
7. La 31: la tarjeta copiada es byte a byte la que dibuja Edge; la forma del vidrio copiada queda a 1 nivel de la que dibujaría en ese cuadro (Edge tampoco repite sus imágenes de una corrida a otra). Hacer el vidrio exacto ahorra menos. Recomendación: dejarlo así.
8. La 29, la malla liviana en la previa y su reel: Blender va 24 % más rápido ahí, pero cambia el 0,89 % de los píxeles, hasta 52 niveles. Verla en la previa antes de decidir. El 4K no cambia.
6. La 30 (armar la malla más rápido) cambia la clave de todos los cuadros del video, aunque la imagen sale igual. Si entra después del 4K de los pilotos, volver a correr un piloto lo dibuja entero otra vez. Recomendación: que entre antes del 4K, junto con las escenas, que ya cambian claves. Aprobaste la 29 a la 33 «después de los pilotos en 4K» (1 dic): esto adelanta solo la 30.

## Cuando estén

- La medida de los ajustes de Blender en 4K (la 28), con la prueba a ciegas de lo que cambie la imagen. Esta noche.
- La medida de los núcleos rápidos en el motor, con la pregunta de si se programan (`tasks/t/t21e.md`). Agendada (1 dic).
- La comparación del viento con libuipc, Newton y OpenSimplex (`tasks/t/viento.md`). Agendada, después de los núcleos (1 dic).
- Probar con cuerda las once frases por confirmar de las tres tandas: la vuelta de cornamusa, el adujado, el puño de mono, la cabeza de turco, el simple, el ocho, el ocho doble, el as de guía español, el arnés de hombre, el rizo y la presilla de alondra (`tasks/t/practica.md`). No detienen nada todavía.
- El suelo de adelante del reel de lejos, corregido.
- El corte de «Una sola eslinga» a «En la práctica»: con la luz C el brillo salta 77 niveles (antes 44; el amarre, 51, y el as de guía, 24). Se mide con las escenas nuevas, que de lejos van más oscuras, y ahí se te pregunta. Roza «0.75 y mesa 0.5» (30 nov), que era para que ese corte saltara menos.
- Las escenas en el código, vistas en cuadros antes de entrar a `main`.
- Los tres pilotos en 4K y en vertical.

## Puede esperar

Gabriel (29 nov): «está bien».

- **La utilería** (`tasks/t/t22c.md`): las descargas de los demás lugares, y el emblema de la pañoleta (el bordado, la flor de lis con el 431, o el logo del libro).
- **El texto de las fichas** de T5 (el ballestrinque), T6 (la vuelta de escota) y T6b (los tres nudos de T6b): revisarlo.
- **Los números ABOK** por confirmar: el simple (46), el arnés de hombre (153), la silla de bombero (1100), el rizo (1402), el pescador (1414), el pescador doble (294), el constrictor (la sesión puso 1249 y la fuente dice 1188), el adujado (3089) y los amarres redondo y trípode, que quedaron sin número.
- **El paso de preparar del ocho** (abierto desde la tanda 1).
- **Si el visor anima los pasos en 3D** (`tasks/t/t24.md`).
- **Antes de T19** (`tasks/t/t19.md`): si los ahorcados del diagonal también van uno encima del otro, como los del cuadrado (hoy van uno por fuera del otro, y así lo dice su texto); qué pasa con `relajar()`, el reel del tensor ajustable, los dos errores que no fallan al usarlos y la falla con cuerda real de cada error de los 33.
- **D3 y D8, y D7** (`tasks/t/fase-6.md`).
- **Ramas que no se borran:** `claude/ahorcados` y `claude/t8-anillo-0fda7b`, en GitHub: sus commits 2e88d85 y 519c634 son las fichas del filtro 1 que nombran dos especificaciones.
- **Una limpieza opcional:** los worktrees de las sesiones archivadas (`main-ref` y `render-t22b`, en la carpeta temporal; los de `.claude/worktrees` no: la app los reusó el 29 nov para «más presencia», T21e y el viento), la carpeta vacía `.claude/worktrees/agent-a921c4dcccf93da88`, y en GitHub las ramas que ya están enteras en `main`: `claude/t21e-error-aplicacion-e7b22b`, `claude/competent-mestorf-950e81` y `claude/charming-engelbart-a77e97`. La rama remota `claude/amazing-sammet-1fc865` quedó con los commits de antes del rebase, con el mismo contenido que `main` (comprobado archivo por archivo). Las `poc/*` no están en `main`.
