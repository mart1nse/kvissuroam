// A drag race challenge from the other city's strip, on a page whose city has none (Tallinn, with ?drag=1 on a desktop;
// Martin 2 Dec 2026: "also show tallinn ones, because tallinn does not have the drag strip and they perhaps might want
// to drag still"). The question as Tartu's page asks it (src/race/drag.js showWon); ACCEPT says yes and goes over to
// Tartu, whose page says 'chin' with the challenge's key on arrival and is put on its line (worker/drag.js); NO says no.
// Helsinki's strip asks the same way since that city's launch (Malmi's, 26 Dec 2026).
import { escapeHtml } from './race.js';
import { CARS } from '../cars/specs.js';
import { NAMES, CITIES } from '../city.js';

const ASK_MS = 30000;      // the question stands this long (as the server's)

export function createDragCall({ mp, toast, free = () => true, go }) {
  const el = document.createElement('div');
  el.id = 'dragwin';
  el.className = 'ask hidden';
  document.querySelector('#hud')?.appendChild(el);
  let q = null, timer = 0;
  const hide = () => { q = null; clearTimeout(timer); el.classList.add('hidden'); };
  el.addEventListener('click', (e) => {
    const b = e.target.closest('[data-re]');
    if (!b || !q) return;
    const c = q;
    hide();
    if (b.dataset.re === 'chyes' && free()) {
      mp.dragSend({ t: 'drag', op: 'chok', id: c.id });
      toast(`TO THE DRAG STRIP IN ${NAMES[c.city]}`, 2000);
      // (a moment for the yes to leave before this page does: a page going away may drop what it last sent; the road's
      // blur then takes another half second to come over before the page goes, main.js offTo)
      setTimeout(() => go(c.city, c.id.slice(2)), 150);
    } else mp.dragSend({ t: 'drag', op: 'chno', id: c.id, why: b.dataset.re === 'chyes' ? 'busy' : 'no' });
  });
  return {
    message(m) {
      if (m.op === 'ch' && typeof m.id === 'string' && m.id.startsWith('x:')) {
        if (!free() || q) { mp.dragSend({ t: 'drag', op: 'chno', id: m.id, why: 'busy' }); return; }
        // (from a city this page does not know: no at once)
        if (!CITIES.includes(m.city)) { mp.dragSend({ t: 'drag', op: 'chno', id: m.id, why: 'no' }); return; }
        q = { id: m.id, name: String(m.name || ''), city: m.city };     // (the asker's city: the strip's)
        const cn = CARS[m.car]?.short?.toUpperCase() || '';
        el.innerHTML = `<p class="vs"><b>${escapeHtml(q.name || 'SOMEBODY')}</b> CHALLENGES YOU TO A DRAG RACE IN ${NAMES[q.city]}${cn ? ` · ${escapeHtml(cn)}` : ''}</p>
          <div class="btns"><button data-re="chyes">ACCEPT</button><button data-re="chno" class="no">NO</button></div>`;
        el.classList.remove('hidden');
        clearTimeout(timer);
        timer = setTimeout(hide, ASK_MS);
      } else if (m.op === 'chx' && q && m.id === q.id) {
        toast(`${(q.name || 'THEY').toUpperCase()} TOOK THE CHALLENGE BACK`, 2200);
        hide();
      }
    },
  };
}
