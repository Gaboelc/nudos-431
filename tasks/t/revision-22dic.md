# La revisión del proyecto (22 dic)

Gabriel, 22 dic: «Quiero que revises todo el proyecto a profundidad, limpies todo lo que puedas limpiar, limpies y ordenes el git, y después de revisar todo eso, busques formas de optimizar el proyecto, desarrollar más rápido, renderizar más rápido, etc. Y por último quiero que busques mejoras esteticas, cosas que hagan subir la calidad de los vídeos finales».

La hizo la gestora, con dos auditorías de solo lectura (el código y la velocidad). Lo que dice «medido» sale de un registro o de una medida de ese día; lo demás es estimación.

## Qué falta

1. El sí de Gabriel a la lista de borrado (abajo).
2. La previa rápida de `prueba-atar`, con una previa al lado de la otra para Gabriel.
3. La prueba de aspecto: la mesa, el resaltado y la luz del campamento, con cuadros de Blender.
4. La ventana de limpieza del código del atado, cuando estén integradas las cuatro ramas y antes de atar T19.

## Lo hecho

- **Git:** 53 ramas locales ya enteras en `main`, borradas; quedan 65. Respaldo de todo en `D:/nudos/respaldo/git-antes-de-limpiar-22dic.bundle` (verificado), con la lista y sus commits al lado.
- **Código:** fuera `scripts/sellar_t8.py` y su lista (496 líneas, el sello ya se usó), `camara.Metas.de_camara` y `unir`, y dos reglas de `inicio.css`. Nadie los usaba, tampoco en las cuatro ramas vivas.
- **Finales de línea:** ocho archivos en LF y `eol=lf` en `.gitattributes`. Era la causa del aviso de cada commit.
- **Documentos:** `tasks/estado.md` de 79 a 8 KB (el viejo, en `tasks/historial/estado-hasta-21-dic.md`); seis tareas cerradas al historial; rutas y reglas vencidas de `docs/entorno.md`, `docs/comandos.md` y la skill de la gestora.
- **El tablero** contaba 0 pendientes de Gabriel: buscaba números y la fila va con viñetas. Arreglado.

## Lo que se puede borrar (se le pide a Gabriel)

- **Los cuadros de las previas de los tres pilotos:** 168 GB, `completo-previa` y `completo-previa-vertical` de as de guía, amarre cuadrado y eslinga de andamio, en `D:/nudos/cuadros`. Son unos 55.000 `.tif` y 38.000 `.png` sueltos, más sus carpetas `tarjetas` y `tramos`. Los 4K y los reels aprobados están aparte, en `D:/nudos/build/videos/<slug>/` (comprobado el 22 dic), y las copias del visor, en `videos/`. Su sello ya no coincide, así que tampoco sirven para dibujar más rápido.
- **Los de los otros 19 nudos:** 216 GB. Esperan a la decisión de la mesa: si cambia, dejan de servir; si no, ahorran parte de la previa siguiente.
- **Ramas de GitHub enteras en `main`:** 11 de las 15; las otras cuatro son de las sesiones vivas. No se tocan `claude/ahorcados` ni `claude/t8-anillo-0fda7b` (`tasks/gabriel.md`).
- **Worktrees sin dueño, limpios:** `wt-fds`, `wt-int` y `wt-int19` (de la gestora anterior) y `competent-yonath-4c7908`. En los tres primeros hay 139 archivos de `build/atar` (resultados de `prueba-atar` del 18 al 20 dic); en el cuarto, nada, y sus commits están en `main` con otro número (`git cherry`). El del scratchpad `055542394556` ya está vacío a medias.
- **Pruebas viejas,** a mirar por dentro antes: `escenas/trabajo` (17 GB), `librerias/parpadeo` y `cuadro-4k` (10), `t8-ref` y las `ref-*` y `referencia-*` (unos 4).
- **No se borran:** `escenas/descargas` (los Megascans que bajó Gabriel con su cuenta), `ia`, `sonidos`, `respaldo` ni `Worktrees/render-4k` (lo usa `render-4k.ps1`).

## Más rápido

| Qué | Lo medido | Lo que daría | Cuándo |
|---|---|---|---|
| La previa de `prueba-atar` con EEVEE y la escena armada una vez | Hoy, Cycles y la escena rehecha en cada cuadro (`render/blender/escena.py`, `vaciar` en `dibujar`): 2 a 4,6 s por cuadro; usa 15 de 28 hilos y la tarjeta casi quieta. El video, 0,28 | Unas 10 veces menos (la del español, de 52 min a unos 4). Destraba la fila de la tarjeta | Ya; guion nuevo, sin tocar `escena.py` |
| Guardar lo atado por paso | Cambiar un paso vuelve a atar el nudo entero. 125 commits desde el 5 dic tocaron ese código; en no-atan, 125 de 140 pasos no habían cambiado | Se ata solo el paso que cambia | Después de integrar |
| La huella del atado por nudo: `dos_cuerdas.py` aparte y las tablas por nudo en un archivo de datos | 37 de los 125 commits vencieron el atado de los nudos de una cuerda solo por `dos_cuerdas.py`; hay 23 tablas por nudo en `animar.py` | Un arreglo en un nudo no vence los otros 35 | Después de integrar |
| La suite | 38 min con 2 carriles; `test_suelo`, `test_largo_fijo` y `test_lugares` son el 47 % | Unos 20 min, con las mismas pruebas | `test_suelo`, ya; los otros, después de integrar |
| La espera de la tarjeta y la memoria | El candado no respeta el orden y la memoria se mira antes de esperar, no al entrar; dos corridas lo tuvieron 15 h sin aviso | Una sola orden del repositorio, con turno, avance y aviso | Con la previa rápida |

No conviene, porque ya se midió o se decidió: menos muestras, 30 fps, reescalar, los núcleos rápidos, un tercer Blender, NVENC ni partir archivos grandes antes de arreglar las huellas.

## Código que se limpia después de integrar, en un solo paso

Toca el cierre del atado, así que vence los 36 una vez: la animación vieja de T17 (`_animar_paso` y lo suyo, unas 270 líneas), `video.video_pasos` (unas 120), `practica.atar_en_el_mundo`, `utileria._anillo_colgado` y `tensor_en_arbol`, `cuerpos.fuerza_de` y seis constantes sueltas; las curvas repetidas de `adujado.py` y `refuerzo.py`; `lugares.py` partido por lugar, con la huella de cada escena solo sobre el suyo; y los comentarios históricos de las tablas. Se comprueba con `comparar` y con unos pocos nudos bit a bit.

## Mejoras para los videos

Miradas en los tres videos del visor, el 4K del as de guía y la previa de la cornamusa.

1. **La mesa se come el resaltado.** El naranja y la madera están en el mismo tono (croma y matiz casi iguales): diferencia de color 30, y 44 con la madera más gris (`D:/nudos/revision-22dic/maqueta-mesa.png`, hecha sobre la imagen). Ojo: los palos de los amarres y la tabla de la eslinga son grises a propósito, para no confundirse con la mesa (Gabriel, 28 nov), así que hay que probar los tres casos. Opciones para la prueba: la mesa de hoy, más gris, más oscura, o la de hoy con el naranja más vivo.
2. **«En la práctica» está muy oscura.** En la toma del toldo del as de guía, el 38 % del cuadro es casi negro, aun con el +0,75 del 30 nov. Aclarar la imagen ya dibujada la deja lechosa (`maqueta-bosque.png`): tiene que ser luz de relleno en la escena.
3. **La tarjeta del paso tapa la cuerda** en el paso 5 del as de guía y en la eslinga: la cámara debería dejarle su lugar.
4. **La cuerda se ve algo plástica de cerca.** Probar menos brillo y más pelusa, en un par a ciegas.
5. **El fondo del estudio** es un gris plano: un degradado suave. Es lo que menos cambia.

Todo esto conviene ahora: ningún 4K de los 33 está dibujado. Los pilotos se quedan como están, salvo que Gabriel quiera rehacerlos.
