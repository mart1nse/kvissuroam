// Tapa's autocross track (Tallinn's page with ?fin=1 and Tapa joined to its map: src/city.js TAPA), a file of its own beside
// Tallinn's, asked for by src/start.js on those pages alone: its lap's course is 80 KB no other page needs.
import TX from '../race/tapacross.json';
export { TAPA_RX } from '../race/taparules.js';
export { createRxLap } from '../race/rxlap.js';
export { createTapaCross, tapaWorld } from '../world/tln/tapacross.js';
// the field's litter on its grass and the wood's under the trees round it (src/world/trackwoods.js; `python3 tools/race/track-woods.py tapacross`)
export const TAPA_FLOOR = { name: 'tapacross', laps: [TX.pts], openNear: 30, plants: false };
// its star on Tallinn's big map: the start straight, facing down it (src/world/tln/spots.js has the city's own)
const at = { x: 13543.6, z: 3292, to: [13551.6, 3338] };
export const TAPA_SPOT = { id: 'tapacross', name: 'Tapa autocross', sub: '2023 course', ...at, yaw: Math.atan2(at.to[0] - at.x, at.z - at.to[1]), img: `${import.meta.env.BASE_URL}spots/tapacross.webp` };
