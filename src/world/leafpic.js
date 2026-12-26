// A picture of leaves with its own smaller copies under it in the file (`save` in tools/fin/blender/plants.py: each copy keeps as much of every leaf as the first, where
// the card's own would lose thin blades), cut out as it is stored, the colour under a see-through dot kept: the towns' greens, the plants of Ahvenisto, creeper and reeds.
// The file is unpacked once and the copies are cut out of that. Cut out of the file itself, as until 26 Dec 2026, each of the seven unpacks the whole of it anew, on the page, and
// Safari's engine keeps every one of those for as long as the cut is there: the greens were 60 MB of an iPhone's page, for the 1.7 it draws (Martin, that day: "landing on the erm
// jump made a refresh"). And a phone, which leaves the first copy out, has a file without it (`<name>-s.webp`, tools/bake/leaf-small.py): a quarter to fetch and to unpack.
import * as THREE from 'three';

const AS_IS = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' };

/** The picture as a texture that is ready to send. w, h: the size of the first copy in the whole file; small: a phone's file, from the second copy on. */
export async function leafPicture(url, w, h, small = false) {
  const from = small ? 1 : 0, name = small ? url.replace(/\.webp$/, '-s.webp') : url, file = await fetch(name).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(`${name} ${r.status}`))));
  const whole = await createImageBitmap(file, AS_IS), cuts = [];
  for (let k = from, y = 0; k < 7; y += h >> k, k++) cuts.push(createImageBitmap(whole, 0, y, w >> k, h >> k, { ...AS_IS, imageOrientation: 'flipY' }));
  const levels = await Promise.all(cuts), t = new THREE.Texture(levels[0]);
  whole.close();
  t.mipmaps = levels; t.generateMipmaps = false; t.flipY = false; t.premultiplyAlpha = false;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.needsUpdate = true;
  t.userData.keepImage = true;             // (phonetex.js: its copies are its own)
  return t;
}
