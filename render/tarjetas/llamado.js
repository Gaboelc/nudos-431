/* El llamado al video completo, en el cierre del reel de los 33 (Gabriel, «La 1, la revisión», 4 dic): «¿QUEDÓ BIEN?» (en
   los amarres, «¿AGUANTA?») y «Video completo ↓», desde que empieza la escena del cierre hasta el final del reel («Que quede
   cuando empieza la ecena final»). Lo trae la tarjeta del cierre en `llamado`: [la pregunta, el botón].

   Va aparte de tarjetas.js y tarjetas.css para que la página y la huella de las tarjetas de un video sin llamado (los
   pilotos y los videos largos) sigan siendo las de antes, byte a byte, y no se vuelva a dibujar ningún 4K hecho:
   nudos/tarjetas.py lo agrega después de tarjetas.js solo si alguna tarjeta trae `llamado` (y siempre en la maqueta).
   Envuelve Tarjetas.montar: pone el llamado en la capa y lo pinta después de las tarjetas, con su misma entrada (el
   resorte) y una salida de 0,3 s. */
(function () {
  "use strict";
  const T = window.Tarjetas;
  const montar = T.montar;
  const SALIDA = 0.3;

  const limitar = (x) => Math.min(1, Math.max(0, x));
  const fuera = (x) => 1 - Math.pow(1 - limitar(x), 3);
  const dentro = (x) => Math.pow(limitar(x), 3);

  // Como momento() y poner() de tarjetas.js, que son suyas.
  function momento(t, desde, hasta) {
    if (t < desde || t > hasta) return null;
    const a = t - desde, b = hasta - t, s = b < SALIDA ? dentro(1 - b / SALIDA) : 0;
    return { e: T.resorte(a), s, o: fuera(a / 0.16) * (1 - s) };
  }

  function poner(el, m, desplazar = 30, escala = 0.04) {
    if (!m) { el.style.opacity = 0; el.style.visibility = "hidden"; return; }
    el.style.visibility = "visible";
    el.style.opacity = m.o.toFixed(3);
    const y = (1 - m.e) * desplazar + m.s * m.s * 28;
    const k = 1 - escala + escala * m.e - 0.02 * m.s;
    el.style.transform = `translate3d(0, ${y.toFixed(2)}px, 0) scale(${k.toFixed(4)})`;
  }

  function div(clase, texto) {
    const x = document.createElement("div");
    x.className = clase;
    if (texto !== undefined) x.textContent = texto;
    return x;
  }

  T.montar = function (escenario, datos, opciones) {
    const montado = montar(escenario, datos, opciones);
    const d = datos.tarjetas.find((x) => x.tipo === "cierre" && x.llamado);
    if (!d) return montado;
    const el = div("t llamado");
    el.append(div("pregunta", d.llamado[0]), div("ir vidrio", d.llamado[1]));
    escenario.querySelector(".capa").appendChild(el);
    const pintar = montado.pintar;
    montado.pintar = (t) => { pintar(t); poner(el, momento(t, d.desde, d.hasta)); };
    poner(el, null);
    return montado;
  };
})();
