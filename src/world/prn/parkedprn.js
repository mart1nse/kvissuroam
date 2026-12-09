// Parked cars and standing buses in Pärnu town (Martin, 9 Dec 2026: "in pärnu city, add perhaps a few pärnu buses to
// the bus stations. and some parking cars, not much"). None near the Audru circuit or its rallycross (5 Dec 2026:
// "remove parked cars from the track"): every place here is over 1 km from them.
//
// Rows of bays, [ax, az, bx, bz, bays], cars across the row 2.6 m apart (src/world/parked.js leaves about a fifth
// empty, and none stands inside a house). From OpenStreetMap's parking aisles (as tools/tln/parkedrows.py does for
// Tallinn), kept only where the 2024 air photo shows cars standing on them, or laid on the rows of cars seen there:
export const PRN_ROWS = [
  // the car park between Port Artur 2 and the bus station (Lai / Ringi): the middle row and the one by the house
  [3164, 1863.5, 3213, 1862.2, 19], [3196, 1877.5, 3223, 1877.5, 10],
  // Kaubamajakas, the two rows nearest the shop's door
  [5707.1, 3528.4, 5669, 3570.5, 21], [5698.8, 3520.8, 5660.7, 3562.9, 21],
  // Mai Selver, the row in the middle of its car park
  [5627.7, 3885.2, 5666.1, 3848.3, 20],
].map(([ax, az, bx, bz, n], i) => ({ a: [ax, az], b: [bx, bz], n, perp: true, seed: 1300 + i }));

// Buses in the blue linden livery (src/cars/models/bus.js, the city's own): x, z, heading (forward = sin, -cos).
//  - three nosed into the bus station's slanted bays behind the station house on Pikk (the white lines, measured on
//    the air photo: the platform's edge at z 1976.6, bays 4 m apart, slanting 35 degrees);
//  - one at the Bussijaam stop across the street, where the air photo has one standing;
//  - the two ends of line 6 on its destination board: Turg and Vana-Sauga.
export const PRN_BUSES = [
  [3222.2, 1981.8, -0.61], [3234.2, 1981.8, -0.61], [3246.2, 1981.8, -0.61],
  [3226.2, 1931.9, 4.622],
  [3479.1, 2329.7, -0.943],
  [1355.6, 1230.1, -1.019],
];
