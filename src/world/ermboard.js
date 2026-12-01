// The longest jumps off the ERM's roof, by the roof (Martin, 30 Nov 2026: "if you are on the roof of erm or have been
// there less than 2 min ago, then show a small 10 place leaderboard of longest jumps. on desktop on the right side,
// something see-through and minimal perhaps like the ongoing race info"). The board is the server's (worker/index.js
// jumpTop, one line a driver), asked for once when the panel first shows and kept up by its 'jb' messages. On a
// phone the five longest, beside the minimap (the right side there is the online list and the pedals). The metres
// play the jump's replay. Nothing is drawn in the scene: a small list in the page, written only when it changes.
import { escapeHtml } from '../race/race.js';
import { inpIcon } from '../race/inpicons.js';

const SHOW_S = 120;       // s after the car was last on the roof

export function createJumpBoard({ mp, cars, touch, onWatch = null }) {
  const el = document.createElement('div');
  el.id = 'jumpbox';
  el.className = 'hidden';
  el.setAttribute('aria-live', 'off');
  document.body.appendChild(el);
  let shown = false, top = null, asked = false, name = '';
  const ROWS = touch ? 5 : 10;
  function render() {
    top = mp.jumps;
    name = (mp.name || '').toLowerCase();
    const list = top || [];
    const mine = list.findIndex((r) => r.name.toLowerCase() === name);
    const row = (r, i) => `<li class="${i === mine ? 'me' : ''}"><span class="p">${i + 1}</span><span class="n">${escapeHtml(r.name)}</span><span class="c">${escapeHtml(cars[r.car]?.short || r.car)}</span>${r.inp ? inpIcon(r.inp) : ''}<b class="m${onWatch ? ' rp' : ''}" data-j="${r.id}">${r.m.toFixed(1)}<small>M</small></b></li>`;
    let rows = list.slice(0, ROWS).map(row).join('');
    if (mine >= ROWS) rows += row(list[mine], mine);
    el.innerHTML = `<div class="hd">ERM JUMP <small>LONGEST</small></div>${top ? (rows ? `<ol>${rows}</ol>` : '<p>No jumps yet: off any edge!</p>') : '<p>…</p>'}`;
    // (its height, so the jump's message goes under the board in the top middle: style.css; read only when it is written)
    if (!touch && shown) document.body.style.setProperty('--jbh', `${el.offsetHeight}px`);
  }
  el.addEventListener('click', (e) => {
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
