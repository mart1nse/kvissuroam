// The names kept from before the filter knew them, made milder on the boards (Martin, 28 Dec 2026: "can you rename existing
// ones? like vitu to vtu and neekeri to neeeri"). Done once in each city's room as it opens (index.js): the times, cars and
// drives stay as they are, only the name on them changes. New ones never get in (badnames.js).
import { badName } from './badnames.js';

export const milder = (s) => (typeof s === 'string' && s.length <= 60 && badName(s)
  ? s.replace(/(v)i(?=tu)/gi, '$1').replace(/(nee)k(?=eri)/gi, '$1') : s);

// the same in every short string of a kept race
export function milderIn(v) {
  if (Array.isArray(v)) return v.map(milderIn);
  if (v && typeof v === 'object') return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, milderIn(x)]));
  return milder(v);
}

export function renameOld(sql) {
  let n = 0;
  const have = new Set(sql.exec("SELECT name FROM sqlite_master WHERE type = 'table'").toArray().map((r) => r.name));
  for (const t of ['laps', 'replays', 'top_drives', 'jumps', 'towerlaps', 'driftlaps', 'driftruns']) {
    if (!have.has(t)) continue;
    for (const { name } of sql.exec(`SELECT DISTINCT name FROM ${t}`).toArray()) {
      const to = milder(name);
      if (to !== name) { sql.exec(`UPDATE ${t} SET name = ? WHERE name = ?`, to, name); n++; }
    }
  }
  // the drag strip's kept races have their drivers' names in them
  const races = (t, key, where = '') => {
    for (const { id, data } of sql.exec(`SELECT ${key} AS id, data FROM ${t}${where}`).toArray()) {
      if (typeof data !== 'string') continue;
      try {
        const to = JSON.stringify(milderIn(JSON.parse(data)));
        if (to !== JSON.stringify(JSON.parse(data))) { sql.exec(`UPDATE ${t} SET data = ? WHERE ${key} = ?`, to, id); n++; }
      } catch { /* (not one of them) */ }
    }
  };
  races('drag_hist', 'id');
  races('replays', 'rowid', " WHERE track = 'drag'");
  races('top_drives', 'lap', " WHERE track = 'drag'");
  if (n) sql.exec("DELETE FROM meta WHERE k = 'board'");
  return n;
}
