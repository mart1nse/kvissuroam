// How many metres each picture of src/world/tiles.js covers (its recipe's), by itself: the shape worker reads it too.
export const TILES = {
  rubble: { m: 2.4 }, drystone: { m: 2.4 }, ashlar: { m: 2.4 }, flags: { m: 3.0 }, setts: { m: 1.6 }, cobbles: { m: 2.4 }, slabs: { m: 2.4 },
  pavers: { m: 1.6 }, brick: { m: 1.56 }, pantiles: { m: 1.6 }, boards: { m: 2.24 },
  kerb: { m: 2.0 }, tarmac: { m: 1.6 }, grit: { m: 1.6 }, panels: { m: 6 }, straw: { m: 0.56 }, punched: { m: 2.56 }, panes: { m: 8, own: true }, granite: { m: 4.4 },
  // (inside, src/world/halllight.js: terrazzo, granite slabs of 80 cm, marble ones of 60, oak parquet, strips and herringbone, glazed tiles, limestone, a blasted face of rock, a dry wall of its stones, a painted vault: tools/bake/inside_tiles.py)
  terrazzo: { m: 1.2 }, polished: { m: 3.2 }, marble: { m: 2.4 }, parquet: { m: 1.6 }, strips: { m: 2.0 }, herring: { m: 1.7 }, glazed: { m: 1.2 }, limestone: { m: 2.4 }, rock: { m: 3.0 }, stacked: { m: 2.4 }, stencil: { m: 2.6 },
  oldbrick: { m: 1.8, own: true }, quarry: { m: 1.2, own: true },       // (a brick church's walls with their white joints, its slanting clay tiles)
                   // (granite kerb blocks in four rows, old tarmac, fine gravel: layers of tln/pave.js; a square's concrete panels, 512 px; punched sheet steel, 256 by 512 px over 2.56 by 5.12 m)
  // (what is painted in Riga's landmarks, sheets of cells in their own colours: tools/riga/blender/art.py)
  rigaart: { m: 1, own: true }, rigaware: { m: 1, own: true },
};
