// Which values (varyings) a graphics program hands over from a shape's corners to its pixels, from the two texts as they go to the card. A phone's
// card may have room for 15 of them and no more, and Martin's Android phone lost its graphics in the first drawing of a program with 15 (25 Dec
// 2026: the car's paint, 12 since). handed(vertexText, fragmentText) -> their names, those alone that the pixels read: a card leaves out the others.
// (used by tools/calm-start-test.mjs)
function live(text) {
  const defs = new Map([['GL_ES', '1'], ['__VERSION__', '300'], ['GL_FRAGMENT_PRECISION_HIGH', '1']]), out = [], open = [];      // (open: each #if we are inside of, [one of its branches was taken, this one is])
  const here = () => open.every((o) => o[1]);
  const holds = (e) => {
    let s = e.replace(/\/\/.*$|\/\*.*?\*\//g, '').replace(/defined\s*(?:\(\s*(\w+)\s*\)|(\w+))/g, (_, a, b) => (defs.has(a || b) ? '1' : '0'));
    for (let i = 0; i < 8 && /[A-Za-z_]/.test(s); i++) s = s.replace(/[A-Za-z_]\w*/g, (n) => (defs.has(n) ? `(${defs.get(n) || 0})` : '0'));
    try { return !!Function(`return (${s})`)(); } catch { return true; }
  };
  for (const line of text.replace(/\\\n/g, ' ').split('\n')) {
    const m = /^\s*#\s*(\w+)\s*(.*)$/.exec(line), last = open[open.length - 1];
    if (!m) { if (here()) out.push(line); continue; }
    const [, what, rest] = m;
    if (what === 'ifdef' || what === 'ifndef') { const v = defs.has(/^\w*/.exec(rest)[0]) === (what === 'ifdef'); open.push([v, v]); }
    else if (what === 'if') { const v = here() && holds(rest); open.push([v, v]); }
    else if (what === 'elif') { last[1] = !last[0] && holds(rest); last[0] ||= last[1]; }
    else if (what === 'else') { last[1] = !last[0]; last[0] = true; }
    else if (what === 'endif') open.pop();
    else if (what === 'define' && here()) { const d = /^(\w+)(\([^)]*\))?\s*(.*)$/.exec(rest); if (d) defs.set(d[1], d[2] ? '' : d[3].replace(/\/\/.*$/, '').trim()); }
    else if (what === 'undef' && here()) defs.delete(/^\w*/.exec(rest)[0]);
  }
  return out.join('\n').replace(/\/\*[\s\S]*?\*\/|\/\/.*$/gm, '');
}
export function handed(vertexText, fragmentText) {
  const v = live(vertexText), f = live(fragmentText), names = new Set();
  for (const m of v.matchAll(/(?<=^|[;{}])\s*(?:(?:flat|smooth|centroid)\s+)?(?:varying|out)\s+(?:(?:highp|mediump|lowp)\s+)?\w+\s+([^;(){}]+);/gm)) for (const n of m[1].split(',')) names.add(n.trim().replace(/\s*\[.*/, ''));
  return [...names].filter((n) => (f.match(new RegExp(`\\b${n}\\b`, 'g')) || []).length > 1);
}
