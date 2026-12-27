// The ways through Helsinki's sights that one drives into, for tools/tartu/malls-test.mjs (city=helsinki): [u, v] in each house's own frame.
export const DRIVES = {
  halli: {
    'from the north end to the south end': [[0, -52], [0, -46], [0, -42], [0, -20], [0, 0], [0, 20], [0, 42], [0, 46], [0, 52]],
    'in from the street, out to the harbour': [[-18, 0], [-13, 0], [-8, 0], [0, 0], [8, 0], [13, 0], [18, 0]],
    'in from the street, out at the north end': [[-18, 0], [-13, 0], [-7, -0.2], [-3, -0.4], [-0.5, -3.4], [0, -9], [0, -42], [0, -52]],
  },
  oodi: {
    'the north door, past the restaurant, the stair and the desk, the south door': [[14.9, -79], [14.9, -73], [14.7, -66], [13.3, -60], [13, -55.5], [10.6, -49.5], [9, -45], [9.4, -40], [9.9, -34], [9.3, -26], [7.4, -19], [6.8, -12], [6.8, -2], [7.6, 6], [7.7, 14], [7.2, 24], [8.2, 31], [11.5, 37], [14.6, 42.5], [15.1, 50], [15.2, 58], [16.2, 63.5], [16.95, 67.3], [18.6, 71.9], [19.9, 75.3]],
    'the street, across the hall, the second door to the square': [[30, 37.4], [23, 37.4], [17, 37], [10, 36.6], [5, 36.4], [1.15, 35.7], [-4.7, 34.3], [-10, 33]],
    'the first door to the square, the hall, the second one': [[-10, 13.7], [-3.3, 12.8], [2.7, 12], [6.3, 14.2], [7.6, 20], [7.2, 28], [4.6, 34], [1.15, 35.7], [-4.7, 34.3], [-10, 33]],
  },
  station: {
    'Kaivokatu, the great hall, the concourse, the platforms': [[4, 9], [4, 1], [4.6, -5], [4.8, -16], [1, -21], [0, -30], [0, -40], [0.1, -50], [0.1, -62]],
    'the square, up into the concourse, the old ticket hall, the great hall, Kaivokatu': [[62, -46.8], [51, -46.8], [40, -46.8], [28, -48], [18, -49.4], [8, -44], [-15, -42], [-33, -42], [-41, -38], [-41.3, -30], [-39, -21], [-30, -19.5], [-12, -19.5], [-4, -16], [-4, -6], [-4, 2], [-4, 9]],
    'Elielinaukio, the western hall, the concourse, the kiosk, the square': [[-69, -44], [-60, -44], [-45, -44], [-20, -44], [8, -47], [18.5, -49], [28, -47], [40, -46.8], [52, -46.8], [62, -46.8]],
  },
  temppeli: {
    'the street, up the aisle, round the pews on the left, out again': [[2, 45], [0.6, 37], [0.4, 30], [0.3, 12], [0.1, 2], [-0.6, -4.6], [-5, -5.6], [-9.9, -3.6], [-11, 2], [-9.4, 7], [-4, 9.6], [0.4, 15], [0.4, 30], [0.5, 38]],
    'the street, round the pews on the right': [[0.5, 38], [0.4, 30], [0.4, 14], [4, 9.2], [10, 7.2], [11.6, 2], [10, -4.6], [4, -6.4], [0.2, -4], [0.1, 4], [0.4, 14], [0.4, 30], [0.5, 38]],
  },
  tuomio: {
    'the south portico, under the dome, the north portico': [[0, 37], [0, 29], [0, 23], [0, 10], [0, 0], [0, -10], [0, -23], [0, -29], [0, -37]],
    'the west portico, round under the dome, the south portico': [[-37, 0], [-29, 0], [-23, 0], [-10, 0], [-3, -2], [2, 0], [0, 8], [0, 23], [0, 29], [0, 37]],
  },
  uspenski: {
    'the square, up the covered stairs, out by the west porch': [[0.1, 38], [0.1, 31], [0, 26], [0, 18], [0, 13], [0, 9], [-3, 3], [-7, 0.2], [-12, 0], [-17, 0], [-22, 0.4]],
    'the west porch, round the two western pillars, the west porch': [[-22, 0.4], [-17, 0], [-12.5, 0], [-5, 0], [-0.6, 1.2], [0.7, 5.4], [-0.8, 8], [-4.8, 8.8], [-7.8, 7], [-8.2, 3.5], [-8.2, -3.5], [-7.8, -7], [-4.8, -8.8], [-0.8, -8], [0.7, -5.4], [-0.6, -1.2], [-5, 0], [-12.5, 0], [-17, 0], [-22, 0]],
  },
  kallio: {
    'the great arch, the middle aisle, back along the east side': [[0, -36], [0, -29], [0, -25], [0, -20], [0, -12], [0, -5], [1.4, -1], [4, 1.9], [6.4, 2.7], [8.6, 2.3], [10.6, -0.4], [11, -4], [10.9, -8], [10.6, -12], [9.2, -14.8], [6, -16], [2.8, -16.8], [0.6, -18.8], [0, -21.6], [0, -25], [0, -30], [0, -36]],
    'the great arch, the middle aisle, back along the west side': [[0, -36], [0, -29], [0, -25], [0, -20], [0, -12], [0, -5], [-1.4, -1], [-4, 1.9], [-6.4, 2.7], [-8.6, 2.3], [-10.6, -0.4], [-11, -4], [-10.9, -8], [-10.6, -12], [-9.2, -14.8], [-6, -16], [-2.8, -16.8], [-0.6, -18.8], [0, -21.6], [0, -25], [0, -30], [0, -36]],
  },
  museo: {
    'the street, under the painted vault, the church hall, the yard door': [[4.1, -28], [4.1, -19.4], [4.1, -15], [4.1, -8.5], [4.1, -2], [4.1, 6], [4.1, 20], [4.1, 34], [3.6, 40], [1.4, 43.6], [-1.4, 45], [-3.6, 45], [-9, 45]],
    'the street, the prehistory hall, the north end, the rooms behind the yard, the church hall, the yard door': [[4.1, -28], [4.1, -19.4], [4.1, -14.6], [2.6, -10], [-0.6, -8.5], [-3.6, -8.5], [-12, -8.5], [-24, -8.5], [-33, -8.5], [-36.4, -7], [-38, -2], [-38, 7], [-36.8, 12], [-33, 13.9], [-24, 14.6], [-10, 14.6], [-3.6, 13.9], [1, 15.4], [4, 20], [4.1, 34], [3.6, 40], [1.4, 43.6], [-1.4, 45], [-3.6, 45], [-9, 45]],
  },
};
// (how far before a door a test drive begins, where the ground before it ends sooner than elsewhere)
export const SHORT = { uspenski: { 'the west porch': 4.5 } };
