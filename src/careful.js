// A phone's first drawings behind the loading bar, a little of them at a time, and with a note of what is being drawn (25 Dec 2026, Martin's Android
// phone at Riga: every program made and used once without trouble, then "it goes black for a sec and comes back w the error": the browser's one
// graphics process died in the first real drawing of the city's start, 15 megapixels of pictures, 10 MB of shapes and 45 programs' first use in one go).
//
// Everything three.js draws goes through its `renderBufferDirect`, and while the warm-up frames are drawn that is this one:
//   - a frame takes PX pixels of pictures and KINDS programs new to the kind of picture drawn into, then leaves out whatever would bring more:
//     nobody sees these frames, and the next one takes it up (`end` says whether something was left, and main.js draws that frame again). The shapes
//     go to the card before any of it, as three.js goes over the scene
//   - `doing` says what is under way, for the note a page leaves when its graphics are taken away (gfxLoss.lastStop)
//   - after such a loss (or ?careful=1) everything drawn for the first time (a shape, its material, the kind of picture it goes into, a new picture) is waited
//     for by itself, a pixel read back: when none comes the card has just died of that thing. A program's first use is watched LINGER ms longer. (Until that
//     noon only a new thing or program was: his phone stopped after "something seen before, up to murcielago_glb", the plate of his own car.) Its name and how
//     long the card was at it (a crash or a hang) go into the note, and the browser keeps the name for a week: a car's or another lit surface is drawn with a
//     plain material there, and left out when that stops the card too; anything else is left out. So the game opens the next time.
// `node tools/careful-test.mjs` (dev server) holds all of it with a card that dies when it is told to.
import { MeshLambertMaterial } from 'three';

const PX = 2e6, KINDS = 6, LINGER = 45;
const KEY = 'kvissuroam.notdrawn', WEEK = 7 * 864e5, MOST = 6;
const MENDED = 0;              // (what was noted before this time has been mended since: Date.UTC(...) of the day a found thing is put right)

export const notDrawn = () => { try { return JSON.parse(localStorage.getItem(KEY) || '[]').filter((c) => Date.now() - c.t < WEEK && c.t > MENDED); } catch { return []; } };
// n: how many times the card died of it; sure: it was the thing under way (false: the last one before something nobody can name)
const keep = (key, say, prog, sure) => {
  try {
    const all = notDrawn(), was = all.find((c) => c.key === key);
    localStorage.setItem(KEY, JSON.stringify([...all.filter((c) => c !== was), { key, say, prog, n: was && was.sure !== false ? (was.n || 1) + 1 : 1, sure: sure || !!was, t: Date.now() }].slice(-MOST)));
  } catch { /* not kept */ }
};

const names = (o) => { const n = []; for (let q = o; q && n.length < 3; q = q.parent) if (q.name) n.push(q.name); return n.join(' < '); };
const corners = (g) => g?.index?.count || g?.attributes?.position?.count || Object.values(g?.attributes || {})[0]?.count || 0;

// send(t): how a picture goes to the card (sendTex in main.js); each: every new thing by itself
export function createCareful({ renderer, scene, send, each = false }) {
  const gl = renderer.getContext(), P = renderer.properties, plain = renderer.renderBufferDirect;
  const list = notDrawn().filter((c) => c.sure !== false), bad = new Map(list.map((c) => [c.key, c])), leave = new WeakMap(), left = new Map();
  const badProg = new Set(list.filter((c, i) => c.prog && list.some((q, j) => j < i && q.prog === c.prog)).map((c) => c.prog));
  const went = new WeakSet(), pairs = new Set(), waited = new WeakMap(), twins = new WeakMap();
  let on = false, few = false, dead = false, doing = '', more = 0, px = 0, kinds = 0, frames = 0, loose = '', start = false, last = null, t0 = 0, slow = 0, slowest = '';

  // a program told from another on the next page too: two things it died of with one program, and nothing is drawn with that one
  const sums = new WeakMap(), progOf = (m) => {
    const p = P.get(m).currentProgram;
    if (!p) return 0;
    let h = sums.get(p);
    if (h === undefined) { h = 1; const k = String(p.cacheKey); for (let i = 0; i < k.length; i++) h = (h * 31 + k.charCodeAt(i)) | 0; sums.set(p, h); }
    return h;
  };
  const nameOf = (o, m) => names(o) || m.name || m.type;
  // what tells a thing from another on the next page too
  const keyOf = (o, m, g) => `${nameOf(o, m)}|${m.name || m.type}|${o.isInstancedMesh ? 'copies ' : ''}${corners(g)}`;
  const where = (o, g) => { const c = g?.boundingSphere?.center, e = o.matrixWorld.elements; return c ? ` at ${Math.round(c.x + e[12])},${Math.round(c.z + e[14])}` : ''; };
  const sayOf = (o, m, g) => `${nameOf(o, m)} (${m.name || m.type}, ${corners(g)}${o.isInstancedMesh ? ` x ${o.count}` : ''}${where(o, g)})`;

  const fresh = (m) => {
    const out = new Set(), look = (t) => {
      if (Array.isArray(t)) { for (const q of t) if (q?.isTexture) look(q); return; }
      if (!t || !t.isTexture || t.isRenderTargetTexture || t.isVideoTexture || !(t.version > 0) || !t.image || t.image.complete === false) return;
      if (P.get(t).__version !== t.version) out.add(t);
    };
    for (const k in m) look(m[k]);
    const u = P.get(m).uniforms || m.uniforms;
    if (u) for (const k in u) look(u[k]?.value);
    return [...out];
  };
  const sizeOf = (t) => { const i = Array.isArray(t.image) ? t.image[0] : t.image; return (i?.width || 0) * (i?.height || 0) * (i?.depth || 1); };
  // (`depthsAlone`: the sun's shadow, whose colours are taken off it once it is made, src/shadowcache.js: no pixel to read there any more)
  const targetKind = () => { const t = renderer.getRenderTarget(); return t ? `${t.depthsAlone ? 'depths alone ' : ''}${t.texture?.type}.${t.texture?.format}.${t.samples}.${t.textures?.length}` : 'screen'; };

  // a pixel read back: false when none comes, as the card is gone then. From the picture just drawn into, which has to be finished for it; which of
  // the two ways a kind of picture is read is tried once. Where neither does (depths alone, several samples a pixel) from a small one of our own
  const u8 = new Uint8Array(4), f32 = new Float32Array(4), way = new Map();
  let own = null;
  function pixel(k, mark) {
    const a = k === 1 ? u8 : f32;
    a[0] = mark; a[1] = 14; a[2] = 15; a[3] = 92;
    gl.readPixels(0, 0, 1, 1, gl.RGBA, k === 1 ? gl.UNSIGNED_BYTE : gl.FLOAT, a);
    return a[0] !== mark || a[1] !== 14 || a[2] !== 15 || a[3] !== 92;
  }
  function ownPixel() {
    const was = gl.getParameter(gl.FRAMEBUFFER_BINDING);
    if (!own) {
      const wasR = gl.getParameter(gl.RENDERBUFFER_BINDING), r = gl.createRenderbuffer();
      own = gl.createFramebuffer();
      gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorage(gl.RENDERBUFFER, gl.RGBA8, 1, 1);
      gl.bindFramebuffer(gl.FRAMEBUFFER, own); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, r);
      gl.bindRenderbuffer(gl.RENDERBUFFER, wasR);
    } else gl.bindFramebuffer(gl.FRAMEBUFFER, own);
    const ok = pixel(1, 3) || pixel(1, 4);
    gl.bindFramebuffer(gl.FRAMEBUFFER, was);
    return ok;
  }
  function there(kind) {
    if (gl.isContextLost()) return false;
    let w = way.get(kind);
    if (w === undefined) {
      w = pixel(1, 3) || pixel(1, 4) ? 1 : pixel(2, 3) || pixel(2, 4) ? 2 : 0;
      for (let i = 0; i < 8 && gl.getError(); i++) if (gl.isContextLost()) return false;
      way.set(kind, w);
      if (w) return true;
    }
    return w ? pixel(w, 3) || pixel(w, 4) : ownPixel();
  }
  // (put away meanwhile: a phone takes them then whatever is drawn. Nothing under way: the last new thing before it, which counts from the second time on)
  function died(key, say, m) {
    const ms = Math.round(performance.now() - t0), sure = !!key;
    dead = true;
    if (!sure && last) { key = last.key; m = last.m; say = `${say}, last new ${last.say}`; }
    doing = `${say}, after ${ms} ms`;
    const kind = targetKind();
    let before = null;
    try { before = localStorage.getItem(KEY); } catch { /* none kept */ }
    if (key && document.visibilityState === 'visible') keep(key, say, m ? progOf(m) : 0, sure);
    // (a card that is there all the same after four seconds: that kind of picture is not one to read a pixel from, and nothing is blamed)
    setTimeout(() => {
      if (gl.isContextLost()) return;
      console.warn('careful: no pixel, but the graphics are there:', doing);
      try { if (before === null) localStorage.removeItem(KEY); else localStorage.setItem(KEY, before); } catch { /* as it is */ }
      way.set(kind, 0); dead = false; doing = '';
    }, 4000);
  }
  const busy = (ms) => { const to = performance.now() + ms; while (performance.now() < to); };
  // a car's or another lit surface's plain stand-in: its picture and colour alone
  function twin(m) {
    let t = twins.get(m);
    if (!t) {
      t = new MeshLambertMaterial({ map: m.map, color: m.color, side: m.side, transparent: m.transparent, opacity: m.opacity, alphaTest: m.alphaTest, vertexColors: m.vertexColors, depthWrite: m.depthWrite, fog: m.fog });
      t.name = `plain ${m.name || m.type}`; t.userData.shared = true;
      twins.set(m, t);
    }
    return t;
  }
  // how a thing is drawn: 0 as ever, 1 plain, 2 not at all
  function treat(o, m, g) {
    let by = leave.get(g);
    if (!by) leave.set(g, by = new Map());
    let c = by.get(m);
    if (c === undefined) { c = bad.get(keyOf(o, m, g)) || null; by.set(m, c); }
    const all = badProg.size && badProg.has(progOf(m));
    if (!c && !all) return 0;
    const how = m.isMeshStandardMaterial && !(c?.n > 1) ? 1 : 2;
    left.set(c ? c.key : progOf(m), Math.max(how, left.get(c ? c.key : progOf(m)) || 0));
    return how;
  }

  function draw(cam, sc, g, m, o, group) {
    if (dead) return undefined;
    const own = m;                                   // (the thing's name goes by its own material)
    if (bad.size) {                                  // (what the card died of before)
      const how = treat(o, m, g);
      if (how === 2) return undefined;
      if (how === 1) m = twin(m);
    }
    if (!on) return plain.call(renderer, cam, sc, g, m, o, group);
    const kind = targetKind(), pair = `${P.get(m).currentProgram?.id ?? m.uuid}>${kind}`;
    const pics = went.has(o) && !each ? [] : fresh(m), first = !pairs.has(pair), costs = pics.length > 0 || first;
    if (few && sc === scene && costs && !went.has(o) && (px >= PX || kinds >= KINDS)) { more++; return undefined; }
    let alone = false;
    if (each) {
      const it = `${g.id}.${m.id}.${kind}`;
      let had = waited.get(o);
      if (!had) waited.set(o, had = new Set());
      alone = first || pics.length > 0 || !had.has(it);
      had.add(it);
    }
    const say = costs || alone ? sayOf(o, own, g) + (m === own ? '' : ' plain') : '';
    went.add(o); pairs.add(pair);
    for (const t of pics) px += sizeOf(t);
    if (first) kinds++;
    if (!alone) {
      if (say) doing = `${doing.length > 90 ? '... ' + doing.slice(-80) : doing}${doing ? ', ' : ''}${nameOf(o, own)}`;
      if (each && !loose) t0 = performance.now();
      loose = nameOf(o, own);
      return plain.call(renderer, cam, sc, g, m, o, group);
    }
    if (start) { start = false; t0 = performance.now(); doing = 'the shapes sent to the card'; if (!there(kind)) { died('', doing); return undefined; } }
    if (loose) { const l = loose; loose = ''; if (!there(kind)) { died('', `something seen before, up to ${l}`); return undefined; } }
    const key = keyOf(o, own, g);
    t0 = performance.now();
    for (const t of pics) {
      const i = Array.isArray(t.image) ? t.image[0] : t.image;
      doing = `the picture ${i?.width}x${i?.height}${t.name ? ` ${t.name}` : ''} of ${say}`;
      send(t);
      if (!there(kind)) { died(key, doing, own); return undefined; }
    }
    doing = say;
    t0 = performance.now();
    const r = plain.call(renderer, cam, sc, g, m, o, group);
    if (!there(kind)) { died(key, say, own); return r; }
    const ms = performance.now() - t0;
    if (ms > slow) { slow = ms; slowest = nameOf(o, own); }
    if (first) { busy(LINGER); if (!there(kind)) { died(key, `${say}, a moment after it was drawn`, own); return r; } }
    last = { key, say, m: own };
    doing = '';
    return r;
  }

  const put = () => { renderer.renderBufferDirect = on || bad.size ? draw : plain; };
  put();
  return {
    get doing() { return doing; }, get dead() { return dead; }, get on() { return on; }, get each() { return each; }, get frames() { return frames; },
    // what this page draws plain or leaves out, in words ('' when nothing)
    get without() {
      return list.filter((c) => left.has(c.key) || left.has(c.prog)).map((c) => `${c.say}${badProg.has(c.prog) ? ' and all of its kind' : ''}${(left.get(c.key) || left.get(c.prog)) === 1 ? ' (drawn plain)' : ' (left out)'}`).join('; ');
    },
    // the thing the card was longest at, for the note
    get slowest() { return slow >= 100 ? `${slowest} ${Math.round(slow)} ms` : ''; },
    // a warm-up frame begins (few: nobody sees it, so it may leave things for the next one)
    begin(unseen = true) { on = true; t0 = performance.now(); few = unseen; put(); more = px = kinds = 0; doing = ''; loose = ''; start = each; frames++; },
    // and ends: true when something was left for the next one
    end() { if (!dead && each && loose && !there(targetKind())) died('', `something seen before, up to ${loose}`); loose = ''; return !dead && more > 0; },
    // no more notes: three.js's own function again (but for what is to be left out); the last frame may still be under way on the card
    stop() { if (!on) return; on = false; put(); setTimeout(() => { if (!dead) doing = ''; }, 2000); },
    get ways() { return [...way].map(([k, w]) => `${k}:${w}`).join(' '); },
  };
}
