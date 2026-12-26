// Where the box of the sun's shadow stands, and how much of it shows (Martin, 26 Dec 2026, driving round Helsinki: "perhaps a bit
// of stutteriness aswell when driving around").
//
// The shadow of what stands still is kept on the graphics card and drawn again when its box moves (src/shadowcache.js). The box went with
// the car in steps of some 6 m, across the sun's way, up it and along it, each by itself: at 130 km/h that is nine steps a second,
// three frames for each, so the shadow was being drawn in three frames of every four, on top of all the rest of them.
//
// Now the box (140 m) is wider than what shows of it (120 m: the shadow fades out over the last 14 m of that, as it did at the box's
// own edge). What shows goes along with the car evenly, frame by frame, inside a box that stands; the box steps only when that comes near its
// side, and then as far ahead as there is room: some 16 m across the sun's way, 35 and more along it. Two steps a second at
// 130 km/h, one frame in eight. And nothing comes in by steps any more: a wood's shade grew by 6 m at a time at the box's far edge.
// What shows stands 10 m ahead of the car, the way the camera looks, so the shadows reach as far ahead as they did (70 m); to the sides it is 60.
// A step is a whole number of the picture's own pixels, so what stood in both boxes is the same to the pixel.
//
// Without a kept shadow (`keep` false: drawn whole every frame) the box goes along with the car, a pixel at a time, and all of it shows,
// as before; with `steps` in its 6 m, all of it showing (`?sunbox=0`, the way it was, to compare). `node tools/sunbox-test.mjs` holds the rules.
import * as THREE from 'three';

// What shows, in the box's own measure (0 to 1 over its picture): its middle x and y, half its width z, the fade at its edge w. One plain object
// that three.js's own shadow lines read in every material, and with them those who ask how near the edge of the shadow is: the ground's
// and the cars' dapple (src/world/terrain.js, src/reflect.js) and the woods' picture, which begins where the shadow ends (src/world/treeshade.js).
export const SUN_WIN = { x: 0.5, y: 0.5, z: 0.5, w: 0.1 };

// Into three.js's own shadow lines, before the first program is made: the uniform for every built-in material, nothing read outside what shows
// (nor while the shadow has no strength: the sun's rests under the rung that has it, `rest` in src/quality.js; both are the same
// for a whole stretch of the picture, so the card goes past the reads), and the soft edge (`soft` false: a hard one, `?shadowedge=0`).
// sunWinIn: how far inside what shows a place of the picture lies (0 at its edge, less outside). That question stands right behind the division by w, so what
// asks how the place changes from pixel to pixel (the soft far shadows' dFdx in src/main.js, put in between) does so while every pixel still is there.
export function sunWinLines(soft = true) {
  for (const k in THREE.ShaderLib) { const u = THREE.ShaderLib[k].uniforms; if (u && u.directionalLights) u.uSunWin = { value: SUN_WIN }; }
  THREE.UniformsLib.lights.uSunWin = { value: SUN_WIN };
  const was = THREE.ShaderChunk.shadowmap_pars_fragment, end = 'return mix( 1.0, shadow, shadowIntensity );';
  let now = was.replace('#ifdef USE_SHADOWMAP', `#ifdef USE_SHADOWMAP

	uniform vec4 uSunWin;
	float sunWinIn( vec2 at ) { vec2 off = abs( at - uSunWin.xy ); return uSunWin.z - max( off.x, off.y ); }`);
  const a = now;
  now = now.replaceAll('float shadow = 1.0;', 'if ( shadowIntensity <= 0.0 ) return 1.0;\n\n\t\t\tfloat shadow = 1.0;');
  const b = now, div = 'shadowCoord.xyz /= shadowCoord.w;';
  now = now.replaceAll(div, `${div}\n\t\t\tif ( sunWinIn( shadowCoord.xy ) <= 0.0 ) return 1.0;`);
  const c = now;
  if (soft) now = now.replaceAll(end, end.replace('shadowIntensity', 'shadowIntensity * smoothstep( 0.0, uSunWin.w, sunWinIn( shadowCoord.xy ) )'));
  if (a === was || b === a || c === b || (soft && now === c)) console.warn('the sun\'s shadow: three\'s own lines not found');
  THREE.ShaderChunk.shadowmap_pars_fragment = now;
}

const FADE = 14;                 // m over which the shadow fades out at the edge of what shows
const SLACK = 10;                // m the middle of what shows may stand off the box's own
const AHEAD = 10;                // m it stands ahead of what it goes with, the way the camera looks
const LEAP = 30;                 // m in one frame that are a jump: the shadow drawn whole at once
const STEP = 6;                  // m a step (`steps`)
const DEEP = 60;                 // m along the sun's own line before the box follows (it reaches 250 towards the sun and 400 away)

// sun: the light with the box (its target is put where the box stands); parts: frames the kept shadow is drawn in
export function createSunBox(sun, { keep = true, steps = false, parts = 1, dots = 1 } = {}) {
  const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1), UP = new THREE.Vector3(0, 1, 0), way = new THREE.Vector3();
  const slack = keep && !steps ? SLACK : 0, clamp = (v, m) => (v > m ? m : v < -m ? -m : v);
  let cx = 0, cy = 0, cz = 0;                 // the box's middle by the sun's own three ways: across, up, along
  let fx = 0, fy = 0, fz = 0, ground = 0;     // the middle of what shows, and its height over the sea
  let vx = 0, vy = 0, ax = 0, az = 0;         // m a frame it goes, evened out; how far ahead it stands
  let every = 1 / 60, set = false, moved = 0;
  // room kept on the way it goes: the box that shows stands until the next is drawn, and one may be half drawn as the step comes
  const spare = (v) => Math.min(SLACK * 0.7, Math.abs(v) * (parts + 1) + 0.4);
  const out = (d, v) => Math.abs(d) > SLACK - 0.2 || ((d > 0) === (v > 0) && Math.abs(d) > SLACK - spare(v));
  // where a step puts the box: as far ahead as what shows stays inside when the new box comes in, less far the slower it goes
  const next = (f, v) => f + clamp(v / every / 5, 1) * SLACK * 0.8 + v * (parts - 1);
  function put(x, y, z, big) {
    const t = sun.target.position;
    cx = Math.round(x / big) * big; cy = Math.round(y / big) * big; cz = z;
    t.set(X.x * cx + Y.x * cy + Z.x * cz, X.y * cx + Y.y * cy + Z.y * cz, X.z * cx + Y.z * cy + Z.z * cz);
    const k = (t.y - ground) / Z.y;
    api.mid.x = t.x - Z.x * k; api.mid.z = t.z - Z.z * k;
    moved++;
  }
  // (m a step is a whole number of: a pixel of the picture; four of them, `dots`, where the trees' shade ends in leaves, whose dots stand in squares of 4 x 4 pixels: src/world/leafedge.js)
  const texel = () => dots * (sun.shadow.camera.right - sun.shadow.camera.left) / sun.shadow.mapSize.x;

  const api = {
    mid: { x: 0, z: 0 },         // where the sun's line through the box's middle meets the ground (which trees throw their shade into it: src/world/scenery.js)
    // p: what the box goes along with (the car; the place the drone looks at); camera: the way it looks, null: nothing ahead;
    // offset: from the light's target to the light. True back when it has leapt: the shadow is to be drawn whole at once.
    place(p, camera, offset, dt) {
      if (!set || offset.x !== way.x || offset.y !== way.y || offset.z !== way.z) {
        way.copy(offset); Z.copy(offset).normalize(); X.crossVectors(UP, Z).normalize(); Y.crossVectors(Z, X);
        set = false;
      }
      const k = set ? 1 - Math.exp(-dt / 0.4) : 1;
      if (slack && camera) { const e = camera.matrixWorld.elements; ax += (-e[8] * AHEAD - ax) * k; az += (-e[10] * AHEAD - az) * k; } else ax = az = 0;
      const px = p.x + ax, py = p.y, pz = p.z + az, x = px * X.x + py * X.y + pz * X.z, y = px * Y.x + py * Y.y + pz * Y.z, z = px * Z.x + py * Z.y + pz * Z.z;
      const leapt = !set || Math.abs(x - fx) > LEAP || Math.abs(y - fy) > LEAP || Math.abs(z - fz) > LEAP;
      if (leapt) vx = vy = 0; else { vx += (x - fx - vx) * 0.2; vy += (y - fy - vy) * 0.2; }
      if (dt > 0) every += (Math.min(dt, 0.1) - every) * 0.1;
      fx = x; fy = y; fz = z; ground = py;
      if (!slack) {
        const t = texel(), big = keep ? Math.max(1, Math.round(STEP / t)) * t : t, zz = keep ? Math.round(z / big) * big : z;
        if (!set || Math.round(x / big) * big !== cx || Math.round(y / big) * big !== cy || zz !== cz) put(x, y, zz, big);
      } else if (leapt) put(x, y, z, texel());
      else if (out(x - cx, vx) || out(y - cy, vy) || Math.abs(z - cz) > DEEP) put(next(x, vx), next(y, vy), z, texel());
      const was = set;
      set = true;
      return !!slack && leapt && was;
    },
    // the kept shadow is about to be drawn again anyway: a step now costs nothing. True back when it took one
    ahead() {
      if (!slack || !set) return false;
      const nx = next(fx, vx), ny = next(fy, vy);
      if (Math.abs(nx - cx) < 3 && Math.abs(ny - cy) < 3) return false;
      put(nx, ny, fz, texel());
      return true;
    },
    // the box whose picture is read in this frame (c its middle; the kept one stands some frames after the light's own has stepped)
    shown(c) {
      const cam = sun.shadow.camera, size = cam.right - cam.left;
      SUN_WIN.x = 0.5 + (slack ? clamp(fx - (c.x * X.x + c.y * X.y + c.z * X.z), slack) / size : 0);
      SUN_WIN.y = 0.5 + (slack ? clamp(fy - (c.x * Y.x + c.y * Y.y + c.z * Y.z), slack) / size : 0);
      SUN_WIN.z = 0.5 - slack / size;
      SUN_WIN.w = FADE / size;
    },
    // m round the middle of what shows that the shadow is there for sure (the fog's and the rays' reads along a way)
    get reach() { return (sun.shadow.camera.right - sun.shadow.camera.left) / 2 - slack; },
    get moved() { return moved; },
  };
  api.shown(sun.target.position);
  return api;
}
