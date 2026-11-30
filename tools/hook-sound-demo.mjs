// Clips of the Focus WRC's revs finding grip (src/audio-shift.js hookTrack, the worklet's hook; Martin 2026-11-30):
// the real physics drives, the engine is rendered here in node by the worklet code (dry, no space round it), each run
// first without the shudder and then with it.
//   node tools/hook-sound-demo.mjs <outdir> [car=focus] [seed=7]
//   raadi: held on the start line on the throttle (launch revs), let go on gravel, floored into 3rd, lift
//   first: rolling in 1st off the throttle, then floored, three times (it comes now and then), on paving
//   shifts: floored from rest to 4th on paving (the upshifts may shudder as they bite)
// Writes <outdir>/<car>-<run>-before-then-after.wav and prints the revs heard every 1/60 s round the events.
import { writeFileSync, mkdirSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar } from '../src/cars/physics.js';
import { ENGINE_SOUNDS } from '../src/engine-sounds.js';
import { createShiftSound } from '../src/audio-shift.js';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const pos = process.argv.slice(2).filter((a) => !a.includes('='));
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const out = pos[0] || 'hook-demo', id = arg('car', 'focus'), SEED = Number(arg('seed', 7));
const { EngineCore, reviveConfig } = await import(pathToFileURL(resolve(root, 'public/engine-worklet.js')).href);
mkdirSync(out, { recursive: true });
const SR = 48000, BLOCK = 128, FPS = 60;

const RUNS = {
  raadi: { T: 9, surf: 2, drive: (t, car) => { car.gridHold = t < 2.5; return { up: t > 1 && t < 8 ? 1 : 0 }; } },
  first: { T: 12, surf: 1, drive: (t) => { const p = t % 4; return { up: p < 1.4 ? 0.25 : p < 2.6 ? 1 : 0, down: p >= 2.6 ? 1 : 0 }; } },
  // floored in 1st: rolling at 30 on paving (a steady pull: none), rolling at 15 on gravel (the tyres break loose), from rest
  slams: { T: 12, surf: 1, drive: (t, car) => { const p = t % 4, k = Math.hypot(car.vx, car.vy) * 3.6;
    const want = [30, 15, 0][Math.floor(t / 4)]; car.surf = t >= 4 && t < 8 ? 2 : 1;
    return p < 1.4 ? { up: k < want - 2 ? 0.6 : k > want + 2 ? 0 : 0.2, down: k > want + 4 ? 0.5 : 0 } : p < 2.6 ? { up: 1 } : { up: 0, down: 1 }; } },
  shifts: { T: 16, surf: 1, drive: (t) => ({ up: t > 0.8 && t < 15.2 ? 1 : 0 }) },
};
const runs = arg('runs', 'raadi,first,shifts').split(',');

function render(name, withHook) {
  const R = RUNS[name], spec = CARS[id], cfg = { ...ENGINE_SOUNDS[id] };
  let s = SEED >>> 0;
  Math.random = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const saved = ENGINE_SOUNDS[id].hook;
  if (!withHook) { delete cfg.hook; delete ENGINE_SOUNDS[id].hook; }
  let car;
  const world = { meta: { riverLevel: -10 }, heightAt: () => 0, surfaceAt: () => car.surf ?? R.surf, sdfAt: () => 100, sdfGrad: (x, z, o) => o };
  car = createCar(spec, { x: 0, z: 0, yaw: 0 }); const core = new EngineCore(SR), shs = createShiftSound();
  core.setConfig(reviveConfig(cfg));
  const total = R.T * SR, mono = new Float32Array(total), buf = new Float32Array(BLOCK), log = [];
  let sh = null, next = 0;
  for (let i = 0; i < total; i += BLOCK) {
    const t = i / SR, c = R.drive(t, car);
    stepCar(car, { up: c.up, down: c.down || 0, steer: 0 }, world, BLOCK / SR);
    if (t >= next) {
      next += 1 / FPS;
      sh = shs.step(car, t);
      if (withHook && (sh.hook > 1 || log.length && log.at(-1).h > 1)) log.push({ t, g: car.gear, rpm: Math.round(car.rpm), heard: Math.round(sh.rpm), h: Math.round(sh.hook) });
    }
    const e = spec.engine;
    core.set({ gear: car.gear, rpm: sh.rpm, throttle: sh.throttle, boost: car.boost || 0, shaft: car.shaft || 0, on: 1, redline: e.redline, idle: e.idle, cut: car.revCut > 0 && !sh.behind ? 1 : 0, free: car.free !== undefined ? 1 : 0, shift: sh.shift ? 1 : 0, blip: sh.blip, crackle: sh.crackle, over: sh.over, bark: sh.bark, yank: sh.yank, yankId: sh.yankId, yankTight: sh.yankTight, hook: sh.hook || 0, growl: 0 });
    core.process(buf);
    mono.set(buf.subarray(0, Math.min(BLOCK, total - i)), i);
  }
  if (saved !== undefined) ENGINE_SOUNDS[id].hook = saved;
  return { mono, log };
}

function writeWav(path, x) {
  const b = Buffer.alloc(44 + x.length * 2);
  b.write('RIFF', 0); b.writeUInt32LE(36 + x.length * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22);
  b.writeUInt32LE(SR, 24); b.writeUInt32LE(SR * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(x.length * 2, 40);
  for (let i = 0; i < x.length; i++) b.writeInt16LE(Math.round(Math.max(-1, Math.min(1, x[i])) * 32767), 44 + i * 2);
  writeFileSync(path, b);
}

for (const name of runs) {
  const a = render(name, false), b = render(name, true), gap = new Float32Array(SR);
  const all = new Float32Array(a.mono.length * 2 + gap.length);
  all.set(a.mono, 0); all.set(b.mono, a.mono.length + gap.length);
  writeWav(`${out}/${id}-${name}-before-then-after.wav`, all);
  // (the events heard: where the shudder starts and how big)
  const ev = [];
  for (let k = 0; k < b.log.length; k++) if (b.log[k].h > 1 && (!k || b.log[k - 1].h <= 1)) ev.push(`${b.log[k].t.toFixed(2)} s gear ${b.log[k].g}`);
  console.log(`${name}: shudder at ${ev.join(', ') || 'none'}`);
  if (process.argv.includes('--log')) for (const l of b.log) console.log(`  ${l.t.toFixed(3)} g${l.g} car ${l.rpm} heard ${l.heard} hook ${l.h}`);
}
