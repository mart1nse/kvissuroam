// Tallinn's named spots on the big map (src/world/tln/spots.js, src/bigmap.js): a mouse over a marker shows its card
// with the picture and stays while the mouse moves onto it, a click (on the marker or the card) puts the car there; a
// finger's first tap shows the card with DRIVE HERE, a tap on the card goes,
// and a tap beside an open card only shuts it. Tartu's thirteen (src/world/spots.js) are clicked too, and Pärnu's
// (src/world/prn/spots.js) on a computer and on two phones held sideways.
//   node tools/map-spots-test.mjs [picture dir] [only=tartu,tallinn,parnu]       (vite dev server on :5173)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const dir = process.argv.slice(2).find((a) => !a.includes('=')) || '.';
const only = process.argv.slice(2).find((a) => a.startsWith('only='))?.slice(5).split(',');
const part = (c) => !only || only.includes(c);
const args = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
const ok = (cond, what) => { console.log(cond ? 'PASS' : 'FAIL', what); if (!cond) process.exitCode = 1; };
const b = await chromium.launch({ args });
const open = async (city, vp, touch) => {
  const p = await b.newPage({ viewport: vp, hasTouch: touch, isMobile: touch, deviceScaleFactor: 1 });
  p.on('pageerror', (e) => console.log('PAGEERR', e.message));
  await p.goto(`http://127.0.0.1:5173/?drive&nointro&q=low${city === 'tallinn' ? '&tln=1&city=tallinn' : city === 'parnu' ? '&audru=1&city=parnu' : ''}`, { timeout: 240000 });
  await p.waitForFunction(() => window.__game?.world && __game.mode === 'drive' && !__game.flying, null, { timeout: 240000 });
  await p.waitForTimeout(2000);
  return p;
};
const state = (p) => p.evaluate(() => ({ map: __game.bigmap().isOpen, x: __game.car.x, z: __game.car.z,
  card: !document.querySelector('.mapspot')?.classList.contains('hidden') && !!document.querySelector('.mapspot'),
  tap: !!document.querySelector('.mapspot.tap'), title: document.querySelector('.mapspot b')?.textContent,
  img: document.querySelector('.mapspot img')?.naturalWidth || 0 }));
const centre = (p) => p.evaluate(() => { const r = document.querySelector('#bigmap canvas').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; });

// Tartu (src/world/spots.js): Toomemägi, Majoraadi, Ülenurme, ERM and the five sights of 26 Dec 2026; a click on each puts the car on that track's start (as
// its button does) or 500 m down the runway from ERM's roof plates, facing them
let p;
if (part('tartu')) {
p = await open('tartu', { width: 1280, height: 720 }, false);
const tspots = await p.evaluate(() => __game.spots.map(({ id, name, x, z, yaw, go }) => ({ id, name, x, z, yaw, go })));
ok(tspots.map((t) => t.id).join() === 'toome,raadi,drag,erm,toomkirik,raekoda,jaani,tigutorn,vaksal,kaarsild,lodjakoda,pauluse,tagurpidi', `Tartu: thirteen spots (${tspots.map((t) => t.id).join()})`);
for (const id of ['kaarsild', 'lodjakoda', 'pauluse', 'tagurpidi', 'toomkirik', 'raekoda', 'jaani', 'tigutorn', 'vaksal', 'erm', 'drag', 'raadi', 'toome']) {
    const t = tspots.find((q) => q.id === id);
    await p.evaluate(() => __game.openMap());
    await p.evaluate(([x, z]) => __game.bigmap().focus(x, z), [t.x, t.z]);
    await p.waitForTimeout(300);
    const [mx, my] = await centre(p);
    await p.mouse.move(mx + 60, my + 60);
    await p.mouse.move(mx + 1, my - 1, { steps: 4 });
    await p.waitForTimeout(1200);
    const c = await state(p);
    ok(c.card && c.title === t.name && c.img > 0, `Tartu: hover shows ${t.name}'s card with its picture (${c.img} px)`);
    if (id === 'erm') await p.screenshot({ path: `${dir}/spots-tartu-erm.png` });
    await p.mouse.click(mx + 1, my - 1);
    await p.waitForFunction(() => !__game.bigmap().isOpen, null, { timeout: 60000 });
    await p.waitForTimeout(1500);
    const a = await p.evaluate(() => ({ x: __game.car.x, z: __game.car.z, yaw: __game.car.yaw, toast: document.querySelector('#toast')?.textContent }));
    const d = Math.hypot(a.x - t.x, a.z - t.z), dy = Math.abs(Math.atan2(Math.sin(a.yaw - t.yaw), Math.cos(a.yaw - t.yaw)));
    // (Toomemägi: a free start spot of the lap's, the first one with nobody about)
    // (Ülenurme: onto a lane's line as its button puts the car, 5.5 m to one side of the star, turned up to 2 degrees)
    const near = id === 'drag' ? 8 : 3;
    ok(d < near && dy < 0.05, `Tartu: ${t.name} puts the car there facing on (${d.toFixed(1)} m, ${dy.toFixed(2)} rad, "${a.toast}")`);
}
await p.close();

}

if (part('tallinn')) {
// Tallinn, a computer
p = await open('tallinn', { width: 1280, height: 720 }, false);
const spots = await p.evaluate(async () => (await import('/src/world/tln/spots.js')).SPOTS.map((s) => ({ id: s.id, name: s.name, x: s.x, z: s.z })));
await p.evaluate(() => __game.openMap());
for (let i = 0; i < 8; i++) await p.click('[data-map="out"]');
await p.waitForTimeout(800);
await p.screenshot({ path: `${dir}/spots-whole.png` });
const tv = spots.find((s) => s.id === 'teletorn');
await p.evaluate(([x, z]) => __game.bigmap().focus(x, z), [tv.x, tv.z]);
await p.waitForTimeout(300);
const [mx, my] = await centre(p);
await p.mouse.move(mx + 60, my + 60);
await p.mouse.move(mx + 1, my - 1, { steps: 4 });
await p.waitForTimeout(1500);
let s = await state(p);
ok(s.card && !s.tap && s.title === tv.name && s.img > 0, `hover shows the card with its picture (${s.title}, ${s.img} px)`);
await p.screenshot({ path: `${dir}/spots-hover.png` });
await p.mouse.move(mx + 120, my + 80, { steps: 3 });
await p.waitForTimeout(700);
ok(!(await state(p)).card, 'mouse away: card gone (after its 0.3 s grace)');
// a click in the gap between the star and its card (on the way up to the card) is the spot, not a drop on the street
// under the pointer (Martin 29 Nov: the TV tower put him on another street)
await p.mouse.move(mx, my, { steps: 3 });
await p.waitForTimeout(300);
await p.mouse.move(mx, my - 22, { steps: 2 });
await p.mouse.click(mx, my - 22);
await p.waitForFunction(() => !__game.bigmap().isOpen, null, { timeout: 60000 });
await p.waitForTimeout(500);
s = await state(p);
ok(Math.hypot(s.x - tv.x, s.z - tv.z) < 3, `click between the star and its card: the car is at the TV tower spot (${s.x.toFixed(1)}, ${s.z.toFixed(1)})`);
await p.waitForTimeout(6000);
await p.screenshot({ path: `${dir}/spots-arrived.png` });
// the card stays while the mouse crosses onto it, and a click on it drives there
const ln = spots.find((t) => t.id === 'lennusadam');
await p.evaluate(() => __game.openMap());
await p.evaluate(([x, z]) => __game.bigmap().focus(x, z), [ln.x, ln.z]);
await p.waitForTimeout(300);
await p.mouse.move(mx + 60, my + 60);
await p.mouse.move(mx, my, { steps: 4 });
await p.waitForTimeout(800);
const cb = await p.$eval('.mapspot', (e) => { const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; });
await p.mouse.move(cb[0], cb[1], { steps: 8 });
await p.waitForTimeout(800);
s = await state(p);
ok(s.card && s.title === ln.name, 'mouse moved onto the card: it stays');
await p.mouse.click(cb[0], cb[1]);
await p.waitForFunction(() => !__game.bigmap().isOpen, null, { timeout: 60000 });
await p.waitForTimeout(500);
s = await state(p);
ok(Math.hypot(s.x - ln.x, s.z - ln.z) < 3, `click on the card: the car is at Lennusadam (${s.x.toFixed(1)}, ${s.z.toFixed(1)})`);
// every spot: the car lands on the spot itself (not the nearest street) and faces its sight (Martin 29 Nov: "hit and miss")
for (const t of await p.evaluate(async () => (await import('/src/world/tln/spots.js')).SPOTS.map((q) => ({ id: q.id, x: q.x, z: q.z, y: q.y, to: q.to })))) {
  await p.evaluate(async (q) => { const s = (await import('/src/world/tln/spots.js')).SPOTS.find((o) => o.id === q); await __game.dropAt(s.x, s.z, s); }, t.id);
  await p.waitForTimeout(300);
  const c = await p.evaluate(() => ({ x: __game.car.x, z: __game.car.z, y: __game.car.y, yaw: __game.car.yaw }));
  // (a spot on a roof, Linnahall's top: up there, and still there a second later, not fallen through)
  if (t.y !== undefined) {
    await p.waitForTimeout(1500);
    const y2 = await p.evaluate(() => __game.car.y);
    ok(Math.abs(c.y - t.y) < 1 && Math.abs(y2 - t.y) < 1, `${t.id}: up on the roof (${c.y.toFixed(1)} m, ${y2.toFixed(1)} m a moment later, roof ${t.y} m)`);
  }
  const want = Math.atan2(t.to[0] - c.x, -(t.to[1] - c.z)), off = Math.abs(((c.yaw - want) * 180 / Math.PI + 540) % 360 - 180);
  ok(Math.hypot(c.x - t.x, c.z - t.z) < 1 && off < 1, `${t.id}: on its spot (${Math.hypot(c.x - t.x, c.z - t.z).toFixed(1)} m off), facing its sight (${off.toFixed(1)} deg off)`);
}
await p.close();

// Tallinn, a phone held sideways
p = await open('tallinn', { width: 844, height: 390 }, true);
await p.evaluate(() => __game.openMap());
await p.waitForTimeout(500);
const old = spots.find((t) => t.id === 'oldtown');
await p.evaluate(([x, z]) => __game.bigmap().focus(x, z), [old.x, old.z]);
await p.waitForTimeout(300);
const [tx, ty] = await centre(p);
const before = await state(p);
await p.touchscreen.tap(tx, ty);
await p.waitForTimeout(1500);
s = await state(p);
ok(s.map && s.card && s.tap && s.title === old.name && Math.hypot(s.x - before.x, s.z - before.z) < 1, 'phone: first tap shows the card, car not moved');
await p.screenshot({ path: `${dir}/spots-phone-card.png` });
await p.touchscreen.tap(tx + 250, ty + 120);
await p.waitForTimeout(500);
s = await state(p);
ok(s.map && !s.card && Math.hypot(s.x - before.x, s.z - before.z) < 1, 'phone: a tap beside it shuts the card and drops nothing');
await p.touchscreen.tap(tx, ty);
await p.waitForTimeout(500);
const bt = await p.$eval('.mapspot img', (e) => { const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; });
await p.touchscreen.tap(bt[0], bt[1]);
await p.waitForFunction(() => !__game.bigmap().isOpen, null, { timeout: 60000 });
await p.waitForTimeout(500);
s = await state(p);
ok(Math.hypot(s.x - old.x, s.z - old.z) < 3, `phone: a tap on the card's picture puts the car at the Old Town spot (${s.x.toFixed(1)}, ${s.z.toFixed(1)})`);
await p.close();
}

// Pärnu (src/world/prn/spots.js): the town's stars in the Mud Baths' garden and before Endla, and the Audru circuit's start;
// a click on each puts the car there facing on, the town one on the spot itself (not the nearest street)
if (part('parnu')) {
  p = await open('parnu', { width: 1280, height: 720 }, false);
  const ps = await p.evaluate(() => __game.spots.map(({ id, name, x, z, yaw, go }) => ({ id, name, x, z, yaw, go })));
  ok(ps.map((t) => t.id).join() === 'prnmud,endla,audru', `Pärnu: three spots (${ps.map((t) => t.id).join()})`);
  for (const t of ps) {
    await p.evaluate(() => __game.openMap());
    await p.evaluate(([x, z]) => __game.bigmap().focus(x, z), [t.x, t.z]);
    await p.waitForTimeout(300);
    const [mx, my] = await centre(p);
    await p.mouse.move(mx + 60, my + 60);
    await p.mouse.move(mx + 1, my - 1, { steps: 4 });
    await p.waitForTimeout(1200);
    const c = await state(p);
    ok(c.card && c.title === t.name && c.img > 0, `Pärnu: hover shows ${t.name}'s card with its picture (${c.img} px)`);
    if (t.id === 'prnmud') await p.screenshot({ path: `${dir}/spots-parnu-card.png` });
    await p.mouse.click(mx + 1, my - 1);
    await p.waitForFunction(() => !__game.bigmap().isOpen, null, { timeout: 60000 });
    await p.waitForTimeout(1500);
    const a = await p.evaluate(() => ({ x: __game.car.x, z: __game.car.z, yaw: __game.car.yaw, toast: document.querySelector('#toast')?.textContent }));
    const d = Math.hypot(a.x - t.x, a.z - t.z), dy = Math.abs(Math.atan2(Math.sin(a.yaw - t.yaw), Math.cos(a.yaw - t.yaw)));
    ok(d < (t.go ? 3 : 1) && dy < 0.05, `Pärnu: ${t.name} puts the car there facing its sight (${d.toFixed(1)} m, ${dy.toFixed(2)} rad, "${a.toast}")`);
  }
  await p.close();
  // phones held sideways: the card on a first tap, the car there on a tap on its picture
  for (const vp of [{ width: 844, height: 390 }, { width: 800, height: 304 }]) {
    p = await open('parnu', vp, true);
    const t = (await p.evaluate(() => __game.spots.map(({ id, name, x, z }) => ({ id, name, x, z })))).find((q) => q.id === 'prnmud');
    await p.evaluate(() => __game.openMap());
    await p.waitForTimeout(500);
    await p.evaluate(([x, z]) => __game.bigmap().focus(x, z), [t.x, t.z]);
    await p.waitForTimeout(300);
    const [tx, ty] = await centre(p);
    await p.touchscreen.tap(tx, ty);
    await p.waitForTimeout(1500);
    let s = await state(p);
    const box = await p.$eval('.mapspot', (e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; });
    ok(s.map && s.card && s.tap && s.title === t.name && box[0] >= 0 && box[1] >= 0 && box[2] <= vp.width && box[3] <= vp.height,
      `Pärnu ${vp.width}x${vp.height}: first tap shows the whole card (${box.map(Math.round).join(',')})`);
    await p.screenshot({ path: `${dir}/spots-parnu-${vp.width}x${vp.height}.png` });
    const bt = await p.$eval('.mapspot img', (e) => { const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; });
    await p.touchscreen.tap(bt[0], bt[1]);
    await p.waitForFunction(() => !__game.bigmap().isOpen, null, { timeout: 60000 });
    await p.waitForTimeout(500);
    s = await state(p);
    ok(Math.hypot(s.x - t.x, s.z - t.z) < 1, `Pärnu ${vp.width}x${vp.height}: a tap on the picture puts the car on the Mud Baths spot (${s.x.toFixed(1)}, ${s.z.toFixed(1)})`);
    await p.waitForTimeout(8000);
    await p.screenshot({ path: `${dir}/spots-parnu-${vp.width}x${vp.height}-arrived.png` });
    await p.close();
  }
}
await b.close();
