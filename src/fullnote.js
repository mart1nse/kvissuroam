// This city's room full and the other city's has room (Martin 2 Dec 2026: "in the extreme case when one room is full,
// let players be diverted to the other one? or show a warning that server is full on the city card"): a small pill at
// the top, "TARTU IS FULL · TALLINN HAS ROOM, 42 ONLINE  [GO TO TALLINN ⇄]", in the garage and while driving. Offered,
// not forced: the player may rather wait in the queue and drive offline meanwhile. Its ✕ puts it away until the room
// is full again another time.
// Light: no request of its own (the other room's count and fullness come with the /api/online answer the page asks
// for every 30 s anyway, src/race/board.js askOnline), one element made the first time, looked at every 2 s.
export function createFullNote(parent, { full, otherFull, otherOnline, queue, here, other, go, visible = () => true }) {
  let el = null, textEl = null, goEl = null, shown = false, put = false, wasFull = false, key = '';
  function make() {
    el = document.createElement('div');
    el.id = 'fullnote';
    el.setAttribute('role', 'status');
    el.innerHTML = '<span class="t"></span><button class="go" type="button"></button><button class="x" type="button" aria-label="Close">✕</button>';
    textEl = el.querySelector('.t');
    goEl = el.querySelector('.go');
    goEl.addEventListener('click', (e) => { e.currentTarget.blur(); go(); });
    el.querySelector('.x').addEventListener('click', (e) => { e.currentTarget.blur(); put = true; tick(); });
    parent.appendChild(el);
  }
  function tick() {
    const f = !!full();
    if (f && !wasFull) put = false;        // (full again another time: offered again)
    wasFull = f;
    const n = otherOnline();
    const want = f && !put && !otherFull() && n != null && visible();
    if (want) {
      if (!el) make();
      // (other: a name, or with more than one other city the name of the one with room now, asked each time)
      const o = typeof other === 'function' ? other() : other;
      const q = queue(), k = `${n}|${q}|${o}`;
      if (k !== key) {
        key = k;
        textEl.innerHTML = `<b>${here} IS FULL</b>${q ? ` · ${ordinal(q)} IN QUEUE` : ''} · ${o} HAS ROOM, ${n} ONLINE`;
        goEl.textContent = `GO TO ${o} ⇄`;
      }
    }
    if (want !== shown && el) { shown = want; el.classList.toggle('on', want); }
  }
  setInterval(tick, 2000);
  return { tick, get shown() { return shown; } };
}

const ordinal = (n) => `${n}${n % 100 >= 11 && n % 100 <= 13 ? 'TH' : ['TH', 'ST', 'ND', 'RD'][n % 10] || 'TH'}`;
