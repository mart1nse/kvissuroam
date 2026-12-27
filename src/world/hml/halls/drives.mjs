// The ways through Hämeenlinna's sights that one drives into, for tools/tartu/malls-test.mjs (city=hameenlinna): [u, v] in each house's own frame.
export const DRIVES = {
  hamelinna: {
    'the old doorway, the vaulted hall, the court, the lakeside doorway': [[24, 0], [18, 0], [11.2, 0], [7.2, 0], [3.4, -0.4], [0.6, -3.2], [0, -7.2], [0, -11.2], [0, -18], [0, -22.4]],
    'the old doorway, the armour hall, the King\'s Hall, the lakeside doorway': [[24, 0], [18, 0], [13.2, 0.4], [11.4, 3.4], [11.2, 7.5], [9.6, 10.6], [6, 11.3], [0, 11.3], [-6, 11.3], [-10, 11.4], [-12.6, 10], [-13.1, 6.8], [-13.1, 0], [-13.1, -6.8], [-12.6, -10], [-10, -11.4], [-6, -11.4], [-3.4, -10.4], [-0.7, -11.6], [0, -14.4], [0, -18], [0, -22.4]],
  },
  hmlkirkko: {
    'the west door, the round hall, the south door': [[-21, 0], [-15, 0], [-11, 0], [-6, 0], [-2.6, 0.3], [-0.4, 2.8], [0, 7], [0, 12], [0, 17], [0, 22.5]],
    'the west door, up to the altar rail, back to the south door': [[-21, 0], [-15, 0], [-9, 0], [-4, 0], [0.4, 0], [4, 0], [6.6, 0]],
  },
  hmlasema: {
    'the forecourt, the hall, the platform': [[2.9, 12], [2.9, 7], [2.9, 3], [2.9, -2.4], [2.9, -7], [2.9, -12], [2.9, -15]],
    'the forecourt, the hall, the restaurant': [[2.9, 12], [2.9, 7], [2.9, 3], [2.5, 0.2], [0.6, -1.8], [-2.4, -2.2], [-5, -2.2], [-8, -2.4]],
  },
  engel: {
    'the yard, under the lantern, round by the pictures': [[19, -0.35], [13, -0.35], [9, -0.35], [4.5, -0.3], [0.4, 0], [-3, -0.4], [-5.8, -1.6], [-7, -4.2], [-5.6, -6.3], [-2.8, -6.7], [0, -6.6], [3, -6.5], [6, -6.4]],
  },
  lohrmann: {
    'the yard, the nave to its north end': [[-1.7, 18], [-1.7, 12], [-1.7, 7], [-2.4, 2.6], [-5.4, 0], [-9.5, -0.4], [-12, -0.2]],
    'the yard, the nave to its south end': [[-1.7, 18], [-1.7, 12], [-1.7, 7], [-0.8, 2.8], [2.4, 0], [6, -0.2], [9, 0.6], [12.4, 1.2]],
  },
  vanaja: {
    'the west door, the nave, the porch': [[-24, -0.3], [-17, 0], [-13.7, 0], [-9.4, -0.5], [-6.8, -1.3], [-4.6, -0.9], [-2.8, 0.6], [-1.7, 3], [-1.5, 5.4], [-1.5, 9], [-1.5, 13], [-1.5, 19]],
    'the west door, up to the altar': [[-24, -0.3], [-17, 0], [-13.7, 0], [-9, 0], [-4, 0], [1, 0], [5, 0], [7.4, 0]],
  },
  vankila: {
    'the yard\'s door, the hall of cells, the north west door': [[29, 0], [23, 0], [19, 0], [12, 0], [6, 0], [0, 0], [-6, 0], [-12, 0], [-19, 0], [-25, 0]],
    'the castle\'s door, the entrance, the hall of cells, the yard\'s door': [[0, -19], [0, -14], [0, -10.6], [0, -7], [0.2, -4.2], [1.4, -1.6], [4, -0.2], [8, 0], [13, 0], [19, 0], [26, 0]],
  },
};
// (how far before a door a test drive begins: the yard between the keep and the ring is 10 to 14 m wide)
export const ROOFS = {};
export const SHORT = { hamelinna: { 'the old doorway': 6, 'the lakeside doorway': 5.5 }, vankila: { 'the north west door': 5 } };
