// A phone's first drawings behind the loading bar, a little of them at a time, and with a note of what is being drawn (25 Dec 2026, Martin's Android
// phone at Riga: every program made and used once without trouble, then "it goes black for a sec and comes back w the error": the browser's one
// graphics process died in the first real drawing of the city's start, 15 megapixels of pictures, 10 MB of shapes and 45 programs' first use in one go).
//
// Everything three.js draws goes through its `renderBufferDirect`, and while the warm-up frames are drawn that is this one:
//   - a frame takes PX pixels of pictures and KINDS programs new to the kind of picture drawn into, then leaves out whatever would bring more:
//     nobody sees these frames, and the next one takes it up (`end` says whether something was left, and main.js draws that frame again). The shapes
//     go to the card before any of it, as three.js goes over the scene
//   - `doing` says what is under way, for the note a page leaves when its graphics are taken away (gfxLoss.lastStop)
//   - after such a loss (or ?careful=1) every thing drawn for the first time is waited for by itself, a pixel read back: when none comes the card has just
//     died of that thing. Its name goes into the note, and the browser keeps it: for a week that thing is not drawn there, so the game opens without it.
// `node tools/careful-test.mjs` (dev server) holds all of it with a card that dies when it is told to.
const PX = 2e6, KINDS = 6;
const KEY = 'kvissuroam.notdrawn', WEEK = 7 * 864e5, MOST = 6;
const MENDED = 0;              // (what was noted before this time has been mended since: Date.UTC(...) of the day a found thing is put right)

export const notDrawn = () => { try { return JSON.parse(localStorage.getItem(KEY) || '[]').filter((c) => Date.now() - c.t < WEEK && c.t > MENDED); } catch { return []; } };
const keep = (key, say, prog) => { try { localStorage.setItem(KEY, JSON.stringify([...notDrawn().filter((c) => c.key !== key), { key, say, prog, t: Date.now() }].slice(-MOST))); } catch { /* not kept */ } };

const names = (o) => { const n = []; for (let q = o; q && n.length < 3; q = q.parent) if (q.name) n.push(q.name); return n.join(' < '); };
const corners = (g) => g?.index?.count || g?.attributes?.position?.count || Object.values(g?.attributes || {})[0]?.count || 0;

// send(t): how a picture goes to the card (sendTex in main.js); each: every new thing by itself
export function createCareful({ renderer, scene, send, each = false }) {
  const gl = renderer.getContext(), P = renderer.properties, plain = renderer.renderBufferDirect;
  const list = notDrawn(), bad = new Set(list.map((c) => c.key)), badProg = new Set(list.filter((c, i) => c.prog && list.some((q, j) => j < i && q.prog === c.prog)).map((c) => c.prog)), leave = new WeakMap(), left = new Set();
  const went = new WeakSet(), pairs = new Set(), waited = new WeakMap();
  let on = false, few = false, dead = false, doing = '', more = 0, px = 0, kinds = 0, frames = 0, loose = '', start = false;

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
  const targetKind = () => { const t = renderer.getRenderTarget(); return t ? `${t.texture?.type}.${t.texture?.format}.${t.samples}.${t.textures?.length}` : 'screen'; };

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
  const died = (key, say, m) => { dead = true; doing = say; if (key && document.visibilityState === 'visible') keep(key, say, m ? progOf(m) : 0); };      // (put away meanwhile: a phone takes them then whatever is drawn)

  function draw(cam, sc, g, m, o, group) {
    if (dead) return undefined;
    if (bad.size) {                                  // (what the card died of before)
      let no = leave.get(g);
      if (no === undefined) { no = bad.has(keyOf(o, m, g)); leave.set(g, no); }
      if (no || (badProg.size && badProg.has(progOf(m)))) { left.add(no ? keyOf(o, m, g) : progOf(m)); return undefined; }
    }
    if (!on) return plain.call(renderer, cam, sc, g, m, o, group);
    const kind = targetKind(), pair = `${P.get(m).currentProgram?.id ?? m.uuid}>${kind}`;
    const pics = went.has(o) && !each ? [] : fresh(m), first = !pairs.has(pair), costs = pics.length > 0 || first;
    if (few && sc === scene && costs && !went.has(o) && (px >= PX || kinds >= KINDS)) { more++; return undefined; }
    const alone = each && (first || !waited.has(o) || waited.get(o) !== g), say = costs || alone ? sayOf(o, m, g) : '';
    went.add(o); pairs.add(pair);
    for (const t of pics) px += sizeOf(t);
    if (first) kinds++;
    if (!alone) {
      if (say) doing = `${doing.length > 90 ? '... ' + doing.slice(-80) : doing}${doing ? ', ' : ''}${nameOf(o, m)}`;
      loose = nameOf(o, m);
      return plain.call(renderer, cam, sc, g, m, o, group);
    }
    if (start) { start = false; doing = 'the shapes sent to the card'; if (!there(kind)) { died('', doing); return undefined; } }
    if (loose) { const l = loose; loose = ''; if (!there(kind)) { died('', `something seen before, up to ${l}`); return undefined; } }
    for (const t of pics) {
      const i = Array.isArray(t.image) ? t.image[0] : t.image;
      doing = `the picture ${i?.width}x${i?.height}${t.name ? ` ${t.name}` : ''} of ${say}`;
      send(t);
      if (!there(kind)) { died(keyOf(o, m, g), doing, m); return undefined; }
    }
    doing = say;
    waited.set(o, g);
    const r = plain.call(renderer, cam, sc, g, m, o, group);
    if (there(kind)) doing = ''; else died(keyOf(o, m, g), say, m);
    return r;
  }

  const put = () => { renderer.renderBufferDirect = on || bad.size ? draw : plain; };
  put();
  return {
    get doing() { return doing; }, get dead() { return dead; }, get on() { return on; }, get each() { return each; }, get frames() { return frames; },
    // what this page leaves out, in words ('' when nothing)
    get without() { return list.filter((c) => left.has(c.key) || left.has(c.prog)).map((c) => c.say + (badProg.has(c.prog) ? ' and all of its kind' : '')).join('; '); },
    // a warm-up frame begins (few: nobody sees it, so it may leave things for the next one)
    begin(unseen = true) { on = true; few = unseen; put(); more = px = kinds = 0; doing = ''; loose = ''; start = each; frames++; },
    // and ends: true when something was left for the next one
    end() { if (!dead && each && loose && !there(targetKind())) died('', `something seen before, up to ${loose}`); loose = ''; return !dead && more > 0; },
    // no more notes: three.js's own function again (but for what is to be left out); the last frame may still be under way on the card
    stop() { if (!on) return; on = false; put(); setTimeout(() => { if (!dead) doing = ''; }, 2000); },
    get ways() { return [...way].map(([k, w]) => `${k}:${w}`).join(' '); },
  };
}
