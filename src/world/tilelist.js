// How many metres each picture of src/world/tiles.js covers (its recipe's), by itself: the shape worker reads it too.
export const TILES = {
  rubble: { m: 2.4 }, drystone: { m: 2.4 }, ashlar: { m: 2.4 }, flags: { m: 3.0 }, setts: { m: 1.6 }, cobbles: { m: 2.4 }, slabs: { m: 2.4 },
  pavers: { m: 1.6 }, brick: { m: 1.56 }, pantiles: { m: 1.6 }, boards: { m: 2.24 },
  kerb: { m: 2.0 }, tarmac: { m: 1.6 }, grit: { m: 1.6 }, panels: { m: 6 }, straw: { m: 0.56 }, punched: { m: 2.56 }, panes: { m: 8, own: true }, granite: { m: 4.4 },                  // (granite kerb blocks in four rows, old tarmac, fine gravel: layers of tln/pave.js; a square's concrete panels, 512 px; punched sheet steel, 256 by 512 px over 2.56 by 5.12 m)
};
