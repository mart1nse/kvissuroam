// Every Selver and Coop store of the city in its brand's look (Martin, 2 Dec 2026: "Perhaps the gas station trick can be
// also done with all the coop and selver stores? so you can take existing layout and add them to all coop and selvers,
// which do not have a custom facade yet"), the way src/world/fuel.js dresses the fuel stations.
//
// The stores are OpenStreetMap's (the shop signs signs.py put on the map's buildings), matched to their building by
// tools/realism/stores.py into stores.json. The kits follow the stores built by hand (selver.js, peetriselver.js,
// ulemistet1.js, riia5.js; coop.js, narva2.js, ravila3.js):
//   - Selver: a pale grey parapet band round the top, a red line under it on the front, the red box sign with SELVER
//     (or SELVER ABC) in white, the glazed entrance under a white canopy, the red pylon by the road;
//   - Coop (Konsum, Maksimarket): a navy band round the top, the navy board with the white coop and the store's name,
//     the glazed entrance under a white canopy, the navy pylon.
// A store whose house already has a front of its own is left as it is: one in stores.py's list, and at build time one
// whose house a place has painted (houseskin.js `skinned`), hidden or coloured by hand (walls.extra), or whose sign a
// place has taken (signSkip); a kit built before such a place is let go again. Light: one mesh of boxes and one of
// boards a store, sharing two materials and one small picture painted once, built through the work queue within 400 m
// and let go past 750 m. Stores by the Pirita-Kose lap (`lap`) build only while no lap or race runs and stay while
// lapping. signs.js leaves out its plain sign and pylon where a kit stands (storeSkip).
import * as THREE from 'three';
import { Parts } from '../race/landmarks.js';
import { jobs } from '../jobs.js';
import { still } from '../still.js';
import { paintScale } from './paintscale.js';
import { keepColour, softHex, softStyle } from './pastel.js';
import { skinned } from './houseskin.js';
import { DATA, RIGA } from '../city.js';
import { townFuel, withTown } from './attached.js';

const NEAR = 400, FAR = 750;
keepColour('#c2101b', '#d4232c');                    // (the Selver red stays red: src/world/pastel.js)
if (RIGA) keepColour('#d5121e', '#e2231a', '#0f4fa3', '#fff000');

const KITS = [
  { name: 'selver', band: '#e3e4e0', line: '#c2101b', board: '#d4232c', ink: '#ffffff', canopy: '#f1f0ec', pylon: '#d4232c', top: '#f1f0ec' },
  { name: 'coop', band: '#323a5a', line: '#262c44', board: '#323a5a', ink: '#f6f5f2', canopy: '#f1eee8', pylon: '#323a5a', top: '#f1eee8' },
  // Riga (24 Dec 2026, read off street photographs: tools/riga/parts/streets.md). tall: the glass goes up to the band; shed: a trolley shed beside the door
  //   - Rimi: pale metal panels round the top with a red line, the red board with RIMI in white, the red canopy and pylon;
  //   - Maxima: dark grey metal panels, the white board with the red name and its X, XX or XXX;
  //   - Lidl: cream blocks round a tall dark glass front, the square blue board with the yellow disc, on the pylon too.
  { name: 'rimi', word: 'RIMI', band: '#dfe0dd', line: '#d5121e', board: '#d5121e', ink: '#ffffff', canopy: '#d5121e', pylon: '#d5121e', top: '#f4f3f0', shed: true },
  { name: 'maxima', word: 'MAXIMA', band: '#626a72', line: '#e2231a', board: '#fbfaf7', ink: '#e2231a', canopy: '#7d858c', pylon: '#fbfaf7', top: '#e2231a', shed: true },
  { name: 'lidl', word: 'LIDL', band: '#e4d8c0', line: '#d3c6ac', board: '#0f4fa3', ink: '#ffffff', canopy: '#e4d8c0', pylon: '#0f4fa3', top: '#f4f3f0', shed: true, tall: true, square: true },
];
const GREY = { glass: 0x2a3440, frame: 0x23252b, foot: 0x8d9096, steel: 0xb4babf, pane: 0xc9d6dc };

// the picture: up to six boards (W_B x H_B) in two rows, then a pylon face per brand (W_F x H_F)
const W_B = 340, H_B = 120, W_F = 96, H_F = 248, AW = 1024, AH = 512, FACE_Y = 250;

let loading = null;
export function loadStores() {
  loading ||= withTown(fetch(`${DATA}stores.json`).then((r) => (r.ok ? r.json() : null)).catch(() => null), 'stores.json', townFuel);
  return loading;
}
// the dressed stores' signs and pylons, for signs.js to leave out
export function storeSkip(data) {
  const at = [];
  for (const s of data?.st || []) { at.push([s.p[0], s.p[2]]); if (s.q) at.push([s.q[0], s.q[1]]); }
  return (x, z) => at.some((p) => Math.abs(p[0] - x) < 0.6 && Math.abs(p[1] - z) < 0.6);
}

export function createStores(scene, world, { tallinn = false, shadows = true, busy = () => false, held = () => false } = {}) {
  // (`tallinn`: a page whose places go pastel as they build, Tallinn and Pärnu, src/world/pastel.js: no second softening here)
  const hex = (c) => { const h = parseInt(c.slice(1), 16); return tallinn ? h : softHex(h); };
  const css = (c) => (tallinn ? c : softStyle(c));
  let list = null, texts = [], mat = null, boardMat = null, painted = false, tick = 0, lastX = Infinity, lastZ = Infinity;
  loadStores().then((d) => {
    list = (d?.st || []).map((s) => {
      let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
      for (const w of s.w) { x0 = Math.min(x0, w[0], w[2]); x1 = Math.max(x1, w[0], w[2]); z0 = Math.min(z0, w[1], w[3]); z1 = Math.max(z1, w[1], w[3]); }
      return { ...s, state: 0, group: null, solid: false, own: false, box: [x0, x1, z0, z1], cx: s.c[0], cz: s.c[1] };
    });
    for (const s of list) if (!texts.includes(s.t) && texts.length < 6) texts.push(s.t);
  });

  // has the house a front of its own (a place built it, painted it, coloured it or took its sign)?
  function claimed(s) {
    const [x0, x1, z0, z1] = s.box;
    if (world.signSkip && world.signSkip(s.p[0], s.p[2])) return true;
    for (const k of skinned) if (k.x > x0 - k.r && k.x < x1 + k.r && k.z > z0 - k.r && k.z < z1 + k.r) return true;
    const W = world.walls, S = world.meta.sector.size, G0 = world.meta.sector.grid0;
    if (!W?.extra) return false;
    for (const key in W.extra) {
      const [sx, sz] = key.split('_').map(Number), ox = G0 + sx * S, oz = G0 + sz * S;
      if (ox > x1 + 5 || ox + S < x0 - 5 || oz > z1 + 5 || oz + S < z0 - 5) continue;
      const a = W.sectors[key] || [], ex = W.extra[key];
      for (const i in ex) {
        const x = a[i * 4 + 1] / 10 + ox, z = a[i * 4 + 2] / 10 + oz;
        if (x > x0 - 3 && x < x1 + 3 && z > z0 - 3 && z < z1 + 3) return true;
      }
    }
    return false;
  }

  function* paint() {
    const k = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(AW * k); cv.height = Math.round(AH * k);
    const c = cv.getContext('2d');
    c.scale(k, k);
    c.textAlign = 'center'; c.textBaseline = 'middle';
    const fit = (text, x, y, w, h, font, colour) => {
      let size = h;
      c.font = font(size);
      const tw = c.measureText(text).width;
      if (tw > w) { size *= w / tw; c.font = font(size); }
      c.fillStyle = css(colour); c.fillText(text, x, y);
    };
    // (Lidl's: a yellow disc with a red rim on the blue square, the name across it in blue, its i red)
    const disc = (x, y, r) => {
      c.fillStyle = css('#e2231a'); c.beginPath(); c.arc(x, y, r, 0, 7); c.fill();
      c.fillStyle = css('#fff000'); c.beginPath(); c.arc(x, y, r * 0.9, 0, 7); c.fill();
      fit('LiDL', x, y + r * 0.06, r * 1.5, r * 0.86, black, '#0f4fa3');
    };
    const black = (s) => `900 ${s}px "Arial Black", "Helvetica Neue", Arial, sans-serif`;
    const italic = (s) => `800 italic ${s}px Arial, sans-serif`, plain = (s) => `600 ${s}px Arial, sans-serif`;
    for (const [i, t] of texts.entries()) {
      if (jobs.late(3)) yield;
      const K = KITS[list.find((s) => s.t === t)?.b ?? (/selver/i.test(t) ? 0 : 1)], x = (i % 3) * (W_B + 2), y = Math.floor(i / 3) * (H_B + 2);
      c.fillStyle = css(K.board); c.fillRect(x, y, W_B, H_B);
      if (K.square) disc(x + H_B / 2, y + H_B / 2, H_B * 0.46);
      else if (K.word) {
        const m = /\bx+\b/i.exec(t);
        fit(K.word, x + W_B * (m ? 0.42 : 0.5), y + H_B * 0.54, W_B * (m ? 0.68 : 0.86), H_B * 0.62, black, K.ink);
        if (m) fit(m[0].toUpperCase(), x + W_B * 0.88, y + H_B * 0.54, W_B * 0.18, H_B * 0.5, black, K.ink);
      } else if (K.name === 'selver') {
        const abc = /abc/i.test(t);
        fit('SELVER', x + W_B * (abc ? 0.42 : 0.5), y + H_B * 0.54, W_B * (abc ? 0.66 : 0.84), H_B * 0.62, black, K.ink);
        if (abc) fit('ABC', x + W_B * 0.86, y + H_B * 0.56, W_B * 0.2, H_B * 0.36, black, K.ink);
      } else {
        const name = t.replace(/^coop\s*/i, '').trim();
        fit('coop', x + W_B * (name ? 0.3 : 0.5), y + H_B * 0.5, W_B * (name ? 0.44 : 0.7), H_B * 0.7, italic, K.ink);
        if (name) {
          c.fillStyle = css(K.ink); c.fillRect(x + W_B * 0.56, y + H_B * 0.22, 3, H_B * 0.56);
          fit(name, x + W_B * 0.78, y + H_B * 0.52, W_B * 0.38, H_B * 0.34, plain, K.ink);
        }
      }
    }
    if (jobs.late(3)) yield;
    KITS.forEach((K, i) => {          // the pylons' faces: the board's colour, the name at the head, opening hours under it
      if (i > 1 && !list.some((s) => s.b === i)) return;
      const x = i * (W_F + 4), y = FACE_Y;
      c.fillStyle = css(K.pylon); c.fillRect(x, y, W_F, H_F);
      c.fillStyle = css(K.top); c.fillRect(x + 6, y + H_F * 0.62, W_F - 12, H_F * 0.3);
      if (K.name === 'selver') fit('SELVER', x + W_F / 2, y + H_F * 0.2, W_F * 0.86, H_F * 0.1, black, K.ink);
      else if (K.square) disc(x + W_F / 2, y + H_F * 0.24, W_F * 0.44);
      else if (K.word) fit(K.word, x + W_F / 2, y + H_F * 0.2, W_F * 0.84, H_F * 0.12, black, K.ink);
      else fit('coop', x + W_F / 2, y + H_F * 0.2, W_F * 0.8, H_F * 0.16, italic, K.ink);
      fit(K.word ? '8-22' : '8-23', x + W_F / 2, y + H_F * 0.77, W_F * 0.7, H_F * 0.12, black, K.name === 'maxima' ? K.board : K.pylon);
    });
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    boardMat = new THREE.MeshLambertMaterial({ map: tex });
    mat = new THREE.MeshLambertMaterial({ vertexColors: true });
    return tex;
  }

  const K_OF = (s) => KITS[s.b] || KITS[0];

  function quad(P, N, U, x, y, z, nx, nz, w, h, px, py, pw, ph) {
    const rx = (nz * w) / 2, rz = (-nx * w) / 2, hy = h / 2;
    const a = [x - rx, y - hy, z - rz], b = [x + rx, y - hy, z + rz], c = [x + rx, y + hy, z + rz], d = [x - rx, y + hy, z - rz];
    P.push(...a, ...b, ...c, ...a, ...c, ...d);
    for (let i = 0; i < 6; i++) N.push(nx, 0, nz);
    const u0 = (px + 0.5) / AW, u1 = (px + pw - 0.5) / AW, v1 = 1 - (py + 0.5) / AH, v0 = 1 - (py + ph - 0.5) / AH;
    U.push(u0, v0, u1, v0, u1, v1, u0, v0, u1, v1, u0, v1);
  }

  // a trolley shed against the front wall, on the side of the door with more room: four posts, a roof, panes behind, a row of trolleys in it
  function shed(p, s, F, g, wyaw, nx, nz, clear) {
    const [ax, az, bx, bz] = F, L = Math.sqrt((bx - ax) * (bx - ax) + (bz - az) * (bz - az)), ux = (bx - ax) / L, uz = (bz - az) / L;
    const at = (s.p[0] - ax) * ux + (s.p[2] - az) * uz, side = L - at > at ? 1 : -1, room = (side > 0 ? L - at : at) - clear;
    if (room < 4.6) return [];
    const c = at + side * (clear + 0.4 + 1.9), x = ax + ux * c + nx * 1.05, z = az + uz * c + nz * 1.05, dy = world.heightAt(x, z);
    if (Math.abs(dy - g) > 0.6) return [];
    const box = (w, h, d, hexd, u, y, v) => p.box(w, h, d, hexd, x + ux * u + nx * v, dy + y, z + uz * u + nz * v, wyaw);
    for (const u of [-1.85, 1.85]) for (const v of [-0.8, 0.8]) box(0.07, 2.3, 0.07, GREY.steel, u, 1.15, v);
    box(3.95, 0.07, 1.85, GREY.pane, 0, 2.34, 0);
    box(3.7, 1.5, 0.03, GREY.pane, 0, 1.15, -0.82);
    for (const u of [-1.87, 1.87]) box(0.03, 1.5, 1.5, GREY.pane, u, 1.15, 0);
    for (let i = 0; i < 6; i++) {                       // (pushed into one another)
      const u = -1.35 + i * 0.42;
      for (const v of [-0.36, 0.36]) { box(0.36, 0.34, 0.5, GREY.steel, u, 0.76, v); box(0.3, 0.1, 0.42, GREY.frame, u, 0.2, v); }
    }
    for (const v of [-0.36, 0.36]) box(0.05, 0.05, 0.52, hex(K_OF(s).line), 1.0, 1.02, v);
    return [{ x, z, yaw: wyaw, hx: 1.95, hz: 0.9, tall: 2.35 }];
  }

  function* build(s) {
    if (!painted) {
      painted = true;
      yield 'frame';
      const tex = yield* paint();
      yield 'frame';
      jobs.upload(tex);
      yield 'frame';
    }
    const K = KITS[s.b] || KITS[0];
    const p = new Parts(), P = [], N = [], U = [], solids = [];
    // ---- the band round the top of every wall, the line under it on the walls facing the same way as the front
    const F = s.w[s.f] || s.w[0];
    for (const [ax, az, bx, bz, nx, nz, top] of s.w) {
      const len = Math.hypot(bx - ax, bz - az);
      if (len < 1) continue;
      const yaw = Math.atan2(-(bz - az), bx - ax), mx = (ax + bx) / 2, mz = (az + bz) / 2;
      p.box(len + 0.2, 0.9, 0.2, hex(K.band), mx + nx * 0.1, top - 0.45, mz + nz * 0.1, yaw);
      if (nx * F[4] + nz * F[5] > 0.9) p.box(len + 0.2, 0.28, 0.22, hex(K.line), mx + nx * 0.1, top - 1.05, mz + nz * 0.1, yaw);
    }
    if (jobs.late()) yield;
    // ---- the sign where the map's was, a size bigger; the glazed entrance and its canopy under it
    {
      const [x, y, z, yd, w] = s.p, yaw = (yd * Math.PI) / 180, nx = Math.sin(yaw), nz = Math.cos(yaw);
      const [ax, az, bx, bz] = F, L = Math.hypot(bx - ax, bz - az), wyaw = Math.atan2(-(bz - az), bx - ax);
      const bw = K.square ? 3 : Math.min(Math.max(w * 1.4, 4.5), L * 0.7, 10), bh = K.square ? 3 : (bw * H_B) / W_B, ti = Math.max(0, texts.indexOf(s.t));
      const top = F[6], by = Math.min(y, top - 0.9 - bh / 2 - 0.15);
      p.box(bw + 0.16, bh + 0.16, 0.18, GREY.frame, x + nx * 0.1, by, z + nz * 0.1, wyaw);
      // (turned as the wall and the frame behind it: turned as the map's own sign, a quarter of a degree off, one end stood inside the frame)
      quad(P, N, U, x + nx * 0.2, by, z + nz * 0.2, F[4], F[5], bw, bh, (ti % 3) * (W_B + 2), Math.floor(ti / 3) * (H_B + 2), K.square ? H_B : W_B, H_B);
      const at = (x - ax) * (bx - ax) / L + (z - az) * (bz - az) / L;
      const g = world.heightAt(x + nx * 2, z + nz * 2), gl = K.tall ? Math.min(18, Math.max(at, L - at) - bw / 2 - 1) : Math.min(10, L * 0.45);
      const cy = K.tall ? 3.25 : Math.min(3.25, by - bh / 2 - g - 0.35);           // the canopy, under the sign
      // (Lidl's glass stands beside its board, on the longer side)
      const o = K.tall ? (L - at > at ? 1 : -1) * (bw / 2 + 0.6 + gl / 2) : 0;
      const gx = x + (bx - ax) / L * o, gz = z + (bz - az) / L * o;
      if (K.shed) solids.push(...shed(p, s, F, g, wyaw, nx, nz, K.tall ? Math.abs(o) + gl / 2 : cy > 2.6 ? gl / 2 + 0.8 : bw / 2));
      if (cy > 2.6) {
        const gh = K.tall ? Math.max(cy - 0.3, top - 1.5 - g) : cy - 0.3;
        p.box(gl, gh, 0.12, GREY.glass, gx + nx * 0.07, g + gh / 2 + 0.05, gz + nz * 0.07, wyaw);
        for (const sg of K.tall ? [-1, -0.6, -0.2, 0.2, 0.6, 1] : [-1, 0, 1]) p.box(0.12, gh, 0.16, GREY.frame, gx + nx * 0.1 + Math.cos(wyaw) * sg * gl / 2, g + gh / 2 + 0.05, gz + nz * 0.1 - Math.sin(wyaw) * sg * gl / 2, wyaw);
        p.box(gl + (K.tall ? 0.4 : 1.6), 0.3, 1.8, hex(K.canopy), gx + nx * 0.9, g + cy, gz + nz * 0.9, wyaw);
      }
    }
    // ---- the pylon by the road
    if (s.q) {
      const [x, z, yd] = s.q, yaw = (yd * Math.PI) / 180, nx = Math.sin(yaw), nz = Math.cos(yaw), g = world.heightAt(x, z);
      p.box(0.9, 0.5, 0.6, GREY.foot, x, g + 0.25, z, yaw);
      p.box(1.6, 6.4, 0.42, hex(K.pylon), x, g + 3.4, z, yaw);
      const fh = 3.8, fw = (fh * W_F) / H_F;
      for (const sg of [-1, 1]) quad(P, N, U, x + nx * sg * 0.22, g + 4.4, z + nz * sg * 0.22, nx * sg, nz * sg, fw, fh, s.b * (W_F + 4), FACE_Y, W_F, H_F);
      solids.push({ x, z, yaw, hx: 0.8, hz: 0.3, tall: 6.5 });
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
      const d = new THREE.Mesh(geo, boardMat);
      d.matrixAutoUpdate = false;
      group.add(d);
    }
    if (claimed(s)) { s.own = true; s.state = 0; s.job = null; group.traverse((o) => o.geometry?.dispose()); return; }   // (a place built its front meanwhile)
    s.group = group; s.state = 2; s.job = null;
    scene.add(group);
    if (!s.solid) { s.solid = true; yield* world.addSolidsSteps(solids); }
  }

  function drop(s) {
    if (s.group) { scene.remove(s.group); s.group.traverse((o) => o.geometry?.dispose()); s.group = null; }
    s.state = 0;
  }

  return {
    info: () => ({ stores: list ? list.length : 0, built: list ? list.filter((s) => s.state === 2).length : 0, own: list ? list.filter((s) => s.own).length : 0 }),
    update(car) {
      if (!list || !car) return;
      const moved = Math.abs(car.x - lastX) + Math.abs(car.z - lastZ) > 60;
      if (!moved && ++tick % 15) return;
      lastX = car.x; lastZ = car.z;
      const b = busy(), h = b || held();
      for (const s of list) {
        if (s.own) continue;
        if (s.lap && (s.state === 0 ? b : h)) continue;
        const d = Math.hypot(car.x - s.cx, car.z - s.cz);
        if (s.state === 0 && d < NEAR && world.ready(s.cx, s.cz)) {
          if (claimed(s)) { s.own = true; continue; }
          s.state = 1;
          s.job = jobs.add(function* () { yield* build(s); }, `store ${KITS[s.b]?.name || ''}`);
        } else if (s.state === 2 && d < NEAR && claimed(s)) { s.own = true; drop(s); }      // (a place built its front after all)
        else if (s.state === 2 && d > FAR) drop(s);
        else if (s.state === 1 && d > FAR) { s.job?.cancel(); s.job = null; s.state = 0; }
      }
    },
  };
}
