/* La tarjeta del paso ajustada a su texto y del lado libre, en los videos de los 33 (Gabriel, «B, al lado libre», 22 dic). El
   lado lo elige nudos/lado.py y viene en cada tarjeta, en `lado`: «izquierda» o «derecha».

   Va aparte de tarjetas.js y tarjetas.css, como llamado.js, para que la página y la huella de las tarjetas de los pilotos sigan
   siendo las de antes, byte a byte: nudos/tarjetas.py lo agrega solo si alguna tarjeta trae `lado`.
   Donde la cuerda la toca, trae también `baja` (los px que baja) o `arriba` (nudos/lado.arreglo). En el reel trae `chica`.
   Al partirse en dos renglones, el título se queda con todo su ancho máximo; aquí queda con el de su renglón más largo. */
(function () {
  "use strict";
  const T = window.Tarjetas;
  const montar = T.montar;

  T.montar = function (escenario, datos, opciones) {
    const montado = montar(escenario, datos, opciones);
    const pasos = datos.tarjetas.filter((d) => d.tipo === "paso" && d.lado);
    if (!pasos.length) return montado;
    const el = escenario.querySelector(".t-paso"), titulo = el.querySelector(".titulo");
    const anchos = new Map();

    function ancho(texto) {
      if (!anchos.has(texto)) {
        const antes = el.style.transform;
        el.style.transform = "none";
        titulo.style.width = "";
        const r = document.createRange();
        r.selectNodeContents(titulo);
        const xs = [...r.getClientRects()];
        anchos.set(texto, Math.ceil(Math.max(...xs.map((c) => c.right)) - Math.min(...xs.map((c) => c.left))) + 1);
        el.style.transform = antes;
      }
      return anchos.get(texto) + "px";
    }

    const pintar = montado.pintar;
    montado.pintar = (t) => {
      pintar(t);
      const p = pasos.find((d) => t >= d.desde && t <= d.hasta);
      if (!p) return;
      el.classList.toggle("izquierda", p.lado === "izquierda");
      el.classList.toggle("derecha", p.lado === "derecha");
      el.classList.toggle("arriba", !!p.arriba);
      el.classList.toggle("chica", !!p.chica);
      el.style.marginBottom = p.baja ? `${-p.baja}px` : "";
      titulo.style.width = ancho(p.titulo);
    };
    return montado;
  };
})();
