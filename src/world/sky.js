import { shadowRead } from '../shadowread.js';
import * as THREE from 'three';
import { RAPLA, PARNU, RIGA, HML, HEL, RICH_LOOK, RICH_TOWN, NEW_RAYS } from '../city.js';
import { DOF } from '../look.js';
import { LOW, LOW_AT, LOW_SAT, LOW_GLSL } from '../lowcloud.js';

// Midsummer "white night" evening sun in the north-west, vaporwave style. 310 degrees is where a real
// midsummer sun stands this low at Tartu and Tallinn (about 308 at 5.5 degrees up; 338 was below the horizon).
// Rapla's sun stands in the south-east instead (Martin, 13 Dec 2026, on the kart track's bend by the woods: "line the sun so
// that the dark tree shades on the track would match the actual orientation of the sunlight"): the air photo there is
// two morning flights, the things north of the track's middle throw their shadows to bearing 290 and those south of
// it to 337 (a pole's, the boards', the wrapped bundles'), so the game's shadows fall between the two, to 313.
// Pärnu's sets over the sea as at the end of August (Martin, 15 Dec 2026, a circle on the beach's horizon: "move the
// sunset in pärnu to somewhere around here? like end of august sunsetish"): at 58.4 degrees north, the sun 9.5 degrees
// over the equator and 5.5 up stands at 279.
export const SUN_AZIMUTH = THREE.MathUtils.degToRad(RAPLA ? 133 : PARNU ? 280 : 310);
// On a page with the richer look the sun stands higher, 20 degrees (he, 16 Dec late, after trying `?sunup=20`: "sunup 20
// looks good, change it anywhere to default"; 13 for an hour before, 8 until the evening of 16 Dec, he: "move the actual
// sun a bit higher ... otherwise looks too fabricated", with the light at 20 to 23; Martin, 16 Dec 2026, of the SUN HEIGHT
// slider, which moves only the light that casts the shadows: "should sun heigth changes make the actual sun move up and
// down aswell?", then "perhaps only a lsight bump higher?"): the big disc still sits on the horizon's haze, and the
// shafts, the lens streak, the gloss's streak and the mirrored sky all read this one way. `?sunup=` tries another.
// (Riga's plain page 14: its rainbow stands right across from the sun, and with the sun on the horizon its top was over the picture's)
// (Finland's plain page the moon where it stands on every other)
// (one sun where the rays are made anew, NEW_RAYS: Martin, 24 Dec 2026, "Make sure that sun angle and sun location in sky are same". The
// sky's sun stands where the light comes from, and SUN HEIGHT moves both: whoever asks for the sun's way without a height gets the
// sky's, kept in `given` and turned by `sunTo`)
const SUN_UP = Number(new URLSearchParams(globalThis.location?.search || '').get('sunup')) || (NEW_RAYS ? 21 : (HML || HEL) && !RICH_LOOK ? 21 : RIGA && !RICH_LOOK ? 14 : RICH_LOOK || RICH_TOWN ? 20 : 5.5);
export const SUN_ELEVATION = THREE.MathUtils.degToRad(SUN_UP);

const given = [];
export function sunDirection(elevation) {
  const up = elevation ?? SUN_ELEVATION, v = new THREE.Vector3(
    Math.sin(SUN_AZIMUTH) * Math.cos(up),
    Math.sin(up),
    -Math.cos(SUN_AZIMUTH) * Math.cos(up),
  );
  if (NEW_RAYS && elevation === undefined) given.push(v);
  return v;
}
export function sunTo(elevation) { const s = sunDirection(elevation); for (const v of given) v.copy(s); }

export const FOG_COLOR = new THREE.Color(0xe08fb6);

const skyVert = /* glsl */ `
varying vec3 vDir;
void main() {
  vDir = normalize(position);
  vec4 p = modelViewMatrix * vec4(position, 0.0);
  gl_Position = projectionMatrix * vec4(p.xyz, 1.0);
  gl_Position.z = gl_Position.w;
}`;

// (the rays in front of the sky, by themselves: the new look's sky has them too, src/sky/realsky.js)
export const SKY_RAYS_GLSL = /* glsl */ `#ifdef FSKY
// The trees' shadows through the fog in front of the sky too (main.js's fog_fragment does it for every surface; the
// sky has no fog of its own): the same six reads of the sun's shadow picture along the way, on the same planes, so a
// ray through a gap between crowns carries on across the sky between the trunks (Martin, 16 Dec 2026, with a recording
// of Pirita's woods: "the main things is still that the rays seem to be cut"). fsSky: x strength (0 off), y reach (m),
// z shadow depth (m), w the haze's share within the reach; fsCol the haze's colour; fsPatch.z the metres driven.
uniform vec4 fsSky;
uniform vec3 fsCol;
uniform vec3 fsPatch;
uniform mat4 fsMat;
uniform sampler2DShadow fsMap;
vec3 skyRays(vec3 col, vec3 d) {
  vec3 cA = (fsMat * vec4(cameraPosition, 1.0)).xyz, dS = mat3(fsMat) * d;
  vec2 q = mod(floor(gl_FragCoord.xy), 2.0);
  float cs = 1.0;      // (shells round the camera, as the surfaces' fog lines have them: main.js)
  float z0 = 2.25 * (q.x + 2.0 * q.y) + 1.125 - mod(fsPatch.z, 9.0), lit = 0.0, ws = 0.0;
  vec2 side = (q - 0.5) * 1.6 * 2.0 / (2.0 * fsSky.y);
  for (int i = 0; i < 8; i++) {
    float z = z0 + 9.0 * float(i);
    float w = smoothstep(0.0, 9.0, z) * (1.0 - smoothstep(fsSky.y - 14.0, fsSky.y, z));
    if (w <= 0.0) continue;
    vec3 c = cA + dS * (z / cs);
    float a = 0.785 * float(i);
    c.xy += mat2(cos(a), sin(a), - sin(a), cos(a)) * side;
    #ifdef USE_REVERSED_DEPTH_BUFFER
    c.z += 0.0015;
    #else
    c.z -= 0.0015;
    #endif
    bool inside = c.x > 0.0 && c.x < 1.0 && c.y > 0.0 && c.y < 1.0 && c.z < 1.0;
    lit += w * (inside ? ${shadowRead('fsMap', 'c')} : 1.0);
    ws += w;
  }
  lit -= dFdx(lit) * (q.x - 0.5);
  lit -= dFdy(lit) * (q.y - 0.5);
  ws -= dFdx(ws) * (q.x - 0.5);
  ws -= dFdy(ws) * (q.y - 0.5);
  float l0 = ws > 0.01 ? lit / ws : 1.0, l = mix(l0, smoothstep(0.05, 0.95, l0), 0.5);
  float ct = smoothstep(0.02, 0.3, 1.0 - l0), sun = clamp(- dS.z * fsSky.z, 0.0, 1.0);
  float mul = 0.5 * sun * sun * sun * l * mix(0.3, 1.0, ct) - 0.4 * (1.0 - l);
  float up = fsSky.x * fsSky.w * mul;
  col *= 1.0 + (up > 0.0 ? 0.65 * (1.0 - exp(- up / 0.65)) : up);
  // (the sky lit all along adds nothing: only where shade lies along the way does the lit air between stand as a ray,
  // and by the haze's thickness there; with the surfaces' floor of an eighth the open sky over Pirita's start went pale)
  vec3 add = fsSky.x * (0.15 + 0.85 * sun * sun * sun) * l * mix(fsCol, vec3(1.0, 0.8, 0.55), 0.5) * ct * (0.4 + 0.6 * fsSky.w);
  return col + 0.4 * (1.0 - exp(- add / 0.4));
}
#endif
`;

// The sky's own colours, its sun and its stars, a piece each: the new look's sky (src/sky/realsky.js) has them as they stand here in the
// cities whose sky keeps its colour (SKY_KEPT in src/city.js; Martin, 24 Dec 2026: "sky color remains the same in estonia")
export const SKY_GRADIENT = /* glsl */ `  vec3 c0 = vec3(1.00, 0.72, 0.36);   // horizon glow
  vec3 c1 = vec3(1.00, 0.36, 0.62);   // hot pink
  vec3 c2 = vec3(0.54, 0.25, 0.92);   // violet
  // (the look's amber: the horizon more gold, the pink towards amber, the violet over it towards rose)
  c0 = mix(c0, vec3(1.0, 0.76, 0.30), uAmber);
  c1 = mix(c1, vec3(1.0, 0.50, 0.26), uAmber);
  c2 = mix(c2, vec3(0.80, 0.34, 0.58), 0.7 * uAmber);
  vec3 c3 = vec3(0.13, 0.09, 0.42);   // indigo
  vec3 c4 = vec3(0.03, 0.02, 0.16);   // zenith
  vec3 col = mix(c0, c1, smoothstep(0.0, 0.10, h));
  col = mix(col, c2, smoothstep(0.07, 0.30, h));
  col = mix(col, c3, smoothstep(0.25, 0.60, h));
  col = mix(col, c4, smoothstep(0.55, 1.0, h));
  // the glow is stronger towards the sun
  float toSun = max(dot(normalize(d.xz), normalize(uSun.xz)), 0.0);
  col += vec3(0.35, 0.16, 0.05) * pow(toSun, 6.0) * (1.0 - smoothstep(0.0, 0.25, h));
  col = mix(col, mix(vec3(0.42, 0.20, 0.48), vec3(0.56, 0.30, 0.32), uAmber), (1.0 - toSun) * 0.35 * (1.0 - smoothstep(0.0, 0.2, h)));
`;
export const SKY_SUN = /* glsl */ `  float ang = acos(clamp(dot(d, uSun), -1.0, 1.0));
  float R = 0.115;
  if (ang < R * 1.6) {
    float y = (d.y - uSun.y) / R;                // -1 .. 1 across the disc
    vec3 sunCol = mix(vec3(1.0, 0.25, 0.55), vec3(1.0, 0.92, 0.35), smoothstep(-0.9, 0.7, y));
    float disc = 1.0 - smoothstep(R * 0.985, R, ang);
    float slit = 1.0;
    if (uEnv < 0.5 && y < 0.15) {
      float t = (0.15 - y) / 1.15;               // 0 at the first slit, 1 at the bottom
      float band = fract(t * 6.0 - 0.15);
      slit = step(0.18 + 0.38 * t, band);
    }
    col = mix(col, sunCol * 1.25, disc * slit);
    col += vec3(1.0, 0.45, 0.6) * 0.35 * (1.0 - smoothstep(R, R * 1.6, ang));
  }
`;
export const SKY_STARS = /* glsl */ `  if (uEnv < 0.5 && h > 0.18) {
    vec2 uv = vec2(atan(d.z, d.x), asin(h)) * 60.0;
    vec2 cell = floor(uv);
    float r = hash(cell);
    vec2 o = vec2(hash(cell + 3.1), hash(cell + 7.7)) - 0.5;
    float s = smoothstep(0.09, 0.0, length(fract(uv) - 0.5 - o * 0.6));
    float tw = 0.7 + 0.3 * sin(uTime * 2.0 + r * 40.0);
    col += vec3(0.9, 0.85, 1.0) * s * step(0.93, r) * smoothstep(0.18, 0.5, h) * tw;
  }
`;

const skyFrag = /* glsl */ `
precision highp float;
varying vec3 vDir;
uniform vec3 uSun;
uniform float uTime;
uniform float uEnv;   // 1 when rendering the reflection probe (no stripes / stars)

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
uniform float uAmber;  // the pink and lilac warmed towards amber (0: as it was)
uniform vec2 uDof;    // the lens blur's switch (src/look.js DOF): x 1 while the frame is drawn with it
#ifdef LOWC
uniform float lowSat;
${LOW_GLSL}
#endif
${SKY_RAYS_GLSL}#ifdef CLOUDS
uniform float uCloud;  // how much of the evening's cloud band shows (0: none)
// (smooth noise that comes round again after per cells across, so the band has no seam round the sky)
float cloudNoise(vec2 p, float per) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float x0 = mod(i.x, per), x1 = mod(i.x + 1.0, per);
  return mix(mix(hash(vec2(x0, i.y)), hash(vec2(x1, i.y)), f.x), mix(hash(vec2(x0, i.y + 1.0)), hash(vec2(x1, i.y + 1.0)), f.x), f.y);
}
#endif

void main() {
  vec3 d = normalize(vDir);
  float h = d.y;
${SKY_GRADIENT}
  #ifdef CLOUDS
  // A band of long thin evening clouds low over the tree line, lit from under by the sun: peach and gold towards it,
  // violet away from it. Three steps of noise drawn out along the horizon, drifting slowly; the sun's disc is drawn
  // over them. (Martin, 14 Dec 2026, of the options for Rapla's look: "all of these seem needed too".)
  if (uCloud > 0.0 && h > 0.025 && h < 0.44) {
    vec2 p = vec2(atan(d.z, d.x) * 1.9098593 + uTime * 0.0035, h * 26.0 - d.x * 0.6);     // (12 cells round the sky)
    float n = cloudNoise(p, 12.0) * 0.58 + cloudNoise(p * vec2(2.0, 2.3) + 5.3, 24.0) * 0.3 + cloudNoise(p * vec2(4.0, 5.1) + 9.1, 48.0) * 0.12;
    float cover = smoothstep(0.5, 0.74, n) * smoothstep(0.025, 0.075, h) * (1.0 - smoothstep(0.2, 0.44, h)) * uCloud;
    vec3 lit = mix(mix(vec3(0.46, 0.27, 0.62), vec3(0.62, 0.34, 0.46), uAmber), mix(vec3(1.0, 0.6, 0.47), vec3(1.0, 0.66, 0.34), uAmber), toSun * toSun) + vec3(0.3, 0.2, 0.05) * pow(toSun, 10.0);
    col = mix(col, lit, cover * 0.8);
  }
  #endif
  // retro sun: big disc with horizontal slits in the lower half
${SKY_SUN}
  #ifdef LOWC
  // Low clouds over the trees where nothing stands before the sky (src/lowcloud.js): the haze's colour, lit towards
  // the sun, fading into the sky's own colours as they lie further off
  // (lowAt.z 2: the clouds' own pass draws them, src/cloudvol.js)
  if (uEnv < 0.5 && lowAt.z < 1.5 && lowCloud.x > 0.0 && h > 0.002) {
    float far = (lowAt.y + lowCloud.y * 0.15 - cameraPosition.y) / h;
    float a = lcCover(cameraPosition, d, 0.0, 6000.0) * (1.0 - smoothstep(1200.0, 5000.0, far));
    // (their own colours, as the evening's cloud band has: lilac grey on the shaded side, peach towards the sun, a
    // touch greyer than the band; the haze's colour reaches the frame through the surfaces' tone and exposure, which
    // the sky does not take, so it would stand dark here)
    vec3 lc = mix(mix(vec3(0.52, 0.40, 0.62), vec3(0.62, 0.46, 0.52), uAmber), mix(vec3(1.0, 0.68, 0.56), vec3(1.0, 0.72, 0.46), uAmber), toSun * toSun);
    lc = mix(lc, vec3(dot(lc, vec3(0.3, 0.55, 0.15))), 0.1) * (0.95 + 0.25 * smoothstep(0.0, 0.3, h));
    // (and the sky's own colour round them, so they are of the evening, not grey; he: "color is very grey, can the sky
    // color perhaps be brought up a bit")
    lc = mix(lc, col * 1.08 + 0.04, 0.45);
    // (CLOUD COLOUR: grey at 0, as above at 1)
    lc = max(vec3(0.0), mix(vec3(dot(lc, vec3(0.3, 0.55, 0.15))), lc, lowSat));
    col = mix(col, lc, a);
  }
  #endif
  // stars
${SKY_STARS}
  // below the horizon: dark haze so the edge of the world never shows
  col = mix(col, vec3(0.30, 0.13, 0.36), smoothstep(0.0, -0.08, h));
  #ifdef FSKY
  if (fsSky.x > 0.0 && uEnv < 0.5) col = skyRays(col, d);
  #endif
  // (the alpha: 0, the farthest, for the lens blur while the frame is drawn with it, src/look.js's DOF; 1 otherwise)
  gl_FragColor = vec4(col, 1.0 - uDof.x);
}`;

// clouds: the evening's cloud band over the tree line (the richer look tried in Rapla; its amount is the uniform uCloud)
// low: the low clouds over the trees (src/lowcloud.js), read by the sky where nothing stands before it
// rays: the fog shadows' rays in front of the sky (main.js sets fsSky and the rest each frame, skyRaysPut)
export function createSky({ clouds = false, cloud = 0.7, amber = 0, low = false, rays = false } = {}) {
  const defines = {};
  if (rays) defines.FSKY = '';
  if (clouds) defines.CLOUDS = '';
  if (low) defines.LOWC = '';
  const mat = new THREE.ShaderMaterial({
    vertexShader: skyVert,
    fragmentShader: skyFrag,
    defines,
    uniforms: { uSun: { value: sunDirection() }, uTime: { value: 0 }, uEnv: { value: 0 }, uCloud: { value: clouds ? cloud : 0 }, uAmber: { value: amber }, uDof: { value: DOF }, lowCloud: { value: LOW }, lowAt: { value: LOW_AT }, lowSat: LOW_SAT, fsSky: { value: new THREE.Vector4() }, fsCol: { value: new THREE.Color() }, fsPatch: { value: { x: 0, y: 0, z: 0 } }, fsMat: { value: new THREE.Matrix4() }, fsMap: { value: null } },
    side: THREE.BackSide,
    depthWrite: false,
    depthTest: true,
    fog: false,
    toneMapped: false,
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24), mat);
  mesh.frustumCulled = false;
  mesh.renderOrder = -10;
  return mesh;
}

// Reflection environment for the car paint and windows, rendered from the sky.
export function createEnvironment(renderer, opts) {
  const scene = new THREE.Scene();
  const sky = (opts?.make || createSky)(opts);      // (make: the page's own sky, src/sky/realsky.js)
  sky.material.uniforms.uEnv.value = 1;
  sky.scale.setScalar(50);
  sky.material.vertexShader = sky.material.vertexShader.replace('gl_Position.z = gl_Position.w;', '');
  scene.add(sky);
  // a dark floor so the underside of the paint is not lit by "sky"
  const floor = new THREE.Mesh(
    new THREE.CircleGeometry(60, 24),
    new THREE.MeshBasicMaterial({ color: 0x1a1024 }),
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -1.5;
  scene.add(floor);
  const pmrem = new THREE.PMREMGenerator(renderer);
  // (size: the picture's side, 256 unless a page asks for more: the one that keeps it up as the car goes, src/reflect.js)
  const rt = pmrem.fromScene(scene, 0.02, 0.1, 100, { size: opts?.size || 256 });
  pmrem.dispose();
  sky.geometry.dispose();
  sky.material.dispose();
  return rt.texture;
}

export function createLights(scene, shadowSize) {
  const hemi = new THREE.HemisphereLight(0xe2d6ff, 0x9a7f96, 1.5);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xffd9bd, 2.6);
  sun.position.copy(sunDirection(THREE.MathUtils.degToRad(26))).multiplyScalar(300);
  // (the shadow is set up even when it starts off: the graphics quality may turn it on later)
  sun.castShadow = shadowSize > 0;
  {
    sun.shadow.mapSize.set(shadowSize || 1024, shadowSize || 1024);
    const c = sun.shadow.camera;
    c.left = -70; c.right = 70; c.top = 70; c.bottom = -70; c.near = 50; c.far = 700;
    sun.shadow.bias = -0.0006;
    sun.shadow.normalBias = 0.06;
  }
  scene.add(sun, sun.target);
  return { hemi, sun, sunOffset: sun.position.clone() };
}
