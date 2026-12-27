// The drag strip at Ülenurme (Martin 24 Nov 2026, behind ?drag=1 while it is tried out; the game's side of it is
// src/race/drag.js): a quarter mile marked out on the runway of Tartu Airport, as the yearly Speedest drag there
// is. The cars run west from the start line a little west of the taxiway from the apron, so the 700 m of runway
// beyond the finish are the shutdown area.
//
// What stands there (his photos in drag-strip-refs/, 26 Nov): the black start arch over both lanes, its faces left
// plain for adverts later (the Majoraadi gantry, src/race/arch.js); the christmas tree on the centre line just
// past the line, on its black tarp pyramid; the launches' tyre marks (src/race/dragline.js); cones along the
// lanes' outer edges; the finish line with its boards and the win lights; on the north side a fence hung with
// banners, feather flags and two tents.
//
// All of it is built in one queued job once the car is near and the runway's ground is in, and it is light: one
// small picture for the banners and boards, the lamps one instanced mesh.
import * as THREE from 'three';
import { RW } from '../world/lennujaam.js';
import { frame } from '../world/handbuilt.js';
import { Parts } from './landmarks.js';
import { buildArch } from './arch.js';
import { dragBanner, dragAdReady } from './dragad.js';
import { paintScale } from '../world/paintscale.js';
import { still } from '../still.js';
import { jobs } from '../jobs.js';
import { createCones } from './dragcones.js';
import { tallGrass } from '../world/rpl/tallgrass.js';
import { RICH_TARTU, DATA } from '../city.js';
import { RH } from '../world/lennujaam.js';
import { dragThings, cloth, bannerAt, sailAt } from './dragthings.js';
import { BLEED, runwaySteps, paintMesh } from '../world/runwayfine.js';

export const S_LINE = 1110;                 // the start line on the runway (m from its west threshold)
export const QUARTER = 402.336;             // the quarter mile (m)
export const EIGHTH = QUARTER / 2;
export const FT60 = 18.288, FT330 = 100.584, FT1000 = 304.8;
// d: down the strip from the start line, w: across it, + to the right of a car on the line (north)
export const D = frame(RW.at(S_LINE, 0), [-RW.U[0], -RW.U[1]]);
export const STRIP_YAW = Math.atan2(D.U[0], -D.U[1]);       // a car's heading down the strip
export const LANE_W = 5.5;                  // each lane's middle, either side of the runway's centre line
export const LANES = [LANE_W, -LANE_W];     // 0: the right lane (north), 1: the left
export const EDGE_W = 10.4;                 // the lanes' outer edges
const TREE_D = 3.2;                         // the christmas tree, just past the line on the centre line
// the tree this much lower than it stood until 2 Dec (Martin: "lower a bit ... so it will be visible when the hover
// of the cars is tilting around": the waiting view's swing took its top out of the picture), on a lower pyramid
const TREE_DROP = 0.6;
const ARCH_D = -5;                          // the start arch, just behind the line
const FENCE_W = 24, FENCE_D0 = -45, FENCE_D1 = 215;
export const MID = D.at(QUARTER / 2, 0);    // the strip's middle on the map
const BUILD_R = 900, SHOW_R = 1600;
// Rapla's lit tall grass along both edges of the runway (Martin, 16 Dec 2026: "perhaps also the edges and ends of the drag
// strip should get the sophisticated grass?"; src/world/rpl/tallgrass.js), from GRASS_D0 behind the start line to
// GRASS_D1 past the finish, on green grass only (the taxiways' tarmac and the runway's pale shoulders turn it down), in the colours of the ground photo under
// each tuft (public/data/drag-grass.jpg, tools/race/raadi-grass-colours.py, whose frame this is). Built in the strip's
// own job before it says it is built, so a run waits for it and builds nothing. Tartu's richer look only (`?rich=1`),
// `?tallgrass=0` without.
const STRIP_GRASS = RICH_TARTU && typeof location !== 'undefined' && !/[?&]tallgrass=0/.test(location.search);
const GRASS_D0 = -150, GRASS_D1 = QUARTER + 250;
const SHOULDER = 5;                        // m of pale shoulder beside the runway's asphalt in the photo (21 m from its middle): the band begins there
const GRASS_PIC = { url: `${DATA}drag-grass.jpg`, x0: -778, z0: 10968, res: 0.5 };
// the painted lines' height over the runway: low, as a car's tyres stand on them (they were 8.5 cm up and the finish
// 12 cm until 3 Dec 2026, Martin: "cars seem sunken a bit on the drag strip"); the worn band lies under them (dragline.js)
const LINE_Y = 0.03;

// The strip keeps the runway's crown on purpose (Martin 27 Nov 2026: "the tilt was actually good ... it's there in
// real life, this will make the starts and direction holding important"): each lane falls 1 to 2 % to its outer edge,
// so a car with spinning wheels and nobody steering drifts towards the outside of its lane.

// ---- the pictures
function canvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
function tex(c, repeat = false) {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
// the banners on the fence, the boards and the feather flags: one atlas of cells, u/v from 0..1
const ATLAS = 512;
const BANNERS = [
  ['#111114', '#ffd23a', 'DRAG'], ['#f2f2ee', '#16161a', 'LINNARING'], ['#ff2bd6', '#ffffff', '1/4 MILE'], ['#16161a', '#2ff3ff', 'ÜLENURME'],
  ['#ffd23a', '#111114', '402 M'], ['#2a2c33', '#f2f2ee', 'LINNARING DRAG'], ['#f2f2ee', '#ff2bd6', 'SPEED'], ['#111114', '#f2f2ee', 'TARTU'],
];
// (beside Blender's things: calmer, as printed cloth fades)
const SOFT = [['#322d2c', '#ecd9a8'], ['#e9e4dc', '#352c2a'], ['#b9779f', '#f7efe9'], ['#54635f', '#dfe9e2'], ['#dcc08c', '#352c2a'], ['#7a5f63', '#f3eae2'], ['#dfe3df', '#a4587f'], ['#4d6a68', '#eee6d8']];
const SOFT_FLAGS = ['#d9bd8b', '#a9698f', '#e6e1da', '#8fb6c0', '#3d3634', '#cf8d73'];
// [x, y, w, h] in atlas pixels (before the scale)
const CELL = {
  banner: (i) => [(i % 2) * 256, Math.floor(i / 2) * 64, 256, 64],
  finish: [0, 256, 256, 64], eighth: [256, 256, 256, 64], tree: [0, 320, 128, 32],
  flag: (i) => [128 + i * 64, 320, 64, 192],
};
function atlas(soft = false) {
  const k = paintScale() * (soft ? 1.5 : 1), c = canvas(Math.round(ATLAS * k), Math.round(ATLAS * k)), g = c.getContext('2d');
  g.scale(k, k);
  const text = (s, x, y, w, h, col, size, italic = true) => {
    g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle';
    let f = size;
    g.font = `${italic ? 'italic ' : ''}900 ${f}px Arial, sans-serif`;
    while (g.measureText(s).width > w * 0.86 && f > 8) { f -= 2; g.font = `${italic ? 'italic ' : ''}900 ${f}px Arial, sans-serif`; }
    g.fillText(s, x + w / 2, y + h / 2 + 1);
  };
  BANNERS.forEach(([bg0, fg0, s], i) => {
    const [x, y, w, h] = CELL.banner(i), [bg, fg] = soft ? SOFT[i] : [bg0, fg0];
    g.fillStyle = bg; g.fillRect(x, y, w, h);
    g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(x, y + h - 5, w, 5);
    g.fillStyle = fg; g.fillRect(x + 6, y + 5, 3, h - 10); g.fillRect(x + w - 9, y + 5, 3, h - 10);
    text(s, x, y, w, h, fg, 40);
  });
  { const [x, y, w, h] = CELL.finish; g.fillStyle = '#111114'; g.fillRect(x, y, w, h); for (let i = 0; i < 16; i++) for (let j = 0; j < 2; j++) if ((i + j) % 2) { g.fillStyle = '#f2f2ee'; g.fillRect(x + i * 16, y + (j ? h - 10 : 0), 16, 10); } text('FINISH', x, y + 8, w, h - 16, '#f2f2ee', 34); }
  { const [x, y, w, h] = CELL.eighth; g.fillStyle = '#f2f2ee'; g.fillRect(x, y, w, h); g.strokeStyle = '#111114'; g.lineWidth = 4; g.strokeRect(x + 4, y + 4, w - 8, h - 8); text('1/8 MILE', x, y, w, h, '#111114', 34, false); }
  { const [x, y, w, h] = CELL.tree; g.fillStyle = '#111114'; g.fillRect(x, y, w, h); text('PRE STAGE · STAGE', x, y, w, h, '#f2f2ee', 14, false); }
  ['#ffd23a', '#ff2bd6', '#f2f2ee', '#2ff3ff', '#111114', '#ff6a1f'].forEach((bg0, i) => {
    const [x, y, w, h] = CELL.flag(i), bg = soft ? SOFT_FLAGS[i] : bg0;
    g.fillStyle = bg; g.fillRect(x, y, w, h);
    g.save(); g.translate(x + w / 2, y + h / 2); g.rotate(-Math.PI / 2);
    text(i % 2 ? 'LINNARING' : 'DRAG', -h / 2, -w / 2, h, w, bg0 === '#111114' || bg0 === '#ff2bd6' ? (soft ? '#f3ece4' : '#ffffff') : soft ? '#352c2a' : '#111114', 30);
    g.restore();
  });
  if (soft) weather(g);
  return tex(c);
}
// the cloth's nuance over the whole picture: sun-bleached and shaded patches, faint creases, rain's dust along each foot
function weather(g) {
  let seed = 11;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 70; i++) {
    const x = rnd() * ATLAS, y = rnd() * ATLAS, r = 14 + rnd() * 46, f = g.createRadialGradient(x, y, 0, x, y, r), c = rnd() < 0.5 ? '255,246,238' : '34,28,44';
    f.addColorStop(0, `rgba(${c},0.1)`); f.addColorStop(1, `rgba(${c},0)`);
    g.fillStyle = f; g.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  for (let i = 0; i < 260; i++) { g.fillStyle = rnd() < 0.5 ? 'rgba(255,250,244,0.07)' : 'rgba(24,20,32,0.08)'; g.fillRect(rnd() * ATLAS, rnd() * ATLAS, 0.6 + rnd(), 6 + rnd() * 34); }
  for (let row = 0; row < 4; row++) { const f = g.createLinearGradient(0, row * 64 + 40, 0, row * 64 + 64); f.addColorStop(0, 'rgba(70,58,54,0)'); f.addColorStop(1, 'rgba(70,58,54,0.3)'); g.fillStyle = f; g.fillRect(0, row * 64 + 40, ATLAS, 24); }
}
const uvOf = ([x, y, w, h]) => [x / ATLAS, 1 - (y + h) / ATLAS, (x + w) / ATLAS, 1 - y / ATLAS];

// (the rubber once painted at the launch, a picture 16 m behind the line to 110 m past, went on 3 Dec 2026, Martin: "remove
// the current way of how the darkened patch is added to the drag strip it still looks heavy": what is left are the tyre
// marks of the logged runs, src/race/dragline.js)
function checker() {
  const c = canvas(64, 8), g = c.getContext('2d');
  for (let i = 0; i < 16; i++) for (let j = 0; j < 2; j++) { g.fillStyle = (i + j) % 2 ? '#111114' : '#ecece6'; g.fillRect(i * 4, j * 4, 4, 4); }
  const t = tex(c);
  t.magFilter = THREE.NearestFilter;
  return t;
}

// ---- the lamps of the christmas tree and the finish's win lights: one instanced mesh, a colour each
// (per lane: two pre-stage bulbs, two stage bulbs, three ambers, green, red; then the two win lights)
const LAMP = { pre: [0, 1], stage: [2, 3], amber: [4, 5, 6], green: [7], red: [8] };
const PER_LANE = 9, WIN0 = PER_LANE * 2;
const ON = { pre: 0xfff3c4, stage: 0xfff3c4, amber: 0xffa51f, green: 0x3dff6a, red: 0xff2a2a, win: 0xffe14a };
const OFF = { pre: 0x3a372c, stage: 0x3a372c, amber: 0x3d2a10, green: 0x123a1c, red: 0x3a1212, win: 0x3a3418 };

export function createDragStrip({ world, scene, shadows = true, sound = null, phone = false }) {
  const group = still(new THREE.Group());
  group.visible = false;
  scene.add(group);
  const h = (x, z) => world.heightAt(x, z);
  let built = false, lamps = null, cones = null, seenD = 1e9, banner = null;
  const lampState = new Array(WIN0 + 2).fill(false);
  const lampKind = [];
  for (let l = 0; l < 2; l++) for (const [k, ids] of Object.entries(LAMP)) for (const i of ids) lampKind[l * PER_LANE + i] = k;
  lampKind[WIN0] = lampKind[WIN0 + 1] = 'win';
  const col = new THREE.Color();

  // draped quads on the runway: d0..d1 down the strip, w0..w1 across, cut every `step` metres
  function drape(out, d0, d1, w0, w1, lift, step = 6, uv = null) {
    const n = Math.max(1, Math.ceil((d1 - d0) / step));
    const pt = (d, w) => { const [x, z] = D.at(d, w); return [x, h(x, z) + lift, z]; };
    for (let i = 0; i < n; i++) {
      const da = d0 + (d1 - d0) * i / n, db = d0 + (d1 - d0) * (i + 1) / n;
      const q = [[da, w0], [db, w0], [da, w1], [db, w1]];
      // (wound top up: d runs west, w north. It was wound the other way, facing down, and the strip's lines, rubber and
      // finish checks were never drawn from above: found 2 Dec 2026 when Martin asked for a line at the finish)
      for (const k of [0, 2, 1, 1, 2, 3]) { out.pos.push(...pt(q[k][0], q[k][1])); if (uv) out.uv.push(...uv(q[k][0], q[k][1])); }
    }
  }
  function flat(out, mat) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(out.pos, 3));
    if (out.uv.length) g.setAttribute('uv', new THREE.Float32BufferAttribute(out.uv, 2));
    const nor = new Float32Array(out.pos.length); for (let k = 1; k < nor.length; k += 3) nor[k] = 1;
    g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
    const m = new THREE.Mesh(g, mat); m.receiveShadow = true;
    return m;
  }
  const decal = (o) => ({ polygonOffset: true, polygonOffsetFactor: o, polygonOffsetUnits: o });
  // an upright picture: centre (d, w), y0..y1 above the ground there, wide `len` across, facing the cars coming
  // (-d) or turned to face +w (side); cell: the atlas cell
  function board(out, d, w, len, y0, y1, cell, side = false) {
    const [u0, v0, u1, v1] = uvOf(cell);
    const [x, z] = D.at(d, w), g = h(x, z);
    const half = len / 2;
    // the board's own across: for a board facing the cars it runs along w (from the cars' left to right), for one
    // facing the lanes from the north side it runs along d
    // (u0 on the viewer's left: a car's right is +w, and from the lanes looking north the left is +d)
    const A = side ? (t) => D.at(d - t, w) : (t) => D.at(d, w + t);
    const [ax, az] = A(-half), [bx, bz] = A(half);
    const c = [[ax, g + y0, az, u0, v0], [bx, g + y0, bz, u1, v0], [ax, g + y1, az, u0, v1], [bx, g + y1, bz, u1, v1]];
    for (const k of [0, 1, 2, 2, 1, 3]) { out.pos.push(c[k][0], c[k][1], c[k][2]); out.uv.push(c[k][3], c[k][4]); }
  }

  // a painted stripe in the runway's own worn paint (src/world/runwayfine.js): its corners know how far they are off its middle, the way it is narrow
  function stripe(out, d0, d1, w0, w1, lift, step, ink = 1) {
    const wide = w1 - w0 > d1 - d0, half = Math.min(w1 - w0, d1 - d0) / 2, md = (d0 + d1) / 2, mw = (w0 + w1) / 2, ed = wide ? BLEED : 0, ew = wide ? 0 : BLEED;
    drape({ pos: out.pos, uv: out.ink }, d0 - ed, d1 + ed, w0 - ew, w1 + ew, lift, step, (d, w) => [wide ? d - md : w - mw, half, ink]);
  }

  const shaded = (m) => { m.castShadow = shadows; m.receiveShadow = true; return m; };
  function* build() {
    const fine = yield* runwaySteps();
    const white = { pos: [], uv: [], ink: [] }, chk = { pos: [], uv: [] };
    const line = fine ? stripe : drape;
    // ---- on the runway: the lines
    for (const s of [-1, 1]) line(white, -30, QUARTER + 40, s * EDGE_W - 0.15, s * EDGE_W + 0.15, LINE_Y, 10);
    for (const lw of LANES) {
      line(white, -0.12, 0.12, lw - 4.4, lw + 4.4, LINE_Y, 1);                          // the start line
      for (const at of [FT60, FT330, EIGHTH, FT1000]) for (const s of [-1, 1]) line(white, at - 0.1, at + 0.1, lw + s * 4.9 - 0.5, lw + s * 4.9 + 0.5, LINE_Y, 1);
    }
    // the finish (Martin 2 Dec: "draw a line where the drag finish is"): a white line right across both lanes where the
    // time stops, the noses' line, and a band of half-metre checks just past it (they were 9 cm, grey from afar)
    // (in strips a metre across: one quad over the runway's crown sank under it in the middle, and the old checks with it)
    for (let w = -EDGE_W; w < EDGE_W - 1e-6; w += 1) {
      const w1 = Math.min(EDGE_W, w + 1);
      line(white, QUARTER - 0.2, QUARTER + 0.2, w, w1, LINE_Y + 0.01, 1);
      if (fine) { for (let k = 0; k < 4; k++) stripe(white, QUARTER + 0.2 + 0.5 * (k >> 1), QUARTER + 0.7 + 0.5 * (k >> 1), w + 0.5 * (k & 1), Math.min(w1, w + 0.5 + 0.5 * (k & 1)), LINE_Y + 0.005, 2, (k ^ (k >> 1)) & 1); } else drape(chk, QUARTER + 0.2, QUARTER + 1.2, w, w1, LINE_Y + 0.005, 2, (d, v) => [(v + EDGE_W) / 8, (d - QUARTER - 0.2) / 1]);
    }
    if (jobs.late()) yield;
    if (fine) group.add(paintMesh(white.pos, white.ink));
    else {
      group.add(flat(white, new THREE.MeshLambertMaterial({ color: 0xeaeae4, ...decal(-7) })));
      const ct = checker(); ct.wrapS = ct.wrapT = THREE.RepeatWrapping; ct.repeat.set(1, 1);
      group.add(flat(chk, new THREE.MeshLambertMaterial({ map: ct, ...decal(-8) })));
    }
    yield;

    // ---- the solid things, merged: the tree's stand, the fence, the posts, the tents
    // (Blender's where the file came, dragthings.js: what is solid, the boards and the lamps the same either way)
    const forms = fine ? yield* dragThings(D, h, phone) : null;
    const p = new Parts(), boards = { pos: [], uv: [] }, sheets = { pos: [], uv: [], idx: [] };
    const at = (d, w) => { const [x, z] = D.at(d, w); return [x, h(x, z), z]; };
    const box = (d, w, ld, lw, y0, y1, c) => { const [x, g, z] = at(d, w); p.box(ld, y1 - y0, lw, c, x, g + (y0 + y1) / 2, z, D.YAW); };
    const solids = [];
    const solid = (d, w, hd, hw) => { const [x, z] = D.at(d, w); solids.push({ x, z, yaw: D.YAW, hx: hd, hz: hw }); };
    // the christmas tree: a black tarp pyramid, a post, the lamp housing (its lamps below)
    {
      const [x, g, z] = at(TREE_D, 0);
      const y = -TREE_DROP;
      if (forms) {
        forms.put('tree', TREE_D, 0, forms.CARS);
        // (the start line's timing eyes, by the cones at each lane's outer edge)
        for (const s of [-1, 1]) forms.put('beam', -0.1, s * (EDGE_W - 0.1), forms.CARS);
        group.add(shaded(forms.mesh('drag strip: christmas tree', 420)));
      } else {
      p.add(new THREE.ConeGeometry(0.95, 1.25 + y, 4, 1).rotateY(Math.PI / 4), 0x141417, x, g + (1.25 + y) / 2, z, D.YAW);
      box(TREE_D, 0, 0.12, 0.12, 1.2 + y - 0.05, 1.5 + y, 0x1b1c20);
      box(TREE_D, 0, 0.22, 0.66, 1.45 + y, 3.35 + y, 0x121215);
      box(TREE_D - 0.12, 0, 0.02, 0.6, 1.5 + y, 3.3 + y, 0x1e1f24);
      }
      solid(TREE_D, 0, 0.6, 0.6);
      board(boards, TREE_D - 0.14, 0, 0.62, 3.36 + y, 3.52 + y, CELL.tree);
    }
    // the fence on the north side: panels on feet, a banner along each
    const posts = [];
    for (let d = FENCE_D0; d < FENCE_D1; d += 3.5) {
      const dm = d + 1.75;
      if (forms) {
        const i = Math.floor((d - FENCE_D0) / 3.5);
        posts.push([d, FENCE_W]);
        cloth(sheets, D, h, [dm, FENCE_W], bannerAt(d, FENCE_W, i), phone ? 5 : 14, phone ? 1 : 3, uvOf(CELL.banner(i * 5 % BANNERS.length)));
        continue;
      }
      box(dm, FENCE_W, 3.45, 0.04, 1.95, 2.0, 0x9a9da3);
      box(dm, FENCE_W, 3.45, 0.04, 0.12, 0.17, 0x9a9da3);
      box(d + 0.04, FENCE_W, 0.05, 0.05, 0.1, 2.0, 0x9a9da3);
      box(d + 0.04, FENCE_W, 0.7, 0.24, 0, 0.12, 0x6b6e74);
      board(boards, dm, FENCE_W - 0.04, 3.4, 0.25, 1.15, CELL.banner(Math.floor((d - FENCE_D0) / 3.5) * 5 % BANNERS.length), true);
    }
    for (let d = FENCE_D0; d < FENCE_D1; d += 52) solid(Math.min(d + 26, (d + FENCE_D1) / 2), FENCE_W, Math.min(26, (FENCE_D1 - d) / 2), 0.15);
    if (jobs.late()) yield;
    // feather flags behind the fence, a tent or two by the start
    if (forms) for (const m of forms.copies('fence', posts, 13, forms.ALONG, 260)) group.add(m);
    const flags = { pos: [], uv: [] }, poles = [];
    let fi = 0;
    for (let d = -38; d < 200; d += 23, fi++) {
      const w = FENCE_W + 2.5, [x, g, z] = at(d, w);
      if (forms) { poles.push([d, w]); cloth(sheets, D, h, [d, w], sailAt(d, w, fi), 5, 12, uvOf(CELL.flag(fi % 6))); continue; }
      p.add(new THREE.CylinderGeometry(0.025, 0.035, 4.6, 6), 0x2a2b30, x, g + 2.3, z);
      // the flag: a tall sheet from the pole's top down, bent a little in the wind
      const [u0, v0, u1, v1] = uvOf(CELL.flag(fi % 6));
      const P = (dd, y, u, v) => { const [px, pz] = D.at(d + dd, w + 0.12 * Math.sin(dd * 2.4)); return [px, g + y, pz, u, v]; };
      const c = [P(0, 1.2, u1, v0), P(0.85, 1.6, u0, v0), P(0, 4.5, u1, v1), P(0.85, 4.25, u0, v1)];
      for (const k of [0, 1, 2, 2, 1, 3]) { flags.pos.push(c[k][0], c[k][1], c[k][2]); flags.uv.push(c[k][3], c[k][4]); }
    }
    if (forms) for (const m of forms.copies('feather', poles, 11, forms.ALONG, 500)) group.add(m);
    for (const [d, w, c] of [[-28, 34, 0xf2f2ee], [-14, 35, 0x2a2c33], [6, 34, 0xf2f2ee]]) {
      const [x, g, z] = at(d, w);
      solid(d, w, 1.5, 1.5);
      if (forms) { forms.put('tent', d, w, forms.ALONG, { canopy: c === 0x2a2c33 ? 0x8d93ab : 0xf4eee6 }); continue; }
      for (const [a, b] of [[-1.45, -1.45], [1.45, -1.45], [-1.45, 1.45], [1.45, 1.45]]) box(d + a, w + b, 0.06, 0.06, 0, 2.2, 0x8d9096);
      p.add(new THREE.ConeGeometry(2.15, 1.1, 4, 1, true).rotateY(Math.PI / 4), c, x, g + 2.75, z, D.YAW);
      box(d, w + 1.48, 2.9, 0.03, 1.5, 2.2, c);
    }
    if (forms) { group.add(shaded(forms.mesh('drag strip: tents', 420))); yield; }
    // the finish: a post either side with its board, the win light on top; the eighth mile's boards
    for (const s of [-1, 1]) {
      const w = s * 12.2;
      if (forms) { forms.put('finish', QUARTER, w, forms.CARS); forms.put('eighth', EIGHTH, w, forms.CARS); }
      else {
        box(QUARTER, w, 0.14, 0.14, 0, 4.2, 0x1b1c20);
        box(QUARTER + 0.05, w, 0.12, 0.5, 3.75, 4.25, 0x141417);
        box(EIGHTH, w, 0.1, 0.1, 0, 2.2, 0x6b6e74);
      }
      board(boards, QUARTER - 0.08, w, 2.6, 3.0, 3.65, CELL.finish);
      solid(QUARTER, w, 0.15, 0.15);
      board(boards, EIGHTH - 0.06, w, 1.7, 1.6, 2.02, CELL.eighth);
      solid(EIGHTH, w, 0.1, 0.1);
    }
    if (forms) group.add(shaded(forms.mesh('drag strip: finish')));
    const parts = forms ? null : yield* p.meshSteps(new THREE.MeshLambertMaterial({ vertexColors: true }));
    if (parts) { parts.castShadow = shadows; parts.receiveShadow = true; group.add(parts); }
    yield* world.addSolidsSteps(solids);
    yield 'frame';
    const atl = atlas(!!forms);
    const bm = new THREE.MeshLambertMaterial({ map: atl, side: THREE.DoubleSide });
    const bmesh = new THREE.Mesh(new THREE.BufferGeometry(), bm);
    bmesh.geometry.setAttribute('position', new THREE.Float32BufferAttribute(boards.pos.concat(flags.pos), 3));
    bmesh.geometry.setAttribute('uv', new THREE.Float32BufferAttribute(boards.uv.concat(flags.uv), 2));
    bmesh.geometry.computeVertexNormals();
    group.add(bmesh);
    if (forms) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(sheets.pos, 3));
      g.setAttribute('uv', new THREE.Float32BufferAttribute(sheets.uv, 2));
      g.setIndex(sheets.idx); g.computeVertexNormals();
      const m = new THREE.Mesh(g, bm); m.receiveShadow = true; m.name = 'drag strip: banners and flags';
      group.add(m);
    }
    jobs.upload(atl);
    yield;

    // ---- the cones along the lanes' outer edges and down the middle between the lanes (Martin 2 Dec: "add cones to the
    // middle of the lanes too"); 90 cm on their broad square feet, and a car knocks them flying (3 Dec: src/race/dragcones.js)
    const spots = [];
    const spot = (d, w) => { const [x, z] = D.at(d, w); spots.push([x, z, D.YAW]); };
    for (let d = -24; d <= QUARTER + 30; d += d < 120 ? 15 : 40) for (const s of [-1, 1]) spot(d, s * (EDGE_W + 0.6));
    for (const lw of LANES) for (const s of [-1, 1]) spot(0.6, lw + s * 4.6);
    // (the middle ones start past the tree and its pyramid)
    for (let d = 15; d <= QUARTER + 30; d += d < 120 ? 15 : 40) spot(d, 0);
    cones = createCones({ group, spots, groundY: h, mid: MID, sound, look: forms?.cone() });

    // ---- the lamps: the tree's, facing the cars on the line, and the finish's win lights
    const lampGeo = new THREE.CircleGeometry(1, 14), m4 = new THREE.Matrix4();
    lamps = new THREE.InstancedMesh(lampGeo, new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide }), WIN0 + 2);
    const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.atan2(D.U[0], D.U[1]));
    const sc = new THREE.Vector3(), pos = new THREE.Vector3();
    const put = (i, d, w, y, r) => { const [x, g, z] = at(d, w); pos.set(x, g + y, z); sc.set(r, r, r); lamps.setMatrixAt(i, m4.compose(pos, q, sc)); };
    for (let l = 0; l < 2; l++) {
      // (each lane's lamps on its own side of the tree, as the drivers see it: the right lane's on the right)
      const w = LANES[l] > 0 ? 0.16 : -0.16, d = TREE_D - 0.135, o = l * PER_LANE, y = -TREE_DROP;
      put(o + 0, d, w - 0.07, 3.22 + y, 0.045); put(o + 1, d, w + 0.07, 3.22 + y, 0.045);
      put(o + 2, d, w - 0.07, 3.08 + y, 0.045); put(o + 3, d, w + 0.07, 3.08 + y, 0.045);
      put(o + 4, d, w, 2.83 + y, 0.085); put(o + 5, d, w, 2.6 + y, 0.085); put(o + 6, d, w, 2.37 + y, 0.085);
      put(o + 7, d, w, 2.08 + y, 0.1); put(o + 8, d, w, 1.78 + y, 0.085);
      put(WIN0 + l, QUARTER - 0.05, LANES[l] > 0 ? 12.2 : -12.2, 4.0, 0.2);
    }
    for (let i = 0; i < WIN0 + 2; i++) lamps.setColorAt(i, col.setHex(OFF[lampKind[i]]));
    group.add(lamps);
    yield 'frame';

    // ---- the start arch over both lanes, plain black
    const [ax, az] = D.at(ARCH_D, 0);
    // (lower than the 5.6 m it was: Martin 2 Dec, "make the start arc height lower in drag"; a bus is 3.2 m)
    const arch = buildArch({ group, world, x: ax, z: az, tx: D.U[0], tz: D.U[1], half: 12.4, clear: 4.3, body: forms && shaded(forms.arch()) });
    // the Anderson's banner along its beam, both faces (src/race/dragad.js; its font first)
    for (let i = 0; i < 400 && !dragAdReady(); i++) yield;
    banner = dragBanner(arch, arch.depth);
    // ---- the tall grass beside the runway (STRIP_GRASS above): a straight 'track' down its middle, the runway's half width
    if (STRIP_GRASS) {
      const gP = [], gH = [], gN = [];
      for (let d = GRASS_D0; d <= GRASS_D1; d += 2) { gP.push(D.at(d, 0)); gH.push(RH); gN.push([D.V[0], D.V[1]]); }
      const n = gP.length;
      yield* tallGrass(group, world, { P: gP, HW: gH, NORM: gN, N: n }, (sd, s) => (s >= n - 1 ? null : SHOULDER), { phone, thin: 0.9, pic: GRASS_PIC, tone: 0.68, green: true });
    }
    built = true;
  }

  let wanted = false;
  return {
    group, frame: D,
    get built() { return built; },
    // the lamps of a lane: {pre, stage, amber: [3], green, red}, and the win light (null leaves a lamp as it is)
    tree(lane, st) {
      if (!lamps) return;
      const o = lane * PER_LANE;
      const set = (i, on) => { if (on == null || lampState[i] === on) return; lampState[i] = on; lamps.setColorAt(i, col.setHex((on ? ON : OFF)[lampKind[i]])); lamps.instanceColor.needsUpdate = true; };
      set(o + 0, st.pre); set(o + 1, st.pre); set(o + 2, st.stage); set(o + 3, st.stage);
      if (st.amber) for (let k = 0; k < 3; k++) set(o + 4 + k, st.amber[k]);
      set(o + 7, st.green); set(o + 8, st.red);
      if ('win' in st) set(WIN0 + lane, st.win);
    },
    // the cones: knocked by our car and the others drawn near (src/race/dragcones.js), all up again for a new run
    // (others: a function giving them, asked only while the cones are near enough to be seen knocked)
    cones(car, dt, others) { if (cones && group.visible) cones.update(car, dt, seenD < 700 ? others?.() : null); },
    standCones() { cones?.reset(); },
    get banner() { return banner; },
    get knocked() { return cones?.knocked || 0; },
    update(car, look = null) {
      if (!car) return;
      const c = look || car;
      const dm = Math.hypot(c.x - MID[0], c.z - MID[1]);
      const vis = built && dm < SHOW_R;
      seenD = dm;
      if (!vis && group.visible) cones?.reset();
      group.visible = vis;
      if (built || wanted || dm > BUILD_R) return;
      // (the runway's ground under the whole strip first)
      for (const d of [-40, 0, 100, 200, 300, QUARTER + 30]) { const [x, z] = D.at(d, 0); if (!world.ready(x, z)) return; }
      wanted = true;
      jobs.add(build, 'drag strip');
    },
  };
}
