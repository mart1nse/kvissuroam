// What a hotlap of Tallinn's laps builds, loads and keeps, and how far from the lap it is.
//   node tools/pirita-audit.cjs [lap=kose|velo|both|audru|rx|rapla|ahvenisto|toome|bikernieki] [laps=2] [step=0.8] [port=5198] [touch] [json=out.json]
//
// Martin, 1 Dec 2026: "make sure that all the new added elements and/or future elements do not interfere hotlapping
// the two pirita laps ... there should not be things built or loaded ... which is not actually visible, or more far
// away. like some parts of the tv tower and to the other side aswell." Needs the dev server (npx vite --port 5198).
//
// The car is moved along the lap (no physics, drawing off, as tools/freeze-profile.cjs) as a timed lap: it is put on
// the start lane and driven over the line first, so the game counts a lap running (race.running for Pirita-Kose, the
// velodrome's own lap for the velodrome), and places that wait for the end of a lap (the TV tower's front) see one.
// The first lap fills the map round the lap (what a drive there from the start of the page does); from the second on,
// nothing new should be needed: every piece added to the scene, every job queued and every picture sent to the
// graphics card on those laps is listed with the file that made it, where the car was, and how near the lap the thing
// itself comes (its bounding sphere: the nearest the lap passes it, and its size seen from there, radius / distance).
// At the end the scene's places (the top-level groups) are listed with what they hold (triangles, model MB, picture
// MB) and how near the lap they come, the far ones first.
//
// Judged (`judge()`, also used by tools/perf-budget.cjs):
//   laterAdds  pieces added to the scene on the laps after the first (a place left behind and built again each lap)
//   laterJobs  building jobs queued on those laps (the map's ground tiles apart: their pictures are not kept, laterGround)
//   laterNear  the copies near the car laid again on those laps (street furniture, the houses' parts: src/world/streetforms.js,
//              partkit.js; Pärnu and Rapla since their new looks, 23 Dec 2026): nothing is built or sent anew, a list is written
//              again as a lamp or a farm comes into reach
//   laterRefills  leaves, steam, lids, birds, the light on the pavement: lists near the car written again the same way (REFILL below).
//              Shown with their time, not judged; one that adds a piece to the scene is a building job
//   laterMP    megapixels of pictures sent to the graphics card on those laps (shown: the ground's, about 80, are in it)
//   farAdds    pieces added on any lap that are smaller than FAR_SIZE seen from the lap's nearest point and farther
//              than FAR_M from it (detail nobody on the lap can see: a playground at the TV tower)
//   unplaced   triangles of models made on any lap that were never in the scene (a parked car's model come from the car worker):
//              they have no place yet and read as standing at the map's middle, 794 m from the velodrome, so they were in farTris
//              on some nights (536 one run, 93,156 the next; 24 Dec 2026). Shown, not judged
const { chromium, devices } = require('playwright');
const fs = require('fs');
const FLY = require('./freeze-fly.cjs');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };

const FAR_M = 600;          // farther than this from the lap's nearest point ...
const FAR_SIZE = 0.02;      // ... and smaller than this seen from there (radius / distance: 2% is a 20 m house 1 km off)

// in the page, before the lap: note every piece added to the scene, every job queued and every big picture sent
const HOOKS = () => {
  window.__audit = { adds: [], jobs: [], pics: [], lap: 0 };
  const where = () => {
    const st = (new Error().stack || '').split('\n').slice(2);
    for (const l of st) {
      const m = l.match(/\/src\/([^?:]+)(?:\?[^:]*)?:(\d+)/);
      if (m && !/^(jobs|warm|still)\.js$/.test(m[1]) && !/^world\/(phonetex|pastel)\.js$/.test(m[1])) return `${m[1]}:${m[2]}`;
    }
    const m = st.join(' ').match(/\/src\/([^?:]+)(?:\?[^:]*)?:(\d+)/);
    return m ? `${m[1]}:${m[2]}` : '?';
  };
  const car = () => [window.__game?.car?.x | 0, window.__game?.car?.z | 0];
  // (Object3D's add, hooked as the first one is made: three sets isObject3D on each new one. Every piece added from the
  // page's start on is noted with the file that added it, so that the scene's places can be named at the end)
  window.__madeBy = new WeakMap();
  // (what has been in the scene at any time of the laps, a place let go again before the end too)
  const placed = (window.__placed = new WeakSet());
  Object.defineProperty(Object.prototype, 'isObject3D', {
    configurable: true,
    set(v) {
      delete Object.prototype.isObject3D;
      Object.defineProperty(this, 'isObject3D', { value: v, writable: true, enumerable: true, configurable: true });
      let P = Object.getPrototypeOf(this); while (P && !Object.prototype.hasOwnProperty.call(P, 'add')) P = Object.getPrototypeOf(P);
      const add = P.add;
      P.add = function (...objs) {
        for (const o of objs) if (o && o.isObject3D && !o.isLight && !o.isCamera) {
          if (!__madeBy.has(o)) __madeBy.set(o, where());
          if (__audit.on && __audit.now) __audit.now.added++;
          if (__audit.on) __audit.adds.push({ o, parent: this, by: __madeBy.get(o), at: car(), lap: __audit.lap });
        }
        if (__audit.on) {
          let root = this; while (root.parent) root = root.parent;
          if (root === window.__game?.scene) for (const o of objs) o?.traverse?.((c) => placed.add(c));
        }
        return add.apply(this, objs);
      };
    },
  });
  // the car moved along a line, `step` metres a frame, by setting where it is and its speed (as driven: no place(),
  // which takes a car out of a velodrome lap and gets the spot ready as after a jump)
  window.__drive = (pts, step = 0.8) => {
    const g = __game; let seg = 0, d = 0;
    window.__flyStat = { dist: 0, done: false, x: 0, z: 0 };
    function tick() {
      if (__flyStat.done) return;
      requestAnimationFrame(tick);
      if (g.mode !== 'drive') return;
      let left = step;
      while (left > 0 && seg < pts.length - 1) {
        const a = pts[seg], b = pts[seg + 1], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
        if (d + left < len) { d += left; left = 0; } else { left -= len - d; seg++; d = 0; }
      }
      // (the car stands where the line ends: the next lap is set off up to a second later, and a car that rolled on at 48 m/s
      // meanwhile was over 40 m off by then. The game took its way back for a jump and called the lap off, so the later lap was
      // driven untimed and what waits for a lap's end was built on it: 8 jobs on 31 Dec 2026, and untimed on the 27th too)
      if (seg >= pts.length - 1) { __flyStat.done = true; g.car.vx = g.car.vy = 0; return; }
      const a = pts[seg], b = pts[seg + 1], len = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / len, uz = (b[1] - a[1]) / len;
      const x = a[0] + ux * d, z = a[1] + uz * d, c = g.car;
      __flyStat.dist += step; __flyStat.x = x; __flyStat.z = z;
      c.x = x; c.z = z; c.y = c.hy = g.world.heightAt(x, z) + 0.05; c.yaw = Math.atan2(ux, -uz); c.vx = step * 60; c.vy = 0; c.vyUp = 0;
      c.yawRate = 0; c.pitch = 0; c.roll = 0; c.pitchRate = 0; c.rollRate = 0;
    }
    tick();
  };
  // what is on the graphics card from the page's start: pictures and model buffers (MB), as tools/perf-budget.cjs counts
  {
    const sizes = new WeakMap(), P = WebGL2RenderingContext.prototype, M = (window.__card = { tex: 0, buf: 0, peak: 0 });
    const tI = P.texImage2D, tS = P.texStorage2D, bD = P.bufferData, dT = P.deleteTexture, dB = P.deleteBuffer;
    // bytes a pixel of a picture's kind on the card: a packed one (KTX2, BC1 and the like: ETC1 / ETC2 RGB, BC1, BC4 half a byte,
    // BC3, BC5, BC6, BC7, ETC2 with alpha, ASTC 4x4 one), every other kind 4
    const HALF = new Set([0x83F0, 0x83F1, 0x8C4C, 0x8C4D, 0x8DBB, 0x8DBC, 0x8D64, 0x9270, 0x9271, 0x9274, 0x9275, 0x9276, 0x9277]);
    const ONE = new Set([0x83F2, 0x83F3, 0x8C4E, 0x8C4F, 0x8DBD, 0x8DBE, 0x8E8C, 0x8E8D, 0x8E8E, 0x8E8F, 0x9272, 0x9273, 0x9278, 0x9279, 0x93B0, 0x93D0]);
    const perPixel = (fmt) => (HALF.has(fmt) ? 0.5 : ONE.has(fmt) ? 1 : 4);
    const put = (k, t, n) => { M[k] -= sizes.get(t) || 0; sizes.set(t, n); M[k] += n; M.peak = Math.max(M.peak, M.tex + M.buf); };
    P.texImage2D = function (...a) {
      const t = this.getParameter(this.TEXTURE_BINDING_2D);
      let w, h;
      if (a.length >= 8) { w = a[3]; h = a[4]; } else { const q = a[5]; w = q?.width || q?.videoWidth || 0; h = q?.height || q?.videoHeight || 0; }
      if (t && a[1] === 0) put('tex', t, w * h * 4 * 1.33);
      return tI.apply(this, a);
    };
    P.texStorage2D = function (target, levels, fmt, w, h) { const t = this.getParameter(this.TEXTURE_BINDING_2D); if (t) put('tex', t, w * h * perPixel(fmt) * (levels > 1 ? 1.33 : 1)); return tS.apply(this, arguments); };
    // (a pile of pictures, every layer of it)
    const tI3 = P.texImage3D, tS3 = P.texStorage3D, pile = (gl, target, n) => { const t = gl.getParameter(target === gl.TEXTURE_3D ? gl.TEXTURE_BINDING_3D : gl.TEXTURE_BINDING_2D_ARRAY); if (t) put('tex', t, n); };
    P.texImage3D = function (target, level, fmt, w, h, d) { if (level === 0) pile(this, target, w * h * d * 4 * 1.33); return tI3.apply(this, arguments); };
    P.texStorage3D = function (target, levels, fmt, w, h, d) { pile(this, target, w * h * d * perPixel(fmt) * (levels > 1 ? 1.33 : 1)); return tS3.apply(this, arguments); };
    P.bufferData = function (target, data) {
      const b = this.getParameter(target === this.ELEMENT_ARRAY_BUFFER ? this.ELEMENT_ARRAY_BUFFER_BINDING : this.ARRAY_BUFFER_BINDING);
      if (b) put('buf', b, typeof data === 'number' ? data : data?.byteLength || 0);
      return bD.apply(this, arguments);
    };
    P.deleteTexture = function (t) { if (t) { M.tex -= sizes.get(t) || 0; sizes.delete(t); } return dT.apply(this, arguments); };
    P.deleteBuffer = function (b) { if (b) { M.buf -= sizes.get(b) || 0; sizes.delete(b); } return dB.apply(this, arguments); };
  }
  window.__auditHook = () => {
    const g = __game;
    const jadd = g.jobs.add.bind(g.jobs);
    // (each job's steps are timed, and what it puts in the scene is told to it: a refill that builds is no refill, REFILL below)
    g.jobs.add = (fn, label, there) => {
      if (!__audit.on) return jadd(fn, label, there);
      const rec = { label, by: where(), at: car(), lap: __audit.lap, added: 0, ms: 0, most: 0 };
      __audit.jobs.push(rec);
      const job = jadd(fn, label, there), it = job.it;
      if (job.audited || !it) return job;
      job.audited = true;
      job.it = { next() {
        const t0 = performance.now(), was = __audit.now;
        __audit.now = rec;
        try { return it.next(); } finally { __audit.now = was; const d = performance.now() - t0; rec.ms += d; rec.most = Math.max(rec.most, d); }
      } };
      return job;
    };
    const GL = WebGL2RenderingContext.prototype;
    for (const [name, k] of [['texImage2D', 3], ['texSubImage2D', 4]]) {
      const o = GL[name];
      GL[name] = function (...a) {
        if (__audit.on && a[1] === 0) {
          const s = a[a.length - 1];
          const n = typeof a[k] === 'number' && typeof a[k + 1] === 'number' && a.length >= 9 ? a[k] * a[k + 1] : s && s.width ? (s.videoWidth || s.width) * (s.videoHeight || s.height) : 0;
          if (n >= 1e4) __audit.pics.push({ mp: n / 1e6, by: where(), at: car(), lap: __audit.lap });
        }
        return o.apply(this, a);
      };
    }
  };
  // what a piece holds and where it is: triangles, model and picture bytes (each geometry and picture once), its
  // bounding sphere in the world
  window.__weigh = (root, seen) => {
    let tris = 0, geo = 0, tex = 0, meshes = 0; const S = [];
    root.updateWorldMatrix?.(true, true);
    root.traverse((m) => {
      if (!m.geometry) return;
      meshes++;
      const g = m.geometry, n = g.index ? g.index.count : g.attributes.position?.count || 0;
      const inst = m.isInstancedMesh ? m.count : 1;
      if (m.isMesh) tris += (n / 3) * inst;
      if (!seen.has(g)) { seen.add(g); for (const a of Object.values(g.attributes)) geo += a.array?.byteLength || 0; if (g.index) geo += g.index.array?.byteLength || 0; }
      for (const mat of [].concat(m.material || [])) for (const v of Object.values(mat)) {
        if (v && v.isTexture && !seen.has(v)) { seen.add(v); const im = v.image; if (im && im.width) tex += im.width * im.height * 4 * (v.generateMipmaps !== false ? 1.33 : 1); }
      }
      try {
        let bs;
        if (m.isInstancedMesh) { if (!m.boundingSphere) m.computeBoundingSphere(); bs = m.boundingSphere; }
        else { if (!g.boundingSphere) g.computeBoundingSphere(); bs = g.boundingSphere; }
        if (!bs || !isFinite(bs.radius)) return;
        const e = m.matrixWorld.elements, c = bs.center;
        const x = e[0] * c.x + e[4] * c.y + e[8] * c.z + e[12], y = e[1] * c.x + e[5] * c.y + e[9] * c.z + e[13], z = e[2] * c.x + e[6] * c.y + e[10] * c.z + e[14];
        const sc = Math.max(Math.hypot(e[0], e[1], e[2]), Math.hypot(e[4], e[5], e[6]), Math.hypot(e[8], e[9], e[10]));
        S.push([x, y, z, bs.radius * sc]);
      } catch (err) { /* a geometry with no positions */ }
    });
    return { tris: Math.round(tris), geo, tex, meshes, S };
  };
};

// the rallycross's course from its finish line on, every 4 m
function rxLine() {
  const RX = require('../src/race/audrurx.json'), N = RX.pts.length, out = [];
  for (let k = 0; k < N; k += 4) out.push(RX.pts[(RX.finish + k) % N]);
  return out;
}
async function veloLine() {
  const V = await import('../src/race/velorules.js');
  const t0 = Math.atan2((V.FIN_V0 + V.FIN_V1) / 2, V.FIN_U), out = [];
  for (let k = 0; k <= 160; k++) { const t = t0 - (k / 160) * Math.PI * 2, r = V.se(t, V.IN) + 2.5; out.push(V.toXZ(r * Math.cos(t), r * Math.sin(t))); }
  return out;
}

// the nearest a polyline of [x, z] passes a point
function nearest(P, x, z) {
  let best = Infinity;
  for (let i = 0; i < P.length - 1; i++) {
    const [ax, az] = P[i], [bx, bz] = P[i + 1], dx = bx - ax, dz = bz - az, l = dx * dx + dz * dz;
    const t = l ? Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l)) : 0;
    best = Math.min(best, Math.hypot(ax + t * dx - x, az + t * dz - z));
  }
  return best;
}
// a piece's spheres seen from the lap: the nearest any of them comes (edge, not centre) and the biggest any looks
// from the lap's nearest point (radius / distance to its centre, the car's eye 1.2 m up)
function seen(P, S) {
  let near = Infinity, size = 0;
  for (const [x, y, z, r] of S) {
    const d = nearest(P, x, z), d3 = Math.hypot(d, y - 1.2);
    near = Math.min(near, Math.max(0, d3 - r));
    size = Math.max(size, r / Math.max(d3, r, 1));
  }
  return { near: S.length ? Math.round(near) : null, size: +size.toFixed(4) };
}

async function audit({ port = 5198, lap = 'kose', laps = 2, step = 0.8, touch = false, extra = '' } = {}) {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required', '--js-flags=--expose-gc'] });
  try {
    const ctx = await b.newContext(touch ? { ...devices['Pixel 7'], viewport: { width: 844, height: 390 }, deviceScaleFactor: 1 } : { viewport: { width: 640, height: 360 } });
    const p = await ctx.newPage();
    const errs = []; p.on('pageerror', (e) => errs.push(e.message));
    await p.addInitScript(() => { localStorage.setItem('kvissuroam.car', 'm3'); });
    await p.addInitScript(FLY);
    await p.addInitScript(HOOKS);
    // (lap=audru: Pärnu's Audru circuit, the same questions of the third city's lap, 9 Dec 2026)
    // (lap=rx: the Audru rallycross inside it, from its finish line round its course: src/race/audrurx.json)
    // (lap=rapla: the kart track of the fourth city, behind ?rapla=1, 12 Dec 2026)
    // (lap=ahvenisto: the hidden fifth city's circuit; lap=toome: Tartu's Toomemägi lap, 22 Dec 2026)
    const where = lap === 'bikernieki' ? 'riga=1&city=riga' : lap === 'ahvenisto' ? 'fin=1&city=hameenlinna' : lap === 'toome' ? 'city=tartu' : lap === 'rapla' ? 'rapla=1&city=rapla' : lap === 'audru' || lap === 'rx' ? 'audru=1&city=parnu' : 'tln=1&city=tallinn';
    await p.goto(`http://localhost:${port}/?${where}${extra ? '&' + extra : ''}`, { timeout: 180000 });
    await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
    await p.waitForTimeout(2000);
    // the lap's line: Pirita-Kose from the game's track; the velodrome's oval 2.5 m out from its inside edge, the way the
    // riders go (t falling), from the finish line (src/race/velorules.js)
    const ROUTE = lap === 'velo' ? await veloLine() : lap === 'rx' ? rxLine() : await p.evaluate(() => __game.race().track.P.filter((_, i) => i % 4 === 0).map((q) => [q[0], q[1]]));
    // (a lead-in of the lap's last 250 m, so the line is crossed and the timed lap runs from early in the first lap)
    const lead = []; for (let i = ROUTE.length - 1, d = 0; i > 0 && d < 250; i--) { lead.unshift(ROUTE[i]); d += Math.hypot(ROUTE[i][0] - ROUTE[i - 1][0], ROUTE[i][1] - ROUTE[i - 1][1]); }
    await p.evaluate(async ([r, rx]) => {
      __game.renderer.render = () => {}; __game.startDriving(); __auditHook();
      if (rx) __game.goRx();                      // (the RALLYCROSS button: its lap clock up, gravel tyres on)
      await __game.world.loadAround(r[0][0], r[0][1], 260); if (!rx) __game.place({ x: r[0][0], z: r[0][1], yaw: 0 });
    }, [lead, lap === 'rx']);
    await p.waitForTimeout(touch ? 14000 : 6000);
    const loop = ROUTE.concat([ROUTE[0]]);
    const running = [], card = [];
    for (let k = 0; k < laps; k++) {
      await p.evaluate(({ r, step, k }) => { __audit.lap = k; __audit.on = true; __drive(r, step); }, { r: k ? loop : lead.concat(loop), step, k });
      // (is the game timing a lap meanwhile? sampled every second)
      const rr = [];
      while (!(await p.evaluate(() => __flyStat.done))) {
        rr.push(await p.evaluate(() => !!(__game.race()?.running || __game.velo?.running || __game.rx?.running || __game.raceMode()?.pin)));
        await p.waitForTimeout(1000);
      }
      running.push(rr.length ? +(rr.filter(Boolean).length / rr.length).toFixed(2) : 0);
      card.push(await p.evaluate(() => { const M = __card, r = { MB: Math.round((M.tex + M.buf) / 1e6), peakMB: Math.round(M.peak / 1e6) }; try { window.gc?.(); } catch {} r.heapMB = Math.round((performance.memory?.usedJSHeapSize || 0) / 1e6); M.peak = M.tex + M.buf; return r; }));
    }
    await p.waitForTimeout(1500);
    const raw = await p.evaluate(() => {
      __audit.on = false;
      const seenG = new Set(), seenO = new Set();
      // (a model's own triangles, once, however often its parts were put together: for the unplaced ones' line)
      const own = (o) => { const g = o.geometry; if (!g || seenO.has(o)) return 0; seenO.add(o); return Math.round((g.index ? g.index.count : g.attributes.position?.count || 0) / 3 * (o.isInstancedMesh ? o.count : 1)); };
      const adds = __audit.adds.map((a) => { const w = __weigh(a.o, seenG); return { by: a.by, at: a.at, lap: a.lap, name: a.o.name || a.o.type, own: own(a.o), placed: __placed.has(a.o) || !!(function up(o) { for (; o; o = o.parent) if (o === __game.scene) return true; return false; })(a.o), ...w }; });
      // the scene's places now: each top-level piece, named by the place that holds it where one can be found
      const names = new Map();
      for (const [k, v] of Object.entries(__game)) {
        if (typeof v !== 'function' || v.length) continue;
        let o; try { o = v(); } catch (e) { continue; }
        if (!o || typeof o !== 'object') continue;
        for (const x of Object.values(o)) if (x && x.isObject3D) names.set(x, k);
      }
      const seenS = new Set();
      const top = __game.scene.children.filter((c) => c.geometry || c.children.length).map((c) => ({ name: (names.get(c) || c.name || c.type) + ' ' + (__madeBy.get(c) || ''), visible: c.visible, ...__weigh(c, seenS) }));
      return { adds, jobs: __audit.jobs, pics: __audit.pics, top };
    });
    const P = ROUTE;
    const adds = raw.adds.map((a) => { const s = seen(P, a.S); delete a.S; return { ...a, ...s }; });
    const top = raw.top.map((t) => { const s = seen(P, t.S); delete t.S; return { ...t, ...s }; });
    return { lap, laps, running, card, errs, adds, jobs: raw.jobs, pics: raw.pics, top };
  } finally { await b.close(); }
}

// the map's own squares, loaded and let go round the car on every drive (their houses, trees, ground, props, signs, bus
// stops, parked cars): what they build far from the lap is the map's view, not a place's (their laps after the first
// are judged)
const MAP = /^(main\.js|world\/(terrain|scenery|props|signs|busstops|shelter|decks|parked|roads|data|plantings|realtrees)\.js)/;
const NEAR = /^street furniture near the car$|^(?!carved timber ).* house parts$/;
// lists written again as the car goes, as those are, that came to Estonia on 26 Dec 2026 (#2625): what lies, hangs or flies near
// the car. 700 to 4,500 of them a lap, each step under 5 ms, nothing built or sent: they read as building jobs on the night of
// 27 Dec. By name, so that a new job counts as building until somebody has looked at it; and one that puts a piece in the scene
// counts as building whatever its name
const REFILL = /^(fallen leaves|light on the pavement|lids near the car|steam|loose bits on the lap|birds near|mist on the water|carved timber house parts)$/;
// the figures judged: work on the laps after the first, and detail too far and small to be seen from the lap
function judge(r) {
  const later = (x) => x.lap > 0;
  const far = r.adds.filter((a) => a.placed && a.near != null && a.near > FAR_M && a.size < FAR_SIZE && a.tris > 0 && !MAP.test(a.by));
  const refill = (j) => REFILL.test(j.label) && !j.added, refills = r.jobs.filter((j) => later(j) && refill(j));
  const loose = r.adds.filter((a) => !a.placed && a.own > 0);
  return {
    // (the map's sharp ground is not kept while lapping, main.js piritaHold: its pictures come back one a frame as the car
    // nears them, every lap, so its jobs and pictures are counted apart)
    laterAdds: r.adds.filter(later).length, laterJobs: r.jobs.filter((j) => later(j) && j.label !== 'ground tile' && !NEAR.test(j.label) && !refill(j)).length,
    laterRefills: refills.length, laterRefillMs: Math.round(refills.reduce((s, j) => s + j.ms, 0)), laterRefillMost: +refills.reduce((s, j) => Math.max(s, j.most), 0).toFixed(1),
    laterNear: r.jobs.filter((j) => later(j) && NEAR.test(j.label)).length,
    laterGround: r.jobs.filter((j) => later(j) && j.label === 'ground tile').length,
    laterMP: +r.pics.filter(later).reduce((s, q) => s + q.mp, 0).toFixed(2),
    farAdds: far.length, farTris: far.reduce((s, a) => s + a.tris, 0),
    farMB: +(far.reduce((s, a) => s + a.geo + a.tex, 0) / 1e6).toFixed(2),
    farBy: [...new Set(far.map((a) => a.by.replace(/:\d+$/, '')))],
    unplaced: loose.length, unplacedTris: loose.reduce((s, a) => s + a.own, 0), unplacedBy: [...new Set(loose.map((a) => a.by.replace(/:\d+$/, '')))],
    running: r.running, card: r.card,
  };
}

function report(r) {
  const L = [], J = judge(r);
  const MB = (n) => (n / 1e6).toFixed(2);
  L.push(`${r.lap === 'velo' ? 'the velodrome lap' : r.lap === 'rx' ? 'the Audru rallycross' : r.lap === 'audru' ? 'the Audru circuit' : r.lap === 'rapla' ? 'the Rapla kart track' : r.lap === 'bikernieki' ? 'the Biķernieki circuit' : r.lap === 'ahvenisto' ? 'the Ahvenisto circuit' : r.lap === 'toome' ? 'the Toomemägi lap' : 'the Pirita-Kose lap'}, ${r.laps} laps; timed lap running ${r.running.map((x) => Math.round(x * 100) + '%').join(', ')}; on the graphics card at each lap's end ${r.card.map((c) => `${c.MB} MB (peak ${c.peakMB})`).join(', ')}; page memory (scripts) ${r.card.map((c) => `${c.heapMB} MB`).join(', ')}; page errors ${r.errs.length} ${r.errs.slice(0, 2).join(' | ')}`);
  L.push(`judged: on the laps after the first ${J.laterAdds} pieces added, ${J.laterJobs} jobs queued (and ${J.laterGround} ground tiles, ${J.laterNear} times the copies near the car, ${J.laterRefills} lists of leaves, steam and the like written again: ${J.laterRefillMs} ms in all, the longest step ${J.laterRefillMost}), ${J.laterMP} megapixels sent; ` +
    `places' pieces too far and small to be seen (over ${FAR_M} m and under ${FAR_SIZE * 100}% of the view): ${J.farAdds} (${J.farTris} triangles, ${J.farMB} MB${J.farBy.length ? ': ' + J.farBy.join(', ') : ''})`);
  L.push(`not judged: models made on the laps and never put in the scene: ${J.unplaced} pieces, ${J.unplacedTris} triangles${J.unplacedBy.length ? ' (' + J.unplacedBy.join(', ') + ')' : ''}`);
  const by = (list, key) => { const m = new Map(); for (const x of list) { const k = key(x); const o = m.get(k) || []; o.push(x); m.set(k, o); } return [...m]; };
  for (let k = 0; k < r.laps; k++) {
    const A = r.adds.filter((a) => a.lap === k), Jb = r.jobs.filter((j) => j.lap === k), Pi = r.pics.filter((q) => q.lap === k);
    L.push(`\nlap ${k + 1}: ${A.length} pieces added, ${Jb.length} jobs, ${Pi.reduce((s, q) => s + q.mp, 0).toFixed(1)} megapixels sent`);
    for (const [k2, xs] of by(A, (a) => a.by.replace(/:\d+$/, '')).sort((a, c) => c[1].reduce((s, x) => s + x.tris, 0) - a[1].reduce((s, x) => s + x.tris, 0)).slice(0, 25)) {
      const tris = xs.reduce((s, x) => s + x.tris, 0), mb = xs.reduce((s, x) => s + x.geo + x.tex, 0);
      const near = Math.min(...xs.map((x) => x.near ?? Infinity)), size = Math.max(...xs.map((x) => x.size));
      L.push(`  ${String(xs.length).padStart(4)} pieces ${String(tris).padStart(8)} tris ${MB(mb).padStart(6)} MB  nearest ${String(near).padStart(5)} m, looks ${(size * 100).toFixed(1).padStart(5)}%  ${k2}  (car at ${xs[0].at.join(', ')})`);
    }
    for (const [k2, xs] of by(Jb, (j) => `${j.label || '?'} ${j.by.replace(/:\d+$/, '')}`).slice(0, 20)) L.push(`  job x${xs.length} ${k2} (car at ${xs[0].at.join(', ')})`);
    for (const [k2, xs] of by(Pi, (q) => q.by.replace(/:\d+$/, '')).sort((a, c) => c[1].reduce((s, q) => s + q.mp, 0) - a[1].reduce((s, q) => s + q.mp, 0)).slice(0, 12)) L.push(`  pictures ${xs.reduce((s, q) => s + q.mp, 0).toFixed(2)} MP x${xs.length} ${k2}`);
  }
  L.push('\nthe scene at the end, the places farthest from the lap first (nearest m, looks %, triangles, model + picture MB):');
  for (const t of [...r.top].sort((a, c) => (c.near ?? -1) - (a.near ?? -1)).filter((t) => t.tris > 2000 || t.geo + t.tex > 5e5).slice(0, 60))
    L.push(`  ${String(t.near).padStart(6)} m ${(t.size * 100).toFixed(1).padStart(6)}% ${String(t.tris).padStart(9)} ${MB(t.geo).padStart(7)} + ${MB(t.tex).padStart(6)} MB ${t.visible ? '' : '(hidden) '}${t.name}`);
  return L;
}

if (require.main === module) (async () => {
  const which = arg('lap', 'both'), laps = +arg('laps', 2), step = +arg('step', 0.8), port = arg('port', 5198), touch = process.argv.includes('touch'), extra = arg('q', '');
  const out = {};
  for (const lap of which === 'both' ? ['kose', 'velo'] : [which]) {
    const r = await audit({ port, lap, laps, step: lap === 'velo' ? Math.min(step, 0.5) : lap === 'rx' || lap === 'rapla' ? Math.min(step, 0.4) : step, touch, extra });
    console.log(report(r).join('\n') + '\n');
    out[lap] = { judged: judge(r), adds: r.adds.filter((a) => a.tris > 0 || a.geo + a.tex > 0), jobs: r.jobs, top: r.top };
  }
  const j = arg('json', ''); if (j) fs.writeFileSync(j, JSON.stringify(out, null, 1));
})().catch((e) => { console.error(e); process.exit(1); });

module.exports = { audit, judge, report, FAR_M, FAR_SIZE, HOOKS };
