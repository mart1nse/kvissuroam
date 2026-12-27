// Round Tartu Kaubamaja: the lime trees and the steel railing of the Riia median, the low platform benches on the plaza by the
// car park, the TOREPOOD poster on the Küüni face (Martin, 18 and 25 Nov, from his street views of 2023-24). The department
// store itself, open to drive through since 26 Dec 2026, is tools/tartu/blender/kaubamaja.py (src/world/tartu/malls.js).
// Frame: a runs from the roof's west corner along the Küüni face, b from there along the park face.
import * as THREE from 'three';
import { Parts, BOX } from '../race/landmarks.js';
import { realTreeKit } from './scenery.js';
import { roundAll } from '../still.js';
import { paintScale } from './paintscale.js';
import { medianShift } from './keskustee.js';
import { jobs } from '../jobs.js';
import { posterPlane } from './adverts.js';
import { winbaumLot } from './winbaum.js';
import { canvasPage, frontPacking, packHeight, paperPage, realCanvas } from './packfront.js';

const O = [1659.6, 3088.7];                              // west corner of the roof (game x, z)
const UA = [0.6943, 0.7197], UB = [0.7189, -0.6951];     // along Küüni (to the south corner), along the park face (to the north corner)
const LA = 78.1, LB = 105.2, INSET = 4.5;                // roof size, how far the body stands back
const CENTRE = [1724, 3080];
const COL = { wood: 0xc79a6a, steel: 0xb9bcc6 };
const at = (a, b) => [O[0] + UA[0] * a + UB[0] * b, O[1] + UA[1] * a + UB[1] * b];

// two of its sides, each seen from outside: p0 is the left end at the roof edge, d runs to the right, n points out
const SIDES = {
  kuuni: { p0: at(0, 0), d: UA, n: [-UB[0], -UB[1]] },
  riia: { p0: at(LA, 0), d: UB, n: UA },
};
for (const S of Object.values(SIDES)) {
  S.yaw = Math.atan2(-S.d[1], S.d[0]);
  S.at = (s, out = 0) => [S.p0[0] + S.d[0] * s + S.n[0] * out, S.p0[1] + S.d[1] * s + S.n[1] * out];
}

function rnd(seed) {
  let s = seed * 9301 + 49297;
  return () => { s = (s * 9301 + 49297) % 233280; return s / 233280; };
}

// a canvas painted in metres: s along the wall, y up from y0
export function painter(len, y0, y1, ppm) {
  ppm *= paintScale();
  let cw = Math.min(4096, Math.max(4, Math.round(len * ppm))), ch = Math.max(4, Math.round((y1 - y0) * ppm));
  // (packed for the card on a computer: sides its mipmaps can go down from, src/world/packfront.js)
  const packing = frontPacking();
  if (packing) { cw = packHeight(cw, 4096); ch = packHeight(ch, 4096); }
  const c = paperPage(cw, ch);
  const g = c.getContext('2d', packing ? { willReadFrequently: true } : undefined), kx = c.width / len, ky = c.height / (y1 - y0);
  const X = (s) => s * kx, Y = (y) => (y1 - y) * ky;
  const P = {
    g, kx, ky, X, Y,
    rect(s0, s1, a, b, fill) { g.fillStyle = fill; g.fillRect(X(s0), Y(b), (s1 - s0) * kx, (b - a) * ky); },
    // glazing with mullions every `mx` m and rails every `my` m
    glass(s0, s1, a, b, fill = '#5b6b86', mx = 1.5, my = 1.9, line = '#aeb6c8') {
      P.rect(s0, s1, a, b, fill);
      const sh = g.createLinearGradient(0, Y(b), 0, Y(a));
      sh.addColorStop(0, 'rgba(190,170,230,0.30)'); sh.addColorStop(1, 'rgba(20,24,40,0.25)');
      g.fillStyle = sh; g.fillRect(X(s0), Y(b), (s1 - s0) * kx, (b - a) * ky);
      for (let s = s0; s <= s1 + 0.01; s += mx) P.rect(s - 0.04, s + 0.04, a, b, line);
      for (let y = a; y <= b + 0.01; y += my) P.rect(s0, s1, y - 0.04, y + 0.04, line);
    },
    // horizontal boards
    boards(s0, s1, a, b, fill, line, step = 0.28) {
      P.rect(s0, s1, a, b, fill);
      for (let y = a; y < b; y += step) P.rect(s0, s1, y, y + 0.03, line);
      for (let s = s0 + 2.4; s < s1; s += 2.4) P.rect(s - 0.02, s + 0.02, a, b, line);
    },
    disc(s, y, r, fill) { g.fillStyle = fill; g.beginPath(); g.ellipse(X(s), Y(y), r * kx, r * ky, 0, 0, 6.2832); g.fill(); },
    ring(s, y, r, w, stroke) { g.strokeStyle = stroke; g.lineWidth = w * ky; g.beginPath(); g.ellipse(X(s), Y(y), r * kx, r * ky, 0, 0, 6.2832); g.stroke(); },
    line(pts, w, stroke) { g.strokeStyle = stroke; g.lineWidth = w * ky; g.lineCap = 'butt'; g.beginPath(); pts.forEach(([s, y], k) => (k ? g.lineTo(X(s), Y(y)) : g.moveTo(X(s), Y(y)))); g.stroke(); },
    text(str, s, y, h, fill, font = '600', align = 'center') {
      g.save(); g.translate(X(s), Y(y)); g.scale(kx / ky, 1);
      g.fillStyle = fill; g.font = `${font} ${h * ky}px "Helvetica Neue", Arial, sans-serif`; g.textAlign = align; g.textBaseline = 'middle';
      g.fillText(str, 0, 0); g.restore();
    },
    // upright text reading bottom to top
    vtext(str, s, y, h, fill, font = '600') {
      g.save(); g.translate(X(s), Y(y)); g.rotate(-Math.PI / 2);
      g.fillStyle = fill; g.font = `${font} ${h * ky}px "Helvetica Neue", Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText(str, 0, 0); g.restore();
    },
    // (in a queued build: `yield* P.textureSteps()`)
    textureSteps() { return canvasPage(c); },
    texture() {
      const t = new THREE.CanvasTexture(realCanvas(c));
      t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
      return t;
    },
  };
  return P;
}

// where the TOREPOOD poster hangs on the Küüni face, by the lap start: s0..s1 along the body wall, a..b over
// the forecourt (416 x 592, so 6.6 m by 9.4 m)
const KUUNI_POSTER = [0.9, 7.5, 5.2, 14.6], FORECOURT = 4.86;

export function createKaubamaja(scene, world, { shadows = true } = {}) {
  const group = new THREE.Group();
  scene.add(group);
  let built = false;

  function* build() {
    built = true;
    const p = new Parts(), solids = [];
    const h = (x, z) => world.heightAt(x, z);
    // the TOREPOOD poster on the Küüni face: the poster's corner of the shared advert atlas, no texture of its
    // own; clicking it opens the shop like the ones in the bus shelters
    {
      const S = SIDES.kuuni, [s0, s1, a, b] = KUUNI_POSTER;
      const m = posterPlane(s1 - s0, b - a);
      const [x, z] = S.at(INSET + (s0 + s1) / 2, -INSET + 0.12);
      m.position.set(x, FORECOURT + (a + b) / 2, z);
      m.rotation.y = S.yaw;
      group.add(m);
    }

    // ---- platform benches on the plaza
    yield;
    {
      // low platform benches on the plaza by the car park, as on the orthophoto and Street View: off the racing
      // line of the last corner (Martin, 19 Nov), each (a, b) in the roof frame: a along Küüni, b along the park face
      for (const [a, b] of [[-21, 1.5], [-25.5, -1], [-28.5, 3.5], [-32.5, 0], [-36.5, 3.2]]) {
        const [x, z] = at(a, b), y = h(x, z), yaw = SIDES.kuuni.yaw;
        if (winbaumLot(x, z, 2.2, 2)) continue;            // (room for the Winbaum cabin, unless ?winbaum=0)
        p.box(3.8, 0.1, 1.7, COL.wood, x, y + 0.42, z, yaw);
        p.box(3.5, 0.38, 1.45, 0x55525e, x, y + 0.18, z, yaw);
        solids.push({ x, z, yaw, hx: 1.9, hz: 0.85 });
      }
    }

    // ---- the Riia median: a steel railing along its Kaubamaja edge and a row of young limes
    yield;
    {
      // the median's line bends 1.65 m out at the Küüni end to meet the median past the crossing (medianShift)
      const S = SIDES.riia, OUT = 18.9, list = [], M = (s, o) => S.at(s, o + medianShift(s));
      const s0 = 6, s1 = LB - 5, n = Math.round((s1 - s0) / 2.5), posts = [];
      for (let k = 0; k <= n; k++) {
        const s = s0 + (s1 - s0) * k / n, [x, z] = M(s, OUT - 1.1), y = h(x, z);
        p.box(0.07, 1.05, 0.07, COL.steel, x, y + 0.52, z, S.yaw);
        posts.push([x, y, z]);
      }
      // the rails from post to post, so they follow the ground and the bend
      for (let k = 0; k < n; k++) {
        const [xa, ya, za] = posts[k], [xb, yb, zb] = posts[k + 1], l = Math.hypot(xb - xa, zb - za);
        for (const yy of [0.55, 1.02]) {
          const rail = BOX(Math.hypot(l, yb - ya), 0.06, 0.06); rail.rotateZ(Math.atan2(yb - ya, l));
          p.add(rail, COL.steel, (xa + xb) / 2, (ya + yb) / 2 + yy, (za + zb) / 2, Math.atan2(-(zb - za), xb - xa));
        }
        if (k % 4 === 0) { const e = posts[Math.min(n, k + 4)], m = posts[k]; solids.push({ x: (m[0] + e[0]) / 2, z: (m[2] + e[2]) / 2, yaw: S.yaw, hx: Math.hypot(e[0] - m[0], e[2] - m[2]) / 2 + 0.05, hz: 0.12 }); }
      }
      const r = rnd(17);
      for (let s = 9; s < LB - 6; s += 6.7) { const t = s + r() * 0.8; list.push([...M(t, OUT + 0.3), 6.2 + r() * 1.8, 0.55 + r() * 0.16, r()]); }
      // black plastic guards round the young trunks (Street View 2023/2024)
      const guard = new THREE.CylinderGeometry(0.17, 0.26, 0.85, 7);
      for (const [x, z] of list) p.add(guard, 0x1d1e21, x, h(x, z) + 0.42, z);
      const kit = realTreeKit(), sp = kit && kit.species && kit.species[0];
      if (sp && sp.near) {
        const im = new THREE.InstancedMesh(sp.near, sp.soloMat, list.length);
        const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), col = new THREE.Color();
        list.forEach(([x, z, hh, w, t], k) => {
          m.compose(new THREE.Vector3(x, h(x, z) - 0.05, z), q.setFromAxisAngle(up, t * 6.283), new THREE.Vector3(hh * w, hh, hh * w));
          im.setMatrixAt(k, m);
          im.setColorAt(k, col.setRGB(0.95 + t * 0.1, 0.92 + t * 0.1, 0.8 + t * 0.12));
        });
        im.castShadow = shadows; im.customDepthMaterial = sp.soloDepth; roundAll(im);
        group.add(im);
      } else for (const [x, z, hh] of list) {
        p.add(new THREE.CylinderGeometry(0.08, 0.12, hh * 0.5, 6), 0x6b5444, x, h(x, z) + hh * 0.25, z);
        p.add(new THREE.IcosahedronGeometry(hh * 0.3, 1), 0x7fbf6a, x, h(x, z) + hh * 0.68, z);
      }
    }

    yield;
    const mesh = yield* p.meshSteps(new THREE.MeshLambertMaterial({ vertexColors: true }));
    if (mesh) { mesh.castShadow = shadows; mesh.receiveShadow = true; group.add(mesh); }
    yield* world.addSolidsSteps(solids);
  }

  return {
    update(car) {
      if (built || !car) return;
      if (Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 900) return;
      if ([at(0, 0), at(LA, 0), at(LA, LB), at(0, LB), SIDES.riia.at(50, 18)].every((q) => world.ready(q[0], q[1]))) { built = true; jobs.add(build, 'kaubamaja'); }
    },
  };
}
