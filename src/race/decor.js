// Track furniture: glowing chevron boards hovering over each corner (pointing the way to turn)
// and a start/finish gantry with a chequered line across Küüni. Built as the ground loads.
import * as THREE from 'three';
import { TARTU, PARNU, RAPLA, RIGA, HML, HEL, TOOME_PREVIEW, BUILT_UP } from '../city.js';
import { fader } from './fade.js';
import { fogBlack } from '../fogblack.js';
import { kitNow, tinted } from '../world/blenderkit.js';
import { paintScale } from '../world/paintscale.js';

// Audru (Pärnu): the game's black gantry stands over the line there (src/world/prn/audru.js; Martin 5 Dec 2026: "Also add
// our black gantry"), so the line gets no posts of light, and no START · FINISH banner either ("you can remove ... the
// start finish text with the racing checkers"): the chequered band on the road and the race's finish halo stay
// (clear: m under the gantry's beam, as buildArch makes it)
// Rapla's KART line too since 19 Dec 2026 (src/world/rpl/kart.js; Martin: "replace it with the current halo gantry")
// And Biķernieki's line in Riga: the circuit's own steel beam stands over it (src/world/riga/biksides.js)
// And Ahvenisto's since 26 Dec 2026 (src/world/hml/gantry.js; Martin: "ad our good old black gantry over the whole track"), Helsinki Thunder's the same evening (src/world/hel/thundergantry.js)
const ON_ARCH = PARNU || HML || HEL ? { clear: 4.6 } : RAPLA ? { clear: 4.3 } : RIGA ? { clear: 5.1 } : null;

const TURN = 0.5;              // radians of heading change over ~30 m that count as a corner

// (k: how fine, paintScale() for a big one; a shadow's blur is in the canvas's own pixels, so its painter takes k too)
function canvasTex(w, h, draw, k = 1) {
  const c = document.createElement('canvas'), g = c.getContext('2d');
  c.width = Math.round(w * k); c.height = Math.round(h * k);
  if (k !== 1) g.scale(k, k);
  draw(g, w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

// three chevrons pointing right, glowing pink on a faint dark plate
// the finish halo's picture: a glowing cyan frame, fading upwards to pink (the lap's finish and the Raadi stage's)
export function haloTex() {
  return canvasTex(128, 64, (g, w, h) => {
    const f = g.createLinearGradient(0, h, 0, 0);
    f.addColorStop(0, 'rgba(47,243,255,0.55)'); f.addColorStop(0.55, 'rgba(47,243,255,0.22)'); f.addColorStop(1, 'rgba(255,43,214,0.18)');
    g.fillStyle = f; g.fillRect(0, 0, w, h);
    g.shadowColor = '#2ff3ff'; g.shadowBlur = 8; g.strokeStyle = '#2ff3ff'; g.lineWidth = 6;
    g.strokeRect(4, 4, w - 8, h - 8);
  });
}

// the Raadi finish arch's sheet of light (src/race/arch.js): the halo's fill without its frame, the arch's own
// line of light round the opening being the frame (Martin 26 Nov: "fill the neon glow to fit inside of it exactly")
export function glowTex() {
  return canvasTex(4, 64, (g, w, h) => {
    const f = g.createLinearGradient(0, h, 0, 0);
    f.addColorStop(0, 'rgba(47,243,255,0.62)'); f.addColorStop(0.55, 'rgba(47,243,255,0.28)'); f.addColorStop(1, 'rgba(255,43,214,0.24)');
    g.fillStyle = f; g.fillRect(0, 0, w, h);
  });
}

// the column of light over the stage's start, fading out up into the sky (1 px = 1 m of 256).
// Bluish cyan all the way up (Martin 26 Nov: "Make it in some color, the bluish cyan-like perhaps"): it was cyan
// only at the foot and pink above, added to the picture as light, and against the pink sky that read as a pale
// column of no colour. It is laid over the picture now (raadi.js), so the sky behind takes its colour.
export function beamTex() {
  return canvasTex(8, 256, (g, w, h) => {
    const f = g.createLinearGradient(0, h, 0, 0);
    f.addColorStop(0, 'rgba(45,215,255,0.42)'); f.addColorStop(0.05, 'rgba(35,200,255,0.36)');
    f.addColorStop(0.4, 'rgba(35,180,255,0.28)'); f.addColorStop(1, 'rgba(45,150,255,0)');
    g.fillStyle = f; g.fillRect(0, 0, w, h);
  });
}

// the ring of light round the foot of that column, lying along the ground (2.4 m high): a bright line at the
// ground, gone a metre and a half up. It is what stays of the column at the lights and through a run.
export function ringTex() {
  return canvasTex(4, 64, (g, w, h) => {
    const f = g.createLinearGradient(0, h, 0, 0);
    f.addColorStop(0, 'rgba(120,240,255,0.95)'); f.addColorStop(0.07, 'rgba(70,225,255,0.7)'); f.addColorStop(0.2, 'rgba(45,205,255,0.32)');
    f.addColorStop(0.6, 'rgba(40,190,255,0.08)'); f.addColorStop(1, 'rgba(40,190,255,0)');
    g.fillStyle = f; g.fillRect(0, 0, w, h);
  });
}

// the start circle lying on the ground, what shows of the column while a car is on the start (Martin 26 Nov: "when
// on stage start, instead of showing the whole halo column, just show it on the ground as a somewhat filled
// circle"): a light fill, so the road and the skid marks show through, and a bright rim
export function discTex() {
  return canvasTex(128, 128, (g, w, h) => {
    const f = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    f.addColorStop(0, 'rgba(45,205,255,0.22)'); f.addColorStop(0.7, 'rgba(45,205,255,0.3)'); f.addColorStop(0.86, 'rgba(60,215,255,0.36)');
    f.addColorStop(0.94, 'rgba(120,240,255,0.92)'); f.addColorStop(0.985, 'rgba(70,225,255,0.4)'); f.addColorStop(1, 'rgba(45,205,255,0)');
    g.fillStyle = f; g.fillRect(0, 0, w, h);
  });
}

export function chevronTex() {
  // (no backdrop: the boards are added light, and a faint fill under the arrows came out as a pale box once the haze
  // coloured it, Martin 17 Dec 2026 at Majoraadi: "this squarish background overlay")
  return canvasTex(512, 192, (g, w, h) => {
    g.lineJoin = 'round'; g.lineCap = 'round';
    for (const [blur, col, lw] of [[28, 'rgba(255,43,214,0.9)', 30], [0, '#ffd6f4', 14]]) {
      g.shadowColor = '#ff2bd6'; g.shadowBlur = blur;
      g.strokeStyle = col; g.lineWidth = lw;
      for (let k = 0; k < 3; k++) {
        const x = 110 + k * 130;
        g.beginPath(); g.moveTo(x, 40); g.lineTo(x + 70, h / 2); g.lineTo(x, h - 40); g.stroke();
      }
    }
  });
}

// the first board the player sees from the spawn: a big LAP START billboard on two posts at the
// first left turn, with left chevrons (Martin, 21 Nov: no line under it, the text sits in the middle)
function startBoardTex() {
  const fine = paintScale();
  return canvasTex(1024, 432, (g, w, h) => {
    g.fillStyle = 'rgba(18,6,43,0.82)';
    g.fillRect(0, 0, w, h);
    // chequered strips top and bottom
    for (let i = 0; i < 32; i++) for (let j = 0; j < 2; j++) {
      g.fillStyle = (i + j) % 2 ? 'rgba(20,9,46,0.95)' : 'rgba(244,240,255,0.9)';
      g.fillRect(i * 32, j * 16, 32, 16);
      g.fillRect(i * 32, h - 32 + j * 16, 32, 16);
    }
    g.lineJoin = 'round'; g.lineCap = 'round';
    g.strokeStyle = '#ff2bd6'; g.shadowColor = '#ff2bd6'; g.shadowBlur = 22 * fine; g.lineWidth = 8;
    g.strokeRect(10, 42, w - 20, h - 84);
    // three chevrons pointing left
    for (const [blur, col, lw] of [[26, 'rgba(255,43,214,0.95)', 26], [0, '#ffd6f4', 12]]) {
      g.shadowBlur = blur * fine; g.strokeStyle = col; g.lineWidth = lw;
      for (let k = 0; k < 3; k++) {
        const x = 120 + k * 62;
        g.beginPath(); g.moveTo(x, 140); g.lineTo(x - 52, 216); g.lineTo(x, 292); g.stroke();
      }
    }
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = 'italic 900 128px "Avenir Next", "Futura", "Trebuchet MS", sans-serif';
    g.shadowColor = '#ff2bd6'; g.shadowBlur = 0;
    g.fillStyle = '#ff2bd6'; g.fillText('LAP START', 626, 232);      // hot offset shadow
    g.shadowColor = '#2ff3ff'; g.shadowBlur = 20 * fine;
    g.fillStyle = '#2ff3ff'; g.fillText('LAP START', 620, 226);
  }, fine);
}

function checkerTex(nx, ny) {
  return canvasTex(nx * 32, ny * 32, (g) => {
    for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
      g.fillStyle = (i + j) % 2 ? '#14092e' : '#f4f0ff';
      g.fillRect(i * 32, j * 32, 32, 32);
    }
  });
}

function bannerTex() {
  return canvasTex(1024, 128, (g, w, h) => {
    for (let i = 0; i < 32; i++) for (let j = 0; j < 4; j++) {
      g.fillStyle = (i + j) % 2 ? 'rgba(20,9,46,0.85)' : 'rgba(244,240,255,0.85)';
      if (i < 3 || i > 28) g.fillRect(i * 32, j * 32, 32, 32);
    }
    g.fillStyle = 'rgba(18,6,43,0.75)';
    g.fillRect(96, 0, w - 192, h);
    g.font = 'italic 900 78px "Avenir Next", "Futura", "Trebuchet MS", sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.shadowColor = '#ff2bd6'; g.shadowBlur = 24;
    g.fillStyle = '#2ff3ff';
    g.fillText('START · FINISH', w / 2, h / 2 + 4);
  });
}

// The Lai -> Vabaduse -> Emajõe junction is two left turns in a row. Since its outline follows the rebuilt
// kerbs (19 Nov) the second, by the bridge, measures sharper, but the corner board and the corner
// clearing (SPECIAL 920 in trackside.js) belong at the first, the turn off Lai.
const PINNED = TARTU ? [920] : [];

export function findCorners(track) {
  const { P, N } = track;
  const head = (i) => {
    const a = P[(i - 8 + N) % N], b = P[i], c = P[(i + 8) % N];
    let d = Math.atan2(c[1] - b[1], c[0] - b[0]) - Math.atan2(b[1] - a[1], b[0] - a[0]);
    return Math.atan2(Math.sin(d), Math.cos(d));
  };
  const turn = Array.from({ length: N }, (_, i) => head(i));
  const out = [];
  for (let i = 0; i < N; i++) {
    const a = turn[i];
    if (Math.abs(a) < TURN) continue;
    let peak = true;
    for (let k = -20; k <= 20 && peak; k++) if (Math.abs(turn[(i + k + N) % N]) > Math.abs(a)) peak = false;
    if (peak) out.push({ i, dir: Math.sign(a) });        // +1: right turn (z is south), -1: left
  }
  // corners placed by hand: they replace whatever the search found within 20 points of them
  for (const p of PINNED) {
    const k = out.findIndex((c) => Math.min(Math.abs(c.i - p), N - Math.abs(c.i - p)) <= 20);
    const c = { i: p, dir: Math.sign(turn[p]) };
    if (k >= 0) out[k] = c; else out.push(c);
  }
  out.sort((a, b) => a.i - b.i);
  return out;
}

const START_LEFT = 7;                  // metres the START LINE billboard sits left of its old spot
const START_BACK = 12;                 // and metres further on, past the corner (Martin, 19 Nov: 10-15 m back)

// where the big START LINE billboard stands: beyond the outside kerb of the first corner after the spawn
// (a left turn), on two posts (Martin, 2026-11-17: moved left towards the road so the trees on the right no longer hide it)
export function startBoardSpot(track, corners = findCorners(track)) {
  const { P, HW, N, tan } = track;
  const sp = track.spawnI ?? 0;
  const c = corners.reduce((b, k) => (((k.i - sp + N) % N) < ((b.i - sp + N) % N) ? k : b), corners[0]);
  if (!c || c.dir >= 0) return null;
  const tin = tan[(c.i - 14 + N) % N], [px, pz] = P[c.i];
  const ox = -tin[1], oz = tin[0];                          // outward side of the left turn
  const o2 = HW[c.i] + 3.2 - START_LEFT, back = HW[c.i] * 0.4 + START_BACK;
  return { corner: c, x: px + tin[0] * back + ox * o2, z: pz + tin[1] * back + oz * o2, yaw: Math.atan2(-tin[0], -tin[1]) };
}

export function createDecor(track, world) {
  const { P, HW, N, tan } = track;
  const group = new THREE.Group();          // corner boards: shown with the kerb glow
  const fixed = new THREE.Group();          // the start/finish gantry: always shown
  const glow = (map, opacity = 1) => fogBlack(new THREE.MeshBasicMaterial({
    map, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.FrontSide, fog: true,
  }));
  const chev = chevronTex();
  const matR = glow(chev);
  const chevL = chev.clone(); chevL.repeat.x = -1; chevL.offset.x = 1; chevL.wrapS = THREE.RepeatWrapping; chevL.needsUpdate = true;
  const matL = glow(chevL);
  const boardGeo = new THREE.PlaneGeometry(4.2, 1.6);

  const items = [];
  // the first corner after the spawn gets the START · FINISH board
  const corners = findCorners(track);
  const sp = track.spawnI ?? 0;
  const first = corners.reduce((b, c) => (((c.i - sp + N) % N) < ((b.i - sp + N) % N) ? c : b), corners[0]);
  const startTex = startBoardTex();
  // the billboard is not additive: it has to read as a solid sign in daylight
  // (its distance kept where the picture is built up over several frames: src/temporal.js goes by it)
  const matStart = new THREE.MeshBasicMaterial({ map: startTex, transparent: true, depthWrite: BUILT_UP, side: THREE.DoubleSide, fog: true });
  for (const c of corners) {
    // the board stands at the corner, over the outside kerb, facing the cars coming in
    const iin = (c.i - 14 + N) % N;
    const tin = tan[iin];
    const [px, pz] = P[c.i];
    const ox = tin[1] * c.dir, oz = -tin[0] * c.dir;        // outward side of the turn (left of travel for a right turn)
    const off = HW[c.i] * 0.55;
    // (Tallinn: no big board. Its first left turn is Kose into Lükati, a corner of the lap, not its start)
    if (c === first && c.dir < 0 && TARTU) {
      const { x, z, yaw } = startBoardSpot(track, corners);
      items.push({ x, z, yaw, big: true, mesh: null, phase: 0 });
      continue;
    }
    items.push({
      x: px + tin[0] * HW[c.i] * 0.6 + ox * off, z: pz + tin[1] * HW[c.i] * 0.6 + oz * off,
      yaw: Math.atan2(-tin[0], -tin[1]),     // plane normal (+z local) points back along the approach
      mat: c.dir > 0 ? matR : matL, geo: boardGeo, mesh: null, phase: c.i * 0.37,
    });
  }

  const BW = 12, BH = BW * 432 / 1024, LIFT = 4.6;      // billboard size and clearance (m)
  const postMat = new THREE.MeshBasicMaterial({ color: 0x2a1450, fog: true });
  const postGlow = fogBlack(new THREE.MeshBasicMaterial({ color: 0xff2bd6, transparent: true, opacity: 0.6, depthWrite: false, blending: THREE.AdditiveBlending, fog: true }));
  // Blender's steel for the gantry and the LAP START board (tools/tartu/blender/kit.py; the remaster alone, ?fin=1 in Tartu):
  // a unit of it into a group, its lamps lit. Null where the plain shapes stay. Only for the eye: neither was ever solid.
  const kit = TOOME_PREVIEW ? kitNow() : null;
  const steelMat = kit && new THREE.MeshLambertMaterial({ vertexColors: true }), lampMat = kit && new THREE.MeshBasicMaterial({ color: 0xffe9c8 });
  function steel(unit, x, y, z, yaw) {
    if (!kit?.head.units[unit]) return null;
    const g = new THREE.Group();
    for (const [piece, mat] of [['steel', steelMat], ['light', lampMat]]) {
      if (!kit.head.units[unit].pieces[piece]) continue;
      const m = new THREE.Mesh(tinted(kit, unit, { [piece]: 0xffffff }), mat);
      m.castShadow = m.receiveShadow = piece === 'steel';
      m.userData.within = 170;                              // (tubes a few centimetres thick: past that the glowing posts and the board are what is seen)
      g.add(m);
    }
    g.position.set(x, y, z); g.rotation.y = yaw;
    return g;
  }
  function buildBig(it) {
    const g = new THREE.Group();
    const y0 = world.topAt(it.x, it.z, 0);
    g.position.set(it.x, y0, it.z);
    g.rotation.y = it.yaw;
    const fine = steel('lapboard', 0, 0, 0, 0);
    const sign = new THREE.Mesh(new THREE.PlaneGeometry(BW, BH), matStart);
    sign.position.y = LIFT + BH / 2;
    sign.renderOrder = 3;
    g.add(sign);
    if (fine) {
      g.add(fine);
      for (const sx of [-1, 1]) {                           // (a neon tube up the front of each column)
        const strip = new THREE.Mesh(new THREE.BoxGeometry(0.07, LIFT - 0.6, 0.07), postGlow);
        strip.position.set(sx * BW * 0.36, LIFT / 2, -0.15);
        g.add(strip);
      }
      it.mesh = g;
      fixed.add(g);
      return;
    }
    const back = new THREE.Mesh(new THREE.BoxGeometry(BW + 0.3, BH + 0.3, 0.12), postMat);
    back.position.set(0, LIFT + BH / 2, -0.1);
    g.add(back);
    for (const sx of [-1, 1]) {
      const H = LIFT + BH;
      const post = new THREE.Mesh(new THREE.BoxGeometry(0.32, H, 0.32), postMat);
      post.position.set(sx * BW * 0.36, H / 2 - 0.4, -0.2);
      g.add(post);
      const strip = new THREE.Mesh(new THREE.BoxGeometry(0.08, LIFT, 0.34), postGlow);
      strip.position.set(sx * BW * 0.36, LIFT / 2 - 0.2, -0.2);
      g.add(strip);
    }
    it.mesh = g;
    fixed.add(g);                // always shown, like the start gantry
  }

  function buildBoard(it) {
    if (it.big) return buildBig(it);
    const m = new THREE.Mesh(it.geo, it.mat);
    it.y = world.topAt(it.x, it.z, 0) + 3.4;
    m.position.set(it.x, it.y, it.z);
    m.rotation.y = it.yaw;
    m.renderOrder = 3;
    it.mesh = m;
    group.add(m);
  }

  // start/finish: chequered band across the road and a glowing gantry over it
  const st = { x: P[0][0], z: P[0][1], t: tan[0], hw: HW[0], built: false, halo: null, haloOn: false };
  function buildStart() {
    st.built = true;
    const yaw = Math.atan2(st.t[0], st.t[1]);               // local +z along the direction of travel
    const width = st.hw * 2 + 1;
    const nx = Math.round(width / 1.2);
    const y0 = world.topAt(st.x, st.z, 0);
    const band = new THREE.Mesh(new THREE.PlaneGeometry(width, 2.4), new THREE.MeshBasicMaterial({
      map: checkerTex(nx, 2), transparent: true, opacity: 0.85, depthWrite: false, fog: true,
      polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4,
    }));
    band.rotation.order = 'YXZ'; band.rotation.set(-Math.PI / 2, yaw, 0);
    // (the band lies in the road's own tilt where the ground falls to one side at the line: Rapla's kart track 0.9 %,
    // the Audru circuit 1.7 %; a level band stood clear of the low side and cut into the high one. A street the map has
    // levelled reads none, and the band lies as it did)
    const ax = Math.cos(yaw), az = -Math.sin(yaw), reach = st.hw * 0.8;
    const fall = Math.atan2(world.topAt(st.x + ax * reach, st.z + az * reach, 0) - world.topAt(st.x - ax * reach, st.z - az * reach, 0), 2 * reach);
    if (Math.abs(fall) > 0.003 && Math.abs(fall) < 0.06) band.quaternion.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), -fall));
    band.position.set(st.x, y0 + 0.08, st.z);
    band.renderOrder = 3;
    fixed.add(band);
    // posts at both kerbs
    const postMat = fogBlack(new THREE.MeshBasicMaterial({ color: 0xff2bd6, transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending, fog: true }));
    const H = 6.2;
    const rx = Math.cos(yaw), rz = -Math.sin(yaw);           // across the road
    const truss = ON_ARCH || Math.abs(width - 15) > 0.01 ? null : steel('gantry', st.x, y0, st.z, yaw);
    if (truss) fixed.add(truss);
    for (const s of ON_ARCH ? [] : [-1, 1]) {
      const px = st.x + rx * (width / 2 + 0.3) * s, pz = st.z + rz * (width / 2 + 0.3) * s;
      if (truss) fixed.add(steel('gantryfoot', px, world.topAt(px, pz, 0), pz, yaw));
      const post = new THREE.Mesh(new THREE.BoxGeometry(truss ? 0.13 : 0.35, H, truss ? 0.13 : 0.35), postMat);       // (a tube of light up the middle of a truss tower)
      post.position.set(px, world.topAt(px, pz, 0) + H / 2, pz);
      fixed.add(post);
    }
    // the finish halo (online race, Martin 2026-11-21): a glowing frame from the road up to the
    // banner, shown while a race is on its way to the finish; one small texture, one plane
    const ht = haloTex();
    // up to the underside of the black START · FINISH banner (its centre H - 0.6, its height (width + 0.6) / 8)
    const hh = ON_ARCH ? ON_ARCH.clear - 0.05 : H - 0.6 - (width + 0.6) / 16;
    st.halo = new THREE.Mesh(new THREE.PlaneGeometry(width + 0.6, hh), new THREE.MeshBasicMaterial({
      map: ht, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: true,
    }));
    st.halo.rotation.y = yaw;
    st.halo.position.set(st.x, y0 + hh / 2, st.z);
    st.halo.renderOrder = 4;
    st.halo.visible = st.haloOn;
    fixed.add(st.halo);
    const bt = ON_ARCH ? null : bannerTex();
    for (const back of ON_ARCH ? [] : [0, 1]) {
      const b = new THREE.Mesh(new THREE.PlaneGeometry(width + 0.6, (width + 0.6) / 8), new THREE.MeshBasicMaterial({ map: bt, transparent: true, depthWrite: false, fog: true }));
      b.rotation.y = yaw + (back ? 0 : Math.PI);
      const off = (truss ? 0.21 : 0.05) * (back ? -1 : 1);      // (before and behind the truss)
      b.position.set(st.x - st.t[0] * off, y0 + H - 0.6, st.z - st.t[1] * off);
      b.renderOrder = 3;
      fixed.add(b);
    }
  }

  const haloFade = fader();
  return {
    group, fixed,
    update(x, z, time) {
      if (!st.built && Math.hypot(st.x - x, st.z - z) < 800 && world.ready(st.x, st.z)) buildStart();
      for (const it of items) {
        if (!it.mesh) {
          if (Math.hypot(it.x - x, it.z - z) < 700 && world.ready(it.x, it.z)) buildBoard(it);
          continue;
        }
        if (!it.big) it.mesh.position.y = it.y + Math.sin(time * 1.6 + it.phase) * 0.18;
      }
      const pulse = 0.75 + 0.25 * Math.sin(time * 3);
      matR.opacity = matL.opacity = pulse;
      // (in and out over a second, src/race/fade.js)
      if (st.halo) { const k = haloFade(st.haloOn); st.halo.visible = k > 0; if (k > 0) st.halo.material.opacity = k * (0.75 + 0.25 * Math.sin(time * 5)); }
    },
    finishHalo(on) { st.haloOn = !!on; },
  };
}
