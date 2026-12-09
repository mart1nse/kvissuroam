// The grass behind the Audru circuit's kerbs (Martin 9 Dec 2026: "make the grass that is behind the kerbs a bit more
// slippery ... so if you cut then it is not that beneficial"; src/race/audruverge.js), no page needed:
//  1. what is behind each kerb (inside a bend or not, its grip at the most slippery, how much of it has a dip, how deep);
//  2. the sideways g a car holds round a skidpad (tools/bot-lap.mjs's robot, the game's own physics) all on tarmac, and with
//     its inside wheels on grass as behind a kerb: as the game read it before (the axle's middle on tarmac: no loss), each
//     wheel on its own ground, then the slippery patch, then the dip too.
// (A whole lap by the robot says nothing here: it drives Audru well under the grip, at 0.6 to 0.8 g.)
//   node tools/audru-verge-test.mjs [cars=lfa,f40,w201,crv] [R=20,45]
import { readFileSync } from 'node:fs';
import { CARS } from '../src/cars/specs.js';
import { drive } from './bot-lap.mjs';
import { createVerge } from '../src/race/audruverge.js';

const here = (p) => new URL(p, import.meta.url);
const arg = (k, d) => process.argv.slice(2).find((a) => a.startsWith(k + '='))?.slice(k.length + 1) ?? d;
const LAP = JSON.parse(readFileSync(here('../src/race/audru.json')));
const DRESS = JSON.parse(readFileSync(here('../src/world/prn/audru-dress.json')));
const P = LAP.pts, N = P.length;
const nrm = (i) => { const a = P[(i + N - 1) % N], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [(b[1] - a[1]) / l, -(b[0] - a[0]) / l]; };

// ---- 1. behind each kerb (grass everywhere past the white line here: the map's surface grid has it so since #1576)
const verge = createVerge(LAP, DRESS.kerbs, () => 0), out = [0, 0, 0];
console.log('kerb (lap point, side): grip at its most slippery, share of its length with a dip, deepest');
DRESS.kerbs.forEach((k, ki) => {
  let minG = 1, dipped = 0, deep = 0;
  for (let j = 0; j <= k.n; j++) {
    const i = (k.a + j) % N, [nx, nz] = nrm(i);
    let d = 0;
    for (let b = 0; b < 3.3; b += 0.1) { const off = k.s * (LAP.hw[i] + k.w + b); verge.at(P[i][0] + nx * off, P[i][1] + nz * off, out); minG = Math.min(minG, out[0]); d = Math.max(d, out[1]); }
    if (d > 0.01) dipped++;
    deep = Math.max(deep, d);
  }
  const inside = verge.insides[ki];
  console.log(`  ${String(k.a).padStart(4)} ${k.s > 0 ? 'L' : 'R'}  ${inside ? 'inside ' : 'outside'}  grip x${minG.toFixed(2)}  dip ${String(Math.round((100 * dipped) / (k.n + 1))).padStart(2)} %  ${(deep * 100).toFixed(1)} cm`);
});

// ---- 2. the skidpad
function pad(spec, R, mode) {
  const L = [], n = Math.round(2 * Math.PI * R);
  for (let i = 0; i < n * 2.5; i++) { const a = i / R; L.push([-R * Math.cos(a), -R * Math.sin(a), 0]); }
  const inner = (x, z) => Math.hypot(x, z) < R - 0.25;        // (the inside wheels, 0.8 m in, on grass; the middle on tarmac)
  const world = { meta: { riverLevel: -100 }, heightAt: () => 0, surfaceAt: (x, z) => (mode.grass && inner(x, z) ? 0 : 1), sdfAt: () => 100, sdfGrad: (x, z, o) => o };
  if (mode.verge) world.verge = { at(x, z, o, k = 0) { o[k] = 1; o[k + 1] = 0; o[k + 2] = 0; if (!inner(x, z)) return false; o[k] = mode.slick ?? 1; o[k + 1] = mode.dip ?? 0; o[k + 2] = (0.06 * (mode.dip ?? 0)) / 0.08; return true; } };
  const T = { P: L, closed: false, start: 0, finish: L.length - 5, surf: () => 1, tyres: 'road' };
  let lo = 0.3, hi = 1.8;
  for (let it = 0; it < 10; it++) { const g = (lo + hi) / 2, r = drive(T, spec, g, g, { world }); if (r.worst <= 1.0 && r.time < Infinity) lo = g; else hi = g; }
  return lo;
}
const modes = [['tarmac', {}], ['before', { grass: 1 }], ['per wheel', { grass: 1, verge: 1 }], ['+ slippery', { grass: 1, verge: 1, slick: 0.72 }], ['+ dip 6 cm', { grass: 1, verge: 1, slick: 0.72, dip: 0.06 }]];
console.log('\nsideways g round a skidpad, inside wheels on the grass behind a kerb');
for (const id of arg('cars', 'lfa,f40,w201,crv').split(',')) for (const R of arg('R', '20,45').split(',').map(Number)) {
  const g = modes.map(([, m]) => pad(CARS[id], R, m));
  console.log(`  ${id.padEnd(6)} R ${R} m  ` + modes.map(([k], i) => `${k} ${g[i].toFixed(2)}`).join('  ') + `   (${(100 * (g[4] / g[0] - 1)).toFixed(0)} %)`);
}
