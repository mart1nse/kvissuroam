// What lives on Malmi's drag strip (26 Dec 2026; Martin, with a picture of the gate on the closed airfield's runway: "perhaps a
// slightly simplified drag race here? ... just showing the last races history in some way ... some halo on
// the ground on either of the start places"). All that stands still there is the car place's own Blender recipe
// (tools/hel/blender/cars_malmi.py: the gate with its dark tree and two dark boards, the lines, the finish's gate and board).
// Here is what changes:
//  - two halos on the ground, one a start place: drive into one and the car is put on that lane's line, and asked what for
//    (src/race/drag.js). Where somebody waits, the free one beats slowly;
//  - the lamps of the tree and the two win lamps on the finish's gate;
//  - what the boards say: LAST RACES and THE LAST PAIR under the gate, that pair again past the finish. One picture for all three,
//    painted again only when a race is in or somebody begins to wait, in the work queue, and sent once;
//  - the rubber worn into both lanes' first metres (malmirubber.js);
//  - cones along the lanes' edges, which our car and others knock over (dragcones.js).
// The same face as dragstrip.js towards drag.js. Nothing solid: what a car meets is the recipe's.
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { fogBlack } from '../fogblack.js';
import { paintScale } from '../world/paintscale.js';
import { fader } from './fade.js';
import { createCones } from './dragcones.js';
import { malmiRubber } from './malmirubber.js';
import { COURSE, D, FINISH, LANES, MID, STRIP } from './dragcourse.js';

const BUILD_R = 700, SHOW_R = 1100;         // m from the strip's middle: built, shown
const GATE_D = 8;                           // the gate, m past the line (the recipe's GS - SL), and its foot's height is the ground's there
const BOX = { d0: -12, d1: 0.4, hw: 2.7 };  // a start place on the ground (drag.js BOX_D0, BOX_HW)
const PINK = 0xff9cc4, CYAN = 0x8fe4f2;     // the left lane's colour and the right one's, as on the gate
const COL = [CYAN, PINK];                   // by lane: 0 right, 1 left
const GLOW = [0x3cc6ff, 0xff64b0];          // the halos' own: added to the pale runway the pastels came out cream
const ON = { pre: 0xfff3c4, stage: 0xfff3c4, amber: 0xffa51f, green: 0x3dff6a, red: 0xff2a2a, win: 0xffe14a };
const OFF = { pre: 0x3a372c, stage: 0x3a372c, amber: 0x3d2a10, green: 0x123a1c, red: 0x3a1212, win: 0x3a3418 };
// a lane's lamps on the hung tree: [kind, m to the side of the column's middle, m over its foot, radius]
const TREE = [['pre', -0.09, 2.38, 0.055], ['pre', 0.09, 2.38, 0.055], ['stage', -0.09, 2.2, 0.055], ['stage', 0.09, 2.2, 0.055],
  ['amber', 0, 1.86, 0.15], ['amber', 0, 1.47, 0.15], ['amber', 0, 1.08, 0.15], ['green', 0, 0.66, 0.16], ['red', 0, 0.25, 0.15]];
const PER_LANE = TREE.length, WIN0 = PER_LANE * 2, TREE_Y = 3.55, TREE_W = 0.25;

// ---- the boards' picture: [x, y, w, h] of each of the three on it, in its own points (before paintScale)
const PW = 880, PH = 772, LIST = [0, 0, PW, 260], PAIR = [0, 260, PW, 260], FAR = [0, 520, 546, 252];
const FONT = "'Russo One', 'Arial Black', sans-serif";
const css = (hex) => `#${hex.toString(16).padStart(6, '0')}`;
const f3 = (v) => (Number.isFinite(v) ? v.toFixed(3) : '–');
const why = (s) => (s.red ? 'RED LIGHT' : s.foul ? 'OUT OF LANE' : s.nc ? 'NOT COUNTED' : s.dnf ? 'NO FINISH' : '');

function paintBoards(c, k, list, wait) {
  c.setTransform(k, 0, 0, k, 0, 0);
  c.fillStyle = '#191426'; c.fillRect(0, 0, PW, PH);
  c.textBaseline = 'middle';
  const say = (text, x, y, size, col, align = 'left', room = 0) => {
    c.font = `${size}px ${FONT}`; c.textAlign = align; c.fillStyle = col;
    let t = text;
    if (room) while (t.length > 2 && c.measureText(t).width > room) t = `${t.slice(0, -2).trimEnd()}…`;
    c.fillText(t, x, y);
  };
  const edge = ([x, y, w, h], a, b) => {
    const g = c.createLinearGradient(x, 0, x + w, 0); g.addColorStop(0, a); g.addColorStop(1, b);
    c.strokeStyle = g; c.lineWidth = 5; c.strokeRect(x + 7, y + 7, w - 14, h - 14);
  };
  const pink = css(PINK), cyan = css(CYAN), dim = '#a99fc0', white = '#fdf6ff', gold = '#ffd38a';
  // the last races, the newest first: who won, over whom, the winner's time
  const [lx, ly, lw] = LIST;
  edge(LIST, pink, cyan);
  say('LAST RACES', lx + 28, ly + 34, 26, gold); say(COURSE.dist, lx + lw - 28, ly + 34, 22, dim, 'right');
  const rows = list.slice(0, 4);
  rows.forEach((e, i) => {
    const y = ly + 78 + i * 45, s = e.l.map((r, lane) => r && { ...r, lane }).filter(Boolean).sort((a, b) => (b.win || 0) - (a.win || 0)), [a, b] = s;
    c.fillStyle = 'rgba(255, 255, 255, 0.05)'; if (i % 2 === 0) c.fillRect(lx + 16, y - 21, lw - 32, 42);
    say(a.name.toUpperCase(), lx + 28, y, 30, css(COL[a.lane]), 'left', 300);
    if (b) { say(a.win ? 'BEAT' : 'AND', lx + 344, y, 18, dim); say(b.name.toUpperCase(), lx + 410, y, 26, css(COL[b.lane]), 'left', 280); } else say('PRACTICE', lx + 344, y, 18, dim);
    const no = why(a);
    say(no || f3(a.et), lx + lw - 28, y, no ? 20 : 32, no ? '#ff9a9a' : white, 'right');
  });
  if (!rows.length) { say('NO RACES YET', lx + lw / 2, ly + 118, 46, white, 'center'); say('BE THE FIRST', lx + lw / 2, ly + 172, 28, dim, 'center'); }
  // the last pair, each on their own lane's side; before anybody has raced, or while somebody waits, what to do instead
  const last = list[0], pair = (x, y, w, h, big) => {
    [1, 0].forEach((lane, i) => {
      const s = last.l[lane], half = w / 2, cx = x + half * (i + 0.5), no = s && why(s);
      if (!s) { say(i ? 'RIGHT LANE' : 'LEFT LANE', cx, y + h * 0.5, 20, '#5d5474', 'center'); return; }
      say(s.name.toUpperCase(), cx, y + h * 0.13, 28 * big, css(COL[lane]), 'center', half - 40);
      say(no || f3(s.et), cx, y + h * 0.47, (no ? 38 : 68) * big, no ? '#ff9a9a' : white, 'center', half - 30);
      const rt = s.rt == null ? '' : `R/T ${s.rt < 0 ? '−' : ''}${Math.abs(s.rt).toFixed(3)}`, v = Number.isFinite(s.vq) ? `${Math.round(s.vq)} KM/H` : '';
      say([rt, v].filter(Boolean).join('  ·  '), cx, y + h * 0.8, 21 * big, dim, 'center', half - 30);
      if (s.win && last.l[1 - lane]) { c.fillStyle = gold; c.fillRect(cx - 36 * big, y + h * 0.9 - 2, 72 * big, 5); }
    });
    c.fillStyle = 'rgba(255, 255, 255, 0.14)'; c.fillRect(x + w / 2 - 1, y + 14, 2, h - 30);
  };
  const [px, py, pw] = PAIR;
  edge(PAIR, pink, cyan);
  if (wait) {
    say(`${wait.name.toUpperCase()} WAITS`, px + pw / 2, py + 92, 56, css(COL[wait.lane]), 'center', pw - 70);
    say(`DRIVE INTO THE ${wait.lane ? 'RIGHT' : 'LEFT'} HALO TO RACE`, px + pw / 2, py + 172, 34, white, 'center', pw - 70);
  } else if (last) {
    say(last.l[0] && last.l[1] ? 'THE LAST PAIR' : 'THE LAST RUN', px + 28, py + 34, 26, gold); say('DRIVE INTO A HALO TO RACE', px + pw - 28, py + 34, 20, dim, 'right');
    pair(px + 14, py + 56, pw - 28, 192, 1);
  } else {
    say('DRIVE INTO A HALO', px + pw / 2, py + 96, 52, white, 'center');
    say('WAIT  ·  CHALLENGE  ·  PRACTICE', px + pw / 2, py + 170, 30, gold, 'center');
  }
  const [fx, fy, fw, fh] = FAR;
  if (last) pair(fx + 8, fy + 16, fw - 16, fh - 30, 0.95);
  else say(COURSE.dist, fx + fw / 2, fy + fh / 2, 64, white, 'center');
}

// a start place's picture: a soft frame with three arrows up the strip (the lower half), and the low light that stands on its edge
function haloTex() {
  const w = 256, c = document.createElement('canvas'); c.width = c.height = w;
  const g = c.getContext('2d'), h = w / 2;
  const round = (m, r) => { g.beginPath(); g.roundRect(m, h + m, w - 2 * m, h - 2 * m, r); };
  g.fillStyle = '#000'; g.fillRect(0, 0, w, w);
  g.save(); g.beginPath(); g.rect(0, h, w, h); g.clip();
  round(10, 16); g.fillStyle = 'rgba(255, 255, 255, 0.13)'; g.fill();
  for (const [lw, a] of [[18, 0.12], [11, 0.2], [6, 0.4], [3, 1]]) { round(10, 16); g.lineWidth = lw; g.strokeStyle = `rgba(255, 255, 255, ${a})`; g.stroke(); }
  g.lineCap = g.lineJoin = 'round';
  for (let i = 0; i < 3; i++) {
    const x = 78 + i * 40, a = 0.3 + 0.25 * i;
    for (const [lw, b] of [[14, 0.25], [7, 1]]) { g.lineWidth = lw; g.strokeStyle = `rgba(255, 255, 255, ${a * b})`; g.beginPath(); g.moveTo(x, h + 40); g.lineTo(x + 22, h + 64); g.lineTo(x, h + 88); g.stroke(); }
  }
  g.restore();
  const up = g.createLinearGradient(0, h - 2, 0, 4); up.addColorStop(0, 'rgba(255, 255, 255, 0.62)'); up.addColorStop(0.35, 'rgba(255, 255, 255, 0.2)'); up.addColorStop(1, 'rgba(255, 255, 255, 0)');
  g.fillStyle = up; g.fillRect(0, 0, w, h - 1);
  const t = new THREE.CanvasTexture(c); t.anisotropy = 4;
  return t;
}

export function createMalmiStrip({ world, scene, sound = null }) {
  const group = new THREE.Group();
  group.name = 'malmi drag'; group.visible = false;
  scene.add(group);
  const col = new THREE.Color(), kinds = [...TREE, ...TREE].map((l) => l[0]).concat('win', 'win'), state = new Array(WIN0 + 2).fill(false);
  // is the strip's own ground in? (asked before each step of the build too: src/jobs.js `there`)
  const GROUND = [-30, 0, FINISH / 2, FINISH, FINISH + 24].map((d) => D.at(d, 0)), there = () => { for (let i = 0; i < GROUND.length; i++) if (!world.ready(GROUND[i][0], GROUND[i][1])) return false; return true; };
  let built = false, wanted = false, lamps = null, cones = null, seenD = 1e9, tex = null, ctx = null, scale = 1;
  const halos = [];
  let hist = null, wait = null, painted = null, painting = false, paintAt = 0;
  const h = (x, z) => world.heightAt(x, z);
  const signature = () => `${(hist?.list || []).slice(0, 4).map((e) => e.id).join()}|${wait ? `${wait.name}${wait.lane}` : ''}`;

  function* build() {
    // ---- the lamps, all of them one piece; the drivers look up the strip, so they face the start
    const back = Math.atan2(-D.U[0], -D.U[1]), q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), back);
    const at = (d, w, y) => { const [x, z] = D.at(d, w); return new THREE.Vector3(x, y, z); }, ground = (d, w = 0) => h(...D.at(d, w));
    const m4 = new THREE.Matrix4(), sc = new THREE.Vector3();
    lamps = new THREE.InstancedMesh(new THREE.CircleGeometry(1, 14), new THREE.MeshBasicMaterial({ color: 0xffffff }), WIN0 + 2);
    lamps.name = 'malmi drag lamps';
    const gy = ground(GATE_D), put = (i, d, w, y, r) => lamps.setMatrixAt(i, m4.compose(at(d, w, y), q, sc.set(r, r, r)));
    for (let l = 0; l < 2; l++) {
      TREE.forEach(([, u, y, r], i) => put(l * PER_LANE + i, GATE_D - 0.14, Math.sign(LANES[l]) * TREE_W + u, gy + TREE_Y + y, r));
      put(WIN0 + l, FINISH + 1.2 - 0.27, Math.sign(LANES[l]) * 8.9, ground(FINISH + 1.2) + 3.81, 0.27);
    }
    for (let i = 0; i < WIN0 + 2; i++) lamps.setColorAt(i, col.setHex(OFF[kinds[i]]));
    lamps.computeBoundingSphere();
    group.add(lamps);
    yield;

    // ---- the halos: the ground's own shape under them, 3 cm over it, and a light as high as a kerb standing on their edge
    const map = haloTex();
    for (let l = 0; l < 2; l++) {
      const P = [], T = [], I = [], n = 6, w0 = LANES[l] - BOX.hw, w1 = LANES[l] + BOX.hw, HGT = 0.55, m = 10 / 256, um = m * (BOX.d1 - BOX.d0), wm = 2 * m * (w1 - w0);
      const v = (d, w, y, s, t) => { const [x, z] = D.at(d, w); P.push(x, h(x, z) + y, z); T.push(s, t); return P.length / 3 - 1; };
      const quad = (a, b, c, d) => I.push(a, b, c, a, c, d);
      for (let i = 0; i <= n; i++) { const s = i / n, d = BOX.d0 + s * (BOX.d1 - BOX.d0); v(d, w0, 0.03, s, 0.5); v(d, w1, 0.03, s, 0); }
      for (let i = 0; i < n; i++) quad(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
      const a0 = BOX.d0 + um, a1 = BOX.d1 - um, b0 = w0 + wm, b1 = w1 - wm;
      for (const [da, wa, db, wb] of [[a0, b0, a1, b0], [a1, b0, a1, b1], [a1, b1, a0, b1], [a0, b1, a0, b0]]) quad(v(da, wa, 0.03, 0, 0.505), v(db, wb, 0.03, 1, 0.505), v(db, wb, HGT, 1, 0.98), v(da, wa, HGT, 0, 0.98));
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setIndex(I);
      // (three.js makes a program of its own for a shape without normals)
      g.setAttribute('normal', new THREE.Float32BufferAttribute(P.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3));
      const mesh = new THREE.Mesh(g, fogBlack(new THREE.MeshBasicMaterial({ map, color: GLOW[l], transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: true })));
      mesh.name = 'malmi drag halo'; mesh.renderOrder = 5; mesh.visible = false; mesh.userData.within = 420;
      group.add(mesh);
      halos[l] = { mesh, fade: fader(), beat: fader() };
      yield;
    }

    // ---- the boards: one picture, three sheets of it
    scale = Math.min(1, paintScale());
    const cv = document.createElement('canvas'); cv.width = Math.round(PW * scale); cv.height = Math.round(PH * scale);
    ctx = cv.getContext('2d');
    // (the game's own letters first, a few seconds at most)
    let font = false; const asked = performance.now();
    document.fonts?.load(`30px 'Russo One'`).then(() => { font = true; }, () => { font = true; });
    while (!font && performance.now() - asked < 4000) yield 'wait';
    yield 'frame';
    painted = signature(); paintBoards(ctx, scale, hist?.list || [], wait);
    tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4; tex.userData.keepImage = true;      // (painted again: repaint below)
    const P = [], T = [], I = [], N = [];
    // (a sheet w wide from y0 to y1, its middle at d, across, turned by yaw round the upright from facing the start)
    const sheet = ([x, y, w, t], d, across, y0, y1, wide, off, turn = 0) => {
      const a = back + turn, r = [Math.cos(a), -Math.sin(a)], f = [Math.sin(a), Math.cos(a)], [cx, cz] = D.at(d, across), k = P.length / 3;
      for (const [s, up] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) {
        P.push(cx + r[0] * s * wide / 2 + f[0] * off, up ? y1 : y0, cz + r[1] * s * wide / 2 + f[1] * off); N.push(f[0], 0, f[1]);
        T.push((x + (s > 0 ? w : 0)) / PW, 1 - (y + (up ? 0 : t)) / PH);
      }
      I.push(k, k + 1, k + 2, k, k + 2, k + 3);
    };
    sheet(LIST, GATE_D, -4.5, gy + 3.91, gy + 5.99, 6.88, 0.09);
    sheet(PAIR, GATE_D, 4.5, gy + 3.91, gy + 5.99, 6.88, 0.09);
    const by = ground(FINISH + 11, -12.8);
    sheet(FAR, FINISH + 11, -12.8, by + 1.8, by + 4.2, 5.2, 0.11, THREE.MathUtils.degToRad(6));
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setIndex(I);
    const boards = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: tex }));
    boards.name = 'malmi drag boards';
    group.add(boards);
    yield;

    // ---- cones along both edges, clear of the gates' feet; none between the lanes, where the gate hangs its tree instead
    const spots = [];
    for (let d = 22; d < FINISH - 4; d += 30) for (const s of [-1, 1]) { const [x, z] = D.at(d, s * (STRIP.half * 2 + 0.9)); spots.push([x, z, D.YAW]); }
    cones = createCones({ group, spots, groundY: h, mid: MID, sound });
    built = true;
    hist?.load?.();
    yield;
    yield* malmiRubber(group, { D, h });
  }

  // painted anew a while after the last time, and only while it can be seen
  function* repaint() {
    yield 'frame';
    painted = signature(); paintBoards(ctx, scale, hist?.list || [], wait);
    yield 'frame';
    tex.needsUpdate = true;
    jobs.upload(tex);
    painting = false;
  }

  return {
    group, frame: D,
    get built() { return built; },
    get banner() { return null; },
    get knocked() { return cones?.knocked || 0; },
    // the race history the boards are read from (draghist.js), and who waits on their own just now ({ name, lane } or null)
    boards(from) { hist = from; if (built) hist?.load?.(); },
    waits(w) { wait = w; },
    // a lane's lamps: { pre, stage, amber: [3], green, red }, and the win lamp (null leaves a lamp as it is)
    tree(lane, st) {
      if (!lamps) return;
      const o = lane * PER_LANE;
      const set = (i, on) => { if (on == null || state[i] === on) return; state[i] = on; lamps.setColorAt(i, col.setHex((on ? ON : OFF)[kinds[i]])); lamps.instanceColor.needsUpdate = true; };
      set(o, st.pre); set(o + 1, st.pre); set(o + 2, st.stage); set(o + 3, st.stage);
      if (st.amber) for (let k = 0; k < 3; k++) set(o + 4 + k, st.amber[k]);
      set(o + 7, st.green); set(o + 8, st.red);
      if ('win' in st) set(WIN0 + lane, st.win);
    },
    // a start place's halo: on (it takes a car now, or ours stands in it), beat (somebody waits on the other lane)
    halo(lane, on, beat) {
      const b = halos[lane];
      if (!b) return;
      const v = b.fade(on), k = b.beat(on && beat);
      b.mesh.visible = v > 0.004;
      if (b.mesh.visible) b.mesh.material.opacity = v * (0.42 + 0.4 * k * (0.5 + 0.5 * Math.sin(performance.now() / 260)));
    },
    cones(car, dt, others) { if (cones && group.visible) cones.update(car, dt, seenD < 400 ? others?.() : null); },
    standCones() { cones?.reset(); },
    update(car, look = null) {
      if (!car) return;
      const c = look || car, dm = Math.hypot(c.x - MID[0], c.z - MID[1]);
      seenD = dm;
      const vis = built && dm < SHOW_R;
      if (!vis && group.visible) cones?.reset();
      group.visible = vis;
      const now = performance.now();
      if (vis && !painting && dm < 420 && now - paintAt > 1500) { paintAt = now; if (signature() !== painted) { painting = true; jobs.add(repaint, 'drag boards'); } }
      if (built || wanted || dm > BUILD_R) return;
      if (!there()) return;
      wanted = true;
      jobs.add(build, 'malmi drag', there);
    },
  };
}
