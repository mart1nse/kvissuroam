// The word RAPLA in the lettering all of Rapla's map has it in (Martin, 25 Dec 2026: "Everywhere you have written rapla in tha
// actual rapla map ... use the RAPHA font to write RAPLA"). Written by tools/rpl/lettering.py, which draws the letters and says
// after what: change them there, not here. RAPLA in another font does not go on that map.
const WIDTH = 3350;                                     // (a capital is 1000 high)
const RINGS = [
  [[0, 0], [0, -1000], [325, -1000], [383, -1000, 432, -971], [482, -942, 511, -892], [540, -843, 540, -785], [540, -608], [540, -545, 506, -492], [473, -440, 416, -413], [546, 0], [376, 0], [263, -393], [155, -393], [155, 0]],
  [[155, -508], [298, -508], [321, -508, 340, -519], [359, -531, 371, -550], [382, -569, 382, -592], [382, -793], [382, -816, 371, -835], [359, -854, 340, -866], [321, -877, 298, -877], [155, -877]],
  [[691, 0], [918, -1000], [1084, -1000], [1311, 0], [1160, 0], [1114, -223], [888, -223], [842, 0]],
  [[910, -330], [1092, -330], [1001, -770]],
  [[1458, 0], [1458, -1000], [1768, -1000], [1826, -1000, 1876, -971], [1925, -942, 1954, -892], [1983, -843, 1983, -785], [1983, -609], [1983, -551, 1954, -502], [1925, -452, 1876, -423], [1826, -394, 1768, -394], [1613, -394], [1613, 0]],
  [[1613, -509], [1741, -509], [1764, -509, 1783, -520], [1802, -532, 1814, -551], [1825, -570, 1825, -593], [1825, -793], [1825, -816, 1814, -835], [1802, -854, 1783, -866], [1764, -877, 1741, -877], [1613, -877]],
  [[2168, 0], [2168, -1000], [2323, -1000], [2323, -123], [2618, -123], [2618, 0]],
  [[2730, 0], [2958, -1000], [3122, -1000], [3350, 0], [3199, 0], [3153, -223], [2927, -223], [2881, 0]],
  [[2949, -330], [3131, -330], [3040, -770]],
];

// how long the word is where a capital is h high
export const raplaWidth = (h) => (h * WIDTH) / 1000;
// The word on a canvas, in its fillStyle: x its left end, y the letters' foot, h a capital's height; k: how much of its length it has where the
// picture is drawn out along it (a flag's cloth). Plain moves, lines and curves, so a sheet painted elsewhere takes them too (paper.js).
export function raplaWord(c, x, y, h, k = 1) {
  const v = h / 1000, u = v * k;
  c.beginPath();
  for (const ring of RINGS) {
    ring.forEach((p, i) => {
      if (p.length > 2) c.quadraticCurveTo(x + p[0] * u, y + p[1] * v, x + p[2] * u, y + p[3] * v);
      else if (i) c.lineTo(x + p[0] * u, y + p[1] * v);
      else c.moveTo(x + p[0] * u, y + p[1] * v);
    });
    c.closePath();
  }
  c.fill();
}
