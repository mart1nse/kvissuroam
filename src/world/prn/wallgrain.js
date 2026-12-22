// What a painted house front is built of, near the car, on the Pärnu preview (?city=parnu&fin=1; Martin, 22 Dec 2026: "house
// fronts, real color, texture, 3d depth"). A front is painted at 18 to 26 pixels a metre, so from the pavement its boards,
// bricks and stones are a blur. Here the same boards and bricks are laid over the paint at their own pitch and from the
// line the painter began them at: the tiling pictures taken from stones and boards modelled in Blender (public/data/tiles,
// tools/tln/blender/tiles.py) and the plaster of grain.js, four grey pictures in the four channels of one small one (256 px,
// 0.35 MB on the card), made once for the game. One read a pixel nearer than FAR metres, lines in the plain material's own
// program: one program more for all the fronts of the town, no picture a wall.
import * as THREE from 'three';
import { grainMap } from '../grain.js';
import { TOOME_PREVIEW } from '../../city.js';

const N = 256, NEAR = 22, FAR = 58;
// metres (or boards, courses) a picture covers
const BOARDS = 16, BOARD_M = 2.24, COURSES = 20, BRICK_M = 1.56, STONE_M = 2.4, PLASTER_M = 1.6;
const uMap = { value: null };
let asked = null, done = false;

const picture = (kind) => new Promise((ok) => {
  const i = new Image();
  i.onload = () => ok(i); i.onerror = () => ok(null);
  i.src = `${import.meta.env.BASE_URL}data/tiles/${kind}.jpg`;
});
export function askWallGrain() {
  return asked ||= Promise.all(['boards', 'brick', 'rubble'].map(picture)).then((got) => {
    const c = document.createElement('canvas'); c.width = c.height = N;
    const x = c.getContext('2d', { willReadFrequently: true }), out = new Uint8Array(N * N * 4).fill(128);
    // (each channel's mean is brought to a half, so a wall keeps its colour)
    const put = (img, ch, k) => {
      if (!img) return;
      x.drawImage(img, 0, 0, N, N);
      const d = x.getImageData(0, 0, N, N).data;
      let sum = 0;
      for (let i = 0; i < d.length; i += 4) sum += d[i + 1];
      const mean = sum / (N * N);
      // (a picture's first row is its top: the rows are turned over, so v goes up the wall)
      for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) out[((N - 1 - j) * N + i) * 4 + ch] = Math.max(0, Math.min(255, 128 * (1 + k * (d[(j * N + i) * 4 + 1] / mean - 1))));
    };
    put(got[0], 0, 1); put(got[1], 1, 1); put(grainMap('plaster').map.image, 2, 1.3); put(got[2], 3, 1);
    const t = new THREE.DataTexture(out, N, N, THREE.RGBAFormat);
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true;
    t.anisotropy = 4; t.name = 'wall grain'; t.needsUpdate = true;
    uMap.value = t; done = true;
  }).catch(() => { done = true; });
}
export const wallGrainReady = () => done;

// clad: what the painter clothed the wall in ({ ch, ya, pitch, upright }, null: plaster), s and y in metres on the wall, pl
// its plinth's top. Pushes the corner's place in the picture, its channel and how high over the plinth it stands.
export function pushGrain(to, clad, s, y, pl) {
  if (clad?.ch === 0) { const v = (y - clad.ya) / (clad.pitch * BOARDS); if (clad.upright) to.push(y / BOARD_M, s / (clad.pitch * BOARDS), 0, y - pl); else to.push(s / BOARD_M, v, 0, y - pl); }
  else if (clad?.ch === 1) to.push(s / BRICK_M, (y - clad.ya) / (0.09 * COURSES), 1, y - pl);
  else if (clad?.ch === 3) to.push(s / STONE_M, y / STONE_M, 3, y - pl);
  else to.push(s / PLASTER_M, y / PLASTER_M, 2, y - pl);
}

// (Tartu's windows are panes in the paint behind Blender's sashes: what is bluer than any wall, a lit pane and white joinery keep smooth)
const GLASS = TOOME_PREVIEW ? '\t\t\twn *= ( 1.0 - smoothstep( 1.12, 1.3, diffuseColor.b / max( wl, 0.02 ) ) ) * ( 1.0 - smoothstep( 0.85, 0.92, diffuseColor.r ) );\n' : '';
// A front that is one plane (Vallikraavi's and Baeri's, race/vallistreet.js facade): s along it from 0 to len, y from y0 to y1, what it
// is clothed in read off its picture (`clad`, from the lowest course up: plaster under that). The file has to be in.
export function grainFront(g, tex, len, y0, y1) {
  const m = new THREE.MeshLambertMaterial({ map: tex });
  if (!uMap.value) return m;
  const p = g.attributes.uv, to = [], clad = tex.userData.clad;
  for (let i = 0; i < p.count; i++) pushGrain(to, clad, p.getX(i) * len, y0 + p.getY(i) * (y1 - y0), clad ? clad.ya : -99);
  g.setAttribute('aWall', new THREE.Float32BufferAttribute(to, 4));
  return wallGrain(m);
}

export function wallGrain(material) {
  if (!uMap.value) return material;
  const shared = THREE.MeshLambertMaterial.prototype.onBeforeCompile;           // (the windows' mirror, src/glass.js)
  material.onBeforeCompile = function (shader, renderer) {
    shared?.call(this, shader, renderer);
    shader.uniforms.wallGrain = uMap;
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aWall;\nvarying vec4 vWall;').replace('#include <begin_vertex>', '#include <begin_vertex>\n\tvWall = aWall;');
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D wallGrain;\nvarying vec4 vWall;')
      .replace('#include <map_fragment>', `#include <map_fragment>
	{
		// (what is glass in the paint, a dark blue, keeps smooth; the plinth is plaster whatever stands on it)
		float wn = 1.0 - smoothstep( ${NEAR.toFixed(1)}, ${FAR.toFixed(1)}, vViewPosition.z );
		if ( wn > 0.0 ) {
			vec4 wg = texture2D( wallGrain, vWall.xy );
			float wk = vWall.z < 0.5 ? wg.r : vWall.z < 1.5 ? wg.g : vWall.z < 2.5 ? wg.b : wg.a;
			if ( vWall.w < 0.0 ) wk = wg.b;
			float wl = max( diffuseColor.r, diffuseColor.g );
${GLASS}			diffuseColor.rgb *= 1.0 + ( wk * 2.0 - 1.0 ) * wn * smoothstep( 0.03, 0.12, wl );
		}
	}`);
  };
  material.customProgramCacheKey = () => 'prn-wallgrain';
  return material;
}
