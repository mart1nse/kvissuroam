// The Anderson's banners of the Helsinki Thunder circuit (Martin, 24 Dec 2026: "replace all the warsteiner logos with andersons logos. with
// link to the page"): painted here with the game's own mark (drawMark in src/world/hologram.js), then laid into the boards' picture by boards.py.
// Printed as the beer's boards of 1997 were, black on pale cloth, no neon (he, 25 Dec: "can the andersons logos be wihtout the black banckround,
// can also be with similar color as the warsteiner letters was, i bleliev black? so it will fit in"). The ground is the footbridges' own cloth's
// tone, so there the name stands on the cloth itself.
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
  const INK = '#222024', CLOTH = '#efefec';
  const c = document.createElement('canvas'), g = c.getContext('2d');
  c.width = 1024; c.height = 308;
  // the drop `high` px high, its middle at x, its tip at y
  const drop = (x, y, high) => { const s = high / (1120 - DROP.tip); g.save(); g.translate(x - DROP.cx * s, y - DROP.tip * s); g.scale(s, s); drawMark(g, 1, INK); g.restore(); };
  // the name with its middle at x, y, `wide` px wide
  const name = (x, y, wide, size) => {
    g.save();
    g.font = `700 ${size}px ${FONT}, sans-serif`; g.letterSpacing = `${size * 0.024}px`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.translate(x, y); g.scale(wide / g.measureText("ANDERSON'S").width, 1);
    g.fillStyle = INK; g.fillText("ANDERSON'S", 0, 0);
    g.restore();
  };
  g.fillStyle = CLOTH; g.fillRect(0, 0, 1024, 308);
  drop(108, 16, 166); name(588, 104, 770, 138);
  drop(128, 200, 73); name(128, 288, 222, 32);
  return c.toDataURL('image/png');
});
await browser.close();
writeFileSync(fileURLToPath(new URL('./andersons.png', import.meta.url)), Buffer.from(png.split(',')[1], 'base64'));
