# Los planos de «En la práctica» de los 33

## Objetivo

Que cada uno de los 33 nudos que no son pilotos tenga escritos sus planos de «En la práctica» en `planos.PLANOS` y `planos.REEL`, cada uno sobre su lugar aprobado: qué ideas empiezan en cada plano, qué mueve el motor y a qué velocidad, por qué tomas pasa la cámara y cuánto dura. Hoy van con un solo plano y toda su voz.

Gabriel (8 dic), a «¿Abro ya la sesión de los planos de T19?»: «Sí, ábrela». T19 esperaba a los lugares («Esperar», 3 dic), y los lugares se aprobaron y entraron a `main` el 8 dic (a9bc237). Lo que se busca: que el viernes 11 dic en la noche, cuando Gabriel se va el fin de semana, se puedan dejar corriendo las previas (960 × 540) de los nudos que ya atan. Esas previas son una prueba, no la corrida de T19, que va de una sola vez («No hay tandas», 23 nov). Lanzarlas se le pregunta aparte a Gabriel.

## Estado

Abierta el 8 dic. Sin empezar.

## Para la próxima sesión

1. Lee el diseño de los 33 en `tasks/t/practica.md`: «La regla para los 36» y las tres tandas («La primera tanda de los 33», «La segunda…», «La tercera…»). Cada tanda dice qué se ve en cada idea. En `tasks/t/t22c.md` («Diseño») y en `tasks/t/escenas.md` («Los lugares de T19» y lo que sigue) están los lugares y sus tomas. Mira cómo están hechos los planos de los pilotos en `nudos/planos.py`.
2. Agrupa los 33 por lugar y empieza por el lugar con más nudos que ya atan. Hoy atan sin fallas con `main` el amarre redondo y el trípode; en la rama del atado de los 33 (`claude/atado-33-b2f9cc`, sin integrar), también el tensor ajustable, el ocho, el simple, la ballestrinque, la media llave y dos cotes, la presilla de alondra, la liberación rápida y la margarita, y los pasos 2 y 3 del fugitivo y del ocho doble (8 dic). La mariposa y el puño de mono no atan. Pregúntale a la gestora cuáles van al día.
3. Escribe los planos de un lugar, con sus pruebas. Dibuja una hoja con un cuadro quieto de cada toma, en baja resolución y con la ventana de la tarjeta, y pídele a la gestora que se la muestre a Gabriel. Sigue con el lugar siguiente solo cuando Gabriel lo apruebe.

## Qué falta

- [ ] Los planos y el reel de cada uno de los 33, escritos y con sus pruebas, aprobados por Gabriel lugar por lugar.
- [ ] Una previa de prueba de un nudo que ya ate, para ver que el montaje toma sus planos.
- [ ] La suite entera, sola, con la ventana que dé la gestora, antes de integrar.

## Qué espera a Gabriel

- Los planos de cada lugar, con la hoja de sus tomas, de a un lugar.

## Archivos y órdenes

- `nudos/planos.py` (`PLANOS`, `REEL`, `TOMAS`, `horario`, `cuadros`), `nudos/lugares.py` y `render/blender/lugares.py` (los lugares aprobados).
- **No toques** `nudos/animar.py`: es del atado de los 33, que está en curso, y cambia la huella del atado. Tampoco `nudos/utileria.py`, que entra en la huella de «En la práctica»: cambiar una toma ahí vuelve a atar los pilotos. Los planos de los tres pilotos no cambian. Las especificaciones (`specs/<slug>.yaml`) no se tocan sin avisarle a la gestora.
- Si cambia una toma de la mesa, su cámara también va en `nudos/pasto.py` (`tests/test_pasto.py` lo dice).
- La máquina: una corrida pesada en el procesador y otra en la tarjeta a la vez. El atado de los 33 tiene hoy la ventana del procesador. Las ventanas las da la gestora. Todo lo que use la tarjeta corre dentro del candado de videos-scout: `"A:/Scouts/06 Identidad/Diseños Propios/Videos Scout/.venv/Scripts/python" -m videoscout con gpu -- <orden>`, con la carpeta de Videos Scout en `PYTHONPATH`, después del worktree.
- D1: nada que sostenga, suba o baje a una persona; en YouTube, ni «rescate» ni «escalada».
