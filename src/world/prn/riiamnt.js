// Pärnu's Riia mnt and Papiniidu tn by hand (Martin, 8 Dec 2026, kaardista): one place for main.js that holds this
// stretch's batches, each in its own module, so that each new batch is wired here and main.js stays as it is.
//   - riiamaja.js: the Riia mnt / Papiniidu junction (Riia Maja, the log house, Mai Ärimaja, Kaubamajakas, its pylon)
//   - riiamid.js: Riia mnt from Suur-Jõe to Kaubamajakas (149 and its wooden neighbours, Lidl, Toru-Jüri)
//   - riiapap.js: Papiniidu (Mai Selver, Papiniidu 50 where Mai kino stood) and Riia mnt past the junction (black shop, Kamina)
//   - riianw.js: the north-west end (Maxima XXX with IKEA, Alevi cemetery gate and fence, sports hall, rescue tower)
import { riiaMajaWalls, riiaMajaSigns, createRiiaMaja } from './riiamaja.js';
import { riiaMidWalls, createRiiaMid } from './riiamid.js';
import { riiaPapWalls, riiaPapSigns, createRiiaPap } from './riiapap.js';
import { riiaNwWalls, createRiiaNw } from './riianw.js';

// the map's walls and sign boards these modules paint over (called once with the world, before any square loads)
export function riiaMntWorld(world) {
  riiaMajaWalls(world.walls);
  riiaMajaSigns(world);
  riiaMidWalls(world.walls);
  riiaPapWalls(world.walls);
  riiaPapSigns(world);
  riiaNwWalls(world.walls);
}

export function createRiiaMnt(scene, world, opts = {}) {
  const parts = [createRiiaMaja(scene, world, opts), createRiiaMid(scene, world, opts), createRiiaPap(scene, world, opts), createRiiaNw(scene, world, opts)];
  return {
    info: () => parts.map((p) => p.info()),
    // (one module's start a frame: each only queues its work, but main.js times a place's update as one)
    update(car) {
      for (const p of parts) { const b = JSON.stringify(p.info()); p.update(car); if (JSON.stringify(p.info()) !== b) return; }
    },
  };
}
