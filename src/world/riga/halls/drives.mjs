// The ways through Riga's landmarks, from door to door in each house's own frame (tools/tartu/malls-test.mjs city=riga).
export const DRIVES = {
  petera: {
    'up the nave, round the choir, back down the south aisle': [[-15, 0], [-6, 0], [2, 0], [12, -0.2], [30, -0.2], [47, -0.2], [50.8, -4], [51, -11], [57, -11.5], [63.5, -8.5], [67.5, -2], [66, 5.5], [58, 11], [47, 11], [20, 10.5], [10, 9], [3, 4], [-1, 0], [-15, 0]],
  },
  doms: {
    'the west door, the nave, out by the porch': [[-14, 0], [-4, 0], [4, 0.2], [11, -1.4], [13.2, -6], [14, -11], [14.6, -15], [14.6, -20], [14.6, -28]],
    'the west door, up the nave, the transept, the north aisle, the porch': [[-14, 0], [-4, 0], [8, 0.2], [30, 0.2], [52, 0.2], [56, -6], [54, -9.6], [47, -9.4], [22, -9.4], [16, -11], [14.6, -16], [14.6, -28]],
  },
  melngalvji: {
    'the great door, through the arches, round the festival hall, the side street': [[9.9, 18], [8.9, 10], [8.2, 5], [6.8, 0.6], [6.8, -5], [8, -14], [12, -15], [16, -12.6], [20, -12.3], [24, -12.3], [31, -12.4]],
  },
  opera: {
    'the portico, the foyer, down the stalls, over the pit, across the stage, out by the scene dock': [[11.2, 24], [11.2, 15], [11.2, 8], [11.2, 0], [11.2, -10], [11.2, -20], [11.2, -28], [11.2, -36], [12.5, -42], [16, -45.4], [21, -46.1], [28, -46.1], [36, -46.1]],
  },
  katedrale: {
    'the bell tower, the nave, under the dome, out by the porch on the park': [[52, 0], [44, 0], [38, 0], [30, 0], [20, 0], [10, 0], [4, 0.6], [0.8, 3.5], [-0.1, 8], [-0.1, 14], [-0.1, 20], [-0.1, 30]],
    'in from the esplanade, round a pillar by the corner room, out by the bell tower': [[-0.1, -30], [-0.1, -20], [-0.1, -13], [2.2, -9.6], [6.4, -9], [8.8, -8], [10.5, -5.4], [13, -1.8], [18, 0], [30, 0], [40, 0], [52, 0]],
  },
  tirgusb: {
    'in from the canal, over the cross street, down a side aisle, out to the market': [[0, -3], [0, 6], [0, 20], [1.5, 25.5], [5, 28], [7.3, 32], [7.5, 40], [7.1, 46], [4.5, 49.5], [1.2, 52.5], [0, 57], [0, 80]],
  },
  tirgusc: {
    'in from the canal, over the cross street, down a side aisle, out to the market': [[0, -3], [0, 6], [0, 20], [1.5, 25.5], [5, 28], [7.3, 32], [7.5, 40], [7.1, 46], [4.5, 49.5], [1.2, 52.5], [0, 57], [0, 80]],
  },
  tirgusd: {
    'in from the canal, over the cross street, down a side aisle, out to the market': [[0, -3], [0, 6], [0, 20], [1.5, 25.5], [5, 28], [7.3, 32], [7.5, 40], [7.1, 46], [4.5, 49.5], [1.2, 52.5], [0, 57], [0, 80]],
  },
  tirgusg: {
    'in from the street, a side aisle, out to the square': [[0, -3], [0, 6], [0, 19], [1.2, 24], [4.5, 27], [6.9, 31], [7.2, 40], [7.1, 50], [4.5, 55], [0, 56.6], [-10, 56.6], [-22, 56.6]],
    'in from the yard and down the whole hall': [[0, 116], [0, 105], [0, 60], [0, 10], [0, -3]],
  },
};
export const ROOFS = {};
// (how far before a door its test begins: nearer where something stands across the street, farther where 7 m off is the middle of its steps)
export const SHORT = { opera: { stage: 4.5 }, katedrale: { west: 13, park: 15, esplanade: 15 } };
