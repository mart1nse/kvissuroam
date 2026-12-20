// What each effect costs the graphics card, weighed on the card it runs on (Martin, 20 Dec 2026, after two outside code
// reviews had guessed at the costs of the look's effects from their shaders: "the test for me on my mac", then "yep" to a
// version that also runs quietly on players' computers). Every figure about the card so far came from this machine's
// software drawing or from reading the code; the card's own timer (src/quality.js createGpuTimer) is there on Chrome and
// Edge on a computer, so the page can weigh its effects itself: standing still, the same view, each effect switched off
// for a moment and on again, its cost the card's time with it less the card's time without.
//
// Only switches that make no program anew: a look's value to 0 (a uniform or a pass that is skipped), a thing hidden, the
// car's mirror or the water's not drawn. Each effect is switched off and on again `rounds` times, a short window each
// (`take` frames' card times after `settle` frames, for the card's answers come a few frames late and the mirror fades
// over its round), and its cost is the mean of each round's on less off, with how much the rounds disagree (the ±).
// So what changes slowly on the screen meanwhile (clouds and mist drifting across the view, a card warming up) falls
// alike on both halves of a round: Martin's first run on his Mac (20 Dec 2026, 2560 x 1440, 47 ms a frame) weighed each
// effect once against the frames before and after it, and the drifting clouds made costs of -14 ms. Frames that sent a
// picture or drew a thing for the first time are not given to it (main.js), nor wild frames over 1.5 times the middle.
//
// Nothing here draws or measures: main.js gives it the list, calls frame() each frame drawn and note() with each card time.
// tools/weigh-test.mjs drives it with a made-up card.
const SETTLE = 8, TAKE = 18, ROUNDS = 4;

export function createWeigh({ settle = SETTLE, take = TAKE, rounds = ROUNDS } = {}) {
  let list = [], steps = [], at = -1, wait = 0, got = [], ons = [], offs = [], res = null, why = '', listener = null;
  const mean = (a) => { let t = 0, n = 0; for (const v of a) if (Number.isFinite(v)) { t += v; n++; } return n ? t / n : NaN; };
  const trimmed = (a) => {
    if (!a.length) return NaN;
    // (a plain mean of all but the wild frames, over one and a half times the middle one: the mirror's look round is one
    // heavy frame in six and belongs in its cost, so nothing is cut by share)
    const s = a.slice().sort((x, y) => x - y), cut = s[s.length >> 1] * 1.5;
    let n = 0, t = 0;
    for (const v of s) if (v <= cut) { t += v; n++; }
    return t / n;
  };
  // (an effect's own settling, in frames: the mirror's fade, the shadow kept)
  const own = (e) => Math.max(settle, e.settle ? Math.ceil((e.settle * settle) / SETTLE) : 0);
  function restore() { for (const e of list) if (e.isOff) { try { e.on(); } catch (err) { console.warn(err); } e.isOff = false; } }
  function begin(i) {
    at = i; got = [];
    const st = steps[i], e = list[st.e];
    try {
      if (st.off && !e.isOff) { e.off(); e.isOff = true; } else if (!st.off && e.isOff) { e.on(); e.isOff = false; }
    } catch (err) { console.warn(err); e.failed = true; }
    wait = own(e);
    listener?.();
  }
  function end() {
    const st = steps[at], v = trimmed(got);
    (st.off ? offs : ons)[st.e].push(v);
    if (at + 1 < steps.length) begin(at + 1);
    else finish();
  }
  function finish() {
    restore();
    const items = [], bases = [];
    for (let i = 0; i < list.length; i++) {
      const d = ons[i].map((v, r) => v - offs[i][r]).filter(Number.isFinite), m = mean(d);
      const sd = d.length > 1 ? Math.sqrt(d.reduce((p, v) => p + (v - m) ** 2, 0) / (d.length - 1)) : NaN;
      const base = mean(ons[i]);
      bases.push(base);
      items.push({ id: list[i].id, name: list[i].name, ms: m, err: sd / Math.sqrt(d.length), off: mean(offs[i]), base, failed: !!list[i].failed });
    }
    items.sort((a, b) => b.ms - a.ms);
    res = { base: mean(bases), items };
    at = -1; why = 'done';
    listener?.();
  }
  return {
    get running() { return at >= 0; },
    get result() { return res; },
    get why() { return why; },
    // what the step now running is, for a line on the screen: [index, steps, name, off] or null
    get step() { return at < 0 ? null : [at + 1, steps.length, list[steps[at].e].name, steps[at].off]; },
    set onChange(f) { listener = f; },
    // effects: [{ id, name, off(), on(), settle? }]; only those whose switches exist
    start(effects) {
      if (at >= 0 || !effects.length) return false;
      list = effects.map((e) => ({ ...e, isOff: false, failed: false }));
      steps = [];
      // (off, on, then on, off and so on: a drift that grows over a round falls on the one half in one round and on the
      // other in the next, and cancels)
      for (let i = 0; i < list.length; i++) for (let r = 0; r < rounds; r++) steps.push({ e: i, off: r % 2 === 0 }, { e: i, off: r % 2 === 1 });
      ons = list.map(() => []); offs = list.map(() => []); res = null; why = '';
      begin(0);
      return true;
    },
    // the run broken off (the car moved, the page went to the garage): everything back on, nothing kept
    stop(w = 'stopped') { if (at < 0) return; restore(); at = -1; why = w; listener?.(); },
    // each frame drawn: counts down the window's settling
    frame() { if (at >= 0 && wait > 0) wait--; },
    // each card time that came back (not one of a frame that sent something or drew a thing first)
    note(ms) {
      if (at < 0 || wait > 0 || !(ms > 0) || !(ms < 1000)) return;
      got.push(ms);
      if (got.length >= take) end();
    },
    // the result as lines of text (for the panel, the console and COPY)
    text(head = '') {
      if (!res) return '';
      const L = [head, `the card's time with everything on: ${res.base.toFixed(2)} ms a frame (cost ± how much its ${rounds} rounds disagreed)`];
      for (const r of res.items) L.push(`${r.name.padEnd(40)} ${r.failed ? 'could not be switched' : `${r.ms >= 0 ? '+' : ''}${r.ms.toFixed(2)} ms ±${Number.isFinite(r.err) ? r.err.toFixed(2) : '?'}  (${Math.round((r.ms / res.base) * 100)} %)`}`);
      return L.filter(Boolean).join('\n');
    },
  };
}

// The panel on the screen while it weighs and after (only with ?weigh=1): what runs now, then the table with COPY and
// AGAIN. Rows are kept and only their text rewritten.
export function weighPanel({ onCopy, onAgain, onClose } = {}) {
  const el = document.createElement('div');
  el.style.cssText = 'position:fixed;left:50%;top:12px;transform:translateX(-50%);z-index:60;max-width:min(92vw,620px);'
    + 'background:rgba(20,12,34,0.86);color:#f4e8ff;font:12px/1.45 ui-monospace,Menlo,monospace;padding:10px 14px;'
    + 'border-radius:12px;white-space:pre;overflow:auto;max-height:80vh;pointer-events:auto';
  const text = document.createElement('div'), row = document.createElement('div');
  row.style.cssText = 'margin-top:8px;display:none;gap:8px';
  const btn = (label, fn) => {
    const b = document.createElement('button');
    b.textContent = label;
    b.style.cssText = 'font:inherit;color:#20102e;background:#f6c8ff;border:0;border-radius:8px;padding:4px 12px;cursor:pointer';
    b.onclick = (e) => { e.stopPropagation(); fn?.(b); };
    row.appendChild(b);
    return b;
  };
  btn('COPY', (b) => { onCopy?.(); b.textContent = 'COPIED'; setTimeout(() => { b.textContent = 'COPY'; }, 1500); });
  btn('AGAIN', () => onAgain?.());
  btn('CLOSE', () => { el.style.display = 'none'; onClose?.(); });
  el.append(text, row);
  document.body.appendChild(el);
  return {
    show(s, done = false) { el.style.display = ''; if (text.textContent !== s) text.textContent = s; row.style.display = done ? 'flex' : 'none'; },
    hide() { el.style.display = 'none'; },
  };
}
