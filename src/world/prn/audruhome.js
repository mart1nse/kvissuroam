// Audru's general spawn (Pärnu, ?audru=1; Martin 8 Dec 2026: "perhaps a new general spawn place for audru. you can get
// to the rallycross and the main track right away. lets add the pills for the two track from tallinn spawn with the
// arrows too"): on the tarmac where the rallycross's diagonal leaves the circuit, just off the circuit's edge, facing
// the gore between them (his screenshot of 12:21). The circuit goes on to the right, the rallycross's diagonal to the
// left. START, H and DRIVE put the car here; the AUDRU CIRCUIT and RALLYCROSS buttons still go to their own starts.
//
// Two floating neon pills over the two ways, as at Tallinn's spawn (src/world/spawnpills.js): RALLYCROSS over the left,
// AUDRU CIRCUIT over the right, each with its arrow.
import { createSpawnPills } from '../spawnpills.js';

// (the spot of 8 Dec: the pills and the spare spots are laid out from it)
const SPOT = { x: 231, z: 129, yaw: 2.45 };             // (yaw as main.js has it: atan2(forward x, -forward z))
const FX = Math.sin(SPOT.yaw), FZ = -Math.cos(SPOT.yaw), RX = -FZ, RZ = FX;
const at = (along, right) => [SPOT.x + FX * along + RX * right, SPOT.z + FZ * along + RZ * right];
// the car: 3 m further back and turned a touch more to the right (Martin 9 Dec 2026 17:00, "angle the car a touch more to
// the right and like 3m more back in the circuit spawn")
const BACK = 3, TURN = 0.08;
export const HOME = { x: +(SPOT.x - FX * BACK).toFixed(2), z: +(SPOT.z - FZ * BACK).toFixed(2), yaw: +(SPOT.yaw + TURN).toFixed(3) };

// More spots by it when the spawn is taken (startslots.js pick): [metres along, metres to the right], all on the
// tarmac of the diagonal's mouth off the circuit's own road (a wedge that widens ahead), facing the same way
const SLOT_AT = [[7, -3], [7, -7], [14, -2], [14, -6], [14, -10]];
export const HOME_SLOTS = SLOT_AT.map(([a, r]) => { const [x, z] = at(a, r); return { x, z, yaw: HOME.yaw }; });
// the ground round the spawn that counts as the start's own way out (src/race/startlane.js apron)
export const homeApron = (x, z) => Math.hypot(x - HOME.x, z - HOME.z) < 30;

const AL = 32;

// RALLYCROSS over the left (the diagonal goes off half left), AUDRU CIRCUIT over the right (the circuit bends away to the
// right); laid out from the spot of 8 Dec, not from the car's spot
export function createAudruHome(scene, world) {
  return createSpawnPills(scene, world, { spot: SPOT, ahead: AL, label: 'audru spawn pills', pills: [
    { col: '#ff5fd6', name: 'RALLYCROSS', turn: -0.35, sun: 'R' },
    { col: '#53e6ff', name: 'AUDRU CIRCUIT', turn: 0.6, sun: 'L' },
  ] });
}
