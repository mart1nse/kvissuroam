// A text that is written every frame or many times a second (a lap's clock, the speed, the gear): written only when
// it differs from what stands there, and into the text node that is there (the night of 19 Dec 2026: a phone's lap at
// Rapla spent 1.3 ms a frame in the HUD's style and layout, and the lap clock standing at 0:00.00, the gear and the
// speed were written again whether they had changed or not: textContent takes the node away and puts in a new one
// each time, which is a style recalculation and a layout though nothing looks different). Reading the node's own text
// asks no layout.
export function setText(el, text) {
  const s = typeof text === 'string' ? text : String(text), n = el.firstChild;
  if (n && n.nodeType === 3 && !n.nextSibling) { if (n.data !== s) n.data = s; } else el.textContent = s;
}
// A clock that runs is written some 30 times a second, not in every frame (27 Dec 2026): nobody reads its hundredths, and each writing is a style recalculation, a layout and the panel's
// letters with their soft glow painted anew, 120 times a second on such a phone. Standing (`running` false) it is written at once, so what it stops at is right.
export function clockDue(el, running) {
  if (!running) { el.clockAt = 0; return true; }
  const t = performance.now();
  if (t < el.clockAt) return false;
  el.clockAt = t + 30;
  return true;
}
