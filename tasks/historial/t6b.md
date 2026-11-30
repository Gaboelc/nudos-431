# Historial: T6b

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
