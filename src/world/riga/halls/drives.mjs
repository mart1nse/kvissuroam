// The ways through Riga's landmarks, from door to door in each house's own frame (tools/tartu/malls-test.mjs city=riga).
export const DRIVES = {
  petera: {
    'up the nave, round the choir, back down the south aisle': [[-15, 0], [-6, 0], [2, 0], [12, -0.2], [30, -0.2], [47, -0.2], [50, -3.4], [51, -7.6], [53.4, -10.7], [57, -11.3], [63.5, -8.5], [67.5, -2], [66, 5.5], [58, 11], [47, 11], [20, 10.5], [8, 10.3], [3.6, 9], [1.9, 5], [0.4, 1], [-4, 0], [-15, 0]],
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
  stacija: {
    'the great door, under the departures board, the ticket hall, out by the clock tower': [[53.85, 5], [53.85, 12], [53.6, 17], [51, 20.8], [46, 21.6], [30, 21.4], [10, 21], [-4, 19], [-14, 16.5], [-25, 11.5], [-30.5, 8.4], [-33.6, 4], [-34.1, -1], [-34.1, -6], [-34.1, -14]],
  },
  biblioteka: {
    'the entrance, the lobby, along the atrium, out to the terrace': [[-67, -19.3], [-60, -19.3], [-52, -19.2], [-44, -18.4], [-34, -17.2], [-10, -17.2], [10, -17.2], [23, -16.8], [28, -13.2], [32, -12], [34.6, -14.5], [34.8, -19], [34.8, -24], [34.8, -30]],
    'the entrance, right round the atrium, out to the terrace': [[-67, -19.3], [-60, -19.3], [-52, -19.2], [-44, -18.4], [-30, -17.5], [-22, -18.3], [-16.6, -16.6], [-14.2, -11.5], [-13.8, 0], [-13.4, 4.5], [-11.5, 8.6], [-7, 10.4], [0, 10.6], [22, 10.6], [29.5, 10.3], [33.4, 7.6], [34.8, 2.5], [34.8, -8], [34.8, -20], [34.8, -30]],
  },
  tirgusa: {
    'in from the canal, over the cross street, down a side aisle, out to the market': [[0, -3], [0, 6], [0, 20], [1.5, 25.5], [5, 28], [7.3, 32], [7.5, 40], [7.1, 46], [4.5, 49.5], [1.2, 52.5], [0, 57], [0, 80]],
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
