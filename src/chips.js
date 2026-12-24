// What graphics chip a computer has, and which rung of the ladder (src/quality.js) its first visit starts on.
//
// Martin, 24 Dec 2026: "A lot of people have regular work laptops. they might be older t440s lenovo even up to newer dells
// and HP's. check the profile of such regular office laptops ... smooth playin gis nr 1 priority". Such a laptop has no graphics card of
// its own, only the small one inside its processor, and there are three sizes of it on office desks (3DMark's Fire Strike graphics
// score, notebookcheck.net; a gaming laptop's card of 2024 has 20,000 and more):
//   old      up to some 2015: HD Graphics 4400 (ThinkPad T440s) 590, HD 5500 (T450)              two cores as a rule
//   office   2016 to 2021: HD 520 and 620, UHD 620 (T480, Latitude 7490, EliteBook 840 G5) 1,160, the small UHD of a new i3
//   newer    2020 on: Iris Xe (T14 Gen 2, Latitude 5420, EliteBook 840 G8) 3,790, Ryzen's Vega 7 and 8
// A first visit knew none of this: it started at the top of the ladder and came down a rung or two at a time, some 20 to 30 s of 5 to
// 15 pictures a second on a T440s, the first thing its owner saw of the game. The browser says the chip's name before anything is
// drawn, so the first visit starts where such a chip can hold 60 a second and climbs from there while there is room (a rung
// every few seconds in the first minute); a start weighed on the card itself puts right what the name got wrong (`startWeigh` in src/main.js).
// From the second visit on the level the computer held is known, and the name says nothing more about it.
//
// Pure logic but for GPU itself (asked once, on a page): tools/chips-test.mjs holds the names and the levels.

// What the browser's WebGL really runs on. A browser drawing without the graphics card (hardware
// acceleration off, or the GPU on a blocklist) answers no to failIfMajorPerformanceCaveat; that is
// not a fingerprinting signal, so it holds in Brave too, where the renderer name is a generic string.
export function probeGpu() {
  const out = { software: false, renderer: '', brave: !!navigator.brave, webgl: true };
  const lose = (gl) => { try { gl?.getExtension('WEBGL_lose_context')?.loseContext(); } catch {} };
  try {
    const fast = document.createElement('canvas').getContext('webgl2', { failIfMajorPerformanceCaveat: true });
    const any = fast || document.createElement('canvas').getContext('webgl2');
    if (!any) { out.webgl = false; return out; }
    out.software = !fast;
    const info = any.getExtension('WEBGL_debug_renderer_info');
    out.renderer = String(any.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : any.RENDERER) || '');
    if (/swiftshader|llvmpipe|softpipe|software|basic render/i.test(out.renderer)) out.software = true;
    lose(fast); if (any !== fast) lose(any);
  } catch {}
  return out;
}

// The names, as browsers write them:
//   Chrome and Edge on Windows  ANGLE (Intel, Intel(R) UHD Graphics 620 (0x00005917) Direct3D11 vs_5_0 ps_5_0, D3D11)
//   Chrome on Linux             ANGLE (Intel, Mesa Intel(R) HD Graphics 4400 (HSW GT2), OpenGL 4.6)
//   Chrome on an Intel Mac      ANGLE (Intel Inc., ANGLE Metal Renderer: Intel(R) Iris(TM) Plus Graphics 640, Unspecified Version)
//   Firefox                     ANGLE (Intel, Intel(R) HD Graphics 400 Direct3D11 vs_5_0 ps_5_0), or similar
// Firefox gives every chip of a maker one of two or three names (its SanitizeRenderer.cpp): "HD Graphics 400, or similar" is any Intel
// chip with a three figure number or one of 5000 and over, "HD Graphics, or similar" one of 4000 to 4999 and any without a number (HD 4400
// and Iris Xe alike), "Radeon HD 3200 Graphics, or similar" a Ryzen's among others: the middle kind is said there.
// A name that says nothing of the size ("UHD Graphics", "Radeon(TM) Graphics") is told by the number of the part, where the browser gives it.
const TINY = /0x0*(0f3[0-3]|22b[0-3]|5a8[45]|1a8[45]|318[45]|4e5[157]|4e6[1c]|4e71|45[57][15]|46d[0-4])\b/i;   // (Atoms, Celerons and the N100: a T440s's or less)
const RYZEN_NEW = /0x0*(1681|15bf|15c8|1900|1901|150e|1586|1114)\b/i;        // (Radeon 660M to 890M: twice an Iris Xe)
const RYZEN_SMALL = /0x0*(164e|13c0|1506)\b/i;                             // (two units, in Ryzen 7000 desktops and the cheapest laptops)
export function chipKind(name) {
  const s = String(name || ''), some = /or similar/i.test(s);
  if (!s || /swiftshader|llvmpipe|softpipe|basic render/i.test(s)) return '';
  if (/nvidia|geforce|quadro/i.test(s)) {
    // (the small cards some office laptops have beside the chip: a 940MX is about an UHD 620 and a half, an MX150 about an Iris Xe)
    if (/\bMX ?(1[1-5]0|2[35]0|3[35]0)\b|Quadro P5[02]0\b/i.test(s)) return 'newer';
    if (/\b(GeForce )?(GT )?(6[1-4]0M|7[1-5]0M|8[1-4]0M|9[1-4]0MX?)\b|NVS|Quadro (K\d+M|M[56][02]0M)\b/i.test(s) && !/GTX/i.test(s)) return 'office';
    return '';
  }
  if (/radeon|\bamd\b|\bati\b/i.test(s)) {
    if (some) return /HD 3200/i.test(s) ? 'newer' : '';
    if (RYZEN_NEW.test(s)) return '';
    if (RYZEN_SMALL.test(s) || /\b610M\b|Vega 3\b/i.test(s)) return 'office';
    if (/Vega (6|7|8|9|10|11)\b/i.test(s)) return 'newer';
    if (/\bR[2-6] Graphics|\bR[2-6]\(TM\) Graphics|Radeon(\(TM\))? R[2-6]\b(?! M)/i.test(s)) return 'old';
    if (/\bR[57](\(TM\))? (M\d+|Graphics)|\b(520|530|535|620|625)\b(?! ?XT)|HD [78][5-9]\d\dM/i.test(s)) return 'office';
    if (/HD [2-8]\d\d\d/i.test(s)) return /HD (5[6-9]|6[7-9]|7[7-9])\d0(?!M|G|D)/i.test(s) ? '' : 'old';
    if (/\b(RX|Pro|VII|Fury|W\d{4}|R9|[678][6-9]0M|\d{4} ?XTX?)\b/i.test(s)) return '';
    return /Radeon(\(TM\))? Graphics/i.test(s) ? 'newer' : '';
  }
  if (!/intel/i.test(s) || /\bArc\b/i.test(s)) return '';
  if (some) return 'office';
  if (/Iris/i.test(s)) {
    if (/Xe/i.test(s)) return 'newer';
    const n = +(s.match(/(?:Graphics|Pro)(?:\s+P?)?\s*(\d{3,4})\b/i)?.[1] || 0);
    if (n >= 5000 || /Iris(\(TM\)|\(R\))? OpenGL/i.test(s)) return /Pro/i.test(s) ? 'office' : 'old';
    return n > 0 || /Pro/i.test(s) ? 'office' : 'newer';                      // (540 to 655; "Iris Plus Graphics" of 2019's Ice Lake)
  }
  if (TINY.test(s)) return 'old';
  const n = +(s.match(/HD Graphics\s*P?(\d{3,4})\b/i)?.[1] || 0);
  if (n >= 1000 || (n >= 400 && n < 510) || n === 600 || n === 605) return 'old';
  if (n > 0) return 'office';                                               // (510 to 630, and a desktop's 730 to 770)
  if (/UHD Graphics/i.test(s)) return 'office';
  if (/HD Graphics/i.test(s)) return 'old';                                 // ("HD Graphics Family": a driver that does not know a 4400)
  return /Intel(\(R\))? Graphics\b/i.test(s) ? 'newer' : '';                  // (the Core Ultra's own)
}

// The rung a first visit starts on, for a frame of `mp` megapixels at full sharpness (the canvas on the page: an office
// laptop on a big desk screen has four times its own to draw). `rate`: the card's milliseconds for a megapixel of the ladder's plainest
// frame, a guess from the scores above where nothing is measured (GUESS), or as the start weighed it. What a rung weighs beside its
// pixels is `rungWeight`, as measured here in software drawing. The highest rung whose frame leaves the card a third of a 60th free.
export const GUESS = { old: 36, office: 18, newer: 7 };
const ROOM = 11;                                   // ms of 16.7
// (and never over this rung, whatever the figures say, on the name alone: rungs with the sun's shadow are climbed to)
const MOST = { old: 1, office: 3, newer: 4 };
export function rungWeight(l) {
  return (l.fx >= 1 ? 1.5 : l.fx >= 0.6 ? 1.3 : 1) + (l.shadow > 0 ? 0.35 : 0) + (l.shadow >= 2048 ? 0.15 : 0);
}
// what a rung asks of the card against another (the governor's first guess at the next rung's time, src/quality.js)
export const rungCost = (l) => l.dpr * l.dpr * rungWeight(l);
export function rungFor(levels, mp, rate, room = ROOM) {
  let best = 0;
  for (let i = 0; i < levels.length; i++) if (rate * mp * rungCost(levels[i]) <= room) best = i;
  return best;
}
export function firstRung(kind, levels, mp) {
  if (!(GUESS[kind] > 0) || !levels.length) return levels.length - 1;
  return Math.min(levels.length - 1, MOST[kind], rungFor(levels, mp > 0 ? mp : 1.1, GUESS[kind]));
}
// the card's ms for a megapixel of the plainest frame, from a frame weighed at one rung
export const rateOf = (ms, l, mp) => ms / Math.max(0.05, mp * rungCost(l));

// This page's own (asked once; a worker has no page to ask). `?chip=old`, `office`, `newer`: any computer as such a one.
const ON_PAGE = typeof document !== 'undefined' && typeof navigator !== 'undefined';
export const GPU = ON_PAGE ? probeGpu() : { software: false, renderer: '', brave: false, webgl: true };
export const CHIP = (() => {
  if (!ON_PAGE) return '';
  const asked = new URLSearchParams(location.search).get('chip');
  if (asked != null) return GUESS[asked] ? asked : '';
  return GPU.software ? '' : chipKind(GPU.renderer);
})();
