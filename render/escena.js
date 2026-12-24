/* Escena 3D de un nudo. La usan el visor del sitio y, desde T3, las imágenes de impresión.
   Unidades: diámetros de cuerda. La mesa es el plano z = 0 y la cámara mira hacia abajo.
   Este archivo corre desde el sitio construido: las rutas a three.js son las de recursos/. */
import * as THREE from "./vendor/three/three.module.min.js";
import { OrbitControls } from "./vendor/three/OrbitControls.js";

export const VISTAS = {
  arriba: { polar: 0.001, az: 0 },
  "3d": { polar: 0.68, az: -0.32 },
  // Desde el otro lado de la mesa: el nudo terminado sobre un anfitrión, por detrás.
  detras: { polar: 0.68, az: Math.PI - 0.32 },
};

const RADIO = 0.5;        // la cuerda mide un diámetro
const REMATE = 0.8;       // largo del remate en el chicote
const ALTO = 1.6;         // alto mínimo que se considera al encuadrar: una cuerda sobre otra
const MARGEN = 1.0;       // margen alrededor de la cuerda al encuadrar
// La flecha que rodea una cuerda (formato v2.2), en diámetros: su radio, el largo de su punta, cuánto se abre a lo
// largo de la cuerda (sin eso, la cámara de los pasos la ve casi de canto) y cuánto sube en la imagen, para no
// tapar lo que pasa delante de la cuerda. Y de dónde a dónde va, en grados: 0 es el lado de donde sale, 90
// arriba, 180 el lado al que va y 270 abajo.
const FLECHA_RADIO = 4.6, FLECHA_PUNTA = 1.35, FLECHA_ABRE = 1.3, FLECHA_SUBE = 3.3;
const FLECHA_DESDE = -45, FLECHA_HASTA = 278;
// Donde se busca el nombre de un firme si junto a él no hay lugar: a qué distancias de la cuerda, cada cuánto
// a lo largo de ella y hasta dónde, en diámetros.
// Los nombres que se estorban (colocarNombres, `estorba`): hasta dónde llega el extremo que nombra cada uno (d), cuánto
// tiene que separarse la línea de otro de la punta del chicote y cuánto se puede tapar de una cuerda ajena (radios).
const EXTREMO = 12, LEJOS_DE_PUNTA = 1.5, TAPA_AJENA = 0.5, LEJOS_DEL_FIRME = 0.6;
const OTROS_RADIOS = [2.8, 4.5, 6.5, 8.5, 10.5, 12.5], OTRO_PASO = 2.5, OTRO_MAX = 30;
// Colores de cuerda (los de nudos/spec.py COLORES): claro, medio y oscuro de la trenza, y el
// hilo trazador. En gris, la crema queda clara, el ámbar del resaltado medio y el azul oscuro.
const COLORES = {
  azul: [[118, 156, 238], [42, 88, 200], [12, 30, 86], [196, 36, 44]],
  crema: [[255, 250, 238], [236, 225, 198], [138, 124, 96], [196, 36, 44]],
};
const AMBAR = [[255, 214, 140], [222, 140, 34], [92, 46, 6], [150, 30, 30]];

// Mejoras del render (T7b), elegidas por Gabriel con la página de prueba impresa. Las pide
// quien crea la escena (el visor y nudos/imprimir.py); sin ellas, la escena de antes de T7b.
const SOMBRA_MESA = 0.26, SOMBRA_MESA_SUAVE = 0.17;   // cuánto oscurece la sombra a la mesa
const SOMBRA_BORDE = 0.45;  // con sombras suaves, ancho del degradé del borde, en diámetros
const CONTACTO_ALCANCE = 1.0;   // hasta dónde llega la sombra de contacto, en diámetros
const CONTACTO_FUERZA = 0.6;    // cuánto oscurece, donde una cuerda toca a otra
const CONTACTO_MUESTREO = 0.25;  // cada cuánto se muestrea el eje que oscurece, en diámetros

/* Trenza de 16 hilos, 2 sobre 2. Un mosaico es una vuelta completa de cada hilo (π·d de largo). */
function texturasTrenza(renderer, top, mid, low, tracer) {
  const S = 512;
  const col = document.createElement("canvas"); col.width = col.height = S;
  const hgt = document.createElement("canvas"); hgt.width = hgt.height = S;
  const ci = col.getContext("2d").createImageData(S, S);
  const hi = hgt.getContext("2d").createImageData(S, S);
  const c = ci.data, h = hi.data;
  const T = top.map((v) => v / 255), M = mid.map((v) => v / 255), L = low.map((v) => v / 255), R = tracer.map((v) => v / 255);
  for (let py = 0; py < S; py++) {
    const v = (py + 0.5) / S;
    for (let px = 0; px < S; px++) {
      const u = (px + 0.5) / S;
      const pa = 8 * v + 8 * u, pb = 8 * v - 8 * u;
      const i = Math.floor(pa), j = Math.floor(pb);
      const fa = pa - i, fb = pb - j;
      const m = (((i + j) % 4) + 4) % 4;
      const isA = m < 2;
      const across = isA ? fa : fb;
      const along = isA ? (m + fb) / 2 : (m - 2 + fa) / 2;
      const prof = Math.sqrt(Math.max(0, 1 - (2 * across - 1) ** 2));
      const ends = Math.pow(Math.sin(Math.PI * along), 0.55);
      const yarn = 0.9 + 0.1 * Math.cos(across * Math.PI * 12);
      const k = prof * (0.3 + 0.7 * ends);
      let base = M, hiC = T;
      const tr = isA && ((i % 8) + 8) % 8 === 0 && Math.abs(across - 0.5) < 0.2 && ((Math.floor(j / 4) % 2) + 2) % 2 === 0;
      if (tr) { base = R; hiC = R.map((x) => Math.min(1, x * 1.25)); }
      const kk = k * yarn;
      const t1 = Math.min(1, kk / 0.55), t2 = Math.max(0, (kk - 0.55) / 0.45);
      const o = (py * S + px) * 4;
      for (let ch = 0; ch < 3; ch++) {
        const a = L[ch] + (base[ch] - L[ch]) * t1;
        c[o + ch] = Math.round(255 * (a + (hiC[ch] - a) * t2 * 0.6));
      }
      c[o + 3] = 255;
      const hv = Math.round(255 * Math.min(1, kk));
      h[o] = h[o + 1] = h[o + 2] = hv; h[o + 3] = 255;
    }
  }
  col.getContext("2d").putImageData(ci, 0, 0);
  hgt.getContext("2d").putImageData(hi, 0, 0);
  const mk = (cv, srgb) => {
    const t = new THREE.CanvasTexture(cv);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    if (srgb) t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = renderer.capabilities.getMaxAnisotropy();
    return t;
  };
  return { map: mk(col, true), bump: mk(hgt, false) };
}

function texturaRemate() {
  const cv = document.createElement("canvas"); cv.width = 64; cv.height = 8;
  const g = cv.getContext("2d");
  for (let x = 0; x < 64; x++) {
    const k = 0.5 + 0.5 * Math.cos((x / 64) * Math.PI * 2 * 4);
    const r = Math.round(70 + 60 * k), gg = Math.round(14 + 12 * k), b = Math.round(16 + 12 * k);
    g.fillStyle = `rgb(${r},${gg},${b})`; g.fillRect(x, 0, 1, 8);
  }
  const t = new THREE.CanvasTexture(cv);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/* Sombra de contacto: oscurece cada cuerda donde otra la toca o pasa muy cerca, y donde la
   toca un palo, como la luz que no llega entre dos cuerdas apretadas. Se calcula desde la
   geometría, vértice por vértice, y va como color de vértice: sale igual cada vez y no
   depende de la luz. «tubos»: { geo, n, T, L, radio, RS }. «palos»: segmentos de eje con
   su radio, { a: [x,y,z], b: [x,y,z], radio }.

   Para que un celular lo calcule rápido al cambiar de paso: el eje que oscurece se toma
   cada CONTACTO_MUESTREO diámetros, y para cada anillo del tubo se juntan primero los
   tramos y los palos que pueden alcanzarlo; solo con esos se mira cada vértice del anillo. */
function sombraDeContacto(tubos, palos) {
  const A = CONTACTO_ALCANCE;
  const rmax = Math.max(...tubos.map((t) => t.radio));
  // Un tramo alcanza un anillo solo si sus ejes están a menos de esto: con celdas de ese
  // lado, basta mirar la celda del anillo y sus vecinas.
  const CELDA = 2 * rmax + A;
  const celda = (v) => Math.floor(v / CELDA) + 512;
  const clave = (i, j, k) => (i * 1024 + j) * 1024 + k;
  // El centro de cada anillo de cada tubo.
  const centros = tubos.map((t) => {
    const P = t.geo.attributes.position.array, c = new Float64Array((t.T + 1) * 3);
    for (let i = 0; i <= t.T; i++) {
      let x = 0, y = 0, z = 0;
      for (let j = 0; j < t.RS; j++) {
        const o = (i * (t.RS + 1) + j) * 3;
        x += P[o]; y += P[o + 1]; z += P[o + 2];
      }
      c[3 * i] = x / t.RS; c[3 * i + 1] = y / t.RS; c[3 * i + 2] = z / t.RS;
    }
    return c;
  });
  // Las muestras del eje que oscurece, en una rejilla.
  const mx = [], my = [], mz = [], mr = [], mn = [], ms = [];
  const rejilla = new Map();
  tubos.forEach((t, a) => {
    const c = centros[a], paso = Math.max(1, Math.round(CONTACTO_MUESTREO / (t.L / t.T)));
    for (let i = 0; i <= t.T; i += paso) {
      const m = mx.length;
      mx.push(c[3 * i]); my.push(c[3 * i + 1]); mz.push(c[3 * i + 2]);
      mr.push(t.radio); mn.push(t.n); ms.push((i / t.T) * t.L);
      const k = clave(celda(c[3 * i]), celda(c[3 * i + 1]), celda(c[3 * i + 2]));
      if (!rejilla.has(k)) rejilla.set(k, []);
      rejilla.get(k).push(m);
    }
  });
  const cerca = [], palosCerca = [];
  tubos.forEach((t, a) => {
    const P = t.geo.attributes.position.array, N = t.geo.attributes.normal.array, c = centros[a];
    const colores = new Float32Array(P.length);
    // Un tramo no se oscurece con su propio eje cercano, solo con lo que está más allá.
    const ventana = 6 * t.radio;
    for (let i = 0; i <= t.T; i++) {
      const cx = c[3 * i], cy = c[3 * i + 1], cz = c[3 * i + 2], s = (i / t.T) * t.L;
      cerca.length = 0;
      const ci = celda(cx), cj = celda(cy), ck = celda(cz);
      for (let x = ci - 1; x <= ci + 1; x++) for (let y = cj - 1; y <= cj + 1; y++) for (let z = ck - 1; z <= ck + 1; z++) {
        const lista = rejilla.get(clave(x, y, z));
        if (!lista) continue;
        for (const m of lista) {
          if (mn[m] === t.n && Math.abs(ms[m] - s) < ventana) continue;
          const dx = mx[m] - cx, dy = my[m] - cy, dz = mz[m] - cz, l = t.radio + mr[m] + A;
          if (dx * dx + dy * dy + dz * dz < l * l) cerca.push(m);
        }
      }
      palosCerca.length = 0;
      for (const p of palos) {
        const [dx, dy, dz] = alEje(p, cx, cy, cz), l = t.radio + p.radio + A;
        if (dx * dx + dy * dy + dz * dz < l * l) palosCerca.push(p);
      }
      for (let j = 0; j <= t.RS; j++) {
        const o = (i * (t.RS + 1) + j) * 3;
        let occ = 0;
        if (cerca.length || palosCerca.length) {
          const px = P[o], py = P[o + 1], pz = P[o + 2], nx = N[o], ny = N[o + 1], nz = N[o + 2];
          for (const m of cerca) {
            const dx = mx[m] - px, dy = my[m] - py, dz = mz[m] - pz, l = mr[m] + A;
            const d2 = dx * dx + dy * dy + dz * dz;
            if (d2 >= l * l || d2 < 1e-18) continue;
            const d = Math.sqrt(d2), f = (dx * nx + dy * ny + dz * nz) / d;
            if (f <= 0) continue;
            const k = Math.min(1, f) * (1 - Math.max(d - mr[m], 0) / A);
            if (k > occ) occ = k;
          }
          for (const p of palosCerca) {
            const [dx, dy, dz] = alEje(p, px, py, pz), l = p.radio + A;
            const d2 = dx * dx + dy * dy + dz * dz;
            if (d2 >= l * l || d2 < 1e-18) continue;
            const d = Math.sqrt(d2), f = (dx * nx + dy * ny + dz * nz) / d;
            if (f <= 0) continue;
            const k = Math.min(1, f) * (1 - Math.max(d - p.radio, 0) / A);
            if (k > occ) occ = k;
          }
        }
        colores[o] = colores[o + 1] = colores[o + 2] = 1 - CONTACTO_FUERZA * occ;
      }
    }
    t.geo.setAttribute("color", new THREE.BufferAttribute(colores, 3));
  });
}

/* Del punto al punto más cercano del eje de un palo. */
function alEje(p, x, y, z) {
  const ux = p.b[0] - p.a[0], uy = p.b[1] - p.a[1], uz = p.b[2] - p.a[2];
  const w = Math.min(1, Math.max(0, ((x - p.a[0]) * ux + (y - p.a[1]) * uy + (z - p.a[2]) * uz) / (ux * ux + uy * uy + uz * uz)));
  return [p.a[0] + w * ux - x, p.a[1] + w * uy - y, p.a[2] + w * uz - z];
}

function puntos(cuerda) {
  const pts = [];
  for (let k = 0; k < cuerda.p.length; k += 3) pts.push(new THREE.Vector3(cuerda.p[k], cuerda.p[k + 1], cuerda.p[k + 2]));
  return pts;
}

/* Las cuerdas de un paso, cada una con sus puntos («p»), su tramo resaltado («hl», o dos, uno tras otro), su
   grosor, su color, la clave del nombre que va junto a su firme y si lleva el nombre
   «Chicote». Un nudo de una sola cuerda trae los puntos en el paso: es una cuerda azul de
   grosor 1, con «Firme» y «Chicote». En un nudo de plantilla, el paso puede decir qué
   nombres lleva («nombres») y la cuerda lleva remate en los dos extremos («dos_remates»).
   Un nudo en medio de la cuerda («dos_firmes») termina en otro firme y no en un chicote:
   «claveFin» es la clave del nombre que va junto a ese otro firme. */
function cuerdasDe(modelo, paso) {
  if (!modelo.cuerdas) {
    const dos = !!modelo.dos_firmes;
    return [{ p: paso.p, hl: paso.hl, grosor: 1, color: "azul", clave: "firme", chicote: !dos,
              claveFin: dos ? "otro-firme" : null, nombres: paso.nombres,
              remateInicio: !!modelo.dos_remates || !!paso.parado }];
  }
  return modelo.cuerdas.map((c, k) => ({
    p: paso.cuerdas[k].p, hl: paso.cuerdas[k].hl, grosor: c.grosor, color: c.color,
    clave: `cuerda-${c.nombre}`, chicote: k === paso.chicote,
  }));
}

/* Los nombres que puede llevar la escena, en el orden en que se colocan: con una cuerda,
   «Firme» y «Chicote»; con varias, el de cada cuerda junto a su firme y «Chicote» en la que
   se mueve. En un nudo en medio de la cuerda, «Firme» en los dos extremos. Las páginas
   crean una etiqueta para cada uno. */
export function nombresDe(modelo) {
  if (!modelo.cuerdas && modelo.dos_firmes) {
    return [{ clave: "firme", texto: "Firme" }, { clave: "otro-firme", texto: "Firme" }];
  }
  const firmes = modelo.cuerdas
    ? modelo.cuerdas.map((c) => ({ clave: `cuerda-${c.nombre}`, texto: c.etiqueta }))
    : [{ clave: "firme", texto: "Firme" }];
  return [...firmes, { clave: "chicote", texto: "Chicote" }];
}

/* Las marcas de los pasos (formato v2.2): un número en cada vuelta («numeros») y la flecha que rodea una
   cuerda («flecha»). Van encima de la imagen, como los nombres, en `caja` (.tags, con su svg.lineas). La
   escena dice dónde va cada una (`poner`) y mide un número para buscarle lugar (`medida`). Si ningún paso
   lleva marcas, no se crea nada y devuelve null. */
export function crearMarcas(caja, modelo) {
  const cuantos = Math.max(0, ...modelo.pasos.map((p) => (p.numeros || []).length));
  const conFlecha = modelo.pasos.some((p) => p.flecha);
  if (!cuantos && !conFlecha) return null;
  const svg = caja.querySelector(".lineas");
  const trazo = (clase) => {
    const el = document.createElementNS("http://www.w3.org/2000/svg", "path");
    el.setAttribute("class", clase); el.setAttribute("visibility", "hidden");
    svg.append(el);
    return el;
  };
  // El borde claro va debajo de toda la flecha: se distingue también donde pasa sobre una cuerda oscura.
  const flecha = conFlecha ? { borde: trazo("flecha borde"), detras: trazo("flecha detras"),
    delante: trazo("flecha"), punta: trazo("flecha punta") } : null;
  const numeros = Array.from({ length: cuantos }, () => {
    const el = document.createElement("span");
    el.className = "numero"; el.hidden = true;
    caja.append(el);
    return el;
  });
  let ver = true;
  return {
    ver(si) { ver = si; },
    medida() {
      const el = numeros[0];
      if (!el) return { w: 0, h: 0 };
      const oculto = el.hidden;
      if (oculto) { el.style.visibility = "hidden"; el.hidden = false; }
      const m = { w: el.offsetWidth, h: el.offsetHeight };
      if (oculto) { el.hidden = true; el.style.visibility = ""; }
      return m;
    },
    poner(m) {
      numeros.forEach((el, k) => {
        const n = ver && m ? m.numeros[k] : null;
        el.hidden = !n || !n.visible;
        if (el.hidden) return;
        el.textContent = n.texto;
        el.classList.toggle("nuevo", n.nuevo);
        el.style.transform = `translate(${n.x}px, ${n.y}px) translate(-50%, -50%)`;
      });
      if (!flecha) return;
      const f = ver && m ? m.flecha : null;
      const d = (lineas) => lineas.map((l) => "M" + l.map((p) => `${p.x} ${p.y}`).join("L")).join("");
      for (const el of Object.values(flecha)) el.setAttribute("visibility", f ? "visible" : "hidden");
      if (!f) return;
      flecha.delante.setAttribute("d", d(f.delante));
      flecha.detras.setAttribute("d", d(f.detras));
      flecha.punta.setAttribute("d", d([f.punta]) + "Z");
      flecha.borde.setAttribute("d", d([...f.delante, ...f.detras]) + d([f.punta]) + "Z");
    },
  };
}

/* La caja que se encuadra: la parte de la cuerda que queda dentro del encuadre de la
   especificación, en todos los pasos, con un margen. Sin encuadre, toda la cuerda. Con «encuadra»
   (nudos/girado.py), la de esos pasos en lugar de los que se dibujan. El paso del anillo, «parado»
   (nudos/anillo.py), se encuadra entero y aparte de los demás. */
const deEncuadre = (modelo, parado) => (modelo.encuadra || modelo.pasos).filter((s) => !!s.parado === parado);
function cajaDeEncuadre(modelo, parado) {
  const e = parado ? null : modelo.encuadre;
  let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
  for (const s of deEncuadre(modelo, parado)) {
    for (const c of cuerdasDe(modelo, s)) {
      for (let k = 0; k < c.p.length; k += 3) {
        const x = c.p[k], y = c.p[k + 1];
        if (e && (x < e.x[0] || x > e.x[1] || y < e.y[0] || y > e.y[1])) continue;
        x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);
      }
    }
  }
  return { x0: x0 - MARGEN, x1: x1 + MARGEN, y0: y0 - MARGEN, y1: y1 + MARGEN };
}

/* El alto que se encuadra. Con una cuerda y sin anfitrión es ALTO, una cuerda sobre otra.
   Con un anfitrión o con varias cuerdas (una gruesa sube más), el de la cuerda dentro de
   la caja y el del anfitrión. */
function altoDeEncuadre(modelo, B, parado) {
  const a = modelo.anfitrion;
  // El puño de mono no tiene anfitrión, pero es alto y se ata en dos dedos: se encuadra entero.
  const dedos = modelo.pasos.filter((s) => s.dedos).map((s) => s.dedos);
  const puno = !a && modelo.dos_remates;
  if (!a && !modelo.cuerdas && !puno && !parado) return ALTO;
  let alto = ALTO;
  for (const s of deEncuadre(modelo, parado)) {
    for (const c of cuerdasDe(modelo, s)) {
      const r = RADIO * c.grosor;
      for (let k = 0; k < c.p.length; k += 3) {
        const x = c.p[k], y = c.p[k + 1];
        if (x >= B.x0 && x <= B.x1 && y >= B.y0 && y <= B.y1) alto = Math.max(alto, c.p[k + 2] + r);
      }
    }
  }
  if (a && (a.tipo === "poste" || a.tipo === "palos" || a.tipo === "cabo" || a.tipo === "cornamusa")) alto = Math.max(alto, a.z + a.radio);
  if (a && a.tipo === "cruz") alto = Math.max(alto, Math.max(a.z_abajo, a.z_arriba) + a.radio);
  if (a && a.tipo === "destorcedor") alto = Math.max(alto, a.alto);
  if (a && a.tipo === "tablon") alto = Math.max(alto, a.z + a.grueso / 2);
  for (const d of dedos) alto = Math.max(alto, d.alto);
  return alto;
}

/* «reservado»: rectángulos en px del contenedor ({ x0, y0, x1, y1 }) donde no van los
   nombres, por ejemplo el número del paso que la ficha impresa pone encima de la imagen.
   «mejoras» (T7b): «contacto», la sombra de contacto; «sombrasSuaves», sombras más claras y
   de borde blando. */
/* Marca un material con su papel, para exportar la escena a Blender. */
function rol(material, nombre) {
  material.userData.rol = nombre;
  return material;
}

export function crearEscena(contenedor, modelo, { interactiva = true, movimientoReducido = false, alRenderizar = null, medidasNombres = null, reservado = [], mejoras = {}, fisico = null, marcas = null } = {}) {
  // Si el navegador no tiene WebGL, esto lanza una excepción y quien llama muestra el aviso.
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: !interactiva });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  // La luz y la cuerda no se mueven al girar la cámara: el mapa de sombras se dibuja solo
  // al cambiar de paso (mostrarPaso), y no en cada cuadro.
  renderer.shadowMap.autoUpdate = false;
  contenedor.prepend(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, 1, 0.5, 500);
  camera.up.set(0, 0, 1);
  // T24: el visor con material físico, entorno, AgX y postprocesado (sitio/fisico.js). Sin él,
  // la escena de siempre, que es la de las imágenes de impresión.
  if (fisico) fisico.preparar(renderer, scene, camera);

  // El encuadre que está puesto: el de los pasos sobre la mesa o el del anillo, «parado». Cambia al
  // mostrar un paso del otro tipo (encuadrar).
  let parado = modelo.pasos.every((s) => s.parado);
  const B = cajaDeEncuadre(modelo, parado);
  const cx = (B.x0 + B.x1) / 2, cy = (B.y0 + B.y1) / 2;
  const esquinasDe = (caja, alto) => [caja.x0, caja.x1].flatMap((x) => [caja.y0, caja.y1].flatMap((y) =>
    [0, alto].map((z) => new THREE.Vector3(x, y, z))));
  const esquinas = esquinasDe(B, altoDeEncuadre(modelo, B, parado));
  // La estaca es alta: no sube toda la caja, como el destorcedor, sino que se encuadra su tapa,
  // para que se vea entera sin achicar el nudo.
  const est = modelo.anfitrion;
  if (est && est.tipo === "estaca") {
    for (const x of [-est.radio, est.radio]) for (const y of [-est.radio, est.radio]) esquinas.push(new THREE.Vector3(x, y, est.alto));
  }
  // El barril, igual: se encuadra su tapa.
  if (est && est.tipo === "barril") {
    for (const x of [-est.radio, est.radio]) for (const y of [-est.radio, est.radio]) esquinas.push(new THREE.Vector3(x, y, est.base + est.alto));
  }
  const centroFit = new THREE.Vector3(cx, cy, 0.5);
  // Donde la cuerda entra al encuadre se pone el nombre «Firme».
  const e = modelo.encuadre;
  const interior = e ? { x0: e.x[0] + 1, x1: e.x[1] - 1, y0: e.y[0] + 1, y1: e.y[1] - 1 }
    : { x0: B.x0 + 2, x1: B.x1 - 2, y0: B.y0 + 2, y1: B.y1 - 2 };
  // El anillo se ve entero: «Firme» va en su extremo.
  const dentro = (p) => parado || (p.x >= interior.x0 && p.x <= interior.x1 && p.y >= interior.y0 && p.y <= interior.y1);
  const encuadres = new Map([[parado, [...esquinas]]]);
  function encuadrar(otro) {
    if (!encuadres.has(otro)) {
      const caja = cajaDeEncuadre(modelo, otro);
      encuadres.set(otro, esquinasDe(caja, altoDeEncuadre(modelo, caja, otro)));
    }
    parado = otro;
    esquinas.splice(0, esquinas.length, ...encuadres.get(otro));
  }

  // Luces
  scene.add(new THREE.HemisphereLight(0xf4f7ff, 0x8a8f99, fisico ? fisico.luz.cielo : 1.5));
  const sol = new THREE.DirectionalLight(0xffffff, fisico ? fisico.luz.sol : 2.4);
  sol.position.set(cx - 10, cy + 12, 26);
  sol.target.position.set(cx, cy, 0);
  sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048);
  const ext = Math.max(B.x1 - B.x0, B.y1 - B.y0) / 2 + 10;
  Object.assign(sol.shadow.camera, { left: -ext, right: ext, top: ext, bottom: -ext, near: 1, far: 90 });
  sol.shadow.camera.updateProjectionMatrix();
  sol.shadow.bias = -0.0003;
  sol.shadow.normalBias = 0.02;
  if (mejoras.sombrasSuaves) {
    // Mapa de sombras de varianza, difuminado: el borde de cada sombra es un degradé de
    // SOMBRA_BORDE de ancho, sea cual sea el tamaño del nudo. En el visor el mapa es más
    // chico, para que un celular lo difumine rápido al cambiar de paso; difuminado, se ve igual.
    const lado = interactiva ? 1024 : 2048;
    renderer.shadowMap.type = THREE.VSMShadowMap;
    sol.shadow.mapSize.set(lado, lado);
    sol.shadow.radius = SOMBRA_BORDE / ((2 * ext) / lado);
    sol.shadow.blurSamples = 25;
  }
  scene.add(sol, sol.target);
  const relleno = new THREE.DirectionalLight(0xdfe8ff, fisico ? fisico.luz.relleno : 0.6);
  relleno.position.set(cx + 14, cy - 16, 10);
  scene.add(relleno);

  const matSombra = new THREE.ShadowMaterial({ opacity: mejoras.sombrasSuaves ? SOMBRA_MESA_SUAVE : SOMBRA_MESA });
  const mesa = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), matSombra);
  mesa.receiveShadow = true;
  mesa.userData.mesa = true;
  scene.add(mesa);

  // El anfitrión (nudos/anfitrion.py), de madera: un poste horizontal a lo largo de x, la
  // cruz de los amarres o los palos paralelos, centrados en x = 0. El cilindro de
  // three.js va a lo largo de y. El destorcedor, de metal, y la estaca van más abajo.
  const a = modelo.anfitrion;
  const madera = () => rol(new THREE.MeshStandardMaterial({ color: 0xc8a27a, roughness: 0.62, metalness: 0 }), "madera");
  // «giro», en radianes, es lo que un palo a lo largo de x gira alrededor de la vertical (nudos/girado.py).
  const palo = (largo, x, y, z, aLoLargoDeX, giro = 0) => {
    const geo = new THREE.CylinderGeometry(a.radio, a.radio, largo, 64, 1, false);
    const mat = madera();
    const m = new THREE.Mesh(geo, mat);
    if (aLoLargoDeX) m.rotation.z = Math.PI / 2 + giro;
    m.position.set(x, y, z);
    m.castShadow = true; m.receiveShadow = true;
    scene.add(m);
    // El eje, para la sombra de contacto.
    const h = largo / 2, hx = h * Math.cos(giro), hy = h * Math.sin(giro);
    ejesPalos.push(aLoLargoDeX ? { a: [x - hx, y - hy, z], b: [x + hx, y + hy, z], radio: a.radio }
      : { a: [x, y - h, z], b: [x, y + h, z], radio: a.radio });
  };
  const ejesPalos = [];
  if (a && a.tipo === "poste") palo(a.hasta - a.desde, (a.desde + a.hasta) / 2, a.y, a.z, true);
  // La cruz: el palo de abajo va a lo largo de y y el de arriba a lo largo de x, cruzados en
  // x = y = 0, con los ejes a las alturas «z_abajo» y «z_arriba». En el amarre volteado
  // (el nudo terminado por detrás), el de abajo queda encima.
  if (a && a.tipo === "cruz") {
    palo(a.largo, 0, 0, a.z_abajo, false);
    palo(a.largo, 0, 0, a.z_arriba, true);
  }
  // Los palos paralelos del amarre redondo y el trípode: acostados a lo largo de x, uno junto
  // al otro, con los ejes en las «y» y a la altura «z».
  if (a && a.tipo === "palos") a.y.forEach((y, k) => {
    const g = (a.giros || [])[k] || { angulo: 0, x: 0, y: 0 };
    palo(a.largo, g.x, y + g.y, a.z, true, g.angulo);
  });
  // El cabo del refuerzo de cabo: es un sólido, pero se dibuja como una cuerda gruesa, crema
  // y con la misma trenza que las cuerdas, a lo largo de x desde -largo hasta la punta
  // cortada en x = 0, con el eje a la altura «z». Los dos cortes son discos del tono oscuro
  // de la trenza, para que se vea que es la punta de una cuerda.
  if (a && a.tipo === "cabo") {
    const curva = new THREE.LineCurve3(new THREE.Vector3(-a.largo, 0, a.z), new THREE.Vector3(0, 0, a.z));
    const geo = new THREE.TubeGeometry(curva, 8, a.radio, 96, false);
    // Sin el hilo de color: a ese grosor se vería como una raya.
    const [cl, cm, co] = COLORES.crema;
    const tr = texturasTrenza(renderer, cl, cm, co, cm);
    const rep = a.largo / (Math.PI * 2 * a.radio);
    tr.map.repeat.set(rep, 1); tr.bump.repeat.set(rep, 1);
    const mat = rol(new THREE.MeshStandardMaterial({ map: tr.map, bumpMap: tr.bump, bumpScale: 2.2, roughness: 0.8, metalness: 0 }), "cabo");
    const cabo = new THREE.Mesh(geo, mat);
    cabo.castShadow = true; cabo.receiveShadow = true;
    scene.add(cabo);
    const corte = rol(new THREE.MeshStandardMaterial({ color: new THREE.Color(...COLORES.crema[1].map((v) => v / 255)).convertSRGBToLinear(),
      roughness: 0.95, metalness: 0 }), "corte");
    for (const [x, giro] of [[0, Math.PI / 2], [-a.largo, -Math.PI / 2]]) {
      const tapa = new THREE.Mesh(new THREE.CircleGeometry(a.radio, 96), corte);
      tapa.rotation.y = giro;
      tapa.position.set(x, 0, a.z);
      tapa.castShadow = true; tapa.receiveShadow = true;
      scene.add(tapa);
    }
    ejesPalos.push({ a: [-a.largo, 0, a.z], b: [0, 0, a.z], radio: a.radio });
  }
  // El tablón de la eslinga de andamio: una tabla de madera a lo largo de x, de «desde» a
  // «hasta», con el corte de «ancho» × «grueso» centrado en «y» y a la altura «z» y los
  // cantos apenas redondeados, con radio «canto». El corte se dibuja en el plano de la forma y se
  // extruye a lo largo de su z, que se lleva a x.
  if (a && a.tipo === "tablon") {
    const ay = a.ancho / 2 - a.canto, az = a.grueso / 2 - a.canto, c = a.canto;
    const forma = new THREE.Shape();
    forma.moveTo(-ay, -az - c);
    forma.lineTo(ay, -az - c);
    forma.absarc(ay, -az, c, -Math.PI / 2, 0, false);
    forma.lineTo(ay + c, az);
    forma.absarc(ay, az, c, 0, Math.PI / 2, false);
    forma.lineTo(-ay, az + c);
    forma.absarc(-ay, az, c, Math.PI / 2, Math.PI, false);
    forma.lineTo(-ay - c, -az);
    forma.absarc(-ay, -az, c, Math.PI, 1.5 * Math.PI, false);
    const geo = new THREE.ExtrudeGeometry(forma, { depth: a.hasta - a.desde, bevelEnabled: false, curveSegments: 12 });
    geo.applyMatrix4(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 0, 1), new THREE.Vector3(1, 0, 0)));
    // Las dos testas (el grupo 0 de ExtrudeGeometry) van más oscuras, como la madera cortada
    // a través de la veta: así se lee como una tabla y no como un palo.
    const testa = rol(new THREE.MeshStandardMaterial({ color: 0x9c7650, roughness: 0.85, metalness: 0 }), "testa");
    const m = new THREE.Mesh(geo, [testa, madera()]);
    m.position.set(a.desde, a.y, a.z);
    m.castShadow = true; m.receiveShadow = true;
    scene.add(m);
    // Para la sombra de contacto, el eje con el radio de la mitad del grueso: es la distancia
    // de la cara de abajo, sobre la que va la cuerda, a su centro.
    ejesPalos.push({ a: [a.desde, a.y, a.z], b: [a.hasta, a.y, a.z], radio: a.grueso / 2 });
  }
  // La cornamusa de la vuelta de cornamusa, de metal como el destorcedor: los cuernos, una
  // barra de «radio» a lo largo de x, de «largo» de punta a punta, con las puntas redondas y
  // el eje a la altura «z», y el pie, un bloque de «pie» de largo y del ancho de la barra, con
  // las puntas redondas vistas desde arriba, que va de la mesa a la barra.
  if (a && a.tipo === "cornamusa") {
    const metal = rol(new THREE.MeshStandardMaterial({ color: 0xaab0b8, roughness: 0.38, metalness: 0.55 }), "metal");
    const barra = new THREE.Mesh(new THREE.CapsuleGeometry(a.radio, a.largo - 2 * a.radio, 16, 48), metal);
    barra.rotation.z = Math.PI / 2;
    barra.position.set(0, 0, a.z);
    const recto = a.pie / 2 - a.radio;
    const forma = new THREE.Shape();
    forma.moveTo(-recto, -a.radio);
    forma.lineTo(recto, -a.radio);
    forma.absarc(recto, 0, a.radio, -Math.PI / 2, Math.PI / 2, false);
    forma.lineTo(-recto, a.radio);
    forma.absarc(-recto, 0, a.radio, Math.PI / 2, 1.5 * Math.PI, false);
    const pie = new THREE.Mesh(new THREE.ExtrudeGeometry(forma, { depth: a.z, bevelEnabled: false, curveSegments: 16 }), metal);
    for (const m of [barra, pie]) {
      m.castShadow = true; m.receiveShadow = true;
      scene.add(m);
    }
    const h = a.largo / 2 - a.radio;
    ejesPalos.push({ a: [-h, 0, a.z], b: [h, 0, a.z], radio: a.radio });
  }
  // El barril de la eslinga de barril, con forma de cubeta de plástico: amarilla, con la tapa
  // crema. Roja, en gris, se oscurecía tanto como la cuerda azul. «perfil» es su superficie,
  // del centro de la base al de la tapa, como [distancia al eje, altura] (nudos/anfitrion.py,
  // Barril), y se gira alrededor del eje: la LatheGeometry gira alrededor de y, que se lleva a
  // z. Desde la altura «tapa» hacia arriba es la tapa.
  if (a && a.tipo === "barril") {
    const cuerpo = [], tapa = [];
    for (let k = 0; k < a.perfil.length; k++) {
      const [r, z] = a.perfil[k];
      if (z < a.tapa) cuerpo.push(new THREE.Vector2(r, z));
      else {
        if (!tapa.length && k > 0) {
          // El corte exacto, para que el cuerpo y la tapa no dejen rendija.
          const [r0, z0] = a.perfil[k - 1];
          const p = new THREE.Vector2(r0 + ((a.tapa - z0) / (z - z0)) * (r - r0), a.tapa);
          cuerpo.push(p.clone());
          tapa.push(p);
        }
        tapa.push(new THREE.Vector2(r, z));
      }
    }
    const plastico = (color) => rol(new THREE.MeshStandardMaterial({ color, roughness: 0.42, metalness: 0 }), "plastico");
    for (const [perfil, color] of [[cuerpo, 0xf7d64a], [tapa, 0xf2ecdc]]) {
      const m = new THREE.Mesh(new THREE.LatheGeometry(perfil, 96), plastico(color));
      m.rotation.x = Math.PI / 2;
      m.castShadow = true; m.receiveShadow = true;
      scene.add(m);
    }
    ejesPalos.push({ a: [0, 0, a.base], b: [0, 0, a.base + a.alto], radio: a.radio });
  }
  // El destorcedor del nudo aguja y la estaca del tensor ajustable: un cilindro parado sobre
  // la mesa en x = y = 0, de la mesa hasta «alto». El destorcedor es corto y gris acero, para
  // no confundirlo con la madera; la estaca es de madera, como los palos.
  if (a && (a.tipo === "destorcedor" || a.tipo === "estaca")) {
    const geo = new THREE.CylinderGeometry(a.radio, a.radio, a.alto, 64, 1, false);
    const mat = a.tipo === "estaca" ? madera() : rol(new THREE.MeshStandardMaterial({ color: 0xaab0b8, roughness: 0.38,
      metalness: 0.55 }), "metal");
    const m = new THREE.Mesh(geo, mat);
    m.rotation.x = Math.PI / 2;
    m.position.set(0, 0, a.alto / 2);
    m.castShadow = true; m.receiveShadow = true;
    scene.add(m);
    ejesPalos.push({ a: [0, 0, 0], b: [0, 0, a.alto], radio: a.radio });
  }

  // Materiales de cada cuerda: su color, ámbar para lo que se mueve en el paso y el remate
  // del chicote. Cada cuerda tiene los suyos, porque la trenza se repite según su largo.
  const cuerdas = modelo.cuerdas || [{ grosor: 1, color: "azul" }];
  const grosorMax = Math.max(...cuerdas.map((c) => c.grosor));
  // Con la sombra de contacto, la trenza se multiplica por el color de cada vértice.
  const vertexColors = !!mejoras.contacto;
  const materiales = cuerdas.map((c) => {
    const color = texturasTrenza(renderer, ...COLORES[c.color]);
    const ambar = texturasTrenza(renderer, ...AMBAR);
    const trenza = (t, cols) => (fisico ? fisico.materialCuerda(t, cols, { vertexColors })
      : new THREE.MeshStandardMaterial({ map: t.map, bumpMap: t.bump, bumpScale: 2.2, roughness: 0.78, metalness: 0, vertexColors }));
    const base = rol(trenza(color, COLORES[c.color]), "cuerda");
    base.userData.color = c.color;
    const matAmbar = trenza(ambar, AMBAR);
    const remate = new THREE.MeshStandardMaterial({ map: texturaRemate(), roughness: 0.6, metalness: 0 });
    return { base, ambar: matAmbar, remate, mats: [base, matAmbar, remate] };
  });
  const matPunta = rol(new THREE.MeshStandardMaterial({ color: 0x1b1517, roughness: 0.45, metalness: 0 }), "punta");
  const geoTapa = new THREE.SphereGeometry(RADIO, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2);
  // La tapa del comienzo usa el material de la cuerda: con la sombra de contacto, sin oscurecer.
  if (vertexColors) geoTapa.setAttribute("color", new THREE.BufferAttribute(new Float32Array(geoTapa.attributes.position.count * 3).fill(1), 3));

  let controls = null;
  if (interactiva) {
    controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.09;
    controls.minDistance = 7;
    controls.maxDistance = 160;
    controls.maxPolarAngle = Math.PI * 0.46;
    controls.target.copy(centroFit);
  }

  const construidos = new Map();
  let activo = null;
  let vistaActual = "3d";
  let anim = null;
  let movidoPorUsuario = false;
  let pendiente = true;
  const pedirCuadro = () => { pendiente = true; };
  if (controls) {
    controls.addEventListener("change", pedirCuadro);
    controls.addEventListener("start", () => { movidoPorUsuario = true; anim = null; });
  }

  // Nombres: el de cada cuerda («Firme» con una sola) junto a donde entra al encuadre y
  // «Chicote» junto al extremo de la que se mueve. En un nudo en medio de la cuerda, el otro
  // firme lleva «Firme» junto a donde sale del encuadre o, si no sale, junto a su final.
  // Aquí solo se preparan los lugares posibles, de cerca hacia afuera. Cuál se usa se decide
  // en pantalla (colocarNombres), porque depende del tamaño del nombre y de la cámara.
  const plano = (v) => { v.setZ(0); return v.lengthSq() > 1e-12 ? v.normalize() : v.set(1, 0, 0); };
  const giro = (v, g) => {
    const a = (g * Math.PI) / 180;
    return new THREE.Vector3(v.x * Math.cos(a) - v.y * Math.sin(a), v.x * Math.sin(a) + v.y * Math.cos(a), 0);
  };
  const alrededor = (p, dir, radios, angulos) => radios.flatMap((r) => angulos.map((g) => {
    const c = p.clone().addScaledVector(giro(dir, g), r);
    c.z = p.z + 0.6;
    return c;
  }));

  // Los dedos en que se ata el puño de mono, en los pasos que los tienen: dos cilindros
  // parados sobre la mesa, color piel y con la punta redonda.
  const matDedo = rol(new THREE.MeshStandardMaterial({ color: 0xe2b896, roughness: 0.7, metalness: 0 }), "dedo");
  function dedos(d, grupo) {
    const ejes = [];
    for (const x of d.x) {
      const largo = d.alto - d.radio;
      const cil = new THREE.Mesh(new THREE.CylinderGeometry(d.radio, d.radio, largo, 48, 1, true), matDedo);
      cil.rotation.x = Math.PI / 2;
      cil.position.set(x, d.y, largo / 2);
      const punta = new THREE.Mesh(new THREE.SphereGeometry(d.radio, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2), matDedo);
      punta.rotation.x = Math.PI / 2;
      punta.position.set(x, d.y, largo);
      for (const m of [cil, punta]) { m.castShadow = true; m.receiveShadow = true; grupo.add(m); }
      ejes.push({ a: [x, d.y, 0], b: [x, d.y, largo], radio: d.radio });
    }
    return ejes;
  }

  function construirPaso(paso) {
    const grupo = new THREE.Group();
    const tubos = [], todos = [], nombres = {}, geos = [], ejes = [];
    const ejesDedos = paso.dedos ? dedos(paso.dedos, grupo) : [];
    let chicote = null;
    cuerdasDe(modelo, paso).forEach((c, n) => {
      const pts = puntos(c);
      let L = 0;
      const s = [0];   // lo andado por la cuerda hasta cada punto
      for (let k = 1; k < pts.length; k++) s.push(L += pts[k].distanceTo(pts[k - 1]));
      ejes.push({ desde: todos.length, s, grosor: c.grosor });
      const curva = new THREE.CatmullRomCurve3(pts, false, "centripetal");
      curva.arcLengthDivisions = Math.max(200, pts.length * 4);
      const T = Math.ceil(L / 0.08);
      const RS = 20;
      const geo = new THREE.TubeGeometry(curva, T, RADIO * c.grosor, RS, false);
      const porSegmento = RS * 6;
      // El remate va en el chicote, al final; con «remateInicio», también al comienzo.
      const w = Math.max(1, Math.round(((L - REMATE * c.grosor) / L) * T));
      const w0 = c.remateInicio ? Math.min(w, Math.round(((REMATE * c.grosor) / L) * T)) : 0;
      // Los tramos del tubo: [desde, hasta, material], con 0 la cuerda, 1 lo resaltado y 2 el remate.
      const cortes = [w0, ...(c.hl || []).map((v) => Math.max(w0, Math.min(w, Math.round(v * T)))), w];
      const tramos = [[0, w0, 2], ...cortes.slice(1).map((s, k) => [cortes[k], s, k % 2]), [w, T, 2]]
        .filter(([s0, s1]) => s1 > s0);
      geo.clearGroups();
      tramos.forEach(([s0, s1, m]) => geo.addGroup(s0 * porSegmento, (s1 - s0) * porSegmento, m));
      const tubo = new THREE.Mesh(geo, materiales[n].mats);
      tubo.castShadow = true; tubo.receiveShadow = true;
      // Para el render de las fichas en Blender (exportar): el eje del tubo y sus tramos.
      tubo.userData.tubo = { curva, T, radio: RADIO * c.grosor, grosor: c.grosor, color: c.color, L, tramos };
      grupo.add(tubo);
      geos.push({ geo, n, T, L, radio: RADIO * c.grosor, RS });
      const tapa = (t, mat) => {
        const p = curva.getPointAt(t);
        const tan = curva.getTangentAt(t).normalize();
        if (t === 0) tan.negate();
        const m = new THREE.Mesh(geoTapa, mat);
        m.position.copy(p);
        m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), tan);
        m.scale.set(c.grosor, 0.3 * c.grosor, c.grosor);
        m.castShadow = true;
        return m;
      };
      grupo.add(tapa(0, c.remateInicio ? matPunta : materiales[n].base), tapa(1, matPunta));
      tubos.push({ malla: tubo, n, L, grosor: c.grosor });
      todos.push(...pts);
      const lleva = (clave) => !c.nombres || c.nombres.includes(clave);
      // El firme: el primer punto dentro del encuadre, con la cuerda que sigue hacia el nudo. Si
      // cerca de ahí no hay lugar libre, el nombre se busca más lejos de ese punto, después más
      // afuera a lo largo del firme (`afuera`, hacia la punta de la cuerda) y por último hacia
      // adentro, cada OTRO_PASO diámetros: en el prusik, el firme del cordino entra al encuadre
      // junto al nudo y su nombre lo tapaba (Gabriel, 21 dic: «la etiqueta estorba»).
      const firmeEn = (k, siguiente, afuera) => {
        const t = plano(siguiente.clone().sub(pts[k]));
        const candidatos = alrededor(pts[k], t, [1.9, 2.8, 3.8, 5.0], [90, -90, 135, -135, 45, -45]);
        // Cada lugar lleva su punto de la cuerda, para que la línea hasta el nombre sea corta.
        const otros = (i, dir) => {
          for (const c of alrededor(pts[i], dir, OTROS_RADIOS, [90, -90, 45, -45, 135, -135])) {
            candidatos.push(Object.assign(c, { ancla: pts[i].clone(), i }));
          }
        };
        otros(k, t);
        for (const hacia of [afuera, -afuera]) {
          let andado = 0, meta = OTRO_PASO;
          for (let i = k + hacia; i >= 0 && i < pts.length && meta <= OTRO_MAX; i += hacia) {
            andado += pts[i].distanceTo(pts[i - hacia]);
            if (andado < meta) continue;
            otros(i, plano(pts[i - hacia].clone().sub(pts[i])));
            meta += OTRO_PASO;
          }
        }
        const f = { punto: pts[k].clone(), firme: pts[k].clone(), candidatos, cuerda: n, i: k };
        f.etiqueta = f.candidatos[0];
        return f;
      };
      let k = 0;
      while (k < pts.length - 2 && !dentro(pts[k])) k++;
      if (lleva(c.clave)) nombres[c.clave] = firmeEn(k, pts[k + 1], -1);
      if (c.claveFin && lleva(c.claveFin)) {
        // El otro firme se busca igual, desde el final de la cuerda hacia atrás.
        let j = pts.length - 1;
        while (j > 1 && !dentro(pts[j])) j--;
        nombres[c.claveFin] = firmeEn(j, pts[j - 1], 1);
      }
      if (c.chicote && lleva("chicote")) {
        const fin = curva.getPointAt(1), tanFin = plano(curva.getTangentAt(1));
        chicote = { punto: fin.clone(), candidatos: alrededor(fin, tanFin, [2.2, 3.2, 4.4, 5.6, 7.0], [0, 45, -45, 90, -90, 135, -135, 180]) };
        chicote.etiqueta = chicote.candidatos[0];
        // Los que se suman si los nombres se estorban: más ángulos y más lejos.
        Object.assign(chicote, { cuerda: n, i: pts.length - 1,
          mas: alrededor(fin, tanFin, [2.2, 3.2, 4.4, 5.6, 7.0, 8.5, 10.5, 12.5], Array.from({ length: 24 }, (_, g) => 15 * g)) });
      }
    });
    if (chicote) nombres.chicote = chicote;
    if (vertexColors) sombraDeContacto(geos, ejesDedos.length ? ejesPalos.concat(ejesDedos) : ejesPalos);
    const numeros = (paso.numeros || []).map((x) => {
      const punto = new THREE.Vector3(...x.p);
      return { texto: x.texto, nuevo: x.nuevo, punto, lugar: punto.clone() };
    });
    return { grupo, tubos, pts: todos, ejes, nombres, marcas: { numeros, flecha: paso.flecha || null } };
  }

  function mostrarPaso(n) {
    const paso = modelo.pasos[n - 1];
    const cambia = !!paso.parado !== parado;
    if (cambia) encuadrar(!!paso.parado);
    if (!construidos.has(n)) construidos.set(n, construirPaso(paso));
    const c = construidos.get(n);
    if (activo) scene.remove(activo.grupo);
    activo = c;
    scene.add(c.grupo);
    renderer.shadowMap.needsUpdate = true;
    // La trenza se repite una vez cada π diámetros de esa cuerda.
    for (const t of c.tubos) {
      const m = materiales[t.n];
      const rep = t.L / (Math.PI * t.grosor);
      for (const mm of [m.base, m.ambar]) {
        mm.map.repeat.set(rep, 1); mm.bumpMap.repeat.set(rep, 1);
        if (mm.anisotropyMap) mm.anisotropyMap.repeat.set(rep, 1);
      }
      m.remate.map.repeat.set(t.L / (0.5 * t.grosor), 1);
    }
    colocarNombres();
    if (cambia) vista(vistaActual);   // el anillo se encuadra aparte
    pedirCuadro();
  }

  function resaltar(si) {
    for (const m of materiales) m.mats[1] = si ? m.ambar : m.base;
    construidos.forEach((c) => { for (const t of c.tubos) t.malla.material = materiales[t.n].mats; });
    pedirCuadro();
  }

  function opacidadSombra(a) {
    matSombra.opacity = a;
    pedirCuadro();
  }

  /* Encuadre: se ajusta con la proyección real de la cámara para que el lado cercano no se corte. */
  const tmp = new THREE.Vector3();
  function pose(polar, az) {
    const cam = camera.clone();
    cam.updateProjectionMatrix();
    const t = centroFit.clone();
    let dist = 60;
    const right = new THREE.Vector3(), up = new THREE.Vector3(), fwd = new THREE.Vector3();
    const colocar = () => {
      cam.position.set(t.x + dist * Math.sin(polar) * Math.sin(az), t.y - dist * Math.sin(polar) * Math.cos(az), t.z + dist * Math.cos(polar));
      cam.lookAt(t);
      cam.updateMatrixWorld();
    };
    for (let it = 0; it < 8; it++) {
      colocar();
      let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
      for (const c of esquinas) {
        tmp.copy(c).project(cam);
        x0 = Math.min(x0, tmp.x); x1 = Math.max(x1, tmp.x); y0 = Math.min(y0, tmp.y); y1 = Math.max(y1, tmp.y);
      }
      const hh = dist * Math.tan((cam.fov * Math.PI) / 360), hw = hh * cam.aspect;
      cam.matrixWorld.extractBasis(right, up, fwd);
      t.addScaledVector(right, ((x0 + x1) / 2) * hw).addScaledVector(up, ((y0 + y1) / 2) * hh);
      dist *= Math.max((x1 - x0) / 2, (y1 - y0) / 2) / 0.94;
    }
    colocar();
    return { pos: cam.position.clone(), target: t.clone() };
  }

  function vista(nombre, instantanea = false) {
    vistaActual = nombre;
    movidoPorUsuario = false;
    const V = VISTAS[nombre];
    const p = pose(V.polar, V.az);
    if (instantanea || movimientoReducido || !controls) {
      camera.position.copy(p.pos);
      camera.lookAt(p.target);
      if (controls) { controls.target.copy(p.target); controls.update(); }
      anim = null;
      colocarNombres();
      pedirCuadro();
      return;
    }
    anim = { t0: performance.now(), dur: 650, p0: camera.position.clone(), p1: p.pos, q0: controls.target.clone(), q1: p.target };
  }

  function proyectar(p) {
    tmp.copy(p).project(camera);
    const w = contenedor.clientWidth, h = contenedor.clientHeight;
    const visible = tmp.z <= 1 && Math.abs(tmp.x) <= 1.05 && Math.abs(tmp.y) <= 1.05;
    return { x: ((tmp.x + 1) / 2) * w, y: ((1 - tmp.y) / 2) * h, visible };
  }

  /* Para cada nombre: el punto de la cuerda que nombra y dónde va la etiqueta. */
  function anclas() {
    return activo ? activo.nombres : null;
  }

  /* La flecha del paso, en el mundo: una vuelta alrededor de la cuerda, abierta a lo largo de ella y subida
     en la imagen. Sale de abajo, sube por el lado contrario al que va, pasa por encima, baja por detrás y
     vuelve por debajo. */
  function vueltaDeFlecha(f) {
    const lado = new THREE.Vector3(f.lado[0], f.lado[1], 0), eje = new THREE.Vector3(f.lado[1], -f.lado[0], 0);
    const c = new THREE.Vector3(...f.p)
      .addScaledVector(new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 1), FLECHA_SUBE);
    const pts = [];
    for (let g = FLECHA_DESDE; g <= FLECHA_HASTA; g += 3) {
      const a = (g * Math.PI) / 180;
      const q = c.clone().addScaledVector(lado, -FLECHA_RADIO * Math.cos(a));
      q.z += FLECHA_RADIO * Math.sin(a);
      pts.push(q.addScaledVector(eje, FLECHA_ABRE * Math.cos(a - Math.PI / 4)));
    }
    return { c, pts };
  }

  /* La flecha en pantalla: lo que queda de este lado de la cuerda («delante», continuo), lo que pasa por
     detrás («detras», a trazos) y la punta. */
  function flechaEnPantalla(f) {
    const { c, pts } = vueltaDeFlecha(f);
    const ve = pts.map((p) => p.clone().sub(c).dot(camera.position.clone().sub(p)) > 0);
    const s = pts.map((p) => proyectar(p));
    const lineas = { delante: [], detras: [] };
    let actual = null;
    for (let k = 1; k < s.length; k++) {
      const cual = ve[k - 1] && ve[k] ? "delante" : "detras";
      if (!actual || actual.cual !== cual) { actual = { cual, l: [s[k - 1]] }; lineas[cual].push(actual.l); }
      actual.l.push(s[k]);
    }
    const fin = s[s.length - 1], antes = s[s.length - 4];
    const d = Math.hypot(fin.x - antes.x, fin.y - antes.y) || 1;
    const ux = (fin.x - antes.x) / d, uy = (fin.y - antes.y) / d;
    const L = FLECHA_PUNTA * pxPorDiametro();
    const punta = [{ x: fin.x + ux * L, y: fin.y + uy * L }, { x: fin.x - uy * L * 0.5, y: fin.y + ux * L * 0.5 },
      { x: fin.x + uy * L * 0.5, y: fin.y - ux * L * 0.5 }];
    return { ...lineas, punta };
  }

  function pxPorDiametro() {
    const derecha = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 0);
    const a = proyectar(centroFit), b = proyectar(centroFit.clone().add(derecha));
    return Math.hypot(b.x - a.x, b.y - a.y);
  }

  /* Dónde va cada número del paso: el lugar libre más cercano a su vuelta, y primero hacia arriba de la
     imagen. Se guarda en el mundo, para que siga a su vuelta al girar la cámara. */
  function colocarNumeros(numeros, obstaculos, r, puestos, w, h, enReservado) {
    const m = marcas.medida();
    if (!m.w) return;
    const hw = m.w / 2 + 2, hh = m.h / 2 + 2, u = pxPorDiametro();
    const derecha = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 0);
    const arriba = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 1);
    const lugares = [];
    for (let d = 1.2; d <= 8; d += 0.4) for (let g = 0; g <= 180; g += 15) for (const lado of g % 180 ? [1, -1] : [1]) {
      const a = (g * lado * Math.PI) / 180;
      lugares.push({ x: d * Math.sin(a), y: d * Math.cos(a), costo: d + g / 40 });
    }
    lugares.sort((a, b) => a.costo - b.costo);
    for (const n of numeros) {
      const q0 = proyectar(n.punto);
      let mejor = null, mejorD = -Infinity;
      for (const l of lugares) {
        const q = { x: q0.x + l.x * u, y: q0.y - l.y * u };
        if (q.x - hw < 0 || q.x + hw > w || q.y - hh < 0 || q.y + hh > h || enReservado(q, hw, hh)) continue;
        let d = Infinity;
        for (const o of puestos) {
          const dx = Math.max(Math.abs(o.x - q.x) - hw - o.hw, 0), dy = Math.max(Math.abs(o.y - q.y) - hh - o.hh, 0);
          d = Math.min(d, Math.hypot(dx, dy) - 2);
        }
        for (const p of obstaculos) {
          if (d < mejorD) break;
          const dx = Math.max(Math.abs(p.x - q.x) - hw, 0), dy = Math.max(Math.abs(p.y - q.y) - hh, 0);
          d = Math.min(d, Math.hypot(dx, dy) - (p.r ?? r));
        }
        if (d > mejorD) { mejor = { l, q }; mejorD = d; }
        if (d >= 0) break;
      }
      if (!mejor) continue;
      n.lugar = n.punto.clone().addScaledVector(derecha, mejor.l.x).addScaledVector(arriba, mejor.l.y);
      puestos.push({ x: mejor.q.x, y: mejor.q.y, hw, hh, marca: true });
    }
  }

  function ponerMarcas() {
    if (!activo) return;
    const { numeros, flecha } = activo.marcas;
    marcas.poner({
      numeros: numeros.map((n) => ({ texto: n.texto, nuevo: n.nuevo, ...proyectar(n.lugar) })),
      flecha: flecha ? flechaEnPantalla(flecha) : null,
    });
  }

  /* Elige en pantalla dónde va cada nombre: el primer lugar, de cerca hacia afuera, donde la
     etiqueta entra completa en el escenario, fuera de las zonas reservadas, sin tapar ningún
     tramo. Si no hay ninguno, el menos tapado. Se recalcula cuando la cámara se queda quieta, no mientras se mueve, para
     que los nombres no salten. «medidasNombres» devuelve el tamaño de cada etiqueta en px.
     Cada nombre se pone sin saber dónde irán los siguientes. Si al final alguno estorba a otro, buscan lugar
     juntos (`colocarJuntos`); si ninguno estorba, se quedan donde estaban. */
  function colocarNombres() {
    if (!activo || !medidasNombres) return;
    const medidas = medidasNombres();
    const w = contenedor.clientWidth, h = contenedor.clientHeight;
    if (!w || !h) return;
    camera.updateMatrixWorld();
    const pantalla = (v) => {
      tmp.copy(v).project(camera);
      return { x: ((tmp.x + 1) / 2) * w, y: ((1 - tmp.y) / 2) * h, z: tmp.z };
    };
    const eje = activo.pts.map(pantalla), P = eje.filter((p) => p.z <= 1);
    const derecha = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 0);
    const a = pantalla(centroFit), b = pantalla(centroFit.clone().addScaledVector(derecha, RADIO * grosorMax));
    const r = Math.hypot(b.x - a.x, b.y - a.y);   // radio de la cuerda más gruesa en px
    const puestos = [];   // etiquetas ya colocadas: tampoco se pueden tapar entre sí
    if (marcas) {
      // La flecha y los números van primero: están pegados a su vuelta. Los nombres los esquivan.
      const { numeros, flecha } = activo.marcas;
      if (flecha) P.push(...vueltaDeFlecha(flecha).pts.map((p) => ({ ...pantalla(p), r: 0.35 * r })));
      const reservada = (q, hw, hh) => reservado.some((z) => q.x + hw > z.x0 && q.x - hw < z.x1 && q.y + hh > z.y0 && q.y - hh < z.y1);
      colocarNumeros(numeros, P, r, puestos, w, h, reservada);
    }
    for (const [clave, nom] of Object.entries(activo.nombres)) {
      const m = medidas[clave];
      if (!m || !m.w) continue;
      const hw = m.w / 2 + 3, hh = m.h / 2 + 3;
      // Como el borde del escenario, una zona reservada no se tapa nunca, ni como último recurso.
      const enReservado = (q) => reservado.some((z) => q.x + hw > z.x0 && q.x - hw < z.x1 && q.y + hh > z.y0 && q.y - hh < z.y1);
      let mejor = null, mejorD = -Infinity, mejorQ = null;
      for (const c of nom.candidatos) {
        const q = pantalla(c);
        if (q.z > 1 || q.x - hw < 0 || q.x + hw > w || q.y - hh < 0 || q.y + hh > h || enReservado(q)) continue;
        let d = Infinity;
        for (const o of puestos) {
          const dx = Math.max(Math.abs(o.x - q.x) - hw - o.hw, 0), dy = Math.max(Math.abs(o.y - q.y) - hh - o.hh, 0);
          d = Math.min(d, Math.hypot(dx, dy) - 2);
        }
        for (const p of P) {
          if (d < mejorD) break;   // ya no puede ganar
          const dx = Math.max(Math.abs(p.x - q.x) - hw, 0), dy = Math.max(Math.abs(p.y - q.y) - hh, 0);
          d = Math.min(d, Math.hypot(dx, dy) - (p.r ?? r));
        }
        if (d >= 0) { mejor = c; mejorQ = q; break; }
        if (d > mejorD) { mejor = c; mejorD = d; mejorQ = q; }
      }
      nom.etiqueta = mejor || nom.candidatos[0];
      if (nom.firme) nom.punto = (nom.etiqueta.ancla || nom.firme).clone();
      if (mejorQ) puestos.push({ x: mejorQ.x, y: mejorQ.y, hw, hh });
    }
    colocarJuntos({ medidas, pantalla, eje, P, r, w, h, marcas: puestos.filter((o) => o.marca) });
    pedirCuadro();
  }

  /* Si dos nombres se estorban, un lugar para todos a la vez: el chicote primero, porque su punta no se mueve, y
     después los firmes, que pueden nombrar su cuerda más afuera. Cada uno prefiere la línea más corta que no pase por
     encima de otra cuerda. Si no hay manera, se quedan como estaban. */
  function colocarJuntos({ medidas, pantalla, eje, P, r, w, h, marcas }) {
    const noms = Object.entries(activo.nombres).filter(([clave]) => medidas[clave] && medidas[clave].w)
      .map(([clave, nom]) => ({ clave, nom, hw: medidas[clave].w / 2, hh: medidas[clave].h / 2 }));
    if (noms.length < 2) return;
    const puesto = (t, c) => {
      const q = pantalla(c);
      return { ...t, c, x: q.x, y: q.y, z: q.z, a: pantalla(c.ancla || t.nom.firme || t.nom.punto), i: c.i ?? t.nom.i };
    };
    const fuera = (p, o) => Math.hypot(Math.max(Math.abs(p.x - o.x) - o.hw, 0), Math.max(Math.abs(p.y - o.y) - o.hh, 0));
    const alSegmento = (p, a, b) => {
      const dx = b.x - a.x, dy = b.y - a.y, t = Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / (dx * dx + dy * dy || 1)));
      return Math.hypot(a.x + t * dx - p.x, a.y + t * dy - p.y);
    };
    const lado = (a, b, c) => Math.sign((b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x));
    const cruzan = (a, b, c, d) => lado(a, b, c) * lado(a, b, d) < 0 && lado(c, d, a) * lado(c, d, b) < 0;
    const pasaPor = (a, b, o, x) => {   // si la línea de a a b pasa por la caja de o, con x px de más
      const X = o.hw + x, Y = o.hh + x, e = [[-X, -Y], [X, -Y], [X, Y], [-X, Y]].map(([u, v]) => ({ x: o.x + u, y: o.y + v }));
      return [a, b].some((p) => Math.abs(p.x - o.x) < X && Math.abs(p.y - o.y) < Y) || e.some((p, k) => cruzan(a, b, p, e[(k + 1) % 4]));
    };
    // Si la caja de A tapa el extremo que nombra B: la cuerda a EXTREMO d o menos de su punto, o de donde entra al
    // encuadre, y más cerca de él que del de A.
    const tapaExtremo = (A, B, cuanto) => {
      const { desde, s, grosor } = activo.ejes[B.nom.cuerda], radio = (r * grosor) / grosorMax, suya = A.nom.cuerda === B.nom.cuerda;
      for (let k = 0; k < s.length; k++) {
        const db = Math.min(Math.abs(s[k] - s[B.i]), Math.abs(s[k] - s[B.nom.i]));
        if (db <= EXTREMO && !(suya && Math.abs(s[k] - s[A.i]) <= db) && fuera(eje[desde + k], A) < radio * (1 - cuanto)) return true;
      }
      return false;
    };
    // Con holgura (al buscar) se pide un poco más que sin ella (al mirar si algo estorba).
    const estorba = (A, B, holgura) => {
      const x = holgura ? 5 : 0;
      if (Math.abs(A.x - B.x) < A.hw + B.hw + x && Math.abs(A.y - B.y) < A.hh + B.hh + x) return true;
      if (pasaPor(A.a, A, B, x) || pasaPor(B.a, B, A, x) || cruzan(A.a, A, B.a, B)) return true;
      const lejos = LEJOS_DE_PUNTA * (holgura ? 2 : 1) * r;
      if ((B.clave === "chicote" && alSegmento(B.a, A.a, A) < lejos) || (A.clave === "chicote" && alSegmento(A.a, B.a, B) < lejos)) return true;
      const cuanto = holgura ? 0 : TAPA_AJENA;
      return tapaExtremo(A, B, cuanto) || tapaExtremo(B, A, cuanto);
    };
    const hoy = noms.map((t) => puesto(t, t.nom.etiqueta));
    if (!hoy.some((A, i) => hoy.some((B, j) => j < i && estorba(A, B, false)))) return;

    const u = r / (RADIO * grosorMax), punta = hoy.find((o) => o.clave === "chicote");
    const lugares = (t) => [...t.nom.candidatos, ...(t.nom.mas || [])].map((c) => {
      const o = puesto(t, c), x = o.hw + 3, y = o.hh + 3;
      if (o.z > 1 || o.x - x < 0 || o.x + x > w || o.y - y < 0 || o.y + y > h) return null;
      if (reservado.some((z) => o.x + x > z.x0 && o.x - x < z.x1 && o.y + y > z.y0 && o.y - y < z.y1)) return null;
      if (marcas.some((m) => Math.abs(m.x - o.x) < m.hw + x && Math.abs(m.y - o.y) < m.hh + y)) return null;
      const { s } = activo.ejes[t.nom.cuerda];
      // El firme se nombra donde entra al encuadre, no en el nudo; y el que no estorba no se mueve porque sí.
      o.costo = Math.hypot(o.x - o.a.x, o.y - o.a.y) / u + LEJOS_DEL_FIRME * Math.abs(s[o.i] - s[t.nom.i]) + (c === t.nom.etiqueta ? 0 : 2);
      return o;
    }).filter(Boolean).sort((a, b) => a.costo - b.costo).slice(0, 400).map((o) => {
      let libre = Infinity, encima = 0;
      for (const p of P) {
        libre = Math.min(libre, fuera(p, o) - (p.r ?? r));
        if (Math.hypot(p.x - o.a.x, p.y - o.a.y) > 2.2 * r && alSegmento(p, o.a, o) < r) encima++;
      }
      o.costo += (libre < 0 ? 12 - (4 * libre) / r : 0) + (encima ? 5 : 0);
      if (punta && t.clave !== "chicote") {   // lejos de la punta del chicote, él y el punto de donde sale su línea
        if (fuera(punta.a, o) < fuera(o.a, o)) o.costo += 4;
        o.costo += Math.max(0, 8 - Math.hypot(punta.a.x - o.a.x, punta.a.y - o.a.y) / r);
      }
      return o;
    }).sort((a, b) => a.costo - b.costo);
    const orden = [...noms].sort((a, b) => (b.clave === "chicote") - (a.clave === "chicote")).map(lugares);
    const elegir = (n, ya) => {
      if (n === orden.length) return ya;
      for (const o of orden[n]) {
        if (ya.some((p) => estorba(o, p, true))) continue;
        const todos = elegir(n + 1, [...ya, o]);
        if (todos) return todos;
      }
      return null;
    };
    for (const o of elegir(0, []) || []) {
      o.nom.etiqueta = o.c;
      if (o.nom.firme) o.nom.punto = (o.c.ancla || o.nom.firme).clone();
    }
  }

  function renderizar() {
    // Con el visor físico, el postprocesado solo con la cámara quieta.
    if (fisico) fisico.renderizar(!anim && !enMovimiento);
    else renderer.render(scene, camera);
    pendiente = false;
    if (marcas) ponerMarcas();
    if (alRenderizar) alRenderizar();
  }

  function redimensionar() {
    const w = contenedor.clientWidth, h = contenedor.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    if (fisico) fisico.redimensionar();
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    if (!movidoPorUsuario && !anim) vista(vistaActual, true);
    else colocarNombres();
    pedirCuadro();
  }

  let enMovimiento = false;
  function cuadro(ahora) {
    requestAnimationFrame(cuadro);
    if (anim) {
      const t = Math.min(1, (ahora - anim.t0) / anim.dur);
      const s = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
      camera.position.lerpVectors(anim.p0, anim.p1, s);
      controls.target.lerpVectors(anim.q0, anim.q1, s);
      if (t >= 1) anim = null;
      pendiente = true;
    }
    const movio = controls ? controls.update() : false;
    // Cuando la cámara se queda quieta, los nombres buscan su lugar.
    if (anim || movio) enMovimiento = true;
    else if (enMovimiento) { enMovimiento = false; colocarNombres(); }
    if (pendiente || movio) renderizar();
  }

  /* La escena tal como se ve, para dibujarla en Blender (nudos/blender.py, T16): la cámara, el
     eje de cada cuerda con sus tramos (base, resaltado y remate) y las demás mallas (el
     anfitrión, las tapas de las puntas y los dedos), en coordenadas del mundo y con el papel
     de su material. La mesa no va: en Blender es un receptor de sombras. */
  function exportar() {
    camera.updateMatrixWorld();
    scene.updateMatrixWorld(true);
    const cuerdasExp = [], mallas = [];
    const normal = new THREE.Matrix3(), v = new THREE.Vector3();
    const descr = (m) => ({ rol: m.userData.rol || "otro", color: "#" + m.color.getHexString(),
      rugosidad: m.roughness, metal: m.metalness, cuerda: m.userData.color || null });
    scene.traverseVisible((o) => {
      if (!o.isMesh || o.userData.mesa) return;
      const t = o.userData.tubo;
      if (t) {
        const espina = [];
        for (let i = 0; i <= t.T; i++) { t.curva.getPointAt(i / t.T, v); espina.push(v.x, v.y, v.z); }
        const resaltado = o.material[1] && o.material[1].userData.rol !== "cuerda";
        cuerdasExp.push({ color: t.color, grosor: t.grosor, radio: t.radio, L: t.L, espina,
          tramos: t.tramos.map(([s0, s1, m]) => [s0, s1, m === 1 && !resaltado ? 0 : m]) });
        return;
      }
      const g = o.geometry, pos = g.attributes.position, nor = g.attributes.normal;
      normal.getNormalMatrix(o.matrixWorld);
      const P = new Array(pos.count * 3), N = new Array(pos.count * 3);
      for (let k = 0; k < pos.count; k++) {
        v.fromBufferAttribute(pos, k).applyMatrix4(o.matrixWorld); P[3 * k] = v.x; P[3 * k + 1] = v.y; P[3 * k + 2] = v.z;
        v.fromBufferAttribute(nor, k).applyMatrix3(normal).normalize(); N[3 * k] = v.x; N[3 * k + 1] = v.y; N[3 * k + 2] = v.z;
      }
      const idx = g.index ? Array.from(g.index.array) : Array.from({ length: pos.count }, (_, k) => k);
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      const grupos = Array.isArray(o.material) && g.groups.length ? g.groups : [{ start: 0, count: idx.length, materialIndex: 0 }];
      for (const gr of grupos) {
        mallas.push({ ...descr(mats[gr.materialIndex]), pos: P, nor: N, idx: idx.slice(gr.start, gr.start + gr.count) });
      }
    });
    return {
      camara: { matriz: camera.matrixWorld.toArray(), fov: camera.fov, aspecto: camera.aspect, cerca: camera.near, lejos: camera.far },
      centro: [cx, cy], extension: Math.max(B.x1 - B.x0, B.y1 - B.y0) / 2,
      cuerdas: cuerdasExp, mallas,
    };
  }

  new ResizeObserver(redimensionar).observe(contenedor);
  redimensionar();
  requestAnimationFrame(cuadro);

  return { lienzo: renderer.domElement, mostrarPaso, vista, resaltar, opacidadSombra, proyectar, anclas, colocarNombres, renderizar, pedirCuadro, exportar };
}
