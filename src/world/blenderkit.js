// The pieces Tartu's hand-made places share, as Blender made them (tools/tartu/blender/kit.py; Martin, 22 Dec 2026: "review
// all the elements that have been created by hand earlier, and use blender to convert these. essentially all of it"). A page
// with TOOME_PREVIEW alone (?city=tartu&fin=1). The file is street.py's (street furniture, streetforms.js): a line of JSON,
// 12 bytes a corner, Uint16 triangles.
import * as THREE from 'three';

const lin = Float32Array.from({ length: 256 }, (_, i) => { const c = i / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; });

// a file of units: { head, piece(unit, name) -> { pos, nor, col (linear), idx } } or null when it cannot be had
const files = new Map();
export function loadUnits(url) {
  if (!files.has(url)) files.set(url, fetch(url).then((r) => { if (!r.ok) throw new Error(`${url} ${r.status}`); return r.arrayBuffer(); }).then((buf) => {
    const dv = new DataView(buf), hn = dv.getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hn)));
    const v0 = 4 + hn, i0 = v0 + head.corners * 12;
    const piece = (unit, name) => {
      const p = head.units[unit]?.pieces[name];
      if (!p) return null;
      const [v, n, t, m] = p, [u0, y0, w0] = head.units[unit].at || [0, 0, 0], pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), col = new Float32Array(n * 3), idx = new Uint16Array(m);
      for (let i = 0, o = v0 + v * 12; i < n; i++, o += 12) for (let c = 0; c < 3; c++) {
        pos[i * 3 + c] = dv.getInt16(o + c * 2, true) / 2000; nor[i * 3 + c] = dv.getInt8(o + 6 + c) / 127; col[i * 3 + c] = lin[dv.getUint8(o + 9 + c)];
      }
      if (u0 || y0 || w0) for (let i = 0; i < n * 3; i += 3) { pos[i] += u0; pos[i + 1] += y0; pos[i + 2] += w0; }        // (a big unit's own middle, landmarks.py)
      for (let i = 0; i < m; i++) idx[i] = dv.getUint16(i0 + (t + i) * 2, true);
      return { pos, nor, col, idx };
    };
    return { head, piece };
  }).catch((e) => { console.warn('Blender pieces stay plain:', e.message); return null; }));
  return files.get(url);
}
// (asked for with the page, main.js `stopsReady`, and there before anything is built: kitNow gives it at once, or null on a page
// without the preview, where the file could not be had and where a place then builds its plain shapes)
let kit = null;
// (a file whose pieces are all in the scene: its bytes let go, that it came kept)
export const spent = (url) => files.set(url, Promise.resolve({ head: null }));
export const kitFile = () => loadUnits('/data/tartu/bake/kit.bin').then((f) => (kit = f));
export const kitNow = () => kit;

// some pieces of a unit as one geometry, each in the colour the game gives it ({ frame: 0x2d3038, roof: ... }; a piece not
// named there is left out, 0xffffff keeps the file's own colours)
export function tinted(file, unit, colours) {
  const got = Object.entries(colours).map(([name, hex]) => [file.piece(unit, name), new THREE.Color(hex)]).filter(([p]) => p);
  const n = got.reduce((s, [p]) => s + p.pos.length, 0), m = got.reduce((s, [p]) => s + p.idx.length, 0);
  const pos = new Float32Array(n), nor = new Float32Array(n), col = new Float32Array(n), idx = new Uint16Array(m);
  let v = 0, t = 0;
  for (const [p, c] of got) {
    pos.set(p.pos, v); nor.set(p.nor, v);
    for (let i = 0; i < p.col.length; i += 3) { col[v + i] = p.col[i] * c.r; col[v + i + 1] = p.col[i + 1] * c.g; col[v + i + 2] = p.col[i + 2] * c.b; }
    for (let i = 0; i < p.idx.length; i++) idx[t + i] = p.idx[i] + v / 3;
    v += p.pos.length; t += p.idx.length;
  }
  const g = new THREE.BufferGeometry();
  for (const [name, a] of [['position', pos], ['normal', nor], ['color', col]]) g.setAttribute(name, new THREE.BufferAttribute(a, 3));
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.userData.fine = true;                          // (shelter.js bends it by its corners as they are, not taken apart)
  return g;
}

// a bus shelter (busstops.js and the three on the lap built by hand): the frame that bends and the bench that flies off, in
// the shelter's own axes (x along the road the way the buses go, z away from it), L metres long. The end posts, the advert's
// cabinet and the timetable keep their size, the middle stretches.
const LONG = { shelter: 4.6, shelterlai: 4.2, shelterkroon: 4 };
export function shelterForm(file, unit, colours, L) {
  const frame = tinted(file, unit, { frame: colours.frame, roof: colours.roof, board: colours.board ?? colours.frame, own: 0xffffff });
  const bench = tinted(file, unit, { bench: colours.bench, legs: colours.frame });
  const L0 = LONG[unit];
  if (Math.abs(L - L0) > 0.01) for (const g of [frame, bench]) {
    const P = g.attributes.position.array, k = 0.95, a0 = L0 / 2 - k, a1 = L / 2 - k;
    for (let i = 0; i < P.length; i += 3) P[i] = Math.abs(P[i]) > a0 ? P[i] + Math.sign(P[i]) * (a1 - a0) : P[i] * a1 / a0;
  }
  return { frame, bench };
}

// a whole shelter as one mesh where it stands (the lap's three hand-made ones: their bench bends with the frame), or null
export function shelterMesh(unit, colours, x, y, z, yaw, mat) {
  if (!kit) return null;
  const m = new THREE.Mesh(tinted(kit, unit, { frame: colours.frame, roof: colours.roof, board: colours.frame, own: 0xffffff, bench: colours.bench, legs: colours.frame }), mat);
  m.position.set(x, y, z); m.rotation.y = yaw;
  return m;
}
