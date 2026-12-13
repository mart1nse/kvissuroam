// The longest jumps off the ERM's roof, by the roof (Martin, 30 Nov 2026: "if you are on the roof of erm or have been
// there less than 2 min ago, then show a small 10 place leaderboard of longest jumps. on desktop on the right side,
// something see-through and minimal perhaps like the ongoing race info"). The board is the server's (worker/index.js
// jumpTop, one line a driver), asked for once when the panel first shows and kept up by its 'jb' messages. On a
// phone the five longest, beside the minimap (the right side there is the online list and the pedals). The metres
// play the jump's replay. Its title folds it to one line and opens it again (Martin 2 Dec 2026: "give an option to
// collapse it"; kept in this browser, as the terrace lap board's). Nothing is drawn in the scene: a small list in the
// page, written only when it changes. A line is the place, the name, what drove it, a bounce's mark and the metres:
// no car, and the bounce said short (B, BB, B×3), so that the name shows whole (Martin 13 Dec 2026: "remove the car
// name from erm jump widget, change boing to B and BB so that user would be shown better"; the car is in LAP TIMES).
import { escapeHtml } from '../race/race.js';
import { inpIcon } from '../race/inpicons.js';
import { boing, boingShort, BOING_TIP } from './ermjump.js';

const SHOW_S = 120;       // s after the car was last on the roof
const MIN_KEY = 'kvissuroam.jumpBoardMin';
const BEST_KEY = 'kvissuroam.ermJumpBest';   // (this browser's own longest, src/world/ermjump.js)

export function createJumpBoard({ mp, touch, onWatch = null }) {
  const el = document.createElement('div');
  el.id = 'jumpbox';
  el.className = 'hidden';
  el.setAttribute('aria-live', 'off');
  document.body.appendChild(el);
  let shown = false, top = null, asked = false, name = '', min = false;
  try { min = localStorage.getItem(MIN_KEY) === '1'; } catch { /* private mode */ }
  const ROWS = touch ? 5 : 10;
  function render() {
    top = mp.jumps;
    name = (mp.name || '').toLowerCase();
    const list = top || [];
    const mine = list.findIndex((r) => r.name.toLowerCase() === name);
    // (the bounce's mark has a slot of its own in every line once any line shown has one: what drove it and the
    // metres then stand in columns)
    const slot = list.some((r, i) => r.bn && (i < ROWS || i === mine));
    const row = (r, i) => `<li class="${i === mine ? 'me' : ''}"><span class="p">${i + 1}</span><span class="n">${escapeHtml(r.name)}</span>${r.inp ? inpIcon(r.inp) : ''}${r.bn ? `<i class="boing" title="${boing(r.bn)}. ${BOING_TIP}">${boingShort(r.bn)}</i>` : slot ? '<i class="boing"></i>' : ''}<b class="m${onWatch ? ' rp' : ''}" data-j="${r.id}">${r.m.toFixed(1)}<small>M</small></b></li>`;
    let rows = list.slice(0, ROWS).map(row).join('');
    if (mine >= ROWS) rows += row(list[mine], mine);
    // (folded: the title and the player's own longest, from the board or this browser)
    let own = mine >= 0 ? list[mine].m : 0;
    if (!own) try { own = +localStorage.getItem(BEST_KEY) || 0; } catch { /* private mode */ }
    const hd = `<button class="hd" data-fold aria-expanded="${!min}" title="${min ? 'Open the board' : 'Fold the board'}">ERM JUMP <small>LONGEST</small><i>${min ? '+' : '–'}</i>${min && own ? `<em>${mine >= 0 ? `${mine + 1}. ` : ''}${own.toFixed(1)} M</em>` : ''}</button>`;
    el.classList.toggle('min', min);
    el.innerHTML = min ? hd : `${hd}${top ? (rows ? `<ol>${rows}</ol>` : '<p>No jumps yet: off any edge!</p>') : '<p>…</p>'}`;
    // (its height, so the jump's message goes under the board in the top middle: style.css; read only when it is written)
    if (!touch && shown) document.body.style.setProperty('--jbh', `${el.offsetHeight}px`);
  }
  el.addEventListener('click', (e) => {
    if (e.target.closest('[data-fold]')) {
      min = !min;
      try { localStorage.setItem(MIN_KEY, min ? '1' : '0'); } catch { /* private mode */ }
      render();
      return;
    }
    const b = e.target.closest('[data-j]');
    if (b && onWatch) onWatch('ermjump', b.dataset.j);
  });
  return {
    // every frame: up while the car is on the roof or was there in the last two minutes (the rest: off)
    update(on) {
      if (on === shown) { if (on && (top !== mp.jumps || name !== (mp.name || '').toLowerCase())) render(); return; }
      shown = on;
      if (on) {
        if (!asked) { asked = true; mp.loadJumps?.(); }
      }
      el.classList.toggle('hidden', !on);
      if (on) render();
    },
    render() { if (shown) render(); },
  };
}

export const JUMP_SHOW_S = SHOW_S;
