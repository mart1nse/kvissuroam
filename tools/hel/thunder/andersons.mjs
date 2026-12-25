// The Anderson's banners of the Helsinki Thunder circuit (Martin, 24 Dec 2026: "replace all the warsteiner logos with andersons logos. with
// link to the page"): painted here with the game's own mark (drawMark in src/world/hologram.js), then laid into the boards' picture by boards.py.
// Printed as the beer's boards of 1997 were, black on pale cloth, no neon (he, 25 Dec: "can the andersons logos be wihtout the black banckround,
// can also be with similar color as the warsteiner letters was, i bleliev black? so it will fit in"). The ground is the footbridges' own cloth's
// tone, so there the name stands on the cloth itself.
//
//   npx vite --port 5198 &  then  PORT=5198 node tools/hel/thunder/andersons.mjs      -> tools/hel/thunder/andersons.png
//
// And every other board has its name in teal (he, the same day, first "try a few also with neon green lettering? every other, if does not stand out from the
// grey then make the neon green a touch darker", then of those "try more teal instead of green"; which ones: `inTurn` in src/world/hel/thunderplan.js). Of
// thirteen teals looked at on the course (TEAL=#... tries another) this is the brightest that stands out: the northern lights the city opens under make the
// cloth itself a pale teal, so a neon one goes into it, and under the evening's violet a bluer one reads as petrol.
// 1024 x 296, the top of the boards' picture (ADS in boards.py): the long banner (764 x 146) in black and under it in teal, beside them the small one
// (256 x 112), the drop over the name, in both.
import { writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const { chromium } = createRequire(import.meta.url)('playwright');
const url = `http://127.0.0.1:${process.env.PORT || 5198}`;
const browser = await chromium.launch(), page = await browser.newPage();
await page.goto(`${url}/tools/bakelab.html`, { waitUntil: 'domcontentloaded' });
const png = await page.evaluate(async (TEAL) => {
  const { DROP, FONT, drawMark, loadFont } = await import('/src/world/hologram.js');
  await loadFont();
  const CLOTH = '#efefec', INKS = ['#222024', TEAL];
  const c = document.createElement('canvas'), g = c.getContext('2d');
  c.width = 1024; c.height = 296;
  // the drop `high` px high, its middle at x, its tip at y
  const drop = (x, y, high, ink) => { const s = high / (1120 - DROP.tip); g.save(); g.translate(x - DROP.cx * s, y - DROP.tip * s); g.scale(s, s); drawMark(g, 1, ink); g.restore(); };
  // the name with its middle at x, y, `wide` px wide
  const name = (x, y, wide, size, ink) => {
    g.save();
    g.font = `700 ${size}px ${FONT}, sans-serif`; g.letterSpacing = `${size * 0.024}px`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.translate(x, y); g.scale(wide / g.measureText("ANDERSON'S").width, 1);
    g.fillStyle = ink; g.fillText("ANDERSON'S", 0, 0);
    g.restore();
  };
  g.fillStyle = CLOTH; g.fillRect(0, 0, c.width, c.height);
  INKS.forEach((ink, i) => {
    g.save(); g.translate(0, 150 * i); g.scale(764 / 1024, 146 / 196); drop(108, 16, 166, ink); name(588, 104, 770, 138, ink); g.restore();
    g.save(); g.translate(768, 116 * i); drop(128, 4, 73, ink); name(128, 92, 222, 32, ink); g.restore();
  });
  return c.toDataURL('image/png');
}, process.env.TEAL || '#00a08e');
await browser.close();
writeFileSync(process.env.OUT || fileURLToPath(new URL('./andersons.png', import.meta.url)), Buffer.from(png.split(',')[1], 'base64'));
