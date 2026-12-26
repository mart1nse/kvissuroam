// What tools/herolab.html shows, each as the game moves it: { group, men (the figures), show(t) } for `who`; who=gear:rack+tree+floor+bar the things of gear.bin
import * as THREE from 'three';
import { lifterFine } from '/src/world/lifterfine.js';
import { runnerFine, boyFine, putterFine, mumFine } from '/src/world/herofine.js';
import { buildLifter } from '/src/world/squatter.js';
import { buildJogger } from '/src/world/jogger.js';
import { buildBoy, BOYS, STRIDE } from '/src/world/kids.js';
import { buildTerraceMum } from '/src/world/terracemum.js';
import { loadUnits, tinted } from '/src/world/blenderkit.js';

const gear = () => loadUnits('/data/heroes/gear.bin');
export async function things(units, tint = {}) {
  const f = await gear(), g = new THREE.Group(), mat = new THREE.MeshLambertMaterial({ vertexColors: true }), see = new THREE.MeshLambertMaterial({ vertexColors: true, transparent: true, opacity: 0.3, side: THREE.DoubleSide, depthWrite: false });
  for (const u of units) for (const p of Object.keys(f.head.units[u].pieces)) { const m = new THREE.Mesh(tinted(f, u, { [p]: tint[p] ?? 0xffffff }), p === 'clear' ? see : mat); m.castShadow = m.receiveShadow = p !== 'clear'; g.add(m); }
  return g;
}
const PUTT = { dad: { scale: 0.99, size: 1.8 }, boy8: { scale: 0.725 }, boy6: { scale: 0.645 } };
const REST = { walk: 0, phase: 0, putt: -1, stance: 0, reach: 0, low: 0, cheer: 0, slump: 0, breath: 0 };
// (moments of the family: 0..1 through a walk; 'p0.3' through a putt; 'r', 'l' reaching, into the cage or to the ground; 'c' cheering; 's' hands on hips; 'z' standing)
const moment = (m) => { const v = +m.slice(1); return { ...REST, ...(m[0] === 'w' ? { walk: 1, phase: v * 2 * Math.PI } : m[0] === 'p' ? { stance: 1, putt: v } : { r: { reach: 1 }, l: { reach: 1, low: 1 }, c: { cheer: 1 }, s: { slump: 1 }, z: {}, i: { stance: 1 } }[m[0]]) }; };
export async function stage(who, run, figureSteps, q) {
  const plain = q.get('plain'), file = (n) => run(figureSteps(n));
  if (who.startsWith('gear:')) return { group: await things(who.slice(5).split('+'), { disc: 0xff7a1a }), men: [], show() {} };
  if (who === 'lifter') {
    if (plain) { const l = buildLifter(); return { group: l.group, men: [], show: (t) => l.update(0, t) }; }
    const far = q.get('gearfar'), l = lifterFine(await file('lifter'), await things([far ? 'barfar' : 'bar']), true);
    if (q.get('gym')) l.group.add(await things(far ? ['rackfar'] : ['rack', 'tree', 'floor']));
    return { group: l.group, men: [l.man], show: (t) => l.update(0, +t) };
  }
  if (who === 'jogger') { const f = plain ? buildJogger() : runnerFine(await file('jogger'), true); return { group: f.group, men: plain ? [] : [f.man], show: (t) => { for (let i = 0; i < 40; i++) f.update(0.1, 2.3, +t * 1.72); } }; }
  if (who === 'mint' || who === 'lilac') {                         // (at=0..1 through a stride; at=-1 standing)
    const i = who === 'mint' ? 0 : 1, B = BOYS[i], f = plain ? buildBoy(B) : boyFine(await file(who), { size: 0.79, stride: STRIDE, stand: B.stand, phone: B.stand === 'phone' ? await things(['phone']) : null, shadows: true });
    if (f.man && B.stand === 'phone') f.group.children[1].scale.setScalar(1 / 0.79);
    return { group: f.group, men: plain ? [] : [f.man], show: (t) => { for (let n = 0; n < 60; n++) f.update(0.1, +t < 0 ? 0 : 2.3, +t < 0 ? undefined : +t * STRIDE); } };
  }
  if (PUTT[who]) {
    const P = PUTT[who], out = new THREE.Group(), f = putterFine(await file(who), P, 0.95 * P.scale + 0.25, true), d = [await things(['disc'], { disc: 0xff7a1a }), await things(['disc'], { disc: 0x2f8fe6 })];
    out.add(f.group, ...d);
    return { group: out, men: [f.man], show(t) { f.pose(moment(t)); f.carry(true, 0, d[0]); f.carry(false, 0, d[1]); } };
  }
  if (who === 'mum') {
    if (plain) { const m = buildTerraceMum(true); return { group: m.group, men: [], show: () => m.update(0) }; }
    const out = await things(['chair']), t = await things(['sidetable']), m = mumFine(await file('mum'), await things(['glass']), { scale: 0.95, seat: 0.4 }, true); t.position.set(0.78, 0, -0.1); out.add(t, m.group);
    return { group: out, men: [m.man], show: (t) => m.pose(+t, 0, 0) };
  }
}
