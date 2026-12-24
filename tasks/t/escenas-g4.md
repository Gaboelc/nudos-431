# Grupo 4 de las escenas de «En la práctica»

Rama `claude/escenas-g4` (sale de `claude/escenas-33-sigue`). El plan: `D:/nudos/plan-25dic.md`. Guiones y salidas: `D:/nudos/escenas-g4/`.

## Estado (23 dic, 22:06, antes de reiniciar la computadora)

- **Rizo, `colchoneta-enrollada`: a medias.** `nudos/escenas33/colchoneta.py` tiene el atado enrollado en la colchoneta (`Rollo.a_mundo`, `vuelta`, `al_cerrar`; 442 nodos en todos los pasos) y la espuma que se abre con el motor (`empujar`). La corrida del motor nunca terminó: no se sabe todavía si las dos U se cierran.
- Falta: correr el motor y mirarlo; `escena(...)`; la línea en `ESCENAS`; `previa.LINEAS` y `objetos_previa`; las pruebas; la previa horizontal y vertical.
- Mariposa alpina, adujado, pescador doble y cabeza de turco: sin empezar.

## Cómo se sigue

- La corrida del motor, desde la raíz del worktree, con `PYTHONPATH="$(pwd -W)"`, `PYTHONUTF8=1` y `OMP_NUM_THREADS=2`:
  `python -u D:/nudos/escenas-g4/guiones/motor_rizo.py D:/nudos/escenas-g4/rizo-motor-1.pkl`
- La previa en líneas propia, con profundidad en los cruces: `D:/nudos/escenas-g4/guiones/lineas.py` (sin probar).

## Decisiones técnicas

- El rizo no usa el apretado de la ficha: ahí los firmes quedan sujetos lejos y el nudo se corre 7 d, y alrededor de la colchoneta la cuerda da una vuelta cerrada. Lo aprieta la colchoneta al abrirse, como dice la voz.
- La colchoneta no está en `nudos/lugares.py`: va en los datos de la escena. Falta su copia en el lugar para el dibujo final.
