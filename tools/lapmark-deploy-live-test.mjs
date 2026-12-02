// A deploy in the middle of a timed lap, on the real lobby (2 Dec 2026, Tallinn's launch night: about 25 deploys, and
// valid laps refused "clock: no marks", "clock: took ... by the server's clock" and "live: the car was not seen driving
// the lap"). Under `wrangler dev` the server is stopped and started again on the same storage, as a deploy does: every
// connection drops and what the lobby had in memory is gone. One bare page drives a lap (positions 5 a second, the
// lap's marks as src/net/multiplayer.js sends them) through three cases, and the lap as the server saw it is read
// from the lobby's storage afterwards:
//   A) the start sent as the server goes down (lost): the page tells it again once back (re)
//   B) the server restarts 4 s before the finish: the places seen before it must still be there
//   C) a start held up 1.8 s on its way (Kompott's velodrome lap of 1 Dec): timed from the page's own moment (at)
//   node tools/lapmark-deploy-live-test.mjs [--old]   (starts wrangler dev on port 8792 itself; about 2 minutes)
// --old sends the marks as the pages before 2 Dec did (no at, nothing told again): the refusals of 1 Dec, reproduced.
import { spawn, execSync } from 'node:child_process';
import { readdirSync } from 'node:fs';
import { DatabaseSync } from 'node:sqlite';

const PORT = 8792, OLD = process.argv.includes('--old');
const root = new URL('..', import.meta.url).pathname;
const dir = `/tmp/lapmark-live-${process.pid}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let dev = null, log = '';
const start = () => {
  dev = spawn('npx', ['wrangler', 'dev', '--port', String(PORT), '--persist-to', dir], { cwd: root, stdio: ['ignore', 'pipe', 'pipe'], detached: true });
  dev.stdout.on('data', (d) => { log += d; }); dev.stderr.on('data', (d) => { log += d; });
};
const stop = () => { try { process.kill(-dev.pid, 'SIGKILL'); } catch { /* gone */ } };
process.on('exit', stop);
const up = async () => {
  for (const t0 = Date.now(); Date.now() - t0 < 180000; await sleep(300)) {
    try { if ((await fetch(`http://127.0.0.1:${PORT}/api/online`)).ok) return; } catch { /* not yet */ }
  }
  console.log(log); throw new Error('wrangler dev did not start');
};

// a page: its socket comes and goes; its marks go over it, or by a request when it is down, as multiplayer.js does
const pg = { ws: null, id: null, key: null, off: 0, x: 0, z: 0, lapAt: null, lapOn: false };
const connect = () => new Promise((resolve) => {
  const ws = new WebSocket(`ws://127.0.0.1:${PORT}/api/ws?w=lapmark0&i=1&r=1`);
  ws.onopen = () => ws.send(JSON.stringify({ t: 'hello', b: 1, name: 'Lapper', car: 'w201', w: 'map', k: pg.key || undefined }));
  ws.onmessage = (e) => {
    let m; try { m = JSON.parse(e.data); } catch { return; }
    if (m.t === 'welcome') {
      pg.ws = ws; pg.id = m.id; if (m.key) pg.key = m.key;
      ws.send(JSON.stringify({ t: 'clock', c: Date.now() }));
      if (!OLD && pg.lapOn && pg.lapAt != null) mark('s', 0, true);
      resolve();
    }
    if (m.t === 'clock') pg.off = m.s + (Date.now() - m.c) / 2 - Date.now();
  };
  ws.onclose = () => { if (pg.ws === ws) pg.ws = null; };
  ws.onerror = () => resolve();
});
function mark(e, ms, re = false, at = Date.now() + pg.off) {
  const m = e === 'f' ? { e, ms } : { e, ...(OLD ? {} : { at: Math.round(re ? pg.lapAt : at) }), ...(re && !OLD ? { re: 1 } : {}) };
  if (e === 's' && !re) pg.lapAt = at;
  if (pg.ws && pg.ws.readyState === 1) { pg.ws.send(JSON.stringify({ t: 'lm', ...m })); return; }
  fetch(`http://127.0.0.1:${PORT}/api/mark`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ k: pg.key, ...m }) }).catch(() => {});
}
// positions 5 a second while the lap runs (on it, the page sends them alone online too)
let poser = null;
const drive = () => { poser = setInterval(() => {
  pg.x += 6; pg.z += 1;
  const p = new Array(23).fill(0); p[0] = pg.x; p[1] = pg.z; p[6] = 30; p[20] = 8; p[21] = Date.now() % 60000;
  if (pg.ws && pg.ws.readyState === 1) pg.ws.send(JSON.stringify({ t: 's', p }));
  else if (pg.lapOn && pg.key && !(poser.n = (poser.n || 0) + 1) % 15 === 0) { /* (a request every 3 s: not needed here) */ }
}, 200); };
const deploy = async () => { stop(); await sleep(1500); start(); await up(); for (let k = 0; !pg.ws && k < 40; k++) { await connect(); if (!pg.ws) await sleep(500); } };

const result = [];
let fail = 0;
try {
  start(); await up(); await connect(); drive();
  const lap = async (name, fn) => {
    pg.x = 0; pg.z = 0;
    const r = await fn();
    result.push({ name, ...r });
  };
  // A) the start is sent while the server is going down
  await lap('A start lost in a deploy', async () => {
    stop(); await sleep(300);
    const t0 = Date.now(); pg.lapOn = true; mark('s'); 
    await sleep(1200); start(); await up(); for (let k = 0; !pg.ws && k < 40; k++) { await connect(); if (!pg.ws) await sleep(500); }
    await sleep(Math.max(0, 30000 - (Date.now() - t0)));
    const ms = Date.now() - t0; mark('f', ms); pg.lapOn = false; await sleep(500);
    return { ms };
  });
  // B) the server restarts 4 s before the finish
  await lap('B deploy 4 s before the finish', async () => {
    const t0 = Date.now(); pg.lapOn = true; mark('s');
    await sleep(26000); await deploy();
    await sleep(3000);
    const ms = Date.now() - t0; mark('f', ms); pg.lapOn = false; await sleep(500);
    return { ms };
  });
  // C) the start mark held up 1.8 s on its way
  await lap('C start held up 1.8 s', async () => {
    const t0 = Date.now(); pg.lapOn = true; const at = Date.now() + pg.off;
    await sleep(1800); pg.lapAt = at; mark('s', 0, false, at);
    await sleep(13820);
    const ms = Date.now() - t0; mark('f', ms); pg.lapOn = false; await sleep(500);
    return { ms };
  });
  clearInterval(poser);
  await sleep(1000);
  stop(); await sleep(1000);
  // the lobby's storage: lapseen, the laps as the server timed them
  const files = execSync(`find ${dir} -name '*.sqlite'`).toString().trim().split('\n').filter(Boolean);
  let rows = [];
  for (const f of files) {
    const db = new DatabaseSync(f, { readOnly: true });
    try { rows = rows.concat(db.prepare('SELECT ms, took, trail FROM lapseen ORDER BY at').all()); } catch { /* the stats object */ }
  }
  for (const r of result) {
    const s = rows.find((x) => Math.abs(x.ms - r.ms) < 2);
    const n = s?.trail ? JSON.parse(s.trail).length / 3 : 0;
    const clockOk = s && s.took >= r.ms - 1500 && s.took <= r.ms + 3500, seenOk = n >= 3;
    const ok = clockOk && seenOk;
    if (!ok) fail++;
    console.log(`${ok ? 'ok  ' : 'FAIL'} ${r.name}: lap ${(r.ms / 1000).toFixed(2)} s, ${s ? `server ${(s.took / 1000).toFixed(2)} s` : 'no marks'}, ${n} places seen${!s ? ' (refused: clock: no marks)' : !clockOk ? ` (refused: clock: took ${s.took} ms)` : !seenOk ? ' (refused: live: not seen)' : ''}`);
  }
} catch (err) { console.log(err); console.log(log.slice(-3000)); fail++; }
stop();
console.log(fail ? `${fail} FAILED${OLD ? ' (as the pages and server before 2 Dec)' : ''}` : 'all ok');
process.exit(fail ? 1 : 0);
