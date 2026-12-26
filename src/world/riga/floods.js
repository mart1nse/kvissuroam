// Which of Riga's landmarks stand lit from below at dusk (Martin, 26 Dec 2026: "14" of twenty), measured on the models themselves (public/data/riga/bake).
// Lamps' own colours, as such a town has them: old white-gold on stone, a cooler white on copper, steel and the glass hill of the Library, gold going over
// into rose at the railway bridge's arches. How it is drawn: src/floodlight.js.
const GOLD = '#ffb765', SAND = '#ffcf94', PALE = '#ffe9cb', GREEN = '#cfeee0', COOL = '#c9dcff', ROSE = '#ff8fb4', LILAC = '#b99bff';
export const FLOODS_RIGA = [
  // St Peter's: three galleries one over another up its spire, and the church from its west front to the choir
  { a: [617.8, 455.4], r: 9.5, y: [42, 131], feet: [41, 60, 84], fall: 17, low: GOLD, high: GREEN, k: 3.6, halo: 0.55 },
  { a: [614, 456], b: [676, 451], r: 25, y: [6, 50], feet: [5.5, 24], fall: 9, low: GOLD, high: SAND, k: 1.8 },
  // the Dome: its tower, and the nave to the river's side
  { a: [341.9, 268.9], r: 12, y: [6, 98], feet: [5, 38, 60], fall: 15, low: GOLD, high: GREEN, k: 3.2, halo: 0.5 },
  { a: [355, 272], b: [400, 276], r: 16, y: [4, 46], feet: [3.5], fall: 9, low: GOLD, high: SAND, k: 1.6 },
  { a: [733.6, 443], r: 4, y: [14, 60], feet: [28], fall: 14, low: GOLD, high: GREEN, k: 2.4 },                                              // St John's little spire
  { a: [708, 420], b: [750, 460], r: 13, y: [4.6, 42], feet: [4.2, 22], fall: 8, low: GOLD, high: SAND, k: 1.5 },                           // and its long red nave
  { a: [328, 139], b: [346, 141], r: 13, y: [6, 23], feet: [5.6], fall: 8, low: GOLD, high: SAND, k: 1.5 },                               // the Three Brothers
  { a: [495, 489], b: [514, 488], r: 15, y: [6.4, 40], feet: [5.6, 18], fall: 8, low: SAND, high: PALE, k: 1.4 },                       // the House of the Blackheads
  // Milda: the granite at her foot, the shaft, the copper figure with her three stars
  { a: [890.3, 11.3], r: 7.5, y: [5.4, 48], feet: [5.2, 13], fall: 17, low: SAND, high: '#e8f6ee', k: 2.4, halo: 0.6 },
  { a: [1015, -262], b: [1040, -262], r: 28, y: [7, 56], feet: [6.5, 27], fall: 9, low: GOLD, high: '#ffe2a6', k: 2, halo: 0.35 },   // the Nativity Cathedral
  { a: [1414.5, -697.3], r: 6.5, y: [14, 76], feet: [12, 40], fall: 13, low: GOLD, high: GREEN, k: 2.8, halo: 0.4 },                      // St Gertrude's
  { a: [1386, -726], b: [1410, -702], r: 13, y: [9, 44], feet: [8.6], fall: 10, low: GOLD, high: SAND, k: 1.6 },
  { a: [1163, -386], r: 27, y: [84, 112], feet: [84], fall: 10, low: ROSE, high: GOLD, k: 2.4, halo: 0.3 },                                // the hotel tower's crown
  { a: [1418.6, 932.5], r: 23, y: [17, 113], feet: [16, 56, 84], fall: 15, low: SAND, high: PALE, k: 1.5, halo: 0.35 },                    // the Academy of Sciences
  { a: [938, 232], b: [980, 281], r: 42, y: [6, 42], feet: [5.4, 26], fall: 9, low: GOLD, high: PALE, k: 1.7 },                             // the Opera
  { a: [-160, 1215], b: [-60, 1150], r: 42, y: [2, 80], feet: [1, 22, 44], fall: 13, low: COOL, high: '#eef4ff', k: 1, halo: 0.25 },    // the Library, the castle of light
  { a: [1269.8, 493.2], r: 9, y: [12, 57], feet: [10, 34], fall: 13, low: SAND, high: PALE, k: 1.6 },                                      // the station's clock tower
  { a: [-564, 300], r: 60, y: [84, 128], feet: [80], fall: 22, low: '#ffd9a0', high: COOL, k: 0.9 },                                     // the Sun Stone's head
  // the bridges: the railway's five arches, the Stone Bridge's low sides, the Vansu's pylon and its cables
  { a: [659, 911], b: [304, 1192], r: 8, y: [8.5, 31.5], feet: [9], fall: 13, low: '#ffc98a', high: ROSE, k: 4.5, halo: 0 },
  { a: [371, 575], b: [-56, 963], r: 15, y: [-1.6, 9.2], feet: [-1.6], fall: 6, low: GOLD, high: GOLD, k: 2, halo: 0 },
  { a: [-391, 115.6], r: 13, y: [6, 116], feet: [6, 44], fall: 22, low: COOL, high: LILAC, k: 3.2, halo: 0.5 },
  { a: [-391, 115.6], b: [-180, 42], r: 12, y: [15, 104], feet: [14], fall: 34, low: COOL, high: LILAC, k: 2, halo: 0 },
  // the TV tower on its island: three legs, then the needle
  { a: [2339.95, 3073.75], r: 46, y: [6, 150], feet: [5, 90], fall: 32, low: '#8fb6ff', high: LILAC, k: 2, halo: 0.3 },
  { a: [2339.95, 3073.75], r: 11, y: [150, 373], feet: [150, 205, 262], fall: 34, low: ROSE, high: LILAC, k: 3.2, halo: 0.5 },
];
