// A quick way between the richer look and the page as it was before it (Martin, 16 Dec 2026: "Could you add a toggle
// under rich 1 from where I could quickly compare with prerich looks?"). The looks are set when the page starts (each
// city's RICH_* in src/city.js decides programs and pieces), so the switch is a new page: the same address with rich
// turned over, and the car put back where it stood, facing the same way (`here=x,z,yaw`, read by main.js's
// hereDrop once DRIVE is pressed). The look's slider values go with it: on the plain page `set` waits as `rset`, so a
// line tried on the sliders is there again when the rich page comes back. Only on a page whose address names `rich`,
// so no player sees it.
const q = new URLSearchParams(location.search);

export function createRichFlip({ pose, line, shown }) {
  if (!q.has('rich') || q.has('lighter')) return null;      // (src/lighter.js put it there, not a person)
  const on = q.get('rich') !== '0';
  const b = document.createElement('button');
  b.textContent = on ? 'RICH · ON' : 'RICH · OFF';
  b.title = 'Reload with the richer look turned ' + (on ? 'off' : 'on') + ', at the same spot';
  b.style.cssText = 'position:fixed;left:8px;top:50%;transform:translateY(-50%);z-index:60;border:0;border-radius:999px;'
    + 'padding:7px 12px;font:600 11px/1 system-ui,sans-serif;letter-spacing:.06em;cursor:pointer;'
    + (on ? 'background:#ff5fd2;color:#1b0f2e;' : 'background:rgba(27,15,46,.75);color:#2ff3ff;');
  for (const ev of ['pointerdown', 'mousedown', 'touchstart', 'dblclick']) b.addEventListener(ev, (e) => e.stopPropagation());
  b.addEventListener('click', (e) => {
    e.stopPropagation();
    const n = new URLSearchParams(location.search);
    n.set('rich', on ? '0' : '1');
    const p = pose();
    if (p) n.set('here', `${p.x.toFixed(1)},${p.z.toFixed(1)},${p.yaw.toFixed(3)}`);
    if (on) {
      const l = line?.() || n.get('set');
      n.delete('set');
      if (l) n.set('rset', l);
    } else if (n.has('rset')) {
      n.set('set', n.get('rset'));
      n.delete('rset');
    }
    location.replace(`${location.pathname}?${n.toString()}${location.hash}`);
  });
  document.body.append(b);
  // (only while driving: in the garage it stood over the city list and the cards, Martin 16 Dec 2026: "a slight overlap
  // of pills/cards"; looked at a few times a second, not every frame)
  if (shown) {
    b.style.display = 'none';
    const look = () => { let v = 'none'; try { v = shown() ? '' : 'none'; } catch { /* (before the page has its mode) */ } if (b.style.display !== v) b.style.display = v; };
    setInterval(look, 300);
  }
  return b;
}

// The spot the last page stood at (`here=x,z,yaw`), or null.
export function herePose() {
  const v = (q.get('here') || '').split(',').map(Number);
  return v.length === 3 && v.every(Number.isFinite) ? { x: v[0], z: v[1], yaw: v[2] } : null;
}
