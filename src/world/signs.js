// Shop signs on the buildings where the shops really are (OpenStreetMap, ODbL), placed by
// tools/realism/signs.py: a lit box sign on the street side of the building, and a pylon at fuel stations.
// Signs are drawn per sector: one texture with all the sector's sign faces, one mesh for the faces and one
// for the boxes and poles. They are scenery only.
import * as THREE from 'three';
import { paintScale } from './paintscale.js';
import { DATA, RIGA } from '../city.js';
import { jobs } from '../jobs.js';
import { frontPacking, packHeight, packPage, paperPage } from './packfront.js';
import { loadFuel, fuelSkip } from './fuel.js';
import { loadStores, storeSkip } from './stores.js';

// [background, text, glow]: rough brand colours, a neon look for everything else
const STYLES = [
  ['#1a0f2e', '#fff0fb', '#ff4fd8'],   // 0 any other shop
  ['#ffffff', '#e30613'],              // 1 Selver
  ['#0057a8', '#ffffff'],              // 2 Coop, Konsum, Maksimarket
  ['#ffffff', '#00594f'],              // 3 Prisma
  ['#e3001b', '#ffffff'],              // 4 Rimi
  ['#ffffff', '#e2231a'],              // 5 Maxima
  ['#0050aa', '#fff000'],              // 6 Lidl
  ['#ffffff', '#ee2e24'],              // 7 Circle K
  ['#ffffff', '#0b3f91'],              // 8 Neste
  ['#ffd400', '#1a1a1a'],              // 9 Olerex
  ['#c8102e', '#ffffff'],              // 10 Alexela
  ['#1a1a1a', '#ffcc00'],              // 11 Terminal
  ['#ffffff', '#00843d'],              // 12 pharmacies
  ['#ffffff', '#d0021b'],              // 13 Hesburger
  ['#da291c', '#ffc72c'],              // 14 McDonald's
  ['#ffffff', '#ee7023'],              // 15 Swedbank
  ['#ffffff', '#41a62a'],              // 16 SEB
  ['#143c8c', '#ffffff'],              // 17 JYSK
  ['#ffffff', '#d4001a'],              // 18 hardware stores
  ['#ffffff', '#e50010'],              // 19 H&M
  // Finland (21 Dec 2026, Hämeenlinna: tools/fin/shops.py; the brand's colours, a small logo where the brand has one)
  ['#3a3b3d', '#ffffff', null, 'k'],   // 20 K-Market
  ['#ffffff', '#e4352b', null, 'k'],   // 21 K-Citymarket
  ['#1f4fa0', '#ffffff', null, 'k'],   // 22 K-Rauta
  ['#ffffff', '#16346e', null, 'k'],   // 23 K-Supermarket
  ['#ffffff', '#1d5fae', null, 's'],   // 24 S-market
  ['#fff4d6', '#e4262c'],              // 25 Sale
  ['#ffffff', '#e2001a'],              // 26 Tokmanni
  ['#ffffff', '#1c3f94', null, 'r'],   // 27 R-kioski
  ['#ffffff', '#333333', null, 'op'],  // 28 OP
  ['#2a7ab8', '#ffffff'],              // 29 Säästöpankki
  ['#e30613', '#ffffff'],              // 30 Teboil
  ['#2f9c3e', '#ffe14a'],              // 31 ABC
  ['#e3051b', '#ffffff'],              // 32 Puuilo
  ['#ffffff', '#d71920'],              // 33 Motonet
  ['#ffffff', '#1b2b63'],              // 34 Intersport
  ['#003755', '#ffffff'],              // 35 Danske Bank
  ['#0f4c9c', '#ffffff'],              // 36 Euronics
  ['#ffffff', '#ff4f00'],              // 37 Power
  ['#ffffff', '#5fb336'],              // 38 Musti ja Mirri
  ['#00954a', '#ffffff'],              // 39 Kotipizza
  ['#00843d', '#ffc600'],              // 40 Subway
  ['#f5ebdc', '#d62300'],              // 41 Burger King
  ['#ffffff', '#e8442a'],              // 42 Vianor
  ['#ffffff', '#00883e'],              // 43 Mehiläinen
  ['#ffffff', '#00539f'],              // 44 Terveystalo
  ['#ffffff', '#b5122e'],              // 45 Pihlajalinna
  ['#ffffff', '#004f9f'],              // 46 LähiTapiola
  ['#0000a0', '#ffffff'],              // 47 Nordea
  ['#ffffff', '#d40000'],              // 48 Toyota
  ['#00a650', '#ffffff'],              // 49 Europcar
  ['#1a3a8f', '#ffd200'],              // 50 Euromaster
  ['#ffffff', '#111111'],              // 51 Marimekko
  ['#0a2240', '#ffffff'],              // 52 Stadium
  ['#ffffff', '#111111'],              // 53 Lindex
  ['#1d1d1b', '#ffffff'],              // 54 Dressmann
  ['#1d2b4f', '#ffffff'],              // 55 Goodman
  ['#ffffff', '#00477f'],              // 56 Clas Ohlson
  ['#00843d', '#ffffff'],              // 57 Hankkija
  ['#ffffff', '#f16a2d'],              // 58 Posti
  ['#ffffff', '#c8102e'],              // 59 Turva
  ['#ffffff', '#c8102e'],              // 60 Rosso
  ['#ffb400', '#e2001a'],              // 61 Kodak Express
  ['#bb162b', '#ffffff'],              // 62 Kia
  ['#ffffff', '#c8102e'],              // 63 Mitsubishi
  ['#ffffff', '#cc0000'],              // 64 Honda
  ['#ffffff', '#a01e2d'],              // 65 Citroën
  ['#1d1d1b', '#ffffff'],              // 66 Peugeot
  ['#2a2c30', '#f1f0ec'],              // 67 any other shop in Finland: a plain dark board
  ['#ffffff', '#00843d', null, '+'],   // 68 (spare: apteekki with its cross)
  ['#ffffff', '#e2001a'],              // 69 St1
  ['#e9e8e4', '#e9e8e4'],              // 70 a closed station: its boards blank
  // Helsinki and Vantaa (24 Dec 2026: tools/hel/shops.py)
  ['#ffdf1c', '#e4261c'],              // 71 Alepa
  ['#ffffff', '#c8102e'],              // 72 Alko
  ['#1f1f1f', '#ffffff'],              // 73 Espresso House
  ['#0b4a3a', '#ffffff'],              // 74 Stockmann
  ['#0c2340', '#7fd13b'],              // 75 Gigantti
  ['#ffffff', '#c60c30'],              // 76 Scandic
  ['#ffffff', '#0d6b3f'],              // 77 Sokos, the Sokos Hotels
  ['#ffffff', '#1b2f6e'],              // 78 Fazer
  ['#e2001a', '#ffffff'],              // 79 Verkkokauppa.com
  ['#2b1d17', '#f3e7d3'],              // 80 Robert's Coffee
  ['#ffffff', '#111111'],              // 81 Normal
  ['#0058a3', '#ffdb00'],              // 82 IKEA
  ['#e2001a', '#ffffff'],              // 83 Bauhaus
  ['#0a3d91', '#ffffff'],              // 84 Biltema
  ['#702082', '#ffffff'],              // 85 Taco Bell
  ['#e4002b', '#ffffff'],              // 86 KFC
  ['#ffffff', '#2f7d3b'],              // 87 Gasum
  ['#ffffff', '#1d4f9c'],              // 88 SEO
  // Riga (24 Dec 2026: tools/riga/shops.py, off street photographs)
  ['#1c3f94', '#ffffff'],              // 89 Virši
  ['#ffffff', '#d71920'],              // 90 Viada
  ['#1b1c1e', '#ffffff'],              // 91 KOOL
  ['#1f4a31', '#ffffff'],              // 92 Straujupīte
  ['#1f3f9a', '#ffffff'],              // 93 Mego
  ['#d4141c', '#ffffff'],              // 94 top!, Spar, Forevers
  ['#00773a', '#ffffff'],              // 95 LaTS
  ['#3fae2a', '#ffffff'],              // 96 Elvi
  ['#ffffff', '#d6145f'],              // 97 aibe
  ['#ffffff', '#d8232a'],              // 98 Depo
  ['#4a4c50', '#ffffff'],              // 99 Kurši
  ['#1597a5', '#ffffff'],              // 100 Drogas
  ['#14285a', '#ffffff', null, 'n'],   // 101 Narvesen
  ['#24439a', '#ffffff', null, 'm'],   // 102 Mēness aptieka
  ['#2a52a0', '#ffffff', null, '+'],   // 103 Latvijas aptieka
  ['#ffffff', '#1c2f6e', null, '+'],   // 104 Benu
  ['#ee7d1a', '#1a1a1a'],              // 105 Latvijas balzams
  ['#0f9a4a', '#ffffff'],              // 106 Banknote
  ['#2a2725', '#f0562a'],              // 107 Caffeine
  ['#2c2723', '#e3b964'],              // 108 LIDO
  ['#ffffff', '#c4122f'],              // 109 Citadele
  ['#ffffff', '#4a1c40'],              // 110 Luminor
  ['#f9b000', '#1d2f6f'],              // 111 Latvijas Pasts
  ['#ffd21e', '#d4141c'],              // 112 Pica Lulū
  ['#ffffff', '#a8151f'],              // 113 Jānis Roze
  ['#ffffff', '#1f4ea1'],              // 114 Pepco
  ['#ffd800', '#1a1a1a'],              // 115 Bite
  ['#6d1f37', '#ffffff'],              // 116 Costa
  ['#0a4da2', '#ffe600'],              // 117 Fix Price
];
const LOGO_INK = { k: '#f47b20', s: '#ffd200', r: '#1c3f94', op: '#ff6a10', '+': '#00843d', n: '#2f62c8', m: '#ffd23e' };
// (12 rows: a page of 1024 x 960 at most. With 50, a sector of the Tallinn Old Town with some 300 shop signs had pages of
// 1024 x 4000, 4 megapixels sent to the graphics card in one frame, and was drawn in one piece of 40 ms: 28 Nov 2026)
const MAX_ROWS = 12;
let ROW = 80, ATLAS_W = 1024;           // (smaller on phones: see paintscale.js)

// draws one sign face into the rectangle (x, y, w, h) of the canvas
function drawFace(c, x, y, w, h, text, style) {
  const [bg, fg, glow, logo] = STYLES[style] || STYLES[0];
  c.fillStyle = bg;
  c.fillRect(x, y, w, h);
  c.strokeStyle = glow || 'rgba(0,0,0,0.25)';
  c.lineWidth = Math.max(2, h * 0.05);
  c.strokeRect(x + c.lineWidth / 2, y + c.lineWidth / 2, w - c.lineWidth, h - c.lineWidth);
  if (logo && w > h * 2.2) {           // the brand's mark at the left, the name in what is left
    drawLogo(c, x + h * 0.12, y + h * 0.12, h * 0.76, logo);
    x += h * 0.9; w -= h * 0.9;
  }
  let size = h * 0.74;
  c.font = `700 ${size}px system-ui, "Helvetica Neue", Arial, sans-serif`;
  const tw = c.measureText(text).width;
  if (tw > w * 0.88) { size *= (w * 0.88) / tw; c.font = `700 ${size}px system-ui, "Helvetica Neue", Arial, sans-serif`; }
  c.textAlign = 'center';
  c.textBaseline = 'middle';
  c.fillStyle = fg;
  if (glow) { c.shadowColor = glow; c.shadowBlur = h * 0.18; }
  c.fillText(text, x + w / 2, y + h / 2 + h * 0.03);
  c.shadowBlur = 0;
}

// a brand's mark in the square (x, y, s): K's orange letter, S-market's yellow tile, R-kioski's and OP's discs, a cross
function drawLogo(c, x, y, s, logo) {
  const ink = LOGO_INK[logo], cx = x + s / 2, cy = y + s / 2;
  c.save();
  c.textAlign = 'center';
  c.textBaseline = 'middle';
  if (logo === 'k') {
    c.fillStyle = ink;
    c.font = `900 ${s * 1.05}px system-ui, "Helvetica Neue", Arial, sans-serif`;
    c.fillText('K', cx, cy + s * 0.04);
  } else if (logo === 's') {
    c.fillStyle = ink; c.fillRect(x, y, s, s);
    c.fillStyle = '#1d5fae'; c.font = `900 italic ${s * 0.86}px system-ui, Arial, sans-serif`;
    c.fillText('S', cx, cy + s * 0.04);
  } else if (logo === '+') {
    c.fillStyle = ink; const t = s * 0.3;
    c.fillRect(cx - t / 2, y, t, s); c.fillRect(x, cy - t / 2, s, t);
  } else if (logo === 'm') {           // (a new moon)
    c.fillStyle = ink; c.beginPath(); c.arc(cx, cy, s * 0.46, 0.6, Math.PI * 2 - 0.6); c.arc(cx + s * 0.3, cy, s * 0.29, Math.PI * 2 - 1.1, 1.1, true); c.fill();
  } else {
    c.fillStyle = ink; c.beginPath(); c.arc(cx, cy, s / 2, 0, Math.PI * 2); c.fill();
    c.fillStyle = '#ffffff'; c.font = `800 ${logo === 'op' ? s * 0.5 : s * 0.7}px system-ui, Arial, sans-serif`;
    c.fillText(logo === 'op' ? 'op' : logo === 'n' ? 'N' : 'R', cx, cy + s * 0.04);
  }
  c.restore();
}

// (what the light on the pavement asks, src/world/alive.js: the list once it is here, and the colour a sign shines in, 0 to 1 a channel:
// its board's where that is light or strong, else its letters')
export const SIGNS = { data: null };
const hexOf = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
export function signLight(style) {
  const [bg, fg] = STYLES[style] || STYLES[0], b = hexOf(bg), f = hexOf(fg), top = (c) => Math.max(c[0], c[1], c[2]);
  const c = top(b) > 0.5 ? b : f, m = top(c) || 1;
  return c.map((v) => v / m);
}

export function createSigns(world) {
  ROW = Math.round(80 * paintScale()); ATLAS_W = Math.round(16 * paintScale()) * 64;   // (a width that can be packed for the card: src/world/packfront.js)
  let data = null;
  const waiting = [];
  const boxMat = new THREE.MeshLambertMaterial({ color: 0x2a2730 });
  const poleMat = new THREE.MeshLambertMaterial({ color: 0x8a8890 });

  // a quad facing "normal" (nx, nz) with centre (x, y, z): positions and uvs pushed onto arrays
  function quad(P, U, x, y, z, nx, nz, w, h, u0, v0, u1, v1) {
    const rx = nz * w / 2, rz = -nx * w / 2, hy = h / 2, xa = x - rx, xb = x + rx, za = z - rz, zb = z + rz, ya = y - hy, yb = y + hy;
    P.push(xa, ya, za, xb, ya, zb, xb, yb, zb, xa, ya, za, xb, yb, zb, xa, yb, za);
    U.push(u0, v0, u1, v0, u1, v1, u0, v0, u1, v1, u0, v1);
  }

  function boxGeo(list, w, h, d, x, y, z, yaw) {
    list.push(new THREE.BoxGeometry(w, h, d).rotateY(yaw).translate(x, y, z).toNonIndexed());
  }

  function merge(geos) {
    if (!geos.length) return null;
    let n = 0;
    for (const g of geos) n += g.attributes.position.count;
    const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3);
    let o = 0;
    for (const g of geos) {
      pos.set(g.attributes.position.array, o * 3);
      nor.set(g.attributes.normal.array, o * 3);
      o += g.attributes.position.count;
      g.dispose();
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
    return geo;
  }

  // (a generator: queued work, a page of sign faces at a time; see src/jobs.js)
  function* build(sector) {
    // (a map square that brought its own signs, src/world/data.js sv files: { list, texts } of its own)
    const own = sector.vec && sector.vec.signs, a = own ? own.list : data.sectors[`${sector.sx}_${sector.sz}`], texts = own ? own.texts : data.texts;
    if (!a) return null;
    const st = data.stride;
    const group = new THREE.Group();
    const owned = [];
    // faces: a wall sign has one, a pylon two (front and back)
    const faces = [];
    const frames = [], poles = [];
    const one = (kind, x, y, z, yawDeg, w, h, text, style) => {
      const yaw = yawDeg * Math.PI / 180;
      const nx = Math.sin(yaw), nz = Math.cos(yaw);
      if (kind === 0) {
        boxGeo(frames, w + 0.12, h + 0.12, 0.14, x - nx * 0.02, y, z - nz * 0.02, yaw);
        faces.push({ x: x + nx * 0.055, y, z: z + nz * 0.055, nx, nz, w, h, text, style });
      } else {
        const top = y + 5.2;
        boxGeo(poles, 0.22, 5.2 - h / 2, 0.22, x, y + (5.2 - h / 2) / 2, z, yaw);
        boxGeo(frames, w + 0.2, h + 0.2, 0.32, x, top, z, yaw);
        faces.push({ x: x + nx * 0.165, y: top, z: z + nz * 0.165, nx, nz, w, h, text, style });
        faces.push({ x: x - nx * 0.165, y: top, z: z - nz * 0.165, nx: -nx, nz: -nz, w, h, text, style });
      }
    };
    for (let i = 0; i < a.length; i += st) {
      if (jobs.late()) yield;
      if (world.signSkip && world.signSkip(a[i + 1], a[i + 3])) continue;   // drawn by hand instead (e.g. a name painted on the wall)
      if (a[i] === 1 && (a[i + 8] >= 7 && a[i + 8] <= 11 || RIGA && a[i + 8] >= 89 && a[i + 8] <= 92) && data.fuelSkip(a[i + 1], a[i + 3])) continue;   // a dressed station's own pylon instead (fuel.js)
      if ((a[i + 8] === 1 || a[i + 8] === 2 || RIGA && a[i + 8] >= 4 && a[i + 8] <= 6) && data.storeSkip(a[i + 1], a[i + 3])) continue;   // a dressed store's own sign and pylon instead (stores.js)
      one(a[i], a[i + 1], a[i + 2], a[i + 3], a[i + 4], a[i + 5], a[i + 6], texts[a[i + 7]], a[i + 8]);
    }
    // more of a shop's signs than the map has, put up by hand (world.signMore, e.g. kuuni.js: the taproom's on two
    // more sides of its kiosk): { x, y, z, yaw (degrees), w, h, text, style, kind }
    for (const e of world.signMore?.(`${sector.sx}_${sector.sz}`) || []) one(e.kind || 0, e.x, e.y, e.z, e.yaw, e.w, e.h, e.text, e.style || 0);
    // faces alike (a pylon's back, a shop's sign on two walls) share one picture: only the first of them is packed,
    // and the others are drawn with its picture, in its texture
    const firsts = [], alike = new Map();
    for (const f of faces) {
      f.pw = Math.min(ATLAS_W, Math.max(ROW, Math.round(ROW * f.w / f.h)));
      const key = `${f.style}|${f.pw}|${f.text}`, same = alike.get(key);
      if (same) same.copies.push(f);
      else { f.copies = []; alike.set(key, f); firsts.push(f); }
    }
    // shelf-pack the faces into textures of ROW px high rows
    let k = 0;
    while (k < firsts.length) {
      const rows = [];
      let cx = ATLAS_W;
      const start = k;
      for (; k < firsts.length; k++) {
        const f = firsts[k], pw = f.pw;
        if (cx + pw > ATLAS_W) {
          if (rows.length >= MAX_ROWS) break;
          rows.push([]); cx = 0;
        }
        f.px = cx; f.row = rows.length - 1;
        rows[rows.length - 1].push(f);
        cx += pw + 2;
      }
      const packing = frontPacking();
      let cv = paperPage(ATLAS_W, packing ? packHeight(rows.length * ROW, Infinity) : rows.length * ROW);      // (packed, painted: src/world/packfront.js)
      const c = cv.getContext('2d', packing ? { willReadFrequently: true } : undefined);
      const P = [], U = [];
      for (let j = start; j < k; j++) {
        if (jobs.late()) yield;
        const f = firsts[j];
        drawFace(c, f.px, f.row * ROW, f.pw, ROW, f.text, f.style);
        const u0 = (f.px + 0.5) / ATLAS_W, u1 = (f.px + f.pw - 0.5) / ATLAS_W;
        const v1 = 1 - (f.row * ROW + 0.5) / cv.height, v0 = 1 - ((f.row + 1) * ROW - 0.5) / cv.height;
        for (const q of [f, ...f.copies]) quad(P, U, q.x, q.y, q.z, q.nx, q.nz, q.w, q.h, u0, v0, u1, v1);
        if (jobs.late()) yield;
      }
      // (on a computer the page packed for the card and its canvas let go, as the house fronts' pages are)
      const got = yield* packPage(cv);
      while (got.tex === undefined) yield 'wait';
      let tex = got.tex;
      cv = got.cv;
      if (tex) { tex.anisotropy = 4; cv.width = cv.height = 0; }
      if (!tex) { tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4; }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
      const mat = new THREE.MeshBasicMaterial({ map: tex });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.matrixAutoUpdate = false;
      group.add(mesh);
      owned.push(geo, mat, tex);
      if (k < firsts.length) yield;
    }
    for (const [list, mat] of [[frames, boxMat], [poles, poleMat]]) {
      if (jobs.late()) yield;
      const geo = merge(list);
      if (!geo) continue;
      const mesh = new THREE.Mesh(geo, mat);
      mesh.matrixAutoUpdate = false;
      group.add(mesh);
      owned.push(geo);
    }
    group.userData.dispose = () => { for (const o of owned) o.dispose(); };
    return group.children.length ? group : null;
  }

  Promise.all([fetch(`${DATA}signs.json`).then((r) => r.json()), loadFuel(), loadStores()]).then(([d, f, st]) => {
    SIGNS.data = data = d;
    data.fuelSkip = fuelSkip(f);
    data.storeSkip = storeSkip(st);
    for (const f of waiting.splice(0)) f();
  }).catch(() => { /* no signs baked: play without them */ });

  // attach(sector, add) calls add(group) once the sector's signs exist (now, or when the data arrives)
  return (sector, add) => {
    const run = () => {
      if (sector.state !== 'ready' || !(data.sectors[`${sector.sx}_${sector.sz}`] || (sector.vec && sector.vec.signs))) return;
      jobs.add(function* () {
        const g = yield* build(sector);
        if (!g) return;
        if (sector.state === 'ready') add(g); else g.userData.dispose();
      }, 'shop signs');
    };
    if (data) run(); else waiting.push(run);
  };
}
