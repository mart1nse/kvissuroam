// Two players online under one name (Martin 3 Dec 2026: two "Kompott" drove at once). Bare sockets on a local server:
//  1. A says hello as Kompott, B as kompott: B drives as Kompott2 and its welcome says so; the others see Kompott2.
//  2. C renames to KOMPOTT: refused with nametaken, nobody hears a rename; C renames to a free name: taken.
//  3. A reconnects (same lap ticket, so the same page): keeps Kompott, not Kompott2.
//  4. A leaves: B's next connection gets Kompott.
//   npx wrangler dev --port 8787, then node tools/samename-test.mjs   (a few seconds)
const base = process.env.BASE || 'http://localhost:8787';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const ok = (cond, what) => { console.log(cond ? 'PASS' : 'FAIL', what); if (!cond) process.exitCode = 1; };
let n = 0;
function bot(name, k) {
  const b = { msgs: [], id: null, name: null, key: null };
  return new Promise((res, rej) => {
    const ws = new WebSocket(`${base.replace(/^http/, 'ws')}/api/ws?w=samename${(n++).toString().padStart(4, '0')}&i=1&r=1`);
    b.ws = ws;
    ws.onopen = () => { ws.send(JSON.stringify({ t: 'hello', b: 1, name, car: 'w201', w: 'map', k })); ws.send(JSON.stringify({ t: 'drv', on: 1 })); };
    ws.onmessage = (e) => {
      if (e.data === 'pong') return;
      const m = JSON.parse(e.data);
      b.msgs.push(m);
      if (m.t === 'welcome') { b.id = m.id; b.name = m.name; b.key = m.key; res(b); }
    };
    ws.onerror = rej;
  });
}
const online = async () => (await (await fetch(`${base}/api/online?t=${Date.now()}`)).json()).players.map((p) => p.name).filter((x) => /ompott|samename/i.test(x)).sort();

const A = await bot('Kompott');
ok(A.name === 'Kompott', `A drives as ${A.name}`);
const B = await bot('kompott');
ok(B.name === 'kompott2', `B, asking for kompott while A is online, drives as ${B.name}`);
await sleep(300);
ok(A.msgs.some((m) => m.t === 'join' && m.id === B.id && m.name === 'kompott2'), 'A hears B join as kompott2');
ok(JSON.stringify(await online()) === JSON.stringify(['Kompott', 'kompott2']), `online list: ${await online()}`);

const C = await bot('SameNameC');
C.ws.send(JSON.stringify({ t: 'name', name: 'KOMPOTT' }));
await sleep(500);
ok(C.msgs.some((m) => m.t === 'nametaken' && m.name === 'KOMPOTT' && m.keep === 'SameNameC'), 'C renaming to KOMPOTT is told nametaken');
ok(!A.msgs.some((m) => m.t === 'name' && m.id === C.id), 'nobody hears C renamed');
await sleep(1600);
C.ws.send(JSON.stringify({ t: 'name', name: 'SameNameFree' }));
await sleep(500);
ok(A.msgs.some((m) => m.t === 'name' && m.id === C.id && m.name === 'SameNameFree'), 'C renaming to a free name is taken');

// A's connection drops and comes back with its ticket: the same player, still Kompott
A.ws.close();
const A2 = await bot('Kompott', A.key);
ok(A2.id === A.id && A2.name === 'Kompott', `A back with its ticket drives as ${A2.name}`);

A2.ws.close();
await sleep(800);
B.ws.close();
const B2 = await bot('kompott', B.key);
ok(B2.name === 'kompott', `with A gone, B's next connection drives as ${B2.name}`);
for (const x of [B2, C]) x.ws.close();
await sleep(300);
process.exit();
