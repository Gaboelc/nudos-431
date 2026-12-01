# La fila de Gabriel

Lo que espera de Gabriel, en orden: qué tiene que ver o hacer, dónde está y qué destraba. Lo edita solo la gestora. Con más de 5 pendientes en «Ahora», la gestora no abre sesiones nuevas y se lo dice.

## Ahora

1. **Más rápido, el motor y el render** (`tasks/t/velocidad.md`, con lo medido):
   - a) ¿Se programan de la 24 a la 27 con la 15 y la 16, en la sesión de T8? Recomendación: sí. El motor queda 2,3 veces más rápido (medido en dos pasos enteros), y la 24 y la 25 dan lo mismo bit a bit. La 27, solo si `comparar` da los 36 iguales. Entran después del 4K, como la 15 y la 16 («Sí, las seis», 30 nov).
   - b) ¿Se mide en la tarjeta qué cuesta cada ajuste de EEVEE en el estudio (la 28), antes del 4K? Recomendación: sí, 40 min. El estudio es el 70 % del 4K y sus ajustes nunca se midieron de a uno. Lo que cambie la imagen lo eliges a ciegas; reabre solo lo que elijas de «EEVEE a 32 muestras» (27 nov).
   - c) ¿De la 29 a la 33 (las previas y la cola), antes de los otros 33 nudos? Recomendación: sí. El 4K no cambia. No hay una decisión tuya sobre esto.
   - d) ¿En dos grupos? Primero T8 con la 16, la 24 y la 25, que no cambian ningún resultado y dejan sellar los pilotos (15 min); después la 15, la 26 y la 27, en otro commit. Recomendación: sí; si no, corregir un piloto después del 4K pide volver a atar (2 h 40). Cabe en «después de los pilotos en 4K y antes de los otros 33» (30 nov).
   - Destraba: qué entra con T8, y si la 28 tiene ventana antes del 4K.
2. **El poste de las escenas** (`D:\nudos\escenas\ver\escenas-poste-grande.jpg` y `escenas-poste.jpg`). Recomendación: el gris, un tono más oscuro. Al sol queda casi blanco, y en el árbol la estaca clara cae detrás de la cuerda. La medida dice que la lectura no cambia. No hay una decisión tuya sobre el tono; en los palos, «ningún café» (28 nov).
   - Destraba: cerrar las escenas en el código.

## Cuando estén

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
