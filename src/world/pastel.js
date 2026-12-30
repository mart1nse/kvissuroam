// Pastel paint for the hand-built places (Martin, 30 Nov 2026: "Check that all the custom painting work you do is
// pastel, vapor wave and blending into the surroundings ... also the pastel fitting in rule reg painted in objects").
//
// The game's ground is the air photo under a pink sunset light, and its houses are soft takes on their colours.
// A place painted by hand in the real colours (a blue accessible bay, a yellow kerb, a red swing, an orange
// locker, a green lawn) jumped out of that. Here every colour a Tallinn place gives while it builds itself goes
// through `soft`: its colourfulness (chroma, in OKLab) is held to a pastel's and a deep colour is lifted
// towards a light one, while greys, whites and blacks stay as they are. It is done where the colours go in:
// three.js colours (a mesh's material and vertex colours as the place adds it to its group) and canvas paint (`fillStyle`,
// `strokeStyle`, gradient stops), only while a place's own work runs (`pastel.on`: main.js sets it round a
// place's update, src/jobs.js carries it into the jobs that update queued). Nothing else on the page (the HUD,
// the cars, the map's own houses) is touched, and nothing runs per frame: a colour is worked out once.
export const pastel = { on: false, city: false };      // city: on a page whose places go pastel (Tallinn)

const C_MAX = 0.05;             // OKLab chroma a pastel keeps (a strong red is about 0.2, the shared grass 0.06)
const L_TO = 0.8;               // and the lightness a deep colour is lifted towards

const lin = (c) => (c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4));
const srgb = (c) => (c <= 0.0031308 ? 12.92 * c : 1.055 * Math.pow(c, 1 / 2.4) - 0.055);
const clamp = (v) => Math.min(1, Math.max(0, v));

// Brand colours a place keeps as painted (Martin, 1 Dec 2026: "make the red of selver walls and logo less pastel, it
// can be more red actually, also circle k"): exact colours, '#rrggbb' or 0xrrggbb, registered when a module loads
const KEEP = new Set();
export function keepColour(...cs) { for (const c of cs) KEEP.add(typeof c === 'number' ? c : parseInt(c.slice(1), 16)); }

// linear R, G, B -> the pastel take, linear too, into OUT; false when the colour needs no change. No list made and no
// colour remembered: grass has a colour a blade, and a Map of up to 200,000 small lists was 10 MB of a page and a third of
// what laying the Ahvenisto lap's grass took an old computer (23 Dec 2026)
const OUT = new Float64Array(3);
function soften(R, G, B) {
  const l = Math.cbrt(0.4122214708 * R + 0.5363325363 * G + 0.0514459929 * B);
  const m = Math.cbrt(0.2119034982 * R + 0.6806995451 * G + 0.1073969566 * B);
  const s = Math.cbrt(0.0883024619 * R + 0.2817188376 * G + 0.6299787005 * B);
  const A = 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s;
  const Bb = 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s;
  const C = Math.sqrt(A * A + Bb * Bb);
  if (C <= C_MAX) return false;
  if (KEEP.size && KEEP.has((Math.round(srgb(R) * 255) << 16) | (Math.round(srgb(G) * 255) << 8) | Math.round(srgb(B) * 255))) return false;
  let L = 0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s;
  const C2 = C_MAX + (C - C_MAX) * 0.2;
  const t = 0.6 * Math.min(1, (C - C_MAX) / 0.06);
  if (L < L_TO) L += (L_TO - L) * t;
  const a = A * C2 / C, bb = Bb * C2 / C;
  const l1 = L + 0.3963377774 * a + 0.2158037573 * bb, m1 = L - 0.1055613458 * a - 0.0638541728 * bb, s1 = L - 0.0894841775 * a - 1.291485548 * bb;
  const l2 = l1 * l1 * l1, m2 = m1 * m1 * m1, s2 = s1 * s1 * s1;
  OUT[0] = clamp(4.0767416621 * l2 - 3.3077115913 * m2 + 0.2309699292 * s2);
  OUT[1] = clamp(-1.2684380046 * l2 + 2.6097574011 * m2 - 0.3413193965 * s2);
  OUT[2] = clamp(-0.0041960863 * l2 - 0.7034186147 * m2 + 1.707614701 * s2);
  return true;
}
// r, g, b in 0..1 (sRGB) -> the pastel take, [r, g, b] in 0..1, or null when it needs no change
export const softRGB = (r, g, b) => (soften(lin(r), lin(g), lin(b)) ? [srgb(OUT[0]), srgb(OUT[1]), srgb(OUT[2])] : null);
// a list of colours as three.js keeps them (linear), `n` figures long, one every `step` figures, softened where they lie
export function softList(A, n, step, from = 0) {
  let R0 = NaN, G0 = NaN, B0 = NaN, r = 0, g = 0, b = 0, take = false;
  for (let i = from; i + 2 < n; i += step) {
    const R = A[i], G = A[i + 1], B = A[i + 2];
    if (R !== R0 || G !== G0 || B !== B0) {           // (a painted piece's corners come in runs of one colour)
      R0 = R; G0 = G; B0 = B;
      take = !(Math.abs(R - G) < 0.02 && Math.abs(G - B) < 0.02 && Math.abs(R - B) < 0.02) && soften(R, G, B);      // (grey: as it is)
      if (take) { r = OUT[0]; g = OUT[1]; b = OUT[2]; }
    }
    if (take) { A[i] = r; A[i + 1] = g; A[i + 2] = b; }
  }
}

// [r, g, b] in 0..255 -> its pastel take, the same (pixel sheets: src/world/houseskin.js)
const c255 = new Map();
export function soft255(r, g, b) {
  const key = ((r & 255) << 16) | ((g & 255) << 8) | (b & 255);
  let v = c255.get(key);
  if (v === undefined) { const c = softRGB(r / 255, g / 255, b / 255); v = c ? c.map((q) => q * 255) : [r, g, b]; if (c255.size < 65536) c255.set(key, v); }
  return v;
}

const hexCache = new Map();
export function softHex(hex) {
  let v = hexCache.get(hex);
  if (v === undefined) {
    const c = softRGB(((hex >> 16) & 255) / 255, ((hex >> 8) & 255) / 255, (hex & 255) / 255);
    v = c ? (Math.round(c[0] * 255) << 16) | (Math.round(c[1] * 255) << 8) | Math.round(c[2] * 255) : hex;
    if (hexCache.size < 8192) hexCache.set(hex, v);
  }
  return v;
}

// a canvas colour: '#rgb', '#rrggbb', 'rgb(...)', 'rgba(...)'; anything else (names, gradients, patterns) as it is
const styleCache = new Map();
const RGB = /^rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*(?:,\s*([\d.]+%?)\s*)?\)$/i;
export function softStyle(st) {
  if (typeof st !== 'string') return st;
  let v = styleCache.get(st);
  if (v !== undefined) return v;
  v = st;
  let r, g, b, a = null;
  if (st[0] === '#' && (st.length === 4 || st.length === 7)) {
    const h = st.length === 4 ? st[1] + st[1] + st[2] + st[2] + st[3] + st[3] : st.slice(1);
    const n = parseInt(h, 16);
    if (!Number.isNaN(n)) { r = (n >> 16) & 255; g = (n >> 8) & 255; b = n & 255; }
  } else {
    const m = RGB.exec(st);
    if (m) { r = +m[1]; g = +m[2]; b = +m[3]; a = m[4] ?? null; }
  }
  if (r !== undefined) {
    const c = softRGB(r / 255, g / 255, b / 255);
    if (c) {
      const [R, G, B] = c.map((q) => Math.round(q * 255));
      v = a === null ? `rgb(${R},${G},${B})` : `rgba(${R},${G},${B},${a})`;
    }
  }
  if (styleCache.size < 8192) styleCache.set(st, v);
  return v;
}

// a mesh's own colours: its material's (once a material) and its vertex colours (once a geometry)
function softMesh(o, THREE) {
  for (const m of Array.isArray(o.material) ? o.material : [o.material]) {
    if (!m || m.userData.pastel) continue;
    m.userData.pastel = true;
    if (m.color) { const c = m.color.getRGB(new THREE.Color(), THREE.SRGBColorSpace); const r = softRGB(c.r, c.g, c.b); if (r) m.color.setRGB(r[0], r[1], r[2], THREE.SRGBColorSpace); }
  }
  for (const a of [o.geometry?.attributes?.color, o.instanceColor]) {
    if (!a || a.userData?.pastel || !(a.array instanceof Float32Array) || a.isInterleavedBufferAttribute) continue;
    (a.userData ||= {}).pastel = true;
    // (vertex colours are linear, as three.js colours keep them: a hex through THREE.Color, as Parts and the kits do)
    softList(a.array, a.count * a.itemSize, a.itemSize);
    a.needsUpdate = true;
  }
}

// once, on a Tallinn page (main.js): what the places add while `pastel.on`, and what they paint on canvases then
let installed = false;
export let softPiece = () => {};                      // a piece that is not added as it is: its colours softened now (src/world/shelf.js)
export function installPastel(THREE) {
  if (installed) return;
  installed = true;
  pastel.city = true;
  softPiece = (o) => { if (pastel.on) o.traverse((q) => { if (q.isMesh || q.isPoints || q.isLine) softMesh(q, THREE); }); };
  const add = THREE.Object3D.prototype.add;
  THREE.Object3D.prototype.add = function (...objs) {
    if (pastel.on) for (const o of objs) if (o?.traverse) softPiece(o);
    return add.apply(this, objs);
  };
  const hook = (proto, key) => {
    const d = proto && Object.getOwnPropertyDescriptor(proto, key);
    if (!d || !d.set) return;
    Object.defineProperty(proto, key, { ...d, set(v) { d.set.call(this, pastel.on ? softStyle(v) : v); } });
  };
  for (const C of [globalThis.CanvasRenderingContext2D, globalThis.OffscreenCanvasRenderingContext2D]) {
    if (!C) continue;
    hook(C.prototype, 'fillStyle');
    hook(C.prototype, 'strokeStyle');
    hook(C.prototype, 'shadowColor');
  }
  const G = globalThis.CanvasGradient?.prototype;
  if (G) { const stop = G.addColorStop; G.addColorStop = function (t, c) { return stop.call(this, t, pastel.on ? softStyle(c) : c); }; }
}
