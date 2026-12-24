// The Anderson's banners of the Helsinki Thunder circuit (Martin, 24 Dec 2026: "replace all the warsteiner logos with andersons logos. with
// link to the page"): painted here with the game's own mark (drawMark in src/world/hologram.js) in the look he settled on for the Audru
// circuit's (andersonsPicture in src/world/prn/audruads.js: black vinyl, the neon drop, ANDERSON'S in the same light), then laid into the boards' picture by boards.py.
//
//   npx vite --port 5198 &  then  PORT=5198 node tools/hel/thunder/andersons.mjs      -> tools/hel/thunder/andersons.png
//
// 1024 x 308: the long banner (1024 x 196) and under it the small one (256 x 112), the drop over the name.
import { writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const { chromium } = createRequire(import.meta.url)('playwright');
const url = `http://127.0.0.1:${process.env.PORT || 5198}`;
const browser = await chromium.launch(), page = await browser.newPage();
await page.goto(`${url}/tools/bakelab.html`, { waitUntil: 'domcontentloaded' });
const png = await page.evaluate(async () => {
  const { DROP, FONT, drawMark, loadFont } = await import('/src/world/hologram.js');
  await loadFont();
  const c = document.createElement('canvas'), g = c.getContext('2d');
  c.width = 1024; c.height = 308;
  // the drop `high` px high, its middle at x, its tip at y
  const drop = (x, y, high) => { const s = high / (1120 - DROP.tip); g.save(); g.translate(x - DROP.cx * s, y - DROP.tip * s); g.scale(s, s); drawMark(g, s * 2.2); g.restore(); };
  // the name with its middle at x, y, `wide` px wide
  const name = (x, y, wide, size) => {
    g.save();
    g.font = `700 ${size}px ${FONT}, sans-serif`; g.letterSpacing = `${size * 0.024}px`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.translate(x, y); g.scale(wide / g.measureText("ANDERSON'S").width, 1);
    const k = size / 214;
    for (const [col, blur, lw] of [['rgba(40,240,190,0.45)', 20, 9], ['rgba(60,255,206,0.9)', 9, 4]]) { g.shadowColor = 'rgba(40,255,200,1)'; g.shadowBlur = blur * k; g.strokeStyle = col; g.lineWidth = lw * k; g.strokeText("ANDERSON'S", 0, 0); }
    g.shadowBlur = 7 * k; g.fillStyle = '#bffff0'; g.fillText("ANDERSON'S", 0, 0);
    g.restore();
  };
  const ground = (x, y, w, h) => {
    g.fillStyle = '#0d0e12'; g.fillRect(x, y, w, h);
    const f = g.createLinearGradient(0, y, 0, y + h);
    f.addColorStop(0, 'rgba(30,90,80,0)'); f.addColorStop(0.5, 'rgba(30,90,80,0.18)'); f.addColorStop(1, 'rgba(30,90,80,0)');
    g.fillStyle = f; g.fillRect(x, y, w, h);
  };
  ground(0, 0, 1024, 308);
  drop(108, 16, 166); name(588, 104, 770, 138);
  ground(0, 196, 1024, 112);
  drop(128, 200, 73); name(128, 288, 222, 32);
  return c.toDataURL('image/png');
});
await browser.close();
writeFileSync(fileURLToPath(new URL('./andersons.png', import.meta.url)), Buffer.from(png.split(',')[1], 'base64'));
