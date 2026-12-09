// The Audru circuit's outer lane as tarmac (Martin 9 Dec 2026, on his oblique photo of the pit exit: "Exit 2 cyan line, make
// it tarmac surface"). Past the pit lane's end a narrow lane goes on between the steel rail and the black belt, round the
// circuit's far bend by the red tyres and down its west side, where it meets the track (lap point ~222). The map had it as
// grass under the photo's pale concrete strip; now it is paved for the wheels (surfaceArea) and painted as the circuit's
// own tarmac (an asphalt area in world.vectors, src/world/roadtex.js, in area 43's tone), 3.4 m wide, its west edge on the
// rail, opening out to the belt's end where it leaves the pit lane.
// LANE: its middle every 2 m, from the pit lane to just inside the track's edge, traced along the photo's light strip
// (public/data/prn/ortho tiles: the strip's bright band, smoothed 3 m), moved off the tyre stacks at the far bend (they stand
// on the photo's strip there: up to 1.9 m out from it) and 0.2 m off the belt down the west side.
import { PARNU } from '../../city.js';
import { surfaceArea, SURFACE } from '../data.js';

const LANE = [[-207.3,-69.2],[-207.3,-70.4],[-207.4,-72.1],[-207.5,-74.0],[-207.6,-76.0],[-207.8,-78.0],[-207.9,-80.0],[-208.1,-82.0],[-208.4,-83.9],[-208.7,-85.9],[-209.2,-87.8],[-209.7,-89.8],[-210.2,-91.7],[-210.8,-93.6],[-211.3,-95.5],[-211.8,-97.5],[-212.4,-99.4],[-212.9,-101.3],[-213.4,-103.2],[-213.9,-105.2],[-214.4,-107.1],[-214.9,-109.0],[-215.4,-111.0],[-215.9,-112.9],[-216.5,-114.8],[-217.0,-116.8],[-217.5,-118.7],[-218.0,-120.6],[-218.5,-122.6],[-219.0,-124.5],[-219.6,-126.4],[-220.1,-128.4],[-220.6,-130.3],[-221.1,-132.2],[-221.6,-134.2],[-222.0,-136.1],[-222.3,-138.1],[-222.5,-140.1],[-222.6,-142.2],[-222.7,-144.2],[-223.0,-146.2],[-223.4,-148.2],[-223.9,-150.1],[-224.4,-152.1],[-225.0,-154.0],[-225.5,-155.9],[-226.0,-157.8],[-226.5,-159.8],[-227.1,-161.7],[-227.7,-163.6],[-228.4,-165.6],[-229.3,-167.4],[-230.4,-169.2],[-231.7,-170.9],[-233.1,-172.4],[-234.6,-173.8],[-236.1,-175.1],[-237.7,-176.2],[-239.4,-177.2],[-241.3,-177.9],[-243.2,-178.5],[-245.1,-178.8],[-247.1,-178.9],[-249.0,-178.8],[-251.0,-178.5],[-253.0,-178.1],[-254.9,-177.6],[-256.8,-177.0],[-258.7,-176.4],[-260.6,-175.8],[-262.4,-175.0],[-264.2,-174.2],[-266.0,-173.3],[-267.7,-172.2],[-269.3,-171.1],[-270.9,-169.9],[-272.4,-168.6],[-273.9,-167.3],[-275.4,-165.9],[-276.8,-164.5],[-278.2,-163.1],[-279.7,-161.7],[-281.1,-160.3],[-282.5,-158.9],[-284.0,-157.5],[-285.4,-156.1],[-286.8,-154.7],[-288.3,-153.4],[-289.7,-152.0],[-291.1,-150.6],[-292.6,-149.2],[-294.0,-147.8],[-295.4,-146.4],[-296.8,-145.0],[-298.2,-143.5],[-299.6,-142.0],[-300.9,-140.6],[-302.3,-139.1],[-303.7,-137.7],[-305.0,-136.2],[-306.3,-134.7],[-307.5,-133.1],[-308.7,-131.5],[-310.0,-130.0],[-311.2,-128.4],[-312.3,-126.7],[-313.3,-125.0],[-314.1,-123.2],[-314.9,-121.4],[-315.5,-119.5],[-316.0,-117.6],[-316.5,-115.6],[-317.0,-113.7],[-317.4,-111.7],[-317.9,-109.8],[-318.4,-107.8],[-318.8,-105.9],[-319.3,-104.0],[-319.8,-102.0],[-320.3,-100.1],[-320.8,-98.2],[-321.2,-96.2],[-321.7,-94.3],[-322.3,-92.3],[-322.8,-90.4],[-323.3,-88.5],[-323.8,-86.5],[-324.3,-84.6],[-324.8,-82.7],[-325.3,-80.7],[-325.8,-78.8],[-326.4,-76.9],[-326.9,-75.0],[-327.4,-73.0],[-327.9,-71.1],[-328.3,-69.1],[-328.8,-67.2],[-329.2,-65.2],[-329.6,-63.3],[-329.9,-61.3],[-330.2,-59.3],[-330.4,-57.3],[-330.5,-55.4],[-330.6,-53.4],[-330.5,-51.4],[-330.4,-49.4],[-330.2,-47.4],[-329.9,-45.4],[-329.6,-43.4],[-329.3,-41.4],[-329.0,-39.5],[-328.6,-37.5],[-328.3,-35.5],[-327.9,-33.6],[-327.6,-31.6],[-327.2,-29.6],[-326.8,-27.7],[-326.4,-25.7],[-326.1,-23.8],[-325.7,-21.8],[-325.3,-19.8],[-324.9,-17.9],[-324.5,-15.9],[-324.1,-14.0],[-323.6,-12.0],[-323.1,-10.1],[-322.6,-8.2],[-322.2,-6.3],[-321.7,-4.4],[-321.3,-2.6],[-320.9,-0.8],[-320.2,0.9],[-319.4,2.7]];
const HW = 1.7;                  // m: half the lane's width
const FLARE = [8, 2.2];          // over its first 8 points (16 m), the side away from the rail opens out by up to 2.2 m
const TONE = [172, 169, 149];    // the circuit's tarmac (public/data/prn/vectors.json area 43)
const BEND = [34, 56, 0.4];      // where the lane was moved off the tyre stacks, its rail side reaches 0.4 m further, up to them

// each point's two edges: the rail's side (left, going out of the pit lane) and the other
const N = LANE.length;
const L = [], R = [];
for (let i = 0; i < N; i++) {
  const a = LANE[Math.max(0, i - 1)], b = LANE[Math.min(N - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz);
  const nx = dz / l, nz = -dx / l;                     // (to the left of the way along)
  const out = HW + Math.max(0, (FLARE[0] - i) / FLARE[0]) * FLARE[1];
  const t = Math.max(0, Math.min(1, (i - BEND[0]) / 4, (BEND[1] - i) / 4)), left = HW + BEND[2] * t * t * (3 - 2 * t);
  L.push([LANE[i][0] + nx * left, LANE[i][1] + nz * left]);
  R.push([LANE[i][0] - nx * out, LANE[i][1] - nz * out]);
}
const OUTLINE = [...L, ...R.slice().reverse()];

// (a quad of the outline for each 2 m: each is stamped over its own small box as the map squares load)
if (PARNU) for (let i = 0; i < N - 1; i++) surfaceArea([L[i], L[i + 1], R[i + 1], R[i]], SURFACE.PAVED);

export function audruLaneVectors(vectors) {
  (vectors.areas ||= []).push({ t: 1, c: TONE, outer: OUTLINE });
}
