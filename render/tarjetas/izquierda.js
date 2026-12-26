/* La etiqueta de «Cómo saber que quedó bien» a la izquierda de su ✓, donde a la derecha tapa lo que señala (el rizo, 26 dic).
   La trae la tarjeta en `izquierda`.

   Va aparte de tarjetas.js y tarjetas.css, como llamado.js y lado.js: nudos/tarjetas.py la agrega solo si alguna tarjeta la
   pide, y la página y la huella de las tarjetas de los demás videos siguen iguales, byte a byte. Envuelve Tarjetas.montar: la
   etiqueta entra desde la ✓, como las otras, hacia el otro lado. */
(function () {
  "use strict";
  const T = window.Tarjetas;
  const montar = T.montar;

  T.montar = function (escenario, datos, opciones) {
    const montado = montar(escenario, datos, opciones);
    const revisa = datos.tarjetas.filter((d) => d.tipo === "revisa");
    const suyas = [...escenario.querySelectorAll(".t-revisa")].filter((_, i) => revisa[i].izquierda);
    for (const el of suyas) el.classList.add("izquierda");
    const pintar = montado.pintar;
    montado.pintar = (t) => {
      pintar(t);
      for (const el of suyas) {
        const et = el.querySelector(".etiqueta");
        et.style.transform = et.style.transform.replace(/translateX\((-?[\d.]+)px\)/, (_, x) => `translateX(${-x}px)`);
      }
    };
    return montado;
  };
})();
