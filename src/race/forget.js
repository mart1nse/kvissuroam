// A car that goes live starts clean in this browser too (the Lexus LFA, Martin 6 Dec 2026: "lets release the lfa
// perhaps? delete laps and put it live"). While a car is hidden only stealth mode (?off=100) drives it, and such laps
// never reach the server: they stay in the browser that drove them (YOUR LAST LAPS and your own best in the car on
// each circuit, the stage, the velodrome, the drag strip's best and last runs). Once, a browser forgets what it holds
// of a car on this list; whatever is driven in it after that stays. (The keys are those of src/city.js LAPS_KEY,
// src/race/raadi.js, src/race/velolap.js and src/race/drag.js.)
const LAUNCHED = ['lfa', 'murcielago', 'gt3rs', 'e61'];   // (the Murciélago, 8 Dec; the 911 GT3 RS, 20 Dec; the BMW 530d, 26 Dec)
const DONE = 'kvissuroam.forgot';
const LISTS = ['kvissuroam.laps', 'kvissuroam.laps.tallinn', 'kvissuroam.laps.parnu', 'kvissuroam.laps.rapla', 'kvissuroam.raadi', 'kvissuroam.veloLaps.tallinn', 'kvissuroam.dragruns'];
const BESTS = ['kvissuroam.drag'];   // (an object, a car to its best)

try {
  let done = [];
  try { done = JSON.parse(localStorage.getItem(DONE)) || []; } catch { done = []; }
  const todo = LAUNCHED.filter((id) => !done.includes(id));
  if (todo.length) {
    for (const k of LISTS) {
      let l = null;
      try { l = JSON.parse(localStorage.getItem(k)); } catch { l = null; }
      if (Array.isArray(l) && l.some((r) => r && todo.includes(r.car))) localStorage.setItem(k, JSON.stringify(l.filter((r) => !(r && todo.includes(r.car)))));
    }
    for (const k of BESTS) {
      let b = null;
      try { b = JSON.parse(localStorage.getItem(k)); } catch { b = null; }
      if (b && typeof b === 'object' && todo.some((id) => id in b)) { for (const id of todo) delete b[id]; localStorage.setItem(k, JSON.stringify(b)); }
    }
    localStorage.setItem(DONE, JSON.stringify([...done, ...todo]));
  }
} catch { /* private window */ }
