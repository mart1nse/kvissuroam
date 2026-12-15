// DRAFT (greenlab only): photographed spruce sprays (ambientCG LeafSet019, CC0) laid into the spruce's four foliage
// cells in place of the painted ones: the same 1024 x 512 picture, the same cards, the same memory.
const SPRAYS = [[0, 0, 218, 105], [0, 109, 420, 152], [0, 265, 455, 170]];   // in acg-leafset019-sprays.png, tip to the right

function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

export async function photoSpruce(atlas, fill = [30, 58, 36]) {
  const img = new Image(); img.src = new URL('./acg-leafset019-sprays.png', import.meta.url).href; await img.decode();
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 512;
  const g = cv.getContext('2d');
  for (let v = 0; v < 4; v++) {
    const ox = (v % 2) * 256, oy = (v >> 1) * 256, r = rng(91 + v * 7919);
    g.save(); g.beginPath(); g.rect(ox + 6, oy + 6, 244, 244); g.clip();
    const drift = (r() - 0.5) * 30, tip = 228, list = [];
    for (let y = 16, k = 0; y < tip - 8; y += 8, k++) {
      const t = (y - 14) / (tip - 14), side = k % 2 ? 1 : -1;
      if (r() < 0.1) continue;
      const len = (26 + 78 * Math.pow(Math.sin(Math.PI * Math.pow(t, 0.7)), 0.8)) * (0.7 + r() * 0.5);
      list.push([128 + drift * t * t, y, side * (0.5 + r() * 0.5), len, r()]);
    }
    list.sort((a, b) => a[4] - b[4]);                         // the far ones first, darker
    for (const [x, y, ang, len, d] of list) {
      const [sx, sy, sw, sh] = SPRAYS[Math.floor(r() * 3)];
      const w = len, h = len * (sh / sw) * 1.15;
      g.save();
      g.translate(ox + x, oy + y);
      g.rotate(Math.PI / 2 - ang);                               // tip outwards and down
      g.filter = `brightness(${(0.62 + 0.55 * d).toFixed(2)}) saturate(0.75)`;
      g.drawImage(img, sx, sy, sw, sh, 0, -h / 2, w, h);
      g.restore();
    }
    g.filter = 'none'; g.strokeStyle = 'hsl(22,24%,14%)'; g.lineWidth = 2.2;
    g.beginPath(); g.moveTo(ox + 128, oy + 14); g.lineTo(ox + 128 + drift, oy + tip); g.stroke();
    g.restore();
  }
  const src = g.getImageData(0, 0, 512, 512).data, d = atlas.image.data, AW = atlas.image.width;
  const [fr, fgc, fb] = fill;
  for (let y = 0; y < 512; y++) for (let x = 0; x < 512; x++) {
    const i = (y * 512 + x) * 4, o = (y * AW + x) * 4, a = src[i + 3], k = a / 255;
    d[o] = src[i] * k + fr * (1 - k); d[o + 1] = src[i + 1] * k + fgc * (1 - k); d[o + 2] = src[i + 2] * k + fb * (1 - k); d[o + 3] = a;
  }
  atlas.needsUpdate = true;
}
