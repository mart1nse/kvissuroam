// The Vegtind at the Linnahall quay (Martin, 7 Dec 2026: "add also the vegtind boat near the linnahall ... try to make it
// as realistic as possible, also make sure tallinna transport logo again is visible on the side"). The city's passenger
// catamaran to Aegna (29 m long, 8.2 m across, built 1994) lies along the west quay of the Linnahall pier
// (Patareisadam), bow to the south, its port side to the quay, where Martin marked it on the air photo. From his photos
// (the white livery of now, not the old blue one):
//   - two hulls, dark navy to about a metre above the water, white above, the deck between them over a low tunnel;
//   - the white side rises from the bow in one long sweep to the upper deck and runs flat to the stern; the foredeck
//     behind the bow's bulwark, the saloon's blue front with its windows, the saloon roof sloping up to the bridge;
//   - the saloon's big dark windows (five, then two), a row of small square black windows under the upper edge all along;
//   - VEGTIND in big black letters on the bow, the Tallinna Transport logo (the black disc with the white double-lined T)
//     and name aft of the windows, VEGTIND and TALLINN at the stern, on both sides;
//   - the bridge with its raked windows, the small cabin behind it, the radar arch and mast with its antennas, the
//     liferaft canisters, the tall boarding ladder frame, an equipment box and the little crane at the stern, railings
//     all round, orange lifebuoys; two mooring lines to the quay.
// One mesh of plain colours (the shapes of piritasild.js) and one small picture for the names, built in a few steps
// through the work queue when the car comes within 450 m.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { paintScale } from '../paintscale.js';
import { shapes } from './piritasild.js';

// where it lies: the middle on the water, the way the bow points (along the quay's edge, measured on the air photo); the
// map's ground slopes into the sea over the last two metres of the quay, so the hull lies just off where it meets the water
const MID = [-5316.6, 1782.55];
const UL = Math.hypot(0.06, 0.998), U = [0.06 / UL, 0.998 / UL], N = [-U[1], U[0]];   // N: to starboard (west, the sea side)
const LEN = 29.2, A0 = -14.5, A1 = 14.7, HB = 4.1;                                  // stern, bow tip, half the beam
// the deck's half width along the boat: straight sides, then in to the bow
const HW = [[A0, HB], [11, HB], [12.8, 3.4], [14, 2.2], [A1, 0.9]];
const DECK = 2.3, TOP = 4.6, BEND = 2.5;              // the main deck, the upper deck, where the side's sweep reaches it
const sheer = (a) => (a <= BEND ? TOP : TOP - ((a - BEND) * (TOP - 3.0)) / (A1 - BEND));
const COL = {
  navy: 0x222b40, white: 0xf1f2f0, shade: 0xe4e6e5, under: 0x575d63, deck: 0xc6c8c8, roof: 0xdcdedd, blue: 0x4f86c6,
  glass: 0x262e36, frame: 0x14171b, black: 0x111316, rail: 0xe9ebea, grey: 0x9aa0a4, dark: 0x3a3f44, buoy: 0xe0662e,
  raft: 0xeeeeea, rope: 0xcfc3a3, tyre: 0x1c1d1f,
};

// Tallinna Transport's badge (Martin's picture of it, 7 Dec): a round black disc, inside it two T's in white, one inside
// the other: two bars across, one under the other, and two stems side by side that turn out into the lower bar
export function drawTltBadge(g, cx, cy, r, ink = '#15171b') {
  g.save();
  g.fillStyle = ink; g.beginPath(); g.arc(cx, cy, r, 0, Math.PI * 2); g.fill();
  g.strokeStyle = '#ffffff'; g.lineWidth = r * 0.11; g.lineCap = 'butt'; g.lineJoin = 'round';
  const X = (v) => cx + v * r, Y = (v) => cy + v * r;
  g.beginPath(); g.moveTo(X(-0.56), Y(-0.44)); g.lineTo(X(0.56), Y(-0.44)); g.stroke();       // the upper T's bar
  g.beginPath(); g.moveTo(X(-0.52), Y(-0.22)); g.lineTo(X(0.52), Y(-0.22)); g.stroke();       // the lower T's bar
  for (const s of [-1, 1]) {
    // a stem from the upper bar down, bending out into the lower bar where it crosses it
    g.beginPath(); g.moveTo(X(s * 0.13), Y(-0.44)); g.lineTo(X(s * 0.13), Y(0.64)); g.stroke();
    g.beginPath(); g.moveTo(X(s * 0.13), Y(0.02)); g.quadraticCurveTo(X(s * 0.13), Y(-0.22), X(s * 0.36), Y(-0.22)); g.stroke();
  }
  g.restore();
}

export function createVegtind(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const wl = (x, z) => (world.waterLevelAt ? world.waterLevelAt(x, z) : world.meta.riverLevel);

  function* build() {
    const K = shapes(), y0 = wl(...MID);
    const W = (a, b) => [MID[0] + U[0] * a + N[0] * b, MID[1] + U[1] * a + N[1] * b];
    const P = (a, y, b) => { const w = W(a, b); return [w[0], y0 + y, w[1]]; };
    const yaw = Math.atan2(-U[1], U[0]);
    const hw = (a) => {
      for (let i = 1; i < HW.length; i++) if (a <= HW[i][0]) { const [p, q] = [HW[i - 1], HW[i]]; return p[1] + ((q[1] - p[1]) * (a - p[0])) / (q[0] - p[0]); }
      return HW[HW.length - 1][1];
    };
    // a face between four (a, y, b) corners
    const Q = (c, hex, k = 1) => K.quad(...c.map((v) => P(...v)), hex, k);
    // a bar between two (a, y, b) points
    const B = (p, q, t, hex) => K.bar(P(...p), P(...q), t, hex);

    // ---- the two hulls: navy, a white strip above, the stem raked (the waterline's ring shorter than the top's)
    for (const c of [-2.9, 2.9]) {
      const ring = (tip, w) => [[A0, c - w], [10, c - w], [tip - 1.4, c - w * 0.5], [tip, c], [tip - 1.4, c + w * 0.5], [10, c + w], [A0, c + w]];
      const lo = ring(13.0, 1.05), mid = ring(13.9, 1.2), hi = ring(14.3, 1.2);
      for (let j = 0; j < lo.length; j++) {
        const k = (j + 1) % lo.length;
        Q([[lo[j][0], -0.4, lo[j][1]], [lo[k][0], -0.4, lo[k][1]], [mid[k][0], 0.95, mid[k][1]], [mid[j][0], 0.95, mid[j][1]]], COL.navy, j % 2 ? 0.9 : 1);
        Q([[mid[j][0], 0.95, mid[j][1]], [mid[k][0], 0.95, mid[k][1]], [hi[k][0], 1.45, hi[k][1]], [hi[j][0], 1.45, hi[j][1]]], COL.white, j % 2 ? 0.92 : 1);
      }
    }
    // ---- the deck between them: its underside over the tunnel, and the white side all round up to the sweep's edge
    // (ahead of a = 11 the underside rises to the stem, so the bow reads as raked over the two hulls' points)
    const yb = (a) => (a <= 11 ? 1.45 : 1.45 + ((a - 11) / (A1 - 11)) * 0.9);
    Q([[A0, 1.45, -HB], [11, 1.45, -HB], [11, 1.45, HB], [A0, 1.45, HB]], COL.under);
    for (let i = 1; i + 1 < HW.length; i++) {
      const [a, b] = HW[i], [c, d] = HW[i + 1];
      Q([[a, yb(a), -b], [c, yb(c), -d], [c, yb(c), d], [a, yb(a), b]], COL.under);
    }
    for (const s of [-1, 1]) {
      // along the side, cut where the sweep bends so its edge stays straight
      const pts = [A0, -6, BEND, 7, 11, 12.8, 14, A1];
      for (let i = 0; i + 1 < pts.length; i++) {
        const a = pts[i], b = pts[i + 1];
        Q([[a, yb(a), s * hw(a)], [b, yb(b), s * hw(b)], [b, sheer(b), s * hw(b)], [a, sheer(a), s * hw(a)]], COL.white, s > 0 ? 0.94 : 1);
      }
    }
    Q([[A1, yb(A1), -0.9], [A1, yb(A1), 0.9], [A1, sheer(A1), 0.9], [A1, sheer(A1), -0.9]], COL.white);
    Q([[A0, 1.45, -HB], [A0, 1.45, HB], [A0, TOP, HB], [A0, TOP, -HB]], COL.shade);
    // a thin dark rubbing strake where the hull meets the deck structure, the stern's door
    for (const s of [-1, 1]) B([A0, 1.5, s * (HB + 0.04)], [11, 1.5, s * (HB + 0.04)], 0.12, COL.dark);
    Q([[A0 - 0.02, 2.4, -1.0], [A0 - 0.02, 2.4, 1.0], [A0 - 0.02, 4.1, 1.0], [A0 - 0.02, 4.1, -1.0]], COL.grey);
    yield;

    // ---- decks: the foredeck behind the bulwark, the saloon's sloping roof, the upper deck
    const FRONT = 6.5;
    const fore = [[FRONT, -HB], ...HW.filter(([a]) => a > FRONT).map(([a, b]) => [a, -b]), ...HW.filter(([a]) => a > FRONT).reverse().map(([a, b]) => [a, b]), [FRONT, HB]];
    K.flat(fore.map(([a, b]) => W(a * 0.998, b * 0.97)), y0 + DECK, COL.deck);
    Q([[BEND, TOP, -HB * 0.99], [FRONT, sheer(FRONT), -HB * 0.99], [FRONT, sheer(FRONT), HB * 0.99], [BEND, TOP, HB * 0.99]], COL.roof);
    Q([[A0, TOP, -HB * 0.99], [BEND, TOP, -HB * 0.99], [BEND, TOP, HB * 0.99], [A0, TOP, HB * 0.99]], COL.roof, 0.96);
    // the saloon's blue front over the foredeck, four windows and the door
    Q([[FRONT, DECK, -HB * 0.98], [FRONT, DECK, HB * 0.98], [FRONT, sheer(FRONT), HB * 0.98], [FRONT, sheer(FRONT), -HB * 0.98]], COL.blue);
    for (const [b0, b1, ya, yb] of [[-3.4, -2.3, 2.75, 3.55], [-2.0, -0.9, 2.75, 3.55], [0.9, 2.0, 2.75, 3.55], [2.3, 3.4, 2.75, 3.55], [-0.5, 0.5, DECK + 0.05, 3.55]]) {
      Q([[FRONT + 0.03, ya, b0], [FRONT + 0.03, ya, b1], [FRONT + 0.03, yb, b1], [FRONT + 0.03, yb, b0]], COL.glass);
    }
    // on the foredeck: the anchor winch, two bollards a side, a hatch
    {
      const c = P(10.2, DECK, 0);
      K.post(c[0], c[2], c[1], c[1] + 0.5, 0.35, COL.grey, 8);
      K.box(...W(10.2, 0), c[1], c[1] + 0.3, 0.9, 1.4, yaw, COL.dark);
      for (const s of [-1, 1]) for (const a of [12.2, 8.0]) { const p = P(a, DECK, s * (hw(a) - 0.5)); K.post(p[0], p[2], p[1], p[1] + 0.35, 0.12, COL.dark, 6); }
      K.box(...W(8.6, 0), y0 + DECK, y0 + DECK + 0.12, 1.2, 1.2, yaw, COL.grey);
    }
    yield;

    // ---- the windows on both sides: the saloon's two groups of big ones in a black surround, the small squares above
    for (const s of [-1, 1]) {
      const o = s * (HB + 0.02), o2 = s * (HB + 0.035);
      for (const [g0, g1, n] of [[4.7, -3.2, 5], [-4.5, -7.1, 2]]) {
        Q([[g0, 2.45, o], [g1, 2.45, o], [g1, 3.7, o], [g0, 3.7, o]], COL.frame);
        const w = (g0 - g1) / n;
        for (let i = 0; i < n; i++) {
          const a = g0 - i * w;
          Q([[a - 0.09, 2.53, o2], [a - w + 0.09, 2.53, o2], [a - w + 0.09, 3.62, o2], [a - 0.09, 3.62, o2]], COL.glass);
        }
      }
      for (let a = 1.8; a > A0 + 0.6; a -= 1.12) {
        const yc = sheer(a) - 0.45;
        Q([[a + 0.27, yc - 0.17, o], [a - 0.27, yc - 0.17, o], [a - 0.27, yc + 0.17, o], [a + 0.27, yc + 0.17, o]], COL.black);
      }
      // the seam of the hull's panels behind the logo, and the side door aft of the windows
      B([-10.9, 2.35, o2], [-10.9, TOP - 0.05, o2], 0.03, COL.shade);
      Q([[-3.5, 2.4, o2], [-4.2, 2.4, o2], [-4.2, 3.85, o2], [-3.5, 3.85, o2]], COL.shade);
    }
    yield;

    // ---- the bridge: raked front windows, side windows, a white roof with a lip; the small cabin behind it
    {
      const fa = 2.9, fb = 1.4, ra = -2.8, hbw = 2.7, y1 = TOP - 0.08, y2 = 6.5;
      for (const s of [-1, 1]) {
        Q([[ra, y1, s * hbw], [fa, y1, s * hbw], [fb, y2, s * hbw], [ra, y2, s * hbw]], COL.white, s > 0 ? 0.93 : 1);
        Q([[fa - 0.4, y1 + 0.85, s * (hbw + 0.02)], [-0.6, y1 + 0.85, s * (hbw + 0.02)], [-0.6, y2 - 0.25, s * (hbw + 0.02)], [fb + 0.15, y2 - 0.25, s * (hbw + 0.02)]], COL.glass);
        Q([[-1.2, y1 + 0.2, s * (hbw + 0.025)], [-2.0, y1 + 0.2, s * (hbw + 0.025)], [-2.0, y2 - 0.35, s * (hbw + 0.025)], [-1.2, y2 - 0.35, s * (hbw + 0.025)]], COL.shade);
      }
      Q([[fa, y1, -hbw], [fa, y1, hbw], [fb, y2, hbw], [fb, y2, -hbw]], COL.white);
      Q([[fa - 0.25, y1 + 0.75, -hbw + 0.1], [fa - 0.25, y1 + 0.75, hbw - 0.1], [fb + 0.06, y2 - 0.22, hbw - 0.1], [fb + 0.06, y2 - 0.22, -hbw + 0.1]], COL.glass);
      for (const b of [-1.5, 0, 1.5]) B([fa - 0.24, y1 + 0.75, b], [fb + 0.05, y2 - 0.22, b], 0.08, COL.white);
      Q([[ra, y1, -hbw], [ra, y1, hbw], [ra, y2, hbw], [ra, y2, -hbw]], COL.shade);
      Q([[ra - 0.2, y2 + 0.12, -hbw - 0.15], [fb + 0.35, y2 + 0.12, -hbw - 0.15], [fb + 0.35, y2 + 0.12, hbw + 0.15], [ra - 0.2, y2 + 0.12, hbw + 0.15]], COL.white);
      for (const s of [-1, 1]) Q([[ra - 0.2, y2, s * (hbw + 0.15)], [fb + 0.35, y2, s * (hbw + 0.15)], [fb + 0.35, y2 + 0.12, s * (hbw + 0.15)], [ra - 0.2, y2 + 0.12, s * (hbw + 0.15)]], COL.white);
      Q([[fb + 0.35, y2, -hbw - 0.15], [fb + 0.35, y2, hbw + 0.15], [fb + 0.35, y2 + 0.12, hbw + 0.15], [fb + 0.35, y2 + 0.12, -hbw - 0.15]], COL.white);
      // the small cabin behind it, two windows a side
      K.box(...W(-4.4, 0), y0 + TOP, y0 + 6.0, 3.2, 4.2, yaw, COL.white, COL.roof);
      for (const s of [-1, 1]) for (const a of [-3.5, -4.4]) Q([[a + 0.3, 5.05, s * 2.12], [a - 0.3, 5.05, s * 2.12], [a - 0.3, 5.75, s * 2.12], [a + 0.3, 5.75, s * 2.12]], COL.glass);
      // the radar arch on the bridge roof, the radar, the dome, the mast with its yard and antennas
      const yr = y0 + y2 + 0.12;
      for (const s of [-1, 1]) { const p = W(-1.2, s * 1.2); K.box(p[0], p[1], yr, yr + 0.9, 0.5, 0.25, yaw, COL.white); }
      K.box(...W(-1.2, 0), yr + 0.9, yr + 1.15, 0.5, 2.9, yaw, COL.white);
      K.box(...W(-1.2, 0), yr + 1.25, yr + 1.4, 0.35, 2.4, yaw, COL.dark);
      { const p = W(0.1, 1.4); K.post(p[0], p[1], yr, yr + 0.55, 0.32, COL.white, 8, 0.25); }
      { const p = W(-1.6, 0); K.post(p[0], p[1], yr, yr + 3.6, 0.09, COL.white, 6, 0.06); }
      B([-1.6, y2 + 0.12 + 2.9, -1.0], [-1.6, y2 + 0.12 + 2.9, 1.0], 0.06, COL.white);
      for (const b of [-0.6, 0.5, 0.9]) { const p = W(-1.7, b); K.post(p[0], p[1], yr + 1.2, yr + 4.6 + (b > 0.6 ? 0.6 : 0), 0.025, COL.rail, 4); }
    }
    yield;

    // ---- the upper deck aft: two liferaft canisters, the orange rescue boat's cover, the tall boarding ladder frame,
    // the equipment box and the stern's crane
    {
      const yd = y0 + TOP;
      for (const b of [-2.5, -1.4]) {
        const p = P(-7.6, TOP + 0.55, b), q = P(-8.9, TOP + 0.55, b);
        K.bar(p, q, 0.62, COL.raft);
        K.box(...W(-8.25, b), yd, yd + 0.3, 1.0, 0.5, yaw, COL.grey);
      }
      K.box(...W(-7.0, 2.2), yd, yd + 0.85, 2.0, 1.4, yaw, COL.buoy, COL.buoy);
      for (const b of [2.3, 3.3]) B([-9.2, TOP, b], [-9.2, TOP + 3.2, b], 0.07, COL.rail);
      for (const b of [2.3, 3.3]) B([-9.2, TOP + 3.2, b], [-8.7, TOP + 3.6, b], 0.07, COL.rail);
      for (let y = TOP + 0.4; y < TOP + 3.2; y += 0.4) B([-9.2, y, 2.3], [-9.2, y, 3.3], 0.04, COL.rail);
      K.box(...W(-10.6, 2.9), yd, yd + 1.7, 0.9, 0.8, yaw, COL.grey, COL.shade);
      { const p = W(-12.9, -2.4); K.post(p[0], p[1], yd, yd + 1.6, 0.16, COL.white, 6); }
      B([-12.9, TOP + 1.55, -2.4], [-11.4, TOP + 2.0, -2.4], 0.18, COL.white);
      B([-11.4, TOP + 2.0, -2.4], [-11.4, TOP + 1.2, -2.4], 0.03, COL.dark);
      K.box(...W(-13.2, 1.5), yd, yd + 0.5, 0.8, 1.6, yaw, COL.dark);
    }
    yield;

    // ---- railings: along the side's edge from the bow to the stern on both sides, across the stern, round the bow;
    // a top rail, a middle one, posts
    const rail = (pts, h = 1.0) => {
      for (let i = 0; i + 1 < pts.length; i++) {
        const [a, ya, b] = pts[i], [c, yc, d] = pts[i + 1];
        B([a, ya + h, b], [c, yc + h, d], 0.05, COL.rail);
        B([a, ya + h * 0.5, b], [c, yc + h * 0.5, d], 0.035, COL.rail);
        const L = Math.hypot(c - a, d - b), n = Math.max(1, Math.round(L / 1.5));
        for (let k = 0; k < n; k++) { const t = k / n, p = [a + (c - a) * t, ya + (yc - ya) * t, b + (d - b) * t]; B(p, [p[0], p[1] + h, p[2]], 0.04, COL.rail); }
      }
      const e = pts[pts.length - 1];
      B(e, [e[0], e[1] + h, e[2]], 0.04, COL.rail);
    };
    for (const s of [-1, 1]) {
      const pts = [A0 + 0.2, -6, BEND, 7, 11, 12.8, 14].map((a) => [a, sheer(a), s * (hw(a) - 0.08)]);
      rail(pts);
    }
    rail([[A0 + 0.2, TOP, -HB + 0.08], [A0 + 0.2, TOP, HB - 0.08]]);
    rail([[14, sheer(14), -2.12], [14.6, sheer(14.6), 0], [14, sheer(14), 2.12]], 0.9);
    // inner rails round the bridge's front on the sloping roof
    for (const s of [-1, 1]) rail([[5.6, sheer(5.6), s * 3.3], [3.2, sheer(3.2) + 0.02, s * 3.3]], 0.9);
    // lifebuoys: on the bow's rail by the saloon front, by the bridge, at the stern
    const buoy = (a, y, s) => {
      const c = P(a, y, s * (hw(a) + 0.07)), R = 0.32, r = 0.075, n = 10;
      for (let i = 0; i < n; i++) {
        const t0 = (i / n) * Math.PI * 2, t1 = ((i + 1) / n) * Math.PI * 2;
        const pt = (t) => [c[0] + U[0] * Math.cos(t) * R, c[1] + Math.sin(t) * R, c[2] + U[1] * Math.cos(t) * R];
        K.bar(pt(t0), pt(t1), r * 2, i % 3 === 0 ? COL.white : COL.buoy);
      }
    };
    for (const s of [-1, 1]) { buoy(6.3, sheer(6.3) + 0.55, s); buoy(-2.0, TOP + 0.55, s); buoy(-13.6, TOP + 0.55, s); }
    yield;

    // ---- moored: a bow line and a stern line to the quay's bollards, a spring between, tyres hung as fenders
    {
      const QB = -HB - 3.2;                      // the bollards on the quay's top, just in from its edge
      const qx = () => QB, qy = (a) => { const p = W(a, QB); return world.heightAt(p[0], p[1]) - y0; };
      for (const [a, a2] of [[13.4, 16.5], [-13.6, -17.0], [-2.5, 2.5]]) {
        const y = qy(a2);
        if (!(y > 0.3 && y < 4)) continue;
        B([a, sheer(a) - 0.6, -hw(a)], [a2, y + 0.45, qx(a2)], 0.045, COL.rope);
        const p = P(a2, y, qx(a2));
        K.post(p[0], p[2], p[1], p[1] + 0.5, 0.17, COL.dark, 8);
      }
      for (const a of [-9, -1, 7]) {
        const c = P(a, 0.9, -HB - 0.15);
        K.post(c[0], c[2], c[1] - 0.3, c[1] + 0.3, 0.34, COL.tyre, 8);
      }
    }
    yield;

    const m = K.mesh(shadows);
    if (m) group.add(m);
    yield 'frame';

    // ---- the names: one small picture. Top: VEGTIND for the bow; middle: the Tallinna Transport logo and name;
    // bottom left: VEGTIND over TALLINN for the stern
    const k = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(512 * k); cv.height = Math.round(256 * k);
    const g = cv.getContext('2d');
    g.scale(k, k);
    g.clearRect(0, 0, 512, 256);
    const INK = '#15171b', FONT = '"Helvetica Neue", Helvetica, Arial, sans-serif';
    g.fillStyle = INK; g.textBaseline = 'middle'; g.textAlign = 'center';
    g.font = `bold 84px ${FONT}`;
    g.save(); g.translate(256, 52); g.scale(Math.min(1, 500 / g.measureText('VEGTIND').width), 1); g.fillText('VEGTIND', 0, 0); g.restore();
    // the logo: the round black badge with Tallinna Transport's two intertwined T's in white, the name beside it
    {
      const cx = 34, cy = 136, r = 30;
      drawTltBadge(g, cx, cy, r, INK);
      g.fillStyle = INK; g.textAlign = 'left'; g.font = `bold 46px ${FONT}`;
      const w = g.measureText('Tallinna Transport').width;
      g.save(); g.translate(78, cy + 2); g.scale(Math.min(1, 426 / w), 1); g.fillText('Tallinna Transport', 0, 0); g.restore();
    }
    g.textAlign = 'center';
    g.font = `bold 44px ${FONT}`; g.fillText('VEGTIND', 128, 196);
    g.font = `bold 28px ${FONT}`; g.fillText('TALLINN', 128, 238);
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const pos = [], uv = [], idx = [];
    // a name on side s (+1 starboard, -1 port) centred at a and height y, len x h metres, from the picture's
    // rectangle (u0, v0)..(u1, v1) in pixels of the 512 x 256 layout; read left to right from outside
    const decal = (s, a, y, len, h, px0, py0, px1, py1) => {
      const o = s * (hw(a) + 0.045), aL = a + (s < 0 ? len / 2 : -len / 2), aR = a - (s < 0 ? len / 2 : -len / 2);
      const n = pos.length / 3;
      for (const [aa, yy, u, v] of [[aL, y - h / 2, px0, py1], [aR, y - h / 2, px1, py1], [aR, y + h / 2, px1, py0], [aL, y + h / 2, px0, py0]]) {
        pos.push(...P(aa, yy, o)); uv.push(u / 512, 1 - v / 256);
      }
      idx.push(n, n + 1, n + 2, n, n + 2, n + 3);
    };
    for (const s of [-1, 1]) {
      decal(s, 8.6, 2.95, 2.9, 0.52, 6, 4, 506, 100);          // VEGTIND on the bow
      decal(s, -8.75, 3.05, 2.55, 0.36, 0, 102, 512, 172);     // the logo and Tallinna Transport, aft of the windows
      decal(s, -12.95, 3.05, 1.3, 0.65, 0, 172, 256, 256);     // VEGTIND / TALLINN at the stern
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    geo.setIndex(idx);
    geo.computeVertexNormals();
    geo.computeBoundingSphere();
    const names = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: tex, alphaTest: 0.45, side: THREE.DoubleSide }));
    names.matrixAutoUpdate = false;
    group.add(names);
    jobs.upload(tex);
    yield 'frame';
    // the hull keeps cars out of the water's edge (a car that drops off the quay meets its side)
    world.addSolids([{ x: MID[0], z: MID[1], yaw, hx: LEN / 2 - 0.3, hz: HB - 0.3 }]);
  }

  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - MID[0], car.z - MID[1]) > 450 || !world.ready(...MID)) return;
      built = true;
      jobs.add(build, 'vegtind');
    },
  };
}
