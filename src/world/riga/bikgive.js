// What gives beside Biķernieki's rallycross track (Martin, 29 Dec 2026, of the tyres inside the hairpin in the wood: "make the inside tyres soft so they
// compress a little when cutting the corner", and of the walls outside its bends: "make this outside wall soft, a bit like the ahvenisto soft walls but
// perhaps not that much"): the banks of lorry tyres, the tyre walls under a printed cloth, the one under black belt. A car leans into them, is slowed
// on the way (src/cars/tyrewall.js, `soft`: the points of a line, each with its room), and they come back when it goes: the banks nearly all the way,
// the walls to half of the dent, which stays until the garage. What stands firm behind is the plan's (tools/riga/bikernieki/rx/plan.py, GIVE: the same
// rooms as here).
//
// Drawn as copies of Blender's bays, fine near the car and plain past that. A bay that is pushed is taken out of both and drawn by a shape of its own,
// its corners moved in here: in all of them no work at all until a car has touched one, then only while something still moves.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { bakedCopies, bakeMat, settle } from '../tln/bake.js';
import { L, PER } from './bikbays.js';

const HIDE = new THREE.Matrix4().makeScale(0, 0, 0);
const rnd = (i, k) => { const n = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return n - Math.floor(n); };

export function createBikGives(world, { shadows = true, phone = false } = {}) {
  const runs = world.bikGives, own = [], MOST = phone ? 6 : 16, f = phone ? 0.55 : 1, SRC = new Map(), D = new Float64Array((PER + 2) * 3), G = new Float64Array(5);
  let clock = 0, turn = 0;

  // a model's corners as Blender made them (a phone's page lets its own copy go once the card has them)
  const kept = (parts) => { let s = SRC.get(parts); if (!s) SRC.set(parts, (s = parts.map(({ geo }) => ({ pos: geo.attributes.position.array.slice(), nor: geo.attributes.normal.data.array.slice() })))); return s; };
  // (how it creases, a figure a corner, worked out once)
  const creases = (P, u0) => { const c = new Float32Array(P.length / 3); for (let v = 0, i = 0; v < P.length; v += 3, i++) c[i] = 0.05 * Math.sin((P[v] + u0) * 13 + P[v + 1] * 7); return c; };

  // How a bank runs out into the field behind it (`back`): Blender's shape, its heights over the ground, laid here on the ground as it is. At the bays (K.deep behind the face) it is
  // theirs, corner by corner; from there it goes over to the field's own heights and, where the line bends, to a way half between two bays', so there is no step and no gap.
  const ease = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }, LIFT = phone ? 0.04 : 0;
  const turned = (a, b) => { const d = b - a; return a + 0.5 * Math.atan2(Math.sin(d), Math.cos(d)); };
  function* outOf(run, M, h) {
    const { K, kind, bays } = run, A = M[K.back]?.[0]?.geo, E = M[`${kind}endback`]?.[0]?.geo;
    if (!A || !E) return null;
    const n = A.attributes.position.count * bays.length + E.attributes.position.count * 2, t = A.index.count * bays.length + E.index.count * 2;
    const pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), col = new Uint8Array(n * 4), uv = new Uint16Array(n * 2), idx = n < 65536 ? new Uint16Array(t) : new Uint32Array(t);
    let v0 = 0, t0 = 0;
    const lay = (g, b, off, end) => {
      const P = g.attributes.position.array, N = g.attributes.normal.data.array, C = g.attributes.color.data.array, U = g.attributes.uv.array, I = g.index.array, i = bays.indexOf(b), k = end ? 1 : b.k, c = Math.cos(b.yaw), s = Math.sin(b.yaw);
      const left = bays[i + (b.back ? 1 : -1)], right = bays[i + (b.back ? -1 : 1)], yl = left ? turned(b.yaw, left.yaw) : b.yaw, yr = right ? turned(b.yaw, right.yaw) : b.yaw;
      for (let q = 0; q < P.length / 3; q++) {
        const u = P[q * 3] * k + off, v = P[q * 3 + 2], w = end ? 1 : ease((v - K.deep) / 0.9), f = u / b.half, yaw = end ? b.yaw : b.yaw + (f < 0 ? -f * (yl - b.yaw) : f * (yr - b.yaw)), far = v - K.deep, over = end ? 0 : Math.max(0, far);
        const near = v - over, x = b.x + u * c + near * s + over * Math.sin(yaw), z = b.z - u * s + near * c + over * Math.cos(yaw), o = v0 + q;
        pos[o * 3] = x; pos[o * 3 + 1] = (1 - w) * (b.y + b.climb * u) + w * (h(x, z) + LIFT) + P[q * 3 + 1]; pos[o * 3 + 2] = z;
        nor[o * 4] = N[q * 4] * c + N[q * 4 + 2] * s; nor[o * 4 + 1] = N[q * 4 + 1]; nor[o * 4 + 2] = N[q * 4 + 2] * c - N[q * 4] * s;
        for (let j = 0; j < 3; j++) col[o * 4 + j] = Math.min(255, C[q * 4 + j] * (1 + (b.shade - 1) * (1 - w)));
        col[o * 4 + 3] = 255; uv[o * 2] = U[q * 2]; uv[o * 2 + 1] = U[q * 2 + 1];
      }
      for (let q = 0; q < I.length; q++) idx[t0 + q] = v0 + I[q];
      v0 += P.length / 3; t0 += I.length;
    };
    for (const b of bays) { lay(A, b, 0, false); if (jobs.late()) yield; }
    for (const last of [false, true]) { const b = bays[last ? bays.length - 1 : 0]; lay(E, b, (last !== b.back ? 1 : -1) * (b.half - 0.01), true); }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(nor, 4), 3, 0, true));
    geo.setAttribute('color', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(col, 4), 3, 0, true));
    geo.setAttribute('uv', new THREE.Float16BufferAttribute(uv, 2)); geo.setIndex(new THREE.BufferAttribute(idx, 1));
    geo.computeBoundingBox(); geo.computeBoundingSphere(); geo.userData.boxed = true;
    return settle(new THREE.Mesh(geo, bakeMat('rxturf')), { within: K.near * 3.4 * f, name: `bikernieki ${K.back}` }, 'rxturf');
  }

  function* build(all0, M, h, sets) {
    let no = 0;
    for (const run of runs) {
      const { K, kind, bays } = run, group = (run.set && sets?.[run.set]) || all0, lists = new Map(), names = K.names || [kind];
      no++;
      const put = (b, name, e, far) => { if (!M[name]) { console.warn(`bikernieki: no model ${name}`); return; } let l = lists.get(name); if (!l) lists.set(name, (l = { far, e: [], b: [] })); l.e.push(e); l.b.push(b); };
      bays.forEach((b, i) => {
        const c = Math.cos(b.yaw), s = Math.sin(b.yaw), a = h(b.x - c * b.half, b.z + s * b.half), d = h(b.x + c * b.half, b.z - s * b.half), y = (a + d) / 2, r = rnd(no * 97 + i, 1), g = 0.9 + 0.16 * r;
        const dip = Math.min(0.12, Math.max(0, y - h(b.x, b.z) - 0.04)), tint = new THREE.Color(g, g * 0.995, g * (r > 0.7 ? 0.96 : 1)), name = names[Math.floor(rnd(no * 97 + i, 2) * names.length)], climb = (d - a) / (2 * b.half);
        b.at = []; b.forms = []; b.y = y - dip; b.climb = climb; b.shade = g;
        const piece = (n, u, k) => {
          const e = [b.x + u * c, y - dip + u * climb, b.z - u * s, b.yaw, tint, [k, 1, 1], climb];
          b.forms.push({ name: n, e, u });
          put(b, n, e, false); put(b, n === name && K.far ? K.far : `${n}far`, e, true);
        };
        piece(name, 0, b.k);
        // (its ends, closed)
        for (const last of [false, true]) if (i === (last ? bays.length - 1 : 0)) piece(`${kind}end`, (last !== b.back ? 1 : -1) * (b.half - 0.01), 1);
      });
      const all = [];
      // (the posts of black rubber before it round a bend, which take the speed of whoever rides it: bikbays.js `poles`)
      if (run.poles?.length && M.rxpole) {
        const list = run.poles.map((q, i) => { const r = rnd(no * 97 + i, 5), g = 0.88 + 0.18 * r; return [q.x, h(q.x, q.z), q.z, q.yaw, new THREE.Color(g, g, g), [0.96 + 0.1 * r, 0.93 + 0.12 * rnd(no * 97 + i, 6), 1], 0]; });
        for (const far of [false, true]) for (const m of bakedCopies(M[far ? 'rxpolefar' : 'rxpole'], list, { shadows: shadows && far, within: far ? 260 * f : 45 * f, beyond: far ? 45 * f : 0, name: 'bikernieki poles' })) { group.add(m); if (!far) postsOf(run, m, M.rxpole); }
      }
      for (const [name, l] of lists) {
        if (!l.far) kept(M[name]);
        for (const m of bakedCopies(M[name], l.e, { shadows: shadows && l.far, within: l.far ? K.reach : K.near * f, beyond: l.far ? K.near * f : 0, name: `bikernieki ${name}` })) {
          if (l.far) { m.userData.casts = true; m.userData.shadowStill = 'now'; }
          l.b.forEach((b, j) => b.at.push(m, j));
          all.push(m);
        }
        if (jobs.late()) yield;
      }
      if (!all.length) continue;
      const ball = all[0].boundingSphere.clone();
      for (const m of all) ball.union(m.boundingSphere);
      ball.radius += 0.6;
      for (const m of all) { m.boundingSphere = ball; group.add(m); }
      run.M = M; run.group = group;
      if (K.back) { const m = yield* outOf(run, M, h); if (m) group.add(m); }
      yield;
    }
  }

  const show = (b, on) => { for (let j = 0; j < b.at.length; j += 2) { const m = b.at[j], i = b.at[j + 1]; m.setMatrixAt(i, on ? b.was[j / 2] : HIDE); m.instanceMatrix.needsUpdate = true; } };
  // a pushed bay's own shape: the copies' material and lists, its corners its own
  function take(run, b) {
    if (own.length >= MOST) { let old = 0; for (let k = 1; k < own.length; k++) if (own[k].turn < own[old].turn) old = k; drop(own[old]); own.splice(old, 1); }
    b.run = run; b.meshes = [];
    b.was = [];
    for (let j = 0; j < b.at.length; j += 2) { const m = new THREE.Matrix4(); b.at[j].getMatrixAt(b.at[j + 1], m); b.was.push(m); }
    for (const { name, e, u } of b.forms) {
      const parts = run.M[name], src = parts && SRC.get(parts);
      if (!src) continue;
      parts.forEach(({ part, geo }, q) => {
        const g = new THREE.BufferGeometry(), pos = src[q].pos.slice(), nor = src[q].nor.slice();
        for (const [n, a] of Object.entries(geo.attributes)) if (n !== 'position' && n !== 'normal') g.setAttribute(n, a);
        g.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
        const list = new THREE.InterleavedBuffer(nor, 4).setUsage(THREE.DynamicDrawUsage);
        g.setAttribute('normal', new THREE.InterleavedBufferAttribute(list, 3, 0, true));
        g.setIndex(geo.index); g.boundingSphere = geo.boundingSphere.clone(); g.boundingSphere.radius += 0.5;
        const like = b.at.find((m, j) => !(j & 1) && m.name === `bikernieki ${name} ${part}`), m = new THREE.InstancedMesh(g, like.material, 1);
        m.setMatrixAt(0, b.was[b.at.indexOf(like) / 2]); m.setColorAt(0, e[4]); m.computeBoundingSphere();
        m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; m.name = `bikernieki pushed ${part}`;
        m.userData.within = run.K.reach; m.userData.shadowStill = 'now';
        run.group.add(m);
        b.meshes.push({ m, src: src[q], pos, nor, list, u: u / b.k });
      });
    }
    show(b, false);
    own.push(b);
  }
  function drop(b) {
    show(b, true);
    for (const { m } of b.meshes) {
      m.removeFromParent();
      // (what it shares with the bay's own shape stays on the card: only its own two lists go)
      for (const n of Object.keys(m.geometry.attributes)) if (n !== 'position' && n !== 'normal') m.geometry.deleteAttribute(n);
      m.geometry.setIndex(null); m.geometry.dispose(); m.dispose();
    }
    b.meshes = null;
  }

  // how far it is pushed at u: into the wall, along it, its shaking, and how the first changes along it (a soft curve through the points beside)
  function at(u) {
    const t = (u / L + 0.5) * PER + 0.5, j = Math.max(1, Math.min(PER, Math.round(t))), q = Math.max(-0.5, Math.min(0.5, t - j)), a = 0.5 * (0.5 - q) * (0.5 - q), c = 0.5 * (0.5 + q) * (0.5 + q), b = 1 - a - c, k = j * 3;
    G[0] = D[k - 3] * a + D[k] * b + D[k + 3] * c; G[1] = D[k - 2] * a + D[k + 1] * b + D[k + 4] * c; G[2] = D[k - 1] * a + D[k + 2] * b + D[k + 5] * c;
    G[3] = ((q - 0.5) * D[k - 3] - 2 * q * D[k] + (q + 0.5) * D[k + 3]) * (PER / L);
  }
  function bend(run, b, i) {
    const { W, K } = run, bx = Math.sin(b.yaw), bz = Math.cos(b.yaw);
    for (let j = -1; j <= PER; j++) {
      const n = Math.max(0, Math.min(W.n - 1, i * PER + (b.back ? PER - 1 - j : j))), o = (j + 1) * 3;
      D[o] = W.dx[n] * bx + W.dz[n] * bz; D[o + 1] = (W.dx[n] * bz - W.dz[n] * bx) / b.k; D[o + 2] = W.wob[n];
    }
    for (const { m, src, pos, nor, list, u: u0 } of b.meshes) {
      const P = src.pos, N = src.nor, C = (src.crease ||= creases(P, u0)), thin = K.thin > 0.99;
      for (let v = 0, w = 0; v < P.length; v += 3, w += 4) {
        const u = P[v] + u0, y = P[v + 1], z = P[v + 2];
        // (behind what gives nothing moves)
        if (thin && z >= K.deep) continue;
        at(u);
        const d = G[0], t = Math.max(0, Math.min(1, z / K.deep)), deep = 1 - K.thin * t * t * (3 - 2 * t), lean = y > 0.7 ? 1 - 0.5 * Math.min(0.6, y - 0.7) : 1, foot = y < 0.15 ? 0.8 + Math.max(0, y) * 1.33 : 1, e = deep * lean * foot;
        const crease = d * C[w >> 2], shake = G[2] < 0.001 ? 0 : G[2] * Math.sin(clock * 17 + u * 2.4) * Math.max(0, y) * deep;
        pos[v] = P[v] + G[1] * e; pos[v + 1] = y + (y > 0.1 ? d * K.rise * Math.min(1, y / 0.5) * (1 - t * 0.6) : 0); pos[v + 2] = z + (d + crease) * e + shake;
        // (which way it faces now)
        const gz = -(d * K.thin * 6 * t * (1 - t)) / K.deep, k = N[w + 2] / Math.max(0.25, 1 + gz), nx = N[w] - G[3] * e * k, nz = k, ny = N[w + 1], len = 127 / Math.max(1, Math.sqrt(nx * nx + ny * ny + nz * nz));
        nor[w] = nx * len; nor[w + 1] = ny * len; nor[w + 2] = nz * len;
      }
      m.geometry.attributes.position.needsUpdate = true; list.needsUpdate = true;
      m.userData.shadowNow = true;
    }
    b.turn = ++turn;
  }

  // A post that a car has hit bends along the wall, the more the nearer its foot, and swings back upright (Martin, 30 Dec 2026: "a dark pole, which bends somewhat but takes the speed
  // out"): drawn meanwhile by a shape of its own, its corners laid round an arc here; three at once, no work at all for one that stands.
  const posts = [], bent = [], BENT = 3, TALL = 1.12, ROOT = 0.07;
  function postsOf(run, m, parts) {
    const src = kept(parts), q = parts.findIndex(({ part }) => m.name === `bikernieki poles ${part}`);
    if (q < 0) return;
    run.poles.forEach((p, i) => { if (!p.made) posts.push((p.made = { snag: p.snag, forms: [], own: null, a: 0, v: 0, m: new THREE.Matrix4() })); p.made.forms.push({ copies: m, i, src: src[q], geo: parts[q].geo }); });
  }
  function raise(p) {
    p.forms[0].copies.getMatrixAt(p.forms[0].i, p.m);
    p.own = p.forms.map(({ copies, i, src, geo }) => {
      const g = new THREE.BufferGeometry(), pos = src.pos.slice(), nor = src.nor.slice(), list = new THREE.InterleavedBuffer(nor, 4).setUsage(THREE.DynamicDrawUsage), tint = new THREE.Color();
      for (const [n, a] of Object.entries(geo.attributes)) if (n !== 'position' && n !== 'normal') g.setAttribute(n, a);
      g.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
      g.setAttribute('normal', new THREE.InterleavedBufferAttribute(list, 3, 0, true));
      g.setIndex(geo.index); g.boundingSphere = geo.boundingSphere.clone(); g.boundingSphere.radius += 0.6;
      const m = new THREE.InstancedMesh(g, copies.material, 1);
      copies.getColorAt(i, tint); m.setMatrixAt(0, p.m); m.setColorAt(0, tint); m.computeBoundingSphere();
      m.receiveShadow = true; m.matrixAutoUpdate = false; m.name = 'bikernieki bent post'; m.userData.shadowStill = 'now';
      copies.parent.add(m); copies.setMatrixAt(i, HIDE); copies.instanceMatrix.needsUpdate = true;
      return { m, src, pos, nor, list };
    });
  }
  function lower(p) {
    p.forms.forEach(({ copies, i }) => { copies.setMatrixAt(i, p.m); copies.instanceMatrix.needsUpdate = true; });
    for (const { m } of p.own) {
      m.removeFromParent();
      for (const n of Object.keys(m.geometry.attributes)) if (n !== 'position' && n !== 'normal') m.geometry.deleteAttribute(n);
      m.geometry.setIndex(null); m.geometry.dispose(); m.dispose();
    }
    p.own = null; p.a = p.v = 0;
  }
  function arc(p) {
    const k = Math.abs(p.a) < 1e-4 ? 1e-4 : p.a / (TALL - ROOT);
    for (const { src, pos, nor, list, m } of p.own) {
      const P = src.pos, N = src.nor;
      for (let v = 0, w = 0; v < P.length; v += 3, w += 4) {
        const y = P[v + 1] - ROOT;
        if (y <= 0) continue;
        const f = k * y, c = Math.cos(f), s = Math.sin(f);
        pos[v] = (1 - c) / k + P[v] * c; pos[v + 1] = ROOT + s / k - P[v] * s;
        nor[w] = N[w] * c + N[w + 1] * s; nor[w + 1] = N[w + 1] * c - N[w] * s;
      }
      m.geometry.attributes.position.needsUpdate = true; list.needsUpdate = true;
    }
  }
  function sway(dt) {
    for (let i = 0; i < posts.length; i++) {
      const p = posts[i], hit = p.snag.hit;
      if (hit === 0) continue;
      p.snag.hit = 0;
      if (!p.forms[0].copies.parent) continue;
      if (!p.own) { if (bent.length >= BENT) lower(bent.shift()); raise(p); bent.push(p); }
      p.v += Math.max(-13, Math.min(13, hit * 0.75));                    // (rad/s: some 50 degrees at the head at 60 km/h)
    }
    for (let i = bent.length - 1; i >= 0; i--) {
      const p = bent[i];
      for (let left = Math.min(dt, 0.1); left > 0; left -= 0.008) { const h = Math.min(left, 0.008); p.v += (-120 * p.a - 6.5 * p.v) * h; p.a = Math.max(-1.1, Math.min(1.1, p.a + p.v * h)); }
      if (Math.abs(p.a) < 0.006 && Math.abs(p.v) < 0.06) { lower(p); bent.splice(i, 1); } else arc(p);
    }
  }

  return {
    build,
    info: () => ({ runs: runs.length, bays: runs.reduce((s, r) => s + r.bays.length, 0), pushed: own.length }),
    // every frame, after the walls' own tick (biktyres.js) and before their marks are wiped
    tick(dt) {
      clock += dt;
      sway(dt);
      for (let r = 0; r < runs.length; r++) {
        const run = runs[r], W = run.W;
        if (!W.anyDirty) continue;
        W.anyDirty = false;
        if (!run.group) continue;
        for (let i = 0; i < run.bays.length; i++) {
          const b = run.bays[i];
          let moved = false, pushed = false;
          for (let n = Math.max(0, i * PER - 1), e = Math.min(W.n, (i + 1) * PER + 1); n < e; n++) {
            if (W.dirty[n]) moved = true;
            if (W.dx[n] * W.dx[n] + W.dz[n] * W.dz[n] > 1e-5 || W.wob[n] > 0.002) pushed = true;
          }
          if (!moved) continue;
          if (pushed) { if (!b.meshes) take(run, b); bend(run, b, i); } else if (b.meshes) { own.splice(own.indexOf(b), 1); drop(b); }
        }
        W.dirty.fill(0);
      }
    },
  };
}
