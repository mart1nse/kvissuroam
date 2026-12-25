// Every fuel station of the city in its brand's look (Martin, 2 Dec 2026: "You should have the basic look of circle k,
// olerex, terminal, alexela gas stations right? done a few of them. perhaps add that dressing to all tallinn gas
// stations?", then "the same for tartu too").
//
// The stations are OpenStreetMap's (the fuel pylons of signs.json), their canopies the map's own roofed areas and their
// shops its buildings, matched by tools/realism/fuel.py into fuel.json. The kits are taken from the stations dressed by
// hand (linnahallaround.js, peetrinorth.js, peetrisouth.js, selver.js, sikupilli.js, lounakeskus3.js, raadi4.js):
//   - Circle K: the red fascia with a white line and CIRCLE K, white under, grey columns, pumps with red heads, the white
//     price pylon with the red head;
//   - Neste: the blue fascia with the lime band and NESTE, lime columns, the blue pylon with the lime head;
//   - Olerex: the yellow fascia with OLEREX, yellow columns, the dark pylon with the yellow head;
//   - Alexela: the white fascia with the blue line and alexela, the blue pylon;
//   - Terminal: the black fascia with the yellow line and TERMINAL, the black pylon with the yellow head;
//   and on each shop a band of the brand's colour round its top with the name on its longest side.
// The stations dressed by hand already are not in the file (fuel.py); the two near the Pirita-Kose lap and the
// velodrome cost the laps nothing: they build only while no lap or race runs and stay while lapping. Light: one mesh of boxes and one of name boards a station, all sharing two materials and one small
// picture painted once (paintScale), built through the work queue within 450 m and let go past 800 m. The plain pylon
// signs.js would put up is left out where a kit stands (fuelSkip).
import * as THREE from 'three';
import { Parts } from '../race/landmarks.js';
import { jobs } from '../jobs.js';
import { still } from '../still.js';
import { paintScale } from './paintscale.js';
import { keepColour, softHex, softStyle } from './pastel.js';
import { DATA, RIGA } from '../city.js';
import { townFuel, withTown } from './attached.js';

const NEAR = 450, FAR = 800;
keepColour('#d6150c', '#f2f1ed');                     // (the Circle K red stays red: src/world/pastel.js)
if (RIGA) keepColour('#d71920', '#1c3f94', '#5fb646');

// band: the fascia; lip: its line (low: under it, else over it); under: the canopy's underside; post: the columns;
// pump / head: the pumps and their tops; body / top: the price pylon and its head; shop: the band round the shop;
// word: the name, wordBg / wordFg its board, face: the pylon's face (bg, head, ink)
const KITS = [
  { name: 'circlek', word: 'CIRCLE K', band: '#d6150c', lip: '#f2f1ed', low: true, under: '#f2f1ed', post: '#9a9da2', pump: '#e8e6e1', head: '#d6150c',
    body: '#f2f1ed', top: '#d6150c', shop: '#d6150c', wordBg: '#d6150c', wordFg: '#ffffff', face: ['#f2f1ed', '#d6150c', '#2b2d31'] },
  { name: 'neste', word: 'NESTE', band: '#2f5aa6', lip: '#b8cf3c', low: false, under: '#eef0f0', post: '#b8cf3c', pump: '#eef0f0', head: '#2f5aa6',
    body: '#2f5aa6', top: '#b8cf3c', shop: '#2f5aa6', wordBg: '#2f5aa6', wordFg: '#f4f6f8', face: ['#2f5aa6', '#b8cf3c', '#f4f6f8'] },
  { name: 'olerex', word: 'OLEREX', band: '#e9c94f', lip: '#3e4247', low: true, under: '#efeeea', post: '#e9c94f', pump: '#eeede9', head: '#e9c94f',
    body: '#3e4247', top: '#e9c94f', shop: '#e9c94f', wordBg: '#e9c94f', wordFg: '#2c2f33', face: ['#3e4247', '#e9c94f', '#f4f2ea'] },
  { name: 'alexela', word: 'alexela', band: '#f4f4f2', lip: '#005eb8', low: true, under: '#f4f4f2', post: '#a4a7ab', pump: '#eeeeec', head: '#005eb8',
    body: '#005eb8', top: '#f4f4f2', shop: '#005eb8', wordBg: '#f4f4f2', wordFg: '#005eb8', face: ['#005eb8', '#f4f4f2', '#ffffff'] },
  { name: 'terminal', word: 'TERMINAL', band: '#2a2b2e', lip: '#f2c230', low: true, under: '#ecebe7', post: '#55585c', pump: '#e9e8e4', head: '#f2c230',
    body: '#2a2b2e', top: '#f2c230', shop: '#2a2b2e', wordBg: '#2a2b2e', wordFg: '#f2c230', face: ['#2a2b2e', '#f2c230', '#f2c230'] },
  // Finland (21 Dec 2026, Hämeenlinna, read off the street photos: tools/fin/shops.py):
  //   - Teboil: the red fascia with a thin blue line under it and TEBOIL, white under, white columns, the red pylon;
  //   - ABC: the green fascia with ABC! in yellow, green columns, the green pylon with the yellow head.
  { name: 'teboil', word: 'TEBOIL', band: '#e30613', lip: '#1f3a8a', low: true, under: '#f2f1ed', post: '#eceae6', pump: '#eeede9', head: '#e30613',
    body: '#e30613', top: '#ffffff', shop: '#e30613', wordBg: '#e30613', wordFg: '#ffffff', face: ['#e30613', '#ffffff', '#ffffff'] },
  { name: 'abc', word: 'ABC!', band: '#2f9c3e', lip: '#ffd400', low: true, under: '#f1f2ee', post: '#2f9c3e', pump: '#eeefeb', head: '#2f9c3e',
    body: '#2f9c3e', top: '#ffd400', shop: '#2f9c3e', wordBg: '#2f9c3e', wordFg: '#ffe14a', face: ['#2f9c3e', '#ffd400', '#ffffff'] },
  // (22 Dec 2026, ChatGPT's check of the stations, agents/from-chatgpt.md:)
  //   - St1: a white fascia with the red St1 and a blue line under it, the white pylon with the red head;
  //   - closed: a station that has shut (Hämeensaari's Teboil, 20 Nov 2025): its canopy and pumps stand, every board blank.
  { name: 'st1', word: 'St1', band: '#ffffff', lip: '#004b93', low: true, under: '#f2f1ed', post: '#d9d8d4', pump: '#eeede9', head: '#e2001a',
    body: '#ffffff', top: '#004b93', shop: '#ffffff', wordBg: '#ffffff', wordFg: '#e2001a', face: ['#ffffff', '#e2001a', '#004b93'] },
  { name: 'closed', word: '', blank: true, band: '#e9e8e4', lip: '#c9c8c4', low: true, under: '#efeeea', post: '#d4d3cf', pump: '#dcdbd7', head: '#b9b8b4',
    body: '#e9e8e4', top: '#c9c8c4', shop: '#e9e8e4', wordBg: '#e9e8e4', wordFg: '#e9e8e4', face: ['#e9e8e4', '#d9d8d4', '#e9e8e4'] },
  // Riga (24 Dec 2026, read off street photographs: tools/riga/parts/streets.md):
  //   - Virši: the royal blue fascia with a white line and VIRŠI, the blue pylon with a green badge at its head;
  //   - Viada: the white fascia with a thin red line and VIADA in red, white columns, the red pylon;
  //   - KOOL: all black, its line and its pumps green;
  //   - Straujupīte: the dark green fascia with white letters, the dark pylon with the green head.
  { name: 'virsi', word: 'VIRŠI', band: '#1c3f94', lip: '#f4f5f7', low: true, under: '#f2f3f5', post: '#e6e7ea', pump: '#eeeff1', head: '#1c3f94',
    body: '#1c3f94', top: '#5fb646', shop: '#1c3f94', wordBg: '#1c3f94', wordFg: '#ffffff', face: ['#1c3f94', '#5fb646', '#ffffff'] },
  { name: 'viada', word: 'VIADA', band: '#f4f3f0', lip: '#d71920', low: true, under: '#f4f3f0', post: '#efeeea', pump: '#f0efeb', head: '#d71920',
    body: '#d71920', top: '#f4f3f0', shop: '#f4f3f0', wordBg: '#f4f3f0', wordFg: '#d71920', face: ['#d71920', '#f4f3f0', '#ffffff'] },
  { name: 'kool', word: 'KOOL', band: '#1f2123', lip: '#35b558', low: true, under: '#e9eae8', post: '#3a3d40', pump: '#2a2c2f', head: '#35b558',
    body: '#1f2123', top: '#35b558', shop: '#1f2123', wordBg: '#1f2123', wordFg: '#ffffff', face: ['#1f2123', '#35b558', '#ffffff'] },
  { name: 'straujupite', word: 'STRAUJUPĪTE', band: '#23573a', lip: '#e9ece6', low: true, under: '#eef0ec', post: '#d9dcd6', pump: '#eceeea', head: '#2f8a4c',
    body: '#2b2f33', top: '#2f8a4c', shop: '#23573a', wordBg: '#23573a', wordFg: '#ffffff', face: ['#2b2f33', '#2f8a4c', '#ffffff'] },
];
const GREY = { island: 0xb7b4ac, dark: 0x2e3034, foot: 0x8d9096 };

// the picture: a name board per brand (W_WORD x H_WORD) down the left, a pylon face per brand (W_FACE x H_FACE) to the right
const W_WORD = 512, H_WORD = 48, W_FACE = 96, H_FACE = 248, AW = 1024;
let AH = 256;                                         // (twice that for a city of over five brands, Riga: their faces in a second row)
const faceX = (i) => W_WORD + 8 + (i % 5) * (W_FACE + 4), faceY = (i) => (i < 5 ? 0 : 256);

let loading = null;
// fuel.json, once for the page (signs.js asks too): null when there is none
export function loadFuel() {
  loading ||= withTown(fetch(`${DATA}fuel.json`).then((r) => (r.ok ? r.json() : null)).catch(() => null), 'fuel.json', townFuel);
  return loading;
}
// the dressed stations' pylon spots, for signs.js to leave its own pylon out
export function fuelSkip(data) {
  const at = (data?.st || []).map((s) => s.p);
  return (x, z) => at.some((p) => Math.abs(p[0] - x) < 2 && Math.abs(p[1] - z) < 2);
}

// busy: a lap or race runs (nothing new builds by a lap then); held: the Pirita lap is being lapped (what is built by it stays)
export function createFuelStations(scene, world, { tallinn = false, shadows = true, busy = () => false, held = () => false } = {}) {
  // (Tallinn's and Pärnu's places go pastel as they build, src/world/pastel.js, so `tallinn` there: no second softening; in Tartu the kits take the same soft colours here)
  const hex = (c) => { const h = parseInt(c.slice(1), 16); return tallinn ? h : softHex(h); };
  const css = (c) => (tallinn ? c : softStyle(c));
  let list = null, mat = null, decalMat = null, painted = false, tick = 0, lastX = Infinity, lastZ = Infinity;
  // the kits this page's stations wear, in the picture's order (at most ten: the picture's room; a city has three to six)
  let PAINT = KITS.slice(0, 5);
  loadFuel().then((d) => {
    const names = d?.brands || [];
    const kitOf = (b) => KITS.find((K) => K.name === names[b]) || KITS[b] || KITS[0];
    const used = [...new Set((d?.st || []).map((s) => kitOf(s.b)))];
    if (used.length) PAINT = used.slice(0, 10);
    if (PAINT.length > 5) AH = 512;
    list = (d?.st || []).map((s) => ({ ...s, kit: kitOf(s.b), state: 0, group: null, solid: false, cx: s.c ? s.c[0] : s.p[0], cz: s.c ? s.c[1] : s.p[1] }));
  });

  // (a brand a step: the first station of a visit was 28 ms in one go)
  function* paint() {
    const k = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(AW * k); cv.height = Math.round(AH * k);
    const c = cv.getContext('2d');
    c.scale(k, k);
    c.textAlign = 'center'; c.textBaseline = 'middle';
    const fit = (text, x, y, w, h, weight, colour) => {
      let size = h;
      c.font = `${weight} ${size}px "Arial Black", "Helvetica Neue", Arial, sans-serif`;
      const tw = c.measureText(text).width;
      if (tw > w) { size *= w / tw; c.font = `${weight} ${size}px "Arial Black", "Helvetica Neue", Arial, sans-serif`; }
      c.fillStyle = css(colour); c.fillText(text, x, y);
    };
    for (const [i, K] of PAINT.entries()) {
      if (jobs.late()) yield;
      // the name board
      const y = i * (H_WORD + 2);
      c.fillStyle = css(K.wordBg); c.fillRect(0, y, W_WORD, H_WORD);
      if (K.name === 'circlek') {           // the round mark before the name
        c.fillStyle = css(K.wordFg); c.beginPath(); c.arc(W_WORD * 0.2, y + H_WORD / 2, H_WORD * 0.36, 0, Math.PI * 2); c.fill();
        fit('K', W_WORD * 0.2, y + H_WORD * 0.53, H_WORD * 0.5, H_WORD * 0.5, 900, K.wordBg);
        fit(K.word, W_WORD * 0.56, y + H_WORD * 0.53, W_WORD * 0.6, H_WORD * 0.7, 900, K.wordFg);
      } else if (K.word) fit(K.word, W_WORD / 2, y + H_WORD * 0.53, W_WORD * 0.86, H_WORD * 0.72, K.name === 'alexela' ? 700 : 900, K.wordFg);
      // the pylon's face: the head with the name, four prices under it
      const x = faceX(i), oy = faceY(i), [bg, head, ink] = K.face;
      c.fillStyle = css(bg); c.fillRect(x, oy, W_FACE, H_FACE);
      c.fillStyle = css(head); c.fillRect(x, oy, W_FACE, H_FACE * 0.3);
      if (K.name === 'circlek') {
        c.fillStyle = '#ffffff'; c.beginPath(); c.arc(x + W_FACE / 2, oy + H_FACE * 0.15, W_FACE * 0.32, 0, Math.PI * 2); c.fill();
        fit('K', x + W_FACE / 2, oy + H_FACE * 0.155, W_FACE * 0.4, W_FACE * 0.4, 900, head);
      } else if (K.word) fit(K.word, x + W_FACE / 2, oy + H_FACE * 0.15, W_FACE * 0.86, H_FACE * 0.1, 900, bg === head ? '#ffffff' : bg);
      const prices = ['1.74', '1.69', '1.62', '0.89'];
      for (let j = 0; j < 4; j++) {
        const py = oy + H_FACE * (0.36 + j * 0.155);
        c.fillStyle = '#1d1f22'; c.fillRect(x + 8, py, W_FACE - 16, H_FACE * 0.12);
        if (!K.blank) fit(prices[j], x + W_FACE / 2, py + H_FACE * 0.062, W_FACE * 0.7, H_FACE * 0.09, 700, j === 3 ? '#9fe07a' : '#ffb347');
      }
      if (ink !== bg) { c.fillStyle = css(ink); c.fillRect(x, oy + H_FACE - 6, W_FACE, 6); }
    }
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    decalMat = new THREE.MeshLambertMaterial({ map: tex });
    mat = new THREE.MeshLambertMaterial({ vertexColors: true });
    return tex;
  }

  // a board facing (nx, nz), its middle at (x, y, z), w x h, the picture's rectangle (u0, v0)-(u1, v1) in pixels
  function board(P, N, U, x, y, z, nx, nz, w, h, px, py, pw, ph) {
    const rx = (nz * w) / 2, rz = (-nx * w) / 2, hy = h / 2;
    const a = [x - rx, y - hy, z - rz], b = [x + rx, y - hy, z + rz], c = [x + rx, y + hy, z + rz], d = [x - rx, y + hy, z - rz];
    P.push(...a, ...b, ...c, ...a, ...c, ...d);
    for (let i = 0; i < 6; i++) N.push(nx, 0, nz);
    const u0 = (px + 0.5) / AW, u1 = (px + pw - 0.5) / AW, v1 = 1 - (py + 0.5) / AH, v0 = 1 - (py + ph - 0.5) / AH;
    U.push(u0, v0, u1, v0, u1, v1, u0, v0, u1, v1, u0, v1);
  }

  function* build(s) {
    if (!painted) {
      painted = true;
      yield 'frame';
      const tex = yield* paint();
      jobs.upload(tex);
      yield 'frame';
    }
    const K = s.kit, ki = Math.max(0, PAINT.indexOf(K));
    const p = new Parts(), P = [], N = [], U = [], solids = [];
    const wordAt = (x, y, z, nx, nz, w) => board(P, N, U, x, y, z, nx, nz, w, (w * H_WORD) / W_WORD, 0, ki * (H_WORD + 2), W_WORD, H_WORD);

    // ---- the canopy: the fascia round the map's slab, its line, the underside, the names, columns and pump islands
    if (s.c) {
      const [cx, cz, L, W, yaw, y0, y1] = s.c;
      const ux = Math.cos(yaw), uz = -Math.sin(yaw), vx = Math.sin(yaw), vz = Math.cos(yaw);
      const at = (a, b) => [cx + ux * a + vx * b, cz + uz * a + vz * b];
      const Hb = 1.0, ym = (y0 + y1) / 2 + 0.12, T = 0.25;
      for (const sg of [-1, 1]) {
        let q = at(0, sg * (W / 2 + T / 2));
        p.box(L + 2 * T, Hb, T, hex(K.band), q[0], ym, q[1], yaw);
        p.box(L + 2 * T + 0.02, 0.14, T + 0.02, hex(K.lip), q[0], K.low ? ym - Hb / 2 + 0.1 : ym + Hb / 2 - 0.07, q[1], yaw);
        q = at(sg * (L / 2 + T / 2), 0);
        p.box(T, Hb, W, hex(K.band), q[0], ym, q[1], yaw);
        p.box(T + 0.02, 0.14, W + 0.02, hex(K.lip), q[0], K.low ? ym - Hb / 2 + 0.1 : ym + Hb / 2 - 0.07, q[1], yaw);
      }
      p.box(L - 0.1, 0.05, W - 0.1, hex(K.under), cx, y0 - 0.03, cz, yaw);
      // the names: on both long sides, and on the ends of a deep canopy
      const ww = Math.min(L * 0.5, 7.5), wy = ym + (K.low ? 0.05 : -0.05);
      for (const sg of [-1, 1]) {
        const q = at(0, sg * (W / 2 + T + 0.02));
        wordAt(q[0], wy, q[1], vx * sg, vz * sg, ww);
        if (W > 7) { const e = at(sg * (L / 2 + T + 0.02), 0); wordAt(e[0], wy, e[1], ux * sg, uz * sg, Math.min(W * 0.6, 5.5)); }
      }
      // the islands across the canopy, one every 7 to 8 m along it, a column on each
      const n = Math.max(1, Math.min(4, Math.round(L / 7.5))), il = Math.max(3, Math.min(W - 2.2, 5.6));
      for (let i = 0; i < n; i++) {
        const a = -L / 2 + ((i + 0.5) * L) / n, [x, z] = at(a, 0), g = world.heightAt(x, z);
        if (!(y0 - g > 3 && y0 - g < 9)) continue;            // (a slab that is no forecourt's roof: no pumps under it)
        p.box(1.2, 0.18, il, GREY.island, x, g + 0.09, z, yaw);
        for (const sg of [-1, 1]) {
          const [qx, qz] = at(a, sg * il * 0.28);
          p.box(0.5, 1.5, 0.85, hex(K.pump), qx, g + 0.18 + 0.75, qz, yaw);
          p.box(0.52, 0.32, 0.87, hex(K.head), qx, g + 1.84, qz, yaw);
          p.box(0.52, 0.34, 0.06, GREY.dark, qx, g + 1.35, qz, yaw + Math.PI / 2);     // the screen, along the island
        }
        p.box(0.34, y0 - g - 0.18, 0.34, hex(K.post), x, (g + 0.18 + y0) / 2, z, yaw);
        solids.push({ x, z, yaw, hx: 0.6, hz: il / 2, tall: 1.9 });
        if (jobs.late()) yield;
      }
    }

    // ---- the price pylon where signs.js would have put its plain one
    {
      const [x, z, yd] = s.p, yaw = (yd * Math.PI) / 180, nx = Math.sin(yaw), nz = Math.cos(yaw), g = world.heightAt(x, z);
      p.box(0.9, 0.5, 0.6, GREY.foot, x, g + 0.25, z, yaw);
      p.box(1.6, 6.4, 0.42, hex(K.body), x, g + 3.4, z, yaw);
      p.box(1.66, 0.3, 0.48, hex(K.top), x, g + 6.55, z, yaw);
      const fy = g + 4.4, fh = 3.6, fw = (fh * W_FACE) / H_FACE;
      for (const sg of [-1, 1]) board(P, N, U, x + nx * sg * 0.22, fy, z + nz * sg * 0.22, nx * sg, nz * sg, fw, fh, faceX(ki), faceY(ki), W_FACE, H_FACE);
      solids.push({ x, z, yaw, hx: 0.8, hz: 0.3, tall: 6.5 });
    }

    // ---- the shop: a band of the brand's colour round its top, the name on its longest side
    if (s.s) {
      const top = s.s.y;
      let best = null;
      for (const [ax, az, bx, bz, nx, nz] of s.s.w) {
        const len = Math.hypot(bx - ax, bz - az), yaw = Math.atan2(-(bz - az), bx - ax);
        p.box(len + 0.2, 0.75, 0.18, hex(K.shop), (ax + bx) / 2 + nx * 0.1, top - 0.42, (az + bz) / 2 + nz * 0.1, yaw);
        if (!best || len > best[0]) best = [len, (ax + bx) / 2 + nx * 0.21, (az + bz) / 2 + nz * 0.21, nx, nz];
      }
      if (best && best[0] > 4 && K.shop === K.wordBg) wordAt(best[1], top - 0.42, best[2], best[3], best[4], Math.min(best[0] * 0.55, 6.5));
    }
    yield;

    const group = still(new THREE.Group());
    const m = yield* p.meshSteps(mat);
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    if (P.length) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
      geo.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
      const d = new THREE.Mesh(geo, decalMat);
      d.matrixAutoUpdate = false;
      group.add(d);
    }
    s.group = group; s.state = 2; s.job = null;
    scene.add(group);
    if (!s.solid) { s.solid = true; yield* world.addSolidsSteps(solids); }
  }

  function drop(s) {
    if (s.group) { scene.remove(s.group); s.group.traverse((o) => o.geometry?.dispose()); s.group = null; }
    s.state = 0;
  }

  return {
    info: () => ({ stations: list ? list.length : 0, built: list ? list.filter((s) => s.state === 2).length : 0 }),
    update(car) {
      if (!list || !car) return;
      // (looked over every 15th call, or at once after a jump)
      const moved = Math.abs(car.x - lastX) + Math.abs(car.z - lastZ) > 60;
      if (!moved && ++tick % 15) return;
      lastX = car.x; lastZ = car.z;
      const b = busy(), h = b || held();
      for (const s of list) {
        // (the two by the Pirita-Kose lap, `lap` in fuel.json: built only while no lap or race runs, kept while lapping)
        if (s.lap && (s.state === 0 ? b : h)) continue;
        const d = Math.hypot(car.x - s.cx, car.z - s.cz);
        if (s.state === 0 && d < NEAR && world.ready(s.cx, s.cz) && world.ready(s.p[0], s.p[1])) {
          s.state = 1;
          s.job = jobs.add(function* () { yield* build(s); }, `fuel ${s.kit?.name || ''}`);
        } else if (s.state === 2 && d > FAR) drop(s);
        else if (s.state === 1 && d > FAR) { s.job?.cancel(); s.job = null; s.state = 0; }   // (left behind before its turn)
      }
    },
  };
}
