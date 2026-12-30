// The fast Toomemägi laps' drives the server keeps (src/race/laplines.js), copied to a file of their own:
//   node tools/race/lap-lines.mjs [count]            how many are kept, per car, the last one's time
//   node tools/race/lap-lines.mjs fetch [dir]        appends the ones not yet there to <dir>/runs.ndjson
//                                                    (default /mnt/project-files/toomemagi-lines), a row a drive:
//                                                    { id, at, lap, car, ms, best, n, z } (z: the drive packed as a
//                                                    replay; src/race/replay.js unpack reads it); the lap's id
//                                                    matches /api/laps.json (name, splits, input)
//   CITY=tallinn TRACK=velo node tools/race/lap-lines.mjs fetch [dir]   the Pirita velodrome's laps and laps given up
//                                                    (since 5 Dec 2026) to /mnt/project-files/velo-lines/runs.ndjson
//   CITY=parnu TRACK=rx node tools/race/lap-lines.mjs fetch [dir]   the Audru rallycross's laps and laps given up
//                                                    (since 7 Dec 2026) to /mnt/project-files/rx-lines/runs.ndjson
//   CITY=hameenlinna node tools/race/lap-lines.mjs fetch [dir]   the Ahvenisto circuit's laps (since 21 Dec 2026)
//   CITY=hameenlinna TRACK=rx node tools/race/lap-lines.mjs fetch [dir]   its rallycross (since 26 Dec 2026) to ahvenisto-rx-lines
//   CITY=helsinki node tools/race/lap-lines.mjs fetch [dir]   Helsinki Thunder's laps (since 24 Dec 2026) to thunder-lines
//   CITY=riga [TRACK=rx|speed] node tools/race/lap-lines.mjs fetch [dir]   Biķernieki's circuit, its rallycross or its speedway (the last two
//                                                    since 30 Dec 2026) to /mnt/project-files/riga/<circuit|rx|speed>-lines
//   CITY=rapla node tools/race/lap-lines.mjs fetch [dir]   Rapla's kart track: every lap and the laps given up (since
//                                                    13 Dec 2026) to /mnt/project-files/rapla-lines/runs.ndjson
//   CITY=rapla TRACK=rx node tools/race/lap-lines.mjs fetch [dir]   Rapla's SUPERMOTO (the room's track 'rx', since 14 Dec
//                                                    2026), its bridge too, to /mnt/project-files/rapla-sm-lines/runs.ndjson
//   DRAG=1 node tools/race/lap-lines.mjs fetch [dir]  the drag strip's runs (GET /api/draglines, Tartu's room) to
//                                                    /mnt/project-files/drag-lines/runs.ndjson: { id, at, car, lane, ms, n, r, z }
import fs from 'node:fs';
const base = process.env.BASE || 'https://www.linnaring.com', tln = process.env.CITY === 'tallinn', prn = process.env.CITY === 'parnu', rpl = process.env.CITY === 'rapla', hml = process.env.CITY === 'hameenlinna', hel = process.env.CITY === 'helsinki', riga = process.env.CITY === 'riga';   // CITY=tallinn: Pirita-Kose's
const drag = !!process.env.DRAG, velo = tln && process.env.TRACK === 'velo', rx = prn && process.env.TRACK === 'rx', sm = rpl && process.env.TRACK === 'rx', arx = hml && process.env.TRACK === 'rx', rigaT = riga && ['rx', 'speed'].includes(process.env.TRACK) ? process.env.TRACK : '';
const [cmd = 'count', dir = drag ? '/mnt/project-files/drag-lines' : velo ? '/mnt/project-files/velo-lines' : rx ? '/mnt/project-files/rx-lines' : sm ? '/mnt/project-files/rapla-sm-lines' : tln ? '/mnt/project-files/pirita-lines' : prn ? '/mnt/project-files/audru-lines' : rpl ? '/mnt/project-files/rapla-lines' : arx ? '/mnt/project-files/finland/ahvenisto-rx-lines' : hml ? '/mnt/project-files/finland/ahvenisto-lines' : hel ? '/mnt/project-files/thunder-lines' : riga ? `/mnt/project-files/riga/${rigaT || 'circuit'}-lines` : '/mnt/project-files/toomemagi-lines'] = process.argv.slice(2);
// (the server's flood limit answers 429 to a long fetch: wait and ask again)
const get = async (q) => {
  for (let wait = 10000; ; wait = Math.min(wait * 1.5, 60000)) {
    const r = await fetch(`${base}/api/${drag ? 'draglines' : 'lines'}${q}${tln || prn || rpl || hml || hel || riga ? `${q ? '&' : '?'}city=${tln ? 'tallinn' : prn ? 'parnu' : rpl ? 'rapla' : hel ? 'helsinki' : riga ? 'riga' : 'hameenlinna'}` : ''}${velo ? '&track=velo' : rx || sm || arx ? '&track=rx' : rigaT ? `&track=${rigaT}` : ''}`);
    if (r.status === 429) { await new Promise((ok) => setTimeout(ok, wait)); continue; }
    if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
    return r.json();
  }
};
const c = await get('');
console.log(JSON.stringify(c));
if (cmd === 'fetch') {
  fs.mkdirSync(dir, { recursive: true });
  const file = `${dir}/runs.ndjson`;
  let after = 0;
  if (fs.existsSync(file)) for (const l of fs.readFileSync(file, 'utf8').split('\n')) if (l) after = Math.max(after, JSON.parse(l).id);
  let got = 0;
  for (;;) {
    const { rows } = await get(`?after=${after}&limit=40`);
    if (!rows.length) break;
    fs.appendFileSync(file, rows.map((r) => JSON.stringify(r)).join('\n') + '\n');
    after = rows[rows.length - 1].id; got += rows.length;
  }
  console.log(`${got} new, up to id ${after}, in ${file}`);
}
