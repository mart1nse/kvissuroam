// What each effect costs the graphics card, weighed on the card it runs on (Martin, 20 Dec 2026, after two outside code
// reviews had guessed at the costs of the look's effects from their shaders: "the test for me on my mac", then "yep" to a
// version that also runs quietly on players' computers). Every figure about the card so far came from this machine's
// software drawing or from reading the code; the card's own timer (src/quality.js createGpuTimer) is there on Chrome and
// Edge on a computer, so the page can weigh its effects itself: standing still, the same view, each effect switched off
// for a moment and on again, its cost the card's time with it less the card's time without.
//
// Only switches that make no program anew: a look's value to 0 (a uniform or a pass that is skipped), a thing hidden, the
// car's mirror or the water's not drawn. The order is base, effect off, base, next effect off, base ..., so each effect is
// judged against the base on either side of it and a card that warms up or slows over the minute does not count against
// one effect. A window waits `settle` frames after a switch (the card's answers come a few frames late, the mirror fades
// over its round, the kept shadow redraws what changed) and then takes `take` frames' card times; frames that sent a
// picture or drew a thing for the first time are not given to it (main.js). Its figure is the mean of those frames but the wild ones.
//
// Nothing here draws or measures: main.js gives it the list, calls frame() each frame drawn and note() with each card time.
// tools/weigh-test.mjs drives it with a made-up card.
const SETTLE = 24, TAKE = 72;

export function createWeigh({ settle = SETTLE, take = TAKE } = {}) {
  let list = [], steps = [], at = -1, wait = 0, got = [], base = [], offs = [], res = null, why = '', listener = null;
  const trimmed = (a) => {
    if (!a.length) return NaN;
    // (a plain mean of all but the wild frames, over two and a half times the middle one: the mirror's look round is one
    // heavy frame in six and belongs in its cost, so nothing is cut by share)
    const s = a.slice().sort((x, y) => x - y), cut = s[s.length >> 1] * 2.5;
    let n = 0, t = 0;
    for (const v of s) if (v <= cut) { t += v; n++; }
    return t / n;
  };
  function restore() { for (const e of list) if (e.isOff) { try { e.on(); } catch (err) { console.warn(err); } e.isOff = false; } }
  // (an effect's own settling is scaled with the run's: a test's short run shortens it too)
  const own = (e) => (e.settle ? Math.ceil((e.settle * settle) / SETTLE) : settle);
  function begin(i) {
    at = i; got = [];
    const s = steps[i];
    // (the base after an effect: its settle is the effect's own, the thing coming back is what has to settle)
    wait = s >= 0 ? own(list[s]) : i > 0 ? own(list[steps[i - 1]]) : settle;
    if (s >= 0) { const e = list[s]; try { e.off(); e.isOff = true; } catch (err) { console.warn(err); e.failed = true; } }
    listener?.();
  }
  function end() {
    const s = steps[at], v = trimmed(got);
    if (s < 0) base.push(v); else offs[s] = v;
    if (s >= 0) { const e = list[s]; if (e.isOff) { try { e.on(); } catch (err) { console.warn(err); } e.isOff = false; } }
    if (at + 1 < steps.length) begin(at + 1);
    else finish();
  }
  function finish() {
    const b0 = trimmed(base);
    res = { base: b0, items: [] };
    let bi = 0;
    for (let i = 0; i < steps.length; i++) {
      if (steps[i] < 0) { bi++; continue; }
      const e = list[steps[i]], before = base[bi - 1], after = base[bi];
      const ref = Number.isFinite(after) ? (before + after) / 2 : before;
      res.items.push({ id: e.id, name: e.name, ms: ref - offs[steps[i]], off: offs[steps[i]], base: ref, failed: !!e.failed });
    }
    res.items.sort((a, b) => b.ms - a.ms);
    at = -1; why = 'done';
    listener?.();
  }
  return {
    get running() { return at >= 0; },
    get result() { return res; },
    get why() { return why; },
    // what the step now running is, for a line on the screen: [index, steps, name] or null
    get step() { return at < 0 ? null : [at + 1, steps.length, steps[at] < 0 ? 'everything on' : list[steps[at]].name]; },
    set onChange(f) { listener = f; },
    // effects: [{ id, name, off(), on(), settle? }]; only those whose switches exist
    start(effects) {
      if (at >= 0) return false;
      list = effects.map((e) => ({ ...e, isOff: false, failed: false }));
      steps = [-1];
      for (let i = 0; i < list.length; i++) steps.push(i, -1);
      base = []; offs = new Array(list.length).fill(NaN); res = null; why = '';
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
      const L = [head, `the card's time with everything on: ${res.base.toFixed(2)} ms a frame`];
      for (const r of res.items) L.push(`${r.name.padEnd(40)} ${r.failed ? 'could not be switched' : `${r.ms >= 0 ? '+' : ''}${r.ms.toFixed(2)} ms  (${Math.round((r.ms / res.base) * 100)} %)`}`);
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
