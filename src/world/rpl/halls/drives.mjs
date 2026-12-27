// The ways through Rapla's halls, from door to door (tools/tartu/malls-test.mjs), in each house's own frame (u and v)
export const DRIVES = {
  kultuur: {
    'the square to the yard': [[4.3, 10], [4.3, 5], [4.3, 0], [4.3, -4], [5.9, -8.6], [5.9, -12.6], [5.9, -17.6], [5.9, -22.6]],
  },
  jaam: {
    'the street to the track': [[15.1, 12.4], [15.2, 7.4], [15.2, 2.4], [15.2, -1.6], [14.7, -8.6], [14.6, -9.3], [14.6, -13.3], [14.6, -18.3], [14.6, -23.3]],
    'the track to the café': [[14.6, -23.3], [14.6, -18.3], [14.6, -13.3], [14.6, -9.3], [18.9, -6.5], [22.2, -7.7], [23, -9.3], [23, -13.3], [23, -18.3], [23, -23.3]],
  },
  kirik: {
    'the west portal to the south door': [[0, 9.5], [0, 4.5], [0, -0.5], [0, -4.5], [0, -11.3], [0, -18.2], [0.3, -22.7], [2.4, -24.2], [5.9, -24.1], [9.9, -24.1], [14.9, -24.1], [19.9, -24.1]],
  },
  spordi: {
    'the car park to the school yard': [[16.2, 10], [16.2, 5], [16.2, 0], [16.2, -4], [20.4, -9.1], [25.2, -13.9], [30, -18.7], [34.8, -23.5], [38.1, -29.5], [39.6, -36.1], [45.5, -37], [48.6, -42.6], [49.5, -48.5], [50.6, -51.6], [53.4, -53.3], [59.5, -53.4], [64.5, -53.4]],
  },
  okta: {
    'the forecourt to the garden': [[11.3, 7.8], [11.3, 2.8], [11.3, -2.2], [11.3, -6.2], [11.4, -13.1], [11.4, -20], [11.4, -26.9], [11.4, -33.8], [11.3, -40], [11.3, -44], [11.3, -49], [11.3, -54]],
  },
};
// (doors with less than the usual run before them: how many metres there are; and roofs to land on: u, v, how high)
export const SHORT = {};
export const ROOFS = {};
