// The TV tower terrace's best laps, up on the terrace (Martin, 1 Dec 2026: "have a 10 place leaderboard up which you
// can minimize when on the terrace. use existing raadi etc leaderboard logic of showing it"). As the ERM jump board by
// its roof (src/world/ermboard.js): the server's board (worker/index.js towerTop, one line a driver, their best),
// asked for once when the panel first shows and kept up by its 'tb' messages; ten on a desktop, the five best on a
// phone beside the minimap. Its title folds it to one line and opens it again (kept in this browser). The time plays
// the lap's replay. Nothing is drawn in the scene: a small list in the page, written only when it changes.
import { escapeHtml } from '../../race/race.js';
import { inpIcon } from '../../race/inpicons.js';

const MIN_KEY = 'kvissuroam.towerBoardMin';

export function createTowerBoard({ mp, cars, touch, onWatch = null }) {
  const el = document.createElement('div');
  el.id = 'towerbox';
  el.className = 'sidebox hidden';
  el.setAttribute('aria-live', 'off');
  document.body.appendChild(el);
  let shown = false, top = null, asked = false, name = '', min = false, own = null;
  try { min = localStorage.getItem(MIN_KEY) === '1'; } catch { /* private mode */ }
  const ROWS = touch ? 5 : 10;
  function render() {
    top = mp.towerLaps;
    name = (mp.name || '').toLowerCase();
    const list = top || [];
    const mine = list.findIndex((r) => r.name.toLowerCase() === name);
    const row = (r, i) => `<li class="${i === mine ? 'me' : ''}"><span class="p">${i + 1}</span><span class="n">${escapeHtml(r.name)}</span><span class="c">${escapeHtml(cars[r.car]?.short || r.car)}</span>${r.inp ? inpIcon(r.inp) : ''}<b class="m${onWatch ? ' rp' : ''}" data-t="${r.id}">${(r.ms / 1000).toFixed(2)}<small>S</small></b></li>`;
    let rows = list.slice(0, ROWS).map(row).join('');
    if (mine >= ROWS) rows += row(list[mine], mine);
    // (folded: the title and the player's own best, from the board or this browser)
    const mineS = mine >= 0 ? list[mine].ms / 1000 : own;
    const hd = `<button class="hd" data-fold aria-expanded="${!min}" title="${min ? 'Open the board' : 'Fold the board'}">TERRACE LAP <small>BEST</small><i>${min ? '+' : '–'}</i>${min && mineS ? `<em>${mine >= 0 ? `${mine + 1}. ` : ''}${mineS.toFixed(2)} S</em>` : ''}</button>`;
    el.classList.toggle('min', min);
    el.innerHTML = min ? hd : `${hd}${top ? (rows ? `<ol>${rows}</ol>` : '<p>No laps yet: once round from the bridge!</p>') : `<p>${own ? `YOUR BEST ${own.toFixed(2)} S` : '…'}</p>`}`;
  }
  el.addEventListener('click', (e) => {
    if (e.target.closest('[data-fold]')) {
      min = !min;
      try { localStorage.setItem(MIN_KEY, min ? '1' : '0'); } catch { /* private mode */ }
      render();
      return;
    }
    const b = e.target.closest('[data-t]');
    if (b && onWatch) onWatch('towerlap', b.dataset.t);
  });
  return {
    // every frame: up while the car is up by the terrace (best: this browser's own, seconds)
    update(on, best = null) {
      if (on === shown) { if (on && (top !== mp.towerLaps || name !== (mp.name || '').toLowerCase() || best !== own)) { own = best; render(); } return; }
      shown = on;
      if (on) {
        own = best;
        if (!asked) { asked = true; mp.loadTowerLaps?.(); }
        render();
      }
      el.classList.toggle('hidden', !on);
    },
    render() { if (shown) render(); },
  };
}
