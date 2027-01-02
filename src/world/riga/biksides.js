// What stands beside the Biķernieki lap (src/world/riga/bikernieki.js): its concrete walls, belts and tyres, fences and rails bay by bay
// along the plan's `runs`, and every single thing (stands, the start's steel beam, the tower, marshals' shelters, plates, poles) at its place
// (`things`: bikernieki-plan.json, tools/riga/bikernieki/plan.py). What each looks like is Blender's (tools/riga/bikernieki/blender/).
//
// Light by its making: a run is copies of a few bays in squares of ground, fine near the car and a tenth of the triangles past that; what
// stands once is merged by squares of ground, a fine lot near the car and a plain one from afar, one of the two drawn.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { packedPhoto } from '../packfront.js';
import { DATA } from '../../city.js';
import { ktx2Ready } from '../../ktx2.js';
import { askBake, bakedCopies, bakedLot, bakedModels, ownPicture } from '../tln/bake.js';
import { at, find, N, PACKED, RXT } from './biktrack.js';
import PLAN from './bikplan.js';
import { LOOSE } from './bikloose.js';
import { cutOut } from '../loosecut.js';
import { FREE } from './biktyres.js';
import { askGear, askLoop, askTurf, askWire } from './bikturf.js';
import { baysOf, gives, lineOf } from './bikbays.js';
import { packed } from './bikpacks.js';

const FILES = ['bikwalls', 'bikfences', 'bikgraffiti', 'bikpit', 'bikposts', 'bikstands', 'bikback', 'bikmore', 'bikrxwalls', 'bikrxthings', 'bikdrift', 'bikloop'];
// a run's kind: its bays in turn, its far form, metres a bay, how near the fine ones, how far any (m), the ground's squares, a shadow worth drawing
const BAY = {
  block: [['block1', 'block2', 'block3'], 'blockfar', 2.5, 42, 620, 60, 1], long: [['long1', 'long2', 'long3'], 'longfar', 4, 42, 620, 60, 1], mossy: [['mossy1', 'mossy2'], 'mossyfar', 3, 42, 520, 60, 1],
  painted: [['painted1', 'painted2'], 'paintedfar', 2.45, 42, 520, 60, 1], jersey: [['jersey1', 'jersey1', 'jersey2'], 'jerseyfar', 2.45, 42, 520, 60, 1], pitwall: [['pitwall'], 'pitwallfar', 5, 42, 620, 60, 1],
  panel: [['panel1'], 'panelfar', 4, 42, 620, 60, 1], scuffpanel: [['panel2'], 'panelfar', 4, 42, 620, 60, 1], tallpanel: [['tallpanel'], 'tallpanelfar', 4, 42, 520, 60, 1], whitewall: [['whitewall'], 'whitewallfar', 5, 42, 620, 60, 1], oldwall: [['oldwall'], 'oldwallfar', 5, 42, 520, 60, 1],
  palewall: [['palewall'], 'palewallfar', 5, 42, 520, 60, 1], limewall: [['limewall'], 'limewallfar', 4, 42, 620, 60, 1], beltlong: [['beltlong'], 'beltlongfar', 5, 34, 520, 40, 1],
  beltwall: [['beltwall1'], 'beltwallfar', 5, 42, 620, 60, 1], beltred: [['beltwall2'], 'beltredfar', 5, 42, 620, 60, 1], belttyres: [['belttyres1', 'belttyres2'], 'belttyresfar', 5, 34, 520, 40, 1], barestack: [['tyrestack1', 'tyrestack2', 'tyrestack3'], 'tyrestackfar', 0.64, 34, 520, 40, 1],
  gwall: [['gwall1', 'gwall2', 'gwall3', 'gwall4', 'gwall5', 'gwall6'], 'far', 4.6, 90, 620, 60, 1], gravwall: [['gravwall'], 'gravwallfar', 4.1, 60, 620, 60, 1], creeper: [['creeper1', 'creeper2', 'creeper1'], 'far', 2.5, 40, 360, 40, 0], creepred: [['creeper2', 'creeper2', 'creeper1'], 'far', 2.5, 40, 360, 40, 0],
  pipefence: [['pipefence', 'pipefence', 'pipefenceb', 'pipefence', 'pipefence'], 'pipefencefar', 2.5, 46, 340, 48, 0], catch: [['catch'], 'catchfar', 4, 60, 420, 60, 0], trapfence: [['trapfence'], 'trapfencefar', 4, 60, 420, 60, 0],
  catchflat: [['catchflat'], 'catchflatfar', 4, 60, 420, 60, 0], trapflat: [['trapflat'], 'trapflatfar', 4, 60, 420, 60, 0],
  trapfence6: [['trapfence6'], 'trapfence6far', 6, 60, 420, 60, 0], chainlink: [['chainlink'], 'chainlinkfar', 3, 46, 300, 48, 0], rail2: [['rail2'], 'rail2far', 4, 46, 420, 60, 0], rail2foot: [['rail2foot'], 'rail2footfar', 4, 46, 420, 60, 0],
  rail3: [['rail3'], 'rail3far', 3, 46, 420, 60, 0], rail3w: [['rail3w'], 'rail3wfar', 3, 46, 420, 60, 0], whiterail: [['whiterail'], 'whiterailfar', 5, 46, 420, 60, 0], whiterailshort: [['whiterailshort'], '', 2.7, 200, 200, 60, 0], maroonrail: [['maroonrail'], 'maroonrailfar', 4.5, 46, 300, 60, 0],
  cablerail: [['cablerail'], 'cablerailfar', 4.5, 40, 300, 60, 0], stockfence: [['stockfence'], 'stockfencefar', 2.4, 40, 220, 48, 0], edging: [['edging'], '', 2, 60, 60, 40, 0], barepanel: [['barepanel'], 'barepanelfar', 6, 42, 420, 60, 1],
  jerseygrey: [['jerseygrey1', 'jerseygrey2'], 'jerseygreyfar', 2.45, 42, 520, 60, 1], quay: [['quay'], 'quayfar', 5, 46, 200, 60, 0],
  // the rallycross track's: blocks, boards, barriers (blender/rxwalls.py; its tyre walls give: bikgive.js)
  rxblocks: [['rxblocks'], 'far', 2.5, 46, 420, 60, 1], rxbluewall: [['rxbluewall'], 'far', 4, 60, 420, 60, 1], rxboard1: [['rxboard1', 'rxboard2'], 'far', 5, 80, 420, 60, 1], rxscreen: [['rxscreen'], 'far', 4, 60, 420, 60, 0],
  rxblack: [['rxblack'], 'far', 2.5, 60, 420, 60, 1],                   // (its first corner's: blender/packs.py)
  rxwater1: [['rxwater1'], 'far', 2, 46, 420, 60, 1], rxwater2: [['rxwater2'], 'far', 2, 46, 420, 60, 1], rxrail: [['rxrail'], 'far', 3, 60, 420, 60, 0],
  // the drift loop's long concrete wall, from where nobody touches it to where all of them do; the fence on its top, what stands there, and the rubber heaped at its foot (blender/loop.py:
  // what stands on a block is a bay of its own over that block's, so that it sinks and leans with it)
  looppale: [['loopfleck1', 'loopclean1', 'loopfleck2', 'loopstreak1', 'loopclean2'], 'far', 3.8, 50, 620, 60, 1], loopworn: [['loopstreak1', 'loopfleck2', 'loopsmear1'], 'far', 3.8, 50, 620, 60, 1],
  loopdark: [['loopsmear2', 'loopblack1', 'loopsmear1', 'loopstreak2', 'loopsmear2', 'loopblack2', 'loopsmear1', 'loopblack1'], 'far', 3.8, 50, 620, 60, 1],
  loopeast: [['loopsmear2', 'loopblack2', 'loopsmear1', 'loopstreak2', 'loopfleck1', 'loopstreak1', 'loopfleck2', 'loopstreak2', 'loopfleck1', 'loopstreak1'], 'far', 3.8, 50, 620, 60, 1],
  loopfence: [['loopfence1', 'loopfence2', 'loopfence3'], 'far', 3.8, 60, 420, 60, 1], loopfencez: [['loopfencez'], 'far', 3.8, 60, 420, 60, 1], loopend: [['loopend'], 'far', 3.8, 60, 420, 60, 1],
  ...Object.fromEntries(['loopbits1', 'loopbits2', 'loopbits3', 'loopplate'].map((n) => [n, [[n], n === 'loopplate' ? '' : 'far', 3.8, n === 'loopplate' ? 40 : 60, n === 'loopplate' ? 40 : 300, 60, 1]])),
  loopheap: [['loopheap1', 'loopheap5', 'loopheap3', 'loopheap4', 'loopheap2', 'loopheap6'], 'far', 3.8, 46, 300, 60, 0], loopthin: [['loopthin1', 'loopthin2', 'loopthin3'], 'far', 3.8, 46, 300, 60, 0],
  // the drift course's printed cloths, a low row of tyres (blender/drift.py)
  // (and the walls of tyres round the corner that all three tracks share: blender/packs.py, a print on two bays each)
  dmlow: [['dmlow'], 'far', 2, 34, 420, 40, 1], dmthin: [['dmthinb', 'dmthina', 'dmthind', 'dmthinc'], 'far', 2.5, 46, 420, 60, 1],
  dmclothw: [['dmclothw'], 'far', 5, 46, 420, 60, 1], dmclotht: [['dmclotht'], 'far', 5, 46, 420, 60, 1], dmclothp: [['dmclothp'], 'far', 5, 46, 420, 60, 1], dmclothc: [['dmclothc'], 'far', 5, 46, 420, 60, 1],
  crowdbar: [['crowdbar'], 'crowdbarfar', 2.3, 40, 260, 60, 0], cable: [['cable'], '', 7, 160, 160, 60, 0],
};
// (two pages of models have a cabin and a wooden pole each)
const MODEL = { postkiosk: ['bikposts', 'kiosk'], kiosk: ['bikpit', 'kiosk'], woodpole: ['bikfences', 'woodpole'] };
// (what is seen from far: a lot of its own each, and how near its fine form; the rest goes by squares of ground)
const IN_TURN = new Set(['gwall', 'creeper', 'creepred', 'looppale', 'loopworn', 'loopdark', 'loopeast', 'loopfence', 'loopheap', 'loopthin']), READ = new Set(['dmthin']);   // (their bays go on from one another; READ's in the order a driver reads them)
const BIG = { gantry: 170, tower: 130, pitbuilding: 130, mast: 160, canopy: 110, floodmast: 120, grey: 130, red4: 130, main1: 130, main2: 130, main3: 130, speed4: 90, speed2: 90, cov4: 100, cov4r: 100, cov1: 90, open4: 100, open3: 100, open2: 90,
  officehall: 220, whitecube: 200, terracehouse: 170, redroofhouse: 130, garagerow: 110, yardhouse: 110, yardback: 110, waveshed1: 100, waveshed2: 100, tyrefield: 80, digitboard: 200, rxarm: 130, rxbig: 130, dmball: 80, dmcan: 90, dmarch: 120, dmtruss: 80, dmmarquee: 110 };
const NIGH = 60, SQUARE = 70;

async function picture(name, phone) {
  const k = PACKED && !/[?&]ktx2=0/.test(location.search) ? ktx2Ready() : null;
  if (k) try { return await k.loadAsync(`${DATA}bake/${name}.ktx2`); } catch (e) { console.warn(`${name}.ktx2`, e?.message || e); }
  const t = await new THREE.TextureLoader().loadAsync(`${DATA}bake/${name}${phone && name === 'bik-rx' ? '-s' : ''}.jpg`);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
const rnd = (i, k) => { const n = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return n - Math.floor(n); };

// may a plant stand at (x, z), its green `wide` across? Behind the last wall or fence beside the course there, or 2.6 m clear of the tarmac where
// none stands (the wood floor's ferns and young trees, src/cities/riga.js)
let walls = null;
const PORTALS = PLAN.things.filter((t) => t[0] === 'tunnelmouth' || t[0] === 'tunnelwide');
export function behind(x, z, wide = 0) {
  for (const [, px, pz, yaw] of PORTALS) {                             // (nor on the way down to a walkers' tunnel)
    const s = Math.sin(yaw), c = Math.cos(yaw), v = (x - px) * s + (z - pz) * c;
    if (v > -1 && v < 14 && Math.abs((x - px) * c - (z - pz) * s) < 2.6 + wide) return false;
  }
  if (!walls) {
    walls = [new Float32Array(N), new Float32Array(N)];
    for (const [, , flat, , laid] of PLAN.runs) {
      const l = lineOf(flat, laid);
      for (let i = 0; i < l.X.length; i++) {
        const f = find(l.X[i], l.Z[i]);
        if (f.i < 0 || f.out <= 0 || f.out > 16) continue;
        const w = walls[f.q > 0 ? 1 : 0];
        for (let k = -1; k <= 1; k++) { const j = (f.i + k + N) % N; if (f.out > w[j]) w[j] = f.out; }
      }
    }
  }
  if (RXT.find(x, z).out < 6 + wide) return false;                      // (the rallycross track keeps its verges open to its walls)
  const f = find(x, z);
  if (f.i < 0) return true;
  const w = walls[f.q > 0 ? 1 : 0][f.i];
  return f.out > (w ? w + 0.5 : 2.6) + wide;
}
// where a thing touches the ground once it has fallen: the corners of its own box, as it stands in its model. A tent's are its frame's (its ropes and bags
// give way to the ground), and a thin board stands on a line, so that it goes over
const felt = new Map();
function feelOf(name, model) {
  let l = felt.get(name);
  if (l) return l;
  const b = [9e9, 9e9, 9e9, -9e9, -9e9, -9e9];
  if (name.startsWith('rxtent')) b.splice(0, 6, -1.55, 0, 0, 1.55, 2.7, 3.05);
  else for (const { geo } of model) for (let p = geo.attributes.position.array, i = 0; i < p.length; i += 3) for (let k = 0; k < 3; k++) { if (p[i + k] < b[k]) b[k] = p[i + k]; if (p[i + k] > b[k + 3]) b[k + 3] = p[i + k]; }
  const mid = (b[2] + b[5]) / 2, thin = b[5] - b[2] < 0.6 && b[4] - b[1] > 1.6 * (b[5] - b[2]);
  felt.set(name, (l = []));
  for (const u of [b[0], b[3]]) for (const y of [b[1], b[4]]) for (const v of [b[2], b[5]]) l.push([u, y, thin && y === b[1] ? mid + (v - mid) * 0.1 : v]);
  return l;
}
// (one of them as src/world/props.js wants it)
function loose({ t, y, pieces, box, model }) {
  const [name, x, z, yaw] = t, { kg, reach, feet } = LOOSE.get(t), h = box[4], long = h > 3 && h > 3 * Math.max(box[3] - box[0], box[5] - box[2]) ? h : 0;
  return { id: `b:${name}_${x}_${z}`, x, y, z, cs: Math.cos(yaw), sn: Math.sin(yaw), mass: kg, reach, span: feet, stands: [Math.max(0.1, reach), h], long, feel: long ? undefined : feelOf(name, model), ...cutOut(pieces, x, y, z, box) };
}
const cells = (l, cut, setOf) => { const m = new Map(); for (const e of l) { const k = setOf.get(e) || `${Math.floor(e[0] / cut)} ${Math.floor(e[2] / cut)}`; let c = m.get(k); if (!c) m.set(k, (c = [])); c.push(e); } return m; };

export function* sides(group, h, { shadows = true, phone = false, own: places = [], world = null, sets = null } = {}) {
  // (a piece that comes and goes is drawn in its set's own group: bikswitch.js)
  const into = (set) => (set && sets ? sets[set] : group);
  for (const f of FILES) askBake(f);
  // (the painted walls' picture and the rallycross banners')
  const got = [['bik-graffiti', ['graff']], ['bik-rx', ['rxprint', 'rxprintlit']]].map(([name, parts]) => { const t = { map: null, parts, done: false }; picture(name, phone).then((m) => { m.name = name; t.map = m; t.done = true; }, (e) => { t.done = true; console.warn(name, e?.message || e); }); return t; });
  for (const t of got) {
    while (!t.done) yield 'wait';
    if (!t.map) continue;
    t.map.anisotropy = phone ? 2 : 8;
    if (phone) { t.map = yield* packedPhoto(t.map); yield 'frame'; }
    for (const p of t.parts) ownPicture(p, t.map);
    jobs.upload(t.map);
    yield;
  }
  yield* askTurf(phone);
  yield* askGear(phone);
  yield* askLoop(phone);
  yield* askWire(phone);
  const files = {}, M = {}, f = phone ? 0.55 : 1, told = new Set();
  for (const n of FILES) { const own = yield* bakedModels(n); if (own) { files[n] = own; Object.assign(M, own); } }
  const model = (n) => { const w = MODEL[n], m = w ? files[w[0]]?.[w[1]] : M[n]; if (!m && !told.has(n)) { told.add(n); console.warn(`bikernieki: no model ${n}`); } return m; };
  const farOf = (n) => { const w = MODEL[n]; return w ? files[w[0]]?.[`${w[1]}far`] : M[`${n}far`]; };
  yield 'frame';
  // ---- what stands once, first (a lot reads the models before any of them has gone to the card)
  const lots = new Map();
  for (const t of PLAN.things) {
    const [name, x, z, yaw, up] = t;
    if (FREE.test(name) || packed(name) || !model(name)) continue;            // (free stacks: biktyres.js; what gives: bikgive.js)
    const big = BIG[name], key = `${t[5] ? `${t[5]} ` : ''}${big ? `${name} ${x}` : `${Math.floor(x / SQUARE)} ${Math.floor(z / SQUARE)}`}`;
    let l = lots.get(key);
    if (!l) lots.set(key, (l = { near: big || NIGH, big: !!big, fine: [], far: [], loose: new Map(), key, set: t[5] }));
    const y = h(x, z) + up - (up ? 0 : 0.02);
    const own = LOOSE.has(t) ? { t, y, model: model(name), pieces: [], box: [9e9, 9e9, 9e9, -9e9, -9e9, -9e9] } : null;
    const put = (list, m) => { const e = [m, x, y, z, yaw]; list.push(e); if (own) l.loose.set(e, own); };
    put(l.fine, model(name));
    const plain = farOf(name);
    if (plain) put(l.far, plain);
    if (jobs.late()) yield;
  }
  for (const l of lots.values()) {
    const near = l.near * f, made = yield* bakedLot(l.fine, { loose: l.loose, shadows: shadows && !l.far.length, within: near, name: 'bikernieki things' });
    if (l.far.length) made.push(...(yield* bakedLot(l.far, { loose: l.loose, shadows, beyond: near, within: l.big ? 1200 : 420, name: 'bikernieki far things' })));
    const ball = new THREE.Sphere();
    made.forEach((m, i) => { if (i) ball.union(m.geometry.boundingSphere); else ball.copy(m.geometry.boundingSphere); });
    for (const m of made) { m.geometry.boundingSphere = ball.clone(); if (m.userData.beyond) m.userData.casts = true; into(l.set).add(m); }
    if (l.loose.size) { const rec = world?.giveWay?.(`bikernieki ${l.key}`, [...new Set(l.loose.values())].map(loose)); if (rec && l.set && sets) sets[l.set].userData.given.push(rec); }      // (gone with its set: bikswitch.js)
    yield* group.flush(4);
    yield;
  }
  for (const p of places) yield* p.build(group.real, M, h, sets);       // (what a car moves: biktyres.js, bikgive.js)
  // ---- the runs: a list a model, a run's bays in turn, each leaned along the ground
  const lists = new Map(), put = (name, e) => { let l = lists.get(name); if (!l) lists.set(name, (l = [])); l.push(e); };
  const setOf = new Map();
  let no = 0;
  for (const run of PLAN.runs) {
    const K = BAY[run[0]];
    if (!K || gives(run)) continue;
    no++;
    const [names, far, long] = K, tall = run[3] || 1, own = IN_TURN.has(run[0]), tint = K[6] === 1, read = READ.has(run[0]), bays = [...baysOf(run, long, read)];
    for (const [x, z, yaw, w, k, i] of bays) {
      const c = Math.cos(yaw) * w, s = -Math.sin(yaw) * w, a = h(x - c, z - s), b = h(x + c, z + s);
      // (each block cast and weathered on its own; the painted walls in their pieces' order)
      const r = rnd(no * 97 + i, 1), g = 0.9 + 0.16 * r, which = read ? (run[1] > 0 ? bays.length - 1 - i : i) % names.length : own ? i % names.length : Math.floor(rnd(no * 97 + i, 2) * names.length);
      const y = (a + b) / 2, dip = tint ? Math.min(0.12, Math.max(0, y - h(x, z) - 0.04)) : 0;           // (a block over a hollow stands a little deeper: no light under it)
      const e = [x, y - dip, z, yaw, tint ? new THREE.Color(g, g * 0.995, g * (r > 0.7 ? 0.96 : 1)) : undefined, [k, tall, 1], (b - a) / (2 * w)];
      if (run[5]) setOf.set(e, run[5]);
      put(names[which], e);
      if (far === 'far') put(`${names[which]}far`, e); else if (far) put(far, e);
      if (jobs.late()) yield;
    }
  }
  yield;
  for (const K of Object.values(BAY)) {
    const [names, far, , near, reach, cut, casts] = K, uniq = [...new Set(names)], d = near * f;
    if (!uniq.some((n) => lists.has(n))) continue;
    const plain = far === 'far' ? uniq.map((n) => `${n}far`) : far ? [far] : [], all = new Map();
    for (const [set, isFar] of [[uniq, false], [plain, true]]) for (const n of set) {
      if (!lists.has(n) || !model(n)) continue;
      for (const [k, l] of cells(lists.get(n), cut, setOf)) {
        let c = all.get(k);
        if (!c) all.set(k, (c = []));
        c.push(...bakedCopies(model(n), l, { shadows: shadows && !!casts && (isFar || !far), within: isFar ? reach : far ? d : reach * f, beyond: isFar ? d : 0, name: `bikernieki ${n}` }));
        if (jobs.late()) yield;
      }
      lists.delete(n);
    }
    for (const [k, F] of all) {
      const ball = F[0].boundingSphere.clone();
      for (const m of F) ball.union(m.boundingSphere);
      for (const m of F) { m.boundingSphere = ball; if (m.userData.beyond) m.userData.casts = true; into(sets?.[k] ? k : null).add(m); }
    }
    yield* group.flush(4);
    yield;
  }
}
