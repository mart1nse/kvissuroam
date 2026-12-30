// A few friendly words over DRIVE on a computer that plays on the very lowest graphics (Martin, 30 Dec 2026, his T440s of 2013: "perhaps a small nice
// disclaimer that graphics are recued a lot to optimize smoother movement, suggesting to upgrade to better hardware. on some very low levels").
// `low()` says whether it is so just now (lowNow in src/main.js); asked as the garage opens. Its cross puts it away for good in this browser.
const KEY = 'kvissuroam.lownote';
const away = () => { try { return !!localStorage.getItem(KEY); } catch { return false; } };
export function lowNote(box, low) {
  const is = box.querySelector('#lownote'), on = !!low?.() && !away();
  if (!on) { is?.remove(); return; }
  if (is) return;
  const p = document.createElement('div'), t = document.createElement('span'), x = document.createElement('button');
  p.id = 'lownote';
  t.textContent = 'Graphics are turned down a lot here to keep the driving smooth. The city looks far better on a newer computer.';
  x.type = 'button'; x.textContent = '×'; x.setAttribute('aria-label', 'Hide this note');
  x.addEventListener('click', () => { try { localStorage.setItem(KEY, '1'); } catch { /* there again the next time */ } p.remove(); });
  p.append(t, x);
  box.prepend(p);
}
